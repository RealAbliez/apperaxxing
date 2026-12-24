# Package C: cutter, cutting arm, brace and rake arm
Design-freeze issue. Every figure comes from the scripts in this folder, run against params P2-0.7 (order: calc, lugs_welds, hitch_pins, feed_flow, limiter, cr_d6 relief and speed, brace, production, stability_check). Origin on the ground under the hip frame, x forward, y left, z up.

## 1. Decision summary
1. **Output meets R11 on the approved basis, but only just.** While cutting, the low estimate is 33.2 / 21.3 / 10.8 t/h against 30 / 20 / 10 at 50 / 75 / 100 MPa. It assumes 150 kW at 65 rpm and a calm cutting force.
2. **With raising and moving it is 29.0 / 19.5 / 10.3 t/h**, up from 27.1 / 18.6 / 10.1. Per shift that is 174 / 117 / 62 t, or 119 / 77 / 39 t if vibration limits cutting to 3.6 h (all low estimates, section 3).
3. **The wrist is stronger.** With a 50 % force swing it now lasts 3 778 h at 55 rpm (need 3 000), but **888 h at 65 rpm: fail**. At 65 rpm the arm stands a swing of 36 %, or 30 % if its damping is poor.
4. **New: the limiter stops cutting before fatigue matters.** Its 75 kN trip is only 44 % above the rated push. At 65 rpm a swing of 15 to 23 % at the picks reaches it, because the arm amplifies the third drum harmonic. Larger swings mean less push or a slower drum, and then the low estimate misses R11. The trial must measure this first.
5. **PL e: the hitch does not block it, but two load pins are not enough.** The wrist pins also feel the tilt cylinder. A third pin in the tilt rod eye is needed, with two channels in every pin.
6. **The limiter holds 133 kN of 141** with package E's 100 ms stop, but only at 20 mm/s. **The fixed flow device (D-21) cannot guarantee that speed:** a jammed spool still passes M2 at any size that meets R11 (at least 275 kN even at 40 l/min).
7. **R10 is not proven.** KEMROC states 120 MPa on the EK 160 page and 80 MPa on its quarry page. If 80 is right, output at 100 MPa is zero.
8. **Mass:** boom 3 285, stick 2 345, hitch 349, cutter 3 650, brace arm 2 658 kg. All are within their caps; the stick has 5 kg left and the hitch 1 kg.

## 2. Cutting arm
### Geometry
| Item | Value |
|---|---|
| Shoulder pin | x 1.90, z 3.00 m, bosses 0.62 m apart |
| Boom, stick, wrist to drum centre | 2.65, 1.15, 2.025 m |
| Boom; stick (S690QL) | 600 x 800 mm, flange 24, web 18; 580 x 740 mm, flange 25, web 16 |
| Hitch | One-piece machined forging, box 500 x 500 x 22 mm, bolted to the cutter, no quick coupler |
| Stick tail | One-piece machined forging from the elbow to 0.4 m behind it |
| Walking pose | Drum at x 4.20, z 2.80 m, carried above the frame; cutter centre of gravity at 4.13, 3.55 m |

Smallest gaps: frame 0.13 m, front legs 0.80 m, cab 0.15 m, ground 0.08 m. **Low cuts are narrow:** the drum centre reaches 0.81 m to each side at floor level, 2.44 m at 1.0 m height and 2.76 m at 2.0 m, so stations are 2.2 m apart.

### Cylinders (for package B)
| Cylinder | No. | Bore/rod mm | Stroke m | Pin centres m | Bar at M1, push/pull | Bar at M2, push/pull | kg each |
|---|---|---|---|---|---|---|---|
| Lift | 2 | 200/140 | 1.056 | 1.626-2.682 | 194 / 132 | 260 / 247 | 378 |
| Stick | 2 | 180/125 | 1.117 | 2.216-3.334 | 58 / 191 | 97 / 269 | 311 |
| Tilt | 1 | 220/140 | 0.518 | 1.200-1.718 | 73 / 167 | 118 / 244 | 285 |

- **Speed while cutting:** the 20 mm/s feed takes 14 to 159 l/min. With 130 available, only the top 0.5 m at 50 MPa is slowed (39.1 t/h instead of 39.6).
- **Raising from toe to crest** takes 134 l: 20 s at 400 l/min, only with the cutter stopped. A holding valve is flanged to every port.

### Feed-force limiter (`limiter.py`, `hitch_pins.py`)
The model is the arm on oil and steel springs, with the body on its legs, in every pose and five feed directions. At rated push (52 kN) the drum meets a 200 MPa inclusion, or a void of 5 to 200 mm and its far side. Figures are kN, chain force included; the limit is M2 = 141 kN.

| Case (trip at 75 kN push) | Behind the hitch | On the picks |
|---|---|---|
| **20 mm/s, stop in 100 ms (E's guarantee)** | **133** | 184 |
| Same, pins read 5 kN late, or push already 70 kN as well | 140 | 184; 255 |
| Stop fails, fixed reliefs only, 20 / 110 mm/s | 172 / 289 | 172 / 289 |

The picks can see 184 to 255 kN for a few milliseconds; KEMROC must confirm that the EK 160 accepts it. Raising the trip for slow feeds fails: 95 kN at 10 mm/s can give 156.

**What PL e needs from the hitch**
1. **Three load pins, not two.** At a push of 75 kN the two wrist pins together read 49 to 311 kN, because the tilt cylinder pulls on the same joint. Used alone they would trip anywhere from 18 to 115 kN. Adding the tilt rod pin gives the true push to within 5.8 kN (1 % gain error, assumed). Tilt pressure instead of a pin gives 11 kN.
2. **Every pin has two separate channels.** Channel A of all three pins feeds one controller, channel B the other. One pin per channel does not work, because each side of the wrist carries only part of the push.
3. **They fit.** Wrist: two pins, 130 mm diameter, about 265 mm long, drawn outwards; 240 mm is free between the hitch bosses. Tilt rod: one pin, 120 mm, about 306 mm long. With a 40 mm bore and sensing grooves, stress at M2 is at most 62 MPa in shear (150) and 117 in bending (350).
4. **Self-test before every pass:** with the arm free, each channel must read the 45 kN of hitch and cutter in that pose, then is zeroed.
5. **Second shut-off in the arm supply and return** (designed by package B, 39 ms). The holding valves do not stop oil going *into* a cylinder, so they cannot serve. Nothing on the arm blocks this valve.

**If only single-axis pins exist:** two pins at right angles, one in each wrist boss, do not work. A 20 % side force moves 69 kN from one boss to the other. Instead, fit single-axis pins in the rod eyes of all five arm cylinders, where the force always runs along the cylinder. The push then follows from the three joint moments, to within 5.5 kN. With the trip lowered to 65 kN the peak is 127 kN: pass. The cost is more unwanted stops.

### Fixed arm reliefs (`cr_d6.py`), final: 130/58/130 bar push, 122/99/51 pull for lift/stick/tilt
- **They cap a jammed feed at 217 kN into the rock** (B: 220) and 470 pulling back (B: 509). The arm sees at most 69 MPa and the machine does not tip. Powered retraction stays locked while the pins read a load.
- **M1 (92 kN) is held while cutting downwards**, in every pose: at least 93 kN, even if a relief opens 5 % low. **It is not held in every direction.** In the sump at the crest the arm holds 85 to 88 kN: above the mean cutting force of 73, but on peaks the arm gives way slightly. Pushing upwards or straight into the face low down it holds only about 20 kN, so those cuts are barred. The underside of the drum must move towards the machine (KEMROC to confirm).
- **The arm raises itself with the cutter.** Holding needs 76/47/34 bar against 124/94/48 at the earliest opening, a factor of 1.42 or more. While moving, with 15 % for starting and 8 bar of return pressure (assumed), it needs 91/70/53. The tilt relief can then open in 3 of 68 poses, all at x 6.05 m or beyond near the crest. So draw the drum back 0.25 m before raising. Nothing heavier than the cutter may be lifted.

### Fixed flow device for the feed (D-21, `feed_flow.py`)
**One fixed device cannot cap the feed at 20 mm/s.** Moving the drum down at 20 mm/s takes 14 to 159 l/min, depending on height, and one jammed spool moves the drum up to 4 mm/s for each l/min. A device that holds 24 mm/s cuts only 3.8 t/h.

| Device passes, l/min | Speed with a jammed spool, mm/s | Peak behind the hitch, limiter and reliefs acting | Cutting rate, low estimate |
|---|---|---|---|
| 40 | 162 | 275 kN | 22.6 / 18.4 / 10.8: misses R11 |
| 130 | 525 | 593 kN | 33.2 / 21.3 / 10.8: meets R11 |

So the device does not justify a PL d speed trip. I fit it at 130 l/min and ask for the trip at PL e (CR-C11). A jammed spool in contact with rock still passes M2, so a jam must be prevented or caught at the spool, before the arm moves.

### Strength
Loads are M1 = 91.7 kN and M2 = 141.4 kN at the drum centre, in any direction, plus dead load with 15 % growth. At M2 the boom foot sees 89 MPa, the stick 71 and the hitch 48, against 180 (62, 50 and 31 at M1). In stall the fixed reliefs open before the cylinder pressures for M2 are reached.

### Fatigue (`lugs_welds.py`, `cr_d6.py`; EN 1993-1-9 curves, partial factor 1.35, need 3 000 cutting hours)
**Changes in this issue:** wrist bosses 80 to 100 mm thick, lift lugs 100 to 130, tail lugs 70 to 84, tilt lugs 90 to 126. The tilt lug was missing from my earlier list and was the weakest part (about 350 h at 50 % swing). The stick tail and hitch are now forgings, with no welds at the worst corners.

| Detail | Stress at M2, MPa | Life, assumed loads | 50 % swing, 65 rpm | 50 % swing, 55 rpm |
|---|---|---|---|---|
| Wrist boss hole | 46 | 24 357 | **888** | 3 778 |
| Tail lug hole | 32 | 24 630 | **925** | 3 815 |
| Elbow boss hole | 48 | 27 261 | **966** | 4 224 |
| Lift lug hole | 35 | 26 253 | **1 004** | 4 108 |
| Tilt lug hole | 34 | 30 978 | **1 084** | 4 680 |
| Boom / stick plate boxes, treated welds | 89 / 71 | 22 475 / 18 071 (untreated) | **2 440 / 1 997** | 12 737 / 11 337 |

Bold fails. Hole edges use three times the net stress. The swing has 72 % of its energy at drum speed and the rest at two and three times it (package D), amplified by the arm (3.1 to 4.5 Hz).

**Reaching 3 000 h at 65 rpm and 50 % swing needs roughly 450 kg more in the arm** (hand scaling), far above the caps. So the swing becomes a trial limit:

| Drum speed, rpm | 65 | 60 | 55 | 50 | 45 |
|---|---|---|---|---|---|
| Largest swing for 3 000 h (damping 8 %) | 36 % | 44 % | 53 % | 60 % | 65 % |
| **Limit used: damping 5 %** | **30 %** | **38 %** | **52 %** | **59 %** | **65 %** |
| Swing that reaches the limiter trip: middle / worst pose | 23 / 15 % | 26 / 16 % | 29 / 21 % | 31 / 26 % | 33 / 29 % |

- **At 50 % swing the mean push must drop to about 43 kN at 55 rpm,** 18 % below rated, or the feed keeps stopping.
- **Expanded (cold-worked) bushes** go in all these holes. I take no credit for them until a lug test proves the gain.

**Inspection.** A 2 mm crack at the boom weld needs 1 774 h to go through the plate in the worst case. Test boom foot, tail weld and all lugs with magnetic particles at 250 h, then every 500 h, and pull the wrist, tilt and lift pins at the same stops. Weld toes are ground or TIG-dressed; no brackets on the flanges.

### Loads on the torso (for package A), kN, M1 / M2
Shoulder pin, each side: 1 038 / 1 475 (at M2 1 361 forward, 567 down). Shoulder, sideways: 92 / 141. Lift cylinder base, each, at x 2.44, z 2.41, y +/-0.44 m: 615 / 819.

### Whole machine (`stability_check.py`)
| Check | Limit | Params P2-0.7, 76.5 t | With my final masses |
|---|---|---|---|
| R13 tipping / sliding, any direction | 1.5 / 1.3 | 3.07 / 1.532 | 3.07 / 1.530 |
| R14 tipping / sliding, any direction | 1.1 / 1.0 | 1.99 / 1.092 | 1.99 / 1.091 |
| **R29 tipping, any one leg lost at R13 load** | 1.0 | **2.11** | **2.12** |
| R09 margin after losing a leg, 25 deg | 0 | 0.308 m | 0.310 m |

## 3. Cutting
### Output (`production.py`), low - high estimate at 65 rpm
| UCS | Target | **(a) While cutting: R11** | (b) With raising and moving | (c) t per shift, no limit | (c) t per shift, 3.6 h limit |
|---|---|---|---|---|---|
| 50 MPa | 30 t/h | **33.2 - 39.6, meets** | 29.0 - 33.9 | 174 - 203 | 119 - 143 |
| 75 MPa | 20 t/h | **21.3 - 31.1, meets** | 19.5 - 27.5 | 117 - 165 | 77 - 112 |
| 100 MPa | 10 t/h | **10.8 - 17.7, meets** | 10.3 - 16.5 | 62 - 99 | 39 - 64 |

- **The gate report's high 48 t/h at 50 MPa is now 39.6**, because of the 20 mm/s feed cap.
- **(c)** uses 6 h of cutting and moving in an 8 h shift. The 3.6 h limit is package D's figure for a 50 % swing at the best drum speed. If that speed is 45 rpm, the shift gives 83-120 / 53-78 / 27-44 t.

**Time lost to raising and moving.** Slewing while raising and cutting three webs per station (drum to x 6.2 m) add only 0.1 to 0.9 t/h. The rest of the gain on my first figure (27.1 / 18.6 / 10.1) corrects a sump counted twice. **Cutting on the way up was rejected:** it leaves 0.3 m of rock overhanging the drum, and even with no raising at all the figure would be 30.7 / 20.2 / 10.5. With the 3.6 h limit none of this adds a tonne.

### Drum speed
At 52 kN of chain force, output while cutting falls with speed: the low estimate is 28.1 / 18.0 / 9.1 t/h at 55 rpm and 23.0 / 14.7 / 7.5 at 45, which **misses R11**.

**55 rpm at 61 kN is a new option.** It gives the full 150 kW and the same output as 65 rpm. The stronger wrist lasts 8 893 h there (2 939 before), sliding allows 65 kN and the limiter still holds 133 kN. But the push is then only 23 % below the trip, and package D must recheck vibration at the higher force. Use it only if the measured swing is small.

### Effect of 20 % changes, low estimate while cutting, no feed cap, t/h at 50 / 75 / 100 MPa (bold: below target)
| Change | -20 % | +20 % |
|---|---|---|
| UCS | 41.5 / 27.6 / 18.7 | **27.6 / 14.3 / 5.5** |
| Pick tip angle | 49.5 / 31.7 / 16.1 | **22.8 / 14.6 / 7.4** |
| Transfer ratio, or pick spacing to depth | **26.5 / 17.0 / 8.6** | 39.8 / 25.5 / 12.9 |

**Picks:** 3 / 4.5 / 6 per 100 m3 at 50 / 75 / 100 MPa, or GBP 0.24 / 0.36 / 0.48 per tonne at an estimated GBP 20 each. Abrasive rock could cost up to GBP 12 at 100 MPa.

### Pattern for a 6 m face
1. Stand with the drum centre at x 5.6 m. Cut three vertical strips at y = 0 and 0.72 m to each side, **always from the crest down**, 0.3 m deep.
2. Repeat at 5.9 and 6.2 m, for 0.9 m of advance and 30 t per station. Walk 2.2 m sideways and repeat along the face.

**Rules.** No strip may be cut deeper than the strip above it, so the face is never undercut. Cut down to z 0.425 m to leave a flush floor. No person stands in front of the machine.

## 4. Dust, hoses and rockfall
- **Dust:** four full-cone nozzles at the drums, 0.8 l/min each at 5-6 bar, open only while the chain is loaded. NIOSH found that more drum water cuts dust by 40 to 50 %. This uses 691 l of the 700 l tank per shift, or 0.4 % of the rock mass at 50 MPa. Unproven until the trial.
- **Hoses:** DN38 pressure (5.1 m/s) and DN51 return (2.9 m/s) on top of the boom; class and bend radius TO VERIFY.
- **Rockfall:** 120 kg of bolted 12 mm S690 covers protect the lift rods, tilt cylinder, hoses and hitch. One panel absorbs about 11.9 kJ: a 400 kg block falling 3 m.

## 5. Brace and rake arm
- **Swing post** on the torso at x 2.10, y -1.15 m, boom foot at z 2.70 m, bearings 0.60 m apart. It passes 312 kNm to the torso, 521 kN horizontal at each bearing.
- **Boom, stick, blade:** 3.20 m (400 x 500 x 10 mm), 3.00 m (340 x 420 mm, 10/8 mm), 1.80 x 0.65 m. Design force 45 kN in the arm plane and 15 kN sideways; raking needs 8 kN.
- **Cylinders:** lift 2 x 125/80, stroke 0.56 m; stick 160/100, 0.79; blade 100/70, 0.45; swing 125/80, 0.40. Pressures are 189, 215, 243 and 251 bar.

The blade reaches the ground in front of both front feet, from y -3.4 to +3.4 m. The left side needs 40 deg of torso slew, so raking and cutting cannot happen together.

**Bracing is worth nothing:** the blade lands inside the outline of the feet, so tipping and sliding do not improve. Do not lean on it while cutting.

## 6. Requirement results
| Requirement | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R10 cut 50-100 MPa | Maker figures conflict | Trial | - | **Not proven** |
| R11 net rate while cutting, low estimate | 33.2 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 11 / 6 / 8 % | Pass, thin; only with a calm force |
| R12 height 0.5 to 6.0 m | All eight points | All | 0.13 m to frame | Pass |
| R13, R14, R29, R09 | Whole-machine table, section 2 | - | Stall sliding 0.09 is the thinnest | Pass |
| R20 raking | 0.54 - 0.98 m3/min | 0.5 | 8 % at the low estimate | Pass, thin |
| Load behind the hitch, 20 mm/s, 100 ms | 133 kN | 141 kN | 6 % | Pass |
| Limiter at PL e, arm side | Three two-channel pins fit | - | - | Pass once the third pin and pin data exist |
| **Fixed flow device holds 20 mm/s (D-21)** | 525 mm/s, one spool jammed | 20 | - | **Fail** |
| Reliefs hold M1: cutting down / crest sump | 93 / 85 kN | 92 | 1 / -8 % | Pass / **short on peaks** |
| Stress at M2 (brace arm) | 92 (154) MPa | 180 | 49 % (14 %) | Pass |
| Cylinder pressure | 269 bar | 320 | 16 % | Pass |
| Fatigue, assumed loads, weakest detail | 18 071 h | 3 000 h | 6 times | Pass |
| Fatigue, 50 % swing at 55 rpm | 3 778 h | 3 000 h | 26 % | Pass |
| **Fatigue, 50 % swing at 65 rpm** | **888 h** | 3 000 h | - | **Fail: trial limit 30 % instead** |
| Mass: cutter, hitch, stick, boom, brace | 3 650, 349, 2 345, 3 285, 2 658 kg | 3 650, 350, 2 350, 3 350, 3 200 | 0, 1, 5, 65, 542 | Pass |

**Loads 20 % higher:** M2 stress is at most 110 MPa. The stick cylinder would need 323 bar, just over the 320 design figure. The swing limits fall to 28 % at 65 rpm and 41 % at 55 rpm.

## 7. Failure cases
| Failure | Effect | Answer |
|---|---|---|
| Hose burst on a lift cylinder | Arm would drop | Holding valve on the port |
| Feed stop fails on an inclusion | 172 kN behind the hitch at 20 mm/s: above M2, arm holds, no tipping | Two pin channels and two shut-off valves (PL e), speed trip at 24 mm/s |
| **One feed spool jams open** | 162 to 525 mm/s, 275 to 593 kN: **above M2** | Spool position check and speed trip at PL e, on the two shut-offs (CR-C11) |
| One load pin channel fails | Other channel still stops the feed | Free-arm check before each pass finds it |
| Arm stuck in the face | Machine cannot retreat | Manual lowering valves reachable from outside (B) |

## 8. Better if money allows
**Used in this issue:** forged stick tail and hitch, expanded bushes, third load pin; about GBP 65 k more in all. Costs and masses are rough estimates, not quotations. A thicker arm or a bigger cutter would break the mass caps.

| Part | What it improves | Cost, GBP | Mass |
|-------------------|-------------------------------------|---------|------|
| **Longer cutting trial: three quarries, 30 h in each rock** (now 20 h in one) | Proves R10, R11, swing and pick use before the arm is built | 0.5-0.8 M | None |
| Fatigue rig: full-size wrist, tilt lug, stick tail | Wrist life. If bushes prove 1.4 times better, swing limit 36 to 40 % at 65 rpm | 0.3-0.5 M | None |
| Active damping by the arm valves (B, E) | Swing limit 36 to 45 %; with proven bushes 50 % (3 126 h). Fewer limiter stops, less cab shaking | 0.2-0.4 M | 20 kg |
| Pick layout tuned with KEMROC | Less swing at its source; best route to more tonnes per shift | 0.05-0.15 M | None |
| Water hose from a bowser, or a foam unit | Dust: 8 l/min gives 1 % of rock mass at 50 MPa, against 0.4 % now | 0.08; 0.03 M | 0; 30 kg |

## 9. Assumptions
25 picks engaged; damping 8 %; chip time 10 ms; side force share 0.2; 40 cut cycles and 5 stalls an hour; station move 130 s; pin gain error 1 %; 35 deg spoil slope, blade fill 50 to 75 %, rake cycle 25 to 30 s.

## 10. TO VERIFY
- EK 160: UCS limit, bolt pattern (with the 280 mm hole in the hitch plate), drum rotation, limit for a short 255 kN push on the picks.
- Fatigue classes (forging 125, hole edge 160) and the weld-toe factor of 1.3 against purchased standards. No finite element analysis has been done.
- Two-axis, two-channel load pins of 130 and 120 mm: maker, range, accuracy.
- Force swing, arm damping, lowest steady drum speed, side force share (trial). Horizontal leg stiffness (5 MN/m, assumed). Closed length of the lift cylinder.

## 11. Change requests (C3a, C7, C8 built in; C6 closed)
- **CR-C9 (E), new:** add a third two-channel load pin (tilt rod) and compute the push from all three. A 75 kN reading at the wrist is not a 75 kN push.
- **CR-C10 (D, E, lead), new:** a force swing of 15 to 23 % at 65 rpm already trips the limiter. Settle drum speed and mean push after the trial, before promising output.
- **CR-C11 (B, D, E, lead), new:** D-21 does not work as written. Rate the 24 mm/s speed trip PL e and add spool position checks.
