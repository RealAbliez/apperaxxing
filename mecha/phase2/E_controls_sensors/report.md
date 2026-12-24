# Package E: controls and sensors
Params P2-0.9, loads at the 76.5 t ceiling. Run in this order: `gait_check.py`, `gait_starts.py`, `calc.py`, `feed_check.py`, `sf02b.py`, `sf02b.py normal`, `envelope.py`, `arm_guard.py`, `calc_safety.py` (writes `signal_list.csv`, `bom.yaml`). Each takes 1 to 70 s. Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware has been tested.**

## 1. Decision summary
- **One gait computer fault can be caught (SF02b), but only with a change to package B's circuit.** With today's circuit the feet reach 635 kN settled and 1 575 kN peak against 373 and 463. With flow limits on every leg port plus the new trip, the worst is **356 and 382 kN**, and 1.73 m of standing margin is left.
- **SF02b is PL e by numbers with almost nothing to spare:** 9.4e-8 per hour against 1e-7. It counts the sensors and valves of one leg. A stricter count misses e (section 4).
- **Still open:** the flow limits need about 72 kg (my estimate) that package B does not have. Lead to decide (CR-E23).
- **With crew aboard,** lean and slope stops now reach PL e by numbers, and the wind stop PL d. No crewed walking before SF02b is proven on the leg rig (D-26).
- **All planned poses fit the new cylinders.** The barred corners are gone. The knee has 5 mm to spare at full length.
- **Mass 548 kg of 580.**

## 2. Walking logic
"Standing" must be at least 0.30 m. "Lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Foot loads are kN walking (limit 263) / after a leg loss (limit 373). "Walking" is the highest cylinder pressure at 1.3 times load (limit 320 bar). "Worst reach" is after a leg loss (limit 332). Belly clearance is to the hull / ballast (limit 0.10 m).

| Steady walking, 0.20 m uphill | Standing / lost, m | At the 21 deg trip, m | Foot, at the trip | Walking / worst reach at the trip, bar | Belly, m |
|---|---|---|---|---|---|
| Level pairs; 10 deg pairs | 2.40 / 0.79; 2.15 / 0.58 | cannot reach 21 deg | 182 / 256; 202 / 287 | 175 / 215; 190 / 241 | 0.55 / 0.64 |
| 25 deg ahead or astern, stride 1.0 | 2.00 / 0.38 | 1.93 / 0.30 | 246 / 340 | 245 / 286 | 0.43 / 0.54 |
| 25 deg sideways, stride 0.5 | 1.75 / 0.32 | 1.68 / 0.25 | 245 / 347 | 242 / 292 | 0.43 / 0.54 |
| 25 deg turn; curve | 1.91 / 0.43; 1.89 / 0.32 | 1.84 / 0.36; 1.82 / 0.25 | 240 / 318; 249 / 348 | 232 / 267; 244 / 293 | 0.43 / 0.55 |
| Toe; crest, within 15 deg | 2.08 / 0.53; 1.97 / 0.43 | 2.00 / 0.46; 1.89 / 0.37 | 230 / 292; 236 / 308 | 208 / 245; 229 / 259 | 0.16 / 0.27 |
| Along a toe or crest, stride 0.8 | 2.35 / 0.58 | 2.27 / 0.53 | 236 / 314 | 234 / 264 | 0.37 / 0.44 |
| 0.5 m step, level; on 25 deg | 2.66 / 0.93; 1.93 / 0.47 | -; 1.90 / 0.45 | 203 / 242; 234 / 308 | 212 / 203; 248 / 259 | **0.11** / 0.19 |
| Along a 0.5 m step, 25 deg | 1.95 / 0.37 | 1.88 / 0.30 | 246 / 342 | 257 / 287 | 0.28 / 0.36 |
| **Starts and stops, 25 deg, worst of each** | 1.75 / 0.28 | 1.68 / **0.20** | 251 / **356** | 254 / **299** | 0.25 / 0.34 |

- **Changing manoeuvre:** only through a square stop with eight feet down, so the starts and stops cover every change.
- **280 bar rule: passes.** With 356 kN on any foot position of the gait files, the hip holds 223 bar statically. Each foothold is refused above 0.787 bar per kN. That caps reach at 1.64 m if the load leans 21 deg outward.
- **Seat test spread, for package B's gait** (ground give is assumed: median 1, 4, 12 mm, factor 2 at one standard deviation; over 50 mm the foot is refused):

| Hip flow per landed leg | Rock, median / 95 % | Firm floor | **Rubble, median / 90 / 95 / 99 %** |
|---|---|---|---|
| 38 l/min | 0.46 / 0.54 s | 0.56 / 0.87 | 0.84 / 1.39 / 1.63 / 2.08, too slow |
| **200 l/min (chosen)** | 0.29 / 0.31 | 0.31 / 0.37 | **0.36 / 0.46 / 0.51 / 0.60 s** |
| 300 l/min | 0.27 / 0.29 | 0.29 / 0.33 | 0.32 / 0.39 / 0.42 / 0.48 |

- **So 0.53 s covers about 96 % of rubble landings.** The rest wait: the next leg may not lift before the test passes. About 2 % are refused.
- **Test order is corrected as review C asks:** rod sides stay open to tank while the foot is loaded, then both stages shut (0.055 s, included), then the hold. The ankle sensor is the main measure. The pressure relation waits for package B (72 bar on hard ground, not 52).
- **The test does not fit** R07's 0.10 m/s sideways (0.051 reached, **fails**) or stride 0.8 at 0.10 m/s.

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
**Trip, in both safety sets, from their own sensors and stored limits only.** Nothing from the gait computer is used. Any one of these shuts both stages of all legs:

| Signal | Trips at |
|---|---|
| Leg movement, load give removed | 6 mm gathered above 20 mm/s |
| Foot load over the set's own statics | +60 kN, or +90 kN predicted 74 ms ahead |
| Lean; body travel; leg swing | 1.5 deg/s or 1 deg; 0.175 m a phase (level 0.37); 5 mm above 0.125 m/s (level 0.32) |

**Review C is right that a plain 3 mm trip acts on healthy legs.** I take out the leg's give under load, 0.058 mm per kN stored, true value 0.036 to 0.081:

| Healthy leg, load change | Moves | Plain 3 mm trip | Mine without correction | **Mine, corrected** (acts at 6) |
|---|---|---|---|---|
| 84 kN in 0.11 s (slope) | 6.8 mm | acts | 4.7 mm | **1.0 mm** |
| 84 kN in 0.05 s | 6.8 | acts | 5.8 | **2.6** |
| 110 kN in 0.05 s (30 % over) | 8.9 | acts | **7.9, acts** | **3.7, factor 1.6 left** |

The correction also helps in the true fault: a sinking leg loses load, so its movement counts more. Sink fell from 25 to 15-22 mm.

**Design change (CR-E23): pressure-compensated flow limits on every leg port, both ways.** Hip pair 38, knee bore 38, knee rod 19 l/min; yaw 22 mm/s at the cylinder. On ground under 10 deg one central valve pair, one valve per safety set, opens knee 57 and yaw 52 mm/s. The larger 200 l/min for pressing down goes through the leg's own swing path. The safety sets open that path only for the leg whose turn it is. So yes, only that leg is enabled for fast motion.

**Fault simulation** (six degrees of freedom, all poses at the 21 deg trip, random and then worst-searched mixes of legs sinking, pushing and swinging):

| Case | Settled / peak, kN | Sink, mm | Body shift, mm | Lean, deg | Verdict |
|---|---|---|---|---|---|
| **Today's circuit with the new trip:** 25 deg rock; floor | **635 / 1 575; 610 / 1 301** | 21 | 186 | 1.18 | **Fails** (92 %) |
| Today's circuit, level | **527 / 1 182** | 17 | 81 | 1.11 | **Fails** |
| Today's circuit, legs only sink | 347 / 411 | 23 | 9 | 0.20 | ok |
| New limits without a trip | **514 / 546** | 77 | 301 | 2.60 | **Fails** |
| **Chosen, 25 deg:** rubble; floor; rock | 295 / 312; 306 / 327; 338 / 357 | 22 | 28 | 0.21 | **ok** |
| Chosen, level and 10 deg | 344 / 369 | 14 | 46 | 0.23 | ok |
| Chosen, legs only swing: 25 deg; level and 10 deg | 235 / 245; 195 / 201 | 0 | 92; 288 | 0.10 | ok, standing margin 1.85; 2.25 m |
| **Level limit stuck open on a slope** | **356 / 382** | 14 | 40 | 0.13 | ok |
| Slow fault, a quarter of the limits | 272 / 276 | 30 | 30 | 0.41 | ok |
| Valves 20 % slower | 342 / 361 | 15 | 25 | 0.22 | ok |
| All angles of the first leg dead in both sets | 328 / 341 | **35** | 25 | 0.16 | ok on load, over D's 30 mm |
| Its load signal dead in both sets | **429 / 498** | 24 | 47 | 0.19 | **Fails** (4 %) |

- **Margin after the catch: 1.73 m or more.** If one more leg is then lost: 0.29 m or more in the poses simulated.
- **Knee included.** A faulty link to the stance rail does not raise my sink, because the limits hold the flow whatever the pressure. The 30 mm you asked me to use is covered by the slow-fault and dead-angle rows.
- **Slide on 25 deg, only yaw oil holding:** B's case is 18 mm, 125 with sway. Mine is **52 mm, 78 with sway;** 133 if only one rod side holds, as B assumes. My shut-off comes later, but at a third of the speed. **With 133 mm of sway the standing margin stays above 1.5 m, but the lost-leg margin at the trip falls from 0.20 to about 0.07 m.**
- **Reaction:** 74 ms from trip to shut. From the start of the fault: median 109 to 200 ms, longest 0.93 s on slopes and 2.3 s on the level for faint faults. When legs sink or push, the case with the highest load was shut in 89 to 139 ms. Faults too faint to act keep every load inside the limits. Package D's 100 ms holds only from detection.
- **Rough ground, no false trips** up to a 5 mm sudden drop of a foot (3 mm on rock) in 500 walks each. A 10 mm drop trips 2 % on rubble and 33 % on floor. A 30 mm drop trips 98 %: a safe stop, but it will cost time.
- **Price:** load sharing is held to 15 mm/s, so a foot 30 mm low recovers in 2 s, not 0.4. Toes and crests at a third of the speed. Slopes at most 0.11 m/s.
- **Not a proof for every fault mix.** Ground stiffness, radial leg stiffness 12 MN/m, friction 0.7 and 5 % damping are assumed. The rig must prove it.

## 4. Safety functions
Method and classes from IFA Report 2/2017e (S-E9). My formula matches eleven worked examples, 1 to 16 % on the safe side, one 40 %.

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF02b Unplanned movement, whole machine** | e | **e by numbers, barely** | **9.4e-8** |
| SF01 Lift permission, eight feet; SF03 Landing proof | e | e by numbers; no foot sensor data | 6.1; 2.1e-8 |
| SF02 Load holding, per leg (eight legs 2.9e-7) | e | e by numbers | 3.6e-8 |
| **SF04 Lean; SF12 Slope: crew aboard** | e | **e by numbers** | 4.4; 8.3e-8 |
| SF04; SF12 uncrewed | d | d | 3.4e-7 each |
| **SF20 Wind stop: crew aboard (d) and uncrewed (c)** | d | d; sensor 30 years assumed, 18 needed | 4.5e-7 |
| **SF21 Arm keep-out** | d | d | 2.5e-7 |
| SF19 280 bar reach limit; SF04a uphill shift | d | d | 5.6; 6.3e-7 |
| EX4 Force limiter | e | e by numbers; no pin data | 4.1e-8 |
| EX6 Feed speed; spool check; too much feed commanded | e | e by numbers | 3.8; 6.5; 4.7e-8 |
| EX6a One spool jams while moving | d (D's ruling) | d | 2.3e-7 |
| SF02a Yaw holding | d | e by numbers | 3.7e-8 |
| **EX5 Walking by radio** | d | d | 8.3e-7 |
| SF05; SF06 legs; engine; SF07; SF08; SF10; SF11 | d | d | 3.7; 6.6; 7.1; 7.1; 3.5; 3.5; 5.9e-7 |
| EX1; EX2; EX3 | d | d | 2.9; 3.7; 3.2e-7 |
| SF16 Foot cameras; SF18 cab air | c; b | c; b | 2.6; 2.7e-6 |
| SF09 People detection | d | **none, FAILS;** key EX2 and radio stop instead | - |

**How SF02b is counted.** Many legs move in such a fault and each one can trip it, so the sensors of one leg are counted. One valve that fails to shut loses one leg, which the machine survives.

| Count | Channel | Result |
|---|---|---|
| Chosen: one leg's sensors and valves, one tilt sensor | 35 years | 9.4e-8, e |
| Angle sensors left out (they may be dead, section 3) | 56 | 5.4e-8, e |
| Valves of two legs in series | 25 | **1.4e-7, d** |
| Every sensor, valves of one leg; every sensor and valve | 9; 5 | **6.3e-7; 1.4e-6, c** |

An assessor must accept the first row.

**What drops to a lower level**

| Change | Falls |
|---|---|
| All parts 20 % worse | **SF02b, SF12 to d;** EX5 to c; SF16 to b |
| **Fault coverage 95 %, not 99** | **Every PL e function to d** |
| **Common cause 5 %, not 2** | **SF01, SF02b, SF12, spool check, commanded feed to d** |
| Leg valves 300 / 150 years, not 600 | SF02b, SF12 / also SF02, SF02a, SF04 |
| Inclinometers 75; leg angle sensors 91 years | SF02b, SF12 |
| Pressure sensors 100 years, not 981 | **SF01 to c;** SF02b to d |
| Hitch pins 100 years, not 300 (110 needed) | Force limiter |

- **To keep e with crew aboard:** two inclinometers of different make straight into the two sets, proven 99 % coverage, and a friction value two people confirm. No controller can rate that value.
- **Rejected designs that miss PL e:** HIMatrix F35 for SF01 (1.84e-7; 1.06e-7 with 300-year sensors), F35 with added outputs (1.01e-7; limiter 1.05e-7), SF01 on 100-year foot sensors (1.4e-7), limiter on the leg-pair controllers (2.3e-7).
- **Valve life:** each holding stage is vented every fourth step: 338 000 movements a year of 500 000. Replace at 800 000 or 5 years.
- **Pressure loss (SF02):** guaranteed 100 ms from 100 bar up, **112 ms for the lightest legs,** 101 / 123 with valves 20 % slower. If the analogue modules update every 200 ms (old firmware) it is **291 ms, a fail.** Prove the firmware first.
- **Shared parts:** none of twelve reviewed can release two neighbouring legs alone. Dirty oil stays open.

## 5. Released pose envelope for package B
Files: `pose_envelope.csv` (reach, pin lengths and pressures by height), `pose_envelope_poses.csv` (outer poses of each manoeuvre). Normal and trip poses, 200 000 in all.

| Pin to pin | Planned poses | With 0.15 m rough ground, 0.05 m placing | Available | Stroke used | Spare at the ends |
|---|---|---|---|---|---|
| Hip | 1.217-1.678 m | 1.173-1.715 | 1.144-1.734 | 0.542 of 0.59 | 29 / 19 mm |
| Knee | 1.348-1.866 m | 1.312-1.928 | 1.293-1.933 | 0.616 of 0.64 | 19 / **5 mm** |

- **No planned pose is barred,** and none of the `loads.json` box. Software still refuses a foothold closer than 5 mm to a cylinder end.
- **356 kN on any planned pose:** hip 236 bar (limit 280), knee 237. **463 kN peak:** 307 and 309, under the 332 of the reliefs.

## 6. Feed force and feed speed
- **Settings: 90 kN fast, 75 kN as a 1.0 s mean, stop in 60 ms (D-29). They fit:** three two-channel hitch pins, 10 ms filter, 41 ms calculated by me, 46 by B. The peak is 137 kN of 141, in my model and in C's.
- **SV1/SV2 are channel A, SV3/SV4 channel B.** AV1/AV2 are on the other branch and are shut while cutting. They are only an interlock now, not a channel.

| Case at 90 kN | Peak, kN (limit 141) |
|---|---|
| 72 ms stop; 24 mm/s; stiffer oil; 300 MPa rock | 141; 138; 139; 138 |
| **Pins read 7 kN low** | **144, over** |
| 100 kN level; 90 kN in 100 ms; 100 kN in 100 ms | **148; 149; 159, over** |
| One spool jams: limiter alone / spool check in 46 ms | 134 / 107 |
| Two jam together | **147, over** / 126 |
| Three jam together | **154 (C: 167), over** / 141 |
| Controller opens two / three spools | 126 / 136 |
| Big arm spool with AV1 and AV2 open | **608, over;** interlock: cutter runs only with both shut |

C's 167 kN stays under the 170 kN allowed once (D-29).

- **Dirty oil, caught early:** a HYDAC CS1000 particle counter in the return line warns one ISO class above target and stops cutting at two. Before each cut and at every square stop, each spool's centre error and response time are compared with its stored value; 50 % slower blocks the start. No performance level.

**Arm keep-out SF21.** Both sets work out the gap from their own boom, stick, tilt, waist and front-leg angles. They slow the arm at 0.5 m and stop it at **0.20 m plus 0.10 s of closing speed.** The arm runs on 85 mm at 0.8 m/s. With three-sigma errors 0.04 m is left. The arm is locked while walking. C's end stops protect the cab.

**This costs reach.** Drum positions that can be cut with a 0.20 m gap: 88 % straight ahead, 71 % at 10 deg slew, 58 at 20, 54 at 30, 50 at 40. With C's 0.10 m gap it is 100, 75, 62, 54, 50.

## 7. Wind, picks and dust
- **Wind:** ultrasonic sensor above the cab to set A, cup sensor at the rear to set B, 3 s gust. Walking: warn at 16, stop at **20 m/s** (finish the step, square, lock), lock at once at 25. Losing one sensor, or 3 m/s difference for 60 s, stops work. Restart after 10 min below 80 %.
- **At the trip and 20 m/s** the lost-leg margin is 0.15 m, at 25 m/s 0.12, at 15 m/s with hidden lean error 0.13.
- **Picks:** wear is hitch push over chain force, 10 min mean, about 5 % error. **Change at 1.2, stop at 1.3.** The cutting wind limit follows it:

| Push / chain ratio | 1.0 | 1.1 | 1.2 | 1.25 | 1.3 |
|---|---|---|---|---|---|
| Wind limit, m/s | 19 | 16 | 13 | **10** | no cutting |
| What the machine can stand | 19.3 | 16.6 | 12.9 | 10.4 | 7.1 |

A flat 13 m/s between 1.2 and 1.3 would be above what the machine stands, so I let it fall further.

- **Dust (SF18):** D's live monitor and two cab pressure sensors stop the cutter after 1 min at a running 8 h silica dose of 50 ug/m3 or below 50 Pa for 30 s. No restart that shift on dose.

## 8. Walking from outside by radio (EX5), and other modes
- **Both ways are designed in full;** which is normal is the client's decision. **One station live:** a single key fits either the cab console or the radio dock. The change needs a square stance and both stations' sticks at rest. For radio the cab must be locked and empty.
- **Hand unit:** two sticks, held enable, stop, feet and margin display. HBC-radiomatic or Autec (S-E32).
- **Range:** operator 50 m or more from the machine, outside the fence. I set 100 m as the limit until a site test (TO VERIFY).
- **Link loss:** the raised foot goes down, then all legs lock. The stop button locks at once.
- **Views:** package D's 19 cameras by a separate video link. A picture older than 0.5 s (assumed) stops walking.
- **Other modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover. One at a time, each change through a square stop.
- **Cold start:** no leg moves below 10 deg C in the tank or 0 deg C in any leg block. Warn at 65, stop walking at 68.

## 9. Hardware
| Item | Choice | Number |
|---|---|---|
| PL e supervisor | B&R X20 coated safety modules, two sets, heated trays | 20 + 13 analogue, 7 + 7 output modules |
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 5 |
| Gait; perception computer | dSPACE MicroAutoBox III (prototype); Advantech REX-52N | 1; 1 |
| Joint angles; second and third channel | SIKO WV58MR; Novotechnik RFC4800 | 30; **56** |
| Lean for PL e; for control | **Pepperl+Fuchs INY360D, POSITAL ACS classes;** SIKO IMS365R, Baumer GIM600R | 1 + 1; 3 + 2 |
| Pressures | Danfoss DST P92S | 56 legs (B), 38 other |
| Foot load; hitch load | Custom strain gauges, **no level data;** Magtrol LE 600 class | 8 (A); 3 |
| Wind; oil particles | Gill WindSonic class and a cup sensor TO VERIFY; HYDAC CS1000 | 2; 1 |
| Footholds; people warning; radio stop | Ouster OS0; Blaxtair; Cattron Safe-E-Stop | 4; 6; 1 |

- **Signals:** 498 rows. **24 V:** 110 A running, **196 A while the leg blocks are heated** (B to confirm both alternators cover it). Stopped 515 W, 5.0 h.
- **Mass 548 kg of 580** (was 522): angle sensors, analogue modules, cable, radio. **Cost** about GBP 357 k (estimate).
- If the analogue modules must be used in pairs: about +4 kg and +GBP 30 k.

## 10. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| Standing margin; one more leg lost, at the trip | 1.68; 0.20 m | 0.30; 0 | Pass |
| Foot load walking / after a loss | 251 / 356 kN | 263 / 373 | Pass |
| **One computer fault, foot load settled / peak** | 356 / 382 kN | 373 / 463 | Pass **with CR-E23 only** |
| One computer fault, today's circuit | 635 / 1 575 kN | same | **Fail** |
| Belly, hull | 0.11 m | 0.10 | Pass, thin |
| Seven-leg walk, 25 deg | 349 bar | 320 | **Fail** |
| Sideways at R07's speed with full landing test | 0.051 m/s | 0.10 | **Fail** |
| Reaction, lightest leg | 112 ms | 100 | **Over** |
| Force limiter; pins 7 kN low | 137; 144 kN | 141 | Pass; **over** |
| SF09 people detection | none | d | **Fail** |

**20 % changes (25 deg ahead, lost margin 0.38 m):** slope 30 deg 0.16; centre of mass higher 0.21; inertia 0.35; ballast off 0.19; no shift 0.18; no levelling 0.22; neither 0.02.

## 11. Tests and staffing
- **Order:** safety plan and assessor; simulation with a fault on every signal; one-leg rig; tethered trials; quarry. Uncrewed first. Staffing 50 person-years, range 40-69 (estimate).
- **Rig, first:** SF02b trip and closing times, the 200 l/min press-down on rubble, limits in cold and dirty oil.

## 12. Better if money allows
| Part | What it improves | Cost, GBP (rough) | Mass |
|---|---|---|---|
| Second one-leg rig, 2 million cycles in dirty oil | Weakest PL e evidence: coverage and common cause | 1.5 M | none |
| Assessor and type tests of foot sensor and pins from day one | Turns "by numbers" into a claim | 0.5 M | none |
| Safety radar (Inxpect 200, SICK safeRS3) | Rated people detection; mobile use TO VERIFY | 60 k | 12 kg, fits |

## 13. Change requests
- **CR-E23 (B, lead), critical:** the flow limits of section 3 as cartridges, the central level valve pair, and 200 l/min for the landed leg with its rod side open to tank. My mass guess is 9 kg a leg, 72 kg in all; B has 53 kg of its power budget and 1 kg a leg left. About 5 kW at 10 bar. Type TO VERIFY: Rexroth 2FRM 10 fits by function but is too heavy (S-E33).
- **CR-E24 (B):** use my trip values, not 3 mm; corrected pressure relation for the seat test.
- **CR-E25 (D):** accept the SF02b count, 35 mm sink with dead angles, EX4 at 90 kN, and wind limits below 13 m/s from ratio 1.2 to 1.3.
- **CR-E26 (C):** plan cuts with a 0.25 m gap to legs and frame; end stops as safety parts.
- **CR-E19 (lead), still open:** body shift about -0.36 m at the next load run.

## 14. TO VERIFY
- **First:** B&R analogue update time, flow limit cartridges, Danfoss 4CK300 closing time and life, foot sensor and hitch pin data. **Then:** failure rates and sealing of angle, lean and wind sensors; radio range; picture delay; CMA200 rating.
- **ISO 13849-1:2023** was not read. **Assumed:** wind area 40 m2, cable and tray mass, soil give, slew speed 10 deg/s, error sizes in the scripts.
