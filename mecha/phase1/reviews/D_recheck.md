# Review D: independent recheck of C1, C4b and the ranking (commit 0a38286, P1-0.4)
**Verdict.** C4b ahead of C1 is supported, but only because C1's leg-loss case is weaker than filed. Credit C1 with R09 as filed, score the anchors literally, and they tie (C1 55.0, C4b 54.8). "C4b survives a lost leg passively, C1 does not" is **true on one condition**: C4b must hold its 5 deg levelling. Present C4b as preferred, not settled. The cutting figures are confirmed for both.

**Method.** Own code. Taken from the team as data: C1's sway path and C4b's cylinder linkage.

## Numbers, mine / theirs
| | C1 | C4b |
|---|---|---|
| LC1 tipping, sliding | 2.15, 1.83 / 2.16, 1.82 | 3.17, 1.92 / 3.17, 1.90 |
| LC2 tipping, sliding | 1.39, 1.33 / 1.40, 1.32 | 2.35, 1.67 / 2.35, 1.67 |
| Leg lost, 25 deg, m: 48 instants; **480** | 0.072; **0.032** / 0.058; not run | 0.20; 0.19 / 0.20; not run |
| Leg lost, level at 0.25 m/s, m: 48; **480** | 0.058; **0.007** / 0.061; not run | 0.85; 0.84 / 0.84; not run |
| Centre of mass 0.05 m off: 25 deg; level, m | **-0.02; -0.04** / +0.03; +0.01 | 0.14; 0.79 / not run |
| `sensitivity.py` cog case (0.05 back and sideways, 0.10 up), 25 deg, m | **-0.04** / 0.03 | 0.10 / 0.11 |
| No levelling, 25 deg, m | -0.82 | **-0.004** (exact lean +0.08) |
| Design load, worst pose: hip, knee, yaw, bar | 304, 285, 276 / 304, 285, 299 | 315, 314, 308 / 320, 318, 314 (C4) |
| Leg lost, bar; plus 0.47 horizontal load | 206; **421** / 210; not given | 268; **446** / 246; 446 (C4) |

**Ground 0.15 m lower under the lifted foot.** While the margin is positive neither machine needs that foot. If it must catch the machine (my dynamic model, limit 10 deg), final tilt is: C1 without sway 16.6 deg on the slope, 3.3 level; C1 with sway and 0.05 m mass error 14.0 slope, 8.9 level; C4b without levelling 6.9 slope. C4b has a passive fallback; C1 has none on a slope.

## Findings
| ID | Severity | What is wrong | Evidence, mine against theirs | Required fix |
|---|---|---|---|---|
| D1 | **CRITICAL** | C1's leg-loss margin falls between the 48 instants checked. | See table. Re-solved at 144 instants, the slope can be repaired (0.104 m, with 0.39 m sway). **Level at 0.25 m/s has no path at a 0.05 m target**; best found 0.028. At 0.20-0.22 m/s it is 0.047-0.065, which fails R07. | Refit at 480 instants. State that R07 and static R09 are not shown together. |
| D2 | **CRITICAL** | C1's margin does not cover a sudden loss. | No catching foot. Level, 6 and 10 MN/m per foot: 48 of 1 512 cases go over. Slope, 6 MN/m: 2 of 1 584. None at 20 MN/m, or if the leg fails over 0.5 s. C4b: none at 6 or 10, 4 of 2 016 at 3. Stiffness is assumed. | C1 R09 "not demonstrated". Measure stiffness and simulate both. |
| D3 | MAJOR | "Without active help" overstates C4b. | With 0.05 m mass error: 0.14 m at 5 deg levelling, 0.06 at 3, 0.00 at 1.5. Its two-leg gait on 25 deg leaves 0.006 m. | Say "no per-step balance control". Interlock levelling and gait. |
| D4 | MAJOR | No pressure in hand for rough ground on 25 deg. | Foot 0.15 m off plane: C1 hip 387, C4b 354 bar (limit 320, relief 350). Foot 0.5 m low: 723 and 596 bar. | Add a terrain case; resize. Steps on the slope (R25) fail as sized. |
| D5 | MAJOR | C1 falls if a front leg is lost while cutting. No requirement covers it. | LC1 tipping 0.61; C4b's worst is 2.28. | Add the case for the client. |
| D6 | MAJOR | Leg-cylinder masses use different rules. | C1's rule adds about 2.9 t to C4b (77.2 t, hip about 321 bar); C4's rule takes 1.9 t off C1. In return, C4b still carries an arm and engine sized for the EK 220. Leg steel and frame figures sampled are fair. | One rule; resize C4b for the EK 160. |
| D7 | MAJOR | Force rises as the chain slows, but only C4 was capped. | At the full 80 kN under LC1 rules C1 tips at 1.39 (needs 1.5), so it needs a relief near 74 kN. C4b passes: 2.06, 1.52. | Cap C1 and restate its rating. |
| D8 | MAJOR | C4b has no report or requirement table, and its linkage is not stored. | Only `concept.yaml` and `results.json`. | Write them before the gate. |
| D9 | MAJOR | Walking power is not on one basis. | Mean level engine power, one rule: C4b 295 kW (calculator 299, C4's model 372, **405 fitted**: fits). C1 313 (theirs 262, **285 fitted**). | One flow model; recheck C1's engine. |
| D10 | MINOR | C2 is excluded on a soft ground. | 55.0 M confirmed at 30 % contingency, 50.8 at 20 %. At 200 person-years C1 (54.1) and C4b (55.8) would also fail. | Cite R22 and R09 instead (review A: 9.8 deg at 0.1 m drop, 13.5 at 0.2). |
| D11 | MINOR | C3 was not tested against "cannot be fixed". | 2 140 kPa confirmed; 0.84 m2 pads would give 500. With stability raised to 3.0 it still scores only about 48.7. | Say "not redesigned". |
| D12 | MINOR | At 6 m C4b's checked cut (+/-1.4 m) is narrower than its feet (+/-3.8 m). | Stability allows +/-2.8 m (LC2 2.23, 1.65). | Extend the cut points. |

## Risk and scoring
**Equal risk scores are fair.** Both need the unproven swing circuit: without it peaks are 4 504 (C1) and 2 606 l/min (C4b). With it C4b peaks at 1 292 against 1 586 installed; C1 at 2 248 (theirs 1 819) against 1 430, so it needs accumulators, plus a safety-rated sway controller. C4b has six more joints.

| Mine (theirs) | Stability | Output | Risk | Mass | Cost | Site | Energy | Total |
|---|---|---|---|---|---|---|---|---|
| C1 | 2.5 (3.5) | 2.8 | 2.5 | 0.7 | 1.7 | 3.0 | 3.0 | **47.5** (52.5) |
| C4b | 4.0 (4.5) | 2.8 | 2.5 | 0.3 (0.6) | 1.4 | 2.0 (2.5) | 2.1 | **50.7** (54.8) |

C1 meets R09 only by exception. C4b loses points for D3, D6 and a cab leaning 20 deg. **Ranking: C4b, C1, C4; then C3 and C2.** C4b leads under every doubled weight (by 1.1 to 8.6) and in 71 % of draws with judged scores varied +/-1. If C1's R09 were repaired and scored 3.5, **C1 would lead 52.5 to 50.7.**

## First-round critical and major findings
| ID | Status | Note |
|---|---|---|
| A1, A2, A3 | Fixed | Confirmed by my runs |
| A4 | Disclosed | C3 excluded, not repaired |
| A5 | Partly fixed | C1: D1, D2. C2 not redone |
| A6, C-05 | Fixed, disclosed | Client approval open |
| A7 | Fixed | Relief settings not rechecked |
| A8 | Partly fixed | C1 not capped (D7) |
| A9 | **Neither** | Study still shifts the body for four legs only, at a fixed 45 t |
| A10 | Partly disclosed | No locked-joint case. With one more foot not bearing, margin is -2.4 m (C1), -0.9 m (C4b) |
| B1 | Disclosed | C2's report still says pass |
| B2, C-01 | Fixed, disclosed | C1 and C4b share a cutter, so their order is unaffected |
| B3, B4, B5, B9 | Fixed | Field table rerun: mean field/model 0.97 |
| B6, B7, B8 | Disclosed | TO VERIFY or conflict noted |
| C-02 | Partly disclosed | `comparison.py` prints single costs; at 200-250 person-years C1 is 54-62 M, C4b 56-64 M |
| C-03 | Fixed | On plane ground |
| C-04 | Partly fixed | Steel yes, cylinder rule no (D6) |
| C-06, C-07 | Fixed | See D10; C1 raised to 3.5 |
| C-08 | **Neither** | Still 100 MPa only, capped; no effect on C1 against C4b |
| C-09 | Fixed | R24-R28 added, mostly not assessed |

## Not checked
Finite elements, fatigue, slew relief, boom and coxa strength, ROPS, cooling, accumulators, turning after a leg loss, prices, part data, sources. C2 and C3 beyond the exclusion reasons. My dynamic model has three degrees of freedom, assumed stiffness and inertia, and no 0.05 g; my flow model is coarser than C1's own.

## Verification of final C4b
Own code; feet only, no spades, 72.8 t, 10 deg slope in all directions, yaw included. Force is 1.25 x 1.414 x F (feed plus tangential, as in the calculator). Friction 0.60.
| Case | Mine | Lead | Limit | Result |
|---|---|---|---|---|
| LC1 locked axis; LC2 locked axis (tipping, sliding) | 3.17, 1.90; 2.05, 1.50 | 3.16, 1.88; 2.05, 1.49 | 1.5, 1.3; 1.1, 1.0 | Pass |
| LC1 **every direction in space** | **2.90, 1.53** | 3.11, 1.70 | 1.5, 1.3 | Pass |
| LC2 **every direction in space** | **1.88, 1.09** | 2.01, 1.24 | 1.1, 1.0 | Pass, 9 % in hand (1.05 at 6.2 m reach, 6 m high) |
| Leg lost, 25 deg, 480 instants; with 0.05 m mass error | 0.243 m; 0.192 m | 0.249 m; not given | > 0 | Pass |
| Smallest worst-leg load after the loss | 351.9 kN | 350.9 kN | - | Agrees; hip 251 bar on recorded arms (213 on C4's pin geometry) of 350 |
| LC1 with a leg lost: locked axis; every direction | 2.20, 1.87; 2.06, 1.44 (worst legs) | not given | 1.5, 1.3 | Pass for all eight legs |

- **V1 MAJOR: `any` does not cover every direction.** It tests 24 directions on a 45 deg cone, always with full push away from the face. It omits up-and-sideways, pulling and pure side force; the worst sliding case is up and sideways. On the same cone I get 1.71 and 1.26, so the arithmetic is right. Sweep the whole sphere and republish.
- **V2 MAJOR: under "any direction" C4b also needs a force cap.** At its full 80 kN LC1 sliding is 1.09 (1.24 on the cone) against 1.3; it needs a relief near 64 kN. "Cutter used at full rating" and "at least 1.24x every minimum" (I get 1.09x) in `comparison.py` need correcting. **C1 then fails R14 (sliding 0.92)**, and R13 at its 74 kN cap (1.48, 0.99). Friction 20 % low: C4b 1.22 and 0.87.
- **Scores:** entered correctly; 50.9 and 45.9 recompute. C1 is below my 47.5 only because its 74 kN cap lowers output. With C1's leg loss repaired the two now tie at 50.9. The linkage record holds minimum arms, not pin positions, so pose-by-pose pressure cannot be rerun from it.
