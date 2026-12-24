# Interface document, revision P2-1.1 (lead-owned; change requests to the lead)
Status: coordinate system and rules fixed. Concept C4b approved. **Loads and interfaces issued for the Phase 2 packages.**

## 1. Coordinate system (fixed)
Right-handed. X forward (toward rock face), Y left, Z up. Origin: on the ground plane directly under the hip-frame centre at nominal stance. SI units; CAD in mm. Legs L1..Ln front to rear on the left, R1..Rn on the right. Arms: AC = cutting arm, AB = brace/rake arm. Joint names: `<leg>_yaw`, `<leg>_hip`, `<leg>_knee`; `waist_yaw`.
Positive rotation is right-handed about the joint axis; pitch joints positive about +Y.

## 2. Assemblies
HF hip frame (chassis) | LG leg assemblies | TS torso and cab | AC cutting arm and tool | AB brace arm | PW power and fluid | CS control and sensors.

## 3. Machine data (params.yaml `machine` governs if anything here differs)
**Mass budget, kg.** "Base" is what a package may use; the lead holds 15 % growth on top (75 590 kg total).
| Assembly | Base | Owner | Contents |
|---|---|---|---|
| LG eight legs | 24 800 (3 100 each) | A structure 1 910, B cylinders and services 1 190 per leg | coxa, femur, tibia, foot, pins; cylinders, valve block, hoses, sensors |
| HF hip frame, access, guards, water | 11 700 | A | frame 10 200; the rest 1 500 (fire kit and guards per D) |
| TS torso frame; cab; slew set | 5 000; 2 400; 1 450 | A; D; A | slew ring, slew cylinders (B sizes them), lock pin, hose loop |
| AC cutter; hitch; stick; boom | 3 650; 350; 2 300; 3 400 | C | |
| AB brace and rake arm | 3 200 | C | |
| PW power | 6 980 | B | engine set 1 750, cooling 930, pumps 800, fuel and DEF 650, oil and tank 1 350, central valves 1 500 |
| CS electrics and controls | 500 | E | |

**Positions, m.** Feet x = +4.50, +1.33, -1.83, -5.00; y = +/-3.40. Yaw axis (vertical) y = +/-1.45. Hip pitch pin y = +/-1.90, z = 1.70 in the nominal stance. Femur 2.00, tibia 1.80 (knee pin to foot ankle at ground level; foot height inside this length). Waist axis x = 1.00, y = 0; slew ring plane z about 2.15; range +/-40 deg. Cab centre (0.9, 1.1, 3.9). Cut points: params `tool.cut_points`.

**Leg cylinder linkage (D-9, fixed).** Angles in the leg plane, 0 = outward horizontal, femur angle = th.
- Hip (2 off, side by side): base pin on the coxa 0.55 m from the hip pin, at 65 deg above horizontal: 0.23 m outboard, 0.50 m up. Lug on the femur axis line 1.40 m from the hip pin. Pin-to-pin 0.99-1.51 m.
- Knee (1 off): base pin 1.40 m from the knee pin toward the hip, lug 0.45 m from the knee pin on the tibia, with a combined offset of -10 deg between them. Pin-to-pin 1.11-1.56 m.
- Yaw (2 off): 0.32 m effective arm, +/-35 deg.

**Leg pose envelope.** Reach 1.50-1.74 m from hip pin to ankle, ankle 0.77-2.63 m below the hip pin; swing foot lift 0.65 m; yaw +/-35 deg; femur -25 to +31 deg.

## 4. Loads (phase2/loads/loads.json; quasi-static, Phase 4 will confirm dynamics)
| Case | Load |
|---|---|
| W1 worst leg walking, 1.3 dynamic factor included | 263 kN vertical with 124 kN horizontal in any direction |
| W4 one leg lost on 25 deg, static | 366 kN vertical; 0.36 x that horizontal |
| W5 one more foot not bearing, static | 351 kN |
| Hip / knee / yaw torque (W1) | 783 / 345 / 271 kNm |
| Hip cylinder, each; knee cylinder | +763 / +68 kN; +788 / -553 kN (push +) |
| Hip pin; knee pin; moment on kingpin set | 1 816 kN; 1 078 kN; 901 kNm |
| M1 cutting, 1.25 factor included | 91.7 kN resultant at the tool, any direction; foot 190 kN with 51 kN shear |
| M2 stall, 1.25 factor included | 141.4 kN resultant at the tool, any direction; foot 221 kN with 70 kN shear |
| Slew ring: tool overturning; dead load | M2 909 kNm; 336 kNm from 23 345 kg |
| Slew torque if locked: M1; M2 | 486; 749 kNm (passive relief must open first; B sets it) |
| ROPS (ISO 3471 crawler row above 59.5 t) | lateral 756 kN and 153 kJ; vertical 1 482 kN; longitudinal 605 kN |
| Design life (A-LIFE-1) | 5 000 h: 0.84 million steps per leg, 3 000 h cutting |
| Lifting / recovery pull | 1.5 factor / 784 kN |

Design limits: params `structure_common` (180 MPa at S690 welds, 320 bar design, 350 bar relief). Fatigue is to be checked separately, not assumed.

## 5. Power and fluid
- One diesel, HVO-capable, Stage V. Volvo Penta TAD1183VE, 315 kW (CR-B3); 243 kW needed when cutting, 231 kW walking level (B).
- Leg circuit 320 bar design, 350 relief. Passive load-holding valve on every leg cylinder port. Cutter circuit separate: 150 kW, 330-350 l/min, 380 bar maximum (S2b). Oil HVLP 46.
- Low-voltage supply 24 V DC. Power take-off for the cab: 24 V, up to 6 kW including air conditioning compressor drive if electric (D confirms).

## 6. Data
- Each leg: 3 joint angles (redundant), 7 cylinder-side pressures (CR-B4), foot contact. Tool: chain pressure and speed. Body: two inertial units. All signals listed by E.
- Safety functions run on a safety controller separate from the gait computer. Performance levels come from D's risk assessment (ISO 12100, ISO 13849-1); E designs to them.
- Emergency stop: cutter stops, legs lock hydraulically in place, engine stops. It must never let a loaded leg sink.

## 7. Package B outputs others rely on
- Slew cylinders 140/90 x 0.87 m on a 0.65 m lug radius, base pins at x = -0.75, y = +/-0.65 (A). Slew relief 140 bar: holds 147 kNm, opens by 245 kNm. Side load at the tool can reach 47-66 kN before it opens (C).
- Leg valve banks, 55 kg each, on the hip frame beside each yaw axis; a 50 l accumulator at each corner (A).
- Arm supply 320 bar with 350 bar port reliefs: 400 l/min with the cutter off, 130 l/min while cutting. A holding valve on every arm cylinder (C).
- 1 095 l HVLP 46 in total, 480 l in the tank; 550 l fuel. Accumulators dump on stop (D).
- Per leg: 5 CAN valve sections, pilots SE1/WE1 from the gait computer, SE2/WE2/V1 from the safety controller. A landing test must pass before the next leg lifts; safety reaction 0.10 s (E).
