# Package A: legs and structure, revision 2
Params P2-0.4, interfaces P2-1.2 plus section 9 of P2-1.3 and CR-D7. Run `calc_leg.py`, `calc_linkage.py`, `calc_reach.py`, `calc_frame.py` and `calc_slew_clash.py` (each under 60 s; add 1.2 or 0.8 for load sensitivity), then `make_bom.py` and `make_figure.py`. Sizes are in `design.py`, sources (S-A#) in `sources.md`. **This is hand calculation, a 3D beam model of the frame and prism clash checks. No solid or shell finite elements, dynamics or test has been run.**

## 1. Results against tests
| Test | Value | Limit | Margin | Status |
|---|---|---|---|---|
| Leg stress, W4 and W5 at 20 deg lean as in `loads.json` | 179.4 MPa (femur, W5) | 180 | **0.3 %** | Pass, no growth left |
| **Same at the 22 deg lean trip** | 194 (W5), 183 (W4) MPa, femur | 180 | **-8 %** | **Fail, CR-A5** |
| Frame stress, all cases | 171 MPa (front yaw bracket, W5) | 180 | 5 % | Pass |
| Fatigue life, worst detail | 11 200 h (hip-lug pin) | 5 000 | 125 % | Pass |
| Hip / knee pressure, W1 | 270 / 301 bar | 320 | 16 / 6 % | Pass |
| Hip / knee pressure, W5 | 323 / 264 bar | 350 | 8 / 25 % | Pass |
| Bush pressure, W1 (hip) | 103 MPa | 140 | 26 % | Pass on B-grade data |
| Cylinder, lug and barrel fouling, all poses | 15 mm smallest gap | 10 mm | 5 mm | Pass if B keeps the assumed sizes |
| **Cylinder dead length, hip / knee** | 0.54 / 0.695 m available | 0.475 / 0.562 (my estimate) | 14 / 24 % | **Not proven: catalogue cylinders are too long (section 4)** |
| Wide reach 1.07-2.03 m at E's loads | 172 MPa | 180 | 4 % | Pass |
| Slew ring in M2, static safety with K_rep 1.8 | 2.10 | 1.0 | 110 % | Pass |
| **Slew ring in rollover (ROPS)** | 1.03; 91 % of the limiting curve | 1.0; 100 % | **3 %; 9 %** | Thin pass; fails at +20 % |
| **Slew ring radial load / axial load, M2** | 0.40 | 0.25 | - | **Open: Liebherr must check it** |
| Leg / hip frame / torso mass | 2 114 / 10 035 / 4 721 kg | 2 115 / 10 050 / 4 760 | 1 / 15 / 39 kg | Pass, no growth left |
| Leg-to-leg gap at the 50 deg interlock | 0.32 m | 0.10 | 0.22 m | Pass; **legs collide without the interlock** |
| Right-hand ladder to rake arm / post, slew +/-40 deg | 0.62 / 0.70 m | 0.50 | 0.12 / 0.20 m | Pass |
| R06 foot pressure, walking / standing | 427 / 155 kPa | 500 / 200 | 15 / 23 % | Pass |
| R23 heaviest module; width | 23.1 t; 3.32 m | 40; 3.5 | 42 / 5 % | Pass |
| R26 dead-machine recovery | Load paths only | - | - | **Not demonstrated** |

![Layout](leg_layout.png)

## 2. What changed
- **Linkage (D-9, CR-D1):** I kept your linkage. The knee barrel first cut into my own tibia by up to 0.11 m, so I lengthened the open part of the tibia from 0.75 to 0.92 m. No change request is needed.
- **Knee offset:** the fixed -5 deg is split. The base pin sits 12.5 deg below the femur line and the lug 7.5 deg outboard of the tibia line.
- **Frame front:** the spine ends at x 4.85 m. The L1 and R1 brackets lose 0.10 m of root and go from 18 to 22 mm plate. At 18 mm they failed at 204 MPa.
- **Torso:** deck step at z 2.95 m, two cab mount beams, and the rear right corner cut back 0.40 m.
- **Access:** left walkway and ladder, plus the right-hand set of CR-D7.
- **Loads:** W5 is now checked everywhere. The gait uses pairs up to 10 deg and shifts the body 0.10 m uphill on slopes.

| Part | Design |
|---|---|
| Femur | Closed box 400 wide, 340-520 deep, S690QL 18 mm (first 0.40 m) then 16 mm |
| Tibia | Two 21 mm cheeks astride the femur, then a box tapering from 500 to 220 deep |
| Coxa | Box 500 wide, 620 high, 22 mm decks; its cheeks form the hip clevis |
| Yaw axis | Two hollow kingpins, 180/90 x 240, 0.72 m apart |
| Hip frame | Box 2.10 x 0.86 x 10.4 m, 8 mm decks, 7 mm sides, 12 mm strips at the legs, 10 bulkheads, 16 boxed brackets |
| Torso | 22 mm base plate, two 25 x 900 mm plates at y = +/-0.30, crank tube through the ring |

## 3. Strength
Von Mises, MPa, over the full reach, height and force-direction range.

| Section (limit 180) | W1 | W4 | W5 | M1 | M2 |
|---|---|---|---|---|---|
| Femur box | 164 | 169 | **179** | 80 | 99 |
| Tibia | 139 | 161 | 171 | 79 | 98 |
| Coxa body | 136 | 156 | 165 | 77 | 96 |
| Coxa cylinder arms | 147 | 162 | 172 | - | - |
| Yaw bracket root, middle / front | 129 / 137 | 151 / 161 | 161 / 171 | - | - |
| Frame box, all gaits and support cases | 101 | 118 | 118 | 65 | 86 |

| Pin, 34CrNiMo6 +QT, hardened | Size, mm | Stress W1 / W5 (limits 350 / 467) | Bush W1 / W5, MPa (limits 140 / 210) |
|---|---|---|---|
| Hip | 160/70 x 570 | 330 / 369 | 103 / 113 |
| Knee | 130/50 x 560 | 293 / 346 | 73 / 84 |
| Kingpins (limits 300 / 400) | 180/90 x 240 | 257 / 322 | 71 / 89 |
| Hip cylinder lug | 160/90 x 810 | 311 / 373; 404 at relief | cylinder eye, B |
| Hip cylinder base | 110/30 x 240 | 146 / 175 | cylinder eye, B |
| Knee cylinder base; lug | 140/70; 150/75 | 219; 232 / 268; 283; 440 at relief | cylinder eye, B |

- **Lean trip at 22 deg (D):** W4 and W5 in `loads.json` use 20 deg. I reran the legs with the side force for 22 deg and the same vertical load. The femur fails (194 MPa in W5); the tibia reaches 180.0 and all other leg parts pass. The frame was not rerun.
- **Hip pin force:** 1 533 kN in W1, 1 760 in W4 and 1 870 in W5, as true vector sums. Cylinder forces match `loads.json`.
- **Foot:** 109 MPa on three points in W4. The ankle needs 32.5 deg of its 41 deg.
- **Box corner welds** must be full penetration: 84 MPa shear against 104.
- **Frame twist:** on four diagonal feet, 105 MPa and 0.43 deg. Stiffness is 1 975 kNm/deg. The legs, not the frame, must follow the ground.

**Fatigue** (EN 1993-1-9 curves, safe-life factor 1.35, 675 000 steps a leg, 75/20/5 % at 0/10/25 deg; the spectrum is assumed):

| Detail | Category | Life, h | Harsher ground (50/30/20 %) | +20 % load |
|---|---|---|---|---|
| Hip-lug pin | 125 | 11 200 | 10 400 | 6 400 |
| Front yaw bracket to side web | 71 | 12 900 | 10 100 | 7 200 |
| Foot rib to hub | 71 | 16 100 | 15 000 | 9 200 |
| Femur web at the hip-lug boss | 71 | 17 100 | 14 800 | 9 500 |

## 4. Does the linkage fit?
**No fouling.** I checked 118 pairs of parts over W1 reach 1.40-1.86 m and the wide range 1.07-2.03 m, foot +/-0.93 m, wherever the strokes allow the pose.

| Closest parts | Gap |
|---|---|
| Knee cylinder base eye to femur | 15 mm |
| Hip barrel to femur side | 16 mm |
| Knee rod eye to tibia outer flange | 16 mm |
| Knee barrel to tibia box, W1 / wide range | 37 / 22 mm |
| Hip barrel to coxa arm | 23 mm |
| Hip barrel to knee barrel, sideways | 84 mm |
| Hip lug to knee cylinder lug | 0.47 m |

The knee base pin sits below the femur, 0.56 m from the hip pin in a straight line. The hip cylinders run beside the femur and the knee cylinder under it, so they pass each other. **B must hold:** barrels 228 and 264 mm, eye radii 108/125 and 140/140 mm, and a 60 mm solid neck at the hip base eye. Reach under 1.15 m with the foot high is lost: the strokes run out.

**Dead length is the largest open item.** The only maker table I could read (Liebherr ISO 6022, 250 bar, S-A14) gives the length from rod shoulder to base eye, less stroke, *before* a rod eye is added:

| Cylinder | Available, pin to pin | Liebherr ISO 6022 | My estimate for a welded mobile cylinder |
|---|---|---|---|
| Hip 190/130 | 0.54 m | 0.69 (180 bore) to 0.76 (200 bore) | 0.475 |
| Knee 220/160 | 0.695 m | 0.90 | 0.562 |

Those catalogue cylinders do not fit and are rated only 250 bar. Purpose-made welded cylinders with eyes integral to the barrel and rod are needed. Liebherr publishes no lengths for its 260 and 380 bar mobile ranges. **B needs a maker's drawing before the linkage is frozen.**

## 5. Wide reach (E's manoeuvres)
At E's own poses and loads, outside 1.40-1.86 m, the worst stress is 98 MPa walking and 123 MPa with a leg lost. The worst case anywhere is recovery on seven legs with a further leg lost: 172 MPa. Limits below allow 0.47 of the load sideways.

| Reach, m | 1.07 | 1.2 | 1.3 | 1.4-1.5 | 1.6 | 1.7 | 1.8 | 1.86 | 1.9 | 1.95 | 2.03 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Walking limit, kN | 282 | 282 | 295 | 307 | 296 | 287 | 277 | 272 | **256** | 279 | 270 |
| E uses, kN | 191 | 199 | 215 | 235 | 238 | 238 | 238 | 238 | 233 | 220 | 208 |
| Leg-lost limit, kN | 316 | 338 | 359 | 368 | 371 | 363 | 350 | 342 | 337 | 353 | 343 |
| E uses, kN | 252 | 257 | 265 | 345 | 345 | 345 | 333 | 306 | 306 | 177 | 85 |

E should hold these as limits by reach. They apply at depths of 0.85-2.63 m, narrowing to 1.35-2.17 m at 1.07 m and 1.84-2.32 m at 2.03 m.

## 6. Torso, cab and arm loads (interfaces section 8)
| Item | Value | Limit |
|---|---|---|
| Cab mount beams, 869 kN pull and 316 kN shear a corner | 562 MPa | 650 (yield, rollover) |
| C's shoulder boss, 1 469 kN a side: bearing / net section | 142 / 113 MPa | 360 / 180 |
| Lift cylinder base tube, 814 kN each | 128 MPa | 180 |
| Shoulder sideways, 141 kN | 30 MPa | 180 |
| Rake post box, 312 kNm: bending / torsion | 86 / 52 MPa | 180 / 104 |
| Slew crank arm at 350 bar | 162 MPa | 180 |

- **Clearance over the legs, slew +/-40 deg:** cab beams 0.16 m above L2 and rake post housing 0.09 m above R2. The housing must stay above z 2.40 m (C). Torso parts below z 2.45 m stay within 1.39 m of the slew axis.
- **Slew lock:** one 90 mm pin holds 144 kNm walking and survives the full 749 kNm at 235 MPa (limit 533).

## 7. Walkways and ladders
| | Left (L2-L3) | Right (R2-R3), CR-D7 |
|---|---|---|
| Walkway, x | -0.80 to 0.40 m | -0.80 to 0.05 m |
| Ladder, x | -0.50 to -0.05 m | -0.50 to -0.05 m |
| Gap to legs, gait yaw / parked within 5 deg | 0.42 / 0.82 m | Same or more |
| Cab or torso clear of the ladder head | **Slew -40 to 0 deg only** | -40 to +40 deg |
| Mass | D's item D-22 | 86 kg, in the hip frame budget |

- **The right-hand set fits the budget** with 15 kg to spare. D-22 (260 kg) still includes a right-hand set, so D should drop that share.
- **Rake arm:** a full-length walkway came within 0.27 m of the arm at -40 deg slew, so I ended it at x 0.05 m. The gap is now 0.62 m at any arm swing within +/-25 deg.
- **For D:** at positive slew the cab overhangs the left ladder head, with about 0.37 m under its beams. The door route is then blocked and D's 21 s does not hold. The right-hand route stays open.
- **For D:** its report uses the right ladder for the rear exit, and gives the hatch a descent line. The rear exit also needs a step from the torso deck (z 2.95) to the hip frame (z 2.13).

## 8. Slew ring: Liebherr KUD01800-050VJ15-900-000
Dimensions, 762 kg mass, 13 028 kN static rating and limiting-load curve are now read at source (S-A1). Liebherr's method multiplies loads by 1.8 for a hydraulic excavator and asks for a safety above 1.0. This replaces my earlier factor of 1.45.

| Case | Axial kN, moment kNm, radial kN | Safety | Share of curve | Bolt load / preload |
|---|---|---|---|---|
| M2 + dead load | 357, 1 268, 141 | 2.10 | 0.47 | 0.19 |
| M2 with the lock left in | 357, 1 268, 1 140 | 1.35 | 0.47 | 0.19 |
| Rollover, 757 kN sideways | 215, 2 410, 757 | **1.03** | 0.91 | 0.39 |

- **Rollover:** the catalogue compares the curve with unfactored loads. If the 1.8 were applied there too, rollover would exceed the curve (1.59). Ask Liebherr which applies.
- **Radial load** exceeds a quarter of axial load in every case, so the catalogue requires Liebherr's own check.
- **Seat:** flat within 0.23 mm, and 0.05 mm over any 100 mm (S-A1b). Calculated ring life is 2.1 times the need.

## 9. Material and making
- **Plate:** S690QL such as Strenx 700 E, made from 4 to 160 mm. Yield falls from 700 to 650 MPa above 53 mm (S-A3). Limits here use 650. The EN 1993-1-10 toughness limit is TO VERIFY.
- **Preheat (S-A4, read at source):** none to 30 mm, 75 deg C to about 44 mm, 100 above. Add 25 deg C for clamped or damp joints, or heat input of 1.0-1.6 kJ/mm. Treat every joint welded in a fixture as clamped. Consumables above 700 MPa yield need more (140-190, excerpt only).
- **Welding:** EN 1090-2 EXC3, ISO 5817 level B, B90 at the fatigue details. Interpass 300 deg C at most by SSAB's brochure; I specify 210. No furnace stress relief. All main welds tested after 48 h.
- **Bushes:** GGB's site refused access, so its limits stay grade B. SKF's PWM type (140 / 200 MPa, excerpt) is a second source and passes every case. **Wear in grit is unknown.** Kingpins slide 28 km in 5 000 h.
- **Service:** rod collars 190/130 (66 MPa at relief), four 30 t stands (204 kN each), magnetic particle checks every 1 000 h.

## 10. +/-20 % load
**At +20 % these fail:** femur 215, tibia 205, coxa 207 and front bracket 205 MPa; hip pressure 324 bar in W1 and 388 in W5; knee 362 bar in W1; hip pin 395, knee pin 351, hip-lug pin 374 and kingpin 309 MPa in W1; cab beams 675 MPa; foot 512 kPa; ring in rollover 0.86; recovery with a further leg lost at 1.5-1.9 m reach. **At -20 % everything passes.** Fatigue passes both.

## 11. Failure cases, assumptions, TO VERIFY
| Failure | What happens |
|---|---|
| Interlock fails, neighbours yaw fully toward each other | Knees collide from about 60 deg closing angle |
| Hip cylinder relieves at 350 bar | Pins, collar and lugs hold 992 kN |
| Lock pin left in during a stall | Pin and ring hold |
| Later welding or added brackets | Category 36-50 details are not allowed on main members |

**Assumed:** step spectrum, touchdown and load-sharing factors; equal load in the two hip cylinders; cylinder eye sizes; category 125 for pins; 0.35 m rake post housing radius and 0.50 m boom width in plan.

**TO VERIFY, in order:** cylinder dead lengths from a mobile-cylinder maker; Liebherr's radial and rollover check; bush sizes and grit wear; EN 1993-1-9 categories (2025 edition); EN 1993-1-10 thickness limits; 34CrNiMo6 yield by size; pin seals; the 180 mm ball liner.

**Change request CR-A5 (lead):** choose one. (a) Femur plate 20 and 17 mm instead of 18 and 16. This gives 179 MPa at 22 deg and adds 26 kg a leg, so the leg budget becomes 2 141 kg (+208 kg a machine). (b) Trip at 20 deg lean. I recommend (a). The design files still hold the approved 2 115 kg version.

**Next step:** solid finite elements of the femur hip-lug zone, coxa and front bracket. These have the least margin and the weakest hand formulas.
