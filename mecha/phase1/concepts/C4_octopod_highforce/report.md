# C4: octopod with a high-force cutter

Calculator revision P1-0.4, fix attempt 1. LC1 is cutting at rated power; LC2 is a stalled cutter at the maker's maximum force. Both are quoted as tipping / sliding safety factor with the cutter axis locked horizontal.

**Verdict.** The redesigned machine weighs 76.9 t and passes every stability limit the calculator checks, but R14 sliding is thin (1.03 against 1.0) and needs two rear spades. It stays standing after losing a stance leg on 25 deg. **Its output advantage is not secure:** the pressure limit needed to make the LC1 force a true maximum may also cut the EK 220's 140 MPa rating to somewhere between 94 and 114 MPa. The same machine with the smaller EK 160 needs no such limit and has far better margins.

## 1. What changed in this attempt
| Finding | Change | Result |
|---|---|---|
| 1. R14 sliding 0.90 | Arm moved to the machine centreline; slew at 6 m cut from 25 to 18 deg; spades moved out from 1.4 to 2.3 m; honest mass added | 1.03. Spade grip *lowered* from 60 to 25 kN each |
| 2. Slew could push the machine sideways | Cylinders reduced from 200 to 140 mm bore, with a passive relief at 200 kNm (125 bar) | 50 kN at the tool against 182 kN to slide |
| 3. Force rises as the chain slows | Chain motor relief at 255 bar, so force cannot pass 99 kN | LC1 at the cap 1.76 / 1.35. Rating may fall (section 3) |
| 4. Leg loads after losing a leg | Checked pose by pose for every surviving leg | Worst 247 bar against 350 |
| 5. About 2 t light | Legs, boom, torso, frame, stick and cooling re-weighed at 180 MPa, with sideways bending | 72.0 to 76.9 t |
| 6. Fallback | EK 160 on the same machine | Section 4 |

## 2. Description
- **Layout.** A 9.6 m hip frame carries the power pack at the rear. Torso, cab and both arms turn on a slew ring at x = +1.0 m, limited to +/-40 deg. The cutting arm is on the centreline, the cab to its left and the brace and rake arm to its right.
- **Legs.** Eight, in two rows: feet at x = +4.5, +1.33, -1.83, -5.0 m and y = +/-3.4 m. Each has yaw, hip and knee joints.
- **Walking.** One leg swings at a time on slopes. On level ground two diagonally opposed legs swing together to reach 0.25 m/s. The body levels by 5 deg, so the operator sits at up to 20 deg on a 25 deg slope.
- **Cutting reach.** 0.5 to 6.0 m high; up to 32 deg to each side at 3 m and 18 deg at 6 m. The top cut is therefore about 0.6 m narrower than before.

| Item | Value | Source |
|---|---|---|
| Mass incl. 15 % growth | 76.9 t; legs 33 % (2.8 t each before growth) | results.json, 27 items |
| Worst leg load incl. 1.3 factor | 267 kN; foot 445 kPa worst, 157 kPa standing | results.json |
| Hip / knee / yaw torque | 818 / 397 / 309 kNm | results.json |
| Cylinders per leg | Hip 2 x 160/110 at 320 bar; knee 1 x 180/125 at 318; yaw 2 x 160/110 at 314 | extra_calcs 1 (limit 320) |
| Leg sections | Femur 540 x 480 x 16 mm, 178 MPa (37 sideways); tibia 420 x 420 x 13 mm, 179 MPa (61 sideways) | extra_calcs 1 (limit 180) |
| 25 deg support margin | 1.89 m; 0.24 m with a leg lost | results.json |
| LC1, 94.3 kN | 1.85 / 1.39 (any force direction 1.92 / 1.16) | before the cap was in the calculator |
| **LC1 at the 99 kN cap** | **1.76 / 1.35** | results.json |
| LC2, 147.5 kN | 1.35 / 1.03 (any force direction 1.36 / 0.78) | results.json, spades down |
| LC1, worn picks (not a pass/fail case) | 1.45 / 1.17 | results.json |
| Net output at 50 / 75 / 100 MPa, full 140 MPa rating | 49-71 / 32-47 / 20-31 t/h | results.json |
| Engine | 346 kW cutting, 372 kW walking on the level; 405 kW fitted | results.json, extra_calcs 3 |
| Fuel | 443 L per shift, 550 L tank | results.json |

## 3. The force cap and what it costs
At 220 kW and 45 rpm the EK 220 pulls 94.3 kN (243 bar). If the chain slows while the pump still delivers full power, force climbs: 118 kN at 36 rpm drops LC1 to 1.48 / 1.18, a fail. The design therefore sets the motor relief at no more than 255 bar (99 kN) including tolerance. R14 is still judged at the maker's 147.5 kN, because chain inertia can exceed a relief setting.

Rated-speed output does not change. Peak pick force falls to 67 % of the maker's figure, and the 140 MPa rating was presumably set at full force. KEMROC publishes nothing on this, so I bracket it: capability falls in proportion to force (low), or follows KEMROC's older EKT range (high).

| Relief | Max force | LC1 | UCS capability | Net t/h at 50 / 75 / 100 MPa |
|---|---|---|---|---|
| **255 bar (design)** | 99 kN | 1.76 / 1.35 | 94-114 MPa | 49-71 / 23-44 / **0-24** |
| 271 bar | 105 kN | 1.66 / 1.29 (fails) | 100-118 MPa | 49-71 / 25-45 / 0-25 |
| 320 bar | 124 kN | 1.41 / 1.13 (fails) | 118-128 MPa | 49-71 / 31-47 / 15-28 |
| 380 bar (maker) | 147.5 kN | 1.18 / 0.94 (fails) | 140 MPa | 49-71 / 32-47 / 20-31 |

Taking a shallower cut puts fewer picks in the rock and may recover pick force at a lower rate. Only a trial can show how much. **With the cap in place, use 0-24 t/h at 100 MPa for C4, not 20-31.**

## 4. Fallback: the same machine with an EK 160
Only the cutter changes (3 650 kg, 150 kW, 65 rpm, 80 kN, 120 MPa).

| | EK 220 (capped) | EK 160 |
|---|---|---|
| Mass | 76.9 t | 74.3 t |
| LC1 | 1.85 / 1.39 | 3.17 / 1.90 |
| LC1 at the highest force allowed | 1.76 / 1.35 at 99 kN | 2.05 / 1.51 at its full 80 kN |
| LC2 | 1.35 / 1.03 | 2.35 / 1.66 |
| Friction -20 %: LC1 sliding, LC2 sliding | 1.11, 0.84 (**fail**) | 1.52, 1.36 (1.21 at full 80 kN) |
| Leg lost on 25 deg | 0.24 m, 247 bar | 0.20 m, 246 bar |
| Net t/h at 50 / 75 / 100 MPa | 49-71 / 23-44 / 0-24 | 33-48 / 21-31 / 11-18 |
| Engine, fuel | 346 kW, 443 L | 299 kW, 346 L |

The EK 160 keeps its full rating because the machine can hold its full force. If capability follows force, it cuts 100 MPa rock and the capped EK 220 does not. I recommend trialling both before choosing the cutter.

## 5. Checks behind the fixes
- **Spades.** With 25 kN grip each, R14 sliding is 1.03; with vertical support only it is 0.97; with none fitted, 0.94. So geometry does most of the work, but **R14 still depends on the spades.** The 25 kN is the passive resistance of loose rubble on a blade 1.2 m wide and 0.6 m deep (friction angle 45 deg, 20 kN/m3). On bare rock the blade needs a slot about 0.15 m deep cut first (0.14 MPa bearing).
- **Slew relief.** It must hold 138 kNm: 62 from the 10 % side force and 76 from the 25.9 t slewing mass on a 10 deg bench. At -10 % setting tolerance the margin is 1.30. If the slew pushes at relief while cutting, LC1 is still 1.84 / 1.31. If that coincides with a stall, LC2 sliding is 0.94: an extra case beyond R14, and a fail. A pin locks the slew for walking.
- **Lost leg.** I checked every leg, gait instant and slope direction (15 deg steps): 2 688 cases on 25 deg. None tips. The best load sharing peaks at 247 bar, and equal-stiffness sharing at 265 bar. The calculator's highest leg load is 372 kN. That load would exceed 350 bar (about 446) if the feet also pushed hard sideways against each other; the relief valves would then have to yield and shed it. This is static: a sudden loss has a factor of 1.4 in hand, and Phase 4 must prove it. If a foot did have to catch the machine, with ground 0.15 m lower, the tilt is 3.4 deg in normal walking and 6.8 deg while stepping 0.65 m up.
- **Leg lost while cutting.** LC1 tipping falls to 1.20 (front corner) or 1.36 (rear corner), below the 1.5 target but upright.
- **Swing hydraulics.** Feeding every cylinder at full area needs 3 700 L/min against 1 586 available. The separate swing circuit cuts this to 1 090 L/min at low pressure plus 489 L/min for stance. It uses standard valves, but is unproven on a leg.

| +/-20 % change | Effect |
|---|---|
| Friction -20 % | LC1 sliding 1.11, LC2 sliding 0.84, slip 1.2 (**all fail**). LC1 needs bench friction of at least 0.56 |
| Mass -20 % | LC1 1.48 / 1.18, LC2 1.08 / 0.68 (**fail**) |
| Mass +20 % | Stability improves; hip cylinders reach about 383 bar (**fails**, next bore up) |
| Centre of gravity +20 % | Lost-leg margin 0.08 m; LC1 1.82 / 1.39 |

## 6. Main parts
| Part | Maker and model | Mass | Grade |
|---|---|---|---|
| Cutter | KEMROC EK 220 (fallback EK 160) | 5 900 (3 650) kg | A (S2b) |
| Engine | Volvo Penta TAD1385VE, 405 kW, Stage V | 1 215 kg | Power A; mass C |
| Pumps | 3 x Bosch Rexroth A11VLO260 | 138 kg each | B |
| Slew ring | Liebherr KUD01800-050VJ15, moment rating TO VERIFY | 762 kg | B |
| Leg cylinders | Candidate: Liebherr 380 bar series, 100-220 mm bore | 771 kg per leg, calculated | Range B |
| Cylinder cross-check | Bosch Rexroth CDH1 (RE 17332), 250 bar only | Would add 3.0 t (hip, knee) | A |
| Holding, slew and motor relief valves | Danfoss or Bosch Rexroth, model not selected | - | TO VERIFY |
| Legs, frame, torso, arms | S690QL fabrications | about 43 t incl. growth | Calculated |

## 7. Requirements
| ID | Value | Result |
|---|---|---|
| R01, R02 | Cab in torso; legs, torso, two arms | Pass by layout |
| R03 | 1.89 m (needs 0.30) | Pass |
| R04 | 1.50; 1.34 with 0.05 g downhill (needs 1.3) | Pass |
| R05, R12 | 0.65 m foot lift; 0.5-6.0 m cut | Pass (kinematic) |
| R06 | 157 / 445 kPa (limits 200 / 500) | Pass |
| R07 | 0.25 / 0.10 m/s | Pass only with the swing circuit |
| R08 | 1.89 m with joints locked | Pass (static) |
| R09 | 0.24 m on 25 deg, 0.84 m level; 247 bar | Pass (static); dynamic proof open |
| R10 | Maker's rating only, and the force cap weakens it | **Not assessable until a cutting trial** |
| R11 | 0-24 t/h capped; 20-31 if the full rating survives | Scored |
| R13 | 1.85 / 1.39 (needs 1.5 / 1.3) | Pass; load directions need client approval |
| R14 | 1.35 / 1.03 (needs 1.1 / 1.0) | Pass, marginal, spades down |
| R15 | 443 L, 1.24 shifts per tank | Pass |
| R16, R18, R19 | - | Not assessable yet |
| R17 | Lateral 769 kN and 156 kJ, vertical 1 508 kN, longitudinal 615 kN | Not assessable; loads defined |
| R20 | 1.2 m3/min | Pass by estimate |
| R21 | GBP 47.8 M with 30 % contingency | Not demonstrated |
| R22 | Main parts exist; swing manifold is new | Pass, with integration risk |
| R23 | Largest module 23.6 t, 3.0 m wide | Pass |
| R24 | Cab is about 4.8 m behind the high-cut drum | Not assessable; needs face survey rule |
| R25 | Turning on 25 deg: 1.66 m | Pass for turning; slope transitions not checked |
| R26, R27 | Manual release per leg with hand pump; fixed suppression allowed for in mass | Not assessable; no design yet |
| R28 | At friction 0.6 / 0.5 / 0.4 the slope limit is 24 / 21 / 17 deg | Limits set; warning system not designed |

## 8. Cost to prototype (GBP M)
Engineering 15.6; safety case 2.5; rigs and trials 4.2; hardware 4.4; assembly 2.2; spares 1.6; quarry trials 4.0; workshop, transport and insurance 2.4. Subtotal 36.8; **total 47.8 with 30 % contingency** (44.2 with 20 %). The limit is reached at 36 % contingency. Quantities and rates are my assumptions, with no quotations; staff and steel rates are from params.yaml.

## 9. Top risks
1. The force cap may leave the EK 220 unable to cut 100 MPa rock. *Trial both cutters at reduced pressure on a hired 70 t excavator.*
2. Bench friction below 0.56 breaks LC1, and R14 has only 3 % in hand. *Foot rig first; EK 160 on poor ground.*
3. Spades may not bite on bare rock. *Pull-test them; cut a slot.*
4. Mass is 76.9 t and leg cylinders are already at 320 bar, so growth past 15 % needs bigger bores.
5. Sudden leg loss is unproven dynamically. *Phase 4 simulation, then a rig.*
6. Swing and stance circuit switching could unload a stance leg in a wrong valve state.
7. 24 joints and 40 leg cylinders in dust and rubble.
8. Cost has little headroom.

## 10. Assumptions and TO VERIFY
- **Assumed:** 45 % added to leg boxes and cylinders for lugs and ends; cab, brace arm, torso, valve and cooling masses by judgement; equal load sharing in normal walking (needs active force control); vertical ground reactions in the lost-leg check; all A- items in params.yaml.
- **To verify:** EK 220 capability at 255 bar; its maximum force (KEMROC quotes both 147 and 120 kN) and motor size; TAD1385VE mass, derating and heat rejection; slew ring rating; cylinder bores and masses; friction; spade grip; cab, arm and spade clearances in CAD.

## 11. Still failing or marginal
- **Fails:** LC1, LC2 and slip at friction -20 % with the EK 220; LC2 if the slew also pushes at relief; the 20-31 t/h claim, if capability follows force.
- **Marginal:** R14 sliding, hip pressure, cost and mass.
- **Change request CR-04 (closed by lead):** the calculator now takes `force_cap_kN`. results.json therefore gives LC1 at the 99 kN cap (1.76 / 1.35) and 0-24 t/h at 100 MPa. LC1 values at 94.3 kN in this report come from extra_calcs.py.
