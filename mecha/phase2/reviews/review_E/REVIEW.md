# Independent review E: controls and sensors
Reviewed: `phase2/E_controls_sensors/` as filed 24 December 14:39 (header P2-0.9), judged on params P2-1.0. My code is in this folder and imports no project module, except `check_their_code_deeper.py`, which runs package E's own `sf02b.py` in a scratch copy. Both sides are calculations. Nothing has been built or tested.

## 1. Verdict
**Not ready for a person to sit inside while it walks. Two critical and nine major findings.**

- **SF02b, the trip that protects the crew from a gait computer fault, is not shown to hold.** My model breaks both load limits on level ground and 10 deg. Package E's own code goes from 357 to 401 kN on 25 deg once the friction is set on the real slope and the search goes deeper. The limit is 373.
- **Its PL e rests on counting half of it.** That half alone does not protect the machine in my model. The same kind of short count is in SF12, SF23 and SF01.
- What is sound: gait margins repeat to 0.02 m, the failure-rate arithmetic repeats to 1 %, and every script reproduces the filed results exactly.
- Package E is open about most weak points: the half count, 95 % coverage, 5 % shared cause, 112 ms, dead sensors "not met". No invented part was found.
- Decision D-26 (no crewed walking before the leg rig proves SF02b) must stay. One rig leg cannot prove it alone, because the failure is load passing between legs.

## 2. Comparison
"Like for like" means my model with package E's simplifications and fault set. Limits: 373 kN settled, 463 peak, 30 mm sink.

| Item | Theirs | Mine | Difference | Result |
|---|---|---|---|---|
| Level pairs, stride 1.1 m, standing / lost, m | 2.37 / 0.77 | 2.375 / 0.770 | 0 | Pass |
| 10 deg pairs; sideways; turning, lost, m | 0.56; 0.65; 0.63 | 0.563; 0.657; 0.631 | 0 | Pass |
| Starts and stops, level; 10 deg, lost, m | 0.75; 0.54 | 0.750; 0.544 | 0 | Pass |
| 25 deg ahead; sideways; turn, at the trip, lost, m | 0.30; 0.25; 0.36 | 0.297; 0.265; 0.366 | up to 0.02 | Pass |
| 25 deg starts and stops at the trip, worst: lost, m; foot, kN | 0.20; 356 | 0.211; 357 | 0 | Pass |
| Same foot load at 80 t, kN | - | 373 | scaled by 1.046 | **At the limit, no spare** |
| **SF02b, level and 10 deg, settled / peak, kN** | 343 / 383 | like for like 381 / 475; **full 416 / 525** | +21 / +37 % | **Fail** |
| **SF02b, 25 deg, settled / peak, kN** | 357 / 367 | like for like 410 / 436; **full 485 / 595** | +36 / +62 % | **Fail** |
| SF02b, sink, mm: level; 25 deg | 14; 16 | 23; **38** | +9; +22 | Pass; **fail** |
| **SF02b at 80 t: level; 25 deg, kN** | not run | **423 / 527; 517 / 613** | - | **Fail** |
| **Movement half alone, level and 10 deg** | "enough" | **441 / 624 kN, 49 mm** | - | **Fail** |
| Load half alone, level and 10 deg | "enough" | **424 / 524 kN, 64 mm** | - | **Fail** |
| PFHd SF01; SF02; SF03, per h, their count | 6.1; 3.6; 2.1e-8 | 6.1; 3.6; 2.1e-8 | 0 | Arithmetic agrees |
| PFHd SF02b and SF12; SF04; SF23, their count | 8.3; 4.4; 8.9e-8 | 8.3; 4.4; 8.8e-8 | -1 % | Arithmetic agrees |
| PFHd EX4; EX7, their count | 4.1e-8; 2.7e-7 | 4.1e-8; 2.6e-7 | up to -4 % | e; d, agrees |
| **SF02b, both halves of one leg** | 1.1e-7, d (reported) | 1.05e-7, d | 0 | **Misses e** |
| **SF12; SF23, ground plane from three feet** | 8.3; 8.9e-8, e | **1.8e-7, d; 1.8e-7, d** | x 2 | **Misses e** |
| **SF01, set B with the pressures it now reads** | 6.1e-8, e | **1.1e-7, d** | x 1.8 | **Misses e** |
| EX4, all five bridges counted | 4.1e-8 | 6.1e-8 | x 1.5 | e; pins need 180 years, not 110 |
| Rubble landings inside 0.53 s | 96 % (params); 93 % (their file) | 87.5 % | -6 to -9 points | **Fail** |
| False trip, foot drops 10 mm suddenly: floor; rubble | 53; 18 % | 95; 26 % | higher | See M5 |

## 3. SF02b in detail
### What I ran
Rigid body; leg stiffness from the oil columns of each pose, coupled in three directions; friction cone on the real ground plane; each cylinder may be commanded separately. 9 000 to 53 000 runs a case. **These are the worst cases found, not proven maxima,** and most were found by steering the search. Of purely random faults at most 0.01 % went over the limits on level and 10 deg, and 0.07 to 0.24 % on 25 deg. A software fault is not random, so this is no defence.

| Level and 10 deg, bare rock unless named | Settled / peak, kN | Sink, mm |
|---|---|---|
| Package E's fault set; each cylinder alone | 409 / 520; 416 / 525 | 14; 23 |
| Ground: floor; rubble | 383 / 493; **340 / 437, passes** | 23; 29 |
| Friction 0.5; 0.9 | 391 / 462; 415 / 513 | 23; 21 |
| Feet carry uneven load at the start (up to 30 kN) | 401 / 487 | 24 |
| Command swings to and fro at 2-10 Hz | 409 / 503 | 14 |
| Two commands in turn; part speeds | 405 / 499; 409 / 489 | 15; 15 |
| **During the landing test** | **425 / 534** | 11 |
| All eight feet down (square, or between steps) | 401 / 465 | 17 |
| Loads; angles of the worst leg frozen in both sets | 408 / 502; 416 / 497 | 12; 23 |

- The worst poses are a leg just landed, going ahead, sideways, turning or stopping. Oscillation and two-stage faults add nothing. 25 deg on rubble still gives 439 / 478.
- **Consequence.** A static 416 kN is 12 % over the leg's 373. 525 kN is 8 % over the 485 kN accidental load, which package A uses to 88 % (`A_legs_structure/report.md:9`), so about 95 % of a limit A itself marks "review needed". The machine does not tip in any case: standing margin stays above 1.7 m.

### Package E's own code, searched deeper
100 s a case, same fault set and rock stiffness, sum check on.

| Case | Filed | Unchanged code | Friction on the real slope only (`cone_change.txt`) |
|---|---|---|---|
| Level and 10 deg | 343 / 383 | 364 / 392 | 369 / 399 |
| 25 deg | 357 / 367 | 370 / 405 | **401 / 433, fails 373** |

So I can confirm "inside the limits up to 10 deg" with package E's model, with 1 % left, and not with mine. The gap between the two models is stiffness coupling and opposite hip and knee movement.

### A set of changes that passes in my model (level and 10 deg only, one search each)
| Change | Settled / peak, kN |
|---|---|
| Press-down 100 l/min; or band 40 / 60 kN; or valves in 50 ms, each alone | 398 / 496; 391 / 479; 414 / 476 |
| Yaw at 22 mm/s also on the level, alone | 376 / 420 |
| **Yaw 22 mm/s, band 40 / 60 kN, press-down 100 l/min** | **349 / 367** |

This costs walking speed (package B needs 59 mm/s of yaw for 0.25 m/s), landing time and more false trips.

## 4. Findings
### Critical
**C1. SF02b does not hold the load limits.**
- *Evidence:* section 3. Three causes in `sf02b.py`:
  - Lines 37-38 put the friction cone on the horizontal. On 25 deg this lets a foot push much harder downhill than friction 0.7 allows.
  - Hip and knee always act together, both lowering or both pushing (modes "S" and "P", line 128). One computer fault can move them in opposite ways.
  - The search has not converged: 25 random starts, then only the modes are improved, never the yaw command (lines 127-135).
- `report.md:5` calls 357 / 383 "the worst of six searches over every pose".
- *Fix:* correct the friction, free each cylinder, search until seeds agree, then choose limiter values. Until then the values in `INTERFACES.md:99` are provisional.

**C2. PL e for the crew functions depends on counts that leave out parts they need.**
- **SF02b** (`calc_safety.py:23`) counts three angles and one tilt sensor, because "movement or load alone is enough". In my model neither is enough (section 2; I froze the signals of all eight legs, package E's runs freeze one). Package E's own case with one leg's load signal frozen and no sum check fails too, 441 / 513 (`report.md:82`); the sum check it then relies on uses load sensors that are not counted. Counted with them the channels are 9 and 18 years and 3.5e-7.
- **SF12, SF23** (`calc_safety.py:34, 36`) count the angles of one leg. A ground plane needs at least three feet: nine angles, 21 years a channel, 1.8e-7, **PL d**. With all eight feet: 10 years, 4.8e-7.
- **SF01** (`calc_safety.py:18`): set B counts eight pressures, but `report.md:30` says it now also reads knee bore and rod, and the load formula uses the corner pressure. That is 28 sensors: 33 years, 1.1e-7, **PL d**.
- *Fix:* one agreed definition per function, then count every part whose hidden failure defeats it.

### Major
**M1. A slow common sink is never detected.** The leg check forgives 20 mm/s (`sf02b.py:114`, `vb=.02`), and a body that sinks evenly changes no load, lean, travel or sum.
- Mine: at 35 % of the hip limit all legs sink 52 mm in 5 s and nothing trips in any pose. At 50 % on 25 deg, 76 mm. It goes on until the operator acts or the belly lands.
- `report.md:81` files this as "30 mm, ok, sink at the limit". The simulation simply ends at 2.5 s (`sf02b.py:250`). At 5 s their code, with only the friction corrected, gives 60 mm.
- *Fix:* add an absolute body-height limit from the joint angles.

**M2. The two safety sets are not independent enough for the PL e margin.**
- Same angle sensor, pressure sensor, X20 modules, leg valves and oil. `CCF` (`calc_safety.py:52`) gives diversity 0 and still reaches 80 of 65. It takes 25 points for contamination and EMC; package E's own parts list marks dirty oil **OPEN** (line 116), and EMC is only a named test target. Without them it is 55, and **no Category 3 or 4 may be claimed.**
- Shared cause 3 % instead of 2 already puts SF02b, SF12 and SF23 at d; so do parts 20 % worse or coverage 97 %.
- 99 % coverage is assumed. Makers give 94.7 % for the pressure sensor (S-E4) and, by a search excerpt, 0 % for the INY360D inclinometer by itself. The rest must come from comparison, and that finds a frozen load signal within one step in only 24-30 % of cases.
- Set A and the main controller read two bridges on one ankle stud. A bent or loose sleeve moves both. Set B uses pressure, so SF03 stays two-channel; the "ankle against pressure" check does not lose its value.
- I found nothing in package E's or D's report on who writes the software of the two sets, or whether it is written twice. The same error in both defeats every function here.

**M3. The inclinometers may be unable to do the job.** Set A uses a gravity type (measuring principle not confirmed at source).
- Body sway of 0.05 g, the project's own figure, reads as 2.9 deg of false tilt, and up to 9 deg/s at 0.5 Hz. The lean-rate trip is 1.5 deg/s and the crew stop is at 9.5 deg. Either it trips falsely or it is filtered and slow. `sf02b.py` tests false trips with the true body rate, not with a sensor.
- Search excerpts of the maker's data: +/-0.5 deg, 0.027 deg per K, 25 ms delay. Over 30 K that is up to 1.3 deg, against "0.5 deg" for the whole slope error (`report.md:194`) and 3 ms for a sensor in the chain.

**M4. The reaction chain is mostly assumption.** Of 74 ms, 15 ms (supervisor) is assumed, 40 ms (seat) is package B's own limit, not measured, and only the pilot's 10-15 ms has a maker's excerpt (`calc.py:164-165`). That is trip to shut. Fault to shut has a median of about 105 ms in my model and can exceed 1 s for weak faults. SF02 takes 112 ms on light legs against 100, and 291 ms if the X20 analogue modules still update every 200 ms.

**M5. On rubble the machine will often stop, and 0.25 m/s is not reached.** The level gait lands 5 580 feet an hour.

| Assumed soil give, median | Within 0.53 s | Late landings an hour | Refused footholds an hour |
|---|---|---|---|
| 6 mm | 98 % | 120 | 6 |
| 12 mm (package E's value) | 87.5 % | 700 | 106 |
| 20 mm | 70 % | 1 660 | 525 |

- `params.yaml:238` and D-30 say 0.53 s covers 96 %. That belongs to 200 l/min. At the adopted 170 their own file gives 92.9 % plus 1.8 % refused (`sf02b_normal_results.json`).
- The rest wait, and the report gives no time or speed for that. If each refused foothold costs 10 s, speed falls to 0.19 m/s; R07 has 4 % spare.
- **False stops:** if 1 % of landings later settle suddenly by a median of 3 mm I get 2 stops an hour, at 5 % about 10. The range over my assumptions is 0.5 to 38. **No soil has been measured, so nobody knows.** Usable on a prepared floor with small drops; not shown on rubble.

**M6. A frozen load signal is found within one step in 24-30 % of cases, and up to 9 s later.** Not acceptable as "detected" for 99 % coverage at PL e. Package E's mitigation (the fast sum check) holds in their model and not in mine (408 / 502). *Fix:* compare each load with the value expected from statics at every lift and landing, not only with its twin.

**M7. No answer for a full 24 V loss in mid-step.** The parts review covers one feed or one safety set. With all 24 V gone the valves shut, which is right, but a raised foot runs on 165 mm (package B) and stays up, and the report gives no undervoltage limit, no ride-through and no restart rule. Six legs do stand (2.35 m margin on 10 deg), so this is a gap, not a fall.

**M8. Radio security and EMC are missing.** I found no text in the report, sources or `INTERFACES.md` on a stranger's or a second transmitter, pairing, or jamming, although the radio walks the machine above 10 deg. EMC is one line in `sources.md:41`, "from memory", for a machine with 500 signals, long 4-20 mA lines and coil currents.

**M9. The X20 modules have no shown rating for this machine.** The only figures seen are 5-45 C and 0.7 g for marine approval (S-E25). Every PL e function runs through them. Sprung heated trays are drawn up but have no vibration or cooling calculation. Whether each input of the X20cSA4430 may be used alone at PL e is also unread; if not, package E adds 4 kg and GBP 30 k.

### Minor
- **m1.** SF23 and EX7 are not in package D's table; "e (mine)" and "d (mine)" are package E's own.
- **m2.** 262 of 500 rows of `signal_list.csv` say TO VERIFY.
- **m3.** Package D's EX4 row still says 80 kN; params and E say 87.
- **m4.** Report header says P2-0.9. On P2-1.0 nothing but the version label changes.
- **m5.** In package E's favour: a search excerpt gives 726 years, not 290, for the 12/24 V current version of the angle sensor. I could not open the sheet. It would bring SF02b as counted to about 6e-8.
- **m6.** The limiters are single parts with no second channel. SF02b with the ten of one leg in series gives 4.0e-7. They need an entry of their own and the test asked for in CR-E27.

## 5. Status of review A findings
| Finding | Status |
|---|---|
| C1 growth counted as ballast | Closed by D-22: sliding 1.022 at the lightest cutting mass (their figure, not rerun) |
| C2 SF01 count | **Open again:** eight feet are counted, set B's added pressures are not (C2 here) |
| M1 starts not run | Closed: all run, mine agree |
| M2 no dynamic factor | Closed: 463 peak used here; A's accidental limit needs review |
| M3 astern bug | Closed: ahead and astern agree in both codes |
| M4 reaction on light legs | **Open:** 112 ms against 100 |
| M5 supervisor and coils | Closed on paper: 2 A outputs, unread at source |
| M6 feed limiter and speed trip | Closed by numbers |
| M7 movement count | Closed on paper: 338 000 a year |
| m1 yaw pressure in W4 | **Open:** `loads.json` still lacks it |
| m4 25 deg speed; m5 wind; m6 worn picks; m8 per leg | Closed: stated or included |
| m7 lean sensor rate | Closed for the rate; see M3 here |
| m2 "worst reach"; m3 yaw arm | Not checked again |

## 6. Reproduction and parts
- All twelve runs finish without error in a scratch copy. JSON values, `signal_list.csv`, `bom.yaml` and both pose files are identical, except the params label.
- The parts named exist as product families. Unread or unproven: ankle gauge and hitch pin reliability, X20 environment, presence sensor, cup wind sensor, 4WREEM 6 switch, CMA200 protection rating.
- 24 V: 110 A running. The 196 A case is before the first move, not while walking. I did not check the alternators.

## 7. Not checked
- Maker sheets: `novotechnik.com`, `pepperl-fuchs.com` and `manualshive.com` could not be reached from here; I stopped there. The figures marked as excerpts come from search results only.
- ISO 13849-1 itself was not available; I used the structure and limits package E quotes from the IFA report.
- My leg model assumes steel stiffness, 5 % damping and 1.2 GPa oil. No test exists for either model.
- 80 t: SF02b was run; gait loads were only scaled.
- 25 deg was not searched for sensor, oscillating or changed-limit cases. The feed limiter simulation, arm keep-out, wind, dust, cost and staffing were not recalculated.
- Package B's and D's changes made during this review are not included.

## 8. My files
`own_gait.py`, `check_gait.py` (margins); `own_dyn.py`, `check_sf02b.py` (SF02b, one part per run); `check_pl.py` (failure rates); `check_usability.py` (false stops, landings); `check_their_code_deeper.py`, `cone_change.txt` (their code). Results are in the `*_own*.json` files. Each run takes about 10 to 130 s.

## Recheck 1
Package E, repair 2 (`report.md` of 24 December, params D-32, D-43), and package B's V3 caps (D-44). Own scripts: `own_dyn2.py` (my model, now walking when the fault comes), `check_rc1.py`, `check_rc2.py`, `check_rc3.py`; results `rc1_*.json`, `rc2_*.json`. Loads are settled / peak in kN, limits 373 / 463. They are the worst found in searches of 2 to 14 s a case, so lower bounds. One seed each. Nothing has been tested on hardware.

**Verdict: SF02b holds for the single faults I tried up to 10 deg. It is not closed on 25 deg: one gait computer fault on a landing leg still breaks the limit.**

| Point | State | Severity of what is left |
|---|---|---|
| C1, SF02b, up to 10 deg | Closed by calculation | Minor: chain times not measured |
| **C1, SF02b, 25 deg: landing leg** | **Not closed, new single fault** | **Critical for release on 25 deg** (nobody aboard) |
| C2, levels claimed | Counting corrected; **e not reached** | **Critical for crew aboard while walking** |
| V3 without a cap | Fixed by B's caps | Major: a jammed cap, tolerance |
| Hidden limiter jam | Closed, on conditions | Minor; client need not add the check for this |
| List of failing combinations | **Not complete** | Major |
| M1 slow sink; M3 lean sensors | M1 closed: my worst sink is 29 mm of 30, no spare. M3 answered, not recalculated | Minor |
| M2 independence | Better; leg valves 55 of 65 points | Major |
| M4 chain times | Open: 75 ms is a budget | Major until measured |
| M5 rubble | Better, still fails | Major |
| M6 frozen load signal | Loads pass (mine 326 / 349); found in two steps, not one | Minor |
| M7 24 V; M8 radio | Closed on paper; types and EMC tests open | Minor |
| M9 X20 temperature | Closed for set A; set B rating not confirmed | Minor |
| 10 deg speed | **E's 0.239 is wrong for a levelled body** | Major |
| 80 t on 25 deg | **Fails, confirmed** | Major: keep 76.5 t |

### 1. SF02b, single faults
| Fault | 76.5 t: to 10 deg | 25 deg | 80 t: to 10 deg | 25 deg |
|---|---|---|---|---|
| Set A, anything to all hips | 228 / 249 | 246 / 260 | 229 / 250 | 250 / 270 |
| Set B, anything to knees and yaws | 279 / 321 | 284 / 303 | 280 / 362 | 289 / 314 |
| One leg, all spools, 105 ms or trip | 244 / 274 | 307 / 315 | 243 / 283 | 309 / 318 |
| Worst commands the check lets through | 264 / 331 | 308 / 327 | 283 / 313 | 323 / 338 |
| The same, worst leg's load frozen in both sets | 296 / 340 | 296 / 310 | 302 / 349 | 326 / 343 |
| Set A, landing leg already at 90 % of its load, V3 capped | 321 / 348 | 364 / 375 | 326 / 348 | 360 / 371 |
| The same at 100 % | 330 / 358 | **375 / 386** | 335 / 360 | **374 / 386** |
| **Gait computer, wrong command to the landing leg** | 291 / 314 | **469 / 520 FAILS** | 291 / 315 | **490 / 546 FAILS** |

- **The landing leg is the hole.** The check ties only the standing feet to one body motion. The leg whose turn it is may be sent anything (`report.md`, section 3, "Free leg"). Hip out with knee in slides the foot sideways first; the load rises late, the trip comes at 75 to 91 ms, and the valves shut 74 ms after that. The leg follows its (wrong) command, so the movement trip says nothing.
- It is rare: 42 of 6 264 full-speed commands on 25 deg, in 24 of 232 landings; none on level and 10 deg. With the leg half loaded 10 of 6 264, worst 484 / 545.
- **Package E's own model shows it too:** 37 of 9 504, worst 451 / 499. E ran one leg with every spool only with a 105 ms stop, and there it passes (mine 306).
- *Fix:* after touchdown, let the check pass only pressing down with the hip, while knee and yaw follow the body motion. Or stop within 105 ms. Then rerun.
- **Landing leg part loaded:** E starts all landings at zero load. If set A fails late in the press-down, 25 deg is at the limit with no spare.
- **Consistent but wrong body motion** (0.06 m, coasting at up to twice the speed, 1 deg more lean): passes. Margin after a lost leg 0.50 m on 10 deg, 0.21 on 25; foot 284 and 342 kN.
- One shifted sensor misleads one set only; the other still trips (reasoned, not run). Not run either: the same shift in both sets, and a raised leg driven into its neighbour.

### 2. V3: capped and uncapped
B's caps give 144 + 26 = 170 l/min. The maker's tolerance is +/-10 % (S-B45), so I used 186.

| Case | To 10 deg, 76.5 / 80 t | 25 deg, 76.5 / 80 t |
|---|---|---|
| Caps sound, V3 stuck open, then a set A fault | 313 / 347; 318 / 356 | **390 / 423; 385 / 407 FAIL** |
| One cap jammed open (about 290 l/min, my estimate), then a set A fault | **381 / 428; 395 / 450 FAIL** | **468 / 497; 485 / 508 FAIL** |
| **No caps, 480 l/min, set A fault alone** | **405 / 535; 425 / 563 FAIL** | **484 / 567; 504 / 592 FAIL** |
| No caps, V3 stuck open as well | 405 / 539; 425 / 561 | 485 / 658; 504 / 662 |

- **Without the caps one single fault broke the limit even on level ground with crew aboard.** At 76.5 t 2 to 9 % of random set A commands during a landing did so, at 80 t up to 20 %. All package E's V3 and landing results before the caps were too low.
- With the caps E's V3 figures stand (418 / 436 and 421 / 432 on 25 deg). V3 stuck open still fails there, so its switch is needed. **A jammed cap is a new hidden fault: test the caps with the limiters.**
- Press-down 230 l/min needs its own run with these tolerances.

### 3. The hidden limiter jam and the client's question
- 356 / 430 is right as an upper figure, but it is **not the hip limiter.** It is set B with a knee or yaw limiter wide open (356 on 25 deg, 430 on the level). For the hip E has 345 / 367. I get 317 / 343 for the hip and 351 / 390 for knee and yaw. All pass.
- **Answer: the extra pressure check on the hip outflow is no longer needed to stay inside 373 kN,** if all three are adopted: 26 l/min hip cartridges, split valve buses, command check. Keep the angle test before the walk.
- **It is needed again** if the hip stays at 38 l/min (wide open 398 / 434, 80 t 419 / 432), or if the 26 cartridge passes more than about 130 l/min when stuck. At 149 l/min I get **396.** The 102 l/min is scaled, not maker data. Ask Danfoss first.
- E still asks B for that pressure reading (CR-E30). That is good practice, not a condition.

### 4. The list of failing combinations
| Combination | Independent faults? |
|---|---|
| Same error in both sets (E 491; mine 483, 80 t 503; level 413 / 554) | **One** shared fault, not two. Rests wholly on two teams and two makes |
| V3 stuck, then a set fault | Two; V3 is hidden until its switch reads |
| Both level valves stuck, then set B | Three, but the two valves share make and oil. E 388 / 442; mine 359 / 394 and 371 / 405, few poses, so E's stands |

**Missing:** the landing leg above (one fault); a jammed V3 cap plus a set fault; 38 l/min hip limiter wide open; press-down 200 l/min on 25 deg (E's own 390); one bus for both sets (E's own 386); oil that holds both stages open.

### 5. Performance levels
My count, controllers included at an assumed 100 years: SF01 1.5e-7, SF02b 1.3e-7, SF12 2.2e-7, SF23 2.3e-7 per h. **All d; E's figures agree.**
- **SF02b and SF01: d is not enough with crew aboard while walking.** S2, F2, and P2 because the leg moves in under a second: e. SF01 could be argued to d with the lost-leg margin, but D does not credit it, and two neighbouring legs at once tip the machine.
- **SF12 and SF23:** e by D's risk graph. The slope changes slowly at 0.25 m/s, so P1 and level d can be argued if the operator has a separate slope display. Only the assessor may accept that.
- **Radio above 10 deg, nobody aboard: d is enough,** if people are kept out.
- D-31 already asks for e. **So nobody aboard while walking until then.** With better parts (300, 726, 2 090 years) SF01 and SF02b reach e in my count (8.6 and 7.5e-8); **SF12 and SF23 do not (1.1 and 1.2e-7, E says 9.1 and 9.7e-8).** With 5 % shared cause none does.

### 6. Speed on 10 deg, and the body parallel to the ground
| Ahead, hip 26, 5 mm/s of height control | Mine | B | E |
|---|---|---|---|
| Body levelled by 5 deg | **0.120 m/s** | 0.119 | 0.239 |
| The same, moving along the body's own plane | 0.238 | - | 0.239 |
| Body levelled by 2.5 deg | 0.164 | - | - |
| **Body parallel** | **0.261** | 0.261, engine 0.258 | - |

**B is right.** E's body would run into the slope at 22 mm/s. So 0.25 m/s on 10 deg needs the body parallel, with 3 % spare.

| 10 deg, body parallel, starts included | 76.5 t: calm; wind 20 m/s | 80 t: calm; wind 20 m/s |
|---|---|---|
| Standing margin, m (limit 0.30) | 2.04; 1.96 | 1.91; 1.81 |
| After one more leg lost, m (limit 0) | 0.42; 0.34 (levelled 0.60) | 0.31; 0.22 |
| Foot after a leg lost, kN | 319; 331 | 359; **373, no spare** |
| Worst fault run, set or passed command | 282 / 361 | 282 / 361 |

- **It is safe in calculation for crew at 76.5 t.** Lean is 10 deg, trip 21. D's roll-over study tilts gravity, so it already describes this pose.
- Conditions: E reruns gait and faults in this pose; keep the 8.0 deg crew stop; at 80 t limit wind below 20 m/s; two neighbouring legs lost still tips; the crew condition of section 5 applies.

### 7. 80 t, rubble, 24 V
- **80 t on 25 deg** with D's centre of mass: steady 380 kN and 0.16 m, starts and stops **399 kN** and 0.07 m (E 385 / 409 and 0.16 / 0.06). Fails. On 10 deg levelled 311 kN and 0.50 m, passes. B also finds the next leg ready after 0.55 s of 0.53.
- **Rubble:** E's own figures miss 0.25 m/s at 12 mm of give and fail at 20 mm (0.19-0.21; 0.094 on 25 deg). False stops up to 1.8 an hour, 3.1 on 25 deg. Better than before, still unmeasured soil. Sideways on 25 deg 0.027 m/s, not 0.033.

**Required before the next release:** 1. Bind the landing leg in the command check and rerun 25 deg. 2. Add V3 cap jams to the test and the list. 3. Correct the 10 deg speed and choose the body pose. 4. Ask Danfoss for the stuck-open flow. 5. Keep crew off the walking machine until e is shown.

## Recheck 2
Package E, repair 3 (`report.md` of 25 December, D-52, D-57, D-58), and package B, repair 9. Own scripts: `own_dyn2.py` (extended), `check_rc4.py` to `check_rc8.py`; results `rc4_*.json` to `rc8_*.json`. Loads are settled / peak in kN at 80 t unless stated, limits 373 / 463. Worst found in short searches, one seed, so lower bounds. Nothing has been tested. ISO 13849-1 and ISO 12100 were not read at source; an assessor must confirm what I say about them.

**Verdict: the landing leg on 25 deg is closed by calculation. Performance level e is not: E's own count gives d once every part is counted. One new gap in the check is open up to 10 deg, with a simple cure.**

| Point | State | Severity of what is left |
|---|---|---|
| C1, landing leg on 25 deg | **Closed by calculation** | Minor: rig test |
| **C2, level e with crew aboard** | **Open.** Not "calculated, not provable": the calculation counts detection twice | **Critical for crew aboard while walking** |
| Nobody aboard while walking | Right measure, **not enough alone** | Major: leg valves 55 of 65 points |
| **No upper speed in the command check** | **New.** 385 / 442 on 10 deg | **Major,** one line cures it |
| 75 ms delay | About 15 ms spare for set faults, none proven | Major until measured |
| Correct landings refused on rubble | None below 1 s; 0.7 to 4 % when pressing takes 1.5 to 2 s | Minor |
| Failing combinations | Three of them can have one cause | **Critical** if accepted with people near; see section 3 |
| **Stuck spool, hidden jam of its own limiter, node lies** | **Not in E's list.** 480 / 513 on 25 deg | Major |
| Slope and wind table | Confirmed | - |
| Yaw relief 304 bar | E's 298 is the right static figure. **It still opens at the moment of the loss,** and the machine stands | Minor |
| Limiters 28, 44 / 78 | Hold, hidden jams included, if a stuck hip limiter passes 130 l/min or less | Major until Danfoss confirms |

### 1. The two Criticals
**Landing leg, worst commands that pass the filed check, both cylinders in step:**

| Foot already carries | 0 % | 50 % | 90 % | E's worst |
|---|---|---|---|---|
| 10 deg | 275 / 286 | 254 / 284 | 234 / 286 | 297 / 324 |
| 25 deg | 304 / 311 | 250 / 261 | 272 / 280 | 338 / 352 |

Letting the foot itself go sideways until its load is proved changes little (289 / 302 on 25 deg). A single stuck spool of the landing leg gives 319 / 335 with the trip alone. E's figures are higher than mine, so they stand.

**Level e.** `calc_safety.py`, line 16, sets `V=.10`: only a tenth of each angle sensor, and of the other legs' pressure sensors, is counted, because the set compares them with others. The same comparison is then credited again as 99 % coverage. Dangerous failures belong in the failure rate in full; detection enters once, through the coverage. The report does not mention the factor.

| Per hour, shared cause 2 % | E (I get the same with V 0.1) | Every part counted | Better parts* |
|---|---|---|---|
| SF01 | 4.4e-8 e | 1.0e-7 **d** (channel 25 years, 30 needed) | 4.0e-8 e |
| SF02b | 7.7e-8 e | 1.1e-7 **d** (28 years) | 5.8e-8 e |
| SF04 | 7.1e-8 e | 7.1e-8 e | 4.9e-8 e |
| SF12 | 8.1e-8 e | 2.0e-7 **d** (18 years) | 9.0e-8 e |
| SF23 | 8.7e-8 e | 2.0e-7 **d** (17 years) | 9.6e-8 e |

*Controller 300, angle sensor 726, pressure sensor 2 090 years; none confirmed by a maker. With 5 % shared cause every function is d, except SF01 with better parts (9.3e-8).

- **Coverage of 99 %:** arguable for the sensors by comparison, once. For the valves it rests on shutting each stage at every step with a true position reading; the new Sun and HAWE valves have no published closing time. For the controllers it is assumed.
- **Shared cause:** 55 of 65 points for the leg valves is honestly reported. Below 65 neither category 3 nor 4 may be claimed.
- **Nobody aboard:** right, and d is then the level needed. **But the uncrewed d functions use the same leg valves, so they lack the 65 points too.** Uncrewed release needs those points, people kept out by the trapped keys and the fence, and SF09 (no detection) limited to the fenced area.

### 2. Trying to break the new check
- **No upper speed.** The table in section 3 limits the direction of the landing leg, not its speed. E tested only commands that keep hip and knee in step at the limiters. Ask for more and both run at their own limits, so the foot also goes sideways. 10 deg, foot at 90 %, small permitted commands on the other feet:

| Asked, m/s down | 0.15 | 0.18 | 0.20 | 0.30 |
|---|---|---|---|---|
| Settled / peak | 364 / 401 | **384 / 438** | **384 / 440** | **385 / 442** |

  At 76.5 t 380 / 441. Level 334 / 384 and 25 deg 351 / 363 pass, and so does any single body motion up to 0.6 m/s too fast (317 / 387). The command must be wrong late in the landing; it is one gait computer fault, up to 10 deg, where crew are planned. *Fix:* refuse any request above what the limiters give, and above 0.15 m/s for the landing foot, then rerun.
- **Standing feet:** worst passing commands 316 / 333; without the count of gathered travel 316 / 371. My sinking figures of 27 to 33 mm count a single foot that lifts, not the body.
- **Error shared by both sets, landing foot read 20 to 60 kN low:** 235 to 278 / 293. Passes.
- **Late landings, set A, V3 open:** 90 % 307 / 355 on 10 deg, 299 / 309 on 25; 110 % 336 / 382 and 323 / 338. Pass.
- **Delay, set A late in a landing, 10 / 25 deg:** 75 ms 303 / 355, 299 / 309; 90 ms 357 / 410, 368 / 384; **105 ms 395 / 450, 430 / 463, fails.** E's "105 ms, inside" does not include late landings. A slower filter or valve uses the spare up at once.
- **Correct landings refused, angle errors 0.3 deg, 25 deg:** none up to 1 s, 0.7 % at 1.5 s, 4 % at 2 s. E tested 0.60 s only. Restart the count at each new press.

### 3. The failing combinations
| Combination | Independent? | Acceptable? |
|---|---|---|
| Same error in both sets (E 513 / 574) | **One shared cause** | Never as "two faults". Only by proven diversity, also of specification and parameter file. Not with people aboard or near |
| Oil holds both stages of a leg open, then a set fault (mine 489 / 603) | **Can be one cause** plus the set | No. Second make, filters on every pilot supply and a contamination test first. Drain-side dirt and varnish remain |
| LV1 with LV3, then set A (mine 422 / 438) | Independent only with two makes; same oil | Only if all three switches must read shut before ground over 10 deg |
| One of them stuck and the other stage's 88 cap jammed | Three independent | Yes, if each stage is tested before the walk |
| Both 56 caps wide open | Alike parts, one make | Only with the standstill test, and it does not see every case (B, 33 bar short) |
| V3 stuck, then a set fault (mine 339 / 371) | Two; passes | Yes |
| Frozen load in both sets | Five faults as hardware, **one** through the parameter file | Hardware yes. File: two separate sources and checksums. The weight sum at standstill finds a wrong zero, not a wrong leg geometry |

Independent faults may be left out only where the first is found before the second can come. For all "yes" rows that means a test before each walk that blocks it. What remains is residual risk for the client and an assessor, uncrewed and fenced.

### 4. Slope and wind
| Case | Foot after a lost leg, kN | Margin, m | E |
|---|---|---|---|
| 76.5 / 78 t, 25 deg, calm | 350 / 357 | 0.22 | agrees |
| **80 t, 25 deg,** calm; 10 m/s; 20 m/s | 366; 369; **379 fails** | 0.22; 0.20; 0.13 | 370; 373; 379 |
| 80 t, 24 deg, 20 m/s | 369 | 0.17 | agrees |
| **84 t, 21.5 deg,** calm; 20 m/s | 350; 363 | 0.38; 0.30 | agrees |
| 78 t, 20 m/s; 76.5 t, 25 m/s, on 25 deg | 369; 370 | 0.12; 0.07 | agrees |

Walking load at 84 t is 261 of 263: nothing to spare. These are static sums. In my model of the loss itself the foot settles at 383 to **390** and peaks at 500 to **516**; B files a peak of 484 against 463, E a settled 382 on rock. **The lost leg at 80 t on 25 deg is over a limit in all three models.**

### 5. Yaw: 298 or 324 bar
- **E's reading applies.** B puts the worst foot load across the leg. The heaviest foot stands downhill, where its load points along the leg. For feet over 340 kN I get 292 bar in B's way and 139 in the real direction.
- Every step, mass 80 t, 0.05 g to four sides: **269 bar** without ground steps (E 273). E's 298 comes from crossing a 0.5 m step, which I did not repeat. Spare 2 %.
- **At the moment of the loss the relief opens all the same:** without it 380 to 386 bar for an instant. It opened in 55 to 61 of 4 497 cases, 65 to 73 with a relief 5 % low.
- **Then:** pressure stays at 305 bar, a foot moves up to 62 mm (76 with the low relief), the body 5 to 9 mm more, foot loads do not change, no case fell. Nothing moved further in two more seconds, so the relief shuts again. So 304 bar may stay; 76 mm must be allowed for in foot spacing. E's 21 mm is too low.

### 6. Limiters 28 and 44 / 78, and the hidden jam at 80 t
**Limiters working:** set A 259 / 277, set B 289 / 371, one leg 259 / 300. All inside. B's 0.57 s transfer leaves section 4 unchanged (366 kN, 0.22 m). B's new downhill foot path and the speeds of 0.106 / 0.108 m/s were not checked.

**The hidden jam has now been run at 80 t.** E had run it too (`sf02b_jam_results.json`: hip 354 / 366, knee or yaw 364 / 411) but filed only 76.5 t for the hip.

| One limiter jammed open, plus | Level | 10 deg | 25 deg |
|---|---|---|---|
| Set A, hip passes 110 l/min | 269 / 300 | 289 / 322 | 312 / 320 |
| Set A, hip passes 130 | 288 / 309 | 299 / 329 | 354 / 380 |
| The same late in a landing, V3 open | 307 / 334 | 338 / 369 | **371 / 388, 2 kN spare** |
| Set A, hip passes 156 | 304 / 331 | 323 / 350 | **373 / 389, none** |
| Set B, knee or yaw limiter | 269 / 356 | 305 / 414 | 340 / 375 |
| Its own spool sticks, node reports it, hip 110; 130 | 277 / 296; 279 / 311 | 314 / 327; 288 / 336 | 344 / 387; 372 / 399 |
| **Its own spool sticks, node lies** | 310 / 366 | 346 / 406 at 110; 370 / 409 at 130 | **480 / 513 FAILS** |

- **B's limit of 130 l/min is right and has no margin.** The estimate of 110 is not maker data.
- **Last row:** 263 of 77 760 single commands on 25 deg; 76.5 t 469 / 500. The spool and its false report can be one failed node, so with the hidden jam it is two faults, not three. With a sound limiter it passes (331 / 341). E ran this jam only with a node that reports. *Fix:* limiter test before every walk over 10 deg, or a second reading of the spool or cylinder speed.

**Required before release:** 1. Speed limit in the command check, and rerun. 2. Take out the double credit and file SF01, SF02b, SF12 and SF23 as d; nobody aboard while walking until better parts, 65 points and an assessor give e. 3. The 65 points before uncrewed walking too. 4. Measure the 75 ms with the new valves; refuse release above 90. 5. Limiter test before each walk over 10 deg, and Danfoss's stuck-open flow. 6. Lost leg at 80 t on 25 deg: raise the limits by proof, or lower the mass or the slope.
