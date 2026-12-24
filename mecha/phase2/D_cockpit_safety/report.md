# Package D: cockpit and safety
Params P2-0.8, INTERFACES P2-2.0, with repairs after independent review B. Loads at the 76.5 t ceiling; sliding also at the lightest cutting mass, 72.7 t. Run every other `*.py` here first (each 1-70 s; `rops_fe.py` takes `base`, `plus20` or `t10`), then `calc.py` (1 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer, assessor or approved body.**

## 1. Decisions
- **OPEN RISK FOR THE CLIENT: nobody can be shown to survive a roll, at any slope.** With the cab downhill its edge takes 1 580 kJ on 25 deg, **970 kJ on 10 deg** and 593 kJ on the level. The frame can absorb 422 kJ. My earlier rule, no crew above 10 deg, did not cover a failing bench edge.
- **My recommendation: nobody aboard while the machine walks.** The operator drives from outside. For cutting with crew, the machine stands at least 10 m from a crest up to 6 m high, and 15 m from one up to 15 m (section 2).
- **Dust in the cab is now OPEN,** not a pass, until measured. To meet 100 ug/m3 over a shift the cab needs a protection factor of 36 with drum sprays and 60 without. My old figure of 27 ug/m3 needed 370 and is withdrawn.
- **Lean and slope trips need PL e if crew walk.** They reach d. This is one more reason to walk uncrewed.
- **Several legs lowered by one gait computer fault: PL e, not shown (SF02b). Wind stop: PL d with crew, c without; one sensor only (SF20).** Both open.
- **New hazards added:** the machine's own arm, and unexploded charges in the face.
- **Seven legs on 25 deg: the machine stays put by calculation. Its recovery is not demonstrated.** Nobody is to be on board there.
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

- **Operator space.** A post reaches the operator's protected volume at 362 mm of roof movement. Most of that volume's dimensions are assumed; only the 270 x 330 mm head size was read.
- **Model limits.** Beam posts, shell roof, pinned at four corners; yield cut to 0.875 to correct the element. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available. That equals 985 kg falling 1.2 m, but only 118 kg falling 10 m.
- **Mounts.** 997 kN pull and 363 kN shear per corner; four M30 class 10.9 bolts are used to 0.84. **The stronger cab passes more load to the slew ring,** which review B already finds short at 1 054 kN (CR-D17).

### Roll-over: what covers a bench edge
Rigid body, hard ground, legs and boom do not crush (A). Review B rebuilt it and got 1 607 and 987 kJ. With the cab uphill on 25 deg the cab takes 232 kJ. Falling over a 6 m bench is 4.5 MJ, and **no structure covers that. Only distance does.**

**Set-back = 5 m (width of the machine on its side) + the ground that can break away.** For an 80 deg face breaking back at 50 deg (A) that is 9.0 m on a 6 m bench and 14.9 m on 15 m.
- **Crewed:** nearest foot at least **10 m** from a crest up to 6 m high, **15 m** up to 15 m. Benches must then be 22 or 27 m wide. The geotechnical engineer may only increase this.
- **Inside that line: nobody aboard,** and the feet still stay outside the ground that can break away.
- **Ground check:** written release of each stand, crack and water check every shift and after rain, survey prisms on the crest, full landing test. Movement or a new crack means everybody off.
- **Sensors:** satellite position and foot sinking warn only. I found no position system with a proven safety level, so surveyed marks and a spotter carry the rule.

| Option | Energy into the cab | Mass | Rough cost | What it does not cover |
|---|---|---|---|---|
| **1. Operator outside while walking,** later also for cutting | **0 for the person** | 50 kg | 0.3-0.6 M walking; 1-2 M full remote station | Damage to the machine |
| **2. Roll frame on the hip frame,** bars 5.0 m out and 4.5 m up each side | 0 on paper; the bar takes 361 kJ on 10 deg, 437 on 15 | 3.2 t by hand, allow 3-5 t | 1-2 M with a full-size roll test | 25 deg (fails in all runs), pitching, a fall over a bench; machine becomes 10 m wide |
| **3. Stronger cab only** | 970 kJ needs 3 350 kN | cab frame 1.9 t, plus torso and ring | 1-2 M | Slew ring must carry 3.2 times its limit; 4.5 g on the machine |

Costs and masses are my estimates. **Take option 1.** It is the only one that works on every slope and over a bench, and it is established practice: Caterpillar offers remote control to 400 m on 374 and 395 excavators (S-D33). E's uncrewed mode (EX5) already exists in the design. **Add option 2 only if the client wants crew aboard on slopes up to 10 deg.** It stopped the roll in all six 10 deg runs (three start speeds, downhill knees standing or gone), and it bypasses the slew ring. It needs 0.4 t of ballast swapped and costs about 20 mm of margin. **Do not take option 3.** As a second stage, cutting from outside also removes rockfall, dust, vibration and explosives risk.

**Other controls:** four-point belt interlocked with cutting; cab on the uphill side; seven-leg walking only up to 10 deg (section 6). Crew may walk again only if SF02b, SF04 and SF12 reach PL e, option 2 has passed its test, the leg-loss test is passed uncrewed, and the client accepts the rest in writing.

**ROPS case.** ISO 3471 excludes excavators and does not mention legged machines. ISO 12117-2 stops at 50 t; its commonly quoted form gives 402 kN and 165 kJ at our mass (not read, TO VERIFY). Proposal: apply the higher of both and test one frame.

## 3. Lean limit and required levels
**Lean limit.** Trip 21 deg, uphill shift 0.20 m, trip at 0.16. With both sensors wrong at once and one leg lost, the worst hip reaches 305 bar (E) or 301 (mine). Reliefs open at 332 or more. 0.15 m of margin is left (E).

**Correction:** I had used "seldom exposed" for lean, belt, slope, wind and fire. The operator sits in the cab all shift, so it is F2. The levels are restated below.

An assessor must confirm every line below.

| Question | Graph | Level needed | Reached by numbers | Status |
|---|---|---|---|---|
| **1. Gait computer lowers several legs (SF02b)** | S2 F2 P2 | **e** | not shown | **Open** |
| **2. Load holding (SF02):** each leg | S2 F2 P2 | e | 3.6e-8 (E), 6.1e-8 (B) | Pass |
| any one of eight legs | S2 F2 P1 | d | 2.9e-7 to 4.9e-7 | Pass |
| two neighbours together | S2 F2 P2 | e | about 1e-8 (A) | Pass if shared causes stay under 20 % |
| **3. One feed spool jams while moving (EX6a)** | S2 F2 P1 | **d** | 2.3e-7 | Pass |
| Force limiter (EX4); speed trip and check before a cut (EX6) | S2 F2 P2 | e | 4.1e-8; up to 6.5e-8 | Pass |
| **4. 280 bar reach limit (SF19)** | S2 F2 P2, one lower | **d** | 5.6e-7 | Pass |
| **5. Wind limit (SF20), crew aboard** | S2 F2 P1 | **d** (c uncrewed) | one sensor, alarm only | **Not met** |
| One leg loses sideways hold (SF02a) | S2 F2 P1 | d | 3.7e-8 | Pass |
| **6. Lean (SF04), slope (SF12), crew aboard** | S2 F2 P2 | **e** | 3.4 to 3.7e-7, d | **Not met;** d is enough uncrewed |
| Uphill shift (SF04a); belt and doors (SF07) | S2 F2 P2, one lower | d | 6.3e-7 (shift) | Pass |
| **7. Own arm on legs or frame (SF21)** | S2 F2 P1 | **d** | new for E | **Open** |

**1. Several legs lowered by one fault.** Both holding stages of a moving standing leg are open by command. A wrong gait computer can sink several legs by 18 to 30 mm before the valves shut (my estimate, high side), and without the trip the machine falls. The trip must run in both supervisor sets on their own angles, tilt and foot loads, and cover yaw too.

**2. Per leg or per machine? Both.** The machine is designed to stand without any one leg (0.35 m left at the trip), but not without two neighbours (-0.74 m). So "any one leg" may be PL d per machine, and "two neighbours" must be PL e. **This holds only if package G's leg is shown to carry the load,** and with the reach limit SF19.

**3. Jammed feed spool.** If the check misses it, the caps hold 25 mm/s and the PL e force limiter 130 kN (E); the lightest machine slides from 145 kN and tips from about 264. The second supply shut-off is needed for the limiter, not for the jam. Three spools at once is credible from dirty oil: 145 to 155 kN slides the machine but does not tip it.

**4. Reach limit.** Lowered one level (S-D29), like shift and belt, because it matters only if another protected failure also happens. With a lost leg that is about 5e-10 per hour. Planned footholds stay below 243 bar anyway.

**5. Wind.** Two sensors of different type on different mounts, read as a 3 s gust; losing one stops work. Walking: warn at 16 m/s, stop at 20 and lock. Cutting: stop at 19 m/s with sharp picks, 13 at the change limit. Restart after 10 minutes below 80 %.

**7. Own arm.** I scanned all 6 216 arm positions the cylinder strokes allow. **None reaches the cab:** the boom passes 0.15 m beside it. So the end stops are safety parts. But at 40 deg of slew 24 % of positions touch a front leg, and up to 22 % the hip frame. **Package E must prevent this at PL d,** in both supervisor sets, from the arm, waist and leg angles: slow at 0.5 m, stop at 0.2 m, arm locked while walking.

**Picks.** Lightest machine, limit 1.3 (R13): sliding factor 1.47 at a push/chain force ratio of 1.0, **1.37 at 1.2,** 1.29 at 1.35, 1.22 at 1.5. Change the set at 1.2; cutting stops at 1.3. Wear length from KEMROC (TO VERIFY).

**A leg lost suddenly, 485 kN: not shown.** Review B finds yield in the coxa deck, yaw bracket and bulkhead, and the ankle neck at 95 %. Package G is redesigning the leg, so I give the old 180 MPa design no credit: leg failure (F07) goes back to 180. In the hydraulics, gait poses hold; the worst reach does not, so the reach limit is essential.

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up. Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release.
- **Glazing.** Polycarbonate with an ISO 10262 level II front guard.

![Visibility](visibility.png)

| Share visible, walking | Operator alone | With 19 cameras |
|---|---|---|
| Ground on the 12 m circle | 49 % | 100 % at 1.0 m height |
| Ground 1 m from the machine | 26 % | 100 %; 99 % with one camera lost |
| Right-hand / left-hand feet | 0 % / 8-38 % | 93-97 % / 94-99 % |
| 6 m cut: lower rear / upper edge of drum | 100 % / 0 % | 100 % / 47 % |
| 0.5 m cut: lower rear / upper edge | 0 % / 0 % | 27 % / 67 % |

The widest blind strip is 4.5-5.9 m against HSE's 0.2 m target, so cameras are essential. E's drum position display must cover the hidden cut edges.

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
| 5 003 | My design, calculated only; not used | - |

- **At the drum:** full-cone sprays cut dust by 40 % or more (NIOSH). A hose from a bowser is better than the 700 l tank.
- **Filters:** intake 95 %, recirculation 95 %, final H13; 100 m3/h fresh and 400 recirculated.
- **Pressure:** 139 Pa keeps out 15 m/s of wind. The boost gives 250 Pa for 21 m/s, above the 19 m/s cutting limit. Two door seals; leak test each month.
- **Monitoring:** a live dust monitor and two pressure sensors stop the cutter. The stop is at a running 8 h silica dose of 50 ug/m3. It reads dust, so weekly samples set the quartz share.
- **Backup only:** FFP3 (factor 20) or powered hood (40). A failed seal gives 644 ug/m3, or 32 with FFP3.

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

**Rockfall (R24).** At the 6 m cut the cab is 4.38 m from the face: outside the cut zone but inside the 5.7 m catch width. Inspect each shift, cut from the top down, leave no undercut, and refuse loose slabs taller than 4.7 m.

**Recovery (R26).** Walking on seven legs at 25 deg fails (354 bar), and a second loss would tip it. **Standing still is safe by static calculation:** 1.74 m margin and 161 kN on the worst foot with seven feet down and sharing load, 1.64 m in a 30 m/s wind. If a neighbour fails too, 0.20 m and 341 kN remain. If a foot was in the air, only 0.39 m is left until it is put down, so that comes first.
- **Crew:** none on board. If someone is, stay belted until the display shows all legs locked, unless there is fire. Leave by the rear door and the open ladder, or the hatch line, in a harness. Walk uphill or sideways, never below. Slow steps take 33-36 s, so the 30 s escape is not shown on a slope.
- **Machine:** close the zone. Lower the raised foot with the hand pump. Fix an uphill rope (202 kN static; one winch study recorded 296 kN peaks, S-D26). Repair or swap the failed part in place, one leg at a time with trapped key and stands on levelled pads. Then walk off on eight legs, uncrewed.
- **Dragging is the last resort:** 793 kN up at friction 0.7. Below friction 0.47 the locked machine slides down by itself, so the rope must be on first.
- **Status: a method, not a proven recovery.** Drill it on the trial slope before the first 25 deg walk.

**Ice and wet (R28).** The slope limit is 25 deg at friction 0.6, 21 at 0.5, 17 at 0.4 and 7 at 0.15. Do not cut below 0.55.

## 7. People and safety functions
**Decision on SF09.** For one prototype in a fixed trial area, a fence with trapped keys is a sufficient main measure, because it does not depend on detecting anyone. Taking the master key from the machine kills all motion and opens the gate. Each person takes a personnel key, and the master key stays trapped until all are back. The operator locks the gate from inside, last. A zone controller outside counts heads and holds a radio stop.

**Equipment:** Fortress Interlocks amGardpro or mGard gate locks and keys (maker claims PL e; outdoor rating TO VERIFY); Cattron Safe-E-Stop (SIL 3; IP67 or IP30 depending on the page). Set the fence beyond the measured throw distance; start at 50 m (A).

**What remains:** a missed person, a climbed fence, a copied key, a radio blind spot. **Work outside a fence stays at 10 of 25 and is not permitted** until a proven detection system exists.

| PL | Functions (`safety_functions.csv`) |
|---|---|
| **e** | SF01 leg release; SF02 load holding; **SF02b unplanned leg movement (open)**; SF03 landing proof; **SF04 lean and SF12 slope, if crew walk (not met)**; EX4 feed force; EX6 feed speed |
| **d** | SF02a yaw hold; SF04 and SF12 uncrewed; SF04a shift; SF05 start; SF06 emergency stop; SF07 operator belted; SF08 cutter stop; SF09 empty zone; SF10 slew; SF11 slip; SF13 arm holding; SF14 fire; SF15 dead-leg release; **SF19 reach limit; SF20 wind (open); SF21 arm keep-out (open)**; EX1 maintenance key; EX2 exclusion key; EX3 radio stop; EX5 uncrewed mode; **EX6a jammed spool in motion** |
| **c / b** | SF16 foot cameras, SF17 seat levelling / SF18 cab air |

## 8. Risk results and law
`fmea.csv` has 54 failure modes and `risk_register.csv` 51 hazards. Scores are my judgement and need a team review. **Still high (FMEA score of 1 000):** leg breaks 180, sudden leg loss 180, roll with the cab downhill 160, ground collapse 120, slew ring 120, rock over 11.6 kJ 100.

**Unexploded charges.** The drum works 5 m in front of the cab, and the guard is not made for a blast. Rule: no cutting or raking in ground that was drilled or blasted until the explosives supervisor releases it in writing from the shot records. Misfires get a marked no-go zone. If anything is found: stop, withdraw, call the supervisor. New benches should be formed by cutting, not blasting.

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even self-built. The research exclusion covers temporary laboratory use, not a quarry |
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units are listed and need an approved body without a designated standard. Annex I 3.4.3-3.4.4 ask for tests of each structure type. Parts built into our own machine: TO VERIFY |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| **Quarries Regs 1999/2024 regs 24-29** | **Explosives: written rules, specification and records (25); shotfirer duties (27); misfires: 5 or 30 min wait, cause, record (28)** |
| Same, regs 12-15, 18, 22, 30-34; PUWER 1998/2306; LOLER 1998/2307 | User duties, lifting, faces, benches, rescue, permits, danger areas, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677, Pressure Systems 2000/128 reg 8 | Section 5 limits; accumulator examination scheme probably needed (TO VERIFY) |

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R17 ROPS / FOPS | 147 mm / 35 mm; lengthways 809 kN | 362 / 210 mm; 612 kN | 59 / 83 / 32 % | Pass by calculation; **real roll not survivable, open** |
| R18 noise | 74-79 dB(A) | 80 | 1-6 dB | Pass if assumptions hold |
| **R18 silica** | 36-202 ug/m3 | 100 | +64 to -102 % | **Open until measured** |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction; may cost cutting hours |
| R19 / R27 | 22-24 s; 27-29 slow | 30 s | 4-11 % slow | Pass by estimate, nearest open ladder; drill needed |
| R24 | 4.38 m from the face | outside cut zone | - | Pass with the face rule |
| EX4 / EX6 / EX6a feed safety | e / e / d by numbers | e / e / d | 35-77 % | Pass on paper, second supply valve fitted |
| **SF02b several legs lowered** | trip uses the wrong reference | e | - | **Not met** |
| **SF04, SF12 with crew walking** | d | e | - | **Not met;** uncrewed only |
| **SF20 wind stop** | one sensor, alarm only | d; c uncrewed | - | **Not met** |
| Lean trip, both sensor errors | 305 bar | 332 bar | 8 % | Pass |
| R13 sliding, worn picks | 1.37 at the change limit; 1.22 worn | 1.3 | 5 %; -6 % | Pass with the pick rule |
| R26 on 25 deg | stands; recovery is a method only | recovered | - | **Not demonstrated** |
| R01 / R28 | Methods defined | - | - | Mock-up, friction test needed |
| Mass | 2 507 kg | 2 600 | 4 % | Pass; params still say 2 400 |

## 10. +/-20 %
ROPS loads: finite element 172 mm, hand method 10 % spare lengthways; both pass. FOPS energy: 39 mm, passes. Escape steps pass, but **+50 % fails** (33-37 s). Cab mass: 3 008 kg, **over budget**.

## 11. Better if money allows
Beyond the options in section 2, costs in GBP (estimates). None removes a safety condition.
- **More testing** (2-4 M): frames broken, a full-size roll test, leg and valve rigs, a cab on a motion table.
- Active seat platform (150-300 k, 150-300 kg); second camera set with radar and thermal (100-200 k, 40 kg); second fire system and fire wall (80-150 k, 250 kg); worn tags plus radar (300-500 k, 60 kg).

## 12. Change requests, assumptions, next step
CR-D5 to D10 are applied. New:
- **CR-D11, D13 (E):** SF02b at PL e with its own reference; second wind sensor with automatic stop.
- **CR-D16 (B):** makers to accept 394 bar peaks; reliefs to shut at 95 %.
- **CR-D17 (A):** slew ring and torso for a cab that resists 1 209 kN; ask the ring maker.
- **CR-D18 (E):** arm keep-out SF21; dust monitor input; walking from outside as the normal mode. **CR-D19 (C, B):** arm end stops as safety parts; bowser hose.
- **CR-D20 (lead):** cab mass 2 507 kg in params; set-back and bench widths in the site rules.
- **From A:** my left ladder gets the same alarm latch and damper (in `bom.yaml`). Between -15 and -35 deg slew the new step hangs over up to 18 % of the left ladder landing, so the drills must include that.

**Assumed (main ones):** protected-volume size, rigid roll, cutter noise and dust, force swing, step times, shared-cause share, failure rates, wind shape factor. **TO VERIFY first:** ISO 13849-1, 12117-2, 3164; cutter force spectrum; key-lock ratings; approved-body view.

**Next step:** put section 2 to a chartered engineer and section 3 to an assessor before the machine is built. Build a plywood cab for drills.
