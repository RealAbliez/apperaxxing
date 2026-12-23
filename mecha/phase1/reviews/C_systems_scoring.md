# Review C: systems, cost and scoring (at c7b16db, params P1-0.3)
**Verdict: C4 > C1 is marginal, not robust.** It survives every weight doubling and my own scores (55.2 to 51.8), but reverses if the assumed near-rating penalty A-CUT-7 is mild or absent. Correcting C1's mass and cylinders favours C4; the output evidence is the weak link. Do not present 27 t/h or GBP 47.9 M as established.

## Findings
| ID | Severity | What is wrong | Evidence (mine against theirs) | Required fix |
|---|---|---|---|---|
| C-01 | CRITICAL | C4's lead rests on A-CUT-7, whose field support is misread and incomplete | Lead +4.4 at a floor of 0.4, 0 at 0.80, -2.4 with no penalty. See Output | Correct the field table; give the lead as a range; get KEMROC rates at 100 MPa; trial both cutters before freezing the tool |
| C-02 | CRITICAL (R21) | GBP 47.9 M is not a safe upper figure | Base 36.8 M: contingency above 35.8 % breaks 50 M (C1 41.6 %). RAND's mean 46 % growth on defence programmes (excerpt) gives C4 53.8, C1 51.5 | Mark R21 "not demonstrated" for both; get quotes, a staffing plan and P50/P80 figures |
| C-03 | MAJOR | C1's cylinder check omits part of its own stance range | It tests reach 1.25 and 1.39 m; `results.json` gives 1.05-1.54 m. At 1.05 m I get **knee 395, hip 377 bar** (reported 345, 323; rated 350). C1's gait simulation shows only 155-192 bar on 25 deg, so this breaks the design-load rule, not proven walking | Re-pin or enlarge; one pose set for all concepts |
| C-04 | MAJOR | C1 is the most underweight, by about 5-6 t (8-10 %); C4 by about 2 t (3 %) | See Mass | Same weld stress limit for both; include sideways bending |
| C-05 | MAJOR | R13/R14 went from "any force direction" to locked-axis directions after concept work began, without client approval | Published `any` sliding: R13 C1 1.26, C4 **1.04** (needs 1.3); R14 0.98, 0.94 (needs 1.0). Fair only if the torso cannot slew while cutting | Client approval and a slew interlock requirement |
| C-06 | MAJOR | Gate not applied to C2 | C2 costs GBP 55.0 M in `comparison.py`, failing R21, yet is ranked (own report: 48.0 M at 25 % contingency) | Mark ineligible or explain |
| C-07 | MAJOR | C1 stability is scored below its anchor | "Meets all minima" is 3; C1 gets 2.5. At 3.0 the lead falls to 1.9 | Score to the anchor or record why not |
| C-08 | MAJOR | Output score caps at 25 t/h and uses 100 MPa only; the criterion says 50-100 | Averaged over 50/75/100 MPa: C1 58.7, C4 58.0. Uncapped, C4 leads by 3.9 even with no penalty | Publish both; do not change anchors silently |
| C-09 | MAJOR | Requirement gaps | See Requirements | Add before Phase 2 |
| C-10 | MINOR | C1 and C4 walking power use different methods | Common tool: actuation efficiency 0.60 for C1, 0.45 for C4 | One flow model |
| C-11 | MINOR | Crossover run keeps the 5.9 t tool mass | With 3.65 t: 69.4 t, LC1 2.73/1.77, LC2 2.15/1.90 (theirs 72.0 t, 2.92/1.80, 2.27/1.94) | Swap the mass |
| C-12 | MINOR | Cost and scoring details | EK 160 and the 2.25 t heavier EK 220 both cost GBP 0.45 M; no schedule is scored; maintenance deductions are not in SCORING.md | Correct or disclose |

## Output
- **Arithmetic is right:** SE 7.80 kWh/m3 at 100 MPa; C1 6.25 m3/h = 15.6 t/h; C4 10.9 m3/h = 27.2 t/h.
- **The model is a proxy.** Rostami expects specific energy from full-scale cutting tests; a theoretical pick force stands in here, and k = 0.5 is a roadheader value. s/d = 3 is reasonable. This cancels in the ranking, not in the t/h.
- **Field table errors.** The "ER 1500, limestone, 60 MPa, 30 m3/h" row joins two brochure entries: 30 m3/h was in **sandstone**, and 60 MPa limestone describes auger drives. The brochure's Qatar case (ER 1200, **limestone, 100 MPa, up to 7 m3/h**) is omitted. At an assumed 80-120 kW the model gives 5.1-7.7 m3/h unpenalised and 2.1-3.1 at the 0.4 floor, so it argues against the penalty.
- **The 0.4 floor is one case,** an ER 650 on a small Menzi Muck carrier, which may itself have been the limit.
- **The Erkat curve supports the shape but a milder floor.** Digitised (axes unscaled) against a 1/UCS law from 0.6 of the limit, ER 3000/5500 give 0.84/0.78 at C4's ratio, 0.67/0.60 at C1's and 0.61/0.52 at the limit; the model uses 0.83, 0.65, 0.40. At a floor of 0.55-0.60 C4 leads by 2-3 points.
- **Fairness.** C1 and C4 share the KEMROC range, so that comparison is fair; carrying the curve to other makers is unproven. KEMROC's text puts EK mining at 15-80 MPa; if that governs, both fail R10. The penalty predates the concepts, so I see no tuning.

## Mass
- **Legs.** C1 allows 200-230 MPa, C4 180; neither adds sideways bending from yaw. At 180 MPa with both, steel rises 450 kg per leg on C1, 136 kg on C4. Larger C1 cylinders add about 250 kg per leg (estimate). With growth: C1 +4.8 t, C4 +1.3 t.
- **Real machines.** A Cat 374 sheet (71-74 t; excerpt) lists swing frame 6 450 kg and a 7.8 m boom at 6 960 kg (890 kg/m). C1's 4 300 kg torso frame looks 1 t or more light; C4's boom (about 720 kg/m without cylinders) 0.5-0.9 t light.
- **Effect.** At 68 t C1's foot pressure is 497 kPa against 500. C4 gains a further 4.2 t if only mill-type cylinders are available.

## Hydraulics (same model for both; one-cylinder regenerative swing)
| Case | Peak l/min | Mean engine kW | Reported | Fitted |
|---|---|---|---|---|
| C1 level / 25 deg | 873 / 365 | 152 / 121 | 930 l/min, 168 kW level | 1 072 l/min, 285 kW |
| C4 level / 25 deg | 1 137 / 532 | 187 / 152 | 942 + 478 l/min, 353 / 185 kW | 1 586 l/min, 405 kW |

Both reach the required speeds. Without the special swing circuit the peaks are 1 710 and 2 842 l/min, beyond either pump set, so both depend on it. C4's hip (319 bar) and knee (305 bar) are **confirmed**.

## Cost
Fair for ranking, thin as a budget. It has 150 person-years for a first crewed hydraulic walker with 18-24 joints and a safety case; I would plan 200-250 (judgement), adding GBP 8-16 M with contingency. Terrier, a crewed digger, was reported at GBP 300-386 M for development plus about 60 vehicles: only a loose comparison. I found no price for a one-off crewed walker of this size.

## Scoring and crossover
- **My scores** (stability, risk, site): C1 2.5, 2.5, 3.0; C4 3.5, 2.0, 2.5; floor 0.55; masses 67.5 and 74.5 t. **C4 55.2, C1 51.8**; C4 leads under every doubled weight by 0.9-7.9.
- **Random test** (my assumed spreads): judged scores +/-1, C4 wins 73 % of draws; with floor 0.4-1.0 and rate scatter added, 50 %.
- **Crossover is sound, and the best argument for eight legs.** With EK 160 it scores about 54.6, level with C1, and passes LC1 sliding at friction -20 % (1.42; C4 1.05, C1 1.21). It covers low friction, **not** chain cutters failing at 100 MPa, since both tools carry the 15-80 MPa caveat. The x0.9 and x0.85 mass cases are scalings, not designs.

## Requirements
- **Missing:** rockfall and stand-off from the face; turning; slope transitions and steps on a slope; recovering a disabled machine with locked legs; fire; wet or icy ground.
- **Weak:** R10 passes at any rate above zero and no longer states "rating >= 100 MPa"; R08 "never falls" is not testable.
- **Looser than the client's words:** mining on 10 deg, not 25 (D-1, disclosed); C-05.

## Checked and correct
`comparison.py` and formula scores; cost totals; C1 and C4 stability, leg loads and torques (rerun, matching); EK 160/220 catalogue data; C4's reliance on spades for R14 (1.11/0.95 without).

## Not checked
C2 and C3 in depth; dynamics, FE, fatigue; Erkat UCS limits (not found). cat.com, rand.org and thedrive.com were unreachable, so those figures are search excerpts. Scripts: `/tmp/claude-0/s/358939643665/scratchpad/C_systems_scoring/`.
