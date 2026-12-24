# Package E: controls and sensors
Params P2-1.0, interfaces P2-2.9 (package B's repair 4, provisional). Loads at 76.5 t, and at 80 t where stated. Run in this order: `gait_check.py`, `gait_starts.py`, `envelope.py`, `gate.py`, `rubble.py`, `calc.py`, `arm_guard.py`, `calc_safety.py` (under 2 minutes each). `feed_check.py` takes 8 minutes; `sf02b.py` with `jam`, `old`, `gate`, `mass80`, `rest` takes 5 to 24 minutes each. Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware has been tested.**

## 1. Decision summary
- **Review E was right: the old trip fails** (437 / 599 kN level, 498 / 568 on 25 deg; limits 373 settled, 463 peak). My earlier 357 / 383 was wrong.
- **New first layer: a command check.** The gait computer no longer reaches the valves. Two safety sets of different make check every request; only commands that fit one rigid body motion pass. The motion trip stays as second layer.
- **One fault at a time passes,** at 76.5 and 80 t: worst 356 kN settled, 380 peak on 25 deg. A hidden limiter jam on top still passes (356 settled, 430 peak).
- **Still fails:** the same error in both sets (426 / 613 level, 491 / 574 on 25 deg); bypass V3 stuck open plus a set fault (421); both level valves stuck on 25 deg plus a set fault (388).
- **Honest levels: SF01, SF02b, SF12 and SF23 reach PL d, not e.** Section 4 says what would reach e. **D-26 stays: nobody aboard until the rig proves SF02b.**
- **R07 ahead: 0.26 m/s on firm level ground, 0.24 on 10 deg. On rubble it falls short:** 0.24-0.25 m/s at 12 mm of soil give, 0.19-0.21 at 20 mm. Sideways 0.042 and 0.033 m/s.
- **80 t without ballast fails on 25 deg:** D's 385 kN and 0.20 m are confirmed for steady walking; starts and stops give 409 kN and 0.06 m.

## 2. Walking logic
"Standing" must be at least 0.30 m. "Lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Foot loads are kN walking (limit 263) / after a leg loss (limit 373). "Walking" is the highest cylinder pressure at 1.3 times load (limit 320 bar). "Worst reach" is after a leg loss (limit 332).

| Steady walking, 0.20 m uphill | Standing / lost, m | At the 21 deg trip, m | Foot, at the trip | Walking / worst reach, bar | Belly, m |
|---|---|---|---|---|---|
| Level; 10 deg, pairs, stride 1.1 m | 2.37 / 0.75; 2.13 / 0.54 | cannot reach 21 deg | 186 / 258; 204 / 295 | 177 / 217; 192 / 248 | 0.55 |
| 25 deg ahead or astern; sideways | 2.00 / 0.38; 1.75 / 0.32 | 1.93 / 0.30; 1.68 / 0.25 | 246 / 340; 245 / 347 | 245 / 286; 242 / 292 | 0.43 |
| 0.5 m step on 25 deg; along it | 1.93 / 0.47; 1.95 / 0.37 | 1.90 / 0.45; 1.88 / 0.30 | 234 / 308; 246 / 342 | 248; 257 / 287 | **0.11** |
| **Starts and stops, 25 deg, worst** | 1.75 / 0.28 | 1.68 / **0.20** | 251 / **356** | 254 / **299** | 0.25 |

356 kN on any foot position used gives 223 bar (rule 280). Beyond 21 m (27 m on 25 deg) turning and walking ahead beats walking sideways.

**80 t without ballast, with the 5.3 t roll frame** (centre of mass from D, limits as above, at the trip):

| 25 deg | Lost, m | Foot walking / after a loss, kN | Result |
|---|---|---|---|
| Steady, uphill shift 0.20 m / at the 0.16 trip (D: 0.20 m, 385 kN) | 0.20 / 0.16 | 263 / **376**; 266 / **385** | D confirmed; **fails** |
| Starts and stops, body shift as now / moved 0.07 m | 0.06 / 0.11 | 275 / **409**; 270 / **394** | **Fails** |
| The same in 20 m/s wind | **-0.03** / 0.02 | **436 / 420** | **Tips; fails** |
| Uphill shift 0.30 m, trip 0.26: no wind / 10 / 20 m/s | 0.21 / 0.19 / 0.12 | 261 / 372; **375; 386** | Passes only in calm air |
| 10 deg, crew aboard | 0.42 | 225 / 336 | ok |

**So keep 76.5 t, or walk 80 t only up to 10 deg.** On 25 deg it would need 0.30 m of uphill shift and calm air.

**Other failing or rejected cases**

| Case | Result |
|---|---|
| Seven legs, 25 deg, equal / steered loads | **373 / 349 bar walking, fails;** a second loss tips (-0.62 m) |
| Seven legs on 15 / 10 deg, then a second loss; two neighbouring legs at once | **Tips** (-0.28 / -0.23 m; -0.32 to -0.99 m) |
| Start ahead with no uphill shift; sideways with 0.10 m; sideways or astern in the ahead order | **403; 377; 404; 379 kN (340 bar), fail.** Locked out |
| Pairs on 25 deg; walking over a 0.5 m step without stopping | 377 kN; **yaw 38 deg, belly 0.05 m.** Locked out |

## 3. SF02b: no wrong command reaches the legs
### First layer: the command check
1. The gait computer sends a **request** 100 times a second: seven spool speeds a leg, which feet stand, whose turn it is.
2. **Set A** (HY-TTC 580) and **set B** (STW ESX-3XL) each check it on their own angles, loads and foot list. Different makers, compilers and **software teams**.
3. It passes only if both accept within 20 ms. If not, the body slows to rest in 0.3 s.
4. **New split: set A alone commands the hips (valve section S1), set B alone the knees and yaws (S2 to S6),** on separate buses. Each hears the other's bus and shuts its own holding stage on a wrong frame: 75 ms. No new parts. A faulty set can no longer press hip against knee.

| Check | Limit |
|---|---|
| Standing feet fit one body motion | 10 mm/s sideways, 15 up and down, 5 mm in all; no lift on a foot 20 kN over its share |
| Path asked by the joystick; height; lean, from leg angles | within 0.06 m; 20 mm below plan; 1 deg |
| Free leg | only the one whose turn it is in the stored order, once its load is proved gone |

**A correct walk** differs from one body motion by 7 mm/s sideways and 6 up and down in 99 % of checks, 10 and 8 at worst. None of 20 000 was refused; no random fault passed. Cost: 10 to 15 ms of delay.

**Compared: two gait channels that must agree.** Response is the same 75 ms and a wrong but consistent motion is caught better. But they drift apart and need the same comparator; 2.4e-7 per h before it against 1.1e-7. I take the check by both sets, with two teams and two makes.

### What faults remain
Each cylinder free to move alone, friction on the real slope, landings and square stops included, bare rock. Four searches a case, 30 s each. **Worst found, not proven maxima.** Settled / peak, kN:

| Case | 76.5 t: level, 10 deg | 25 deg | 80 t: level, 10 deg | 25 deg |
|---|---|---|---|---|
| Set A sends anything to all hips, B shuts | 231 / 254 | 258 / 274 | 237 / 262 | 257 / 273 |
| Set B sends anything to all knees and yaws, A shuts | 303 / 375 | 293 / 314 | 311 / 379 | 303 / 323 |
| One spool sticks or drifts; valve node reports it (105 ms) | 241 / 261 | 330 / 347 | 241 / 270 | 324 / 339 |
| The same, node lies: motion trip only | 294 / 350 | 330 / 338 | 302 / 354 | 334 / 347 |
| One leg, all its spools at once | 256 / 272 | 325 / 338 | 252 / 281 | 324 / 337 |
| Worst commands the check lets through | 289 / 332 | 356 / 380 | 313 / 349 | 352 / 362 |
| The same, one leg's load frozen in both sets | 318 / 357 | 326 / 349 | 334 / 368 | 346 / 364 |
| All 24 V lost while walking | 156 / 211 | 192 / 208 | 162 / 220 | 201 / 217 |

**Failing cases and changes**

| Case | Level, 10 deg | 25 deg |
|---|---|---|
| Old design, trip only (76.5 t) | **437 / 599 FAILS** | **498 / 568 FAILS** |
| **Same error in both sets,** trip only (76.5 t) | **426 / 613 FAILS** | **491 / 574 FAILS** |
| One set commands every spool, one bus (76.5 t) | 373 / 441 | **386 / 425 FAILS** |
| One leg, all its spools; press-down 200, not 170 | 287 / 298 | **390 / 406 FAILS** |
| Both level valves stuck open on 25 deg, then set A; set B | - | 257 / 273; **388 / 442 FAILS** |

- **Also run at 80 t, all inside:** valves 20 % slower (86 ms), friction 0.5 and 0.9, feet loaded unevenly by 30 kN, commands in turn or to and fro, rubble (worst 331 / 419). **Limits per leg:** package B's set, but **hip pair 26 l/min, not 38.** Knee rod 49 on the landing leg changes nothing. Press-down stays 170; more is not safe on slopes.
- **Second layer:** leg off its command by 8 mm plus 8 mm/s; foot load over statics by 60 kN, or 90 predicted (level 90 / 130); a landing leg shuts when load plus 74 ms of its rise passes its share by 10 kN; sum of feet 70 kN off (level 100); lean 1 deg; path 0.06 m; height 20 mm.
- **Slow common sinking (M1):** the height limit stops it at **20 to 22 mm** (2 to 22 mm/s). Without it: up to 110 mm in 5 s.
- **Consistent but wrong body motion:** stopped 0.08 m off the path; lost-leg margin 0.15 m on 25 deg.
- **Dead or lying sensor.** Angle: set B compares its angle sensors with cylinder position sensors, another principle; the distances between standing feet must also stay constant. Load: at every transfer each foot is asked for 10 kN more or less. A frozen reading shows at the first transfer and stops the walk at the second: **100 % within two steps.** Cost: 0.13 false stops an hour. Loads hold meanwhile (table).
- **Loss of 24 V in mid-step (M7).** Two supplies, one a set, each with a 1.5 s buffer. Below 21 V the raised foot is set down (about 1.3 s, estimate) and all legs lock. If both fail at once every valve shuts and six or seven legs stand (table), margin 1.7 m or more. **Restart:** checks, raised foot down with a landing test, square stop.
- **The 75 ms is a budget:** bus and task 15, output 2, pilot 15, seat 40 (B's own limit). Nothing is measured.

### Jammed limiters and package B's open cases
The command check removes the gait computer as a cause: an accepted command stays below every limiter, so a jam changes nothing (reasoned; worst 356 kN above). What is left needs a **safety set** to fail as well. Settled / peak, kN:

| Set fault (75 ms) with a hidden jam | 76.5 t: level | 25 deg | 80 t: level | 25 deg |
|---|---|---|---|---|
| A: any hip limiter wide open | 291 / 314 | 345 / 367 | 292 / 320 | 345 / 366 |
| B: any knee or yaw limiter wide open | 350 / 427 | 351 / 378 | 349 / 430 | 356 / 390 |
| A: bypass V3 stuck open | 327 / 383 | **418 / 436 FAILS** | 336 / 385 | **421 / 432 FAILS** |
| No set fault: one spool sticks, its own limiter wide open | 306 / 334 | 341 / 398 | 313 / 337 | 344 / 397 |

- **Largest hidden jam: any, up to wide open, at 76.5 and 80 t.** With the present 38 l/min cartridges an outflow jam passes wide open (331), but an inflow jam only up to 60 % (361); **wide open 433 / 458, fails.** The wide-open flow of the 26 l/min cartridge (102 l/min at 216 bar) is scaled, TO VERIFY. So the 76 % outflow gap in the standstill test (review C) no longer breaks the limit. Keep the test, 67 s before the first step and before levelling back; read the outflow by pressure.
- **Bypass V3 stuck open still fails.** New: a switch on V3; no leg lifts until it shows shut after each landing. The fault then needs a set failure within one step.
- **Package B's list:** gait computer fault with a stuck limiter (401; 409-419): **removed.** Frozen load signals (374-383): **removed,** 326 to 346 on 25 deg. Both level valves stuck (382): needs a set fault too; set A 257, passes; **set B 388 / 442, remains.** New: both sets read the level pilot lines; no slope step unless they are empty.

### Height control
The 15 mm/s was the width of the check, not the need. Foot drift from 0.3 deg angle errors is 2.2 mm/s (99.9 %). With **5 mm/s** the load error at the end of a phase is 21 kN (99 %) on rock and rubble; 10 or 15 mm/s give 20. **I need 5 mm/s.** The correction command is now capped there.

| Highest speed with free correction, hip limiter 26 | 0 | 5 mm/s | 10 | 15 |
|---|---|---|---|---|
| Ahead: level; 10 deg; 25 deg, m/s | 0.271; 0.247; 0.127 | **0.259; 0.239; 0.119** | 0.196; 0.180; 0.111 | 0.126; 0.115; **0.077** |

With the hip limiter left at 38, 15 mm/s is free up to 0.234 m/s on the level. **The price of 26 is sideways walking: 0.042 m/s on 10 deg, 0.033 on 25** (was 0.060, 0.045), and turning 0.49 and 0.35 deg/s. The machine slows down by itself when a foot needs more.

### Rubble (M5)
No soil has been measured; all figures assume the give. **New rule:** a foot that sinks over 50 mm is pressed again until it gives under 8 mm, and is refused only beyond 100 mm.

| Median give, 170 l/min | Landed in 0.53 s | Refused an hour, old / new rule | Level, m/s (refused foot costs 3 / 10 s) | 25 deg, m/s |
|---|---|---|---|---|
| 12 mm | 89 % | 107 / 5 | **0.248 / 0.244, misses 0.25** | 0.105 |
| 20 mm | 70 % | 508 / 57 | **0.212 / 0.192, fails** | **0.094, fails 0.10** |

- **Press-down 230 l/min on the level only** passes the fault runs at 80 t (300 to 334 kN) and gives 0.253 / 0.250 m/s at 12 mm, 0.225 / 0.202 at 20 mm. I ask for it.
- **False stops** from feet that settle later (median 3 mm): level 0.3 an hour if 1 % do so, **1.8 if 5 % do** (old trip 1.3 and 6.4); 25 deg 0.6 and **3.1.** A 10 mm drop trips 9 % of the time on floor, none on rubble; 20 mm 89 and 79 %.

## 4. Safety functions
Method from IFA Report 2/2017e (S-E9). **Every sensor, controller and valve in the chain is now counted.**

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF02b Command check, one leg, movement and load** | e | **d, MISSES e** | 1.1e-7 |
| **SF12 Slope; SF23 Crew stop at 10 deg:** three feet, nine angles a set | e; e (mine) | **d, MISS e** | 2.0; 2.0e-7 |
| **SF01 Lift permission,** 28 pressures in set B | e | **d, MISSES e** | 1.0e-7 |
| SF02 Load holding, per leg (eight legs 5.0e-7); SF03 Landing proof; SF04 Lean, crew | e | e by numbers | 6.3; 4.5; 7.1e-8 |
| EX4 Force limiter, five bridges a set | e | e by numbers; pins need 235 years | 8.2e-8 |
| EX6 Feed speed; spool check; too much feed commanded | e | e by numbers | 6.1; 9.4; 7.1e-8 |
| **SF24 Torso locked at zero slew (new); EX7 Radio only with an empty cab** | d (mine) | d | 2.5; 4.5e-7 |
| SF20 Wind; SF21 Arm keep-out; EX5 Radio walking | d | d | 6.6; 3.9; 8.3e-7 |
| SF02a; SF04, SF12 uncrewed; SF04a; SF05; SF06 legs, engine; SF07; SF08; SF10; SF11; SF19; EX1; EX2; EX3; EX6a | d | d | 0.7 to 7.1e-7 |
| SF16 Foot cameras; SF18 cab air | c; b | c; b | 2.6; 2.7e-6 |
| SF09 People detection | d | **none, FAILS;** key EX2 and radio stop instead | - |

- **"e by numbers" is not a claim.** Controller life (100 years) and 99 % coverage are assumed. **Claim PL d until the makers show them.**
- **What reaches e:** controllers with 300 years, angle sensors with 726 and pressure sensors with 2 090 (both TO VERIFY) give SF02b 5.8e-8, SF01 4.1, SF12 9.1, SF23 9.7e-8.
- **What drops:** parts 20 % worse, coverage 95 % or shared cause 5 % take most of the e group to d and EX5 to c. Rejected, miss e: HIMatrix F35 and pair controllers (1.0 to 2.8e-7). SF02b counted for two legs 2.3e-7 (d); all eight legs' sensors 7.2e-7 (c); everything 1.5e-6 (c).
- **Independence (M2), common-cause points, 65 needed:** sensors and controllers 75 without the points for electromagnetic compatibility, if the assessor accepts the diversity. **Leg valves 55: same make, same oil. No Category 3 or 4 may be claimed for them** until the second stage is another make (75) or the oil measure is accepted (80).
- **Electromagnetic compatibility (M8):** screened pairs, separate trunks for A and B, ISO 13766 tests. Not designed in detail.

## 5. Crewed and radio walking
- **Crew stop at a reading of 8.0 deg, warning at 7 (was 9.5).** Body sway of 0.05 g reads as up to 4.4 deg; a 5 s mean leaves 0.9 and other errors add 1.0. So the true slope at the stop is **6.1 to 9.9 deg.** Fast lean comes from leg angles, so sway cannot trip it.
- **Torso (D-33):** with crew aboard no leg lifts until both sets see the lock pin home and the waist within 1 deg of zero, and a light slew push moves it less than 0.2 deg. Slew oil is then shut by both sets.
- **SF23:** crewed is the starting state. 25 deg is allowed only with the radio key in its dock and the cab proved empty. **EX7:** that key is freed only by locking the cab from outside; four sensors (presence sensor TO VERIFY) must show nobody for 60 s.
- **Nearest foot to a crest:** 10 m up to 6 m of bench, 15 up to 13.5, **16 above** (D).
- **Radio security (M8).** Pairing only by cable in the dock; fixed address, running number and authentication in every message. Jamming counts as link loss: foot down, lock. Types TO VERIFY (S-E32, S-E40).

## 6. Wind, picks and dust
Roll frame: **19.5 m2 of drag area at 4.7 m** (D), plus 52 for the machine (assumed). Crewed on 10.5 deg keeps 0.37 m and 334 kN at 25 m/s.

| Walking, at the trip | 15 m/s | 20 | 22 | 25 |
|---|---|---|---|---|
| 25 deg uncrewed: lost margin, m; foot, kN | 0.15; 363 | 0.11; 369 | 0.09; 372 | 0.07; **376, fails** |

- Warn at 16, stop at **20 m/s**, lock at once at **22, not 25.** With 15 m/s and hidden lean error: 0.11 m, 373 kN, no spare.
- **Cutting limits fall** (worn-pick ratio 1.0 / 1.1 / 1.2 / 1.25): **16 / 13 / 10 / 8 m/s.** Change picks at 1.2, stop at 1.3. D's 19 m/s is too high.
- **Dust (SF18):** cutter stops at a running 8 h silica dose of 50 ug/m3 or below 50 Pa cab pressure.

## 7. Pose envelope, feed limiter, arm
- **Envelope for B** (`pose_envelope.csv`): hip 1.173-1.715 m used of 1.144-1.734; knee 1.312-1.928 of 1.293-1.933, **5 mm spare.** Worst hip 236 bar.
- **Feed trips (CR-C15).** The 87 kN instant trip is withdrawn. Pairs: **soft 13 mm/s with 89 kN; hard 10 mm/s with 96 kN,** each on a 0.1 s mean; speed trips at 16 and 12.5 mm/s; 75 kN on a 1.0 s mean stays; zero check before each cut.
- **Stop time: 41 ms calculated, 60 guaranteed,** counted from the moment the mean passes the trip: sensor 10, controller 15, output 1, valve 15. The mean itself lags a steady rise by 50 ms; that lag is inside the simulation.
- **Selector:** two contacts to each set; each picks its own limits. Any difference gives 89 kN and 12.5 mm/s. One wrong set is covered: the other trips.

| Case, tilt relief 75 bar, 0-30 mm voids | Peak, kN (limit 141.4; accidental 200) |
|---|---|
| Pins 7 kN low, 60 ms: soft; hard | 139.9; 139.8 |
| The same, stop in 72 ms: soft; hard | **141.5, just over;** 140.9 |
| Pins low, feed at its speed trip: soft 16 mm/s; hard 12.5 | **144.9; 146.8, over** |
| Wrong selector: one set; both sets, pins low, no speed trip | 139.9; **145.2, over** |
| Spools jammed behind the shared 12 l/min cap, 33 mm/s: spool check 46 ms; speed trip 110 ms | 125; 137 |
| The same, force trip alone; pins low and 72 ms | **177; 187, over 141** |
| The same, seen by the arm encoders alone (0.42 s) | **239, over 200** |

- **Independence of the two trips.** Force uses the hitch pins, speed the spool positions (A) and valve commands (B), but both run in the same two sets. So I add a third way: an oil flow sensor in the shared line, read by the main controller, which shuts a fifth valve. **With every trip dead: 260 kN (C), over 200.**
- **Body levelling before a station (CR-C17):** up to 5 deg in 35 s each way (B). It is one rigid body motion, so the command check passes it.
- **Arm keep-out SF21:** stop at 0.20 m plus 0.10 s of closing speed; 88 % of drum positions stay reachable straight ahead, 50 at 40 deg slew.

## 8. Hardware
| Item | Choice | Number |
|---|---|---|
| **Safety set A / set B** (replace the B&R X20: 5-45 C, 0.7 g only) | HY-TTC 580 (-40 to 85 C, ISO 16750-3, IP67) / STW ESX-3XL (IP67, rest TO VERIFY) | 3 / 3 |
| Leg pair controllers; gait; perception | HY-TTC 580; dSPACE MicroAutoBox III; Advantech REX-52N | 5; 1; 1 |
| Joint angles: control; both sets; check in set B | SIKO WV58MR; Novotechnik RFC4800; HYDAC HLT 1100-R2 in the cylinder | 30; 56; 16 |
| Lean; inertial | Pepperl+Fuchs INY360D, POSITAL ACS; SIKO IMS365R, Baumer GIM600R | 1 + 1; 3 + 2 |
| Pressure; foot load; hitch load | Danfoss DST P92S; custom gauges, **no level data;** Magtrol LE 600 class | 56 (B) + 38; 8 (A); 3 |
| Wind; footholds; people warning; radio stop | Gill WindSonic class, cup sensor; Ouster OS0; Blaxtair; Cattron Safe-E-Stop | 2; 4; 6; 1 |

Signals: 544 rows, 293 with a TO VERIFY. 24 V: 110 A running, 196 A with block heaters. **Mass 582 kg of 620. Cost** about GBP 345 k (estimate).

## 9. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| Standing margin; one more leg lost, at the trip; belly | 1.68; 0.20; 0.11 m | 0.30; 0; 0.10 | Pass; belly thin |
| Foot load walking / after a loss | 251 / 356 kN | 263 / 373 | Pass |
| SF02b, one fault, 76.5 / 80 t | 356 / 352 kN settled, 22 mm sink | 373, 30 | Pass in the model |
| SF02b, same error in both sets | 491 kN | 373 | **Fail** |
| V3 stuck open; both level valves stuck; each plus a set fault | 421; 388 kN | 373 | **Fail** |
| Frozen load signal found | in two steps | one | **Not met;** loads pass |
| 80 t without ballast, 25 deg; seven-leg walk | 409 kN; 349 bar | 373; 320 | **Fail** |
| SF01, SF02b, SF12, SF23 | PL d | e | **Miss** |
| R07 ahead: level; 25 deg (10 deg: 0.239) | 0.259; 0.109 m/s | 0.25; 0.10 | Pass, firm ground |
| The same on rubble, 20 mm give; sideways | 0.19-0.21; 0.094; 0.042; 0.033 m/s | same | **Fail** |
| SF02 reaction to pressure loss, lightest leg | 112 ms | 100 | **Over** |
| Wind 25 m/s, 25 deg (lock at 22); SF09 people detection | 376 kN; none | 373; d | **Fail** |

## 10. Tests and staffing
**First rig tests:** wrong frame to valves shut, press-down on real rubble, limiters in cold, dirty oil. Load passing between legs needs the tethered machine, uncrewed. Staffing 54 person-years, range 43-76 (estimate), with two software teams.

## 11. Change requests
- **CR-E30 (B, lead):** hip limiter 26 l/min; valve buses split (S1 on A; S2 to S6 on B); switch on V3; outflow test by pressure; second holding stage of another make; a filter for each pilot stage; HLT sensors in hip and knee cylinders. **CR-E31 (B):** press-down 230 l/min on the level, 170 on slopes, if pump and rail allow.
- **CR-E32 (D):** PL d for SF01, SF02b, SF12, SF23 until the maker data exist; add SF23, SF24, EX7; EX4 row 89 / 96 kN, not 80; EX6 16 / 12.5 mm/s, not 24; crew stop 8.0 deg; cutting wind 16 to 8 m/s, lock at 22.
- **CR-E34 (B):** fifth feed valve and flow sensor in the shared 12 l/min line. **CR-E33 (lead):** do not take 80 t on 25 deg. **CR-E26 (C), CR-E19 (lead)** stay open: 0.25 m arm gap; body shift -0.36 m.

## 12. Better if money allows
Second leg rig (GBP 1.5 M); assessor from day one (0.5 M); radar for SF09 (60 k).

## 13. TO VERIFY
MTTFd, cycle times and shock of both controllers, HLT and RFC4800; package B's valve closing time and limiter data; foot sensor and hitch pin data; radio security; soil. ISO 13849-1:2023 not read. **Assumed:** friction 0.7, 5 % damping, leg stiffness, error sizes in the scripts.
