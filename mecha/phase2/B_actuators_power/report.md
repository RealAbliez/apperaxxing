# Package B: actuators and power
Repair 3. Params P2-1.0, INTERFACES P2-2.6. Run `python calc.py` (seven parts one after another, each under 60 s on a free machine), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide and jammed-spool time models. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions

- **R07 is met at 76.5 t on soft ground: 0.260 m/s level (4 %), 0.110 up (10 %), 0.109 down 25 deg (9 %).** Transfer 0.53 s, level stride 1.1 m.
- **The landed leg is pressed down at 170 l/min, not 200.** Speed does not change. The seat test takes 0.02 s longer.
- **One limiter stuck open plus a computer fault still fails: 401 kN against 373** (package E). The test for it now runs at standstill, before anyone walks: 49 s for all eight legs.
- **At 80 t the present parts still meet R07, with 3 % on the level.** Two load limits must rise. A 10 % margin needs a larger engine, a larger prefill pump and about 50 to 400 kg (section 8).
- **Mass: 1 246 kg a leg (limit 1 250), power 7 082 kg (limit 7 100).** 165 kg can come out without loss, and up to 407 more if makers and tests allow it (section 9).

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 and 4CK120 pilot-to-open checks (17 and 8 per leg), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 14 flow limiters per leg.

### Flow limiters (CR-E23, agreed with package E)
| Port, l/min, both ways unless noted | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair | 38 | 38 | 19 / 16 / 9 |
| Knee bore, in; out | 38; 38 | 38; **66** | 14; 57 / 15; 13 / 0; 32 |
| Knee rod, out | 19 | 19 | 7 / 7 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 49 / 20 / 20 |

- **Walking stays inside the limits:** at most 90 % of the lowest limiter (-5 %) on the level, 79 % up, 88 % down. Heat is 9 kW level and 4-5 kW on slopes. It is in the engine and cooler figures.
- **Body levelling** is slower. Package E's 15 mm/s is there for 96 % of a level stance at 0.25 m/s, all of it uphill and 77 % downhill. In the worst instant 10 mm/s is left on the level and 7 downhill.
- **Level setting:** a second set of limiters in parallel. LV1 and LV2 in series, one per safety set, must both open it. **They are opened one at a time at every change to level walking** (0.4 s): each must show, on its own switch, that the other still shuts.
- **Knee pressure sensors:** first output to safety set A, second output to safety set B.
- **Fast pressing down, 170 l/min:** V2 and V3 of a leg open together on one output (LE). Safety set 1 gives the supply and set 2 the return. Both work out whose turn it is, and a pressure switch on each pilot line shuts all if two diagonal pairs are open.
- **Part:** the best match is Sun FCDB, 45 l/min, with a reverse check. Two in series limit both ways. It regulates from 14 bar, not 10. **TO VERIFY** (section 11).

| Fault | Effect |
|---|---|
| **One limiter, or V3, stuck open, then a computer fault** | **401 kN settled on the level: fails 373** (peak 418 of 463). On slopes 364 / 407. Found by the standstill test below |
| One limiter stuck shut | The leg stops following the body and E's trip locks the machine. The relief stays on the cylinder side; bores still fill from the prefill ring; the leg can still be lifted |
| LV1 or LV2 stuck open | The other still shuts. Its pressure switch reports it |
| **Both stuck open, then a computer fault on 25 deg** | **382 kN settled (package E), 397 in my samples: fails 373.** Two valve faults first; each is found at the next change |
| Level branch stuck shut | Level speed 0.13 m/s |

Package E's worst cases with all limiters working are 357 / 383 kN, and 366 / 384 with one leg's load signals frozen: pass.

### Limiter test at standstill, before the first step of every walk
Yes, it can be done. The machine stands square, one leg is lifted 0.1 m and the other seven stay locked. Their spools are centred and SE1, SE2, WE1, WE2 and LE are off, so every loaded port has two shut seats. A computer fault can then move only the leg in the air: **the test leaves no step uncovered.**

| Step | Valves | Port tested, spool fully open | Time |
|---|---|---|---|
| 1 | Unload, lift | - | 0.55 s |
| 2 | SE1, SE2, LE off; WE1, WE2, V1 on. Bores open to the prefill ring, shut rod sides hold the leg still | **In:** hip pair, knee bore, yaw 1, yaw 2. Stuck open shows 92-131 l/min, not 26-38. Also proves V3 shut | 1.0 |
| 3 | As 2, with LV1 and LV2 on | **In, level:** yaw 1, yaw 2 | 0.5 |
| 4 | WE1, WE2 off; SE1, SE2, V1 on. Rods driven, or the ring pushes the knee bore | **Out:** hip pair, knee bore, knee rod, yaw 1, yaw 2. Stuck open is 1.3 to 2.5 times too fast | 1.65 |
| 5 | As 4, with LV1 and LV2 on | **Out, level:** knee bore, yaw 1, yaw 2 | 0.9 |
| 6 | Change pilots, decide, go back, land with the full seat test | - | 1.45 |

- **6 s a leg, 49 s for eight.** The port times are assumed: 0.10 s to settle, 0.15 to 0.25 s to read. The foot moves 90 mm at most.
- Every limiter has 25 to 167 bar across it and needs 14, so each one regulates and can be judged.
- **Standing on seven:** margin 2.41 m level, 1.95 on 25 deg. If one more leg is lost: 0.77 and 0.31 m, 255 and 349 kN of 373.
- A leg that fails stays down and nobody walks. **Still open:** a limiter that sticks during the walk itself. Package E must count that.

### Every chamber in every state
10 chambers x 7 states were checked: **none is without a way out, a way in and a relief.** "Held" means shut on purpose; the relief is then the only way out.

| Chamber (relief) | Moving stance | Swing | Landing, loading | Landing hold, locked, power off |
|---|---|---|---|---|
| Hip, knee, yaw bores (RV5) | Spool and limiter / same, prefill | Prefill, spool / same | Spool and limiter / spool, V3 for the hip | Held / prefill |
| Hip rod 1 (RV5) | Spool / spool | Spool / spool | **Spool to tank** / spool | Held / check from ring |
| **Hip rod 2 (RV6)** | Ring / ring | Ring / ring | Ring / ring | Ring / ring |
| Knee rod (RV5) | Spool and limiter / spool | Spool, wide checks / spool | **Spool to tank** / spool | Held / check from ring |
| Yaw rods 1, 2 (RV8) | Spool / spool | Spool / spool | **Spool to tank** / spool | Held / check from ring |

The recovery pack state is as swing. Hip rod 2 costs 3.6 bar in each hip bore. RC1 (3 bar) keeps the tank gallery full, so a shortening cylinder fills its rod side from its own bore.

### Landing test, corrected
1. Swing pilots off; prefill valves seat.
2. SE1, SE2, V1 and LE on. All rod spools open to tank. Pump the bores to 1.1 x the coming load.
3. Centre the spools; SE1, SE2 and LE off together. Every loaded port is now shut twice.
4. Hold 0.05 s: no movement of pressure or foot beyond the limit.
5. SE1 and SE2 on for stance. On test steps one comes on later, which proves the other stage alone.

**At 170 l/min this takes 0.34 / 0.43 / 0.55 s where the ground gives 0 / 12 / 27 mm.** At 12 mm the next leg can lift after 0.48 s on the level and 0.53 s on slopes, of 0.53: **no time to spare on slopes.** At 27 mm the machine waits a moment longer. The speeds still hold up to 0.61 / 0.65 / 0.63 s.

**Load from pressure, for package E:** p_net = p_hip bore - 0.266 x (p_hip rod 1 + p_corner). Hip torque = 2A x p_net x dL/dtheta. Knee torque = (A x p_bore - A_rod x p_rod) x dL/dkn. Take off the leg's own weight. The two torques and the joint angles give load N and outward push H.

- At 1.6 m reach the hip shows 0.47 bar per kN of N and 0.50 per kN of H; the knee 0.20 and -0.89. **One pressure alone misleads:** 15 kN of side push reads like 16 kN of load. Error with both is about 8 kN at 100 kN (assumed sensor and seal friction).
- **The ankle gauges stay the main measure.** Pressure adds three things: leaks during the hold, a trapped rod side (rod 1 above 15 bar), and a check by another principle that the gauges are alive (refuse at 30 kN difference).

### Flow, power and speed
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Stride / swing / transfer / cycle, s | 1.1 m / 0.76 / 0.53 / 5.16 | 1.0 m / 0.82 / 0.53 / 10.8 | as up |
| Swing rail, mean / peak l/min | 382 / 1 328 | 189 / 720 | 145 / 558 |
| P2 incl. leakage and make-up, of 452 l/min | 406 | 199 | 260 |
| Swing pressure: needed / held, bar | 134 / 174 | 140 / 180 | 122 / 182 |
| Prefill ring at the corners, bar | 12.5-14.6 | 12.8-14.8 | 9.8-12.5 |
| Stance rail, l/min incl. preload | 281 at 180 bar | 341 at 191 | 220 at 219 |
| **Engine, incl. 35 kW auxiliaries** | **286 kW** | **243 kW** | **232 kW** |
| **Speed limit, m/s (margin)** | **0.260 (4 %)** | **0.110 (10 %)** | **0.109 (9 %)** |

- **Assumed:** the foot rises in the first 42 % of the swing and sinks 12 mm at landing.
- **The level margin is thin and engine load sets it** (299 kW, 95 %). It falls to 0.253 if the limiters need 20 bar, 0.252 if every foot sinks 27 mm, 0.258 at 170 l/min per spool, 0.247 with a 1.0 m stride. Firm ground gives 0.272.
- **If a part fails:** without P3 0.235 level, 0.066 downhill. With one swing accumulator 0.236.
- **0.65 m lift (0.5 m steps):** 0.150 m/s level, 0.072 up. **Sidestep on 25 deg:** 0.046 m/s. P3 is a Rexroth PVV4-1X/122, 195 l/min, 7 kW. A prefill valve sees 15.5 bar at most, of 16. Each swing accumulator gives 461 l/min of 908.

## 3. Pressures and the port reliefs
| Case, bar | Hip | Knee | Yaw |
|---|---|---|---|
| 25 deg, every gait pose, 1.3 factor | 200 | 186 | 266 |
| W1 / W4 at the 21 deg trip (`loads.json`) | 248 / 269 | 298 / 247 | 278 / - |
| 25 deg, one more leg lost | 233 | 164 | 265 |

**RV5 is 341 bar, proved to open between 332 and 350:** 24 % above W4 and never above the 350 bar part rating. Rexroth DBDS 4 K1X, bench-set and sealed; the maker prints no tolerance. Yaw rods use DBDS 20 K1X at 320 bar.

**A stance leg lost at once on 25 deg (`calc_loss.py`),** 463 kN peak and 356 settled, 576 cases, scaled up from my own 386 and 308:

| Relief at its lowest, 332 bar; shuts at 315 | Peak, bar | Foot sinks | Settles at | Result |
|---|---|---|---|---|
| **Hip, steepest pose the 280 bar rule allows** | 334 | 0.3 mm | 267 bar | **Holds, 18 % below shutting** |
| **Knee, any reach** | 359 | 1.0 mm | 286 | **Holds, 10 %** |
| Knee, relief shuts only at 88 % | 359 | 2.3 mm | 282 | Holds, 4 % |

- **Rule 1 (package E):** no foothold where 387 kN would pass 280 bar, 0.724 bar per kN. **Rule 2 (bench):** every relief must shut again at 90 % of its opening pressure or higher.
- Reliefs cannot clip the peak. Parts rated 350 bar see 359 for a moment, 375 at 485 kN; makers must accept that.

## 4. Load holding
| State | Protection against one fault |
|---|---|
| Locked, landing hold, power off | Two shut seat valves in every loaded port, two different controllers. **No single valve, pilot, controller or drain fault releases neighbouring legs** (87 faults, 3 741 pairs) |
| **Moving stance** | **Both stages are open by command.** Flow limiters bound the speed; package E's trip (CR-E24) shuts both stages in 74 ms |
| Any state | A prefill valve broken after landing loses that one leg. Its seat is proved at each landing |

| Computer opens every spool on moving legs | Old restrictors | **Limiters** |
|---|---|---|
| Sink speed, opposite side at 0 / 216 / 300 bar, mm/s | 210 / 312 / 344 | **85 slope, 108 level, at any pressure** |
| Sink with E's trip and 84 ms, mm | 24 / 33 / 35 | **16** |
| Slide on 25 deg until shut / in all, mm | 55 / 110 | **59 / 89 (93 if feet slip at friction 0.7)** |
| Same, valves 0.15 s late | 204 / 624 | **80 / 114** |

- **The slide is still a weakness.** The limiter caps it at 0.14 m/s, but holding all of it needs friction 0.92, so the feet may slip a little. The rig must show sink and slide.

**One valve fault on a stopped leg:** 85 ms to shut, up to 112 on the lightest legs; the 40 ms seat time is assumed. Load kept after 85 / 100 / 200 ms: heavy leg (197 kN) 87 / 85 / 70 %, on bare rock 71 / 66 / 32 %; light leg (124 kN) 80 / 76 / 52 %, on bare rock 54 / 46 / 0 %. The leg drops 3-4 mm.

**Performance level (SF02):** one leg 6.6e-8 per hour, **PL e by numbers**; eight legs together 5.3e-7, **PL d**. One leg with valve class 300 years or 95 % coverage: PL d. Whether it counts per leg or per machine is for the assessor. Danfoss has not confirmed the valve life. Yaw is PL d (D-20); no shared part frees one whole side of a **locked** machine.

**Upkeep:** vent each stage every fourth step (338 000 movements a year, 32 % under the class limit). Replace holding, pilot and prefill valves at 800 000 movements or 5 years. A swinging leg runs on 165 mm after power loss.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 590 | 220/160 x 640 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 691 | 751 | 559 | 237 |
| Dead length available / reviewer's build-up / Liebherr series, m | 0.55 / 0.54 / 0.72 | 0.654 / 0.62 / 0.80 | 0.47 / - / 0.62 | - |

- **Stroke is enough with CR-B17 adopted:** 5 470 poses with 0.15 m of rough ground, 0.05 m of placing error and 0.25 m of lift leave 10 / 8 mm at the hip and 11 / 11 mm at the knee. No foothold is barred for stroke.
- **No maker has confirmed the short builds (minor 4).** Prototypes come first. Seal plan, assumed: yaw every 2 500 h, hip and knee every 5 000 h.

## 6. Slew, cutter and arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 100 needed (118 at M2); opens by 245 kNm.
- **Cutter relief 324 bar at the pump and the hitch, cut-off 306 (D-24):** highest 342 bar = 72 kN. 65 / 55 / 45 rpm need 405 / 343 / 280 l/min and give 150 / 127 / 104 kW.
- **Cutting feed: two independent shut-offs (CR-E17),** SV1+SV2 and SV3+SV4; 46 ms calculated, 60 guaranteed. **Force trip at 87 kN (D-29):** peak 136 kN in normal feed, 137 with one jammed spool, limit 141. **With load pins 7 kN low it is 141 and 143 (fails),** so the 3 kN zero check must hold. C's new trip on a 100 ms mean gives **153 with one jam: fails** unless the spool check acts. C's model (24 December, 15:24) is still changing; its final figures count.
- Output with the line caps at 50 / 75 / 100 MPa: 30.3 / 21.3 / 10.8 t/h against 30 / 20 / 10. Package C must confirm the tool pitch path.
- **Arm reliefs (RV9)** 130/58/130 push, 122/99/51 pull: at most 222 kN into rock, 510 pulling back. Valve cover (CR-D10): 45 kg.

## 7. Engine, fuel, cooling, oil

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm.** Level walking 286 kW (91 %), cutting 276. **Fuel:** 377 l HVO a shift; the 550 l tank lasts 1.38 shifts.
- **Heat:** 251 kW into the oil on the level, limiters included. Oil cooler 288 kW at 65 deg C in the tank and 35 deg C air; the tank runs at 61. All cores 493 kW, 3.7 m2, fans 28 kW. Warn at 65, stop walking at 68 (prefill valves and P3 are rated to 70).
- **Cold:** no leg moves until the tank is at 10 deg C and every leg block at 0 or more: at least 35 min with 300 W a leg, 86 A in all. Engine start at -10 deg C needs a block heater and warm oil: 7.7 kW available against 4.1, but 8.6 without heat.

## 8. Separate check at 80 t
`calc_80t.py`: weight x 1.046, same centre of mass, legs and gait (assumed).

| Present design at 80 t | Result | Limit | |
|---|---|---|---|
| Level / up / down | 0.258 / 0.110 / 0.109 m/s | 0.25 / 0.10 / 0.10 | Pass, **3** / 10 / 9 % |
| Engine / P1 / P2 / limiter use | 290 kW / 359 / 406 l/min / 90 % | 299 / 452 / 452 / 100 % | Pass, 3 % at the engine |
| Hip / knee / yaw pressure, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % below |
| Oil heat, tank | 255 kW, 61 deg C | 289, 65 | Pass |
| Lost leg, settled | 372 kN | 373 | Pass, nothing to spare |
| **Lost leg, peak** | **484 kN** | 463 | **Fails** |
| Same: do the legs hold? | Settle 14 % (hip), 7 % (knee) below relief shutting | Hold | Pass. Knee has 0 % if the relief shuts at 88 % |
| **280 bar foothold rule** | 405 kN allows 0.692 bar per kN; the straight gait needs 0.722 | - | **Fails** |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |
| **Same, one leg's load signals frozen** | **374 to 379 kN** | 373 | **Fails** |
| **Same, one limiter stuck open** | **409 to 419 kN** | 373 | **Fails** |

The last three add the rise in my scratch copy of `sf02b.py` to package E's figures; package E must rerun them.

**Load fixes, no new hydraulic parts:** raise the leg and ground limits to 485 kN peak and at least 385 settled (packages A and E must agree), set the foothold rule to 293 bar, and hold every relief to rule 2.

**Package for 10 % at 80 t: 0.275 / 0.112 / 0.112 m/s.** It needs 345 kW at the engine (363 rated), the swing rail at 210 bar with 160 bar precharge, and P3 at 154 cm3 (PVV5, 246 l/min). P2 and the yaw limiters are then used to 100 and 99 %: **10 % is met with nothing to spare.** The swing rail alone gives 0.257, with the engine 0.272.

| Change | Candidate | Mass, kg | Cost, estimate GBP |
|---|---|---|---|
| Engine | Volvo Penta TAD1385VE, 405 kW at 1 710 rpm | +158 | +20 000 |
| or engine | Cummins X12, 383 kW at 1 900 rpm; must give 2 041 Nm at 1 700 | -127 to -195 | +10 000 |
| P3 | Rexroth PVV5-1X/154 | +11 | +500 |
| Cooler for 0.275 all day | As now, 357 kW oil | +229 | +14 000 |

- With the Volvo engine the power group is 7 481 kg, with the Cummins 7 128 to 7 196. **Both fail 7 100** unless section 9 takes mass out.
- **Present cooler:** the tank reaches 67 deg C at 0.275: a warning at 65, a stop at 68.

## 9. Mass
| | kg |
|---|---|
| **Leg** (limit 1 250) | **1 246** |
| Engine / fuel / oil and tank / cooling / pumps / central valves, rails, accumulators | 1 427 / 651 / 1 359 / 1 077 / 607 / 1 962 |
| **Power total** (limit 7 100) | **7 082** |

| What could come out | kg | Condition |
|---|---|---|
| Fuel 550 to 470 l, smaller tank | 88 | None: 1.2 shifts on HVO |
| Rexroth HAB accumulators, 2 x 32 l and 20 l | 44 | Data sheet |
| Lighter pipe fittings | 33 | Detail drawings |
| P1 and P2 in tandem, no splitter gearbox | 150 | Rexroth through-drive torque; saves about 3 % power |
| Cummins X12 engine | 127 | Maker's data |
| Oil tank 100 l smaller | 115 | Air release test |
| **Not advised:** one swing accumulator; yaw limiters; cooler margin | 102; 78; 109 | Level drops to 0.236; the fault fails; hot days |

165 kg is free of loss, 407 kg needs proof (15 of it an aluminium feed block): **7 082 could become 6 917, at best 6 510.** Hardware is about GBP 1.25 M plus 0.74 M of tests. All costs are estimates, not quotes.

## 10. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level / up / down, soft ground | 0.260 / 0.110 / 0.109 m/s | 0.25 / 0.10 / 0.10 | 4 / 10 / 9 % | Pass by calculation; **level under 5 %** |
| R07 if CMA200 is rated per section | 0.260 / 0.110 / 0.102 | same | 4 / 10 / 2 % | Pass, thin |
| Leg lost, 463 kN | Settles 18 / 10 % below relief shutting | Leg holds | - | Pass with rule 1 |
| R08, locked legs | Two shut seats per loaded port | - | - | Pass by design; rig test needed |
| R08, moving legs, one computer fault | 16 mm sink; 357 / 383 kN | 30 mm (D); 373 / 463 | 4 % on load | Pass in E's model; **rig test needed** |
| **Same, one limiter already stuck open** | 401 kN | 373 | -8 % | **Fails;** found before each walk |
| **Same, level setting already stuck open on 25 deg** | 382 kN | 373 | -2 % | **Fails;** found at each change |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | - | **Not proven** |
| Feed stop, one jam, 87 kN trip | 137 kN | 141 | 3 % | Pass; **143 fails** if pins read 7 kN low |
| R11 at 50 / 75 / 100 MPa | 30.3 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 1 / 6 / 8 % | Pass, thin |
| R15 | 1.38 shifts (HVO) | 1 | 38 % | Pass |
| R16 heat / cold | 61-65 deg C / rule above | 70 / 500 mm2/s | 5 K | Pass; engine heat data unread |

**+/-20 % at 0.25 m/s level (base 286 kW, line 299):** mass +20 % 303 kW, foot lift 302, ground resistance 300, pump efficiency 0.85 300. **Each of these alone lowers the level limit to 0.246-0.248 m/s, just under R07.** Transfer another 20 % longer: 0.244. Slopes stay under 267 kW. Line losses +20 % leave 2 bar for lowering downhill; a poor prefill installation 0.

## 11. TO VERIFY and requests
| Item | Best candidate | Exact question for the maker |
|---|---|---|
| Flow limiters | Sun FCDB, T-5A, 45 l/min | At 350 bar: lowest pressure drop for +/-5 % at 38, 26.5 and 19 l/min after bench setting? Loss of the reverse check at 45? Mass? Which way does it fail, open or shut? Flow at 400 mm2/s? |
| A15VLO280 | Rexroth RD 92802 | Is 1 700 rpm allowed continuously at full stroke at 0 bar inlet, and may the through drive carry 40 Nm for a PVV4? |
| P3 drive | Through drive of P1, or a three-pad splitter box | As above; or a 385 kW box with a third pad for 7 kW? None confirmed |
| Make-up valve PR1 | Rexroth DR 30, 400 l/min, 8 kg (RE 26892) | Stable at 13 bar out from 190 bar in, 0 to 300 l/min? |
| V2, V3 | Rexroth LC 25 and LC 16 (RE 21004-01) | Which cover gives a check that a pilot can shut (V2) and a two-way stop (V3)? Closing time? |
| Short cylinders | Liebherr, Rexroth, Interfluid | Can you build closed pin lengths of 1.143, 1.294 and 0.89 m for strokes 0.59, 0.64 and 0.42 m at 350 bar with position sensor? |

Also open: outdoor heater mats (24 V, 300 W a leg); return check RC1 loss; closing time and life of the Danfoss checks and prefill valves; CMA200 flow per spool; SB330 flow; DBDS 4 opening window; TAD1183VE heat and derating. **Assumed:** pump efficiency 0.90, gearbox 0.97, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %, 2 000 h a year.

**Change requests**

- **CR-B24 (E):** landing sequence at 170 l/min, standstill limiter test in place of the first-cycle test, LV1 and LV2 opened singly, second knee outputs to set B.
- **CR-B25 (lead):** INTERFACES: 286 kW level; 10 kg of yaw limiter block at each bank.
- **CR-B26 (lead, A, E):** if 80 t is chosen: 485 / 385 kN, 293 bar foothold rule, power group mass, and a rerun of the fault cases.
- **CR-B27 (C):** keep the trip without averaging, or prove the slower one with a jammed spool at 25 mm/s.
- CR-B14 (C, tool pitch), CR-B16 (A, D, valve cover) and CR-B21 (A, cooler space, 3.7 m2) stay open.

**Next step:** get the limiter answers from the maker, then build one leg and prove limiters, landing test, trip and relief window before ordering eight.
