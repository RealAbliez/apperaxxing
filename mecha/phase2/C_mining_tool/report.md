# Package C: cutter, cutting arm, brace and rake arm
Revision for lead review. Every figure comes from the scripts in this folder, run against params P2-0.3. Coordinates: x forward, y left, z up, origin on the ground under the hip frame.

## 1. Decision summary
1. **The arm reaches all eight cut points**, from 0.5 to 6.0 m high and 2.8 m to each side, with 0.13 m or more to the frame. This holds only if package A recesses the front of the hip-frame spine from x = 5.05 to 4.85 m. As drawn now, the arm hits the frame at the low point by 0.07 m.
2. **Strength passes with room:** 88 MPa at tool stall against 180. Cylinder pressure is 269 bar at most against 320.
3. **Fatigue passes on a spectrum that I assumed:** 17 400 h against 3 000. If the worst pose and force direction applied for every hour, the boom would last only 1 440 h. The trial must measure the force direction and scatter.
4. **Output meets the target at the low and the high estimate,** but the low estimate is only 6 to 11 % above target. A 20 % harder rock, a 20 % blunter pick or a 20 % lower transfer ratio puts all three strengths below target.
5. **R10 is not proven.** KEMROC states 120 MPa on the EK 160 page and 80 MPa on its quarry page. If 80 MPa is the true limit, output at 100 MPa is zero. `trial_spec.md` defines the trial.
6. **The brace arm is worth keeping only as a rake.** It clears 0.54 to 0.98 m3/min against 0.5. As a brace it adds nothing to stability. It stays because R02 asks for two arms and R20 needs the rake.
7. **Mass:** cutting arm 9 276 kg against 9 700 (424 saved); brace arm 2 658 kg against 3 200 (542 saved).
8. **A feed-force limiter is needed (B, E).** The arm cylinders can push the tool with up to 532 kN at 320 bar. The structure is checked for 141 kN.

## 2. Cutting arm
### Geometry
| Item | Value |
|---|---|
| Shoulder pin | x 1.90, z 3.00 m, bosses 0.62 m apart |
| Boom, stick, wrist to drum centre | 2.65, 1.15, 2.025 m (Phase 1: 2.6, 1.7 m boom and stick) |
| Boom section | 600 x 800 mm, flange 24, web 18 mm, S690QL |
| Stick section | 580 x 740 mm, flange 25, web 16 mm, S690QL |
| Hitch | Bolted box 500 x 500 x 22 mm. No quick coupler: one tool, and a coupler adds mass and length |
| Walking pose | Drum at x 4.20, z 2.80 m, carried above the frame; cutter centre of gravity at 4.13, 3.55 m |

Smallest gaps over the eight points: frame 0.13 m, front legs 0.80 m, cab 0.15 m (package D's cab), ground 0.08 m.

**Low cuts are narrow.** With the feet in the standing position, the drum centre reaches 0.81 m to each side at floor level, 2.44 m at 1.0 m height and 2.76 m at 2.0 m. The floor is therefore cut from stations 2.2 m apart. Cutting 2.8 m to the side at floor level is not possible and is not one of the params points.

### Cylinders (for package B)
| Cylinder | No. | Bore/rod mm | Stroke m | Pin centres m | Bar at M1, push/pull | Bar at M2, push/pull | kg each |
|---|---|---|---|---|---|---|---|
| Lift | 2 | 200/140 | 1.056 | 1.626-2.682 | 194 / 132 | 259 / 247 | 378 |
| Stick | 2 | 180/125 | 1.117 | 2.216-3.334 | 58 / 191 | 97 / 269 | 311 |
| Tilt | 1 | 220/140 | 0.518 | 1.200-1.718 | 73 / 167 | 118 / 244 | 285 |

- **Speed while cutting:** 130 l/min gives 110 mm/s of downward feed. The cut needs 5 to 24 mm/s, so the supply is ample.
- **Raising from toe to crest** takes 134 l: 62 s with the cutter running, 20 s at 400 l/min with it stopped. Stop the cutter to raise.
- **Holding valves** are flanged to every port.
- **Force limit.** Fixed pressure limits high enough for M1 still allow 216 kN at some poses, against M2 of 141 kN. The limit must change with pose, using the pin load cells or cylinder pressures.
- **Reliefs:** the slew relief opens at 47-66 kN at the tool, far below the 141 kN side load used here. The cutter relief limits chain force to 79 kN; M2 keeps 80 kN.

### Strength
Loads: M1 = 91.7 kN and M2 = 141.4 kN at the drum centre, in any direction, plus dead load with 15 % growth.

| Part | M1 MPa | M2 MPa | Limit |
|---|---|---|---|
| Boom foot | 61 | 88 | 180 |
| Stick at the elbow | 50 | 71 | 180 |
| Hitch at the wrist | 31 | 48 | 180 |

Lifting gives 24 MPa. Pins are 160 (shoulder), 110, 100 and 120 mm; bush pressure is 71 MPa at most and shear 73 MPa. Fatigue sets the plate thickness, not strength.

### Fatigue (EN 1993-1-9 curve, class 71, partial factor 1.35, over 3 000 cutting hours)
| Case | Boom h | Stick h |
|---|---|---|
| Base spectrum | 21 658 | 17 423 |
| Pick force scatter +20 % | 8 516 | 6 761 |
| Damping 5 % instead of 8 % | 7 097 | 5 673 |
| Side force share 0.5 instead of 0.2 | 3 987 | 3 847 |
| **Bound: worst pose and direction all the time, class 80** | **1 438** | **3 709** |

The base spectrum has 25 picks engaged with chi-square scatter (20 % of the mean force), 40 cut cycles and 5 stalls an hour, and damage averaged over the working area. Thicker plate does not rescue the bound: a 30 mm flange gives only 2 539 h and uses almost all of the boom budget. The lowest natural frequency is 3.2 Hz.

### Loads on the torso (for package A), kN
| Load | M1 | M2 |
|---|---|---|
| Shoulder pin, each side | 1 032 (960 forward, 380 down) | 1 469 (1 355 forward, 566 down) |
| Shoulder, sideways | 92 | 141 |
| Lift cylinder base, each; x 2.44, z 2.41, y +/-0.44 m | 609 | 814 |

The worst case is the floor cut at full reach.

### Whole machine with the new arm (`stability_check.py`)
| Check | Limit | Params arm | New arm |
|---|---|---|---|
| R13 tipping / sliding, any direction | 1.5 / 1.3 | 3.00 / 1.525 | 2.99 / 1.50 |
| R14 tipping / sliding, any direction | 1.1 / 1.0 | 1.95 / 1.077 | 1.94 / 1.063 |
| R03 margin, 25 deg | 0.30 m | 1.89 m | 1.83 m |
| R09 margin after losing a leg, 25 deg | 0 | 0.243 m | **0.185 m** |
| Worst leg after losing a leg | - | 365 kN | **383 kN** |

The new stall case includes the outer strip at x 6.2 m, which params does not list. The params walking position (3.8, 0, 1.8) puts the cutter inside the frame, so the arm must be carried higher, which costs 0.06 m of margin. Eight other walking poses gained at most 0.004 m.

## 3. Cutting
### Output, net t/h while cutting
| UCS | Low to high | Target | Low margin | Shift average | If 80 MPa is the limit |
|---|---|---|---|---|---|
| 50 MPa | 33.2 - 48.1 | 30 | +11 % | 20 - 29 | 31.9 - 46.7 |
| 75 MPa | 21.3 - 31.1 | 20 | +6 % | 13 - 19 | 10.9 - 19.9 |
| 100 MPa | 10.8 - 17.7 | 10 | +8 % | 6 - 11 | **0** |

### Effect of 20 % changes, low estimate, t/h at 50 / 75 / 100 MPa
| Change | -20 % | +20 % |
|---|---|---|
| UCS | 41.5 / 27.6 / 18.7 | **27.6 / 14.3 / 5.5** |
| Pick tip angle | 49.5 / 31.7 / 16.1 | **22.8 / 14.6 / 7.4** |
| Transfer ratio, or pick spacing to depth | **26.5 / 17.0 / 8.6** | 39.8 / 25.5 / 12.9 |

Bold means below target. One maker report gives 2.5 times the model at 50 MPa; its text contradicts itself, so I did not use it.

### Picks
| UCS | Picks per 100 m3: expected (range) | GBP per tonne: expected (range) |
|---|---|---|
| 50 MPa | 3 (2-20) | 0.24 (0.10-2.40) |
| 75 MPa | 4.5 (4-20) | 0.36 (0.19-2.40) |
| 100 MPa | 6 (5.5-100) | 0.48 (0.26-12.00) |

The figure at 100 MPa extrapolates maker data that end at 70 MPa. The pick price of GBP 20 (12-30) is an estimate. The high end is for abrasive rock; limestone is normally mild, but the client's rock has no Cerchar test.

### Pattern for a 6 m face
1. Stand with the drum centre at x 5.6 m. Cut three vertical strips at y = 0 and 0.72 m to each side, **always from the crest down**, 0.3 m deep.
2. Repeat at 5.9 m. That gives 0.6 m of advance: 20 t per station.
3. Walk 2.2 m sideways and repeat along the face. The machine is about 8.4 m wide over the knees, so it cannot enter its own slot. The face must be cut in full-width slices.

| UCS | Cutting time per 100 t | Raising and moving per 100 t | Advance per shift, 18 m wide face |
|---|---|---|---|
| 50 MPa | 125 - 181 min | 36 min | 0.59 - 0.85 m |
| 75 MPa | 193 - 282 min | 36 min | 0.38 - 0.55 m |
| 100 MPa | 339 - 557 min | 36 min | 0.19 - 0.32 m |

Raising and moving takes 29 % of cutting time at the fastest 50 MPa rate, above the 25 % in the duty split. At 75 MPa it takes 19 %.

**Rules.** No strip may be cut deeper than the strip above it, so the face is never undercut. The drum centre goes down to z 0.425 m to leave a flush floor; stopping at 0.5 m leaves a 75 mm step under the front feet. Overbreak at the crest is scaled down before the next station. No person stands in front of the machine.

**Spoil.** The brace arm clears the footing only. Separate plant must load the bulk.

## 4. Dust, hoses and rockfall
- **Nozzles:** four full-cone nozzles at the drums, 0.8 l/min each at 5-6 bar, open only while the chain is loaded. NIOSH found that more water at the drum cuts dust by 40 to 50 %, and that pressure above 100 psi (7 bar) can raise exposure.
- **Water:** 3.2 l/min uses 691 l of the 700 l tank in a shift. That is only 0.4 % of the rock mass at 50 MPa. Reaching 1 % needs 8 l/min and 1 730 l. The dust result is unproven until the trial; plan one refill per shift or a larger tank.
- **Hoses:** a DN38 pressure hose (5.1 m/s), a DN51 return (2.9 m/s), a case drain and a water line run on top of the boom, with loops at the elbow and wrist. They leave the torso behind the shoulder pin. Hose class and bend radius are TO VERIFY.
- **Rockfall:** 120 kg of bolted 12 mm S690 covers protect the lift rods, tilt cylinder, hoses and hitch. By a plastic-hinge estimate, one 0.6 x 0.7 m panel absorbs 11.9 kJ, a 400 kg block falling 3 m.

## 5. Brace and rake arm
| Item | Value |
|---|---|
| Swing post on the torso | x 2.10, y -1.15 m, boom foot at z 2.70 m; bearings 0.60 m apart |
| Boom, stick | 3.20 m (400 x 500 x 10 mm), 3.00 m (340 x 420 mm, 10/8 mm) |
| Blade | 1.80 x 0.65 m |
| Design force | 45 kN in the arm plane, 15 kN sideways (relief limited); raking a full load needs 8 kN |
| Lift 2 x 125/80, stroke 0.56; stick 160/100, 0.79; blade 100/70, 0.45; swing 125/80, 0.40 m | 189; 215; 243; 251 bar |
| Stress, boom foot; stick | 154; 132 MPa against 180 |
| Fatigue damage over life | 0.27 against 1 |
| Load on the torso | 312 kNm; 521 kN horizontal at each bearing |

The blade reaches the ground in front of both front feet, from y -3.4 to +3.4 m. Gaps are 0.12 m or more. The left side needs 40 deg of torso slew, so raking and cutting cannot happen together. My first design used a 60 kN force and failed on stress and on three cylinders. I reduced the force to 45 kN because raking needs only 8 kN, and thickened the sections.

**What bracing is worth.** I ran the stall case with the blade on the ground at x 5.0, y -2.3 m, credited as a support. At the same two points, the tipping factor stays at 1.936 and stall sliding goes from 1.065 to 1.060 (slightly worse). The blade lands inside the outline of the feet, so it cannot widen the base. Do not claim any credit for it, and do not lean on it while cutting.

## 6. Requirement results
| Requirement | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R02 two arms | Two | 2 | - | Pass |
| R10 cut 50-100 MPa | Maker figures conflict | Trial | - | **Not proven** |
| R11 output, low estimate | 33.2 / 21.3 / 10.8 t/h | 30 / 20 / 10 | 11 / 6 / 8 % | Pass, thin |
| R12 height 0.5 to 6.0 m | All eight points | All | 0.13 m to frame | Pass if A changes the frame |
| R13, R14 with the new arm | Section 2 | - | Sliding 0.20, 0.063 | Pass |
| R09 with the new arm | 0.185 m | 0 | 0.185 m | Pass, reduced |
| R20 raking | 0.54 - 0.98 m3/min | 0.5 | 8 % at the low estimate | Pass, thin |
| Stress at M2 | 88 MPa (brace arm 154) | 180 | 51 % (14 %) | Pass |
| Cylinder pressure | 269 bar | 320 | 16 % | Pass |
| Fatigue | 17 423 h | 3 000 h | 5.8 times | Pass on an assumed spectrum |
| Mass: cutter, hitch, stick, boom, brace | 3 650, 340, 2 242, 3 044, 2 658 kg | 3 650, 350, 2 300, 3 400, 3 200 | 0, 10, 58, 356, 542 | Pass |

**Loads 20 % higher:** M2 stress is at most 106 MPa. Stick cylinder pressure is at most 323 bar: just over the 320 design figure and below the 350 relief.

## 7. Failure cases
| Failure | Effect | Answer |
|---|---|---|
| Hose burst on a lift cylinder | Arm would drop | Holding valve flanged to the port |
| Feed limiter fails | Up to 532 kN at the tool: structure and stability both exceeded | Two independent signals; E and D set the performance level |
| Chain jams | 80 kN stall | M2 case; relief at 345 bar |
| Block falls on the arm | Hose or rod damage | Guards; top-down cutting |
| Arm stuck in the face | Machine cannot retreat | Manual lowering valves reachable from outside (B) |

## 8. Assumptions
25 picks engaged; damping 8 %; chip time 10 ms; side force share 0.2; 40 cut cycles and 5 stalls an hour; pin allowables of 100 MPa bearing and 150 MPa shear; 35 deg spoil slope, blade fill of 50 to 75 % and a rake cycle of 25 to 30 s; blade, link and swing post masses; price and lead time figures in `bom.yaml`.

## 9. TO VERIFY
- UCS limit of the EK 160 (trial), its hitch bolt pattern and the fit of its chain picks to hard limestone.
- Fatigue classes against the purchased standard. Shear and torsion fatigue, tail lugs and pin bosses are **not calculated**; finite element analysis has not been done.
- Closed length of the lift cylinder: 1.596 m needed, 1.626 m available.
- Side force share, load scatter and pick use (trial); Cerchar index of the client's rock.
- R29 (losing a leg while cutting) was not rerun with the new arm.

## 10. Change requests
| No. | Request | Owner |
|---|---|---|
| CR-C1 | Recess the front of the hip-frame spine to x 4.85 m for y within 1.05 m | A |
| CR-C2 | Replace arm masses and positions in params; walking pose as in section 2 | Lead, A, B |
| CR-C3 | Add a feed-force limiter that follows arm pose, with load pins at the hitch | B, E |
| CR-C4 | Water tank of about 1 200 l, or plan a refill each shift | Lead |
| CR-C5 | Record "bracing" as having no stability value; keep the arm as a rake | Lead |
| CR-C6 | Correct the duty split or add a second face when cutting 50 MPa rock: raising and moving takes 29 % of cutting time | Lead |

Run: `calc.py` (3 s), `brace.py` (1 s), `production.py` (1 s), then `stability_check.py arm|arm2|base|brace|nobrace|walk` (up to 45 s each). `arm.py` and `armstruct.py` hold shared functions.
