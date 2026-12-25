# Package A: frame, slew ring, torso and ballast, revision 6 (repair attempt 1 of 3)
**Read this first. Revision 5 of the frame, filed earlier, fails under the common reading rule D-53: 222 MPa at W4 and 245 at the M2 stall, limit 180.** It had passed only because the older reading missed the corners. Revision 6 replaces it.

**Loads of this issue are the OLD ones:** W1 263, W4 373, W4D 485 kN on a foot; machine 76.5 t in the walking cases, 80 t in the roll (package D's model). They were replaced by 293 / 440 / 580 kN and 90 t (D-66) while this issue was running. **Nothing here is proven at 90 t.** Package G's bays are those filed before that change. Sizes are in `design.py`, sources (S-A#) in `sources.md`. Shell and solid finite elements, clash checks and hand formulas; no weld model, no test.

## 1. Results against tests, old loads
| Test | Value | Limit | Status |
|---|---|---|---|
| Torso, all working static cases (M2 141 kN, rake post) | 101 MPa | 180 | Pass |
| **Torso, cutting life at toes and corners, pins tight** | **2 923 h** | 3 000 | **FAIL, 1 % in stress, shoulder eye block edge** |
| **The same with loose pins** | - | 3 000 | **NOT RUN** |
| Torso, tool force 200 kN once | 27 % used | 537 MPa | Pass |
| Torso, cab roll-overs | 710 MPa | 860 S960 | Pass |
| Torso, roll on the outer frame, once | 484 mid, 818 surface | 650, 975 | Pass, see section 3 |
| Frame, W1; W4 in the gait | 82; 96 MPa | 180 | Pass |
| Frame, W4 with package G's pose loads, outside its bays | 171 | 180 | Pass, 5 % |
| **The same, end of my thick zone inside G's L3 bay, x -1.48** | **268** | 180 | **FAIL, found last, not cured** |
| Frame, M2 stall | 155 | 180 | Pass |
| Frame, W4D; 200 kN once | 126; 226 | 537 | Pass |
| Frame, fatigue 5 000 h, damage | 0.9 | 1 | **Pass, too little reserve** |
| Frame, cab roll-overs through the catcher | 388 | 650 | Pass |
| Frame, roll on the outer frame, once | 543 mid, 698 surface | 650, 975 | Pass |
| Roll frame feet, nine rolls | 627 | 650 | **Pass, 4 %. Fails with 818 if points inside the crossing plate count** |
| **Life of the ring seat and every opening corner, mesh 30 mm** | - | 3 000 / 5 000 h | **NOT RUN as such** |
| **D-53 demand for two meshes** | one mesh at final sizes | two | **OPEN** |
| Catcher, all cases, ring given nothing | 569 MPa; bolts 90 % | 573; 100 % | Pass, almost no margin |
| Slew ring curve, radial / axial 0.29 to 0.53 | 0.54 of the curve | 1.0, valid to 0.25 only | **OPEN, Liebherr must check** |
| Ring seat out of flat under load | 0.26 to 0.54 mm | 0.23 (S-A1b) | **Over. Ask Liebherr** |
| Clash test, 2.45 million solid pairs | none under 20 mm except named running gaps | 20 mm | Pass on assumed equipment sizes |
| Knee pressure W1; lug pin at the relief | 312 bar; 518 MPa | 320; 533 | Pass, 2 to 3 % |
| **Machine, ready to work, no ballast, with roll frame** | **88.1 t** | 76.5, being replaced by 90 | **FAIL against the old ceiling** |
| R26 dead-machine recovery | load paths only | - | **Not demonstrated** |

![Layout](leg_layout.png)

## 2. The failing checks, read both ways
D-53 judges mid-plate stress at the smaller of one thickness or half a thickness plus 12 mm from the weld toe. I put the toe at the plate surface and leave out the weld leg, which is on the safe side. Free edges are read right up to the edge, so a free corner can read higher than before. Mid / surface, MPa, limit 180 on mid.

**The seven torso checks at M2**

| Plate | Revision 5, old reading | Revision 5, D-53 | Revision 6, old reading | Revision 6, D-53 |
|---|---|---|---|---|
| Shoulder cheek (two of the seven, mid and surface) | 254 / 317 | **377 / 452, still fails** | 63 / 78 | 52 / 76 |
| Lift lug plate | 128 / 251 | 138 / 164 | 57 / 74 | 36 / 43 |
| Base plate, front | 153 / 228 | 42 / 92 | 50 / 62 | 17 / 23 |
| Shoulder rib | 156 / 216 | 103 / 167 | 64 / 73 | 50 / 64 |
| Base plate, middle | 172 / 194 | 63 / 92 | 66 / 76 | 27 / 56 |
| Lift base tube | 94 / 191 | 88 / 154 | 63 / 94 | 40 / 47 |

So in revision 5 only the two cheek checks failed under the common rule; the other five were surface peaks at toes.

**The spine**

| Case and plate | Revision 5, old reading | Revision 5, D-53 | Revision 6, D-53 |
|---|---|---|---|
| W4, centre stiffener | 166 / 166 | **222 / 222, fails** | under 90, old reading |
| W4, side web | 153 / 155 | 174 / 176 | 96 / 97 |
| Five feet, side web | 146 / 147 | 165 / 168 | 98 / 99 |
| M2, bulkhead 0.15 | 168 / 174 | **245 / 247, fails** | 155 / 161 |
| M2, bulkhead 1.85 | 140 / 145 | **182 / 190, fails** | 114 / 118 |
| M2, ring gusset | 142 / 149 | 122 / 123 | 136 / 139 (toe 226 / 247) |
| W1, stiffener | 103 / 104 | 140 / 141 | 82, old reading |
| W4 with G's pose loads, bulkhead 3.40 | not run | not run | 171 / 175 |
| The same, bottom deck at x -4.47 | not run | not run | 170 / 173 |
| The same, end of the 24 mm zone at x -1.48, y 1.045, z 2.00 | no such plate | no such plate | **268 / 331, fails** |

**Inside package G's bays** my model reads up to 322 MPa at the bracket roots and 283 in the bay web beside my zone, at the same pose loads. My mesh is coarse there and package G judges its bays with a finer one, but the end of my thick zone is mine. It stops square in front of the bracket root; it must taper or run on through the bay.

**First look at 90 t:** with G's pose loads at 440 kN and nothing else changed, bulkhead 3.40 reads 207, bottom deck 205, top deck 201 and side web 190 MPa. **All four fail.** That is the starting point of the next issue.

## 3. How one-time loads and fatigue are read here
In a shell model two plates meet in a line, so some reading points lie inside the thickness of the crossing plate, where this plate has no surface. For one-time loads and fatigue I now leave those points out. **This is my own reading, not in D-53, and it decides three results.** With the points left in: torso middle base plate 829 instead of 484 MPa (limit 650) in the sideways roll; roll frame foot, on its back, 818 instead of 627; frame ring gusset 605 / 869 instead of 432 / 648, which passes either way. Please confirm or refuse it.

"Once, with plastic hinges" means mid-plate up to 650 MPa and surface up to 1.5 x yield, in the roll on the outer frame only. The deflection after yielding is not calculated.

## 4. Torso, 8 840 kg
- **Why it got heavier:** it was sized by cutting fatigue, never checked before, not by static load. I ran package H's vibration model for 36 working poses and 8 force lines, 3 000 h plus trips. The first count, on an intermediate shape of this round, gave 175 h.
- **Life now, pins tight:** eye block edge at x 2.17, z 2.62: 2 923 h; shoulder cheek 5 005; main plate 5 736; lift lug plate 6 177; everything else above 7 900 h.
- **What this rests on:** the worst force line kept for the whole life (cautious), damping 8 %, class 100 at welds and 125 on ground free edges, factor 1.35. Classes are from knowledge, **TO VERIFY**. At class 90 the eye block edge has about 900 h.
- **Changed:** 130 mm outer eye blocks with a rounded inner corner, 58 mm lift lug plates, 82 mm strap at the lift base, thicker front base plate. Thrust washer space outside the forks falls to 10.5 mm.
- **A mistake corrected:** pin loads had been shared equally over the hole nodes, which made false peaks up to 205 MPa at the eyes. They now follow the length of the hole edge.

## 5. Frame, 17 344 kg
- Fine model: 13 091 shell elements for one half, 6 to 30 mm at 15 chosen corners, true corner radii in the bulkhead openings. The bottom deck corner at x -4.47, at 170 MPa, still has 98 mm elements.
- New: 14 to 18 mm decks and 16 mm webs beside the ring, inserts at the openings of bulkheads 1.85 and 3.40, 32 mm ring gussets, short deck ribs beside the ring.
- Fatigue: free edge of the hole in the deck inside the ring, damage 0.9.
- **Roll frame mounts:** inserts in the side webs, thicker foot bulkheads, a 24 mm zone from the front hoop to the ring, a bulkhead at x -1.16. Whole plates 1 049 kg, **over your 400 kg mark**; about half would remain as plain plate without the roll frame (estimate).

## 6. Roll on the outer frame: forces between frame and torso
From package D's roll model at 80 t; the peaks do not come together.

| Moment of | Sideways kN | Vertical kN | Overturning kNm | Twist kNm |
|---|---|---|---|---|
| Largest sideways force | 3 245 | 1 524, pressing down | 5 563 | 4 632 |
| Largest overturning | 945 | 3 453, pressing down | 6 424 | 20 |
| Largest pull away | 125 | 1 168, pulling away | 1 534 | 5 |

- **The 3.4 MN called "lift-off" is the frame pushing the torso up.** The true pull away is 1.17 MN. Package D please confirm the sign.
- The catcher passes each moment, worst 569 of 573 MPa. **If all three peaks came at once it would fail** (hook body 935 to 948). Lip ring now 48 x M36-10.9, used to 90 %. Travel lock: two 110 mm pins, 87 %.
- The boom is thrown sideways with 1 638 kN; package H gives 1.6 MN for its fork. No reserve.

## 7. Layout
X12 with pumps in line, 4.1 m2 cooler (1.96 x 2.10 m), steel tanks and pump line fit. Smallest gap to the roll frame tubes 24 mm at the cooler. The X12 length of 1.25 m is assumed, TO VERIFY. Rear step to pump line 43 mm; package D please cut the step 50 mm.

## 8. Masses, each part once
| Part | kg |
|---|---|
| Frame, my plates | 5 644 |
| Package G's bay plates and brackets | 7 817 |
| Slew ring seat 683, ring drum 144, catcher lip ring with bolts 639 | 1 466 |
| Stops, brackets, rails, lifting points, covers, walkway, bushes | 1 028 |
| Weld metal, 2 % | 340 |
| **Frame without roll frame mounts** | **16 295** |
| **Roll frame mounts** | **1 049** |
| **Torso with hook ring** | **8 840** |
| **Frame, mounts and torso** | **26 184** |
| Slew set, master list: ring 886 kg, two cylinders, hose loop, lock pins | 1 612 |
| Outer roll frame (D) | 5 327 |

- **This is 1.2 t more than the "about 25 t" in my interim note.** I had not yet added up the final plates. Revision 5 was 23 850.
- The two lock pins, 32 kg, are in the frame and in the slew set; take them from the slew set.
- **Machine ready to work, no ballast: 88.1 t,** roll frame, package G's legs and package H's arm included. Ballast needed: none.
- What could come out later: many torso plates now have two to three times the life they need. Not tried, as you told me to stop weight trials.

## 9. Solver check
CalculiX goes wrong in jobs with several load steps, so every shell case is its own job. Two thin strips had given false results in earlier models of this round (loose pieces moving by huge amounts); both were removed or are stress-free, and the scripts now stop if any piece moves more than 300 mm. The catcher uses its own solver. The reading order of the integration points was checked for continuity between elements.

## 10. Kept from revision 5, not rerun at new loads
Pins, bushes, reach, foot gauges, walkways, making: unchanged. The slew ring enquiry for Liebherr (cases, radial / axial 0.38, 0.29, 0.53, 0.38, six questions) is still unanswered. The +/-20 % load runs of revision 5 no longer apply to frame and torso and were not repeated.

**Order of scripts:** `calc_leg`, `calc_catcher`, `calc_arm_history`, `calc_roll_joint`, `calc_torso_fe 60 solve`, `frame_mesh 110`, `calc_frame_fe`, `calc_frame` (also BAL=14, BAL=0), `calc_slew_clash`, `calc_linkage`, `calc_reach`, `calc_accidental`, `calc_ankle`, `calc_ballast`, `calc_clash`, `make_bom`, `make_figure`. Set FINE=1 for the shell runs of this issue; they take 30 to 60 minutes each. Set MECHA_SCRATCH to one folder for all of them. Package G's plates are read live. The pose loads of W4 are held at 373 kN in `calc_frame_fe.py`.

## 11. Carried into the 90 t issue
1. End of the 24 mm zone in G's L3 bay: 268 MPa at the old loads.
1. Shoulder eye block edge: at least 5 % reserve in stress, pins tight and loose.
2. Deck inside the ring and roll frame feet: real reserve, with D's new feet for 90 t.
3. Life at every opening corner and at the ring seat, mesh 30 mm or finer, with real radii. The torso's other openings have not been looked at one by one.
4. Second mesh at final sizes. Bulkheads 3.40, decks and side webs at 440 kN, with G's new bays.

**Requests.** G: compare its bracket roots and bay web at L3 with section 2; welded inserts for two suction wells; 60 mm holes for the M36 bolts at L2/R2, reached at r 0.800. D: sign of the lift-off force; 50 mm off the rear step. H: thrust washers at 10.5 mm; confirm damping and force histories. B: X12 length, tank shapes. Lead: the reading in section 3.
