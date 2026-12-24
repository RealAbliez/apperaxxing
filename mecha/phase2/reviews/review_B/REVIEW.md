# Review B: legs and structure (package A, revision 4) and cockpit and safety (package D)

**Files read:** A report of 24 Dec 2026 09:10 (params P2-0.7). D report of 09:44, `fmea.csv` 09:43 (params P2-0.8). Master files P2-0.8 and P2-2.0 of 09:45. Calculation only. My scripts and result files are in this folder; they do not import the project's calculation modules. Steel plate models use gmsh and CalculiX.

**Load names:** W1 worst walking leg; W4 one leg lost, static; W4D leg lost suddenly. A is sized for 263, 373 and 485 kN. The current master loads for W1 and W4 are 250 and 315 kN. Stresses at those are 0.95 and 0.84 times mine.

## 1. Verdict
- **Package A is not ready to freeze.** Four Critical findings. The leg roots and yaw brackets have load paths that are missing or drawn into each other, and hand formulas hid it. They still fail A's own 180 MPa limit at the lower current loads. All four look repairable by redesign, not by a new concept. Mass will rise.
- **Package D is sound in its main conclusion.** Survival of a roll cannot be claimed, and D says so plainly. It has no Critical finding. It has four Major ones, mostly gaps.
- A's pins, bushes, femur, cylinder pressures and global frame box agree with mine.

## 2. Theirs against mine
MPa unless noted. "Mid" is the stress at mid-plate, "face" includes local plate bending. Both are taken clear of welds unless named.

| Item | Theirs | Mine | Difference | Result |
|---|---|---|---|---|
| Hip cylinder pressure, W1 / W4, bar | 257 / 315 | 257 / 315 | 0 | Pass |
| Knee cylinder pressure, W1 / W4, bar | 319 / 297 | 319 / 297 | 0 | Pass, no margin at 263 kN |
| Femur box, W1 / W4 | 134 / 152 | 134 / 152 | 0 | Pass |
| Hip pin; knee pin, W4 | 381; 386 | 381; 386 | 0 | Pass |
| Kingpin; hip-lug pin, W4 | 380; 388 | 380; 388 | 0 | Pass |
| Hip / knee bush, W4 | 118 / 91 | 118 / 91 | 0 | Pass |
| **Tibia, beam formula, W4** | 149 | 169 | +13 % | **Over the 165 target: sign error** |
| **Tibia, plate model, free edge, W4** | 149 | 265 mid, 350 face | +78 / +135 % | **Fail** |
| Coxa body, beam formula at r -0.21, W4 | 154 | 154 | 0 | Pass as a formula |
| **Coxa cheek ahead of the closing plate, W4** | not checked | 255 mid, 291 face | - | **Fail** |
| **Coxa top deck, front edge, W4** | not checked | 403 mid, 472 face | - | **Fail** |
| **Yaw bracket plate, W4** | 149 | 243-251 mid, 459-470 face | +65 % and more | **Fail** |
| **Frame bulkhead behind the bracket, W4** | not checked | 270-727 mid | - | **Fail** |
| Frame box, all supports, W4 | 117 | 114 | -3 % | Pass |
| **Ankle neck, W4D** | 374 (77 %) | 465 (95 %) | +24 % | Pass, but governs |
| **Ankle neck, fatigue life, h** | 12 700 | 3 540 with the notch | -72 % | **Fail** |
| Hip-lug pin, fatigue life, h | 12 300 | 9 100 | -26 % | Pass |
| Femur at the hip lug, category 71, damage | 0.13-0.14 | 0.16 | +20 % | Pass; 0.35 at category 56 |
| Slew ring in roll-over at 765 kN, safety | 1.28 | 1.28 | 0 | **Method not valid, see M2** |
| Slew ring in roll-over at 1 054 kN | not checked | 0.97 | - | **Fail** |
| Slew ring at M2 (P2-0.7 loads) | 2.63 | 2.60 | -1 % | Pass, subject to the maker |
| Hip-lug pin to tibia; knee eye to flange, mm | 14; 14 | 18; 15 | +4; +1 | Pass |
| Underside with ballast, m | 1.12 | 1.12 | 0 | Pass |
| Step over valve cover; step inside walkway edge, m | 0.19; - | 0.19; 0.07 | 0 | Pass |
| ROPS plastic load, lateral, kN (needs 765) | 926 | 866-926 | 0 to -6 % | Pass |
| ROPS energy 155 kJ met at, mm (limit 362) | 176 | 176-187 | up to +6 % | Pass |
| ROPS vertical, kN (needs 1 500) | 10 472 | 10 472 | 0 | Pass |
| **ROPS longitudinal, kN (needs 612)** | 637 | 596-637 | up to -6 % | **+4 to -3 %: marginal** |
| Cab frame energy to contact, kJ | 362 | 362 (their curve, my sum) | 0 | Agree |
| Roll on 25 deg, cab downhill, kJ into cab edge | 1 580 (was 1 636) | 1 607 | +2 % | **4.4 times capacity: agree** |
| Roll on 15 deg, cab downhill, kJ | 1 169 | 1 190 | +2 % | Agree |
| Roll on 10 deg, cab downhill, kJ | not given | 987 | - | **2.7 times capacity** |
| Cab uphill on 25 deg, kJ | 232 | 233 | 0 | Agree |
| Corner pair lost on 10 deg, landing lean, deg | 25 | 27 | +2 | Agree |
| Roof, 11.6 kJ, dent, mm (210 available) | 35 | below 104 | - | Pass |

**Mesh checks.** Tibia free edge, mid: 255, 262, 265 MPa at 60, 40 and 25 mm (4 686, 9 043, 19 841 nodes). Coxa: 40 and 30 mm (9 758, 16 500 nodes) agree within about 5 % in the zones quoted. Bracket plate, mid: 251 and 243 at 45 and 32 mm (11 859, 21 878 nodes); its inner plate is less settled (455 and 571). Ankle neck: 1.46 and 1.48 at 3 and 2 mm. With no sideways load, the tibia model agrees with beam theory within 8 % (15.3 against 14.2).

## 3. Critical
**C1. The yaw brackets push on an 8 mm web with nothing behind it.**
- Each bracket has two 20 mm plates 0.14 m apart (`design.py:25`). One meets the deck. The other lands on the 8 mm side web, 0.14 m from the deck. A radial load of 1 752 kN per bracket goes in at W4.
- A checks the bracket only as a beam (`calc_frame.py:110-117`). No plate behind the second bracket plate appears in the checks or the mass list (`calc_frame.py:167-168`).
- My model (`fe_bracket.py`), W4: with one full bulkhead at the leg, that bulkhead carries 703-727 MPa and the web beside the inner plate 807-1 110. With three bulkheads: 270 and 357. At today's 315 kN the first case is still about 600.
- A 20 mm continuation plate 0.5 m deep cures the bulkhead (132) and most of the web (198 mid). **The bracket plates stay at 238-314 mid**, so they need more thickness or depth too.
- My model is kind: no yaw-cylinder slots, no weight from the machine.

**C2. The coxa and the yaw brackets occupy the same space.**
- Bushes 0.72 m apart and brackets 0.16 m deep leave 0.56 m between brackets. The coxa box is 0.62 m high (`design.py:11, 25`). **Overlap: 30 mm at the top and 30 mm at the bottom, on all eight legs,** before any thrust washer.
- A's own clash model holds both shapes: box to z +/-0.31 at `calc_linkage.py:38`, brackets from +/-0.28 at line 39. That pair is missing from the list tested (line 42), so "No fouling" (report line 136) is wrong.
- A coxa cut to 0.536 m to fit rises from 156-160 to 186-190 MPa at W4 by the same beam formula. Moving the bushes apart changes the frame depth.

**C3. The front of the coxa and its cylinder arms were not checked, and part has no support.**
- A checks the coxa as a closed box at r -0.21 only (`calc_leg.py:55`). Just ahead of that the box opens into a fork, and all load enters through two cheeks.
- My model (`fe_coxa.py`): cheek 206 mid / 240 face at W1, 255 / 291 at W4. Beside the closing-plate weld 228 / 250 at W4. Front of the top deck 403 / 472.
- **The cylinder arms stand outside the box.** The plates are at 0.252-0.270 and 0.392-0.410 m from the leg centre (`calc_linkage.py:40`); the box ends at 0.250. Nothing is shown under the outer plate. The cylinder force acts at 0.33 m, so each arm puts 81 kNm sideways into the cheek at W4. A checks only in-plane bending.
- With the cylinder force moved into the cheek plane, the front of the deck still shows 294 mid. Stress at the arm root itself depends on a detail nobody has drawn. I give no number for it.

**C4. The tibia check has a sign error and leaves out twisting of an open section.** This is the third missed peak in this part.
- `calc_leg.py:39` puts the centroid of the open part on the wrong side: the comment says the axis points inboard, but it points outboard. A's own linkage script puts the flange on that side. Changing only the sign in A's function gives 170 MPa instead of 149.
- From 0.12 to 0.92 m the tibia is open on one side. Sideways foot force twists and warps it. That doubles the free-edge stress; A's formula has no term for it.
- Plate model, free edge 0.62-0.76 m below the knee: W1 209 mid / 276 face; W4 265 / 350; W4D 344 / 456. At 315 kN: 224 / 296. Near the end of the opening (0.76-0.88 m) W4 reaches 356 mid.
- The free edge itself passes fatigue (14 300 h or more). **The butt weld from 23 to 12 mm plate at 0.92 m does not:** 319 mid / 496 face beside it at W4, and life 5 200 h on the mid stress but 2 400 h on the face stress (category 90). That zone depends on mesh size, so treat it as a failed detail, not an exact life.

## 4. Major
**M1. Ankle neck.** (a) A adds bending only (`calc_leg.py:93`). With axial force and shear, W4D gives 465 against 488 MPa: 95 % used. This, not the ankle socket at 88 %, governs W4D. (b) No fillet radius is given where the 95 mm neck meets the 180 mm ball. My solid model gives a peak 1.70 times nominal at 5 mm radius and 1.48 at 9 mm. A's category 125 allows about 1.25. Life becomes 2 300 to 3 500 h. If category 160 were justified it would be 4 900 to 7 400 h. The press-fit gauge sleeve in the bore adds fretting, also not considered.

**M2. Slew ring in roll-over is marked "Pass" on a method the maker does not allow.** I read the Liebherr catalogue. The ring's rating, weight and curve match A. Pages 59 and 62 say that above radial / axial = 0.25 only Liebherr can do the static check. **In roll-over the ratio is 3.4.** A flags only the milder M2 case (0.39). Also:
- The cab frame reaches 1 054 kN in D's own model, not 765. At that force safety is 0.97 with load factor 1.4, and 1.35 with 1.0.
- With the maker's 1.8 machine factor applied to the curve, use is 1.31 at 765 kN and 1.73 at 1 054.
- The catalogue lists 1.4 for "double-row" rings without excluding this type. The cautious reading is right.
- Normal walking at 21 deg lean gives 0.43, so it needs the maker's check too.

**M3. The W4D conclusion does not hold.** A says plate is 37 % used and yield needs a peak 3.2 times higher (report lines 77, 81). My models give, at W4D, 525 mid / 614 face in the coxa deck, 408-449 mid in the bracket inner plate even with better support, and 914 or more in the bulkhead, against 537. The factors: 1.1 on load for combination C is confirmed only by a search excerpt of a 2024 paper. **1.1 on resistance is not confirmed.** Welds usually carry a further reduction, which A does not mention.

**M4. A's filed results do not come out of the current master file.** Of the outputs I re-ran, only `results_ankle.json` is identical. Two scripts now give wrong answers without warning:
- `calc_ballast.py` counts the ballast in the mass list as well and reports **-3 262 kg needed, no blocks**.
- `calc_frame.py:38` adds 15 % growth to a list that already has it: 84.8 t of weight against 76.5 t of foot load. The rest is left on an end node. Spine W1 rises from 83 to 106 MPa.

**M5. D: a roll at 10 deg is not survivable either.** The rule "nobody on board above 10 deg" rests on not rolling, not on surviving. I tested the main case with momentum: a corner pair lost, the third leg on that side in the air. The machine lands on its frame corner at 27 deg and about 3 m/s and stays there; the motion left is 16 % of what would carry it over. **So the rule is supported for lost legs.** It is not supported for a bench edge or ground failure: 987 kJ goes into the cab against 362. D gives 25 and 15 deg only. State the 10 deg figure to the client.

**M6. D: hazards missing from both lists.**
- **The machine's own arm or drum hitting the cab, a leg or a ladder.** No row in `risk_register.csv` or `fmea.csv`, and no limit in SF10. F18 covers rock and people only.
- **Unexploded charges in the face.** The drum cuts quarry rock. Misfires do not appear anywhere in the project files. Quarries Regulations 24-29 (28 is "Misfires") are missing from D's law table (report line 174).

**M7. D: cab dust "Pass" conflicts with D's own source.** The 27 ug/m3 (report line 118) needs outside dust cut 370 times. D's source S-D19 records 2.5-84 for drills and 0-45 for dozers in the field. At 84 the same dust gives **119 ug/m3 in the cab; at 45, 222. The limit is 100 as an 8 h average.** Averaged over 4.8 h of cutting, that is 71 and 133. The 20 mg/m3 case passes at 24-44 even without averaging. Show it as open until measured.

**M8. D: some required levels and mitigations.**
- SF04 (lean), SF07 (belt) and SF12 (slope) use F1, seldom exposed. The operator sits in the cab all shift, and SF11 uses F2 for the same person. F2 gives level e by D's own graph. E reaches 6.3e-7 per hour for the uphill-shift part of SF04, which is level d. Tolerable while slopes are uncrewed; not if crews return above 10 deg.
- F07 (leg breaks) falls to 80 because of "180 MPa weld limit, fatigue design". Section 3 shows that is not achieved. Keep its earlier score of 180.
- D itself lists SF02b, the wind stop and recovery on 25 deg as not met. I agree with how it handles them.

## 5. Minor
1. D FMEA F07 says 0.84 million steps; A uses 675 000. F19 says ring factor 1.85; A now has 1.28 in roll-over.
2. ROPS longitudinal: 4 % spare by hand, minus 3 % if the hinges form at the member ends (1.55 m apart).
3. Hip-lug boss on the femur: category 71 is generous for a 250 mm boss. At 56, life is 14 200 h, so it still passes. Local web bending from the overhung pin is not checked.
4. Gaps of 13-18 mm at the hip and knee pass as geometry. No guard keeps broken rock out of them.
5. The radio stop has 100 m range and one maker page gives the receiver as IP30. A 600 m fence can put a corner more than 100 m away. Loss of link stops the machine, so this costs work, not safety.
6. The new 155 kN accidental tool force (INTERFACES P2-2.0) is not in A's checks.
7. `calc_slew_clash.py` took 83 s on the shared machine.
8. No price in A or D is a quotation: about GBP 0.96 M in A and 0.26 M in D are all estimates. They say so. The GBP 20/kg for welded and machined S690 is the largest single risk.

## 6. What I found right
- **D's roll-over conclusion is right and strongly enough worded.** Rebuilt independently, the energy differs by 2 %. No reasonable crushing of legs closes a gap of 4.4 times without proof.
- The law table is otherwise right where I read it: Annex IV items 19, 21, 22 and 23, own-use manufacture, the laboratory-only research exclusion, SI 2026/867 in force 20 January 2027, Pressure Systems regulation 8, and the Quarries Regulations numbers.
- **Named parts.** Liebherr ring: exists, data correct. Cattron Safe-E-Stop and Brigade BN360-300: exist (search results only).
- **D's filed results reproduce exactly.** I re-ran every script in a scratch copy at the current master files, `rops_fe.py` in its `base` case only. `stability_d.py` and `yaw_free.py` take about 80 s on the shared machine.

## 7. Repair first
1. Settle bracket spacing, coxa height and bushes together (C1, C2). 2. Close the tibia, or add ribs or a bolted cover, and move the butt weld (C4). 3. Put the cylinder arms over the cheeks, or give them their own box (C3). 4. Model coxa, tibia, bracket and neck in finite elements before any mass is frozen. 5. Send Liebherr the roll-over case.

## 8. Not checked
- EN 13001, EN 1993-1-9, ISO 13849-1, ISO 12117-2 and ISO 3164 at source. Hosts holding previews were blocked by the network settings; I stopped there.
- Real weld details, tolerances, residual stress, wear in grit, dynamics. My shell models have no weld shape, so weld-toe values are not hot-spot stresses.
- Torso frame, cab mounts, foot ribs, lifting points: read, not rebuilt.
- Visibility, escape times, noise and the vibration model: scripts read or run, not rebuilt. Seat weighting not verified.
- Fatigue sums use A's assumed step spectrum. If it is wrong, both answers are wrong.
- Makers' data for GGB, SKF, Dafo, Fortress and Magtrol.
