# Package H: cutting arm structure

Every figure comes from the scripts in this folder; `design.py` holds all sizes. Frames: x forward, y left, z up; boom, stick and hitch frames start at the shoulder, elbow and wrist pins. Standards were **not read** (see `sources.md`). "Fail" and "TO VERIFY" mean what they say. "Reserve" is in stress: the factor by which all stresses could rise before life falls to 3 000 h.

## 1. Result (repair 1)

| Check | Result | Limit | Verdict |
|---|---|---|---|
| Overlap, 457 part pairs, 5 working poses and 8 range corners | none | none | Pass |
| Running gaps, 438 pairs, 105 poses | all kept; smallest 10.0 (stick to hitch) | 10 mm, hoses 25, cab 100 | Pass |
| **Arm to cab** (shoulder boss, every pose) | **110 mm** | 100 (110 wanted) | Pass; stick cylinder pin 106 mm |
| Arm against own legs and hip frame when slewed | **touches, see section 3** | 0 | **Fail without package E's interlock**, as before |
| Plate stress mid-plate at M2, boom / stick / hitch | 130 / 106 / 94 MPa | 180 (aim 165) | Pass |
| Same at 200 kN once | 182 / 148 / 132 MPa | 521 to 570 | Pass |
| One-time check, (mid/650)^2 + bending/975, at 200 kN | 0.20 / 0.10 / 0.32 | 1 | Pass (0.52 at 302 kN) |
| **Life at 5 % damping,** finest mesh, h (reserve); box corners by the project rule, raw stick reading there **536 h**, see section 5 | 4 114 (1.07) / 3 532 (1.03) / 3 408 (1.03) | 3 000 | **Pass** |
| Same, **every weld class 100 at most** (P2-3.14; mine are 112, ground flush) | **2 641 (0.97)** / **2 103 (0.93)** / **2 571 (0.97)** | 3 000 | **Fail** |
| Same as row 1, new pins, bent by their load (tight) | **2 745 (0.98)** / 3 430 (1.03) / 3 193 (1.01) | 3 000 | **Fail** |
| Same, pins at the **wear limit** | **1 909 (0.91)** / **2 504 (0.96)** / **2 696 (0.98)** | 3 000 | **Fail** |
| For comparison, 8 % damping / 8 % and worn pins | 5 967 (1.15) / 5 032 (1.11) / 4 801 (1.10); 3 531 (1.03) / 3 447 (1.03) / 3 752 (1.05) | 3 000 | **Pass** / **Pass** |
| Pins themselves, lowest (lift stub) | 3 018 h | 3 000 | Pass on a contact factor of 1.5; **351 h at 2.0: TO VERIFY** |
| All vibration at **4 x drum speed** | **114 / 100 / 391 h** | 3 000 | **Fail** (section 5) |
| Cylinder pressure at M2: lift / stick / tilt | 257 / 275 / 248 bar | 320 | Pass |
| Buckling factor at M2: lift / stick / tilt | 10.5 / 37 / 56 | 3 (mine) | Pass |
| Arm raises itself, relief over need | 1.51 | 1.0 | Pass |
| Force held at the reliefs, cutting down | 91.9 kN | 91.7 | Pass by 0.2 % |
| Same, crest sump | **82.1 kN** | 91.7 | **Fail, as before** |
| Mass, each with its cylinders: boom / stick / hitch | **3 635 / 2 146 / 649 kg** | 4 200 / 3 000 / 650 | Pass |

**Two claims of the first issue were wrong.** The vibration was too small by a factor of 1.41 (the reviewer's N1), and pin steel 42CrMo4 does not reach 900 MPa at this size. Both are corrected here.

## 2. Design

**Each side of the arm is one line of plate**, and each boss is one piece with it.
- **Boom, side plates at |y| 281.5 mm:** 90 mm foot (shoulder and stick-cylinder bosses), 28 mm web, 52 mm fork plate (elbow and lift bosses). A 284/140 tube through both sides carries the lift cylinders on stub pins. The pins bear only out to |y| 326, so they load the plate and not the free end of the tube.
- **Stick, webs at |y| 208:** closed box, 43 mm node plates with the tail and tilt bosses, 40 mm wrist cheeks, tubes at elbow and wrist. One central stick cylinder 260/180.
- **Hitch, side plates at |y| 264, outside the stick:** 52 mm, 77 mm at the upper rim, machined with bosses and weld ledges. Central tilt cylinder 240/140. The flange keeps KEMROC's **LB40 hole pattern**; its dimensions are TO VERIFY.
- **Elbow keepers:** a split plate at each end of the elbow pin ties both fork arms together, so both take side force.
- **Corners:** every root where a flange or closing plate meets a side plate has a machined radius of 20 to 25 mm (95 at the foot, 48 at the lift tube, 20 between tube and lower flange, 260 at the fork toe). No ledge ends in the air.
- **Welds** sit 65 to 238 mm away from the side plates, are full penetration and are **ground flush on both faces**. Thick plate runs down 1:4 to the web, and the butt weld sits 35 mm beyond the end of that taper. The life depends on this workmanship.
- **Hard stops** are the cushioned cylinder ends. Boom -2.9 to 78.2 deg, stick to boom -101.5 to -22.0, tool to stick -53.3 to -10.7.
- **Hoses** run on the right, away from the cab. Smallest bend radius 391 mm: needs compact-bend hose, TO VERIFY.

| Toe | Crest | Elbow section | Load path |
|---|---|---|---|
| <img src="layout_toe.png" width="210"> | <img src="layout_crest.png" width="210"> | <img src="section_elbow.png" width="210"> | <img src="load_path.png" width="210"> |

**Pins and fits** (steel 34CrNiMo6 +QT, 1.6582: yield 700 MPa or more at 100 to 160 mm, supplier data, TO VERIFY)

| Pin | Diameter / bore, mm | Fit | Sleeve crown radius |
|---|---|---|---|
| Elbow, wrist | 150/80, 140/100, **right through** | H8/f7 | 3 000 in the stick tubes, 1 000 in fork and hitch |
| Stick base, tail, tilt base, tilt rod | 160/80, 150/80, 140/80, 150/95 | H8/f7 | 1 000 |
| Lift stubs | 140/50 | interference fit in the cross tube | none |

- New play 0.04 to 0.15 mm. **Change the sleeve at 0.5 mm play or when its crown is worn flat over 20 mm.**
- **No grooves or cross holes in the pins between the bosses:** grease through the eyes, strain gauges inside the bore.

## 3. Clash

`clash_gaps.json`, `clash_volume.json` and `clash_slew.json` list all pairs. The first repair shape really overlapped the lift rods, the folded stick and the torso; that is cured. The rock face stays 38 mm clear of the nearest part (hitch). Zero gaps in the slew run, for package E: stick, hitch and cutter against front legs L1 and R1, and hitch and cutter against the hip frame, with the drum below about 0.5 m, from 20 deg of slew.

**Swept volume for package D,** slew +/-40 deg: `swept_profile.csv`, `swept_slew40.stl`. Largest radius from the waist axis 6.23 m, top 6.75 m, 4.32 m to the side at 40 deg.

## 4. Loads and stress

<img src="stress_M2.png" width="430">

| Tool force, any direction | M2, 141.4 kN | **147 kN (0.1 s trip)** | 200 kN once |
|---|---|---|---|
| Mid-plate, boom / stick / hitch, MPa | 130 / 106 / 94 | **135 / 110 / 97** | 182 / 148 / 132 |
| Surface, boom / stick / hitch, MPa | 217 / 139 / 289 | 225 / 144 / 300 | 303 / 195 / 408 |
| Shoulder / elbow / wrist, one side, kN | 1 587 / 910 / 713 | 1 639 / 944 / 742 | 2 148 / 1 260 / 999 |
| Highest cylinder pressure, bar | 275 | 284 | 397 |
| Highest pin bending (wrist), MPa | 361 | 376 | 506 |

- **147 kN passes:** 180 MPa and 320 bar are both kept, with 28 % and 13 % to spare.
- **Method:** solid models from the CAD bodies, 10-node elements, every pose, 61 force directions. Mid-plate is the mean of the stresses on both faces and is read **everywhere, weld toes included**. This is stricter than D-53 for every plate thickness, so no thin plate fails under the new rule. Governing corners have 6.5 to 11 mm elements.
- **Pins at M2, without play / at the wear limit:** mid-plate 133 / 106 / 98 / then 137 / 106 / 103 MPa, limit 180.
- **Checks** (`check_solid.json`): beam and plate with a hole against theory; hitch against CalculiX within 0.001 mm; every pose in balance.

## 5. Fatigue

Three-joint vibration model, 3 000 h at 65 rpm, 50 % force swing, always in the worst direction (cautious). Force increase at 1, 2 and 3 times drum speed (8 %): lift 1.09, 1.57, 2.25; stick 1.05, 1.31, 1.71; tilt 1.03, 1.18, 1.49.

| Life, h (reserve) | Boom | Stick | Hitch |
|---|---|---|---|
| **5 % damping,** working mesh | 4 167 (1.07) | 4 146 (1.07) | 3 509 (1.03) |
| **5 % damping,** finest mesh | 4 114 (1.07) | 3 532 (1.03) | 3 408 (1.03) |
| Same, weld class 100 at most | **2 641 (0.97)** | **2 103 (0.93)** | **2 571 (0.97)** |
| Same as line 2, new pins, tight | **2 745 (0.98)** | 3 430 (1.03) | 3 193 (1.01) |
| Same as line 2, pins at the wear limit | **1 909 (0.91)** | **2 504 (0.96)** | **2 696 (0.98)** |
| 5 %, soft legs (1.1 MN/m sideways) | 3 616 (1.04) | 3 452 (1.03) | 3 276 (1.02) |
| 5 %, legs half as stiff | 3 691 (1.04) | **2 859 (0.99)** | **2 818 (0.99)** |
| 8 %, working mesh | 6 672 (1.17) | 5 924 (1.15) | 4 931 (1.10) |
| 8 %, finest mesh | 5 967 (1.15) | 5 032 (1.11) | 4 801 (1.10) |
| 8 %, pins at the wear limit | 3 531 (1.03) | 3 447 (1.03) | 3 752 (1.05) |
| 8 %, all vibration at 4 x drum speed | **114 (0.52)** | **100 (0.51)** | **391 (0.67)** |

- **Mesh scatter:** reserve at 5 % from working to finest mesh: boom 1.07 to 1.07, stick 1.07 to 1.03, hitch 1.03 to 1.03. The change is as large as the reserve in the stick, so the stick's margin is thin.
- **Box corners, web to flange, are read by the project rule** (0.4 t and 1.0 t, `corner.py`), not on the corner itself. The model is sharp there, and the raw stick reading does not settle: 9 685, 536 and 1 804 h on three meshes (`stick_corner.py`). By the rule the reserve is 1.34, 1.31 and 1.24 (boom 1.22) at class 100.
- **Open, and a likely fail: how the last box seam is welded.** If its root cannot be reached from inside it is class 71, and the lowest reserve is **0.89**. Cure without mass: move the closing seam into the low-stressed middle of a flange, or weld it on both sides through hand holes. Not designed yet.
- **Project fatigue rules (P2-3.14):** damping 5 %, butt joints counted as welds and the one-time check are met. Walking adds nothing: its stress range is at most 0.52 of the cut-off (`walking.py`). **Not met: weld class 100 at most.** Welds then fail by up to 7 % in stress. The slew share is not used; I take the worst direction all the time, which is stricter.
- **For the reviewer:** besides the 1.41 factor, my model and his both stopped at 12.5 Hz. The arm still answers above that, so mine now runs to 40 Hz. This lowers the lives further and is included.
- **Design for 5 % damping.** The 8 % was package C's assumption; nobody has measured it or named a source, and a steel arm on locked cylinders has little else to damp it. The arm meets 5 % with the pin force at its design place, but **not when the pins bend under load (boom 0.98) nor at the wear limit**. Steel for it is in the mass below.
- **Force histories:** no file; `dyn.py` makes them. Copies made after 24 Dec 22:39 hold the corrected scatter. At a shoulder detail 5 % needs about 8 to 13 % less stress than 8 %, for forces down and back up to 34 %.
- **Pin play matters as much here as on the legs.** With plain cylindrical bores and worn pins the stick falls to **280 h**, because the force moves to the boss edge. Crowned sleeves keep it within 16 mm of the middle. They add no mass but they are **not optional**.
- **The wrist pins were two stubs.** Their overhang would have broken the stick's wrist tube after about 60 h. Nobody had seen this. One through pin now carries it.
- **Keepers:** if they come loose and one fork arm takes all the side force, the boom lasts **1 273 h**. Check them at every service.
- **Pins:** the tilt rod pin at 140 mm would have lasted 1 852 h, so it is now 150. Lives by a machine-part method (0.45 of the strength, safety 1.35). The plate rule (class 160) would give only 98 h, but is not meant for ground alloy-steel pins. **TO VERIFY with the pin maker.**
- **Four times drum speed meets a natural frequency** near 4.2 to 5.1 Hz. More steel is the wrong cure. **The first cutting trial must measure the spectrum,** and a vibration limit must stop cutting at that speed.
- **Not calculated:** the narrower contact arc of a pin with play, and pressure on the crowns.
- **Classes used:** machined parent plate 160, box plate 125, butt weld ground flush 112, T-joint with radius 100, thickness factor (25/t)^0.2, partial factor 1.35. From general knowledge: **TO VERIFY.**

## 6. One-off events

**Roll-over, 1.6 MN into the parked boom (package D). The boom holds; two pins do not at the full 1.6 MN.** Torso locked at zero slew.

| Use of fully plastic strength | 1.6 MN, any direction, at the elbow | Forces of D's own runs |
|---|---|---|
| Boom sections / shoulder boss | 0.36 / 0.62 | 0.17 / 0.26 |
| Shoulder pin (yield 700 assumed) | **1.16** | 0.49 |
| Lift stub pin, cylinder at its stop | **1.34** | 0.57 |
| Open fork pushed sideways, 40 mm solid mesh | holds 1.6 MN with 18 mm movement; gives way near 2.3 MN | - |

- **New: at the full 1.6 MN the pins bend,** because the corrected pin steel is weaker than I first claimed. The reliefs open first unless a cylinder is at its stop.

- **It does not fold into the cab.** Bent 100 mm sideways at the upper stop the boom clears the cab by 101 mm (its cylinder pin 93), bent 300 mm by 32 mm. If the lift cylinders tore off, a left lift rod still attached would touch the cab from about 105 deg.
- **D's model gives the boom more than it has.** Square to its length in the vertical plane the reliefs let it move at **99 kN backwards** (0.54 m of elbow travel, then the stop) and **207 kN downwards**. D should rerun with that.
- **What D's own runs show** (`roll_loads.json`): 1.30 MN at most, aft and down, over the back. There the boom sees 144 MPa mid-plate.
- **Stick, hitch and cutter** get up to 4.0 MN in D's model. **Not checked and not promised.**
- **Not checked by me:** torso forks, lift base, slew lock and slew ring (A); lift cylinder end stops (B, maker).

**Feed cap stuck open 188 kN; both trips dead 271 to 302 kN** (`over260.py`, `strength.py`; any direction, all poses)

| | 188 (cap stuck) | 237 | 271 | 302 kN |
|---|---|---|---|---|
| Wrist pin, surface bending, MPa (yield 700) | 477 | 598 | 682 | **759** |
| Same, share of fully plastic strength | 0.56 | 0.70 | 0.80 | 0.89 |
| Highest surface stress in any plate, MPa (yield 630 to 690) | - | - | 407 / 263 / 552 | 452 / 293 / 615 |
| Cases over the 380 bar holding relief | 0 | 1.7 % | 5.4 % | 11.3 % |

- **At 302 kN only the skin of the wrist pin yields,** from about 278 kN. No plate yields.
- **Nothing breaks off or reaches the cab. Mass needed: 0 kg.** The 1.21 factor is not kept at 302 kN.
- **The holding valves open first in about one case in nine** (up to 640 bar if locked): the arm then gives way towards its cushioned ends. Not checked: cutter bolts and the EK 160 itself.

## 7. Mass

| kg | First issue | Now | Change |
|---|---|---|---|
| Boom, two lift cylinders, hoses | 3 471 | **3 635** | +164 |
| Stick, stick and tilt cylinders, guards | 2 222 | **2 146** | -76 |
| Hitch with wrist and tilt load pins | 609 | **649** | +40 |
| Sum | 6 302 | **6 430** | **+128** |

Package B's final cylinders (D-64: 374, 609, 293 kg) are 91 kg lighter than in the first issue, so **my own parts grew by 219 kg. The whole arm is up +128 kg against 100 allowed.** The steel went into the boom foot (90 mm), fork (52), web (28) and lift tube, the hitch rim, radii, keepers and larger pins. About 65 kg of it is for 5 % damping: with a foot of 82 and a web of 26 mm the foot heel has a reserve of only 0.96 there. Centres of mass: `masses.json`.

## 8. Requests and open points

- **A:** **design for 5 % damping;** your force histories of 25 Dec 00:09 are still right at 8 % (life within 5 %); shoulder 1 587 kN a side at M2 and 2 148 at 200 kN; lift base 800 and 1 033 kN each; shoulder bosses now at |y| 229 to **340** mm (were 350), so the outer thrust washer grows by 10 mm; crowned sleeve 160 in my boss. I assumed 2 mrad tilt of your pin: confirm.
- **B:** confirm eyes: lift 110 wide, bore 140; stick 150 wide, bores 160 and 150; tilt 140 wide, base bore 140, **rod eye bore 150 (was 140)**. The lift barrel head must end 185 mm before the rod pin when closed: 10 mm to the boom.
- **C:** crest sump hold 82.1 kN.
- **D:** rerun the roll with the boom's true resistance; swept volume files above.
- **E:** wrist load pin is **one through pin 140/100** with a measuring section at each side; tilt load pin 150/95; gauges in the bore; slew interlock; vibration limit at 4 x drum speed.
- **TO VERIFY:** fatigue classes, thick S690 yield, pin steel and pin fatigue, LB40 dimensions, EK 160 hose ports, compact hoses, prices.
