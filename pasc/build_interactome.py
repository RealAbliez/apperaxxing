#!/usr/bin/env python3
"""
Build the human interactome used by all downstream network analysis.

MODEL CLASS
-----------
None. This is a data-reduction step, not a model: it filters and relabels a
published edge list. No parameters are fitted and nothing is predicted.

INPUTS  [MEASURED / published]
------
STRING v12.5, Homo sapiens (taxid 9606), downloaded from stringdb-downloads.org:
  - 9606.protein.links.v12.5.txt.gz   (protein1, protein2, combined_score)
  - 9606.protein.info.v12.5.txt.gz    (ENSP -> preferred_name gene symbol)

ASSUMPTIONS, stated because they materially affect every downstream result
-------------------------------------------------------------------------
1. SCORE THRESHOLD. STRING's `combined_score` fuses experimental, database,
   co-expression, neighbourhood, fusion, co-occurrence AND text-mining
   channels. Text-mined edges encode "these two genes are discussed together",
   which in a disease as heavily published as COVID induces exactly the kind of
   edge that makes a disease module look artificially tight. We therefore
   threshold at combined_score >= 700 ("high confidence") and ALSO emit a
   physical-only variant for sensitivity analysis. Any proximity result that
   holds on one graph but not the other is reported as threshold-dependent.
2. UNDIRECTED, UNWEIGHTED. Network-proximity metrics (Guney et al. 2016) are
   defined on an unweighted graph. Collapsing scores to presence/absence
   discards confidence information; that is the published convention and we
   keep it, but it means a 700-scoring edge and a 999-scoring edge are treated
   identically.
3. LARGEST CONNECTED COMPONENT ONLY. Shortest-path distance is undefined
   between components. We keep the LCC and report exactly how many genes are
   discarded, because those genes become silently unscoreable downstream.
4. ENSP -> SYMBOL IS MANY-TO-ONE. Multiple protein isoforms map to one gene
   symbol. We collapse to gene symbol (the level at which drug targets and
   expression data are annotated) and de-duplicate edges; self-loops created
   by the collapse are dropped.
5. STRING IS BIASED TOWARD WELL-STUDIED GENES. Node degree correlates with
   publication count. This is why every proximity statistic downstream MUST be
   compared against a degree-matched null rather than a uniform random null.

OUTPUT
------
  pasc/data/interactome/string_hc700_symbol_lcc.edgelist.gz
  pasc/data/interactome/string_physical_symbol_lcc.edgelist.gz
  pasc/data/interactome/build_report.txt

Run:  python3 -I pasc/build_interactome.py
"""
from __future__ import annotations

import gzip
import sys
from collections import Counter
from pathlib import Path

ROOT = Path("/home/user/apperaxxing/pasc")
STRING_DIR = ROOT / "data" / "string_v12_5"
OUT_DIR = ROOT / "data" / "interactome"

LINKS = STRING_DIR / "9606.protein.links.v12.5.txt.gz"
INFO = STRING_DIR / "9606.protein.info.v12.5.txt.gz"
PHYSICAL = STRING_DIR / "9606.protein.physical.links.v12.5.txt.gz"

HC_THRESHOLD = 700


def load_ensp_to_symbol(path: Path) -> dict[str, str]:
    """ENSP id -> preferred gene symbol, from STRING's own info file."""
    mapping: dict[str, str] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        header = fh.readline().lstrip("#").strip().split("\t")
        try:
            i_id = header.index("string_protein_id")
        except ValueError:
            i_id = 0
        try:
            i_name = header.index("preferred_name")
        except ValueError:
            i_name = 1
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) <= max(i_id, i_name):
                continue
            pid, sym = f[i_id].strip(), f[i_name].strip()
            if pid and sym:
                mapping[pid] = sym
    return mapping


def build(threshold: int, ensp2sym: dict[str, str], links_path: Path = LINKS) -> tuple[set[tuple[str, str]], dict]:
    """Stream the links file once, returning symbol-level undirected edges."""
    edges: set[tuple[str, str]] = set()
    stats = Counter()
    with gzip.open(links_path, "rt", encoding="utf-8", errors="replace") as fh:
        fh.readline()  # header: protein1 protein2 combined_score
        for line in fh:
            f = line.split()
            if len(f) < 3:
                stats["malformed"] += 1
                continue
            stats["rows"] += 1
            try:
                score = int(f[2])
            except ValueError:
                stats["malformed"] += 1
                continue
            if score < threshold:
                continue
            stats["above_threshold"] += 1
            a, b = ensp2sym.get(f[0]), ensp2sym.get(f[1])
            if a is None or b is None:
                stats["unmapped_endpoint"] += 1
                continue
            if a == b:
                stats["selfloop_after_collapse"] += 1
                continue
            edges.add((a, b) if a < b else (b, a))
    stats["unique_symbol_edges"] = len(edges)
    return edges, stats


def largest_component(edges: set[tuple[str, str]]) -> tuple[set[str], set[tuple[str, str]]]:
    """Return (nodes, edges) of the largest connected component. Iterative BFS."""
    adj: dict[str, set[str]] = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    seen: set[str] = set()
    best: set[str] = set()
    for start in adj:
        if start in seen:
            continue
        comp = {start}
        stack = [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    comp.add(v)
                    stack.append(v)
        if len(comp) > len(best):
            best = comp
    kept = {(a, b) for a, b in edges if a in best and b in best}
    return best, kept


def write_edgelist(path: Path, edges: set[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for a, b in sorted(edges):
            fh.write(f"{a}\t{b}\n")


def main() -> int:
    for p in (LINKS, INFO):
        if not p.exists():
            print(f"MISSING INPUT: {p}", file=sys.stderr)
            return 1

    report: list[str] = []

    def emit(s: str = "") -> None:
        print(s)
        report.append(s)

    emit("STRING v12.5 human interactome build")
    emit("=" * 72)
    emit("Provenance: all counts below are [MEASURED] -- read from STRING's")
    emit("published files. Nothing is modelled or imputed.")
    emit()

    ensp2sym = load_ensp_to_symbol(INFO)
    emit(f"ENSP -> gene symbol entries : {len(ensp2sym)}")
    emit(f"distinct gene symbols       : {len(set(ensp2sym.values()))}")
    collapse = len(ensp2sym) - len(set(ensp2sym.values()))
    emit(f"many-to-one collapse        : {collapse} protein ids share a symbol")
    emit()

    edges, stats = build(HC_THRESHOLD, ensp2sym)
    emit(f"-- high-confidence graph (combined_score >= {HC_THRESHOLD}) --")
    emit(f"  rows scanned              : {stats['rows']}")
    emit(f"  edges above threshold     : {stats['above_threshold']}")
    emit(f"  dropped, endpoint unmapped: {stats['unmapped_endpoint']}")
    emit(f"  dropped, self-loop after symbol collapse: "
         f"{stats['selfloop_after_collapse']}")
    emit(f"  malformed rows            : {stats['malformed']}")
    emit(f"  unique undirected symbol edges: {stats['unique_symbol_edges']}")

    nodes_all = {n for e in edges for n in e}
    lcc_nodes, lcc_edges = largest_component(edges)
    emit(f"  genes before LCC filter   : {len(nodes_all)}")
    emit(f"  genes in LCC              : {len(lcc_nodes)}")
    emit(f"  genes DISCARDED by LCC    : {len(nodes_all) - len(lcc_nodes)} "
         f"(these become unscoreable downstream)")
    emit(f"  edges in LCC              : {len(lcc_edges)}")
    if lcc_nodes:
        emit(f"  mean degree in LCC        : {2 * len(lcc_edges) / len(lcc_nodes):.2f}")
        emit(f"  density                   : "
             f"{2 * len(lcc_edges) / (len(lcc_nodes) * (len(lcc_nodes) - 1)):.2e}")

    out_hc = OUT_DIR / "string_hc700_symbol_lcc.edgelist.gz"
    write_edgelist(out_hc, lcc_edges)
    emit(f"  written -> {out_hc}")
    emit()

    # ---- physical-only variant, for threshold/channel sensitivity analysis ----
    if PHYSICAL.exists():
        pedges, pstats = build(HC_THRESHOLD, ensp2sym, PHYSICAL)
        pnodes_all = {n for e in pedges for n in e}
        plcc_nodes, plcc_edges = largest_component(pedges)
        emit(f"-- physical-only graph (combined_score >= {HC_THRESHOLD}) --")
        emit("  Physical links are direct binding/complex evidence only: no")
        emit("  text-mining, no co-expression, no genomic-context inference.")
        emit(f"  edges above threshold     : {pstats['above_threshold']}")
        emit(f"  unique undirected symbol edges: {pstats['unique_symbol_edges']}")
        emit(f"  genes in LCC              : {len(plcc_nodes)}")
        emit(f"  genes DISCARDED by LCC    : {len(pnodes_all) - len(plcc_nodes)}")
        emit(f"  edges in LCC              : {len(plcc_edges)}")
        if plcc_nodes:
            emit(f"  mean degree in LCC        : "
                 f"{2 * len(plcc_edges) / len(plcc_nodes):.2f}")
        out_phys = OUT_DIR / "string_physical_symbol_lcc.edgelist.gz"
        write_edgelist(out_phys, plcc_edges)
        emit(f"  written -> {out_phys}")
        emit()
        shared = lcc_edges & plcc_edges
        emit(f"  edges shared with full-channel graph: {len(shared)} "
             f"({100 * len(shared) / max(1, len(plcc_edges)):.1f}% of physical)")
        emit(f"  genes present in BOTH LCCs: {len(lcc_nodes & plcc_nodes)}")
        emit()
        emit("  USE: every proximity result is to be recomputed on this graph.")
        emit("  A hit that survives only on the full-channel graph is reported as")
        emit("  text-mining-dependent and demoted, because text-mined edges encode")
        emit("  'co-discussed in the literature', which in a disease as heavily")
        emit("  published as COVID inflates apparent module cohesion.")
    else:
        emit("NOTE: physical links file absent; full-channel graph is unvalidated")
        emit("against a text-mining-free control. Recorded as an open limitation.")

    (OUT_DIR / "build_report.txt").write_text("\n".join(report) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
