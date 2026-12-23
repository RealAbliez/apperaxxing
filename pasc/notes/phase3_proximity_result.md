# Phase 3 — broad screen result: the proximity screen does NOT yield a credible shortlist

**Served model: `claude-opus-5`.** Distances and z-scores are `[MODEL]` output.
Graph, modules and drug-target assignments are `[MEASURED]`/curated.

Screen: **471 compounds × 8 mechanism modules × 2 graphs × 2 circularity variants
= 14,488 scored cells**, `pasc/results/proximity_scores.tsv`.
Runtime 5.1 s (the reference per-sample-BFS implementation projected 8.7 h; the
fast multi-source-BFS path was validated against it at **18/18 exact distance
matches** before use).

---

## The headline

**This screen's output should not be used to nominate candidates.** Its top hits
are explained by identifiable artefacts, and its one clean negative control
ranks among the best hits for the module it actually failed in. That is reported
here as the result, rather than presenting the unflagged remainder as a shortlist.

## 1. The decisive negative-control failure

`RIVAROXABAN` — direct factor Xa inhibitor, **null in PASC** (n=197) —
ranks **30th of 471 (6th percentile, z = −3.39)** against
`coagulation_fibrinolysis`, and 47/471 against `complement`.

It is *maximally* proximal to the mechanism it was tried on, and it did not work.
This is the empirical demonstration of the limitation declared a priori in
`score_proximity.py`: **proximity measures target-mechanism relatedness, not
therapeutic effect.** A drug sitting exactly on the "right" module is no evidence
it will help.

`COLCHICINE` — **null, n=346 double-blind, 52 weeks** — behaves better,
scoring in the worst decile for `antiviral_interferon` (94th pct),
`autoantibody_igg` (92nd) and `tcell_exhaustion` (100th). But it still reaches
the 28th percentile (z = −2.49) on `autonomic_cholinergic`.

**Verdict: the negative-control gate is FAILED, not passed.** One of two controls
lands in the top 6%.

## 2. Calibration is wrong

**14.6% of drug×module pairs score z < −2** (expected ≈2.3% under a
well-calibrated null) and 11.1% reach p < 0.05. The null is degree-matched, so
this excess is structural, not a sampling error.

## 3. Attrition of the top 50 hits under the pre-declared controls

| rejection reason | n |
|---|---|
| all of the drug's targets lie *inside* the module (distance 0 to itself) | 15 |
| promiscuous (≥10 targets) | 11 |
| circular — signal disappears when in-module targets are removed | 7 |
| lost on the physical-only (text-mining-free) graph | 2 |
| **surviving** | **15** |

Named artefacts worth recording:
- `OXCARBAZEPINE`, `PRILOCAINE`, `RILUZOLE`, `PHENYTOIN` top
  `autonomic_cholinergic` at **d = 0.00** — all sodium-channel blockers, and the
  `SCNxA` genes *are* the module. Pure tautology.
- `ASPIRIN`, `FLURBIPROFEN`, `KETOPROFEN`, `MESALAMINE` top `complement` and
  **all lose the signal on the physical-only graph** — NSAIDs appear "near
  complement" via text-mined co-mention, exactly the bias the physical control
  was built to catch.
- Five PI3K inhibitors occupy five of the top `tcell_exhaustion` slots. That is
  **one mechanism reported five times**, not five findings.

## 4. CORRECTION to an assumption I asserted a priori

In `build_drug_targets.py` I stated that large target sets would *inflate*
apparent proximity. **Measured, that is wrong.** Spearman(n_targets, z) = **+0.017**
— essentially zero — and the relationship is non-monotonic:

| target-set size | n | mean z |
|---|---|---|
| 1 | 1776 | −0.53 |
| 2 | 808 | −0.80 |
| 3–4 | 480 | −0.65 |
| 5–9 | 320 | **−1.35** |
| 10–19 | 288 | +0.61 |
| ≥20 | 96 | +0.60 |

Very promiscuous drugs score *worse*, not better. The assumption was stated,
tested, and is recorded here as refuted rather than quietly dropped.

Likewise **module size does not drive the effect**: `autonomic_cholinergic`
(|T|=511) has 36% of drugs at z<−2 while the *larger* `neuroinflammation`
(|T|=637) has 11%. The inflation is specific to the autonomic module, because
ion channels and GPCRs — the most heavily drugged protein families in existence —
are over-represented in "nerve impulse" GO terms. This is **drug-target-space
bias**, not a size artefact, and a degree-matched null does not correct for it.

## 5. Even the survivors are not credible candidates

The 15 surviving hits are almost entirely oncology multi-kinase inhibitors:
`SUNITINIB`, `QUIZARTINIB`, `VATALANIB`, `MOTESANIB`, `CEDIRANIB`, `FORETINIB`,
`ORANTINIB`, `DACTOLISIB` (vs `autoantibody_igg`) and `BUPARLISIB`, `ZSTK-474`,
`PICTILISIB` (vs `coagulation_fibrinolysis`).

VEGFR/multi-kinase inhibitors carry hypertension, haemorrhage, cardiotoxicity and
hand-foot syndrome. Proposing them for a chronic, non-malignant, non-progressive
post-viral syndrome is clinically indefensible whatever their z-score. **They
survive the topological filters and fail basic clinical plausibility**, which is
itself informative: the filters are necessary but nowhere near sufficient.

## 6. What this is worth

A defensible negative methodological finding, which is a real output:

> Network proximity to curated mechanism modules, as applied here, cannot
> discriminate therapeutic candidates for PASC. Its signal is dominated by
> annotation circularity and drug-target-space bias; its calibration is off by
> ~6×; a compound that failed in trial ranks in its top 6%; and its surviving
> hits are drugs no one would give for this indication.

The screen is retained in full, with every artefact flagged per row, so the
negative result is auditable. **No candidate is promoted from this track.**

Convergence with the hypothesis-driven track therefore cannot be assessed as the
brief intended: there is nothing credible here to converge *with*. Combined with
the structural blind spot recorded in `phase2_stack.md` §2.3 (biologics, and
hence the entire IgG-removal class, are invisible to the screen), the broad
screen has produced **no usable candidate for this disease**.
