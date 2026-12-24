# Package B: actuators and power
Repair 4. Params P2-1.0, INTERFACES P2-2.8. Run `python calc.py` (eight parts one after another, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. All costs are estimates.**

## 1. Decisions

- **The power group is now sized for 80 t: 0.275 m/s level, 0.112 up and 0.112 down 25 deg. That is 10 / 12 / 12 % above R07, on soft ground.** The level 10 % has no reserve: engine 93 %, limiters 99 %, 2 bar left on the swing rail, and it needs my foot path. With an even path it is 0.259 (4 %); the reviewer gets 0.264.
- **Engine advised: Cummins X12, 373 kW at 1 800 rpm, run at 1 750.** The Volvo TAD1385VE has more torque but puts the power group at 7 248 kg, over the limit.
- **Pumps in line on the engine, no splitter box.** This saves 160 kg and 3 % of the power. The through-drive data come from copies of Rexroth's sheets: **TO VERIFY.**
- **Mass: power 6 884 kg (limit 7 100), leg 1 248 kg (limit 1 250).** Package C's additions, 29 kg, are included.
- **R1 closed by calculation:** the limiter test can now be read at every port, even if all sensor errors add up. 67 s for eight legs.
- **R2 closed by calculation:** a second knee rod limiter opens while the foot is pressed down. Next leg ready after 0.40 s level and 0.50 s on slopes, of 0.53.
- **CR-C16 and CR-C17 fit the circuit** with three changes (section 7).

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks, Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 15 flow limiters per leg.

| Flow limiters, l/min (CR-E23) | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair | 38 | 38 | 19 / 16 / 9 |
| Knee bore, in; out | 38; 38 | 38; **66** | 14; 57 / 15; 13 / 0; 32 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 7 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 49 / 20 / 20 |

- Two valves in series (LV1, LV2), one per safety set, open the level setting. Each is tested alone at every change to level walking.
- **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 (170 l/min) and, new, the +30 l/min knee rod limiter. Safety set 1 gives the supply and set 2 the return. Two diagonal pairs open at once shuts all.
- **Why a second limiter and not the wide knee checks:** the flow stays capped if a computer fails. Package E must rerun its fault cases with 49 l/min on the landing leg (CR-B28).
- **Part:** best match Sun FCDB, 45 l/min, two in series for both ways, regulates from 14 bar. **TO VERIFY.**

| Fault | Effect |
|---|---|
| **One limiter, or V3, stuck open, then a computer fault** | **401 kN settled on the level at 76.5 t: fails 373.** Found by the standstill test |
| Limiter stuck shut, level | Knee: the foot is pushed sideways at 86 mm/s until it slips at about 77 kN (reviewer 105 mm/s, 88 kN). Hip: +22 kN per 0.1 s (reviewer 27). E's trip locks the machine; the relief still works |
| **LV1 and LV2 both stuck open, then a computer fault on 25 deg** | **382 kN settled (package E): fails 373.** Each is found at the next change |
| Level branch stuck shut | Level speed 0.13 m/s |

### Standstill limiter test (R1)
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** SE off, WE and V1 on, P1 at 300 bar, one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting). The reading is rail pressure less port pressure. **Outflow:** SE and V1 on, WE off; the reading is the turn of the joint.

| Port | Spool open | Good | Stuck open | Stuck shut | Error of the good reading: 1 % sensors / 2.5 % / all add up |
|---|---|---|---|---|---|
| **In, bar:** hip pair (also proves V3 shut) | 8 % | 80 | 244 | 0 | 12 / 23 / 38 |
| Knee bore | 8 % | 80 | 244 | 0 | 12 / 23 / 38 |
| Yaw bore 1, yaw bore 2 | 6 % | 80 | 244 | 0 | 12 / 23 / 38 |
| Yaw bores, level setting | 15 % | 90 | 207 | 13 | 12 / 23 / 39 |
| **Out, deg:** hip pair, 0.40 s | - | 0.43 | 0.96 | 0 | 0.14 |
| Knee bore, 0.40 s | - | 0.74 | 2.29 | 0 | 0.14 |
| Knee rod, 0.60 s | - | 1.17 | 1.57 | 0 | 0.14 |
| Yaw bores, each, 0.40 s | - | 1.58 | 5.21 | 0 | 0.14 |
| Knee bore, level, 0.25 s | - | 0.80 | 1.51 | 0.46 | 0.14 |
| Yaw bores, level, each, 0.25 s | - | 2.64 | 4.91 | 0.98 | 0.14 |
| Knee rod with LE on, 0.50 s | - | 2.52 | 2.85 | 0.98 | 0.14 |

- **Pass band 36 to 120 bar (45 to 120 for the level setting).** With all errors added, 7 to 93 bar still separate good from bad. The tightest joint reading is the knee rod with LE on: 0.33 deg apart, 0.28 of error. The spool opening is assumed right to 5 % of itself: TO VERIFY.
- **8.2 s a leg, 67 s for all eight.** 0.10 s to settle and 0.20 s to read a pressure are assumed.
- **Limit of the test:** a limiter jammed half open can still pass. In a fault it could let 69 l/min through, not 38 (wide open: 149). One that sticks during the walk is not found either. Package E must count both.
- Standing on seven at 80 t: margin 2.41 m level, 1.95 on 25 deg; with one more leg lost 0.77 and 0.31 m, 267 and 365 kN of 373.

### Every chamber in every state
10 chambers x 7 states: **none is without a way out, a way in and a relief.** "Held" means shut on purpose.

| Chamber (relief) | Moving stance, out / in | Swing | Landing, loading | Hold, locked, power off |
|---|---|---|---|---|
| Hip, knee, yaw bores (RV5) | Spool and limiter / same, prefill | Prefill, spool / same | Spool and limiter / spool, V3 for the hip | Held / prefill |
| Hip rod 1 (RV5) | Spool / spool | Spool / spool | Spool to tank / spool | Held / check from ring |
| Hip rod 2 (RV6) | Ring / ring | Ring / ring | Ring / ring | Ring / ring |
| **Knee rod (RV5), corrected** | Spool through the 19 l/min limiter / spool | Spool, both limiters, wide checks / spool | **Spool through both limiters, 49 l/min** / spool | Held / check from ring |
| Yaw rods 1, 2 (RV8) | Spool / spool | Spool / spool | Spool to tank / spool | Held / check from ring |

### Landing with the knee counted (R2)
The knee must lengthen 0.19 to 0.30 mm per mm of foot travel. Two fixes: the knee rod limiter above, and the swing pilots go off 0.05 s before the planned contact, so the prefill valves have 0.02 s left to seat. If the foot meets ground early, add 0.05 s.

| Ground gives | Old circuit, level / slope | **New, level / slope** (reviewer's loads: 103 / 130 kN) | What sets the time |
|---|---|---|---|
| 0 mm | 0.35 / 0.35 s | **0.27 / 0.30** | Hip bores |
| 12 mm | 0.53 / 0.49 | **0.35 / 0.38** | Hip bores 0.15-0.18, knee rod 0.09-0.11 |
| 27 mm | 0.76 / 0.69 | **0.44 / 0.47** | Hip bores 0.25-0.28, knee rod 0.17-0.20 |

- **At 12 mm the next leg is ready after 0.40 s level, 0.49 up, 0.50 down, of 0.53.** The speeds hold up to 0.63 / 0.67 / 0.65 s.
- Sequence: pilots off early; SE1, SE2, V1, LE on and rod spools to tank, pump to 1.1 x the coming load; all off together; hold 0.05 s; SE on. **Load from pressure:** p_net = p_hip bore - 0.266 x (p_hip rod 1 + p_corner). The constants 0.47 and 0.50 bar per kN hold **only at 1.6 m reach** (0.41 to 0.55 from 1.4 to 1.86 m, reviewer), so package E must use the joint angles. The ankle gauges stay the main measure.
- **V1 and V2 are open together while a leg lands (R3):** about 48 l/min crosses from the swing rail to the stance rail on the level (scaled from the reviewer's 31). It costs 0.6 bar and is harmless.
- **The stance rail margin is 20 bar, not 30** as in the first issue (30 costs 5 kW and 0.002 m/s). Two landing feet pull that rail down 11 to 14 bar in 0.15 s, so P1 must react within that time. AC1 is precharged to 150 bar.

## 3. Flow, power and speed at 80 t
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.76 / 0.53 / 5.16 | 0.82 / 0.53 / 10.8 | as up |
| P2 of 466 l/min; swing rail needed / held, bar | 403; 134 / 192 | 199; 140 / 199 | 202; 122 / 201 |
| Prefill ring at the corners, bar (limit 16) | 12.6-14.8 | 12.9-14.9 | 10.6-13.5 |
| Stance rail, l/min incl. preload | 281 at 186 bar | 342 at 199 | 222 at 200 |
| **Engine, incl. 35 kW auxiliaries, of 345 (95 %)** | **297 kW** | **251 kW** | **207 kW** |
| **Speed limit, m/s (margin)** | **0.275 (10 %)** | **0.112 (12 %)** | **0.112 (12 %)** |

- **What lowers the level limit:** even foot path 0.259; 170 l/min per spool, not 200: 0.260; 1.0 m stride 0.254; limiters that need 20 bar 0.273; feet sink 27 mm 0.273.
- **If a part fails:** without P3 0.242 level but **0.066 downhill**; with one swing accumulator 0.235 level.
- **+/-20 % at 0.25 m/s:** mass 314 kW, foot lift 313, ground resistance 311, uneven load sharing 329: all stay above 0.25. Ground resistance doubled: 0.225. Line losses +20 % leave 3 bar for lowering downhill; a poor prefill installation 1.
- 0.65 m lift: 0.157 level, 0.070 up. Sidestep on 25 deg 0.046 m/s.

## 4. Larger engine package (client approved)
| Part | Choice | Mass, kg | Cost, GBP |
|---|---|---|---|
| **Engine** | **Cummins X12 Stage V.** Torque only has to stay flat below 1 800 rpm: 363 kW at 1 750. Need: 297 kW at 0.25, 336 at 0.275 | 930 dry (862 on the maker's page) + 60 fluids | 85 000 |
| Aftertreatment; exhaust, intake, mounts | Maker lists 87 kg for the unit; 180 allowed | 180 + 190 | 38 000 |
| Pump line, no splitter box | 2 x A15VLO280 and P3 in line. P1's through drive carries 1 596 Nm of 1 915-2 225, the input 3 156 of 5 780 | 296 + 20 + 75 | 47 900 |
| P3 | Rexroth PVV5-1X/154, 252 l/min, on P2 | 34 | 2 100 |
| Rail and accumulators | Swing rail 210 bar, precharge 160; Rexroth HAB 2 x 32 l and 20 l | 170 + 53 | 6 600 |
| Cooler | 316 kW oil, 558 kW in all, 4.1 m2 | 1 203 | 68 000 |
| Fuel | 470 l tank: 1.19 shifts on HVO, 1.26 on diesel | 563 with DEF | 5 500 |

| Option, mass of the power group (limit 7 100) | kg | |
|---|---|---|
| **X12, pumps in line: chosen** | **6 884** | Pass |
| X12 with splitter Liebherr PVG 450 D (4 drives, 500 kW, 288 kg) | 7 142; 0.273 m/s | **Fails** by 42 |
| Volvo TAD1385VE, 405 kW, pumps in line | 7 248 | **Fails** |
| Volvo with splitter | 7 506 | **Fails** |

- **Why not the Volvo:** it is no faster, because the limiters set 0.275, and weighs 364 kg more. It is the fallback if Cummins cannot hold 1 979 Nm at 1 750 rpm.
- The old PVG 350 B has no drive for P3. If Rexroth refuses the through drive, the PVG 450 D is the fallback and 42 kg must come out: the 862 kg engine alone would cover it.
- **Your 165 kg savings are used:** fuel 88, accumulators 44, pipe fittings 33. The splitter gives 160 more. Added: cooler 126, P3 11, drive parts 27, package C 29; the engine set is 67 lighter. Old 7 082, **now 6 884.** Up to 236 kg more could go (68 engine, 53 aftertreatment, 115 oil tank).
- **Heat:** tank 60 deg C at 0.25 and 64 at 0.275 m/s with 35 deg C air. With a cooler 10 % short 63 and 67 (warn 65, stop 68).
- **Cold start at -10 deg C** needs a block heater and warm oil: 7.7 kW available, 5.5 needed; **without heat it fails** (11.2).

**Untraced mass, closed.** Leg, 12 kg: sensor cables and brackets 8.6, holding block steel 3.5, limiter steel 0.2; all now in the parts list, which gives 1 248 kg like the calculation. Power, 112 kg: mainly pump brackets (68) and pilot valves counted on the legs (48); both ways now give 6 884 within 3 kg.

## 5. Pressures, holding, cylinders at 80 t
| Check | Result | Limit | |
|---|---|---|---|
| Hip / knee / yaw, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % |
| Lost leg, settled; legs hold (relief shuts at 90 %) | 372 kN; 14 / 7 % below shutting | 373 | Pass, nothing to spare |
| **Lost leg, peak** | **484 kN** | 463 | **Fails** |
| **280 bar foothold rule** | 0.692 bar per kN; the straight gait needs 0.722 | - | **Fails** |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |
| **Same, one leg's load signals frozen** | **374-379 kN (reviewer 383)** | 373 | **Fails** |
| **Same, one limiter stuck open** | **409-419 kN** | 373 | **Fails** |

- The last three are scaled from package E's figures; E must rerun them. **Load fix, no new hydraulic parts:** legs and ground at 485 kN peak and 385 settled, foothold rule 293 bar (CR-B26).
- **RV5 341 bar, proved to open at 332-350** and to shut at 90 %. Parts rated 350 bar see 375 for a moment; makers must accept that.
- **Locked, hold, power off:** two shut seats in every loaded port. 87 faults and 3 741 pairs: no valve, pilot or controller fault releases neighbours. **Moving stance:** both stages are open by command; limiters cap the sink at 85-108 mm/s and package E's trip shuts in 74 ms: 16 mm sink, 89 mm slide on 25 deg (needs friction 0.92; some slip is likely).
- **SF02:** one leg 6.6e-8 per hour, PL e by numbers; eight legs 5.3e-7, **PL d.** Per leg or per machine is for the assessor. No maker gives closing time or life.
- **Upkeep:** vent each stage every fourth step; replace holding, pilot and prefill valves at 800 000 movements or 5 years.

| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 190/130 x 590 | 220/160 x 640 | 160/110 x 420 | 140/90 x 870 |
| Dead length available / Liebherr series, m | 0.55 / 0.72 | 0.654 / 0.80 | 0.47 / 0.62 | - |

Stroke left with rough ground, placing error and lift: hip 10 / 8 mm, knee 11 / 11. **No maker has confirmed the short builds.**

## 6. Slew, cutter and feed

- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 342 bar = 72 kN. 65 / 55 / 45 rpm need 405 / 343 / 280 l/min.
- **Feed stop:** two independent pairs, 46 ms calculated, 60 guaranteed.
- **Package C's new trip** (0.1 s mean, 89 kN at 13 mm/s or 96 at 10 mm/s) repeats in my runs: 139.9 and 139.5 kN of 141 with pins 7 kN low. Jammed spools, force trip only: 154 kN (one) and 167 (three) of 200 in my few cases; C's larger set gives 168 and 187 and counts. CR-B27 is withdrawn. Params still say 87 kN (D-29).
- **R11 is package C's: 25.8 / 16.9 / 9.1 t/h against 30 / 20 / 10, a fail.** My earlier pass is withdrawn.

## 7. Package C's requests CR-C16 and CR-C17 (`calc_arm_level.py`)
| Request | Check against the circuit | Part | kg |
|---|---|---|---|
| Shared 12 l/min cap | Two or three jams give 33 mm/s, not 49-66: confirmed. **Conflict: the feed supply was 160 bar and now needs 180, so it is set to 185** (plates allow 210) | Rexroth 2FRM 6 B, 16Q, +/-0.32 l/min | 1.3 |
| 3 micron filter, no bypass | Goes after the cap, before SV1. Stops cutting when clogged | HYDAC DF 60, BH4HC, **TO VERIFY** | 9 with pipes |
| Slew damper | At 30 % swing 111 kNm, at 50 % 127, relief shuts to 147. **Works fully only if both slew lines are trapped at 70 bar before cutting;** without that 127 and 153. Without levelling the relief opens at 30 % (167) | 2 x HYDAC SBO210-1.4, 30 bar, 2.5 mm orifice, **TO VERIFY** | 18.8 |
| Tilt pull relief 51 to 75 bar | Same cartridge, new spring and seal. Tilt now stalls at 22 bar return, not 8.5. **Static push into rock rises from 222 to 260 kN, above the accidental 200, if both trips are dead** | Rexroth DB 20 K | 0 |
| Level the body, up to 5 deg | Feet move up to 0.51 m; 43 l at 130 l/min, 60 kW, **35 s** each way at 15 mm/s; stroke left 64 mm or more, limiter test included | No new part | 0 |

- **Conflict with R1:** levelling opens both holding stages. The limiter test must therefore come **before the body is levelled back** at the end of a station, not after. No extra time.
- **Time for package C:** 71 s of levelling and 67 s of testing a station, inside or on top of its 7.1 minutes. Its three items (33 kg) must leave its list.

## 8. Requirements
| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 80 t | 0.275 / 0.112 / 0.112 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 10 / 12 / 12 % |
| **10 % speed margin with an even foot path** | 0.259 level | 0.275 | **Not met** |
| R07 if CMA200 is rated per section | 0.275 / 0.112 / 0.104 | same | Pass, 4 % down |
| R08, moving legs, one computer fault | 16 mm; about 365 kN at 80 t | 30 mm; 373 | Pass in the model; **rig test needed** |
| **Same, one limiter or the level setting already stuck** | 401 / 382 kN (76.5 t) | 373 | **Fails**; found by the tests |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| Normal feed peak, pins 7 kN low | 139.9 kN | 141 | Pass, 1 % |
| R15 / R16 | 1.19 shifts HVO / 60-64 deg C | 1 / 70 | Pass; engine heat data unread |
| Power / leg mass | 6 884 / 1 248 kg | 7 100 / 1 250 | Pass, 3 / 0.2 % |

## 9. TO VERIFY and requests
| Item | Exact question for the maker |
|---|---|
| Cummins X12 | 1 979 Nm continuous at 1 750 rpm on HVO? Heat, derating at 35 deg C, dry mass, aftertreatment mass, load from a 1.45 m pump line at the flywheel? |
| A15VLO280 | 1 750 rpm at full stroke with 0 bar inlet? 1 600 Nm through P1, 40 Nm for P3? |
| Flow limiters, Sun FCDB | Lowest pressure drop for +/-5 % at 38, 30, 26.5 and 19 l/min? Which way does it fail? Flow at 400 mm2/s? |
| V2, V3 (Rexroth LC 25, LC 16) | Which cover gives a check a pilot can shut, and a two-way stop? Closing time? |
| Others | CMA200 flow per spool and accuracy at 5 % opening; HAB sheets; short cylinders; closing time and life of checks and prefill valves; heater mats |

- **CR-B24 (E):** landing with early pilots, part-open limiter test, test before levelling back. **CR-B28 (E):** rerun faults with the knee rod at 49 l/min on the landing leg and at 80 t.
- **CR-B25 (lead):** INTERFACES: X12, pumps in line, 297 kW level, power 6 884 kg, swing rail 210 bar. **CR-B26 (lead, A, E):** 485 / 385 kN and 293 bar for 80 t.
- **CR-B21 (A):** 4.1 m2 of cooler, and room for an engine and pump line about 1.45 m longer than the engine. **CR-B29 (C, H):** static 260 kN with the new tilt relief; take C-HY-01 to 03 off the list.
- **Assumed:** pump efficiency 0.90, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %, 80 t with the same centre of mass, legs and gait. Hardware about GBP 1.28 M, tests 0.74 M.

**Next step:** get the Rexroth through-drive and Cummins torque answers first; they decide the mass. Then build one leg and prove limiters, landing, trip and reliefs before ordering eight.
