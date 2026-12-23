#!/usr/bin/env python3
"""
Define the bounded candidate space for the broad screen, and report its size.

The brief requires an explicit space: "n compounds x m subtypes x pairwise
combinations", not "all possibilities". This script computes n from real data
rather than asserting it.

MODEL CLASS
-----------
None. Set intersection over published identifiers.

INPUTS  [MEASURED / published]
------
  - LINCS Phase I perturbagen metadata (GEO GSE92742,
    GSE92742_Broad_LINCS_pert_info.txt.gz): pert_id, pert_iname, pert_type,
    inchi_key, canonical_smiles. Gives the compounds for which a transcriptional
    consensus signature EXISTS.
  - ChEMBL (EBI REST API), molecules with max_phase >= 1. Gives the compounds
    that have been administered to humans, i.e. have some human safety record.

WHY THIS INTERSECTION
---------------------
Signature-reversal scoring requires a compound to have a LINCS signature.
The project constraint requires it to already be in humans. A compound missing
either property cannot be both scored and proposed, so the screenable space is
the intersection -- NOT the 20,413 LINCS compounds, and NOT the 16,784 ChEMBL
clinical-stage molecules. Reporting either of those alone would overstate the
space by a large factor.

MATCHING KEY AND ITS LIMITS
---------------------------
Matching is on the full 27-character InChIKey, which is stereochemistry- and
protonation-sensitive. Consequences, both of which UNDERCOUNT the intersection:
  - a salt or specific stereoisomer in one source will not match the free base
    or racemate in the other;
  - ChEMBL parent/salt handling differs from the Broad's structure curation.
We therefore also report a match on the 14-character skeleton (first block),
which ignores stereochemistry and protonation. The true screenable space lies
between the two counts. We do NOT pick the flattering number: the strict count
is used downstream and the skeleton count is reported as an upper bound.

Run:  python3 -I pasc/define_candidate_space.py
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
PERT_INFO = ROOT / "data" / "lincs_GSE92742" / "GSE92742_Broad_LINCS_pert_info.txt.gz"
OUT_DIR = ROOT / "data" / "chembl"
CACHE = OUT_DIR / "chembl_maxphase_ge1.tsv"

API = "https://www.ebi.ac.uk/chembl/api/data/molecule"
PAGE = 1000
NULL_TOKENS = {"", "-666", "NA", "null", "None"}


def fetch_chembl_clinical(force: bool = False) -> list[dict[str, str]]:
    """All ChEMBL molecules with max_phase >= 1, with InChIKey. Cached to TSV."""
    if CACHE.exists() and not force:
        rows = []
        with CACHE.open() as fh:
            header = fh.readline().rstrip("\n").split("\t")
            for line in fh:
                rows.append(dict(zip(header, line.rstrip("\n").split("\t"))))
        print(f"  (cached) {len(rows)} ChEMBL records from {CACHE}")
        return rows

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    offset = 0
    total = None
    while True:
        url = (f"{API}?max_phase__gte=1&limit={PAGE}&offset={offset}&format=json"
               "&only=molecule_chembl_id,pref_name,max_phase,molecule_structures,"
               "withdrawn_flag,molecule_type")
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            payload = json.load(resp)
        if total is None:
            total = payload["page_meta"]["total_count"]
            print(f"  ChEMBL reports {total} molecules with max_phase >= 1")
        for m in payload["molecules"]:
            struct = m.get("molecule_structures") or {}
            rows.append({
                "chembl_id": m.get("molecule_chembl_id") or "",
                "pref_name": (m.get("pref_name") or "").replace("\t", " "),
                "max_phase": str(m.get("max_phase") if m.get("max_phase") is not None else ""),
                "molecule_type": m.get("molecule_type") or "",
                "withdrawn_flag": str(m.get("withdrawn_flag")),
                "inchi_key": struct.get("standard_inchi_key") or "",
            })
        offset += PAGE
        print(f"    fetched {len(rows)}/{total}", end="\r", flush=True)
        if offset >= total:
            break
        time.sleep(0.2)
    print()

    with CACHE.open("w") as fh:
        hdr = ["chembl_id", "pref_name", "max_phase", "molecule_type",
               "withdrawn_flag", "inchi_key"]
        fh.write("\t".join(hdr) + "\n")
        for r in rows:
            fh.write("\t".join(r[h] for h in hdr) + "\n")
    print(f"  cached -> {CACHE}")
    return rows


def load_lincs_compounds() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    with gzip.open(PERT_INFO, "rt", encoding="utf-8", errors="replace") as fh:
        hdr = fh.readline().rstrip("\n").split("\t")
        idx = {k: i for i, k in enumerate(hdr)}
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < len(hdr):
                f += [""] * (len(hdr) - len(f))
            if f[idx["pert_type"]] != "trt_cp":
                continue
            ik = f[idx["inchi_key"]].strip()
            if ik in NULL_TOKENS:
                continue
            out.append({
                "pert_id": f[idx["pert_id"]],
                "pert_iname": f[idx["pert_iname"]],
                "inchi_key": ik,
                "is_touchstone": f[idx["is_touchstone"]],
            })
    return out


def main() -> int:
    if not PERT_INFO.exists():
        print(f"MISSING INPUT: {PERT_INFO}", file=sys.stderr)
        return 1

    print("Bounded candidate space for the broad screen")
    print("=" * 72)
    print("All counts [MEASURED] from published identifier files / the ChEMBL API.")
    print()

    print("LINCS Phase I small molecules:")
    lincs = load_lincs_compounds()
    by_ik = {}
    for c in lincs:
        by_ik.setdefault(c["inchi_key"], []).append(c)
    print(f"  trt_cp with a usable InChIKey : {len(lincs)}")
    print(f"  distinct InChIKeys            : {len(by_ik)}")
    dupes = sum(1 for v in by_ik.values() if len(v) > 1)
    print(f"  InChIKeys with >1 pert_id     : {dupes} "
          f"(same structure profiled under multiple ids)")
    touch = sum(1 for c in lincs if c["is_touchstone"] == "1")
    print(f"  flagged is_touchstone         : {touch} "
          f"(Broad's well-characterised reference set)")
    print()

    print("ChEMBL molecules that have reached humans (max_phase >= 1):")
    chembl = fetch_chembl_clinical()
    with_ik = [r for r in chembl if r["inchi_key"] not in NULL_TOKENS]
    print(f"  records                       : {len(chembl)}")
    print(f"  with a standard InChIKey      : {len(with_ik)}")
    print(f"  WITHOUT one (biologics, mixtures, undefined structures): "
          f"{len(chembl) - len(with_ik)}")
    mt = Counter(r["molecule_type"] or "(unset)" for r in chembl)
    print("  by molecule_type              : "
          + ", ".join(f"{k}={v}" for k, v in mt.most_common(6)))
    ph = Counter(r["max_phase"] for r in chembl)
    print("  by max_phase                  : "
          + ", ".join(f"{k}={v}" for k, v in sorted(ph.items(), reverse=True)))
    wd = sum(1 for r in chembl if r["withdrawn_flag"] == "True")
    print(f"  withdrawn_flag set            : {wd} "
          f"(withdrawn somewhere -- a hard safety signal, excluded below)")
    print()

    lincs_ik = set(by_ik)
    chembl_ik = {r["inchi_key"] for r in with_ik}
    strict = lincs_ik & chembl_ik

    skel_l = {k.split("-")[0] for k in lincs_ik}
    skel_c = {k.split("-")[0] for k in chembl_ik}
    skeleton = skel_l & skel_c

    print("INTERSECTION -- the actually screenable space:")
    print(f"  strict InChIKey match         : {len(strict)}")
    print(f"  skeleton (14-char) match      : {len(skeleton)}   <- upper bound")
    print(f"  stereo/salt mismatch gap      : {len(skeleton) - len(strict)}")
    print()

    ik2chembl = {}
    for r in with_ik:
        ik2chembl.setdefault(r["inchi_key"], r)
    matched = [ik2chembl[k] for k in strict]
    mph = Counter(r["max_phase"] for r in matched)
    print("  screenable compounds by max_phase:")
    for k in sorted(mph, reverse=True):
        label = {"4.0": "approved", "3.0": "phase 3", "2.0": "phase 2",
                 "1.0": "phase 1", "4": "approved", "3": "phase 3",
                 "2": "phase 2", "1": "phase 1"}.get(k, k)
        print(f"    {label:<10} {mph[k]}")
    n_withdrawn = sum(1 for r in matched if r["withdrawn_flag"] == "True")
    n_final = len(strict) - n_withdrawn
    print(f"  minus withdrawn               : -{n_withdrawn}")
    print(f"  => N_compounds                : {n_final}")
    print()

    # space size, reported rather than asserted
    M_SUBTYPES = 4  # placeholder; set by the stratification layer, not here
    singles = n_final * M_SUBTYPES
    pairs = n_final * (n_final - 1) // 2
    print("SPACE SIZE (combinatorics, [DERIVED] from the counts above):")
    print(f"  singles      : {n_final} compounds x {M_SUBTYPES} subtypes "
          f"= {singles:,}")
    print(f"  unordered pairs of compounds : C({n_final},2) = {pairs:,}")
    print(f"  pairs x subtypes             : {pairs * M_SUBTYPES:,}")
    print(f"  TOTAL singles + pairs x subtypes: {singles + pairs * M_SUBTYPES:,}")
    print()
    print("  NOTE: M_SUBTYPES is a PLACEHOLDER of 4 here. The real value comes")
    print("  from the stratification layer and is not yet fixed. Treat the")
    print("  subtype-multiplied figures as conditional on that.")
    print()
    print("  NOTE: scoring all pairs assumes pair effects are computable from")
    print("  single-agent signatures (e.g. by signature addition). That is a")
    print("  STRONG and largely unvalidated assumption -- LINCS contains almost")
    print("  no combination profiles to check it against. Pair scores are")
    print("  therefore hypothesis-generating only, and are NOT to be reported")
    print("  at the same confidence as single-agent scores.")

    out = OUT_DIR / "screenable_compounds.tsv"
    with out.open("w") as fh:
        fh.write("inchi_key\tchembl_id\tpref_name\tmax_phase\tlincs_pert_ids\n")
        for k in sorted(strict):
            r = ik2chembl[k]
            if r["withdrawn_flag"] == "True":
                continue
            pids = ",".join(c["pert_id"] for c in by_ik[k])
            fh.write(f"{k}\t{r['chembl_id']}\t{r['pref_name']}\t{r['max_phase']}\t{pids}\n")
    print(f"written -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
