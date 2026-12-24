# C2 hexapod, series hybrid, KR 165 drum: Phase 1 report

> **Lead note.** Not carried forward. R10 is **not assessable**, not a pass: KEMROC's mining page limits KR cutters to 80 MPa (review B1). This concept was not redesigned to the P1-0.4 limits.
Calculator revision P1-0.2. `results.json` is unedited firstpass output; "X§n" is section n of `extra_calcs.py` output. Grades: A read at source, B search excerpt, C trade press, TV = TO VERIFY.

## 1. Verdict
- **Stability passes; the drive concept does not earn its place.** At 62.8 t every M requirement the calculator checks passes, with thin sliding margins (1.34 against 1.3; 1.07 against 1.0).
- **Electro-hydrostatic units:** the parts can be bought today, a finished unit of this size for mobile use cannot. R22 is not met if a finished unit is required.
- **Hybrid:** adds 6.5 t and about GBP 2.6 M before contingency, and uses about 15 L/shift *more* fuel than direct diesel-hydraulic (312 against 297 L). Regeneration returns about 3 L/shift (1 %).
- **Drum:** its sideways feed sets the machine mass and stance. On this same machine a KEMROC EK 160 chain cutter gives sliding FoS 1.63 (drum 1.34), needs no spades, and gives 15.6 against 12.9 t/h at 100 MPa. The drum is uncompetitive here (X§15).

## 2. Description
- **Legs:** six, each with yaw, hip and knee. Feet at x = +3.6, -0.4, -4.6 m and y = +/-3.2 (corners), +/-3.5 m (middle). The stance is wide because sideways drum feed at 6 m tries to slide and twist the machine. Femur 1.7 m, tibia 2.4 m, foot pads 0.80 m².
- **Rough and slope gait:** one leg lifts at a time while the body moves round a 0.5 m orbit away from it. Without this sway the worst leg load rises from 290 to 351 kN (X§15).
- **Level gait:** two legs lift at a time, lift 0.15 m, 0.25 m/s. One leg at a time would need swing flows no candidate pump gives.
- **Leg drive:** 18 closed-loop motor-pump units, one per joint. Hip 250/160 mm and knee 220/140 mm cylinders; yaw by two push-pull 160/90 mm cylinders. Lock valves sit on every cylinder.
- **Power:** 250 kW diesel, generator, 700 V bus, 70 kWh battery.
- **Mining stance:** crouched to 1.5 m hip height, brace claw and two rear spades down. Side faces are limited to 1.5 m drum height; higher rock is cut facing the wall. Low sweeps are limited to y = +/-1.9 m to clear the front feet.

**Changes made to pass P1-0.2, and where their mass sits**

| Change | Physical means | In the mass list |
|---|---|---|
| Wider, longer stance | 7.2 m hull with mid-hip outriggers | Frame 4.23 -> 5.64 t |
| Rear spades | Two arms with 1.0 m blades and lock valves | 0.90 t added |
| Drum limited to 150 kW (rated 160) | Pump torque limiter; output 13.8 -> 12.9 t/h | None needed |
| Slew holds sideways feed (402 kNm working) | Four larger geared motors with brakes | 1.33 -> 1.70 t |
| Side cut 2.5 -> 2.0 m | More repositioning; not costed in output | None |

The slew drives yield at stall (20.2 kNm needed each against a 20 kNm rating), so stall side feed slips the slew slightly. No credit is taken for that.

## 3. Key figures

| Figure | Value | Basis |
|---|---|---|
| Mass with 15 % growth | 62.8 t (54.6 t listed) | 33-item list |
| Worst leg, walking | 290 kN; 305 kN through the full swing | firstpass; X§2 |
| Joint torque hip / knee / yaw | 997 / 563 / 365 kNm; 874 / 467 pose by pose | firstpass; X§5 |
| LC1 tipping / sliding | 2.04 / 1.34 | needs 1.5 / 1.3 |
| LC2 tipping / sliding | 1.24 / 1.07 with claw and spades; sliding 0.80 without | needs 1.1 / 1.0 |
| Slope margin 25° | 1.08 m | needs 0.30 |
| Net output 50 / 75 / 100 MPa | 48.1 / 28.1 / 12.9 t/h | common model; field range 0.39-3.3 x model |
| Shift average at 100 MPa | 7.7 t/h | 60 % cutting |
| Engine | 249 kW needed, 250 kW fitted | firstpass |
| Fuel | 312 L/shift, 500 L tank | firstpass |
| Heat to coolers at 35 °C | about 270 kW, 9.5 m³/s air | X§10 |
| Hip / knee / yaw pressure | 324 / 302 / 314 bar worst static | X§5, §7 |

**Losing a stance leg (R09, X§2 and §5b).** All phases, 12 push directions and each stance leg were tried. The lifted foot, locked hydraulically, always caught the machine.

| Case | Cases that tilt | Worst total tilt | Peak landing load |
|---|---|---|---|
| 25° slope | 14 % | 5.4° | 734 kN (918 kPa) |
| Level, one leg lifted | 0.8 % | 1.8° | 410 kN (512 kPa) |
| Level, two legs lifted | 50 % | 3.6° | 734 kN (918 kPa) |

734 kN is where the 400 bar cylinder shock valves open. This is an accident load, 2.4 times the walking load, and must be designed into the leg. The model is quasi-static with an assumed oil stiffness; it needs a dynamic simulation.

**Loss of all power (R08).** Joints lock and the margin stays at least 1.08 m. Finishing a step takes 0.12 kWh; walking 100 m clear of the face takes 20 of 42 usable kWh.

## 4. Can the leg drives be bought?

| Option | Finding | Grade |
|---|---|---|
| Rexroth CytroForce | Up to 1100-1200 kN, IP65, industrial. The hip needs 1592 kN | A |
| Rexroth CytroMotion | 5-40 °C and IP50: fails R16 | A (RE 62290) |
| Rexroth SHA | 100-2500 kN, stationary; no mobile rating found | C |
| Parker FORCE Command and similar | Reported as prototype; no series mobile unit found | C |
| Rexroth EMC-HP roller screw | Up to 250 kN: far too small | B |
| **Built from parts:** Danfoss EM-PMI240 + Rexroth A4VG125/180 + custom manifold | Parts are for mobile use. Rexroth eLION motors claim 50 g shock, 10 g vibration, -40 °C | B; pump mass TV |

- The unit itself is new: single-rod flow balancing, a sealed low-pressure accumulator and lock valves must be qualified. Allow GBP 1.6 M and a leg rig.
- Swing speed sizes the pumps, not power. Peak joint power is under 20 kW, yet the knee needs 455 l/min (A4VG180: 428 continuous, 496 short-term). Installed power is mostly idle.
- No shock test on a walking leg was found for any candidate.

**Hybrid against direct drive (X§9)**

| Item | Hybrid | Direct diesel-hydraulic |
|---|---|---|
| Mass difference | +7.8 t of parts, -2.2 t removed | 6.5 t lighter with growth |
| Cutting fuel | 224 L | 192 L |
| Walking fuel | 51 L (efficiency 0.60) | 74 L (0.35) |
| Total | 312 L | 297 L |

The result rests on assumed efficiencies: 0.77 x 0.90 against 0.81 for the drum. If the leg efficiencies are 0.50 and 0.40, the walking gain nearly vanishes. One caution: the hybrid's mass also acts as ballast. At 56.4 t the same drum gives LC1 sliding 1.21 (fails), so a lighter drum machine needs less drum power or ballast. A chain cutter does not: at 53.4 t EK 160 gives 1.47 working and 1.06 at stall, without claw or spades (X§15).

Dust and shock risk: 18 inverters, 18 motors and high-voltage cables run to moving legs, against one engine-driven pump group.

## 5. Main parts

| Part | Maker and model | Mass | Grade |
|---|---|---|---|
| Drum cutter | KEMROC KR 165, 110 MPa limit | 2800 kg | A |
| Engine | Volvo Penta TAD884VE, Stage V, 250 kW | 667 kg dry (2020 table) | Power A; mass of this variant TV |
| Generator | Danfoss EM-PMI375-T1100 | 295 kg | B; continuous power TV |
| Drum motor | Danfoss EM-PMI375-T800; Rexroth eLION (up to 230 kW) as alternative | 210 kg | B; 758 Nm duty TV |
| Drum pump | Rexroth A11VLO190 class | 110 kg | TV |
| Battery | 2 x Webasto CV Standard 35 kWh | 295 kg each | B; 2.6 C duty TV |
| Leg motors | Danfoss EM-PMI240-T180 | 85 kg | B |
| Leg pumps | Rexroth A4VG125 / A4VG180 | 80 / 101 kg | speeds B, mass TV |
| Slew drives | Bonfiglioli 711T class | about 240 kg | torque B, mass TV |
| Leg cylinders | Custom welded; no maker quoted | 451 / 455 kg calculated | TV |

## 6. Requirements

| ID | Value | Status |
|---|---|---|
| R01, R02 | Cab in torso; legs, torso, two arms | Pass by layout; ergonomics not assessable yet |
| R03 | 1.08 m | Pass |
| R04 | 1.50 | Pass |
| R05 | 0.65 m lift, no infeasible poses | Pass |
| R06 | 128 kPa mean, 362-382 kPa worst leg | Pass; 673 kPa if ground is so uneven that the fewest feet carry a stall |
| R07 | 0.25 / 0.10 m/s, 1.0 m stride | Pass on pump flow; knee uses short-term rating |
| R08 | At least 1.08 m, joints locked | Pass |
| R09 | At most 5.4° tilt | Pass quasi-statically; dynamics not assessed |
| R10 | 110 MPa rating, 12.9 t/h at 100 MPa | Pass by calculation; demonstration outstanding |
| R11 | 12.9 t/h | Target |
| R12 | Two-link reach check at 0.5, 3 and 6 m | Pass |
| R13 | 2.04 / 1.34 | Pass, marginal; worn picks give sliding 1.00 |
| R14 | 1.24 / 1.07 | Pass, marginal; depends on 50 kN per spade |
| R15 | 312 L, 500 L tank | Pass |
| R16 | Cooling sized; engine 249 of 250 kW | Marginal; derating and cold start TV |
| R17 | At 62.8 t: lateral 628 kN, 127 kJ, vertical 1232 kN | Not assessable yet; no cab structure |
| R18, R19 | No noise, dust, vibration or escape study | Not assessable yet |
| R20 | 2 rakes/min x 0.35 m³ = 0.7 m³/min (assumed) | Pass on assumption |
| R21 | GBP 48.0 M | Pass, GBP 2 M margin |
| R22 | Parts available; finished leg units not | **Fail if a finished unit is required** |
| R23 | Largest module about 10 t; hull 2.8 m plus lugs | Pass by layout |

## 7. Cost to prototype (GBP M)
Staff 22.2 (185 person-years at the common rate). Steelwork 0.5. Leg units 1.2 plus 1.6 development. Cylinders 0.5. Powertrain 0.55. Drum, arm drives and slew 0.55. Cab 0.7. Controls and safety 1.0. Assembly and test 1.6. Leg and foot rigs 3.0. Spares 1.2. Quarry trials 2.2. Certification and review 1.6. **Subtotal 38.4, contingency 25 % 9.6, total 48.0.** Only staff and steel rates come from params; all others are my assumptions with no quotations.

## 8. Sensitivity (+/-20 %)

| Change | LC1 tip / slide | LC2 tip / slide | Other |
|---|---|---|---|
| Friction -20 % | 2.04 / **1.07** | 1.24 / **0.99** | R04 slip 1.2: **fails** |
| Friction +20 % | 2.04 / 1.61 | 1.24 / 1.22 | |
| Mass -20 % | 1.63 / **1.06** | **0.99 / 0.96** | |
| Mass +20 % | 2.45 / 1.55 | 1.48 / 1.24 | Worst leg 348 kN |
| CoG height +20 % | 1.98 / 1.34 | 1.20 / 1.06 | Slope margin 0.92 m |
| CoG height -20 % | 2.10 / 1.34 | 1.27 / 1.07 | Slope margin 1.25 m |
| Rock 80 / 120 MPa | | | 24.3 / 0 t/h (above the 110 MPa rating) |

## 9. Top risks
1. Bench friction below 0.60: sliding fails. Measure on the foot rig first.
2. Leg units need development before the legs can be built.
3. Spades may not key into sound rock; without them LC2 sliding is 0.80.
4. Worn picks remove the sliding margin (1.00). Limit power or change picks by measured pressure.
5. Landing load of 734 kN after a leg loss.
6. Dust, shock and high-voltage cables at 18 leg units.
7. 0.35 m gap between front pads and the face puts feet in falling rock; undercut blocks may load the legs or cab.
8. Budget margin of GBP 2 M rests on unquoted rates.

## 10. Assumptions
- Efficiencies: leg units 0.60, drum drive 0.77, generation 0.90, direct drum 0.81, valve-controlled legs 0.35.
- Spade shear 50 kN each: 1.0 x 0.2 m blade at 250 kPa.
- Horizontal foot load 0.47 x vertical in any direction (params) for cylinder sizing.
- Oil stiffness 1.4 GPa and 50 % extra leg compliance; the lost leg carries nothing.
- Mass items marked "assumption" in `concept.yaml`: at least 27 % of listed mass (15.0 of 54.6 t), mainly torso, cab, coxae, brace arm and cooling.
- Boom and stick masses come from an unnamed 28 t excavator (B). Boom root stress at stall side load is 94 MPa.

## 11. TO VERIFY
A4VG and A11VLO masses; continuous ratings of the EM-PMI375 machines; battery C-rate and vibration rating; TAD884VE fuel curve and 35 °C rating; slew drive masses; custom cylinder quotation; spade pull test; bench friction; whether any supplier will quote a mobile unit of 1600 kN.

## 12. Failed or marginal
- **Failed on the way:** the 57.1 t draft under P1-0.2; 160 kW drum power at the final mass (LC1 sliding 1.26).
- **Failed now:** R22 on the strict reading; the hybrid's fuel case.
- **Marginal:** R13 and R14 sliding, R16 engine power, knee pump flow, R21.
- **Not done:** structural FE, dynamic gait or landing simulation, noise, dust and escape studies.
