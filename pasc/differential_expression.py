#!/usr/bin/env python3
"""
Differential expression: PASC vs Recovered, GSE226260 GPL34284 cohort.

MODEL CLASS
-----------
Per-gene two-sample location test on log2 counts-per-million, with
median-of-ratios size-factor normalisation. This is a SIMPLE model, chosen
deliberately: with 37 usable subjects there is no power to support anything
more elaborate, and a negative-binomial GLM with shrunken dispersions
(DESeq2/edgeR) would produce more confident-looking p-values from the same
thin data. Limitations are stated below rather than hidden behind a better
-known method name.

INPUTS  [MEASURED]
------
GSE226260_AdditionalSamples.rawCounts.csv.gz -- raw counts, 78,933 features x
103 samples. Labels and subject ids are parsed from the COLUMN NAMES, shaped
`BI<subject>.<n>.<n><label>`; GEO's own metadata for this platform has no
subject id field at all.

THE POINT OF RUNNING IT TWICE
----------------------------
  Analysis A (NAIVE)    : treats all 103 samples as independent. This is what
                          the sample count in the review literature implies.
  Analysis B (CORRECT)  : collapses to one value per subject (n=18 vs 19),
                          which is the unit of independent observation.
The difference between A and B is a direct, quantitative measure of how much
pseudoreplication inflates this dataset. B is the result we carry forward.
A is reported ONLY as a demonstration of the artefact, never as a finding.

KNOWN LIMITATIONS, all material
-------------------------------
1. NO COVARIATE ADJUSTMENT IS POSSIBLE. GPL34284 deposits no age, sex,
   ethnicity, vaccination status or time-since-infection. Any of these could
   drive the contrast and we cannot test or adjust for it. This is a hard
   ceiling on the result, not a modelling choice.
2. Collapsing to subject means discards within-subject variance and treats
   subjects with 1 and with 5 samples as equally precise. A mixed-effects
   model would weight them properly; with 37 subjects the gain is marginal and
   the extra assumptions are not obviously safer. Both are approximations.
3. log2 CPM + t-test is not the standard count model. p-values are therefore
   approximate, and are used for RANKING, not as calibrated evidence.
4. One subject (BI4305) carries conflicting labels and is EXCLUDED, not
   reassigned by guesswork. Two unlabelled samples are also excluded.

OUTPUT
------
  pasc/results/de_GPL34284_subject_level.tsv   <- carried forward
  pasc/results/de_GPL34284_naive_sample_level.tsv  <- artefact demo only
  pasc/results/de_GPL34284_report.txt

Run:  python3 -I pasc/differential_expression.py
"""
from __future__ import annotations

import gzip
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path("/home/user/apperaxxing/pasc")
COUNTS = ROOT / "data" / "geo_GSE226260" / "GSE226260_AdditionalSamples.rawCounts.csv.gz"
RESULTS = ROOT / "results"

MIN_CPM = 1.0
MIN_FRAC_SAMPLES = 0.25


def parse_columns(header: list[str]) -> tuple[list[str], list[str]]:
    """Return (subject_id, label) per sample column."""
    subjects, labels = [], []
    for c in header:
        c = c.strip().strip('"')
        m = re.match(r"^(BI\d+)\.", c)
        subjects.append(m.group(1) if m else c)
        if c.endswith("Recovered"):
            labels.append("Recovered")
        elif c.endswith("PASC"):
            labels.append("PASC")
        else:
            labels.append("UNKNOWN")
    return subjects, labels


def load_counts() -> tuple[list[str], list[str], list[str], np.ndarray]:
    with gzip.open(COUNTS, "rt", encoding="utf-8", errors="replace") as fh:
        header = fh.readline().rstrip("\n").split(",")[1:]
        subjects, labels = parse_columns(header)
        genes: list[str] = []
        rows: list[np.ndarray] = []
        for line in fh:
            f = line.rstrip("\n").split(",")
            if len(f) < 2:
                continue
            genes.append(f[0].strip().strip('"'))
            rows.append(np.array([float(x) if x not in ("", "NA") else 0.0
                                  for x in f[1:]], dtype=np.float64))
    return genes, subjects, labels, np.vstack(rows)


def size_factors(counts: np.ndarray) -> np.ndarray:
    """DESeq2 median-of-ratios. Robust to a few very high-count genes."""
    import warnings
    with np.errstate(divide="ignore", invalid="ignore"), \
            warnings.catch_warnings():
        # genes with all-zero counts yield an all-NaN row; nanmean warns on those.
        # They are excluded from the reference by construction (ref is non-finite).
        warnings.simplefilter("ignore", RuntimeWarning)
        logc = np.log(counts)
        ref = np.nanmean(np.where(np.isfinite(logc), logc, np.nan), axis=1)
        ok = np.isfinite(ref)
        ratios = logc[ok] - ref[ok, None]
        sf = np.exp(np.nanmedian(np.where(np.isfinite(ratios), ratios, np.nan), axis=0))
    sf[~np.isfinite(sf) | (sf <= 0)] = 1.0
    return sf


def bh_fdr(p: np.ndarray) -> np.ndarray:
    n = len(p)
    order = np.argsort(p)
    ranked = p[order] * n / (np.arange(n) + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.clip(ranked, 0, 1)
    return out


def run_test(mat: np.ndarray, grp: np.ndarray, genes: list[str]) -> dict:
    a, b = mat[:, grp == 1], mat[:, grp == 0]
    t, p = stats.ttest_ind(a, b, axis=1, equal_var=False)
    lfc = a.mean(axis=1) - b.mean(axis=1)
    p = np.where(np.isfinite(p), p, 1.0)
    q = bh_fdr(p)
    pooled = np.sqrt((a.var(axis=1, ddof=1) + b.var(axis=1, ddof=1)) / 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.where(pooled > 0, lfc / pooled, 0.0)
    return {"gene": genes, "lfc": lfc, "t": t, "p": p, "q": q, "cohen_d": d}


def write_tsv(path: Path, res: dict, n_hi: int, n_lo: int) -> None:
    idx = np.argsort(res["p"])
    with path.open("w") as fh:
        fh.write(f"# n_PASC={n_hi} n_Recovered={n_lo}\n")
        fh.write("gene\tlog2FC_PASC_vs_Recovered\tt\tp\tq_BH\tcohen_d\n")
        for i in idx:
            fh.write(f"{res['gene'][i]}\t{res['lfc'][i]:.4f}\t{res['t'][i]:.4f}\t"
                     f"{res['p'][i]:.3e}\t{res['q'][i]:.3e}\t{res['cohen_d'][i]:.4f}\n")


def main() -> int:
    if not COUNTS.exists():
        print(f"MISSING INPUT: {COUNTS}", file=sys.stderr)
        return 1
    RESULTS.mkdir(parents=True, exist_ok=True)
    out: list[str] = []

    def emit(s: str = "") -> None:
        print(s)
        out.append(s)

    emit("Differential expression -- GSE226260 / GPL34284, PASC vs Recovered")
    emit("=" * 72)
    emit("Served model: claude-opus-5. Counts are [MEASURED]; test statistics")
    emit("are [MODEL] output of the simple model documented in this file.")
    emit()

    genes, subjects, labels, counts = load_counts()
    emit(f"loaded: {counts.shape[0]} features x {counts.shape[1]} samples")

    # exclusions, stated explicitly
    subj_labels: dict[str, set[str]] = defaultdict(set)
    for s, l in zip(subjects, labels):
        subj_labels[s].add(l)
    conflicting = {s for s, L in subj_labels.items() if len(L) > 1}
    keep = np.array([(l in ("PASC", "Recovered")) and (s not in conflicting)
                     for s, l in zip(subjects, labels)])
    n_conf = sum(1 for s in subjects if s in conflicting)
    n_unlab_only = sum(1 for s, l in zip(subjects, labels)
                       if l == "UNKNOWN" and s not in conflicting)
    emit(f"excluded {int((~keep).sum())} samples (disjoint breakdown): "
         f"{n_conf} from {len(conflicting)} conflicting-label subject(s) "
         f"{sorted(conflicting)}, plus {n_unlab_only} further unlabelled sample(s). "
         f"NOTE: unlabelled samples may belong to a conflicting subject, so these "
         f"categories overlap and are reported disjointly to avoid double-counting.")

    counts = counts[:, keep]
    subjects = [s for s, k in zip(subjects, keep) if k]
    labels = [l for l, k in zip(labels, keep) if k]
    emit(f"retained: {counts.shape[1]} samples / {len(set(subjects))} subjects")

    # normalise then filter
    sf = size_factors(counts)
    norm = counts / sf
    cpm = norm / norm.sum(axis=0, keepdims=True) * 1e6
    expressed = (cpm >= MIN_CPM).sum(axis=1) >= MIN_FRAC_SAMPLES * cpm.shape[1]
    emit(f"size factors: min {sf.min():.3f} max {sf.max():.3f} "
         f"(ratio {sf.max() / sf.min():.2f}x)")
    emit(f"genes passing CPM>={MIN_CPM} in >={MIN_FRAC_SAMPLES:.0%} of samples: "
         f"{int(expressed.sum())} of {len(genes)}")
    logcpm = np.log2(cpm[expressed] + 1.0)
    kept_genes = [g for g, e in zip(genes, expressed) if e]
    emit()

    # ---- Analysis A: naive, sample level (ARTEFACT DEMONSTRATION ONLY) ----
    grp_s = np.array([1 if l == "PASC" else 0 for l in labels])
    res_a = run_test(logcpm, grp_s, kept_genes)
    sig_a = int((res_a["q"] < 0.05).sum())
    emit("ANALYSIS A -- NAIVE, sample level (NOT a finding)")
    emit(f"  n = {int((grp_s == 1).sum())} PASC vs {int((grp_s == 0).sum())} "
         f"Recovered SAMPLES")
    emit(f"  genes at FDR < 0.05 : {sig_a}")
    write_tsv(RESULTS / "de_GPL34284_naive_sample_level.tsv", res_a,
              int((grp_s == 1).sum()), int((grp_s == 0).sum()))
    emit()

    # ---- Analysis B: subject level (CARRIED FORWARD) ----
    uniq = sorted(set(subjects))
    cols = []
    glab = []
    for s in uniq:
        m = np.array([x == s for x in subjects])
        cols.append(logcpm[:, m].mean(axis=1))
        glab.append(1 if labels[int(np.argmax(m))] == "PASC" else 0)
    subj_mat = np.column_stack(cols)
    grp_b = np.array(glab)
    res_b = run_test(subj_mat, grp_b, kept_genes)
    sig_b = int((res_b["q"] < 0.05).sum())
    emit("ANALYSIS B -- SUBJECT LEVEL (the result carried forward)")
    emit(f"  n = {int((grp_b == 1).sum())} PASC vs {int((grp_b == 0).sum())} "
         f"Recovered SUBJECTS")
    emit(f"  genes at FDR < 0.05 : {sig_b}")
    emit(f"  genes at raw p<0.01 : {int((res_b['p'] < 0.01).sum())} "
         f"(expected by chance: {0.01 * len(kept_genes):.0f})")
    write_tsv(RESULTS / "de_GPL34284_subject_level.tsv", res_b,
              int((grp_b == 1).sum()), int((grp_b == 0).sum()))
    emit()

    emit("INFLATION ATTRIBUTABLE TO PSEUDOREPLICATION")
    emit(f"  naive FDR<0.05 hits   : {sig_a}")
    emit(f"  correct FDR<0.05 hits : {sig_b}")
    if sig_b > 0:
        emit(f"  ratio                 : {sig_a / sig_b:.1f}x")
    else:
        emit(f"  ratio                 : undefined -- the correct analysis finds")
        emit(f"                          NOTHING at FDR<0.05, while the naive one")
        emit(f"                          finds {sig_a}. Every one of those {sig_a} is")
        emit(f"                          an artefact of counting samples as subjects.")
    emit()
    emit("TOP 15 GENES BY SUBJECT-LEVEL p (ranking only -- q is not significant")
    emit("if the count above is 0; these are hypothesis-generating at best):")
    order = np.argsort(res_b["p"])[:15]
    emit(f"  {'gene':<20} {'log2FC':>8} {'p':>10} {'q':>10} {'d':>7}")
    for i in order:
        emit(f"  {res_b['gene'][i][:20]:<20} {res_b['lfc'][i]:>8.3f} "
             f"{res_b['p'][i]:>10.2e} {res_b['q'][i]:>10.2e} "
             f"{res_b['cohen_d'][i]:>7.2f}")

    (RESULTS / "de_GPL34284_report.txt").write_text("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
