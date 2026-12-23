# C1: six legs, central diesel, hydraulic (against calculator and requirements P1-0.2)

## 1. Description and why the legs are where they are
A 62.3 t (15 % growth included) six-legged machine. A slewing torso carries the cab at the front centre, a cutting arm on the right shoulder with a KEMROC EK 160 chain cutter, and a brace/rake arm on the left. One 285 kW diesel drives three equal pumps. Each leg has yaw, hip and knee joints, each moved by a pair of cylinders (36 leg cylinders).

- **Footprint 6.6 x 5.0 m, middle feet at 6.2 m.** Leg torque barely changes with footprint (744-754 kNm at best over 6.4-8.0 m length, in a sweep on calculator P1-0.1), so the footprint was set by mining stability. A shorter one loses tipping margin; a longer one adds frame and foot-height range for nothing.
- **One leg in the air at a time, always.** A gait lifting two legs also reaches 0.25 m/s, but losing a leg in it puts the machine over (my simulation: not arrested). It is rejected.
- **Levelling limited to 15 deg.** At 20 deg the hip cylinders cannot give both the range and the force (about 500-600 bar needed). The body therefore leans 10 deg on a 25 deg slope.
- **EK 160 over the drums.** The chain cutter's larger diameter and lack of sideways feed give the lowest reaction. On this same machine the EKT 160 drum gives LC1 1.38 / 1.03, the KR 165 1.42 / 1.08 and the 220 kW EK 220 0.91 / 0.99: all fail.

**Can the mass come down?** Not usefully. There is no ballast, so mass follows from the parts. I removed 1.5 t (one slew drive, lighter boom, 800 mm cutter, smaller tanks, smaller knee cylinders), from 63.8 t. LC1 has spare margin but LC2 does not: at 0.9 x mass, LC2 tipping drops to 1.05 and fails (needs 1.10). The floor for this footprint is about 59 t.

## 2. Key figures
| Figure | Value | Basis |
|---|---|---|
| Mass, weight | 62.3 t, 611 kN; legs 3.55 t each before growth (39 % of machine) | bottom-up list, 29 items |
| Worst leg load / foot pressure | 275 kN / 459 kPa; standing 170 kPa | firstpass |
| Hip, knee, yaw torque | 768, 610, 264 kNm | firstpass |
| Cylinder pressure at those torques | hip 323, knee 345, yaw 298 bar (350 rated) | extra_calcs 1 |
| Slope margin, 25 deg | 1.14 m (needs 0.30) | firstpass |
| LC1 tipping / sliding | **1.67 / 1.51** (any direction: 1.66 / 1.26) | firstpass |
| LC2 tipping / sliding | **1.17 / 1.07** (any direction: 1.17 / 0.98), no brace credit | firstpass |
| Worn picks (information) | 1.30 / 1.21 | firstpass |
| Net output at 50 / 75 / 100 MPa | 48 / 31 / 15.6 t/h; shift average 29 / 18 / 9.4 | firstpass |
| Walking | 0.25 m/s level at 168 kW mean shaft; 0.10 m/s on 25 deg | extra_calcs 3, 5 |
| Pump flow, walking peak | 930 l/min of 1 072 available | extra_calcs |
| Oil heat | 137 kW walking, 56 kW cutting; 175 kW cooler | extra_calcs 5 |
| Engine, fuel | 285 kW for 238 kW needed; 299 L/shift, 400 L tank | firstpass, S-C1-1 |

**Walking sizes the oil cooler, not cutting.** My first hydraulic layout (one pressure per side) needed about 540 kW mean at the pumps to walk level. The final one needs 132 kW, using a longer stride, a gentler swing profile and three hydraulic measures: separate pressure rails for loaded and swinging legs, one cylinder of each pair by-passed during swing, and regenerative extension. These use standard valve functions, but the leg selector blocks are custom manifolds.

## 3. Losing a leg mid-step, or all power
**Losing one stance leg (R09).** With one leg already lifted, the centre of gravity can fall outside the four remaining feet. It is therefore *not* statically stable in the normal gait; the lifted foot catches it. No control action is needed: holding valves freeze the lifted leg where it is.

| Gait | Margin after loss | Tilt when foot lands | Landing | Tilt after leg gives |
|---|---|---|---|---|
| Level, 0.25 m/s | -0.14 m | 5.0 deg | 0.48 m/s, 6 kJ, 105 kN | 5.5 deg |
| 25 deg, 0.10 m/s, lift <= 0.20 m | -0.40 m | 5.7 deg | 0.74 m/s, 20 kJ, 325 kN | **8.1 deg** |
| 25 deg, secure gait, 0.031 m/s | 0.00 m | none | none | none |

Landing force assumes 0.10 m stopping travel; at 0.05 m it is 528 kN. The 380 bar port reliefs open at about 303 kN and cap it, so the leg sinks up to 0.11 m. Once caught, the margin is at least 0.59 m. The skid is never the first contact.

The common tool gives a worse margin (-0.53 m, phase-end feet). Repeating the sum by hand with that value: 28.6 kJ, 166 kN static share, 0.21 m of leg travel, **9.1 deg final tilt**. That passes the 10 deg limit with only 0.9 deg to spare. With a 0.25 m lift the landing tilt rose from 5.7 to 7.1 deg, so **lift on slopes must be limited to 0.20 m**; higher obstacles need the secure gait. The model is quasi-static with point masses, and needs a dynamic simulation and a drop test.

**Losing all power (R08).** Valves on each cylinder lock every joint. Five feet stay down, and the margin is at least 1.14 m. At an assumed 1 ml/min leakage the body sinks under 1 mm in 10 minutes.

## 4. Main parts
| Part | Maker, model | Mass kg | Grade |
|---|---|---|---|
| Cutter | KEMROC EK 160, 150 kW, 80 kN, 120 MPa limit | 3 650 | A (S2) |
| Engine | Volvo Penta TAD1182VE Stage V, 285 kW at 1 800 rpm | 1 036 dry | A (S-C1-1) |
| Pumps, 3 off | Bosch Rexroth A11VO190, 2 100 rpm limit, used at 1 980 | about 100 each | B, 1997 edition (S-C1-4) |
| Main valves | Bosch Rexroth M7-22, 380/420 bar, 400 l/min | 19.5 per section | A (S-C1-5) |
| Swing drives, 3 off | GFB 36 T3 (Rexroth, now ZF), 17.5 kNm | 225 each | B/C (S-C1-6) |
| Slew bearing | Liebherr KUD01600 | 323 | B (S-C1-7) |
| Hose-rupture and holding valves | Bucher ESV, 420 bar | in leg services | B (S-C1-10) |
| Knee and boom cylinders | 160/110, same size as Komatsu PC490 boom cylinder | 239 (own estimate) | size B (S-C1-9) |
| Hip 200/125, yaw 140/90 cylinders | excavator-type, made to order | 300, 130 (own estimate) | maker TO VERIFY |

Sources: S-C1-1 volvopenta.com engine range 47712422. S-C1-4 RA 92500 excerpt. S-C1-5 RE 64295. S-C1-6 RE 77201 and distributor excerpts. S-C1-7, S-C1-9, S-C1-10 search excerpts of maker pages. S-C1-8 Volvo EC500 Electric boom 4 368 kg and arm 2 416 kg, excerpt. Rexroth's CDH1/CDH2 cylinders are marked "blocked for new application", so they are not used.

## 5. Requirements
| ID | Result | Status |
|---|---|---|
| R01, R02 | cab in torso; legs, torso, two arms | pass by layout, no CAD yet |
| R03 | 1.14 m | pass |
| R04 | 1.50 at mu 0.70 | pass; needs mu >= 0.61 |
| R05 | 0.65 m lift in secure gait, level, no infeasible poses | pass (level ground only) |
| R06 | 170 / 459 kPa | pass; about 505 kPa for an instant in a leg-loss landing |
| R07 | 0.251 / 0.101 m/s | pass, no margin on slope |
| R08 | 1.14 m | pass |
| R09 | 8.1 deg (9.1 deg with common-tool margin) | pass, **marginal**, relies on lift limit |
| R10 | rated 120 MPa; 6.2 m3/h modelled at 100 MPa | pass on paper; demonstration outstanding |
| R11 | 15.6 t/h net at 100 MPa | target |
| R12 | 0.5-6.0 m reached with 3-link arm | pass (kinematics) |
| R13 | 1.67 / 1.51 | pass |
| R14 | 1.17 / 1.07 | pass, **marginal** |
| R15 | 1.34 shifts per tank | pass; water is refilled by hose |
| R16 | cooler sized at 35 deg C; cold start not studied | not assessable yet |
| R17 | needs 623 kN lateral, 126 kJ, 1 221 kN vertical | not assessable; machine exceeds the 50 t scope of ISO 12117-2 (excerpt) |
| R18, R19 | no noise, vibration or dust data; no cab layout | not assessable yet |
| R20 | 0.88 m3/min | pass on assumed cycle |
| R21 | GBP 41 M | pass; upper range fails |
| R22 | all parts exist; hip/yaw cylinders and leg manifolds made to order | pass, confirm quotes |
| R23 | heaviest module 24 t (all six legs), 3.0 m wide | pass |

## 6. Sensitivity (+/-20 %)
| Change | LC1 tip / slide | LC2 tip / slide | Other |
|---|---|---|---|
| Friction -20 % | 1.67 / **1.21 fail** | 1.17 / **0.94 fail** | slope slip **1.20 fail** |
| Friction +20 % | 1.67 / 1.82 | 1.17 / 1.28 | slope slip 1.80 |
| Mass -20 % | **1.33 / 1.23 fail** | **0.94 / 0.98 fail** | hip 614 kNm |
| Mass +20 % | 2.00 / 1.71 | 1.41 / 1.30 | hip 922 kNm, **over cylinder rating** |
| CoG height +20 % / -20 % | 1.61 / 1.51; 1.72 / 1.51 | 1.13 / 1.06; 1.21 / 1.07 | slope margin 1.05; 1.24 m |
| Rock +20 % (60/90/120 MPa) | unchanged | unchanged | 40 / 21 / 8 t/h |
| Rock -20 % (40/60/80 MPa) | unchanged | unchanged | 60 / 40 / 27 t/h |

Putting the brace pad on the ground does not raise the LC2 minimum, because the worst cases are at the machine's side.

## 7. Cost to prototype (GBP M, all my assumptions except the two common rates)
Engineering, software and safety case, 150 person-years at 120k: 18.0. Fabricated steel, 30 t at 20/kg: 0.6. Hydraulics and 45 cylinders 1.3. Engine, electrics, sensors 0.9. Cutter 0.45. Cab and tests 0.7. Leg and foot rigs 2.0. Hardware-in-loop rig 1.2. Assembly hall 2.2. Trials 1.8. Assessment and insurance 1.2. Transport and rework 1.3. Subtotal 31.7, contingency 30 % 9.5, **total 41.1 (range 33-53)**.

## 8. Top risks
1. Friction below about 0.56 on the bench (0.61 on slopes) fails stability. Test first, on a foot rig.
2. EK 160 at 100 MPa: the maker's table says 120 MPa, but its text describes mining at 15-80 MPa. Needs a cutting trial.
3. Leg mass: 3.55 t is an estimate; each extra 100 kg per leg adds 0.7 t and raises every torque.
4. Knee cylinder at 345 of 350 bar, with 0.91 of 0.92 m stroke used in the secure gait: no room for growth.
5. R09 landing: dynamic effects could use up the 0.9 deg margin.
6. Two-rail hydraulics and 18-joint control: no crewed hydraulic walker near this mass was found.
7. Packaging of four cylinders above each femur is unproven until CAD.
8. Weld fatigue: 200-230 MPa at design torque needs detailed assessment.

## 9. Assumptions
Common ones are in params.yaml. Mine: by-passed swing cylinder; overrunning loads draw 30 % of flow; yaw swing at 80 bar; walking drag 0.05 g; swing-leg moment 30 kNm; pump efficiency 0.88; cylinder mass from tube and rod geometry; services 1 380 kg; cab 2 000 kg; engine heat 0.55 x shaft power; rake cycle 30 s, 45 % fill; auxiliaries 28 kW; torso slews to 90 deg for side walls.

## 10. TO VERIFY
Drive, pump and bearing data from current maker sheets, including slew-bearing moment capacity; hip and yaw cylinder supplier; engine rating at 35 deg C and 400 m; 50 t scope of ISO 12117-2; EK 160 hardness limit in face mining; water use for dust suppression; cutter noise.

## 11. Failed or marginal
- Failed and changed: 20 deg levelling; two-legs-up gait; single-pressure hydraulics; EKT 160, KR 165 and EK 220 tools.
- Marginal: R07 on slope, R09, R14, knee cylinder, all friction-dependent results at -20 %.
- Not checked: turning gait, stepping up while on a slope, losing a leg while cutting, structural FE, dynamics. No CAD or multibody model exists. Joint torques are static.

Rerun from the repository root: `python mecha/phase1/common/firstpass.py mecha/phase1/concepts/C1_hexapod_hydraulic/concept.yaml`, then `python mecha/phase1/concepts/C1_hexapod_hydraulic/extra_calcs.py` (about 5 minutes).
