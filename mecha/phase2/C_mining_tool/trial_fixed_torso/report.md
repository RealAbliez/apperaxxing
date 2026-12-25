# Trial: rake arm with a fixed torso and cab

Package C. Trial only; nothing in the filed package changes. (E) = estimate, not calculated.

## 1. Answer

**Yes, with conditions: arrangement (b), both arms on one swinging yoke at x 1.45 while cab and torso stay fixed.** It gives the full cut on both sides, every rake target, the present output, and 0.10 m or more everywhere I checked. It gives back about 0.1 t (0 to 0.25 t, E) of package I's 3.8 t.

If the yoke fails on strength, (c) still cuts the three strips over the whole face to 6 m. It does **not** reach the right-hand cut points of `params.yaml`.

## 2. Check of package I's clash

I used my own bodies: boxes and cylinders from H's plate outlines, all 57 H poses, and my rake arm sample points. **I's result is right.**

| Rake arm, post where it is now | Cutting arm first closer than 0.10 m, right swing |
|:---|:---|
| Upright, swung 20 deg out | 12 deg (I: 10) |
| Upright, swung 40 / 60 / 80 deg out | 20 deg (I: 20 / 25 / 25; I looked every 5 deg) |
| The rake post alone | 20 deg (0.17 m left at 15 deg, 0.08 m at 20) |

So swinging the rake further out does not help: from about 19 deg **the post itself** is in the way.

**Extra finding.** The cut point (4.67, 2.8, 6.0) needs 41.0 deg from the new axis, today 37.3. The swing stops must go to 42 deg. The moved cab keeps 0.12 m there and both roll frames 1.5 m.

## 3. The four arrangements

Gaps in m, limit 0.10. Legs: all of E's poses at yaw -35 to +35 deg. Roll frame: V5 and D-48, the smaller. The broken rock is one strip and web left lying, a heap 2.3 m high (loose factor 1.6, E). Output is for cutting, raising and moving at 50 / 75 / 100 MPa, with the 12 l/min cap.

| | (a) Post out, longer arm | **(b) Common yoke** | (c) Parked aside | (d) Side steps, no swing |
|:---|:---|:---|:---|:---|
| Rake post (x, y), foot z | (2.0, -1.7), 3.3 | (2.10, -1.15) on the yoke, **3.2** | (2.10, -1.15), 2.7 | as (c) |
| Boom + stick | 4.4 + 3.4 | 3.3 + 3.0 | 3.5 + 3.0 | as (c) |
| Park boom / stick / swing, deg | 20 / -97 / -120 | 70 / -60 / -20 | 70 / -55 / -25 | as (c) |
| Cutting swing | +/-40 | **+/-42** | 40 left, **15 right** | 0 |
| Gap to cutting arm | 0.17 | 0.44 | 0.25 to 10 deg right, 0.10 at 15 | at least 0.25 |
| Gap to legs L1, R1, R2 | 0.40 | 0.28 | 0.26 | 0.26 |
| Gap to roll frame | 0.40 | 0.39 | 1.8 | 1.8 |
| Gap to uncut face | 3.6, points back | 0.29 at 42 deg | 0.64 | 0.64 |
| Gap to broken rock | 3.20 | 0.92 | 0.99 | 0.99 |
| Blade centre reaches y | -3.4 to 3.4 | -3.4 to 3.4 | **-3.4 to 0.6** | **-3.4 to 0.6** |
| 45 kN at the blade | arm not sized | kept, resize | kept, resize | kept, resize |
| Output, t/h (today 23.1 / 15.7 / 8.7) | as today | **as today** | 22.8 / 15.6 / 8.7 | 22.3 / 15.3 / 8.6 |
| Rake rate, m3/min (needs 0.5) | not run | 0.54 to 0.98 | 0.54 to 0.98 | 0.54 to 0.98 |
| Mass against I's trial (E) | +0.7 to 1.1 t | **0 to +0.25 t** | +0.1 to 0.25 t | +0.1 to 0.25 t |

- **Output with the slower move.** If levelling (2 x 35 s) and the limiter test (67 s) count in full, a move takes 189 s, not 130. At 50 MPa that gives 22.8 for (b), 22.5 for (c) and 21.4 for (d). (c) includes three clearings a station with the cutting arm swung aside, 60 s (E).
- **Rake rate.** Blade and cycle time (25 to 30 s) are unchanged, so I kept the filed rate. I did not run a new cycle.
- **(a) works on paper but is the wrong way.** The arm is 26 % longer, parks 5.5 m out to the right, and its post stands 1.7 m off centre. It would eat about a quarter of the saving.
- **(c) needs no raking in turns to miss the strips.** One park clears all swings from 15 deg right to 40 left. With the present 3.2 m boom the park touches the legs (-0.03), so the boom must be 3.5 m.
- **What (c) and (d) lose:** the right cut points at 34.7 and 41.0 deg, so the machine cannot cut free the ground for its own right feet. It must come from the left in 2.2 m steps along an open face. The left footholds are out of rake reach until the next one or two steps.
- **(c) and (d) rake swing:** the range grows from 35 to about 87 deg. That needs a 140/90 cylinder instead of 110/70, 123 kg instead of 51, on a crank slightly longer than 0.475 m.

## 4. The yoke in more detail

- **Why the foot goes up 0.5 m:** at the present 2.70 m the rake post hits R2's leg by 0.21 m when the yoke swings right. At 3.20 m it keeps 0.28 m. The rake post bearings become z 2.96 and 3.56.
- **Upright park:** with every joint 1 deg off, the smallest gap is 0.19 m, to the uncut face at 42 deg left. The top rises from 6.49 to 7.08 m.
- **Raking:** all eight targets are reached. The left foothold (5.6, 3.4) is the tightest: 0.135 m to a standing leg, at 42 deg yoke and 11 deg rake swing. With the 3.2 m boom it was 0.09 m and failed; hence 3.3 m. The way from the park to the targets was checked with the 3.2 m boom only: 0.16 m or more, except that foothold.
- **Walking park:** boom 26, stick -74, swing 8 deg inwards. Top 5.50 m, lowest point 1.27 m, front x 6.05 m, 0.22 m to the cutting arm.
- **Bracket to the rake post:** a box 0.55 x 0.30 m, 12 mm plate, sees 137 MPa of 180 from 303 kNm (hand sum). It must start at the front of the cheek (1.80, -0.42). A straight one from the post centre touches the torso tower at 42 deg right.
- **Loads:** the lever of the blade force grows by 2.6 %, so about 311 kNm instead of 303. The rake cylinders stood at 304 bar, so they pass 304 and need new mounts or bores. The rake arm's weight adds 44 kN to each swing post bearing. Raking turns the yoke with up to 134 kNm (hand sum); I's swing cylinders give 147 at 183 bar.
- **Mass (E):** bracket 275 kg, bearing housing 120, thicker swing post 130, arm 25 to 60; less I's fixed post box, 501.

## 5. Conditions for the yes

1. **Swing post strength (A, H).** It passes M2 with 1 % and fatigue is not run. It must be run again with the bracket, the rake's weight and 311 kNm. **If it does not pass near I's mass, (b) falls.** I have not calculated this.
2. **Swing stops at 42 deg** and I's 185 bar relief (B, H).
3. **Rake arm sized again (C)** for boom 3.3 m and foot at 3.2 m, all cylinders back to 304 bar or less.
4. **Rake only with the cutting arm raised and stopped,** as today (E).
5. **View (D).** The upright rake arm now crosses the operator's right front when the yoke swings right. Package I already found the cutter hidden there at -37 deg. I did not check the view.
6. **Roll and forward fall (D)** with the new walking park and the 7.08 m upright park.
7. The other stop criteria of package I stay open.

## 6. Limits of this check

Bodies are boxes, cylinders and sample points, without hoses. Leg poses are E's released set. Yoke, bracket and bearings are not drawn. Arrangement (a) has no walking park check. Scripts: `geo.py`, `field.py`, `opt_a.py`, `options.py`, `yoke_detail.py`, `foothold.py`, `walking.py`, `chosen.py`; data in the matching json files. `field.py` needs about 2 min on first use.
