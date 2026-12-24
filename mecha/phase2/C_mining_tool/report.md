# Package C: cutter, cutting arm, brace and rake arm
Every figure comes from the scripts in this folder, run against params P2-0.8 (order: calc, lugs_welds, hitch_pins, feed_caps, limiter, full_model_life, overload, slide, swing_output, cr_d6 relief and speed, brace, production, stability_check). Origin on the ground under the hip frame, x forward, y left, z up.

## 1. Decision summary
1. **The arm now lasts at least 3 053 h at 50 % force swing and 65 rpm** (need 3 000; it was 888), by the cautious one-mass model. The full arm model gives 38 178 h, and 8 301 h in the worst case tried (5 % damping, soft legs).
2. **Final masses:** boom 3 473, stick 2 455, hitch 399, cutter 3 650, brace arm 2 658 kg. All are within the new caps.
3. **Two-level trip (answers CR-C10 and E20): 90 kN push at once, or a 75 kN mean over 1.0 s; feed stopped in 60 ms.** The peak is 137 kN of 141. No trip up to 35 % swing, even with the full pin error. An 80 kN trip would lose R11 at 30 % swing.
4. **R11 passes with package B's 25 mm/s flow caps, unchanged, but only with a new cutting pattern.** With my old 0.30 m webs it is 29.5 t/h at 50 MPa, not 30.3: a miss. With **two 0.40 m webs** it is 32.6 / 21.3 / 10.8 t/h, even with the caps at the low end of their tolerance.
5. **R11 also holds at 30 % swing** (31.8 / 20.6 / 10.4) and with picks worn to a push/chain ratio of 1.2 at 15 % swing (32.4 / 21.1 / 10.7). It fails at 50 % swing (27.1 / 17.4 / 8.8), and with worn picks at 30 % swing (28.5 / 18.3 / 9.3).
6. **With raising and moving:** 28.5 / 19.5 / 10.3 t/h (low estimate).
7. **R10 is not proven.** KEMROC states 120 MPa on the EK 160 page and 80 MPa on its quarry page. If 80 is right, output at 100 MPa is zero.

## 2. Cutting arm
### Geometry
| Item | Value |
|---|---|
| Shoulder pin | x 1.90, z 3.00 m, bosses 0.62 m apart |
| Boom, stick, wrist to drum centre | 2.65, 1.15, 2.025 m |
| Boom; stick (S690QL) | 600 x 800 mm, web 18, flange 28 over the first 1.45 m, then 23; 580 x 740 mm, flange 23, web 16 |
| Hitch | One-piece machined forging, box 500 x 500 mm, wall 23 at the wrist to 20 mm at the cutter, bolted to the cutter, no quick coupler |
| Stick tail | One-piece machined forging with its lugs, flange 32.5, web 18 mm |
| Walking pose | Drum at x 4.20, z 2.80 m; cutter centre of gravity at 4.13, 3.55 m |

Smallest gaps: frame 0.13 m, front legs 0.80 m, cab 0.15 m, ground 0.08 m. **Low cuts are narrow:** the drum centre reaches 0.81 m to each side at floor level, 2.44 m at 1.0 m height and 2.76 m at 2.0 m, so stations are 2.2 m apart.

### Cylinders (for package B)
| Cylinder | No. | Bore/rod mm | Stroke m | Pin centres m | Bar at M1, push/pull | Bar at M2, push/pull | kg each |
|---|---|---|---|---|---|---|---|
| Lift | 2 | 200/140 | 1.056 | 1.626-2.682 | 198 / 130 | 263 / 245 | 378 |
| Stick | 2 | 180/125 | 1.117 | 2.216-3.334 | 57 / 191 | 97 / 270 | 311 |
| Tilt | 1 | 220/140 | 0.518 | 1.200-1.718 | 73 / 167 | 118 / 244 | 285 |

Raising from toe to crest takes 20 s at 400 l/min, only with the cutter stopped. A holding valve is flanged to every port.

### Feed-force limiter with two-level trip (`limiter.py`, `overload.py`, `slide.py`, `swing_output.py`)
The model is the arm on oil and steel springs, with the body on its legs, in every pose and five feed directions. At rated push (52 kN) the drum meets a 200 MPa inclusion, or a void of 5 to 200 mm and its far side. Chain force is capped at 72 kN (D-24).

| Fast trip | Peak behind the hitch, stop in 60 ms (100 ms) | No trip up to a swing of, full pin error (exact pins) | R11 low estimate at 30 % swing, t/h |
|---|---|---|---|
| 80 kN (E) | 126 kN (136) | 24 % (30 %) | 30.2 / **19.4 / 9.9: misses** |
| **90 kN, chosen** | **137 kN** (149) | **35 %** (44 %) | 31.8 / 20.6 / 10.4: meets |
| 100 kN (first proposal) | 148 kN (159) | 47 % (57 %) | 31.8 / 20.6 / 10.4: meets |

**Other cases with 90 kN and 60 ms:** push already 70 kN: 135. Stop takes 72 ms: 141. Pins read 7 kN low: 144; with 24 mm/s feed and a 72 ms stop as well: 153. Slow jam or creeping feed: 117 to 135. One jammed spool: 107 with the spool check, 134 without. **Three jammed spools: 167** (166 with an 80 kN trip; D has 145 to 155). Stop fails, reliefs only: 168 at 20 mm/s, **287 at 110 mm/s**. The picks see 180 kN, or 252 after a void with high push.

**Short peaks above 141 kN are harmless.** At the lightest cutting mass (72.4 t, 10 deg bench, friction 0.6, worst of 3 840 cases):

| Force in the arm plane, 20 % sideways | 0.05 s | 0.1 s | 0.2 s | 0.5 s | Extra tilt |
|---|---|---|---|---|---|
| 141 kN | 4 mm | 3 mm | 8 mm | 7 mm | 0.04 deg |
| 151 kN | 5 mm | 4 mm | 13 mm | 13 mm | 0.04 deg |
| 180 kN | 7 mm | 15 mm | 29 mm | 49 mm | 0.07 deg |

With the slew relief open (66 kN sideways), 151 kN for 0.1 / 0.5 s gives 12 / 48 mm. A jam that stays pressed after the stop loses force as the machine gives way: at most 8 mm at 151 kN and 23 at 180. No case tips.

**Structure is checked at 180 kN** at normal design stress, so three jammed spools are covered: boom 105, stick 92, hitch 58, lug welds up to 56 MPa. The slew ring keeps a safety of 1.63 (needs 1.0). The slew relief opens between 147 and 245 kNm, so side force stays below 66 kN.

**Accidental case, 155 kN once, then inspection (CR-D15): pass.** Factors on yield: boom 7.1, stick 8.1, hitch 12.9, worst hole edge 5.2, tail forging 6.5, load pins 3.7, elbow pin 3.5.

| Torso load, kN (for package A) | M1 | M2 | 155 kN, accidental | 180 kN |
|---|---|---|---|---|
| Shoulder pin, each side | 1 044 | 1 481 | 1 600 (1 475 forward, 620 down) | 1 820 |
| Lift cylinder base, each | 621 | 826 | 882 | 985 |
| Shoulder, sideways | 92 | 141 | 154 | 179 |

Scaling A's own results to 180 kN gives 139 MPa at the shoulder and 154 at the lift base, against 180. A must confirm.

**What PL e needs from the hitch (CR-C9, built in)**
1. **Three load pins, two channels in each.** The two wrist pins alone read 65 to 415 kN at a push of 100 kN, because the tilt cylinder pulls on the same joint. With the tilt rod pin the push is right to within 7.8 % (1 % gain error, assumed). Channel A of all three pins feeds one controller, channel B the other.
2. **They fit.** Wrist: two pins, 130 mm diameter, about 347 mm long, drawn outwards; 158 mm is free between the hitch bosses. Tilt rod: 120 mm, about 344 mm long. At 180 kN they see at most 79 MPa in shear (150) and 172 in bending (350).
3. **Self-test before every pass:** with the arm free, each channel must read the 46 kN of hitch and cutter, then is zeroed.
4. **If only single-axis pins exist,** put them in the rod eyes of all five arm cylinders: error 6.7 kN, peak 136 kN.

### Fixed arm reliefs (`cr_d6.py`), final: 130/58/130 bar push, 122/99/51 pull for lift/stick/tilt
- **They cap a jammed feed at 220 kN into the rock** and 471 pulling back (B: 509). The arm sees at most 69 MPa and the machine does not tip.
- **M1 (92 kN) is held while cutting downwards**, in every pose: at least 93 kN, even if a relief opens 5 % low. **It is not held in every direction.** In the sump at the crest the arm holds 85 to 88 kN: above the mean cutting force of 73, but peaks open the relief. At 30 % swing the push in the sump must drop to 72 % and low down to 86 %; the output figures include this. Pushing upwards or straight into the face low down it holds only about 20 kN, so those cuts are barred. The underside of the drum must move towards the machine (KEMROC to confirm).
- **The arm raises itself with the cutter.** Holding needs 78/48/34 bar against 124/94/48 at the earliest opening, a factor of 1.42 or more. While moving it needs up to 93/70/53, so near the crest at x 6.05 m or beyond the tilt relief can open: draw the drum back 0.25 m before raising. Nothing heavier than the cutter may be lifted.

### Six flow caps in the feed lines (D-23, `feed_caps.py`, answer to CR-B14)
I checked every cutting line, sump and cut, with tool pitch free and every clearance kept (0.10 m to frame, legs and cab, 0.05 m to the rock). Every height can be reached. Pitch runs from +1 to +6 deg at the crest to -67 to -79 at the toe. B's 30.3 left out the tilt horn's distance to the rock, the sump and the outer strips.

| Low estimate at 50 MPa, t/h: nominal (caps 2 % low) | B's 25 mm/s caps | 30 mm/s caps |
|---|---|---|
| Three webs of 0.30 m | **29.5 (28.9): fails** | 32.0 (31.7), refused by D |
| **Two webs of 0.40 m, chosen** | **32.8 (32.6)** | not needed |

At 75 and 100 MPa it stays 21.3 and 10.8. A deeper web removes the same rock with less down-feed, so the caps rarely bind (7 to 23 % of the time). **Trade:** the station advance falls from 0.9 to 0.8 m, and each turn cuts thinner chips over more picks. The trial tests 0.40 m (KEMROC to confirm).

### Strength
Loads are M1 = 91.7 kN and M2 = 141.4 kN at the drum centre, in any direction, plus dead load with 15 % growth. At M2 the boom sees 85 MPa, the stick 74, the hitch 46 and the stick tail 91, against 180.

### Fatigue (`lugs_welds.py`, `cr_d6.py`; EN 1993-1-9 curves, partial factor 1.35, need 3 000 cutting hours)
**Changes in this issue** (thickness, mm): wrist bosses 100 to 141, elbow 100 to 138, shoulder 150 to 162, lift lugs 130 to 176, tail lugs 84 to 116, tilt lugs 126 to 164. The boom flange is 28 mm at the foot, and the tail forging is thicker. The arm is 303 kg heavier. I took this from the calculation, not from scaling. The hitch meets its cap only with a 340 mm centre hole in the flange plate and tapered walls.

| Detail | Stress at M2, MPa | One-mass model, h | Full model, h | Full model, 5 % damping, legs half as stiff, h |
|---|---|---|---|---|
| Lift lug hole | 26 | 3 053 | 38 178 | 8 301 |
| Tail, tilt lug holes | 24, 26 | 3 069, 3 078 | 125 558, 131 521 | 21 668, 36 221 |
| Shoulder / wrist / elbow boss holes | 38 / 33 / 35 | 3 109 / 3 148 / 3 172 | 55 607 and up | 9 474 and up |
| Boom / stick plates, treated welds | 85 / 74 | 3 278 / 4 021 | 43 871 / 439 360 | 8 787 / 46 909 |

50 % swing at 65 rpm, 8 % damping unless stated. Hole edges use three times the net stress. The swing has 72 % of its energy at drum speed and the rest at two and three times it (package D).

**Two models, two answers.** The one-mass model fixes the arm to solid ground, so near 3 times drum speed it amplifies the force up to 5.4 times. At 5 % damping it gives only 1 293 h. The full model of three joints and the body on its legs amplifies the lift cylinder load at most 2.2 times. I trust it more, but its leg stiffness is assumed and it leaves out slewing motion. **The old, 303 kg lighter arm would also pass it at 8 % damping (5 334 h), but not with 5 % damping and soft legs (1 864 h).** The extra steel buys that reserve.

**Trial limit for swing, arm life only** (full model, 5 % damping, worst leg stiffness): 62 % at 65 and 60 rpm, 76 % at 55, 85 % at 50 and 45. Output sets a lower limit, 30 %.

**Expanded (cold-worked) bushes** go in the wrist, tilt, lift, tail and elbow holes. No credit taken.

**Inspection.** A 2 mm crack at the boom weld needs 2 114 h to go through the plate in the worst case. Test boom foot and all lugs with magnetic particles, and pull the wrist, tilt and lift pins, at 250 h, then every 500 h.

### Whole machine (`stability_check.py`)
| Check | Limit | Heaviest, 76.5 t | **Lightest while cutting, 72.4 t** |
|---|---|---|---|
| R13 tipping / sliding, any direction | 1.5 / 1.3 | 3.05 / 1.511 | 2.90 / 1.458 |
| R14 tipping / sliding, any direction | 1.1 / 1.0 | 1.98 / 1.069 | 1.88 / **1.015** |
| R29 tipping, any one leg lost at R13 load | 1.0 | - | 2.08 |
| R09 margin after losing a leg, 25 deg | 0 | 0.347 m | - |

My arm is 273 kg below the caps in params, so the light machine is 72.4 t, not 72.7. Put that mass back as ballast. With a leg lost, stall sliding is 0.985 at the light mass: the feet creep a few millimetres until the trip.

## 3. Cutting
### Output (`production.py`), low - high estimate at 65 rpm
B's 25 mm/s caps at the low end of tolerance, two 0.40 m webs:

| UCS | Target | **While cutting: R11** | 30 % swing | Worn picks (1.2), 15 % swing | With raising and moving | t per shift | t, 3.6 h limit |
|---|---|---|---|---|---|---|---|
| 50 MPa | 30 | **32.6 - 39.6** | 31.8 - 39.5 | 32.4 - 39.6 | 28.5 - 33.7 | 171 - 202 | 117 - 143 |
| 75 MPa | 20 | **21.3 - 30.9** | 20.6 - 29.9 | 21.1 - 30.6 | 19.5 - 27.2 | 117 - 163 | 77 - 111 |
| 100 MPa | 10 | **10.8 - 17.7** | 10.4 - 17.1 | 10.7 - 17.5 | 10.3 - 16.4 | 62 - 98 | 39 - 64 |

- **Swing.** Output falls in step with the push (assumed). If it falls with push to the power 1.5, 30 % swing gives 31.2 / 20.2 / 10.2: still a pass. At 40 % it is 29.8 / 19.2 / 9.7: a miss.
- **Pick rule (D):** finish the pass and change at a push/chain ratio of 1.2, stop at 1.3. At 1.2 the push peaks at 94 kN with 30 % swing, so it must be eased and output misses R11 (28.5 / 18.3 / 9.3).
- **Shift tonnes** use 6 h of cutting and moving. The 3.6 h limit is package D's vibration figure for 50 % swing.

### Drum speed
At 52 kN of chain force, the low estimate without caps is 28.1 / 18.0 / 9.1 t/h at 55 rpm and 23.0 / 14.7 / 7.5 at 45: both miss R11.

**55 rpm at 61 kN stays an option for the trial to decide.** It gives the full 150 kW and the same output as 65 rpm. Sliding allows 64 kN, the limiter peak is 135 kN, and the arm takes 61 % swing (one-mass model). Package D must recheck vibration at the higher force.

### Effect of 20 % changes, low estimate while cutting, no feed cap, t/h at 50 / 75 / 100 MPa (bold: below target)
| Change | -20 % | +20 % |
|---|---|---|
| UCS | 41.5 / 27.6 / 18.7 | **27.6 / 14.3 / 5.5** |
| Pick tip angle | 49.5 / 31.7 / 16.1 | **22.8 / 14.6 / 7.4** |
| Transfer ratio, or pick spacing to depth | **26.5 / 17.0 / 8.6** | 39.8 / 25.5 / 12.9 |

**Picks:** 3 / 4.5 / 6 per 100 m3 at 50 / 75 / 100 MPa, or GBP 0.24 / 0.36 / 0.48 per tonne at an estimated GBP 20 each.

### Pattern for a 6 m face
1. Stand with the drum centre at x 5.8 m. Cut three vertical strips at y = 0 and 0.72 m to each side, **always from the crest down**, 0.40 m deep.
2. Repeat at 6.2 m, for 0.8 m of advance and 26 t per station; raising and moving takes 7.1 minutes. Walk 2.2 m sideways and repeat.

No strip may be cut deeper than the strip above it. Cut down to z 0.425 m to leave a flush floor. No person stands in front of the machine.

## 4. Dust, hoses and rockfall
- **Dust:** four full-cone nozzles at the drums, 0.8 l/min each at 5-6 bar, open only while the chain is loaded. This uses 691 l of the 700 l tank per shift, or 0.4 % of the rock mass at 50 MPa. Unproven until the trial.
- **Hoses:** DN38 pressure and DN51 return on top of the boom; class and bend radius TO VERIFY. **Rockfall:** 120 kg of bolted 12 mm S690 covers.

## 5. Brace and rake arm
- **Swing post** on the torso at x 2.10, y -1.15 m, boom foot at z 2.70 m, bearings 0.60 m apart. It passes 312 kNm to the torso, 521 kN horizontal at each bearing.
- **Boom, stick, blade:** 3.20 m (400 x 500 x 10 mm), 3.00 m (340 x 420 mm, 10/8 mm), 1.80 x 0.65 m. Design force 45 kN in the arm plane and 15 kN sideways; raking needs 8 kN.
- **Cylinders:** lift 2 x 125/80, stroke 0.56 m; stick 160/100, 0.79; blade 100/70, 0.45; swing 125/80, 0.40. Pressures are 189, 215, 243 and 251 bar.

The blade reaches the ground from y -3.4 to +3.4 m. **Bracing is worth nothing:** the blade lands inside the outline of the feet. Do not lean on it while cutting.

## 6. Requirement results
| Requirement | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R10 cut 50-100 MPa | Maker figures conflict | Trial | - | **Not proven** |
| R11 net rate while cutting, low estimate, B's caps | 32.6 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 9 / 6 / 8 % | Pass |
| R11 at 30 % swing; worn picks 1.2 at 15 % swing | 31.8 / 20.6 / 10.4; 32.4 / 21.1 / 10.7 | 30 / 20 / 10 | 3 to 8 % | Pass, thin |
| **R11 at 50 % swing; worn picks at 30 %** | 27.1 / 17.4 / 8.8; 28.5 / 18.3 / 9.3 | 30 / 20 / 10 | -5 to -13 % | **Fail** |
| R12 height 0.5 to 6.0 m | All eight points | All | 0.13 m to frame | Pass |
| R13, R14, R29, R09 | Whole-machine table, section 2 | - | Stall sliding 1.015 at 72.4 t | Pass, thin |
| R20 raking | 0.54 - 0.98 m3/min | 0.5 | 8 % at the low estimate | Pass, thin |
| Peak behind the hitch, 90 kN trip, 60 ms | 137 kN | 141 kN | 3 % | Pass; 153 if every tolerance is bad |
| Three jammed spools | 167 kN | 180 kN structure | 7 % | Pass on strength; machine slides, does not tip |
| Accidental 155 kN, yield basis | Factor 3.5 | 1.0 | - | Pass |
| Limiter at PL e, arm side | Three two-channel pins fit | - | - | Pass once pin data exist |
| Reliefs hold M1: cutting down / crest sump | 93 / 85 kN | 92 | 1 / -8 % | Pass / **short on peaks** |
| Stress at 180 kN peak (brace arm at its own load) | 105 (154) MPa | 180 | 42 % (14 %) | Pass |
| Cylinder pressure at M2 | 270 bar | 320 | 16 % | Pass |
| **Fatigue, 50 % swing at 65 rpm, one-mass model** | 3 053 h | 3 000 h | 2 % | **Pass** |
| Same, full model: nominal; worst case tried | 38 178; 8 301 h | 3 000 h | Over 2 times | Pass |
| Mass: cutter, hitch, stick, boom, brace | 3 650, 399, 2 455, 3 473, 2 658 kg | 3 650, 400, 2 700, 3 500, 3 200 | 0, 1, 245, 27, 542 | Pass |

## 7. Failure cases
| Failure | Effect | Answer |
|---|---|---|
| Hose burst on a lift cylinder | Arm would drop | Holding valve on the port |
| Feed stop fails on an inclusion | 168 kN behind the hitch at 20 mm/s: below 180, no tipping | Two pin channels and two shut-off valves (PL e), speed trip at 24 mm/s |
| One feed spool jams open | 25 mm/s; 107 kN, or 134 if only the force trip acts | Six caps, spool check and speed trip at PL e (CR-C11) |
| Arm stuck in the face | Machine cannot retreat | Manual lowering valves reachable from outside (B) |

## 8. Better if money allows
**Used so far:** thicker arm, forged stick tail and hitch, expanded bushes, third load pin; about GBP 73 k more in all. Costs and masses are rough estimates, not quotations.

| Part | What it improves | Cost, GBP | Mass |
|-------------------|-------------------------------------|---------|------|
| **Longer cutting trial: three quarries, 30 h in each rock** (now 20 h in one) | Proves R10, R11, swing and pick use before the arm is built | 0.5-0.8 M | None |
| Fatigue rig: full-size wrist, tilt lug, stick tail | Replaces assumed fatigue classes by test results | 0.3-0.5 M | None |
| Active damping by the arm valves (B, E) | Removes the damping doubt; less cab shaking | 0.2-0.4 M | 20 kg |
| Pick layout tuned with KEMROC | Less swing at its source; best route to more tonnes per shift | 0.05-0.15 M | None |

## 9. Assumptions
25 picks engaged; damping 8 %; chip time 10 ms; side force share 0.2; 40 cut cycles and 5 stalls an hour; station move 130 s; pin gain error 1 %; rate in proportion to push; rock gives the arm no damping.

## 10. TO VERIFY
- EK 160: UCS limit, bolt pattern (with the 340 mm hole in the hitch plate), drum rotation, 0.40 m web, limit for a short 252 kN push on the picks.
- Fatigue classes (forging 125, hole edge 160) and the weld-toe factor of 1.3 against purchased standards. No finite element analysis has been done.
- Two-axis, two-channel load pins of 130 and 120 mm: maker, range, accuracy.
- Force swing, arm damping, lowest steady drum speed, side force share (trial). Horizontal leg stiffness (5 MN/m, assumed). Closed length of the lift cylinder.

## 11. Change requests (C3a, C7 to C9, C11 built in; C6 closed)
- **CR-C10 / CR-E20 (E):** fast trip 90 kN, not 80 or 100; slow trip 75 kN as a 1.0 s mean; stop in 60 ms, PL e.
- **CR-B14 (B), CR-D15 (D), answered:** keep the 25 mm/s caps; the arm passes at 155 kN.
- **CR-C13 (A), new:** confirm the torso for the load table in section 2; shoulder bosses are now 162 mm thick.
- **CR-C14 (lead), new:** masses 3 473 / 2 455 / 399 kg at x, z 2.65, 4.07 / 3.03, 5.16 / 4.30, 5.92 m (walking 2.57, 4.12 / 2.99, 4.96 / 4.03, 4.70), and 273 kg more ballast.
