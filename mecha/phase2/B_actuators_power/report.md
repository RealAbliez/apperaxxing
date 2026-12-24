# Package B: actuators and power
Repair 2 after review C and CR-E23. Params P2-0.9, INTERFACES P2-2.3, current `loads.json`. Run `python calc.py` (about 2 minutes, each part under 60 s on a free machine) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide and jammed-spool time models. Nothing has been built or tested, and no assessor has seen the safety figures.**

## 1. Decisions

- **Every loaded leg port now has a flow limiter, both ways (CR-E23).** One computer fault can sink the machine at 85 mm/s on slopes and 108 mm/s on the level, whatever the rail pressure. Before, it was up to 344 mm/s.
- **R07 is met on soft ground: 0.260 m/s level, 0.110 up and 0.109 down 25 deg,** with 0.53 s for each weight transfer. This needs a 1.1 m stride on the level. Package E must recheck that gait.
- **The level limits must be a little wider than package E's:** 66 l/min out of the knee and 59 mm/s at the yaw cylinders, not 57 and 52. With E's values the level limit is 0.236 m/s.
- **The landing test was wrong and is corrected.** The rod sides now stay open to tank while the foot is loaded.
- **I agree with the reviewer's 28-30 mm sink** for the old circuit. With limiters it is 16 mm.
- **A new fault was found: V2 was a plain check valve.** On the level, stance legs would have drawn oil from the swing rail. V2 now shuts when the leg is on the ground.
- **Mass: 1 246 kg a leg (limit 1 250), power 7 082 kg (limit 7 100).** Both are used up, and both rest on estimates.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, Danfoss 4CK300 and 4CK120 pilot-to-open checks (17 and 8 per leg), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 14 flow limiters per leg.

### Flow limiters (CR-E23)
| Port, l/min, both ways unless noted | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair | 38 | 38 | 19 / 16 / 9 |
| Knee bore, in; out | 38; 38 | 38; **66** | 14; 57 / 15; 13 / 0; 32 |
| Knee rod, out | 19 | 19 | 7 / 7 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 49 / 20 / 20 |

- **Walking stays inside the limits:** at most 90 % of the lowest limiter (-5 %) on the level, 79 % up, 88 % down. Heat is 9 kW level and 4-5 kW on slopes. It is in the engine and cooler figures.
- **Body levelling gets slower.** Package E's 15 mm/s is there for 96 % of a level stance at 0.25 m/s, all of it uphill and 77 % downhill. In the worst instant 10 mm/s is left on the level and 7 downhill.
- **Level setting:** a second set of limiters in parallel. LV1 and LV2 in series, one per safety set, must both open it.
- **Fast pressing down, 200 l/min:** V2 and V3 of a leg open together on one output (LE). Safety set 1 gives the supply and set 2 the return. Both work out whose turn it is, and a pressure switch on each pilot line shuts all if two diagonal pairs are open.
- **Part:** the best match is Sun FCDB, 45 l/min, with a reverse check. Two in series limit both ways. It regulates from 14 bar, not 10. **TO VERIFY** (section 10).

| Fault | Effect |
|---|---|
| One limiter stuck open | Nothing until the computer also fails. On the worst leg the feet then reach 376 / 407 kN against 373 / 463: 1 % over. Found by a test of each leg in the air, once a shift |
| V3 stuck open | The same, on that one leg |
| One limiter stuck shut | The leg stops following the body and E's trip locks the machine. The relief stays on the cylinder side; bores still fill from the prefill ring; the leg can still be lifted |
| LV1 or LV2 stuck open | The other still shuts. Its pressure switch reports it |
| **Both stuck open, then a computer fault on 25 deg** | **Up to 397 kN settled: fails 373.** Package E gives 356 from one sample of poses. With its own limits, 3 of my 14 samples fail, up to 396 |
| Level branch stuck shut | Level speed 0.13 m/s |

These foot loads come from a scratch copy of package E's `sf02b.py`, not from `calc.py`. Over 14 samples of poses on bare rock the working limits give at most 358 / 380 kN on slopes and 356 / 380 on the level: pass.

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
The reviewer is right. With hip rod 1 shut, a 110 kN foot load needs 91 bar in the bores on hard ground and 139 if the ground gives 10 mm, instead of 57.

1. Swing pilots off; prefill valves seat.
2. SE1, SE2, V1 and LE on. All rod spools open to tank. Pump the bores to 1.1 x the coming load.
3. Centre the spools; SE1, SE2 and LE off together. Every loaded port is now shut twice.
4. Hold 0.05 s: no movement of pressure or foot beyond the limit.
5. SE1 and SE2 on for stance. On test steps one comes on later, which proves the other stage alone.

This takes 0.32 / 0.40 / 0.51 s where the ground gives 0 / 12 / 27 mm. The next leg is ready to lift after 0.45 s on the level and 0.50 s on slopes, of 0.53.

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

- **What changed in the gait:** level stride 1.1 m (slopes 1.0); the foot rises in the first 42 % of the swing; downhill the forward speed-up is short and the slow-down long; each foot may sink 12 mm at landing. Swing rail 190 bar, not 205.
- **Stability with 1.1 m, run with package E's code** (margin / after one more leg is lost, m): level 2.37 / 0.77 against 2.40 / 0.79; 10 deg 2.13 / 0.56 against 2.15 / 0.58; starts and stops 2.40 / 0.75 and 2.16 / 0.54. Foot loads 258 and 295 kN, limit 373.
- **The level margin is thin and engine load sets it** (299 kW, 95 %). It falls to 0.253 if the limiters need 20 bar, 0.252 if every foot sinks 27 mm, 0.258 at 170 l/min per spool, 0.247 with a 1.0 m stride. Firm ground gives 0.272. The stance rail margin is now 20 bar above need, not 30, because limiter loss is counted separately; with 30 bar the limit is 0.256.
- **If a part fails:** without P3 0.235 level, 0.066 downhill. With one swing accumulator 0.236.
- **0.65 m lift (0.5 m steps):** 0.150 m/s level, 0.072 up. **Sidestep on 25 deg:** 0.046 m/s.
- P3 is a Rexroth PVV4-1X/122, 195 l/min, 7 kW. A prefill valve sees 15.5 bar at most, of 16. Each swing accumulator gives 461 l/min of 908.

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
| Sensitivity 485 kN: hip / knee | 347 / 375 | 0.7 / 2.1 mm | 278 / 296 | Holds, 13 / 7 % |

- **Rule 1 (package E):** no foothold where 387 kN would pass 280 bar, 0.724 bar per kN. **Rule 2 (bench):** every relief must shut again at 90 % of its opening pressure or higher.
- Reliefs cannot clip the peak. Parts rated 350 bar see 375 for a moment; makers must accept that.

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
| Legs pushed the other way, mm/s | 397 | 56 |
| Slide on 25 deg until shut / in all, mm | 55 / 110 | **59 / 89 (93 if feet slip at friction 0.7)** |
| Same, valves 0.15 s late | 204 / 624 | **80 / 114** |

- With the old 3 mm trip I get 21, 29 and 32 mm: the reviewer's figures. My filed 20 mm was only the tank case.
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
| Travel in 5 000 h, km | 94 | 131 | 212 | - |

- **Stroke is enough with CR-B17 adopted:** 5 470 poses with 0.15 m of rough ground, 0.05 m of placing error and 0.25 m of lift leave 10 / 8 mm at the hip and 11 / 11 mm at the knee. No foothold is barred for stroke.
- **No maker has confirmed the short builds (minor 4).** Prototypes come first. Seal plan, assumed: yaw every 2 500 h, hip and knee every 5 000 h.

## 6. Slew, cutter and arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm against 100 needed (118 at M2); opens by 245 kNm.
- **Cutter relief 324 bar at the pump and the hitch, cut-off 306 (D-24):** highest 342 bar = 72 kN. 65 / 55 / 45 rpm need 405 / 343 / 280 l/min and give 150 / 127 / 104 kW.
- **Cutting feed: two independent shut-offs (CR-E17),** SV1+SV2 and SV3+SV4; 46 ms calculated, 60 guaranteed. **Force trip at 90 kN (D-29):** peak 130 kN in normal feed, 134 with one jammed spool, limit 141. A trip at 80 kN gives 121 and 126.
- Output with the line caps at 50 / 75 / 100 MPa: 30.3 / 21.3 / 10.8 t/h against 30 / 20 / 10. Package C must confirm the tool pitch path.
- **Arm reliefs (RV9)** 130/58/130 push, 122/99/51 pull: at most 222 kN into rock, 510 pulling back. While the arm rises, 8.5 bar of return pressure can stop the tilt cylinder in the worst pose.
- **Valve cover (CR-D10):** aluminium, 2.10 x 0.60 m, 45 kg.

## 7. Engine, fuel, cooling, oil

- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm.** Level walking 286 kW (91 %), cutting 276. Uneven load sharing on the level would need 320: the machine then walks at 0.234 m/s.
- **Fuel:** 358 l diesel or 377 l HVO a shift; the 550 l tank lasts 1.38 shifts.
- **Heat:** 251 kW into the oil on the level, limiters included. Oil cooler 288 kW at 65 deg C in the tank and 35 deg C air; the tank runs at 61. All cores 493 kW, 3.7 m2, fans 28 kW. Warn at 65, stop walking at 68 (prefill valves and P3 are rated to 70).
- **Cold:** no leg moves until the tank is at 10 deg C and every leg block at 0 or more: at least 35 min with 300 W a leg, 86 A in all. Limiter behaviour in cold oil is unknown. Engine start at -10 deg C needs a block heater and warm oil: 7.7 kW available against 4.1, but 8.6 without heat.
- **Oil:** 1 136 l, turned over in 42 s. Remote shut-offs limit a spill to about 34 l.

## 8. Mass
| | Now, kg | Repair 1 | Why |
|---|---|---|---|
| **Leg** | **1 246** | 1 222 | Knee stroke 17, hip and knee limiters with V3 7. Limit 1 250 |
| Engine / fuel / oil and tank | 1 427 / 651 / 1 359 | 1 427 / 651 / 1 349 | |
| Cooling / pumps | 1 077 / 607 | 1 058 / 607 | Limiter heat |
| Central valves, rails, accumulators | 1 962 | 1 855 | Yaw limiters 78, LE pilots 22, level pair 4 |
| **Power total** | **7 082** | 6 947 | **18 kg left of 7 100** |

**The reviewer's 112 kg gap is closed.** The parts list lacked 68 kg of pump brackets and couplings, and counted 48 kg of pilot valves on the legs. The list and fuel now give the same total. Limiter mass is assumed: 0.3 kg a cartridge plus 0.37 kg of steel. Hardware is about GBP 1.25 M plus 0.74 M of tests, all estimates.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level / up / down, soft ground | 0.260 / 0.110 / 0.109 m/s | 0.25 / 0.10 / 0.10 | 4 / 10 / 9 % | Pass by calculation; **level under 5 %** |
| R07 if CMA200 is rated per section | 0.260 / 0.110 / 0.102 | same | 4 / 10 / 2 % | Pass, thin |
| Leg lost, 463 kN | Settles 18 / 10 % below relief shutting | Leg holds | - | Pass with rule 1 |
| R08, locked legs | Two shut seats per loaded port | - | - | Pass by design; rig test needed |
| R08, moving legs, one computer fault | 16 mm sink; 358 / 380 kN | 30 mm (D); 373 / 463 | 4 % on load | Pass in E's model; **rig test needed** |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | - | **Not proven** |
| Feed stop, one jam, 90 kN trip | 134 kN | 141 | 5 % | Pass on C's model |
| R11 at 50 / 75 / 100 MPa | 30.3 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 1 / 6 / 8 % | Pass, thin |
| R15 | 1.38 shifts (HVO) | 1 | 38 % | Pass |
| R16 heat / cold | 61-65 deg C / rule above | 70 / 500 mm2/s | 5 K | Pass; engine heat data unread |

**+/-20 % at 0.25 m/s level (base 286 kW, line 299):** mass +20 % 303 kW, foot lift 302, ground resistance 300, pump efficiency 0.85 300. **Each of these alone lowers the level limit to 0.246-0.248 m/s, just under R07.** Transfer another 20 % longer: 0.244. Slopes stay under 267 kW. Line and valve losses +20 % leave 2 bar for lowering downhill; a poor prefill installation leaves 0.

## 10. TO VERIFY and requests
| Item | Best candidate | Exact question for the maker |
|---|---|---|
| Flow limiters | Sun FCDB, T-5A, 45 l/min | At 350 bar: lowest pressure drop for +/-5 % at 38, 26.5 and 19 l/min after bench setting? Loss of the reverse check at 45? Mass? Which way does it fail, open or shut? Flow at 400 mm2/s? |
| A15VLO280 | Rexroth RD 92802 | Is 1 700 rpm allowed continuously at full stroke at 0 bar inlet, and may the through drive carry 40 Nm for a PVV4? |
| P3 drive | Through drive of P1, or a three-pad splitter box | As above; or a 385 kW box with a third pad for 7 kW? None confirmed |
| Make-up valve PR1 | Rexroth DR 30, 400 l/min, 8 kg (RE 26892) | Stable at 13 bar out from 190 bar in, 0 to 300 l/min? |
| Return check RC1 | Rexroth LCT 40, B40, 2.9 bar (RE 21045) | Pressure loss at 620 l/min and 46 mm2/s? |
| V2, V3 | Rexroth LC 25 and LC 16 (RE 21004-01) | Which cover gives a check that a pilot can shut (V2) and a two-way stop (V3)? Closing time? |
| Heaters | Five 24 V, 60 W mats a leg | Rated for outdoor use, vibration and oil? No 300 W, 24 V mat was found |
| Short cylinders | Liebherr, Rexroth, Interfluid | Can you build closed pin lengths of 1.143, 1.294 and 0.89 m for strokes 0.59, 0.64 and 0.42 m at 350 bar with position sensor? |

Also open: closing time and life of the Danfoss checks and prefill valves; CMA200 flow per spool; SB330 flow; DBDS 4 opening window; TAD1183VE heat and derating. **Assumed:** pump efficiency 0.90, gearbox 0.97, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %, 2 000 h a year.

**Change requests**

- **CR-B22 (E, lead):** level limits 66 l/min knee out and 59 mm/s yaw. Recheck `sf02b.py`, all poses and more seeds, also for the level setting stuck open on a slope.
- **CR-B23 (E, lead):** level stride 1.1 m, the new foot path, transfer 0.53 s; recheck stability and seat test time.
- **CR-B24 (E):** landing sequence, load formula, LE and LV outputs with 10 pressure switches, limiter test once a shift.
- **CR-B25 (lead):** INTERFACES line 52: 286 kW level. Line 63 is right now: 62 kg per bank (minor 7 closed); add 10 kg of yaw limiter block at each bank.
- CR-B14 (C, tool pitch), CR-B16 (A, D, valve cover) and CR-B21 (A, cooler space, now 3.7 m2) stay open.

**Next step:** get the limiter answers from the maker, then build one leg and prove limiters, landing test, trip and relief window before ordering eight.
