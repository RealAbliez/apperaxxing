# Package E: controls and sensors
Params P2-0.4, INTERFACES P2-1.3. Run `gait_check.py` (58 s), `calc.py` (3 s), `feed_check.py` (16 s) and `calc_safety.py` (1 s, writes `signal_list.csv` and `bom.yaml`). Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware, valve or controller has been tested.** Required levels are from package D.

## 1. Decision summary
- **Every released manoeuvre passes on 25 deg.** The lowest margins are 1.69 m standing and 0.18 m with one more leg lost. The highest pressures are 260 of 320 bar walking and 226 of 350 after a leg loss.
- **Safety controllers now serve diagonal leg pairs** (L1+R4, L4+R1, L2+R3, L3+R2). Losing one leaves at least 0.18 m in every manoeuvre. With the old corner layout it tipped the machine in all of them, even on the level (-0.35 m).
- **Correction: package D was right about walking without levelling.** I had left the 0.05 g push out of the leg-loss loads. With it I get 352 bar, against D's 359 and the 350 bar relief, so that case fails. The 22 deg lean limit holds: 320 bar, D has 319.
- **Walking home on seven legs at 25 deg still fails:** 387 bar with equal loads, 360 with steered loads, against 320. It passes up to 10 deg (268 bar).
- **SF01 (lift permission) and SF03 (landing proof) have a PL e route on paper,** using two PL e controllers as a second supervisor. SF02 (load holding) stays at PL d of e.
- **The feed limiter works at 20 mm/s, not faster.** I guarantee 100 ms from trip to arm valves shut. At 24 mm/s nothing is spare; at 28 mm/s it breaks M2.
- **Mass is 499 kg of 500.** No growth is left.

## 2. Walking logic
"Standing" must be at least 0.30 m; "lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Pressures are hip / knee / yaw: walking at 1.3 times load with 0.47 horizontal (limit 320 bar), and after a leg loss with the 0.05 g push (limit 350).

| Manoeuvre and rule | Standing / lost, m | Reach, m | Walking, bar | Leg lost, bar |
|---|---|---|---|---|
| Level, diagonal pairs, stride 1.0 | 2.42 / 0.76 | 1.50-1.76 | 140 / 117 / 180 | 133 / 60 / 0 |
| 10 deg any direction, pairs, stride 1.0 | 2.17 / 0.59 | 1.47-1.79 | 167 / 141 / 196 | 143 / 86 / 50 |
| 25 deg ahead, L4 L3 L2 L1 R4 R3 R2 R1, stride 1.0 | 1.76 / 0.24 | 1.33-1.90 | 208 / 193 / 251 | 170 / 151 / 226 |
| 25 deg astern, order reversed, stride 1.0 | 1.69 / **0.18** | 1.33-1.90 | 208 / 192 / 250 | 162 / 163 / 212 |
| 25 deg sideways, L1 L2 R3 R4 L4 L3 R2 R1, stride 0.5, shift 0.15 | 1.70 / 0.27 | 1.06-2.01 | 202 / 214 / 243 | 147 / 160 / 213 |
| 25 deg turn on the spot, 6 deg per cycle | 1.77 / 0.29 | 1.11-1.97 | 197 / 202 / 236 | 147 / 152 / 206 |
| 25 deg curve, 3 deg per cycle, stride 0.6 | 1.77 / 0.22 | 1.22-1.95 | 206 / 200 / 247 | 166 / 162 / 225 |
| 25 deg start from square, stride 0.8 | 1.73 / 0.18 | 1.34-1.85 | 206 / 179 / 247 | 165 / 163 / 224 |
| Toe of slope, nose uphill, within 15 deg | 1.94 / 0.40 | 1.43-1.77 | 194 / 165 / 215 | 156 / 81 / 205 |
| Crest, within 15 deg | 1.77 / 0.33 | 1.43-1.85 | 197 / 171 / 236 | 163 / 101 / 215 |
| Along a toe or crest, stride 0.8 | 2.23 / 0.49 | 1.36-1.82 | 196 / 166 / 236 | 138 / 141 / 94 |
| 0.5 m step, level, body still while legs cross | 2.68 / 0.94 | 1.49-1.88 | 180 / 164 / 220 | 142 / 59 / 0 |
| 0.5 m step on 25 deg, same | 1.77 / 0.33 | 1.18-1.93 | 220 / 227 / 255 | 170 / 154 / 205 |
| Along a 0.5 m step, 25 deg | 1.75 / 0.26 | 1.23-1.95 | 232 / 254 / 260 | 169 / 163 / 225 |
| **Seven legs, 25 deg, equal / steered loads** | 0.47 / -0.64 | 1.15-1.96 | **387 / 360 (yaw), fails** | second loss tips |
| Seven legs, 15 deg, steered | 0.90 / -0.28 | 1.19-1.95 | 287, but 1.04 x W1, **fails** | second loss tips |
| Seven legs, 10 deg, steered | 1.01 / -0.21 | 1.30-1.85 | 221 / 193 / 268 | second loss tips |

- **Losing a controller (two diagonal legs)** gives the same margins as losing one leg, and at most the same loads.
- **Foot loads:** 250 kN walking (W1 256). After a leg loss 358 kN, which includes the 0.05 g push. **That is 5 % above the static W4 case (340) but inside W5 (361);** A should check the leg with W5 pressures.
- **Slope rule:** the body leans 0.10 m uphill on every slope gait. Leg cylinder lengths are read from `loads.json` at run time, and every released case stays inside them.
- **Locked out:** diagonal pairs above 10 deg (0.05 m), astern or sideways in the ahead order (-0.05 and -0.02 m), and walking continuously over a step on 25 deg.
- **Loads must be steered, not shared equally.** On 25 deg an equal split leaves the lightest foot at 0-24 kN. Steering keeps every foot above 30 kN at no more than 0.91 of W1. SF01 depends on this.

**State machine.** Each leg runs: loaded, unload, lift, swing, search down, seat test, proof load, share.

| Step | Must be true to go on | What stops it |
|---|---|---|
| Unload and lift | Own leg unloaded; **every other foot reads 20 kN or more**; margin after any further leg loss positive; last foot passed | Any "no": leg stays locked, all feet down |
| Swing | Body lean and other seven loads in band | Valves shut; foot runs on about 0.10 m |
| Search down | Contact within 0.15 m of the map height | Step refused, foot returns to its old place |
| Seat test, 0.27 s | Swing valves shut; both hip bores rise and hold | As above |
| Proof load, 0.17 s more | 1.1 x the highest load due; sinking under 5 mm/s and 50 mm in total (assumed) | Try 0.3 m away, then ask the driver |
| Body move | Mode, lean, **uphill shift**, slope and friction limits | Legs lock |

- **Mode changes** happen only with eight proven feet, at rest.
- **Cutting stance:** slew by the arm only, walking pilots dead. The lowest tipping factor is 3.04 at rated force (limit 1.5) and 1.97 at stall (1.1), or 2.19 with any leg lost.

## 3. Landing test
- **Proof load works:** pushing one foot down against the others can put 1.7 to 2 times its coming load on it at every landing, while all other feet keep 20 kN.
- **The test must also prove the holding valves.** A pressure that holds proves either the holding valve or the spool, not which. So the valve side is briefly vented (58 ms) while the bore pressure is watched. Without this step, load holding drops to PL c.

| Gait at required speed | Time left after swing | Seat test 0.27 s | Full test 0.44 s |
|---|---|---|---|
| Level, stride 0.8 | 0.30 s | Fits | No (0.22 m/s if done) |
| Level, stride 1.0 | 0.53 s | Fits | **Fits** (0.269 m/s) |
| 25 deg, stride 0.8 | 0.25 s | No | No (0.086 m/s) |
| 25 deg, stride 1.0 | 0.44 s | Fits | **Just fits** (0.100 m/s), no time spare |

The level swing of 0.80 s is from params; the slope value is scaled from B.

## 4. Reaction time
| Path | Fault to valves shut | Load kept at 10 / 15.5 MN/m foot stiffness |
|---|---|---|
| **Pressure wired to the leg's safety controller, 5 ms task (chosen)** | **86 ms** (97 with valves 20 % slower) | 76 / 63 % |
| Same, 10 ms task, pilot 30 ms as B assumed | 111 ms (125) | 69 / 52 % |
| Pressure by CAN, central controller | 127 ms | 64 / 45 % |
| 5 mm cylinder movement | 225 ms | 37 / 2 % |

- **Diagonal wiring does not slow this.** The longest run is 6.2 m from controller to leg bank, and the signal lag is under a microsecond. Pilots are released by switching off, so the 0.3 V cable drop does not matter.
- **Unproven:** the 5 ms task (not in the maker's sheet), the pilot's 10-15 ms (S-E17) and B's 40 ms seat time. All need the leg rig.
- **New from the P92S guide: its error is 1 to 2.5 % of full scale over temperature,** up to 15 bar on a 600 bar unit. That is more than my 8 and 10 bar thresholds. So each sensor is zeroed at every swing, and the trip looks at change over 0.2 s, not at absolute pressure. Tune both on the rig.

## 5. Load sharing and damping
- **Sharing off:** one foot 8 mm low goes light; 10 mm high passes 202 kN. With 10 mm random unevenness only six feet carry load, and the worst carries 229 kN (325 in 5 % of stances). If sharing fails, the machine stops.
- **Sharing on:** 1.7 Hz through the gait computer. After a foot sinks 30 mm in 0.1 s it goes light, then returns to within 20 % in 0.4 s. Gain margin is 2.75.
- **One sensor at its worst error (15 bar):** 8.5 kN real load error, 9 % of the mean. The weight-sum alarm (28 kN) misses it; the twin hip bores catch it after zeroing.
- **Leg yaw at 3.7 Hz:** pressure feedback gives a damping ratio of 0.35, but only with a loop delay of 15 ms or less. **It must run in the valve or a local node.** Linear model.

## 6. Accuracy, lean, uphill shift and feed
- **Margin error is 25 mm (1 sd) and 80 mm at 1 in 740.** The 0.05 m allowance covers two standard deviations. With 0.10 m the slope gait still keeps 0.19 m.
- **Lean limit 22 deg to gravity,** 2 deg above normal, against a sensor error of 0.8 deg over temperature.
- **Uphill shift is monitored (SF04).** One channel finds the body position from joint angles and tilt, the other from the centre of the foot loads. Below 0.08 m measured, walking stops and the legs lock.

| Hip pressure after a leg loss at 22 deg lean | No shift | 0.06 m | 0.08 m | 0.10 m |
|---|---|---|---|---|
| Ahead / astern, bar (relief 350, or 332 if it opens 5 % low) | 352 / - | 329 / - | 324 / 339 | 320 / 331 |

At the trip point, sensor error could hide a true shift of 0.054 m. Astern at 0.08 m passes the nominal relief but not one that opens 5 % low.

**Feed limiter, guaranteed delay 100 ms** from trip to arm valves shut. The calculated value is 86: sensor and filter 10, controller 20, output 1, pilot 15, seat 40. The trip is a 75 kN push at the hitch pin. C published no single stiffness, so I ran C's own time simulation:

| Hard inclusion or void | Peak at hitch, limit M2 = 141 kN |
|---|---|
| 20 mm/s, 100 ms | 133 kN, passes |
| 20 mm/s; 120 ms, or oil 20 % stiffer, or 300 MPa rock | 137; 134; 135 kN, pass |
| 24 mm/s, 100 ms | 140 kN, no spare; fails with 20 % changes (146; 142) |
| 28 mm/s, 100 ms | 147 kN, **fails** |
| 110 mm/s, valve jammed open at 130 l/min | 329 kN, **fails** |

- **So cap the cutting feed at 20 mm/s,** with a second trip at 24 mm/s of drum speed. The limiter reaches PL d; D accepts that only with the fixed 216 kN arm reliefs behind it. Those reliefs, not the limiter, cover the jammed valve.

## 7. Hardware
| Item | Choice | Number | Environment (excerpts) |
|---|---|---|---|
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 4 leg-pair, 1 main | IP67/IP6K9K, -40 to 85 C (read at source) |
| PL e supervisor | HIMA HIMatrix F35, PL e, Category 4 | 2 | Sealed, heated, sprung box; ratings TO VERIFY |
| Gait computer | dSPACE MicroAutoBox III, prototype only | 1 | Sealed heated box; IP rating TO VERIFY |
| Perception computer | Advantech REX-52N | 1 | IP67, -40 to 75 C |
| Joint angles | SIKO WV58MR, two channels, PL d | 24 legs, 6 arm and waist | IP67, 500 m/s2 |
| Cylinder pressures | Danfoss DST P92S, PL d, instead of B's HDA type | 56 legs, 25 other | IP67, 500 g |
| Ankle load | BROSA 0201 pin, two outputs | 8, plus 1 at the hitch | IP67, IP69 option |
| Lean | SIKO IMS365R | 2 frame, 1 torso | IP67, 490 m/s2 |
| Footholds | Ouster OS0 lidar | 4 | IP68/IP69K |
| People warning | Blaxtair camera | 6 | IP69K, -20 to 70 C |
| Radio stop | Cattron Safe-E-Stop, SIL 3 | 1, five worn units | Receiver IP30, in sealed box |

- **Signals:** 340 rows, 229 inputs. Each leg-pair controller needs 29 analogue inputs: 24 read 4-20 mA directly, and 5 use a 250 ohm shunt on 0-32 V inputs. Whether those carry the safety rating is TO VERIFY.
- **Split of work:** the gait computer commands valves only. Each leg-pair controller holds SE2, WE2 and V1 of its two legs. The main controller holds the coil supply of SE1, and the supervisor that of WE1 and WE2.
- **Networks:** CANopen Safety at 500 kbit/s. Encoder and valve buses follow the diagonal pairs, at 26 % and 54 %. Two backbones run at 54 % each.
- **Computing load:** about 34 000 operations per margin check, or 1.7 ms of a 20 ms task if the controller runs 20 million a second (assumed).
- **Wiring:** a hose-and-cable loop at the waist (+/-40 deg) with no slip ring; screened igus CF9 or CF77 cable through the hollow kingpins; sealed M12 connectors. Screens are bonded at both ends, and pilot coils are wired apart from sensors. Test to ISO 13766, 7637-2 and 16750-2.
- **24 V load:** 92 A running, without cab climate. Stopped with legs locked: 450 W, 5.8 h on the batteries.
- **Mass 499 kg of 500.** Diagonal pairing adds 24 m of leg trunk, about 13 kg (assumed 0.54 kg/m), and the supervisor about 14. Two 180 Ah batteries instead of 225 Ah save about 22 kg. **Hardware cost is about GBP 270 k (estimate),** including batteries and the second alternator.

## 8. Safety functions
The method, reliability classes and coverage values were read in IFA Report 2/2017e (S-E9). My failure-rate formula matches eleven of its worked examples, 1 to 16 % on the safe side (one 40 %). Categories and controller allowances are my assumptions. The lost-leg margin is not credited anywhere (D).

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF01 Lift permission**, with supervisor | e | **e on paper** (d without) | 6.5e-8 (8.2e-7) |
| **SF03 Landing proof**, with supervisor | e | **e on paper** (d without) | 5.1e-8 (3.1e-7) |
| **SF02 Load holding: valve fault; hose burst** | **e** | **d, fails** | 7.5e-7; 3.7e-7 |
| SF04 lean; uphill shift | d | d | 3.0e-7; 6.6e-7 |
| SF05 start; SF12 slope; SF08 cutter; SF10 slew | d | d | 3.0 to 3.7e-7 |
| SF06 emergency stop: legs; engine | d | d | 6.6e-7; 7.1e-7 |
| SF07 operator; SF11 slip | d | d | 7.1e-7; 5.5e-7 |
| SF09 empty zone, met by key EX2 and radio stop EX3 | d | d | 3.7e-7; 3.2e-7 |
| EX1 maintenance key; EX4 feed limiter; EX5 uncrewed mode | d | d | 2.9; 5.2; 7.1e-7 |
| SF16 Foot cameras | c | c | 2.6e-6 |

**Architecture for PL e**
- **Two HIMatrix F35 units** each hold the coil supply of one of the two lift pilots (WE1, WE2) on every leg. Neither the gait computer nor a leg-pair controller can then lift a leg alone. They are not in the 86 ms path.
- **Paired sensors already on the machine:** second outputs of the ankle pin and the hip pressure sensor. Each unit sees all eight pairs.
- **Simple rule:** the leg to lift reads near zero and the other seven read 20 kN or more. Then the centre of mass is proven inside the remaining feet without any joint angles.
- **Test every step:** pressure switches prove the two pilots shut one at a time.
- **Numbers:** SF01 has channels of 38 and 115 years, SF03 60 and 130, both at 99 % coverage.

**What still falls short**
- **SF01 is fragile.** With reliability 20 % lower it holds, on the limit (30 years, 7.8e-8). It drops to d if coverage is 95 %, if common cause is 5 %, or if all eight sensor pairs are counted.
- **Only lift permission is PL e.** Margin after a further leg loss, and wrong movement of a loaded leg by its spool, stay at PL d.
- **Unconfirmed:** F35 failure rate (1e-8 each assumed), vibration and temperature rating; ankle pin reliability (100 years assumed, and it is a PL c device).
- **SF02 is limited by five holding valves in one channel.** At 600 years per valve it still gives 3.6e-7. IFA example 32 reaches PL e with two position-monitored valves in series: a lead for B.
- **People detection has no performance level,** so work outside the fenced trial area is not covered.

**Can one part release two neighbouring legs?** I reviewed twelve shared parts on paper (`calc_safety_results.json`). None does so by itself.

| Part | Serves | If it fails |
|---|---|---|
| Safety controller, encoder bus, valve bus, 24 V feed and return | One diagonal pair (changed) | Legs lock; if both drop, 0.18 m is left |
| Leg trunk and connector | One leg | SE1/WE1 and SE2/WE2 run in separate cables |
| Main controller; supervisor unit; pilot supply | All eight | Cannot open a leg alone; loss shuts the valves |
| Gait computer | All eight spools | **Can disturb every loaded leg at once.** Holding valves shut in 86 ms at PL d |
| Prefill accumulator | Two neighbours | Loaded bores hold those valves shut; prove on the rig |
| **Pilot drain** | All eight if shared | **Open:** a blocked drain can hold valves open unnoticed until a second fault |
| **Dirty oil** | All eight | **Open:** a 2 % shared cause alone gives 1.2e-7 per h (D) |

## 9. Driver
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover, and Uncrewed trial. One key-held mode at a time; the arm cannot move while walking, and legs cannot move while cutting.
- **Walk:** the left stick gives direction and speed, the right stick turn rate, with an enable held on both. The machine places all eight feet. The driver confirms each foothold set above 10 deg or at a step.
- **Cut:** left stick slew and reach, right stick height and rake. Feed is automatic, at most 20 mm/s, to a force limit.
- **Display:** plan view with feet, loads, live support margin and "margin if a leg fails"; lean and slope limit; foothold map; drum position (asked for by D). Alarms are red (stops itself), amber (act now) and white.
- **Manual leg control** is one leg at a time, in Recover, with the same interlocks.
- **Degraded:** one lidar or camera lost, driver confirms from remaining views. Sharing, one inertial unit or one leg sensor lost: finish the step, then stop. Sharp braking is limited to 0.05 g.
- **Workload** is a judgement: supervising gait is one task; hand-flying eight legs is not possible. Test it on a simulator.
- **Uncrewed trial mode (test programme only).** Until D's three conditions are met, walking is blocked above 10 deg with anyone on board. The trial leader's key locks the empty cab from outside and frees a pendant, on a 40 m cable or by radio. The mode needs an empty seat, a locked cab, a closed fence and a held three-position enable. Letting go, pressing stop or losing the link locks the legs. Gait rules and all safety functions stay as they are, and cutting is disabled. The machine is tethered in the first trials. Removing the 10 deg block takes a signed parameter change.

## 10. Development and tests
1. **Safety plan and specification,** with an assessor from the start; code to ISO 13849-1 rules on the safety controllers.
2. **Machine simulation,** then controllers in the loop with injected faults for every row of the signal list.
3. **One-leg bench:** valve closing times, load kept, vent test, yaw damping, 0.1 million steps.
4. **Tethered trials** on a crane-held frame with dead weights and no driver: level and 10 deg, then 25 deg and leg-lost cases in uncrewed mode.
5. **Quarry trials** in the fenced zone, then acceptance.

**Staffing (estimate): 50 person-years, range 40-69,** about GBP 5.9 M at GBP 120 k a year.

## 11. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| R03, R25 standing margin; R08 power loss mid-step | 1.69 m | 0.30 | Pass |
| R09 one more leg lost; one controller lost | 0.18 m | 0 | Pass |
| Cylinder pressure, walking; after leg loss | 260; 226 bar | 320; 350 | Pass |
| Seven-leg walk, 25 deg | 360 bar | 320 | **Fail:** limited to 10 deg |
| No levelling at all, leg lost | 352 bar | 350 | **Fail:** 22 deg trip prevents it |
| Reaction, fault to shut | 86 ms | 100 | Pass on unproven times |
| Feed limiter at 20 mm/s | 133 kN | 141 | Pass on C's model |
| SF01, SF03 | e | e | Pass on paper, supplier data open |
| **SF02** | d | e | **Fail** |
| Mass | 499 kg | 500 | Pass, no growth left |

**20 % changes (25 deg ahead, lost-leg margin 0.24 m):** slope 30 deg gives 0.02; centre of mass 20 % higher 0.07; inertia 20 % higher 0.21; no uphill shift 0.14; no levelling 0.07; **neither gives -0.03, a fail.** Component reliability 20 % lower drops SF02 (valve fault) to PL c and SF16 to PL b.

## 12. Change requests
CR-E1, E2, E3, E4, E6 and D5 are approved and built in. Open or new:
- **CR-E5 (B, D):** SF02 to PL e needs two monitored valves in series on loaded ports.
- **CR-E7 (B, C):** cap the cutting feed at 20 mm/s.
- **CR-E8 (B):** separate coil supplies for WE1 and WE2, a pressure switch after each, and **a separate pilot drain for each leg**.
- **CR-E9 (lead, D):** limit walking on seven legs to 10 deg; repair or tow above that.
- **CR-E10 (B):** confirm engine cold start on two 180 Ah batteries.
- **CR-E11 (lead, A):** add the 0.05 g push to W4 (358 kN, not 340).

## 13. TO VERIFY
- **HY-TTC 580 system manual:** 5 ms task, PFHd, safety rating of the shunt inputs. The sheet confirms PL d and the input count only.
- **SIKO WV58MR and IMS365R:** encoder MTTFd and the IMS365R certificate. The maker's site refused automated access.
- **CMA200:** protection rating, message rate, damping mode and behaviour on bus loss. No document found at source.
- **P92S:** order codes for the low ranges. The guide confirms ranges from 0-10 to 0-1200 bar.
- **HIMatrix F35, BROSA pin, pendant:** see section 8. **ISO 13849-1:2023** itself was not read.
- **By test:** valve closing times, stiffness, seat and proof limits, lidar in dust, camera range.
- **Assumed:** cable mass per metre; oil stiffness 1.2 GPa; soil 50 and 20 MPa; error sizes in `calc.py`; settling limits.
