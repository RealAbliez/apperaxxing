# Package I, second study: a larger step in weight
24 December 2026. Own calculations unless marked **(E)** = estimate. Other packages read only. Nothing is built or tested.

## 1. Result
- **The packages' files now add up to 86.9 t**, not 85. This includes 1.0 t of roll frame mounts (E, package A) and package G's newest bays.
- **Fixed torso, lighter roll frame, G's tapered plates and four small items: 79.9 t likely; 84.2 t if things go badly, 76.0 t if they go well. 76.5 t is not reached in the likely case.**
- 79.9 t is within package E's newest slope limit of 80.0 t (25 deg, uphill shift 0.30 m, wind up to 15 m/s), by 0.1 t. It is over the limit of 78.2-78.6 t at 20-22 m/s. E has not adopted that setting in its report.
- **The +/-40 deg swing is not met to the right.** The rake arm no longer turns with the cutting arm and stops it at about 20 deg.

| Step | Saved, kg: low / **likely** / high | Basis |
|---|---|---|
| A Fixed torso, no slew ring, catcher or hook ring | 1 359 / **3 060** / 4 226 | Shell models of torso and post; 1 937 of the 7 771 kg of new parts not modelled. New parts +30 / +10 / -5 % |
| B Roll frame V5 | 0 / **736** / 886 | D's beam model and 288 rolls. High adds 150 for mounts (E). Low = 0: weaker with poor pads |
| G's tapered plates (G's saving, counted here once) | 1 200 / **2 400** / 4 800 | G's estimate and bound; low is half (E) |
| Water 350 l, aluminium covers, guards, 16 mm soles | 140 / **811** / 991 | First study, mostly (E) |

Left out: tibia half shells and the 8 mm spine (section 6), and bored rods, tanks and rake arm, which are already in the 86.9 t.

## 2. Option A: fixed torso
**Layout.** A closed box, 2.1 m wide and 0.32 m high (tower 0.95 m), is welded to the hip frame deck at x -0.69 to 1.22. The arm swings on an upright post at x 1.45 with bearings at z 2.28 and 2.98. The shoulder pin stays at (1.90, 3.00), so package H's arm is unchanged. The cab moves 0.65 m back and 0.50 m down. A post running down through the frame was rejected: it cuts G's L2/R2 bays.

| Mass, kg | Today | Fixed |
|---|---|---|
| Torso | 7 835 | 3 217 torso and cab beams + 2 617 post |
| Ring seat, catcher lip, drum, stops / slew set | 2 014 / 1 612 | 0 |
| Weld, rake post box, decking, pins, swing cylinders, brackets, frame deck | in the above | 1 937, of which 665 (E) |
| **Frame + torso + arm mount, with all bays** | **25 801** | **22 740 likely** (24.4 low case, 21.6 high) |

The lead's 24.9 t for today used older bay masses.

**Loads and parts**

| | M1 | M2 | 200 kN once |
|---|---|---|---|
| Upper / lower post bearing, kN | 1 119 / 1 142 | 1 551 / 1 532 | 2 060 / 1 992 |
| Upright, kN; overturning, kNm | 184; 784 | 234; 1 086 | 293; 1 442 |

- **Pins:** 170 mm. Bending 105 MPa at M2 and 139 at 200 kN; bush pressure 76 MPa at M2 (hand). Bush grade TO VERIFY.
- **Swing cylinders:** the present two 140/90 on a 0.45 m crank, stroke 0.61 m. 138 bar for 111 kNm, 183 bar for 147 kNm. So the 140 bar relief must rise to about 185.

**Strength (shell models, all of H's poses, 60 force directions)**

| Part | M2, limit 180 | 200 kN, limit 537 | Roll-over, limit 537 (S960: 711) |
|---|---|---|---|
| Torso, clear of joints / surface peak | 70 / **210 at the lug hole** | 99 / 279 | 500 / 701 of 711 |
| Post, clear of joints / surface peak | **178 / 359** (coarser mesh 147 / 589) | 234 / 501 (coarser mesh 196 / 775, over) | Carries the arm's share; torso lugs checked, post not |

- **The post passes only by H's rule** (mid-plate stress, half a plate thickness plus 12 mm clear of joints), and then with 1 %. By A's rule, which counts surface peaks, **post and lug fail**. H's own shoulder reaches 355 MPa on the surface, so this is the same open question. **Fatigue of the post has not been run.**
- The roll loads no longer pass through a ring. I used D's cab forces x 1.2 and 10/22 of the 3.2 and 3.4 MN for the arm. **The frame deck under the torso was taken as rigid, so the frame is not proven.**

**What it changes for the work**

| | Result |
|---|---|
| Cab | **Cab where it is now: the arm hits it by 0.40 m at +40 deg.** Moved: 0.15 m clear |
| Rake arm | **Clash.** Cutting arm free to about -20 deg, and only with the rake arm swung 40 deg or more outwards. Whether the rake arm may stand there (R1, roll frame, C's swing range) is not checked |
| Three strips, y 0 and +/-0.72 at x 5.8 | Kept: 9.5 deg instead of 8.6. The right strip needs the rake arm swung out |
| Half width at x 5.8, heights 0.4 / 1 / 2-4.5 / 6 m | 1.36 / 2.40 / 3.60 / 2.48 m, today 1.44 / 2.80 / 3.60 / 2.56. **Left side only;** right about 1.6 m at best |
| Points of `params.yaml` 2.8 m to the side | Low one 34.7 deg: left yes, **right no**. High one 41.0 deg: **neither side** within 40 deg |
| Legs at 35 deg yaw | Front cab beam had to be shortened to y 1.65: 0.12 m to L2; cab 0.16 m. Sampled bodies, not G's solid check |
| Roll frame V5 | 1.8 m clear of the swung arm |
| Hoses | Rake and cab hoses become fixed runs. Only the cutting arm's hoses still flex, beside the post (not drawn) |

**View (D's method, illustrative arm shapes).** The operator no longer turns with the arm.
- Front 120 deg of the 12 m circle: today 64-96 %, fixed 52-74 %. Worst with the arm low and 37 deg left.
- Drum at 6 m height, lower edge: today always seen directly. Fixed: seen at 0 and +20 deg, 60 % at -20, **not seen at +/-37**. At -37 deg cameras show only 40 %. One more camera on the arm is needed.
- Feet: worst foot still 93 % by eye or camera.

## 3. Option B: roll frame with the fixed torso
D's scripts and test unchanged: 288 rolls, 80 t, the cab must never be touched.

| Frame | Mass, kg | Touches, no arm | Arm parked | Pads 30 % weaker, no arm |
|---|---|---|---|---|
| D-48, cab as now | 5 327 | 0 (D) | 0 (D) | 7 (D) |
| V1, front pads on their own struts | 3 760 | **74, fails** | 9 | 109 |
| V3, the same, heavier | 4 637 | **6, fails** | - | - |
| V4, D's shape, pads 0.3 m lower | 4 487 | **1, fails** | 0 | 25 |
| **V5, as V4, front pad z 6.40, thicker front tubes** | **4 591** | **0, passes** | 0 | **14** |

- **V5 is the lightest that passes, 736 kg lighter, but it has less reserve than D's frame** (14 touches against 7 with weak pads). D must accept that or not.
- V5 needs the moved, lowered cab, so it comes only with option A.
- The front pads govern, at about 700 kN in every direction. Hoops tied to the torso do not help them. I did not model that tie.

## 4. Option C: other steps

| Idea | Finding | Verdict |
|---|---|---|
| Body 0.6 m shorter, stations 0.2 m closer | About 0.3 t lighter (A's 540 kg/m). Allowed mass falls 1.4 %, about 1.1 t; margin 0.45 to 0.41 m. Power pack no longer fits | **Loses** |
| Feet 0.2 m further in | About 0.5 t (E). Allowed mass falls 0.7 %, about 0.6 t | No gain |
| Fewer cylinders | One yaw cylinder of double force: 0.3-0.5 t (E) | Under 2 t |
| **Body further uphill, 0.30 m instead of 0.20** | No kg saved. **E's own run allows 80.0 t at 15 m/s wind instead of 76.5** | **Take it** |

**I found no other step of 2 t or more** that keeps eight legs, two arms, the crew in the cab and the EK 160.

## 5. The whole machine at 79.9 t

| | Today, 86.9 t | 79.9 t |
|---|---|---|
| Centre of mass x / z, m | 0.17 / 2.27 | 0.20 / 2.24 |
| Lost leg, 25 deg: margin, m (uphill 0.20) | 0.26 | 0.24 |
| Worst foot there, kN: load shared / stiff legs (limit 373) | 385 / 406, **fails** | 359 / **375, fails by 0.5 %** |
| Sliding / tipping factor at stall | 1.20 / 2.18 | 1.11 / 2.02 |
| Energy to start a roll, level / 10 deg, kJ | 1 861 / 1 323 | 1 717 / 1 224 |

At 0.30 m uphill the foot load falls about 5 % (load shared).

## 6. Corrections to my first report
- **Tibia half shells:** the 8 800 h version allows 400 MPa at W4 in unwelded steel; G's brief says 180. This is an open criterion, not a saving.
- **8 mm spine: withdrawn.** G finds about 12 mm is needed near the stations. G's 2.4 t of tapers covers the idea.

## 7. Recommendation
1. **Now: E adopts the 0.30 m uphill shift, G tapers its plates.** Neither depends on the torso. With the small items this gives about 83.7 t, **still too heavy for 80.0 t**.
2. **Then the fixed torso with V5, as a trial design first.** It is the only large step I found, and it also removes the ring question that waits for Liebherr. Stop it if any of these fails: rake arm clash (C), whole-frame run with fatigue (A), arm view (D).
3. **Tell the client** that the likely machine is about 80 t, with a wind limit near 15 m/s on 25 deg, and that the cut to the right becomes narrower.

| Package | Redo | Rework (E) |
|---|---|---|
| A | Torso, post, whole frame, cab beams, fatigue | Largest |
| D | Cab position, roll frame V5, escape, view | Large |
| C | Cutting pattern, rake arm position and reach | Large |
| E | Uphill shift, swing and rake interlocks, slope limits | Medium |
| H | Shoulder on the post, hoses, clash | Medium |
| B | Swing relief, hoses, valve positions | Small |
| G | L2/R2 bay without the slew cut, clash with the cab beam | Small |

**Files:** `ft_arm.py`, `ft_shell.py`, `ft_roll.py`, `ft_view.py`, `ft_clash.py`, `ft_optc.py`, `ft_ledger.py`, each with `results_ft_*.json`.
