#!/usr/bin/env python3
"""
Map the screenable compounds to their protein targets, as gene symbols.

MODEL CLASS
-----------
None. Join of curated published annotations. No inference, no prediction.

INPUTS  [MEASURED / curated]
------
  - pasc/data/chembl/screenable_compounds.tsv  (the 1,339 compounds with both a
    LINCS signature and prior human exposure; see define_candidate_space.py)
  - ChEMBL `mechanism` endpoint: curated drug -> target mechanism-of-action
    assignments (7,561 records at time of writing).
  - ChEMBL `target` endpoint: target -> UniProt component -> GENE_SYMBOL synonym.

WHY MECHANISM AND NOT BIOACTIVITY
---------------------------------
ChEMBL `activities` would give far more drug-protein pairs, but most are
screening hits at arbitrary potency against arbitrary assays. The `mechanism`
table is the curated, literature-supported mechanism of action. Using it keeps
the drug-target graph small and honest at the cost of coverage; compounds whose
mechanism is unannotated simply drop out, and we report how many.

ASSUMPTIONS THAT MATTER DOWNSTREAM
----------------------------------
1. ONLY SINGLE-PROTEIN AND PROTEIN-FAMILY TARGETS ARE USABLE. ChEMBL targets of
   type CELL-LINE, ORGANISM, TISSUE, etc. have no gene symbol and are dropped.
2. PROTEIN FAMILIES AND COMPLEXES EXPAND TO MULTIPLE GENES. A drug annotated
   against "Sodium channel alpha subunit" maps to every SCNxA gene. This INFLATES
   the apparent target-set size for promiscuous/family-level annotations, which
   in turn makes network proximity look better (a larger target set has more
   chances to land near the module). Target-set size is therefore recorded per
   drug so it can be used as a covariate / sanity check, not ignored.
3. HUMAN TARGETS ONLY. Non-human targets (anti-infectives acting on pathogen
   proteins) are dropped -- which is itself meaningful: a drug whose only target
   is viral has NO human target set and cannot be scored by proximity at all.
   Nirmatrelvir is exactly such a case, and that is noted rather than patched
   around, because it is one of our negative controls.
4. ACTION TYPE IS NOT USED IN PROXIMITY. An inhibitor and an agonist of the same
   target are topologically identical. Proximity cannot tell them apart; only the
   later interpretation step can. This is a known, stated weakness of the method.

OUTPUT
------
  pasc/data/chembl/drug_targets.tsv        chembl_id, gene_symbols, n_targets
  pasc/data/chembl/drug_target_report.txt

Run:  python3 -I pasc/build_drug_targets.py
"""
from __future__ import annotations

import gzip
import json
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/home/user/apperaxxing/pasc")
CHEMBL_DIR = ROOT / "data" / "chembl"
SCREENABLE = CHEMBL_DIR / "screenable_compounds.tsv"
MECH_CACHE = CHEMBL_DIR / "chembl_mechanisms.tsv"
TGT_CACHE = CHEMBL_DIR / "chembl_target_genes.tsv"
INTERACTOME = ROOT / "data" / "interactome" / "string_hc700_symbol_lcc.edgelist.gz"

API = "https://www.ebi.ac.uk/chembl/api/data"
PAGE = 1000


def get_json(url: str, tries: int = 4) -> dict:
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001 - network retry
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"failed after {tries} tries: {url}: {last}")


def fetch_mechanisms() -> list[dict]:
    if MECH_CACHE.exists():
        rows = []
        with MECH_CACHE.open() as fh:
            hdr = fh.readline().rstrip("\n").split("\t")
            for line in fh:
                rows.append(dict(zip(hdr, line.rstrip("\n").split("\t"))))
        print(f"  (cached) {len(rows)} mechanism records")
        return rows

    rows: list[dict] = []
    offset, total = 0, None
    while True:
        d = get_json(f"{API}/mechanism?limit={PAGE}&offset={offset}&format=json")
        if total is None:
            total = d["page_meta"]["total_count"]
            print(f"  ChEMBL reports {total} mechanism records")
        for m in d["mechanisms"]:
            rows.append({
                "molecule_chembl_id": m.get("molecule_chembl_id") or "",
                "target_chembl_id": m.get("target_chembl_id") or "",
                "action_type": m.get("action_type") or "",
                "mechanism_of_action": (m.get("mechanism_of_action") or "").replace("\t", " "),
            })
        offset += PAGE
        print(f"    {len(rows)}/{total}", end="\r", flush=True)
        if offset >= total:
            break
        time.sleep(0.2)
    print()
    CHEMBL_DIR.mkdir(parents=True, exist_ok=True)
    hdr = ["molecule_chembl_id", "target_chembl_id", "action_type", "mechanism_of_action"]
    with MECH_CACHE.open("w") as fh:
        fh.write("\t".join(hdr) + "\n")
        for r in rows:
            fh.write("\t".join(r[h] for h in hdr) + "\n")
    return rows


def fetch_target_genes(target_ids: set[str]) -> dict[str, list[str]]:
    """target_chembl_id -> [gene symbols] for human protein targets."""
    cache: dict[str, list[str]] = {}
    if TGT_CACHE.exists():
        with TGT_CACHE.open() as fh:
            fh.readline()
            for line in fh:
                f = line.rstrip("\n").split("\t")
                if len(f) >= 2:
                    cache[f[0]] = [g for g in f[1].split(",") if g]
                elif f:
                    cache[f[0]] = []
        print(f"  (cached) {len(cache)} targets resolved")

    todo = sorted(target_ids - set(cache))
    if todo:
        print(f"  resolving {len(todo)} new targets...")
        for n, tid in enumerate(todo, 1):
            try:
                d = get_json(f"{API}/target/{tid}?format=json")
            except RuntimeError:
                cache[tid] = []
                continue
            if (d.get("organism") or "") != "Homo sapiens":
                cache[tid] = []
            else:
                syms: list[str] = []
                for c in d.get("target_components") or []:
                    for s in c.get("target_component_synonyms") or []:
                        if s.get("syn_type") == "GENE_SYMBOL":
                            syms.append(s["component_synonym"].strip())
                cache[tid] = sorted(set(syms))
            if n % 25 == 0:
                print(f"    {n}/{len(todo)}", end="\r", flush=True)
                with TGT_CACHE.open("w") as fh:
                    fh.write("target_chembl_id\tgene_symbols\n")
                    for k, v in sorted(cache.items()):
                        fh.write(f"{k}\t{','.join(v)}\n")
            time.sleep(0.05)
        print()
        with TGT_CACHE.open("w") as fh:
            fh.write("target_chembl_id\tgene_symbols\n")
            for k, v in sorted(cache.items()):
                fh.write(f"{k}\t{','.join(v)}\n")
    return cache


def load_interactome_nodes() -> set[str]:
    nodes: set[str] = set()
    if not INTERACTOME.exists():
        return nodes
    with gzip.open(INTERACTOME, "rt") as fh:
        for line in fh:
            a, _, b = line.rstrip("\n").partition("\t")
            nodes.add(a)
            nodes.add(b)
    return nodes


def main() -> int:
    if not SCREENABLE.exists():
        print(f"MISSING INPUT: {SCREENABLE} -- run define_candidate_space.py first",
              file=sys.stderr)
        return 1
    out: list[str] = []

    def emit(s: str = "") -> None:
        print(s)
        out.append(s)

    emit("Drug -> target mapping for the screenable compound set")
    emit("=" * 72)
    emit("All counts [MEASURED] from ChEMBL curated annotations.")
    emit()

    screenable: dict[str, dict] = {}
    with SCREENABLE.open() as fh:
        hdr = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            r = dict(zip(hdr, line.rstrip("\n").split("\t")))
            screenable[r["chembl_id"]] = r
    emit(f"screenable compounds: {len(screenable)}")

    mechs = fetch_mechanisms()
    rel = [m for m in mechs if m["molecule_chembl_id"] in screenable]
    emit(f"mechanism records total: {len(mechs)}")
    emit(f"  ... concerning screenable compounds: {len(rel)}")
    emit(f"  ... distinct compounds with ANY mechanism: "
         f"{len({m['molecule_chembl_id'] for m in rel})}")
    emit(f"  ... compounds with NO curated mechanism (dropped): "
         f"{len(screenable) - len({m['molecule_chembl_id'] for m in rel})}")
    emit()

    tids = {m["target_chembl_id"] for m in rel if m["target_chembl_id"]}
    emit(f"distinct ChEMBL targets to resolve: {len(tids)}")
    tgt2genes = fetch_target_genes(tids)
    resolved = {t: g for t, g in tgt2genes.items() if g}
    emit(f"  resolved to >=1 human gene symbol: {len(resolved)}")
    emit(f"  non-human / non-protein / unresolvable: {len(tids) - len(resolved)}")
    emit()

    nodes = load_interactome_nodes()
    emit(f"interactome nodes available for mapping: {len(nodes)}")

    drug2genes: dict[str, set[str]] = defaultdict(set)
    for m in rel:
        for g in tgt2genes.get(m["target_chembl_id"], []):
            drug2genes[m["molecule_chembl_id"]].add(g)

    in_graph = {d: {g for g in gs if g in nodes} for d, gs in drug2genes.items()}
    scoreable = {d: gs for d, gs in in_graph.items() if gs}
    emit(f"compounds with >=1 target gene             : {len(drug2genes)}")
    emit(f"compounds with >=1 target IN the interactome: {len(scoreable)}")
    emit(f"  lost because no target is in the graph   : "
         f"{len(drug2genes) - len(scoreable)}")
    emit()

    sizes = Counter(len(gs) for gs in scoreable.values())
    emit("target-set size distribution (inflates proximity -- tracked, not ignored):")
    for k in sorted(sizes)[:12]:
        emit(f"  {k:>3} target gene(s): {sizes[k]} compounds")
    big = sorted(scoreable.items(), key=lambda kv: -len(kv[1]))[:5]
    emit("  largest target sets:")
    for d, gs in big:
        emit(f"    {d} ({screenable[d]['pref_name'][:28]:<28}) {len(gs)} genes")
    emit()

    emit(f">>> FINAL SCOREABLE SET: {len(scoreable)} compounds")
    emit(f"    (from {len(screenable)} screenable; attrition is from missing")
    emit(f"     curated mechanism, non-human targets, and targets absent from")
    emit(f"     the interactome -- all reported above, none silently dropped)")

    out_path = CHEMBL_DIR / "drug_targets.tsv"
    with out_path.open("w") as fh:
        fh.write("chembl_id\tpref_name\tmax_phase\tn_target_genes\ttarget_genes\n")
        for d, gs in sorted(scoreable.items()):
            r = screenable[d]
            fh.write(f"{d}\t{r['pref_name']}\t{r['max_phase']}\t{len(gs)}\t"
                     f"{','.join(sorted(gs))}\n")
    emit(f"written -> {out_path}")

    (CHEMBL_DIR / "drug_target_report.txt").write_text("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
