# Package D: cockpit and safety
Params P2-1.0 with client decision D-31 (operator stays inside while walking). Cab loads at the 76.5 t ceiling, **roll-over at 80 t**. Run every other `*.py` first (each 1-70 s; `roll_frame_fe.py` takes 1-5 min a case, `frame_study.py` about 15 min a frame), then `calc.py` (1 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer, assessor or approved body.**

## 1. Decisions
- **An outer roll frame protects the operator on the level and up to 10 deg.** Without it the cab was hit in 144 of 192 simulated rolls, by up to 2 057 kJ; its own frame can absorb 422.
- **I recommend 4.2 t. The lightest that strictly passes my test is 5.3 t. The 3.1 t frame does not pass,** and 2.1 t is no protection. The lead must choose (section 2).
- **Still unprotected: a fall over a bench edge, rolling down a slope steeper than 10 deg, and hard knocks inside the cab.** Distance from the edge remains the main protection.
- **Nobody aboard while walking until** SF02b, SF04 and SF12 are proven, the frame has passed its break and roll tests, and a leg has been lost in an uncrewed test. After that: crew up to 10 deg, radio above.
- **Dust in the cab is now OPEN,** not a pass, until measured. To meet 100 ug/m3 over a shift the cab needs a protection factor of 36 with drum sprays and 60 without. My old figure of 27 ug/m3 needed 370 and is withdrawn.
- **Lean, slope and gait-fault trips now reach PL e, and the wind stop PL d, on paper (E).** The rig must prove them.
- **New hazards added:** the machine's own arm, and unexploded charges in the face.
- **Seven legs on 25 deg: the machine stays put by calculation. Its recovery is not demonstrated.**
- **People:** a fenced zone with trapped keys and a radio stop is enough for the trial area. It is **not** enough for normal quarry work.
- **The cab meets ISO 3471 and FOPS level II loads by calculation,** now with 32 % in hand lengthways (was 4), at 2 507 kg against the new 2 600.

## 2. Protective structure (R17) and roll-over
Frame: RHS 200 x **150** x 12.5 in S355NH (was 200 x 120), four posts, two rings and a 10 mm roof plate. Hinges are now taken at the full 1.55 m, the low side.

| Load, in order | Required | Hand calculation | Finite element | Same, 10 mm wall |
|---|---|---|---|---|
| Lateral force | 765 kN | 995 kN | 1 209 kN | 1 023 kN |
| Lateral energy | 155 kJ | met at 164 mm | met at 147 mm | 174 mm |
| Vertical | 1 500 kN | 11 538 kN squash | held | held |
| Longitudinal | 612 kN | **809 kN, 32 % spare** | held at 14 mm | held at 17 mm |

- **Operator space.** A post reaches the protected volume at 362 mm of roof movement; most of that volume's size is assumed. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available.
- **Mounts.** 997 kN pull and 363 kN shear per corner; four M30 class 10.9 bolts are used to 0.84. **The stronger cab passes more load to the slew ring,** which review B already finds short at 1 054 kN (CR-D17).

### Roll-over: the outer frame (D-31)
**What starts a roll.** I let every likely set of legs vanish at once, on 0, 10 and 25 deg (312 runs). The machine dropped on its belly, tilted 23 deg at most and never touched the cab. Tipping it needs 1 711 kJ on the level and 1 216 on 10 deg; walking holds 2.5 kJ. **So up to 10 deg only failing ground starts a roll.** The seat still sees up to 19 g in that drop.

**Shape.** Two hoops of S690 tube on the hip frame, at x -1.16 and -4.54, with tips 4.2 m out and 5.9 m up, and two front pads at x 1.30. It is 8.4 m wide; the machine is already 8.34 m over its knees, so walking and benches lose nothing. For transport the outer arms bolt off, leaving 2.4 m width; heaviest piece about 0.8 t (A).
- **Narrower** (3.0-3.6 m half width): cab mostly clear, but the machine ends upside down on 10 deg. **Folding:** no width gained, and the hinges would carry the full force. **One hoop only, 3 t:** cab hit in 24 of 144 runs, up to 263 kJ.
- **Legs, hip frame and boom act as roll stops.** The boom matters: with no boom force the cab is hit in 22 of 48 runs, up to 519 kJ (4.2 t).
- **Clearances:** hip cylinders 0.07 m, cab at 40 deg slew 0.12, rear door leaf 0.13, walkways 0.25, ladders 0.40, boom over 1.2. Tight: accumulators 0.02, cooler 0.03, way from step to walkway 0.04.

| Frame, 80 t machine | 2.1 t | 3.1 t | **4.2 t** | 5.3 t |
|---|---|---|---|---|
| Cab touched, of 288 runs (0 and 10 deg, all directions) | 98 | 23 | **2** | 0 |
| Largest energy into the cab | 1 015 kJ | 219 | **under 1** | 0 |
| Same with pads 30 % weaker | 126; 1 420 kJ | 75; 640 | **26; 198** | 1; under 1 |
| Boom at a quarter strength, of 48 | not run | 13; 245 kJ | **5; 42** | 0 |
| Sideways rolls that stop on the side, of 120 | 95 | 102 | **110** | 113 |
| Largest pad crush | 3.8 m | 2.8 | **2.5** | 2.2 |
| Force into the hip frame, all pads | 1.3 MN | 2.8 | **4.2** | 5.6 |
| Lost-leg margin on 25 deg / centre of mass height | 0.17 m / 2.25 | 0.19 / 2.28 | **0.20 / 2.31** | 0.21 / 2.35 |
| Tube area from the side | 9.5 m2 | 11.2 | **13.0** | 14.1 |

**My test:** the cab is not touched in any run, starting at up to 0.3 rad/s, legs holding or giving way. Only 5.3 t passes strictly; 4.2 t misses by two grazes. If mass forces 3.1 t, the cab's own frame becomes the second barrier, and that is a weaker promise. At 3.1 t, S960 steel gives 22-29 % more energy (at 30 % the touches fall from 23 to 3), but it tears sooner; the break test may allow it.

**How sure.** Beam model, large bending. Finer mesh lowers energy by 14-19 %, larger bow by 29 % in one case; I use 0.8 of the force, and "30 % weaker" covers the rest. Past about 1 m of crush the steel strain passes 0.2, so tearing decides, and **only a test can show that.** Wall folding, welds and rock shape are not modelled. Friction 0.4-1.0, weak knees and 83 t change nothing; slew -40 deg brings 14 of 48 hits, so **crew walk only with the torso locked at 0.**

**Forces for package A,** at each of four feet (1.25 for strong steel): 2 670 kN up or down, 2 190 kN sideways. **Seat:** worst 16 g for 10 ms, 11 g for 50 ms. Four-point belt and anchors for 25 kN in total, side head support. The person may still be hurt.

**Steeper slopes, crew:** the 4.2 t frame keeps the cab clear on 15 deg (0 of 48), but half the sideways rolls go on. To stop them needs pads 5 m out, about 6.3 t. On 25 deg: 5 m out and 7 m up, about 12 t, 10 m wide. Cost about 0.13 and 0.23 M plus tests (scaled estimates). **I advise against both; use the radio.**

**What stays unprotected:** a fall over a bench (6 m is 4.5 MJ), rolling on down a long slope over 10 deg, a sharp rock coming between the pads, neck and head injury, fire or burial after the roll.

**Crew rules**
- Ground up to 10 deg (E stops at a reading of 9.5), torso locked at 0, arm in walking pose, belt on, doors shut, wind under 20 m/s.
- **Set-back from a crest:** nearest foot 10 m for benches up to 6 m, 15 m up to 13.5 m, **16 m up to 15 m.** The pads make the machine 0.9 m longer on its side, so 15 m is no longer quite enough for the highest bench. It assumes an 80 deg face breaking back at 50 deg; the geotechnical engineer may only increase it.
- Written release of each route, crack and water check every shift and after rain. Movement or a new crack: everybody off. A spotter and surveyed marks keep the line; position sensors only warn.
- Radio with nobody aboard: over 10 deg, inside the set-back, trials, recovery.
- After any roll or frame strike the frame is scrapped.

**Tests before crew:** 1. Break two frames: push side, 45 deg down and upside down to 0.9 m; pass at the calculated force or more, no torn tube, no foot loose. 2. Uncrewed rolls of a full-mass dummy on the level and 10 deg, sideways, diagonal and over the rear; pass if the cab is untouched and dummy loads are acceptable to a specialist. 3. One leg let go, uncrewed, on 0 and 10 deg. Cost: frame 85 k, tests 1-2 M (estimates).

**Cab frame case.** ISO 3471 excludes excavators; ISO 12117-2 stops at 50 t and would give 402 kN and 165 kJ (not read, TO VERIFY). Apply the higher of both.

## 3. Lean limit and required levels
**Lean limit.** Trip 21 deg, uphill shift 0.20 m, trip at 0.16. With both sensors wrong at once and one leg lost, the worst hip reaches 305 bar (E) or 301 (mine). Reliefs open at 332 or more. 0.15 m of margin is left (E).

An assessor must confirm every line below.

| Question | Graph | Level needed | Reached by numbers | Status |
|---|---|---|---|---|
| **1. Gait computer lowers several legs (SF02b)** | S2 F2 P2 | **e** | 8.3e-8 (E) | Paper only; rig test |
| **2. Load holding (SF02):** each leg | S2 F2 P2 | e | 3.6e-8 (E), 6.1e-8 (B) | Pass |
| any one of eight legs | S2 F2 P1 | d | 2.9e-7 to 4.9e-7 | Pass |
| two neighbours together | S2 F2 P2 | e | about 1e-8 (A) | Pass if shared causes stay under 20 % |
| **3. One feed spool jams while moving (EX6a)** | S2 F2 P1 | **d** | 2.3e-7 | Pass |
| Force limiter (EX4); speed trip and check before a cut (EX6) | S2 F2 P2 | e | 4.1e-8; up to 6.5e-8 | Pass |
| **4. 280 bar reach limit (SF19)** | S2 F2 P2, one lower | **d** | 5.6e-7 | Pass |
| **5. Wind limit (SF20), crew aboard** | S2 F2 P1 | **d** (c uncrewed) | 4.5e-7 (E) | Pass; sensor life assumed |
| One leg loses sideways hold (SF02a) | S2 F2 P1 | d | 3.7e-8 | Pass |
| **6. Lean (SF04), slope (SF12), 10 deg crew limit (SF23)** | S2 F2 P2 | **e** | 4.4, 8.3, 8.9e-8 (E) | Paper only; falls to d if common cause is 5 % |
| Radio only with an empty cab (EX7) | S2 F1 P2 | d | 2.7e-7 (E) | Pass |
| Uphill shift (SF04a); belt and doors (SF07) | S2 F2 P2, one lower | d | 6.3e-7 (shift) | Pass |
| **7. Own arm on legs or frame (SF21)** | S2 F2 P1 | **d** | 2.5e-7 (E) | Pass |

**1. Several legs lowered by one fault.** Package E's trip now runs in both safety sets on their own angles and loads. I accept its count of one leg, SF23 at 9.5 deg and EX7 at PL d, subject to the assessor and the rig.

**2. Per leg or per machine? Both.** The machine is designed to stand without any one leg (0.35 m left at the trip), but not without two neighbours (-0.74 m). So "any one leg" may be PL d per machine, and "two neighbours" must be PL e. **This holds only if package G's leg is shown to carry the load,** and with the reach limit SF19.

**3. Jammed feed spool.** If the check misses it, the caps hold 25 mm/s and the PL e force limiter 130 kN (E); the lightest machine slides from 145 kN and tips from about 264. The second supply shut-off is needed for the limiter, not for the jam.

**4. Reach limit.** Lowered one level (S-D29), like shift and belt, because it matters only if another protected failure also happens. With a lost leg that is about 5e-10 per hour. Planned footholds stay below 243 bar anyway.

**5. Wind.** Two sensors of different type on different mounts, read as a 3 s gust; losing one stops work. **For E, the frame adds 19.5 m2 of drag area (area x drag factor) at 4.7 m height,** more than its 8 m2 allowance: 4.8 kN at 20 m/s, 29 mm of margin. Walking: warn at 16 m/s, stop at 20 and lock. Cutting: stop at 19 m/s with sharp picks, 13 at the change limit. Restart after 10 minutes below 80 %.

**7. Own arm.** I scanned all 6 216 arm positions the cylinder strokes allow. **None reaches the cab:** the boom passes 0.15 m beside it. So the end stops are safety parts. But at 40 deg of slew 24 % of positions touch a front leg, and up to 22 % the hip frame. **Package E prevents this at PL d:** slow at 0.5 m, stop at 0.2 m, arm locked while walking.

**Picks.** Lightest machine, limit 1.3 (R13): sliding factor 1.47 at a push/chain force ratio of 1.0, **1.37 at 1.2,** 1.29 at 1.35, 1.22 at 1.5. Change the set at 1.2; cutting stops at 1.3. Wear length from KEMROC (TO VERIFY).

**A leg lost suddenly, 485 kN: not shown.** Review B finds yield in the coxa deck, yaw bracket and bulkhead, and the ankle neck at 95 %. Package G is redesigning the leg, so I give the old 180 MPa design no credit: leg failure (F07) goes back to 180. In the hydraulics, gait poses hold; the worst reach does not, so the reach limit is essential.

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up. Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release.
- **Glazing.** Polycarbonate with an ISO 10262 level II front guard.

| Share visible, walking | Operator alone | With 19 cameras |
|---|---|---|
| Ground on the 12 m circle, roll frame fitted | 46 % | 100 % at 1.0 m height |
| Ground 1 m from the machine | 26 % | 100 %; 97 % with one camera lost |
| Right-hand / left-hand feet | 0 % / 8-38 % | 93-97 % / 94-99 % |
| 6 m cut: lower rear / upper edge of drum | 100 % / 0 % | 100 % / 47 % |
| 0.5 m cut: lower rear / upper edge | 0 % / 0 % | 27 % / 67 % |

![Visibility, before the roll frame](visibility.png)

The widest blind strip is 5.0-7.3 m with the roll frame (was 4.5-5.9) against HSE's 0.2 m target, so cameras are essential. E's drum position display must cover the hidden cut edges.

## 5. Health (R16 cab, R18)
| Item | Result | Limit | Status |
|---|---|---|---|
| Daily noise, cutter 118-124 dB(A) sound power (A) | 74-79 dB(A) | 80 | Pass if assumptions hold |
| Silica in cab, dusty case with drum sprays, 8 h average | 36 to 202 ug/m3 | 100 | **Open until measured** |
| Vibration A(8) | held at 0.5 m/s2 or less | 0.5 | **Pass by restriction** |
| Cooling (R16 cab) / 24 V supply | 2.8 / 5.3 kW | 4.5 / 6 kW | Pass |

**Vibration.** The machine rocks at about 1.4-3.5 Hz, and the drum turns at 1.08 Hz with harmonics in that band. If the cutting force swings by 25 % (A), all 4.8 h of cutting are allowed. At 50 % it is 1.2 h at a fixed 65 rpm, or **3.6 h** at the best speed between 45 and 65 rpm. **Restriction:** a seat meter stops cutting at the daily dose: 0.56 m/s2 allows 4.8 h, 0.7 allows 3.1, 0.9 allows 1.9.

**Dust: what is really shown.** Dusty case: 50 mg/m3 outside at 20 % quartz (A), or 10 000 ug/m3 of silica.

| Cab protection factor | Seen in the field (NIOSH, S-D31) | Shift average with sprays |
|---|---|---|
| 17.8 | Poor drill cab | **202 ug/m3, fails** |
| 45 / 89 | Best dozer / best drill cab | 80 / 40 |
| over 100 | Cabs with three filters | under 36 |

- **Drum and filters:** full-cone sprays cut dust by 40 % or more (NIOSH); intake 95 %, recirculation 95 %, final H13; 100 m3/h fresh, 400 recirculated.
- **Pressure:** 139 Pa keeps out 15 m/s of wind. The boost gives 250 Pa for 21 m/s, above the 19 m/s cutting limit. Two door seals; leak test each month.
- **Monitoring:** a live dust monitor and two pressure sensors stop the cutter. The stop is at a running 8 h silica dose of 50 ug/m3. Weekly samples set the quartz share.

## 6. Escape, fire, rockfall, recovery, ice
**Escape (R19, R27).** The left door reaches the walkway only near slew 0, and the left ladder head is under the cab at positive slew. A **rear cab door** (0.6 x 1.3 m) is therefore the main route.

| Route | Open at slew | Base | +20 % | +50 % |
|---|---|---|---|---|
| **Rear door, left ladder** | -40 to 0 deg | 22-23 s | 27-28 | 33-34 |
| **Rear door, right ladder** | 0 to +40 deg | 23-24 | 28-29 | 35-37 |
| Roof hatch and descent line | all | 23 | 28 | 34 |
| Machine on its side: roof hatch, 0.6-1.7 m up | - | 23 | 28 | - |

- **Two separate ways out exist at every slew angle:** rear door and roof hatch. The rear door faces the engine, so the hatch is the way out of a fire there.
- **Limits.** From -30 to -40 deg the right ladder takes 30-31 s slowed, so it is only a second choice. Both ladders must drop by themselves: by hand takes 31 s slowed, which fails. A lamp shows which is open.

**Restriction:** no crew until timed drills at -40, 0 and +40 deg slew give 25 s or less. My step times are estimates.

**Fire.** A burst rail hose feeds 16-19 l; tank shut-off valves keep a broken tank line to about 20 l. Linear heat and optical detection releases agent automatically in the engine and valve bays; candidate Dafo Forrex, quantity from the maker.

**Rockfall (R24): pass with the face rule.** At the 6 m cut the cab is 4.38 m from the face: outside the cut zone but inside the 5.7 m catch width. Inspect each shift, cut from the top down, leave no undercut, and refuse loose slabs taller than 4.7 m.

**Recovery (R26).** Walking on seven legs at 25 deg fails (354 bar), and a second loss would tip it. **Standing still is safe by static calculation:** 1.74 m margin and 161 kN on the worst foot with seven feet down and sharing load, 1.64 m in a 30 m/s wind. If a neighbour fails too, 0.20 m and 341 kN remain. If a foot was in the air, only 0.39 m is left until it is put down, so that comes first.
- **Crew:** none on board. If someone is, stay belted until the display shows all legs locked, unless there is fire. Leave by the rear door and the open ladder, or the hatch line, in a harness. Walk uphill or sideways, never below. Slow steps take 33-36 s, so the 30 s escape is not shown on a slope.
- **Machine:** close the zone. Lower the raised foot with the hand pump. Fix an uphill rope (202 kN static; one winch study recorded 296 kN peaks, S-D26). Repair or swap the failed part in place, one leg at a time with trapped key and stands on levelled pads. Then walk off on eight legs, uncrewed.
- **Dragging is the last resort:** 793 kN up at friction 0.7. Below 0.47 the locked machine slides by itself: rope on first.
- **Status: a method, not a proven recovery.** Drill it on the trial slope before the first 25 deg walk.

**Ice and wet (R28).** The slope limit is 25 deg at friction 0.6, 21 at 0.5, 17 at 0.4 and 7 at 0.15. Do not cut below 0.55.

## 7. People and safety functions
**Decision on SF09.** For one prototype in a fixed trial area, a fence with trapped keys is a sufficient main measure, because it does not depend on detecting anyone. Taking the master key from the machine kills all motion and opens the gate. Each person takes a personnel key, and the master key stays trapped until all are back. The operator locks the gate from inside, last. A zone controller outside counts heads and holds a radio stop.

**Equipment:** Fortress Interlocks amGardpro or mGard gate locks and keys (maker claims PL e; outdoor rating TO VERIFY); Cattron Safe-E-Stop (SIL 3; IP67 or IP30 depending on the page). Fence beyond the measured throw distance; start at 50 m (A).

**Work outside a fence stays at 10 of 25 and is not permitted** until a proven detection system exists.

| PL | Functions (`safety_functions.csv`) |
|---|---|
| **e** | SF01 leg release; SF02 load holding; SF02b unplanned leg movement; SF03 landing proof; SF04 lean, SF12 slope and SF23 10 deg limit with crew; EX4 feed force; EX6 feed speed |
| **d** | SF02a yaw hold; SF04 and SF12 uncrewed; SF04a shift; SF05 start; SF06 emergency stop; SF07 operator belted; SF08 cutter stop; SF09 empty zone; SF10 slew; SF11 slip; SF13 arm holding; SF14 fire; SF15 dead-leg release; SF19 reach limit; SF20 wind; SF21 arm keep-out; EX1 maintenance key; EX2 exclusion key; EX3 radio stop; EX5 uncrewed mode; EX6a jammed spool in motion; EX7 empty cab |

## 8. Risk results and law
`fmea.csv` has 56 failure modes and `risk_register.csv` 53 hazards. Scores are my judgement and need a team review. **Still high (FMEA score of 1 000):** leg breaks 180, sudden leg loss 180, roll-over 160 until the frame is tested, frame tears 160, ground collapse 120, bench edge 100, slew ring 120, rock over 11.6 kJ 100.

**Unexploded charges.** The drum works 5 m in front of the cab, and the guard is not made for a blast. Rule: no cutting or raking in ground that was drilled or blasted until the explosives supervisor releases it in writing from the shot records. Misfires get a marked no-go zone. If anything is found: stop, withdraw, call the supervisor.

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even self-built. The research exclusion covers temporary laboratory use, not a quarry |
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units are listed and need an approved body without a designated standard. Annex I 3.4.3-3.4.4 ask for tests of each structure type. Parts built into our own machine: TO VERIFY |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| **Quarries Regs 1999/2024 regs 24-29** | **Explosives: written rules, specification and records (25); shotfirer duties (27); misfires: 5 or 30 min wait, cause, record (28)** |
| Same, regs 12-15, 18, 22, 30-34; PUWER; LOLER | User duties, faces, benches, rescue, permits, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677, Pressure Systems 2000/128 | Section 5 limits; accumulator examination (TO VERIFY) |

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R17 ROPS / FOPS | 147 mm / 35 mm; lengthways 809 kN | 362 / 210 mm; 612 kN | 59 / 83 / 32 % | Pass by calculation |
| **Roll frame, 4.2 t** | 2 grazes in 288 runs | 0 | - | **Just missed;** 5.3 t passes; tests needed |
| **R18 silica** | 36-202 ug/m3 | 100 | +64 to -102 % | **Open until measured** |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction; may cost cutting hours |
| R19 / R27 | 22-24 s; 27-29 slow | 30 s | 4-11 % slow | Pass by estimate, nearest open ladder; drill needed |
| EX4 / EX6 / EX6a feed safety | e / e / d by numbers | e / e / d | 35-77 % | Pass on paper, second supply valve fitted |
| SF02b, SF04, SF12, SF23 / SF20 | e / d on paper (E) | e / d | - | **Rig proof missing** |
| Lean trip, both sensor errors | 305 bar | 332 bar | 8 % | Pass |
| R13 sliding, worn picks | 1.37 at the change limit; 1.22 worn | 1.3 | 5 %; -6 % | Pass with the pick rule |
| R26 on 25 deg | stands; recovery is a method only | recovered | - | **Not demonstrated** |
| Cab mass | 2 507 kg | 2 600 | 4 % | Pass; params say 2 400 |

## 10. +/-20 % and money
ROPS (172 mm) and FOPS (39 mm) pass. Escape steps pass, but **+50 % fails** (33-37 s). Cab mass: 3 008 kg, **over budget**. Roll-frame pads 20 % weaker: 3 of 48 runs touch the cab, 78 kJ.

Better if money allows (GBP estimates): full remote cutting station 1-2 M, which also removes rockfall, dust and vibration risk; active seat 150-300 k; second camera set with radar 100-200 k; second fire system 80-150 k.

## 11. Change requests, assumptions, next step
CR-D16, D17, D19 and D20 stay open as issued. New:
- **CR-D21 (A):** four frame feet at x -1.16 and -4.54, y +/-1.10, z 2.13, for the forces in section 2. Tank front face to x -1.31 (height 3.28 keeps the volume), valve cover rear edge to -1.01, accumulators 0.03 m lower or inward.
- **CR-D22 (H, A):** boom and slew catcher as roll stops, 1.6 MN in total if they can.
- **CR-D23 (E):** 19.5 m2 drag area; torso-lock interlock at slew 0 for crewed walking. This answers CR-E25.
- **CR-D24 (lead):** frame mass 4 181 kg at (-2.36, 0, 4.82); set-back 16 m for benches over 13.5 m. **At 80 t without ballast the lost-leg margin on 25 deg is 0.20 m, and one foot takes 385 kN against E's agreed 373.** Without frame and ballast it is 0.15 m.

**Assumed (main ones):** protected-volume size, hard flat ground, pads that keep their mean force, cutter noise and dust, force swing, step times, shared-cause share, failure rates, wind shape factor. **TO VERIFY first:** ISO 13849-1, 12117-2, 3164; cutter force spectrum; key-lock ratings.

**Next step:** the lead chooses the frame mass. Then a chartered engineer checks section 2 and an assessor section 3 before anything is built. Build a plywood cab for drills.
