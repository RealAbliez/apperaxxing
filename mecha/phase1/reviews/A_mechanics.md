# Review A: mechanics and stability (against P1-0.3 inputs, commit c7b16db)
**Method.** I wrote separate code from `concept.yaml` and `params.yaml`: own mass roll-up, support polygon, tensionless-spring foot loads, kinematic (upper-bound) sliding with a true friction circle, energy method for leg loss. The team's calculator was used once, only to confirm finding A1. All results are quasi-static.

**Verdict.** The calculator's arithmetic is right. Its *inputs for slewed cutting* are not, and correcting them hurts C4 and helps C1. **The ranking C4 > C1 is not established; treat it as a tie until A1-A3 are fixed.** C1 and C4 ahead of C2 and C3 stands.

## Reproduction (mine / theirs)
| | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| Mass, t | 62.28 / 62.28 | 62.81 / 62.81 | 55.12 / 55.12 | 72.02 / 72.02 |
| 25 deg margin, m | 1.143 / 1.143 | 1.081 / 1.081 | 0.349 / 0.349 | 1.879 / 1.879 |
| After losing a leg, m | -0.530 / -0.530 | -0.628 / -0.628 | falls / falls | +0.232 / +0.232 |
| Worst leg, kN | 275 / 275 | 290 / 290 | 402 / 402 | 252 / 252 |
| Hip / knee / yaw, kNm | 768/610/264, same | 997/563/365, same | 1525/888/558, same | 770/373/291, same |
| LC1 tip, slide (same load grid) | 1.67, 1.53 / 1.67, 1.51 | 2.04, 1.36 / 2.04, 1.34 | 2.73, 1.81 / 2.73, 1.80 | 1.66, 1.33 / 1.66, 1.31 |
| LC2 tip, slide (same load grid) | 1.17, 1.08 / 1.17, 1.07 | 1.24, 1.08 / 1.24, 1.07 | 1.75, 1.08 / 1.75, 1.07 | 1.23, 1.19 / 1.23, 1.18 |
| **LC1 with correct tool heading (A1), 10 deg slope steps** | **2.03, 1.65** | **2.16, 1.31** | 2.73, 1.78 | **1.66, 1.30** |
| **LC2 with correct tool heading (A1), 10 deg slope steps** | **1.43, 1.29** | **1.38, 1.08** | 1.75, 1.08 | **1.24, 0.985** |

C3's last two rows use 15 deg steps and omit torso slew; including slew does not lower them.

## Findings
| ID | Severity | What is wrong | Evidence | Required fix |
|---|---|---|---|---|
| A1 | **CRITICAL** | Tool heading does not match the arm. With no rotator (D-3), a cylindrical cutter's normal and tangential forces both lie in the arm's vertical plane, so heading = slew angle. `face_normal` was typed in by hand instead, and the CoG was not slewed. | C4 left points: filed 18 / 28 deg, geometry gives 24.8 / 35.1 deg (arm offset 0.3 m). **C4 LC2 sliding is 0.985 at `high_side_L`, below 1.0, with both spades credited: R14 fails.** The team's own tool gives 1.01 there, on 45 deg slope steps, and 1.29 for LC1 at `side_L` (needs 1.30). C1 is filed too pessimistically: `side_front` 0 against -15.8 deg, `side_wall` -90 against -55.6 deg. | Derive heading and CoG from slew in the calculator; slope steps <= 10 deg; re-run all. C4 options I tested: arm on centreline 1.05; spades 80 kN each 1.02; left slew limited to about 20 deg at 6 m 1.01. LC1 needs about 200 kW (1.32). |
| A2 | **CRITICAL** (ranking) | "C4 is stable after losing a leg" uses geometry only. | On 25 deg, up to 353 kN *static* falls on one surviving leg. C4's hip is at 319 bar for 252 kN, so the 350 bar relief opens at about 276 kN. In about 3 % of cases no load split keeps every leg below that. The leg yields and the machine tilts further; whether a swing foot then catches it is not calculated. Level ground is fine (227 kN; two-leg gait 276 kN, at the limit). | Pose-by-pose cylinder check of the lost-leg case, then resize or prove arrest. Do not score "stable" before that. |
| A3 | **CRITICAL** (ranking) | Stability scores rest on A1 and A2 values. | C4 leads 58.0 to 53.6. C1 stability at 3.0 (stall sliding 1.29, not 1.07) and C4 at 3.0 gives **C1 56.1, C4 55.5**. | Re-score after A1 and A2; report C4 > C1 as marginal. |
| A4 | **CRITICAL** (pass/fail; ranking unchanged) | C3's R09 pass assumes firm ground. | 420 kN on a 0.5 m pad is **2 140 kPa**, over 4 times the R06 limit. If the ground carries 1 000 kPa, the pads do not stop the fall; at 1 500 kPa the tilt is 10.0 deg. A pad gap above about 0.30 m also fails. | R09 = not shown on rubble (R06). Needs pads of about 0.8 m2 at 500 kPa, or a redesign. |
| A5 | MAJOR, may become CRITICAL | C1 and C2 leg loss was checked on a perfectly flat slope; C3 was checked at a 0.5 m edge. | Extra ground drop under the lifted foot on 25 deg. C1: 0 m 7.8 deg, 0.05 m 10.5 deg, 0.15 m **goes over**. C2: 0 m 6.3, 0.1 m 9.8, 0.2 m 13.5 deg. | Same terrain case for all. C1's normal slope gait cannot claim R09 on rough ground. |
| A6 | MAJOR | "Any direction" was replaced after yaw was added. | Under the original wording with yaw, C1 (1.26), C2 (1.29) and C4 (1.04) fail R13; only C3 passes. Dropping full sideways force is **physically legitimate** for a horizontal-axis chain cutter. Dropping *all* sideways force is not: 10 % side force, with A1 heading, gives C4 LC1 1.27, LC2 0.91; C1 1.63, 1.24. | Tell the client the change flipped three results. Add a side-force allowance (I suggest 10-20 %, to be measured). |
| A7 | MAJOR | C4's slew cylinders can slide the machine. "Interlock sideways feed" is an active control, which R14 does not credit. | About 198 kN sideways at 6 m slides C4 with spades down; slew cylinders (about 1 040 kNm) can apply about 220 kN. C1: 140 kN needed, 76 kN available. | Passive slew relief, as C3 has. |
| A8 | MAJOR | C4's working force holds only at 40 rpm. Power is limited but relief stays at 380 bar, so force rises when the chain slows. | At 205 kW: 36 rpm gives 1.49 / 1.23, 32 rpm gives 1.33 / 1.12 (no spades). | Limit pressure (torque), not power, or require spades down for all cutting. |
| A9 | MAJOR | Leg-count study gives a body shift to four legs but not to six. | With a 0.7 m shift, six legs survive a lost leg (**+0.30 m**, not -0.33). C1's own footprint reaches +0.10 m. The cost is speed (C1 secure gait: 0.031 m/s). | Re-run with the best gait for each count; add leg mass (all are fixed at 45 t). |
| A10 | MAJOR | Leg loads assume equal springs under every foot. With joints locked on hard uneven ground this does not hold. | One foot not bearing, x1.3: C1 477, C2 525, C4 459 kN (765 kPa against 500). | State that R06 and leg sizing rely on active force sharing; add a locked-joint case. |
| A11 | MINOR | C3 breaker directions omit up-and-sideways force. | Arbitrary direction gives LC2 sliding 0.96; with the tool square to the face it is 1.59. | State the slew relief as a combined limit. |
| A12 | MINOR | R04 ignores the 0.05 g the other checks use. "10 deg final tilt" does not say relative to what. | Slip factor 1.32, not 1.50 (still passes). C1 on 25 deg: 7.8 deg added to a 10 deg lean. | Clarify both. |

## Answers to the questions set
- **Force model: sound.** F = P/(pi D n) gives 56.2, 61.2 and 98.9 kN, as filed. Equal normal and tangential force at full resultant is conservative by about 7-20 % for the drum as a whole, because picks around the arc partly cancel. Worn picks (ratio 1.5) take C4 to 1.30 / 1.10 and C2 sliding to 0.98-1.01, so the 1.25 factor does not also cover wear. The machine slips at a force factor of 1.75 (C4) against 1.88 (C1), filed headings.
- **C4's -6 and -55 kN feet.** The pass/fail check does **not** credit lifted feet: their load is set to zero and so is their grip. The negative values come only from `extra_calcs.py` section 6, which allows tension and arbitrary force directions; its foot loads should be redone.
- **Uneven load sharing.** The straight-back case that sets 1.31 barely depends on sharing, because total grip is friction x total load (floor 1.33 by my method). Cases with yaw do depend on it: the worst possible three-foot split gives C4 1.19, C1 1.28, C2 0.91 in LC1 (filed headings). So 1.31 is not guaranteed without force control, but C4 does not slide (above 1.0).
- **Leg loss.** C1: landing 5.7 deg, final 7.8 (theirs 5.7, 8.1); their 9.1 is a fair upper bound. C2: 4.9 then 6.3 (theirs 4.9, 5.4); passes. C3: 5.7 level, 6.5 slope, 7.5 at the edge while moving, 0.27 m stroke, 198 kJ (theirs 5.7, 6.0, 7.5, 0.27, 198). The pad arithmetic is right; the ground assumption is not (A4).
- **Biped.** Not tested on the same basis (no slope or uplift), but the omission favours it. On the common LC1 case with both feet down (2.0 x 1.2 m) tipping is 0.25 against 1.20 for the others. Excluding it is correct.

## Not checked
Dynamic landing or gait simulation; structural strength; cylinder geometry (A2 scales the reported 319 bar linearly); C1's secure-gait flow and speed; friction and pad-bearing values (no test data); kinematic reach.
