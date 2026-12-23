#!/usr/bin/env python3
"""
Build mechanism gene sets ("modules") for network-proximity scoring.

READ THIS FIRST -- WHAT THIS IS AND IS NOT
------------------------------------------
The Phase 2 brief called for DISEASE-MODULE DETECTION: seed from a disease
signature, then grow a connected module in the interactome. That is NOT what
this file does, and the substitution is deliberate and recorded.

Why: the GPL34284 differential expression returned ZERO genes at FDR<0.05
(18 vs 19 subjects; see differential_expression.py and notes/phase2_stack.md).
Seeding a module from a signature that does not exist would produce a module
grown from noise. So instead of a data-derived disease module, this builds
CURATED MECHANISM GENE SETS -- one per Phase 1 hypothesis -- from Gene Ontology
annotations, whose provenance is wholly independent of the 37-subject cohort.

The consequence, stated plainly: these modules encode WHAT THE FIELD BELIEVES
ABOUT MECHANISM, not what was measured in PASC patients. Proximity to them
therefore tests "is this drug close to the machinery of hypothesis X", NOT "is
this drug close to the genes dysregulated in PASC". Those are different
questions, and only the first is answerable with the data available.

MODEL CLASS
-----------
None. Retrieval and set assembly from curated annotations.

INPUT  [MEASURED / curated]
-----
EBI QuickGO annotation API, Homo sapiens, protein gene products.
GO terms chosen per mechanism from the Phase 1 evidence review.

EVIDENCE FILTERING
------------------
GO annotations carry evidence codes. `IEA` is assigned electronically with no
curator review and dominates many terms. We build each module twice:
  - `curated`  : excludes IEA (and ND). Smaller, higher confidence. USED.
  - `all`      : includes IEA. Reported for size comparison only.
A module whose genes are overwhelmingly IEA is flagged, because proximity to a
machine-inferred gene set is a weak claim.

OUTPUT
------
  pasc/data/modules/<name>.tsv  and  pasc/data/modules/module_report.txt

Run:  python3 -I pasc/build_disease_modules.py
"""
from __future__ import annotations

import gzip
import json
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path("/home/user/apperaxxing/pasc")
OUT_DIR = ROOT / "data" / "modules"
INTERACTOME = ROOT / "data" / "interactome" / "string_hc700_symbol_lcc.edgelist.gz"

QG = "https://www.ebi.ac.uk/QuickGO/services/annotation/search"
WEAK_EVIDENCE = {"IEA", "ND"}

# GO terms per Phase 1 mechanism. Each entry: (module name, [GO ids], note).
MODULES: list[tuple[str, list[str], str]] = [
    ("autoantibody_igg", ["GO:0019864", "GO:0038093", "GO:0002431"],
     "IgG binding; Fc receptor signalling. Target of FcRn antagonists, "
     "B-cell depletion, IVIG, immunoadsorption."),
    ("tcell_exhaustion", ["GO:0160083", "GO:0002637", "GO:0042098"],
     "Exhausted T cell differentiation and T cell regulation. Named in the "
     "titles of GSE226260 and GSE275334, though our own re-analysis did not "
     "recover an immune signature."),
    ("complement", ["GO:0006956", "GO:0006957", "GO:0030449"],
     "Complement activation and its regulation."),
    ("coagulation_fibrinolysis", ["GO:0007596", "GO:0042730", "GO:0030193"],
     "Blood coagulation and fibrinolysis. CONTESTED mechanism (microclots): "
     "single-group evidence base, no independent peer-reviewed replication."),
    ("mitochondrial_nad", ["GO:0019674", "GO:0006734", "GO:0006635"],
     "NAD metabolism and fatty-acid beta-oxidation. Nicotinamide riboside "
     "raised NAD+ 2.6-3.1x and was null on every endpoint."),
    ("neuroinflammation", ["GO:0150076", "GO:0002526", "GO:0006954"],
     "Neuroinflammatory and acute inflammatory response."),
    ("autonomic_cholinergic", ["GO:0007271", "GO:0019226", "GO:0003013"],
     "Cholinergic synaptic transmission, nerve impulse, circulatory "
     "circulation. Dysautonomia / POTS hypothesis."),
    ("antiviral_interferon", ["GO:0051607", "GO:0060337", "GO:0045071"],
     "Defense response to virus and type I interferon signalling. Viral "
     "persistence hypothesis; note three blinded protease-inhibitor nulls."),
]


def fetch_go_genes(go_ids: list[str]) -> list[dict]:
    """Annotations for the given GO ids plus descendants, human proteins."""
    rows: list[dict] = []
    for gid in go_ids:
        page = 1
        while True:
            url = (f"{QG}?goId={gid}&goUsage=descendants&taxonId=9606"
                   f"&geneProductType=protein&limit=200&page={page}")
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.load(r)
            except Exception as e:  # noqa: BLE001
                print(f"    ! {gid} page {page} failed: {e}", file=sys.stderr)
                break
            res = d.get("results") or []
            for a in res:
                sym = (a.get("symbol") or "").strip()
                if sym:
                    rows.append({"symbol": sym, "evidence": a.get("goEvidence") or "",
                                 "go": gid})
            total = d.get("numberOfHits") or 0
            if page * 200 >= total or not res or page >= 25:
                break
            page += 1
            time.sleep(0.1)
        time.sleep(0.1)
    return rows


def load_nodes() -> set[str]:
    nodes: set[str] = set()
    with gzip.open(INTERACTOME, "rt") as fh:
        for line in fh:
            a, _, b = line.rstrip("\n").partition("\t")
            nodes.add(a)
            nodes.add(b)
    return nodes


def main() -> int:
    if not INTERACTOME.exists():
        print(f"MISSING: {INTERACTOME} -- run build_interactome.py", file=sys.stderr)
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    nodes = load_nodes()
    out: list[str] = []

    def emit(s: str = "") -> None:
        print(s)
        out.append(s)

    emit("Curated mechanism gene sets (NOT data-derived disease modules)")
    emit("=" * 72)
    emit("Provenance: EBI QuickGO curated GO annotations, human proteins.")
    emit("These encode field belief about mechanism, not PASC measurements.")
    emit(f"Interactome nodes available for mapping: {len(nodes)}")
    emit()

    summary: list[tuple[str, int, int, int, float]] = []
    for name, gids, note in MODULES:
        emit(f"-- {name} --")
        emit(f"   GO: {', '.join(gids)}")
        emit(f"   {note}")
        rows = fetch_go_genes(gids)
        if not rows:
            emit("   !! no annotations retrieved -- module EMPTY, excluded")
            emit()
            continue
        all_syms = {r["symbol"] for r in rows}
        curated = {r["symbol"] for r in rows if r["evidence"] not in WEAK_EVIDENCE}
        in_graph_all = all_syms & nodes
        in_graph_cur = curated & nodes
        ev = Counter(r["evidence"] for r in rows)
        iea_frac = ev.get("IEA", 0) / max(1, sum(ev.values()))

        emit(f"   genes (all evidence)      : {len(all_syms)}  "
             f"-> in interactome: {len(in_graph_all)}")
        emit(f"   genes (curated, no IEA)   : {len(curated)}  "
             f"-> in interactome: {len(in_graph_cur)}   <- USED")
        emit(f"   IEA share of annotations  : {iea_frac:.0%}"
             + ("   !! predominantly machine-inferred" if iea_frac > 0.6 else ""))
        emit(f"   top evidence codes        : "
             + ", ".join(f"{k}={v}" for k, v in ev.most_common(5)))
        if len(in_graph_cur) < 10:
            emit(f"   !! only {len(in_graph_cur)} curated genes in the graph -- too small")
            emit(f"      for a stable proximity estimate; flagged as UNDERPOWERED.")
        summary.append((name, len(in_graph_cur), len(in_graph_all),
                        len(all_syms), iea_frac))

        with (OUT_DIR / f"{name}.tsv").open("w") as fh:
            fh.write(f"# GO: {', '.join(gids)}\n# {note}\n")
            fh.write("gene\tin_interactome\tcurated_non_IEA\n")
            for g in sorted(all_syms):
                fh.write(f"{g}\t{int(g in nodes)}\t{int(g in curated)}\n")
        emit()

    emit("SUMMARY (curated, in-interactome gene counts are what proximity uses)")
    emit(f"  {'module':<26} {'curated':>8} {'all_ev':>8} {'IEA%':>6}  flag")
    for name, cur, alln, _, iea in summary:
        flag = []
        if cur < 10:
            flag.append("UNDERPOWERED")
        if iea > 0.6:
            flag.append("MOSTLY-IEA")
        emit(f"  {name:<26} {cur:>8} {alln:>8} {iea:>5.0%}  {','.join(flag)}")
    emit()
    emit("Modules flagged UNDERPOWERED or MOSTLY-IEA must not carry the same")
    emit("weight as the rest. A proximity z-score against a 6-gene machine-")
    emit("inferred set is not evidence, however small its p-value looks.")

    (OUT_DIR / "module_report.txt").write_text("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
