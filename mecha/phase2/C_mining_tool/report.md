# Package C: cutter, cutting arm, brace and rake arm
Revision for lead review. Every figure comes from the scripts in this folder, run against params P2-0.4. Coordinates: x forward, y left, z up, origin on the ground under the hip frame.

## 1. Decision summary
1. **The arm reaches all eight cut points** with 0.13 m or more to the frame, and is strong enough: 89 MPa at tool stall against 180, and 269 bar against 320.
2. **Output misses the target once moving time is counted.** The low estimate is **27.1 / 18.6 / 10.1 t/h against 30 / 20 / 10**: 50 and 75 MPa miss. The high estimate, 31.3 / 25.8 / 15.8, meets all three. With package D's 3.6 h vibration limit, every low estimate misses, and only 100 MPa meets at the high estimate (section 3).
3. **Correction: the 216 kN cap in my first issue was wrong.** Reliefs at the M1 pressure allow up to 414 kN into the rock, because a push in line with the joints loads no cylinder. Lower settings do hold 216 kN into the rock, but not when the arm pulls back (470 kN). Package D's safety rating used the old figure and needs a recheck.
4. **The electronic limiter works only with a slow feed.** At 20 mm/s or less near rock, a stop within 85 ms keeps the load behind the hitch at 129 kN against M2 of 141.
5. **Fatigue passes if the cutting force swings by 25 % or less:** 4 147 h at the weakest detail against 3 000. With the 50 % swing that package D also considers, it falls to 424 h at 65 rpm, because the arm resonates. The trial must measure this. Until then, inspect every 500 cutting hours.
6. **Drum speed:** hold the chain force at 52 kN and let power fall with speed. Full power at 55 rpm or below overloads the wrist (2 939 h).
7. **R10 is not proven.** KEMROC states 120 MPa on the EK 160 page and 80 MPa on its quarry page. If 80 is right, output at 100 MPa is zero.
8. **The second arm is a rake only.** It clears 0.54 to 0.98 m3/min against 0.5.
9. **Mass:** cutting arm 9 534 kg against 9 700, 258 kg more than params holds. Brace arm 2 658 kg against 3 200.

## 2. Cutting arm
### Geometry
| Item | Value |
|---|---|
| Shoulder pin | x 1.90, z 3.00 m, bosses 0.62 m apart |
| Boom, stick, wrist to drum centre | 2.65, 1.15, 2.025 m |
| Boom; stick (S690QL) | 600 x 800 mm, flange 24, web 18; 580 x 740 mm, flange 25, web 16 |
| Hitch | Bolted box 500 x 500 x 22 mm, no quick coupler |
| Walking pose | Drum at x 4.20, z 2.80 m, carried above the frame; cutter centre of gravity at 4.13, 3.55 m |

Smallest gaps: frame 0.13 m, front legs 0.80 m, cab 0.15 m, ground 0.08 m. **Low cuts are narrow:** the drum centre reaches 0.81 m to each side at floor level, 2.44 m at 1.0 m height and 2.76 m at 2.0 m, so stations are 2.2 m apart.

### Cylinders (for package B)
| Cylinder | No. | Bore/rod mm | Stroke m | Pin centres m | Bar at M1, push/pull | Bar at M2, push/pull | kg each |
|---|---|---|---|---|---|---|---|
| Lift | 2 | 200/140 | 1.056 | 1.626-2.682 | 194 / 132 | 260 / 247 | 378 |
| Stick | 2 | 180/125 | 1.117 | 2.216-3.334 | 58 / 191 | 97 / 269 | 311 |
| Tilt | 1 | 220/140 | 0.518 | 1.200-1.718 | 73 / 167 | 118 / 244 | 285 |

- **Speed while cutting:** 130 l/min gives 110 mm/s of downward feed. The feed is capped at 20 mm/s, so the supply is ample except at one pose near the toe that needs 140 l/min.
- **Raising from toe to crest** takes 134 l: 62 s with the cutter running, 20 s at 400 l/min with it stopped. Stop the cutter to raise. A holding valve is flanged to every port.

### Feed-force limiter (`limiter.py`)
The model is the arm on its oil and steel springs, with the body on its legs, in every pose and five feed directions. The drum starts at rated push (52 kN), then meets a 200 MPa inclusion, or breaks into a void of 5 to 200 mm and strikes the far side. The feed stops 85 ms after the push passes 75 kN. Figures are kN, chain force included; the limit is M2 = 141 kN.

| Case | Behind the hitch | On the picks |
|---|---|---|
| **Inclusion / void, 20 mm/s, stop in 85 ms** | **129 / 111** | 130 / 184 |
| Same, 35 mm/s | 147 / 172 | 149 / 193 |
| Same, 110 mm/s | 302 / 278 | 311 / 267 |
| Inclusion, 20 mm/s, stop in 211 ms | 166 | 168 |
| Inclusion, stop fails, fixed reliefs only, 20 / 110 mm/s | 172 / 289 | 172 / 289 |
| Free arm driven into rock at 20 / 340 mm/s | 114 / 381 | 114 / 361 |

At 20 mm/s, a 20 % slower stop, a 20 % faster feed, legs twice as stiff or a 70 kN push give 133 to 136 kN.

**What the limiter must be:**
1. **Speed cap of 20 mm/s** while the chain turns, and always within 0.25 m of uncut rock. A second controller checks speed from the joint encoders. This does most of the work.
2. **Two-axis load pins at the hitch**, wired to the safety controller, that stop the feed within 85 ms. Cylinder pressure is not enough: in some poses the push runs through the joints and no cylinder feels it.
3. **Fixed port reliefs** as a backup (next heading). They act without electronics, but an inertia peak can pass 216 kN.
4. **Metered feed and holding valves**, so the arm cannot run away into a void.

The picks can see 184 kN for a few milliseconds, above M2. The cutter's own inertia takes the difference. KEMROC must confirm that the EK 160 accepts it. Slew motion is not modelled.

### Fixed arm reliefs and the 216 kN fault load (CR-D6, `cr_d6.py`)
| Relief setting, bar: push lift/stick/tilt; pull lift/stick/tilt | Into rock, kN | Pulling back, kN | Force left for cutting (needs 73), kN |
|---|---|---|---|
| M1 pressures: 205/61/77; 139/201/175 | **414** | 514 | 95 |
| **Chosen: 130/58/130; 122/99/51** | **216** | 470 | 88 |
| 216 in every direction: 113/143/25; 56/98/79 | 216 | 217 | 42: cannot cut at full power |

Figures are static, with 5 % relief spread. In a stall the arm now gives way instead of holding M2. Only holding the arm up needs 75/47/34 bar. The chosen settings need the **underside of the drum to move towards the machine**; the other way leaves 22 kN. KEMROC must confirm the rotation.

**At 216 kN, as a rare fault:**
- **Arm:** boom 56 MPa and stick 46 MPa against 180, because the reliefs open before the joints are heavily loaded.
- **Torso mounts:** shoulder pin 956 kN per side and lift base 429 kN, below the M2 loads already given to A (1 473 and 818).
- **Machine:** it does not tip (factor 1.29 or more) and does not slide from the push alone (1.15). With the slew also pushing 66 kN sideways, it slides in 4 % of the cases, from about 192 kN. The slide is no faster than the drum: 9 mm in 85 ms at 110 mm/s, or 165 mm if the operator needs 1.5 s.
- **Pulling back at up to 470 kN:** mounts stay below M2 loads and the machine does not tip (1.38), but it can slide (0.65). Lock out powered retraction while the load pins read a load.

### Strength
Loads are M1 = 91.7 kN and M2 = 141.4 kN at the drum centre, in any direction, plus dead load with 15 % growth. At M2 the boom foot sees 89 MPa, the stick 71 and the hitch 48, against 180 (62, 50 and 31 at M1). Pins are 160 (shoulder), 140 (elbow), 130 (wrist), 110 (lift), 100 (stick) and 120 mm (tilt); bearing pressure is 74 MPa at most (limit 100).

**Lugs and pin bosses, hand calculation (`lugs_welds.py`), at M2, limit 180 MPa**

| Detail | Load kN | Highest stress MPa | Fatigue h, assumed spectrum | Pick scatter +20 % | Worst direction always |
|---|---|---|---|---|---|
| Stick tail, box behind the elbow | 708 | 92 | 14 778 | 5 955 | 7 092 |
| Stick tail lug, each cylinder | 354 | 50 (weld) | 8 002 | 3 415 | 3 947 |
| Lift lug on boom, each | 818 | 45 | 6 683 | **2 974** | **2 116** |
| Shoulder boss, each side | 1 473 | 41 | 135 022 | 42 359 | 3 188 |
| Elbow boss, each side | 915 | 48 | 26 991 | 10 312 | **1 608** |
| Wrist boss, each side | 694 | 58 | 6 582 | **2 770** | **787** |

Bold is below 3 000 h. My first sizes for the stick tail (915 h) and the lift lug (1 002 h) failed on the assumed spectrum. I thickened both, and the shoulder and elbow bosses. That adds 258 kg.

### Fatigue (EN 1993-1-9 curve, class 71, partial factor 1.35, over 3 000 cutting hours)
| Plate boxes | Boom h | Stick h |
|---|---|---|
| Base spectrum | 22 277 | 17 845 |
| Pick force scatter +20 % | 8 705 | 6 921 |
| Side force share 0.5 instead of 0.2 | 4 076 | 3 925 |
| **Worst pose and direction all the time, class 80** | **1 466** | **3 785** |

The spectrum has 25 picks engaged with chi-square scatter (20 % of the mean), 40 cut cycles and 5 stalls an hour, averaged over the working area.

**Slow force swing (package D's case, with 2nd and 3rd drum harmonics), weakest detail:** +/-25 % gives 4 147 h at 65 rpm. +/-50 % gives 424 h at 65 rpm, 1 662 at 55 and 3 180 at 45. The third harmonic at 65 rpm (3.25 Hz) meets the arm's 3.2 Hz mode.

**Local fix (boom, first 0.7 m from the shoulder; stick tail and lug welds).** Use full-penetration welds, grind or TIG-dress the toes, and keep brackets off the flanges. Toe treatment raises the class by 1.3 (IIW guidance, from general knowledge, TO VERIFY). The worst-case life of the boom weld becomes 4 677 h. It costs a few shop days.

**Inspection.** A 2 mm crack at the boom weld needs 1 761 h to go through the plate in the worst case, and 14 245 h on the assumed spectrum. One third of the worst case is 587 h. So:
- Magnetic-particle inspection of the boom foot, stick tail and all lugs at 250 h, then **every 500 cutting hours** (about 100 shifts).
- Pull the wrist and lift pins at the same stops and check the bores, because they have the shortest worst-case lives.
- If the trial confirms the assumed loads, extend to 1 500 h. If the swing exceeds 25 %, inspect every 100 h or cut at 45 rpm.

### Loads on the torso (for package A), kN
| Load | M1 | M2 |
|---|---|---|
| Shoulder pin, each side | 1 036 (964 forward, 381 down) | 1 473 (1 359 forward, 567 down) |
| Shoulder, sideways | 92 | 141 |
| Lift cylinder base, each; x 2.44, z 2.41, y +/-0.44 m | 613 | 818 |

### Whole machine (`stability_check.py`)
| Check | Limit | Final params, 75.7 t | With the added mass |
|---|---|---|---|
| R13 tipping / sliding, any direction | 1.5 / 1.3 | 3.04 / 1.519 | 3.05 / 1.524 |
| R14 tipping / sliding, any direction | 1.1 / 1.0 | 1.97 / 1.079 | 1.98 / 1.084 |
| **R29 tipping, any one leg lost at R13 load** | 1.0 | **2.12** | **2.12** |
| R03 margin, 25 deg | 0.30 m | 1.98 m | 1.97 m |
| R09 margin after losing a leg, 25 deg | 0 | 0.311 m | 0.301 m |

Ten points were run: the eight in params plus the outer strip at x 6.2 m, top and toe. A stall in the same moment as a lost leg gives 1.37 tipping and 0.99 sliding, so the machine could slide slightly. No requirement covers that pair.

## 3. Cutting
### Output, t/h
| UCS | Target | Cutting only | **Including raising and moving** | Low / high | Shift average | If the limit is 80 MPa, cutting only |
|---|---|---|---|---|---|---|
| 50 MPa | 30 | 33.2 - 39.6 | **27.1 - 31.3** | **Misses** / meets | 20.3 - 23.5 | 31.9 - 39.6 |
| 75 MPa | 20 | 21.3 - 31.1 | **18.6 - 25.8** | **Misses** / meets | 14.0 - 19.3 | 10.9 - 19.9 |
| 100 MPa | 10 | 10.8 - 17.7 | **10.1 - 15.8** | Meets by 1 % / meets | 7.5 - 11.9 | **0** |

The 20 mm/s cap limits cutting to 39.6 t/h, down from 48.1 in the high 50 MPa case; nothing else is affected. Raising and moving takes 7 to 27 % of cutting time (the duty split allows 25). Taking three webs per station instead of two adds 0.5 t/h at most, so 50 and 75 MPa still miss.

### Drum speed and cutting hours (CR-D6), low - high
Chain force is held at 52 kN, so power is 104, 127 and 150 kW. Target per shift: 180 / 120 / 60 t, which is 30 / 20 / 10 t/h over 6 h of cutting and moving.

| rpm | UCS | t/h with moving | t per shift, no limit | t per shift, 3.6 h limit |
|---|---|---|---|---|
| 45 | 50 / 75 / 100 | 19.9-27.2 / 13.4-18.8 / 7.1-11.3 | 119-163 / 80-113 / 43-68 | 83-120 / 53-78 / 27-44 |
| 55 | 50 / 75 / 100 | 23.6-31.3 / 16.1-22.4 / 8.6-13.6 | 142-188 / 96-134 / 52-82 | 101-143 / 65-95 / 33-54 |
| 65 | 50 / 75 / 100 | 27.1-31.3 / 18.6-25.8 / 10.1-15.8 | 163-188 / 112-155 / 60-95 | 119-143 / 77-112 / 39-64 |

- **With the 3.6 h limit,** only 100 MPa at 65 rpm meets the target, and only at the high estimate. If the target counts cutting time alone (4.8 h: 144 / 96 / 48 t), the low estimates still all miss; the high ones at 65 rpm give 143 / 112 / 64.
- **D's 3.6 h assumes the best speed for each bench.** If that is 45 rpm, output falls to 83-120 / 53-78 / 27-44 t.
- **More force at low speed?** Sliding (R13) allows 64 kN of chain force, so 55 rpm could run at 150 kW and match 65 rpm. The wrist boss then lasts 2 939 h, just under 3 000, and the +/-50 % case is worse.

### Effect of 20 % changes, low estimate, cutting only, t/h at 50 / 75 / 100 MPa
| Change | -20 % | +20 % |
|---|---|---|
| UCS | 41.5 / 27.6 / 18.7 | **27.6 / 14.3 / 5.5** |
| Pick tip angle | 49.5 / 31.7 / 16.1 | **22.8 / 14.6 / 7.4** |
| Transfer ratio, or pick spacing to depth | **26.5 / 17.0 / 8.6** | 39.8 / 25.5 / 12.9 |

Bold means below target even before moving time. The 39.6 t/h feed cap is not applied here.

### Picks
Expected use is 3 / 4.5 / 6 picks per 100 m3 at 50 / 75 / 100 MPa, or GBP 0.24 / 0.36 / 0.48 per tonne at an estimated GBP 20 per pick. Abrasive rock could raise this to GBP 2.40, or GBP 12 at 100 MPa. Maker data end at 70 MPa, so the last figure is extrapolated.

### Pattern for a 6 m face
1. Stand with the drum centre at x 5.6 m. Cut three vertical strips at y = 0 and 0.72 m to each side, **always from the crest down**, 0.3 m deep.
2. Repeat at 5.9 m, for 0.6 m of advance and 20 t per station. Walk 2.2 m sideways and repeat along the face. The machine is 8.4 m wide over the knees and cannot enter its own slot, so the face is cut in full-width slices.

Per 100 t, cutting takes 152-181 / 193-282 / 339-557 min at 50 / 75 / 100 MPa, plus 40 min of raising and moving. An 18 m wide face advances 0.59-0.70 / 0.38-0.55 / 0.19-0.32 m per shift of 4.8 cutting hours.

**Rules.** No strip may be cut deeper than the strip above it, so the face is never undercut. The drum centre goes down to z 0.425 m to leave a flush floor; stopping at 0.5 m leaves a 75 mm step under the front feet. No person stands in front of the machine. Separate plant loads the bulk spoil.

## 4. Dust, hoses and rockfall
- **Dust:** four full-cone nozzles at the drums, 0.8 l/min each at 5-6 bar, open only while the chain is loaded. NIOSH found that more drum water cuts dust by 40 to 50 %, and that more than 100 psi (7 bar) can raise exposure. This uses 691 l of the 700 l tank per shift, or 0.5 % of the rock mass at 50 MPa; one refill (D-12) doubles it. The result is unproven until the trial.
- **Hoses:** DN38 pressure (5.1 m/s), DN51 return (2.9 m/s), case drain and water run on top of the boom, with loops at the elbow and wrist (class and bend radius TO VERIFY).
- **Rockfall:** 120 kg of bolted 12 mm S690 covers protect the lift rods, tilt cylinder, hoses and hitch. One panel absorbs about 11.9 kJ: a 400 kg block falling 3 m.

## 5. Brace and rake arm
| Item | Value |
|---|---|
| Swing post on the torso | x 2.10, y -1.15 m, boom foot at z 2.70 m; bearings 0.60 m apart |
| Boom, stick, blade | 3.20 m (400 x 500 x 10 mm), 3.00 m (340 x 420 mm, 10/8 mm), 1.80 x 0.65 m |
| Design force | 45 kN in the arm plane, 15 kN sideways; raking needs 8 kN |
| Lift 2 x 125/80, stroke 0.56; stick 160/100, 0.79; blade 100/70, 0.45; swing 125/80, 0.40 m | 189; 215; 243; 251 bar |
| Load on the torso | 312 kNm; 521 kN horizontal at each bearing |

The blade reaches the ground in front of both front feet, from y -3.4 to +3.4 m. Gaps are 0.12 m or more. The left side needs 40 deg of torso slew, so raking and cutting cannot happen together.

**Bracing is worth nothing.** With the blade on the ground at x 5.0, y -2.3 m and credited as a support, tipping stays at 1.97 and stall sliding goes from 1.081 to 1.075. The blade lands inside the outline of the feet. Do not lean on it while cutting.

## 6. Requirement results
| Requirement | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R10 cut 50-100 MPa | Maker figures conflict | Trial | - | **Not proven** |
| R11 output with moving time, low estimate | 27.1 / 18.6 / 10.1 t/h | 30 / 20 / 10 | -10 / -7 / +1 % | **Misses at 50 and 75 MPa** |
| R12 height 0.5 to 6.0 m | All eight points | All | 0.13 m to frame | Pass |
| R13, R14, R29, R09 | Whole-machine table, section 2 | - | Stall sliding 0.079 is the thinnest | Pass |
| R20 raking | 0.54 - 0.98 m3/min | 0.5 | 8 % at the low estimate | Pass, thin |
| Load behind the hitch, limiter acting | 129 kN | 141 kN | 9 % | Pass at 20 mm/s only |
| Fixed reliefs alone, static | 216 kN into rock, 470 pulling back | 216 kN | 0 | **Pass into rock, fails pulling back** |
| Stress at M2 (brace arm) | 92 (154) MPa | 180 | 49 % (14 %) | Pass |
| Cylinder pressure | 269 bar | 320 | 16 % | Pass |
| Fatigue, weakest detail | 6 582 h | 3 000 h | 2.2 times | Pass up to 25 % swing; **fails at 50 %** (424 h) |
| Mass: cutter, hitch, stick, boom, brace | 3 650, 340, 2 300, 3 244, 2 658 kg | 3 650, 350, 2 300, 3 400, 3 200 | 0, 10, 0, 156, 542 | Pass |

**Loads 20 % higher:** M2 stress is at most 110 MPa. Stick cylinder pressure is at most 323 bar: just over the 320 design figure and below the 350 relief. With 20 % more pick scatter, the wrist boss and lift lug fall just below 3 000 h.

## 7. Failure cases
| Failure | Effect | Answer |
|---|---|---|
| Hose burst on a lift cylinder | Arm would drop | Holding valve on the port |
| Feed stop fails on an inclusion | 172 kN behind the hitch at 20 mm/s: above M2, no tipping | Two independent stops (load pin, speed check), then fixed reliefs |
| Arm stuck in the face | Machine cannot retreat | Manual lowering valves reachable from outside (B) |

## 8. Assumptions
25 picks engaged; damping 8 %; chip time 10 ms; side force share 0.2; 40 cut cycles and 5 stalls an hour; pin allowables of 100 MPa bearing and 150 MPa shear; 35 deg spoil slope, blade fill of 50 to 75 % and a rake cycle of 25 to 30 s; blade, link and swing post masses.

## 9. TO VERIFY
- UCS limit of the EK 160 (trial), its hitch bolt pattern and the fit of its chain picks to hard limestone.
- Fatigue classes and the weld-toe factor against the purchased standards. Shear and torsion fatigue are not calculated; finite element analysis has not been done. Lug and boss stresses use a factor of 3 at the hole edge.
- Limiter: horizontal leg stiffness (5 MN/m per leg, assumed), 200 MPa inclusion strength, and the 85 ms on the arm valves.
- Drum rotation; relief spread of 5 %; how much the cutting force swings.
- KEMROC's limit for a short 184 kN push on the picks.
- Closed length of the lift cylinder: 1.596 m needed, 1.626 m available.
- Side force share, load scatter and pick use (trial); Cerchar index of the client's rock.

## 10. Change requests
- **CR-C3a (B, E):** 20 mm/s feed cap near rock, two-axis load pins, stop within 85 ms, no powered retraction under load.
- **CR-C6 (lead, client):** state the output target as a cutting-only rate, or accept 27.1 / 18.6 / 10.1 t/h as the low estimate with moving time.
- **CR-C7 (lead):** boom assembly 3 244 kg and stick assembly 2 300 kg in params.
- **CR-C8 (B, D, lead):** the relief settings in section 2 replace the M1 pressures; D rechecks EX4 for pulling back (470 kN).

Run in this order (each under 60 s): `calc.py`, `lugs_welds.py`, `limiter.py`, `cr_d6.py relief`, `cr_d6.py speed`, `brace.py`, `production.py`, `stability_check.py mine1|mine2|lost|brace|nobrace|walk [new]`.
