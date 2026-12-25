# Package E: controls and sensors
Params P2-1.0, interfaces P2-3.8. Loads at 76.5, 78 and 80 t with the mass centre of the latest roll frame (D-48); ankle ball 0.17 m above ground (D-50). Every `.py` file here runs alone in 10 minutes or less, except `sf02b.py` with `final`, `land`, `jam`, `gate`, `old`, `rest` or `count` (5 to 60 minutes each). Sources (S-E#) are in `sources.md`. **All results are calculated. No hardware has been tested.**

## 1. Decision summary
- **Landing leg closed in the model.** The reviewer was right: one wrong command gave 482 / 555 kN on 25 deg. The check now binds the landing leg too. Worst single fault on 25 deg: **348 kN settled, 367 peak (limits 373 and 463).**
- **PL e: calculated, not provable today** for SF01, SF02b, SF04, SF12 and SF23. The numbers rest on assumed controller data. **So nobody aboard while walking** until section 4 is met (D-26, D-31).
- **80 t can walk on 25 deg with 0.30 m of uphill shift (D-52), but only up to 10 m/s of wind.** 78 t: 20 m/s. 76.5 t: 25 m/s.
- **10 deg with crew:** body parallel to the ground, 0.26 m/s, feet 0.10 m further ahead; wind up to 16 m/s at 80 t.
- **Speeds need two limiter changes:** hip 28 l/min (not 26), knee bore 44 on slopes and 78 on the level (not 38 and 66). CR-E35.
- **Still fails:** the same error in both sets; both V3 level stages open on 25 deg; oil that holds both valve stages of a leg open; R07 on soft ground; seven-leg walking on 25 deg; people detection.

## 2. Walking logic
"Lost" is the margin after one more leg fails, limit 0, with 0.05 g and a 0.05 m centre-of-mass error. Foot limits: 263 kN walking, 373 after a loss. All rows start and end in a square stop, at the 21 deg lean trip.

| 25 deg, uphill 0.30 m, at the 0.26 m trip | Lost, m | Foot after a loss, 76.5 / 78 / 80 t, kN | Mass limit, t | Belly, m; stroke left, mm |
|--------------------|------|-------------------|------|---------|
| Ahead, astern, stride 1.0 m | 0.22 | 354 / 361 / **370** | 80.6 | 0.51; 39 |
| Curves; sideways 0.5 m; turning | 0.25; 0.25; 0.30 | 347 / 354 / 363; 348 / 355 / 364; 334 / 340 / 349 | 80.9; 81.9; 83.2 | 0.52; 30, 22, 33 |
| Along a 0.5 m step, stride 0.6 m | 0.22 | 350 / 357 / 366 | 80.9 | 0.47; 29 |
| Across the step, uphill 0.18 m; toe or crest | 0.35; 0.38 | 327 / 333 / 342; 295 / 300 / 308 | 83.8; 86.6 | 0.37; 61, 28 |

- **Setting above 18 deg:** uphill 0.30 m, trips at 0.26 and 0.34 m; feet 0.10 m further ahead with the new mass centre; body 0.17 m higher sideways and turning, 0.20 m higher at steps. Lowering the body is dropped: at the true ankle height the strokes run out. At the 0.34 m trip the least stroke left is 6 mm (sideways) and leg yaw 34.8 of 35 deg.
- **Ankle height (D-50):** my model had the ball on the ground. Raising it changes loads by 1 kN or less, hip pressure falls, strokes change most. Highest hip pressure with 373 kN on any foot used is **193 bar here (rule 280)**, so your 281 does not occur in released poses.
- **Why the old table said "80 t only in calm air":** it used D's first 5.3 t frame (372 kN); my newer runs used the 4.2 t frame, whose centre is 4 cm lower (366 kN, 15 m/s). With today's frame (D-48) it is **370 kN and 10 m/s.** Files and report now match.

**For the client's information. 25 deg is not relaxed.** Uphill 0.30 m, worst of ahead, curves and the 0.5 m step:

| Mass | Steepest slope, calm | At 20 m/s | Wind trip at that steepest slope; one deg less |
|----|-------|---|--------------|
| 76.5 t; 78 t | 25; 25 deg | 25; 25 | 25; 20 m/s |
| 80 t | 25 | **24** | **10** at 25 deg; 20 at 24 |
| 82 t | **23.5** | 23 | 20 at 23 |
| 84 t | **21.5** | 21.5 | 25 at 21 |
| 87 t | **19** | 19 | 25 at 18 |

From 82 t the walking load (263 kN) sets the slope. 25 m/s is the highest wind run; the machine still locks at 22.

**One more leg lost: do the yaw cylinders hold? Yes, in every released pose.** Six feet are left (one leg is in the air). 706 048 cases a mass; yaw relief 304 bar, lever 0.32 m times cos(yaw).

| After the loss | 76.5 t | 78 t | 80 t |
|---------------------------------|----|----|-------|
| Yaw pressure, loads shared equally; shared by stiffness, bar | 285; 241 | 290; 245 | **298**; 252 |
| Highest foot by stiffness on rock, kN | 365 | 372 | **382, over 373** |
| Peak taken as 1.30 times static and held: yaw needed, bar; leg turns, deg; foot moves, mm | 315; 0.3; 9 | 322; 0.4; 14 | 330; 0.6; 21 |

- The review's 320 to 416 bar puts 373 kN, longest reach and largest yaw on one foot; they do not meet in a released pose. Spare at 80 t is only 2 %.
- Settled, no loaded leg turns or drags. Two far feet may go light and the body moves up to 40 mm.
- **For package G:** the side moment on a leg cannot pass **299 kNm times cos(yaw)** plus the relief's own rise (TO VERIFY). That is 8 % less than without relief in the peak (323 kNm); the settled case does not change.
- **W4D stays 485 kN, not 546,** for wrong commands: the worst single fault peaks at 424 kN. For the lost leg itself, stiffness sharing on rock gives **498 kN at 80 t** (476 at 76.5) if the whole 1.30 applies to it; package B's simulation gives 484. G should check 498 as a sensitivity.

**Speeds the limiters allow, 80 t, with 5 mm/s of height control**

| m/s, turning deg/s | Ahead | Sideways | Turning |
|---------------|------|-----|----|
| Level; 10 deg with the body parallel | **0.270; 0.260** | 0.051; 0.048 | 0.55; 0.52 |
| 10 deg, body levelled by 5 deg | **0.130** | 0.041 | 0.51 |
| 25 deg, chosen setting | **0.106** | 0.028 | 0.32 |

With hip 26 and knee 38 / 66: 0.228 level, 0.219 on 10 deg, 0.094 on 25. Height control needs the 5 mm/s: foot drift from angle errors is 2.2 (99.9 %). Step time on 25 deg (package B, 0.60 s transfer) allows 0.108 up and 0.104 down at 80 t on ground that gives 12 mm.

- **1.1 m stride on 25 deg for soft ground:** allowed at 76.5 and 78 t with the feet 0.05 m ahead: 361 / 369 kN, leg yaw 34.7 deg, 31 mm of stroke, 188 bar with 373 kN on any foot, limiters 0.109 m/s. **At 80 t that gives 378 kN and fails.** With the feet fully ahead and the body 0.10 m lower 80 t just passes: 370 kN, yaw 35.0 of 35, 3 mm of stroke. I would not release that: at 80 t package B's 0.092 to 0.095 m/s stands.
- **10 deg, body parallel, pairs, starts and stops included** (lost margin 0.22 m or more):

| Foot after a loss, kN, feet moved with the mass centre | Calm | 10 m/s | 16 | 20 | 22 |
|-----------------|---|---|---|----|----|
| 76.5 t | 347 | 351 | 358 | 364 | 367 |
| 80 t | 363 | 367 | **373** | **379 fails** | **383 fails** |

Feet not moved: 80 t fails even in calm air (378); 76.5 t from 20 m/s (378).

**Other failing or rejected cases**

| Case | Result |
|---------------------------------|---------------------------------|
| Seven legs, 25 deg, equal / steered loads | **363 / 341 bar walking (320), fails;** a second loss tips (-0.61 m) |
| Seven legs on 15 / 10 deg, then a second loss; two neighbouring legs at once | **Tips** (-0.27 / -0.22 m; -0.31 m on the level, about -0.7 on 25 deg) |
| 25 deg with the 0.20 m shift; older settings at 80 t | **376 / 383 / 393 kN, fails** above 75.9 t; **374 to 429 kN,** tips by 0.01 m at 20 m/s |
| Start ahead with no uphill shift; sideways with 0.10 m; sideways in the ahead order | **399; 374 kN; over 280 bar, fail.** Locked out |
| Walking over a 0.5 m step without stopping; along it with the body not raised | **Yaw 37 deg;** strokes run out by 33 mm. Locked out |
| 11 deg, body parallel, 22 m/s; 76.5 / 80 t | **377 / 393 kN, fail** |

## 3. SF02b: no wrong command reaches the legs
### First layer: the command check
1. The gait computer sends a **request** 100 times a second: seven spool speeds a leg, which feet stand, whose turn it is.
2. **Set A** (HY-TTC 580) and **set B** (STW ESX-3XL), of different make, compiler and software team, each check it on their own readings. It passes only if both accept within 20 ms; if not, the body slows to rest in 0.3 s.
3. **Set A alone drives the hips, set B alone the knees and yaws,** on separate buses. Each hears the other's bus and shuts its own holding stage on a wrong frame: 75 ms.

| Check | Limit |
|----------------------|-----------------------------------------------|
| Standing feet fit one body motion | 10 mm/s sideways, 15 up and down, over 10 deg also 5 mm in all; no lift on a foot 20 kN over its share |
| **New: landing leg, from touchdown until its load is proved** | **Only straight down. Sideways 10 mm/s plus a tenth of the downward speed. Over 10 deg the other feet may gather only 3 mm, not 5** |
| Path of the joystick; height; lean from leg angles | within 0.06 m; 20 mm below plan; 1 deg |
| Free leg | only the one whose turn it is, once its load is proved gone |

The gathered-travel count is **not used up to 10 deg:** with angle errors of 0.3 deg it would refuse 1.9 % of correct landings (3 mm) and 10 % of steps (5 mm); on 25 deg none. Without any count, 80 t: 10 deg 327 / 353, 25 deg 359 / 377, all inside.

**Compared, one wrong command to the landing leg, 25 deg, 80 t, settled / peak:** old check 482 / 555 (level 373 / 445), **fails**; hip press-down only, as the review proposed, 390 / 433, **fails** (the hip alone also pushes the foot outwards); **bound landing 338 / 352, passes** (level 297 / 324).

**Longest delay if nothing else stopped the leg** (any command to it): 

| 80 t, settled kN, stopped after | 75 ms | 90 | 105 | 120 | 140 | 160 |
|---------------|----|-----|-----|-----|-----|-----|
| Foot empty: level; 25 deg | 242; 205 | 296; 248 | 359; 304 | **386;** 357 | **427; 404** | **453; 463** |
| Foot carries 90 %: level; 25 deg | 345; 291 | **383;** 345 | **427; 392** | **447; 423** | **471; 488** | **490; 512** |

**So 75 ms everywhere; the review's 105 ms is not enough late in a landing.** 75 ms is also the budget (bus and task 15, output 2, pilot 15, seat 40), unmeasured and with no spare. With the check, a wrong computer no longer depends on it.

**A frozen load reading.** One reading frozen is found: each set reads one strain gauge bridge and its own cylinder pressures, compares them (20 kN plus 10 %) and uses the higher. Set A has the hip pressures, set B the second bridge and the knee pressures. No sensor or wire serves both sets. A wrong command plus that load frozen in both sets therefore needs five independent faults; it gives 356 / 386 on a standing leg, but **399 / 419 on the landing foot on 25 deg (375 / 386 even with the right command): fails.** **What both sets share is the parameter file:** a wrong zero or geometry is one cause. It is found at every standstill, when the eight loads must add up to the weight.

### Worst single fault
Each cylinder moves alone; friction on the real slope; landings at 0, 50, 90 and 110 % of the foot's share; stops; bare rock. 13 searches a cell, four seeds each. **Worst found, not proven maxima.** Seeds of the command cases differ by up to 63 kN, so a longer search may find a little more; runs four times longer at 80 t (10 and 25 deg) and 76.5 t (25 deg) are included. 7.35 million patterns in all.

| Settled / peak, kN (limits 373 / 463); patterns tried | 76.5 t | 78 t | 80 t |
|---------------|---------|-------|-------|
| Level | 306 / 362; 0.64 million | 307 / 364; 0.60 | 310 / 367; 0.58 |
| 10 deg | 338 / 419; 0.64 | 342 / 421; 0.61 | 346 / 424; 1.09 |
| 25 deg | 342 / 359; 1.48 | 348 / 367; 0.56 | 347 / 364; 1.15 |

| 80 t, settled / peak, kN | Level, 10 deg | 25 deg |
|--------------------------------|---------|--------|
| Worst commands that pass the check, standing; landing | 299 / 347; 297 / 324 | 347 / 364; 338 / 352 |
| Set A sends anything to all hips, B shuts; the same late in a landing with V3 open | 261 / 286; 337 / 395 | 267 / 281; 346 / 359 |
| Set B sends anything to all knees and yaws, A shuts | 292 / 379 | 299 / 321 |
| One spool sticks, valve node reports it; node lies, second layer only | 241 / 283; 324 / 379 | 274 / 281; 338 / 346 |
| One spool of the landing leg sticks and the node lies | **346 / 424** | 288 / 305 |
| All 24 V lost while walking | 189 / 246 | 200 / 217 |

### Failing cases, with the number of independent faults
| Case, 80 t, settled / peak, kN | Level, 10 deg | 25 deg | Independent faults |
|-------------------------------------|-------------|---------------|----------------------|
| **The same error in both sets,** trip only | **444 / 614** | **513 / 574** | **One shared cause.** Two teams and two makes are the only defence |
| Old check, landing leg | 373 / 445 | **482 / 555** | One; closed |
| Set A fails late in a landing, press-down 170 on slopes | 337 / 395 | **428 / 474** | One; closed by 114 (D-47) |
| **LV1 and LV3 both stuck, or one stuck and the other stage's 88 cap jammed,** then set A | - | **419 / 448** | Three; but LV1 and LV3 share make and oil |
| **Both level valves stuck,** then set A; set B | - | 334 / 349; **390 / 444** | Three, two of them alike |
| **Oil holds both valve stages of a leg open,** plus a set fault, 0.3 s; 0.6 s | **464 / 600; 479 / 586** | **497 / 639; 506 / 568** | Two; dirt can be one cause for both stages |
| Designs not used: one bus for both sets; hip limiter 38 wide open; press-down 200; first design | 365 / 430; 351 / 383; 287 / 319; **456 / 637** | **377 / 410; 406 / 430; 405 / 437; 523 / 584** | One; two; one; one |

- **V3 stuck open plus a set fault** (your item 3): with B's present two stages 365 / 410 up to 10 deg, 368 / 389 on 25 deg: passes, 5 kN spare. Cause: dirt or a broken spring. Found by V3's switch 0.2 s after each landing, so the pair must fall within one step.
- **One V3 cap jammed part open plus a set fault late in a landing:** with the present series stages 311 / 366 up to 10 deg and 320 / 333 on 25 deg, whatever it passes. **So any jam of one cap can stay hidden,** because the other stage still holds. **One 56 l/min cap jammed wide open is not visible:** on slopes it is shut off; on the level the other stage limits. Both 56 caps jammed: passes up to 139 l/min (351 / 393), **fails at 180 (380 / 419) and wide open (419 / 474).** B's first circuit (caps side by side, not used) fails on 25 deg with V3 stuck even without a jam (430 / 467, up to 502 / 576 with one) and late in a landing with one jam of 110 to 283 l/min (430 / 484 to 503 / 583); up to 10 deg with V3 stuck and a jam from 139 l/min (383 / 435 to 432 / 499); without the check valve 424 / 526 and 393 / 470.
- **LV1 with LV3, or one with the other 88 cap: yes, two independent faults,** and a third to command wrongly. All three switches must read shut before ground over 10 deg, and each stage is tested alone at standstill. Dirt could stick both: hence one make each and a filter.
- **Contamination:** cause is water or dirt in the pilot oil. Detection: both stages are shut one at a time at every step. What remains is a leg that both sets cannot stop: the pump unloads and the rails need 0.3 to 0.6 s to empty. Cure: 3 micron filter for each pilot stage, second stage of another make, oil sensor. **Not proven.**
- **Hidden limiter jam, any port wide open, plus a set fault:** hip 320 / 340 level, 367 / 392 on 25 deg (76.5 t); knee or yaw 328 / 419 and 364 / 411. **Correction: the peak of 430 filed in repair 2 was a knee or yaw jam, not the hip.** The hip cartridge's wide-open flow is scaled, TO VERIFY.
- **Sensitivity, 80 t:** commands in turn or to and fro, friction 0.5 and 0.9, feet loaded unevenly by 30 kN, rubble: all inside, worst 329 / 410. Valves shut after 105 ms: 365 / 442, inside. **After 130 ms: 427 / 474, up to 10 deg 393 / 501, fails.**
- **Second layer:** leg off its command by 8 mm plus 8 mm/s; load over statics by 60 kN (level 90); a landing leg shuts when load plus 74 ms of its rise passes its share by 10 kN; sum of feet 70 kN off (level 100); lean 1 deg; path 0.06 m; height 20 mm. Highest loss of height 22 mm of 30.
- **Correct steps refused:** 2 in 10 000 on the level, none on 25 deg, by the speed limits.
- **Loss of 24 V in mid-step:** two supplies, one a set, each with a 1.5 s buffer. Below 21 V the raised foot is set down (about 1.3 s, estimate) and all legs lock.

### Rubble
No soil has been measured. A foot that sinks over 50 mm is pressed again until it gives under 8 mm, and is refused only beyond 100 mm.

| Median give | Refused an hour, level, old / new rule | Level, 170 l/min, m/s (refused foot costs 3 / 10 s) | Level, 230 l/min | 25 deg, 114 l/min, m/s |
|----|-------------|---------------------|----------|---------|
| 12 mm | 107 / 5 | **0.248 / 0.245, misses 0.25** | 0.253 / 0.250 | 0.100 |
| 20 mm | 508 / 57 | **0.213 / 0.193, fails** | **0.226 / 0.203, fails** | **0.087, fails 0.10** |

- **False stops** from feet that settle 3 mm later: level 0.3 an hour if 1 % do so, **1.5 if 5 % do;** 25 deg 0.7 and **3.3.** A 20 mm drop trips 83 % of the time on floor, 78 on rubble, 94 on 25 deg.

## 4. Safety functions
Method from IFA Report 2/2017e (S-E9). Every sensor, controller and valve in the chain is counted.

| Function | Needed | By numbers | PFHd per h |
|--------------------------------|---|-------------|-------|
| **SF01 Lift permission; SF02b Command check, one leg** | e; e | **e, calculated, not provable today** | 4.4; 7.7e-8 |
| **SF04 Lean, crew; SF12 Slope; SF23 Crew stop at 10 deg** | e | **the same** | 7.1; 8.1; 8.7e-8 |
| SF02 Load holding, per leg (eight legs 5.0e-7, d); SF03 Landing proof | e | the same | 6.3; 4.5e-8 |
| EX4 Force limiter; EX6 Feed speed; spool check | e | the same; pins need 235 years | 8.2; 6.1; 9.4e-8 |
| **SF25 Rake arm parked and locked before the first step (new)** | d (mine) | d | 2.2e-7 |
| SF24 Torso locked; EX7 Radio only with an empty cab; SF20; SF21; EX5 | d | d | 2.5 to 8.3e-7 |
| SF02a; SF04, SF12 uncrewed; SF04a; SF05 to SF08; SF10; SF11; SF19; EX1 to EX3; EX6a | d | d | 0.7 to 7.1e-7 |
| SF16 Foot cameras; SF18 cab air | c; b | c; b | 2.6; 2.7e-6 |
| SF09 People detection | d | **none, FAILS;** key EX2 and radio stop instead | - |

New since repair 2: set B has its own bridge on each foot; each set checks its angle sensors against the encoders. **What the numbers need:**

- **Structure:** Category 4, two channels from sensor to valve, for one leg. For two legs SF02b is 1.4e-7 (d), for every sensor and valve 7.9e-7 (c). The assessor must accept counting one leg.
- **Controllers:** 100 years ASSUMED. SF02b needs 70, SF01 50. At 50 SF02b is 1.1e-7 (d). **Coverage 99 %** by comparing the sets every 5 ms; at 95 % they drop to d.
- **Common cause, 65 points needed:** sensors and controllers 75. **Leg valves 55 today;** 75 with the second stage of another make (Sun CKGB or CKIB class, TO VERIFY), 80 with filters, 100 with both. At 5 % shared cause SF02b is 1.7e-7 (d). **Valve life:** at 300 years instead of the table value, 1.2e-7 (d).

**Two PL d controllers of different make: allowed, with conditions.** A note in clause 4.6.2 of EN ISO 13849-1:2015, quoted in IFA Report 2/2017e page 82: with diverse specification, design and coding of the two channels in Category 3 or 4, "PLr e can be achieved with the above-mentioned measures for PLr of c or d". That is for the software. The hardware must still reach Category 4, coverage, life and common cause. Place in the 2023 edition: TO VERIFY.

| Controllers | SF02b; SF01 | Mass, size, cost | Open points |
|----------------------|--------------------------|-----------------------------|-------------------|
| **A: today, both PL d** | 7.7; 4.4e-8 with 100 years; **1.1e-7 (d)** with 50 | none added | Both makers must give life and coverage |
| **B: set A certified** (ABB AC500-S-XC class, PL e, -40 to 70 C) | 7.9; 4.8e-8; with set B at 50 years 9.4e-8 | About 20 analogue modules, 2.6 kg plus bases; with cabinet 30 kg, GBP 30 k (ASSUMED) | Vibration figure; no direct CANopen Safety link |
| **C: both certified** | **8.4; 5.5e-8, and no longer resting on assumed controller life** | 60 kg, GBP 60 k (ASSUMED); takes all spare mass | Same; two different makes needed |

- Not a full set: SICK FLM3 (PL e, about 1 kg, IP67, but no analogue inputs found), HIMA F35 (8 analogue inputs, no vibration data), Pilz PSS 4000-R (analogue module at end of life), ifm (PL d). B&R X90 open. Makers' data are search excerpts, not read at source.
- **My advice: A now, with second make and filters on the valves, and ask both makers for data.** Choose C if either cannot give 70 years. Even C stays at d with 5 % shared cause (1.4e-7).
- **Makers must confirm:** life or PFHd, coverage, vibration to ISO 16750-3 or alike, 5 ms cycle. **The assessor must confirm:** diversity, common-cause points, valve life, counting one leg.

## 5. Crewed and radio walking
- **Crew stop at a reading of 8.0 deg, warning at 7.** Sway and errors make the true slope at the stop 6.1 to 9.9 deg. The seat then leans up to 10 deg: D must accept it.
- **Torso (D-33):** no leg lifts with crew aboard until both sets see the lock pin home and the waist at zero +/-1 deg. **Rake arm (D-46):** boom 36, stick -68, swing 4 deg inwards, each within 1 deg, held by two readings, before the first step.
- **SF23, EX7:** crewed is the starting state. 25 deg is allowed only with the radio key in its dock and four sensors showing an empty cab for 60 s (presence sensor TO VERIFY).
- **Nearest foot to a crest:** 10 m up to 6 m of bench, 15 up to 13.5, 16 above, plus 0.5 m for the new frame (D-48).
- **Radio:** pairing only by cable in the dock; running number and authentication in every message; jamming counts as link loss. Types TO VERIFY.

## 6. Wind, picks and dust
- **Walking on 25 deg: stop at the trip of section 2 for the mass** (25, 20, 10 m/s). Warn at 16; never above 20; lock at 22. At 80 t 20 m/s is allowed only up to 24 deg.
- **Cutting** (worn-pick ratio 1.0 / 1.1 / 1.2 / 1.25): 16 / 13 / 10 / 8 m/s. Change picks at 1.2, stop at 1.3.
- **Dust (SF18):** cutter stops at a running 8 h silica dose of 50 ug/m3 or below 50 Pa cab pressure.

## 7. Pose envelope, feed limiter, arm
- **Envelope for B** (`pose_envelope.csv`), both settings: hip 1.153 to 1.687 m of 1.144 to 1.734; knee 1.295 to 1.880 of 1.293 to 1.933. **Only 2 mm spare at the short end of the knee.** Hip 247 bar at 356 kN, 322 at 463 (relief 332).
- **Feed trips:** soft 13 mm/s with 89 kN; hard 10 mm/s with 96 kN, each on a 0.1 s mean; speed trips at 16 and 12.5 mm/s. Stop in 41 ms calculated, 60 guaranteed.

| Case, tilt relief 75 bar, 0-30 mm voids | Peak, kN (limit 141.4; accidental 200) |
|------------------------------------------------|------------------------|
| Pins 7 kN low, 60 ms: soft; hard. In 72 ms | 139.9; 139.8. **141.5, just over;** 140.9 |
| Pins low, feed at its speed trip: soft; hard | **144.9; 146.8, over** |
| Wrong selector: one set; both sets, pins low, no speed trip | 139.9; **145.2, over** |
| Spools jammed behind the shared 12 l/min cap (D-46): spool check; speed trip; force trip alone; with pins low and 72 ms; arm encoders alone | 125; 137; **177; 187, over; 239, over 200** |
| The shared cap stuck open, two / three spools jammed; every trip dead | **212 / 237; 260 (C), 271 to 302 with the cap open: over 200** |

- An oil flow sensor and a fifth valve in the shared line give a third way to stop. **Arm keep-out SF21:** stop at 0.20 m plus 0.10 s of closing speed; 88 % of drum positions reachable straight ahead, 50 at 40 deg slew.

## 8. Hardware
| Item | Choice | Number |
|-----------------|-----------------------------------|-----|
| **Safety set A / set B** | HY-TTC 580 (-40 to 85 C, ISO 16750-3, IP67) / STW ESX-3XL (IP67, rest TO VERIFY) | 3 / 3 |
| Leg pair controllers; gait; perception | HY-TTC 580; dSPACE MicroAutoBox III; Advantech REX-52N | 5; 1; 1 |
| Joint angles: control; both sets | SIKO WV58MR; Novotechnik RFC4800 | 30; 56 |
| Lean; inertial | Pepperl+Fuchs INY360D, POSITAL ACS; SIKO IMS365R, Baumer GIM600R | 1 + 1; 3 + 2 |
| Pressure; foot load; hitch load | Danfoss DST P92S; custom gauges, two bridges, **no level data;** Magtrol LE 600 class | 96; 8; 3 |
| Wind; footholds; people warning; radio stop | Gill WindSonic class, cup sensor; Ouster OS0; Blaxtair; Cattron Safe-E-Stop | 2; 4; 6; 1 |

**Cylinder position sensors (HYDAC HLT) are dropped:** joint encoder and safety angle sensor already differ in principle, and the bored rods need no 24 kg of sensors. Signals: 537 rows, 283 with a TO VERIFY. **Mass 560 kg of 620. Cost** about GBP 333 k (estimate).

## 9. Results against tests
| Test | Value | Limit | Status |
|--------------------------|------------------|-----|-----------|
| 25 deg, one more leg lost, 76.5 / 78 / 80 t | 354 / 361 / 370 kN; 0.22 m. By stiffness on rock 365 / 372 / **382** | 373; 0 | Pass; 80 t to 10 m/s, **over on rock** |
| Walking foot load, 80 t | 261 kN | 263 | Pass, 1 % |
| SF02b, one fault, 80 t: level, 10, 25 deg | 310 / 367; 346 / 424; 347 / 364 kN | 373 / 463 | Pass in the model |
| SF02b with the same error in both sets, or two faults (section 3) | up to 513 kN | 373 | **Fail** |
| Frozen load signal found | in two steps | one | **Not met;** loads pass |
| Seven-leg walk on 25 deg | 363 bar | 320 | **Fail** |
| SF01, SF02b, SF04, SF12, SF23 | calculated e | e | **Not provable today** |
| R07 ahead: level; 10 deg parallel; 25 deg down | 0.270; 0.260; 0.104 m/s | 0.25; 0.25; 0.10 | Pass, firm ground |
| 10 deg with the body levelled; sideways on 10; 25 deg | 0.130; 0.048; 0.028 m/s | 0.25; 0.25; 0.10 | **Fail** |
| R07 on soft ground: level, 12 / 20 mm; 25 deg, 27 mm, 1.0 m stride (B) | 0.248 / 0.213; 0.092 to 0.098 m/s | 0.25; 0.10 | **Fail** |
| SF02 reaction to pressure loss, lightest leg | 112 ms | 100 | **Over** |
| SF09 people detection | none | d | **Fail** |

## 10. First rig tests and staffing
Wrong frame to valves shut, press-down on real rubble, landing check on correct walks, limiters in cold, dirty oil. Load passing between legs needs the tethered machine, uncrewed. 54 person-years, range 43-76 (estimate), two software teams.

## 11. Change requests
- **CR-E35 (B):** hip limiter 28 l/min; knee bore 44 on slopes, 78 on the level. Check pump, rail and standstill test. Keep 114 (now 116) l/min press-down on slopes.
- **CR-E36 (B):** second holding stage of another make; a 3 micron filter for each pilot stage; LV1 and LV3 of different make; switch on V3. HLT sensors are withdrawn. 230 l/min press-down on the level would restore R07 at 12 mm of give; not yet run for faults.
- **CR-E37 (D):** seat and cab for 10 deg of lean with the body parallel; slope wind trips by mass; levels of section 4.
- **CR-E38 (lead):** body shift -0.42 m in params with the D-48 mass centre; 0.30 m shift from 18 deg up. **CR-E39 (G):** side moment 299 kNm times cos(yaw); check 498 kN.
- **CR-E26 (C)** stays open: 0.25 m arm gap. **Better if money allows:** second leg rig (GBP 1.5 M); assessor from day one (0.5 M); certified controllers for both sets (60 k); radar for SF09 (60 k).

## 12. TO VERIFY
Life, cycle time and shock of both controllers and of RFC4800; ABB vibration; package B's valve closing time and limiter data; foot sensor and hitch pin data; yaw relief rise; radio security; soil. ISO 13849-1:2023 not read. br-automation.com and help.plc.abb.com could not be opened from here. **Assumed:** friction 0.7, 5 % damping, leg stiffness, error sizes in the scripts.
