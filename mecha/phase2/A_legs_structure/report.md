# Package A: legs and structure, revision 3 (design freeze)
Params P2-0.6, interfaces P2-1.5. Run `calc_leg.py`, `calc_linkage.py`, `calc_reach.py`, `calc_frame.py` and `calc_slew_clash.py` (each under 60 s; add 1.2 or 0.8 for load sensitivity), then `make_bom.py` and `make_figure.py`. Sizes are in `design.py`, sources (S-A#) in `sources.md`. **This is hand calculation, a 3D beam model of the frame and prism clash checks. No solid or shell finite elements, dynamics or test has been run.**

## 1. Results against tests
| Test | Value | Limit | Margin | Status |
|---|---|---|---|---|
| Femur, W4 / W5 at the 22 deg lean trip | 174 / 166 MPa | 175 target, 180 | 3 % to 180 | Pass |
| Other leg parts, worst case W4 | 178 MPa (coxa cylinder arm) | 180 | **1 %** | Pass, thin |
| Same at 1.01 x W1 and W4 | 179.7 MPa | 180 | **0.2 %** | Pass, W4 at most 384 kN |
| Frame stress, all cases | 176 MPa (yaw bracket, W4) | 180 | 2 % | Pass |
| Fatigue life, worst detail | 12 200 h (hip-lug pin) | 5 000 | 144 % | Pass |
| Hip / knee pressure, W1 | 252 / 314 bar | 320 | 21 / 2 % | Pass |
| Hip / knee pressure, W4 | 326 / 319 bar | 350 | 7 / 9 % | Pass |
| Bush pressure, W1 (hip) | 102 MPa | 140 | 27 % | Pass on B-grade data |
| Cylinder, lug and barrel fouling, all poses | 13 mm smallest gap | 10 mm | 3 mm | Pass if B keeps the assumed sizes |
| **Cylinder dead length, hip / knee** | 0.553 / 0.695 m available | 0.475 / 0.562 (my estimate) | 16 / 24 % | **Short custom cylinders accepted (CR-B7); maker's drawing still needed** |
| Wide reach 1.07-2.03 m at E's loads | 159 MPa; 88 % of the governing limit | 180 | 12 % | Pass |
| Slew ring in M2, static safety with K_rep 1.8 | 2.08 | 1.0 | 108 % | Pass |
| **Slew ring in rollover (ROPS)** | 1.02; 92 % of the limiting curve | 1.0; 100 % | **2 %; 8 %** | Thin pass; fails at +20 % |
| **Slew ring radial load / axial load, M2** | 0.39 | 0.25 | - | **Open: Liebherr must check it** |
| Leg / hip frame / torso mass | 2 149 / 10 033 / 4 721 kg | 2 150 / 10 050 / 4 760 | 1 / 17 / 39 kg | Pass, no growth left |
| Leg-to-leg gap at the 50 deg interlock | 0.30 m | 0.10 | 0.20 m | Pass; **legs collide without the interlock** |
| Right-hand ladder to rake arm / post, slew +/-40 deg | 0.62 / 0.70 m | 0.50 | 0.12 / 0.20 m | Pass |
| R06 foot pressure, walking / standing | 431 / 156 kPa | 500 / 200 | 14 / 22 % | Pass |
| R23 heaviest module; width | 23.1 t; 3.32 m | 40; 3.5 | 42 / 5 % | Pass |
| R26 dead-machine recovery | Load paths only | - | - | **Not demonstrated** |

![Layout](leg_layout.png)

## 2. What changed at the freeze
- **Loads:** W1 259, W4 380 and W5 362 kN, with 0.40 sideways in W4 and W5 (22 deg lean trip). W4 now governs almost everything. E's trip loads (261 and 383 kN) are 0.9 % above W1 and W4 and still pass. E's 391 kN, with only 0.08 m of the 0.12 m uphill lean, would not (183 MPa).
- **Femur (CR-A5):** 20 mm plate for the first 0.53 m, then 16 mm. It is 40 mm deeper over most of its length, which was lighter than thicker plate.
- **Tibia and coxa:** tibia cheeks 23 mm and a deeper, wider lower end; coxa decks 24 mm; cylinder arms 410 mm deep. Before this they reached 192, 183 and 199 MPa in W4.
- **Hip linkage:** base arm 0.60 m, lug 1.60 m. The lug boss first cut 16 mm into the tibia cheek on tight folds. It now ends 14 mm inside the cheeks.
- **Pins:** larger bores in the hip-lug, knee, king, hip base, knee base and yaw pins save 36 kg a leg.
- **Frame front:** L1 and R1 brackets go from 22 to 24 mm plate and their deck strip is 0.95 m long. Deck stiffeners drop from 100 to 90 mm to pay for this.
- **Better steel at no extra mass:** all pins change from 34CrNiMo6 to 36NiCrMo16 (yield 800 MPa, was 700 and 600). The cab mount beams change to S960QL. All of them now hold at +20 % load; before, four pin types and the beams did not.
- **Weld toes:** outside toes at the hip-lug bosses, coxa roots, yaw brackets and foot ribs are peened. I take no credit for it in the lives.

| Part | Design |
|---|---|
| Femur | Closed box 400 wide, 380-560 deep, S690QL 20 mm (first 0.53 m) then 16 mm |
| Tibia | Two 23 mm cheeks astride the femur, then a box tapering from 500 to 235 deep |
| Coxa | Box 500 wide, 620 high, 24 mm decks; its cheeks form the hip clevis |
| Yaw axis | Two hollow kingpins, 180/100 x 240, 0.72 m apart |
| Hip frame | Box 2.10 x 0.86 x 10.4 m, 8 mm decks, 7 mm sides, 12 mm strips at the legs, 10 bulkheads, 16 boxed brackets |
| Torso | 22 mm base plate, two 25 x 900 mm plates at y = +/-0.30, crank tube through the ring |

## 3. Strength
Von Mises, MPa, over the full reach, height and force-direction range.

| Section (limit 180) | W1 | W4 | W5 | M1 | M2 |
|---|---|---|---|---|---|
| Femur box | 142 | **174** | 166 | 73 | 89 |
| Tibia | 130 | 175 | 167 | 74 | 92 |
| Coxa body | 133 | 177 | 168 | 76 | 94 |
| Coxa cylinder arms | 139 | 178 | 170 | - | - |
| Yaw bracket root, middle / front | 131 / 129 | 176 / 173 | 168 / 165 | - | - |
| Frame box, all gaits and support cases | 103 | 121 | 121 | 66 | 86 |

| Pin, 36NiCrMo16 +QT, hardened | Size, mm | Stress W1 / W4 (limits 400 / 533) | Bush W1 / W4, MPa (limits 140 / 210) |
|---|---|---|---|
| Hip | 160/70 x 570 | 322 / 401 | 102 / 125 |
| Knee | 130/60 x 560 | 307 / 406 | 74 / 96 |
| Kingpins | 180/100 x 240 | 274 / 369 | 73 / 98 |
| Hip cylinder lug | 160/100 x 810 | 311 / 401; 431 at relief | cylinder eye, B |
| Hip cylinder base | 110/60 x 240 | 158 / 204 | cylinder eye, B |
| Knee cylinder base; lug | 140/80; 150/75 | 237; 238 / 319; 321; 440 at relief | cylinder eye, B |

**Crowded pins on the femur.** The hip lug is 0.40 m from the knee pin and the knee cylinder base is 0.44 m from the hip pin along the femur.

| Local check | Value, MPa | Limit |
|---|---|---|
| Femur at the hip lug, hole fully deducted, W4 | 174 | 180 |
| Web between hip lug boss and knee hub, shear, W4 | 89 | 104 |
| Hip lug boss weld, W4 / cylinder relief | 94 / 101 | 104 |
| Knee cylinder bracket at its pin, W4 / relief | 126 / 173 | 180 |

The weld toes of the lug boss and knee hub are 135 mm apart, about 8 plate thicknesses. **Hand formulas do not capture how the two stress fields add there, so this is the first place for solid finite elements.**

- **Hip pin force:** 1 436 kN in W1, 1 869 in W4 and 1 782 in W5, as true vector sums. The interface figure of 1 717 kN covers W1 only. Cylinder pressures match `loads.json`.
- **Foot:** 121 MPa on three points in W4 and 174 in the ankle stud (180). The ankle needs 33 deg of its 41 deg.
- **Box corner welds** must be full penetration: 89 MPa shear against 104.
- **Frame twist:** on four diagonal feet, 107 MPa and 0.43 deg. Stiffness is 1 975 kNm/deg. The legs, not the frame, must follow the ground.

**Fatigue** (EN 1993-1-9 curves, safe-life factor 1.35, 675 000 steps a leg, 75/20/5 % at 0/10/25 deg; the spectrum is assumed):

| Detail | Category | Life, h | Harsher ground (50/30/20 %) | +20 % load |
|---|---|---|---|---|
| Hip-lug pin | 125 | 12 200 | 11 300 | 6 900 |
| Yaw bracket to side web, middle | 71 | 14 600 | 11 400 | 8 200 |
| Foot rib to hub | 71 | 15 000 | 14 100 | 8 600 |
| Knee pin | 125 | 20 000 | 11 500 | 10 200 |
| Femur web at the hip-lug boss | 71 | 24 400 | 20 800 | 13 400 |

## 4. Does the linkage fit?
**No fouling.** I checked 116 pairs of parts over W1 reach 1.38-1.88 m and the wide range 1.07-2.03 m, foot +/-0.93 m, wherever the strokes allow the pose.

| Closest parts | Gap |
|---|---|
| Hip barrel to coxa arm, W1 / wide range | 17 / **13 mm** |
| Hip lug pin to tibia cheek | 14 mm |
| Knee cylinder base eye to femur | 15 mm |
| Hip barrel to femur side; knee rod eye to tibia flange | 16; 18 mm |
| Knee barrel to tibia box; hip barrel to knee barrel | 21; 84 mm |

The knee base pin sits below the femur, 0.56 m from the hip pin in a straight line. The hip cylinders run beside the femur and the knee cylinder under it, so they pass each other. **B must hold:** barrels 228 and 264 mm, eye radii 108/125 and 140/140 mm, and a 60 mm solid neck at the hip base eye. Reach under 1.15 m with the foot high is lost: the strokes run out.

**Dead length.** Short custom cylinders are accepted (CR-B7). Available pin to pin less stroke: hip 0.553 m, knee 0.695 m. I estimate a welded cylinder with integral eyes needs 0.475 and 0.562 m. Liebherr's ISO 6022 catalogue cylinders need 0.69-0.76 and 0.90 m before a rod eye is added (S-A14), so they do not fit. **A maker's drawing is still needed; it can move the pins.**

## 5. Wide reach (E's manoeuvres)
At E's own poses and loads, outside 1.40-1.86 m, the worst stress is 89 MPa walking and 114 MPa with a leg lost. The worst case anywhere is recovery on seven legs with a further leg lost: 159 MPa. Limits below allow 0.47 of the load sideways walking and 0.40 with a leg lost.

| Reach, m | 1.07 | 1.2 | 1.3 | 1.4-1.5 | 1.6 | 1.7 | 1.8 | 1.86 | 1.9 | 1.95 | 2.03 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Walking limit, kN | 308 | 312 | 326 | 339 | 326 | 311 | 297 | 272 | **256** | 279 | 270 |
| E uses, kN | 192 | 200 | 216 | 237 | 242 | 239 | 242 | 242 | 237 | 224 | 212 |
| Leg-lost limit, kN | 331 | 352 | 372 | 381 | 384 | 376 | 364 | 343 | **322** | 355 | 343 |
| E uses, kN | 252 | 262 | 272 | 353 | 353 | 352 | 340 | 313 | 313 | 178 | 86 |

E should hold these as limits by reach. They apply at depths of 0.85-2.63 m, narrowing to 1.35-2.17 m at 1.07 m and 1.84-2.32 m at 2.03 m.

## 6. Torso, cab and arm loads (interfaces section 8)
| Item | Value | Limit |
|---|---|---|
| Cab mount beams, 869 kN pull and 316 kN shear a corner | 562 MPa | 860 (S960QL beside welds, my assumption) |
| C's shoulder boss, 1 475 kN a side: bearing / net section | 142 / 113 MPa | 360 / 180 |
| Lift cylinder base tube, 819 kN each | 128 MPa | 180 |
| Shoulder sideways, 141 kN | 30 MPa | 180 |
| Rake post box, 312 kNm: bending / torsion | 86 / 52 MPa | 180 / 104 |
| Slew crank arm at 350 bar | 162 MPa | 180 |

- **Clearance over the legs, slew +/-40 deg:** cab beams 0.12 m above L2 and rake post housing 0.09 m above R2. The housing must stay above z 2.40 m (C). Torso parts below z 2.45 m stay within 1.39 m of the slew axis.
- **Slew lock:** one 90 mm pin holds 160 kNm walking and survives the full 749 kNm at 235 MPa (limit 533).

## 7. Walkways and ladders
| | Left (L2-L3) | Right (R2-R3), CR-D7 |
|---|---|---|
| Walkway, x | -0.80 to 0.40 m | -0.80 to 0.05 m |
| Ladder, x | -0.50 to -0.05 m | -0.50 to -0.05 m |
| Gap to legs, gait yaw / parked within 5 deg | 0.42 / 0.82 m | Same or more |
| Cab or torso clear of the ladder head | **Slew -40 to 0 deg only** | -40 to +40 deg |
| Mass | D's item D-22 | 86 kg, in the hip frame budget |

- **The right-hand set fits the budget** with 17 kg to spare. D-22 (260 kg) still includes a right-hand set, so D should drop that share.
- **Rake arm:** a full-length walkway came within 0.27 m of the arm at -40 deg slew, so I ended it at x 0.05 m. The gap is now 0.62 m at any arm swing within +/-25 deg.
- **For D:** at positive slew the cab overhangs the left ladder head, with about 0.37 m under its beams. The door route is then blocked and D's 21 s does not hold. The right-hand route stays open.
- **For D:** its report uses the right ladder for the rear exit, and gives the hatch a descent line. The rear exit also needs a step from the torso deck (z 2.95) to the hip frame (z 2.13).

## 8. Slew ring: Liebherr KUD01800-050VJ15-900-000
Dimensions, 762 kg mass, 13 028 kN static rating and limiting-load curve are now read at source (S-A1). Liebherr's method multiplies loads by 1.8 for a hydraulic excavator and asks for a safety above 1.0.

| Case | Axial kN, moment kNm, radial kN | Safety | Share of curve | Bolt load / preload |
|---|---|---|---|---|
| M2 + dead load | 361, 1 277, 141 | 2.08 | 0.47 | 0.19 |
| Rollover, 765 kN sideways | 220, 2 441, 765 | **1.02** | 0.92 | 0.39 |

- **Rollover:** the catalogue compares the curve with unfactored loads. If the 1.8 were applied there too, rollover would exceed the curve (1.61). Ask Liebherr which applies.
- **Radial load** exceeds a quarter of axial load in every case, so the catalogue requires Liebherr's own check.
- **Seat:** flat within 0.23 mm, and 0.05 mm over any 100 mm (S-A1b). Calculated ring life is 2.0 times the need. M2 with the lock left in: safety 1.34.

## 9. Material and making
- **Plate:** S690QL such as Strenx 700 E, made from 4 to 160 mm. Yield falls from 700 to 650 MPa above 53 mm (S-A3). Limits here use 650. The EN 1993-1-10 toughness limit is TO VERIFY.
- **Preheat (S-A4, read at source):** none to 30 mm, 75 deg C to about 44 mm, 100 above. Add 25 deg C for clamped or damp joints, or heat input of 1.0-1.6 kJ/mm. Treat every joint welded in a fixture as clamped. Consumables above 700 MPa yield need more (140-190, excerpt only).
- **Welding:** EN 1090-2 EXC3, ISO 5817 level B, B90 at the fatigue details. Interpass 300 deg C at most by SSAB's brochure; I specify 210. No furnace stress relief. All main welds tested after 48 h.
- **Bushes:** GGB's site refused access, so its limits stay grade B. SKF's PWM type (140 / 200 MPa, excerpt) is a second source and passes every case. **Wear in grit is unknown.** Kingpins slide 28 km in 5 000 h.
- **Service:** four 30 t stands (208 kN each), magnetic particle checks every 1 000 h.

## 10. +/-20 % load
**At +20 % these fail in W4:** femur 209, tibia 210, coxa 213, yaw brackets 211 and deck strips 195 MPa; hip 391 and knee 382 bar (knee also 376 in W1, limit 320); femur welds at the hip lug (112 against 104); ankle stud 209 MPa. The foot reaches 517 kPa, the ring in rollover falls to 0.85, and recovery with a further leg lost fails at 1.5-1.9 m reach. The walking limit at 1.86-1.90 m reach (knee pressure) is also exceeded. **At -20 % everything passes.** Fatigue passes both.

## 11. Better if money allows
My rough estimates for the whole machine; no quotations.

| Upgrade | What it improves | Cost, GBP | Mass |
|---|---|---|---|
| **Used now:** 36NiCrMo16 pins, S960QL cab beams, peened weld toes | Pins and beams hold at +20 %; peening adds fatigue reserve | 0.1 M | 0 |
| **1. Full-scale fatigue test of one leg,** plus a spare leg | Replaces assumed weld categories and the step spectrum with proof | 0.8-1.2 M | 0 |
| **2. Solid finite elements,** then strain gauges on the first leg | Settles the crowded pins on the femur | 0.1-0.2 M | 0 |
| **3. Forged or cast S690-class nodes** at hip lug, knee hub and coxa root | Moves welds away from the peak stress; best cure for the thin spots | 0.3-0.5 M | About 0; to be designed |
| **4. Three-row roller slew ring** | Rollover margin, now 2 % | 0.05-0.1 M | Likely +300-600 kg; torso has 39 kg |
| **5. Bush and seal rig test in grit,** then the best bush and double seals | Wear life, now unknown | 0.1-0.2 M | +1-2 kg a leg |
| **6. Load-sensing pins** at hip and knee | Measures real loads and counts fatigue | 0.1-0.2 M | +1-3 kg a leg |

- **S960QL in the leg boxes is not worth it yet.** Welded fatigue strength does not rise with yield, and the 180 MPa limit stays.
- **The 1-3 % margins in the leg plate need mass or item 3, not dearer plate.** Each leg has 1 kg left, so items 5 and 6 need a small budget increase.

## 12. Failure cases, assumptions, TO VERIFY
| Failure | What happens |
|---|---|
| Interlock fails, neighbours yaw fully toward each other | Knees collide from about 60 deg closing angle |
| Hip cylinder relieves at 350 bar; lock pin left in during a stall | Parts hold |
| Later welding or added brackets | Not allowed on main members |

**Assumed:** step spectrum, touchdown and load-sharing factors; equal load in the two hip cylinders; cylinder eye sizes; category 125 for pins; 0.35 m rake post housing radius and 0.50 m boom width in plan.

**TO VERIFY, in order:** dead lengths of the custom cylinders from their maker; Liebherr's radial and rollover check; bush sizes and grit wear; EN 1993-1-9 categories (2025 edition); EN 1993-1-10 thickness limits; 36NiCrMo16 and S960QL yield on the mill certificates; pin seals; the 180 mm ball liner.

**Change requests:** none; CR-A5 is closed. **Next step:** solid finite elements of the femur between hip lug and knee hub, then the coxa and yaw brackets. These have the least margin and the weakest hand formulas.
