# Package A: frame, slew ring, torso and ballast, revision 5 (repair attempt 1 of 3)
Answers review B. Tibia, coxa, yaw brackets, the bulkheads behind them and the ankle neck now belong to package G. Sizes are in `design.py`, sources (S-A#) in `sources.md`. Section 10 says how to rerun everything. **Shell and solid finite elements, prism clash checks and hand formulas; no dynamics, weld model or test.** One slew ring number is still a guide only, until Liebherr answers.

## 1. Results against tests
| Test | Value | Limit | Status |
|---|---|---|---|
| **Machine mass, ready to work, no ballast, no roll frame** | **82.4 t** | 76.5 | **FAIL by 5.9 t; about 88 t with a 5.3 t roll frame** |
| **Torso at the M2 stall, boom foot and lift base** | 254 mid-plate, 317 surface MPa | 180 | **FAIL. Waits for the new arm (package H)** |
| Torso at the M2 stall, everywhere else | 176 MPa | 180 | Pass, 2 % |
| Accidental tool force 200 kN, once: torso | 427 MPa | 537 | Pass |
| The same: slew stops; ring bolts | 353 MPa; 20 % of preload | 430; 100 % | Pass |
| Roll-over, cab at 1 209 kN sideways x 1.2: torso | 835 / 631 MPa | 860 S960 / 650 | Pass, 3 % |
| Cab at 809 kN lengthways x 1.2; 1 500 kN down | 784 of 860; 553 MPa | 860; 650 | Pass |
| The same three loads: **catcher, ring given nothing** | 374; 278; 282 MPa | 573 | Pass |
| The same three loads: hip frame | @RS@; @RL@ MPa | 650 | Pass |
| Hip frame, walking W1; one more leg lost W4 | @W1@; @W4@ MPa | 180 | Pass |
| Hip frame, sudden loss W4D; M2 stall; lifting | @W4D@; @M2@; @LI@ MPa | 537; 180; 180 | Pass |
| **Hip frame, fatigue, 5 000 h, damage** | @FAT@ | 1 | **Pass with almost no margin** |
| Ring seat out of flat under load | @FL@ mm | 0.23 (maker, S-A1b) | **Over in W4 and five-foot walking; ask Liebherr** |
| **Slew ring static check, radial / axial 0.29-0.53** | 0.54 of the curve at worst | 1.0, valid to 0.25 only | **OPEN: Liebherr must check it** |
| All-pairs clash test, 2.39 million solid pairs | None below 20 mm except named running gaps | 20 mm | Pass on assumed equipment sizes |
| Knee pressure W1; hip W4 | 312; 314 bar | 320; 350 | Pass, 2 % |
| Knee barrel to tibia box, wide range | -24 mm | 10 | **FAIL, package G's part** |
| Bush pressure W1, hip; R06 foot pressure walking | 104 MPa; 438 kPa | 140; 500 | Pass |
| R26 dead-machine recovery | Load paths only | - | **Not demonstrated** |

![Layout](leg_layout.png)

## 2. What was wrong
- **"No fouling" was false.** I had tested a chosen list and left out coxa box against bracket, which overlap by 30 mm. Now every pair is tested.
- **The roll-over pass for the slew ring was not valid.** The maker's curve stops at radial / axial 0.25; mine was 3.4. The claim is withdrawn, and so is "yield would need a peak 3.2 times the plate stress".
- **The hand formulas missed large peaks.** My first shell model of the old frame gave 864 MPa at the M2 stall, against 82 from the beam model. The torso roll-over also failed. Both are redesigned; this is where most of the new mass comes from.
- **The scripts did not follow the master file.** The frame script counted 15 % growth twice, and the ballast script counted ten blocks already in the list. Both fixed.
- **The solver gave slightly wrong results.** Package H warned that CalculiX 2.21 goes wrong from the second load step of a job. I ran ten load steps alone and compared them with my many-step jobs. In seven, stresses agreed. In three, all in the frame's antisymmetric half, they moved by up to 2.2 MPa in 190, and up to 56 joint nodes printed wrong displacements (3.3 mm at worst). **All shell cases were then rerun, one job per load case; the figures here are from that rerun.** The torso did not change. The catcher uses its own solver, not CalculiX.

## 3. Slew catcher
A steel hook ring under the torso runs around a lip ring on the hip frame, all the way round. The slew ring carries normal work. If it yields or breaks, the hooks hold the torso up, down and sideways.

| | |
|---|---|
| Free travel | 3 mm up, 4 mm down, 4 mm sideways. In work nothing touches |
| Lip ring, two bolted halves, S690QL | 830 kg with 84 x M36-10.9 from below |
| Ring plate under it; hook ring on the torso | 370 kg; 538 kg |

| Load, slew ring given nothing | Worst steel stress (limit 573) | Bolts used |
|---|---|---|
| 1 209 kN sideways, any direction | 374 MPa, lip root | 55 % with prying |
| 809 kN lengthways, plastic load of the cab | 278 | 43 % |
| 1 500 kN down | 282 | 11 % |
| 765 kN, the ISO 3471 minimum | 268 | 42 % |
| Machine on its side, torso hanging at 1.5 g | 107 | 17 % |
| Ring broken: walking at 21 deg lean; M2; 200 kN | 119; 162; 191 | 27 % |

- **What it does for the two cases above 0.25** (walking 0.38, M2 0.39): nothing while the ring is whole, because of the free travel. If the ring fails, the torso drops up to 4 mm and stays on. It does not make the ring itself acceptable.
- **Found on the way:** 12 of the 52 torso ring bolts sit under plates and could not be fitted. They become studs with nuts, reached through twelve 90 x 90 mm arches, which are in the shell model.
- **Not yet designed:** 1.6 MN from the boom acting as a roll stop, and the 8 200 kN per fork that package D is rerunning.

**Enquiry for Liebherr, ring KUD01897-040WO15-900-000** (outer ring on the torso, axis upright):

| Case | Axial kN | Overturning kNm | Radial kN | Radial / axial | How often |
|---|---|---|---|---|---|
| M2 stall | 368 | 1 290 | 141 | 0.38 | Up to 1 000 times (assumed) |
| Cutting | 318 | 970 | 92 | 0.29 | 3 000 h |
| Tool force 200 kN | 426 | 1 807 | 225 | 0.53 | Once |
| Walking, 21 deg lean, x 1.3 | 294 | 653 | 113 | 0.38 | Every step on the steepest slope |

1. Is the ring good for each case? 2. Is the load factor 1.0 or 1.4 for this type, and does the 1.8 machine factor apply to the curve too (then up to 0.92)? 3. What play and tilt does it have in each case, given 3 mm of catcher travel? 4. If not, is your three-row ring ROD01972-018DA15-900-000 (S-A1) right? 5. What seat flatness is needed under load, against @FL@ mm calculated? 6. How are 52 x M27-10.9 tightened through a 45 mm seat as studs with nuts?

## 4. Torso
Shell model, 27 695 nodes, 60 mm mesh, loads from package C's table over 208 poses and directions. Mass **7 835 kg** (4 757 before).

- **M2 stall (141 kN) fails around the boom foot only:** shoulder cheek 254 / 317 MPa (mid-plate / surface), lift lug plate 128 / 251, front base plate 153 / 228, shoulder rib 156 / 216, base plate under it 172 / 194, lift base tube 94 / 191. As you told me, I left this area for package H.
- **H's loads are 6 % higher than those used here:** 1 565 against 1 481 kN a side at M2, 2 119 against 1 996 at 200 kN.
- **Rake post** at 312 kNm: 170 of 180 MPa.
- **Cab mounts:** 997 kN pull and 363 kN shear a corner, four M30 each, 45 mm pads. The cab sits 50 mm further back.
- **If the cab could push 1 209 kN lengthways the torso would fail.** Package D gives 809 as its plastic load; that must stay true.
- **Mesh:** going from 90 to 60 mm raises the cheek from 195 / 253 to 254 / 317 MPa, so **this peak has not converged and may be higher still.** Two more plates also cross 180 at 60 mm.

## 5. Hip frame
Half model, 28 312 nodes, 77 load cases combined with every foot load, gait and push direction. Package G's own bay plates are in it. Decks and webs are 10 mm, 14 / 12 mm beside the slew ring. New bulkhead at x -1.16 for the roll frame.

@FRTAB@

- **Fatigue:** worst spot is the bottom deck at @FATAT@. Category 90 is used on the plate surface, factor 1.35, 1.3 on every step, 75/20/5 % of steps at 0/10/25 deg. The spectrum is assumed. **Weld toes are not modelled.**
- **Mesh:** @MESH@

**Bay loads for package G,** kN, kNm; largest over all cases and both sides:

@BAY@

## 6. Outer roll frame (D-31, D-33): where the frame can take it
**Best places: x -1.16 and -4.54 m, y +/-1.10 m, on the side web with a full bulkhead behind,** which package D has adopted. Not under the slew ring, and not on package G's bracket bays.

| Roll frame | Push, kN | Frame stress outside the foot zones, MPa (650) | At the feet |
|---|---|---|---|
@ROLL@

- **As drawn, the frame carries the 3 t version in sideways rolls, but not the 5.3 t version you chose.** This is elastic; plastic hinges are not yet credited.
- **Strengthening for 5.3 t will need more than your 400 kg.** My estimate is 0.9 to 1.1 t: 25 mm web inserts at four feet, and 18 mm bulkheads at x -1.16, -1.37 and -4.54. **Not drawn or calculated. Please decide first.** The S960 frame near 4.2 t (D-40) was not checked here.

## 7. Larger cooler, ring line, accumulators (CR-B21)
**Fits for 3.6 m2 and 7 100 kg,** on envelopes I assumed. Cooler at x -4.05 to -3.55, z 2.18 to 4.00, 2.0 x 1.8 m. Two 76 mm lines inside the frame at y +/-0.085, z 1.665. Two 32 l accumulators on the rear deck at y +/-0.45.

**Had to move:** front 50 l accumulators and valve banks (inside the frame), ballast bolts, slew stops (outside the ring), slew cylinders to z 1.865, ladders (now slide up instead of folding). **The X12 with in-line pumps and 4.1 m2 cooler is not yet laid out;** its pump line is about 1.45 m longer than the engine, so expect the tanks to move.

## 8. Mass and ballast
| kg | List | Now | Change |
|---|---|---|---|
| Hip frame: my plates 5 660, package G's bays 7 126, slew seat, catcher lip, fittings 3 229 | 10 663 | **16 015** | **+5 352** |
| Torso with hook ring | 4 757 | **7 835** | **+3 078** |
| Legs as package G has them | 17 936 | 22 298 | +4 362 |
| Cab, power at 7 100, cylinders, old arm | | | +470 |
| **Ready to work, no ballast** | 69 121 | **82 384** | **+13 262** |

- **Needed ballast is zero.** With the ten blocks still in the list it would be 87.0 t. The 14-block design (462 kg each) stays available; bolt-hole fatigue damage 0.27.
- **Not included:** roll frame 5.3 t, its mounts, package H's arm (about the same as the list).
- **Frame and torso together are 23 850 kg, against the new limit of 22 300 (D-40), before roll frame mounts. FAIL.** Next step. Where it could come out: (1) once the outer roll frame takes the roll, size torso and catcher for the machine on its side instead of 1 209 kN, about 1.5 to 2 t; (2) package G's bays, now 45 % of the frame; (3) S960 in the frame helps static cases only, since fatigue governs the decks. All estimates. An earlier frame with 8 mm decks throughout failed fatigue (damage 1.8), so 8 mm can only go in some bays.

## 9. Kept from revision 4
- **Pins and bushes, worst use:** knee-cylinder lug pin 518 of 533 MPa at the relief; hip pin 327 of 400 at W1; hip bush 104 of 140 MPa at W1, 118 of 210 at W4. Fatigue life: hip-lug pin 15 000 h, foot rib 15 300 h, against 5 000.
- **W4D, 485 kN once:** worst part is the ankle socket on two opposite rocks at 88 % of the proposed limit. These limits (EN 13001 factors 1.1 and 1.1) are from knowledge, **not read. TO VERIFY.** After such an event stop, test the hip-lug bosses and check the pins.
- **Reach:** weakest walking limit 270 kN at 2.03 m, against 208 used by package E; weakest lost-leg limit 361 kN.
- **Foot load gauges (SF03):** two bridges in a 50 mm bore in the ankle stud, +/-4.3 kN at W1; set the 20 kN test at 25 kN. Maker and PL e TO VERIFY.
- **Walkways:** ladder 0.42 m from walking legs. The left ladder head is clear only from slew -40 to 0 deg. Drop time not tested.
- **Making:** S690QL, EN 1090-2 EXC3, preheat 75 deg C over 30 mm and 100 over 44 (S-A4), welds tested after 48 h.

**+20 % load:** these fail: torso boom foot, ring seat plate and cab beams; frame W4 @W4x@ and M2 @M2x@ MPa, frame fatigue @FATx@, femur, hip and knee pressure in W4, knee in W1, foot pressure 526 kPa. -20 %: everything of mine passes except the boom foot and the mass.

## 10. Rerun, assumptions, requests
**Order:** `calc_leg`, `calc_catcher`, `calc_torso_fe 60 solve`, `frame_mesh 110`, `calc_frame_fe`, `calc_frame` (also with BAL=14 and BAL=0), `calc_slew_clash`, `calc_linkage`, `calc_reach`, `calc_accidental`, `calc_ankle`, `calc_ballast`, `calc_clash`, `make_bom`, `make_figure`. The shell runs take 20 to 60 minutes each; `calc_catcher` 84 s on the shared machine; the rest under a minute. Add 1.2 or 0.8 for sensitivity.

**Assumed:** equipment envelopes; 1 000 stalls; step spectrum; 1.2 on cab loads in the torso; yield at S690 welds 650 and S960 welds 860 MPa. **TO VERIFY:** Liebherr's answers; accidental limits at the standards; bush wear in grit; cylinder dead lengths; EN 1993-1-9 categories.

**Change requests**
- **CR-A10 (G):** 60 mm access holes for the M36 bolts in the upper plates at L2/R2; thicker deck plates grow inward; bulkheads at L2 cut away above z 1.78; edge zones from |y| 0.60. Knee barrel clearance.
- **CR-A11 (B):** confirm envelopes, slew cylinder z 1.865, ring line, valve banks at z 1.69-2.01.
- **CR-A12 (D):** cab 50 mm back, 45 mm pads; foot brackets 500 x 450 mm on the side web; keep the lengthways cab load at 809 kN.
- **CR-A13 (H):** shoulder and lift base layout, then I rebuild the forks.
- **CR-A14 (lead):** masses above, ballast zero, **the 76.5 t ceiling**, and more than 400 kg for the roll frame mounts.

**Better if money allows** (rough, no quotations): full-scale fatigue test of one leg, GBP 0.8-1.2 M; strain gauges on the first frame and torso, 0.1-0.2 M; forged nodes at hip lug and boom foot, 0.3-0.5 M; three-row roller ring if Liebherr advises it.
