# Package H: cutting arm structure

Every figure comes from the scripts in this folder; `design.py` holds all sizes. Frames: x forward, y left, z up; boom, stick and hitch frames start at the shoulder, elbow and wrist pins. Standards were **not read** (see `sources.md`). "Fail" and "TO VERIFY" mean what they say.

## 1. Result

| Check | Result | Limit | Verdict |
|---|---|---|---|
| Overlap, 426 part pairs, 5 working poses and 8 range corners | none | none | Pass |
| Running gaps, 411 pairs, 105 poses | smallest margins kept | 10 mm, hoses 25, cab 100 | Pass, 0 fails |
| **Arm to cab** (shoulder boss, every pose; C counted 59 on the old arm) | **100 mm** | 100 | Pass, **nothing spare for tolerance** |
| Arm against own legs and hip frame when slewed | **touches at 20 to 40 deg in low poses** | 0 | **Fail without package E's interlock**, as before |
| Plate stress at M2, boom / stick / hitch | 168 / 88 / 138 MPa | 180 (aim 165) | Pass; boom 2 % over the aim |
| Plate stress at 200 kN once | 230 / 121 / 192 MPa | 521 to 570 | Pass |
| Life, 3 000 h wanted: boom / stick / hitch | 5 803 / 3 952 / 3 611 h; lowest on the finest meshes 3 067 h (hitch) | 3 000 | Pass, thin |
| Same with **5 % damping instead of 8 %** | **2 535** / 3 130 / **2 327 h** | 3 000 | **Fail by 3 and 5 % in stress** |
| Same with **all vibration at 4 x drum speed** | **76 / 91 / 261 h** | 3 000 | **Fail** (section 5) |
| Cylinder pressure at M2: lift / stick / tilt | 258 / 275 / 248 bar | 320 | Pass |
| Buckling factor at M2: lift / stick / tilt | 10.6 / 37 / 56 | 3 (mine) | Pass |
| Arm raises itself, relief over need | 1.51 | 1.0 | Pass |
| Force held at the reliefs, cutting down | 91.8 kN | 91.7 | Pass by 0.1 % |
| Same, crest sump | **81.6 kN** (C had 85) | 91.7 | **Fail, as before, 4 % worse** |
| Mass, each with its cylinders: boom / stick / hitch | **3 471 / 2 222 / 609 kg** | 4 200 / 3 000 / 650 | Pass |

## 2. Design

The old arm failed where plates ended in the air and forces had to jump sideways. Here **each side of the arm is one line of plate**, and each boss is one piece with it.
- **Boom, side plates at |y| 283 mm:** 78 mm foot (shoulder and stick-cylinder bosses), 26 mm web, 50 mm fork cheek (elbow and lift bosses). A 275/150 tube through both sides carries the lift cylinders on stub pins.
- **Stick, webs at |y| 210:** closed box, 43 mm node plates holding the tail and tilt bosses, tubes at elbow and wrist. **One** central stick cylinder 260/180 replaces two 180/125.
- **Hitch, side plates at |y| 261, outside the stick:** 46 mm, machined with bosses and weld ledges. Central tilt cylinder 240/140. The flange keeps KEMROC's **LB40 hole pattern**; its dimensions are TO VERIFY.
- **Welds** sit 60 to 100 mm away from the side plates on machined ledges. All load-carrying welds are full penetration, so there is no root gap to check; three closing welds made from one side were checked at the root (class 71): 10 954 h or more.
- **Hard stops** are the cushioned cylinder ends, so they add no mass. Boom -2.9 to 78.2 deg, stick to boom -101.5 to -22.0, tool to stick -53.3 to -10.7.
- **Hoses** run on the right, away from the cab. Smallest bend radius 391 mm: needs compact-bend hose, TO VERIFY.

| Toe | Crest | Elbow section | Load path |
|---|---|---|---|
| <img src="layout_toe.png" width="210"> | <img src="layout_crest.png" width="210"> | <img src="section_elbow.png" width="210"> | <img src="load_path.png" width="210"> |

## 3. Clash

`clash_gaps.json`, `clash_volume.json` and `clash_slew.json` list all pairs. The rock face stays 53 mm clear of the nearest part (hitch). Zero gaps in the slew run, for package E: stick, hitch and cutter against front legs L1 and R1, and hitch and cutter against the hip frame, in the poses with the drum below about 0.5 m, from 20 deg of slew.

**Swept volume for package D,** slew +/-40 deg: `swept_profile.csv`, `swept_slew40.stl`. Largest radius from the waist axis 6 225 mm, top 6 750 mm, largest |y| 4 320 mm.

## 4. Loads and stress

<img src="stress_M2.png" width="430">

| Largest forces, kN | M2, 141.4 kN | 200 kN once | 260 kN |
|---|---|---|---|
| Shoulder / elbow / wrist, one side | 1 565 / 909 / 714 | 2 119 / 1 259 / 1 000 | 2 685 / 1 618 / 1 292 |
| Lift (each) / stick / tilt | 800 / 759 / 739 | 1 033 / 1 026 / 1 011 | 1 271 / 1 299 / 1 290 |
| Highest pressure if locked, bar | 275 | 398 | 541 |
| Highest pin bending, MPa (tilt load pin) | 307 (limit 350) | 419 | 535 |

- **Method:** shell models, any force direction, all poses. "Plate stress" is mid-plate, outside half a plate thickness plus 12 mm from a corner or T joint. Surface stress at M2 reaches 355 MPa at the shoulder boss.
- **Checks:** box beam 10.34 and 12.19 MPa against 10.34 and 12.20 by hand. A case solved directly equals the added unit loads: boom 86.6 and 86.6, stick 52.0 and 52.0 MPa. Forces left over: 0.0 kN.
- **Three meshes** (life in h, coarse to fine): boom 60/42/30 mm 835, 5 803, 5 877; stick 48/34/24 mm 5 192, 3 952, 3 578; hitch 40/28/20 mm 2 757, 3 611, 3 067. The coarse boom mesh is too rough at the lift tube. The hitch has not settled better than about 6 % in stress.
- **Solver fault, for package A:** CalculiX 2.21 gave wrong results from the second load step on when plates meet on a curved tube (0.78 mm became 20.8). I run one job per step. A's scripts use many steps in a job; one step run alone would show whether A is affected. I have not shown that it is.

## 5. Fatigue

Three-joint vibration model, 8 % damping (assumed), 3 000 h at 65 rpm, 50 % force swing, always in the worst direction (cautious). Force increase at 1, 2 and 3 times drum speed: lift 1.09, 1.56, 2.25; stick 1.05, 1.31, 1.71; tilt 1.03, 1.18, 1.49. The reviewer had 1.11, 1.66, 2.19 for the lift.

| Life, h | Nominal | 5 % damping | Soft legs | Legs half as stiff | All at 4 x | 4 x, 5 % damping |
|---|---|---|---|---|---|---|
| Boom | 5 803 | **2 535** | 4 926 | 3 683 | **76** | **26** |
| Stick | 3 952 | 3 130 | 3 140 | **2 590** | **91** | **31** |
| Hitch | 3 611 | **2 327** | 3 324 | **2 971** | **261** | **93** |

- **Four times drum speed meets a natural frequency** near 4.2 to 5.1 Hz. Stresses would have to fall to about half. More steel is the wrong cure. **The first cutting trial must measure the spectrum,** and a vibration limit must stop cutting at that speed.
- **Bores:** lowest 3 534 h (lift tube), 3 560 h (wrist); at 5 % damping 2 851 h (wrist).
- **Classes used:** one piece 125, ground butt 112, other full-penetration welds 100, shear 80 and 100, thickness factor (25/t)^0.2, partial factor 1.35. From general knowledge: **TO VERIFY.**

## 6. One-off events

**Roll-over, 1.6 MN into the parked boom (package D). It holds with no added mass.** Torso locked at zero slew.

| 1.6 MN in any direction at the elbow | Use of fully plastic strength |
|---|---|
| Boom sections / shoulder boss / shoulder pin | 0.43 / 0.50 / 0.79 |
| Lift stub pin / rod in pull | 0.76 / 0.47 |
| Open fork pushed sideways, solid model from the CAD body | holds 1.6 MN with 25 mm movement and 0.7 % strain; gives way near 1.9 MN |

- **It does not fold into the cab.** Bent 100 mm sideways at the upper stop it still clears the cab by 97 mm, bent 300 mm by 32 mm. If the lift cylinders tore off, the boom would pass beside the cab, but a left lift rod still attached would touch it from about 105 deg.
- **D's model gives the boom more than it has.** Along its length and sideways it takes 1.6 MN. Square to its length in the vertical plane the reliefs let it move at **99 kN backwards** (0.54 m of elbow travel, then the stop) and **207 kN downwards**. D should rerun with that. With the boom at a quarter of its force D already found 5 cab touches in 48, 42 kJ at most.
- **What D's own runs show** (`roll_loads.json`): sideways rolls load the boom in 6 of 80 runs, 0.65 MN at most. The largest force, **1.30 MN aft and down**, comes from going over the back. There the boom sees 231 MPa.
- **Stick, hitch and cutter** get up to 4.0 MN in D's model. **Not checked and not promised.**
- **Free help:** park the boom against its upper stop when walking, and the 0.54 m of travel is gone. C, D and E to agree.
- **Not checked by me:** torso forks at up to 8 200 kN a side (3 440 for D's own forces), lift base, slew lock and slew ring (A); lift cylinder end stops, which need 1 530 kN pull each for D's forces and 3 600 kN for 1.6 MN square to the boom (B, maker).

**260 kN with both safety trips dead** (`over260.py`; any direction, all poses). With the tilt relief at 75 bar this arm can push 255 kN; at 51 bar, 227.
- **Nothing yields.** Closest is surface bending at the boom's shoulder boss, 614 of 630 MPa, so first local yield is near 267 kN. Mid-plate the most is 293 of 650 MPa (boom foot). Pins stay elastic: 535 of 900 MPa (steel assumed).
- **Nothing breaks off or reaches the cab. Mass needed: 0 kg.** The usual 1.21 factor is kept mid-plate, not at the surface.
- **The cylinders are the weak point:** if locked, up to 541 bar. They need relief on the locked side or a proof pressure above that. Not checked: cutter bolts and the EK 160 itself.

## 7. Mass

| kg | Today | New | Change | What drives it |
|---|---|---|---|---|
| Boom, two lift cylinders, hoses | 3 473 | **3 471** | -2 | |
| Stick, stick and tilt cylinders, guards | 2 455 | **2 222** | -233 | one stick cylinder, shorter load path |
| Hitch | 399 | **609** | **+210** | see below |
| Sum | 6 327 | **6 302** | **-25** | |

**The hitch's +210 kg:** 125 kg is load pins (110) and bushes (15). **C's 399 leaves out its three load pins, 103 kg, which C says package E counts: count them once.** The other 85 kg is steel. Turning single features back in the CAD model gives: side plates 46 instead of 25 mm, 72 kg (fatigue at the ledge ends); flange 45 instead of 36 mm, 27 kg (bending at the upstands); lower plate and ledge, 17 kg (side force; the ledge was at 228 MPa); boss sizes, 7 kg. Together 123 kg; the open shape saves the rest.

**Centres of mass, walking pose (x, z in m; y 0):** boom group 2.48, 4.09; stick group 2.83, 5.29; hitch 4.08, 4.84. Own frames: `masses.json`.

## 8. Requests and open points

- **A:** shoulder 1 565 kN a side at M2 and 2 119 at 200 kN; lift base 800 and 1 033 kN each; bosses at |y| 229 to 350 mm, pin stays 160 mm. Check the roll forces in section 6. Your outer fork cheek ends at |y| 448 mm, 2 mm short of the cab side at 450, if the cab reaches that far forward.
- **B:** stick 1 x 260/180, stroke 1 150 mm; tilt 240/140, stroke 400 mm; lift 200/140, stroke 1 040 mm; cushioned ends rated as hard stops; proof pressure at least 400 bar.
- **C:** new linkage, wrist pin 100 mm below the cutter axis; crest sump hold 81.6 kN; tilt relief of 75 bar gives 255 kN here.
- **D:** rerun the roll with the boom's true resistance; swept volume files above.
- **E:** wrist and tilt load pins 140 mm, 714 and 739 kN at M2; slew interlock; vibration limit at 4 x drum speed; count the load pins once.
- **TO VERIFY:** fatigue classes, thick S690 yield, pin and rod steel, LB40 dimensions, EK 160 hose ports, compact hoses, prices.
