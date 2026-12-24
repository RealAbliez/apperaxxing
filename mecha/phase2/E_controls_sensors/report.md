# Package E: controls and sensors
Params P2-0.3. Run `gait_check.py` (24 s) first, then `calc.py` (3 s) and `calc_safety.py` (1 s, writes `signal_list.csv` and `bom.yaml`). Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware, multibody model, valve or controller has been tested, and no maker datasheet could be opened at source.** Required levels are from package D's risk graph.

## 1. Decision summary
- **Every released manoeuvre keeps its margin on 25 deg,** after a 0.05 m centre-of-mass error. The worst cases are 1.68 m standing and 0.19 m with one more leg lost. This needs the rules in section 2: the filed leg order fails when walking astern or sideways.
- **Three safety functions fall short of PL e: leg release inhibit, load holding and landing proof.** They reach PL d. No PL e mobile controller or valve set was found.
- **People detection has no performance level.** No suitable product was found, so the fenced zone, a trapped key and a radio stop carry this risk.
- **0.10 s is achievable on paper only with pressure sensors wired straight to a local safety controller:** 85 ms from fault to valves shut. Over CAN to a central controller it takes 126 ms. Package B's trigger, 5 mm of cylinder movement, takes 211 ms and must not be used.
- **A stride of 1.0 m is needed.** At 0.8 m the full landing test does not fit the step time at the required speeds (CR-E1).
- **Leaning the body 0.10 m uphill removes the leg-loss pressure problem.** The worst survivor needs about 294 bar instead of 343 (CR-E2).
- **Load sharing is essential.** With locked joints, 10 mm of unevenness can lift a foot off the ground.

## 2. Walking logic
Feet move only in the order shown. "Lost" is the margin after one more leg fails, limit 0. "Standing" must be at least 0.30 m. Both include 0.05 g and the 0.05 m error.

| Manoeuvre | Rule | Standing / lost, m |
|---|---|---|
| Level, forward or back | Diagonal pairs, stride 0.8 / 1.0 | 2.50 / 0.83; 2.45 / 0.78 |
| Up to 10 deg, any direction | Pairs, stride 1.0, order reversed going back | 2.22 / 0.58 |
| 25 deg ahead | L4 L3 L2 L1 R4 R3 R2 R1, stride 1.0, body 0.10 m uphill | 1.78 / 0.27 |
| 25 deg astern | **Reversed order** | 1.75 / 0.24 |
| 25 deg sideways (left) | **L1 L2 R3 R4 L4 L3 R2 R1**, stride 0.5, 0.15 m uphill | 1.77 / 0.33 |
| Turn on the spot, 25 deg | L1 L2 L3 L4 R4 R3 R2 R1 (left), 6 deg per cycle | 1.84 / 0.35 |
| Curve, 25 deg | 3 deg per cycle, stride 0.6 | 1.78 / 0.27 |
| Level to 25 deg, and back | Within 15 deg of square, body 0.1 m up, **nose uphill at a toe** | 1.80 / 0.36 |
| 0.5 m step, level | Body still while all legs cross, stride 1.06 | 2.68 / 0.94 |
| 0.5 m step, 25 deg | Same, square to the step within 3 deg | 1.78 / 0.34 |
| Along a 0.5 m step, 25 deg | One row above, one below | 1.68 / 0.19 |

**Failures found and removed**
- The filed order gives -0.04 m astern and -0.05 m sideways after a leg loss.
- Walking continuously over a 0.5 m step on 25 deg breaks the yaw and knee travel, and the belly clears by only 0.06 m.
- Diagonal pairs on 25 deg keep only 0.07 m, so they are locked out above 10 deg.

**Inside other limits.** Foot loads stay within W1 and W4, with pressures up to 264 of 320 bar and 224 of 350 after a leg loss. Femur angle spans -24 to +23 deg (limit -25 to +31), and neighbours close by 19 deg at most (A's limit is 50). **Reach runs from 1.07 to 2.03 m, outside the interface range of 1.50-1.74** (CR-E3).

**State machine.** Each leg runs: loaded, unload, lift, swing, search down, seat test, proof load, share.

| Step | Must be true to go on | What stops it |
|---|---|---|
| Unload and lift | Margin now and after any further leg loss is positive; every other leg carries load; the last foot passed; own bores below 30 bar | Any "no": leg stays locked, all feet down |
| Swing | Body lean and other seven loads in band | Valves shut; foot runs on about 0.10 m |
| Search down | Contact within 0.15 m of the map height | Step refused, foot returns to its old place |
| Seat test, 0.27 s | Swing valves shut; both hip bores rise and hold | As above |
| Proof load, 0.17 s more | 1.1 x the highest load due in the coming stance; sinking under 5 mm/s and 50 mm in total (assumed limits) | Try 0.3 m away, then ask the driver |
| Body move | Mode, lean, slope and friction limits | Legs lock |

- **Mode changes** (level, slope, step, turn, cut, recover) happen only with eight proven feet, at rest.
- **Cutting stance:** eight feet proven, slew by the arm only, walking pilots dead. The lowest tipping factor is 3.00 at rated force (limit 1.5) and 1.95 at stall (1.1). With any leg lost it is 2.18, which confirms R29.
- **Recovery on seven legs, 25 deg:** 0.51 m margin with the body 0.3 m uphill. **A second leg loss would tip it (-0.62 m)**, and rough-ground loads give 375 bar against 320. Limit it to one slow walk to flatter ground, nobody nearby.

## 3. Landing test
- **Proof load works:** pushing one foot down against the others can put 1.8 to 2 times its coming load on it at every landing, while all other feet keep 20 kN.
- **The test must also prove the holding valves.** A pressure that holds proves either the holding valve or the spool, not which. So the valve side is briefly vented (58 ms) while the bore pressure is watched. Without this step, load holding drops to PL c.

| Gait at required speed | Time left after swing | Seat test 0.27 s | Full test 0.44 s |
|---|---|---|---|
| Level, stride 0.8 | 0.30 s | Fits | No (0.22 m/s if done) |
| Level, stride 1.0 | 0.48 s | Fits | **Fits** (0.257 m/s) |
| 25 deg, stride 0.8 | 0.25 s | No | No (0.086 m/s) |
| 25 deg, stride 1.0 | 0.44 s | Fits | **Just fits** (0.100 m/s), no time spare |

Swing times come from B's speed limits; the 1.0 m slope value is scaled, not calculated by B.

## 4. Reaction time
| Path | Fault to valves shut | Load kept at 10 / 14.8 MN/m foot stiffness |
|---|---|---|
| **Pressure wired to corner controller, 5 ms task (chosen)** | **85 ms** (96 with valves 20 % slower) | 76 / 65 % |
| Same, 10 ms task, pilot 30 ms as B assumed | 110 ms | 69 / 55 % |
| Pressure by CAN, central controller | 126 ms | 65 / 48 % |
| 5 mm cylinder movement | 211 ms | 41 / 12 % |

- **Budget:** pressure falls 10 bar below expected in 16 ms, then sensor 3, controller 10 (two 5 ms cycles), output 1, pilot 15 and seat 40 ms.
- **Unproven:** the pilot's 10-15 ms is a search excerpt (S-E17). The 40 ms seat time is B's estimate. Both need the leg rig. The coils must switch without freewheel diodes, or the pilot slows.
- **Load kept is lower than B says.** My calculated leg stiffness is 14.8 MN/m on a hard floor, against B's 10. That gives 65 %, in line with D's 57-74 %.
- **False trips:** 10 bar must be compared with the pressure expected for the pose. The band has to be tuned on the rig.

## 5. Load sharing and damping
- **Sharing off:** one foot 9 mm low goes light; 10 mm high passes 202 kN. With 10 mm random unevenness, only six feet typically carry load and the worst carries 224 kN (318 in 5 % of stances). The machine must therefore stop, not walk, if sharing fails.
- **Sharing on:** the loop runs at 1.7 Hz through the gait computer. After a foot sinks 30 mm in 0.1 s it goes light, then returns to within 20 % in 0.4 s. The gain can rise 2.75 times before it oscillates, with leg stiffness varied by +/-50 %.
- **One sensor off by 5 % of reading:** 1.3 kN load error. **By 5 % of a 500 bar span:** 12.7 kN (14 % of mean). The weight-sum check (26 kN alarm) misses this, but the twin hip bores then differ by 25 bar, and the 8 bar comparison catches it.
- **Leg yaw at 3.7 Hz:** a position loop alone is almost undamped (0.01). Pressure feedback gives a damping ratio of 0.35 at useful gain, but only if the loop delay is 15 ms or less. At 35 ms it fails. **So yaw damping must run in the valve or corner node, not in the gait computer.** This is a linear model.

## 6. Centre of mass, lean and accuracy
- **Margin error is 25 mm (1 sd) and 79 mm at 1 in 740,** from joint angles, tilt, the weighed mass model, fluids and 100 kg of mud per leg. The 0.05 m allowance therefore covers two standard deviations. With 0.10 m, the slope gait still keeps 0.22 m.
- **500 kg of rock left on the rake arm** moves the centre of mass 35 mm. An independent check from the eight foot loads is good to about 42 mm per reading.
- **Lean limit.** D allows 0.4 deg between normal and trip on 25 deg. The inertial units are good to 0.3 deg at 25 deg C and 0.8 over temperature, so that window would trip constantly. With the 0.10 m uphill shift, even no levelling at all keeps 0.12 m and about 326 bar, so a **22 deg limit** is possible. D and B should confirm.

## 7. Hardware
| Item | Choice | Number | Environment (excerpts) |
|---|---|---|---|
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 4 corner, 1 main | IP67/IP6K9K, -40 to 85 C |
| Gait computer | dSPACE MicroAutoBox III, prototype only | 1 | Sealed heated box; IP rating TO VERIFY |
| Perception computer | Advantech REX-52N | 1 | IP67, -40 to 75 C |
| Joint angles | SIKO WV58MR, two channels, PL d | 24 legs, 6 arm and waist | IP67, 500 m/s2 |
| Cylinder pressures | Danfoss DST P92S, PL d, instead of B's HDA type | 56 legs, 33 other | IP67, 500 g |
| Ankle load | BROSA 0201 pin, two outputs | 8, plus 1 at the hitch | IP67, IP69 option |
| Lean | SIKO IMS365R | 2 frame, 1 torso | IP67, 490 m/s2 |
| Footholds | Ouster OS0 lidar | 4 | IP68/IP69K |
| People warning | Blaxtair camera | 6 | IP69K, -20 to 70 C |
| Radio stop | Cattron Safe-E-Stop, SIL 3 | 1, five worn units | Receiver IP30, in sealed box |

- **Signals:** 311 rows, 216 inputs. Methane is not measured (no coal).
- **Split of work:** the gait computer commands valves only. The corner controllers hold SE2, WE2 and V1. The main controller holds, by relay, the coil supply of the gait computer's pilots SE1 and WE1. It reads the ankle pins by its own wires.
- **Networks:** CANopen Safety at 500 kbit/s. Corner buses load to 26 % and valve buses to 54 %. A single backbone would reach 98 %, so there are two at 54 %.
- **Computing load:** about 34 000 operations per margin check, or 1.7 ms of a 20 ms task if the controller runs 20 million a second (assumed).
- **Wiring:** a hose-and-cable loop at the waist (+/-40 deg) with no slip ring; screened igus CF9 or CF77 cable through the hollow kingpins; sealed M12 connectors. Screens are bonded at both ends, and pilot coils are wired apart from sensors. Test to ISO 13766, 7637-2 and 16750-2.
- **24 V load:** 90 A running, without cab climate. Stopped with legs locked: 405 W, about 8 h on the batteries.
- **Mass 495 kg of 500.** This includes 145 kg of batteries and alternator, which B's bill lists at 60 kg. **Hardware cost is about GBP 242 k (estimate).**

## 8. Safety functions
Categories, coverage and most reliability values are my design assumptions; `calc_safety.py` lists each source. Common-cause score is 80 (65 needed). The hydraulic channel uses 150 years per valve (S-E9).

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF01 Leg release inhibit** | **e** | **d, fails** | 9.4e-7 |
| **SF02 Load holding: valve fault; hose burst** | **e** | **d, fails** | 7.5e-7; 4.7e-7 |
| **SF03 Landing proof** | **e** | **d, fails** | 3.7e-7 |
| SF04 lean; SF05 start; SF12 slope | d | d | 3.0 to 3.7e-7 |
| SF06 Emergency stop: legs; engine | d | d | 6.6e-7; 7.1e-7 |
| SF07 operator; SF08 cutter; SF10 slew; SF11 slip | d | d | 3.5 to 7.1e-7 |
| **SF09 People detection** | **d** | **none, fails** | - |
| SF16 Foot cameras | c | c | 2.6e-6 |
| Maintenance key; exclusion key; radio stop; feed-force limit (C) | d (provisional) | d | 2.9 to 6.4e-7 |

- **Why PL e fails.** It needs both channels above 30 years and 99 % coverage. SF03 reaches the numbers, but the controller is certified to PL d and the pin to PL c. SF01 and SF02 have channels of 16-22 years because five holding valves or three joint sensors sit in each.
- **Routes to PL e:** a PL e controller, certified valve reliability data, and a second holding valve in series on loaded ports (more mass and pressure drop). Or D may credit the lost-leg margin as an independent measure and reassess. I have not lowered the requirement.
- **What one fault can do.** One failed valve, sensor, pilot or controller locks legs or costs one leg part of its load; the margin stays at or above 0.19 m. An uncertified gait computer cannot lift a leg alone. A first layout that relied on it as second channel reached only PL b and was dropped.
- **A burst hose leaves one holding valve per port,** so the vent test must run at every step.
- **SF13-15, 17 and 18** belong to B, C and D and are not evaluated here.

## 9. Driver
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover. One key-held mode at a time; the arm cannot move while walking, and legs cannot move while cutting.
- **Walk:** the left stick gives direction and speed, the right stick turn rate, with an enable held on both. The machine places all eight feet. The driver confirms each foothold set above 10 deg or at a step.
- **Cut:** left stick slew and reach, right stick height and rake. Feed is automatic to a pressure limit.
- **Display:** plan view with feet, loads, live support margin and "margin if a leg fails"; lean and slope limit; foothold map; drum position (asked for by D). Alarms are red (stops itself), amber (act now) and white.
- **Manual leg control** is one leg at a time, in Recover, with the same interlocks.
- **Degraded:** one lidar or camera lost, driver confirms from remaining views. Sharing, one inertial unit or one leg sensor lost: finish the step, then stop. Sharp braking is limited to 0.05 g.
- **Workload** is a judgement: supervising gait is one task; hand-flying eight legs is not possible. Test it on a simulator. There is no remote or driverless mode.

## 10. Development and tests
1. **Safety plan and specification,** with an assessor from the start; code to ISO 13849-1 rules on the safety controllers.
2. **Machine simulation,** then controllers in the loop with injected faults for every row of the signal list.
3. **One-leg bench:** valve closing times, load kept, vent test, yaw damping, 0.1 million steps.
4. **Tethered trials** on a crane-held frame with dead weights and no driver: level, 10 deg, 25 deg, leg-lost cases.
5. **Quarry trials** in the fenced zone, then acceptance.

**Staffing (estimate): 48 person-years, range 38-67,** about GBP 5.8 M at GBP 120 k a year.

## 11. Results against tests
| Test | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R03, R25 standing margin, all manoeuvres | 1.68 m | 0.30 | +1.38 | Pass |
| R08 power loss mid-step | 1.68 m, same feet, joints locked | 0.30 | +1.38 | Pass |
| R09 one more leg lost | 0.19 m | 0 | +0.19 | Pass |
| Recovery, 25 deg: pressure on rough ground | 375 bar | 320 | -17 % | **Fail:** restricted |
| Reaction, fault to shut | 85 ms | 100 | 15 % | Pass on unproven times |
| **Performance levels, SF01-03** | d | e | one level | **Fail** |
| **SF09 people detection** | none | d | - | **Fail:** other measures |
| Other functions evaluated | d (SF16: c) | same | 0 | Pass on assumed data |
| Sensors rated for environment | see section 7 | - | - | Pass on excerpts; gait computer open |
| Mass | 495 kg | 500 | 1 % | Pass, no growth left |

**20 % changes (25 deg ahead, lost-leg margin 0.27 m):** slope 30 deg gives 0.06; centre of mass 20 % higher 0.11; inertia 20 % higher 0.25; levelling 3 deg instead of 5 gives 0.21; no uphill shift 0.17; no levelling 0.12; neither 0.02. **Component reliability 20 % lower drops SF01 and SF02 to PL c and SF16 to PL b.**

## 12. Change requests
- **CR-E1 (lead, B):** stride 1.0 m in both gaits, transfer 0.44 s or more. Supports CR-B5.
- **CR-E2 (lead, D):** record the leg orders above and a 0.10 m uphill shift on slopes; reassess the 20.4 deg lean limit.
- **CR-E3 (lead, A, B):** widen the reach range to 1.07-2.03 m. Loads stay within W1.
- **CR-E4 (B):** pressure-mismatch trigger, vent test, one pressure tap on each SE and WE pilot line, coils without freewheel diodes, yaw damping in the valve.
- **CR-E5 (D, lead):** decide the route to PL e for SF01-03, and accept or replace the measures for SF09.
- **CR-E6 (lead):** count batteries and alternator once; B lists 60 kg, I estimate 145.

## 13. Assumptions and TO VERIFY
- **Assumed:** frame underside 1.05 m above the feet, giving 0.17 m lowest belly clearance (A now has 1.27 m, so the real figure is about 0.2 m better); oil stiffness 1.2 GPa; soil 50 and 20 MPa; friction and error sizes in `calc.py`; settling limits.
- **TO VERIFY with makers:** HY-TTC 580 analogue inputs (33 needed per corner), 5 ms task and PFHd; encoder MTTFd; IMS365R certificate; P92S ranges; CMA200 IP rating, message rate and damping mode; masses.
- **TO VERIFY at the desk:** ISO 13849-1 tables, from a purchased copy; hip and knee travel after A's CR-A2 and CR-A3.
- **TO VERIFY by test:** closing times, stiffness, seat and proof limits, lidar in dust and spray, and people cameras' range. The feed-force limiter's response against arm stiffness has not been analysed.
