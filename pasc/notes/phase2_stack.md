# Phase 2 — simulation stack

**Served model: `claude-opus-5`** (configured 5.6, downgraded by a false-positive
`bio` safeguard; user explicitly accepted Opus 5). Code here is deterministic and
testable; the *interpretation* is Opus 5 output.

## Provenance key
`[MEASURED]` read from a published file/API · `[DERIVED]` computed by us from
published data · `[MODEL]` output of a model we built.

---

## 2.1 Interactome  `[MEASURED]` → `[DERIVED]`
Source: STRING v12.5, *Homo sapiens* (9606). Build: `pasc/build_interactome.py`.
Model class: **none** — filter + relabel of a published edge list. No fitting.

| graph | genes | edges | mean degree |
|---|---|---|---|
| full-channel, combined_score ≥700 | 17,336 | 282,733 | 32.62 |
| physical-only, combined_score ≥700 | 13,996 | 145,498 | 20.79 |

- Physical edges are a strict subset of full-channel (100.0% containment) — a
  consistency check that passed.
- **3,340 genes exist only on non-physical evidence.** Their proximity scores are
  provisional.
- 189 genes dropped by the LCC filter on the full graph (408 on physical); these
  are silently unscoreable downstream, so the count is recorded rather than hidden.

**Stated assumptions.** (1) `combined_score` fuses text-mining, which encodes
"co-discussed in the literature" — in a disease as heavily published as COVID this
inflates apparent module cohesion. Hence the physical-only control: any hit
surviving only on the full graph is demoted as text-mining-dependent.
(2) Proximity metrics are defined unweighted, so a 700-score and a 999-score edge
are treated identically. (3) STRING degree correlates with publication count,
which is why **every** proximity statistic must be compared against a
degree-matched null, never a uniform one.

---

## 2.2 Bounded candidate space  `[MEASURED]` → `[DERIVED]`
Build: `pasc/define_candidate_space.py`.

A compound must have (a) a LINCS consensus signature, to be scoreable, and (b)
prior human exposure, per the project constraint. The screenable space is the
**intersection**, not either source alone:

- LINCS Phase I `trt_cp` with usable InChIKey: 20,350 → **20,307 distinct structures**
- ChEMBL `max_phase ≥ 1`: 16,784 → **12,785 with a standard InChIKey**
- strict InChIKey intersection: **1,445**  (skeleton-match upper bound 1,630;
  the 185 gap is salt/stereochemistry mismatch — we use the strict figure
  downstream and report the loose one as a bound, rather than taking the
  flattering number)
- minus 106 flagged `withdrawn_flag` → **N = 1,339 compounds**
  (918 approved · 134 phase 3 · 357 phase 2 · 36 phase 1)

**Space size `[DERIVED]`:** 1,339 singles × m subtypes, plus
C(1339,2) = **895,791** unordered pairs. With a placeholder m=4 that is
3,588,520 scored cells. m is NOT yet fixed — it comes from the stratification
layer — so subtype-multiplied figures are conditional.

**Pair assumption, flagged loudly.** Scoring pairs requires assuming combination
effects are derivable from single-agent signatures (e.g. additive in signature
space). LINCS contains almost no combination profiles, so this is essentially
**unvalidatable here**. Pair scores are hypothesis-generating only and must not
be reported at single-agent confidence.

---

## 2.3 ⚠ STRUCTURAL BLIND SPOT — the broad screen cannot see biologics

Of the 16,784 ChEMBL molecules that have reached humans, **3,999 have no
InChIKey**: 1,016 antibodies, 922 proteins, 194 oligonucleotides, 1,268
unknown-type. These have no small-molecule structure and **no LINCS signature**.

Consequence, which must be stated in the final writeup rather than buried:

> The broad screen is structurally incapable of nominating the intervention class
> that Phase 1 evidence most favours.

Phase 1's strongest causal evidence (IgG passive transfer, two independent
groups) points at **antigen-agnostic IgG removal**. Every compound that does that
— efgartigimod and other FcRn antagonists, rituximab and B-cell depletion, IVIG,
immunoadsorption — is a biologic or a procedure, and therefore sits entirely
outside the 1,339-compound screenable space.

So when the two tracks disagree about IgG-removal candidates, the disagreement is
**not evidential**. It is an artefact of the screen's coverage. A naive reading
("the broad screen didn't find it, so it's weak") would invert the actual
evidence. This is recorded here before any scores are computed, so it cannot be
rationalised afterwards.

Corollary: the broad screen's real job is not to adjudicate the leading
hypothesis. It is to surface small-molecule candidates the hypothesis-driven
track would never have proposed.

---

## 2.4 Still to build
- Differential expression on GSE226260 **GPL34284 only** (52 PASC vs 51
  Recovered; GPL24676 held back — 28 vs 8 subjects, repeated measures, ~8.3y age
  gap). No covariates are recorded on GPL34284, so **no adjustment is possible**;
  this caps achievable confidence regardless of method.
- Disease-module detection, seeded from the DE signature + curated PASC gene sets.
- Network proximity (`pasc/lib/netprox.py`, written by a subagent; 4 Guney et al.
  metrics + degree-matched null).
- LINCS signature reversal — requires the Level 5 matrix
  (`GSE92742_..._Level5_COMPZ.MODZ_n473647x12328.gctx.gz`, not yet downloaded).
  Note clue.io/Broad/GSEA hosts are BLOCKED in this environment; GEO is the route.
- Negative controls that MUST score poorly: nirmatrelvir (well-powered null,
  RECOVER-VITAL) and GPCR-autoantibody neutralisation (BC007, powered null).

---

## 2.5 Differential expression — result: NO SIGNATURE IS RECOVERABLE

Script: `pasc/differential_expression.py`. Cohort: GSE226260 / GPL34284.
Model class: per-gene Welch t-test on log2 CPM with DESeq2 median-of-ratios size
factors. Deliberately simple — at 37 subjects a negative-binomial GLM with
shrunken dispersions would yield more confident-looking p-values from the same
thin data.

Retained 98 samples / 37 subjects after excluding all 5 samples of `BI4305`
(conflicting labels; not reassigned by guesswork). 13,567 of 78,932 features
passed the expression filter. Size factors spanned 3.51×.

### The headline `[MODEL]`
| analysis | unit of observation | n | genes at FDR < 0.05 |
|---|---|---|---|
| A — naive | samples | 52 PASC vs 46 Rec | **53** |
| B — correct | subjects | 18 PASC vs 19 Rec | **0** |

**All 53 hits in A are artefacts of treating samples as independent subjects.**
Run deliberately as a paired demonstration, not as two candidate results.

### Residual signal — stated honestly, in both directions
Analysis B gives **324 genes at raw p<0.01 against 136 expected by chance**
(~2.4× enrichment). So this is *not* "nothing is there": some real signal
plausibly exists. It is simply too weak to survive multiple-testing correction
at n=37. Reporting it as "no difference" would be as wrong as reporting the 53.

### The top-ranked genes do not look immune-related
Top 15 by subject-level p, mapped via STRING aliases: **BAZ2B, KMT2C, SAP130,
NIPBL** (chromatin regulators), **DLGAP5** (mitotic spindle), **POC1A, RPGR**
(centriole/cilium), **GOLGB1** (Golgi), **DHX29**, **SLC5A6**, **C3orf62** —
and exactly one immune gene, **HLA-DMA**.

Chromatin regulators, cell-cycle and ciliary genes are the classic signature of
**cell-composition shift or batch effect** in bulk PBMC data, not of a coherent
immune program.

**What this does and does not establish.** It does NOT refute the submitters'
published claim of "proinflammatory and immune exhaustion pathways": our method
(subject-mean log-CPM t-test) differs from theirs, and at q≈0.29 none of these
genes is individually significant, so reading biology off their identity is
itself over-interpretation. What it does establish is that **no robust immune
signature survives a subject-level analysis of this cohort**, and that the
earlier cross-dataset "convergence on immune exhaustion" (§5 of the evidence
file) remains unsupported by re-analysis — exactly as flagged there.

### CONSEQUENCE FOR THE STACK — a planned component is being dropped
**LINCS signature reversal is not supportable on this data and will not be used
as a primary scoring method.** Signature reversal requires a disease signature;
reversing a signature with zero FDR-significant genes would produce rankings
driven by noise, dressed in the authority of a well-known method. Any shortlist
built that way would be exactly the "confident wrong shortlist" this project was
told to avoid.

**Revised plan.** Drug scoring proceeds via **network proximity to a curated
disease module** instead. Proximity does not need an expression signature; it
needs a disease *gene set*, which can be drawn from curated sources (Open
Targets, GWAS, literature-curated PASC genes) whose provenance is independent of
this 37-subject cohort. The LINCS Phase II matrix (5.37 GB, downloading) is
retained for a *secondary*, clearly-labelled check and in case a better dataset
is found — not as a primary ranker.

This is a reduction in scope relative to the Phase 2 brief, recorded as such
rather than quietly substituted.
