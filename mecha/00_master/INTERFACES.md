# Interface document, revision P1-0.2 (lead-owned; change requests to the lead)
Status: coordinate system and rules fixed. Section 3 is **provisional for concept C4b** until the client approves it; Phase 2 starts by fixing the loads.

## 1. Coordinate system (fixed)
Right-handed. X forward (toward rock face), Y left, Z up. Origin: on the ground plane directly under the hip-frame centre at nominal stance. SI units; CAD in mm. Legs L1..Ln front to rear on the left, R1..Rn on the right. Arms: AC = cutting arm, AB = brace/rake arm. Joint names: `<leg>_yaw`, `<leg>_hip`, `<leg>_knee`; `waist_yaw`.
Positive rotation is right-handed about the joint axis; pitch joints positive about +Y.

## 2. Assemblies
HF hip frame (chassis) | LG leg assemblies | TS torso and cab | AC cutting arm and tool | AB brace arm | PW power and fluid | CS control and sensors.

## 3. Provisional allocations, concept C4b (source: phase1/concepts/C4b_octopod_ek160)
**Mass budget** (walking pose; growth of 15 % included; limit for each agent)
| Assembly | Mass, kg | CoG x, y, z, m |
|---|---|---|
| LG eight legs (3 220 kg each) | 25 760 | -0.25, 0, 1.25 |
| HF hip frame, guards, access, water | 13 455 | -0.30, 0, 1.69 |
| AC cutting arm and EK 160 | 11 155 | 3.15, 0, 3.05 |
| TS torso, cab, slew ring | 10 178 | 0.86, 0.30, 3.05 |
| PW engine, pumps, cooling, fuel, oil, valves | 8 027 | -1.84, 0, 2.15 |
| AB brace and rake arm | 3 680 | 2.60, -1.15, 2.60 |
| CS electrics and controls | 575 | -0.50, 0, 2.30 |
| **Total** | **72 830** | 0.38, -0.02, 2.03 |

Review D weighs the leg cylinders up to 2.9 t heavier, so treat 73-76 t as the working range.

**Joints** (m). Feet at x = +4.50, +1.33, -1.83, -5.00 and y = +/-3.40. Yaw axes at the same x and y = +/-1.60, vertical. Hip joint 0.45 outboard of yaw, height 1.70. Femur 1.50, tibia 1.90. Waist slew axis at x = 1.00, y = 0, range +/-40 deg. Shoulder and tool joints: Phase 2.

**Mounts.** Slew ring candidate Liebherr KUD01800-050VJ15 (rating TO VERIFY). Leg yaw kingpins to hip frame, 8 off. Tool interface: hitch to suit EK 160 with an EK 220-size envelope kept free (5 900 kg).

**Loads** (design values before Phase 2 load study)
| Load | Value |
|---|---|
| Worst leg, vertical, walking on 25 deg incl. 1.3 factor | 252 kN |
| Worst leg, static, after losing a leg on 25 deg | 351 kN |
| Joint torque hip / knee / yaw | 773 / 375 / 292 kNm |
| Tool force, any direction: rated-power, stall (x 1.25 to be applied) | 51.9 kN, 80 kN |
| Cab ROPS | ISO 3471 crawler row at final mass; recalculate |

**Power.** One diesel, 294 kW needed at the shaft on the level, 405 kW fitted (Volvo Penta TAD1385VE). Leg circuits 320 bar design, 350 bar relief. Cutter 150 kW.

**Data.** Every leg reports 3 joint angles, 4 cylinder pressures and foot contact. Safety functions (gait interlock, levelling, e-stop, leg locks) on a separate safety controller; performance levels from the ISO 13849 study in Phase 2.
