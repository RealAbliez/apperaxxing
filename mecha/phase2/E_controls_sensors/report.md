# Package E: controls and sensors
Params P2-0.9, loads at the 76.5 t ceiling. Run in this order: `gait_check.py`, `gait_starts.py`, `envelope.py`, `sf02b.py` with nothing, then `normal`, `sensors`, `dense level`, `dense slope`, then `calc.py`, `feed_check.py`, `arm_guard.py`, `calc_safety.py` (writes `signal_list.csv`, `bom.yaml`). Each takes 1 to 85 s, the two dense searches 140 and 290 s. Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware has been tested.**

## 1. Decision summary
- **One gait computer fault is caught (SF02b) with package B's flow limiters.** Agreed set in section 3. The worst of six searches over every pose is **357 kN settled and 383 peak** against 373 and 463, also with one leg's angles frozen in both safety sets. With its load signals frozen it is 366 and 384.
- **Two further faults on top still fail:** a limiter stuck open (401 kN) and the level setting stuck open on a slope (382 kN). Tests must find both first (section 3).
- **Crewed walking (D-31):** SF02b, SF04 and SF12 reach PL e and the wind stop PL d, by numbers only. New: crewed walking stops at 10 deg (SF23, e), and the radio works only with an empty cab (EX7, d). Nobody aboard before the leg rig proves SF02b.
- **R07 is met in the walking direction:** 0.260 m/s level, 0.110 up and 0.109 down 25 deg (B). **Sideways it is not:** 0.060 and 0.045 m/s.
- **Level stride 1.1 m is accepted.** Force limiter for package C: **87 kN, not 90.** Mass 549 kg of 580.

## 2. Walking logic
"Standing" must be at least 0.30 m. "Lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Foot loads are kN walking (limit 263) / after a leg loss (limit 373). "Walking" is the highest cylinder pressure at 1.3 times load (limit 320 bar). "Worst reach" is after a leg loss (limit 332). Belly clearance is to the hull / ballast (limit 0.10 m).

| Steady walking, 0.20 m uphill | Standing / lost, m | At the 21 deg trip, m | Foot, at the trip | Walking / worst reach at the trip, bar | Belly, m |
|---|---|---|---|---|---|
| Level; 10 deg, pairs, **stride 1.1 m**, with starts and stops | 2.37 / 0.75; 2.13 / 0.54 | cannot reach 21 deg | 186 / 258; 204 / 295 | 177 / 217; 192 / 248 | 0.55 / 0.64 |
| Pairs on 10 deg: sideways 0.5 m; turning 6 deg | 2.35 / 0.65; 2.35 / 0.63 | - | 196 / 278; 190 / 262 | 191 / 234; 186 / 220 | 0.60 / 0.68 |
| 25 deg ahead or astern, stride 1.0 | 2.00 / 0.38 | 1.93 / 0.30 | 246 / 340 | 245 / 286 | 0.43 / 0.54 |
| 25 deg sideways, stride 0.5 | 1.75 / 0.32 | 1.68 / 0.25 | 245 / 347 | 242 / 292 | 0.43 / 0.54 |
| 25 deg turn; curve | 1.91 / 0.43; 1.89 / 0.32 | 1.84 / 0.36; 1.82 / 0.25 | 240 / 318; 249 / 348 | 232 / 267; 244 / 293 | 0.43 / 0.55 |
| Toe; crest, within 15 deg | 2.08 / 0.53; 1.97 / 0.43 | 2.00 / 0.46; 1.89 / 0.37 | 230 / 292; 236 / 308 | 208 / 245; 229 / 259 | 0.16 / 0.27 |
| Along a toe or crest, stride 0.8 | 2.35 / 0.58 | 2.27 / 0.53 | 236 / 314 | 234 / 264 | 0.37 / 0.44 |
| 0.5 m step, level; on 25 deg | 2.66 / 0.93; 1.93 / 0.47 | -; 1.90 / 0.45 | 203 / 242; 234 / 308 | 212 / 203; 248 / 259 | **0.11** / 0.19 |
| Along a 0.5 m step, 25 deg | 1.95 / 0.37 | 1.88 / 0.30 | 246 / 342 | 257 / 287 | 0.28 / 0.36 |
| **Starts and stops, 25 deg, worst of each** | 1.75 / 0.28 | 1.68 / **0.20** | 251 / **356** | 254 / **299** | 0.25 / 0.34 |

- **Manoeuvres change** only through a square stop, so starts and stops cover every change. **The 1.1 m stride passes everywhere;** I confirm package B's 2.37 / 0.77 and 2.13 / 0.56 m.
- **280 bar rule: passes.** 356 kN on any foot position used gives 223 bar. Footholds above 0.787 bar per kN are refused.
- **Seat test:** package B's order and load formula are now used. Its times are 0.45 s level and 0.50 s on slopes until the next leg may lift; pressing at 170 l/min, not 200, adds 0.02 s. That fits the 0.53 s transfer. On rubble (give assumed, median 12 mm) my model gives 0.38 s median and 0.56 at 95 %. So 7 % of rubble landings wait, and 2 % are refused.
- **Foot load from pressure needs the knee too.** From the hip alone, 15 kN of outward push reads as 16 kN of load. Safety set B now also reads knee bore and rod.
- **Levelling at 15 mm/s in 77 % of a downhill stance is enough.** Rubble needs about 9 mm/s on average. Even at 7 mm/s all the time, foot loads rise by only 5 kN. A foot 30 mm low then takes 4.3 s to recover, not 2.0.

**Getting about.** R07 names a speed, not a direction. **It is met ahead and astern on level ground and on 25 deg up and down. It is not met sideways:** 0.060 m/s below 10 deg (the knee limiter) and 0.045 on 25 deg (the swing). So short moves go sideways and long ones by turning and walking ahead.

| Move, minutes | 2.2 m | 10 m | 20 m | 50 m | 100 m | Turning is faster beyond |
|---|---|---|---|---|---|---|
| Up to 10 deg: sideways / turn, ahead, turn back | 1.0 / 5.6 | 3.1 / 6.1 | 5.9 / 6.8 | 14 / 8.7 | 28 / 12 | 24 m |
| 25 deg: the same | 1.2 / 6.8 | 4.1 / 8.0 | 7.8 / 9.5 | 19 / 14 | 37 / 22 | 28 m |

A quarter turn takes 2.3 min (2.7 on 25 deg). Each manoeuvre includes 10 s for stops (assumed). Package C's 2.2 m side step between cuts takes 60 s of its 130 s.

**Failing or rejected cases, all from the results files**

| Case | Result |
|---|---|
| Seven legs, 25 deg, equal / steered loads | **373 / 349 bar walking, fails;** a second loss tips (-0.62 m) |
| Seven legs, 15 / 10 deg, steered | 281 / 265 bar, but a second loss tips (-0.28 / -0.23 m) at 394 / 385 kN. Lock and recover |
| Two neighbouring legs lost together | **Tips** (-0.32 to -0.99 m) |
| Start ahead, no uphill shift, at the trip | **403 kN, 339 bar, fails** |
| Sideways from square, 0.10 m shift, old order | **377 kN, fails;** fixed by new order and 0.20 m |
| Sideways; astern, in the ahead order | **404 kN, 340 bar;** 379 kN. Locked out |
| Pairs on 25 deg; walk over a 0.5 m step without stopping | 377 kN; **yaw 38 deg, belly 0.05 m.** Locked out |

## 3. SF02b: one gait computer fault moves several standing legs
**Trip, in both safety sets, from their own sensors only.** Any one of these shuts both stages of all legs in 74 ms:

| Signal | Trips at |
|---|---|
| Leg movement, give under load removed (0.058 mm per kN) | 6 mm gathered above 20 mm/s; a sound leg reaches 3.7 at most |
| Foot load over the set's own statics | +60 kN, or +90 kN predicted 74 ms ahead |
| Lean; body travel; leg swing | 1.5 deg/s or 1 deg; 0.175 m a phase (level 0.37); 5 mm above 0.125 m/s (level 0.32) |
| **New: sum of eight feet against the weight** | 70 kN off, or 45 kN while any foot reading stands still for 30 ms |

**Agreed limiter set (answers CR-B22).** Rerun with package B's level values:

| Per leg, l/min | Slope | Level, under 10 deg |
|---|---|---|
| Hip pair; knee bore in / out; knee rod | 38; 38 / 38; 19 | 38; 38 / **66**; 19 |
| Yaw cylinder | 22 mm/s | **59 mm/s** |
| Pressing down the landed leg | **170, not 200** | **170, not 200** |

**With 200 l/min the level case reaches 377 / 398 kN and fails:** the new foot pushes too hard.

**Fault simulation** (six degrees of freedom, slopes at the 21 deg trip, bare rock unless named):

| Case | Settled / peak, kN | Sink, mm | Verdict (373 / 463; 30 mm) |
|---|---|---|---|
| Old circuit with the trip, 25 deg on rock; floor; level | **635 / 1 575; 610 / 1 301; 556 / 1 194** | 21 | **Fails** (92; 88 % of mixes) |
| New limits without a trip | **514 / 546** | **77** | **Fails** |
| **Agreed set, every pose: 25 deg; level and 10 deg** | 357 / 367; 343 / 383 | 16; 14 | ok; standing margin 1.70 m |
| Slow fault, a quarter of the limits; valves 20 % slower | 272 / 276; 341 / 352 | 30; 14 | ok, sink at the limit |
| Load signals of a leg frozen in both sets, **no sum check** | **441 / 513** | 24 | **Fails** (3 %) |
| **The same with the sum check,** every pose: 25 deg; level | 362 / 382; 366 / 384 | 18; 16 | ok |
| They froze earlier and hide 29 kN, just unseen | 370 / 393 | 15 | ok, 1 % left |
| Angles of a leg frozen in both sets, old | 328 / 340 | **35** | **Fails D's 30 mm** |
| **The same with the joint encoder as stand-in,** every pose; rubble | 357 / 383; 287 / 307 | 16; 22 | ok |
| **One limiter stuck open:** 25 deg; level | 364 / 407; **401 / 418** | 17; 20 | **Level fails** (up to 1 %) |
| **Level setting stuck open on 25 deg** | **382 / 406** | 16 | **Fails**, 2 % over |

**Dead sensors: caught at the first disagreement, then the machine finishes the step, squares up and locks.**

| Check, every cycle | Limit | Found: median / 95 % / longest | Within one step / two / one cycle |
|---|---|---|---|
| Ankle gauge against cylinder pressures | 20 kN + 10 % | 2.2 / 5.6 / 8.5 s | 30 / 61 / 100 % |
| Sum of feet against weight, 0.5 s mean, if both are frozen | 30 kN | 2.3 / 5.5 / 8.7 s | 24 / 58 / 100 % |
| Angle against the other set and the encoder | 0.6 deg | 0.7 / 4.4 / 9.1 s | 69 / 88 / 100 % |

A broken wire shows at once; these times are for a reading that freezes. **So "in the first step" is met for only a quarter to two thirds of them.** The fast sum check covers the rest: loads stay inside the limits even if the computer fails in the same step. All three together: under 1e-14 per hour (rates assumed).

- **Level setting on a slope: package B is right, my 356 was wrong.** I had searched every ninth pose once. No single fault holds it open: LV1 and LV2 are in series, one per safety set, each with its own pressure switch. **Rule:** each valve is opened alone at every change to level walking, and both switches must read shut before ground over 10 deg is released.
- **Stuck limiter:** package B tests once a shift. I ask for its test (1.5 x the limit, leg in the air, 0.15 s a port) **in the first, half-speed cycle of every walk.** There is 1.3 s to spare in that cycle, so it costs no time. Unseen time falls from about 5 h to 0.25 h, and the chance of meeting a computer fault from 4.9e-9 to 2.4e-10 per hour (rates assumed). The first cycle itself is not covered.
- **Slide on 25 deg, only yaw oil holding:** 52 mm, 78 with sway; 133 if one rod side holds. Then the lost-leg margin at the trip falls from 0.20 to about 0.07 m.
- **Rough ground, false trips:** at most 0.2 % for a 5 mm sudden drop of a foot; 10 mm 53 % on floor and 18 on rubble (33 and 2 without the sum check); 30 mm 98 %. Safe stops, but they cost time.
- **Not a proof for every fault mix.** Ground and leg stiffness, friction 0.7 and 5 % damping are assumed. The rig must prove it.

## 4. Safety functions
Method from IFA Report 2/2017e (S-E9). My formula matches eleven worked examples, 1 to 16 % on the safe side, one 40 %.

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF02b Unplanned movement, whole machine** | e | **e by numbers** | **8.3e-8** |
| SF01 Lift permission, eight feet; SF03 Landing proof | e | e by numbers; no foot sensor data | 6.1; 2.1e-8 |
| SF02 Load holding, per leg (eight legs 2.9e-7) | e | e by numbers | 3.6e-8 |
| **SF04 Lean; SF12 Slope: crew aboard** | e | **e by numbers** | 4.4; 8.3e-8 |
| SF04; SF12 uncrewed | d | d | 3.4e-7 each |
| **SF23 Crewed walking stops at 10 deg (new)** | e (mine) | **e by numbers** | 8.9e-8 |
| **EX7 Radio only with an empty cab (new)** | d (mine) | d | 2.7e-7 |
| **SF20 Wind stop: crew aboard (d) and uncrewed (c)** | d | d; sensor 30 years assumed, 18 needed | 4.5e-7 |
| **SF21 Arm keep-out** | d | d | 2.5e-7 |
| EX4 Force limiter | e | e by numbers; no pin data | 4.1e-8 |
| EX6 Feed speed; spool check; too much feed commanded | e | e by numbers | 3.8; 6.5; 4.7e-8 |
| **EX5 Walking by radio** | d | d | 8.3e-7 |
| SF02a (reaches e); SF04a; SF05; SF06 legs, engine; SF07; SF08; SF10; SF11; SF19; EX1; EX2; EX3; EX6a | d | d | 0.4; 6.3; 3.7; 6.6, 7.1; 7.1; 3.5; 3.5; 5.9; 5.6; 2.9; 3.7; 3.2; 2.3e-7 |
| SF16 Foot cameras; SF18 cab air | c; b | c; b | 2.6; 2.7e-6 |
| SF09 People detection | d | **none, FAILS;** key EX2 and radio stop instead | - |

**How SF02b is counted.** Section 3 shows that movement alone or load alone is enough, so one half is counted, for one leg. **An assessor must accept that:**

| Count | Channel | Result |
|---|---|---|
| Movement half (chosen); load half; load half with the ankle gauge | 38; 50; 33 years | 8.3e-8; 6.4e-8; 9.8e-8, e |
| **Both halves in series;** valves of two legs in series | 33; 23 | **1.1e-7; 1.5e-7, d** |
| Every sensor, valves of one leg; every sensor and valve | 9; 5 | **6.3e-7; 1.4e-6, c** |

**What drops to a lower level**

| Change | Falls |
|---|---|
| All parts 20 % worse | **SF02b, SF12, SF23 to d;** EX5 to c; SF16 to b |
| **Fault coverage 95 %, not 99** | **Every PL e function to d** |
| **Common cause 5 %, not 2** | **SF01, SF02b, SF12, SF23, spool check, commanded feed to d** |
| Leg valves 300 / 150 years, not 600 | SF02b, SF12, SF23 / also SF02, SF02a, SF04 |
| Inclinometers 75; leg angle sensors 91 years | SF02b, SF12 |
| Pressure sensors 100 years, not 981 | **SF01 to c** |
| Hitch pins 100 years, not 300 (110 needed) | Force limiter |

- **To keep e with crew aboard:** two makes of inclinometer, proven 99 % coverage, and a friction value two people confirm.
- **Rejected, miss PL e:** HIMatrix F35 for SF01 (1.84e-7; 1.06e-7), with added outputs (1.01; 1.05e-7), SF01 on 100-year foot sensors (1.4e-7), limiter on the pair controllers (2.3e-7).
- **Pressure loss (SF02):** guaranteed 100 ms from 100 bar up, **112 ms for the lightest legs,** 101 / 123 with valves 20 % slower. If the analogue modules update every 200 ms (old firmware) it is **291 ms, a fail.** Prove the firmware first. Valves: 338 000 movements a year; replace at 800 000 or 5 years.

## 5. Released pose envelope for package B
Files `pose_envelope.csv` and `pose_envelope_poses.csv`: 214 000 poses, with the 1.1 m stride and sideways and turning pairs. The limits do not change.

| Pin to pin | Planned poses | With 0.15 m rough ground, 0.05 m placing | Available | Stroke used | Spare at the ends |
|---|---|---|---|---|---|
| Hip | 1.217-1.678 m | 1.173-1.715 | 1.144-1.734 | 0.542 of 0.59 | 29 / 19 mm |
| Knee | 1.348-1.866 m | 1.312-1.928 | 1.293-1.933 | 0.616 of 0.64 | 19 / **5 mm** |

**No planned pose is barred.** 356 kN on any of them gives hip 236 bar (limit 280), knee 237; the 463 kN peak 307 and 309, under the 332 of the reliefs.

## 6. Feed force and feed speed
- **Final for package C: 87 kN fast, 75 kN as a 1.0 s mean, stop in 60 ms, and a zero check before each cut.** The free arm must read its 46 kN within 3 kN, or cutting stays locked. With pins 7 kN low, 87 kN gives 141 (limit 141); 88 gives 142.
- **30 % swing does not trip it:** the peak is 80 kN, or 86 if the pins read 7.8 % high. The first trip then comes at 31 % swing (40 % with exact pins). R11 stays as at 90 kN.
- **SV1/SV2 are channel A, SV3/SV4 channel B.** AV1/AV2 are on the other branch and are shut while cutting. They are only an interlock.

| Case at 87 kN | Peak, kN (limit 141) |
|---|---|
| Exact pins; 72 ms stop; 24 mm/s; stiffer oil; 300 MPa rock | 133; 136; 136; 134; 132 |
| Pins 7 kN low; pins 3 kN low and 72 ms | 141; 141 |
| **Pins 7 kN low and 72 ms; and 24 mm/s** | **145; 142, over** (the zero check prevents both) |
| 87 kN in 100 ms; 100 kN in 60 ms; in 100 ms | **144; 148; 159, over** |
| One spool jams: limiter alone / spool check in 46 ms | 131 / 107 |
| Two jam together; three | **145, over** / 126; **153 (C: 167), over** / 141 |
| Controller opens two / three spools | 126 / 136 |
| Big arm spool with AV1 and AV2 open | **608, over;** interlock: cutter runs only with both shut |

C's 167 kN stays under the 170 kN allowed once (D-29). **Dirty oil:** a HYDAC CS1000 counter warns one ISO class above target and stops cutting at two. Each spool's centre error and response time are checked before each cut and at every square stop. No performance level.

**Arm keep-out SF21.** Both sets work out the gap from their own boom, stick, tilt, waist and front-leg angles. They slow the arm at 0.5 m and stop it at **0.20 m plus 0.10 s of closing speed.** With three-sigma errors 0.04 m is left. The arm is locked while walking. **This costs reach:** 88 % of drum positions can still be cut straight ahead, 71 % at 10 deg slew, 50 at 40 (C's 0.10 m gap: 100, 75, 50).

## 7. Wind, picks and dust
- **Wind:** ultrasonic sensor above the cab to set A, cup sensor at the rear to set B, 3 s gust. Walking: warn at 16, stop at **20 m/s** (finish the step, square, lock), lock at once at 25. Losing one sensor, or 3 m/s difference for 60 s, stops work. Restart after 10 min below 80 %.
- **Side area is now 48 m2, 20 % more, for the roll frame.** Uncrewed at the 21 deg trip the lost-leg margin is 0.14 m at 20 m/s, 0.11 at 25, and 0.12 at 15 with hidden lean error (371 kN of 373). **Crewed on 10.5 deg it is 0.44 m at 20 m/s and 0.41 at 25.**
- **Picks:** wear is hitch push over chain force, 10 min mean, about 5 % error. **Change at 1.2, stop at 1.3.** The cutting wind limit follows it:

| Push / chain ratio | 1.0 | 1.1 | 1.2 | 1.25 | 1.3 |
|---|---|---|---|---|---|
| Wind limit, m/s, with the larger area | 17 | 14 | 11 | **8** | no cutting |
| What the machine can stand | 17.6 | 15.1 | 11.7 | 9.5 | 6.5 |

- **Dust (SF18)** stops the cutter after 1 min at a running 8 h silica dose of 50 ug/m3, or below 50 Pa cab pressure for 30 s.

## 8. Crewed and radio walking, other modes
- **Crew aboard up to 10 deg, radio above that (D-31).** Both safety sets work out the ground slope from tilt and joint angles (error 0.5 deg, two standard deviations). They warn at 8 deg and stop at a reading of 9.5: finish the step, square up, lock.
- **SF23, crewed is the starting state.** The limit rises to 25 deg only while the radio dock key is in and the cab is proved empty, in both sets. A lost signal brings 10 deg back.
- **EX7, empty cab.** The key that starts the radio dock is freed only by locking the cab door from outside. Seat, belt, door and a presence sensor (type TO VERIFY) must show nobody for 60 s. A door opening or a person seen locks the legs. **It cannot see someone on the ladder or frame;** a walk-round comes first.
- **Radio:** HBC-radiomatic or Autec hand unit (S-E32), held enable, stop button locks at once. Operator 50 to 100 m away, outside the fence (range TO VERIFY). On link loss the raised foot goes down and all legs lock. A picture older than 0.5 s (assumed) stops walking.
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover, each change through a square stop. One station live, changed with all sticks at rest. No leg moves below 10 deg C tank or 0 deg C block; stop at 68.

## 9. Hardware
| Item | Choice | Number |
|---|---|---|
| PL e supervisor | B&R X20 coated safety modules, two sets, heated trays | 20 + 17 analogue, 7 + 7 output modules |
| Safety controllers (PL d); gait; perception | HYDAC/TTControl HY-TTC 580; dSPACE MicroAutoBox III (prototype); Advantech REX-52N | 5; 1; 1 |
| Joint angles; second and third channel | SIKO WV58MR; Novotechnik RFC4800 | 30; **56** |
| Lean for PL e; for control | **Pepperl+Fuchs INY360D, POSITAL ACS;** SIKO IMS365R, Baumer GIM600R | 1 + 1; 3 + 2 |
| Pressure; foot load; hitch load | Danfoss DST P92S; custom gauges, **no level data;** Magtrol LE 600 class | 56 (B) + 38; 8 (A); 3 |
| Wind; footholds; people warning; radio stop | Gill WindSonic class and a cup sensor TO VERIFY; Ouster OS0; Blaxtair; Cattron Safe-E-Stop | 2; 4; 6; 1 |

- **Signals:** 500 rows. **24 V:** 110 A running, **196 A while the leg blocks are heated** (B to confirm both alternators cover it). Stopped 515 W, 5.0 h.
- **Mass 549 kg of 580. Cost** about GBP 361 k (estimate). Not priced: presence sensor, key switch, and paired analogue modules if needed (+4 kg, +GBP 30 k).

## 10. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| Standing margin; one more leg lost, at the trip; belly | 1.68; 0.20; 0.11 m | 0.30; 0; 0.10 | Pass; belly thin |
| Foot load walking / after a loss | 251 / 356 kN | 263 / 373 | Pass |
| One computer fault, foot load settled / peak | 357 / 383 kN | 373 / 463 | Pass, 4 % |
| The same, loads or angles of a leg frozen in both sets | 366 / 384; 357 / 383 kN | same | Pass, 2 % |
| The same, one limiter stuck open | **401** / 418 kN | same | **Fail;** found by test |
| The same, level setting stuck open on 25 deg | **382** / 406 kN | same | **Fail;** checked shut first |
| Dead sensor found within one step | 24-69 % | 100 % | **Not met;** loads still pass |
| Seven-leg walk, 25 deg | 349 bar | 320 | **Fail** |
| R07 ahead: level; 25 deg up; down (B) | 0.260; 0.110; 0.109 m/s | 0.25; 0.10 | Pass, 4; 9 % |
| Sideways: level; 25 deg | 0.060; 0.045 m/s | 0.25; 0.10 | **Not met** |
| Reaction, lightest leg | 112 ms | 100 | **Over** |
| Force limiter 87 kN; pins 7 kN low | 133; 141 kN | 141 | Pass, no margin |
| SF09 people detection | none | d | **Fail** |

**Changes (25 deg ahead, lost margin 0.38 m):** 30 deg 0.16; centre of mass 20 % higher 0.21; ballast off 0.19; no shift 0.18; no levelling 0.22; neither 0.02.

## 11. Tests and staffing
Safety plan and assessor; simulation with a fault on every signal; one-leg rig (trip and closing times, 170 l/min on rubble, limiters in cold and dirty oil); tethered trials; quarry. Uncrewed first. Staffing 50 person-years, range 40-69 (estimate).

## 12. Better if money allows
- **Second one-leg rig,** 2 million cycles in dirty oil: proves coverage and common cause, the weakest PL e evidence. GBP 1.5 M.
- **Assessor and type tests** of foot sensor and pins from day one. GBP 0.5 M.
- **Safety radar** (Inxpect 200, SICK safeRS3) for SF09; mobile use TO VERIFY. GBP 60 k, 12 kg, fits.

## 13. Change requests
- **CR-E27 (B, lead):** press-down 170 l/min, not 200; package B's other limiter values stand. Limiter test in the first cycle of every walk. LV1 and LV2 opened singly at every change. Second output of the knee pressure sensors to safety set B. INTERFACES line 99 to follow.
- **CR-E28 (lead):** enter stride 1.1 m and transfer 0.53 s for level ground. I agree (CR-B23). **CR-E29 (C, lead):** fast trip 87 kN in place of 90 (D-29), with the zero check.
- **CR-E25 (D):** accept the SF02b count, SF23 at 9.5 deg and EX7 at PL d, and cutting wind limits 17 to 8 m/s until the roll frame's area is known.
- **CR-E26 (C):** plan cuts with a 0.25 m gap to legs and frame; end stops as safety parts. **CR-E19 (lead), open:** body shift -0.36 m at the next load run.

## 14. TO VERIFY
B&R analogue update time, package B's limiter test, Danfoss 4CK300 closing time and life, foot sensor and hitch pin data, failure rates and sealing of angle, lean and wind sensors, radio range, picture delay. ISO 13849-1:2023 was not read. **Assumed:** wind area 48 m2, cable and tray mass, soil give, slew 10 deg/s, error sizes in the scripts.
