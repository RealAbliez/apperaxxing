# Phase 1 — Mechanism Evidence Review B

**Scope:** (1) reactivated herpesviruses, (2) gut microbiome / gut barrier, (3) dysautonomia,
(4) mitochondrial / metabolic dysfunction. Four mechanisms only.

**Out of scope here (covered by lead):** viral persistence incl. RECOVER-VITAL, autoantibodies
incl. BC007, microclots/fibrinaloid, subtype clustering instability.

**Session model (recorded for provenance):** `configured_model = claude-opus-5-6`,
`session_context.model = claude-opus-5`, `external_metadata.last_served_model = claude-opus-5`.
The brief required 5.6; this session was served Opus 5. Stated honestly per instruction.

**Labelling convention used throughout:**
- `[MEASURED]` — reported in a cited publication (primary or review as marked).
- `[INFERENCE]` — my own reasoning, not a reported result.
- `[PREPRINT]` / `[NON-PEER-REVIEWED]` — flagged where applicable.
- Evidence grade is stated explicitly per claim, not implied.

**Search provenance:** NCBI E-utilities (PubMed) queries run 2026-12-23;
ClinicalTrials.gov API v2 queries run 2026-12-23; two targeted web searches for trial readouts
not yet in PubMed. `recovercovid.org` is **not** in this session's allowed network domains, so
the RECOVER primary source page could not be fetched — RECOVER-AUTONOMIC ivabradine results below
rest on secondary non-peer-reviewed reporting of an ACC 2026 presentation and are flagged as such.
`clue.io` / `broadinstitute.org` blocked (not needed for this task).

---

## 1. Reactivated herpesviruses (EBV, HHV-6)

### 1.1 Strongest supporting evidence

| Study | Design | n | Key finding |
|---|---|---|---|
| Su et al., *Cell* 2022 (PMID 35216672) | **Prospective**, longitudinal multi-omic, samples at diagnosis + 2–3 mo + 6 mo | 309 patients, 457 matched controls | `[MEASURED]` EBV **viremia at the time of initial COVID-19 diagnosis** was one of four "PASC-anticipating risk factors" (with T2D, SARS-CoV-2 RNAemia, specific autoantibodies). This is the single most-cited prospective result. |
| Klein et al., *Nature* 2023 (PMID 37748514), MY-LC cohort | Cross-sectional, case–control, deep immune profiling | 273 (LC + convalescent + healthy) | `[MEASURED]` Higher antibody responses against non-SARS-CoV-2 pathogens in LC, **particularly EBV**; also lower cortisol. |
| Gold et al., *Pathogens* 2021 (PMID 34204243) | Cross-sectional survey + serology | 185 surveyed; 68 tested; primary comparison 30 LC vs 20 controls | `[MEASURED]` EBV reactivation markers (EA-D IgG or VCA IgM) in 66.7% of LC vs 10% of controls. **Earliest and most widely-quoted result; also the weakest design** (convenience sample, tiny control arm, no adjustment). |
| Peluso et al., *JCI* 2023 (PMID 36454631), LIINC cohort | Cross-sectional within prospective cohort, covariate-adjusted | 280 | `[MEASURED]` LC fatigue/neurocognitive symptoms at median 4 mo independently associated with serologic markers of recent EBV reactivation (EA-D IgG+, OR 2.12 for fatigue) and high EBNA IgG. |
| Butt et al., *Viruses* 2024 (PMID 39459911) | Prospective follow-up, multiplex serology, 20 mo | 96 | `[MEASURED]` High EBV antibody levels → >4-fold increased odds of fatigue during acute **and** follow-up; high CMV antibodies → >3-fold odds of concentration problems / taste loss; HSV-1/2 null. |
| Maguire et al., *Nature* 2026 (PMID 42557313), IMPACC | **Prospective, longitudinal multi-omic, largest to date** | 1,154 hospitalised | `[MEASURED]` Significant Herpesviridae **and** Anelloviridae reactivation during acute COVID, severity-correlated, persisting into convalescence, occurring in immunocompetent people. Authors explicitly state causation is **not** established. |
| Laxton et al., *EBioMedicine* 2026 (PMID 42945894), Yale/Mount Sinai | Cross-sectional case–control, age/sex-matched, multiplex qPCR, 6 saliva timepoints × 2 days | 45 LC vs 45 controls | `[MEASURED]` Within LC, salivary **HHV-6** DNA positively correlated with aggregated LC propensity score (r = 0.24, 95% CI 0.02–0.44, adj. p = 0.030), anxiety and depression scores. |
| Al-Aly-adjacent / Vojdani-school papers (PMIDs 39158051, 38571295) | Cross-sectional, single group | ~60–120 | `[MEASURED]` HHV-6 reactivation markers associated with anti-tight-junction and anti-neuronal autoreactivity, affective symptoms. **Caveat:** these come predominantly from one author group (Maes/Vojdani), are not independently replicated, and use non-standard assays. |
| Vilibic-Cavlek / Chen et al., *Cell Rep* 2025 (PMID 40540397) | Cohort + host genetics | "large cohort" (n not in abstract) | `[MEASURED]` Recent EBV reactivation more frequent in carriers of risk genotypes at **IL1RN, IL1A, IL1B**, with elevated IL-1Ra/IL-1β ratio and higher latent EBV load; anti-VCA IgA associated with objective long-term pulmonary dysfunction in LC. |

### 1.2 Strongest contradicting evidence

- `[MEASURED]` **IMPACC, *Nature* 2026 (n=1,154, prospective)** — the largest and best-powered
  study — reports the long-COVID association with **Anelloviridae**, not with herpesviruses.
  Herpesvirus reactivation tracked *acute severity*. `[INFERENCE]` This is the most damaging single
  datum for the "EBV drives PASC" framing: the best-powered prospective dataset localises the
  herpesvirus signal to the acute phase and finds a different virus family in the chronic phase.
- `[MEASURED]` **Laxton/Iwasaki, *EBioMedicine* 2026** — *no significant difference* in salivary
  EBV or HHV-6 DNA between LC cases and matched controls, and no difference in salivary cortisol,
  testosterone or oestradiol. Only a weak **within-case** correlation for HHV-6 survived
  adjustment. The authors themselves note EBV showed no LC relationship in this compartment.
- `[MEASURED]` **Peluso, *JCI* 2023** — association was with *serology* (EA-D IgG, EBNA IgG),
  **not with ongoing EBV viremia**. `[INFERENCE]` Serologic EA-D/EBNA levels are poor proxies
  for active replication and are plausibly downstream of generic B-cell/immune perturbation, so
  the serology-only signal is compatible with EBV being a bystander marker rather than a driver.
- `[MEASURED]` Peluso also found prior **CMV** seropositivity was *protective* against
  neurocognitive LC (OR 0.52) — i.e. herpesvirus exposure is not uniformly harmful; a simple
  "latent herpesvirus burden → PASC" model does not fit.
- `[MEASURED]` Chen et al., *Immunol Lett* 2026 (PMID 40915391): B-cell dysregulation during
  acute COVID is **transient**. `[INFERENCE]` Weakens the "persistent B-cell defect allows chronic
  EBV escape" mechanism.

### 1.3 Replication verdict

**Partially replicated, but the replication is of a weak construct.** The *serologic* association
(EA-D IgG / high EBNA / high anti-VCA) replicates across at least four independent cohorts
(Gold 2021 US, Peluso 2023 US, Butt 2024 Germany, Chen 2025 *Cell Rep*). The *virological*
association (detectable DNA/viremia in the chronic phase) does **not** replicate: positive in
Su 2022 (acute timepoint only), negative in Peluso 2023 (viremia), negative in Laxton 2026
(saliva), and in IMPACC 2026 the chronic-phase signal belongs to anelloviruses.

**Prospective vs cross-sectional:** only Su 2022 (n=309) and IMPACC 2026 (n=1,154) measure
herpesvirus status *before* PASC is established. Su is positive at the acute timepoint;
IMPACC does not support a chronic herpesvirus–LC link. Everything else is cross-sectional.
Blinding of outcome assessment is essentially absent across the literature — symptoms are
self-reported and assay results are not reported as blinded to case status in any of the
studies above.

**Contested, not consensus.** Consensus: herpesvirus reactivation genuinely occurs during acute
COVID, including in immunocompetent people (IMPACC, high confidence). Contested: whether it
drives persisting symptoms.

### 1.4 Intervention data

| Trial | Status | Design | Result |
|---|---|---|---|
| **NCT06316843** (IMC-2: valacyclovir + celecoxib), Bateman Horne Center | **COMPLETED** 2024-10-31; **no results posted on ClinicalTrials.gov**; no peer-reviewed publication located | Phase 2, randomised, **quadruple-masked**, 3-arm (low-dose VACV 750 mg + celecoxib 200 mg bid; high-dose VACV 1500 mg + celecoxib 200 mg bid; placebo), 12 wk, n=59 actual (~14–15/arm) | `[NON-PEER-REVIEWED]` Per sponsor/news reporting: did **not** reach statistical significance on the primary endpoint (PROMIS Fatigue 7a mean change to wk 12); described only as "clinically meaningful" improvement. High-dose arm had more GI adverse events. **Treat as a negative/underpowered trial.** |
| **NCT07597902** "SHIELD" (valacyclovir + celecoxib + nirmatrelvir/ritonavir), PridCor | RECRUITING | Phase 2, randomised, double-blind, placebo-controlled, n≈150 | No results. |
| Pridgen & Putrino, *Front Immunol* 2026 (doi 10.3389/fimmu.2025.1698271) | Published | **Open-label case series**, 27 approached / 24 completed, no control arm | `[MEASURED]` Reported improvement. `[INFERENCE]` Uncontrolled open-label series in a condition with large placebo and natural-recovery effects — essentially uninformative about efficacy. |
| Montoya et al., *J Med Virol* 2013 (PMID 23959519) — **valganciclovir in ME/CFS, not PASC** | Published | Double-blind, placebo-controlled, 2:1, 6 mo, n=30 (selected for high HHV-6 + EBV IgG) | `[MEASURED]` **Missed** the main MFI-20 endpoint (not significant). Positive on *trajectory* analyses of MFI-20 mental-fatigue subscore (p=0.039), FSS (p=0.006), cognitive function (p=0.025); responders 7.4× more likely in VGCV arm. Viral IgG titres **did not differ between arms** — i.e. no evidence the drug acted via viral suppression. |
| ClinicalTrials.gov search for `valganciclovir` in long COVID / post-acute COVID-19 syndrome | **Zero trials** | — | No interventional test of a drug with real anti-HHV-6 activity in PASC exists. |

### 1.5 Druggable targets implied, and compounds already in humans

| Target | Compound(s) in humans | Engagement | Prior failures / safety |
|---|---|---|---|
| Herpesvirus DNA polymerase (EBV BALF5; HHV-6 U38) | **Valacyclovir / aciclovir** | Weak. `[INFERENCE]` Aciclovir-class prodrugs require phosphorylation by an HSV-type viral thymidine kinase. **HHV-6 does not encode one** — ganciclovir is activated by the HHV-6 **U69 protein kinase** (a CMV UL97 homologue) `[MEASURED]`, PMIDs 12966551, 11602788. So valacyclovir has little expected anti-HHV-6 activity and only modest anti-EBV-lytic activity, and **no** activity against latency in either virus. | NCT06316843 effectively negative. Valacyclovir safety: crystal nephropathy / AKI, and TTP-HUS at high doses in immunocompromised patients. |
| Same, via U69/UL97-dependent activation | **Valganciclovir / ganciclovir**, **foscarnet**, **cidofovir** | Genuine anti-HHV-6 activity, but modest in vitro (`[MEASURED]`, review-level: foscarnet HHV-6A EC50 ≈ 23 µM, HHV-6B ≈ 50 µM). | Montoya 2013 missed its primary endpoint in ME/CFS. **Serious safety:** valganciclovir causes myelosuppression/neutropenia, is teratogenic and a presumed carcinogen, and requires haematology and renal monitoring. Foscarnet: nephrotoxicity, electrolyte derangement. Cidofovir: dose-limiting nephrotoxicity. `[INFERENCE]` The risk/benefit for a chronic, non-life-threatening indication is poor and would be hard to justify in a repurposing shortlist without a strong stratifying biomarker. |
| **COX-2** (the celecoxib half of IMC-2) | **Celecoxib** | Direct, well-characterised. | `[INFERENCE]` Note the collision with the lead's microclot/hypercoagulability workstream: celecoxib carries a class CV thrombotic warning, plus GI and renal risk; the high-dose IMC-2 arm had excess GI AEs. |
| **IL-1 axis** (IL1A / IL1B / IL1RN; IL-1Ra:IL-1β ratio) — the one *host* target with genetic support | **Anakinra** (IL-1Ra), **canakinumab** (anti-IL-1β), **rilonacept** | Direct and clinically validated in other indications. | `[MEASURED]` Genetic association with EBV reactivation in LC (*Cell Rep* 2025, PMID 40540397); `[MEASURED]` IL-1 pathway dysregulation but **no discrete circulating biomarker signature** in LC (*Front Immunol* 2026, PMID 42973492). `[INFERENCE]` Most interesting target in this mechanism because it is host-side and tractable; but no IL-1-directed trial in PASC was found on ClinicalTrials.gov. Safety: serious infection risk, neutropenia, injection-site reactions. |

**Overall verdict for mechanism 1:** `[INFERENCE]` **Weak-to-moderate and deteriorating.** The
serologic association replicates; the virological association does not, and the two best-powered
prospective datasets (Su 2022, IMPACC 2026) point the herpesvirus signal at the *acute* phase.
The only completed interventional test used a drug combination that is pharmacologically
near-inert against HHV-6, and it missed its primary endpoint.

---

## 2. Gut microbiome / gut barrier

### 2.1 Strongest supporting evidence

| Study | Design | n | Key finding |
|---|---|---|---|
| Liu et al., *Gut* 2022 (PMID 35082169) | **Prospective**, serial faecal sampling (admission → 6 mo), **shotgun metagenomics** (258 samples) | 106 patients + 68 non-COVID controls | `[MEASURED]` Gut microbiome composition *at admission* associated with later PACS. PACS characterised by ↑ *Ruminococcus gnavus*, ↑ *Bacteroides vulgatus*, ↓ *Faecalibacterium prausnitzii*. Non-PACS patients' microbiomes recovered to control-like by 6 mo. Butyrate producers showed the largest inverse correlations. |
| Zhang et al., *BMC Med* 2023 (PMID 37468867) | Cross-sectional, paired upper/lower GI sampling + serum metabolomics | not in abstract | `[MEASURED]` GI long-COVID symptoms related to ectopic colonisation by specific bacteria translocating between upper and lower alimentary tract. |
| Augustin et al., *Mucosal Immunol* 2026 (PMID 41794369) | **Prospective, observational, cross-sectional case–control with terminal-ileum biopsies** at 15–22 mo | 43 (20 PCS+ / 23 PCS−) | `[MEASURED]` PCS+ showed ↑ mast cell activity, **↑ zonulin** (compromised barrier), ↑ SARS-CoV-2 nucleocapsid in terminal ileum, pDC expansion, altered NK subsets, ↑ MMP-9. **Tissue-level, not inferred from plasma** — the strongest barrier-dysfunction evidence in this mechanism. |
| Haran et al., *JCI Insight* 2021 (PMID 34403368) | Cohort, **oral** microbiome | not in abstract | `[MEASURED]` Inflammation-type oral dysbiosis associated with symptom duration and long COVID. |
| Wong et al., *Cell* 2023 (PMID 37848036) — **serotonin hypothesis** | Multi-cohort human sampling + mouse mechanistic work | LC + viremia + control/contrast groups | `[MEASURED]` Claims PASC associated with serotonin reduction via (i) reduced intestinal tryptophan absorption, (ii) platelet hyperactivation/thrombocytopenia impairing 5-HT storage, (iii) ↑ MAO turnover; peripheral 5-HT reduction → impaired vagal signalling → hippocampal/memory deficits. **See 2.2 — the human measurements are formally contested.** |

### 2.2 Strongest contradicting evidence

- **The serotonin paper's central human measurement is disputed in print.**
  `[MEASURED]` Anderson, Cook, Blakely, Sutcliffe & Veenstra-VanderWeele, *J Inflamm Res* 2024
  (PMID 38628604) — five serotonin-transporter/5-HT-assay specialists state that the
  centrifugation protocol reported by Wong et al. would yield plasma >95% platelet-depleted, so
  the reported plasma 5-HT means (1.2 µM and 2.4 µM) are "at least 30 to 60 times too high and
  should be disregarded", as should all group comparisons; they also note the two control groups
  disagree with each other, and that **no data are shown that SSRIs restore circulating serotonin**
  (SSRIs would be expected to *deplete* platelet 5-HT by blocking SERT). They further note that
  given hyperaggregability in LC, *lower* platelet serotonin might be protective — i.e. the sign of
  the hypothesis may be inverted. `[INFERENCE]` This is a methodological, not interpretive,
  objection, and it has not been rebutted with corrected data as far as my search reached. The
  human arm of the serotonin hypothesis should be treated as **unreliable**, independent of the
  (separate) mouse data.
- `[MEASURED]` **Fluvoxamine did not prevent long COVID** in COVID-OUT (Lancet Infect Dis 2023,
  PMID 37302406): HR 1.36 (95% CI 0.78–2.34) vs placebo — point estimate in the *harmful*
  direction. `[INFERENCE]` If reduced peripheral serotonin during/after acute infection were
  causal, an SSRI given during acute infection should have reduced PASC incidence; it did not.
- **Confounding is structurally severe and largely unaddressed.** `[MEASURED]` Liu *Gut* 2022
  enrolled hospitalised patients across a severity spectrum, with 76% PACS at 6 months, and the
  symptom–taxon correlations named *nosocomial* organisms (*Clostridium innocuum*,
  *Actinomyces naeslundii*) and "opportunistic gut pathogens". `[MEASURED]` A companion literature
  shows antibiotics and probiotics themselves reshape the COVID gut resistome
  (*Gut Microbes* 2022, PMID 36201636). `[INFERENCE]` A signature built from hospitalised patients
  whose discriminating taxa are hospital-associated organisms is, on its face, confounded by
  antibiotic exposure, hospitalisation and acute severity — the three things that also predict
  PASC. None of the studies I read reported adjustment for diet, PPI use, or antibiotic course
  as a primary analysis.
- **Platform heterogeneity.** `[MEASURED]` Crude PubMed index counts (2026-12-23): 301 records for
  long COVID/post-COVID + gut microbiota; 35 also mention 16S; 38 also mention shotgun/metagenomic.
  `[INFERENCE]` These counts include reviews and are not a curated proportion, so I will not claim
  a precise 16S:shotgun split. What *is* fair to say: the landmark prospective study (Liu 2022)
  used shotgun metagenomics, but a large share of the supporting literature is 16S-based,
  genus-level, and therefore cannot resolve the strain- and pathway-level claims (butyrate
  production, menaquinol pathways) on which the mechanism's drug rationale depends.
- `[MEASURED]` The *Cell* serotonin paper and much of the barrier literature rely on **plasma**
  markers (zonulin, LPS-binding protein). Commercial zonulin ELISAs are known to cross-react; the
  *Mucosal Immunol* 2026 ileal-biopsy study is the exception that measures at tissue level.
  `[INFERENCE]` Plasma-only barrier claims should be discounted relative to tissue claims.

### 2.3 Replication verdict

**Dysbiosis itself: replicated in direction, not in specifics.** Multiple independent cohorts
(Hong Kong, Germany/Austria, US, China) find *a* compositional difference, but the discriminating
taxa differ between studies and no single taxon or pathway has been independently confirmed as
PASC-specific. **Gut-barrier compromise: supported at tissue level in one small study (n=43) and
not independently replicated.** **Serotonin depletion: one study, methodologically contested,
plus a negative prevention trial of the implied drug class — not replicated.**

### 2.4 Intervention data — this mechanism has the most trial data of the four

| Trial | Design | n | Result |
|---|---|---|---|
| **SIM01 synbiotic**, Lau/Ng et al., *Lancet Infect Dis* 2024 (PMID 38071990), NCT04950803 | **Randomised, double-blind, placebo-controlled**, 6 mo, single tertiary centre (Hong Kong) | **463** (232/231) | `[MEASURED]` **Positive**: alleviation at 6 mo of fatigue (OR 2.27, 1.52–3.40, p=0.0001), memory loss (1.97), concentration difficulty (2.64), GI upset (2.00), general unwellness (2.36). AEs comparable (10% vs 11%). **The single largest positive RCT in any PASC mechanism.** **Caveats `[INFERENCE]`:** single-centre; all endpoints are subjective items on a 14-item interviewer-administered questionnaire with many comparisons; the investigator group developed SIM01 and has commercial microbiome interests (Microbiota I-Center / GenieBiome); not replicated outside Hong Kong. |
| **FMT for post-COVID insomnia**, Lau et al., *Clin Gastroenterol Hepatol* 2024 (PMID 38908733), NCT05556733 | **Non-randomised, open-label**, 12 wk | 60 (30/30) | `[MEASURED]` Insomnia remission 37.9% vs 10.0% (p=0.018); within-group improvements in ISI, PSQI, GAD-7, ESS, cortisol. No serious AEs. `[INFERENCE]` Open-label + non-randomised + subjective sleep endpoints = high risk of bias; this is hypothesis-generating only. |
| **WHO/probiotic prevention**, NCT05080244 | Completed, n=618, placebo-controlled | 618 | No results located in PubMed or on ClinicalTrials.gov. |
| **VSL#3 (DELong#3)**, *Br J Biomed Sci* 2026 (PMID 42577968), NCT05874089 | Randomised, placebo-controlled | 96 planned | `[MEASURED]` Reported improvement in fatigue. Small, single-centre. |
| **STOP-FATIGUE synbiotic**, *Eur J Nutr* 2024 (PMID 39592468) | Randomised, placebo-controlled, 3 mo, with brain/muscle MRS | not in abstract | `[MEASURED]` Mixed patient-reported outcomes. |
| *L. paracasei* PS23, NCT05813899 | **TERMINATED** | 39 of target | `[MEASURED]` Why stopped: "The COVID-19 epidemic was calming down and not many people were suffering from the post COVID 19 syndrome" — i.e. recruitment failure, not futility. A separate pilot (*Sci Rep* 2026, PMID 41663412) reported it. |
| Beetroot juice, *Clin Nutr* 2024 (PMID 39571342) | Pilot RCT | 31 | `[MEASURED]` **Negative on function**: improved gut microbiota and inflammation markers but "failed to improve functional outcomes". `[INFERENCE]` A clean demonstration that moving the microbiome does not necessarily move the patient. |
| **Fluvoxamine** (serotonin-hypothesis-implied), REVIVE, *Ann Intern Med* 2026 (PMID 41911553), NCT06128967 | **Randomised, placebo-controlled, adaptive**, Brazil, multicentre | **399** (fluvoxamine 150 / metformin 111 / placebo 138) | `[MEASURED]` Fluvoxamine 100 mg bid **reduced FSS** vs placebo at day 60 (mean difference −0.43, 95% CrI −0.80 to −0.07), sustained at day 90 (−0.58, −0.98 to −0.16); improved QoL; AEs 20.0% vs placebo 29.7%. `[INFERENCE]` Effect size is small (FSS is a 1–7 scale; −0.43 is below most anchor-based MCIDs of ~0.5–1.0) and the drug is a potent sigma-1 agonist and anti-inflammatory as well as an SSRI, so this does **not** cleanly validate the serotonin mechanism — and COVID-OUT's negative prevention result cuts the other way. |

### 2.5 Druggable targets implied, and compounds already in humans

| Target | Compound(s) | Engagement | Failures / safety |
|---|---|---|---|
| Community composition (butyrate producers; *F. prausnitzii*, *Bifidobacterium*) | **SIM01**, **VSL#3**, defined synbiotics, **FMT** | Indirect — these shift composition rather than engage a molecular target. | FMT carries a real transmission hazard (FDA safety alerts following multidrug-resistant organism bacteraemia and deaths in 2019); the PASC FMT study was open-label. `[INFERENCE]` A "target" that is a community rather than a protein is hard to score in a network-proximity pipeline — flag this for the Phase 2 modelling layer. |
| **Zonulin / tight junction (claudin, occludin; PAR2–zonulin axis)** | **Larazotide acetate** (AT-1001) | Direct zonulin-pathway antagonist. | `[MEASURED]` Larazotide **failed its Phase 3** in coeliac disease (CeDLara; trial discontinued for futility at interim) — a documented prior failure of this exact target. No PASC trial. Safety was benign. |
| **TLR4 / LPS signalling** | **Eritoran** (TAK-242 preclinical only) | Direct TLR4 antagonist. | `[MEASURED]` Eritoran **failed Phase 3 in severe sepsis** (ACCESS trial) — another documented target failure. Not in current clinical supply. |
| **SERT (5-HTT)** | **Fluvoxamine**, other SSRIs | Direct. | Positive in REVIVE for fatigue (small effect); **negative** for PASC prevention in COVID-OUT. Safety: fluvoxamine is a **strong CYP1A2 and CYP2C19 inhibitor** → substantial DDI burden; QT prolongation; serotonin syndrome risk; discontinuation syndrome. `[INFERENCE]` Mechanism attribution is confounded by sigma-1 agonism. |
| **MAO-A** (the "↑ serotonin turnover" limb) | Moclobemide, selegiline | Direct. | No PASC trial. `[INFERENCE]` Dietary tyramine restriction and DDI burden make MAO inhibition a poor repurposing candidate for a large outpatient population. |
| **Mast cells** (↑ activity in PCS+ ileum) | **Ketotifen**, **cromolyn**, H1/H2 antihistamines, **omalizumab** | Direct, widely used. | `[INFERENCE]` No adequately controlled PASC trial of mast-cell stabilisers was found. Benign safety. This is a cheap, low-risk, under-tested lead arising from the *Mucosal Immunol* 2026 biopsy data. |

**Overall verdict for mechanism 2:** `[INFERENCE]` **Moderate for "a dysbiosis exists", weak for
any specific causal taxon or pathway, and weak-but-not-dead for gut barrier.** Uniquely among the
four mechanisms, it has a large positive double-blind RCT (SIM01, n=463) — but single-centre,
conflicted, subjective-endpoint, and unreplicated. The serotonin sub-hypothesis should be treated
as **contested-to-unreliable** on the basis of a published methodological rebuttal plus a negative
prevention trial.

---

## 3. Dysautonomia / autonomic dysfunction

### 3.1 Strongest supporting evidence

| Study | Design | n | Key finding |
|---|---|---|---|
| Hira / Fedorowski et al., *Circ Arrhythm Electrophysiol* 2025 (PMID 41025260) | **Prospective**, well-characterised, objective testing (48-h ECG, head-up tilt, active stand) | **467** non-hospitalised, highly symptomatic (sick leave ≥50%) | `[MEASURED]` **31% (143/467) met POTS criteria** at median 12 mo. POTS patients younger (40 vs 44 vs 47 y), 91% female, lower physical activity, higher HR during 6MWT, shorter 6MWT distance. **Best-designed prevalence estimate in the field.** |
| LISTEN study, *JACC Adv* 2025 (PMID 40883051) | Cross-sectional, **self-reported** | not in abstract | `[MEASURED]` Characterises LC POTS; `[INFERENCE]` self-report only, so weaker. |
| Oaklander-school / Aalborg: Gentile? et al., *Pain* 2024 (PMID 38723183) | **Case–control with skin biopsy + quantitative sensory testing** | 26 painful LC, 33 painless LC, 30 asymptomatic post-COVID controls (from 100 screened) | `[MEASURED]` **12/26 (≈50%)** of painful LC had skin-biopsy and/or QST abnormalities compatible with small-fibre neuropathy. Demographic/clinical variables did **not** differ across SFN, painless-LC and control groups. |
| Abrams et al., *Muscle Nerve* 2022 (PMID 34766365) | Case series | small | `[MEASURED]` SFN after SARS-CoV-2. |
| Oliveira-Maul? et al., *Front Cardiovasc Med* 2026 (PMID 42524295) | Cross-sectional, beat-to-beat baroreflex analysis | not in abstract | `[MEASURED]` Significantly lower baroreflex sensitivity during orthostasis vs healthy controls; lower BRS tracked with higher BP, higher HR and lower HRV. |
| *PLoS One* 2026 (PMID 41576003) | Cross-sectional comparison | not in abstract | `[MEASURED]` Shared autonomic phenotype between LC and ME/CFS. |
| *Biology (Basel)* 2025 (PMID 41514842) | Cross-sectional | not in abstract | `[MEASURED]` LC with orthostatic intolerance: **reduced HRV but preserved physiological response to active standing**. `[INFERENCE]` Note the internal tension — the response to the orthostatic challenge itself was normal. |

### 3.2 Strongest contradicting evidence

- **The decisive datum: symptom burden does not track POTS status.** `[MEASURED]` In the
  best-designed cohort (Fedorowski, n=467), "distribution of symptoms showed **no significant
  differences** between the groups" — POTS vs non-POTS vs the remainder. `[INFERENCE]` If
  autonomic dysfunction were the primary driver of LC symptoms, the third of patients who meet
  objective POTS criteria should be symptomatically distinguishable from the two-thirds who do not.
  They are not. The same study found POTS patients had *lower physical activity* — which is exactly
  what a deconditioning-mediated account predicts, and the cross-sectional design cannot order the
  two.
- **The strongest pharmacological refutation: RECOVER-AUTONOMIC ivabradine.**
  `[MEASURED, trial registry]` NCT06305780 / NCT06305806, Phase 2, randomised, placebo-controlled,
  **COMPLETED 2025-07-09**, n=381 across appendices (ivabradine appendix n=181, median age 39,
  85% female, 3 months). `[NON-PEER-REVIEWED]` Results presented at ACC, 28 March 2026 and reported
  secondarily: ivabradine **lowered heart rate versus placebo but did not improve POTS symptoms**.
  Full publication pending; the primary source (recovercovid.org) is outside this session's allowed
  domains so this rests on secondary reporting. `[INFERENCE]` This is the cleanest available
  dissociation in the whole PASC literature: the mechanism's most direct physiological target was
  engaged, the physiology moved, and the patients did not. It argues that orthostatic tachycardia
  is a *correlate* rather than the proximate cause of symptom burden.
- `[MEASURED]` Durstenfeld et al., *JAMA Netw Open* 2022 (PMID 36223120), 38 CPET studies /
  2,160 individuals: "**Deconditioning** and peripheral limitations (abnormal oxygen extraction)
  were common", pooled peak V̇O₂ deficit −4.9 mL/kg/min (95% CI −6.4 to −3.4) but graded
  **low certainty**, with explicit warnings of small samples, selection bias, confounding and
  heterogeneity. The authors do not exclude deconditioning as the dominant explanation.
- `[MEASURED]` Small-fibre neuropathy is present in only ~50% of *painful* LC and the SFN subgroup
  was demographically and clinically indistinguishable from painless LC and from asymptomatic
  post-COVID controls (*Pain* 2024). `[INFERENCE]` SFN therefore cannot be the general mechanism;
  at most it is a sub-phenotype marker in the painful subgroup.
- `[MEASURED]` *Nat Cardiovasc Res* 2022 (PMID 37303827): POTS diagnoses were elevated after
  **both** SARS-CoV-2 infection **and** vaccination, and the authors frame the risks as *apparent*
  — `[INFERENCE]` consistent with substantial ascertainment/diagnostic-attention bias inflating
  post-COVID POTS incidence estimates.
- `[MEASURED]` HRV findings are inconsistent: a systematic review of HRV applicability in long-term
  COVID (*J Electrocardiol* 2024, PMID 38103537) and multiple cross-sectional studies
  (PMIDs 39994668, 38123689, 36614901, 38827576) report divergent directions and magnitudes.
  `[INFERENCE]` HRV is highly sensitive to fitness, sleep, posture, breathing rate, medication,
  BMI and time of day — none consistently controlled across these studies — so HRV should be
  treated as a near-uninformative biomarker here.

### 3.3 Replication verdict

**POTS occurrence after COVID: well replicated and objectively measured** (tilt-table confirmed,
~31% in a highly symptomatic non-hospitalised cohort of 467). **POTS as the *driver* of PASC
symptoms: refuted-to-unsupported** — symptoms do not differ by POTS status, and the targeted
drug trial was negative. **Primary vs downstream: unresolved, with the balance of evidence
tilting toward downstream.** No study I found establishes temporal precedence of autonomic
abnormality over symptom onset, and no study randomised patients to a deconditioning control
(e.g. matched bed-rest or deconditioned non-COVID controls) — which `[INFERENCE]` is the single
missing experiment that would settle it.

### 3.4 Intervention data

| Trial | Status | Design | Result |
|---|---|---|---|
| **RECOVER-AUTONOMIC, ivabradine appendix** (NCT06305806) | **COMPLETED** | Phase 2, randomised, placebo-controlled, 3 mo, n=181 | `[NON-PEER-REVIEWED, ACC 2026]` **Negative** on POTS symptoms; HR lowered. |
| **RECOVER-AUTONOMIC, IVIG appendix** (within NCT06305780, total n=381) | **COMPLETED** 2025-07-09 | Phase 2, randomised, placebo-controlled | **Results not located.** No publication, no registry results, and the RECOVER site is network-blocked for this session. `[INFERENCE]` This is the most important outstanding readout for this mechanism — flag as a known unknown rather than assuming either direction. |
| **LIFT** (NCT06366724) — pyridostigmine vs low-dose naltrexone vs placebo | RECRUITING | Phase 2, n=160 | No results. |
| NCT05481177, ivabradine for LC-POTS | UNKNOWN status | Phase 4, n=250 | No results. |
| Ivabradine in POTS meta-analysis, *J Cardiovasc Pharmacol* 2026 (PMID 42411507) | Published | Systematic review/meta-analysis pre- and post-COVID | `[MEASURED]` Exists; `[INFERENCE]` pooled from largely open-label/observational data and predates the RECOVER readout, so it should not be weighted above the RCT. |
| **HEARTLOC** (PMIDs 36410797, 38298551) — HRV biofeedback | Published | **Feasibility** study only, unblinded | `[MEASURED]` Feasible. `[INFERENCE]` No efficacy inference possible. |
| IVIG for post-COVID SFN, *Neurol Neuroimmunol Neuroinflamm* 2024 (PMID 38630952) | Published | **Retrospective chart review**, unblinded, non-randomised | `[MEASURED]` 9/9 IVIG-treated improved vs 3/7 untreated (p=0.02); n=16 total; authors grade it **Class III**. `[INFERENCE]` Treatment allocation was by clinician judgement — confounding by indication is unavoidable. |
| **Midodrine** | **Zero** trials found in long COVID on ClinicalTrials.gov | — | — |

### 3.5 Druggable targets implied, and compounds already in humans

| Target | Compound(s) | Engagement | Failures / safety |
|---|---|---|---|
| **HCN4 / I_f ("funny current")** in the sinoatrial node | **Ivabradine** | Direct, confirmed in-trial (HR fell). | **Negative Phase 2 in LC-POTS** (RECOVER-AUTONOMIC). Safety: bradycardia, **increased atrial fibrillation**, luminous phosphenes, fetotoxicity; the SIGNIFY trial found *increased* CV events in the symptomatic-angina subgroup. `[INFERENCE]` Should be scored as a **tested-and-failed** target, not a candidate. |
| **Acetylcholinesterase** (ganglionic cholinergic transmission) | **Pyridostigmine** | Direct. | Under test in LIFT; no completed PASC RCT. Safety: cholinergic AEs (cramps, diarrhoea, bronchorrhoea), bradycardia. |
| **β1-adrenoceptor** | Propranolol, bisoprolol, metoprolol | Direct. | `[INFERENCE]` Widely used off-label in LC-POTS with **no** controlled PASC evidence found. Safety: fatigue and exercise intolerance are themselves β-blocker effects — a direct conflict with the primary symptom being treated. |
| **α1-adrenoceptor** (venoconstriction, the hypovolaemia/preload-failure limb) | **Midodrine**, **droxidopa** | Direct. | No PASC trial exists. Safety: supine hypertension, scalp paraesthesia. |
| **Mineralocorticoid receptor / volume expansion** | **Fludrocortisone**, oral/IV saline | Direct. | No PASC RCT. `[INFERENCE]` The hypovolaemia hypothesis is explicitly the *alternative* to a primary neural lesion; a fludrocortisone-vs-placebo trial would help discriminate and has not been run. |
| **Autoantibodies against adrenergic/muscarinic receptors** (overlaps the lead's workstream) | **IVIG**, immunoadsorption (NCT07316127, Phase 2, n=70, active) | Indirect/polyclonal. | RECOVER-AUTONOMIC IVIG arm **unreported**. Safety: IVIG thrombosis, aseptic meningitis, AKI, haemolysis, high cost, supply constraints. |
| **Nav1.7 / TRPV1 / small-fibre nociceptive targets** | Capsaicin patch, pregabalin, duloxetine | Symptomatic only. | `[INFERENCE]` These treat the symptom, not the mechanism; no disease-modifying rationale. |

**Overall verdict for mechanism 3:** `[INFERENCE]` **The phenomenon is real and objectively
measurable; its claim to be a *primary* mechanism is the weakest of the four.** The best cohort
shows POTS status does not segregate symptoms, and the best trial shows that correcting the
tachycardia does not correct the patient. Treat as a **stratification variable / downstream
phenotype**, not a therapeutic target, unless the unreported IVIG arm changes the picture.

---

## 4. Mitochondrial / metabolic dysfunction

### 4.1 Strongest supporting evidence — separating tissue/CPET from plasma

**Measured in muscle tissue:**

| Study | Design | n | Key finding |
|---|---|---|---|
| **Appelman et al., *Nat Commun* 2024 (PMID 38177128)** | **Longitudinal case–control with pre/post muscle biopsy around an induced post-exertional-malaise episode** | 25 LC vs 21 controls (per published cohort) | `[MEASURED]` Altered skeletal muscle structure associated with lower exercise capacity; local **and** systemic metabolic disturbances; **severe exercise-induced myopathy**; tissue infiltration of **amyloid-containing deposits**; all **worsening after PEM induction**. **The single strongest tissue-level result in this mechanism, and one of the best-designed studies in the whole PASC field** — it has a within-subject pre/post exertion design, so each patient is their own control for the PEM effect. |

**Measured by invasive CPET (haemodynamics + gas exchange):**

| Study | Design | n | Key finding |
|---|---|---|---|
| Singh et al., *Chest* 2022 (PMID 34389297) | **Invasive CPET** (right-heart catheter + arterial line), age/sex-matched controls | **10 vs 10** | `[MEASURED]` Peak V̇O₂ 70±11% predicted vs 131±45% (p<0.0001); **impaired systemic O₂ extraction** (Ca-vO₂/CaO₂ 0.49±0.1 vs 0.78±0.1, p<0.0001) **despite preserved peak cardiac index** (7.8±3.1 vs 8.4±2.3 L/min, p>0.05); ventilatory inefficiency (V̇E/V̇CO₂ slope 35±5 vs 27±5, p=0.01) without increased dead space. Interpretation: **peripheral, not central cardiac, limitation.** |
| *Physiol Rep* 2025 (PMID 40892700) | Comparative physiology | not in abstract | `[MEASURED]` LC and ME/CFS share similar pathophysiologic mechanisms of exercise limitation. `[INFERENCE]` Supports convergence but is not an independent replication of the invasive measurements. |

**Inferred from plasma metabolomics / circulating markers (weaker tier):**

- `[MEASURED]` *Infect Dis Rep* 2026 (PMID 42346057): cellular metabolic signatures of long COVID.
- `[MEASURED]` *Nucleosides Nucleotides Nucleic Acids* 2026 (PMID 41944489): post-COVID increase in
  the NAD⁺ catabolites **Met2PY** and **Met4PY**, associated with inflammatory and endothelial
  activation markers. `[INFERENCE]` Elevated terminal NAD⁺ catabolites are consistent with
  *increased NAD⁺ turnover* but do **not** demonstrate NAD⁺ depletion; the two are easily conflated.
- `[MEASURED]` *Microcirculation* 2026 (PMID 42712136): microvascular dysfunction and redox
  imbalance in LC. `[INFERENCE]` Note this offers a *vascular* alternative explanation for the
  impaired O₂ extraction seen on iCPET — impaired microvascular O₂ delivery/shunting rather than
  intrinsic mitochondrial failure. The iCPET data cannot distinguish these.
- `[MEASURED]` *Allergy* 2025 (PMID 40084919), omics systematic review of LC: the field's
  biomarker/target landscape. `[INFERENCE]` Useful as a map, not as evidence for any single claim.

### 4.2 Strongest contradicting evidence

- **NAD⁺ depletion is, as far as my search reached, not directly demonstrated.** A targeted PubMed
  query for whole-blood/tissue NAD⁺ concentration in post-COVID condition vs controls returned
  **zero records**. `[INFERENCE]` Absence from one search is not proof of absence, but combined
  with the NR trial result below, the "NAD⁺ depletion in PASC" premise appears to rest on
  extrapolation from ageing/sepsis biology rather than on a measurement in PASC patients. This
  should be stated as a **gap**, not as a supported mechanism.
- **The NAD⁺ repletion trial is negative.** `[MEASURED]` *EClinicalMedicine* 2025 (PMID 41357333),
  NCT04809974: 24-week, **double-blind, placebo-controlled with a placebo lead-in**, single centre
  (Boston), **n=58** randomised 2:1, nicotinamide riboside **2000 mg/day**. NAD⁺ rose
  **2.6–3.1-fold** (target clearly engaged; placebo arm 0.93–1.0-fold). **No significant
  between-group difference in any cognitive outcome** (ECog, RBANS, TMT-B; p = 0.47–0.74), **nor in
  fatigue (p=0.59), sleep (p=0.69), anxiety (p=0.84) or depression (p=0.20).** Positive findings
  were confined to post-hoc within-group, multiplicity-unadjusted analyses. `[INFERENCE]` This is a
  **target-engagement-positive, outcome-negative** trial — the most informative kind of negative
  result. It substantially weakens the NAD⁺ limb.
- **The fatty-acid-oxidation trial missed its mitochondrial primary endpoint.** `[MEASURED]`
  *EClinicalMedicine* 2023 (PMID 37223439), **AXA1125**, NCT05152849: single-centre, double-blind,
  randomised, n=41 analysed, 4 weeks. Primary endpoint — change in **skeletal muscle
  phosphocreatine recovery rate (τPCr) by ³¹P-MRS** — **not improved** vs placebo. Secondary
  Chalder Fatigue CFQ-11 improved (LSMD −4.30, 95% CI −7.14 to −1.47, p=0.0039). Funded by Axcella
  Therapeutics with four employee co-authors. `[INFERENCE]` A mitochondrial drug that fails the
  direct mitochondrial readout but moves a questionnaire is not evidence for the mitochondrial
  mechanism; the fatigue effect is as easily a non-specific/placebo-differential effect, and the
  4-week duration and n=41 make it fragile. Axcella subsequently wound down its programmes.
- **Metformin fails in established disease.** `[MEASURED]` REVIVE, *Ann Intern Med* 2026
  (PMID 41911553): the **metformin arm was stopped early for futility** by the DSMB; no significant
  benefit on FSS; AEs 28.8% (vs 20.0% fluvoxamine, 29.7% placebo). This directly contradicts the
  hope raised by COVID-OUT.
- **Deconditioning is not excluded.** `[MEASURED]` Durstenfeld *JAMA Netw Open* 2022: across 38
  studies / 2,160 people, "deconditioning and peripheral limitations (abnormal oxygen extraction)
  were common", with **low certainty** and high risk of bias. `[INFERENCE]` Impaired peripheral O₂
  extraction is itself a classic consequence of deconditioning (reduced capillary density and
  oxidative enzyme content). Singh et al.'s controls were "age- and sex-matched" but their peak
  V̇O₂ was **131% predicted** — i.e. unusually fit — which inflates the case–control gap. With
  n=10 per arm, this is a hypothesis-generating study, not a definitive one.
- `[MEASURED]` *Clin Exp Med* 2023 (PMID 35994177): CoQ10 + α-lipoic acid for chronic COVID
  syndrome — small; the BMJ living systematic review (PMID 39603702) should be consulted for the
  pooled view. `[INFERENCE]` No antioxidant/bioenergetic supplement has a convincing controlled
  result in PASC.

### 4.3 Replication verdict

**Impaired peripheral O₂ extraction on CPET: replicated in direction across many cohorts
(Durstenfeld meta-analysis), but with low certainty and unresolved confounding by deconditioning,
and the *invasive* measurement rests on n=10 vs 10.** **Exercise-induced myopathy / amyloid
deposits in muscle after PEM: one excellent study (Appelman 2024), awaiting independent
replication.** **NAD⁺ depletion: not demonstrated, and repletion is negative.** **Impaired FAO:
the direct ³¹P-MRS test was negative.**

Design quality is, overall, the **best of the four mechanisms at the tissue level** (Appelman's
within-subject pre/post-PEM biopsy design is genuinely strong) and the **worst at the
pharmacological level** (every completed trial that measured a mitochondrial endpoint failed it).

### 4.4 Intervention data

| Trial | Status | Design | Result |
|---|---|---|---|
| **Nicotinamide riboside** (NCT04809974) | COMPLETED, published | DB, PBO-controlled, PBO lead-in, 24 wk, n=58 | **Negative** on all pre-specified outcomes despite 2.6–3.1× NAD⁺ rise. |
| **NR + mind-body therapy** (NCT05703074) | COMPLETED, n=310 | RCT, 4 arms | Results not located in PubMed. `[INFERENCE]` Largest NAD⁺ trial; readout pending — flag as known unknown. |
| **AXA1125** (NCT05152849) | COMPLETED, published | DB, RCT, 4 wk, n=41 | **Missed** primary τPCr endpoint; secondary fatigue positive. Sponsor-funded. |
| **Metformin**, REVIVE (NCT06128967) | COMPLETED, published | Adaptive RCT, n=111 metformin | **Stopped for futility** in established LC fatigue. |
| **Metformin**, COVID-OUT (NCT04510194), *Lancet Infect Dis* 2023 (PMID 37302406) | COMPLETED, published | **Phase 3, quadruple-blind, 2×3 factorial**, n=1,126 with long-term follow-up (95% ≥9 mo) | `[MEASURED]` **Positive for prevention**: cumulative LC incidence by day 300 6.3% (95% CI 4.2–8.2) with metformin vs 10.4% (7.8–12.9) with identical placebo, **HR 0.59 (0.39–0.89), p=0.012**; HR 0.37 (0.15–0.95) when started ≤3 days of symptom onset. Ivermectin HR 0.99; fluvoxamine HR 1.36 (both null). **The strongest positive RCT result in PASC prevention.** |
| **Low-dose naltrexone** (NCT05430152, n=160) | COMPLETED | DB, PBO-controlled | Results not located in PubMed (protocol published, *BMJ Open* 2024, PMID 38740499). `[INFERENCE]` Known unknown. Uncontrolled/pre-post reports exist (PMIDs 38267326, 35814187) but are not evidence. |
| **LDN + NAD⁺** (NCT04604704) | COMPLETED, n=36 | Pilot Phase 2 | Results not located. |
| **MitoQ / mitoquinone** (NCT05373043) | RECRUITING, n=300 | — | No results. |
| **Ubiquinol + spa rehabilitation** (NCT05178225) | COMPLETED, n=51 | Not randomised to drug alone | `[INFERENCE]` Confounded by the rehabilitation co-intervention; uninformative for CoQ10. |

**Critical interpretive point `[INFERENCE]`:** COVID-OUT (prevention, positive) and REVIVE
(treatment, futility) are not in conflict — they test different things. Metformin given within
days of infection reduces *incidence*; metformin given to people with established fatigue does
nothing. And `[MEASURED]` metformin has a demonstrated **antiviral** effect on SARS-CoV-2 viral
load in the same trial programme (*Clin Infect Dis* 2024, PMID 38690892; preprint PMID 37333243).
So COVID-OUT's benefit is **at least as attributable to viral-load reduction (the lead's viral
persistence mechanism) as to AMPK/metabolic action** — it should not be scored as support for a
mitochondrial mechanism.

### 4.5 Druggable targets implied, and compounds already in humans

| Target | Compound(s) | Engagement | Failures / safety |
|---|---|---|---|
| **NAD⁺ salvage (NAMPT / NRK1-2)** | **Nicotinamide riboside**, nicotinamide mononucleotide, niacin | **Confirmed engaged** (2.6–3.1× NAD⁺ rise). | **Outcome-negative RCT** (n=58). Safety: benign; flushing with niacin. `[INFERENCE]` Score as tested-and-failed on current evidence. |
| **Fatty-acid oxidation / CPT1 / long-chain FAO flux** | **AXA1125** (amino acid composition); **L-carnitine**; **bezafibrate** (pan-PPAR) | AXA1125 **failed the direct mitochondrial readout** (τPCr). | Axcella programme wound down. Bezafibrate: myopathy/rhabdomyolysis risk, especially with statins — `[INFERENCE]` a poor fit in a population already showing exercise-induced myopathy. |
| **PPARδ / mitochondrial biogenesis (PGC-1α)** | No approved PPARδ agonist (**GW501516 abandoned** — rodent carcinogenicity across multiple organs); **pioglitazone** (PPARγ) | Indirect. | `[MEASURED]` GW501516 is not and will not be a human drug. Pioglitazone: bladder-cancer signal, fluid retention, heart failure, fractures. `[INFERENCE]` Not a viable repurposing lane. |
| **AMPK / complex I** | **Metformin** | Direct. | **Futile in established LC fatigue** (REVIVE). Positive only as acute-phase prevention, with viral-load confounding. Safety: GI intolerance (28.8% AE rate in REVIVE), rare lactic acidosis, B12 depletion. |
| **PDK (pyruvate dehydrogenase kinase)** | **Dichloroacetate** | Direct. | No PASC trial. Safety: **dose-limiting peripheral neuropathy** — `[INFERENCE]` an outright contraindication given documented small-fibre neuropathy in a LC subgroup (mechanism 3). |
| **Mitochondrial ROS / redox** | **MitoQ**, **CoQ10/ubiquinol**, α-lipoic acid, N-acetylcysteine | Weak/indirect. | No adequately powered positive PASC RCT. Benign safety. |
| **Serum amyloid / tissue amyloid deposits** (from Appelman's muscle finding) | **Tafamidis**, **doxycycline + TUDCA**, **patisiran** | Directed at transthyretin amyloid specifically. | `[INFERENCE]` The muscle deposits in Appelman et al. are "amyloid-containing" but **not characterised as ATTR**, so repurposing ATTR drugs would be unjustified without protein identification. Flag instead as a **priority characterisation experiment** — identifying the amyloid protein would create a genuine target. This is the most novel lead in this mechanism and the most under-explored. |

**Overall verdict for mechanism 4:** `[INFERENCE]` **Best tissue-level evidence of the four, worst
pharmacological track record of the four.** Appelman's muscle data and the iCPET O₂-extraction
findings are real and converge, but the three completed trials that measured a mitochondrial
endpoint (NR → NAD⁺ up / outcomes flat; AXA1125 → τPCr unchanged; metformin → futility) all
failed, and deconditioning remains a live confound for the CPET findings.

---

## Cross-cutting notes for the Phase 2 modelling layer

1. `[INFERENCE]` **Three of the four mechanisms now have a "target engaged, patient unchanged"
   result**: ivabradine (HR fell, symptoms did not), nicotinamide riboside (NAD⁺ tripled, nothing
   moved), AXA1125 (τPCr unchanged). This pattern should be used as a **negative control** in the
   scoring pipeline — any scoring function that ranks ivabradine, NR or AXA1125 highly for PASC is
   mis-calibrated against the known trial record.
2. `[INFERENCE]` **Compound safety collisions to encode as hard filters:** dichloroacetate
   (peripheral neuropathy) against the SFN subgroup; celecoxib and other coxibs (CV thrombotic
   risk) against the lead's microclot/hypercoagulability workstream; β-blockers (fatigue, exercise
   intolerance) against the primary symptom; valganciclovir (myelosuppression, carcinogenicity)
   against a chronic non-life-threatening indication; bezafibrate (rhabdomyolysis) against
   exercise-induced myopathy.
3. `[INFERENCE]` **Documented prior target failures outside PASC** that should be carried into
   scoring: larazotide (zonulin pathway — Phase 3 failure in coeliac), eritoran (TLR4 — Phase 3
   failure in sepsis), GW501516 (PPARδ — abandoned for carcinogenicity).
4. **Known unknowns to track (results exist or are imminent but were not retrievable here):**
   RECOVER-AUTONOMIC **IVIG** arm; NCT05703074 (NR, n=310); NCT05430152 (LDN, n=160);
   NCT05080244 (probiotic prevention, n=618); NCT06316843 full IMC-2 publication; the peer-reviewed
   RECOVER-AUTONOMIC ivabradine paper.
5. **Network access limitation:** `recovercovid.org` is outside this session's allowed domains, so
   RECOVER readouts could only be reached through secondary non-peer-reviewed reporting. If the
   RECOVER results matter to Phase 2 weighting, that host needs to be allowed.

---

## Full citation list

**Mechanism 1 — herpesviruses**
- Su Y, Yuan D, Chen DG, et al. Multiple early factors anticipate post-acute COVID-19 sequelae. *Cell*. 2022;185(5):881-895.e20. PMID 35216672.
- Klein J, Wood J, Jaycox JR, et al. Distinguishing features of long COVID identified through immune profiling. *Nature*. 2023;623(7985):139-148. PMID 37748514.
- Maguire C, Chen J, Rouphael N, et al.; IMPACC Network. Virus reactivation in acute and long COVID-19. *Nature*. 2026;656(8128):700-711. doi:10.1038/s41586-026-10740-z. PMID 42557313.
- Laxton CS, Tabachnikova A, Cooke L, et al.; Putrino D, Iwasaki A. Associations between salivary HHV-6 and long COVID severity in a cross-sectional, case-control analysis. *EBioMedicine*. 2026;133:106525. PMID 42945894. (Preprint version: medRxiv 2026.05.19.26353495, PMID 42238391 — **preprint**.)
- Peluso MJ, Deveau TM, Munter SE, et al. Chronic viral coinfections differentially affect the likelihood of developing long COVID. *J Clin Invest*. 2023;133(3):e163669. PMID 36454631.
- Gold JE, Okyay RA, Licht WE, Hurley DJ. Investigation of long COVID prevalence and its relationship to Epstein-Barr virus reactivation. *Pathogens*. 2021;10(6):763. PMID 34204243.
- Butt J, Simon J, Waterboer T, Merle U. Herpesvirus antibody response and occurrence of symptoms in acute and post-acute COVID-19 disease. *Viruses*. 2024;16(10):1577. PMID 39459911.
- The SARS-CoV-2 trigger highlights host interleukin 1 genetics in Epstein-Barr virus reactivation. *Cell Rep*. 2025;44(7):115859. PMID 40540397.
- Long COVID shows IL-1 pathway dysregulation without a discrete circulating biomarker signature. *Front Immunol*. 2026. PMID 42973492.
- Reactivation of herpesvirus type 6 and IgA/IgM-mediated responses to activin-A underpin long COVID. *Acta Neuropsychiatr*. 2024;36(3). PMID 38571295.
- From human herpes virus-6 reactivation to autoimmune reactivity against tight junctions and neuronal antigens... *J Med Virol*. 2024;96(8). PMID 39158051.
- B cell dysregulation during acute COVID-19 is transient. *Immunol Lett*. 2026. PMID 40915391.
- Epstein-Barr virus and human herpesvirus-6 reactivation in acute COVID-19 patients. *Viruses*. 2022;14(9):1872. PMID 36146679.
- Systematic review with meta-analysis of active herpesvirus infections in patients with COVID-19. *Int J Infect Dis*. 2023;130:108-117. PMID 36736577.
- Montoya JG, Kogelnik AM, Bhangoo M, et al. Randomized clinical trial to evaluate the efficacy and safety of valganciclovir in a subset of patients with chronic fatigue syndrome. *J Med Virol*. 2013;85(12):2101-9. PMID 23959519.
- Mapping ganciclovir resistance in the human herpesvirus-6 U69 protein kinase. *J Med Virol*. 2003;71(3):440-5. PMID 12966551.
- Selection of the same mutation in the U69 protein kinase gene of human herpesvirus-6 after prolonged exposure to ganciclovir in vitro and in vivo. *J Gen Virol*. 2001;82(Pt 11):2767-76. PMID 11602788.
- ClinicalTrials.gov NCT06316843 (IMC-2 valacyclovir + celecoxib, Bateman Horne Center; COMPLETED 2024-10-31, no results posted); NCT07597902 (SHIELD, recruiting).
- Pridgen WL, Putrino D. *Front Immunol*. 2026;16:1698271. doi:10.3389/fimmu.2025.1698271 — **open-label case series**.
- IMC-2 topline results: sponsor/news reporting only — **non-peer-reviewed** (Sleep Review, RTTNews, Pharmaceutical Technology).

**Mechanism 2 — gut microbiome / barrier**
- Liu Q, Mak JWY, Su Q, et al. Gut microbiota dynamics in a prospective cohort of patients with post-acute COVID-19 syndrome. *Gut*. 2022;71(3):544-552. PMID 35082169. (Comment in *Gut*. 2024;73(2):376-378.)
- Lau RI, Su Q, Lau ISF, et al. A synbiotic preparation (SIM01) for post-acute COVID-19 syndrome in Hong Kong (RECOVERY): a randomised, double-blind, placebo-controlled trial. *Lancet Infect Dis*. 2024;24(3):256-265. PMID 38071990. (ACP Journal Club summary: *Ann Intern Med*. 2024;177(4):JC40, PMID 38560898.) NCT04950803.
- Lau RI, Su Q, Ching JYL, et al. Fecal microbiota transplantation for sleep disturbance in post-acute COVID-19 syndrome. *Clin Gastroenterol Hepatol*. 2024;22(12):2487-2496.e6. PMID 38908733. NCT05556733. **Non-randomised, open-label.**
- Augustin M, Picard L, Rauschning D, et al. Persistent gut-immune axis dysregulation in long-term post-COVID syndrome. *Mucosal Immunol*. 2026. doi:10.1016/j.mucimm.2026.03.002. PMID 41794369.
- Wong AC, Devason AS, Umana IC, et al. Serotonin reduction in post-acute sequelae of viral infection. *Cell*. 2023;186(22):4851-4867.e20. PMID 37848036.
- Anderson GM, Cook EH, Blakely RD, Sutcliffe JS, Veenstra-VanderWeele J. Long COVID-19 and peripheral serotonin: a commentary and reconsideration. *J Inflamm Res*. 2024;17:2169-2172. PMID 38628604. — **formal methodological rebuttal**.
- Zhang D, et al. Gastrointestinal symptoms of long COVID-19 related to the ectopic colonization of specific bacteria... *BMC Med*. 2023;21:264. PMID 37468867.
- Haran JP, Bradley E, Zeamer AL, et al. Inflammation-type dysbiosis of the oral microbiome associates with the duration of COVID-19 symptoms and long COVID. *JCI Insight*. 2021;6(20):e152346. PMID 34403368.
- Antibiotics and probiotics impact gut antimicrobial resistance gene reservoir in COVID-19 patients. *Gut Microbes*. 2022;14(1):2018899. PMID 36201636.
- VSL#3 supplementation improves fatigue in long COVID: results from the DELong#3 randomized placebo-controlled trial. *Br J Biomed Sci*. 2026. PMID 42577968. NCT05874089.
- The effects of 3-month supplementation with synbiotic... (STOP-FATIGUE). *Eur J Nutr*. 2024. PMID 39592468.
- Beetroot juice intake positively influenced gut microbiota and inflammation but failed to improve functional outcomes in adults with long COVID. *Clin Nutr*. 2024;43(12). PMID 39571342.
- Efficacy of heat-treated *Lacticaseibacillus paracasei* PS23 for individuals with long COVID-19 syndrome. *Sci Rep*. 2026. PMID 41663412. (Terminated trial: NCT05813899.)
- Intestinal inflammation and permeability in patients recovered from SARS-CoV-2 infection. *Dig Dis*. 2025. PMID 39369712.
- The omics landscape of long COVID — a comprehensive systematic review. *Allergy*. 2025;80(4). PMID 40084919.

**Mechanism 3 — dysautonomia**
- Prevalence and clinical impact of postural orthostatic tachycardia syndrome in highly symptomatic long COVID. *Circ Arrhythm Electrophysiol*. 2025;18(10):e013629. PMID 41025260.
- Characterization of postural orthostatic tachycardia syndrome in long COVID: self-reported data from the LISTEN study. *JACC Adv*. 2025;4(8). PMID 40883051.
- Small fibre neuropathy frequently underlies the painful long-COVID syndrome. *Pain*. 2024;165(9):e135-e143. PMID 38723183.
- Case-control study of individuals with small fiber neuropathy after COVID-19. *Neurol Neuroimmunol Neuroinflamm*. 2024;11(4):e200244. PMID 38630952. — **retrospective, Class III**.
- Abrams RMC, Simpson DM, Navis A, et al. Small fiber neuropathy associated with SARS-CoV-2 infection. *Muscle Nerve*. 2022;65(4):440-443. PMID 34766365.
- Baroreflex sensitivity impairment in long-COVID patients. *Front Cardiovasc Med*. 2026. PMID 42524295.
- Apparent risks of postural orthostatic tachycardia syndrome diagnoses after COVID-19 vaccination and SARS-CoV-2 infection. *Nat Cardiovasc Res*. 2022;1:1187-1194. PMID 37303827.
- Applicability of heart rate variability for cardiac autonomic assessment in long-term COVID patients: a systematic review. *J Electrocardiol*. 2024;82:89-95. PMID 38103537.
- Long COVID patients with orthostatic intolerance have reduced heart rate variability and preserved physiological response to active standing. *Biology (Basel)*. 2025. PMID 41514842.
- Shared autonomic phenotype of long COVID and ME/CFS. *PLoS One*. 2026. PMID 41576003.
- Ivabradine in the treatment of POTS before and after the COVID-19 pandemic: a systematic review and meta-analysis. *J Cardiovasc Pharmacol*. 2026. PMID 42411507.
- HEART rate variability biofeedback for long COVID dysautonomia (HEARTLOC): results of a feasibility study. *Adv Rehabil Sci Pract*. 2024. PMID 38298551. (Protocol: *BMJ Open*. 2022;12:e061877, PMID 36410797.)
- ClinicalTrials.gov NCT06305780 / NCT06305806 (RECOVER-AUTONOMIC platform + ivabradine appendix; COMPLETED 2025-07-09, n=381 total, ivabradine n=181); NCT06366724 (LIFT: pyridostigmine vs LDN, recruiting); NCT05481177; NCT07316127 (immunoadsorption).
- RECOVER-AUTONOMIC ivabradine topline (ACC 2026, 28 March 2026) — **non-peer-reviewed secondary reporting**; primary source recovercovid.org network-blocked for this session.

**Mechanism 4 — mitochondrial / metabolic**
- Appelman B, Charlton BT, Goulding RP, et al. Muscle abnormalities worsen after post-exertional malaise in long COVID. *Nat Commun*. 2024;15:17. doi:10.1038/s41467-023-44432-3. PMID 38177128.
- Singh I, Joseph P, Heerdt PM, et al. Persistent exertional intolerance after COVID-19: insights from invasive cardiopulmonary exercise testing. *Chest*. 2022;161(1):54-63. PMID 34389297.
- Durstenfeld MS, Sun K, Tahir P, et al. Use of cardiopulmonary exercise testing to evaluate long COVID-19 symptoms in adults: a systematic review and meta-analysis. *JAMA Netw Open*. 2022;5(10):e2236057. PMID 36223120.
- Effects of nicotinamide riboside on NAD+ levels, cognition, and symptom recovery in long-COVID: a randomized controlled trial. *EClinicalMedicine*. 2025;89. PMID 41357333. NCT04809974.
- Finnigan LEM, Cassar MP, Koziel MJ, et al. Efficacy and tolerability of an endogenous metabolic modulator (AXA1125) in fatigue-predominant long COVID: a single-centre, double-blind, randomised controlled phase 2a pilot study. *EClinicalMedicine*. 2023;59:101946. PMID 37223439. NCT05152849.
- The effect of fluvoxamine and metformin for fatigue in patients with long COVID: an adaptive randomized trial (REVIVE). *Ann Intern Med*. 2026;179(5):621-628. doi:10.7326/ANNALS-25-03959. PMID 41911553. NCT06128967.
- Bramante CT, Buse JB, Liebovitz DM, et al. Outpatient treatment of COVID-19 and incidence of post-COVID-19 condition over 10 months (COVID-OUT): a multicentre, randomised, quadruple-blind, parallel-group, phase 3 trial. *Lancet Infect Dis*. 2023;23(10):1119-1129. PMID 37302406. NCT04510194.
- Favorable antiviral effect of metformin on SARS-CoV-2 viral load in a randomized, placebo-controlled clinical trial of COVID-19. *Clin Infect Dis*. 2024;79(2). PMID 38690892.
- Long COVID and chronic fatigue syndrome/myalgic encephalitis share similar pathophysiologic mechanisms of exercise limitation. *Physiol Rep*. 2025;13(17). PMID 40892700.
- Post-COVID increase in N-methyl-2-pyridone-5-carboxamide and N-methyl-4-pyridone-3-carboxamide associates with inflammatory and endothelial activation markers. *Nucleosides Nucleotides Nucleic Acids*. 2026. PMID 41944489.
- Microvascular dysfunction and redox imbalance in long COVID. *Microcirculation*. 2026. PMID 42712136.
- Cellular metabolic signatures of long COVID-19. *Infect Dis Rep*. 2026;18(3). PMID 42346057.
- Coenzyme Q10 + alpha lipoic acid for chronic COVID syndrome. *Clin Exp Med*. 2023;23(3):667-678. PMID 35994177.
- Low-dose naltrexone for post-COVID fatigue syndrome: a study protocol. *BMJ Open*. 2024;14(5):e085272. PMID 38740499. NCT05430152.
- ClinicalTrials.gov NCT05703074 (NR + MBRT, n=310, completed, unreported); NCT04604704 (LDN + NAD+, n=36); NCT05373043 (mitoquinone, recruiting); NCT05178225 (ubiquinol + spa).

**Cross-cutting**
- Interventions for the management of long covid (post-covid condition): living systematic review. *BMJ*. 2024;387:e081318. PMID 39603702.
- Candidate treatments for long COVID: a narrative review of expert and patient-driven priorities. *Front Med (Lausanne)*. 2026. PMID 41836927.
