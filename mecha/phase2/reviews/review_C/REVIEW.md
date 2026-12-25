# Independent review C: actuators and power
Reviewed: `phase2/B_actuators_power/`, with params P2-0.8 as they stand now (body 0.32 m back, 0.20 m uphill on slopes), INTERFACES P2-1.9 and the current `loads.json`. Packages C and E are used as context. My code is in this folder and imports no project calculation module. Both sides are calculations; nothing has been built or tested.

## 1. Verdict
**Not ready for the gate. Two critical and nine major findings.**

- **The two critical faults are in the circuit, not in the arithmetic.** One cylinder chamber has no way out for its oil in stance. The oil that refills the leg cylinders is missing from the pump balance, and with it the machine misses its level speed.
- B's arithmetic is sound. Swing flow, rail pressure, cylinder pressures, load kept and fuel repeat within about 10 %.
- **The filed results are out of date.** They were run with the feet 0.55 m ahead, not 0.32 m, and with the old loads. Section 5 lists what moves.
- I found no invented part, price or source. Prices are marked as estimates. Several key ratings are still unread at source, and B says so.

## 2. Comparison
"Theirs" is the filed report. "Repeat" compares like with like: my model with B's inputs. The last column is judged on current params.

| Item | Theirs | Mine, B's inputs | Difference | Mine, now | Result now |
|---|---|---|---|---|---|
| Swing flow, mean / peak, level 0.25 m/s, l/min | 373 / 1 228 | 373 / 1 228 | 0 % | 394 / 1 325 | - |
| Swing rail pressure needed, bar | 142 | 136 | -4 % | 142 | Pass (rail 177) |
| Level speed limit, no make-up oil, m/s | 0.265 | 0.265 | 0 | 0.2525 | Pass, 1 % spare |
| **Level speed limit with make-up oil from P2** | not counted | below 0.20 | - | **0.2075** | **Fail (0.25)** |
| 25 deg up / down limit, m/s | 0.110 / 0.110 | 0.120 / 0.1175 | +9 / +7 % | 0.1175 / 0.1225 | Pass (0.10) |
| Lowest bore pressure in swing, bar | 11-14 | 11-14 | 0 | 11-14 | Pass, no cavitation |
| W1 hip / knee, bar | 252 / 314 | 252 / 314 | 0 | 244 / 299 | Pass |
| W4 hip / knee, bar | 305 / 287 | 305 / 287 | 0 | 265 / 246 | Pass (332) |
| **Knee stroke used, of 0.580 m** | 0.579 | 0.578 | 0 | **0.594** | **Fail, 14 mm short** |
| Rod buckling factor, hip / knee | 10 / 15 | 10 / 15 | 0 | 10 / 15 | Pass |
| Load kept, 100 ms, bare rock, 197 / 124 kN | 57 / 46 % | 59 / 51 % | +2 / +5 points | same | Confirmed, B cautious |
| Leg lost, gait pose: peak, sink | 346 bar, 1.0 mm | 346 bar, 0.9 mm | 0 | 342-346 bar, 2-3 mm | Holds |
| Leg lost, worst reach, 332 bar relief | Does not hold | Holds, 7 mm | Differs | Holds or not, by lean direction | **Not proven** |
| Jammed spool, drum speed | 25 mm/s | 23-25 | - | 23-25 | Confirmed |
| Jammed spool, spool check acts, kN | 112 | 85-106 (static) | - | same | Agrees (limit 141) |
| Engine, level / cutting, kW | 258 / 269 | - / 269 | 0 | 262; 298 with make-up / 269 | Pass (315) |
| Fuel, tank | 351 l, 1.41 shifts | 352 l, 1.40 | 0 | same | Pass |
| SF02 failure rate per leg | 6.1e-8 | 6.1e-8 (B's formula) | 0 | same | See M8 |

The current leg-loss figures cover the two worst lean directions, 270 and 315 deg. The spread shows how sensitive the case is.

## 3. Findings

### Critical

**C1. Hip rod 2 has no outlet in stance.**
- *Evidence:* `components.yaml:31` gives the rod side of the second hip cylinder one valve, PF3, "opened by WE". WE is off in stance (`make_figures.py:60`). An unpiloted ZSF valve passes oil into the cylinder only (RE 20478). S1 and S6 serve hip rod 1 only (`components.yaml:26`). `circuit.png` shows no relief, holding valve or spool on this port; every other leg port has a relief.
- *My number:* the hip cylinder lengthens up to 11.9 mm during a level stance and 31 mm going up 25 deg. The trapped oil reaches 350 bar after about 9 mm. Both bores at 206 bar can push it to 775 bar.
- *Effect:* the leg cannot extend properly, or the cylinder, hose or valve is overloaded with nothing to protect it. The text and code never mention it.
- *Fix:* join both hip rods to one metered, relieved port, or give rod 2 its own spool and relief. Then redo the flow split: S1/S6 would carry twice the rod oil unless PF3 still shares it in swing.

**C2. Prefill make-up oil is not in the pump balance, and level R07 fails with it.**
- *Evidence:* `components.yaml:39` (PR1) feeds the prefill rail from the swing rail. The balance has only 20 l/min for "leakage and pilot make-up" (`calc_gait.py:68`). In stance the bores are emptied to tank through the spools, so that oil does not return to the prefill rail.
- *My number:* the bores take a net 7.6 l per level cycle, 96 l/min (176 at B's old foot offset, 158 going down 25 deg). P2 must then give 510 of 420 l/min at 0.25 m/s. **The level limit falls to 0.2075 m/s.** The B make-up pump, 28 cm3, gives about 45 l/min.
- Engine power rises to about 298 kW, 95 % of 315. Oil heat rises to 263 kW against a 257 kW oil cooler.
- *Fix:* feed the prefill rail from the stance return line through a back-pressure valve of about 14 bar. That oil is free. A larger P2 alone treats the symptom.

### Major

**M1. The knee cylinder is too short for the current pose range.** `loads.json` needs 1.259-1.852 m, 0.593 m, against a 0.580 m stroke (`params.yaml:98`). B's own script now prints -7 mm spare at each end; `report.md:138` says +1 mm. The straight gaits use only 0.32 m, so the shortage is at the corners of the pose range. The wider released range (0.97-2.01 m) needs 0.692 m in the knee and 0.604 m in the hip (0.590 available) if all heights are allowed. Lengthen the knee or cut the corners of the range by software.

**M2. The level speed has almost no margin, and B's check misses it.** `ok()` (`calc_gait.py:82`) compares P2 with the mean swing flow but leaves out the 5 % leakage that B prints. At 0.2625 m/s it says "ok" while the same run prints 437 of 420 l/min. Without make-up oil my limit is 0.2525 m/s, 1 % above R07, not 6 %.

**M3. The "no single fault" claim holds only for a locked leg.**
- *Evidence:* walking stance legs are metered "through both holding stages" (`make_figures.py:60`), so both stages are open by command in every moving stance leg. `released()` (`calc_hold.py:35`) treats stage A as shut unless its own controller fails.
- *Effect:* one gait computer fault that opens the spools lowers several legs, neighbours included, until the valves shut. That is 85 ms, or up to 112 ms for the lightest legs by package E's new trip. My hand estimate is about 10 mm of sinking from the hips in 85 ms, knee not included.
- The trip compares the cylinder with the *commanded* pressure (`components.yaml:63`). The gait computer supplies that command, so the trip must use a value it cannot corrupt.
- The same gap applies to the claim in `report.md` section 4 that no shared part frees the yaw of one side. Reword both claims and show the fault on the rig.

**M4. A leg lost at the worst reach is still not held.**
- The new W4 load is lower, but the pressure per kN at the worst reach is higher (0.840 against 0.816 bar/kN one step earlier). In B's own code the 485 kN case now reaches 428 bar and sinks 309 mm in 15 s. The "4 % lower" case, which held, now fails too: 237 mm.
- My model holds in one lean direction (7 mm) and fails in the other (137 mm). The outcome turns on whether the settled pressure lies above or below about 315 bar, where the relief shuts again.
- With my own unscaled peak of 438 kN it holds (7 mm). The 485 kN design load belongs to the old 373 kN static load. The lead should restate it.
- B's rule 1 (no foothold above 280 bar at 361 kN) still works: the worst reach gives 303 bar and is barred, the gait gives 261. **The rule is now essential, not a refinement.** Package E rates it PL d.

**M5. Oil temperature is above the prefill valve's rating.** The cooler is sized for 75 deg C in the tank (`calc_system.py:60`). RE 20478 limits ZSF valves to 70 deg C. At 65 deg C in the tank the oil cooler needs about 1.33 times the capacity per degree; at 70, 1.14 times with nothing spare.

**M6. Cold-start limits are wrong.** `report.md` section 7 says -8 deg C is warm enough, from the ZSF limit of 800 mm2/s. The LC cartridges (RE 21004-01) and M-3SEW 6 pilots (RE 22058) are limited to 500 mm2/s. I get 500 at about -3 deg C. `components.yaml:59` asks for a tank above 10 deg C, which is enough; make the report agree, and include the oil standing in the leg lines.

**M7. Cutter relief settings contradict decision D-24.** `components.yaml:8-9`, the drawing and `calc_system.py:48` still have 345 and 350 bar with a 330 bar cut-off, up to 79.1 kN. `params.yaml:244` says 324 bar and 72 kN. By B's own table the cut-off becomes 306 bar. The cutter still gets its 150 kW: I need 246 bar at the motor and about 273 at the pump.

**M8. PL e for load holding is a per-leg figure.** 6.1e-8 per hour is for one leg. All eight legs protect the same people: about 4.2e-7 for eight, which is in the PL d band. Package E now prints its own eight-leg figure (2.9e-7). Whether the function is per leg or per machine is for the assessor, but B should state it.

**M9. Accumulators are at their limits.**
- Swing rail, 32 l: it must give 911 l/min at 0.25 m/s and 1 026 at 0.2625. HYDAC's catalogue page for a 32 l SB330 lists 240 US gpm, 908 l/min. The page is for the US version; the European sheet was not read.
- Prefill corners, 50 l: a rising leg pushes about 5.4 l into the rail. There is room for about 3.4 l between 14 and 16 bar, so about 2 l goes over RV6 at each step and must also be made up. RV6 is set at 16 bar, exactly the ZSF port A limit, with no allowance for its override.

### Minor
1. The stance bores and rod sides that fill need up to 635 l/min on the level if all of it comes from P1; B counts about 240. Rod-side filling needs a path from the return line. The circuit shows none.
2. The time to swing start is 0.44-0.45 s on the slope against the 0.44 s landing test. B passes it against the longest allowed time instead.
3. Cylinder travel is 105 / 132 / 213 km for hip / knee / yaw in 5 000 h. B computes it, but the report gives neither travel nor seal life.
4. The dead lengths, 0.55 m hip and 0.69 m knee, look feasible for a special build: my build-up needs 0.54 and 0.62. The hip has about 10 mm to spare. No maker has confirmed either.
5. The arm reliefs lift the arm at standstill (factor 1.42 on tilt; I get about 1.5 in package C's poses). While moving, about 9 bar of return pressure stops the tilt cylinder, and I estimate 11. Package C also finds this in 3 of 68 poses. `report.md:176` says only "yes".
6. Section 8 of the report compares with old budgets. The central valves now pass (1 687 of 1 690).
7. INTERFACES lines 52 and 63 still say 243 / 231 kW and 55 kg per bank. B has 269 / 262 kW and 62 kg.
8. V2, eight swing check valves, has no line of its own in `bom.yaml`.
9. `components.yaml` is still marked P2-0.7.

## 4. Second pair of feed shut-offs (package E, CR-E17)
**Yes, fit it. It adds protection that the six line caps cannot give.**

- **Caps limit speed, not force.** With nothing shutting, I get 141 kN between 73 and 210 ms after the 80 kN trip. The push then climbs to the arm reliefs, 220 kN into rock by B's figure.
- **Today only one channel stops the cutting feed quickly.** `circuit.png` shows AV1/AV2 on the S7 branch and SV1/SV2 on the separate FV branch. While cutting, AV1/AV2 are already shut and FV feeds past them. So AV1/AV2 are no second channel here, although package E's report (line 106) counts them as a fallback. The real fallback is the arm holding valves, 81 ms.
- **What it gains** (resultant at the drum in kN, my static estimate, middle to stiffest pose, limit 141):

| Case | Stop in 60 ms | 81 ms | 100 ms |
|---|---|---|---|
| Normal feed, 20 mm/s | 119-131 | 121-137 | 123-144 |
| One spool jammed, 25 mm/s | 120-135 | 123-144 | 126-152 |
| Two jammed, 49 mm/s | 128-160 | 134-178 | 139-195 |

- **The supply valve is the one that matters.** With only the return shut, RV9 drains the rod side to tank, and the lift pair still pushes with about 426 kN. Give each channel its own supply valve first; the return valve comes second.
- **It does not cure two or three jams at once,** nor E's PL d result for a jam while moving. Keep the caps.
- **Room:** the circuit has room, in series ahead of FV; a pressure loss before the 160 bar reducer does no harm. The mass does not fit. E's 5 kg covers the two valves only. With the block about 75 mm longer I get 12 kg, so central valves reach 1 699 of 1 690 kg. The power total still has room. The size 10 valve sheet was not read.

## 5. What the new params and loads change
I reran B's scripts in a scratch copy.

| Result | Filed | Now |
|---|---|---|
| Swing flow mean / peak, level | 373 / 1 228 | 394 / 1 325 l/min |
| P2 use at 0.25 m/s, no make-up oil | about 392 | 413 of 420 l/min |
| Limits by B's code, level / up / down | 0.265 / 0.110 / 0.110 | 0.260 / 0.110 / 0.120 m/s |
| Engine, level / up / down | 258 / 247 / 172 | 262 / 243 / 181 kW |
| Stance pressure going up | 229 | 216 bar |
| Sidestep on 25 deg | 0.051 | 0.048 m/s |
| W1 hip / knee / yaw | 252 / 314 / 288 | 244 / 299 / 278 bar |
| Relief margin above W4 hip | 9 % | 25 % |
| Leg lost, gait pose | 346 bar, 1.0 mm | 346 bar, 2.8 mm |
| Leg lost, worst reach, 373 kN settled | holds | does not hold |
| Knee spare stroke, each end | +1 mm | -7 mm |
| Cooler, total | 461 | 466 kW |
| Fuel, tank life | 351 l, 1.41 | 352 l, 1.40 |

- An ordinary 333 bar relief of +/-5 % would now clear W4 by 19 % and still open by 350 bar. The special bench band of 332-350 is no longer needed for W4. It still helps the lost-leg case.
- The 0.20 m uphill shift itself moves little: about 1 to 4 % in slope flows, +8 kW going up, 2 bar less spare for lowering going down.

## 6. Reproduction
B's scripts run cleanly, each part under a minute. With the foot offset and masses set back, swing flows, speeds and pressures match the filed print to every digit. Other values differ by 1-2 % because the exact old mass list is not stored. One figure cannot repeat: the 134 kN with only the force limiter. Package C has changed `limiter.py` since; the rerun gives 155 kN. Package E now sets the trip at 80 kN and finds 130.

## 7. Parts
| Part | Status |
|---|---|
| Volvo Penta TAD1183VE, 315 kW at 1 700 rpm | Confirmed at source |
| Liebherr splitter box PVG 350 B, 385 kW, 160 kg | Confirmed at source |
| Liebherr cylinder series, 0.72-0.80 m dead length | Confirmed at source |
| Rexroth ZSF, DBDS, M-3SEW 6, LC cartridges | Read; limits in M5 and M6 |
| Danfoss 4CK300 / 4CK120, 350 bar | Read in B's saved copy. No life or closing time given |
| HYDAC SB330 32 l | Catalogue page read; see M9 |
| Rexroth 4WREEM 6 (RE 29064) | The type exists: it is listed in RE 08012. Its own sheet was not read |
| Danfoss CMA200 | **Not confirmed** whether 200 l/min is per spool or per section |

If CMA200 is rated per section, 0.25 and 0.10 m/s still pass in my model, but the spare lowering pressure at 0.11 m/s downhill is only 2 bar.

Lost-leg peaks above 350 bar on parts rated 350 bar still need the makers' written consent. B says this too.

## 8. Not checked
- danfoss.com and parker.com refused automated access and pubs.volvopenta.com did not connect; I stopped there. So the CMA200 sheet, engine derating at 35 deg C and altitude, heat rejection and starter torque are unverified.
- Closing times (40 ms seat, 15 ms pilot), valve life and relief closing pressure: no maker's data exists in the files.
- Slew relief, valve cover and manifold masses were not recalculated. The parts list total was not traced to the reported power mass.
- My arm stiffness and jam forces are static estimates, not a time simulation. My leg-loss model is a rigid body on springs.
- Hose sizes and common-cause effects of dirty oil were not checked.

## 9. My files
`own_core.py` (geometry, dynamics), `check_gait.py`, `check_cyl_loss.py`, `check_arm.py`, `check_power.py`, `check_extra.py`, `check_round2.py` (stroke, shut-offs), each with its `*_own.json`. Each runs in under a minute with the project's Python environment.

## Recheck 1
Package B's repair, filed after this review, checked against params P2-0.9 and INTERFACES P2-2.1. My code: `check_repair1.py` (ring, stance flow, engine, speeds) and `check_repair1b.py` (stroke, landing, sink, slide, lost leg). Sections 1-9 above describe the state before the repair.

**Verdict: C1 is closed for hip rod 2, and C2 is closed.** B's repaired figures repeat well. The gate stays shut for other reasons: the trip for a moving stance is not proven, and the landing test as tabled still traps oil. B's scripts run cleanly on P2-0.9; results move by under 1.5 %, apart from the knee rows, which CR-B17 changes on purpose.

### Figures
| Item | B | Mine | Result |
|---|---|---|---|
| Prefill oil needed, level / up / down, mean l/min | 79 / -90 / 300 | 79 / -90 / 300 | Same |
| Same, peak | 2 338 / 819 / 1 421 | 2 337 / 820 / 1 422 | Same |
| Corner pressure, level / up / down, bar | 12.6-14.5 / 12.9-14.7 / 10.7-13.1 | 12.7-14.6 / 13.0-14.8 / 10.7-13.1 | Pass, limit 16 |
| Same, relief set 5 % high and 50 ms slow (my assumption) | not run | 15.4 at most | Pass, 0.6 bar spare |
| Largest flow in one corner relief, l/min | - | 258 of 650 | Pass |
| P2, level / up / down, of 452 l/min | 413 / 203 / 260 | 413 / 203 / 260 | Same |
| Swing pressure needed / held, level, bar | 149 / 186 | 142 / 186 | Pass |
| Engine, level / up, kW | 279 / 260 | 277 / 260 | Same |
| Engine, down, kW | 236 | 145 | B cautious: it still feeds the yaw from P1 while the slope drives it |
| **Speed limit, level / up / down, m/s** | **0.265 / 0.114 / 0.115** | **0.267 / 0.115 / 0.118** | **Confirmed** |
| Engine, cutting, kW | 276 | 276 (269 + 7 for P3) | Same |
| Knee spare stroke with CR-B17, each end | 11 mm | 11 mm; dead length 0.654 m | Pass |
| Leg lost, 463 kN, hip / knee: peak, sink | 334 bar, 0.3 mm / 358 bar, 0.9 mm | 334, 0.6 / 357, 5.6 | Holds |
| Same, worst reach barred by the 280 bar rule | Holds | Does not hold, 54 mm | Rule stays essential |
| Sink, all spools opened to tank | 20 mm | 21 mm | Same |
| Slide on 25 deg | 18 mm, then 125 | 18 mm, then 134 undamped | Same |

The speeds and the engine load rest on an A15VLO280 giving full stroke at 1 700 rpm. That is not confirmed: I did not find the data sheet either.

### C1, chamber by chamber
- **Hip rod 2: right in all six states.** It has a way in, a way out and a relief, with no valve between. Swing drive force does not change, because hip rod 2 already floated on the rail. The back force is 13.5 bar x 0.266 = 3.6 bar per hip bore, as filed.
- **Moving stance, swing, locked, power off, recovery: right for all ten chambers.** The table is typed in by rule (`calc_leg.py:16`), not derived from the circuit, so I checked it against the drawing.
- **Landing test: wrong for the rod sides.** The table has stage B shut (`calc_leg.py:16`) while the bores are pumped to load the foot. Hip rod 1 then has no way out except its 1.5 mm relief orifice. This is the same kind of fault as C1. I missed it in the first review.

| Ground under the new foot | Shut hip rod 1 | Hip bores need, instead of |
|---|---|---|
| Hard, level load | 73 bar | 72 bar, 52 |
| Gives 10 mm | 176 bar | 99 bar, 52 |
| Gives 20 mm | 280 bar | 127 bar, 52 |
| Gives 50 mm (package E's limit) | 341 bar, relief opens | 143 bar, 52 |

The bore pressure then no longer shows the foot load, and the seat test relies on it. *Fix:* keep SE1 on and the rod spools open to tank while loading; shut both stages only for the hold. Correct the load signal for rod 1 pressure. Check the time for one more valve closure.

### Findings
| Finding | State | Evidence |
|---|---|---|
| C1 | Closed for hip rod 2; **landing test open** | Above |
| C2 | Closed | Mean and peak balance repeat |
| M1 knee stroke | Closed | Adopted in P2-0.9. `bom.yaml` still lists 0.58 m |
| M2 speed margin | Closed | Leakage and make-up now in `ok()` |
| M3 moving stance | **Open** | Claim corrected, trip described, nothing proven (N1, N2) |
| M4 leg lost | Closed for allowed poses | Depends on the 280 bar rule, PL d in package E |
| M5 oil temperature | Closed | 280 kW at 30 K is 1.46 times the old core; tank at 61 deg C in level walking |
| M6 cold | Closed on paper | Limits right; heater mats have no model |
| M7 cutter relief | Closed | 324 / 306 bar everywhere |
| M8 PL per leg or machine | Partly | Stated openly (5.3e-7 for eight); ruling needed from D |
| M9 accumulators | Closed | 505 of 908 l/min each; European sheet unread |
| CR-E17 | Closed | Second pair in series, own coil supply. B's table uses an 80 kN trip; D-29 says 90. Package C's 90 kN figures, 137 and 134 kN, still pass 141 |
| Minor 1, 2, 3, 5, 6, 8 | Closed | RC1 path, 0.46 s on slopes, travel and seal plan, tilt text, mass table, V2 in parts list |
| Minor 4 dead lengths | Open | No maker has confirmed |
| Minor 7 INTERFACES lines 52, 63 | Partly, with the lead | Line 52 now 276 / 279 kW; line 63 still 55 kg per bank, B has 62 |
| Minor 9 revision marks | Partly | Now P2-0.8; params are P2-0.9 |

### New points from the repair
**N1 (major). The 3 mm motion trip will act on healthy legs on slopes.** As the load moves between legs, the oil in the hip bores alone lets a sound foot move up to 6.8 mm on 25 deg and 2.6 mm on the level, by my model. Load changes used: 85-169 kN on slopes, 94-134 kN level. The trip must subtract this movement using the measured pressure, or use a higher limit and accept more sink. B does not mention it.

**N2 (major). The filed sink of 20 mm is not the worst case.** It assumes the spools open to tank. If the faulty command also joins the opposite chambers to the stance rail, I get 28 mm at 216 bar and 30 mm at 300 bar; 36 mm if the chain is 20 % slower. D should set its limit against that. The slide on 25 deg needs a friction of about 1.1 to stop on the feet, so the feet will probably slip.

**N3 (sound). Knee rod restrictor.** The fault B found is real. The restrictor costs only 1-2 bar in the straight gaits, where knee rod outflow is 6-7 l/min. The two wide checks beside it open with the WE line, so a stuck WE pilot pair removes the restriction. That takes two faults.

**N4 (sound, with a price). Yaw restrictors removed.** Keeping them would cost 43 kW in my model (B: 70) and bar 0.25 m/s, as engine load would be 320 kW. The price is that nothing slows a yaw fault. The slide rests on the trip alone.

**N5 (major). The landing time matters.** With 0.528 s my level limit is 0.247 m/s, just under R07; at 0.50 s it is 0.254. The slopes still pass at 0.552 s (0.108 m/s). The 0.44 s is package E's budget, not a measurement (`calc.py:154`): 0.07 s for pilot and prefill valves, 0.15 s to load, 0.05 s hold, 0.17 s proof load. The prefill valve maker prints no closing time. So only 0.06 s is spare on the level. Ground that gives about 18 mm uses all of it, at E's 300 l/min. On soft level ground the machine will be slower than 0.25 m/s.

**N6 (minor).** The splitter box has two drives, both taken by P1 and P2, so P3 has no confirmed drive. RC1, PR1 and V2 have no model. The parts list plus fuel gives 6 835 kg against 6 947 reported; I did not trace the 112 kg. The power total has 53 kg spare on estimated masses.

`check_gait.py` and `check_cyl_loss.py` run again when these scripts load them, so `gait_own.json` and `cyl_loss_own.json` now hold values with the new knee pin. Sections 2 to 5 quote the earlier run.

### What still blocks the gate
1. **SF02b:** several legs lowered or slid by one gait computer fault. Needs a working trip (N1), a limit from D (N2) and the rig test. Decision D-26 already bars crewed walking until then.
2. **Landing test sequence:** the shut rod sides. A small change, but it affects the seat test signal and SF03.
3. **Evidence no calculation can give:** valve closing times and life, short cylinders, CMA200 rating, A15VLO280 speed, and the ruling on PL per leg or per machine.
4. **R07 level** holds only on ground firm enough for a 0.50 s landing. The client should be told.

## Recheck 2
Package B's repairs 2 and 3, checked against params P2-1.0 and INTERFACES P2-2.7. My code: `check_repair2.py` (flows, pressures, engine, speeds, 80 t), `check_repair2b.py` (landing, limiter test, faults, masses), `check_repair2c.py` (rails during a landing). B's seven scripts ran cleanly in a scratch copy and gave the filed figures. I judge the hydraulics only; package E's trip is being redesigned.

**Verdict: the speeds, the limiter sizes and the 80 t figures repeat. C1 is closed. Two things still fail that package B should have fixed: the inflow half of the standstill limiter test cannot be read as written (R1), and the landing time leaves out the knee (R2). Neither changes R07 at 76.5 t in my model. R1 matters more, because that test is the only cover for a limiter already stuck open (401 kN against 373).**

### Figures
| Item | B | Mine | Result |
|---|---|---|---|
| Speed limit, level / up / down, m/s | 0.260 / 0.110 / 0.109 | 0.258 / 0.108 / 0.112; level 0.265 with B's foot path | **Confirmed** |
| Engine, level / up / down, kW | 286 / 243 / 232 | 281 / 244 / 143 | Same; downhill B is cautious, as before |
| P2, level / up / down, of 452 l/min | 406 / 199 / 260 | 399 / 202 / 266 | Same |
| Swing pressure needed / held, level, bar | 134 / 174 | 154 / 172; 133 needed with B's foot path | Pass |
| Prefill ring, level / up / down, bar | 12.5-14.6 / 12.8-14.8 / 9.8-12.5 | 12.5-14.7 / 12.8-15.0 / 10.5-13.4 | Pass, limit 16 |
| Stance rail, level / up | 281 l/min at 180 / 341 at 191 bar | 287 at 180 / 358 at 191 | Same |
| Limiter use, highest, level / up / down | 90 / 79 / 88 % | 91 / 79 / 89 % | Same |
| Limiter heat, level / slopes, kW | 9 / 4-5 | 9.0 / 4.2-4.6 | Same |
| Level limit if limiters need 20 bar / feet sink 27 mm / stride 1.0 m | 0.253 / 0.252 / 0.247 | 0.255 / 0.255 / 0.242 | Same trend; the 1.1 m stride is needed |
| Net hip pressure, rod share | 0.266 | 0.266 | Same |
| Hip, bar per kN of N / of H, at 1.6 m | 0.47 / 0.50 | 0.472 / 0.501 | Same |
| Knee, same | 0.20 / -0.89 | 0.202 / -0.888 | Same |

### 1. Landing test, chambers, V2
- **The valve sequence is right.** Loading with SE1 and SE2 on and the rod spools open to tank removes the trapped rod oil. Shutting SE1, SE2 and LE together gives two shut seats for the hold. **C1 is closed.**
- **The pressure to load relation is right,** including its warning: 15 kN of side push reads like 16 kN of load. The constants hold at 1.6 m only. The hip goes from 0.41 to 0.55 bar per kN between 1.4 and 1.86 m reach, so package E must use the joint angles.
- **Chamber table: no chamber loses its outlet.** I compared it with the circuit drawing. One entry is incomplete: in landing the knee rod is listed as "Spool to tank", but its only path is the 19 l/min limiter. The two wide checks open with WE, which is off.
- **V2 correction: right.** A plain check would also have kept a leg on the swing rail after V1 shuts. LE now removes that.

**R1 (major, package B). The inflow test cannot be read as written.** The table says "spool fully open", and `calc_leg.py:108` reads the flow from the pressure drop over that spool. A fully open spool loses 16 bar at 200 l/min, so:

| Port | Limiter good | Limiter stuck wide open |
|---|---|---|
| Hip pair or knee bore | 0.6 bar at 38 l/min | 6.9 bar at 131 l/min |
| Yaw bore | 0.3 bar at 26.5 l/min | 3.4 bar at 92 l/min |

The DST P92S transmitter has an error of 1 to 2.5 % of 600 bar (package E, S-E4), so 6 to 15 bar on each side of the spool. The test cannot reliably tell a good limiter from one stuck wide open, and "within 10 %" is far out of reach. *Fix:* part-open the spool so that 50 bar falls across it at the right flow. A stuck limiter then shows about 130 bar, and the flow error is about 8 %. The limiter still has over 100 bar.

The outflow steps are better, because the leg moves. But in 0.15 s the hip turns only 0.16 deg and the knee 0.28 deg, and 10 % of that is 0.02 to 0.03 deg. The encoder is listed at +/-0.1 deg. Allow about 0.5 s a port. The sum of 49 s is right for the times assumed; a readable test needs about 65 s (my estimate). The steps do cover all 14 cartridges of a leg.

**R2 (medium, package B). The landing time counts only the hip bores.** When the foot goes straight down, the knee cylinder must lengthen 0.25 mm per mm. Its rod oil leaves only through the 19 l/min limiter.

| Ground gives | B, s | Mine, hips only | Mine, with the knee, level / slope |
|---|---|---|---|
| 0 mm | 0.34 | 0.32 | 0.35 / 0.38 |
| 12 mm | 0.43 | 0.40 | 0.53 / 0.56 |
| 27 mm | 0.55 | 0.49 | 0.76 / 0.78 |

If the foot may carry a side force of 0.3 of its load meanwhile (assumed), 12 mm takes 0.44 to 0.45 s and 27 mm 0.67 s. B already has "no time to spare" on slopes, so some median landings will overrun 0.53 s. R07 still holds in my model at 0.61 s level and 0.645 s on slopes. On soft ground the machine will wait more often than B says. *Fix:* let LE also open the wide knee rod checks, or bypass that limiter, then recalculate.

**R3 (minor, package B). V1 and V2 are open together while a leg lands.** On the level the swing rail (up to 190 bar) then feeds the stance rail (180) through the leg's gallery. In my model 31 l/min crosses over, P2 goes to full stroke and the swing rail still holds 171 bar against 154 needed. It is harmless, but B charges the press-down oil to P1 and does not mention the link.

### 2. R07 and the cut in rail margin from 30 to 20 bar
- **Justified for steady walking.** B's stance pressure already includes the limiter. All other losses together (spools, held-open checks, hoses, return, inlet, V1) need 11 bar on the level and 8 uphill. That leaves 9 to 12 bar for control.
- **Not much is left for a landing.** Two feet taking 170 l/min each pull the stance rail down 11 to 14 bar in 0.15 s if P1 does not react. P1 must react within that time. AC1 has no precharge in `components.yaml`.
- **It is worth 5 kW and 0.002 m/s.** With 30 bar my level limit is 0.256, so R07 does not depend on it. The report does not mention the change. It should.
- **The level margin stays thin.** If the most loaded leg carries 20 % more than calculated, the limit falls to 0.253.

### 3. Flow limits
- **Sizes, heat and count are right:** 72 fixed, 40 level, 40 switch checks, 8 bypasses. The whole set weighs 133 kg by the parts list.
- **Stuck shut:** no chamber loses its relief. On the level a shut knee limiter pushes the foot sideways at about 105 mm/s; the foot slips at about 88 kN, so its vertical load stays bounded. A shut hip limiter adds about 27 kN per 0.1 s. B's statement holds, but B gives no figure.
- **Stuck open plus a computer fault fails (401 against 373), as B says.** Only the standstill test covers it, so R1 must be fixed first.
- **No maker data** for working pressure at +/-5 %, reverse flow or failure direction. The part is a candidate.

### 4. 80 t
| Item | B | Mine | Result |
|---|---|---|---|
| Speeds, level / up / down | 0.258 / 0.110 / 0.109 | 0.257 / 0.108 / 0.112 | Pass |
| Engine on the level, of 299 kW | 290 | 284 | Pass |
| Hip / knee / yaw pressure, bar | 281 / 312 / 291 | 281 / 312 / 291 | Pass, 18 / 7 / 5 % |
| Lost leg, settled / peak, kN | 372 / 484 | 372 / 484 | **Peak fails 463** |
| 280 bar foothold rule | 0.692 against 0.722 needed | 0.692 | **Fails** |
| Fault with frozen load signals / limiter open, kN | 374-379 / 409-419 | 383 / 419, simple scaling | **Fail 373** |
| 10 % package, level | 0.275 | 0.275 with B's foot path; **0.264 with an even one** | **No reserve** |

- **The 10 % package** needs 335 to 368 kW from the engine in my model, depending on the foot path; B has 345. With B's path the swing rail needs 179 bar and holds 190, and the limiters are at 100 %.
- **Both engines are real and Stage V.** Volvo Penta lists the TAD1385VE at 405 kW, 1 710 rpm and 2 650 Nm. Cummins lists the X12 at 383 kW, 1 900 rpm and 2 299 Nm. I saw both only as search excerpts of the makers' pages; the Volvo page gave no table when opened, and I did not open the Cummins site. Mass, heat and power at 1 700 rpm are not confirmed.
- **The package is not complete.** Pump, cooler and engine are counted. Missing: a larger aftertreatment set, more fuel per shift, and the splitter box. The PVG 350 B is listed at 385 kW at 2 000 rpm, about 1 840 Nm; the package needs about 1 940 Nm at 1 700 rpm less the auxiliaries. The Volvo engine can exceed the box and needs a power limit.
- **Mass:** 7 481 kg with the Volvo and 7 128 to 7 196 with the Cummins, limit 7 100. The sums are right. After B's 165 kg of loss-free savings the Cummins fits (6 963 to 7 031) and the Volvo does not (7 316), before the missing items.

### 5. Items left open before
| Item | State now | Reason |
|---|---|---|
| C1 landing test | Closed | Section 1; R2 is a new timing point |
| M3 moving stance | Partly | Hydraulic limits are right; trip and rig test open with E |
| M4 leg lost | Closed at 76.5 t | Holds only with the 280 bar rule; open at 80 t |
| M8 PL per leg or machine | Open | Ruling by the assessor; B states it openly |
| Minor 4 short cylinders | Open | No maker has confirmed |
| Minor 7 INTERFACES line 63 | Closed | Now 62 kg; CR-B25 asks for 10 kg more |
| Minor 9 revision marks | Partly | B cites P2-2.6, the file is P2-2.7. `components.yaml:44` points to report section 10; it is section 11 |
| N1 trip on healthy legs | With E | Not judged |
| N2 sink with the rail joined | Closed for hydraulics | Pressure no longer sets the flow; B has 16 mm, rig test needed |
| N4 slide on slopes | Partly | Capped at 0.14 m/s; still needs friction 0.92 |
| N5 landing time | Partly | Budget now 0.53 s; see R2 |
| N6 P3 drive | Open | No confirmed third drive |
| N6 valve models, knee stroke | Closed | LCT 40, DR 30, LC 25 named; list has 0.64 m |
| N6 mass | Closed for power (7 082 both ways) | Leg: parts list 1 234 kg, report 1 246; 12 kg a leg untraced |
| Maker data | Open | A15VLO280 speed, CMA200 rating, European SB330 sheet, TAD1183VE derating, valve closing times and life |

### 6. What package B itself still has to fix
1. **R1:** rewrite the inflow test with a part-open spool, and allow longer reading times.
2. **R2:** open the knee rod path during the press-down, correct the table and recalculate the landing time.
3. **Small:** state the 20 bar margin, the V1 and V2 link and the AC1 precharge; complete the 80 t package; correct the two references and the 12 kg.

Everything else that is open needs a maker, a rig, the assessor or another package.

## Recheck 3
Package B, repair 4 (`report.md` of 24 December, params P2-1.0). Only the five points asked for were checked. Own scripts: `check_repair3.py`, `check_repair3b.py`; results `repair3_own.json`, `repair3b_own.json`, `repair3_halfjam.txt`. B's `calc.py` was run in a copy: it ends without error and gives the filed numbers. Nothing here has been tested on hardware.

| Point | State | Severity of what is left |
|---|---|---|
| R1, a limiter stuck **wide open** or shut | Closed by calculation, if the valve bank's own port sensors are good enough | Minor |
| **R1, a limiter jammed part open** | **Not closed.** Larger hole than B states | **Major** |
| R2, press-down time | Closed by calculation | Minor: package E's rerun is due |
| Engine package at 80 t | Closed by calculation | Major until Cummins and Rexroth answer |
| CR-C16, CR-C17 | Fit the circuit | Major: 260 kN is open. Minor: 5 bar spare in the feed supply |
| List of failures | **Not complete** | Minor to fix, but two of the missing items matter |

### 1. R1: the limiter test
**Inflow is now readable.** I get the same figures: good 80 bar, wide open 244, shut 0; level setting 90, 233 or 207, 13. (I treat only the added level cartridge as jammed at 233 bar; B's 207 is the lower case.) With sensors 2 x 15 bar, spool opening 5 % and limiter setting 5 % all added, a good limiter reads 35 to 128 bar (44 to 140 on the level setting) and a wide-open one at least 197. Those extremes lie just outside the pass band, so they give a false alarm, not a missed fault. A spool opening 20 % off gives a false alarm, not a missed fault. 67 s for eight legs repeats.

Two limits on that:
- **The reading needs a sensor between spool and limiter.** The pressure sensors at the cylinders sit after the limiter and would show 287 bar difference whatever the limiter does. The only sensors in the right place are those inside the CMA200 (`signal_list.csv:30`, "2 pressures", maker data TO VERIFY). B's 1 % and 2.5 % are not maker figures for them. `components.yaml:78` says only "port sensor".
- **"At every port, even if all sensor errors add up" (`report.md:12`) is not right for two joint readings.** The knee rod with LE on has 0.33 deg between good and open, and the knee bore on level setting 0.34 deg between good and shut. All errors added make 0.40 deg. B's 0.28 is the root of squares. Reading both for longer (0.7 s for the knee rod) cures it at no cost.

**The part-open jam is the real gap.** B admits that a limiter that lets 69 l/min through in a fault can pass (`report.md:57`). That is the **inflow** test, and I get the same 69 l/min at 216 bar (46 % of wide open, 85 l/min at 330 bar). B does not give the figure for the **outflow** test. Those are separate cartridges, and they are the ones that let a leg sink. The angle reading is coarse:

| Outflow cartridge | Good, deg | Largest jam that still passes, share of wide open | Flow in a fault at 216 bar, l/min (right / hidden / wide open) |
|---|---|---|---|
| **Hip pair, 0.40 s** | 0.43 | **76 %** | 38 / **114** / 149 |
| Hip pair, read for 1.0 s | 1.08 | 59 % | 38 / 87 / 149 |
| Knee bore | 0.74 | 46 % | 38 / 69 / 149 |
| Knee rod | 1.17 | 96 % | 19 / 72 / 75 |
| Yaw bore | 1.58 | 37 % | 27 / 39 / 104 |

This takes the tightest limit that gives no false alarms (5 % setting and 0.14 deg). B gives no pass limits for the angles.

**What it does.** In a leg loss alone, nothing: the spool still sets the flow. It counts only if the gait computer also fails. By hand, a jam of 69 l/min lets that leg sink 2.3 mm more before the valves shut, which can move up to 35 kN to its neighbours. I then ran a copy of package E's own fault model with only the jammed orifice changed (25 deg, one safety set shutting the valves). It is a short random search, so the loads are lower bounds:

| Jammed cartridge | 76.5 t | 80 t | Limit |
|---|---|---|---|
| None | - | 349 kN | 373 |
| Inflow hidden (46 %), any port | 361 | 369 | 373, passes with 1 % |
| **Hip outflow hidden (76 %)** | **379** | **390** | **Fails** |
| Hip outflow, read for 1.0 s (59 %) | - | **391** | **Fails** |
| Wide open | 419 | 403 | Fails, and the test finds it |

So **a jam the test cannot see can break the 373 kN limit, at 76.5 t as well.** It needs two faults: the hidden jam and a computer fault in the same walk. A longer reading does not cure it. A pressure reading would: run the outflow with the leg spool part open to tank, as is now done for the inflow. The limit must then be set with package E at about 46 % or less.

### 2. R2: the press-down
- **The times repeat.** With 49 l/min from the knee rod I get 0.27 / 0.35 / 0.44 s on the level and 0.30 / 0.38 / 0.47 s on slopes for 0 / 12 / 27 mm of give. The knee rod is no longer the slowest part.
- **The next leg is ready after 0.38 s level and 0.50 s on slopes** at 12 mm (B 0.40 and 0.50), of 0.53.
- **Little is spare on slopes.** If the foot meets the ground early (B adds 0.05 s) it is 0.55 s. With 27 mm of give it is 0.59 s. The machine then waits a moment. The speeds hold up to 0.65 s, so R07 stands.
- **Checked and harmless:** with the swing pilots off 0.05 s early the wide knee checks also shut. The knee rod still gives off 160 to 300 l/min at that moment. If the checks need 30 ms to shut, as B's figures imply, the foot is 0 to 1 mm out of place at contact. If they shut at once it is 5 to 13 mm. The rig test should look at this.
- **Still due:** package E has not rerun its fault cases with 49 l/min on the landing leg (CR-B28).

### 3. The engine package at 80 t
| Item | B | Mine |
|---|---|---|
| Speed, level / up / down, m/s | 0.275 / 0.112 / 0.112 | 0.274 / 0.119 / 0.113 |
| Level with an even foot path | 0.259 | 0.264 |
| Level without P3 | 0.242 | 0.242 |
| Engine at 0.25 / at 0.275, limit 345 kW | 297 / 336 | 293 / 325 |
| Swing rail at 0.275, needed / held, bar | 188 / 190 | 179 / 190 |
| Limiters at 0.275 | 99 % | 100 % |
| Parts list, power group / leg, kg | 6 884 / 1 248 | 6 881 / 1 248 |

- **R07 is met by calculation at 80 t.** The 10 % on the level has no reserve, as B says.
- **What B no longer says: the body cannot be steered in height at 0.275 m/s.** The knee limiter is fully used by walking. At the worst instant the height control left is 0 mm/s at 0.275 and 10 mm/s at 0.25, against package E's 15. B's own `calc_leg.py` still prints the 10 mm/s at 0.25, but this report has dropped it. The usable level speed is therefore nearer 0.25 than 0.275 until package E accepts less.
- **Cummins data.** I saw them only as search excerpts of the maker's pages; I did not open the site. They list a Stage V rating of 373 kW (500 hp) at 1 800 rpm with 2 169 Nm at 1 400 rpm. 373 kW at 1 800 is 1 979 Nm, so 363 kW at 1 750 rpm needs torque just flat below 1 800. The published points allow that. **No excerpt gives a figure at 1 750 rpm or a continuous rating.** Dry mass is 862 kg on the web page and 930 in a bulletin; B uses the higher one.
- **Params D-36 still says 383 kW** (`params.yaml:306`). That is the other rating, at 1 900 rpm. B uses 373.
- **Mass repeats** within 3 kg. The limits are 7 100 and 1 250; the leg has 2 kg left. The pumps in line depend on through-drive figures that no maker has confirmed. If Rexroth refuses, the fallback is 42 kg too heavy.

### 4. CR-C16 and CR-C17
- **Feed supply 185 bar:** 1.05 x 130 + 14 + 14 + 10 + 5 = 179.5 bar needed. 5.5 bar is spare. A reducing valve that sags by 3 % uses all of it. B should state its tolerance.
- **Tilt relief 75 bar:** with the reliefs alone, 5 % high, my static push rises from 219 to 246 kN. B and C have 222 and 260. All are above the accidental 200 kN. **It fails when both trips are dead.** Params D-37 records it as open and not accepted. The structure or the relief must change, or someone must accept it by name.
- **Slew damper:** with both lines trapped at 70 bar the high line reaches 137 bar at 111 kNm and 164 at 147 kNm, below its 210 rating. The low line stays at 38 bar or more, above the 30 bar precharge, so both dampers work. Oil 20 K warmer lifts the trapped 70 bar to about 102; oil 20 K colder drops it to 51. Both are acceptable. The trap pressure must be read before every cut, because the damper works much less well without it (B: 153 not 127 kNm).
- **Order of work:** the limiter test before levelling back is right.

### 5. Is the list of failures complete?
No. Section 8 is the table a reader will use. These are missing from it:

| Missing in section 8 | Where it is now |
|---|---|
| **Hidden hip outflow jam plus computer fault, 379 to 391 kN of 373** | Nowhere |
| **Height control 10 mm/s at 0.25 and 0 at 0.275, 15 wanted** | Nowhere; dropped since the last issue |
| Lost leg, peak 484 of 463 kN at 80 t | Section 5 |
| 280 bar foothold rule at 80 t | Section 5 |
| Fault with frozen load signals, 374-379 kN at 80 t | Section 5 |
| Static push 260 of 200 kN with both trips dead | Section 7 |
| R11, output below target | Section 6 |
| Without P3 0.066 m/s downhill; one accumulator 0.235; ground resistance doubled 0.225 | Section 3 |
| Cold start at -10 deg C without heat | Section 4 |

Section 8 also quotes 401 and 382 kN for 76.5 t only, not 409-419 at 80 t. `components.yaml:49` still points to report section 11; it is now section 9. SF02 at PL d for eight legs is listed correctly as not proven.

### 6. Still open from earlier rechecks
M3 and N4 (trip and slide: rig test, friction 0.92), M8 (safety level per leg or per machine: assessor), minor 4 (short cylinders: maker), N1 (with package E), N6 (P3 through drive: maker), all maker data. The 12 kg a leg is now traced: closed.

**Before the next freeze:** (1) add a pressure reading to the hip outflow test, with pass limits agreed with package E; (2) put the nine missing items in section 8; (3) correct the claim in `report.md:12` and the 383 kW in D-36.

## Recheck 4
Package B, repair 9 (`report.md` of 25 December, INTERFACES P2-3.9). Only the eight changes asked for were checked. Own scripts: `check_repair4.py`, `check_repair4b.py`, `check_repair4c.py`, results in the `repair4*_own.json` files. They use no calculation module of the project. Nothing has been tested on hardware. Line numbers are those of B's `report.md`.

| Point | State | Worst severity left |
|---|---|---|
| 1. Bored rods, legs | Closed by calculation | Minor |
| **1. Bored rods, lift and tilt** | **Not shown: fatigue leaves out the pin friction bending** | **Major** |
| 2. Engine and pump line | Closed by calculation, four maker answers needed | Major until answered |
| 3. V3 and limiters | Sizes right; tolerance and stuck-open flow not proven | Major |
| **4. Shared feed cap stuck open** | **Open. There is a simple cure** | **Major** |
| **5. Oil holds both valve stages open** | **Open. The new parts are real but are no cure** | **Critical** |
| 6. Yaw after a lost leg | Can be closed; the 324 bar does no harm | Minor |
| 7. Speeds at 80 t | Closed by calculation; no time to spare on slopes | Minor |
| 8. Masses, parts, prices | Closed | Minor |

### 1. Bored rods
| | Hip | Knee | Yaw | Lift | Stick | Tilt |
|---|---|---|---|---|---|---|
| Stress, mine / B, MPa (limit 467; stick 400) | 295 / 300 | 251 / 255 | 255 / 258 | 211 / 219 | 127 / 134 | 160 / 163 |
| Buckling factor, mine / B (3.5 needed) | 11.8 / 11.4 | 16.1 / 15.6 | 14.3 / 13.8 | 6.8 / 6.7 | 16.3 / 15.6 | 33.7 / 31.2 |
| **Fatigue damage, B; with pin friction (limit 1)** | 0.14; 0.4-0.6 | 0.00; 0.0 | 0.09; 0.2 | **0.74; 1.4-2.2** | 0.36; 0.7-1.1 | **0.55; 1.1-1.6** |

- **Strength and buckling pass.** The yield figures B quotes from memory (700 MPa up to 160 mm, 600 above) agree with what I remember of EN 10083-3. Neither of us has read it.
- **Major: the fatigue check leaves out bending.** B's strength check counts pin friction of 0.15 and gets nearly double the plain stress (hip 172 to 300 MPa). Its fatigue check uses the plain stress only (`calc_weight.py`, section 1b). With the same friction the stress range at the end of the bore rises by 1.23 to 1.35 and the damage by 2 to 4.5. The leg rods still pass. **Lift and tilt go over 1, the stick may.** This is an upper bound: it assumes the friction moment swings fully with every load cycle. B has to show less.
- **Simple cure:** solid lift and tilt rods in 34CrNiMo6. That costs about 76 kg.
- **Minor: the plug has nothing to rest on.** The bore has one diameter to the end, and 375 bar pushes the plug in with 266 kN at the hip and 424 at the knee. A 5 mm step leaves a thin nose under the thread: 288 MPa at the hip, 190 at the knee, **431 of 467 at the yaw**, before any thread preload. The yaw needs a smaller bore near the nose.
- **Minor: no check of the eye is reported.** With an assumed eye of twice the pin diameter I get 45 to 82 MPa in pull. That is harmless, so the eye is no risk, but it has to be written down.
- **Sealing:** the rod does get 0.07 to 0.09 mm thinner at 375 bar, as B says. Only the seal maker can say if that is allowed.
- **Mass saved** repeats: 1 228 kg on the 40 leg cylinders.

### 2. Engine, pump line, cooling
| 80 t | B | Mine |
|---|---|---|
| Engine at 0.25 level / 0.10 up / 0.10 down, kW (limit 345) | 293 / 251 / 207 | 290 / 250 / 129 |
| Swing pump at 0.25, l/min (limit 466) | 395 | 393 |
| P1 through drive / input shaft, Nm | 1 596 / 3 156 | 1 596 / 3 155 |

- **The power is right.** Downhill I get less, because the legs are then pushed by the weight. B's figure is on the safe side.
- **Cooling fits:** about 255 kW of heat in the oil at 0.25 m/s against a 335 kW cooler.
- **Torque:** 363 kW at 1 750 rpm needs 1 979 Nm. The 373 kW rating is listed with **2 169** Nm at 1 400 rpm. B's source list (S-B34) gives 2 299, which belongs to the 383 kW rating. The needed torque still lies inside the published points. I saw them only as search excerpts.
- **The two pumps can ask for 3 155 Nm and the engine gives about 2 000.** The power limiter must therefore work at all times, or the engine stalls. B does not say how fast it reacts.
- **What the makers must confirm.** Cummins: (1) 1 979 Nm continuous at 1 750 rpm, on HVO, at 35 deg C; (2) heat to coolant and charge air; (3) the bending load of a 425 kg, 1.45 m pump line on the flywheel housing, about 2.7 kNm without the rear support, and the torsional vibration of that line. Rexroth: (4) A15VLO280 at 1 750 rpm and full stroke, 1 596 Nm through P1, and a drive for P3 on P2.
- **All fallbacks are over the mass limit** (line 114). So answers 1 and 4 decide whether this power group exists.

### 3. V3, limiters, standstill test
I read the Danfoss sheets for 2CFRC60 and FAR1-16 directly on assets.danfoss.com.

| B's claim | Maker's sheet | Result |
|---|---|---|
| 28, 34, 26.5, 19 in range 4-40; 44 and 56 in range 6-60; 350 bar; 0.29 kg | The same; 1 l/min steps | Right |
| FAR1-16 for 88 l/min, 350 bar, 0.67 kg | 3.8-114 l/min, 350 bar, 0.67 kg | Right |
| 2CFRC60: no tolerance printed, curve falls 8 % | No tolerance; 40 falls to 37 | Right |
| FAR1-16 "bench-set to +/-5 %" (`bom.yaml`, B-LV-33) | **+/-10 % from 30 to 114 l/min** | **Not proven** |
| V3 stages start to control at 14 bar | **About 18 to 20 bar on the curve** | Wrong, harmless: 96 bar is left, 40 needed |
| Hip cartridge jammed wide open: 110 l/min | **No figure.** The curve shows nearly full flow already at 0 bar "load pressure" | **Not proven** |

- **Major: the 110 l/min has no basis.** It assumes control starts at 14 bar, a figure from another maker's part. Package E allows 130, which needs 10.0 bar or more. At 7 bar it is 156. The sheet cannot settle it. B says so too. Its own fallback, two 14 l/min cartridges side by side, should be taken unless Danfoss answers.
- **Minor: 10 % tolerance takes the last time on slopes.** With caps at -10 % the press-down is 106 l/min and the next leg is ready after 0.58 s, not 0.565, of 0.57. At +10 % it is 126 l/min, and package E ran less.
- **The standstill test finds what B says.** My readings: 80 good, 176 one 88 cap open, 5 shut, 80 one 56 cap open (not seen), 154 or 136 both open, 36 one shut. Good stages with +/-10 % caps read 62 to 103 bar, inside the band of 52 to 106.
- **Half-jammed hip cartridge: B's 54 l/min is the inflow side only.** On the outflow side up to 80 l/min can stay hidden. That is below package E's 130, so **my major finding of Recheck 3 is closed**, on two conditions: the 130 is confirmed, and package E runs the limiter jam at 80 t. So far it was run at 76.5 t only (367 / 392 kN).
- The test still needs the CMA200's own port sensors. Their accuracy is unknown.

### 4. Shared feed cap
- **B missed a simple cure: a second cap in series,** as it did for V3. One stuck cap then changes nothing: 186 to 190 kN instead of 212 to 240, inside 200.
- **The pressure allows it.** The sheet asks for 6 to 14 bar per cap. At 14 bar the supply needs 193.5 bar. A setting of 201.6 to 201.9 bar with +/-4 % then just stays under 210. At 6 to 10 bar there is room.
- **Put the second one behind the 3 micron filter and take another make.** Today the only cap sits in front of the filter (line 176), so dirt reaches it first. Add a pressure point between them so that each can be tested. About 2 to 3 kg and GBP 600 to 1 000, my estimate.
- Package E already plans an oil flow sensor in this line (its report, line 216). It would also find a stuck cap while cutting. B does not use it.
- **Both trips dead, 271 to 302 kN, is not cured by this.** It stays a fail that someone must accept by name, or the arm must carry it.

### 5. Oil that holds both stages of a leg open
- **The parts are real.** A complete HYDAC DFZ size 30 with a 3 micron BH/HC element is in the maker's catalogue (part 2062076); B had only seen it in size 110. The catalogue gives 23 l/min for that size and a French sheet 80: ask. HAWE NBVP 16 exists with 400 bar and 20 l/min. Sun CKIB and CKEB exist at 350 bar and 3 to 1. A distributor lists CKIB at 460 l/min, B writes 480. I found no closing time and no mass for the CKIB.
- **They are not a cure, and B says so.** The filter does not stop dirt that is made after it, water, varnish or wear debris in the valves. The sensor warns; it stops nothing. Two makes help against a design fault, but both still sit in the same oil. Package E gives 464 to 506 kN settled and 568 to 639 peak against 373 and 463. **Critical if anyone is aboard while walking.**
- **The new makes open a new gap. Major.** Package E passes at 105 ms from wrong frame to shut valves and fails at 130 (its report, line 144). The 74 ms were calculated with the old valves. No closing time is known for the Sun checks or the HAWE pilots, so the trip is unproven for every fault, not just this one.
- **A better way to look at:** a third way to stop that does not use the pilot oil. If each safety set could also cut the 24 V of the other set's spools in the CMA200, the spools would centre and close the leg even with both holding stages open. Whether they do so on loss of power, and how fast, is a question for Danfoss. Neither B nor E lists it.

### 6. Yaw after a lost leg
- I get 325 bar for 370 kN with 0.38 of it sideways at the longest reach. B's 324 is right for that case, but the highest load, the longest reach and a push square to the leg do not meet in one released pose. Package E's 298 is the figure to use.
- **Even at 324 bar nothing breaks.** The relief opens at 304 bar and that leg still holds 132 of 141 kN. The missing 9 kN go to five other legs, 2 kN each. Six feet could hold 790 kN sideways; the machine needs 332 to 371.
- Change the status from "fails" to "passes, relief may open and the leg turns up to 0.6 deg" (package E's figure). Package G must take 299 kNm on the leg.

### 7. Speeds at 80 t
| | B | Mine, masses with 15 % growth |
|---|---|---|
| Level / up / down, m/s | 0.265 / 0.106 / 0.108 | 0.262-0.266 / 0.108 / 0.110 |
| Up / down with 0.60 s transfer | - | 0.105 / 0.108 |
| Up / down with 27 mm of give, 0.71 s | 0.095 / 0.095 | 0.096 / 0.098, **fails** |
| Level with 0.48 s transfer | about 0.275 | 0.275 |
| Next leg may lift, up / down | 0.56 / 0.565 s | 0.54 / 0.54 s of 0.57 |

- **R07 is met on ground that gives 12 mm.** It fails on softer ground.
- **The new downhill foot path is not critical in my model:** the old one, mirrored, gives 0.108. So a small change by package E would not break R07.
- **Package E still works with 0.60 s** (its report, line 59). It must accept 0.57 s. In my model R07 also holds at 0.60 and 0.65 s.
- The height control lost in Recheck 3 is back: at 0.265 m/s the knee limiter is 83 % used. **That finding is closed.**

### 8. Masses, parts and prices
- **The parts list adds up:** 1 112 kg a leg and 6 867 kg for power (B 6 870). V2 (B-LV-23) has no mass; it must say where it is counted.
- **I found no invented part.** All makers and types I looked up exist. All prices are marked as estimates without a quotation, so none is presented as a real price.
- **For the lead:** `params.yaml` still gives an uphill shift of 0.20 m and a hip pin 1.70 m above the foot. B works with 0.30 and 1.53, as INTERFACES says (`legflow.py`, line 7). Any package that reads params alone gets the wrong legs.

### What blocks closing Phase 2
1. **Oil that holds both stages open** (point 5): a third way to stop, or a written rule that nobody is aboard while the machine walks.
2. **Closing times of the new holding and pilot valves:** under 105 ms in all, from the makers or a bench test. Until then SF02b is not shown.
3. **Danfoss:** wide-open flow of the 28 l/min cartridge, or take the pair of 14 l/min.
4. **Shared feed cap:** second cap in series. **Both trips dead** needs a name against it.
5. **Lift and tilt rods:** fatigue with bending, or solid rods.
6. **Cummins and Rexroth:** torque at 1 750 rpm and the through drive. There is no fallback inside the mass limit.

Points 4 (cap) and 5 are paper work for package B. Points 2, 3 and 6 need makers. Point 1 needs a decision. The remaining fails (soft ground, 10 % speed margin, lost-leg peak, 280 bar rule at 80 t, R11) are listed honestly in section 8 and need the client's acceptance, not another repair.
