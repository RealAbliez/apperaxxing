# Package B: actuators and power
Params P2-0.4, INTERFACES P2-1.3. Run `python calc.py` (35 s) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **All results are quasi-static calculations with leg inertia included. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions
- **R07 is met, with 2-10 % in hand.** Limits are 0.255 m/s level, 0.105 up and 0.110 down 25 deg, with 1.0 m stride and the full 0.44 s landing test. The first rerun failed. Three changes fixed it: a shaped foot path, a third spool on the knee rod, and larger knee and prefill hoses.
- **Every loaded cylinder port now has two holding valves in series, on separate pilots.** Either holds the leg. SF02 reaches PL e by numbers only. **It stays at PL d until package E has a PL e controller** and an assessor agrees.
- **Error corrected.** My 14-16 bar pilot could not have opened the prefill valves. They need 135 bar.
- **CR-D6: three of four parts are met. Fixed arm reliefs do not cap feed force at 216 kN in every direction.** They cap each cylinder at 214 kN square to its lever. Along lines close to all three joints the arm can still push 523 kN. Package D must reassess EX4 (section 6).
- **No series cylinder fits the leg.** All three need short custom builds.
- **Central valves are 342 kg over their line.** The power total still passes.

## 2. Leg circuit
![Circuit](circuit.png)

| State | What happens |
|---|---|
| Swing | V1 shuts off the stance rail. Both holding stages (HV) and the prefill valves (PF) are piloted open. All bores and hip rod 2 float on a 12-16 bar prefill rail. Hip rod 1, knee rod and yaw rods are driven from the swing rail |
| Landing, 0.27 s | WE drops and PF seat. V1 opens and preloads the leg. Bore pressure must rise and hold. One holding stage is vented and tested by itself: A on one step, B on the next |
| Transfer, to 0.44 s | The next leg unloads. Its PF can open only below about 41 bar in the bore, so a loaded leg cannot be released by the pilot |
| Stance | S1-S5 meter from the stance rail (300 bar walking, 320 cutting) |
| Power loss | All pilots and V1 spring shut |

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 pilot-to-open checks (19 per leg), Rexroth ZSF prefill valves, M-3SEW 6 pilots.

### Flow and power
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.75 / 0.44 / 4.75 | 0.93 / 0.44 / 10.9 | 0.93 / 0.44 / 10.9 |
| Swing rail, mean / peak l/min | 369 / 1 362 | 175 / 675 | 143 / 496 |
| Swing pressure needed (rail holds 167 or more) | 151 bar | 140 | 124 |
| Stance rail, l/min incl. preload | 258 at 159 bar | 312 at 229 | 190 at 228 |
| Spare pressure to lower the foot | 12 bar | 23 | 10 |
| Hydraulic power, swing + stance | 111 + 68 kW | 52 + 119 | 43 + 72 |
| **Engine, incl. 35 kW auxiliaries** | **241 kW** | **233 kW** | **168 kW** |
| Landing test plus prefill opening, s | 0.39 | 0.48 | 0.48 |
| Longest transfer that still meets the speed, s | 0.46 | 0.53 | 0.59 |

- On the slope the real transfer is 0.48 s, not 0.44. The speed is still met.
- If every cylinder were fed at full area, the pumps would need 2 235 l/min mean and 4 401 peak.
- **0.65 m lift (0.5 m steps):** 0.14 m/s level, 0.055 up. **Sidestep on 25 deg:** 0.049 m/s. R07 is read as normal walking.
- The second holding stage costs about 4 bar of the lowering pressure and no engine power.
- The leg yaw swings at 3.7 Hz on its oil. Pressure-feedback damping with 15 ms delay or less is needed in the valve or corner node.

## 3. Pressures and the port reliefs
| Case, bar | Hip | Knee | Yaw |
|---|---|---|---|
| Level, every pose, 1.3 factor | 110 | 67 | 58 |
| 25 deg, every pose, 1.3 factor | 222 | 190 | 270 |
| W1 (`loads.json`) | 270 | 301 | 283 |
| 25 deg, one more leg lost | 265 | 173 | 276 |
| W4 (`loads.json`) | 304 | 248 | - |

**Leg port relief (RV5): 341 bar, proved to open between 332 and 350 bar.**

| Setting | Opens at | Against W4 (304) | Against D's lean trip (326; 331 with sensor error) | Against part rating (350) |
|---|---|---|---|---|
| 350 +/-5 % | 332-368 | 9 % above | passes | **fails** |
| 333 +/-5 % | 316-350 | 4 % above | **fails** | passes |
| **341 +/-2.6 %** | **332-350** | **9 % above** | **passes, 0.3 % on 331** | **passes** |

- **Valve:** Rexroth DBDS 4 K1X with the 420 bar spring (RE 25710). The data sheet prints no tolerance. The tolerance is therefore reached by setting every cartridge on a test bench, rejecting any outside the window, sealing it, and checking it again in the machine with the leg pressure sensors. My assumed error stack is 5 bar (root sum square) to 10 bar (plain sum), against 9 allowed. It meets D's 5 %.
- **Yaw rods** use Rexroth DBDS 20 K1X at 320 bar +/-5 %, because a small relief could not stop a swinging leg after power loss (408 bar peak against 333).

## 4. Load holding
### One valve fault on a stance leg
Reaction chain from package E: 10 bar mismatch 16 ms, sensor 3, controller 10, output 1, pilot 15, seat 40 = **85 ms**. My 5 mm movement trigger is withdrawn. The seat time is assumed; no maker states it.

Load kept when a spool sticks open to tank or a hose bursts, worst reach, after 85 / 100 / 200 ms:

| Leg | E's stiffness, 14.8 MN/m | Bare rock, 100 MN/m (D) |
|---|---|---|
| Heavy leg, 197 kN | 80 / 77 / 54 % | 64 / **57** / 15 % |
| Light leg, 124 kN | 75 / 71 / 42 % | 54 / **46** / 0 % |

**D's design value of 57 % at 100 ms holds for the heavy leg, not the light one.** The leg drops 4-6 mm. After 200 ms too much is lost, so the 85 ms must be proved.

| Other single fault | Effect |
|---|---|
| 300 bar on the rod side by mistake | Heavy leg keeps 67 % at 14.8 MN/m, 29 % on bare rock. Light leg keeps 47 % and **lifts off bare rock** until the valves shut |
| RV5 stuck open | 1.5 mm orifice limits it to 19 l/min; P1 makes it up. Without make-up the leg empties in 1.0-2.3 s |
| RV8 stuck open | The other yaw cylinder holds: 246 bar static. A 1.3 transient (413) would let the leg yield sideways, not drop |
| Any HV, pilot, controller or drain fault | The other stage holds |
| PF broken after landing | That leg is lost. Its seat is held shut by the load and proved at each landing |

### Performance level (SF02, PL e needed)
Method and formula from package E's `calc_safety.py`; my copy reproduces E's 7.5e-7.

| Case | Channels, years | PFHd per hour | PL by numbers |
|---|---|---|---|
| E's result, one valve per port | 22 / 16 | 7.5e-7 | d |
| **Chosen: two stages, 600-year valves, 99 % coverage, 1e-8 controller** | **57 / 60** | **5.6e-8** | **e** |
| Same, all parts 20 % worse | 45 / 48 | 6.9e-8 | e |
| Valve class 300 years (over 2 470 h a year) | 34 / 35 | 9.4e-8 | e, 6 % left |
| Coverage 95 % instead of 99 | 57 / 60 | 8.2e-8 | **d** |
| Common cause 5 % instead of 2 | 57 / 60 | 1.1e-7 | **d** |
| Controller as today (PL d, 2e-7) | 57 / 60 | 2.5e-7 | **d** |

- 600 years is Rexroth's class for 250 000-500 000 movements a year (RE 08012). We have 405 000 at 2 000 h a year. **Danfoss has not confirmed it for the 4CK300.**
- The second channel needs a certified output, not a plain relay, to cut the SE1 supply.
- PF, RV5 and the cylinder itself have no second stage. An assessor must accept them as proven at each landing or excluded.

### Pilot supplies and neighbouring legs (CR-D6)
Each diagonal pair (L1+R4, L4+R1, L2+R3, L3+R2) has its own controller, filtered 135 bar supply and drain for SE2 and WE2. SE1 and WE1 of all legs use a separate supply and drain.

| Check of 75 faults | Diagonal pairs | One group per corner (before) |
|---|---|---|
| Single faults that release two neighbours | **0** | 0 |
| Fault pairs that do so through controls or pilots | **0** of 2 775 | 16 |
| Fault pairs that do so through two broken PF seats | 6 | 6 |

This is a logic check of the listed faults, not a common-cause analysis. Dirty oil still reaches all legs.

**Power loss.** No controller is needed. A leg stopped at full swing speed runs on 148 mm. The support margin is 2.56 m on the level with two legs up, 0.91 m with a third lost.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 540 | 220/160 x 580 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 765 | 700 | 569 | 237 |
| Buckling factor at 350 bar (rod alone) | 11 | 15 | 13 | 2.6 |
| Peak speed, m/s; travel in 5 000 h | 0.31; 98 km | 0.37; 157 km | 0.34; 204 km | - |
| Spare stroke each end, mm | 11 | 5 | about 26 | 20 |
| Dead length: available / Liebherr series, m | 0.54 / 0.72-0.75 | 0.70 / 0.80 | 0.47 / 0.62 | - |

**The series cylinders are 0.10-0.18 m too long.** Package A estimates 0.48 m for the hip and 0.56 m for the knee is enough for a custom build. A maker must confirm it before the leg geometry is frozen. Cushions act only at the last 5-11 mm of hip and knee stroke, so the software must keep the legs inside it.

## 6. Slew, cutter and arm limits
- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 96 needed (114 at M2) and opens by 245 kNm, 47-66 kN at the tool.
- **Cutter:** pump cut-off 330 bar, reliefs 345 and 350. The highest chain force is 79.1 kN against 80.

**Fixed arm reliefs (RV9), agreed with `arm_data.json`.** One sealed Rexroth DB 20 K2 cartridge per port, between spool and holding valve, +/-5 % and +4 bar at 130 l/min.

| Port | M1 needs | 216 kN at | Setting (range), bar |
|---|---|---|---|
| Lift push / pull | 195 / 142 | 198 / 222 | 184 (175-197) / 156 (148-168) |
| Stick push / pull | 59 / 191 | 118 / 276 | 66 (63-73) / 202 (192-216) |
| Tilt push / pull | 75 / 167 | 127 / 242 | 80 (76-88) / 177 (168-190) |

- M1 is met at every pose, except lift push in 3 of 64 cases near the toe.
- **What C and D assumed:** 216 kN is the push square to one cylinder's lever. That holds (214 kN).
- **What fails:** when the push line passes close to all three joints, the cylinders barely feel it. The static push then reaches 523 kN, and exceeds 216 kN in 13-20 % of poses and directions. Without reliefs it is 1 330 kN and 85 %.
- **No fixed setting solves this.** Capping every direction at 216 leaves 30 kN in the weakest direction; rated cutting needs 73.
- **Until D decides,** treat EX4 as needing its load pins and 20 mm/s cap at the higher level. A mechanical force limit at the hitch is the other route.

**Drum speed 45-65 rpm** by pump stroke, closed on a drum speed sensor:

| Speed, rpm | Flow, l/min (share of P2) | Power at rated torque, 22.0 kNm | Most power below 330 bar |
|---|---|---|---|
| 65 | 405 (96 %) | 150 kW | 150 kW |
| 55 | 343 (82 %) | 127 kW | 150 kW |
| **45** | **280 (67 %)** | **104 kW** | **134 kW** |

The pump can do it at rated torque. At 45 rpm output falls by about 31 % at the same cutting force. 65 rpm uses nearly all of P2. KEMROC also lists 60 rpm, and gives no lowest speed. The second and third harmonics stay inside 1.4-3.5 Hz at any speed in the range.

## 7. Engine, fuel, cooling, oil
| Engine need | kW |
|---|---|
| **Cutting at 65 rpm and 150 kW, plus arm** | **269** |
| Level walking / uneven load sharing / resistance doubled | 241 / 271 / 308 |

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm**, diesel or HVO, read at source. 269 kW is 85 % of it, and 94 % of the 285 kW version.
- **Fuel:** 1 386 kWh per shift, 347 l diesel or 365 l HVO. The 550 l tank lasts 1.43 shifts.
- **Cooling at 35 deg C, 400 m:** 206 kW enters the oil on the level. The cooler is 442 kW (oil 237, coolant 142, charge air 63), 16.1 m3/s, 26 kW of fan at full duty.
- **Oil:** 1 103 l. The tank turns over in 45 s, which is short, so it needs an air-separating return.
- **Cold start at -10 deg C:** 897 mm2/s. The pumps accept 1 600, but **the prefill valves are rated only to 800**. Warm the oil to about -8 deg C before any leg moves; the full warm-up takes 12 min.
- **Tank shut-offs (CR-D4):** spring-shut remote valves on all four oil outlets and both fuel lines. A cut line then loses about 34 l instead of 480.
- **Burst hose:** 18 l swing rail, 16 l stance rail, 17 l prefill.
- Batteries and second alternator are now only in package E.

## 8. Mass
| | Calculated, kg | Budget | Status |
|---|---|---|---|
| Per leg: cylinders 1 057, prefill 35, holding 49, hoses 50, sensors 10 | 1 201 | 1 215 | Pass, 1 % |
| Engine / cooling / pumps | 1 427 / 811 / 556 | 1 750 / 930 / 800 | Pass |
| Fuel / oil and tank | 651 / 1 330 | 650 / 1 350 | 1 kg over / pass |
| **Central valves** | **1 462** | **1 120** | **Fails by 342** |
| **Power total** | **6 237** | **6 600** | Pass, 6 % |

The cylinder mass is the project's rule, not a maker's weight. Moving 342 kg from the engine line would shift the mass centre about 0.01 m forward. Hardware is about GBP 1.1 M, an estimate with no quotations.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level | 0.255 m/s | 0.25 | 2 % | Pass by calculation, thin |
| R07 slope up / down | 0.105 / 0.110 m/s | 0.10 | 5 / 10 % | Pass by calculation |
| Relief above W4 hip / W1 knee | 332 bar | 304 / 301 | 9 / 10 % | Pass |
| R08 | Two shut seats per loaded port; 2.56 m | 0 m | - | Pass by design; rig test needed |
| SF02 | PL e by numbers for the valves; PL d with today's controller | PL e | - | **Not met yet** |
| CR-D6 hip reliefs / drum speed / pilot pairs | see 3, 6, 4 | - | - | Pass |
| CR-D6 arm cap | 214 kN per cylinder, 523 in the worst direction | 216 | - | **Fails in 13-20 % of directions** |
| R15 | 1.43 shifts (HVO) | 1 | 43 % | Pass |
| R16 heat | 442 kW cooler | 35 deg C | 15 % on oil | **Not proven:** engine heat and derating data |
| R16 cold | 897 mm2/s | 1 600 pump, 800 prefill valve | - | Pass with warm-up |
| R22 | Real suppliers | - | - | Pass, except custom cylinders and cooler |

## 10. +/-20 %
| Change | Level / up, kW | Swing pressure needed (rail 167) | Spare on lowering, bar |
|---|---|---|---|
| Base | 241 / 233 | 151 | 10 |
| Machine and leg mass +20 / -20 % | 259 / 236; 235 / 222 | **169** / 132 | 11 / 9 |
| Valve and line losses +20 % | 241 / 233 | 161 | 6 |
| Foot lift +20 % | 256 / 239 | 166 | 7 |
| Ground resistance +20 % | 254 / 233 | 151 | 10 |
| Transfer time +20 % | 274 / 234 | **204: fails** | 4 |
| Pump efficiency 0.85 | 253 / 245 | 151 | 10 |

Mass +20 % needs a 50 l swing accumulator (rail holds 178). A 20 % longer transfer on the level fails: the swing has to be too quick.

## 11. Assumptions and TO VERIFY
**Assumed:** pump efficiency 0.90, gearbox 0.97; motor 95 % volumetric and 95 % mechanical; oil stiffness 1.2 GPa; level resistance 0.15; engine heat 45 % to coolant and 20 % to charge air; line losses 3 bar plus the valves; 2 000 h a year; masses of tank, manifolds, pipes and aftertreatment.

**TO VERIFY, most important first**
1. Closing time of 4CK300 and ZSF valves, and their life at 0.7-1.0 million cycles.
2. That CMA200 passes 200 l/min per spool. If it is per section, R07 fails.
3. Short-built cylinders: dead length, mass and price.
4. MTTFd class of the Danfoss checks, and a PL e controller.
5. DBDS 4 opening window of +/-2.6 % over life; DB 20 K2 data sheet.
6. TAD1183VE heat rejection and derating at 35 deg C.
7. EK 160 lowest speed and true flow at 65 rpm.
8. A11VLO260 speed at full stroke, and its successor.

**Change requests**
- **CR-B6 (lead):** raise central valves to 1 465 kg and cut the engine line by 300 and cooling by 45. The power total is unchanged.
- **CR-B7 (A, lead):** accept short custom cylinders, or find 0.10-0.18 m more length at all three joints.
- **CR-B8 (E):** drive SE2 and WE2 from the pair controllers and SE1 by itself; one more pilot tap per leg; let the next leg unload during the proof load, with WE below 36 bar; PL e controller.
- **CR-B9 (C, D):** reassess EX4. The 216 kN cap does not hold in every direction.

**Next step:** build one leg with this circuit. Prove the 85 ms, the vent test, prefill opening and the relief window before ordering eight.
