# Interface document, revision P2-3.21 (design freeze for Phase 2 review) (lead-owned; change requests to the lead)
Status: coordinate system and rules fixed. Concept C4b approved. **Loads and interfaces issued for the Phase 2 packages.**

## 1. Coordinate system (fixed)
Right-handed. X forward (toward rock face), Y left, Z up. Origin: on the ground plane directly under the hip-frame centre at nominal stance. SI units; CAD in mm. Legs L1..Ln front to rear on the left, R1..Rn on the right. Arms: AC = cutting arm, AB = brace/rake arm. Joint names: `<leg>_yaw`, `<leg>_hip`, `<leg>_knee`; `waist_yaw`.
Positive rotation is right-handed about the joint axis; pitch joints positive about +Y.

## 2. Assemblies
HF hip frame (chassis) | LG leg assemblies | TS torso and cab | AC cutting arm and tool | AB brace arm | PW power and fluid | CS control and sensors.

## 3. Machine data (params.yaml `machine` governs if anything here differs)
**Mass budget, kg.** Items below plus 4 619 ballast and 445 fasteners, paint and markings make 73 740 ready to work. Loads are taken at the 76 500 ceiling (D-22).
| Assembly | Base | Owner | Contents |
|---|---|---|---|
| LG eight legs | 27 656 (3 457 each) | A structure 2 242, B cylinders and services 1 215 per leg | coxa, femur, tibia, foot, pins; cylinders, valve block, hoses, sensors |
| HF hip frame, access, guards, water | 12 163 | A | frame 10 663; the rest 1 500 (fire kit and guards per D) |
| TS torso frame; cab; slew set | 4 757; 2 400; 1 612 | A; D; A | slew ring, slew cylinders (B sizes them), lock pin, hose loop |
| AC cutter; hitch; stick; boom | 3 650; 400; 2 700; 3 500 | C | |
| AB rake arm (bracing has no stability value, D-13) | 2 658 | C | |
| PW power | 6 600 (limit now 7 100, D-30) | B | engine set 1 450, cooling 885, pumps 575, fuel and DEF 650, oil and tank 1 350, central valves 1 690 |
| CS electrics and controls | 580 | E | |

**Positions, m.** Feet x = +4.50, +1.33, -1.83, -5.00; y = +/-3.40. Yaw axis (vertical) y = +/-1.45. Hip pitch pin y = +/-1.90, z = 1.70 in the nominal stance. Femur 2.00, tibia 1.80 (knee pin to foot ankle at ground level; foot height inside this length). Waist axis x = 1.00, y = 0; slew ring plane z about 2.15; range +/-40 deg. Cab centre (0.9, 1.15, 3.9). Cut points: params `tool.cut_points`.

**Leg cylinder linkage (D-9, fixed).** Angles in the leg plane, 0 = outward horizontal, femur angle = th.
- Hip (2 off, side by side): base pin on the coxa 0.60 m from the hip pin, at 65 deg above horizontal: 0.25 m outboard, 0.54 m up. Lug on the femur axis line 1.60 m from the hip pin. Bore 190, rod 130, stroke 0.59 m; pin-to-pin 1.143-1.729 m. Short-built custom cylinder, 0.55 m dead length (CR-B7).
- Knee (1 off): base pin 1.60 m from the knee pin toward the hip, lug 0.52 m from the knee pin on the tibia, with a combined offset of -5 deg between them. Bore 220, rod 160, stroke 0.58 m; pin-to-pin 1.275-1.855 m.
- Yaw (2 off): 0.32 m effective arm, +/-35 deg.

**Leg pose envelope.** Reach 1.30-1.87 m from hip pin to ankle at full W1 load, 0.97-2.01 m in the other released manoeuvres (E checks their pressures); ankle 0.77-2.63 m below the hip pin; swing foot lift 0.65 m; yaw +/-35 deg; femur -26 to +31 deg. Neighbouring legs interlocked at 50 deg closing yaw angle (D-11). Body held 0.20 m uphill on slopes (D-10). Stride 1.0 m.

## 4. Loads (phase2/loads/loads.json; quasi-static, Phase 4 will confirm dynamics)
| Case | Load |
|---|---|
| W1 worst leg walking, 1.3 dynamic factor included | 250 kN vertical with 118 kN horizontal in any direction (package A sized for 263) |
| W4 one leg lost on 25 deg at the 21 deg lean trip, 0.05 g included, static | 315 kN vertical; 0.38 x that horizontal (package A sized for 373 static; W4D sudden loss 485, accidental) |
| W5 one more foot not bearing, static | 333 kN |
| Hip / knee / yaw torque (W1) | 778 / 371 / 273 kNm |
| Hip cylinder, each; knee cylinder | +691 / +14 kN; +751 / -533 kN (push +). Pressures: W1 hip 244, knee 298, yaw 278 bar; W4 hip 265, knee 247 |
| Hip pin; knee pin; moment on kingpin set | 1 658 kN; 1 028 kN; 891 kNm |
| M1 cutting, 1.25 factor included | 91.7 kN resultant at the tool, any direction; foot 184 kN with 49 kN shear |
| M2 stall, 1.25 factor included | 141.4 kN resultant at the tool, any direction; foot 212 kN with 66 kN shear |
| Slew ring: tool overturning; dead load | M2 909 kNm; 381 kNm from 23 075 kg |
| Slew torque if locked: M1; M2 | 486; 749 kNm (passive relief must open first; B sets it) |
| ROPS (ISO 3471 crawler row above 59.5 t) | lateral 765 kN and 155 kJ; vertical 1 500 kN; longitudinal 612 kN |
| Design life (A-LIFE-1) | 5 000 h: 0.68 million steps per leg, 3 000 h cutting |
| Lifting / recovery pull | 1.5 factor / 793 kN |

Design limits: params `structure_common` (180 MPa at S690 welds, 320 bar design, 350 bar relief). Fatigue is to be checked separately, not assumed.

## 5. Power and fluid
- One diesel, HVO-capable, Stage V. Volvo Penta TAD1183VE, 315 kW (CR-B3); 276 kW needed when cutting, 279 kW walking level (B, repair 1).
- Leg circuit 320 bar design, 350 relief. Passive load-holding valve on every leg cylinder port. Cutter circuit separate: 150 kW, 330-350 l/min, 380 bar maximum (S2b). Oil HVLP 46.
- Low-voltage supply 24 V DC. Power take-off for the cab: 24 V, up to 6 kW including air conditioning compressor drive if electric (D confirms).

## 6. Data
- Each leg: 3 joint angles (redundant), 7 cylinder-side pressures (CR-B4), foot contact. Tool: chain pressure and speed. Body: two inertial units. All signals listed by E.
- Safety functions run on a safety controller separate from the gait computer. Performance levels come from D's risk assessment (ISO 12100, ISO 13849-1); E designs to them.
- Emergency stop: cutter stops, legs lock hydraulically in place, engine stops. It must never let a loaded leg sink.

## 7. Package B outputs others rely on
- Slew cylinders 140/90 x 0.87 m on a 0.65 m lug radius, base pins at x = -0.75, y = +/-0.65 (A). Slew relief 140 bar: holds 147 kNm, opens by 245 kNm. Side load at the tool can reach 47-66 kN before it opens (C).
- Leg valve banks, 62 kg each, on the hip frame beside each yaw axis; a 50 l accumulator at each corner (A).
- Arm supply 320 bar with 350 bar port reliefs: 400 l/min with the cutter off, 130 l/min while cutting. A holding valve on every arm cylinder (C).
- 1 095 l HVLP 46 in total, 480 l in the tank; 550 l fuel. Accumulators dump on stop (D).
- Per leg: 5 CAN valve sections, pilots SE1/WE1 from the gait computer, SE2/WE2/V1 from the safety controller. A landing test must pass before the next leg lifts; safety reaction 0.10 s (E).

## 8. Agreed between packages (P2-1.2)
- **Frame and torso (A):** recess the torso spine front to x = 4.85 m for |y| < 1.05 m (CR-C1). Torso deck steps down to z = 2.95 m for y > 0.40 m; cab centre (0.9, 1.15, 3.9) (CR-D2). Walkway and ladder between L2 and L3; each cab corner mount carries 869 kN pull and 316 kN shear (CR-D3).
- **Arm loads on the torso (C):** shoulder pin 1 469 kN per side at (1.90, z 3.00) with 141 kN sideways; lift cylinder bases 814 kN each at (2.44, +/-0.44, 2.41); rake post at (2.10, -1.15), 312 kNm. Walking pose: drum at x 4.20, z 2.80.
- **Feed force (B, C, E):** a pose-dependent limiter on the arm cylinders keeps the tool within M2 (CR-C3). Its response must be shown.
- **Tanks (B, D):** remote shut-off valves on every oil and fuel outlet (CR-D4).
- **Safety reaction (B, E):** wired pressure sensors to corner safety controllers, 85 ms calculated; trigger is a 10 bar pressure mismatch, not cylinder movement; pilot coils without freewheel diodes; pressure tap on each SE and WE pilot line; yaw damping in the valve or corner node (CR-E4).
- **Dust water:** 700 l tank, one refill per shift (D-12).
- **Batteries and second alternator** are in E's mass and cost, not B's (CR-E6).

## 9. Safety decisions from package D (P2-1.3)
- **Corner safety controllers serve diagonal leg pairs** L1+R4, L4+R1, L2+R3, L3+R2, so one failure cannot drop neighbouring legs (CR-D5; E, B).
- Lean limit 21 deg from gravity (CR-D8); the 0.20 m uphill shift is monitored (E). Hip reliefs within 5 % (B).
- Leg release, load holding and landing proof stay at PL e. The lost-leg margin is not credited.
- Feed limiter at 141 kN, feed at most 20 mm/s (CR-E7). Fixed arm reliefs cannot cap the push in every direction (up to 523 kN in some poses, CR-B9), so **the limiter must reach PL e**: three load pins with two channels each into the safety controllers (E). Drum speed 45-65 rpm (B, C).
- Escape ladders both sides: L2-L3 and R2-R3 (A).
- **Test-programme rule, needs client agreement at the gate:** nobody on board above 10 deg until D's three conditions in its report are met.
- Hip reliefs are bench-set at 341 bar and sealed, opening 332-350 bar (B).
- Two B&R X20 safety controller sets with paired sensors carry SF01, SF03 and the limiter (E). Series holding valves carry SF02 (B). Separate WE1 and WE2 supplies and a pilot drain per leg (CR-E8).
- Walking on seven legs is limited to 10 deg; above that the machine locks and is recovered (CR-E9).
- Uphill-shift monitor trips at 0.16 m; body shift along a 0.5 m step is 0.51 m (E). A second independent shut-off in the arm supply completes the limiter's second channel (CR-E12, B).
- Yaw holding is PL d; no shared part may serve all legs of one side (B, E). The feed-speed trip and arm spool position checks are PL e (C, E, B); six line flow caps hold a jammed spool to 25 mm/s and 112 kN (D-23).
- Escape: rear door is the main route, with a step, valve cover and self-dropping ladders (CR-D10; A, B). The left door counts only from -5 to 0 deg slew.
- **Mass band (D-22):** 72 t minimum when cutting (empty water, 30 % fuel), 76.5 t maximum ready to work. Removable ballast up to 6.5 t, low and rearward on the hip frame (A).
- **Multi-leg lowering trip SF02b (E, B, D):** PL e, reference held only in the safety controllers, yaw included. No crewed walking before it is proven on the rig (D-26).
- **Arm feed shut-off (B, E):** two supply valves in series, each with its own coil supply. AV1 and AV2 are on another branch and are not a channel (D-27).
- **Accidental tool force 200 kN, once (A, C, H):** three feed spools jammed together. The machine slides but does not tip.
- **Leg-loss case for hydraulics (B, E):** settled 356 kN, peak 463 kN, at poses allowed by the 280 bar rule. The structure stays sized for 373 and 485.
- **Feed-force limiter (C, E):** trips at 87 kN push at once, or 75 kN as a 1.0 s mean; feed stopped in 60 ms; PL e (D-29).
- **Leg plates, yaw brackets and bulkheads behind them, ankle neck: package G** (`phase2/G_leg_structure`). Package A keeps the frame, slew ring, torso, ballast, pins and bushes.
- **Knee cylinder (B, G, E):** stroke 0.64 m, pin length 1.305-1.945 m, base pin 1.66 m from the knee (CR-B17).
- **Space for package B's larger cooler (3.6 m2), 76 mm prefill ring and second 32 l accumulator (A):** CR-B21.
- **Leg port flow limits (B, E), values provisional until the command check is designed (D-32):** hip pair 38, knee bore 38, knee rod 19 l/min, yaw 22 mm/s; opened to knee 66 l/min and yaw 59 mm/s under 10 deg by two valves, one per safety set. Only the leg whose turn it is gets fast flow (D-30).
- **Cutting arm structure: package H** (`phase2/H_arm_structure`): boom, stick, hitch, horn, lugs, pins, welds, hose routes. Package C keeps cutting loads, output, limiter and arm hydraulics.
- **Operator inside while walking (client decision, D-31):** outer roll frame on the hip frame, designed by D with mounts by A; clear of legs, arm slew, ladders, valve banks and escape routes. Lean and slope functions PL e, wind PL d (E). Radio walking stays for slopes above 10 deg, trials and recovery.
- **Level gait (B, E):** stride 1.1 m, swing 0.80 s, transfer 0.53 s; press-down of the landed leg at 170 l/min.
- **Roll frame (D, A, H, E), D-33:** two hoops and front pads, bolt-off, 8.4 m wide, 5.3 t. The boom is a needed roll stop. Torso locked at zero slew with crew aboard while walking. Loads and positions in `phase2/D_cockpit_safety/report.md`.
- **Hydraulics after repair 4 (B, E, A), D-36, D-37, provisional until review C:** knee rod gets 49 l/min during press-down; next leg ready 0.40 s level, 0.50 s on slopes, inside the 0.53 s transfer. Limiter standstill test takes 67 s and is done while the body is levelled, before levelling back. Levelling takes 35 s each way. Feed supply 185 bar; slew damper needs both lines at 70 bar. Engine Cummins X12, pumps in line, cooler 4.1 m2: package A checks space.
- **New arm (H, A, B, D, E), D-38, provisional until review D:** one stick cylinder 260/180, tilt cylinder 240/140, wrist and tilt load pins 140 mm, arm to cab 100 mm with no tolerance left. Shoulder pin 1 565 kN a side at M2, 2 119 kN at the accidental 200 kN. Geometry and forces in `phase2/H_arm_structure`. In a roll the parked boom resists only 99 kN backwards (0.54 m free travel) and 207 kN downwards square to its length: the roll frame proof must be rerun with this.
- **Mass plan (all), D-40:** live total 88.6 t. Limits: frame and torso with hook ring and roll frame mounts 22 300 kg together (A, G); roll frame about 4 200 kg in S960 (D); rake arm 2 120 (C); leg cylinders with bored rods 1 240 kg less (B); no strength limit is relaxed for this.
- **Cylinders and tanks (B, C, H, A, D), D-42, provisional:** bored rods; shared feed cap 10 l/min; feed supply 194 bar (186 to 202); holding valve relief 380 bar; stainless tanks 2.5 mm with two suction wells. Replaces the 185 bar and 12 l/min above.
- **Feed cap and rake arm (B, C, E, H, D), D-46:** shared feed cap 12 l/min again, replacing 10. Rake arm 2 097 kg; walking park: boom 36, stick -68, swing 4 deg inwards, top 5.41 m, front x 5.99; interlocked by package E before walking. Upright park only for cutting.
- **Landing on slopes (B, E, A), D-47, provisional:** press-down 114 l/min over 10 deg, 170 below; slope transfer 0.60 s; LV1, LV3 and pressure switches proven before walking on a slope.
- **Roll frame, new shape (D, A, E), D-48:** S960, 5 327 kg. Pads x -4.54 and -1.16 at z 5.90, x 3.10 at z 6.40, all y +/-4.20. Foot forces with 1.25, vertical / sideways / lengthways: mid 4 371 / 2 721 / 518 kN, rear 2 288 / 1 771 / 1 611 kN. Cooler moves about 0.03 m; right nose camera to x 5.10, z 1.25; set-backs grow by 0.5 m.
- **Legs (G, A, B, E), D-50:** ankle ball 1.53 m below the hip pin when the hip pin stands 1.70 m above ground; foot height 0.17 m. This replaces "ankle at ground level" above. Three bay variants: L1/R1, L2/R2, L3/L4/R3/R4. Kingpin 1 538 kN.
- **Slope walking (E, B, G), D-52:** body shifted 0.30 m uphill on slopes up to 25 deg, trips 0.26 and 0.34 m; 0.18 m when crossing a 0.5 m step. Body not lowered.
- **Leg plates (G), D-51:** tapered coxa, femur and tibia in work in `G_leg_structure/taper/`; the filed parts stay valid until those are reviewed. All pin positions and outer envelopes unchanged.
- **Stress reading (A, G, H, I), D-53:** 180 MPa is judged on mid-plate stress at the smaller of one plate thickness or half a thickness plus 12 mm from the weld toe, on two meshes, finest at most 30 mm at the governing corner. Toes by fatigue. Report surface stress beside it.
- **Pins (G, H, B):** every main pin gets a stated fit. Check stress and life with the pin tight and with the largest play the fit allows after wear.
- **Limits from package E, repair 3 (B, G, F), D-57, D-58, provisional:** W4D 485 kN stays, check 498 as a sensitivity. Side moment on a leg at most 299 kNm x cos(yaw) plus the relief's own rise. Limiters hip 28, knee bore 44 / 78 l/min. Wind limits on 25 deg: 76.5 t 25 m/s, 78 t 20, 80 t 10.
- **Sudden loss of a leg (G, A), D-63:** W4D is 520 kN once (was 485), against the same 537 MPa. Allow 76 mm of foot movement when the yaw relief opens.
- **Design mass 90 t (all), D-66, provisional:** foot loads W1 293 kN, W4 440 kN settled, W4D 580 kN once; sideways shares as before. These replace 263, 373, 485 and 520 above for all NEW work. Stress limits, 5 000 h (arm 3 000 h) and 25 deg unchanged. The fixed torso trial is closed, the slewing torso stays (D-65).
- **Leg cylinders at 90 t (B, G, E), D-67:** bore/rod hip 200/140, knee 230/175, yaw 170/115 mm; barrels about 12 mm wider. Side moment on a leg at most 341 kNm x cos(yaw) plus the relief's own rise. Reliefs 332 / 332 / 304 bar unchanged.
- **Stress reading at crossings (A, G, H), D-68:** in shell models leave out only points inside half the thickness of the crossing plate; read from its weld toe outwards. If this decides a pass, a solid model with the welds must confirm it.
- **Fatigue rules (A, G, H), D-70, D-71:** count walking AND cutting for every part that carries both. Stress range at the weld toe extrapolated from 0.4 t and 1.0 t. Butt joints in one plane are welds unless the parts list says the plate is cut in one piece. Class 100 only for full penetration welds, 90 for fillets that carry load, 71 or lower for roots that cannot be welded from inside; all TO VERIFY at source. Damping 5 %. Slew angles in cutting: 85 % of the time equally at -8.6, 0, +8.6 deg, 15 % at +/-37 deg (assumption).
- **Load cases (A, G):** all eight feet from the same instant, no foot pulling on the ground, friction kept.
- **One-time loads:** (mid / 650)^2 + bending / 975 at most 1, and the weld throat checked.
- **Roll frame at 90 t (D, A), D-72:** 5 583 kg, front pads at z 6.50. Foot forces with 1.25, vertical / sideways / lengthways: mid 4 365 / 2 754 / 555 kN, rear 2 292 / 1 772 / 1 638. Slew joint, forces at the same moment, vertical / side kN and moment kNm: pressing 3 481 / 922 / 6 429; pulling in rolls 1 374 / 111 / 1 856; pulling in a forward fall 1 668 / 1 247 / 3 981. Largest sideways 3 361 kN. These replace the P2-3.5 values. Rear step: cut the outer corner 100 x 100 mm, full depth kept.
- **Who owns what at bay L2/R2 (A, G), D-73, corrected:** package A owns ring gusset, ring seat and ring drum everywhere, also inside bay L2/R2 ("bay 1" in package A's output, which counts from zero); package G owns all other bay plates and brackets. Whoever changes a shared edge tells the lead first.
- **Kingpin housing tube (G, A), D-75:** outside 270 mm, bore 200, z +/-0.281 to 0.450 m from the hip pin level, welded to both bracket plates and the ribs. Package A puts it into its frame model.
- **Cutting pattern for life (A, G, H), D-76:** slew 0 / +8.5 / -8.5 deg for 85 % of the time in equal parts, the other 15 % at 37 deg, all on ONE side (worst side); one sensitivity run at 30 %. Hard rock trip 94 kN (B, E, H).
- **Cutting load for life (H, A, G, E), D-78:** 0.81 of the mean cutting force with 50 % swing, plus 5 % of the mean each at 4 x and 5 x drum speed, 57 rpm, 5 % damping; check 53 rpm too. Report the full mean beside it. Package E must build the push easing, watch it, and bar 60 to 75 rpm.
- **Roll frame feet, provisional (D, A), D-79:** the P2-3.15 foot forces are too low. Until package D files new ones, with 1.25 included, vertical / sideways / lengthways: mid 6 100 / 3 250 / 1 400 kN, rear 3 700 / 1 800 / 1 750 kN, verticals +/-20 %. Package A leaves the roll frame feet to the end. Slew joint forces of P2-3.15 stay.
