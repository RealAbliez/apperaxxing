#!/usr/bin/env python3
"""
QC of GSE226260 sample metadata (PBMC bulk RNA-seq, long COVID vs recovered).

MODEL CLASS: none. This is descriptive QC of published metadata only.
PROVENANCE: every number this prints is [MEASURED] -- i.e. it is read directly
from the GEO submitters' deposited metadata. Nothing here is modelled or imputed.

Purpose: establish whether this dataset can support a case/control contrast at
all, and expose the confounding structure BEFORE any differential expression is
run. Specifically it checks:
  1. subjects vs samples (repeated measures -> pseudoreplication risk)
  2. PASC/NOPASC balance at SUBJECT level, not sample level
  3. covariate imbalance across the label (age, sex, ethnicity, vaccine, platform)
  4. whether platform is confounded with label (a hard blocker if so)

Run from the repo root:  python3 -I pasc/qc_geo_metadata.py
Input files are untrusted downloads; they are only ever read as text.
"""
from __future__ import annotations

import gzip
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path("/home/user/apperaxxing/pasc/data/geo_GSE226260")
MATRICES = {
    "GPL24676": DATA / "GSE226260-GPL24676_series_matrix.txt.gz",
    "GPL34284": DATA / "GSE226260-GPL34284_series_matrix.txt.gz",
}


def find_status_key(keys) -> str | None:
    """Locate the case/control field. See note in summarise() for the two traps."""
    keys = set(keys)
    for k in ("pasc status", "current long_covid_status", "long_covid_status",
              "covid_status"):
        if k in keys:
            return k
    return next((k for k in sorted(keys)
                 if ("pasc" in k or "long_covid" in k) and "sever" not in k), None)


def parse_series_matrix(path: Path) -> list[dict[str, str]]:
    """Return one dict per sample from a GEO series_matrix file.

    GEO encodes sample metadata as '!Sample_<field>' rows, tab separated, one
    column per sample, values double-quoted. '!Sample_characteristics_ch1'
    appears once per characteristic, each cell shaped 'key: value'. Rows are
    NOT guaranteed to carry the same key in the same column across samples, so
    each cell is parsed on its own rather than by row position.
    """
    rows: list[tuple[str, list[str]]] = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.startswith("!Sample_"):
                continue
            parts = line.rstrip("\n").split("\t")
            field = parts[0][1:]
            vals = [p.strip().strip('"') for p in parts[1:]]
            rows.append((field, vals))

    n = max((len(v) for _, v in rows), default=0)
    samples: list[dict[str, str]] = [{} for _ in range(n)]

    for field, vals in rows:
        for i, v in enumerate(vals):
            if i >= n or not v:
                continue
            if field == "Sample_characteristics_ch1":
                if ":" in v:
                    k, _, val = v.partition(":")
                    samples[i][k.strip().lower()] = val.strip()
                else:
                    samples[i].setdefault("characteristics_unparsed", v)
            else:
                key = field.replace("Sample_", "").lower()
                # repeated non-characteristic fields: keep first, don't clobber
                samples[i].setdefault(key, v)
    return samples


def summarise(tag: str, samples: list[dict[str, str]]) -> None:
    print(f"\n{'=' * 72}\n{tag}: {len(samples)} samples\n{'=' * 72}")
    if not samples:
        print("  NO SAMPLES PARSED -- check file format")
        return

    keys = sorted({k for s in samples for k in s})
    print(f"  metadata fields present: {', '.join(keys)}")

    # Prefer the exact status field. Two traps here, both real in GSE226260:
    #  - 'pasc severity' also matches a loose 'pasc' substring test but is NOT
    #    the case/control label.
    #  - the two platforms in this series use DIFFERENT field names for the
    #    same variable ('pasc status' on GPL24676, 'current long_covid_status'
    #    on GPL34284), so a single hardcoded name silently drops a platform.
    status_key = find_status_key(keys)
    subj_key = ("subject id" if "subject id" in keys
                else next((k for k in keys if "subject" in k), None))
    if status_key is None:
        print("  !! no PASC status field -- dataset unusable for case/control")
        return

    print(f"\n  -- sample-level {status_key} --")
    for k, v in Counter(s.get(status_key, "MISSING") for s in samples).most_common():
        print(f"     {k:<12} {v}")

    if subj_key is None:
        print("\n  !! no subject id -- CANNOT assess repeated measures")
        return

    by_subject: dict[str, list[dict[str, str]]] = defaultdict(list)
    no_subject_id: list[dict[str, str]] = []
    for s in samples:
        sid = s.get(subj_key)
        if not sid:
            no_subject_id.append(s)
        else:
            by_subject[sid].append(s)

    print(f"\n  -- subject level --")
    if no_subject_id:
        print(f"     !! {len(no_subject_id)} sample(s) carry NO subject id -- these")
        print(f"        cannot be assigned to a person, so they cannot be used in any")
        print(f"        analysis that must avoid pseudoreplication. Excluded below.")
        nc = Counter(s.get(status_key) or "MISSING" for s in no_subject_id)
        print(f"        their {status_key}: " + ", ".join(f"{k}={v}" for k, v in nc.most_common()))
    if not by_subject:
        print("     !! no sample has a subject id -- subject-level analysis impossible")
        return
    print(f"     unique subjects        : {len(by_subject)}")
    n_assigned = sum(len(v) for v in by_subject.values())
    print(f"     samples with subject id: {n_assigned}")
    print(f"     samples per subject    : "
          f"min {min(len(v) for v in by_subject.values())}, "
          f"max {max(len(v) for v in by_subject.values())}, "
          f"mean {n_assigned / len(by_subject):.2f}")
    rep = Counter(len(v) for v in by_subject.values())
    print(f"     distribution           : "
          + ", ".join(f"{n} sample(s) x{c}" for n, c in sorted(rep.items())))

    # a subject whose samples disagree on label is a data-integrity problem
    inconsistent = {
        sid: sorted({s.get(status_key) or "MISSING" for s in ss})
        for sid, ss in by_subject.items()
        if len({s.get(status_key) or "MISSING" for s in ss}) > 1
    }
    subj_status = Counter(
        next(iter({s.get(status_key) or "MISSING" for s in ss}))
        for sid, ss in by_subject.items() if sid not in inconsistent
    )
    print(f"\n  -- subject-level {status_key} (the n that actually matters) --")
    for k, v in subj_status.most_common():
        print(f"     {k:<12} {v}")
    if inconsistent:
        print(f"     !! {len(inconsistent)} subject(s) with CONFLICTING labels: "
              f"{dict(list(inconsistent.items())[:5])}")

    # covariate balance, subject level, first sample per subject
    print(f"\n  -- covariate balance across {status_key} (one row per subject) --")
    firsts = [ss[0] for sid, ss in by_subject.items() if sid not in inconsistent]
    for cov in ("gender", "ethnicity", "vaccine product", "race"):
        if cov not in keys:
            continue
        table: dict[str, Counter] = defaultdict(Counter)
        for s in firsts:
            table[s.get(status_key, "MISSING")][s.get(cov, "MISSING")] += 1
        print(f"     {cov}:")
        for st in sorted(table):
            tot = sum(table[st].values())
            frac = ", ".join(f"{k}={v} ({100 * v / tot:.0f}%)"
                             for k, v in table[st].most_common())
            print(f"        {st:<10} {frac}")

    if "age" in keys:
        print("     age:")
        for st in sorted({s.get(status_key, "MISSING") for s in firsts}):
            ages = [float(s["age"]) for s in firsts
                    if s.get(status_key) == st
                    and re.fullmatch(r"\d+(\.\d+)?", s.get("age", ""))]
            unk = sum(1 for s in firsts if s.get(status_key) == st
                      and not re.fullmatch(r"\d+(\.\d+)?", s.get("age", "")))
            if ages:
                print(f"        {st:<10} n={len(ages)} mean={sum(ages) / len(ages):.1f} "
                      f"min={min(ages):.0f} max={max(ages):.0f} unknown={unk}")
            else:
                print(f"        {st:<10} no numeric ages (unknown={unk})")


def main() -> int:
    missing = [p for p in MATRICES.values() if not p.exists()]
    if missing:
        print(f"MISSING INPUT: {missing}", file=sys.stderr)
        return 1

    all_samples: dict[str, list[dict[str, str]]] = {}
    for tag, path in MATRICES.items():
        all_samples[tag] = parse_series_matrix(path)
        summarise(tag, all_samples[tag])

    # platform/label confounding: if one platform holds only cases, the
    # platform effect and the disease effect are not separable.
    print(f"\n{'=' * 72}\nPLATFORM x LABEL (confounding check)\n{'=' * 72}")
    grand: Counter = Counter()
    for tag, samples in all_samples.items():
        sk = find_status_key({k for s in samples for k in s})
        if sk is None:
            continue
        c = Counter(s.get(sk, "MISSING") for s in samples)
        grand.update({(tag, k): v for k, v in c.items()})
        print(f"  {tag:<10} " + ", ".join(f"{k}={v}" for k, v in c.most_common()))
    labels = {k[1] for k in grand}
    print("\n  Interpretation: a platform carrying only one label would make the")
    print("  batch effect inseparable from the disease effect. Both labels present")
    print("  on both platforms means platform can be modelled as a covariate.")
    for tag in all_samples:
        present = {lab for (t, lab) in grand if t == tag and grand[(t, lab)] > 0}
        verdict = "OK" if present >= labels - {"MISSING"} else "!! PARTIAL"
        print(f"    {tag}: labels present = {sorted(present)}  -> {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
