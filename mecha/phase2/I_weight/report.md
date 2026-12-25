# Package I: weight
24 December 2026. Other packages' files are read only and were still changing; masses are as at 17:30. Everything is calculated, nothing built or tested. "Likely" is my best figure; "low" is what I would count on today. Costs and lead times are estimates, no quotations.

**Corrected by `report2.md`, section 6:** the tibia half shells (line 15) rest on 400 MPa at W4 where package G's brief allows 180, so they are an open criterion and not a saving. The 8 mm spine (line 7) is withdrawn. The totals below still contain both.

## 1. Decision summary
- **The machine is heavier than the 84 t in the task.** The packages' own files now add up to **88.6 t**. The hip frame has grown to 17.0 t (13.6 in the task) and the torso to 7.8 t (4.8). At 88.6 t the lost-leg foot load is 409 kN against the 373 kN the legs are designed for: **it fails.**
- **My package takes off about 9.3 t (range 4.7 to 11.4).** From 88.6 t that gives **79.3 t (77.2 to 83.9). The 78 t target is missed by 1.3 t.** From the task's 84 t list it gives **74.5 t (72.4 to 79.1): target met.**
- **So the target depends on package A's frame and torso.** They must give back at least 1.3 t of the 6.5 t they gained, and the torso still fails 7 of its own checks (worst: shoulder cheek at 1.76 times the limit), so it may grow again.
- **The biggest single step needs the client: remove the separate rake arm (2.4 t)** and fold a rake out from the cutter flange. With both arms kept, the result is 81.2 t.
- **Moving the welds in the tibia saves only about 5 %.** Cylinders, the roll frame and the second arm are where the tonnes are.
- **Free gain: walk slopes with the body 0.3 m lower.** The lost-leg foot load falls from 372 to 345 kN and the margin rises from 0.26 to 0.38 m.

## 2. Ranked ideas
Kilograms for the whole machine. Risk: L low, M medium, H high.

| # | Idea | Low / likely / high | Strength effect | Cost, GBP; weeks | Risk | Change in |
|---|---|---|---|---|---|---|
| 1 | **Rake arm out, 650 kg folding rake on the cutter flange** | 1 800 / **2 436** / 2 436 | None on legs; adds 650 kg at the tool | saves 100 k; 20 | **H**: reach and clearing rate not shown | C, H, A, R20, client |
| 2 | **Bored piston rods**, 40 leg cylinders: 130/90, 160/115, 110/75 mm | 1 056 / **1 242** / 1 242 | Rod at 137-144 MPa at relief, buckling factor over 7 | 40 k; 0 extra | L | B |
| 3 | **Roll frame in S960, 4.2 t** | 500 / **1 091** / 1 091 | Same protection in the main test, less reserve | 60 k; 16 | M: tearing | D |
| 4 | **Carbon-wound barrels**, same bore and seals | 633 / **1 010** / 1 386 | Same pressure; oil stiffness -2 % | 350 k with tests; 40 | M: impact, short build | B |
| 5 | Titanium (Ti-6Al-4V) cylinder pins | 0 / **641** / 1 264 | Yield about as now; bends 1.8 times more | 250 k with tests; 30 | **H**: fretting | A, B, G |
| 6 | Keep rake arm but slim it (instead of 1) | 350 / **537** / 650 | Same 45 kN | 30 k; 12 | L | C |
| 7 | Spine decks and webs 10 to 8 mm between the bays | 0 / **416** / 555 | 91 to 114 MPa, limit 180 | 0 | M | A |
| 8 | Half the dust water, filled twice a shift | 0 / **350** / 350 | None | 0 | L | lead, D-12 |
| 9 | Bored rods and wound barrels on arm and slew | 150 / **316** / 404 | As 2 and 4 | 60 k; 40 | M | H, B |
| 10 | Tanks in 5083 aluminium; oil tank 100 l smaller | 150 / **260** / 300 | - | 25 k; 12 | M: fire, air release | B, D |
| 11 | Femur and coxa as machined half shells | 0 / **249** / 499 | Not modelled | 250 k; 26 | M | G |
| 12 | Slew catcher hook in four segments | 0 / **240** / 400 | Must be recalculated | 0 | M | A |
| 13 | Cab frame wall 12.5 to 10 mm | 200 / **203** / 203 | Still 34 % over the lateral need | 0 | L | D |
| 14 | Weaker cab frame passes 15 % less force to cab beams and catcher | 0 / **200** / 300 | Less load on the slew ring too | 0 | M | A, D |
| 15 | **Tibia: two machined half shells** | 86 / **173** / 320 | Life 8 800 h (was 8 000), 7 % stiffer | 200 k; 26 | M | G |
| 16 | Guards, walkways in 6082 and composite; frame covers in 6082 | 140 / **310** / 490 | - | 40 k; 10 | L | A, D |
| 17 | Foot sole 16 mm at 500 HB | 0 / **151** / 151 | - | 5 k; 6 | M: wear | G |

Package total about GBP 1.2 M extra, mostly tests. Bases: 2, 5, 8 and 17 are calculated from drawings' sizes; 3 and 15 use finite elements; 13 is package D's own run; the rest are hand checks, scaled figures or estimates (`ledger.py` marks each).

## 3. What I tested and what it shows
**Tibia (package G's model, loads and step spectrum).** The part is two halves machined from thick S690QL plate, joined by one weld along the middle plane. The 180 MPa limit stays at that weld. The rest is unwelded steel and is judged by package A's accident limit (537 MPa) and by fatigue of machined steel.

| | Plates, kg | Weld strip, lost leg | Highest use of limit | Shortest life | Foot movement per 100 kN |
|---|---|---|---|---|---|
| Package G, welded corners | 459 | 187 MPa on this mesh, clear of welds | over 1 at one spot | 8 000 h | 13.3 mm |
| **Half shells** | **431 + 6 of ribs** | **119 MPa** of 180 | 0.90 | **8 800 h** | **12.3 mm** |
| Lighter half shells | 414 + 6 | 118 MPa | 0.91 | 4 800 h: **fails 5 000** | 12.5 mm |
| Cast shell, 12 mm smallest wall | 509 | - | - | 4 500 h: fails | - |

- Meshes 56 and 42 mm (4 400 and 7 400 nodes). The life changes by 25 % between them, set by one corner where three plates meet below the knee. **A solid model of that corner is needed before anyone relies on it.**
- **Castings are no help here:** a cast wall cannot be thin enough.
- **Judging the lost-leg case more generously would save little either.** Package G's own test of that gives 73 kg a leg, and fatigue then fails. So catch pads or belly skids that remove the lost-leg load would weigh about what they save. **Rejected.**

**Roll frame (package D's beam model and roll simulation, 80 t, 0 and 10 deg, 288 rolls a row).** This is one place where strength, not fatigue, decides. Steel taken at 90 % for the soft zone beside welds.

| Frame | Cab touched | Same, pads 30 % weaker | Side rolls that stop, of 120 | Force into hip frame |
|---|---|---|---|---|
| S690, 5.3 t (D) | 0 | 1, under 1 kJ | 113 | 5.6 MN |
| **S960, 4.2 t** | **0** | **5, up to 22 kJ** | 110 | 5.2 MN |
| S960, 3.6 t | 1, a graze | 18, up to 185 kJ | 110 | 4.7 MN |

- The 4.2 t frame passes D's main test (the same frame in S690 gave 2 and 26). **Its reserve is smaller than the 5.3 t frame's.** D's weak-boom case (48 runs) was not rerun. Peak strains of 0.3 are far above what S960 stretches in a tensile test (10 %), so tearing decides and only the break test can show it.
- SSAB sells square S960 tube only up to 6 mm wall. The 7 to 12.5 mm sections must be folded from S960 plate and welded along the mid-side.

**Cylinders.** 40 leg cylinders weigh 8.76 t. Their rods are solid steel, at only about 75 MPa when the relief valve opens. Bored rods and wound barrels take 26 %. In "likely", winding takes 13 % of a cylinder; Liebherr's brochure claims 10-25 % (search excerpt).

**Layouts rejected by quick statics**
- **Truss instead of the plate box spine:** about 620 kg per metre against 396 now. Twisting (1 318 kNm) rules, and a closed box is the best shape for it.
- **Roll frame as upper truss of the hip frame:** it would put walking fatigue into welded S960 and stop the frame bolting off. The spine's plates are not set by bending anyway, so there is little to win.
- **Hip cylinder base on the yaw axis, to unload the coxa:** cylinder pressure use rises from 0.80 to 0.98, stroke from 0.59 to 0.76 m, closed length to 1.83 m, and a 1 m mast per leg clashes with the torso level. The longer cylinders use up the gain.
- **Structure as oil or fuel tank:** fatigue cracks in the frame would leak onto hot parts. Water only, if at all.

## 4. The combined package and what it does
Everything in the table except line 6, at the likely figures, no ballast. The last column uses the live power and roll frame masses, so it is 0.4 t under the 74.5 t above.

| | Today | **Package, live files** | Package, 84 t list | Limit |
|---|---|---|---|---|
| Ready to work, t | 88.6 | **79.3** | 74.1 | 78 |
| Lightest when cutting, t | 87.7 | 78.7 | 73.5 | 72 at least |
| Sliding, cutter stalled at 80 kN | 1.21 | **1.10** | **1.03** | 1.0 |
| Sliding, cutting with worn picks (push 1.5) | 1.41 | 1.30 | 1.23 | 1.3 (picks are changed at 1.2) |
| Tipping, cutter stalled | 2.23 | 1.98 | 1.86 | - |
| One leg lost on 25 deg: worst foot, kN | **409, fails** | 372 | 356 | 373 |
| Same: margin, m | 0.28 | 0.26 | 0.22 | above 0 |
| **Same, body 0.3 m lower** | - | **345 kN, 0.38 m** | - | |
| Centre of mass, x / z, m | 0.14 / 2.27 | 0.14 / 2.26 | 0.18 / 2.31 | - |
| Energy to start a roll, level / 10 deg, kJ | 1 902 / 1 352 | 1 682 / 1 195 | 1 554 / 1 100 | - |

- **Loads.** Foot, pin and cylinder loads fall by about 9 %. The present cylinders and engine hold (package B checked 80 t). At 79.3 t the foot load of 372 leaves **nothing in hand** unless the body walks lower.
- **Sliding.** Safe on the live files. If the frame does come down to the 84 t list and every "high" saving works, the lightest cutting state is about 71.8 t: **fit one ballast block.** Keep the bolt holes.
- **Roll.** Starting a roll takes 12 % less energy, in step with the mass. The balance point hardly moves.
- **Lower body.** Underside clearance falls from about 1.27 to 0.97 m, against 0.5 m steps. Package E must confirm footholds and strokes.

## 5. What must be decided
1. **Client:** may the second arm go? It clears rubble only and gives no support in cutting. A folding rake would clear between cuts, not while cutting. It also changes the cutter flange, and the cutter was to be left as it is for now.
2. **Lead, package A:** a mass limit for frame and torso, now 24.9 t together before my savings. **23.5 t gives 78 t.** 76.5 t needs 22.0 t.
3. **Lead:** 4.2 t of S960 with less reserve, or 5.3 t of S690?
4. **Lead:** water 350 l with a second refill (changes D-12); slope walking with the hip at 1.4 m.

## 6. What fails or is not shown
- **78 t is not reached on today's files. 76.5 t is not reached even if every saving comes in at its high figure (77.2 t).**
- Folding rake: from hand reach the wrist gets to about 3.9 m from the slew axis at ground level, but the front footholds are 5.7 m away, so the rake needs an arm of about 1.9 m. Clash, load and the 0.5 m3/min of R20 are **not shown**.
- The frame bays (8.4 t) are the largest steel item and I did not test a lighter one. Half-shell savings in femur and coxa are scaled at half credit, not modelled.
- Carbon and aluminium in a quarry: a rock can damage a winding without a mark. Each leg barrel gets a steel or composite sleeve (3 kg, counted) and is scrapped after a hard hit. Aluminium tanks need the fire kit and shut-offs of D-24 as designed.

**TO VERIFY:** Liebherr hybrid cylinder at 190 and 220 mm bore, short build, 350 bar and life; bored rod with weld or thread to the eye; S960 weld soft zone and strain at tearing; class 125 for machined S690 and class 100 for the ground long weld (EN 1993-1-9, not read); titanium fretting life; aluminium 5083 tanks for diesel and hot oil; 6 kg of ribs in the half shell.

**Files.** `masses_now.py`, `cylinders_pins.py`, `tibia_fe.py`, `tibia_check.py`, `roll_s960.py`, `layouts.py`, `ledger.py`, `stability.py`; results in `results_*.json`. For the 3.6 t frame only the end points of the push curves are kept, copied from the run log after a file error. The lighter half shells and the cast shell are earlier runs of the same scripts, recorded in `results_tibia.json` under `earlier runs`.
