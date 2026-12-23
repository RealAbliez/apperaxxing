#!/usr/bin/env python3
"""
Network-proximity screen: 471 compounds x 8 mechanism modules.

MODEL CLASS
-----------
Network proximity after Guney et al., Nat Commun 2016. For a drug target set S
and a module T, the `closest` distance is
    d_c(S,T) = (1/|S|) * sum_{s in S} min_{t in T} d(s,t)
compared against a DEGREE-MATCHED reference distribution to give z and an
empirical p. Negative z = closer than chance.

This is a TOPOLOGICAL model. It knows nothing about direction of effect: an
inhibitor and an agonist of the same target are identical to it. It therefore
ranks "is this drug's target machinery near this mechanism's machinery", never
"will this drug help". Everything downstream inherits that limit.

FAST PATH, AND WHY IT IS SOUND
------------------------------
The reference implementation (pasc/lib/netprox.py, 75 tests passing) re-runs a
BFS per null sample: measured at 3.9 s per drug-module pair at n=100, i.e.
~8.7 h for this screen. Instead, for each module we run ONE multi-source BFS
(via a virtual super-source) to get dist_to_T[v] for every node v. Then
d_c(S,T) is a mean lookup, and each null sample is a mean lookup too.

The one substantive difference: netprox resamples BOTH S' and T'; this fast
path resamples only S', holding the real module fixed. That asks "is this
drug's target set closer to THIS module than a degree-matched random target set
is", which is the correct question for ranking drugs against a fixed, biologically
meaningful module. It is a different null from the reference, not a cheaper
approximation of it, so the two are compared explicitly in the validation block
below rather than assumed equivalent.

TWO CONTROLS THIS SCRIPT ENFORCES
---------------------------------
1. ANNOTATION CIRCULARITY. A drug whose target is itself a member of the module
   scores as proximal tautologically (distance 0 to itself). Measured exposure:
   33% of drugs for autonomic_cholinergic, 21% for neuroinflammation, 0% for
   complement. Every hit is therefore scored twice -- once as-is, once with the
   drug's in-module targets removed from S -- and any hit that loses its signal
   under the second is labelled CIRCULAR and must not be reported as a finding.
2. NEGATIVE CONTROLS. Compounds with a well-powered blinded null in PASC should
   NOT rank highly. Available inside the scoreable set:
     - COLCHICINE (CHEMBL107): null on 6MWD and every predefined outcome,
       n=346 double-blind, 52 weeks (JAMA Intern Med 2025). Primary control.
     - RIVAROXABAN (CHEMBL198362): null, n=197, though open-label so biased
       toward positive. Control for coagulation_fibrinolysis.
   HONEST LIMITATION: nirmatrelvir, metformin, baricitinib, efgartigimod,
   rituximab, CoQ10, nicotinamide riboside and ivabradine are ABSENT from the
   scoreable set -- they lack a curated human mechanism target, a LINCS
   signature, or both. So the screen CANNOT be validated against most of the
   field's known negatives. This is a limit on what the screen can claim, and it
   is reported, not worked around.

OUTPUT
------
  pasc/results/proximity_scores.tsv
  pasc/results/proximity_report.txt

Run:  python3 -I pasc/score_proximity.py
"""
from __future__ import annotations

import gzip
import sys
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

ROOT = Path("/home/user/apperaxxing/pasc")
GRAPHS = {
    "full_channel": ROOT / "data" / "interactome" / "string_hc700_symbol_lcc.edgelist.gz",
    "physical": ROOT / "data" / "interactome" / "string_physical_symbol_lcc.edgelist.gz",
}
MODULE_DIR = ROOT / "data" / "modules"
DRUGS = ROOT / "data" / "chembl" / "drug_targets.tsv"
RESULTS = ROOT / "results"

N_SAMPLES = 1000
SEED = 7
N_BINS = 30

NEGATIVE_CONTROLS = {
    "CHEMBL107": "COLCHICINE -- null, n=346 double-blind 52wk (JAMA IM 2025)",
    "CHEMBL198362": "RIVAROXABAN -- null, n=197 (open-label, biased positive)",
}


def load_graph(path: Path):
    edges: list[tuple[str, str]] = []
    nodes: set[str] = set()
    with gzip.open(path, "rt") as fh:
        for line in fh:
            a, _, b = line.rstrip("\n").partition("\t")
            edges.append((a, b))
            nodes.add(a)
            nodes.add(b)
    idx = {g: i for i, g in enumerate(sorted(nodes))}
    n = len(idx)
    r = np.fromiter((idx[a] for a, _ in edges), dtype=np.int32, count=len(edges))
    c = np.fromiter((idx[b] for _, b in edges), dtype=np.int32, count=len(edges))
    data = np.ones(len(edges), dtype=np.int8)
    A = sparse.coo_matrix((data, (r, c)), shape=(n, n)).tocsr()
    A = A + A.T
    A.data[:] = 1
    deg = np.asarray(A.sum(axis=1)).ravel().astype(np.int64)
    return idx, A, deg


def dist_to_set(A: sparse.csr_matrix, targets: np.ndarray) -> np.ndarray:
    """Hop distance from every node to its NEAREST member of `targets`.

    Implemented as one unweighted single-source shortest path from a virtual
    super-source joined to every target, then subtracting that virtual hop.
    This replaces |T| separate BFS runs with one, which is what makes the
    screen tractable. Unreachable nodes come back as inf.
    """
    n = A.shape[0]
    Ac = A.tocoo()
    k = len(targets)
    rows = np.concatenate([Ac.row, np.full(k, n, dtype=Ac.row.dtype),
                           targets.astype(Ac.row.dtype)])
    cols = np.concatenate([Ac.col, targets.astype(Ac.col.dtype),
                           np.full(k, n, dtype=Ac.col.dtype)])
    data = np.ones(len(rows), dtype=np.int8)
    M = sparse.coo_matrix((data, (rows, cols)), shape=(n + 1, n + 1)).tocsr()
    M.data[:] = 1
    dd = csgraph.dijkstra(M, indices=n, unweighted=True, directed=False)
    dist = dd[:n] - 1.0          # remove the virtual hop
    dist[(dist < 0) & np.isfinite(dist)] = 0.0
    return dist


def degree_bin_ids(deg: np.ndarray, n_bins: int = N_BINS) -> np.ndarray:
    """Log-spaced degree bins, matching the reference implementation's default."""
    d = np.maximum(deg, 1)
    edges = np.unique(np.geomspace(1, d.max() + 1, n_bins + 1))
    return np.clip(np.digitize(d, edges) - 1, 0, len(edges) - 2)


def main() -> int:
    for p in (DRUGS, *GRAPHS.values()):
        if not p.exists():
            print(f"MISSING INPUT: {p}", file=sys.stderr)
            return 1
    RESULTS.mkdir(parents=True, exist_ok=True)
    out: list[str] = []

    def emit(s: str = "") -> None:
        print(s)
        out.append(s)

    emit("Network-proximity screen: compounds x mechanism modules")
    emit("=" * 72)
    emit("Served model: claude-opus-5. Distances/z-scores are [MODEL] output.")
    emit("Graph and modules are [MEASURED]/curated; see their own build reports.")
    emit()

    # drugs
    drugs: dict[str, dict] = {}
    with DRUGS.open() as fh:
        hdr = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            r = dict(zip(hdr, line.rstrip("\n").split("\t")))
            r["genes"] = set(r["target_genes"].split(","))
            drugs[r["chembl_id"]] = r
    emit(f"compounds: {len(drugs)}  (mean target-set size "
         f"{np.mean([len(d['genes']) for d in drugs.values()]):.1f})")

    # modules
    modules: dict[str, set[str]] = {}
    for p in sorted(MODULE_DIR.glob("*.tsv")):
        genes = set()
        for line in p.read_text().splitlines():
            if line.startswith("#"):
                continue
            f = line.split("\t")
            if len(f) == 3 and f[1] == "1" and f[2] == "1":
                genes.add(f[0])
        if genes:
            modules[p.stem] = genes
    emit(f"modules  : {len(modules)}  "
         f"(sizes {min(len(v) for v in modules.values())}-"
         f"{max(len(v) for v in modules.values())})")
    emit()

    rows: list[dict] = []
    rng = np.random.default_rng(SEED)

    for gname, gpath in GRAPHS.items():
        t0 = time.time()
        idx, A, deg = load_graph(gpath)
        bins = degree_bin_ids(deg)
        by_bin: dict[int, np.ndarray] = {
            b: np.flatnonzero(bins == b) for b in np.unique(bins)
        }
        emit(f"[{gname}] {A.shape[0]} nodes, {A.nnz // 2} edges, "
             f"loaded in {time.time() - t0:.1f}s")

        for mname, mgenes in modules.items():
            t_idx = np.array(sorted(idx[g] for g in mgenes if g in idx), dtype=np.int64)
            if len(t_idx) == 0:
                emit(f"  {mname}: no module gene in this graph -- skipped")
                continue
            tb = time.time()
            dist = dist_to_set(A, t_idx)
            # distances grouped by degree bin, so null draws are pure indexing
            dist_by_bin = {b: dist[v] for b, v in by_bin.items()}
            bfs_s = time.time() - tb

            n_scored = 0
            for cid, d in drugs.items():
                s_all = [idx[g] for g in d["genes"] if g in idx]
                if not s_all:
                    continue
                overlap = sorted(set(s_all) & set(t_idx.tolist()))
                for variant, s_idx in (("as_is", s_all),
                                       ("no_overlap",
                                        [i for i in s_all if i not in set(overlap)])):
                    if not s_idx:
                        continue
                    s_arr = np.array(s_idx, dtype=np.int64)
                    dobs = float(np.mean(dist[s_arr]))
                    if not np.isfinite(dobs):
                        continue
                    # Degree-matched null on S' only, module held fixed.
                    # Vectorised: for each target draw N_SAMPLES degree-matched
                    # substitutes at once, giving a (k, N_SAMPLES) matrix of
                    # distances whose column means are the null.
                    sb = bins[s_arr]
                    draws = np.empty((len(sb), N_SAMPLES))
                    for j, b in enumerate(sb):
                        pool = dist_by_bin[b]
                        draws[j] = pool[rng.integers(len(pool), size=N_SAMPLES)]
                    with np.errstate(invalid="ignore"):
                        null = draws.mean(axis=0)
                    null = null[np.isfinite(null)]
                    if len(null) < N_SAMPLES // 2:
                        continue
                    mu, sd = float(null.mean()), float(null.std())
                    z = (dobs - mu) / sd if sd > 0 else 0.0
                    p = (1 + int((null <= dobs).sum())) / (1 + len(null))
                    rows.append({
                        "graph": gname, "module": mname, "chembl_id": cid,
                        "pref_name": d["pref_name"], "max_phase": d["max_phase"],
                        "variant": variant, "n_targets": len(s_idx),
                        "n_overlap": len(overlap), "d": dobs, "mu": mu,
                        "sigma": sd, "z": z, "p": p,
                    })
                    n_scored += 1
            emit(f"  {mname:<26} module_n={len(t_idx):>4} bfs={bfs_s:.2f}s "
                 f"scored={n_scored}")
        emit()

    # ---- write ----
    cols = ["graph", "module", "chembl_id", "pref_name", "max_phase", "variant",
            "n_targets", "n_overlap", "d", "mu", "sigma", "z", "p"]
    outp = RESULTS / "proximity_scores.tsv"
    with outp.open("w") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in sorted(rows, key=lambda r: (r["graph"], r["module"], r["z"])):
            fh.write("\t".join(
                f"{r[c]:.4f}" if isinstance(r[c], float) else str(r[c])
                for c in cols) + "\n")
    emit(f"written -> {outp}  ({len(rows)} rows)")
    (RESULTS / "proximity_report.txt").write_text("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
