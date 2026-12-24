# Package D: cockpit and safety
Params P2-1.0 with client decision D-31 (operator stays inside while walking). Cab loads at the 76.5 t ceiling, **roll-over at 78 and 80 t**. Run every other `*.py` first (each 1-70 s; `roll_frame_fe.py` takes 1-5 min a case, `frame_study.py` about 15 min a frame), then `calc.py` (1 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer or approved body.**

## 1. Decisions
- **An outer roll frame protects the operator on the level and up to 10 deg.** Without it the cab was hit in 144 of 192 simulated rolls, by up to 2 057 kJ; its own frame can absorb 349.
- **My earlier recommendation is withdrawn.** It leaned on a boom that package H shows cannot hold. With H's real resistance both the 5.3 t S690 and the 4.2 t S960 frame let the cab be hit. **A new shape in S960 at 5.3 t passes with no help from the arm** (section 2).
- **Still unprotected: a fall over a bench edge, rolling down a slope steeper than 10 deg, and hard knocks inside the cab.** Distance from the edge remains the main protection.
- **Nobody aboard while walking until** SF02b, SF04 and SF12 are proven, the frame has passed its break and roll tests, and a leg has been lost in an uncrewed test. After that: crew up to 10 deg, radio above.
- **Dust in the cab is now OPEN,** not a pass, until measured. To meet 100 ug/m3 over a shift the cab needs a protection factor of 36 with drum sprays and 60 without. My old figure of 27 ug/m3 needed 370 and is withdrawn.
- **Lean, slope and gait-fault trips now reach PL e, and the wind stop PL d, on paper (E).** The rig must prove them.
- **People:** a fenced zone with trapped keys and a radio stop is enough for the trial area. It is **not** enough for normal quarry work.
- **The cab meets ISO 3471 and FOPS level II loads by calculation,** with 9 % in hand lengthways at 10 mm wall, about 2 304 kg (2 507 at 12.5 mm).

## 2. Protective structure (R17) and roll-over
Frame: RHS 200 x **150** x 12.5 in S355NH (was 200 x 120), four posts, two rings and a 10 mm roof plate. Hinges are now taken at the full 1.55 m, the low side.

| Load, in order | Required | Hand calculation | Finite element | Same, 10 mm wall |
|---|---|---|---|---|
| Lateral force | 765 kN | 995 kN | 1 209 kN | 1 023 kN |
| Lateral energy | 155 kJ | met at 164 mm | met at 147 mm | 174 mm |
| Vertical | 1 500 kN | 11 538 kN squash | held | held |
| Longitudinal | 612 kN | **809 kN, 32 % spare**; 10 mm wall 668, 9 % | held at 14 mm | held at 17 mm |

- **10 mm wall instead of 12.5: yes, it saves 203 kg and still meets every load above** and passes 15 % less force to the slew ring. The price: 9 % reserve lengthways by hand (I aimed at 15), so loads 20 % higher fail there (734 kN against 668); and 349 kJ before a post reaches the operator instead of 422.
- **Operator space.** A post reaches the protected volume at 362 mm of roof movement; most of that volume's size is assumed. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available.
- **Mounts.** 997 kN pull and 363 kN shear per corner; four M30 class 10.9 bolts are used to 0.84. **The stronger cab passes more load to the slew ring,** which review B already finds short at 1 054 kN (CR-D17).

### Roll-over: the outer frame (D-31)
**What starts a roll.** With any likely set of legs vanishing at once (312 runs, up to 25 deg) the machine dropped on its belly and never touched the cab. Tipping it needs 1 216 kJ on 10 deg; walking holds 2.5. **So up to 10 deg only failing ground starts a roll.** The seat still sees up to 19 g in that drop.

**What changed.** The boom gives way at 99 kN backwards and 207 kN downwards, stick and cutter at 260 kN (H). My rolls had credited 1.6 and up to 4.0 MN.

**New shape.** Two hoops on the hip frame at x -1.16 and -4.54 as before, pads 4.2 m out and 5.9 m up. **The front pads move to x 3.10 m and 6.4 m up.** Mid posts, plan bracing and long diagonals, which failed first, are stronger; a new stay runs from the front strut to the rear hoop, which gets lighter. Width stays 8.4 m, for transport 2.4 m.

| Cab touched, of 288 runs (0 and 10 deg); most energy | S690 5.3 t, old shape | S960 4.2 t (I) | **S960 5.05 t, new** | **S960 5.3 t, new** |
|---|---|---|---|---|
| Boom as H built it, 78 t / 80 t | 35 / 38; 568 kJ | 49 / 55; 597 | **0 / 0** | **0 / 0** |
| Boom against its upper stop, 78 / 80 t | 2 / 3; 43 kJ | 4 / 4; under 1 | **0 / 0** | **0 / 0** |
| No help from the arm, 78 / 80 t | 102 / 96; 963 kJ | 106 / 101; 1 035 | **0 / 0** | **0 / 0** |
| Pads 30 % weaker, boom as built / no arm | 60 / - | 68 / - | 4 / 13; 460 kJ | **1 / 7; 273** |
| 192 runs between those directions, no arm | not run | not run | 2; 129 kJ | **1; under 1** |
| Sideways rolls that stop on the side, of 120 | 112 | 112 | 120 | **120** |
| Largest pad crush; force into the hip frame | 2.3 m; 5.5 MN | 2.3; 5.1 | 2.5; 4.5 | **2.5; 4.7** |

**My test, unchanged:** no touch in 288 runs, start up to 0.3 rad/s, legs holding or giving way. **5.05 t is the lightest I found that passes; 4.57 t fails (7 hits). I recommend 5.3 t (5 327 kg),** for the reserve in the last rows. The same shape in S690 passes too, at 6.3 t. The chosen frame also held in 48 runs on 15 deg and 384 with the torso slewed 20 or 40 deg.
- **S960 against S690.** Yield is taken at 90 % for the soft weld zone. Walls run from 5 to 16 mm, so tubes over 6 mm are folded from plate and seam-welded. My model reaches 10 % strain, about where S960 breaks in a tensile test, after 0.1-0.4 m of push; beyond that it must not tear. **If the break test fails, the 6.3 t S690 version is the fallback.**
- **Rake arm in C's walking park** (top 5.41 m): no change in sideways rolls. In a forward fall the blade lands first. Whether it lets go at 45 kN or holds up to 2.4 MN, the cab was untouched in 312 runs up to 0.3 rad/s; at 0.6 rad/s one graze in 104. Parked upright: also 0 of 288.
- **Clearances:** hip cylinders 0.09 m, cab at 40 deg slew 0.12, rear door leaf 0.13, walkways 0.24, ladders 0.31, boom over 1.2. **Tight: cooler 0.004,** accumulators 0.03, way from step to walkway 0.03.

**How sure.** Beam model, large bending. Finer mesh lowers energy by 14-25 %; I use 0.8 of the force, reran the worst case with 0.75 (0 hits), and "30 % weaker" covers the rest. Past about 1 m of crush the steel strain passes 0.2, so tearing decides, and **only a test can show that.** Wall folding, welds and rock shape are not modelled. Friction, weak knees and 83 t changed nothing in the old frame. **Crew still walk only with the torso locked at 0.** Mass list: old, scaled.

**Forces for package A,** at one foot (1.25 for strong steel): **mid feet 4 370 kN up or down** (3 330 in the old 5.3 t frame), 2 720 sideways, 520 lengthways; rear feet 2 290, 1 770 and 1 610. **Seat:** worst 18 g for 10 ms, 11 g for 50 ms. Four-point belt and anchors for 27 kN, side head support. The person may still be hurt.

**What cab, torso and catcher must still carry.** The outer frame stops the ground, not the jolt. The slewing part (about 22 t) must be held: sideways at the slew joint 1.1 MN in the middle run, 2.2 in nine of ten, **3.2 MN at worst** (10 ms; 2.1 averaged over 50 ms); 3.4 MN lifting off; 6.3 MNm overturning. My rigid model errs high. **I cannot support saving 1.5-2 t at torso and catcher:** 1 209 kN is only the middle run. A must recalculate.
- **ISO 3471** (excludes excavators; 12117-2 stops at 50 t and would give 402 kN and 165 kJ, not read, TO VERIFY; apply the higher): the structure that keeps the operator from being crushed is the ROPS (3.13), tested with its mounts and frame (5.4.1). Name the outer frame as ROPS, and its feet and the hip frame take the test loads (a mid pad alone holds 870 kN sideways against 765, by calculation). The standard then asks no roll load of the cab; FOPS, belt and protected space remain.
- **Keep the cab's own ISO 3471 proof, at 10 mm wall,** as second barrier if a pad tears, on steeper ground and against rocks between the pads.

**What stays unprotected:** a fall over a bench (6 m is 4.5 MJ), rolling on down a slope over 10 deg (a frame for that needs pads 5 m out, or about 12 t on 25 deg; I advise the radio instead), a sharp rock coming between the pads, neck and head injury, fire or burial after the roll.

**Crew rules**
- Ground up to 10 deg (E stops at a reading of 9.5), torso locked at 0, arm in walking pose, belt on, doors shut, wind under 20 m/s.
- **Set-back from a crest:** nearest foot **10.5 m for benches up to 6 m, 15.5 m up to 13.5 m, 16.5 m up to 15 m** (0.5 m more than before, because the front pads stand higher). It assumes an 80 deg face breaking back at 50 deg; the geotechnical engineer may only increase it.
- Written release of each route, crack and water check every shift and after rain. Movement or a new crack: everybody off. A spotter and surveyed marks keep the line.
- Radio with nobody aboard: over 10 deg, inside the set-back, trials, recovery. After any roll or strike the frame is scrapped.

**Tests before crew:** 1. Break two frames: push side, 45 deg down and upside down to 0.9 m; pass at the calculated force or more, no torn tube, no foot loose. 2. Uncrewed rolls of a full-mass dummy on the level and 10 deg, sideways, diagonal and over the rear; pass if the cab is untouched and dummy loads are acceptable to a specialist. 3. One leg let go, uncrewed, on 0 and 10 deg. Cost: frame about 107 k at 20 GBP/kg, more in S960 (TO VERIFY), tests 1-2 M (estimates).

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

**1. Several legs lowered by one fault.** Package E's trip now runs in both safety sets on their own angles and loads. I accept its count of one leg, SF23 at 9.5 deg and EX7 at PL d, subject to assessor and rig.

**2. Per leg or per machine? Both.** The machine is designed to stand without any one leg (0.35 m left at the trip), but not without two neighbours (-0.74 m). So "any one leg" may be PL d per machine, and "two neighbours" must be PL e. **This holds only if package G's leg is shown to carry the load,** and with the reach limit SF19.

**3. Jammed feed spool.** If the check misses it, the caps hold 25 mm/s and the PL e force limiter 130 kN (E); the lightest machine slides from 145 kN and tips from about 264.

**4. Reach limit.** Lowered one level (S-D29), like shift and belt, because it matters only if another protected failure also happens.

**5. Wind.** Two sensors of different type on different mounts, read as a 3 s gust; losing one stops work. **For E, the new frame adds 24.8 m2 of drag area (area x drag factor) at 4.8 m height,** more than its 8 m2 allowance: 6.1 kN at 20 m/s, 38 mm of margin. Walking: warn at 16 m/s, stop at 20 and lock. Cutting: stop at 19 m/s with sharp picks, 13 at the change limit. Restart after 10 minutes below 80 %.

**7. Own arm.** I scanned all 6 216 arm positions the cylinder strokes allow. **None reaches the cab:** the boom passes 0.15 m beside it. But at 40 deg of slew 24 % of positions touch a front leg, and up to 22 % the hip frame. **Package E prevents this at PL d:** slow at 0.5 m, stop at 0.2 m, arm locked while walking.

**Picks.** Lightest machine, limit 1.3 (R13): sliding factor 1.47 at a push/chain force ratio of 1.0, **1.37 at 1.2,** 1.29 at 1.35, 1.22 at 1.5. Change the set at 1.2; cutting stops at 1.3. Wear length from KEMROC (TO VERIFY).

**A leg lost suddenly, 485 kN: not shown.** Review B finds yield in the coxa deck, yaw bracket and bulkhead, and the ankle neck at 95 %. Package G is redesigning the leg; until then leg failure (F07) stays at 180. In the hydraulics, gait poses hold; the worst reach does not, so the reach limit is essential.

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up. Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release. Polycarbonate glazing, ISO 10262 level II front guard.

| Share visible, walking | Operator alone | With 19 cameras |
|---|---|---|
| Ground on the 12 m circle, roll frame fitted | 45 % | 100 % at 1.0 m height |
| Ground 1 m from the machine | 26 % | 100 %; 97 % with one camera lost |
| Right-hand / left-hand feet | 0 % / 8-38 % | 93-97 % / 94-99 % |
| 6 m cut: lower rear / upper edge of drum | 100 % / 0 % | 100 % / 47 % |
| 0.5 m cut: lower rear / upper edge | 0 % / 0 % | 27 % / 67 % |

![Visibility, before the roll frame](visibility.png)

The widest blind strip is 5.1-8.1 m with the roll frame (was 4.2-5.9) against HSE's 0.2 m target, so cameras are essential. **Rake arm ahead of the nose:** it hides 4 % of the ground and 6 % of standing people in front (C), and blocked the right nose camera (3 % of the 1 m line unseen). I moved that camera under the nose (x 5.10, z 1.25); cover is 100 % again. **Acceptable, with the camera checked before each walk.** E's drum position display must cover the hidden cut edges.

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
- **Monitoring:** a live dust monitor and two pressure sensors stop the cutter. The stop is at a running 8 h silica dose of 50 ug/m3.

## 6. Escape, fire, rockfall, recovery, ice
**Escape (R19, R27).** The left door reaches the walkway only near slew 0, and the left ladder head is under the cab at positive slew. A **rear cab door** (0.6 x 1.3 m) is therefore the main route.

| Route | Open at slew | Base | +20 % | +50 % |
|---|---|---|---|---|
| **Rear door, left ladder** | -40 to 0 deg | 22-23 s | 27-28 | 33-34 |
| **Rear door, right ladder** | 0 to +40 deg | 23-24 | 28-29 | 35-37 |
| Roof hatch and descent line | all | 23 | 28 | 34 |
| Machine on its side: roof hatch, 0.6-1.7 m up | - | 23 | 28 | - |

- **Two ways out at every slew angle:** rear door and roof hatch, the hatch if the engine burns.
- **Limits.** Both ladders must drop by themselves: by hand takes 31 s slowed, which fails. A lamp shows which is open. **No crew until timed drills at -40, 0 and +40 deg slew give 25 s or less.** My step times are estimates.

**Fire.** A burst rail hose feeds 16-19 l; tank shut-off valves keep a broken tank line to about 20 l. Linear heat and optical detection releases agent automatically in the engine and valve bays; candidate Dafo Forrex, quantity from the maker.

**Rockfall (R24): pass with the face rule.** At the 6 m cut the cab is 4.38 m from the face: outside the cut zone but inside the 5.7 m catch width. Inspect each shift, cut from the top down, no undercut, no loose slabs taller than 4.7 m.

**Recovery (R26).** Walking on seven legs at 25 deg fails (354 bar), and a second loss would tip it. **Standing still is safe by static calculation:** 1.74 m margin and 161 kN on the worst foot with seven feet down and sharing load, 1.64 m in a 30 m/s wind. If a neighbour fails too, 0.20 m and 341 kN remain. With a foot in the air only 0.39 m is left, so put it down first.
- **Crew:** none on board. If someone is, stay belted until the display shows all legs locked, unless there is fire. Leave by the rear door and open ladder, or the hatch line. Walk uphill or sideways, never below. The 30 s escape is not shown on a slope.
- **Machine:** close the zone. Lower the raised foot with the hand pump. Fix an uphill rope (202 kN static; one winch study recorded 296 kN peaks, S-D26). Repair or swap the failed part in place, one leg at a time with trapped key and stands on levelled pads. Then walk off uncrewed.
- **Dragging is the last resort:** 793 kN up at friction 0.7. Below 0.47 the locked machine slides by itself: rope on first. **This is a method, not a proven recovery;** drill it before the first 25 deg walk.

**Ice and wet (R28).** The slope limit is 25 deg at friction 0.6, 21 at 0.5, 17 at 0.4 and 7 at 0.15. Do not cut below 0.55.

## 7. People and safety functions
**Decision on SF09.** For one prototype in a fixed trial area, a fence with trapped keys is a sufficient main measure, because it does not depend on detecting anyone. Taking the master key from the machine kills all motion and opens the gate. Each person takes a personnel key, and the master key stays trapped until all are back. The operator locks the gate from inside, last. A zone controller outside counts heads and holds a radio stop.

**Equipment:** Fortress Interlocks amGardpro or mGard gate locks and keys (maker claims PL e; outdoor rating TO VERIFY); Cattron Safe-E-Stop (SIL 3; IP67 or IP30 depending on the page). Fence at 50 m to start (A). **Work outside a fence is not permitted** until a proven detection system exists.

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
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units need an approved body without a designated standard; Annex I 3.4.3-3.4.4 ask for tests of each structure type. Parts built into our own machine: TO VERIFY |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| **Quarries Regs 1999/2024 regs 24-29** | **Explosives: written rules, specification and records (25); shotfirer duties (27); misfires: 5 or 30 min wait, cause, record (28)** |
| Same, regs 12-15, 18, 22, 30-34; PUWER; LOLER; noise, vibration, COSHH, pressure systems regs | User duties, faces, rescue, permits, geotechnical assessment; section 5 limits; accumulator examination (TO VERIFY) |

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R17 ROPS, 10 mm wall / FOPS | 174 mm / 35 mm; lengthways 668 kN | 362 / 210 mm; 612 kN | 52 / 83 / 9 % | Pass by calculation |
| **Roll frame, S960 5.3 t, no help from the arm** | 0 hits in 288 runs, 78 and 80 t | 0 | 7 with pads 30 % weaker | Pass by calculation; **break and roll tests needed** |
| **R18 silica** | 36-202 ug/m3 | 100 | +64 to -102 % | **Open until measured** |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction |
| R19 / R27 | 22-24 s; 27-29 slow | 30 s | 4-11 % slow | Pass by estimate; drill needed |
| EX4 / EX6 / EX6a feed safety | e / e / d by numbers | e / e / d | 35-77 % | Pass on paper, second supply valve fitted |
| SF02b, SF04, SF12, SF23 / SF20 | e / d on paper (E) | e / d | - | **Rig proof missing** |
| Lean trip, both wrong | 305 bar | 332 bar | 8 % | Pass |
| R13 sliding, worn picks | 1.37; 1.22 worn | 1.3 | 5 %; -6 % | Pass with the pick rule |
| R26 on 25 deg | stands; recovery is a method only | recovered | - | **Not demonstrated** |
| Cab mass, 10 mm wall | 2 304 kg | 2 600 | 11 % | Pass |

## 10. +/-20 % and money
FOPS (39 mm) passes. ROPS at 10 mm wall fails lengthways by hand; at 12.5 mm it passes (172 mm). Escape steps pass, but **+50 % fails** (33-37 s). Cab mass at 10 mm: 2 765 kg, **over budget**. Roll-frame pads 30 % weaker: 7 of 288 runs touch the cab, 273 kJ.

Better if money allows (GBP estimates): remote cutting station 1-2 M (also removes rockfall, dust and vibration risk); active seat 150-300 k; second cameras with radar 100-200 k; second fire system 80-150 k.

## 11. Change requests, assumptions, next step
CR-D16, D17, D19 and D20 stay open. New:
- **CR-D21 (A):** four frame feet at x -1.16 and -4.54, y +/-1.10, z 2.13, for the forces in section 2. Tank front face to x -1.31, valve cover rear edge to -1.01, accumulators 0.03 m inward, cooler 0.03 m back.
- **CR-D22 (H, A), changed:** the boom is no longer needed as a roll stop; it must only stay attached. A: catcher and torso for the slew-joint forces in section 2.
- **CR-D23 (E):** 24.8 m2 drag area; torso-lock interlock at slew 0 for crewed walking.
- **CR-D24 (lead):** frame mass 5 327 kg at (-1.65, 0, 4.82), S960; set-back 0.5 m longer; cab wall 10 mm; nose camera moved. **At 78 t without ballast the lost-leg margin on 25 deg is 0.18 m, and one foot takes 380 kN against E's agreed 373.**

**Assumed (main ones):** protected-volume size, hard flat ground, pads that keep their mean force, cutter noise and dust, force swing, step times, failure rates. **TO VERIFY first:** ISO 13849-1, 12117-2, 3164; cutter force spectrum. **Next step:** A checks the new foot forces; then a chartered engineer checks section 2 and an assessor section 3 before anything is built.
