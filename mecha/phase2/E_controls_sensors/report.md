# Package E: controls and sensors
Params P2-0.8, loads at the 76.5 t ceiling. Run in this order: `gait_check.py` (52 s), `gait_starts.py` (56 s), `calc.py` (5 s), `feed_check.py` (37 s), `calc_safety.py` (1 s, writes `signal_list.csv` and `bom.yaml`). Sources (S-E#) are in `sources.md`. **All results are calculations and simple simulations. No hardware has been tested.** This issue answers review A.

## 1. Decision summary
- **The last issue was wrong in three places.** SF01 was counted with too few feet and is PL d as then designed. The walking script froze the path before time zero, so feet stood in the wrong places. And starts from a square stance failed.
- **Every released manoeuvre, start, stop and change now passes,** at the 21 deg trip too, if **the uphill shift goes from 0.12 to 0.20 m** (trip at 0.16). Lowest lost-leg margin 0.20 m, highest foot load after a leg loss 356 of 373 kN.
- **The controller is replaced.** Two separate B&R X20 safety sets can drive the coils. By numbers, SF01, SF02, SF03, the force limiter and the feed-speed trip reach PL e.
- **None may be claimed yet.** The foot sensor is a custom part with no level data. The hitch pins need 300 years a channel (110 at least), and no maker figure exists.
- **Failed:** walking on seven legs at 25 deg; detecting a single jammed feed spool *while it moves* (PL d of e); three feed spools jammed at once (145 of 141 kN); C's 100 kN fast trip level (151 kN).
- **Mass 522 kg of 580.** The cap is enough.

## 2. Walking logic
"Standing" must be at least 0.30 m. "Lost" is the margin after one more leg fails, limit 0. Both include 0.05 g and a 0.05 m centre-of-mass error. Foot loads are kN walking (limit 263) / after a leg loss (limit 373). "Walking" is the highest cylinder pressure at 1.3 times load (limit 320 bar). "Hip" is after a leg loss at worst reach, with the 0.05 g push (limit 332, the lowest relief opening). Belly clearance is to the hull / to the ballast (limit 0.10 m).

| Steady walking, 0.20 m uphill | Standing / lost, m | At the trip, m | Foot, at the trip | Walking / hip at the trip, bar | Belly, m |
|---|---|---|---|---|---|
| Level pairs, stride 1.0 | 2.40 / 0.79 | cannot reach 21 deg | 182 / 256 | 175 / 209 | 1.05 / 1.12 |
| 10 deg pairs, any direction | 2.15 / 0.58 | cannot reach 21 deg | 202 / 287 | 190 / 234 | 0.55 / 0.64 |
| 25 deg ahead or astern, stride 1.0 | 2.00 / 0.38 | 1.93 / 0.30 | 246 / 340 | 245 / 278 | 0.43 / 0.54 |
| 25 deg sideways, stride 0.5 | 1.75 / 0.32 | 1.68 / 0.25 | 245 / 347 | 242 / 283 | 0.43 / 0.54 |
| 25 deg turn, 6 deg a cycle | 1.91 / 0.43 | 1.84 / 0.36 | 240 / 318 | 232 / 260 | 0.44 / 0.55 |
| 25 deg curve, 3 deg a cycle, stride 0.6 | 1.89 / 0.32 | 1.82 / 0.25 | 249 / 348 | 244 / 284 | 0.43 / 0.55 |
| Toe of slope, within 15 deg | 2.08 / 0.53 | 2.00 / 0.46 | 230 / 292 | 208 / 239 | 0.21 / 0.96 |
| Crest, within 15 deg | 1.97 / 0.43 | 1.89 / 0.37 | 236 / 308 | 229 / 252 | 0.16 / 0.27 |
| Along a toe or crest, stride 0.8 | 2.35 / 0.58 | 2.27 / 0.53 | 236 / 314 | 234 / 256 | 0.37 / 0.44 |
| 0.5 m step, level | 2.66 / 0.93 | cannot reach 21 deg | 203 / 242 | 212 / 198 | 0.65 / 0.72 |
| 0.5 m step on 25 deg | 1.93 / 0.47 | 1.90 / 0.45 | 234 / 308 | 248 / 252 | **0.11** / 0.19 |
| Along a 0.5 m step, 25 deg | 1.95 / 0.37 | 1.88 / 0.30 | 246 / 342 | 257 / 279 | 0.28 / 0.36 |

**First cycle and stop, from and to a square stance,** any order start point, both directions:

| Start or stop, 25 deg | Lost, normal / trip, m | Foot after a loss, trip, kN | Hip at the trip, bar |
|---|---|---|---|
| Ahead or astern | 0.28 / **0.20** | **356** | **291** |
| Sideways, left or right | 0.32 / 0.24 | 348 | 284 |
| Turn, left or right | 0.37 / 0.30 | 335 | 274 |
| Curve | 0.31 / 0.23 | 349 | 285 |
| Across / along a toe or crest | 0.47 / 0.38; 0.68 / 0.46 | 295; 325 | 241; 265 |
| Along a 0.5 m step | 0.28 / 0.20 | 353 | 288 |

- **Changing manoeuvre:** only through a square stop with eight feet down. Direct changes are locked out, so the starts and stops above cover every change.
- **280 bar rule (B): passes.** The highest static hip pressure in any pose is 152 bar after a leg loss at the trip, 159 with hidden sensor errors. With B's settled 387 kN on *any* foot position used it is 243 bar, 13 % spare.
- **How the rule is enforced:** each foothold is refused if 387 kN there would pass 280 bar, which is 0.724 bar per kN. That caps reach at 1.42 m when the load leans 21 deg outward and 2.12 m when upright. The safety controllers compute it from joint angles and tilt, and check it against measured hip pressure over foot load. **Level: PL d.** It matters only after a separate leg loss, so I ask D to accept d.
- **Yaw** stays within 33.4 of 35 deg. Near the ends of its travel the yaw lever arm is about 7 % shorter than assumed, so 257 bar becomes about 275.
- **Loads are steered, not shared equally.** Every foot keeps at least 30 kN.
- **Astern on slopes:** my earlier 0.10 m reasoning came from the frozen-path error. Astern now equals ahead. Starts from square decide the shift.

**Failing or rejected cases, all from the results files**

| Case | Result |
|---|---|
| Seven legs, 25 deg, equal / steered loads | **373 / 354 bar walking, fails;** 365 / 346 kN on a walking foot; a second loss tips (-0.62 m) |
| Seven legs, 15 / 10 deg, steered | 284 / 269 bar, but a second loss tips (-0.28 / -0.23 m) and loads a foot to 394 / 385 kN. Lock and recover |
| Two neighbouring legs lost together, any walk | **Tips** (-0.32 to -0.85 m) |
| Start ahead from square, no uphill shift, at the trip | **403 kN, fails;** 267 kN walking, also over |
| Sideways from square, 0.10 m shift, old leg order | **377 kN, fails.** Fixed by a new first leg and 0.20 m |
| Sideways or astern in the ahead order | 404 / 379 kN, locked out |
| Diagonal pairs on 25 deg | 377 kN, locked out above 10 deg |
| Continuous walk over a 0.5 m step on 25 deg | Yaw 38 deg, belly 0.05 m, **fails.** Stop-and-step only |

**Wind** on 40 m2 with shape factor 1.3 (both assumed), at the trip: 15, 20 and 25 m/s push 7, 13 and 20 kN and cost 25, 44 and 69 mm. At 20 m/s the lowest margin is 0.15 m, at 25 m/s 0.12. With 15 m/s and a hidden 0.6 deg lean error together it is 0.13 m and 370 kN. **Limits: stop walking at a 20 m/s gust.** For cutting, the light machine has only 3 kN spare against sliding at an 80 kN chain stall, so **9 m/s**. If the chain relief is set for 72 kN it is **19 m/s**, set by the working case. Worn picks take the working sliding factor to 1.22, under the 1.3 for sharp ones (lead to judge).

**State machine.** Each leg runs: loaded, unload, lift, swing, search down, seat test, proof load, share.

| Step | Must be true to go on | What stops it |
|---|---|---|
| Unload and lift | Own leg unloaded; **every other foot reads 25 kN or more**; lost-leg margin positive; last foot passed | Any "no": leg stays locked |
| Swing | Lean and other seven loads in band | Valves shut; foot runs on about 0.10 m |
| Search down | Contact within 0.15 m of the map height; foothold inside the 280 bar reach | Foot returns to its old place |
| Seat test 0.27 s, proof load 0.17 s | Hip bores hold; 1.1 x the coming load; sinking under 5 mm/s and 50 mm (assumed) | Try 0.3 m away, then ask the driver |
| Body move | Mode, lean, **uphill shift**, slope, friction, wind | Legs lock |

## 3. Landing test
- **Proof load works:** one foot can be pressed to 1.7 to 2 times its coming load while all others keep 25 kN.
- **The full test (0.44 s) fits at package B's speeds:** 0.265 m/s level, 0.110 on 25 deg, **0.051 sideways.** At R07's 0.10 m/s sideways it does not fit (**fails**), nor at stride 0.8 (0.28 s free).
- **25 kN threshold:** the true load is then 22.5 to 27.5 kN with A's estimated error. If the leg-angle correction were fully wrong it would still be 12 kN.
- **Vent test:** the valve side is briefly vented while the bore pressure is watched. This proves each holding stage shut by itself. Without it SF02 has 55 % coverage and loses PL e.

## 4. Reaction time
The trip is now the larger of 4 bar and 4 % of each leg's own pressure. After detection: sensor 3, supervisor 15 (assumed), output 1, pilot 15, seat 40 = 74 ms.

| Leg load, hip pressure | Fault to shut | If oil loss follows pressure directly | Old fixed 10 bar | Load kept, floor / rock |
|---|---|---|---|---|
| 94 kN, 41 bar | 91 ms | 112 ms | 118-170 ms | not computed |
| 124 kN, 101 bar | 85 | 90 | 101-113 | 76 / 54 % |
| 197 kN, 161 bar | 87 | 90 | 95-99 | 81 / 63 % |

- **Guaranteed: 100 ms from 100 bar up, 112 ms for the lightest legs.** Valves 20 % slower add 11 ms: 101 and 123, **over the 100 ms limit.**
- **A slow release of a light leg is harmless.** Section 2 treats *any* leg as wholly gone, with no credit for closing in time, and keeps 0.20 m and 356 kN.
- **Danger to settle first:** an excerpt gives 200 ms update for the analogue module with old firmware. The reaction would be **291 ms, a fail.** Newer firmware must be proven. The leg-pair controllers would still act in 69 ms after detection, at PL d.
- **Unproven:** the 15 ms, the 40 ms seat time, and the noise at a 4 bar trip. All need the leg rig. Pressure through one central controller is rejected (126 ms).

## 5. Load sharing and damping
- **Sharing off:** with 10 mm unevenness only six feet carry load, the worst 234 kN (332 in 5 % of stances). If sharing fails, the machine stops.
- **Sharing on:** 1.7 Hz through the gait computer. A foot that sinks 30 mm is back within 20 % in 0.4 s.
- **Leg yaw at 3.7 Hz:** damping ratio 0.35, only with a loop delay of 15 ms or less. It must run in the valve or a local node.

## 6. Accuracy, lean and uphill shift
- **Margin error** is 25 mm (1 sd) and 80 mm at 1 in 740. With a 0.10 m centre-of-mass error ahead still keeps 0.33 m.
- **Lean:** present sensors drift 0.8 deg and would stop 56 % of machines falsely within an hour on rough ground. With two precise inclinometers and a 0.5 s average it is 6 %. A second trip without average sits at 21.4 deg (3 %).
- **Hidden errors pass:** true lean 21.8 deg with a true shift of 0.134 m leaves 0.15 m, 368 kN and 305 bar.
- **Uphill shift** is checked two ways (joint angles, and centre of foot loads). The trip is 3.1 sd below the 0.20 m used.
- **Body shift for the lead:** -0.32 passes. A scan at 0.13 m uphill shift balances best at **-0.36 to -0.38**: the lowest start margin rises from 0.17 to about 0.20 m. I have not rerun the full set there.

## 7. Feed force and feed speed
**Force limiter.** Three hitch pins (C), two channels each. Each channel shuts its own supply and return seat valves in the feed block: 41 ms calculated, **60 ms guaranteed** (was 100). It needs a second SV pair from B. Until then one channel has only AV1/AV2 (65 ms) or the arm holding valves (81 ms).

| Fast trip level (slow level 75 kN on a 1 s mean) | Stop in 60 ms | Stop in 100 ms |
|---|---|---|
| 75 / 80 kN | 125 / **130 kN** | 133 / 140 |
| 85 / 90 kN | 134 / 141 | **144 / 152, fail** |
| 100 kN (C's proposal) | **151, fails** | **162, fails** |

- **Chosen: 80 kN fast, 75 kN slow.** Pins 6 kN low, 24 mm/s, 20 % slower stop or stiffer oil: 132 to 135 kN of 141 (M2). If the push is already 70 kN, the arm sees 140.
- **Feed-speed trip at 24 mm/s, PL e by numbers,** from two angle sensors per arm joint. From angles alone it is slow just over the limit (1.5 s at 25 mm/s, 0.17 s at 67).

| Fault, behind B's six line caps | Force limiter alone | With the fast check |
|---|---|---|
| One spool jams, 25 mm/s | 130 kN | 112 (spool check, 46 ms) |
| Two jam together, 49 mm/s | **144, over** | 130 |
| Three jam together, 67 mm/s | **155, over** | **145, over** |
| Controller opens two / three spools | not run; jam values apply | 130 / 140 (speed from spool positions) |
| Big arm spool, 525 mm/s, if AV1 and AV2 stand open | **609, over** | Interlock: cutter runs only with both proved shut |

- **It works with the 4WREEM 6 valves, within limits.** Before each cut both shut-offs close, all three spools must read centre, then a small test stroke follows. Channel A uses the spool position, channel B the monitored switch, judged in logic as the maker demands. This check is PL e.
- **While moving, the switch cannot show a jam.** Only channel A sees it, so that part is **PL d of e.** One such jam stays inside M2 on the PL e force limiter alone. Two or three jams at once are separate faults; I report them, not hide them.

## 8. Safety functions
Method, reliability classes and coverage are from IFA Report 2/2017e (S-E9). My formula matches eleven worked examples, 1 to 16 % on the safe side, one 40 %.

| Function | Needed | Reached | PFHd per h |
|---|---|---|---|
| **SF01 Lift permission, all eight feet** | e | **e by numbers** | 6.1e-8 |
| **SF02 Load holding, per leg** (eight legs 2.9e-7) | e | **e by numbers** | 3.6e-8; B with 200-year outputs 6.1e-8 |
| **SF03 Landing proof** | e | **e by numbers; no foot sensor data** | 2.1e-8 |
| **EX4 Force limiter** | e | **e by numbers; no pin data** | 4.1e-8 |
| **EX6 Feed-speed trip; spool check before a cut; too much feed commanded** | e | **e by numbers** | 3.8; 6.5; 4.7e-8 |
| **EX6 One spool jams while moving** | e | **d, FAILS** | 2.3e-7 |
| SF02a Yaw holding | d | e by numbers | 3.7e-8 |
| 280 bar reach limit; uphill shift | d (D to confirm); d | d | 5.6; 6.3e-7 |
| SF04 lean; SF05 start; SF08 cutter; SF10 slew; SF12 slope | d | d | 3.4 to 3.7e-7 |
| SF06 stop, legs; engine. SF07 operator; SF11 slip; EX5 trial | d | d | 5.9 to 7.1e-7 |
| EX1; EX2; EX3 | d | d | 2.9 to 3.7e-7 |
| SF09 People detection | d | **none, FAILS:** no rated product; key EX2 and radio stop EX3 instead | - |
| SF16 Foot cameras | c | c | 2.6e-6 |

**Earlier and rejected designs that miss PL e**

| Design | Result |
|---|---|
| HIMatrix F35, SF01 with eight feet; same with 300-year foot sensors | **d, 1.84e-7; d, 1.06e-7** |
| F35 with an added output stage: SF01 (only two feet counted); limiter with two pins | **d, 1.01e-7; d, 1.05e-7** |
| New supervisor, SF01 on 100-year foot sensors instead of pressures | **d, 1.4e-7** |
| Limiter on the two leg-pair controllers | **d, 2.3e-7** |

**New supervisor: two separate sets, one per channel, each in its own heated, sprung tray**

- **Parts (S-E25, excerpts):** B&R X20cSL8100 logic, X20cSA4430 analogue inputs (PFHd under 1e-9 per channel), X20cSO4120 outputs of 2 A (I load at most three 1.25 A coils on each), X20cSI9100 switch inputs. All are listed to PL e.
- **Inputs and outputs:** set A 51 analogue, 19 coils, 13 + 7 modules. Set B 27 analogue, 19 coils, 7 + 7 modules. If the analogue module needs input pairs, their number doubles: +2.4 kg, +GBP 18 k, and SF01 is 8.5e-8, still e.
- **SF01:** A reads hip bore 1 less hip rod 1 on all eight legs, B reads hip bore 2. The foot sensor is a third check that can only say no. So SF01 does not depend on the custom sensor.
- **SF03:** A reads the foot sensor (100 years *assumed*), B hip bore 2. The sensor needs at least 35 years a channel.
- **SF02:** each set drops one of B's two holding stages. A power loss shuts both.

**How thin it is**

| Change | What drops to PL d |
|---|---|
| All parts 20 % worse | Nothing at e (SF16 falls to b) |
| **Fault coverage 95 %, not 99** | **Every PL e function** |
| **Common cause 5 %, not 2** | **SF01 (1.1e-7), spool check, commanded-feed check** |
| Leg valves 300 / 150 years | None / **SF02 and SF02a** |
| Hitch pins 100 years, not 300 | **Force limiter (1.1e-7)** |
| Pressure sensors 100 years, not the maker's 981 | **SF01, to c** |
| Arm angle sensors 91 years (another variant), not 290 | **Feed-speed trip (1.1e-7);** needs 105 |

**Valve life (package B's 270 000 steps a leg a year).** Venting at every second step gives 405 000 movements, 19 % under the 500 000 class limit. I vent each stage every fourth step: **338 000, 32 % under.** The supervisor counts movements, warns at 400 000 in 12 months and stops walking at 450 000. **Replace holding, pilot and prefill valves at 800 000 movements or 5 years;** at full use that is 2.4 years. Pressure sensors: 5 years.

**Evidence still needed**

1. B&R: analogue update time and single-input use, 15 ms input to output, coil load, cold and vibration ratings.
2. Danfoss: reliability class of the 4CK300 (600 years used). Leg rig: closing times.
3. Foot sensor and hitch pins: maker, level data, accuracy.
4. Proof of 99 % coverage and 2 % common cause when both stages share the same oil.
5. An assessor's agreement, including prefill valves, relief valves and cylinders, which have no second stage.

**Shared parts:** none of twelve reviewed can by itself release two neighbouring legs. Dirty oil stays open.

## 9. Hardware
| Item | Choice | Number |
|---|---|---|
| Safety controllers | HYDAC/TTControl HY-TTC 580, PL d | 4 leg-pair, 1 main |
| PL e supervisor | B&R X20 coated safety modules | 2 sets |
| Gait; perception computer | dSPACE MicroAutoBox III (prototype); Advantech REX-52N | 1; 1 |
| Joint angles; second channel for yaw and arm | SIKO WV58MR; Novotechnik RFC4800 | 30; 14 |
| Pressures | Danfoss DST P92S | 56 legs, 33 other |
| Foot load | Two strain-gauge bridges in the ankle stud (A), **custom, no level data** | 8, counted by A |
| Hitch load | Two-channel pins, Magtrol LE 600 class, two axes TO VERIFY | 3 |
| Lean | SIKO IMS365R (75 years used), corrected by Baumer GIM600R | 3; 2 |
| Footholds; people warning; radio stop | Ouster OS0; Blaxtair; Cattron Safe-E-Stop | 4; 6; 1 |

- **Signals:** 416 rows. Valve bus 65 % for each leg pair (56 bus sections, 3 analogue feed valves).
- **24 V:** 104 A running; stopped with legs locked 515 W, 5.0 h (B allows 3.6 h to keep a start). Batteries are the 1 400 A type.
- **Cost:** about GBP 296 k hardware (estimate), without the foot sensors that A counts.

## 10. Driver, development and tests
- **Modes:** Park, Walk level, Walk slope, Step, Turn, Cut, Recover, Uncrewed trial. One at a time by key; every change needs a square stop.
- **Walk:** left stick direction, right stick turn, an enable held on both. **Cut:** automatic feed, at most 20 mm/s.
- **Display:** feet, loads, margin and "margin if a leg fails", lean, wind, foothold map, drum position. Red stops itself, amber act now, white information.
- **Uncrewed first:** no one on board above 10 deg until D's three conditions are met.
- **Order of tests:** safety plan and assessor; simulation with faults injected for every signal; one-leg rig; tethered trials; quarry trials.
- **Staffing (estimate):** 50 person-years, range 40-69, about GBP 5.9 M. F uses 63.

## 11. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| Standing margin (R03, R08, R25) | 1.68 m | 0.30 | Pass |
| One more leg lost (R09): normal / trip | 0.28 / 0.20 m | 0 | Pass |
| Foot load: walking / after a loss, at the trip | 251 / 356 kN | 263 / 373 | Pass, 5 % spare |
| Pressure: walking / hip after a loss, at the trip | 257 / 291 bar | 320 / 332 | Pass |
| 280 bar rule, 387 kN on any foot position | 243 bar | 280 | Pass |
| Belly, hull / ballast | 0.11 / 0.19 m | 0.10 | Pass, hull thin |
| Seven-leg walk, 25 deg | 354 bar | 320 | **Fail** |
| Sideways at R07's 0.10 m/s with full landing test | 0.051 m/s | 0.10 | **Fail** |
| Reaction, from 100 bar / lightest leg | 90 / 112 ms | 100 | Pass / **over**, harmless |
| Force limiter, 20 mm/s | 130 kN | 141 | Pass on C's model |
| Spool jam while moving; SF09 | d; none | e; d | **Fail** |
| Mass | 522 kg | 580 | Pass |

**20 % changes (25 deg ahead, 0.38 m):** slope 30 deg 0.16; centre of mass higher 0.21; inertia 0.35; ballast off and not corrected 0.19; no shift 0.18; no levelling 0.22; neither 0.02.

## 12. Better if money allows
**Used in this update:** separate supervisor sets, second angle sensors, third hitch pin. Figures below are rough estimates.

| Part | What it improves | Cost, GBP | Mass |
|---|---|---|---|
| Second one-leg rig, 2 million cycles in dirty oil | Weakest PL e evidence | 1.5 M | none |
| Assessor and type tests of foot sensor and pins from day one | Turns "by numbers" into a claim | 0.5 M | none |
| Safety radar (Inxpect 200, SICK safeRS3) | Rated people detection; mobile use TO VERIFY | 60 k | 12 kg, fits |

## 13. Change requests
- **CR-E17 (B):** second supply and return seat valve in the feed block, own coil supply, about 5 kg.
- **CR-E18 (lead):** uphill shift 0.20 m, trip 0.16 m; released reach 0.97-2.01 m; feed limiter stops in 60 ms; replace "HIMatrix" by "two B&R X20 sets" in INTERFACES section 9.
- **CR-E19 (lead):** body shift about -0.36 m at the next load run.
- **CR-E20 (C):** fast trip level 80 kN, not 100; chain relief for 72 kN. **CR-E21 (lead, D):** wind limits 20 m/s walking, 19 or 9 m/s cutting.
- **CR-E22 (D):** accept PL d for the 280 bar reach limit and for a single spool jam while moving, or tell me what else is needed.
- **Built in:** CR-A8, B11, B15, C9, C11. **Withdrawn:** E10, E15.

## 14. TO VERIFY
- **B&R modules, foot sensor, hitch pins:** section 8. **4WREEM 6:** switch logic, failure rate. **RFC4800:** sealing, shock.
- **HY-TTC 580:** 5 ms task, shunt inputs. **SIKO:** encoder failure rate, IMS365R certificate. **CMA200:** protection rating, bus loss.
- **ISO 13849-1:2023** itself was not read. **Assumed:** wind area, cable and tray mass, soil stiffness, error sizes in `calc.py`.
