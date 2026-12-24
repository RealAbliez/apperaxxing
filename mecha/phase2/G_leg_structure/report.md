# Package G: leg structure, frame bays, ankle
24 December 2026. Everything here is calculated with shell and solid finite elements (gmsh, CalculiX); nothing is built or tested. All dimensions: `design.py`. "Mid-plate" is the stress in the middle of the plate, "face" adds bending, "hot spot" is the stress at a weld toe.

## 1. Decision summary
- **All parts of this package pass W1, W4 and W4D for foot loads up to 373 kN, and all pass 5 000 h except the foot socket, whose fatigue has not been run.** Margins at W4 are 1 to 4 %, no larger than the mesh error. That load belongs to a machine of about 80 t. **At today's 88.6 t the lost-leg load is 409 kN (package I), and coxa, femur, tibia and bays then reach 189 to 196 MPa: they fail the 180 MPa limit.**
- **Mass: 2 787 kg per leg** (allowance 2 800), plus 4 kg for a hose block bracket. **Bays: 895 kg at L3 and L4, but 973 at L1 and 969 at L2. These two are over the 930 kg allowance and need the lead's yes.** All eight: 7.46 t.
- **Found late and cured: the bays at L1 and L2 were not sound.** The standard bay was used there too. In package A's whole-frame model with my leg loads L2 reached 622 MPa at W4. Both now have their own design (section 4).
- **Fails, not mine:** package A's 10 mm spine plate just behind the bays, 0.72 to 0.9 m from the station, reaches **198 to 218 MPa at W4** under my pose loads (section 7).
- **Ankle height is not consistent between packages** (section 6).

## 2. Results at the finest mesh
Highest value per part, MPa. Limits: mid-plate 180 for W1 and W4 at least one plate thickness clear of weld toes; W4D 537 (yield 650 / 1.21); life 5 000 h.

| Part | W1 mid | W4 mid / face | W4D mid | Hot spot W4 | Shortest life, h | Margin W4 | What governs |
|---|---|---|---|---|---|---|---|
| Coxa | 167 | 174 / 222 | 259 | 355 | 7 200 | 3 % | W4, W1 close behind; fatigue at box corners |
| Femur | 149 | 176 / 181 | 228 | 274 | 13 800 | 2 % | W4 |
| Tibia | 134 | 173 / 213 | 217 | 251 | 7 600 | 4 % | W4 in the cheek; fatigue at the top plate |
| Bay L3, L4 | 145 | 179 / 215 | 240 | 261 | 6 900 | 1 % | W4; fatigue at the upper rib |
| Bay L1 | 151 | 177 / 224 | 234 | 268 | 10 100 | 2 % | W4 |
| Bay L2 | 142 | 177 / 214 | 235 | 277 | 10 700 | 2 % | W4 |
| Ankle neck, forging | 239 peak | 276 peak | 377 peak | - | 98 000 | - | W4D and stud tilt (38.8 of 39.6 deg used) |
| Foot socket | 130 | 178 | 231 | - | not run | 1 % | W4; local peaks 218 at rib and cup corners |

- Stiffness governs nowhere. Accidental 200 kN at the tool, M2, released and lost-leg poses give at most 136 MPa in coxa, tibia and femur.
- **Local yielding:** none at mid-plate. Hot spots in W4D reach 510 MPa at the coxa front flange, below yield (650).
- **Pin eyes** (formula, `eyes.py`): net section at most 154 MPa in W4; life over 1 million h.
- **Buckling:** 24 panels checked, highest use 0.74 (side web). Rule from knowledge, TO VERIFY.
- **Clash:** every pair of 844 tested in 1 034 released poses and +/-35 deg yaw: none under 10 mm; closest 10.0 mm, yaw cylinder barrel to frame web. L1 and L2 bays: also none (325 poses). **Hoses are not checked: no package has drawn the leg hose runs.** Neighbouring feet at 50 deg closing: about 0.22 m by hand.

**Mesh check, W4 mid-plate, MPa**

| Part | Coarse | Middle | Fine |
|---|---|---|---|
| Coxa 56 / 50 / 40 mm | 181 | 177 | 174 |
| Femur 62 / 50 / 40 | 220 | 175 | 176 |
| Tibia 56 / 45 / 36 | 187 | 174 | 173 |
| Bay L3, L4 92 / 75 / 60 | 255 | 185 | 179 |
| Bay L1 80 / 70 / 60 | 183 | 169 | 177 |
| Bay L2 80 / 70 / 60 | 180 | 176 | 177 |
| Ankle neck W4D peak 6 / 4 / 3 | 378 | 378 | 377 |

The two finest agree within 5 %. The middle mesh of the standard bay gives 185, over the limit; the finest gives 179. The coarsest bay and femur meshes are too coarse at plate corners. Life moves more than stress: coxa 4 900, 5 500, 7 200 h from coarse to fine.

## 3. Method and what is simplified
- **Check of the method:** box cantilever against formula: bending +2 %, torsion -6 %, tip movement +1 %.
- **Loads:** W1 263 kN with 0.47 sideways, any direction, reach 1.30 to 1.87 m at every depth. **W4 373 kN with 0.38: only in package E's released poses (280 bar rule), each pose with its own load direction, both leg sides.** W4D 485 kN on the full grid, in case that limit fails. Bays also carry the section forces of the whole machine and the opposite leg.
- **Several load steps in one CalculiX job: checked, as package H warned.** Every step was also run alone for coxa, tibia, femur, bay, ankle stud and socket: **stresses are identical.** Some displacements at plate edges are wrong from the second step on (up to 2.4 times the largest true value). No result here uses them, so nothing had to be rerun (`fe_steps.py`, `results_steps.json`).
- **Modelled simply:** pins are beams, tight in rigid eyes; bushes are point supports; bolts, weld metal and pin clearance are left out. Welds count as full penetration with ground toes, class 100 at the hot spot, factor 1.35 (TO VERIFY).

## 4. How the faults were cured (`load_paths.png`)
- **Brackets:** ribs and inner plates now land on two full bulkheads 100 mm either side of the kingpin and on plates behind the web. The deck-level plate runs on into the frame as a thick insert.
- **Coxa:** 0.56 m high instead of 0.62, in 0.60 m between the brackets. Both lug plates of each hip cylinder run down unbroken as cheek and outer web of a closed side box.
- **Tibia:** closed box with a sloped inner wall and a diaphragm at the fold; no butt weld at 0.92 m.
- **Ankle:** 110 mm neck with 16 mm fillet in one forging with ball and stud; cup 320 mm outside.
- **Femur:** knee-cylinder bracket at 1.66 m cut in one piece with the webs.
- **L1, R1:** inner bracket plates ended 6 mm from the end plate; they now stop 50 mm short. Yaw trays are welded to the end plate over 0.24 m instead of 0.10. The end plate is 28 mm round the cylinder window.
- **L2, R2, under the slew ring:** the bulkheads are cut for the slew crank, so they lacked a top flange, and the rear end of the yaw tray landed on nothing. The upper tray now runs between the bulkheads as their flange. A half-height bulkhead 0.46 m behind the station carries the rear tray ends. Its top is at z +0.08 m; the crank passes at +0.12.
- **Second check in package A's whole-frame model** (scratch copy, 110 mm mesh, my W4 loads, weld toes not left out; `results_whole_frame.json`), before and after, MPa: L2 kingpin bulkhead 622 to 192, L2 yaw tray 446 to 155, L1 web 654 to 216, L1 yaw tray 378 to 183. What stays above 180 there lies at weld toes, in the pin-eye rings, in the bracket plates (it shares the bush force equally between them), or where it has thinner plates than mine; the fine models give the values in section 2. L3 and L4 did not change.

## 5. Mass
| Per leg, kg | Femur | Tibia with ankle forging | Coxa | Foot | Pins (A) | Bearings (A) | Total |
|---|---|---|---|---|---|---|---|
| | 666 | 549 | 878 | 272 | 389 | 34 | **2 787** |

- **Bay, over the bare 10 mm spine, kg:** L1 973, L2 969, L3 895, L4 895 a side; plus 17 kg of valve bank shelves. Package A had 562.
- **Pin sizes that force mass:** the pins are 389 kg a leg. The kingpin works at 65 % and the hip-cylinder base pins at 56 % of their limit. A 130 mm bore in the kingpin saves about 9 kg each (estimate). The kingpin also sets the king tube, 159 kg.
- **For information only, not adopted.** If W4 were judged at the static limit of EN 13001-3-1 (650 / 1.1 / 1.1 = 537 MPa, factors from knowledge, TO VERIFY), with W1, fatigue and W4D unchanged: femur 628, tibia 507, coxa about 872, so **about 2 700 kg per leg (-85) and 839 per standard bay (-56).** Fatigue then governs coxa and bay (5 540 h), W1 the rest. That is the client's decision.

**Study, asked for after this design: how light with the welds moved out of the peaks and no limit relaxed?** (`lighten.py`; not the present design.) Plates machined to a smooth thickness, at least 8 mm, sized element by element until W1 and W4 stay under 180, W4D under 537 and life over 5 000 h.

| Part | Now, kg | Calculated lower bound, kg | W4 mid, MPa | Life, h | I would count on, kg (judgement: half the gain) |
|---|---|---|---|---|---|
| Coxa | 878 | 753 | 177 | 5 400 | 815 |
| Femur | 666 | 531 | 180 | 11 500 | 600 |
| Tibia with ankle forging | 549 | 438 | 178 | 5 700 | 495 |
| Standard bay | 895 | 668 | 177 | 17 200 | 780 |

- **Leg 2 787 to about 2 600 kg (bound 2 416), bays 7.46 to about 6.5 t (bound 5.6; L1 and L2 were not run and are assumed to save as much as the standard bay). Together about 2.4 t, bound 4.8 t.** Package I already counts 0.42 t of this.
- **The gain comes from tapering, not from moving the welds.** W4 at 180 MPa governs plain plate as much as welds, so moving a weld alone gives almost nothing.
- **Package I's 431 kg tibia is not a like-for-like figure:** it allows 400 MPa in unwelded steel in W4, where my brief says 180.
- Not shown: true stress inside machined corners (class 125 with a notch factor of 1.2 assumed; more lenient than the weld class used in section 2), the remaining long weld, buckling at 8 mm, a second mesh, cost. **Each corner needs a solid model before this is relied on.**


## 6. Answers to the lead's questions
**Kingpin 866 against 1 747 kN.** All three causes. Starting from package A's case (867 kN reproduced): full 373 instead of 297 kN on the foot, that is load sharing, adds 222; push straight outward instead of sideways adds 327; reach 1.87 instead of 1.5 m and foot 2.4 instead of 1.7 m down adds 325. With only released poses, taken jointly, W4 is now **1 538 kN**.

**Ankle height.** My geometry has the ball centre 1.80 m from the knee pin and 0.15 m above the underside of the sole (0.17 with cleats). **So with the hip pin at 1.70 m the ankle stands 1.53 m below it, not 1.70.** Otherwise the whole frame stands 0.17 m higher. Change from 1.70 to 1.53 m at 1.50 m reach (`stance.py`):

| | Hip cylinder, each | Hip bar | Knee cylinder | Knee bar | Kingpin | Hip pin | Knee pin |
|---|---|---|---|---|---|---|---|
| W1 | 505 to 493 kN | 178 to 174 | 665 to 667 | 175 to 175 | 1 066 to 1 037 | 1 070 to 1 071 | 577 to 605 |
| W4 | 671 to 657 | 237 to 232 | 836 to 838 | 220 to 220 | 1 420 to 1 386 | 1 399 to 1 407 | 753 to 790 |

The standing pose changes little: at most +5 %, in the knee pin. If instead every released W4 foothold moves up 0.15 m, the highest hip pressure goes from 271 to 281 bar and the hip pin force up 6 %. **That is just over the 280 bar rule, so package E would have to trim its envelope.** Geometry is unchanged, as asked.

## 7. What other packages must know
- **A, spine:** the 10 mm plate behind the bays needs about 12 mm from 0.72 to 0.95 m from each station, or a check with the 373 kN pose loads. Package I's idea of 8 mm there would make it worse.
- **A, frame model:** use `bay_plates('L1')` at L1 and R1; keep my rear outer bulkhead at L2 and R2; **take out the bottom frame at x 1.00** (its upper end gave the side web only 2 260 h in an earlier run; the new bulkhead replaces it). Use my deck strip at L1 (17 mm top, 22 mm bottom) and my 17 mm web: your model still has 10 mm there and shows 207 to 223 MPa at W4. It also shares bush force equally between the bracket plates, which overloads the thin one.
- **A, other:** ring drum, corner of the slew-cylinder window at L2: 202 MPa at W4 on the coarse mesh, to be looked at; coxa yaw arm plates at z +/-80 mm; 60 mm holes in the upper continuation plates of L2, R2 for the M36 lip-ring bolts.
- **B:** yaw barrel must start 85 mm or more from its pin, eyes +/-50 mm; hip base pin from 211 mm off centre; confirm the limiter block outline (20 kg, 5 g assumed), and draw the hoses.
- **E:** the ankle gauge signal is about 0.68 of the old one, because the neck grew to 110 mm.

## 8. Open and TO VERIFY
Weld class 100 for ground full-penetration joints; EN 13001 and EN 1993 factors (clauses not read); forging grade for ankle and nodes; foot socket fatigue; hose clearance 25 mm; block and bank outlines from package B.

**Files.** Geometry `design.py`; models `fe*.py`, `loads.py`, `report_fe.py`; checks `eyes.py`, `clash.py`, `buckling.py`, `services.py`, `stance.py`, `fe_steps.py`, `masses.py`; results `results_*.json`; pictures `geometry.png`, `load_paths.png`, `stress_leg.png`, `stress_bay.png` (standard bay; the dark red plates at its rear end are package A's spine, section 7); `bom.yaml`, `sources.md`.
