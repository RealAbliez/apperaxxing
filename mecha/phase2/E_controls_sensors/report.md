# Package E: controls and sensors
Design freeze: params P2-0.7, INTERFACES read 24 December. Run `gait_check.py` (about 60 s), `calc.py` (3 s), `feed_check.py` (18 s) and `calc_safety.py` (1 s, writes `signal_list.csv` and `bom.yaml`). Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware, valve or controller has been tested.** Required levels are from package D.

## 1. Decision summary
- **Every released manoeuvre passes, also at the new 21 deg lean trip.** Highest pressures are 266 of 320 bar walking and 315 of 332 after a leg loss. The lowest margins are 1.59 m standing and 0.12 m with one more leg lost.
- **A 21 deg trip would stop the machine falsely with the present lean sensors.** Drift of 0.8 deg over temperature uses up most of the 1 deg window. I add two precise inclinometers that correct the drift, a 0.5 s average, and a fast second trip at 21.4 deg (section 6).
- **With that correction, hidden sensor errors also pass:** 331 bar of 332. With the present sensors they gave 334.
- **The feed limiter reaches PL e by numbers** (8.8e-8 per hour). B has designed the second arm shut-off (39 ms). Pin data are open.
- **SF02 (load holding) reaches PL e by numbers** (8.1e-8) with B's two series valves and my PL e controllers. SF01 and SF03 do too. Sideways hold of a leg is PL d, as D ruled. **None may be claimed yet:** key figures are assumed, and no assessor has seen them.
- **Mass is 499.6 kg of 500,** with an aluminium electrics box. Nothing is left.

## 2. Walking logic
"Standing" must be at least 0.30 m; "lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Pressures are hip / knee / yaw. Walking is at 1.3 times load with 0.47 horizontal (limit 320 bar), the worse of normal and trip. "Leg lost" includes the 0.05 g push (limit 332, the lowest opening of B's hip reliefs) and is shown twice: hip at worst reach, scaled from W4 by foot load, in normal walking and **at the trip** (21 deg lean, shift down to 0.10 m).

| Manoeuvre and rule | Standing / lost, m | At the trip, m | Walking, bar | Leg lost / at the trip, bar |
|---|---|---|---|---|
| Level, diagonal pairs, stride 1.0 | 2.39 / 0.74 | cannot reach 21 deg | 130 / 120 / 181 | 216 / - |
| 10 deg any direction, pairs, stride 1.0 | 2.14 / 0.57 | cannot reach 21 deg | 156 / 141 / 196 | 251 / - |
| 25 deg ahead, L4 L3 L2 L1 R4 R3 R2 R1, stride 1.0 | 1.79 / 0.27 | 1.74 / 0.22 | 194 / 199 / 256 | 293 / 302 |
| 25 deg astern, order reversed, stride 1.0 | 1.68 / 0.18 | 1.63 / 0.13 | 193 / 199 / 255 | 300 / 310 |
| 25 deg sideways, L1 L2 R3 R4 L4 L3 R2 R1, stride 0.5, shift 0.15 | 1.68 / 0.25 | 1.59 / 0.16 | 189 / 218 / 248 | 293 / 309 |
| 25 deg turn on the spot, 6 deg per cycle | 1.76 / 0.29 | 1.71 / 0.23 | 183 / 204 / 239 | 279 / 289 |
| 25 deg curve, 3 deg per cycle, stride 0.6 | 1.79 / 0.22 | 1.73 / 0.16 | 192 / 202 / 252 | 299 / 309 |
| 25 deg start from square, stride 0.8 | 1.72 / 0.18 | 1.67 / 0.12 | 192 / 186 / 252 | 305 / 315 |
| Toe of slope, nose uphill, within 15 deg | 1.98 / 0.44 | 1.92 / 0.39 | 178 / 167 / 216 | 250 / 257 |
| Crest, within 15 deg | 1.81 / 0.34 | 1.76 / 0.29 | 183 / 176 / 241 | 264 / 272 |
| Along a toe or crest, stride 0.8 | 2.24 / 0.51 | 2.19 / 0.47 | 182 / 172 / 241 | 269 / 278 |
| 0.5 m step, level, body still while legs cross | 2.66 / 0.92 | cannot reach 21 deg | 168 / 166 / 224 | 205 / - |
| 0.5 m step on 25 deg, same | 1.76 / 0.33 | 1.75 / 0.31 | 206 / 234 / 259 | 277 / 280 |
| Along a 0.5 m step, 25 deg, body shift 0.51 | 1.81 / 0.24 | 1.76 / 0.19 | 216 / 258 / 266 | 299 / 308 |
| **Seven legs, 25 deg, equal / steered loads** | 0.44 / -0.65 | - | **392 / 365 (yaw), fails** | second loss tips |
| Seven legs, 10 deg, steered | 1.00 / -0.23 | - | 208 / 195 / 274 | second loss tips |

- **Pressures in the actual pose** after a leg loss are lower: 241 bar at most, or 254 with hidden sensor errors.
- **Foot loads:** 253 kN walking, 257 at the trip (W1 259); 361 kN after a leg loss (W4 361) and **373 kN at the trip, 3 % above W4** (starting from a square stance). A should check the leg for it.
- **Slope rule:** the body leans 0.12 m uphill on every slope gait. All leg yaw angles and cylinder lengths stay inside the limits in `loads.json`.
- **Locked out:** diagonal pairs above 10 deg (341 bar), astern or sideways in the ahead order (-0.05 and -0.02 m), walking on seven legs above 10 deg (CR-E9: lock and recover), and walking continuously over a step on 25 deg.
- **Loads must be steered, not shared equally.** On 25 deg an equal split leaves the lightest foot at 0-26 kN. Steering keeps every foot above 30 kN at no more than 0.90 of W1. SF01 depends on this.

**State machine.** Each leg runs: loaded, unload, lift, swing, search down, seat test, proof load, share.

| Step | Must be true to go on | What stops it |
|---|---|---|
| Unload and lift | Own leg unloaded; **every other foot reads 20 kN or more**; margin after any further leg loss positive; last foot passed | Any "no": leg stays locked, all feet down |
| Swing | Body lean and other seven loads in band | Valves shut; foot runs on about 0.10 m |
| Search down | Contact within 0.15 m of the map height | Step refused, foot returns to its old place |
| Seat test, 0.27 s | Swing valves shut; both hip bores rise and hold | As above |
| Proof load, 0.17 s more | 1.1 x the highest load due; sinking under 5 mm/s and 50 mm in total (assumed) | Try 0.3 m away, then ask the driver |
| Body move | Mode, lean, **uphill shift**, slope and friction limits | Legs lock |

- **Cutting stance:** slew by the arm only, walking pilots dead. The lowest tipping factor is 3.07 at rated force (limit 1.5) and 1.99 at stall (1.1), or 2.18 with any leg lost.

## 3. Landing test
- **Proof load works:** pushing one foot down against the others can put 1.7 to 2 times its coming load on it at every landing, while all other feet keep 20 kN.
- **The test must also prove the holding valves.** A pressure that holds proves either the holding valve or the spool, not which. So the valve side is briefly vented (58 ms) while the bore pressure is watched. Each step proves one of B's two stages, A then B. Without this, load holding drops to PL d.

- **At stride 1.0 the full test (0.44 s) fits:** 0.53 s is free on the level (0.269 m/s) and 0.44 s on 25 deg (0.100 m/s, no time spare).
- **At stride 0.8 it does not:** 0.30 s on the level and 0.25 s on 25 deg.

The level swing of 0.80 s is from params; the slope value is scaled from B.

## 4. Reaction time
- **86 ms from fault to valves shut** (97 with valves 20 % slower), with pressure wired to the leg's own safety controller on a 5 ms task. The leg keeps 76 % of its load on 10 MN/m ground and 61 % on 16.3.
- **Rejected:** pressure by CAN to a central controller, 127 ms; 5 mm of cylinder movement as the trigger, 225 ms.
- **The supervisor now acts in the same time:** it compares each stance leg's foot load every cycle. I allow it 10 ms; the excerpt gives a 3 ms basic cycle.
- **Unproven:** the 5 ms task (not in the maker's sheet), the pilot's 10-15 ms (S-E17) and B's 40 ms seat time. All need the leg rig.
- **New from the P92S guide: its error is 1 to 2.5 % of full scale over temperature,** up to 15 bar on a 600 bar unit. That is more than my 8 and 10 bar thresholds. So each sensor is zeroed at every swing, and the trip looks at change over 0.2 s, not at absolute pressure. Tune both on the rig.

## 5. Load sharing and damping
- **Sharing off:** one foot 8 mm low goes light; 9 mm high passes 202 kN. With 10 mm random unevenness only six feet carry load, and the worst carries 234 kN (333 in 5 % of stances). If sharing fails, the machine stops.
- **Sharing on:** 1.7 Hz through the gait computer. After a foot sinks 30 mm in 0.1 s it goes light, then returns to within 20 % in 0.4 s. Gain margin is 2.75.
- **Leg yaw at 3.7 Hz:** pressure feedback gives a damping ratio of 0.35, but only with a loop delay of 15 ms or less. **It must run in the valve or a local node.** Linear model.

## 6. Accuracy, lean, uphill shift and feed
- **Margin error is 25 mm (1 sd) and 80 mm at 1 in 740.** The 0.05 m allowance covers two standard deviations. With 0.10 m the slope gait still keeps 0.22 m.
- **Uphill shift is monitored (SF04).** One channel finds the body position from joint angles and tilt, the other from the centre of the foot loads. Below 0.10 m measured, walking stops and the legs lock. The normal shift is only 20 mm higher and the error is 13 mm (1 sd), so average over a stride.

**Is a 21 deg lean trip too close to the normal 20?** With the present sensors, yes. The two frame units may drift apart by up to 1.6 deg. The body is therefore levelled on their mean, so only half the difference shows. A foot that sinks 50 mm tilts the body just 0.04 deg.

| Chance that a machine stops falsely within an hour, 25 deg rubble (Monte Carlo) | Smooth motion, 0.1 deg error | Rough motion, 0.3 deg error |
|---|---|---|
| Present units, 0.8 deg over temperature, no average / 0.5 s average | 6 / 2 % | **98 / 56 %** |
| **Chosen: drift corrected to 0.2 deg, 0.5 s average** | 0 % | 6 % |
| Second trip at 21.4 deg, no average, corrected | 0 % | 3 % |

- **Fix, built in:** a redundant Baumer GIM600R (up to 0.1 deg, stable over temperature, PL d in excerpts) beside each frame unit. It slowly corrects the drift; the SIKO unit follows fast motion. I allow 0.2 deg in total. The motion errors are assumptions: measure them on the first walk.
- **Why a second trip:** the body could turn at 1.4 deg/s if one side ran away. The average would react late, so 21.4 deg stops it at once.

| Hip at worst reach, bar (limit 332), leg lost | Astern | Start from square | Sideways |
|---|---|---|---|
| Trip as measured: 21.0 deg, 0.10 m | 310 | 315 | 309 |
| Present sensors: true 21.8 deg, 0.10 m / 0.074 m | 324 / **334** | 325 / **334** | 318 / 326 |
| Corrected: true 21.2 deg, 0.074 m | 323 | 324 | 316 |
| Second trip: true 21.6 deg, 0.074 m | 331 | 331 | 322 |

The lost-leg margin stays at 0.07 m or more. The 0.074 m is the trip less two standard deviations.

**Feed limiter, guaranteed delay 100 ms** from trip to arm valves shut. The calculated value is 86: sensor and filter 10, controller 20, output 1, pilot 15, seat 40. The trip is a 75 kN push at the hitch pin. From C's time simulation:

- **20 mm/s passes:** 133 kN of 141 (M2). With 120 ms, 20 % stiffer oil or 300 MPa rock it is 138, 134 and 135.
- **24 mm/s has no spare** (140; 142 to 146 with 20 % changes). **28 mm/s fails** (147), and so does a valve jammed open at 110 mm/s (330).
- **The feed is capped at 20 mm/s** (CR-E7), with a second trip at 24 mm/s from the arm joint encoders. PL d is enough for that trip because B adds a fixed flow device in cutting mode. D accepts PL d only if that device makes a faster feed impossible.

## 7. Hardware
| Item | Choice | Number | Environment (excerpts) |
|---|---|---|---|
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 4 leg-pair, 1 main | IP67/IP6K9K, -40 to 85 C (read at source) |
| PL e supervisor | HIMA HIMatrix F35, PL e, Category 4 | 4, two per channel | Sealed, heated, sprung box; ratings TO VERIFY |
| Gait computer | dSPACE MicroAutoBox III, prototype only | 1 | Sealed heated box; IP rating TO VERIFY |
| Joint angles | SIKO WV58MR, two channels, PL d | 24 legs, 6 arm and waist | IP67, 500 m/s2 |
| Cylinder pressures | Danfoss DST P92S, PL d | 56 legs, 33 other | IP67, 500 g |
| Ankle and hitch load | Ankle: special dual-channel sensor, below. Hitch: Magtrol LE 600 class two-axis pin | 8 ankle, 2 hitch | TO VERIFY |
| Lean | SIKO IMS365R, corrected by Baumer GIM600R | 2 frame, 1 torso; 2 | IP67, 490 m/s2; IP69K |
| Footholds; people warning | Ouster OS0 lidar; Blaxtair camera; Advantech REX-52N computer | 4; 6; 1 | IP67 or better |
| Radio stop | Cattron Safe-E-Stop, SIL 3 | 1, five worn units | Receiver IP30, in sealed box |

- **Signals:** 369 rows, 248 inputs. Each leg-pair controller needs 31 analogue inputs, with one more pilot tap per leg for B (CR-B8): 24 read 4-20 mA directly, and 7 use a 250 ohm shunt on 0-32 V inputs. Whether those carry the safety rating is TO VERIFY.
- **Split of work:** the gait computer commands valves only. Each leg-pair controller commands SE2, WE2 and V1 of its two legs. Supervisor channel A holds the coil supply of SE1, WE1 and arm shut-off A; channel B holds SE2, WE2 and arm shut-off B.
- **Wiring:** a hose-and-cable loop at the waist with no slip ring, screened igus cable through the hollow kingpins, sealed M12 connectors. Test to ISO 13766, 7637-2 and 16750-2.
- **24 V load:** 93 A running, without cab climate. Stopped, legs locked: 485 W, 5.3 h on batteries.
- **Mass 499.6 kg of 500,** including 1.2 kg for the inclinometers (assumed). The main box was a 45 kg lump estimate; in aluminium I calculate 17 kg for shell and plate, plus a 21 kg allowance for contents. **Hardware cost is about GBP 323 k (estimate).**
- **Pilot-line pressure sensors:** the 16 in E-06 stay, because B has dropped its eight (B-SN-01 is now 56).

**What the ankle load sensor must do** (A's ankle is a ball, so there is no pin)

| Need | Value | Reason |
|---|---|---|
| Range / overload without damage | 0-450 / 600 kN | Worst case above 391 kN; proof load 209, walking 259 |
| Error at low load (0-50 kN), zeroed in each swing | 6 kN | Steering keeps 30 kN on every foot; the lift rule needs 20 |
| Error at landing and full load | 5 % of reading | Proof load is 1.1 times the coming load |
| Response / noise | 3 ms / 2 kN | SF02 must see a 9 kN change in 17 ms |
| Side load at the same time | 0.47 of vertical | Correct for it and for foot tilt with the joint angles |
| Channels | 2, separate bridges and amplifiers, 300 years each | SF01 to SF03 at PL e |

A's draft puts a load ring under the ball socket, rated 500 kN with 2.5 kN error (A's assumption). That fits the range and error. Overload, response, two channels, sealing and the cable across the ball are open.

## 8. Safety functions
The method, reliability classes and coverage values were read in IFA Report 2/2017e (S-E9). My failure-rate formula matches eleven of its worked examples, 1 to 16 % on the safe side (one 40 %). Categories and controller allowances are my assumptions. The lost-leg margin is not credited anywhere (D).

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF01 Lift permission** | e | **e by numbers** | 8.5e-8 |
| **SF02 Load holding,** hip and knee ports | e | **e by numbers** | 8.1e-8 |
| **SF03 Landing proof** | e | **e by numbers** | 7.1e-8 |
| **EX4 Feed limiter** | e | **e by numbers** | 8.8e-8 |
| SF04 lean; uphill shift | d | d | 3.0e-7; 6.6e-7 |
| SF05 start; SF12 slope; SF08 cutter; SF10 slew | d | d | 3.0 to 3.7e-7 |
| SF06 emergency stop: legs; engine | d | d | 6.6e-7; 7.1e-7 |
| SF07 operator; SF11 slip | d | d | 7.1e-7; 5.5e-7 |
| SF09 empty zone, met by key EX2 and radio stop EX3 | d | d | 3.7e-7; 3.2e-7 |
| EX1 maintenance key; feed-speed trip; EX5 uncrewed mode | d | d | 2.9; 7.1; 7.1e-7 |
| SF16 Foot cameras | c | c | 2.6e-6 |

**Architecture for PL e (Category 4, two channels, all coverage 99 %)**

- **Supervisor:** channel A reads the ankle sensors and hitch channel 1. Channel B reads the hip bore pressures and hitch channel 2. Each channel can lock the legs or stop the feed alone. I count 1e-8 per hour for each unit used (assumed). Each channel needs 12 analogue inputs and 13 outputs, so it takes two units.
- **SF01 and SF03:** the leg to lift reads near zero and the other seven read 20 kN or more, so no joint angles are needed. Two pilots in series are each proved every step.
- **SF02:** B's two holding stages give 57 and 60 years and 4.6e-8 without a controller; my copy of the formula agrees. Adding my sensors and units gives 38 and 57 years and **8.1e-8**. A sudden change of foot load on a stance leg drops SE1 (channel A) and SE2 (channel B). On power loss both spring shut with no controller. Yaw ports do not show in the foot load, so sideways hold stays with the leg-pair controllers at PL d (D's ruling). No part that fails can open both yaw stages on one side of the machine.
- **Limiter:** wrist and tilt-link pins, two axes, two separate channels, zeroed with the drum free. Channel A shuts the arm holding valves. Channel B shuts the arm supply and return: a new valve pair (CR-E12, B: 39 ms). Both are tested at every cut start.

**How thin it is**

| Change | SF01 | SF02 | SF03 | Limiter |
|---|---|---|---|---|
| Base; load sensors 100 years a channel | e, 8.5e-8 | e, 8.1e-8 | e, 7.1e-8 | e, 8.8e-8 |
| **Load sensors 300 years (purchase requirement)** | e, 6.8e-8 | e, 7.1e-8 | e, 6.2e-8 | e, 4.7e-8 |
| All parts 20 % worse, load sensors 100 / 300 years | e, 9.8 / 7.3e-8 | e, 9.9 / 8.5e-8 | e, 7.9 / 6.7e-8 | **d, 1.1e-7** / e, 5.0e-8 |
| Coverage 95 %, or common cause 5 % | **d** | **d** | **d** | **d** |
| Valves one hydraulic class worse | e | **d, 1.2e-7** | e | **d, 1.0e-7** |

**Evidence still needed before anyone claims PL e**

1. F35 failure rate, reaction time, vibration rating, and an output that can switch 2.5 A.
2. Danfoss's reliability class for the 4CK300 (600 years needed), and the 40 ms seat time on the leg rig.
3. Hitch pins and ankle sensors: channel reliability, size, range, two axes. PL e for the pins is a search excerpt; **for the ankle sensor there is no product yet.**
4. Proof that the step tests find 99 % of faults, and that 2 % common cause holds when both stages share the same oil.
5. An assessor's agreement, including prefill valves, RV5 and cylinders, which have no second stage.

**Can one part release two neighbouring legs?** I reviewed twelve shared parts on paper (`calc_safety_results.json`). None does so by itself.

- **Controller, encoder bus, valve bus or 24 V feed:** serves one diagonal pair. The legs lock; if both drop, 0.12 m is left at the trip.
- **Gait computer:** can disturb the spools of every loaded leg at once. SF02 must then shut the holding valves in 86 ms.
- **One supervisor channel, pilot supply or drain:** affects one holding stage only, or shuts the valves. B now has two drains per leg.
- **Dirty oil, still open:** 1.3e-8 per hour by D's method (was 1.2e-7), but both stages share the oil.

## 9. Driver
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover, and Uncrewed trial. One key-held mode at a time; the arm cannot move while walking, and legs cannot move while cutting.
- **Walk:** the left stick gives direction and speed, the right stick turn rate, with an enable held on both. The machine places all eight feet. The driver confirms each foothold set above 10 deg or at a step.
- **Cut:** left stick slew and reach, right stick height and rake. Feed is automatic, at most 20 mm/s, to a force limit. The arm cannot pull back under power while the hitch pins read a load (C).
- **Display:** plan view with feet, loads, live support margin and "margin if a leg fails"; lean and slope limit; foothold map; drum position (asked for by D). Alarms are red (stops itself), amber (act now) and white.
- **Uncrewed trial mode:** until D's three conditions are met, walking is blocked above 10 deg with anyone on board. The trial leader's key locks the empty cab from outside and frees a pendant with a held three-position enable. Letting go, pressing stop or losing the link locks the legs. All safety functions stay on; cutting is disabled.

## 10. Development and tests
1. **Safety plan** with an assessor from the start, then machine simulation and controllers in the loop, with faults injected for every row of the signal list.
2. **One-leg bench:** valve closing times, load kept, vent test, yaw damping, ankle sensor.
3. **Tethered trials** with no driver: level and 10 deg, then 25 deg and leg-lost cases. Then fenced quarry trials and acceptance.
4. **Staffing (estimate): 50 person-years, range 40-69,** about GBP 5.9 M at GBP 120 k a year.

## 11. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| R03, R25 standing margin; R08 power loss mid-step | 1.59 m | 0.30 | Pass |
| R09 one more leg lost; one controller lost; normal / at the trip | 0.18 / 0.12 m | 0 | Pass |
| Cylinder pressure, walking, normal and at the trip | 266 bar | 320 | Pass |
| Hip pressure after a leg loss: at the trip / with hidden sensor errors | 315 / 331 bar | 332 | Pass, 0.3 % spare in the worst case |
| Leg yaw angle | 34.9 deg | 35 | Pass, nothing spare |
| Seven-leg walk, 25 deg | 365 bar | 320 | **Fail:** limited to 10 deg (274 bar) |
| Reaction, fault to shut; feed limiter at 20 mm/s | 86 ms; 133 kN | 100; 141 | Pass on unproven times and C's model |
| SF01, SF02 (hip, knee), SF03, feed limiter | e | e | Pass by numbers only |
| Sideways hold; feed-speed trip | d | d | Pass; the second depends on B's flow device |
| Mass | 499.6 kg | 500 | Pass, nothing spare |

**20 % changes (25 deg ahead, lost-leg margin 0.27 m):** slope 30 deg gives 0.05; centre of mass 20 % higher 0.10; inertia 20 % higher 0.24; no uphill shift 0.15; **no shift and no levelling gives -0.01, a fail.** Component reliability 20 % lower drops SF16 to PL b.

## 12. Better if money allows
**Already used in this update:** PL e-class load sensors instead of PL c, four supervisor units instead of two, and precise inclinometers (about GBP 53 k more in all). Prices and masses below are rough estimates, not quotations.

| Part | What it improves | Cost, GBP | Mass |
|---|---|---|---|
| Second one-leg rig: 2 million valve cycles in dirty oil | Weakest PL e evidence: valve class, common cause | 1.5 M | None |
| Assessor and maker type tests from day one | Turns "by numbers" into a claim | 0.4 M | None |
| Safety radar (Inxpect 200, SICK safeRS3) | Rated people detection; mobile use TO VERIFY | 60 k | 12 kg, over |
| Lithium batteries, not lead | Frees mass for the radar; cold start TO VERIFY | 8 k | about -40 kg |

## 13. Change requests
CR-E1 to E9, E11, E12, E14, D5 and D8 are approved or built in. Open:

- **CR-E10 (B):** confirm engine cold start on two 180 Ah batteries.
- **CR-E15 (A), new:** place the ankle load sensor (needs in section 7); check the leg at 373 kN after a leg loss.
- **CR-E16 (F), new:** count 33 transmitters in E-06. **CR-E13 (D):** set EX4 to PL e in `safety_functions.csv`.

## 14. TO VERIFY
- **HY-TTC 580 system manual:** 5 ms task, PFHd, safety rating of the shunt inputs.
- **SIKO WV58MR and IMS365R:** encoder MTTFd, IMS365R certificate (site refused automated access).
- **CMA200:** protection rating, message rate, damping mode, bus loss. **P92S:** low-range order codes. **GIM600R:** error over temperature, mass. **HIMatrix F35, load sensors:** see section 8. **ISO 13849-1:2023** itself was not read.
- **Assumed:** cable mass; electrics box size; oil 1.2 GPa; soil 50 and 20 MPa; error sizes in `calc.py`.
