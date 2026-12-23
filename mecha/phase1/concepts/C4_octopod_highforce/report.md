# C4: octopod with a 140 MPa-rated cutter

Results are on calculator revision P1-0.2. LC1 and LC2 are quoted for the locked horizontal cutter axis (D-3), including yaw moment.

**Verdict.** The concept passes every M requirement the common tool can check: 72.0 t, 27 t/h net at 100 MPa (modelled), and no fall if a stance leg is lost. It pays for this with mass over 70 t, a cost near the ceiling (GBP 47.7 M), 24 leg joints, almost no spare LC1 sliding margin (1.31 against 1.30), and a separate low-pressure hydraulic circuit for the swinging legs that is not yet proven.

## 1. Description and leg layout
- **Layout.** A 9.6 m hip frame carries the power pack at the rear. The torso, cab and both arms sit on a slew ring at x = +1.0 m. Slew is limited to +/-40 deg and driven by two cylinders, because sideways cutting reaction at the tool (up to 643 kNm working, 959 kNm stall) is several times what an excavator slew drive holds. Limited slew also removes the rotary oil joint.
- **Legs.** Eight legs in two rows, feet at x = +4.5, +1.33, -1.83, -5.0 m and y = +/-3.4 m; yaw, hip and knee on each. I kept three joints: with two, the feet scrub while walking and the 25 deg downhill load cannot be shared.
- **Walking.** The body moves 0.6 m rearward over the feet to centre the CoG. One leg swings at a time, rear to front along each side; this order gave the best lost-leg margin of those tried. On level ground two diagonally opposed legs swing together to reach 0.25 m/s. The body levels by only 5 deg, so the operator sits at up to 20 deg on a 25 deg slope. More levelling made each leg about 0.6 t heavier.
- **Cutting.** KEMROC EK 220, chosen over the EKT 220 because its larger drum (990 against 860 mm) gives 13 % less force at the same power and speed. The machine cuts the face ahead of it (slewed up to 32 deg at 3 m height, about 21 deg at 6 m). It cannot cut directly sideways.
- **Second arm.** Rakes and braces. No bracing credit is taken in any figure below; the rear spades are credited in the stall case only.

## 2. Key figures
| Item | Value | Basis |
|---|---|---|
| Machine mass, incl. 15 % growth | 72.0 t; legs 34 % (2.65 t each before growth) | 26-item list; legs from torque, cylinders and S690 sections |
| Worst leg load, incl. 1.3 factor | 252 kN; foot 419 kPa worst, 147 kPa standing | results.json |
| Hip / knee / yaw torque | 770 / 373 / 291 kNm | results.json; extra_calcs 1 agrees within 1 kNm |
| 25 deg support margin | 1.88 m; +0.23 m with a further leg lost | results.json |
| LC1 working, 98.9 kN | tipping 1.66, sliding 1.31 (any force direction: 1.72 / 1.04) | results.json |
| LC2 stall, 147.5 kN | tipping 1.23, sliding 1.18 (any direction: 1.17 / 0.94) | results.json, spades credited |
| LC1 worn picks (not a pass/fail case) | tipping 1.30, sliding 1.09 | results.json |
| Net output at 50 / 75 / 100 MPa | 65.7 / 43.8 / 27.2 t/h; shift average 39 / 26 / 16 t/h | common model; field/model scatter 0.39-3.3 |
| Engine | 326 kW needed cutting, about 353 kW walking on the level; 405 kW fitted | extra_calcs 3, 8 |
| Fuel | 418 L per shift, 550 L tank | A-CALC-5 |
| Heat to reject at 35 deg C | about 366 kW cutting, 513 kW walking on the level (18 m3/s of air) | 33 % coolant share assumed |

## 3. The questions asked
**Is the higher output worth it?** On this machine the EK 220 gives 27.2 t/h against 13.8 t/h for a KR 165 (160 kW, 110 MPa). Of that 1.97x gain, 1.28x is power and 1.54x comes from the model's penalty for working near a tool's UCS rating (A-CUT-7). That penalty is an assumption resting on one field case, so **only the 1.28x is secure until cutting trials are done.** At 50 MPa the gain is just 1.28x.

**Does mass have to rise?** Yes, but because of sliding, not tipping. LC1 sliding needs at least 63 t for 99 kN, and about 71.5 t once uplift and yaw are included. The machine builds up to about that anyway, so the leg mass earns its place as traction. **Can it drop now that leg loads are lower?** Not usefully. A 6.4 m track saves 1.1 t but breaks LC1 sliding (1.29) unless power falls to 200 kW (26.6 t/h) and cuts LC2 tipping to 1.16. I kept 72.0 t.

**Reduced power or reduced pressure?** They differ. *Power* is limited to 205 kW of the 220 kW rating (255 bar at 40 rpm) while relief stays at 380 bar: peak pick force and the 140 MPa rating are kept, for 7 % less output. That is the design. *Lower relief* reduces UCS capability:

| Relief | Stall force | LC2 tipping / sliding | UCS capability | Net at 100 MPa |
|---|---|---|---|---|
| 380 bar | 148 kN | 1.23 / 1.18 | 140 MPa | 27.2 t/h |
| 320 bar | 124 kN | 1.46 / 1.44 | 118-128 MPa | 20.6-24.0 t/h |
| 280 bar | 109 kN | 1.67 / 1.59 | 103-120 MPa | 14.6-21.3 t/h |
| 250 bar | 97 kN | 1.87 / 1.72 | 92-113 MPa | 0-18.8 t/h |

Low values assume capability proportional to force; high values use a fit to KEMROC's EKT range. Below about 280 bar R10 is at risk. Neither is maker data.

**Eight legs or six?** On the same footprint and body, six legs came out at 74.1 t, no lighter: each leg carries 390 kN and weighs 3.8 t. Losing a leg then fails even on level ground (-0.15 m). For this force class eight legs cost joints and hoses, not mass. The six-leg case was not optimised.

**EKT 220 instead?** At 220 kW it fails LC1 (1.25 / 1.08) and LC2 (1.01 / 0.88). At 180 kW it still fails LC1 sliding (1.26) and LC2.

## 4. Main parts
| Part | Maker and model | Mass | Grade |
|---|---|---|---|
| Cutter | KEMROC EK 220 | 5 900 kg | A (S2) |
| Engine | Volvo Penta TAD1385VE, 405 kW at 1 710 rpm, Stage V, diesel/HVO | 1 215 kg | Power A (volvopenta.com); mass C (lectura-specs) |
| Pumps | 3 x Bosch Rexroth A11VLO260, 2 300 rpm max | 138 kg each | B |
| Slew ring | Liebherr KUD01800-050VJ15 (moment capacity TO VERIFY) | 762 kg | B |
| Leg cylinders, per leg | Hip 2 x 180/125, knee 1 x 180/125, yaw 2 x 160/110 mm; candidate Liebherr 350 bar series, 100-220 mm bore | 741 kg set, calculated | Range B; mass by geometry |
| Same cylinders, catalogue check | Bosch Rexroth CDH1 (RE 17332): 250 bar only, "blocked for new application" | Would add 4.2 t (hip and knee) | A |
| Holding valves | Danfoss or Bosch Rexroth counterbalance cartridges, model not selected | - | TO VERIFY |
| Legs, frame, arms | S690QL fabrications | about 38 t incl. growth | Calculated |

## 5. Requirements
| ID | Value | Result |
|---|---|---|
| R01, R02 | Cab in torso; legs, torso, two arms | Pass by layout |
| R03 | 1.88 m (needs 0.30) | Pass |
| R04 | 1.50 at mu 0.70 (needs 1.3) | Pass; 1.2 at mu -20 % |
| R05 | 0.65 m foot lift, no infeasible poses | Pass |
| R06 | 147 / 419 kPa | Pass |
| R07 | 0.25 and 0.10 m/s | Pass only with the swing circuit and two-leg level gait (section 6) |
| R08 | Margin never below 1.88 m with joints locked | Pass (static) |
| R09 | +1.05 m level, +0.23 m on 25 deg | Pass; stays stable without an arresting foot |
| R10 | 140 MPa rating, 27 t/h modelled | Rating passes; rate needs a trial |
| R11 (T) | 27.2 t/h at 100 MPa | Scored |
| R12 | 0.5-6.0 m, wrist inside arm reach | Pass |
| R13 | 1.66 / 1.31 (needs 1.5 / 1.3) | Pass, sliding marginal |
| R14 | 1.23 / 1.18 (needs 1.1 / 1.0) | Pass with rear spades down |
| R15 | 418 L, 1.3 shifts per tank | Pass |
| R16 | 80 % engine load cutting | Not assessable: derating and cold start need maker data |
| R17 | Needs 720 kN lateral, 146 kJ, 1 412 kN vertical, 576 kN longitudinal | Not assessable; loads defined |
| R18, R19 | - | Not assessable yet |
| R20 | 1.2 m3/min | Pass by estimate |
| R21 | GBP 47.7 M incl. 30 % contingency (44.0 at 20 %) | Pass, marginal |
| R22 | All main parts exist; leg cylinder variants and swing manifold are new builds | Pass, with integration risk |
| R23 | 22.3 / 8.9 / 16.4 / 12.2 / 12.2 t; widest 3.0 m | Pass |

## 6. Loads, power loss and sensitivity
- **Swing flow.** Cylinders sized for 252 kN swallow too much oil in the air: feeding them at full area needs 3 250 L/min at 0.25 m/s, about twice the 1 586 L/min available. The design swings each hip on one cylinder with regeneration, the other being prefilled from an accumulator. Demand falls to 942 L/min peak at low pressure plus 478 L/min for stance. The one-leg gait would need about 408 kW and 1 651 L/min at 0.25 m/s, just over what is fitted, so it is used on slopes (0.10 m/s, 185 kW) and the two-leg gait on level ground, where its leg load is only 179 kN. The valves are standard types; this combination on a leg is not proven.
- **Power loss.** Holding valves on the cylinders lock every joint. Estimated sink is 50 mm/h at an assumed 10 ml/min leak. Dynamic settling is not simulated.
- **Leg cylinders close.** At 770 / 373 / 291 kNm: hip 319 bar, knee 305, yaw 302, against a 320 bar design limit and 350 bar relief. At the two-leg-gait slope torques (814 / 395 / 308 kNm) a set also closes at 317-320 bar, but the leg grows to 2.71 t, which is why that gait is limited to level ground.
- **Leg lost while mining.** Losing a front corner leg drops LC1 tipping to 1.09, a rear corner leg to 1.20; the machine stays up, below the 1.5 target. The middle four do not change it.

| +/-20 % change | Effect |
|---|---|
| Friction -20 % | LC1 sliding 1.05, 25 deg slip 1.2, LC2 sliding 0.98 (**all fail**) |
| Mass -20 % | LC1 1.33 / 1.11 and LC2 tipping 0.99 (**fail**). The machine cannot be slimmed without losing output |
| Mass +20 % | 86 t; stability improves, but leg cylinders would need about 383 bar (**fails**; next bore up) |
| CoG +20 % | 25 deg margin 1.72 m; leg lost +0.07 m; LC1 1.63 / 1.31 |
| Rock 120 / 80 MPa | 16.8 / 41.1 t/h |

## 7. Cost to prototype (GBP M, rough)
Engineering 130 person-years 15.6; safety case 2.5; rigs and cutting trials 4.2; hardware (structure, cylinders, valves, power pack, cutter, cab) 4.2; assembly 2.2; spares and second leg pair 1.6; quarry trials 4.0; workshop, transport and insurance 2.4. Subtotal 36.7, contingency 30 % 11.0, **total 47.7**. Staff (GBP 120 000 per year) and steel (GBP 20/kg) rates are from params.yaml. **Every other quantity and rate is my assumption, with no quotations.** A 5 % overrun takes it past GBP 50 M.

## 8. Top risks
1. Output at 100 MPa rests on an unproven rating penalty. *Test the EK 220 on a hired 70 t excavator first.*
2. Bench friction below about 0.595 breaks LC1 sliding at 1.3. *Foot rig before design freeze.*
3. Worn picks cut LC1 to 1.30 / 1.09. *Pick-change limit plus an automatic power cut-back.*
4. Sideways cutting force makes the machine slew on its feet (sliding 1.04 working, 0.94 stall). *No rotator; interlock sideways feed.*
5. Mass growth past 15 %: hip cylinders are already at 319 bar in the worst pose.
6. 24 joints, 40 leg cylinders and their hoses: reliability in dust and rubble.
7. Swing/stance circuit switching is new, and a wrong valve state could unload a stance leg.
8. Cost has almost no headroom.

## 9. Assumptions
Cylinder design pressure 320 bar, relief 350 bar; weld stress 180 MPa (FAT 90, 2.5e5 cycles); 45 % added for lugs and bosses; brace arm, cab, valves, guards and cooling masses scaled by judgement; EK motor efficiency 95 %; bracket angles for oblique cutting 18-28 deg; even load sharing between feet, which needs active force control; plus all A- items in params.yaml.

## 10. TO VERIFY
EK 220 UCS capability and life at 205 kW, and use on a vertical 100 MPa face (KEMROC lists it for "soft to medium hard minerals"); running at 43 rpm, which would allow the full 220 kW and 29.2 t/h at the same force; TAD1385VE mass, fuel map, heat rejection and derating; A11VLO260 data against current RE 92500; slew ring moment rating; Liebherr bore/rod list and masses; friction values; ISO 3471 current edition and its use for a legged machine.

## 11. Failed or marginal
- **Failed and changed:** 220 kW at 40 rpm (LC1 sliding 1.24); EKT 220; single full-area hydraulic circuit; narrower 6.4 m track (LC1 sliding 1.29); two-leg gait on 25 deg (lost-leg margin only +0.016 m).
- **Marginal:** LC1 sliding, LC2 at low friction, cost, cylinder pressure, and mass (over 70 t).

## 12. Change requests
CR-01 (yaw moment), CR-02 (least-norm foot loads) and CR-03 (reach with body shift) are released in P1-0.2 and used here. No new requests.
