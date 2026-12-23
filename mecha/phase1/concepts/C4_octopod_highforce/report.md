# C4: octopod with a 140 MPa-rated cutter

**Verdict.** The concept passes every M requirement the common tool can check: 72.0 t, 27 t/h net at 100 MPa (modelled), and no fall if a stance leg is lost. It pays for this with mass over 70 t, a cost near the ceiling (GBP 47.7 M), 24 leg joints, and two conditions the common tool does not test: the cutter drum axis must stay horizontal, and the legs need a separate low-pressure swing circuit.

## 1. Description and leg layout
- **Layout.** A 9.6 m hip frame carries the power pack at the rear. The torso, cab and both arms sit on a slew ring at x = +1.0 m. Slew is limited to +/-40 deg and driven by two cylinders, because sideways cutting reaction at the tool (up to 643 kNm working, 959 kNm stall) is several times what an excavator slew drive holds. Limited slew also removes the rotary oil joint.
- **Legs.** Eight legs in two rows, feet at x = +4.5, +1.33, -1.83, -5.0 m and y = +/-3.4 m; yaw, hip and knee on each. I kept three joints: with two, the feet scrub while walking and the 25 deg downhill load cannot be shared.
- **Walking.** The body moves 0.6 m rearward over the feet to centre the CoG. Two diagonally opposed legs swing at a time on the level, one at a time on 25 deg. The body levels by only 5 deg, so the operator sits at up to 20 deg on a 25 deg slope. More levelling made each leg about 0.6 t heavier.
- **Cutting.** KEMROC EK 220, chosen over the EKT 220 because its larger drum (990 against 860 mm) gives 13 % less force at the same power and speed. The machine cuts the face ahead of it (slewed up to 32 deg at 3 m height, about 21 deg at 6 m). It cannot cut directly sideways.
- **Second arm.** Rakes and braces. No bracing credit is taken in any figure below; the rear spades are credited in the stall case only.

## 2. Key figures
| Item | Value | Basis |
|---|---|---|
| Machine mass, incl. 15 % growth | 72.0 t; legs 34 % (2.65 t each before growth) | 26-item list; legs from torque, cylinders and S690 sections |
| Worst leg load, incl. 1.3 factor | 266 kN; foot 443 kPa worst, 147 kPa standing | results.json |
| Hip / knee / yaw torque | 769 / 362 / 287 kNm; 786 / 374 / 295 with the body shift included | results.json / extra_calcs 1 |
| 25 deg support margin | 1.47 m; +0.016 m with a further leg lost (two-leg gait), +0.23 m (one-leg gait) | results.json / extra_calcs 7 |
| LC1 working, 98.9 kN | tipping 1.72, sliding 1.33 | results.json |
| LC2 stall, 147.5 kN | tipping 1.17, sliding 1.32 | results.json, spades credited |
| LC1 worn picks (not a pass/fail case) | tipping 1.46, sliding 1.11 | results.json |
| Net output at 50 / 75 / 100 MPa | 65.7 / 43.8 / 27.2 t/h; shift average 39 / 26 / 16 t/h | common model; field/model scatter 0.39-3.3 |
| Engine | 326 kW needed cutting, about 362 kW walking on the level; 405 kW fitted | extra_calcs 3, 8 |
| Fuel | 418 L per shift, 550 L tank | A-CALC-5 |
| Heat to reject at 35 deg C | about 366 kW cutting, 529 kW walking on the level (19 m3/s of air) | 33 % coolant share assumed |

## 3. The questions asked
**Is the higher output worth it?** On this machine the EK 220 gives 27.2 t/h against 13.8 t/h for a KR 165 (160 kW, 110 MPa). Of that 1.97x gain, 1.28x is power and 1.54x comes from the model's penalty for working near a tool's UCS rating (A-CUT-7). That penalty is an assumption resting on one field case, so **only the 1.28x is secure until cutting trials are done.** At 50 MPa the gain is just 1.28x.

**Does mass have to rise?** Yes, but because of sliding, not tipping. LC1 sliding needs at least 63 t for 99 kN, and more with uplift included. The machine built up to about 72 t anyway, so the leg mass earns its place as traction.

**Reduced power or reduced pressure?** They differ. *Power* is limited to 205 kW of the 220 kW rating (255 bar at 40 rpm) while relief stays at 380 bar: peak pick force and the 140 MPa rating are kept, for 7 % less output. That is the design. *Lower relief* reduces UCS capability:

| Relief | Stall force | LC2 tipping | UCS capability | Net at 100 MPa |
|---|---|---|---|---|
| 380 bar | 148 kN | 1.17 | 140 MPa | 27.2 t/h |
| 320 bar | 124 kN | 1.38 | 118-128 MPa | 20.6-24.0 t/h |
| 280 bar | 109 kN | 1.58 | 103-120 MPa | 14.6-21.3 t/h |
| 250 bar | 97 kN | 1.77 | 92-113 MPa | 0-18.8 t/h |

Low values assume capability proportional to force; high values use a fit to KEMROC's EKT range. Below about 280 bar R10 is at risk. Neither is maker data.

**Eight legs or six?** On the same footprint and body, six legs came out at 74.3 t, no lighter: each leg carries 417 kN and weighs 3.9 t. Losing a leg then fails even on level ground (-0.39 m). For this force class eight legs cost joints and hoses, not mass. The six-leg case was not optimised.

**EKT 220 instead?** At 220 kW it fails LC1 (1.30 / 1.11). At 180 kW it still misses LC1 sliding (1.29) and LC2 tipping (0.98).

## 4. Main parts
| Part | Maker and model | Mass | Grade |
|---|---|---|---|
| Cutter | KEMROC EK 220 | 5 900 kg | A (S2) |
| Engine | Volvo Penta TAD1385VE, 405 kW at 1 710 rpm, Stage V, diesel/HVO | 1 215 kg | Power A (volvopenta.com); mass C (lectura-specs) |
| Pumps | 3 x Bosch Rexroth A11VLO260, 2 300 rpm max | 138 kg each | B |
| Slew ring | Liebherr KUD01800-050VJ15 (moment capacity TO VERIFY) | 762 kg | B |
| Leg cylinders, per leg | Hip 2 x 160/110, knee 1 x 180/125, yaw 2 x 160/110 mm; candidate Liebherr 350 bar series, 100-220 mm bore | 730 kg set, calculated | Range B; mass by geometry |
| Same cylinders, catalogue check | Bosch Rexroth CDH1 (RE 17332): 250 bar only, "blocked for new application" | Would add 3.1 t (hip and knee) | A |
| Holding valves | Danfoss or Bosch Rexroth counterbalance cartridges, model not selected | - | TO VERIFY |
| Legs, frame, arms | S690QL fabrications | about 38 t incl. growth | Calculated |

## 5. Requirements
| ID | Value | Result |
|---|---|---|
| R01, R02 | Cab in torso; legs, torso, two arms | Pass by layout |
| R03 | 1.47 m (needs 0.30) | Pass |
| R04 | 1.50 at mu 0.70 (needs 1.3) | Pass; 1.2 at mu -20 % |
| R05 | 0.65 m foot lift, no infeasible poses | Pass |
| R06 | 147 / 443 kPa | Pass |
| R07 | 0.25 and 0.10 m/s | Pass only with the swing circuit (section 6) |
| R08 | Margin never below 1.47 m with joints locked | Pass (static) |
| R09 | +0.82 m level, +0.016 m on 25 deg | Pass, no reserve on 25 deg in the two-leg gait; use one-leg gait there |
| R10 | 140 MPa rating, 27 t/h modelled | Rating passes; rate needs a trial |
| R11 (T) | 27.2 t/h at 100 MPa | Scored |
| R12 | 0.5-6.0 m, wrist inside arm reach | Pass |
| R13 | 1.72 / 1.33 | Pass; **1.04 with yaw moment unless drum axis is horizontal, then 1.37** |
| R14 | 1.17 / 1.32 | Pass; **with yaw moment 0.79 for any force direction, 1.25 with drum horizontal and spades down** |
| R15 | 418 L, 1.3 shifts per tank | Pass |
| R16 | 80 % engine load cutting | Not assessable: derating and cold start need maker data |
| R17 | Needs 720 kN lateral, 146 kJ, 1 412 kN vertical, 576 kN longitudinal | Not assessable; loads defined |
| R18, R19 | - | Not assessable yet |
| R20 | 1.2 m3/min | Pass by estimate |
| R21 | GBP 47.7 M incl. 30 % contingency (44.0 at 20 %) | Pass, marginal |
| R22 | All main parts exist; leg cylinder variants and swing manifold are new builds | Pass, with integration risk |
| R23 | 22.3 / 8.9 / 16.4 / 12.2 / 12.2 t; widest 3.0 m | Pass |

## 6. Loads, power loss and sensitivity
- **Swing flow.** Cylinders sized for 266 kN swallow too much oil in the air: feeding them at full area needs 3 522 L/min at 0.25 m/s, about twice the 1 586 L/min available. The design swings each hip on one cylinder with regeneration, the other being prefilled from an accumulator. Demand falls to 1 025 L/min peak at low pressure plus 481 L/min for stance. The valves are standard types; this combination on a leg is not proven.
- **Power loss.** Holding valves on the cylinders lock every joint. Estimated sink is 46 mm/h at an assumed 10 ml/min leak. Dynamic settling is not simulated.
- **Leg lost while mining.** Losing a rear corner leg drops LC1 tipping to 1.21; the other six do not change it.

| +/-20 % change | Effect |
|---|---|
| Friction -20 % | LC1 sliding 1.06 (**fails**), 25 deg slip 1.2 (**fails**), LC2 sliding 1.12 |
| Mass -20 % | LC1 1.38 / 1.13 and LC2 tipping 0.93 (**fail**). The machine cannot be slimmed without losing output |
| Mass +20 % | 86 t; stability improves, but leg cylinders would need about 382 bar (**fails**; next bore up) |
| CoG +20 % | 25 deg margin 1.31 m; leg lost -0.15 m (two-leg gait), so arrest by a swing foot is needed (2-6 deg tilt) |
| Rock 120 / 80 MPa | 16.8 / 41.1 t/h |

## 7. Cost to prototype (GBP M, rough)
Engineering 130 person-years 15.6; safety case 2.5; rigs and cutting trials 4.2; hardware (structure, cylinders, valves, power pack, cutter, cab) 4.2; assembly 2.2; spares and second leg pair 1.6; quarry trials 4.0; workshop, transport and insurance 2.4. Subtotal 36.7, contingency 30 % 11.0, **total 47.7**. Staff (GBP 120 000 per year) and steel (GBP 20/kg) rates are from params.yaml. **Every other quantity and rate is my assumption, with no quotations.** A 5 % overrun takes it past GBP 50 M.

## 8. Top risks
1. Output at 100 MPa rests on an unproven rating penalty. *Test the EK 220 on a hired 70 t excavator first.*
2. Bench friction below 0.59 breaks LC1 sliding at 1.3. *Foot rig before design freeze.*
3. Worn picks cut sliding to 1.11 (1.09 with yaw). *Pick-change limit plus an automatic power cut-back.*
4. Any drum tilt or sideways loading makes the machine slew on its feet. *Fixed tool axis; limit lateral feed.*
5. Mass growth past 15 %: cylinders are already at 320 bar in the worst pose.
6. 24 joints, 40 leg cylinders and their hoses: reliability in dust and rubble.
7. Swing/stance circuit switching is new, and a wrong valve state could unload a stance leg.
8. Cost has almost no headroom.

## 9. Assumptions
Cylinder design pressure 320 bar, relief 350 bar; weld stress 180 MPa (FAT 90, 2.5e5 cycles); 45 % added for lugs and bosses; brace arm, cab, valves, guards and cooling masses scaled by judgement; EK motor efficiency 95 %; bracket angles for oblique cutting 18-28 deg; even load sharing between feet, which needs active force control; plus all A- items in params.yaml.

## 10. TO VERIFY
EK 220 UCS capability and life at 205 kW, and use on a vertical 100 MPa face (KEMROC lists it for "soft to medium hard minerals"); running at 43 rpm, which would allow the full 220 kW and 29.2 t/h at the same force; TAD1385VE mass, fuel map, heat rejection and derating; A11VLO260 data against current RE 92500; slew ring moment rating; Liebherr bore/rod list and masses; friction values; ISO 3471 current edition and its use for a legged machine.

## 11. Failed or marginal
- **Failed and changed:** 220 kW at 40 rpm (LC1 sliding 1.27); EKT 220; single full-area hydraulic circuit; narrower 6.2-6.6 m track (LC2 tipping 1.03-1.09).
- **Marginal:** LC1 sliding, LC2 tipping, leg loss on 25 deg, cost, cylinder pressure, and mass (over 70 t).

## 12. Change requests to the lead
1. `firstpass.mining` omits the yaw moment of the cutting force about the feet. Here it cuts LC1 sliding from 1.33 to 1.04. It affects every concept.
2. `firstpass.loads` falls back to plain NNLS, which is not least-norm as its docstring says. In the one-leg gait it reports 570 kN where true least-norm sharing gives 252 kN. This is why concept.yaml uses the two-leg gait.
3. `firstpass.joints` ignores `body_shift_xy_per_phase`, so it under-reports torque here by about 2-3 %.
