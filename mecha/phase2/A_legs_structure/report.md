# Package A: legs and structure, revision 4
Params P2-0.7 with the lead's round 4 loads, interfaces P2-1.6. Run `calc_leg.py`, `calc_frame.py`, `calc_slew_clash.py`, `calc_linkage.py`, `calc_reach.py`, `BAL=1 calc_frame.py`, `calc_accidental.py`, `calc_ankle.py`, `calc_ballast.py`, then `make_bom.py` and `make_figure.py`. Add 1.2 or 0.8 for load sensitivity. Sizes are in `design.py`, sources (S-A#) in `sources.md`. **This is hand calculation, a 3D beam model of the frame and prism clash checks. No solid or shell finite elements, dynamics or test has been run.**

## 1. Results against tests
| Test | Value | Limit | Margin | Status |
|---|---|---|---|---|
| Leg plate, W4 373 kN | 154 MPa (coxa body) | 165 target, 180 | 14 % to 180 | Pass |
| Yaw brackets and frame, W4 | 149 MPa | 165 target, 180 | 17 % to 180 | Pass |
| **W4D, leg lost suddenly, 485 kN** | 88 % of the accidental limit (ankle socket forging) | 100 % | 12 % | **Pass on limits proposed in section 3; review needed** |
| Fatigue life, worst detail | 12 300 h (hip-lug pin) | 5 000 | 146 % | Pass |
| **Knee pressure, W1 263 kN** | 319 bar | 320 | **0.3 %** | **Pass, no margin** |
| Hip pressure, W1; hip / knee, W4 | 257; 315 / 297 bar | 320; 350 | 20; 10 / 15 % | Pass |
| Bush pressure, W1 (hip) | 104 MPa | 140 | 26 % | Pass on B-grade data |
| Cylinder, lug and barrel fouling, all poses | 13 mm smallest gap | 10 mm | 3 mm | Pass if B keeps the assumed sizes |
| Cylinder dead length, hip / knee | 0.553 / 0.695 m | 0.475 / 0.562 (estimate) | 16 / 24 % | Maker's drawing needed |
| **Slew ring in roll-over**, worse / better reading of the catalogue | 1.28 / 1.80 | 1.25 asked, 1.0 maker | 2 / 44 % | Pass |
| **Slew ring radial load / axial load, M2** | 0.39 | 0.25 | - | **Open: Liebherr must check it** |
| Mass I added, all items | 1 511 kg | 3 500 | 57 % | Pass |
| Ballast needed for 72 t; space for | 3.95 t; 6.47 t | 6.5 | - | Pass on today's masses |
| Underside with ballast | 1.12 m | 1.05 (E's model) | 0.07 m | Pass |
| Leg-to-leg gap at the 50 deg interlock | 0.30 m | 0.10 | 0.20 m | Pass; **legs collide without the interlock** |
| R06 foot pressure, walking / standing | 438 / 156 kPa | 500 / 200 | 12 / 22 % | Pass |
| R26 dead-machine recovery | Load paths only | - | - | **Not demonstrated** |

![Layout](leg_layout.png)

## 2. What changed, and two errors I found
**Two checks in revision 3 were wrong.** I checked the tibia at two points and missed the peak 0.20 m below the knee pin, just before the outer flange began. It was about 199 MPa at the old W4 of 380 kN, over the 180 limit. I also checked the coxa cylinder arm 30 mm above its root, where stress is about 7 % lower; at the root it was over 180 too. The flange now starts at 0.12 m, both parts are thicker, and the scripts scan every 40 mm.

I also had not checked fatigue of the ankle neck or the ankle socket. Both now pass.

| Part | Revision 3 | Now | Mass |
|---|---|---|---|
| Femur, S690QL, 400 wide | 20 / 16 mm plate | 22 / 18 mm, change at 0.65 m | |
| Tibia | 23 mm cheeks, 10-18 lower box | 23 mm cheeks, 22 mm flange, 12 / 16 lower box | |
| Coxa | 24 mm decks, 18 cheeks | 24 / 26 mm decks, 22 cheeks, arm flanges 35 | |
| **Leg, each** | 2 149 kg | **2 242 kg** | **+93** |
| Yaw brackets, middle / front; side webs; deck strips | 18 / 24; 7; 12 mm | 20 / 28; 8; 14 mm | |
| **Hip frame** | 10 033 kg | **10 663 kg** | **+630** |
| **Torso** | 4 721 kg | **4 757 kg** | **+36** |
| **Slew ring; bolts** | 762; 108 kg | **886; 146 kg** | **+162** |

Against the mass list the change is +738 kg for eight legs, +613 frame, -3 torso and +162 ring. The mass band lets this steel replace dead ballast.

## 3. Strength
Von Mises, MPa, over the full reach, height and force-direction range. W1 263 kN with 0.47 sideways, W4 373 and W5 365 kN with 0.38.

| Section (target 165, limit 180) | W1 | W4 | W5 | M1 | M2 |
|---|---|---|---|---|---|
| Femur box | 134 | 152 | 149 | 66 | 81 |
| Tibia | 118 | 149 | 146 | 65 | 81 |
| Coxa body | 123 | **154** | 151 | 69 | 86 |
| Coxa cylinder arms, at the root | 122 | 149 | 145 | - | - |
| Yaw bracket, middle / front | 116 / 113 | 149 / 145 | 146 / 142 | - | - |
| Frame box, all gaits and support cases | 98 | 117 | 117 | 64 | 82 |

| Pin, 36NiCrMo16 +QT, hardened | Size, mm | Stress W1 / W4 (limits 400 / 533) | Bush W1 / W4, MPa (limits 140 / 210) |
|---|---|---|---|
| Hip | 160/70 x 570 | 328 / 381 | 104 / 118 |
| Knee | 130/60 x 560 | 313 / 386 | 75 / 91 |
| Kingpins | 180/110 x 240 | 296 / 380 | 74 / 95 |
| Hip cylinder lug | 160/100 x 810 | 316 / 388; 431 at relief | cylinder eye, B |
| Hip cylinder base | 110/75 x 240 | 195 / 239 | cylinder eye, B |
| Knee cylinder base; lug | 140/95; 150/100 | 275; 284 / 349; 361; 518 at relief | cylinder eye, B |

Other W4 checks: femur at the hip lug with the hole fully deducted 149 MPa; lug boss weld 80 (limit 95); hip clevis eye 152; ankle stud 138; foot on three rocks 119; box corner welds 76 (limit 104, full penetration). The lug boss and knee hub weld toes are 135 mm apart. **Hand formulas do not show how the two stress fields add there. Solid finite elements come first here.**

**W4D, accidental: 485 kN with 0.38 sideways, once, then inspection.** This is a separate limit, not a relaxation of the 180 MPa rule, which stays for W4. Basis: EN 13001 load combination C, 1.1 on load and 1.1 on resistance, elastic only. **I quote these factors from knowledge; I have not read the clauses. TO VERIFY.**

| Group | Accidental limit | Worst part | Value | Used |
|---|---|---|---|---|
| Forging, shear | 281 MPa | **Ankle socket on two opposite rocks** (sole ignored, so cautious) | 248 | **88 %** |
| Plate slenderness (EN 1993-1-5) | b/t 38 | Tibia lower flange | 30 | 78 % |
| Forging, bending | 488 MPa | Ankle neck | 374 | 77 % |
| Pins, yield 800 / 1.21 | 661 MPa | Hip-lug pin | 504 | 76 % |
| Pin end plates, 4 x M20-10.9 | 642 kN | Hip (push assumed 10 % of pin load) | 259 | 40 % |
| Plate, yield 650 / 1.21 | 537 MPa | Coxa body; yaw brackets 194; frame 152 | 201 | 37 % |
| Welds, full penetration, shear | 310 MPa | Hip lug boss | 104 | 34 % |
| Ring and its bolts | 1.0; 80 % | Torso at 1.3 g and 21 deg | 4.77; 6 % | - |

- Hip bush 154 of 210 MPa; net section at the hip clevis eye 198 of 504. No part yields, buckles or loses a pin. Yield would need a local peak 3.2 times the plate stress.
- **The hydraulics are weaker than the steel.** B finds the leg sinks 1 mm in the poses the gait uses, but does not hold at the worst reach. My figure there is 409 bar if locked, against reliefs opening at 332-350.
- **After a W4D event:** stop. Magnetic particle test of the hip-lug bosses, coxa roots, yaw brackets and ankle neck; check pins for bending and bush clearance.

**Fatigue** (EN 1993-1-9 curves, safe-life factor 1.35, 675 000 steps a leg, 75/20/5 % at 0/10/25 deg; the spectrum is assumed):

| Detail | Category | Life, h | Harsher ground (50/30/20 %) | +20 % load |
|---|---|---|---|---|
| Hip-lug pin | 125 | 12 300 | 11 400 | 6 900 |
| Ankle neck with gauge bore | 125 | 12 700 | 8 900 | 6 900 |
| Foot rib to hub | 71 | 14 900 | 14 100 | 8 500 |
| Yaw bracket to side web, middle | 71 | 22 000 | 17 100 | 11 800 |

## 4. Slew ring: Liebherr KUD01897-040WO15-900-000
Double-row four-point ball ring, no gear, read at source (S-A1, p. 124): 886 kg, 2 045 mm outside, 1 746 bore, **154 mm high (+45)**, 2 x 52 M27-10.9 bolts, static rating 22 017 kN.

| Case | Axial kN, moment kNm, radial kN | Safety, factor 1.4 / 1.0 | Share of curve | Bolt load / preload |
|---|---|---|---|---|
| M2 + dead load | 361, 1 277, 141 | 2.63 / 3.68 | 0.38 | 0.14 |
| Roll-over, 765 kN sideways | 220, 2 424, 765 | **1.28 / 1.80** (was 1.02) | 0.74 | 0.29 |

- **Two readings.** The catalogue gives a factor of 1.4 for "double-row" rings without saying whether this type counts. I test the worse one. If the 1.8 machine factor also applied to the curve, roll-over would exceed it (1.30). Liebherr must settle both, and the radial load.
- **Fit:** it sits inside the 2.10 m frame. The 0.65 m lug radius and the slew cylinders are unchanged, with 0.12 m to the bore. I took the extra 45 mm from the torso main plates (900 to 855 deep, 92 MPa), so cab and arm levels stay.
- **Roll-over through the structure:** torso cross plates 232 MPa (650), frame drum 122 (355). Seat flat within 0.23 mm.

## 5. Foot load measurement (SF03)
**Recommended: two separate strain-gauge bridges inside a 50 mm bore in the ankle stud,** 105 mm above the ball centre. They sit in the load path, sealed inside the leg, and no cable crosses the ball.

| Place | What it reads | Verdict |
|---|---|---|
| **Bored ankle stud** | 19 microstrain at 20 kN; bending cancels between opposite gauges | **+/-2.5 kN at 20 kN, 4.3 at W1, 4.7 at W4 (estimates)** |
| Load pin at the ankle | - | The ball needs 33 deg in two directions, so no pin fits |
| Load pin at the knee | 0.7 to 2.9 times foot load, by pose | Needs joint angles; pin already highly loaded |
| Tibia wall; ring cell in the foot | 5 microstrain under 35 of bending; direct | Too small; cuts the ribs off from the socket |

- **For E:** zero it at every swing. It reads 0.58 to 1.10 of vertical load as the leg leans, so **set the 20 kN test at 25 kN**. Low readings are on the safe side. Contact shows at about 5 kN.
- **Access:** a plug at the top of the stud. The gauges sit on a press-fit sleeve so a failed set can be changed; it then needs bench calibration.
- **TO VERIFY:** maker, accuracy and PL e. No catalogue part exists. Ask Magtrol whether its two-channel LE 600 safety electronics can be used (S-A16, excerpt only).

## 6. Ballast (D-22)
**14 bolted steel blocks, 785 x 540 x 140 mm, 462 kg each, under the hip frame** in two columns and seven rows; 6 466 kg in all.

| Rows fitted, from the rear | 7 | 6 | **5 (today)** | 4 | 3 | 2 |
|---|---|---|---|---|---|---|
| Mass, kg | 6 466 | 5 543 | **4 619** | 3 695 | 2 771 | 1 848 |
| Centre x, m (y 0, z 1.19) | -2.99 | -3.27 | **-3.55** | -3.83 | -4.11 | -4.39 |

- **How many:** cutting weight without ballast is about 68.05 t (mass list, my +1 511, 445 of section 8, 620 for the arm, less water and 70 % of fuel). That needs 3 950 kg, so ten blocks. Ready to work is then 73.7 t. **Weigh the machine before fixing the number.**
- **Balance:** the walking centre of mass moves from x 0.40 to 0.15 m and from z 2.20 to 2.13 m.
- **Bolts:** four M24-10.9 a block into loose nut plates, no welding to the deck. They use 1 % of preload in W4D and 7 % at 10 g in a roll-over (10 g is my assumption). Two lost bolts do not drop a block. Bolt heads are sunk.
- **Frame:** 116 MPa with or without ballast at 76.5 t. Bolt-hole fatigue damage is 0.52 in 5 000 h.
- **B's keep-outs:** blocks stay outside the closed bottom deck and within 0.80 m of the centre line. B must keep 45 mm free above the bottom deck at the bolts, and bring drains out beyond 0.85 m. Inspection covers move clear of the blocks.
- **Handling:** from below with a lift table, two side lifting threads a block, machine on its stands.

## 7. Does the linkage fit, and where can the feet go?
**No fouling.** I checked 116 pairs of parts over W1 reach 1.38-1.88 m and the wide range 1.07-2.03 m, foot +/-0.93 m, wherever the strokes allow the pose.

| Closest parts | Gap |
|---|---|
| Hip barrel to coxa arm, W1 / wide range | 17 / **13 mm** |
| Hip lug pin to tibia cheek | 14 mm |
| Knee rod eye to tibia flange | 14 mm |
| Knee barrel to tibia box | 20 mm |

**B must hold:** barrels 228 and 264 mm, eye radii 108/125 and 140/140 mm, and a 60 mm solid neck at the hip base eye.

**Limits by reach,** 0.47 sideways walking, 0.40 with a leg lost. Worst manoeuvre: recovery on seven legs with a further leg lost, 138 MPa and 298 bar in the yaw cylinder.

| Reach, m | 1.07 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 1.86 | 1.9 | 1.95 | 2.03 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Walking limit, kN | 313 | 312 | 326 | 339 | 343 | 326 | 311 | 297 | 272 | **256** | 279 | 270 |
| E uses, kN | 192 | 200 | 216 | 225 | 236 | 242 | 237 | 242 | 242 | 237 | 224 | 212 |
| Leg-lost limit, kN | 377 | 404 | 428 | 449 | 443 | 427 | 412 | 398 | 360 | **337** | 373 | 359 |
| E uses, kN | 251 | 263 | 272 | 314 | 354 | 354 | 353 | 341 | 313 | 313 | 178 | 86 |

## 8. Torso, cab and arm; fasteners, paint and markings
- **Cab mount beams** at 869 kN pull and 316 kN shear a corner: 562 MPa against 860 (S960QL beside welds, my assumption). C's shoulder boss 113, lift cylinder base 128, slew crank 162 MPa, all against 180.
- **Clearance over the legs, slew +/-40 deg:** cab beams 0.12 m above L2, rake post housing 0.09 m above R2. Torso parts below z 2.45 m stay within 1.36 m of the slew axis.
- **F's 508 kg:** I get **445 kg**. Fasteners 220 (0.3 % of the machine) and markings 15 are fair. Paint is about 210, not 290: I count 470 m2, not 650. It is spread over the whole machine, not only the frame. Lines A-GN-01 to 03 replace F-07, F-08 and F-10; count them once.

## 9. Walkways, step and ladders (CR-D10)
| | Left (L2-L3) | Right (R2-R3), CR-D7 |
|---|---|---|
| Gap to legs, gait yaw / parked within 5 deg | 0.42 / 0.82 m | Same or more |
| Cab or torso clear of the ladder head | **Slew -40 to 0 deg only** | -40 to +40 deg |
| Mass | D-22 | 94 kg with latch and damper |

- **Step:** on the torso at z 2.68 m, x -0.62 to -0.30, y 0.20 to 0.80. With B's cover (top 2.40) the way down from the ledge is 0.27, 0.28 and 0.27 m. Step stress 77 MPa. Mass 25 kg; with B's 45 kg cover, 70 kg against the 60 in D-35.
- **Clash with B's cover:** step 0.19 m above it and torso 0.05 m above it at any slew. Cover to walkways 0.02 m. The step clears the legs by 0.32 m.
- **For D:** between -15 and -35 deg slew the step overhangs up to 18 % of the left ladder landing, 0.46 m above it. Include this in the drills.
- **Ladders drop by themselves:** a latch releases on alarm, a damper slows the fall. The drop time is not calculated or tested. D's left ladder needs the same latch.

## 10. Material and making
- **Plate:** S690QL such as Strenx 700 E. Yield falls from 700 to 650 MPa above 53 mm (S-A3); limits here use 650.
- **Preheat (S-A4):** none to 30 mm, 75 deg C to about 44 mm, 100 above; 25 more for clamped or damp joints or low heat input. Treat fixture joints as clamped. Interpass 210 deg C at most. No furnace stress relief.
- **Welding:** EN 1090-2 EXC3, ISO 5817 level B, B90 at the fatigue details; main welds tested after 48 h; outside toes at the main fatigue details peened, with no credit taken.
- **Bushes:** GGB's limits are grade B; SKF PWM (140 / 200 MPa, excerpt) also passes. **Wear in grit is unknown.**

## 11. +/-20 % load
**At +20 % (W4 448 kN) these go over the 165 target:** leg plate 178-185, yaw brackets 179, hip clevis eye 183 MPa. Coxa body, femur and clevis eye also exceed 180, by up to 3 %. Also over: hip and knee 378 and 356 bar in W4, knee 383 in W1, weld at the hip lug, foot pressure 526 kPa, ring 1.07 against 1.25 (above the maker's 1.0), and recovery at 1.5-1.9 m reach. **At -20 % everything passes.** Fatigue passes both.

## 12. Better if money allows
Rough estimates for the whole machine, no quotations. (1) Full-scale fatigue test of one leg plus a spare leg, GBP 0.8-1.2 M: replaces assumed weld data and step spectrum with proof. (2) Solid finite elements and strain gauges on the first leg, 0.1-0.2 M. (3) Forged or cast nodes at hip lug, knee hub and coxa root, 0.3-0.5 M: moves welds off the peak stress. (4) Bush and seal rig test in grit, 0.1-0.2 M: wear life is unknown now. (5) A larger knee cylinder (B): removes the 0.3 % margin.

## 13. Assumptions, TO VERIFY, requests
**Assumed:** equal load in the two hip cylinders; cylinder eye sizes; category 125 for pins; gauge errors; 10 g for ballast in a roll-over; arm growth centred at x 3.5 m.

**TO VERIFY, in order:** accidental limits for W4D at the standards; Liebherr's factor, radial and roll-over check; dead lengths of the custom cylinders; foot gauge maker and PL e; bush sizes and grit wear; EN 1993-1-9 and 1-10 editions; steel yields on the mill certificates; pin seals; ball liner.

**Change requests:**

- **CR-A6 (lead):** masses: leg 2 242 kg, frame 10 663, torso 4 757, slew set 1 612, machine-wide fasteners, paint and markings 445. Ballast 4 619 kg at (-3.55, 0, 1.19) for ten blocks.
- **CR-A7 (B):** knee pressure has 0.3 % left at W1 263 kN. More bore, or a lower W1.
- **CR-A8 (E):** foot gauges in the ankle stud; 25 kN threshold. **CR-A9 (B, D):** drains, 45 mm free height above the ballast bolts, left ladder latch.
