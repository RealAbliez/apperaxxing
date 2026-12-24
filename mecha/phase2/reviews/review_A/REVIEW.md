# Independent review A: loads, stability and controls
Reviewed: `phase2/loads/`, `phase2/common/`, `phase1/common/firstpass.py`, `phase2/E_controls_sensors/`, at params P2-0.6 and INTERFACES P2-1.5. My code is in this folder and imports no project module except where a line below says "their code". Nothing here is a test result; both sides are calculations.

## 1. Verdict
**Not ready for the gate. Two critical and seven major findings.**

- The lead's arithmetic is sound: mass, linkage, torques, pressures and margins repeat to 3 % or better.
- The main fault is an assumption: the 15 % mass growth allowance is counted as ballast when cutting. At the mass the packages actually add up to, **the machine slides at cutter stall and fails R14**.
- Package E's walking code has a bug that makes the filed "astern" rows wrong. The true astern figures are better, but starts that E did not run are worse, and one breaks E's own limit.
- The PL e claims are labelled "by numbers" and list missing evidence, which is fair. They also leave out failing cases that E's own results file contains, which is not.

## 2. Key figures
| Figure | Theirs | Mine | Difference | Result |
|---|---|---|---|---|
| Mass with growth / base, kg | 76 507 / 66 528 | 76 507 / 66 528 | 0 | Agree |
| Centre of mass, walking, m | 0.37, 0.00, 2.17 | 0.367, -0.004, 2.174 | 0 | Agree |
| Level margin / after losing a leg, m | 2.897 / 1.077 | 2.896 / 1.077 | 0 | Agree |
| 25 deg margin / after losing a leg, m | 1.968 / 0.308 | 1.918 / 0.308 | 0.05 / 0 | Agree |
| W1, kN | 258.6 | 255.0 (261 at the 22 deg trip) | -1 % | Agree |
| W4, static, kN | 379.6 | 351 best sharing, 363 equal springs; 383 starting from square | -7 to +1 % | Agree for the listed gaits; see M1, M2 |
| W5, kN | 362.0 | Not recomputed | - | - |
| Hip / knee / yaw torque, kNm | 806 / 366 / 283 | 806 / 366 / 283 | 0 | Agree |
| Hip force each, push; knee push / pull, kN | 715; 719 / -562 | 715; 719 / -562 | 0 | Agree |
| W1 pressure, hip / knee / yaw, bar | 252 / 314 / 288 | 252 / 314 / 288 | 0 | Agree |
| W4 pressure, hip / knee, bar | 326 / 319 | 326 / 319 | 0 | Agree |
| W4 pressure, yaw, bar | **Not given** | 364 by the same method | - | **Gap, m1** |
| Pin-to-pin, hip; knee, m | 1.153-1.719; 1.276-1.855 | same | 0 | Agree |
| Tipping LC1 / LC2 | 3.073 / 1.992 | 3.072 / 1.991 | 0 | Pass |
| Tipping LC1, one leg lost | 2.18 | 2.165 | -1 % | Pass |
| Sliding LC1 / LC2, 76.5 t | 1.542 / 1.094 | 1.557 / 1.108 | +1 % | Pass |
| **Sliding LC2 at base mass 66.5 t** | Not reported | **0.969; their code 0.953** | - | **Fail, limit 1.0** |
| Sliding LC1 at base mass | Not reported | 1.41; their code 1.40 | - | Pass, 1.3 |
| 10 deg pairs, one leg or one diagonal controller lost, m | 0.57 | 0.566 | 0 | Agree |
| 25 deg ahead, lost, normal / trip, m | 0.27 / 0.18 | 0.270 / 0.183 | 0 | Agree |
| **25 deg astern, lost, normal / trip, m** | 0.18 / **0.09** | **0.270 / 0.183** | +0.09 | **Theirs wrong, M3** |
| 25 deg astern, standing, normal / trip, m | 1.68 / 1.59 | 1.894 / 1.808 | +0.2 | Theirs wrong |
| 25 deg sideways, lost, normal / trip, m | 0.25 / 0.13 | 0.248 / 0.129 | 0 | Agree |
| 25 deg start from square, lost, trip, m | 0.09 | 0.091 (same with controller L2+R3 lost) | 0 | Agree |
| **25 deg sideways start from square, trip** | Not run | **0.071 m, 401 kN, 344 bar** | - | **Fails E's 332 bar, M1** |
| Reaction, fault to shut, ms | 86 | 86 at 230 bar; 102 heavy leg; 134-155 light legs | up to +69 | **Fail for light legs, M4** |
| 25 deg landing test: time left, s; speed, m/s | 0.44; 0.100 | 0.438; 0.0999 | - | No spare; just short |
| PFHd SF01 / SF02 / SF03 / limiter, per h, their inputs | 8.5 / 8.1 / 7.1 / 8.8e-8 | 8.55 / 8.10 / 7.06 / 8.79e-8 | 0 | Arithmetic agrees |
| **PFHd SF01, all eight feet counted** | Not in the report | **1.84e-7** | - | **PL d, C2** |

## 3. Findings
### Critical
**C1. R14 passes only because unused growth is counted as ballast.** `firstpass.py` `masses()` multiplies every mass by 1.15, and `mining()` uses that weight to resist tipping and sliding. Growth is the safe side for leg loads and the unsafe side here.
- Any-direction stall sliding at 66 528 kg is **0.969** in my code and **0.953** in their code with the growth set to zero. R14 needs 1.0, on the feet alone.
- Package F's roll-up is 66 246 kg (`F_cost_bom/report.md` line 28). It takes about 69.2 t (mine) to 69.9 t (theirs) to pass, so 2.7 to 3.7 t is missing. With the water tank empty and fuel at 30 % I get 0.954.
- The force that slides the machine falls from 158 to 137 kN. The feed limiter is allowed 141 kN and peaks at 133 to 138 in E's passing cases, so its spare is about gone.
- Phase 1 saw it (`C4b_octopod_ek160/report.md` line 49: "sliding fails when friction or mass is 20 % low"). No Phase 2 report or `INTERFACES.md` repeats it.
- *Fix:* check cutting at the lightest mass and strength at the heaviest. Then choose between ballast, a lower stall relief, and a lower M2.

**C2. SF01 is not PL e when the function is counted as it is defined.** The function lets a leg lift only if the other seven feet carry load (D's table; E report section 2). E's figure counts two foot sensors per channel, not eight (`calc_safety.py`, `E01=[dict(pin=(2,...`).
- With eight, my hand result is channels of 11.5 and 67.5 years and **1.84e-7 per hour: PL d**. One channel is also below the 30 years needed. With 300-year pins it is still 1.06e-7.
- E ran this. `calc_safety_results.json` holds "all eight sensor pairs counted, SF01, 1.8e-07, d". **The report does not mention it,** although its section "How thin it is" lists the other failing cases.
- The usual defence is that one false foot reading only leaves the lost-leg margin. E and D both state that this margin is not credited.

### Major
**M1. "Every released manoeuvre passes, also at the trip" is not shown.** E checked starting from square stance only when walking ahead. I ran the others, and repeated them with E's own simulator, which gives the same numbers.

| 25 deg, from square, at the 22 deg / 0.10 m trip | Lost-leg margin, m | Worst foot, kN | Hip at worst reach, bar (limit 332) |
|---|---|---|---|
| Ahead, stride 0.8 (E's row) | 0.091 | 383 | 329 |
| Ahead, stride 1.0 | 0.084 | 386 | 331 |
| Astern, stride 1.0 | 0.112 | 376 | 323 |
| **Sideways, stride 0.5** | **0.071** | **401** | **344, fails** |

- Package A's leg passes only up to 384 kN in W4 (`A_legs_structure/report.md` line 9). 386 and 401 kN exceed that.
- In the actual pose the hip stays near 160 bar, so this breaks the project's own rule and A's strength limit, not the hip relief. Changing from one manoeuvre to another mid-gait is not checked at all.

**M2. The lost-leg load has no dynamic factor.** W1 carries 1.3; W4 and W5 are static, and nothing in Phase 2 says what a sudden loss does.
- A simple heave-roll-pitch model on locked legs (E's stiffness, 5 % damping) gives a peak of **458 kN** against W4's 380 if the leg goes at once, and 414 to 419 if it empties in 0.36 s. The machine stays up, with about 0.4 to 0.6 deg more tilt.
- Pressures in the pose stay near 200 bar. **Steel does not pass:** A reports 178 to 179.7 of 180 MPa at W4 and failures at +20 %; 458 kN is +21 %.
- *Fix:* issue a W4 with a stated dynamic factor, or show that A may use a higher stress limit for this rare case.

**M3. Bug in E's path function; the astern rows are wrong.** In `gait_check.py`, `walk()` holds the path at zero for all times before zero (`else ramp/2`, with ramp = 0). Feet placed before the run starts are therefore put in the wrong place during the first phases.
- Reversed order walked backwards is the time-mirror of walking ahead, so astern and ahead must give equal margins. E reports 0.18 / 0.09 against 0.27 / 0.18. With the clamp removed, E's own code gives 0.270 / 0.184 for both, and 365 kN, not 382.
- Also wrong: ahead standing 1.79 (1.89), turn 0.29 / 0.20 (0.33 / 0.24), level pairs lost 0.74 (0.78). These errors are on the safe side.
- **A decision rests on it.** E raised the uphill-shift trip to 0.10 m "because astern needs at least 0.09 m". Astern does not. Starting from square does (337 bar at 0.08 m), and sideways needs more than 0.10. The 0.10 m value is in `INTERFACES.md` section 9.
- The true first four phases of each cycle were never checked. In the cases I reran nothing worse was hiding there.

**M4. The 86 ms reaction time holds only for a heavily loaded leg.** `calc.py` section 7 assumes 230 bar in the hip when finding how long a 10 bar mismatch takes: 17 ms. E's own section 1 gives 41 bar at mean load.
- By the same formula: 33 ms at 197 kN and worst reach (102 ms in all), 65 ms at 124 kN (**134**), 86 ms at mean load (**155**). `INTERFACES.md` guarantees 100 ms.
- Light legs are where B and D already find only 46 % of the load kept on bare rock at 100 ms, and 0 % at 200.
- *Fix:* set the trip as a share of the leg's own pressure, or show that a slow release of a light leg is harmless.

**M5. The chosen supervisor probably cannot drive the coils, and the fix costs PL e.** E needs 1.25 A for a 30 W coil and 2.5 A for a pair. A manual excerpt for the F35 011 gives 0.5 A at 60 deg C on six of its eight outputs; I could not see the other two.
- An added output stage gives SF01 1.01e-7 and the limiter 1.05e-7: **PL d**. E's results file has both rows (1.0e-7 and 1.1e-7, "d"). The report omits them and only lists the 2.5 A as evidence needed.

**M6. The feed limiter does not meet its requirement as D now writes it.** D requires the 24 mm/s speed trip to be part of the PL e function (`safety_functions.csv`, EX4). E has it at PL d, 7.1e-7, and proposes that d is enough. With it failed, D and C give 302 kN; the machine can tip from 282. Side holding of a leg (yaw ports) is likewise d against e, which E does state.

**M7. The series holding-valve rating hangs on a movement count the packages disagree on.** The 600-year class needs under 500 000 movements a year. E's code counts 1 800 per walking hour, which is 540 000 at 300 h a year. That is the 300-year class, where E's own table gives SF02 1.2e-7, PL d. B counts 1.5 per step, 405 000, which matches the described A-then-B test. B's rule looks right; E's must be corrected. Even then 24 % more walking drops SF02 to d.

### Minor
- **m1. Yaw under W4 is missing from `loads.json`.** The lead's own method gives 357 kNm and 364 bar, above 350. In the real poses I find 257 bar. `loads.json` should give both.
- **m2. "At worst reach" is not the worst reach.** W4 pressure covers reach 1.38-1.88 m and depth 1.02-2.38 m. E releases reach up to 2.01 m and depth to 2.50. Over 1.07-2.03 m I get hip 343 and knee 404 bar; the combination does not occur in the poses I ran, so rename it.
- **m3. Yaw arm.** A crank cannot keep 0.32 m over +/-35 deg on a 0.42 m stroke; at the ends it is about 0.30, so W1 yaw is up to 307 bar, not 288. Still under 320.
- **m4. 25 deg speed.** The full landing test misses by 2 ms, and a 5 ms tolerance in `calc.py` turns that into "fits". Sideways at stride 0.5 gives about 0.08 m/s by E's rule, under R07's 0.10; E does not say so. B's newer report claims 0.110 up and down.
- **m5. Wind is ignored.** 20 m/s on the side (10 x 4 m, factor 1.2, my assumption) costs about 35 mm of margin, against 0.09 m.
- **m6. Worn picks.** `stability.json` has any-direction LC1 sliding at 1.294 with worn picks, under 1.3 (1.303 mine). It is not a stated requirement, but no report mentions it.
- **m7. Reliability of the lean sensor.** E uses 200 years for the SIKO IMS365R from its "MTTF 203 y". A current datasheet excerpt gives MTTFd of at least 75 years. Channels become 40 and 33 years; still PL d.
- **m8. SF02 is per leg.** The report table does not say so. Eight legs give about 5e-7 per hour.

### Files that disagree
| Item | Values |
|---|---|
| Foot load when cutting | INTERFACES 190 and 221 kN; `loads.json` 193.0 and 224.4 |
| Cab centre, y | INTERFACES section 3: 1.1; section 8 and params: 1.15 |
| Engine and pumps | params mass basis: TAD1385VE, 3 x A11VLO260; `power_unit`: TAD1183VE, 2 x |
| B's SF02, quoted by E as agreeing | E report 57 / 60 years, 4.6e-8; `hold.json` 52 / 55 years, 6.1e-8 |
| SF01, SF03 in D's table | 6.5 and 5.1e-8 on two HIMatrix units; E 8.5 and 7.1e-8 on four |
| Lean trip | 22 deg in params and E; D asks for 21 (CR-D8) |
| Valve sections on the bus | E 40; B now 56 (48 leg, 8 arm). E's 54 % bus load is out of date |

## 4. Judgement of the assumptions
- **1.3 dynamic factor:** reasonable for a slow gait with load sharing on. Without sharing, E's own 10 mm unevenness case gives 234 kN median and 333 at 95 %, so stopping when sharing fails is essential.
- **0.47 horizontal:** fair. My poses need 0.36 to 0.41.
- **22 deg lean:** right to design at the trip. The sensor error on top is D's open point.
- **Force sharing:** W4 uses the best possible sharing, which is optimistic in principle. The planar approximation more than offsets it for the periodic gaits.
- **PL e "by numbers only":** the wording, the evidence list and "none may be claimed yet" are fair. The omissions in C2 and M5 are not. About half to two thirds of each result is the assumed 2 % common cause.

## 5. Parts
- **Read at maker's site:** KEMROC EK 160 (150 kW, 65 rpm, 80 kN at 380 bar, 3 650 kg, 120 MPa).
- **Seen in search excerpts of maker pages:** HY-TTC 580 (PL d), DST P92S 0-600 bar 078G1006 (PL d; 6.1e-9), Magtrol LE 6xx (Category 4, PL e, two 4-20 mA channels), SIKO WV58MR and IMS365R, REX-52N, Safe-E-Stop, 4CK300, TAD1183VE 315 kW.
- **Seen on reseller pages only:** HIMatrix F35 input and output counts. Its PL e rating did not appear.
- **No invented part, price or source found.** E's prices are all labelled estimates.

## 6. Scripts
I ran copies of `loads.py`, `stability.py`, `gait_check.py`, `calc.py`, `calc_safety.py` and `feed_check.py`. Every results file, `signal_list.csv` and `bom.yaml` came out byte-identical to the filed one. Times were 1 to 66 s. `stability.py` (66 s) is just over the 60 s rule.

## 7. Not checked
- W5; package E's load-sharing, yaw-damping and margin-error simulations; the arm model behind `feed_check.py`; ISO 3471 equations; output rates.
- Gaits over steps, toes and crests, and seven-leg walking, in my own code.
- ISO 13849-1 and IFA Report 2/2017 at source; formula and classes taken from E and B.
- `assets.danfoss.com` and the site holding the F35 manual were outside this session's network access, so the P92S guide (981 years) and the last two F35 outputs are unconfirmed. Not checked: dSPACE, Ouster, Blaxtair, igus, Gessmann, Rexroth and Liebherr parts, and all prices.
- Packages B, C, D and F were still being edited. Their figures are as read on 24 December 2026.

## 8. My files
`own_core.py` (geometry, statics), `check_loads.py`, `gait_own.py`, `gait_starts.py`, `mining_own.py`, `leg_loss_dynamic.py`, `small_checks.py`, each with a `.json` of results. Each runs in under 40 s.
