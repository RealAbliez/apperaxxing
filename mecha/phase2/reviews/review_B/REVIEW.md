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

# Recheck 1: leg structure by package G
**State read, 24 Dec 2026:** `G_leg_structure/report.md` 22:42, `design.py` 19:29, params P2-1.0, INTERFACES P2-3.6. Calculation only; nothing is built or tested. Package A's frame, torso and catcher are not in this recheck.

**How I checked.** G's plate outlines and thicknesses were read once as data (`g_dump.py`). Leg statics, whole-machine statics, meshing, stress evaluation, gait, fatigue sum and clash check are my own (`g_*.py`). G's modules are not used in the checks. My meshes are 18 to 28 mm at the worst corners against G's 36 to 60 mm.

## R1. Verdict
- **All four Criticals are closed.** The load paths now exist, nothing overlaps, and the tibia is a closed box.
- **Tibia, coxa and bay brackets survive a finer mesh and my loads,** with 1 to 3 % spare against 180 MPa at 373 kN. For the tibia this holds only if the knee pin sits without play in its eyes.
- **Two new Major findings.** N1: the 7 mm outer bulkhead of the standard bay reaches 210 MPa at W4, 17 % over the limit; G reports 143. N2: with a knee pin that slides in the tibia eyes, the tibia reaches 212 MPa, and its life at the top plate falls to a few hundred hours. No fit is specified. Both have simple cures.
- Otherwise fatigue lives and masses hold. The W4D stress limit is fair, but the 485 kN load is too low.

## R2. Round 1 leg findings
| Finding | Now | Evidence |
|---|---|---|
| C1 bracket plate on the 8 mm web | **Closed** | Bracket plates 158 to 175 MPa mid at W4 (were 243 to 314). Kingpin bulkhead 154 (was 270 to 727) |
| C2 coxa and bracket overlap | **Closed** | Clear by 17 mm (L3, L4), 15.0 (L1), 15.5 (L2) with true thickness. Thrust washers must fill this gap; none is drawn |
| C3 coxa front and cylinder arms | **Closed** | Coxa 174 at W4 (was 255 to 403) |
| C4 tibia sign error, open section | **Closed** | 178 at W4 (was 265). The butt weld at 0.92 m is gone |
| M1 ankle neck | **Closed on scaling only** | 110 mm neck instead of 95 cuts nominal stress by 1.61. My 465 MPa becomes 289; G's peak of 377 fits a notch factor of 1.3. No new solid model by me |
| M3 W4D factors | **Open** | See R6 |
| Minor 6, accidental tool force | Closed for the legs | G runs 200 kN |
| Minor 4, rock and hoses in the gaps | Open | No guard; hoses are not drawn |

## R3. Stress, theirs against mine
Mid-plate, MPa, at least one plate thickness clear of weld toes, as G defines it.

| Part and case | Theirs | Mine, coarse to fine mesh | Result |
|---|---|---|---|
| Tibia W1 | 134 | 133 / 135 / 142 (45, 25, 18 mm) | Pass |
| Tibia W4, pins tight | 173 | 166 / 168 / **178** | Pass, 1 % spare |
| **Tibia W4, knee pin sliding** | not reported | **212** (25 mm), face 422 | **Fail**, see N2 |
| Tibia W4D | 217 | 212 / 215 / 225 | Pass |
| Coxa W1, yaw 0 | 167 | 145 / 144 (45, 28 mm) | Pass |
| Coxa W4, yaw 0 | 174 | 172 / **174** | Pass, 3 % spare |
| Coxa W4D, yaw 0 | 259 | 225 / 225 | Pass |
| Bay L3/L4, highest bracket plate, W4 | 179 | 175 / 174 (32, 20 mm) | Pass, 3 % spare |
| Bay, lower deck, W4 | 178 | 160 / 158 | Pass |
| **Bay, outer bulkhead, W1** | 126 | 167 / **178** | Pass, 1 % spare |
| **Bay, outer bulkhead, W4** | 143 | 194 / **210** | **Fail** |
| Same, W4, this leg's load alone | 139 | 173 / 193 | **Fail** |
| Same, W4D | 188 | - / 272 | Pass on strength; buckling see N1 |

- **The rule matters.** At the weld toe itself the same mid-plate stress at W4 is 213 (tibia horn) and 235 (coxa arm plate). params.yaml line 55 calls 180 MPa the *weld* design stress. "One thickness clear of the toe" is written only in G's report. The lead should put it in the master file or withdraw it.
- **The passes rest on package E's released poses.** With 373 kN in any push direction at the same footholds, the tibia reaches 192 and the coxa 182. If E changes its gate, these margins go.
- Package E's pose file changed at 23:18, during this recheck (reach now 0.84 to 2.18 m). It moves my tibia and coxa results by less than 1 % (`g_poses.py`). G has not run it.
- **At 409 kN (88.6 t) my tibia gives 195.** G says the same.

## R4. New findings
**N1. Major. Standard bay, outer bulkhead at the yaw tray.** Place: x +/-0.4625 m, y 0.268, z +/-0.096, just outside the stiffened rim, where the 16 mm yaw tray lands on 7 mm plate (`design.py`, `blk2=.007`).
- G refines its mesh only within 0.42 m of the bracket (`fe_bay.py`, `build`). Elements there are about 120 mm, so the peak was missed.
- It is no artefact of one point: 18 mm from the rim edge I still get 194.
- G's own buckling use for this plate is 0.72 at 188 MPa in W4D. At my 272 it becomes 1.04, over 1.
- By simple scaling 9 mm gives about 163 MPa at W4. A wider thick rim out to y 0.45 would also do. **L1 has the same 7 mm rear plate and needs the same look.** L2 has 10 mm.

**N2. Major. The tibia depends on the fit of the knee pin.** G models the pins as "tight in rigid eyes" (report section 3). Then pin and cheeks work as a stiff portal against side load. No fit is given in the report, the parts list or the interfaces, and a pin changed on site normally has play.
- With both pins free to tilt in the eyes: 175 MPa at W1 and **212 at W4** (tibia horn, x 0.64 m), 422 at the cheek face. With only the lug pin free: 165. **So it is the knee pin.**
- Fatigue at the cheek to top plate weld (x 0.05 m): 8 400 h tight, about 190 h free.
- These are the two ends. The truth depends on the play: 0.05 mm over the 50 mm eye already allows 1 mrad of tilt, and I have not calculated the tilt itself.
- `fe_tibia.py` has this option ("free", called the lower bound of restraint), but the report gives no result for it.
- Cure: specify a pin without play (expanding or clamped), or stiffen the cheeks above the top plate and check with play. The coxa does not care: 174 either way.

**N3. Minor. Bay fatigue leaves out three loads.** `fat_factors` (`fe_bay.py` line 110) sets the opposite leg and the spine forces to zero and keeps the leg at yaw 0. The spine twist alone swings by about 940 kNm each step, because diagonal legs lift in pairs. At the side web under the end of the upper inner plate (x 0.30 to 0.35, z 0.306) life drops from 38 000 to 12 900 h. Still above 5 000.

**N4. Minor for G, for B and E to settle. Yaw cylinder lever.** The 0.32 m arm is used at every yaw angle (`fe_coxa.py` line 18, `fe_bay.py` line 55). The true lever is 8 % less at 23 deg and 19 % less at 35 deg.
- G's W4 loads need 337 bar at yaw 0, about 366 at 23 deg and 416 at 35 deg. Package B's yaw relief is 304 bar (B report line 122). **So a leg pushed hard sideways in W4 would turn, not hold.**
- If the cylinders could hold, the coxa arm plate would reach 196 MPa at 23 deg. At 304 bar it stays near 163.
- Normal gait on 25 deg with factor 1.3 needs 258 bar at 76.5 t and 286 at 85 t, so walking is covered.

**N5. Minor. Clash results.** `results_clash.json` (17:07) is older than `design.py` (19:29). My own check agrees with it except in one pose group: with the knee cylinder almost fully closed (reach 1.15 m, ankle 0.90 m below the hip pin) the hip-lug pin clears the tibia cheek by **4.4 mm**, under the 10 mm rule. G's W4 stress set contains such poses; its clash set does not. Raise the closed stop or shorten the pin. The coxa deck clears the femur flange by 8 mm at the open end of the hip stroke.

**N6. Minor. One load case dropped without a word.** `loads.py` line 33 leaves out "recovery on seven legs, one more lost", which reaches 410 kN in the same pose file. D-17 may justify it on 25 deg. The report should say so.

## R5. Fatigue, clash, mass
**Shortest life, h, class 100, factor 1.35:**

| Part | Theirs | Mine at 76.5 t | Mine at 85 t |
|---|---|---|---|
| Bay L3/L4, upper rib corner | 6 900 | 54 000 | 37 000 |
| Bay L3/L4, lowest anywhere I looked | 6 900 | 12 900 | 9 400 |
| Coxa, side box corner | 7 200 | 28 900 | 21 200 |
| Tibia, top plate, pins tight | 7 600 | 8 400 | 7 450 |

- G reads the stress exactly at the crossing of four plates, where a shell model is not reliable. I read it 7 to 11 mm away. **G's figures are on the safe side, not wrong.** I use the same assumed slopes, sharing and touchdown factors, so an error in those hits us both.
- **No root-two error.** Gait scatter goes in as fixed load steps (0.8 to 1.75 times 1.05 to 1.3) on the full stress range. There is no root-mean-square input.
- **One factor of two, without effect.** Chain ripple is described as +/-25 % but entered as a range of 25 %, not 50 % (`report_fe.py`, `fatigue`; A `spectrum.py` line 48). At my hot spots both values lie below the cut-off, so the damage is zero either way. With a sliding knee pin (N2) it would not be: correct it.

**Clash:** 142 poses of my choice for L3/L4, 31 each for L1 and L2, yaw to +/-35 deg. No contact. Closest besides N5: yaw barrel to side web 9.3 mm (G 10.0; my facets explain the difference).

**Mass from the plates, kg, theirs / mine:** tibia plates 459 / 460; coxa 707 / 710; femur 540 / 541; ankle forging 84.1 / 84.1; king tube 159 / 159; steel over the spine at L3/L4 895 / 897. L1 and L2: plate sums agree in size, trimming at the end plate and ring not repeated. **The plate share of the 2 787 kg a leg is confirmed.** Pins (389), bearings (34) and small foot parts are taken from the lists. Only 13 kg remain to the 2 800 allowance, about 0.5 %.

## R6. Is W4D, 485 kN against 537 MPa, fair?
- **The stress limit is fair, on the careful side.** It is a once-only load. 537 is 650/1.21, and 650 is the yield for plate over 50 mm; these plates are thinner (690, from knowledge). My highest mid-plate value is 272, G's highest hot spot 510.
- **The factor 1.21 is still not confirmed** from the standard (round 1, M3).
- **The load is too low.** D-45 gives 490 kN settled and 546 peak at 80 t for one wrong command on 25 deg. Scaled to 85 t that peak is about 580 kN, 1.2 times W4D. By scaling: plates 326 of 537, pass. Knee pin 658 of 661, nothing left. Bay side web buckling 0.89. N1 must be cured first. Either raise W4D or close D-45.
- **W4 at 180 MPa is the harsh rule.** At 409 kN these parts keep a factor of about 3.3 against yield. Failing there is failing a rule, not breaking. Changing it is the client's decision.

## R7. Not checked
Femur, ankle, foot socket and pin eyes by a new model; stresses in L1 and L2; solid models of weld corners; the real pin play; hoses; weld class and standards at source. My machine loads for the bay use an 80 t machine with two feet off the ground at a time.

# Method check of A revision 6
Read on 25 December, 05:30 to 05:50 UTC, on package A's files dated 05:27 and 05:28. This is a check of the method at the old loads, not a full recheck. "Data" below means A's stored unit stresses, load vectors and force histories. Balance, rainflow, joint finding, plastic check and shoulder model are my own code (`a6_*.py`). Three scripts rerun A's own load vectors, and say so in their first lines.

**Verdict: do not start the 90 t revision from this method as it stands. Correct A1 to A4 first.** The reading rule and the direction of the slew joint force are sound.

## Errors that would spoil the 90 t revision
**A1. Critical. The frame's fatigue sum leaves out cutting.**
- `calc_frame_fe.py:148-158` adds walking only (three gait cases). The 3 000 h of cutting are missing. A's older beam script has them (`calc_frame.py:120`); the shell model that replaced it does not. The report prints the result as "Frame, fatigue 5 000 h, damage 0.9" and does not say so.
- I put A's own force histories (`arm_history.npz`, the ones used for the torso) through the ring into the frame, feet in balance, same class 90 and factor 1.35 (`a6_framecut.py`):

| Place | Walking | Cutting, worst force line kept | Cutting, mean of 8 lines |
|---|---|---|---|
| Bulkhead 0.15, (150, 749, 1969), arm straight ahead | 0.05 | **3.6** | 1.7 |
| Ring gusset, (570, 872, 2088), straight ahead | 0.02 | **3.6** | 1.4 |
| Deck stiffener, (1830, 350, 1343), straight ahead | 0.03 | **3.2** | 1.4 |
| Ring gusset, arm kept at 40 deg | 0.02 | **12.4** | 6.1 |
| Bulkhead 0.15, opening corner (150, 179, 1787), 40 deg | 0.22 | **6.9** | 2.8 |

- The limit is 1. So the frame fails under the ring, at places A's sum shows as almost unloaded. The true figure for a mix of slew angles lies between the rows; a slew-angle share must be agreed.

**A2. Critical. Most of "W4 with package G's pose loads" is physically impossible.**
- `calc_frame_fe.py:54-70` gives one leg a released pose at 373 kN and lets the other feet take up the difference by least change, with no check that they still press on the ground.
- A's own log prints "least vertical load left on any foot -225 kN" (`ffe110f_final.txt:3`). The report does not mention it. **2 900 of the 3 488 cases have a foot pulling on the ground,** 1 665 by more than 50 kN. In 2 029 cases another standing foot pushes sideways with more than 0.7 of its load.
- These cases govern. Largest mid-plate stress outside the crossing plates, toes included, all cases / only cases where no foot pulls (`a6_posed.py`): bulkhead 3.40 150 / 98; bottom deck 209 / 153; top deck 181 / 152; hoop zone 254 / 192; side web 226 / 210.
- So the four plates that "fail at 90 t" (report section 2) are partly a product of the method, and steel would be added for it. Do not simply drop the cases: only 577 remain, too few to size on. Take all eight feet from the same instant, with no foot pulling and friction kept.

**A3. Major. In-plane butt welds are treated as unwelded plate.**
- `read_toe.py:29` finds a weld only where plates cross at an angle. `calc_torso_fe.py:124` then gives class 125 to everything else. 2 085 torso elements lie beside a joint between two plates in one plane; 1 280 of them touch no crossing plate either.
- Worst: base plate 28 mm against the 45 mm ring seat, (-49, 31, 2303). A: 9 248 h as "free plate". **At class 90 it is 1 899 h of 3 000,** which A's own log shows as damage 1.58. Other side, (1700, 707): 2 125 to 3 230 h depending on which thickness counts.
- If ring seat and base plate are cut from one piece, class 125 is right. No drawing or parts list line says so (`bom.yaml:327` calls it a weldment).

**A4. Major. The fatigue stress is not read at the toe.**
- The torso takes the first integration point outside the crossing plate, wherever the mesh puts it. Class 100 is meant for the stress carried on to the toe (0.4 t and 1.0 t), as package H does.
- Read that way, weld leg still left out, class 100, worst line (`a6_torsohot.py`): shoulder rib (2110, -328, 2582) **1 527 h**; front cab beam root web (1658, -421, 2932) **1 529 h**; lift lug plate (1795, -530, 2326) **2 287 h**, A 6 177; eye block at the strap (2125, 426, 2601) **2 594 h**; cross plate (218, -551, 2326) 2 917 h, A 20 855. A lists rib and web as "above 7 900 h". Leaving out the weld leg is cautious, so expect somewhat better with it, but five places need a proper hot-spot reading.
- The frame has the same weakness, with elements up to 98 mm.

**A5. Major. Wrong range formula in the frame.** `calc_frame_fe.py:156` uses half the larger stress range where half the SUM of the two belongs. With two equal ranges it reads half the true value. With the right range (`a6_framefat.py`, which first repeats A's 0.86) the deck inside the ring has damage **1.02, a fail,** and bulkhead 1.85 goes from 0.17 to 0.32. At 90 t the walking part alone rises by (90 / 76.5)^3 = 1.6.

## 1. Reading rules
- **D-53, static, 180 MPa: right.** Toe at the plate surface without the weld leg is on the safe side.
- **D-68, static: right.** Both sides of the crossing plate are still read.
- **D-68, one-time loads: right for the plate, not for the joint.** The hidden stress is a real force entering the weld. Example: torso middle base plate, 829 MPa on 48 mm at (1651, 525) is about 40 kN per mm of weld; 484 is read next to it. Only 2 or 3 elements are concerned. The solid model asked for in D-68 is needed, and a check of the weld throat with it.
- **D-68, fatigue: right only together with A4.** It moves the main plate at (1618, -300, 2954) from 521 to 5 736 h at class 100. Extrapolated to the toe I get 6 118 h, so here A's result holds.
- **"Mid-plate 650 and surface 975, once": each is fair alone, not both together.** 1.5 is the full plastic bending of a plate without pull. With pull, (mid / 650)^2 + bending / 975 must stay under 1. Results outside the crossing plates (`a6_plastic.py`, `a6_plastic_frame.py`):

| Roll case | A reports | True section use |
|---|---|---|
| Torso, sideways, hook zone plate (1553, -549) | 484 of 650, 818 of 975: 16 % left | **0.99** |
| Frame, joint lengthways, bulkhead 1.85 | 543 and 698: 16 % left | 0.87 |
| Front feet, on its back, (-559, 1003, 1275) | 627 of 650 | 0.96 |

Nothing fails at 80 t, but the torso has no reserve. Buckling at these stresses is not checked. Yield for plate over 50 mm is from knowledge.

## 2. Loads into the frame
- **Sign confirmed.** In package D's `roll3d.py:168-176` the joint force is the mass of the slewing part times (acceleration plus gravity) less its own ground forces, so + is the frame pushing the torso up. In A's stored cases vertical force over vertical acceleration gives 22.0 to 23.3 t each time, the mass of the slewing part. **3.45 MN presses; it does not pull.**
- **1.17 MN is not the largest pull for the next issue.** D's newest file has at 90 t 1 374 kN in the rolls and **1 668 kN in a forward fall (its case "blade hard"),** with 1 247 sideways, 3 981 kNm overturning and 1 197 kNm twist at the same moment. A's `calc_roll_joint.py:32` runs starts up to 0.3 rad/s only and has no forward fall.
- Sideways at 90 t is 3 361 kN (3 245 at 80 t). In proportion the catcher goes from 569 to about 589 MPa against 573, and the torso plate goes over 1.
- **Roll frame feet:** forces, the 1.25 for strong steel and the balance through the machine's inertia agree with D's file. D gives the reaction on the tubes, so the sign on the frame is reversed; this does not change the stress. D's frame for 90 t is a new one.
- The 373 kN is fixed in `calc_frame_fe.py:56`, and package G's `loads.py` has changed since. Set it, or the next run mixes old and new.

## 3. Torso fatigue set-up
- **Scatter:** the missing root 2 is now in package H's model (`dyn.py`, function `drive`), and A uses it. Closed.
- **Worst force line for the whole life:** cautious. At the eye block the mean of the lines is about 2.4 times longer at class 100.
- **Damping 8 % is an assumption.** At 5 % the eye block falls from 2 923 to **2 399 h**. Show both, as package H does.
- **Free ground edge 125:** fair for the eye block, which is a cut edge there. **Class 100 at welds:** fair only for full penetration, welded from both sides or ground, with A4. Closed boxes (lift base, rake post) can hardly be welded from inside; their roots need class 71 or lower. All classes from knowledge.
- The frame uses class 90, the torso 100, for the same kind of joint. Choose one.
- Loose pins: still not run, and they decided package G's tibia.

## 4. Round 1 findings on frame, torso and catcher
| Finding | State |
|---|---|
| C1, nothing behind the yaw brackets | Closed by G's bays (Recheck 1); the 268 MPa at the end of A's zone is the new open point there |
| C2, coxa against brackets | Closed |
| M2, slew ring in the roll | No longer relevant for the roll: the catcher carries it alone. **Open** for work and walking (ratio 0.29 to 0.53, seat 0.26 to 0.54 mm against 0.23), Liebherr |
| M3, factors 1.1 x 1.1, weld reduction | **Open,** still "not read at source" (`sources.md`, S-A17) |
| M4, ballast counted twice, 15 % growth | Closed: `calc_ballast.py:11`, `legforce.py:19` |
| Accidental 155 to 200 kN | Closed |
| Torso, not checked in round 1 | Now has a model; A3 and A4 open |

## 5. Torso shoulder by my own model
Own mesh and solver files, A's outlines as data, held at the ring seat, pins as steel beams tight in both eyes (`a6_shoulder.py`).

| Eye block edge, left, x 2.18, z 2.61 | A | Mine, 25 mm | Mine, 14 mm |
|---|---|---|---|
| Largest stress range, MPa | 82 | 83 | 87 |
| Life at class 125, h | 2 923 | 2 864 | 2 419 |
| Stress per 100 kN of upright lift force, MPa | 5.8 | 5.8 | 6.1 |

- **A's shoulder model is confirmed.** But 28 mm elements are too coarse for this corner: the shortfall is about 4 % in stress, not 1 %.
- Static at M2 (four force lines only): cheek 43 mid, 97 surface; A 52 and 76. Far under 180.

## 6. Not checked
Catcher stresses by an own model; cab roll-overs; lifting; bays at 90 t; buckling; real weld sizes; the joint between the two halves of the lip ring; standards at source; slew angles between 0 and 40 deg in A1; force lines out of H's set.

---
# Review of package D's roll frame at 90 t

**Read:** `D_cockpit_safety/report.md` of 25 Dec 06:03, `roll3d.py`, `frame_study.py`, `roll_frame_fe.py`, `rops_fe.py`, `calc.py` and their json files (05:30 to 06:03), params D-72. Geometry, contact points and masses are read as data (`d1_data.json`). All calculation, no test.

**My models.** (a) `d1_pads.py`: own rigid roll-over with D's pad forces. (b) `d1_roll.py`: **the whole frame, 180 to 290 large-turning tube elements with plastic hinges, rides on the rigid machine and meets the ground tube by tube.** No pad force is assumed. Three steel laws: 0 no folding (as D's beam model); 1 wall folding (own estimate from tube shape); 2 folding, and a tube tears at a hinge turn of 0.1 rad. Law 1 and 2 are estimates. They show direction, not a proof. Results: `d1_worst_results.txt`, `d1_other_results.txt`.

## Verdict
**Zero touches is a result of D's pad model, not yet a property of the frame. D-72 should not be frozen.** With perfect tubes the frame does its job in every one of my 11 runs up to 0.3 rad/s. It fails in the forward fall to the right at 0.6 rad/s, a case D counts as clear. With folding walls it also fails inside the 288 set. With joints that tear at 0.1 rad it failed in all 8 runs tried.

| # | Item | Severity | Verdict |
|---|---|---|---|
| D1 | Forward fall to the right front, 0.6 rad/s | **Critical** | Cab hit, also with perfect steel |
| D2 | Pad force kept constant to 2.9 m, measured to 0.9 | **Critical** | Not supported; decides the result |
| D3 | Folding and tearing of S960 | **Critical** | Frame passes only if welds hold; test first |
| D4 | "No touch" is measured to flat ground, tube thickness left out | Major | Gap is 0.03 m |
| D5 | Foot forces for package A | Major | Not the largest; see table |
| D6 | Cab needs no roll load once the outer frame is the ROPS | Major | Right on paper, wrong as protection |
| D7 | Slew joint pull 1 668 kN | Confirmed | Keep it |
| D8 | Cab 12.5 mm wall, roof | Confirmed | Reserve 7 to 9 %, not 11 to 12 |
| D9 | Mass centre, inertia, friction | Confirmed | Little effect |

## 1. The same rolls by my own models
**With D's pad forces I get D's answer:** 0 of 288 rolls and 0 of 42 forward falls touch. Largest crush 2.87 m (D 2.94), pad force 4.9 MN (D 5.4). At 6 % weaker I get no touch and 0.12 m left; at 15 % weaker 2 of 144 on 10 deg; at 30 % weaker 17 of 144, up to 121 kJ. So D's program is right. The question is the pad force itself.

**Tube by tube, 10 deg slope, no arm:**

| Case | No folding | Folding | Folding and tearing at 0.1 rad |
|---|---|---|---|
| 45 deg, 0.3 rad/s (D's graze) | clear, 1.6 m | clear, 1.6 m | **hit, 154 kJ** |
| -45 deg, 0.3 | clear, 1.5 m | clear, 1.4 m | **hit, 290 kJ** |
| 135 deg (back left), 0.3 | clear, 1.7 m | **hit, 88 kJ,** and a tube 0.8 m inside the cab space | **hit, 392 kJ** |
| 225 deg, 0.3 | clear | clear | **hit, 104 kJ** |
| -150 deg, 0.3 | not run | **graze** | not run |
| **-30 deg (front right), 0.6** | **hit, 149 kJ** | **hit, 176 kJ** | **hit, 229 kJ** |
| -45 deg, 0.6 | **hit, 113 kJ** | clear, 0.18 m | not run |
| 30 deg, 0.6 | clear, 0.23 m | clear, 0.34 m | **hit, 278 kJ** |

- If a tube only tears at 0.3 rad, 135 deg is still hit (379 kJ) and 45 and -45 deg are clear. **So the stretch the joints can take decides the result.**
- A finer mesh and time step keep both hits: -30 deg without folding 223 kJ; 135 deg a graze, with the tube still 0.8 m in the cab space.
- Falls within 5 to 10 deg of 135 give very different ends (2.0 m left at 130, a tube in the cab space at 140). **288 rolls on a 15 deg grid with one steel law cannot prove zero.**
- Straight sideways rolls are very good: the frame hardly yields and the machine stops at 74 to 89 deg.
- The contact of a tube with the cab is not in D's model nor in mine; I only see that the tube is there.
- 0.6 rad/s equals the mass centre dropping about 0.5 m before it tips; 0.3 about 0.13 m. A trip at 0.5 m/s gives only about 0.04. **0.3 is a cautious start for a trip or a lost leg; 0.6 is a collapsing edge.** The client must say whether 0.6 belongs to the test. D has already included it.

## 2. Is the pad model sound?
Mean force in kN, `d1_long.py`, against D's constant (0.8 x mean of the first 0.9 m, `frame_study.py:10-13`):

| Push | D's constant | 0 to 0.9 m: no folding / folding | 0.9 to 1.5 m | 1.5 to 2.4 m |
|---|---|---|---|---|
| Sideways, mid pad | 909 | 960 / 725 | 716 / 377 | 728 / 688 |
| Sideways, rear pad | 447 | 553 / 745 | 254 / 123 | 254 / 191 |
| Sideways, front pad | 749 | 884 / 708 | 1 011 / 792 | 668 / 706 |
| 45 deg down, mid pad | 1 115 | 1 038 / 668 | 812 / 389 | 840 / 427 |
| 45 deg down, rear pad | 447 | 469 / 277 | 350 / 156 | 409 / 103 |
| On its back, both front pads | 1 790 | 1 475 / 1 467 | 923 / 614 | 782 / 413 |
| Pitch back, both rear pads | 798 | 884 / 685 | 481 / 243 | 472 / 265 |
| Pitch forward, front pad | 1 043 | 1 267 / 832 | 1 273 / 818 | 597 / 447 |

- **Up to 0.9 m and without folding the 0.8 is fair** (-18 to +24 %). But D's own finer mesh already uses 0.82 to 0.86 of it (`frame_study.py:10`). Nothing is left for folding, welds or tolerance.
- **Past 0.9 m the constant force is wrong.** D's own curves end at 409 of 1 341 kN (rear, sideways) and 302 of 2 231 (rear, 45 deg). The runs use pads to 2.9 m. With 60 % of the force after 0.9 m and 35 % after 1.5 m, D's pad model gives **29 touches in 144 rolls on 10 deg, up to 231 kJ, and 8 in 21 forward falls, up to 331 kJ.**
- In D's favour: the real first peak is higher than the constant force, and more tubes than the six pads reach the ground. That is why the tube-by-tube result is better than this. The pad model is therefore wrong both ways. **Replace it by a coupled model; do not tune it.**
- **Strain.** D's own curves pass 0.1 within 0.1 to 0.3 m of push at the mid pad and pitching forward (`roll_frame_fe.json`), and reach 0.5. S960 breaks at about 0.10 in a tensile test, with even stretching of only 3 to 6 % (from knowledge). In the soft zone beside a weld it concentrates on a strip a few wall thicknesses wide. The hinges sit at the welded joints, the worst place. Taking 90 % of the yield covers strength, **not stretch.**
- **Folding.** At 960 MPa only the 200 x 16, 160, 120 and 90 mm tubes are class 1. The 200 x 10, 180 x 8.8, 150 x 7.1 and 130 x 6.3 are class 2; 180 x 8, 140 x 6.3 and 110 x 5 class 3; **150 x 6.3 (front rail) and 130 x 5 (rear cross) class 4.** A tube below class 1 may not be counted on to turn as a plastic hinge. My folding law takes 20 to 41 % off the energy to 0.9 m in six of the eight pushes.
- **How likely are pads 6 % weaker? Not rare: expect it.** With folding, 6 of my 8 pushes are 14 to 40 % under D's constant. For it: mill steel usually comes 3 to 8 % over nominal (from knowledge).
- **Weight of reserve.** To stand 15 % or 30 % weaker pads the frame must be 1.18 or 1.43 times as strong. Scaling every tube in size and wall: **about +0.65 t or +1.5 t.** Thicker walls only: +1.0 or +2.4 t, but these fold less. Run tube by tube with folding: +18 % wall cures the back-left case (2.1 m left). **It does not cure the front-right fall (125 kJ); +43 % leaves 0.05 m.** So that case needs a different shape near the right front, not weight. The feet and package A's frame grow with it.
- **Better than more S960:** a tough steel with 14 % or more stretch (S690 with matching welds, or S500) at the joints, joints stronger than the tubes so that hinges form outside the weld, and class 1 walls. Then the break test.

## 3. Assumptions
| Change, D's pad model on 10 deg | Touches | Smallest gap, m |
|---|---|---|
| As D | 0 | 0.03 |
| Friction 0.4 / 1.0 | 0 / 0 | 0.44 / 0.08 |
| Mass centre 0.15 m higher | 0 | 0.04 |
| Mass centre 0.3 m forward / back | 0 / 0 | 0.16 / 0.29 |
| Inertia +15 % | 0 | 0.03 |
| All rolls started at 0.6 rad/s | 0 of 48 | 0.09 |

- **Mass centre:** D (0.28, 2.36 m high); from the present part masses, no ballast, I get (0.22, 2.33) at 86.3 t. Good. The old list scaled to 90 t is acceptable. D has no friction or mass-centre runs for this frame (`frame_study.json`, set 108); these close that gap for the pad model.
- **Legs holding or giving way:** the worst runs are mostly with legs holding, as D says.
- **Rock (Major, open).** Ground is flat and hard. D's smallest gap to flat ground is 0.03 m and the next four 0.20 to 0.35 m. A crushed 150 mm tube is not counted, and **a 0.3 m stone under the cab touches it.** In the coupled model without folding the gap is at least 0.6 m up to 0.3 rad/s. Either state "flat ground" in the claim or require at least 0.4 m gap.

## 4. Slew joint
D 1 668 kN pull (10 deg, 30 deg, 0.6 rad/s, blade holding). My rigid model, same falls, 10 ms average: **1 472** with the blade holding (at -25 deg; with 914 sideways and 3 472 kNm), 1 144 with it giving way. Tube by tube: up to 1 310. Simple check: 5.4 MN on 90 t gives the 24 t slewing part 1.44 MN, plus its weight 0.24 = 1.68 MN. **Right size and sign, on the safe side. Use 1 668 for package A.** It falls at a different moment from the 3 361 kN sideways (mine up to 2 862).

## 5. Cab as second barrier
- **12.5 mm wall meets the ISO 3471 figures at 90 t.** With the rounded corners of a real tube (D uses sharp ones, `calc.py:21`): 963 kN sideways against 900 (**+7 %**, D +11), 784 lengthways against 720 (**+9 %**, D +12). 341 kJ before the operator space against 183. 14.2 mm gives +18 and +20 % for D's 135 kg: worth it. Roof 35 mm dent: same as D.
- **Outer frame as ROPS.** My pushes on the frame reach 900 kN sideways at 28 mm (mid pad; peak 1 571 even with folding), 183 kJ at 124 mm, 1 765 kN down and 720 kN lengthways at 52 mm or less, or 148 mm on the front pads. **So it would meet the three loads one by one,** not yet run in sequence. D's "909 against 900" is too modest: it compares a mean with a peak.
- **But that does not clear the cab.** 183 kJ is about a tenth of what a 10 deg roll puts into the frame (up to 2 to 3 MJ here). The standard does not cover excavators and stops at the test load. With folding, my runs put a tube into the cab space or the cab on the ground at 800 kN a corner. **Decision proposed: the cab keeps its own full ROPS proof at 90 t as a requirement,** not as an extra. The 422 kJ (341 to 352 by hand) would cover most hits above, except that a tube may strike between the posts, where only cladding and glass stand.
- Whether an approved body accepts the outer frame as ROPS for a slewing cab is open.

## 6. Foot forces for package A
D takes the forces at the moment of the pad peak in nine slow pushes on one pad or pair (`calc.py`, `base_at_peak`), times 1.25. Rolls load several pads and hit fast. My rolls, 5 ms average, **before** the 1.25:

| Largest at one foot, kN | D before 1.25 | D's list (x 1.25) | Mine, no folding | Mine, folding |
|---|---|---|---|---|
| Mid, vertical | 3 492 | 4 365 | 3 705 | **4 867** |
| Mid, sideways | 2 203 | 2 754 | 2 458 | 2 597 |
| Mid, lengthways | 444 | 555 | 656 | **1 096** |
| Rear, vertical | 1 834 | 2 292 | **2 960** | 2 037 |
| Rear, sideways | 1 418 | 1 772 | 979 | 1 359 |
| Rear, lengthways | 1 310 | 1 638 | 1 405 | 1 315 |

- **Mid vertical and lengthways and rear vertical are too low;** the rest is fair. Proposed until D reruns, 1.25 included: mid **6 100 / 3 250 / 1 400, rear 3 700 / 1 800 / 1 750.** The vertical values are short peaks in forward falls; my tube mass and ground stiffness make them uncertain by perhaps 20 %.
- The four feet act together, up and down at once on one hoop (3 412 up on one side, 3 412 down on the other when pushed sideways). Package A needs sets of four, not single maxima.
- A frame made stronger raises them in proportion.

## 7. What closes this
1. D: coupled frame and roll model with folding and a stretch limit, 5 deg steps round 135, -150 and -30 deg, tube contact with the cab.
2. New shape near the right front; class 1 tubes; joints stronger than tubes.
3. One joint broken first (cheap: mid pad node, 45 deg down), then the whole frame. Push to **2.5 m, not 0.9** as in the report's test 1, or limit the claim to 0.9 m of crush.
4. Client: is 0.6 rad/s part of the test, and flat ground?

## 8. Not checked
All 288 rolls tube by tube (each takes about a minute); torso slewed; arm helping; fit and clearances of the frame; bolts and welds of the feet; the cab in the full load sequence by finite elements; ISO texts at source; my folding law against tests; a shell model of one joint.
