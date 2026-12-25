# Package C: cutter, cutting loads, output, limiter, arm hydraulics, brace and rake arm
Repair 1 after independent review D, params P2-0.9; **updated for the 90 t machine (D-66), feed cap 12 l/min.** Every figure comes from the scripts in this folder. Origin on the ground under the hip frame, x forward, y left, z up. **Package H now owns the boom, stick, hitch, horn, lugs, pins and welds.** My earlier strength and fatigue results for them, 3 053 h included, are withdrawn; H's report replaces them.

## 1. Decision summary
1. **R11 is calculated, not proven, and my middle estimate misses it:** 25.3 / 16.6 / 8.9 t/h at 50 / 75 / 100 MPa against 30 / 20 / 10 (section 2, with the lower trip of point 4).
2. **The EK 160 stays as it is, by the client's decision.** Fine tuning comes later; section 4 files the options in brief.
3. **More oil is the cheapest later step:** at 425 l/min, the maker's maximum, the middle estimate becomes 28.3 / 18.9 / 10.2 t/h. KEMROC must agree. It is not counted as achieved.
4. **At 90 t the hard-rock trip must drop from 96 to 94 kN.** The heavier body gives way less: at 96 kN the peak is 141.7 kN against 141.4. At 94 it is 139.7, for 2 % less output. Three jammed spools with the 12 l/min cap give 191 kN, limit 200.
5. **The filed 90 kN instant trip would have tripped hundreds of times an hour.** New: push averaged over 0.1 s, with two feed and trip pairs. The peak is 140 kN with pins reading 7 kN low and the guaranteed 60 ms stop.
6. **Slewing resonance cannot be avoided by drum speed.** A damper on the slew lines plus levelling the body by 5 deg keeps the slew relief shut up to about 45 % swing.
7. **R10 is not proven.** KEMROC states 120 MPa on the EK 160 page and 80 MPa on its quarry page. If 80 is right, output at 100 MPa is zero.

## 2. Output (`rate_range.py`)
Common Phase 1 cutting model, two 0.40 m webs, package B's line caps and the shared cap at the low end of tolerance.

| Assumption | Low | Middle | High |
|---|---|---|---|
| Field factor: real over modelled rate of the three chain-cutter jobs on file | 0.47 | 0.69 | 0.90 |
| Oil, drum speed | 290 l/min, 50 rpm | 330, 57 | 350, 60 |
| Drive efficiency; energy penalty of thinner chips | 0.90; 9 % | 0.95; 5 % | 1.0; none |
| Force swing, with push eased for one false trip an hour | 30 % | 20 % | 10 % |

| t/h while cutting | Target | Rating 120 MPa: low / **middle** / high | Rating 80 MPa: low / **middle** / high | Chance of target, 120 / 80 | Later option, 395-425 l/min: middle at 425 (120 / 80); chance |
|---|---|---|---|---|---|
| 50 MPa | 30 | 12.1 / **25.8** / 31.2 | 11.7 / **25.0** / 31.2 | 18 % / 16 % | 28.3 / 27.5; 37 % / 33 % |
| 75 MPa | 20 | 7.8 / **16.9** / 25.9 | 4.0 / **9.8** / 17.1 | 26 % / 2 % | 18.9 / 10.9; 44 % / 6 % |
| 100 MPa | 10 | 3.9 / **9.1** / 15.3 | 0 / **0** / 0 | 32 % / 0 % | 10.2 / 0; 52 % / 0 % |

- **The chances are rough.** They rest on three field results of the maker with a wide scatter, and on assumed spreads. Field factors may already contain drive losses; that alone gives 25.9 / 17.8 / 9.6.
- **The field factor matters most:** 0.47 gives 17.9 / 11.6 / 6.2, 0.90 gives 29.0 / 22.0 / 11.9. Only the cutting trial can settle it. 50 % swing gives 20.7 / 13.4 / 7.2.
- **This table is with the 12 l/min shared cap,** and holds for H's arm (31.3 instead of 31.2). At 50 MPa the caps hold output to that figure whatever the cutter: a 4 % margin at best.
- **With the hard-rock trip at 94 kN (needed at 90 t):** low 11.9 / 7.6 / 3.9, **middle 25.3 / 16.6 / 8.9,** high 31.3 / 25.8 / 15.0 t/h; rating 80: middle 24.5 / 9.6 / 0. With raising and moving 22.7 / 15.5 / 8.6, and 22.4 / 15.3 / 8.5 if levelling (2 x 35 s) and the limiter test (67 s) count in full. The table and the other lines here are at 96 kN; I did not rerun the chances.
- **Dropped: a 10 l/min cap;** it held 50 MPa to 28.7 t/h at best.
- **With raising and moving,** middle: 23.1 / 15.7 / 8.7 t/h, or 139 / 94 / 52 t in 6 h; at 425 l/min 25.1 / 17.4 / 9.8 t/h. At package D's 3.6 h vibration limit: 93 / 61 / 33 t.
- **Picks:** 3 / 4.5 / 6 per 100 m3 at 50 / 75 / 100 MPa, GBP 0.24 / 0.36 / 0.48 per tonne at an estimated GBP 20 each. Change at a push/chain ratio of 1.2, stop at 1.3.

**Pattern for a 6 m face.** Stand with the drum centre at x 5.8 m. Cut three vertical strips at y 0 and 0.72 m to each side, always from the crest down, 0.40 m deep. Repeat at 6.2 m: 0.8 m of advance and 26 t per station. Raising and moving takes 7.1 minutes. No strip may be cut deeper than the strip above it. No person stands in front of the machine.

**Swing angles for fatigue (D-71 confirmed, `slew_share.py`).** The strips lie at 0 and 8.5 deg (7.9 in the second web) and take 36 / 32 / 32 % of the time, so equal thirds are fair. On an open face the arm never swings further. Side strips at 16 to 35 deg are needed only where a face ends at a wall: 14 % of the time for one closed end on an 18 m lift, so 15 % at 37 deg fits. **Two additions:** put all 15 % on one side, because a closed end is always on the same side, and check 28 to 30 % once, for a lift closed at both ends.

## 3. Force limiter
### Normal cutting (`limiter.py`, `trip_noise.py`)
Model: arm on oil and steel springs, body on its legs, every pose, five feed directions, 100 to 300 MPa inclusions, voids of 0 to 30 mm, reliefs 5 % high, chain capped at 72 kN.

| Setting (one selector in the safety controller switches both) | Exact pins | Pins 7 kN low | Also stop in 72 ms | Also feed at its speed trip |
|---|---|---|---|---|
| Soft rock: 13 mm/s, 90 kN mean over 0.1 s, tilt relief as now | 134 kN | 141 | 141 | 146 |
| Hard rock: 10 mm/s, 97 kN mean over 0.1 s, tilt relief as now | 136 | 140 | 141 | 146 |
| **Set before the 90 t change, tilt pull relief 75 bar:** 13 mm/s, **89 kN** / 10 mm/s, **96 kN** | - | **139.9 / 139.8** | 141.5 / 140.9 | not run |

**At 88.7 t with H's arm (`trips_90t.py`), pins 7 kN low, stop 60 / 72 ms:** hard pair at 96 kN 141.7 / 142.9 (**fails**), at 95 140.8 / 142.1, **at 94 139.7 / 141.1 (chosen)**; soft pair at 89 kN 139.8 / 141.3, stays.

The limit is 141.4 kN. The slow trip stays: 75 kN mean over 1.0 s. A wrong pair (13 mm/s with 97 kN) gives 145 kN. The last column needs three faults together and stays below the accidental 200.

**False trips.** Pick scatter of 20 % per 10 ms (assumed) gives 12.5 kN of scatter at the pins. The old trip would act about 450 times an hour with no swing at all, and 87 kN at once about 700 times. **Largest swing with at most one false trip an hour:**

| Mean push | 90 kN pair: exact pins / 7.8 % high | 97 kN pair: exact / high |
|---|---|---|
| 54 kN (62 rpm, 150 kW) | 2 % / none | 16 % / 1 % |
| 52 kN (65 rpm) | 11 % / none | 22 % / 11 % |
| **48 kN (70 rpm)** | 22 % / 12 % | **31 % / 22 %** |

For trips at 89 and 96 kN the table holds at pushes 1 % lower. Where swing is larger the controller must ease the push: at 30 % swing to 44 kN (soft pair) or 48 (hard pair), at 50 % to 38 or 43. The output figures include this. At 5 % arm damping it trips up to 54 times an hour: **damping must be measured.**

### Jammed feed spools with package H's arm (`arm_h.py`: my own scripts with H's linkage, B's bored cylinders and line caps)
Every void and rock; trip 96 kN; port reliefs until the feed stops, then holding valves shut with their own 380 bar relief.

| Peak behind the hitch, kN (limit 200), machine of 72 t | One jammed, 25 mm/s | Two or three, 10 l/min cap (dropped) | **Two or three, 12 l/min cap, 34 mm/s** | Cap stuck open: two, 48 / three, 66 mm/s |
|---|---|---|---|---|
| Force trip only | 161 | **176** | 181 | **201** / **226** |
| Same, pins 7 kN low and stop in 72 ms | 171 | **186** | 190 | **212** / **237** |
| Speed trip, stop 110 ms after the jam | 124 | 132 | not run | 154 / 176 |
| Neither trip, port reliefs only | **271** | **274** | not run | **289** / **302** |

- **On the 88.7 t machine:** two or three jams at 12 l/min 191 kN instead of 190; both trips dead 278, no change (12 l/min).
- **Normal trips hold on this arm at 72 t:** 13 mm/s with 89 kN gives 139.6 kN, 10 mm/s with 96 kN gives 139.3, pins 7 kN low (141.2 and 140.8 if the stop takes 72 ms); limit 141.4. The false-trip table above changes by at most 1 kN of push.
- **Feeds:** 10 mm/s holds. **13 mm/s does not: 12.3 mean down the face.**
- **Test the shared cap before each cut:** stuck open, two jams fail. Dirt can jam all three spools, so keep the 3 micron filter without bypass, E's particle counter and the spool test.
- **Remaining fail:** with both trips dead 271 to 302 kN pass, above 200. The two trips must not share a sensor, valve or controller channel (E).

### Sliding (`slide.py`), 10 deg bench, friction 0.6; table for the old lightest mass, 72.4 t
| Slide in mm for 0.1 / 0.5 s | Legs 5 MN/m sideways (mine) | Legs 1.1 MN/m (package D) | 1.1 MN/m, slew relief open |
|---|---|---|---|
| 141 kN | 3 / 7 | 17 / 34 | 23 / 92 |
| 151 kN | 4 / 13 | 18 / 47 | 25 / 111 |
| **200 kN, accidental** | 19 / 132 | 53 / 246 | 61 / 325 |

**At 88.7 t (`check_90t.py`) it slides less:** 200 kN for 0.1 / 0.5 s gives 10 / 32 mm on stiff legs and 41 / 58 on soft ones. Short peaks of 0.1 s stay harmless. A jam that stays pressed for 2 s at 200 kN moves the machine 22 to 124 mm. No case tips; extra tilt is at most 0.09 deg.

## 4. Later option: other cutters (`cutters.py`; study stopped, EK 160 kept)
Maker data read at source. **Sliding allows 61 kN of mean chain force, the force trip 53** at 20 % swing, so a stronger cutter cannot use its rated power on this machine.

The EK 160 at 425 l/min gives 28.3 / 18.9 / 10.2 t/h (middle estimate), an Antraquip AQ-5 twin drum (200 kW, 3 560 kg, 610 l/min) 30.1 / 20.7 / 11.2. These figures are for the old trip of 96 kN and the 72 t machine. If KEMROC's claim of 40 % less energy for the EK is right, the AQ-5 falls to about 19 / 12 / 7. **None gives real margin on R11.** The LB40 hole pattern also fits the EK 220 and KRC types, so keeping it leaves the choice open.

## 5. Slewing resonance (`slew.py`)
The slewing mode moves from 1.7 to 6.7 Hz over the poses; twice drum speed is 1.7 to 2.4 Hz. **No drum speed avoids it.** Slew torque at 62 rpm, against a relief that holds 147 kNm:

| kNm at 15 / 30 / 50 % swing, side share 0.2 | Torque | Relief |
|---|---|---|
| As designed | 165 / 205 / 259 | **Opens** |
| Damper on both slew lines (orifice and small accumulator, tuned to 2.1 Hz) | 143 / 161 / 185 | **Opens** above 15 % |
| Body levelled 5 deg on the bench slope | 130 / 171 / 224 | **Opens** above 20 % |
| **Damper and levelling, chosen** | **108 / 126 / 151** | Shut to about 45 % |

**At 88.7 t almost the same:** damper and levelling 107 / 125 / 149 kNm, lowest mode 1.65 Hz, bench slope 67 kNm. At a side share of 0.1 (params) the arm as designed gives 137 kNm at 30 %. The bench slope alone uses up to 69 kNm, so levelling helps most.

## 6. Arm geometry and hydraulics
Shoulder pin x 1.90, z 3.00 m; boom 2.65, stick 1.15, wrist to drum centre 2.025 m. Walking pose: drum at x 4.20, z 2.80 m. **Gap from cab to shoulder boss is 59 mm, not 0.15 m** (H to improve). Low cuts are narrow: 0.81 m to each side at floor level, 2.44 at 1.0 m height, so stations are 2.2 m apart. Hoses are now drawn by H.

**Arm cylinders are now package H's sizes with package B's bored rods:** lift 2 x 200/140, stick 260/180, tilt 240/140 (now 374, 609 and 300 kg each, counted in H's list). Raising from toe to crest took 20 s at 400 l/min with my arm, only with the cutter stopped.

### Fixed arm reliefs on H's arm (`reliefs_check.py`): 130/58/130 bar push, 122/99/75 pull for lift/stick/tilt
- **M1 (92 kN) is held when cutting straight down** (102 kN with reliefs 5 % low). **It is not held for down and back:** 89 kN at 15 deg and 82 at 30 deg, low down at r 5.25 m; the mean force is 73, so peaks open the relief. In the crest sump 85 kN. Pushing straight into the face low down stays barred.
- **Raising near the crest fails with the old 51 bar tilt relief:** relief opening over pressure needed is 0.90 at 8.5 bar return pressure and 0.76 at 15. **75 bar cures it** (1.33 and 1.12). Until it is fitted: no raising near the crest.

### Whole machine (`stability_check.py`)
Lightest state while cutting: water empty, fuel 30 %, no ballast. Masses from today's package files: 89.4 t ready to work, **88.7 t lightest** (`check_90t.py`). 80.7 t stands for 8 t of later savings.

| Check, any direction | Limit | Old, 72.4 t | 80.7 t | **Today, 88.7 t** |
|---|---|---|---|---|
| R13 tipping / sliding | 1.5 / 1.3 | 2.90 / 1.458 | 3.16 / 1.571 | **3.46 / 1.664** |
| R14 tipping / sliding | 1.1 / 1.0 | 1.88 / 1.015 | 2.05 / 1.131 | **2.24 / 1.223** |
| R29 tipping, one leg lost at R13 load | 1.0 | 2.08 | 2.34 | **2.54** |

R09 (lost leg on 25 deg) is package E's result now; my 0.415 m was for 76.5 t.

## 7. Rake arm, dust and rockfall
**Slimmed rake arm (`brace.py`, `brace_park.py`): 2 097 kg instead of 2 658**, within the 2 120 asked for. Same 45 kN (15 kN sideways), same reach, same blade and rake rate; limits unchanged. 1 942 kg is itemised and 155 kg is an 8 % reserve. It needs bored cylinder rods; solid rods add 46 kg. The step from 320 to at most 304 bar cost 16 kg. I would plan with 2 120 and expect 1 930 to 2 250 until drawings and finite elements exist.

| Part | Now | Was, kg | New, kg | Highest stress (limit 180 MPa) |
|---|---|---|---|---|
| Boom, S690QL, tapered | 320 x 255 at the foot, 320 x 440 near the lift lug, 320 x 220 mm at the elbow; flange 8, web 6 mm | 701 | 416 | 176 |
| Stick, S690QL, tapered | 300 x 440 to 200 x 200 mm; flange 8 to 10, web 6 mm | 526 | 346 | 173 |
| Blade 1.80 x 0.65 m | Closed wedge box, 8 and 6 mm skins, bolted edge, no link | 430 | 280 | 141 |
| Swing post | Bearings at z 2.46 and 3.06 m, lift base at 3.39 m | 300 | 294 | 150 |
| Cylinders | Lift 2 x 125/80, stick 140/90, blade 80/50, swing 110/70, at 303 / 304 / 224 / 302 bar (limit 320) | 471 | 356 | - |
| Pins, valves, hoses, guards | Pins 50 to 80 mm | 230 | 250 | Shear 91 (150), bending 182 (350) |

- **Checked harder than before:** every 0.1 m along both beams, with the full force at a blade corner too. **Life 9 240 machine hours** (need 5 000), at 10 % clearing time: 924 hours of raking. An independent solution of the statics agrees.
- **Load on the torso:** 303 kNm (was 312), 506 kN at each bearing. **The 90 t machine changes nothing here:** the 45 kN is set by the arm's own reliefs, not by weight.
- **Two parked positions, one linkage, no added parts:**
  - **Cutting: upright,** boom 70 deg, stick -60 deg, swing 20 deg outwards. Clear of H's arm in all 192 poses by 0.18 m, standing legs 0.24, D's roll frame for 90 t 0.37 (at 40 deg slew), rock 0.52, cab 1.43. Top 6.49 m, so **not allowed for walking.**
  - **Walking: hanging ahead of the frame nose,** boom 36 deg, stick -68 deg, swing 4 deg inwards, torso locked at 0. **Top 5.41 m, outermost y -1.83 m,** lowest point 1.31 m above ground, front end x 5.99 m. Gaps: H's arm in its walking pose 0.21 m, all legs in every pose 0.56 with the wider cylinders, roll frame 2.75, frame and torso 0.14, cab 1.40; with every joint 1 deg off 0.17, 0.45, 2.82, 0.14 and 1.40. Move between the two standing still, all joints together: 0.14 m.
  - **In a roll to the side it does not land first:** knees, then the roll frame; it stays about 2.4 m inside the pads and 0.49 m below them. **If the machine falls forward** (30 deg right to 15 deg left of straight ahead) the blade lands first, about 4 m ahead of the cab.
  - **It is in the operator's view:** he loses 4 % of the ground and 6 % of standing persons he would see ahead (package D's sight model, direct sight). No position under 5.6 m was free of this.
- All eight raking spots can be reached from upright with the cutting arm raised; tightest gap 0.09 m. The earlier position (45/-59 deg) is dropped.
- **Open:** D's roll and fall runs with both positions. Finite elements, 6 mm webs under rock impact, shaking while cutting and walking are not checked. **Bracing is worth nothing:** do not lean on it while cutting.
- **Folding rake on the cutter flange:** studied for information, not pursued (`fold_rake.py`).
- **Dust:** four full-cone nozzles, 0.8 l/min each at 5-6 bar, 691 l of the 700 l tank per shift. Unproven until the trial. **Rockfall:** bolted 12 mm S690 covers.

## 8. Requirement results
| Requirement | Value | Limit | Status |
|---|---|---|---|
| R10 cut 50-100 MPa | Maker figures conflict | Trial | **Not proven** |
| **R11, middle estimate, EK 160 as now, trip 94 kN** | 25.3 / 16.6 / 8.9 t/h | 30 / 20 / 10 | **Fail; calculated, not proven** |
| **R11 if the 80 MPa rating is right** | 24.5 / 9.6 / 0 t/h | 30 / 20 / 10 | **Fail** |
| R12 height 0.5 to 6.0 m | All points reached | All | Pass |
| R13, R14, R29, R09 | Table above | - | Pass, thin on stall sliding |
| R20 raking (not on the feed cap, no change at 90 t) | 0.54 - 0.98 m3/min | 0.5 | Pass, thin |
| Normal peak at 88.7 t, pins 7 kN low, 60 ms stop | 139.8 kN (141.3 if the stop takes 72 ms) | 141.4 | Pass, 1 % |
| One false trip an hour | Up to 22-31 % swing at 48 kN; 1-16 % at 54 | - | Pass only with push easing |
| Two or three jammed spools, 12 l/min cap, force trip only | 181 to 191 kN | 200 | Pass once the caps are fitted |
| **Same, shared cap stuck open** | 212 / 237 kN | 200 | **Fail; test the cap before each cut** |
| **Both trips dead** | 271 to 302 kN | 200 | **Fail; needs two independent failures** |
| Slew relief shut | To 45 % swing with damper and levelling | - | Pass once fitted |
| **M1 held, down and back / crest sump** | 82 / 85 kN | 92 | **Fail on peaks** |
| **Raising near the crest, 15 bar return** | 0.76; 1.12 with 75 bar | 1.0 | **Fail until the relief is changed** |
| Rake arm stress; life | 176 MPa; 9 240 h | 180; 5 000 | Pass |
| Rake arm mass | 2 097 kg with 8 % reserve | 2 120 | Pass, 1 % |
| Rake arm parked for walking: top; outermost y | 5.41 m; -1.83 m | 5.6; -4.0 | Pass; lands first only in a forward fall |

**Parts list (`bom.yaml`):** 5 826 kg: cutter 3 650, rake arm 2 097, holding valves and reliefs 54, dust sprays 25. GBP 70 440 plus the cutter, for which package F carries 240 000 (estimate, TO VERIFY). 15 rows counted by packages H, B and E are gone (was 12 134 kg and GBP 267 940). **The 54 and 25 kg are in no other list.** Guards over the lift cylinder rods are in no list any more: H to add.

## 9. Better if money allows
| Part | What it improves | Cost, GBP (rough estimate) |
|---|---|---|
| **Long cutting trial: three quarries, 30 h of cutting in each** | Settles R10, R11, swing and scatter before the arm is built | 0.5-0.8 M |
| Active damping by the arm valves (B, E) | More damping: fewer trips, more push | 0.2-0.4 M |

## 10. Assumptions and TO VERIFY
- **Assumed:** pick scatter 20 % per 10 ms, 25 picks engaged, arm damping 8 %, side force share 0.2, force swing split over 1, 2 and 3 times drum speed, thin-chip penalty, 3 % motor leakage.
- **KEMROC:** rock limit, 425 l/min with limited pressure, 0.40 m web, drum rotation, bolt pattern, a short 200 to 210 kN push on the picks, price.
- Damping, slewing mode, side share and leg stiffness: measure on the machine before first cutting.

## 11. Change requests
- **CR-C15 (E):** two pairs, 13 mm/s with 89 kN and 10 mm/s with **94 kN (was 96)**, 0.1 s mean; speed trips at 1.25 times the feed (16 and 12.5 mm/s), not 24; one selector; push easing by measured swing; independent speed trip.
- **CR-C17 (E, B):** level the body by up to 5 deg before each station. **CR-C16 (B):** shared 12 l/min cap and non-bypass 3 micron filter; slew damper; tilt pull relief 51 to 75 bar.
- **CR-C25 (E, B, H): hard-rock trip 94 instead of 96 kN,** because of the 90 t machine. **CR-C26 (A, H):** slew share as in section 2, side angles all on one side.
- **CR-C20 (A):** rake post bearings z 2.46 and 3.06 m, post top about 3.5 m, 303 kNm. **CR-C21 (D):** rake arm walking: centre of mass x 3.85, y -1.03, z 3.17 m, top 5.41 m, front x 5.99 m; cutting: 3.01, -1.48, 3.87, top 6.49. Rerun roll, forward fall and view. **CR-C23 (E):** interlock: no walking unless the rake is in its walking position. **CR-C19 (H):** cab gap 59 mm; keep the LB40 hole pattern.

