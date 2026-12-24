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
