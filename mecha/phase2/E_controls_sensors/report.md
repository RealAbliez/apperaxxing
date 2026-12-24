# Package E: controls and sensors
Design freeze: params P2-0.6, INTERFACES P2-1.5. Run `gait_check.py` (about 60 s), `calc.py` (3 s), `feed_check.py` (18 s) and `calc_safety.py` (1 s, writes `signal_list.csv` and `bom.yaml`). Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware, valve or controller has been tested.** Required levels are from package D.

## 1. Decision summary
- **Every released manoeuvre passes, also at the 22 deg lean trip.** Highest pressures are 268 of 320 bar walking and 329 of 332 after a leg loss. The astern case that gave 339 now gives 328. The lowest margins are 1.56 m standing and 0.09 m with one more leg lost.
- **One gait changed.** With the 0.12 m uphill shift, walking along a 0.5 m step broke the 35 deg yaw limit (35.4). Its body shift is now 0.51 m instead of 0.55, which gives 34.6.
- **The uphill-shift trip rises from 0.08 to 0.10 m,** because astern needs at least 0.09 m to stay at 332 bar.
- **The feed limiter reaches PL e by numbers** (8.8e-8 per hour). It needs a second arm shut-off from B and C, and pin data.
- **SF02 (load holding) reaches PL e by numbers** (8.1e-8) with B's two series valves and my PL e controllers. SF01 and SF03 do too. The yaw ports, which hold a leg sideways, stay at PL d. **None may be claimed yet:** key figures are assumed, and no assessor has seen them.
- **Two HIMatrix units are not enough; four are fitted.** Each channel needs 12 analogue inputs and 13 outputs. One unit has 8 of each.
- **Mass is 498 kg of 500.** It fits only because the main electrics box is now aluminium.

## 2. Walking logic
"Standing" must be at least 0.30 m; "lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Pressures are hip / knee / yaw. Walking is at 1.3 times load with 0.47 horizontal (limit 320 bar), the worse of normal and trip. "Leg lost" includes the 0.05 g push (limit 332, the lowest opening of B's hip reliefs) and is shown twice: hip at worst reach, scaled from W4 by foot load, in normal walking and **at the trip** (22 deg lean, shift down to 0.10 m).

| Manoeuvre and rule | Standing / lost, m | At the trip, m | Walking, bar | Leg lost / at the trip, bar |
|---|---|---|---|---|
| Level, diagonal pairs, stride 1.0 | 2.39 / 0.74 | cannot reach 22 deg | 130 / 120 / 181 | 220 / - |
| 10 deg any direction, pairs, stride 1.0 | 2.14 / 0.57 | cannot reach 22 deg | 156 / 141 / 196 | 256 / - |
| 25 deg ahead, L4 L3 L2 L1 R4 R3 R2 R1, stride 1.0 | 1.79 / 0.27 | 1.71 / 0.18 | 194 / 199 / 256 | 298 / 313 |
| 25 deg astern, order reversed, stride 1.0 | 1.68 / 0.18 | 1.59 / 0.09 | 193 / 199 / 256 | 306 / 328 |
| 25 deg sideways, L1 L2 R3 R4 L4 L3 R2 R1, stride 0.5, shift 0.15 | 1.68 / 0.25 | 1.56 / 0.13 | 189 / 218 / 249 | 298 / 321 |
| 25 deg turn on the spot, 6 deg per cycle | 1.76 / 0.29 | 1.68 / 0.20 | 183 / 204 / 239 | 284 / 301 |
| 25 deg curve, 3 deg per cycle, stride 0.6 | 1.79 / 0.22 | 1.70 / 0.13 | 192 / 202 / 253 | 305 / 321 |
| 25 deg start from square, stride 0.8 | 1.72 / 0.18 | 1.64 / 0.09 | 192 / 186 / 253 | 310 / 329 |
| Toe of slope, nose uphill, within 15 deg | 1.98 / 0.44 | 1.89 / 0.36 | 178 / 167 / 216 | 254 / 267 |
| Crest, within 15 deg | 1.81 / 0.34 | 1.73 / 0.26 | 183 / 176 / 241 | 269 / 281 |
| Along a toe or crest, stride 0.8 | 2.24 / 0.51 | 2.16 / 0.44 | 182 / 172 / 242 | 274 / 288 |
| 0.5 m step, level, body still while legs cross | 2.66 / 0.92 | cannot reach 22 deg | 168 / 166 / 224 | 209 / - |
| 0.5 m step on 25 deg, same | 1.76 / 0.33 | 1.71 / 0.29 | 206 / 234 / 259 | 282 / 289 |
| Along a 0.5 m step, 25 deg, body shift 0.51 | 1.81 / 0.24 | 1.73 / 0.16 | 216 / 258 / 268 | 304 / 320 |
| **Seven legs, 25 deg, equal / steered loads** | 0.44 / -0.65 | - | **392 / 365 (yaw), fails** | second loss tips |
| Seven legs, 10 deg, steered | 1.00 / -0.23 | - | 208 / 195 / 274 | second loss tips |

- **Losing a controller (two diagonal legs)** gives the same margins as losing one leg, and at most the same loads.
- **Pressures in the actual pose** after a leg loss are lower: 257 bar at most.
- **Foot loads:** 253 kN walking, or 261 at the trip with equal sharing (W1 259); 361 kN after a leg loss and 383 kN at the trip. A should note that the trip figures are 1 % above W1 and W4 (379.6).
- **Slope rule:** the body leans 0.12 m uphill on every slope gait. All leg yaw angles and cylinder lengths stay inside the limits in `loads.json`.
- **Locked out:** diagonal pairs above 10 deg (347 bar), astern or sideways in the ahead order (-0.05 and -0.02 m), walking on seven legs above 10 deg (CR-E9: lock and recover), and walking continuously over a step on 25 deg.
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

| Gait at required speed | Time left after swing | Seat test 0.27 s | Full test 0.44 s |
|---|---|---|---|
| Level, stride 0.8 | 0.30 s | Fits | No (0.22 m/s if done) |
| Level, stride 1.0 | 0.53 s | Fits | **Fits** (0.269 m/s) |
| 25 deg, stride 0.8 | 0.25 s | No | No (0.086 m/s) |
| 25 deg, stride 1.0 | 0.44 s | Fits | **Just fits** (0.100 m/s), no time spare |

The level swing of 0.80 s is from params; the slope value is scaled from B.

## 4. Reaction time
| Path | Fault to valves shut | Load kept at 10 / 16.3 MN/m foot stiffness |
|---|---|---|
| **Pressure wired to the leg's safety controller, 5 ms task (chosen)** | **86 ms** (97 with valves 20 % slower) | 76 / 61 % |
| Pressure by CAN, central controller | 127 ms | 64 / 42 % |

- **Diagonal wiring does not slow this.** The longest run is 6.2 m from controller to leg bank, and the signal lag is under a microsecond. Pilots are released by switching off, so the 0.3 V cable drop does not matter.
- **The supervisor now acts in the same time:** it compares each stance leg's foot load every cycle. I allow it 10 ms; the excerpt gives a 3 ms basic cycle.
- **Unproven:** the 5 ms task (not in the maker's sheet), the pilot's 10-15 ms (S-E17) and B's 40 ms seat time. All need the leg rig.
- **New from the P92S guide: its error is 1 to 2.5 % of full scale over temperature,** up to 15 bar on a 600 bar unit. That is more than my 8 and 10 bar thresholds. So each sensor is zeroed at every swing, and the trip looks at change over 0.2 s, not at absolute pressure. Tune both on the rig.

## 5. Load sharing and damping
- **Sharing off:** one foot 8 mm low goes light; 9 mm high passes 202 kN. With 10 mm random unevenness only six feet carry load, and the worst carries 234 kN (333 in 5 % of stances). If sharing fails, the machine stops.
- **Sharing on:** 1.7 Hz through the gait computer. After a foot sinks 30 mm in 0.1 s it goes light, then returns to within 20 % in 0.4 s. Gain margin is 2.75.
- **One sensor at its worst error (15 bar):** 9.3 kN real load error, 10 % of the mean. The weight-sum alarm (29 kN) misses it; the twin hip bores catch it after zeroing.
- **Leg yaw at 3.7 Hz:** pressure feedback gives a damping ratio of 0.35, but only with a loop delay of 15 ms or less. **It must run in the valve or a local node.** Linear model.

## 6. Accuracy, lean, uphill shift and feed
- **Margin error is 25 mm (1 sd) and 80 mm at 1 in 740.** The 0.05 m allowance covers two standard deviations. With 0.10 m the slope gait still keeps 0.22 m.
- **Lean limit 22 deg to gravity,** 2 deg above normal, against a sensor error of 0.8 deg over temperature.
- **Uphill shift is monitored (SF04).** One channel finds the body position from joint angles and tilt, the other from the centre of the foot loads. Below 0.10 m measured, walking stops and the legs lock.

| Hip pressure, astern, leg lost at 22 deg lean | No shift | 0.08 m | 0.10 m (trip) | 0.12 m (normal) |
|---|---|---|---|---|
| Worst reach, bar (limit 332) | 367 | 336 | 328 | 320 |

- **Small gap left:** at the trip a sensor error of two standard deviations could hide a true shift of 0.074 m, which gives 338 bar at worst reach (about 240 in the pose). That needs the lean limit, the shift limit, the sensor error and a lost leg together.
- **False stops are possible,** because the trip sits only 20 mm below the normal shift and the error is 13 mm (1 sd). Average over a stride, and tune on the rig.

**Feed limiter, guaranteed delay 100 ms** from trip to arm valves shut. The calculated value is 86: sensor and filter 10, controller 20, output 1, pilot 15, seat 40. The trip is a 75 kN push at the hitch pin. I ran C's current time simulation:

| Hard inclusion or void | Peak at hitch, limit M2 = 141 kN |
|---|---|
| 20 mm/s, 100 ms | 133 kN, passes |
| 20 mm/s; 120 ms, or oil 20 % stiffer, or 300 MPa rock | 138; 134; 135 kN, pass |
| 24 mm/s, 100 ms | 140 kN, no spare; fails with 20 % changes (146; 142) |
| 28 mm/s, 100 ms | 147 kN, **fails** |
| 110 mm/s, valve jammed open at 130 l/min | 330 kN, **fails** |

- **The feed is capped at 20 mm/s** (CR-E7), with a second trip at 24 mm/s from the arm joint encoders. That trip is PL d. It matters only if a feed valve jams open first, so I propose that PL d is enough; D must confirm.

## 7. Hardware
| Item | Choice | Number | Environment (excerpts) |
|---|---|---|---|
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 4 leg-pair, 1 main | IP67/IP6K9K, -40 to 85 C (read at source) |
| PL e supervisor | HIMA HIMatrix F35, PL e, Category 4 | 4, two per channel | Sealed, heated, sprung box; ratings TO VERIFY |
| Gait computer | dSPACE MicroAutoBox III, prototype only | 1 | Sealed heated box; IP rating TO VERIFY |
| Perception computer | Advantech REX-52N | 1 | IP67, -40 to 75 C |
| Joint angles | SIKO WV58MR, two channels, PL d | 24 legs, 6 arm and waist | IP67, 500 m/s2 |
| Cylinder pressures | Danfoss DST P92S, PL d, instead of B's HDA type | 56 legs, 33 other | IP67, 500 g |
| Ankle and hitch load | Magtrol LE 600 class pin, dual channel, PL e, made to order | 8 ankle, 2 hitch (two-axis) | TO VERIFY |
| Lean | SIKO IMS365R | 2 frame, 1 torso | IP67, 490 m/s2 |
| Footholds | Ouster OS0 lidar | 4 | IP68/IP69K |
| People warning | Blaxtair camera | 6 | IP69K, -20 to 70 C |
| Radio stop | Cattron Safe-E-Stop, SIL 3 | 1, five worn units | Receiver IP30, in sealed box |

- **Signals:** 367 rows, 246 inputs. Each leg-pair controller needs 31 analogue inputs, with one more pilot tap per leg for B (CR-B8): 24 read 4-20 mA directly, and 7 use a 250 ohm shunt on 0-32 V inputs. Whether those carry the safety rating is TO VERIFY.
- **Split of work:** the gait computer commands valves only. Each leg-pair controller commands SE2, WE2 and V1 of its two legs. Supervisor channel A holds the coil supply of SE1, WE1 and arm shut-off A; channel B holds SE2, WE2 and arm shut-off B.
- **Networks:** CANopen Safety at 500 kbit/s. Encoder and valve buses follow the diagonal pairs, at 26 % and 54 %. Two backbones run at 54 % each.
- **Wiring:** a hose-and-cable loop at the waist (+/-40 deg) with no slip ring; screened igus CF9 or CF77 cable through the hollow kingpins; sealed M12 connectors. Test to ISO 13766, 7637-2 and 16750-2.
- **24 V load:** 93 A running, without cab climate. Stopped, legs locked: 485 W, 5.3 h on batteries.
- **Mass 498 kg of 500.** This update adds 7 kg: two supervisor units, a larger tray, eight pilot sensors and cable. The main box was a 45 kg lump estimate. In aluminium I calculate 17 kg for shell and plate, plus a 21 kg allowance for contents. **Hardware cost is about GBP 309 k (estimate).**

## 8. Safety functions
The method, reliability classes and coverage values were read in IFA Report 2/2017e (S-E9). My failure-rate formula matches eleven of its worked examples, 1 to 16 % on the safe side (one 40 %). Categories and controller allowances are my assumptions. The lost-leg margin is not credited anywhere (D).

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF01 Lift permission** | e | **e by numbers** | 8.5e-8 |
| **SF02 Load holding,** hip and knee ports (yaw ports: d) | e | **e by numbers** | 8.1e-8 |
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

- **Supervisor:** channel A reads the ankle pins and hitch channel 1. Channel B reads the hip bore pressures and hitch channel 2. Each channel can lock the legs or stop the feed alone. I count 1e-8 per hour for each unit used (assumed).
- **SF01 and SF03:** the leg to lift reads near zero and the other seven read 20 kN or more, so no joint angles are needed. Two pilots in series are each proved every step.
- **SF02:** B's two holding stages give 57 and 60 years and 4.6e-8 without a controller; my copy of the formula agrees. Adding my sensors and units gives 38 and 57 years and **8.1e-8**. A sudden change of foot load on a stance leg drops SE1 (channel A) and SE2 (channel B). On power loss both spring shut with no controller. Yaw ports do not show in the foot load, so sideways hold stays with the leg-pair controllers at PL d.
- **Limiter:** wrist and tilt-link pins, two axes, two separate channels, zeroed with the drum free. Channel A shuts the arm holding valves. Channel B shuts the arm supply and return: **a new valve pair, CR-E12.** Both are tested at every cut start.

**How thin it is**

| Change | SF01 | SF02 | SF03 | Limiter |
|---|---|---|---|---|
| Base; load pins 100 years a channel | e, 8.5e-8 | e, 8.1e-8 | e, 7.1e-8 | e, 8.8e-8 |
| **Load pins 300 years (now a purchase requirement)** | e, 6.8e-8 | e, 7.1e-8 | e, 6.2e-8 | e, 4.7e-8 |
| All parts 20 % worse, pins 100 / 300 years | e, 9.8 / 7.3e-8 | e, 9.9 / 8.5e-8 | e, 7.9 / 6.7e-8 | **d, 1.1e-7** / e, 5.0e-8 |
| Coverage 95 %, or common cause 5 % | **d** | **d** | **d** | **d** |
| Valves one hydraulic class worse | e | **d, 1.2e-7** | e | **d, 1.0e-7** |
| PL d controllers instead of the supervisor | **d** | **d** | **d** | **d** |

**Evidence still needed before anyone claims PL e**

1. F35 failure rate, reaction time, vibration rating, and an output that can switch 2.5 A.
2. Danfoss's reliability class for the 4CK300 (600 years needed), and the 40 ms seat time on the leg rig.
3. Load pins: channel reliability, size, range and a two-axis version. The PL e claim is a search excerpt.
4. Proof that the step tests find 99 % of faults, and that 2 % common cause holds when both stages share the same oil.
5. An assessor's agreement, including prefill valves, RV5 and cylinders, which have no second stage.

**Can one part release two neighbouring legs?** I reviewed twelve shared parts on paper (`calc_safety_results.json`). None does so by itself.

| Part | Serves | If it fails |
|---|---|---|
| Safety controller, encoder bus, valve bus, 24 V feed and return | One diagonal pair (changed) | Legs lock; if both drop, 0.18 m is left |
| Leg trunk and connector | One leg | SE1/WE1 and SE2/WE2 run in separate cables |
| Main controller; one supervisor channel; pilot supply | All eight | Cannot open a leg alone; loss shuts the valves |
| Gait computer | All eight spools | **Can disturb every loaded leg at once.** SF02 must shut the holding valves in 86 ms |
| Prefill accumulator | Two neighbours | Loaded bores hold those valves shut; prove on the rig |
| Pilot drain | One diagonal pair (SE2, WE2); all eight (SE1, WE1) | **Closed by B:** a blocked drain disables one stage, the other holds, the vent test finds it |
| **Dirty oil** | All eight | **Open:** 1.3e-8 per h by D's method (was 1.2e-7), but both stages share the oil |

## 9. Driver
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover, and Uncrewed trial. One key-held mode at a time; the arm cannot move while walking, and legs cannot move while cutting.
- **Walk:** the left stick gives direction and speed, the right stick turn rate, with an enable held on both. The machine places all eight feet. The driver confirms each foothold set above 10 deg or at a step.
- **Cut:** left stick slew and reach, right stick height and rake. Feed is automatic, at most 20 mm/s, to a force limit. The arm cannot pull back under power while the hitch pins read a load (C).
- **Display:** plan view with feet, loads, live support margin and "margin if a leg fails"; lean and slope limit; foothold map; drum position (asked for by D). Alarms are red (stops itself), amber (act now) and white.
- **Degraded:** one lidar or camera lost, driver confirms from remaining views. Sharing, one inertial unit or one leg sensor lost: finish the step, then stop. Sharp braking is limited to 0.05 g.
- **Uncrewed trial mode (test programme only).** Until D's three conditions are met, walking is blocked above 10 deg with anyone on board. The trial leader's key locks the empty cab from outside and frees a pendant, on a 40 m cable or by radio. The mode needs an empty seat, a locked cab, a closed fence and a held three-position enable. Letting go, pressing stop or losing the link locks the legs. Gait rules and all safety functions stay as they are, and cutting is disabled. The machine is tethered in the first trials. Removing the 10 deg block takes a signed parameter change.

## 10. Development and tests
1. **Safety plan and specification,** with an assessor from the start; code to ISO 13849-1 rules on the safety controllers.
2. **Machine simulation,** then controllers in the loop with injected faults for every row of the signal list.
3. **One-leg bench:** valve closing times, load kept, vent test, yaw damping, 0.1 million steps.
4. **Tethered trials** with no driver: level and 10 deg, then 25 deg and leg-lost cases. Then fenced quarry trials and acceptance.
5. **Staffing (estimate): 50 person-years, range 40-69,** about GBP 5.9 M at GBP 120 k a year.

## 11. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| R03, R25 standing margin; R08 power loss mid-step | 1.56 m | 0.30 | Pass |
| R09 one more leg lost; one controller lost; normal / at the trip | 0.18 / 0.09 m | 0 | Pass |
| Cylinder pressure, walking, normal and at the trip | 268 bar | 320 | Pass |
| Hip pressure after a leg loss, at the trip, any manoeuvre | 329 bar | 332 | Pass, 1 % spare |
| Leg yaw angle | 34.9 deg | 35 | Pass, nothing spare |
| Seven-leg walk, 25 deg | 365 bar | 320 | **Fail:** limited to 10 deg (274 bar) |
| No levelling at all, 25 deg, leg lost | 334 bar | 332 | **Fail:** the 22 deg trip prevents it |
| Reaction, fault to shut | 86 ms | 100 | Pass on unproven times |
| Feed limiter at 20 mm/s | 133 kN | 141 | Pass on C's model |
| SF01, SF02 (hip, knee), SF03, feed limiter | e | e | Pass by numbers only |
| SF02, yaw ports | d | e | **Short:** D to say if sideways hold needs PL e |
| Mass | 498 kg | 500 | Pass, 2 kg spare |

**20 % changes (25 deg ahead, lost-leg margin 0.27 m):** slope 30 deg gives 0.05; centre of mass 20 % higher 0.10; inertia 20 % higher 0.24; no uphill shift 0.15; **no shift and no levelling gives -0.01, a fail.** Component reliability 20 % lower drops SF16 to PL b.

## 12. Better if money allows
**Already used in this update:** PL e dual-channel load pins instead of PL c, and four supervisor units instead of two (about GBP 40 k more in all). Prices and masses below are rough estimates, not quotations.

| Part | What it improves | Cost, GBP | Mass |
|---|---|---|---|
| Second one-leg rig, for a life test of 2 million valve cycles in dirty oil | The weakest PL e evidence: valve class, common cause, seat time | 1.5 M | None |
| Assessor and maker type tests for F35, pins and valves, from day one | Turns "by numbers" into a claim | 0.4 M | None |
| Safety radar (Inxpect 200 or SICK safeRS3: PL d, 9 m in excerpts) | Rated people detection; mobile use TO VERIFY | 60 k | 12 kg: over budget |
| Lithium batteries in place of two 180 Ah lead ones | Frees mass for the radar; cold start and charging below 0 deg C TO VERIFY | 8 k | about -40 kg |
| Rail-rated controllers (Pilz PSSu-R, PL e) | Vibration and cold rating | 30 k | similar |

## 13. Change requests
CR-E1 to E9, E11 and D5 are approved or built in. Open:

- **CR-E10 (B):** confirm engine cold start on two 180 Ah batteries.
- **CR-E12 (B, C), new:** a second arm shut-off, on the supply and return of the arm section, spring-shut, in 55 ms or less. Without it the limiter is PL d. Its mass is not in my budget.
- **CR-E13 (D), new:** set EX4 to PL e in `safety_functions.csv`; confirm PL d for the feed-speed trip and for holding a leg sideways.
- **CR-E14 (lead), new:** record four supervisor units, not two, and the 0.10 m shift trip.

## 14. TO VERIFY
- **HY-TTC 580 system manual:** 5 ms task, PFHd, safety rating of the shunt inputs. The sheet confirms PL d and the input count only.
- **SIKO WV58MR and IMS365R:** encoder MTTFd, IMS365R certificate (site refused automated access).
- **CMA200:** protection rating, message rate, damping mode, behaviour on bus loss.
- **P92S:** order codes for the low ranges. **HIMatrix F35, load pins:** see section 8. **ISO 13849-1:2023** itself was not read.
- **Assumed:** cable mass; electrics box size; oil 1.2 GPa; soil 50 and 20 MPa; error sizes in `calc.py`.
