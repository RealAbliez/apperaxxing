# Package I, third study: yoke, torso and frame of the fixed torso, sized
25 December 2026. Own calculations unless marked **(E)** = estimate. Other packages read only. Nothing is built or tested.

## 1. Result: no, not as a way to save weight
- **Properly sized, the fixed torso weighs more than it saves.** The new parts are 11 840 kg calculated. They replace 11 461 kg.
- **Machine with it: 89.5 / 84.4 / 79.9 t (low / likely / high case). Without it: 85.6 / 83.7 / 81.1 t.** My second study said 79.9 t likely. **That was wrong**, because it had no life count, a rigid deck and only 300 kg (E) for the frame.
- With no growth allowance at all it would save 0.5 t, and only because it allows roll frame V5 (0.7 t).
- **The yoke itself works:** strength, roll-over and at least 4 101 h, on two meshes.
- **The torso and frame do not reach 3 000 h yet**, even at this mass. All their static cases pass.
- **Neither machine meets the 80.0 t slope limit** in the likely case.

| Mass, kg | Second study | **Now** |
|---|---|---|
| Post, now yoke with rake bracket and housing | 2 617 + 501 | **3 885** |
| Torso with lugs, cab beams, swing anchors | 3 217 | **5 044** |
| Frame under the torso, net against A's plates | 300 (E) | **1 815** |
| Weld, decking, pins, bearings, swing cylinders, stops, longer rake arm | 1 136 | 1 096, of which 292 (E) |
| **New parts / parts removed** | 7 771 / 11 461 | **11 840 / 11 461** |
| Saving, low / likely / high (growth +30 / +10 / -5 %) | 1 359 / 3 060 / 4 226 | **-3 931 / -1 416 / +360** |

**Caution on the comparison:** today's torso and slew ring seat have not been through this life count. If they fail it, they get heavier too, and the comparison shifts. Package A should run that check before the idea is closed for good.

## 2. Yoke, one steel casting
Bearings at z 2.27 and 3.05 (0.78 m apart, was 0.70), shoulder pin unchanged at (1.90, 3.00), crank 0.50 m, rake bracket from a closed pedestal on the right cheek to the rake post at y -1.15. Steel G18NiMoCr3-6, yield 630 MPa, **TO VERIFY with a foundry at this wall (up to 130 mm)**.

| Reading by D-53, MPa | Limit | Mid-plate, 50 / 25 mm mesh | Surface peak, 25 mm |
|---|---|---|---|
| M1 / M2, swing force not capped | 180 | 69 / 70 and 102 / **108** | 190 / 282 |
| Raking: 311 kNm, 45 kN, 15 kN sideways, arm weight | 180 | 158 / **160** | 361 |
| 200 kN once | 521 | 144 / 153 | 391 |
| Roll-over: 1 455 kN sideways, 1 545 kN up or down, D's boom loads | 521 | 198 / 208 | 597 |

**One exception, the crank ears:** uncapped M2 gives 200 MPa there, over 180. With the swing relief open (245 kNm) it is 71. So they pass only if B's relief works.

**Life** (H's spectrum and corrected scatter, raking and swinging added; partial factor 1.35):

| Yoke, h | Pins tight | Largest play |
|---|---|---|
| 25 mm mesh | 5 439 | **4 101** (lift lug bore) |
| 50 mm mesh | 5 598 | 4 513 |
| 25 mm mesh, 5 % damping instead of 8 % | 3 077 | **2 891, fails by 1 % in stress** |

- Class 100 for ground cast surface and 125 for bores are my assumption (TO VERIFY). A size factor of (25/t)^0.1, not applied, would bring the lowest life to about 2 000 h (scaled from the table, not a run), under 3 000 h.
- **Gaps, swung +/-42 deg:** cab mounts 0.07 m, cab floor 0.18, legs 0.19, frame deck 0.05, torso 0.02 to 0.04. H's present boom and cylinders clear it over their full range; 5 to 8 mm remain at the pins for washers.

## 3. Bearings and pins

| Part | Fit | M2, MPa | Life tight / loose, h |
|---|---|---|---|
| Two swing pins 180 mm (M2 1 579 kN, once 2 041, roll-over 3 041) | Pressed or clamped in the torso; spherical bearing 180 x 260 x 105, maker's rating TO VERIFY | 101 / 116 | 11 032 / 4 513 |
| Shoulder pins 160 mm | Play allowed | 135 / 121 | 75 509 / 190 379 |
| Lift base pins, **120 instead of H's 100 mm** | Play allowed | 127 / 144 | 6 175 / 3 350 (2 % reserve, under the 5 % asked) |

"Loose" puts the load at one third of the lug's width. H's 100 mm lift base eye must grow: at 100 mm the bending stress would be 1.7 times as high (diameter cubed), which fails. C's rake post pins and the swing cylinder pins were not run for life.

## 4. Torso and frame, x -2.25 to 3.40, with A's plates
Slew ring and deck hole are gone. New: cast torso nose with 95 mm lugs, 20 mm deck, two webs and cross webs 0.26 m deep.

**The deck was not rigid.** With 1 330 kg of new plates in the frame, A's bulkhead and deck still reached 234 MPa at M2 and the cab beams 1 224 of 711 in a cab roll-over. With 1 987 kg and a heavier torso the static cases passed, but the shortest life was **482 h tight and 344 h loose** (a swing anchor with too little edge, since corrected, had 82 and 61 h).

| Final shape | Limit | 55 mm mesh | 28 mm mesh |
|---|---|---|---|
| M2, highest mid-plate, MPa | 180 | 99 | 121 |
| Cab roll-over, worst use | 1.00 | 0.74 | 0.72 |
| **Life, pins tight, h** | 3 000 | 5 399 | **1 337, fails** |
| **Life, largest play, h** | 3 000 | 3 333 | **890, fails** |

- **Worst on the fine mesh:** square corners of the openings in the cab beam web and front plate (15 and 7 % over in stress, pins tight). My model has no corner radii there. Radii should help; I have not run them.
- With loose pins the nose deck, bulkhead, lugs and tower plate also have less than the 5 % reserve (0.93 to 1.00).
- Time is shared equally between -42, 0 and +42 deg. Working on one side only, life falls to about a third.
- The piece is clamped at both ends. **Leg forces and bending of the whole frame are not in it**, so real stresses can be higher.

## 5. What I recommend
1. **Do not start the fixed torso for weight.** Keep the slewing torso as the base design.
2. **A runs this life count on today's torso and ring seat.** That is the one result that could reopen the question. If it is reopened, the trial still needs corner radii, a whole-frame run and a foundry's word.
3. **Use what is useful anyway:** the frame around a post or ring needs a life count, not only static cases. H should check its lift base pin.
4. **About 3.7 t is missing to 80.0 t (83.7 t likely).** I know of no proven step that closes it. The lead must choose between a lower slope, wind or water limit and less equipment.

I estimate 0.3 to 0.8 t could still be trimmed from lightly loaded plates (E). That would not change the answer.

**Files:** `yk_solid.py` (yoke), `yk_check.py` (loads, reading, life), `yk_torso.py` (torso and frame), `yk_framemass.py`, `yk_clash.py`, `yk_ledger.py`, with `results_yk*.json`; `yk_forces.json`.
