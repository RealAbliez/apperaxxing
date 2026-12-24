# Package D: cockpit and safety
Params P2-0.4, INTERFACES P2-1.2. Run `stability_d.py` (45 s), `vibration.py` (1 s), `visibility.py` (5 s) and `rops_fe.py base|plus20|t10` (60 s each), then `calc.py` (2 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer, assessor or approved body.**

## 1. Decisions
- **OPEN RISK FOR THE CLIENT: nobody can be shown to survive a roll down a 25 deg slope with the cab downhill.** The cab edge would take up to 1 614 kJ and the frame can absorb 362 kJ. Until section 2's conditions are met, **no one rides on slopes above 10 deg**.
- **Lean limit: 22 deg to gravity.** My own calculation agrees with package E. It depends on the 0.10 m uphill shift, so that shift must be monitored too.
- **SF01, SF02 and SF03 stay at PL e.** The lost-leg margin cannot be credited, because one fault can take two legs. A functional safety assessor must confirm this.
- **Pair the corner controllers diagonally.** A controller that drops two neighbouring legs tips the machine even on the level. A diagonal pair does not, even on 25 deg.
- **People:** a fenced zone with trapped keys and a radio stop is enough for the trial area. It is **not** enough for normal quarry work.
- **Vibration is held to 0.5 m/s2 by restriction, not by design:** a drum speed away from resonance, and a meter that stops cutting at the daily dose.
- **Escape:** left door 21 s, rear exit 24 s, roof hatch 23 s. These are estimates, and all stay under 30 s with steps 20 % slower.
- **The cab meets the ISO 3471 and FOPS level II loads by calculation,** at 2 389 kg against 2 400.

## 2. Protective structure (R17) and roll-over
Frame: RHS 200 x 120 x 12.5 in S355NH, four posts with roof and floor rings, and a 10 mm roof plate. Loads are the crawler row above 59.5 t at 75 709 kg.

| Load, in order | Required | Hand calculation | Finite element |
|---|---|---|---|
| Lateral force | 757 kN | 926 kN plastic load | 1 054 kN reached |
| Lateral energy | 154 kJ | met at 175 mm | met at 167 mm |
| Vertical | 1 485 kN | 10 472 kN squash | held, 10 mm more drop |
| Longitudinal | 606 kN | 637 kN | held at 22 mm |

- **Operator space.** A post reaches the operator's protected volume at 362 mm of roof movement. Most of that volume's dimensions are assumed; only the 270 x 330 mm head size was read.
- **Model limits.** Beam posts, shell roof, pinned at four corners. Yield was cut to 0.875 because the element overstated bending strength by 10-14 % in my check. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available. That equals 985 kg falling 1.2 m, but only 118 kg falling 10 m.
- **Mounts.** 869 kN pull and 316 kN shear per corner; four M30 class 10.9 bolts are used to 0.74.

### What happens in a roll
Rigid-body roll with inelastic impacts on hard ground; legs and boom do not crush (A).

| Slope | Cab downhill | Cab uphill |
|---|---|---|
| 25 deg | cab edge hits at 6.8 m/s, up to 1 614 kJ | boom lands first, cab takes 231 kJ |
| 15 deg | up to 1 201 kJ | stops on boom and knees |

With all feet holding, the machine tips only at 61 deg of lean. A roll therefore needs lost ground or two lost legs on one side or end.

### Operating controls until the risk is closed
1. **No crew above 10 deg.** Slope trials are uncrewed, by a wired or radio pendant from outside the zone. E has no such mode yet (CR-D5).
2. **Crewed work on benches of 10 deg or less.** If a corner pair fails there, the frame corner lands at about 29 deg of lean. That is a hard drop, not a roll (static geometry only).
3. **Cab on the uphill side** when crossing a slope. Face up or down the slope where possible.
4. **Lean trip at 22 deg,** a slope limit from measured friction, and no walking without the full landing test.
5. **Edge line** set by the geotechnical engineer. Nobody below the machine.
6. **Four-point belt interlocked** with walking and cutting.
7. **Uphill rope as an option.** Holding a corner-pair loss on 25 deg needs about 225 kN, static. Forestry winch systems have recorded peaks of 296 kN (S-D26), so the size exists. It only works in line with the fall line.

### What would have to be true for a chartered engineer to accept it
- **Prevention:** no single fault can cost two legs on one side or end; SF01-03 reach PL e with an assessor's report; the one-leg-lost test is passed on 25 deg, uncrewed, with the machine moving.
- **Ground:** each route is surveyed and proof-loaded, so losing two feet at once is not credible.
- **Protection:** a roll simulation with crushing legs, checked by a test, puts no more than 290 kJ into the cab. That is **82 % less** than the rigid result. Otherwise a stronger roll bar on the torso must land first.
- **Standards:** the ROPS case below is agreed and one frame has passed a physical test.
- **Client:** the remaining risk is accepted in writing, with the slope hours stated.

If these cannot be met, crewed 25 deg walking should not go ahead. The requirement stays; the evidence is missing.

### ROPS case
ISO 3471 excludes excavators and does not mention legged machines, but says it may guide others. ISO 12117-2 (excavators over 6 t) is closer in layout; its scope stops below 50 t and I have not read its equations. The commonly quoted form gives 397 kN and 163 kJ at our mass (TO VERIFY). Proposal: apply the higher of both and test one frame to destruction.

## 3. Lean limit and required levels
**Lean limit, 25 deg slope, 0.10 m uphill shift** (relief 350 bar; 332 if it opens 5 % low)

| Lean to gravity | Margin after losing a leg | Hip of worst survivor, sharing / not |
|---|---|---|
| 20 deg (normal) | 0.29 m | 292 / 312 bar |
| **22 deg (trip)** | **0.22 m** | **319 / 326 bar** |
| 22.8 deg (trip with sensor 0.8 deg wrong) | 0.19 m | 331 bar |
| 23 deg | 0.18 m | 332 bar, at the low relief |
| 25 deg | 0.11 m | 359 bar, **sinks** |

- Margins include 0.05 g and a 0.05 m mass-centre error. E also says 326 bar with no levelling at all. My simpler scaling, which uses the worst leg pose, gives 359, so I do **not** confirm that. The 22 deg limit holds either way.
- Without the uphill shift, 22 deg needs 353 bar and fails. SF04 must stop walking if the shift is lost.
- Hip reliefs must open within 5 % of their setting.

**Can the lost-leg margin lower SF01-03 from PL e? No.** Credit needs a measure that is independent and proven. The evidence says it is neither:

| Two legs lost, one more in the air | Level | 10 deg | 25 deg |
|---|---|---|---|
| Both legs of one corner (E's present wiring) | -0.20 m | -0.28 | -0.84 |
| Diagonal pair: L1+R4, L4+R1, L2+R3, L3+R2 | 1.05 | 0.94 | 0.29 |

- **SF01:** one corner controller releases two neighbouring legs. At E's assumed 2e-7 per hour each, four give 8e-7, above the PL e ceiling of 1e-7.
- **SF02:** eight legs at E's 7.5e-7 give 6e-6 per hour. If 2 % share a cause such as dirty oil (A), two legs go at 1.2e-7, still above 1e-7.
- **SF03:** neighbouring feet stand on the same ground.
- **The margin itself** relies on lean control at PL d and is static only.
- **When to ask again:** diagonal pairing or one controller per leg, B's new SF02 circuit, a common-cause analysis, and the moving one-leg-lost test. I have not read ISO 13849-1 Annex A at source.

**Package B's claim (72 % of load kept).** With E's 85 ms, the leg keeps 63-78 % from bare rock to B's own ground stiffness. At 0.10 s it is 57-74 %. **Design to 57 %.** This is for B's earlier circuit and 180 mm bore, and must be rerun on the new one.

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up.
- **Seat.** Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release.
- **Glazing.** Polycarbonate with an ISO 10262 level II front guard. A 25 kg block at 7 m/s carries 612 J against 11 600.

![Visibility](visibility.png)

| Share visible, walking | Operator alone | With 19 cameras |
|---|---|---|
| Ground on the 12 m circle | 50 % | 100 % at 1.0 m height |
| Ground 1 m from the machine | 26 % | 100 %; 99 % with one camera lost |
| Right-hand / left-hand feet | 0 % / 8-41 % | 93-97 % / 94-99 % |
| 6 m cut: lower rear / upper edge of drum | 100 % / 0 % | 100 % / 47 % |
| 0.5 m cut: lower rear / upper edge | 0 % / 0 % | 27 % / 67 % |

The widest blind strip is 4.5-5.6 m against HSE's 0.2 m target, so cameras are essential. E's drum position display must cover the hidden cut edges.

## 5. Health (R16 cab, R18)
| Item | Result | Limit | Status |
|---|---|---|---|
| Daily noise, cutter 118-124 dB(A) sound power (A) | 74-79 dB(A) | 80 | Pass if assumptions hold |
| Silica in cab, 50 mg/m3 outside at 20 % quartz (A) | 27 ug/m3 | 100 | Pass |
| Vibration A(8) | held at 0.5 m/s2 or less | 0.5 | **Pass by restriction** |
| Cooling with boost blower / heating | 2.8 / 1.7 kW | 4.5 kW unit | Pass |
| Cab supply, 24 V | 5.3 kW | 6 | Pass |

**Vibration: my first figures were wrong.** I left out a frequency term, so 0.62-0.64 m/s2 overstated motion well below resonance and missed resonance itself. The machine rocks at about 1.4-3.5 Hz, and the drum turns at 1.08 Hz with harmonics in that band.

| Cutting force swing, energy at drum speed and 2-3 times it (A) | A(8) at 65 rpm | Cutting allowed | A(8), best speed 45-65 rpm | Cutting allowed |
|---|---|---|---|---|
| 25 % | 0.50 | 4.8 h (all) | 0.35 | 4.8 h |
| 50 % | 0.91 | 1.2 h | 0.56 | **3.6 h** |
| Bound: 25 %, all at resonance | - | 0.7 h | - | - |

- **Design change:** drum speed adjustable from 45 to 65 rpm, set away from the resonance measured on each bench. Output may fall at lower speed (C to check).
- **A softer seat was tested and rejected.** A 0.8 Hz fore-aft slide helps the harmonics but amplifies drum-speed motion by 1.16; a 1.5 Hz one makes it 1.85.
- **Restriction:** a seat meter stops cutting at the daily dose. Measured 0.56 m/s2 allows the full 4.8 h, 0.7 allows 3.1 h, 0.9 allows 1.9 h. Two operators sharing a shift may each take 0.86.

**Failed door seal: fixed by design.** Alone it would give 237-1 187 ug/m3. A second seal and a 180 m3/h boost blower now hold 28 Pa even at four times the allowed leak. If pressure still falls below 20 Pa, the cutter stops within 1.5 min, adding 4 ug/m3 to the shift average. Then work stops until repaired.

## 6. Escape, fire, rockfall, recovery, ice
**Escape (R19, R27).** The changes are automatic shutdown and release, a one-hand belt release, one-pull exits, and a rear exit to a right-hand ladder.

| Route | Base | +20 % | +50 % |
|---|---|---|---|
| Left door, walkway, ladder | 21 s | 25 | 32 |
| Rear exit, right-hand ladder | 24 | 29 | 36 |
| Roof hatch and descent line (third way) | 23 | 28 | 34 |
| Machine on its side: roof hatch, 0.6-1.7 m up | 23 | 28 | - |

**Restriction:** no crewed operation until timed drills give 25 s or less in every attitude.

**Fire.** A burst rail hose feeds 16-19 l, about 700 MJ. A broken tank line would add 480 l, or about 20 l with the agreed shut-off valves. Linear heat and optical detection releases agent automatically in the engine and valve bays; candidate Dafo Forrex, quantity from the maker.

**Rockfall (R24).** At the 6 m cut the cab is 4.38 m from the face: outside the cut zone but inside the 5.7 m catch width. Inspect each shift, cut from the top down, leave no undercut, and refuse loose slabs taller than 4.5 m.

**Recovery (R26).** One leg at a time from B's outside port, with hand pump, trapped key and frame stands. Pull is 520 kN on the level and 785 kN up 25 deg.

**Ice and wet (R28).** The slope limit is 25 deg at friction 0.6, 21 at 0.5, 17 at 0.4 and 7 at 0.15. Do not cut below 0.56.

## 7. People and safety functions
**Decision on SF09.** For one prototype in a fixed trial area, a fence with trapped keys is a sufficient main measure, because it does not depend on detecting anyone. It works like this:
1. The machine stops and the master key is taken from it. That kills walking, slewing and cutting (EX2).
2. The key opens the gate. Each person takes a personnel key; the master key stays trapped until all are back.
3. The operator goes in last, locks the gate from inside, and carries the master key to the machine.
4. A zone controller outside does the head count and holds a radio stop. A 10 s sounder precedes motion.

**Equipment:** Fortress Interlocks amGardpro or mGard gate locks and key exchange (maker claims PL e; outdoor rating TO VERIFY), and Cattron Safe-E-Stop (SIL 3; IP67 or IP30 depending on the page). Blaxtair cameras warn only. Set the fence beyond the measured throw distance; start at 50 m (A).

**What remains:** a person missed in the head count, a climbed fence, a copied key, a radio blind spot. Severity 5, likelihood 1 of 5 in the trial area, down from 4. **Work outside a fence stays at 10 of 25 and is not permitted** until a proven detection system exists.

| PL | Functions (`safety_functions.csv`) |
|---|---|
| **e** | SF01 leg release; SF02 load holding; SF03 landing proof. **Assessor needed** |
| **d** | SF04 lean 22 deg and shift; SF05 start; SF06 emergency stop; SF07 operator belted; SF08 cutter stop; SF09 empty zone; SF10 slew; SF11 slip; SF12 slope; SF13 arm holding; SF14 fire; SF15 dead-leg release |
| **d** | EX1 maintenance key; EX2 exclusion key; EX3 radio stop; EX4 feed-force limiter |
| **c / b** | SF16 foot cameras, SF17 seat levelling / SF18 cab air |

**EX4 is PL d only with fixed arm reliefs behind it.** These cap the tool at 216 kN; the machine slides at 153 and tips at 278. Without them the arm can push 532 kN and the level becomes e.

## 8. Risk results and law
`fmea.csv` has 34 failure modes and `risk_register.csv` 43 hazards. Scores are my judgement and need a team review. **Still high (FMEA score of 1 000):** roll with the cab downhill 160, ground collapse 120, bench edge 100, rock over 11.6 kJ 100, foot slip 96.

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even self-built. The research exclusion covers temporary laboratory use, not a quarry |
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units are listed and need an approved body without a designated standard. Parts built into our own machine: TO VERIFY |
| Annex I 3.4.3, 3.4.4 | Appropriate tests for each type of structure |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| PUWER 1998/2306; LOLER 1998/2307 | User duties; LOLER only when lifting |
| Quarries Regs 1999/2024 regs 12-15, 18, 22, 30-34 | Faces, benches, rescue, permits, danger areas, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677, Pressure Systems 2000/128 reg 8 | Section 5 limits; accumulator examination scheme probably needed (TO VERIFY) |

**Sign-off:** chartered mechanical engineer, chartered geotechnical engineer, functional safety assessor, approved body, pressure-system competent person, fire-system maker.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R01 | 1.00 m clear width | 5th-95th percentile | - | Not shown until mock-up |
| R16 cab | 2.8 kW cooling | 4.5 kW | 38 % | Pass by calculation |
| R17 ROPS / FOPS | 167 mm / 35 mm | 362 / 210 mm | 54 / 83 % | Pass by calculation; **real roll not survivable, open** |
| R18 noise, dust | 74-79 dB(A), 27 ug/m3 | 80, 100 | 1-6 dB, 73 % | Pass if assumptions hold |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction; may cost cutting hours |
| R19 / R27 | 21-24 s; 25-29 slow | 30 s | 3-17 % slow | Pass by estimate; drill needed |
| R24 | 4.38 m from the face | outside cut zone | - | Pass with the face rule |
| R26 / R28 | Methods defined | - | - | Drill and friction test needed |
| Mass | 2 389 kg | 2 400 | 0.5 % | Pass, no growth left |

## 10. +/-20 %
| Change | Result |
|---|---|
| ROPS loads +20 / -20 % | Finite element 196 mm, passes; hand longitudinal use 1.14 / 0.76 |
| FOPS energy +20 % | 39 mm, passes |
| Escape steps +20 / +50 % | Passes; **fails at +50 %** (32-36 s) |
| Force swing 25 to 50 % | Cutting hours fall to 3.6, or 1.2 at fixed 65 rpm |
| Cab mass +20 % | 2 867 kg, **over budget** |

## 11. Change requests, assumptions, next step
- **CR-D5 (E):** pair corner controllers diagonally; add the uphill-shift check to SF04; add an uncrewed slope-trial mode.
- **CR-D6 (B, C):** fixed arm reliefs at the M1 pressure; hip reliefs within 5 %; drum speed 45-65 rpm.
- **CR-D7 (A):** right-hand walkway and ladder between R2 and R3, about 100 kg from the access budget; clash with the rake arm not checked.

**Assumed:** protected-volume size, rigid roll, cutter noise, dust, stiffness, damping, force content, step times, common-cause share.
**TO VERIFY first:** ISO 13849-1, 12117-2 and 3164 text; relief tolerance; cutter force spectrum; key-lock outdoor ratings; tube size in S355NH; approved-body view on Annex IV.
**Next step:** put section 2 to a chartered engineer and section 3 to an assessor before E and B freeze their designs. In parallel, build a plywood cab for timed drills.
