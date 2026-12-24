# Package B: actuators and power
Params P2-0.7 with D-21 withdrawn and D-22. Run `python calc.py` (about 70 s, each part under 60) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg and jammed-spool time models. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions

- **R07 is met with at least 5 % in hand: 0.265 m/s level, 0.110 up and 0.110 down 25 deg,** with the full 0.44 s landing test. The new hip linkage first gave 0.245 and failed. Fixes: a sixth valve section per leg, paired yaw rod checks, a later foot rise, and a swing rail 15 bar higher.
- **A leg lost suddenly (485 kN design case): the leg holds in every pose the gait uses, sinking 1 mm.** At the worst reach, with the lowest relief, it does **not** hold: the relief may stay open and the leg keeps sinking. Two rules close this (section 3).
- **Hip relief 332-350 bar now has 8.9 % in hand** over W4 (305 bar at the 21 deg trip).
- **Arm feed: finding a jammed spool is not enough by itself.** With one flow device the push still reaches 216 kN against 141. I use a small separate feed valve with monitored spools **and a fixed cap in each of the six cylinder lines**: 112 kN, and R11 is still met.
- **Yaw holding stays PL d.** No shared part can release one whole side; it takes five faults.
- **Cutter circuit can be set anywhere from 290 to 345 bar,** 65 to 77 kN highest chain force.
- **Cold start at -10 deg C passes on 180 Ah batteries only with a block heater and warmed oil,** on assumed engine data.
- **Leg 1 214.9 kg of 1 215. Power 6 507 kg of 6 600; central valves are 62 kg over their new line, pumps 84 under.** 
- **SF02 is PL e by numbers only.** No assessor has seen it, and Danfoss has not confirmed the valve life.

## 2. Leg circuit
![Circuit](circuit.png)

| State | What happens |
|---|---|
| Swing | V1 shuts off the stance rail. Both holding stages (HV) and the prefill valves (PF) are piloted open. All bores and hip rod 2 float on a 12-16 bar prefill rail. Hip rod 1, knee rod and yaw rods are driven from the swing rail |
| Landing, 0.27 s | WE drops and PF seat. V1 opens and preloads the leg. Bore pressure must rise and hold. One holding stage is vented and tested by itself: A on one step, B on the next |
| Transfer, to 0.44 s | The next leg unloads. Its PF can open only below about 41 bar in the bore, so a loaded leg cannot be released by the pilot |
| Power loss | All pilots and V1 spring shut |

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 and 4CK120 pilot-to-open checks (15 and 8 per leg), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots.

### Flow and power
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.75 / 0.44 / 4.75 | 0.93 / 0.44 / 10.9 | 0.93 / 0.44 / 10.9 |
| Swing rail, mean / peak l/min | 373 / 1 228 | 182 / 625 | 141 / 425 |
| Swing pressure needed (rail holds 179 or more) | 142 bar | 134 | 105 |
| Stance rail, l/min incl. preload | 267 at 159 bar | 324 at 229 | 189 at 229 |
| **Engine, incl. 35 kW auxiliaries** | **258 kW** | **247 kW** | **172 kW** |
| **Speed limit, m/s (margin)** | **0.265 (6 %)** | **0.110 (10 %)** | **0.110 (10 %)** |

- At 0.2625 m/s the swing rail needs 168 of 179 bar and pump P2 gives 414 of 420 l/min. **The pump and the rail now set the limit, not the valves.**
- At 170 l/min per spool the limits are 0.260 / 0.110 / 0.110; if 200 l/min is per section, 0.265 / 0.110 / 0.100.
- **0.65 m lift (0.5 m steps):** 0.155 m/s level, 0.090 up. **Sidestep on 25 deg:** 0.051 m/s.
- The leg yaw swings at 3.6 Hz on its oil. Pressure-feedback damping with 15 ms delay or less is needed in the valve or corner node.

## 3. Pressures and the port reliefs
| Case, bar | Hip | Knee | Yaw |
|---|---|---|---|
| 25 deg, every pose, 1.3 factor | 207 | 198 | 275 |
| W1 (`loads.json`) | 252 | 314 | 288 |
| 25 deg, one more leg lost | 247 | 181 | 281 |
| W4 at the 21 deg lean trip (`loads.json`) | 305 | 287 | - |

**Leg port relief (RV5): 341 bar, proved to open between 332 and 350 bar.**

It opens 8.9 % above W4 hip (305), 7 % above it with a lean sensor 0.8 deg wrong (about 310), and never above the 350 bar part rating. An ordinary 333 bar +/-5 % (316-350) would now also pass, with 3.7 %. I keep the tighter band for the lost-leg case below.

- **Valve:** Rexroth DBDS 4 K1X, 420 bar spring (RE 25710). No tolerance is printed, so every cartridge is bench-set, sealed and re-checked in the machine. My assumed error stack is 5 to 10 bar against 9 allowed.
- **Yaw rods** use Rexroth DBDS 20 K1X at 320 bar +/-5 %, because a small relief could not stop a swinging leg after power loss (409 bar peak against 333).

**A stance leg lost at once on 25 deg (review A, M2; `calc_loss.py`).** My own model (rigid 76.5 t machine on legs of 14.8 MN/m) peaks at 454 kN and settles at 362; review A has 458 and 362. Scaled to the lead's 485 kN it settles at 387. The pressure at the worst reach follows from W4 (305 bar hip, 287 knee at 361 kN).

| Case, relief at its lowest 332 bar | Peak, bar | Relief open; oil | Foot sinks | Extra lean | After the peak |
|---|---|---|---|---|---|
| **Hip, worst pose the gait uses** | 346 | 0.10 s; 14 ml | **1.0 mm** | 0.03 deg | Shuts, holds |
| Hip, worst reach, 467 kN (373 settled) | 379 | 0.41 s; 81 ml | 6.8 mm | 0.22 deg | Shuts, holds |
| **Hip, worst reach, 485 kN (387 settled)** | 391 | stays open | 15 mm in 1.6 s, 276 in 15 s | 0.5, then 11 deg | **Does not hold** |
| Same, relief at its highest 350 | 394 | 0.41 s; 76 ml | 6.4 mm | 0.21 deg | Shuts, holds |
| Knee, worst reach, 485 kN | 380 | 0.42 s; 40 ml | 3.2 mm | 0.11 deg | Shuts, holds |
| Yaw rod relief (304 bar), 281 bar static x 1.3 | 372 | 0.07 s; 23 ml | 5.8 mm sideways | - | Holds |

- In that worst gait pose the knee stays at 257 bar. The locked legs alone let the machine lean 0.45 deg. The figures above come on top.
- **The relief cannot clip the peak:** its 1.5 mm orifice passes 4-9 l/min. So checks, prefill valves and reliefs rated 350 bar see up to 394 bar for a moment. Makers must accept that.
- **Rule 1 (E):** on slopes no foot may stand where the static hip pressure at 361 kN would pass 280 bar. The gait stays below 261.
- **Rule 2 (bench):** every relief must shut again at 95 % of its opening pressure or higher. I assumed 95 %; the maker prints nothing.

## 4. Load holding
### One valve fault on a stance leg
Reaction chain from package E: 10 bar mismatch 16 ms, sensor 3, controller 10, output 1, pilot 15, seat 40 = **85 ms**. The seat time is assumed; no maker states it.

Load kept when a spool sticks open to tank or a hose bursts, worst reach, after 85 / 100 / 200 ms:

| Leg | E's stiffness, 14.8 MN/m | Bare rock, 100 MN/m (D) |
|---|---|---|
| Heavy leg, 197 kN | 81 / 78 / 56 % | 64 / **57** / 14 % |
| Light leg, 124 kN | 76 / 72 / 44 % | 54 / **46** / 0 % |

**D's design value of 57 % at 100 ms holds for the heavy leg, not the light one.** The leg drops 4-5 mm. After 200 ms too much is lost, so the 85 ms must be proved.

**85 ms holds only for a heavily loaded leg (review A, M4).** With the fixed 10 bar trip a light leg takes 134 ms by the review's figures. It then keeps about 63 %, or 28 % on bare rock. A 5 bar trip on lightly loaded legs would halve the detection time: about 102 ms and 45 %. E must check that against sensor noise (CR-B15).

| Other single fault | Effect |
|---|---|
| 300 bar on the rod side by mistake | Heavy leg keeps 67 % at 14.8 MN/m, 26 % on bare rock. Light leg keeps 47 % and **lifts off bare rock** until the valves shut |
| RV5 stuck open | 1.5 mm orifice limits it to 19 l/min; P1 makes it up. Without make-up the leg empties in 1.0-2.4 s |
| Any HV, pilot, controller or drain fault | The other stage holds |
| PF broken after landing | That leg is lost. Its seat is held shut by the load and proved at each landing |

### Performance level (SF02, PL e needed)
Formula from package E's `calc_safety.py`.

| Case | Channels, years | PFHd per hour | PL by numbers |
|---|---|---|---|
| **All seven loaded valves a stage, 600-year class, 99 % coverage, 1e-8 controller** | **52 / 55** | **6.1e-8** | **e** |
| Valve class 300 years / coverage 95 % / common cause 5 % | 31-55 | 0.9-1.2e-7 | **d** |

- 600 years is Rexroth's class for 250 000-500 000 movements a year (RE 08012). **Danfoss has not confirmed it;** a life test (B-TS-02) is in the parts list.
- PF, RV5 and the cylinder have no second stage; an assessor must accept that.

### Yaw holding (sideways): PL d by package D's ruling
**Confirmed: no shared part can release the yaw hold of all legs on one side.** I failed 12 shared parts (controllers, supervisors, pilot supplies) in every combination. One fault frees no leg. Two free at most two legs, one on each side. Freeing a whole side takes five: the gait computer and all four pair controllers.

- Each diagonal pair has one leg on each side. Pilot block, valve bank and both drains belong to one leg. SE1 has one oil supply for all legs, but it opens stage B only.
- All yaw valves shut by spring. Drains must enter the tank separately, above the oil, with no filter or valve. **E must stop walking on a yaw fault.** Dirty oil reaches every leg and is not excluded.
- If one stance leg holds nothing sideways on 25 deg, the others rise to 281 bar; their reliefs open at 304 or more, 8 % left.

### Holding valve movements (review A, M7)
| Vent test | Movements a year (270 000 steps, 2 000 h) | Below the 500 000 limit of the 600-year class |
|---|---|---|
| Today: each stage every second step | 405 000 | 19 % |
| **Advised: each stage every fourth step** | **338 000** | **32 %**; walking may rise 48 % |

**Replace all holding, pilot and prefill valves at 800 000 movements or 5 years:** 2.4 years or 4 700 h at the advised rate. Replacement does not change the class, which depends on movements a year. So a counter must keep every valve below 450 000 in any 12 months. The life test must show 1.6 million.

### Pilot supplies and neighbouring legs (CR-D6, CR-E8)
Each diagonal pair has its own controller and filtered 135 bar supply. **WE1 and WE2 coils have separate supplies with a pressure switch after each (package E's parts), and every leg has two pilot drains, one per stage.**

A logic check of 87 faults: no single fault releases two neighbours. Of 3 741 fault pairs, none does so through controls, pilots or drains; 6 do so through two broken PF seats. It is not a common-cause analysis.

**Power loss.** No controller is needed. A leg stopped at full swing speed runs on 148 mm. The support margin is 2.53 m on the level with two legs up, 0.89 m with a third lost.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 590 | 220/160 x 580 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 715 | 719 | 579 | 237 |
| Dead length: available / Liebherr series, m | 0.55 / 0.72-0.75 | 0.70 / 0.80 | 0.47 / 0.62 | - |

**The series cylinders are 0.10-0.18 m too long.** Short custom builds are approved (CR-B7), but no maker has confirmed one; prototypes (B-TS-01) come first. The knee has only 1 mm of spare stroke, so the software must keep the leg inside it.

## 6. Slew, cutter and arm limits

- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 98 needed (116 at M2) and opens by 245 kNm, 47-66 kN at the tool.
- **Cutter relief: any setting from 290 to 345 bar.** Bench-set to +/-2 % (assumed), plus 12 bar rise at full flow. Both reliefs take the same value. Force is 0.2105 kN per bar from the maker's 80 kN at 380 bar.

| Relief set, bar | Highest chain force, relief alone | Pump cut-off | Highest force, cut-off working | 150 kW at 65 rpm |
|---|---|---|---|---|
| 290 | 64.8 kN | 274 | 58.8 kN | No, 147 kW |
| 300 / 310 | 66.9 / 69.1 | 283 / 293 | 60.8 / 62.9 | Yes |
| 320 / 330 / 345 | 71.2 / 73.4 / 76.6 | 303 / 312 / 327 | 65.0 / 67.0 / 70.1 | Yes |
| **For a cap of 68 / 70 / 72 / 74 kN** | set 305 / 314 / 324 / 333 | 288 / 297 / 306 / 315 | | Yes |

**Arm control valve (new, S7):** Danfoss CMA200 with 8 sections, 77 kg: lift, stick, tilt, four brace functions and slew. Raising the arm in 20 s needs 199 l/min on the lift spool, a 16 bar loss. For C's holding valves I suggest 4CK300 on the arm and 4CK120 on the brace.

**Second arm shut-off (CR-E12, AV1 and AV2):** two spring-shut Rexroth seat cartridges flanged to the inlet of S7, size 16 in the supply and size 25 in the return, on one M-3SEW 6 pilot.

- **Closing: 39 ms** (pilot 15, moving 10.2 cm3 of pilot oil 24) against 55. Trapped oil lets the tool creep 0.28 mm more, equal to 14 ms. The whole chain is 84 ms of E's 100. Calculated, not measured.
- **Loss:** about 7 bar in supply and 8 in return at full arm flow, about 1 each while cutting. Mass 24 kg, about GBP 6.5 k, both estimates. It also stops slew and brace. RV9 must drain straight to tank.

**Feed valve for cutting (new, FV, FC, SV; CR-C11).** While the cutter runs, AV1 and AV2 stay shut, so the big spools of S7 cannot move the arm. The arm is fed only by a small block at 160 bar: three Rexroth 4WREEM 6 valves with a monitored spool, a flow control in each bore and rod line (2FRM 6), and two spring-shut seat valves.

| One spool jams open while cutting | Drum speed | Drum travel in 46 ms | Peak, spool check acts | Peak, only the force limiter acts |
|---|---|---|---|---|
| Big spool, one 130 l/min device (as C found) | 525 mm/s | 24 mm | 642 kN | 596 kN |
| Small spool, one 32 l/min device | 137 mm/s | 6.3 mm | 216 kN | 263 kN |
| **Small spool, six line caps (chosen)** | **25 mm/s** | **1.2 mm** | **112 kN** | **134 kN** (limit 141) |

- **C is right that one device cannot cap the feed. Six can,** because each cylinder's need is much smaller. They still get no safety credit. A controller fault that opens two or three spools gives 49 to 67 mm/s, so the trip must stay PL e.
- **Caps, l/min:** bore 11.3 / 17.5 / 15.3, rod 5.7 / 9.1 / 9.1 (lift / stick / tilt). **Output at 50 / 75 / 100 MPa: 30.3 / 21.3 / 10.8 t/h, targets 30 / 20 / 10.** Only 1 % is left at 50 MPa, and only if the tool pitch follows the path (-8 to -80 deg). C must confirm that.
- **A jam during motion cannot be found before the arm moves.** Chain: 10 ms position error, 20 controller, 1 output, 15 seat valve = 46 ms. A spool stuck earlier is found before each cut, with both shut-offs closed. Rexroth does not allow its switch signal to act directly as a safety function: E's logic must judge it.
- **Fast raise only with the cutter stopped.** AV1 or AV2 stuck shut: the arm is only slow. Stuck open: its switch blocks the cutter, and motion still needs a second fault. Cutter pressure also holds both shut through valve IV1.
- **63 kg, about GBP 21 k, 20 weeks** (estimates).

**Arm reliefs (RV9): fixed, no switch.** 130/58/130 bar push, 122/99/51 pull: at most 220 kN into rock and 509 pulling back.

- **Holding M1 (92 kN):** cutting down 91 kN (C finds 93), straight down 100. In the crest sump 81 (C: 85): peaks make the arm give way slightly. Upwards or straight into the face only 14-26, so those cuts are barred.
- **Raising arm and cutter: yes.** Holding needs 76/47/34 bar, the reliefs open at 124/94/48 or more: factors 1.63 / 2.0 / 1.42. Nothing heavier may be lifted.

**Valve cover on the rear crossing (CR-D10).** Aluminium, 2.10 x 0.60 m, two hinged halves, for a 2 kN point load: 168 MPa in the plate against 240. 45 kg, about GBP 2.5 k, on the access line. It lies at x -1.15 to -0.55 m with its top at z 2.40, so A's step belongs at about z 2.68. The turning torso clears it by 0.07 m: A must check.

**Drum speed 45-65 rpm** by pump stroke, closed on a drum speed sensor:

65 / 55 / 45 rpm need 405 / 343 / 280 l/min (96 / 82 / 67 % of P2) and give 150 / 127 / 104 kW at the rated 22.0 kNm.

Output at 45 rpm falls by about 31 % at the same cutting force. KEMROC gives no lowest speed. The second and third harmonics stay inside 1.4-3.5 Hz at any speed in the range.

## 7. Engine, fuel, cooling, oil
| Engine need | kW |
|---|---|
| **Cutting at 65 rpm and 150 kW, plus arm** | **269** |
| Level walking / uneven load sharing / resistance doubled | 258 / 289 / 327 |

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm**, diesel or HVO, read at source. 269 kW is 85 % of it. Doubled ground resistance would need 327 kW: the machine then walks slower.
- **Fuel:** 1 406 kWh per shift, 351 l diesel or 370 l HVO. The 550 l tank lasts 1.41 shifts.
- **Cooling at 35 deg C, 400 m:** 223 kW enters the oil on the level. The cooler is 461 kW (oil 257, coolant 142, charge air 63), 16.8 m3/s, 27 kW of fan at full duty.
- **Oil:** 1 117 l; the tank turns over in 44 s, which is short, so it needs an air-separating return.
- **Oil at -10 deg C:** 897 mm2/s. The pumps accept 1 600, but **the prefill valves are rated only to 800**. Warm the oil to about -8 deg C before any leg moves; the full warm-up takes 12 min.
- **Tank shut-offs (CR-D4):** spring-shut remote valves on all oil and fuel outlets. A cut line loses about 34 l, not 480.

**Cold start on two 12 V 180 Ah batteries in series (CR-E10), -10 deg C.** No maker's figure for starter or cranking torque was found. Assumed: 130 rpm, engine friction 4 bar cold or 2.5 bar heated, starter 55 % efficient.

The 1 400 A type gives 7.7 kW: 4 % spare with no heating (7.4 needed), 116 % spare with a block heater and oil at 10 deg C (3.6 needed). The 1 000 A type gives 5.8 kW and fails without heating.

**CR-E10 holds on three conditions:** 1 400 A type, heaters below 0 deg C, pumps at zero stroke. Keeping half the charge for the start limits a cold stop with legs locked to 3.6 h.

## 8. Mass
| | Calculated, kg | Budget | Status |
|---|---|---|---|
| Per leg: cylinders 1 078, prefill 29, holding 49, hoses 50, sensors 10 | 1 214.9 | 1 215 | Pass, **no growth left** |
| Engine / cooling / pumps | 1 427 / 844 / 556 | 1 450 / 885 / 640 | Pass |
| Fuel / oil and tank | 651 / 1 342 | 650 / 1 350 | 1 kg over / pass |
| **Central valves** | **1 687** | **1 625** | **62 over:** the feed block |
| **Power total** | **6 507** | **6 600** | Pass, 1.4 % |

The cylinder mass is the project's rule, not a maker's weight. Block steel is my estimate, scaled by valve size: 1 % more would put the leg over. Hardware is about GBP 1.17 M plus 0.74 M of tests (B-TS, not machine parts), estimates with no quotations. Package F uses higher test figures.

**Ballast (D-22), low and rearward on the hip frame.** Five tonnes of steel is only 0.64 m3. Keep these clear: the 90 mm suction lines from the tank (x -0.9) to the pumps (x -2.1); the main rails along the frame; the valve banks and yaw cylinders at L3, L4, R3 and R4; the rear 50 l accumulators; the engine and tank drains; the cooler's air inlet (x -3.8). The best place I see is below engine and cooler, x -4.9 to -2.6 m, within 0.8 m of the centre line. Not checked against A's frame.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level / up / down | 0.265 / 0.110 / 0.110 m/s | 0.25 / 0.10 / 0.10 | 6 / 10 / 10 % | Pass by calculation |
| R07 if CMA200 is rated per section | 0.265 / 0.110 / 0.100 | 0.25 / 0.10 | 6 / 10 / 0 % | Pass, none left downhill |
| Relief above W4 hip / knee | 332 bar | 305 / 287 | 9 / 16 % | Pass |
| Leg lost suddenly, 485 kN | 1 mm sink in gait poses | Leg holds | - | Pass there; **fails at the worst reach** without rule 1 |
| Jammed feed spool | 112 kN | M2, 141 | 21 % | Pass on C's model |
| R11 with line caps, 50 / 75 / 100 MPa | 30.3 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 1 / 6 / 8 % | Pass, thin; C to confirm |
| R08 | Two shut seats per loaded port; 2.53 m | 0 m | - | Pass by design; rig test needed |
| SF02 hip and knee | PL e by numbers | PL e | - | **Not proven:** valve data, assessor |
| SF02 yaw | PL d | PL d (D-20) | - | Pass by numbers |
| Arm reliefs, cutting settings | 220 kN into rock, 509 back | 216 | - | Second layer only: 2 % over into rock, **fails pulling back** |
| CR-E10 cold start | 7.7 kW against 3.6 heated, 7.4 unheated | -10 deg C | - | Pass **with heaters only**; data assumed |
| R15 | 1.41 shifts (HVO) | 1 | 41 % | Pass |
| R16 heat | 461 kW cooler | 35 deg C | 15 % on oil | **Not proven:** engine data |
| R16 cold | 897 mm2/s | 1 600 pump, 800 prefill valve | - | Pass with warm-up |

## 10. +/-20 %
Engine power level / up, and swing pressure needed (rail 179 bar). Base: 258 / 247 kW, 142 bar.

- **Transfer 20 % longer: 192 bar, fails on the level.** The longest allowed is 0.50 s.
- Mass +20 %: 273 / 249 kW, 161 bar. Foot lift +20 %: 274 / 254. Ground resistance +20 %: 271 / 247. Pump efficiency 0.85: 271 / 259.
- Valve and line losses +20 %: 150 bar, spare lowering pressure 6 bar instead of 11.
- Lost-leg load +10 % (hip, worst reach): the relief stays open even sooner. In the worst gait pose the peak is then 375 bar and the foot sinks 5.3 mm; it holds.

## 11. Assumptions and TO VERIFY
**Assumed:** pump efficiency 0.90, gearbox 0.97; motor 95 % volumetric and 95 % mechanical; oil stiffness 1.2 GPa; level resistance 0.15; engine heat 45 % to coolant and 20 % to charge air; line losses 3 bar plus the valves; 2 000 h a year; masses of tank, manifolds, pipes and aftertreatment.

**TO VERIFY, most important first**

1. Closing time of the Danfoss checks, ZSF valves and arm shut-off; life at 0.7-1.0 million cycles; reliability class.
2. Short-built cylinders: dead length, mass and price.
3. DBDS 4 opening window of +/-2.6 % and its closing pressure; 394 bar peaks on 350 bar parts; DB 20 K2 data sheet.
4. 4WREEM 6 data sheet, start-up jump of the flow controls, size 10 seat valves, cover loads to ISO 2867.
5. CMA200 flow per spool, and mass of a 6-section bank (interpolated).
6. TAD1183VE starter, cold cranking, heat rejection and derating at 35 deg C.
7. EK 160 lowest speed and flow; A11VLO260 speed at full stroke; named candidates in `bom.yaml`.

## 12. Better if money allows
Used already: sixth valve sections, monitored feed valve, prototypes, life test, one-leg rig. Open, rough estimates in GBP:

- **Holding, prefill and relief parts rated above 350 bar** (100 k, mass unknown): end the worst-reach failure and accept the 394 bar peak. No such parts found yet.
- 50 l swing accumulator (2 k, +50 kg): rail holds 191 bar, so a 20 % longer transfer nearly passes.
- Larger pump P2 (15 k, +50 kg): lifts the 0.265 m/s limit.
- Holding checks with position switches (80 k, 1-2 kg a leg, over budget): direct proof of closing. Model not found.
- Cooler 20 % larger (10 k, +160 kg, over its line). Spare cylinders and one full bank (75 k, not carried).

93 kg is left in the power total.

**Change requests**

- **CR-B13 (lead):** move 65 kg from pumps to central valves (1 690 and 575). Accept six line caps instead of one 130 l/min device.
- **CR-B14 (C):** confirm the tool pitch path, and output with the caps.
- **CR-B15 (E):** three spool checks, SV1, SV2 and the four position switches in the PL e logic; reach limit on slopes (280 bar rule); vent each stage every fourth step; movement counter; lower mismatch trip on light legs. From before (CR-B11): 59 valve sections on the bus, 1 400 A batteries, heaters.
- **CR-B16 (A, D):** clash check of the valve cover and step; ballast space as in section 8.
- **CR-B12 (A):** bank mass 62 kg, not 55, on the hip frame. **Package F:** new B-LV-19 and B-GD-01; B-LV-17 replaces F-01.

**Next step:** build one leg with this circuit and prove the 85 ms, vent test, prefill opening and relief window before ordering eight.
