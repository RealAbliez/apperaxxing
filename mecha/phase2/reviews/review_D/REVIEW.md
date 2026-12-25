# Review D: package C, cutting arm and cutter
> **See "Recheck 1" at the end (package H's new arm, package C repair 1).** It replaces my odds of "about 6 in 10", my false trip counts and my 0.45 s limiter runs below.
Independent check of `phase2/C_mining_tool` as filed on 24 Dec 2026 (params P2-0.8; P2-0.9 appeared while I worked). Own scripts are in this folder and import no project calculation module. Two results come from C's own functions, run in a scratch copy, and are marked so. Everything is calculation; nothing is tested. "C" is package C.

## 1. Verdict
**Not ready to release.** The load sums, cylinder pressures, reach, sliding and vibration arithmetic are right. The arm those loads act on cannot be built as drawn: its parts pass through each other in every pose, and the tilt horn is far too weak. The stresses, lives and masses in the report belong to closed boxes that cannot exist. R11 should not be marked "Pass".

## 2. Results side by side
| Item | C | Mine | Difference | Result |
|---|---|---|---|---|
| Lift / stick / tilt at M2, bar, push | 263 / 97 / 118 | 263 / 97 / 118 | 0 | Pass |
| Same, pull | 245 / 270 / 244 | 245 / 269 / 244 | 0 | Pass |
| Reach, eight cut points, z 0.5 to 6.0 m | all reached | all, within 10 mm | 0 | Pass, as lines on paper |
| **Arm part against arm part** | not checked | 7 pairs overlap by 30 to 285 mm in all 30 poses | - | **Fail** |
| Cab gap | 0.15 m | 0.06 m | -0.09 m | Under C's own 0.10 m |
| **Tilt horn, M2 / 180 kN, MPa** | not checked | 631 / 776 (beam sum 698 / 858) | 3.5 / 4.3 times 180 | **Fail** |
| Boom flange, plate model, M2, MPa | 85 | 128 | +50 % | Under 180, life falls |
| **Boom bottom flange by the lift lugs, box opened, force where the cylinder is, M2** | not checked | 274 to 301 mid, 372 to 427 face | - | **Fail** |
| **Boom web at the lift lug, same case** | not checked | 233 to 251 mid, 420 to 464 face | - | **Fail** |
| Stick flanges, plate model, M2 | 74 | 73 mid, 146 face (closed); 120 / 246 (slotted) | -1 to +62 % mid | Marginal at the face |
| Stick tail flange, M2 | 91 | 83 to 98 mid, 122 to 160 face | -9 to +8 % mid | Pass |
| Lift load amplification at 1 / 2 / 3 x drum speed | 1.10 / 1.66 / 2.23 | 1.11 / 1.66 / 2.19 | 2 % | Pass |
| Lift lug hole, nominal, h | 38 178 | 285 962 | 7 times | Both above 3 000 |
| Same, 5 % damping, soft legs, h | 8 301 | 33 319 | 4 times | Both above 3 000 |
| **Lug fillet welds, root, class 36, h** | not checked | 400 to 1 120 | - | **Fail** |
| R11 low, no feed cap, t/h at 50 / 75 / 100 MPa | 33.2 / 21.3 / 10.8 | 33.2 / 21.3 / 10.8 | 0 | Sum right, basis weak |
| Peak at 90 kN trip, 60 ms, kN | 137 | 135 to 136 | -1 % | Pass |
| Same, 100 ms | 149 | 146 | -2 % | Pass |
| **No false trip up to** | 35 % swing | about 15 % | - | **Fail** |
| One jammed spool, kN | 134 | 134 | 0 | Pass |
| **Three jammed spools, kN** | 167 | 193 (C's own code: 194) | +16 % | **Fail, over 170 and 180** |
| Stop fails, 20 mm/s, kN | 168 | 169 | +1 % | Pass |
| Slide at 151 kN, 0.05 to 0.5 s, mm | 4 to 13 | 3 to 12 | 1 mm | Pass at 5 MN/m legs |
| **Same, with package D's 1.1 MN/m** | not checked | 14 to 38 | 3 times | Restate |
| Stall sliding at 72.4 t, M2 any direction | 1.015 | 1.022 | +1 % | Pass, thin |
| Most the reliefs allow into rock / pulling back, kN | 220 / 471 | 220 / 472 | 0 | Pass |
| Push held, reliefs 5 % low: cutting down / crest sump, kN (needs 92) | 93 / 85 | 89 / 86 | -4 / +1 % | **Mine both short** |
| Arm holds itself up, tilt factor | 1.42 | 1.42 | 0 | Pass |
| Boom plus stick mass, kg, bill of materials | 5 928 | 5 928 | 0 | Pass |

**Meshes.** Horn: 25 and 14 mm give 629 and 631 MPa. Boom and stick: see section 7.

## 3. Critical
**C1. The arm's parts occupy the same space.** (`own_clash.py`, `own_slots.py`)
- `arm.py:73-88` tests boom, stick, tool and drum against frame, legs, ground and cab only. It never tests arm part against arm part, and knows no cylinder, lug or hose.
- In all 30 of C's own poses the stick tail lies up to 285 mm inside the boom box, the tilt horn 230 mm inside the stick box, and the tilt cylinder 121 mm inside the stick tail and 116 mm inside the stick box. In 12 poses the stick box itself is 155 mm inside the boom box. I tried 130 other poses the strokes allow: the same pairs overlap in all.
- Widths clash too. The boom's elbow cheeks start at |y| 0.26 m but the stick is 0.58 m wide: 30 mm each side. The wrist bosses start at 0.22 m but the hitch is 0.50 m wide: again 30 mm.
- So the boom top must be open from about 2.03 m to the elbow, and its inside from 1.94 m. The stick needs a slot about 0.32 m wide in its top flange along its whole length. C still checks both as closed boxes there, with sections at 2.19, 2.21 and 2.5 m (`calc.py:92`).
- **Shoulder:** the boom bosses stood in the torso main plates. Package A changed this while I worked (`A_legs_structure/design.py:43-44`). Its new inner cheeks, at |y| 0.172 to 0.217 m, still run 128 mm into C's closed boom box. The boom foot must be open too.
- *Needed:* one solid layout of the whole arm, every part included, moved through the full range; then new sections, loads and masses.

**C2. The tilt horn is designed as a lug hole and nothing else.** (`own_horn.py`, `fe_horn.py`)
- It appears in the mass line as two plates 0.80 x 0.25 x 0.020 m (`calc.py:48`). Only its pin hole is checked (`lugs_welds.py:33`, 26 MPa).
- The tilt cylinder pushes 552 kN at the end of that 0.80 m arm. My plate model gives 444 MPa at M1, 631 at M2 and 776 at 180 kN. The limit is 180 and yield 650. Its life at 50 % swing, with no resonance, is about 10 to 20 hours.
- Plates 82 mm thick over the full length would see 185 MPa at M2 and add about 195 kg. The hitch is at 399 of 400 kg.

## 4. Major
**M1. The boom fails around the lift lugs.** (`fe_boom.py`)
- The lift cylinders act at |y| 0.44 m; the boom webs are at 0.291 m. Each lug therefore carries 826 kN about 0.15 m off its web, a sideways moment of 123 kNm. The weld sum has no such term (`lugs_welds.py:33`, 44 MPa). The outer 88 mm cheek lies wholly outside the box, with no support shown.
- With the top open and the force at its real place, M2 gives, at mid-plate, 274 to 301 MPa in the bottom flange, 233 to 251 in the web by the lug and 207 to 246 at the free web edge. At 180 kN the flange sees 327 to 356. None reaches yield (650), but all exceed 180.
- Even closed, and with the force moved into the web, the flange sees 128 MPa, not 85. Life falls with stress to the power 3 to 5, so C's 8 787 h for the boom plates in the poor case becomes about 1 100 to 2 600 h (my scaling).
- Web ends reach 321 to 352 MPa at the elbow and 240 to 435 at the wrist, mid-plate, at M2. **C shows no end detail**, so this depends on my layout.

**M2. The lug welds are fillets judged by the wrong class.** (`own_dyn.py`, `own_mix.py`)
- `arm.py:34` gives fillet throats of 15, 20 and 17 mm. `lugs_welds.py:49` uses class 92 or 71. Those are for cracks at the weld toe. A load-carrying fillet can crack from its root, class 36, and toe grinding does not help there. (Class from general knowledge, standard not read.)
- My lives at the root: lift 530 to 1 120 h, stick 420 to 740, tilt 400 to 600, against 3 000. As full-penetration welds, class 71, they give 5 600 to 33 000 h.

**M3. Three jammed spools can pass 180 kN.** (`own_limiter.py`)
- For jams, `limiter.py:70` tries only no void, 5 mm and 20 mm. The normal case uses eight voids (`limiter.py:59`).
- C's own function at a 15 mm void gives 194 kN; at 10 mm, 177. My model gives 193. C reports 167. Decision D-29 allows 170 once (`params.yaml:299`), and the structure is checked at 180.
- Two jammed spools with a 10 mm void, C's function again: 177, where its own run shows 153.
- C's boxes keep a margin to yield at 194 kN. The point is that the agreed ceiling is not a ceiling. At 170 kN held, the machine's sliding factor is 0.84.

**M4. The limiter will trip in normal cutting well below 35 % swing.** (`own_trip.py`)
- `swing_output.py` adds only the smooth swing to the push. It leaves out the pick scatter that C uses for fatigue: 20 % of the mean, 10 ms per chip (`calc.py:108`). Without scatter I get 88 kN at 35 % swing.
- With it, and package E's 10 ms filter, my count at 30 % swing is about 80 trips an hour, or 550 if the pins read 7.8 % high. At 15 % it is 0 to 5.
- So "R11 also holds at 30 % swing" is not shown. The trial limit of 30 % swing rests on it.

**M5. "R11: Pass" is not an honest status.** (`own_rate.py`)
- The sum is right, but margins are 6 to 9 % on a model whose field checks run from 0.39 to 3.3 times its prediction.
- The "low estimate" is not low. Its factor 0.69 is the **mean** of three rates from one other cutter, the EK 140, read in search excerpts (`params.yaml:27`): 0.47, 0.78 and 0.90. At 0.47, 50 MPa gives about 23 t/h.
- Those three rates are at 40 to 60 MPa. No chain-cutter rate above 60 MPa is on file. The 100 MPa figure rests on two assumed penalties and the 120 MPa rating.
- The maker states both 120 and 80 MPa. I read both pages: C reports the conflict correctly. If 80 is right, output is 10.9 t/h at 75 MPa and zero at 100.
- **The 0.40 m web is an assumption.** It cuts 16 % thinner chips on average. C keeps the energy per tonne unchanged (section 2 of its report). If energy rises with chip depth to the power -0.3 to -0.5, my uncapped figures fall to 31.5-30.4 / 20.2-19.5 / 10.2-9.9 t/h, before caps and swing.
- 150 kW is taken as reaching the picks. A 10 % loss gives 29.9 / 19.2 / 9.7.
- In fairness: one maker's report (Abu Dhabi, 50 MPa) implies about 120 t/h. C rightly does not lean on it.
- **Fair statement:** "Calculated, not proven. If the cutter really is good for 120 MPa, the chance of meeting each target is about 6 in 10. If the 80 MPa figure is right it is about 6 in 10 at 50 MPa, 1 in 20 at 75 and nil at 100." These odds come from three to nine scattered points, so they are rough.

**M6. The slewing motion lands on twice drum speed.** (`own_side.py`)
- C says it leaves slewing out. My sideways mode is at 2.05 to 2.6 Hz; twice drum speed is 2.17 Hz. The slew torque peaks at 138 kNm with 8 % damping and 189 with 5 %, at 50 % swing. The slew relief can open at 147, so the arm may drift sideways while cutting.
- It does not shorten the box's bending life in my model (`own_box.py`).

## 5. Minor
1. **Which fatigue model is right?** The full one. Mine matches it within 2 %. The one-mass model is too severe: 5.4 times at three times drum speed, against 2.98 for a proper three-joint arm on solid ground. So the headline 3 053 h is not the best estimate, and it says nothing about C2, M1 or M2.
2. **The harmonic split is an assumption, not a result.** C cites package D; `D_cockpit_safety/vibration.py:21` marks it (A). It matters: with 12 % of the energy moved from three to four times drum speed the lift hole gives 3 000 to 13 700 h, and all at four times 90 to 335 h.
3. **Class 125 for forgings and 160 for hole edges** are from memory in C, as it says. Three times net stress is fair. Fretting at the pins is not considered.
4. **Slide figures depend on an assumed leg stiffness.** C uses 5 MN/m sideways, package D 1.1. At 141 to 151 kN the machine then moves 14 to 38 mm. "Harmless" needs that case.
5. **Raising near the crest:** with 15 bar of return pressure the tilt cylinder needs 65 bar; its relief may open at 48. That happens in half the poses, not only near x 6.05 m. B says 8.5 bar already stalls the worst pose.
6. **M1 is not held in every downward cut.** With reliefs 5 % low I get 89 kN when pushing down and back at r 4.4, z 2.0 m. Straight down it is 100.
7. **Cab gap:** the shoulder boss ends at y 0.391 m and the cab starts at 0.45: 59 mm, not 0.15 m. `arm.py` has no bosses.
8. **Hoses:** none are drawn, so none could be checked. The top of the boom, where C puts them, is where the stick tail passes.
9. **Filed data:** 3 053 h is in no data file. `cr_d6_data.json` was last written by the "relief" run and lacks all speed and life results. `feed_flow_data.json` is out of date: 23 of 45 values differ on a rerun. The other 11 files reproduce exactly.
10. **Parts and prices:** the cutter price is blank in C; package F uses GBP 240 000 by weight. All C prices are its own estimates without quotation. No load pin, valve or bush has a maker's part number, and holding valves, pins and spray set have no mass. The lift cylinder has 30 mm to spare on closed length, unconfirmed.
11. **Drum speed:** 34 000 Nm at 380 bar needs about 365 l/min for 65 rpm with no leakage. The maker advises 350, or 290 to 330 on the same page. That gives 52 to 62 rpm, and C needs 65 for R11.

## 6. What stands
Cylinder statics, reach geometry, cap on jammed feed with one spool, peak at the 90 kN trip, sliding at 72.4 t, relief caps, arm holding itself, and the mass total of the parts listed. The parked rake arm clears the cutting arm by at least 0.3 m at reaches of 1.5 m and more, and the legs by 0.5 m (`own_outer.py`).

## 7. Mesh and method notes
- **Boom, opened, real lift position:** meshes of 52, 45 and 40 mm (24 808, 31 874 and 40 724 nodes) are quoted as ranges above. A 60 mm run agreed on the bottom flange (281) but gave 167 in the main flanges, where 52, 45 and 40 mm give 125, 130 and 128. I do not use it.
- **Boom, force moved into the web:** 60 mm only (about 19 000 nodes). Main flanges 128 to 129 MPa, closed or open.
- **Stick, slotted:** 60 and 38 mm (10 442 and 24 406 nodes). Webs at mid-plate 201 and 227 MPa, tail webs 160 and 170, main tail flange 98 and 83, bottom flange beside the wrist 94 and 120. The web by the wrist boss, 390 and 435, has not settled. Closed: 60 mm only.
- **Horn:** 25 and 14 mm agree within 1 %; the beam sum is 11 % higher.
- "Mid" is the stress at half thickness, "face" includes plate bending. Loads: C's 30 poses, 200 force directions in space, dead load with 15 % growth.
- Overlap depths use points 20 to 30 mm apart, so they are good to about 15 mm.

## 8. Not checked
- The six flow caps: 32.6 against 33.2 t/h, and 29.5 for three webs, are C's figures. I reproduced them with C's script only.
- Hitch box, cutter flange and bolts, elbow and wrist bosses, stick lugs: no plate or solid model. My plate models are linear, place bosses and lugs in the web plane, and give no weld toe stress.
- Tipping: C's script rerun gives the filed figures; I made no tipping sum of my own.
- The tail forging, crack growth, brace arm strength, dust figures, and reach in a solid layout, because no such layout exists.
- EN 1993-1-9 and other standards: not read. Prices: no quotation or price list was seen.
- Everything the cutting trial must settle: force swing, scatter, damping, rate, strength limit.

# Recheck 1: package H's new arm and package C's repair 1

## R1. Verdict
**The new arm can be built and is strong enough statically. Its fatigue life is not shown.** H's 3 067 h rests on an error in the size of the pick scatter, which I made first and H's script repeats. Put right, H's own model gives 2 417 to 2 899 h for hitch and stick, below 3 000. **Package C's repair holds, and on the chance of meeting R11 C is right and I was wrong.**

## R2. My earlier findings
| Finding | Status | Evidence, my numbers |
|---|---|---|
| C1 parts overlap | **Closed** | H's STEP bodies, moved by my own kinematics to four random poses, both ends of the range and H's toe pose: no overlap volume. 60 more poses for gaps: smallest moving gap 10 mm (`rc_clash.py`). Slewed arm against legs still needs the interlock, as H says |
| C2 tilt horn 631 MPa | **Closed for strength** | Horn is gone; hitch solid model, 12 mm or more from edges: 356 MPa or less at 260 kN outside the ledge corner |
| M1 lift lugs outside the webs | **Closed** | Cross tube through both side plates. Foot plate range 61 to 66 MPa against H's 68 |
| M2 fillet weld roots | **Closed on paper** | No fillet or partial welds left; three one-sided closing welds at class 71. Not modelled by me; needs the weld drawing and ultrasonic test |
| M3 three jammed spools | **Closed once the cap is fitted** | 172 and 185 kN with the cap (C 177, 187); 217 and 242 without it (C 224, 240) |
| M4 false trips | **Closed, with push easing** | Section R5 |
| M5 R11 marked "Pass" | **Closed** | Now "Fail; calculated, not proven" |
| M6 slewing at twice drum speed | **Closed once fitted** | Damper and 5 deg levelling: 112 / 131 / 156 kNm at 15 / 30 / 50 % swing (C 108 / 126 / 151); relief holds 147. Damper alone fails from about 15 % |
| Cab gap 59 mm | **Closed, no tolerance** | 100.0 mm in every pose (boss at 350, cab at 450) |
| M1 not held in all cuts | **Open** | Section R4 |

Cylinder and shoulder forces repeat within 1 %; elbow and wrist come out 7 and 3 % lower because I place the pin force differently: shoulder 1 557 kN a side (H 1 565), pressures 256 / 274 / 248 bar (258 / 275 / 248), self-raise 1.51. Solid masses repeat exactly: 2 196.5 / 1 035.2 / 484.1 kg steel. The tilt rod body in the STEP file is flagged invalid by the modeller; harmless here.

## R3. New findings on package H
**N1, Major. Pick scatter is too small by the square root of 2, and with it the life fails.** `dyn.py:108` turns a power density into wave heights without the factor 2 under the root. H states 20 % scatter; inside its 0 to 20 Hz band the formula gives 10.8 % where 15.3 is meant. My own `own_dyn.py` has the same mistake, so my earlier agreement with H's method proved nothing on this point. H's own scripts, rerun by me with only that factor changed (`rc_H_scatter.py`):

| Life, h | As filed | Scatter put right |
|---|---|---|
| Hitch, 28 / 20 mm mesh | 3 616 / 3 071 | **2 767 / 2 499** |
| Stick, 34 / 24 mm mesh | 3 952 / 3 578 | **2 736 / 2 417** |
| Boom, 42 mm mesh | 5 803 | 4 971 |

With 5 % damping it is worse again. "Pass, thin" (`report.md:15`) must become "Fail".

**N2, Major. The governing corners are more sensitive than H shows.** My route: solid elements on H's STEP bodies, own solver, own vibration model and rainflow (`rc_fe.py`, `rc_life.py`), stress read 0.4 and 1.0 plate thicknesses from the corner, H's class 125, scatter put right.

| Spot | My life, h | What it hangs on |
|---|---|---|
| Boom fork plate, inside, at the lift boss step (2332, 258, -255) | **2 273** (range 89 MPa; H 7 176, 67 MPa) | Side force shared equally by both fork arms, as H assumes (`dyn.py:123`, E=0) |
| Same | **516** (139 MPa) | Side force on one fork arm. H's drawing shows a 10 mm side gap with thrust washers, so one arm takes it |
| Hitch, end of the low ledge | **1 079** (117 MPa) | Flexible cutter body, wrist force at y 250 mm. At H's 261 mm, before the scatter was put right: 5 114 h, 73 MPa against H's 75. With a stiff cutter body the spot is harmless |
| Hitch, end of the top ledge | 3 625 loose, **687** tight | Whether the bent tilt pin is clamped by its bosses. H leaves this moment out |

My elastic models put the wrist force at 241 to 255 mm. H reads stress beside a ledge, not ahead of its end, which is why its hitch figure jumps between meshes (2 757 / 3 611 / 3 067). H reports that openly; calling 2 % over the limit a pass was not justified. No corner radius is given anywhere, and the CAD corners are sharp: class 125 needs a stated radius.
**Cure:** tie both fork arms axially at the elbow, state the tilt pin fit, thicken or fade out the three ledge ends, state radii, then rerun.

**N3, Minor. Pins.** H's bending of 535 MPa at 260 kN is right (I get 537), but not "of 900". The parts list names 42CrMo4 at 140 to 160 mm diameter. Published tables put its yield there at about 500 to 550 MPa (trade site copy of EN 10083-3, standard not read). M2 is fine; at 260 kN nothing is left. Name a stronger steel or lower the claim.

## R4. H's own fails, judged
- **Four times drum speed: a real fail, honestly reported.** I get lift amplification 5.8 (H 5.7) at modes of 4.2 to 5.1 Hz. All swing at that frequency is an extreme case. The spectrum must be measured before the arm is released for full life.
- **5 % damping: a real fail, and larger than "3 and 5 % in stress"** once N1 is put right.
- **Crest sump 81.6 kN: right, I get 81.6.** Down and back 91.8 is right too. The mean load of 73 kN is held; peaks at M1 open a relief, so the drum backs off. It costs output, not safety. **Minor, open.**

## R5. Package C repair 1
- **Limiter, on H's new arm, which C has not run:** soft pair with pins low 139.5 kN (C 139.9), hard pair 140.8 (139.8), 72 ms stop 141.8 (140.9). Limit 141.4. My first runs of 0.45 s were too short, as C says of its own. **With legs of 1.1 MN/m and 5 % damping I get 147 kN:** over M2, below the accidental 200. **Minor.**
- **False trips:** at 54 kN push the soft pair acts 22 times an hour at 20 % swing with exact pins and 121 with pins high; the hard pair 0.6 and 12. At 48 kN and 20 % swing: 0 to 3. This supports C: large swing needs less push. My earlier counts were too low because of N1.
- **Output:** the table is sound. My own sum gives 23.7 / 15.3 / 8.2 t/h as the middle of the spread (C 23.6 / 15.4 / 8.3).

**6 in 10 or 18 / 26 / 32 %? C's figure is right for the machine as designed.** Same rock model, same three field results, same spread; losses switched on one by one (`rc_rate.py`):

| Chance of 30 / 20 / 10 t/h, 120 MPa rating | 50 | 75 | 100 MPa |
|---|---|---|---|
| Full 150 kW at the picks, nothing held back (my first figure) | 60 % | 57 % | 64 % |
| Push held down so the force trip does not act | 36 | 33 | 40 |
| And the feed caps | 25 | 33 | 40 |
| And thin chips, drive losses: all as C | **18** | **25** | **31** |

My figure left out that the machine cannot push hard enough to use 150 kW. The last step may count drive losses twice, so a fair range is **18 to 25 / 25 to 33 / 31 to 40 %**. **Tell the client: about 1 in 4 at 50 MPa and 1 in 3 at 75 and 100, not 6 in 10.** If the 80 MPa rating is right: about 1 in 5, 1 in 30 and nil. These odds rest on three field results.

## R6. 260 kN with both trips dead
**Load confirmed:** 260 kN in my simulation, 255 by statics. **"Nothing yields" is nearly right.** Away from corners (12 mm or more) the solid models stay below yield: boom 647 of 690 MPa at the fork plate, stick 638, hitch 615. H's closest point, 614 at the shoulder boss, is a shell effect; I get 226. In the sharp corners small patches do yield, at most 9 mm from the edge and 276 mm2 in the hitch. That does not break the arm once, but the arm must be inspected afterwards. The usual factor of 1.21 is not kept at the surface, as H says, nor on the pins (N3). Cylinder pressure if locked: 545 bar (H 541). **Still open for package B:** relief on the locked side or proof pressure.

## R7. How sure, and not checked
- My solid solver agrees with a bar by hand within 1 % and with CalculiX solid elements on the hitch (largest force left over 23 N of 100 000). Hitch at 32 and 24 mm mesh differs by 13 % in range at the low ledge; the boom fork plate was read on one mesh, 30 mm refined to 14.
- Not checked: roll-over case, the open fork solid model, hoses, slewed clash against legs, welds one by one, life of the stick by my own solid model, cutter bolts, price list, EN standards.
- Rerun of H's functions (`rc_H_scatter.py`) is H's code, not mine; all else is my own.

# Method check of H repair 1
Files read 25 Dec 2026 at 07:11 to 07:12 UTC, checked on a copy: `report.md` 07:10:16, `fatigue_solid.json` 07:10:16, `corner.json` 06:53, `pinlife.json` 05:57, `verify.py`, `solid.py` 05:52, `design.py` and STEP file 05:32, `over260.json` 04:53, `pinlife.py` 01:51, `dyn.py` 24 Dec 22:39. H had begun repair 2 (`seams.py` 07:25, not read). Own scripts: `mc_boom.py`, `mc_checks.py` (no H code), `mc_tilt.py`. `mc_variants.py` runs **H's own code** with one assumption changed. A method check, not a full recheck.

**Verdict: the load, vibration and life arithmetic is right. Three things must change before repair 2 is sized (K1 to K3), and one load question should be settled first (K4).**

## K. What would spoil repair 2
**K1, Critical. The boom does not reach 3 000 h even with new pins at the design place; the mesh hides it.** Spot: inner face of the fork plate beside the lift boss, about (2340, 255, -275). H shows 5 074 h at 5 % (`fatigue_solid.json`, "boom b damp5"). `verify.py:4` refines no zone there: its nearest one is centred about 130 mm away. My own model, 5 % damping, keepers holding:

| Mesh at that spot | Life, new pins | Worn pins |
|---|---|---|
| Refined only where H refines nearby | 5 055 h, 104 MPa (H 5 074, 104) | 3 669 h (H 3 664) |
| 9 mm | **2 971 h**, 116 MPa | - |
| 6 mm | **2 571 h**, 120 MPa (reserve 0.97) | **1 879 h** |

So "4 114 h, reserve 1.07" and "boom 1.07 to 1.07 from working to finest mesh" (`report.md`, sections 1 and 5) are wrong. This is the same place as my N2. Cure: refine every listed spot, not only the worst one.

**K2, Critical. The wear limit removes the crown that the worn life depends on.** H changes a sleeve at 0.5 mm play or at a flat of 20 mm.
- A 20 mm flat on a 3 000 mm crown is **0.017 mm** of wear (0.05 mm at 1 000). Under M1 the new sleeve already touches over 24 to 34 mm in the stick tubes and the shoulder. Nobody can judge that limit in service.
- At 0.5 mm play the crown is gone: an even wear of 0.38 mm (elbow tube), 0.46 (wrist) or 0.51 (shoulder) flattens the whole seat. H's own figure for plain worn bores is **280 h**.
- Peak contact pressure at M1 is 230 to 330 MPa in the turning seats, 400 to 440 in the fixed ones (Hertz line contact, `mc_checks.py`). H says that pressure is not calculated. Turning under grease at that pressure, the crown will not last.
So 1 909 / 2 504 / 2 696 h are not lives at the wear limit; they are lives of a slightly worn crown. Fix the joint (bush type, pressure, wear limit that can be measured) before adding steel.

**K3, Major. Lift stub.** 3 018 h rests on a contact factor of 1.5. The stub is an interference fit that bends at the edge of its seat. From memory, DIN 743 gives about 2.6 for a press fit at this strength (**not read, TO VERIFY**). Scaling H's figures: 351 h at 2.0, about 100 h at 2.6. Even at 1.6 it is 1 860 h. Treat it as a fail: at 2.0 the stress must fall by 25 %. The shift of the rod eye force along the stub is left out as well (`solid.py`, `pinfit` skips LF).

**K4, Major, for the lead and package C. The fatigue load contradicts C's limiter.** H uses 50 % swing at the full mean of 73.4 kN. C says that at 50 % swing the controller must ease the push from 52 to 43 kN (C report, section 3). If the whole mean falls in that ratio (0.83, my assumption), H's code gives 4 465 / 5 764 / 6 534 h at H's listed spots with worn crowns and class 100 welds. K1's spot is not in that figure, nor are K2 and K3. Let C confirm the load pair before kilograms are added.

## L. The six points
1. **My findings.** N1 scatter: **closed**; my model, now with the same band, agrees within 2 %. My `rc_life.py` did stop at 12.5 Hz, as H says; it now runs to 40. N2 corners: closed at the ledges (radii given, none ends in the air, my own hitch model not repeated); **open at the fork**, see K1. N3 pins: steel closed (supplier data), roll-over and stub open. Life not shown: **open**.
2. **Vibration.** Finer time steps, 36 instead of 8 stress directions and other random numbers change the worst life by 4 % at most. Machine mass in the model is 84 t, not 88 to 90: small.
   - **The case at 4 x drum speed is a real resonance but an extreme load.** H runs it at 8 %. At the 5 % rule it is **40 / 35 / 146 h**, not 114 / 100 / 391.
   - The fourth mode (4.2 to 5.0 Hz) is met by 4 x at 63 to 76 rpm and by 5 x at 50 to 60 rpm. C plans 50 to 60 rpm, so 4 x is mostly missed there, but no speed is free. All swing at 4 x: 515 / 359 / 604 h at 57 rpm.
   - **Usable limit:** a 4 x part of 5 % of the mean force is bearable for the boom (3 876 h), 7.5 % is not (2 502 / 2 383 / 2 644). So the machine can run at 65 rpm only if a measured spectrum shows less than about 5 %.
   - Speed was not varied by H. Boom with new pins: 5 346 h at 50 rpm, 3 353 at 60, 2 551 at 73 (C's later option); worn 1 329 at 73.
3. **Fatigue rules, P2-3.14.** Toe reading, walking and direction share: met or stricter. Raking is done by the other arm. Slewing is not counted; at the 147 kNm relief it is about 24 kN at the drum, negligible beside 40 full stops an hour. Class 100: H reports its own fail correctly. **Last box seam:** class 71 gives 1 630 h boom, 1 715 stick; the report shows it only as "0.89". The corner reading still falls with the mesh (1.34, 1.31, 1.24) but has room. **Class 160 governs all three parts with worn pins** and is the highest in the standard, for rolled plate; plate cut and dressed is 140 from memory (TO VERIFY). At 140 with welds at 100: 2 257 / 2 037 / 1 888 h, worn 1 141 / 1 458 / 1 534.
   - **1 273 h for one fork arm alone is an 8 % figure** (`verify.py`, "nominal"), not labelled. At 5 %: 666 h with H's code, **432 h** on my fine mesh.
4. **Load place.** Consistent between both bodies of each joint; couples stay in balance. The boom's shift at the shoulder, 12 mm, is half an assumption: 2 mrad of pin tilt, package A to confirm. With 0.6 mrad (tilt of the boom boss in my model) the worn heel rises from 1 936 to 2 512 h.
5. **Boom, worn pins, foot heel (228, 236, -219): 1 936 h, H 1 909.** New pins 4 271 (4 199), tight 2 790 (2 745). Own solid model, free bodies, vibration and count.
6. **302 kN: right for new pins, for plates and pins.** My wrist force is 1 446 kN (H 1 497), the pin skin yields from 288 kN (H 278), 0.72 of the plastic moment without shear. With worn sleeves H's own hitch surface figure scales to 679 MPa against 650, so the skin of a plate yields too. "Nothing breaks" is not shown for the cutter bolts, the EK 160, or a cylinder at 640 bar if a relief stays shut.

## M. Not checked
Stick and hitch by my own solid models, box seams, hitch ledges, roll-over, drawings, mass, clash, EN and DIN texts. One element of my boom mesh has nearly no volume; stresses around the fork spot are smooth. The finest fork mesh is 6 mm and the life still falls a little.
