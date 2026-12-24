# Package B: actuators and power
Params P2-0.6, INTERFACES P2-1.5. Run `python calc.py` (55 s) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **All results are quasi-static calculations with leg inertia included. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions

- **R07 is met with at least 5 % in hand: 0.265 m/s level, 0.110 up and 0.110 down 25 deg,** with the full 0.44 s landing test. The new hip linkage first gave 0.245 and failed. Fixes: a sixth valve section per leg, paired yaw rod checks, a later foot rise, and a swing rail 15 bar higher.
- **It no longer depends on how the CMA200 data sheet is read.** If 200 l/min is per section, not per spool, the limits are 0.265 / 0.110 / 0.100. Five sections would have given 0.095 downhill.
- **Hip relief: the 332-350 bar band still covers W4 (326 bar), with 1.8 % left.** That is thin.
- **A mode-switched arm relief is safe stuck low, not stuck high.** The low settings already lift the arm, so I advise having no switch.
- **CR-E12 is designed: a second arm shut-off closes in 39 ms (55 allowed), 24 kg.** The arm control valve nobody had listed is added, 77 kg.
- **Yaw can reach PL e by numbers with no new valve.** Both yaw ports already have two holding valves. What is missing is a signal to E's PL e units (section 4).
- **Cold start at -10 deg C passes on 180 Ah batteries only with a block heater and warmed oil,** on assumed engine data.
- **Leg 1 214.9 kg of 1 215. Power 6 444 kg of 6 600.** Central valves are 158 kg over their line.
- **SF02 is PL e by numbers only.** No assessor has seen it, and Danfoss has not confirmed the valve life.

## 2. Leg circuit
![Circuit](circuit.png)

| State | What happens |
|---|---|
| Swing | V1 shuts off the stance rail. Both holding stages (HV) and the prefill valves (PF) are piloted open. All bores and hip rod 2 float on a 12-16 bar prefill rail. Hip rod 1, knee rod and yaw rods are driven from the swing rail |
| Landing, 0.27 s | WE drops and PF seat. V1 opens and preloads the leg. Bore pressure must rise and hold. One holding stage is vented and tested by itself: A on one step, B on the next |
| Transfer, to 0.44 s | The next leg unloads. Its PF can open only below about 41 bar in the bore, so a loaded leg cannot be released by the pilot |
| Stance | S1-S6 meter from the stance rail (300 bar walking, 320 cutting) |
| Power loss | All pilots and V1 spring shut |

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 and 4CK120 pilot-to-open checks (15 and 8 per leg), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots. Hip rod 1 has two spools and the knee rod four. The small checks sit on hip and yaw bores, which carry at most 86 l/min against 120.

### Flow and power
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.75 / 0.44 / 4.75 | 0.93 / 0.44 / 10.9 | 0.93 / 0.44 / 10.9 |
| Swing rail, mean / peak l/min | 373 / 1 228 | 182 / 625 | 141 / 425 |
| Swing pressure needed (rail holds 179 or more) | 142 bar | 134 | 105 |
| Stance rail, l/min incl. preload | 267 at 159 bar | 324 at 229 | 189 at 229 |
| Spare pressure to lower the foot | 13 bar | 24 | 11 |
| Hydraulic power, swing + stance | 123 + 71 kW | 60 + 124 | 46 + 72 |
| **Engine, incl. 35 kW auxiliaries** | **258 kW** | **247 kW** | **172 kW** |
| Landing test plus prefill opening, s | 0.39 | 0.44 | 0.46 |
| Longest transfer that still meets the speed, s | 0.50 | 0.59 | 0.59 |
| **Speed limit, m/s (margin)** | **0.265 (6 %)** | **0.110 (10 %)** | **0.110 (10 %)** |

- At 0.2625 m/s the swing rail needs 168 of 179 bar and pump P2 gives 414 of 420 l/min. **The pump and the rail now set the limit, not the valves.**
- If each spool passes only 170 l/min, the limits are 0.260 / 0.110 / 0.110.
- Downhill the real transfer is 0.46 s, not 0.44. The speed is still met.
- **0.65 m lift (0.5 m steps):** 0.155 m/s level, 0.090 up. **Sidestep on 25 deg:** 0.051 m/s. R07 is read as normal walking.
- The second holding stage costs about 4-5 bar of the lowering pressure and no engine power.
- The leg yaw swings at 3.6 Hz on its oil. Pressure-feedback damping with 15 ms delay or less is needed in the valve or corner node.

## 3. Pressures and the port reliefs
| Case, bar | Hip | Knee | Yaw |
|---|---|---|---|
| Level, every pose, 1.3 factor | 103 | 69 | 59 |
| 25 deg, every pose, 1.3 factor | 207 | 198 | 275 |
| W1 (`loads.json`) | 252 | 314 | 288 |
| 25 deg, one more leg lost | 247 | 181 | 281 |
| W4 at the 22 deg lean trip (`loads.json`) | 326 | 319 | - |

**Leg port relief (RV5): 341 bar, proved to open between 332 and 350 bar.**

| Setting | Opens at | Against W4 hip (326) | Lean sensor 0.8 deg wrong (about 331) | Against part rating (350) |
|---|---|---|---|---|
| 350 +/-5 % | 332-368 | 2.0 % above | passes | **fails** |
| 333 +/-5 % | 316-350 | **fails** | **fails** | passes |
| **341 +/-2.6 %** | **332-350** | **1.8 % above** | **passes, 0.3 %** | **passes** |

- **The band works only because every cartridge is bench-set.** If W4 were 2 % higher, the lowest one would open. The hip would then sink slowly, about 80 mm of cylinder a minute, not drop.
- **Valve:** Rexroth DBDS 4 K1X with the 420 bar spring (RE 25710). The data sheet prints no tolerance. The tolerance is therefore reached by setting every cartridge on a test bench, rejecting any outside the window, sealing it, and checking it again in the machine with the leg pressure sensors. My assumed error stack is 5 bar (root sum square) to 10 bar (plain sum), against 9 allowed. It meets D's 5 %.
- **Yaw rods** use Rexroth DBDS 20 K1X at 320 bar +/-5 %, because a small relief could not stop a swinging leg after power loss (409 bar peak against 333).

## 4. Load holding
### One valve fault on a stance leg
Reaction chain from package E: 10 bar mismatch 16 ms, sensor 3, controller 10, output 1, pilot 15, seat 40 = **85 ms**. My 5 mm movement trigger is withdrawn. The seat time is assumed; no maker states it.

Load kept when a spool sticks open to tank or a hose bursts, worst reach, after 85 / 100 / 200 ms:

| Leg | E's stiffness, 14.8 MN/m | Bare rock, 100 MN/m (D) |
|---|---|---|
| Heavy leg, 197 kN | 81 / 78 / 56 % | 64 / **57** / 14 % |
| Light leg, 124 kN | 76 / 72 / 44 % | 54 / **46** / 0 % |

**D's design value of 57 % at 100 ms holds for the heavy leg, not the light one.** The leg drops 4-5 mm. After 200 ms too much is lost, so the 85 ms must be proved.

| Other single fault | Effect |
|---|---|
| 300 bar on the rod side by mistake | Heavy leg keeps 67 % at 14.8 MN/m, 26 % on bare rock. Light leg keeps 47 % and **lifts off bare rock** until the valves shut |
| RV5 stuck open | 1.5 mm orifice limits it to 19 l/min; P1 makes it up. Without make-up the leg empties in 1.0-2.4 s |
| RV8 stuck open | The other yaw cylinder holds: 251 bar static. A 1.3 transient (421) would let the leg yield sideways, not drop |
| Any HV, pilot, controller or drain fault | The other stage holds |
| PF broken after landing | That leg is lost. Its seat is held shut by the load and proved at each landing |

### Performance level (SF02, PL e needed)
Formula from package E's `calc_safety.py`.

| Case | Channels, years | PFHd per hour | PL by numbers |
|---|---|---|---|
| **All seven loaded valves a stage, 600-year class, 99 % coverage, 1e-8 controller** | **52 / 55** | **6.1e-8** | **e** |
| Same, all parts 20 % worse | 41 / 44 | 7.6e-8 | e |
| Valve class 300 years / coverage 95 % / common cause 5 % | 31-55 | 0.9-1.2e-7 | **d** |

- Package E adds its sensors and units and gets 8.1e-8 for hip and knee.
- 600 years is Rexroth's class for 250 000-500 000 movements a year (RE 08012). We have 405 000 at 2 000 h a year. **Danfoss has not confirmed it.** A valve life test (B-TS-02) is now in the parts list. Money buys the evidence; it does not make the rating certain.
- PF, RV5 and the cylinder have no second stage. An assessor must accept them as proven at each landing or excluded.

### Yaw holding (sideways): decision for the lead and package D
Yaw stays PL d because a yaw loss does not show in the foot load, so E's PL e units never see it.

| Option | PL by numbers | Mass | Pressure |
|---|---|---|---|
| Today: two yaw stages, leg-pair controller only | d | 12 kg a leg, 96 kg in all, already counted | 2.4 bar of the swing rail; no speed lost |
| **Add signals:** yaw bore pressures to channel A, yaw angle to channel B | **e, 6.7e-8** (channels 73 / 46 years) | No hydraulic parts. 16 pressure and 8 angle signals for E; its mass is E's to give, and E has 1 kg left | none |
| Same, coverage 95 % or common cause 5 % | d | | |
| One yaw stage only, if D accepts less | not rated | saves 96 kg | gains 2.4 bar |
| Brake on the yaw axis | not worked out | must hold 283 kNm and release for every step; no product sought | none |

- **If one stance leg holds nothing on 25 deg,** the others rise to 281 bar in yaw. Their reliefs open at 304 or more, so 8 % is left, standing still. With the 1.3 walking factor (366 bar) they would yield sideways.
- **My advice: add the signals and keep both stages.** That thin 8 % does not support a ruling that PL d is enough. The PL e units must also know the yaw speed a stance leg should have; package E must confirm it can do that.

### Pilot supplies and neighbouring legs (CR-D6, CR-E8)
Each diagonal pair has its own controller and filtered 135 bar supply. **WE1 and WE2 coils have separate supplies with a pressure switch after each (package E's parts), and every leg has two pilot drains, one per stage.**

A logic check of 87 faults: no single fault releases two neighbours. Of 3 741 fault pairs, none does so through controls, pilots or drains; 6 do so through two broken PF seats. It is not a common-cause analysis. Dirty oil still reaches all legs.

**Power loss.** No controller is needed. A leg stopped at full swing speed runs on 148 mm. The support margin is 2.53 m on the level with two legs up, 0.89 m with a third lost.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 590 | 220/160 x 580 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 715 | 719 | 579 | 237 |
| Buckling factor at 350 bar (rod alone) | 10 | 15 | 13 | 2.6 |
| Peak speed, m/s; travel in 5 000 h | 0.29; 110 km | 0.37; 151 km | 0.34; 204 km | - |
| Spare stroke each end, mm | 12 | 1 | about 26 | 20 |
| Dead length: available / Liebherr series, m | 0.55 / 0.72-0.75 | 0.70 / 0.80 | 0.47 / 0.62 | - |

**The series cylinders are 0.10-0.18 m too long.** Short custom builds are approved (CR-B7), but no maker has confirmed one. Two prototypes of each type (B-TS-01) are now in the parts list, to be tested before the 40 are ordered. The knee has only 1 mm of spare stroke, so the software must keep the leg inside it.

## 6. Slew, cutter and arm limits

- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 98 needed (116 at M2) and opens by 245 kNm, 47-66 kN at the tool.
- **Cutter:** pump cut-off 330 bar, reliefs 345 and 350. The highest chain force is 79.1 kN against 80.

**Arm control valve (new, S7):** Danfoss CMA200 with 8 sections, 77 kg: lift, stick, tilt, four brace functions and slew. Raising the arm in 20 s needs 199 l/min on the lift spool, a 16 bar loss. For C's holding valves I suggest 4CK300 on the arm and 4CK120 on the brace.

**Second arm shut-off (CR-E12, AV1 and AV2):** two spring-shut Rexroth seat cartridges flanged to the inlet of S7, size 16 in the supply and size 25 in the return, on one M-3SEW 6 pilot.

- **Closing: 39 ms** (pilot 15, moving 10.2 cm3 of pilot oil 24) against 55. Trapped oil lets the tool creep 0.28 mm more, equal to 14 ms. The whole chain is 84 ms of E's 100. Calculated, not measured.
- **Loss:** about 7 bar in supply and 8 in return at full arm flow, about 1 each while cutting. Mass 24 kg, about GBP 6.5 k, both estimates. It also stops slew and brace. RV9 must drain straight to tank.

**Arm reliefs (RV9): second layer behind the limiter.** My own check of the freeze settings, with +5 % opening:

| Setting, bar: push lift/stick/tilt; pull lift/stick/tilt | Into rock, kN | Pulling back, kN |
|---|---|---|
| **Cutting: 130/58/130; 122/99/51** | **220** (C: 216) | **509** (C: 470) |
| Lifting: 184/66/130; 156/202/177 | 447 | 618 |
| No reliefs | 757 | 1 330 |

C and I checked different poses, hence the difference. **Is a mode-switched relief safe if it sticks?**

- **Stuck low while lifting: safe.** The arm needs 76/47/34 bar to hold itself; the reliefs open at 124/94/48 or more, a factor of 1.63 / 2.0 / 1.42. The holding valves carry the arm, so it cannot drop.
- **Stuck high while cutting: not safe as a second layer.** The push can reach 447 kN with only the limiter left, and nobody notices until a stall.
- **If a switch is kept:** spring to low, a position switch on all six, cutter blocked unless all read low.
- **My advice (CR-B9): cutting settings all the time, no switch.** C or the lead must first confirm that no lift is heavier than the arm and cutter.
- **Conflict:** package C's `arm.py` now lists my old 184/66/80 set as chosen. The lead's settings are used here.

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
| Level walking / uneven load sharing / resistance doubled | 258 / 289 / 327 |

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm**, diesel or HVO, read at source. 269 kW is 85 % of it. Doubled ground resistance would need 327 kW: the machine then walks slower.
- **Fuel:** 1 406 kWh per shift, 351 l diesel or 370 l HVO. The 550 l tank lasts 1.41 shifts.
- **Cooling at 35 deg C, 400 m:** 223 kW enters the oil on the level. The cooler is 461 kW (oil 257, coolant 142, charge air 63), 16.8 m3/s, 27 kW of fan at full duty.
- **Oil:** 1 117 l. The tank turns over in 44 s, which is short, so it needs an air-separating return.
- **Oil at -10 deg C:** 897 mm2/s. The pumps accept 1 600, but **the prefill valves are rated only to 800**. Warm the oil to about -8 deg C before any leg moves; the full warm-up takes 12 min.
- **Tank shut-offs (CR-D4):** spring-shut remote valves on all four oil outlets and both fuel lines. A cut line then loses about 34 l instead of 480.
- **Burst hose:** 18 l swing rail, 16 l stance rail, 17 l prefill.

**Cold start on two 12 V 180 Ah batteries in series (CR-E10), -10 deg C.** No maker's figure for starter or cranking torque was found. Assumed: 130 rpm, engine friction 4 bar cold or 2.5 bar heated, starter 55 % efficient.

| Battery (cold-start current) | No heating, needs 7.4 kW | Block heater and oil at 10 deg C, needs 3.6 kW |
|---|---|---|
| 1 000 A type | 5.8 kW: **fails** | 5.8 kW: passes, 62 % spare |
| 1 400 A type | 7.7 kW: 4 % spare, not enough | 7.7 kW: passes, 116 % spare |

**CR-E10 is confirmed on three conditions:** the 1 400 A type, block and tank heaters used below 0 deg C, and pumps at zero stroke. Away from mains the heater must burn fuel. Keeping half the charge for the start limits a cold stop with legs locked to 3.6 h, not 5.8 h.

## 8. Mass
| | Calculated, kg | Budget | Status |
|---|---|---|---|
| Per leg: cylinders 1 078, prefill 29, holding 49, hoses 50, sensors 10 | 1 214.9 | 1 215 | Pass, **no growth left** |
| Engine / cooling / pumps | 1 427 / 844 / 556 | 1 450 / 885 / 800 | Pass |
| Fuel / oil and tank | 651 / 1 342 | 650 / 1 350 | 1 kg over / pass |
| **Central valves** | **1 623** | **1 465** | **158 over:** sixth sections 60, arm valve 77, arm shut-off 24 |
| **Power total** | **6 444** | **6 600** | Pass, 2.4 % |

The cylinder mass is the project's rule, not a maker's weight. Block steel is my estimate, scaled by valve size: 1 % more would put the leg over. Hardware is about GBP 1.15 M plus 0.74 M of tests (B-TS, not machine parts), estimates with no quotations. Package F uses higher test figures.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level | 0.265 m/s | 0.25 | 6 % | Pass by calculation |
| R07 slope up / down | 0.110 / 0.110 m/s | 0.10 | 10 / 10 % | Pass by calculation |
| R07 if CMA200 is rated per section | 0.265 / 0.110 / 0.100 | 0.25 / 0.10 | 6 / 10 / 0 % | Pass, none left downhill |
| Relief above W4 hip / knee | 332 bar | 326 / 319 | 1.8 / 4 % | Pass, thin |
| R08 | Two shut seats per loaded port; 2.53 m | 0 m | - | Pass by design; rig test needed |
| SF02 hip and knee | PL e by numbers | PL e | - | **Not proven:** valve data, assessor |
| SF02 yaw | PL d; e with signals added | PL e, or D's ruling | - | **Open** |
| CR-E12 closing time | 39 ms | 55 | 29 % | Pass by calculation |
| Arm reliefs, cutting settings | 220 kN into rock, 509 back | 216 | - | Second layer only: 2 % over into rock, **fails pulling back** |
| CR-E10 cold start | 7.7 kW against 3.6 heated, 7.4 unheated | -10 deg C | - | Pass **with heaters only**; data assumed |
| R15 | 1.41 shifts (HVO) | 1 | 41 % | Pass |
| R16 heat | 461 kW cooler | 35 deg C | 15 % on oil | **Not proven:** engine heat and derating data |
| R16 cold | 897 mm2/s | 1 600 pump, 800 prefill valve | - | Pass with warm-up |
| R22 | Real suppliers | - | - | Pass, except custom cylinders and cooler |

## 10. +/-20 %
| Change | Level / up, kW | Swing pressure needed (rail 179) | Spare on lowering, bar |
|---|---|---|---|
| Base | 258 / 247 | 142 | 11 |
| Machine and leg mass +20 / -20 % | 273 / 249; 252 / 234 | 161 / 123 | 11 / 10 |
| Valve and line losses +20 % | 258 / 247 | 150 | 6 |
| Prefill valves in the maker's poor installation | 258 / 247 | 142 | 5 |
| Foot lift +20 % | 274 / 254 | 142 | 7 |
| Ground resistance +20 % | 271 / 247 | 142 | 11 |
| Transfer time +20 % | 274 / 247 | **192: fails** | 5 |
| Pump efficiency 0.85 | 271 / 259 | 142 | 11 |

A 20 % longer transfer on the level still fails. The longest allowed is 0.50 s.

## 11. Assumptions and TO VERIFY
**Assumed:** pump efficiency 0.90, gearbox 0.97; motor 95 % volumetric and 95 % mechanical; oil stiffness 1.2 GPa; level resistance 0.15; engine heat 45 % to coolant and 20 % to charge air; line losses 3 bar plus the valves; 2 000 h a year; masses of tank, manifolds, pipes and aftertreatment.

**TO VERIFY, most important first**

1. Closing time of the Danfoss checks, ZSF valves and arm shut-off; life at 0.7-1.0 million cycles; reliability class.
2. Short-built cylinders: dead length, mass and price.
3. DBDS 4 opening window of +/-2.6 % over its life; DB 20 K2 data sheet.
4. CMA200 flow per spool, and mass of a 6-section bank (interpolated).
5. TAD1183VE starter, cold cranking, heat rejection and derating at 35 deg C.
6. EK 160 lowest speed and true flow at 65 rpm; A11VLO260 speed at full stroke, and its successor.
7. Named candidates in `bom.yaml` for hoses, filters, pilot reducers, fan pumps and tank shut-offs.

## 12. Better if money allows
Mass and published data drove most choices, not price. **Used now because they fix something thin:** sixth valve sections (about GBP 24 k, 60 kg), prototype cylinders (90 k), valve life test (200 k), one-leg rig (450 k). Still open, all rough estimates:

| Part | What it improves | Cost, GBP | Mass |
|---|---|---|---|
| 50 l swing accumulator instead of 32 l | Rail holds 191 bar, not 179; nearly covers a 20 % longer transfer | 2 k | +50 kg |
| Next larger pump for P2 | Lifts the 0.265 m/s limit; cutter pump below 96 % stroke | 15 k | +50 kg |
| Holding, prefill and relief parts rated above 350 bar | Higher relief setting: ends the 1.8 % margin. No such parts found yet | 100 k | unknown |
| Holding checks with position switches | Direct proof of closing, for PL e. Model not found | 80 k | 1-2 kg a leg: over budget |
| Cooler 20 % larger | Slower, quieter fans; clogging margin | 10 k | +160 kg: over its line |
| Spare cylinders of each type and one full bank | Days, not months, off work after a failure | 75 k | not carried |

Only one or two of these fit: 156 kg is left in the power total.

**Change requests**

- **CR-B10 (lead):** central valve line from 1 465 to 1 625 kg, pumps from 800 to 640. The power total is unchanged.
- **CR-B11 (E):** 56 valve sections on the bus, not 40 (48 leg, 8 arm); yaw signals to the PL e units; 1 400 A batteries, block and tank heaters.
- **CR-B9 (C, lead):** cutting relief settings at all times, no mode switch. Align `arm.py`.
- **CR-B12 (A):** bank mass 62 kg, not 55, on the hip frame.
- **Package F:** B-LV-17 replaces F-01 (77 kg, not 90). B-SN-01 is now 56 sensors and B-LV-16 is gone; E keeps the pilot-line sensors and switches.

**Next step:** build one leg with this circuit. Prove the 85 ms, the vent test, prefill opening and the relief window before ordering eight.
