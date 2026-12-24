# Package D: cockpit and safety
Params P2-0.6, INTERFACES P2-1.5, machine 76 507 kg. Run `stability_d.py` (65 s), `lean_w4.py` (50 s), `yaw_free.py` (70 s), `vibration.py` (1 s), `visibility.py` (8 s) and `rops_fe.py base|plus20|t10` (70 s each), then `calc.py` (3 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer, assessor or approved body.**

## 1. Decisions
- **OPEN RISK FOR THE CLIENT: nobody can be shown to survive a roll down a 25 deg slope with the cab downhill.** The cab edge would take up to 1 636 kJ and the frame can absorb 362 kJ. Until section 2's conditions are met, **no one rides on slopes above 10 deg**. Money does not change this.
- **Three rulings on required levels (section 3):** feed-force limiter **PL e**; feed-speed trip **PL e**, not d; sideways (yaw) hold of a leg **PL d is justified**.
- **Lean trip: lower it from 22 to 21 deg (CR-D8).** At 22 deg, a sensor error in lean or uphill shift can bring the last legs to 338-339 bar after a leg loss. Their reliefs may open at 332. Acceptable for uncrewed trials, not with a crew.
- **SF01, SF02 and SF03 stay at PL e.** E reaches it by numbers; an assessor must confirm it.
- **Escape: the rear door is now the main route.** The left door works only near slew 0, so it is no longer counted at other angles.
- **People:** a fenced zone with trapped keys and a radio stop is enough for the trial area. It is **not** enough for normal quarry work.
- **The cab meets the ISO 3471 and FOPS level II loads by calculation,** at 2 397 kg against 2 400.

## 2. Protective structure (R17) and roll-over
Frame: RHS 200 x 120 x 12.5 in S355NH, four posts with roof and floor rings, and a 10 mm roof plate. Loads are the crawler row above 59.5 t at 76 507 kg.

| Load, in order | Required | Hand calculation | Finite element |
|---|---|---|---|
| Lateral force | 765 kN | 926 kN plastic load | 1 054 kN reached |
| Lateral energy | 155 kJ | met at 176 mm | met at 168 mm |
| Vertical | 1 500 kN | 10 472 kN squash | held, 10 mm more drop |
| Longitudinal | 612 kN | 637 kN, only 4 % spare | held at 23 mm |

- **Operator space.** A post reaches the operator's protected volume at 362 mm of roof movement. Most of that volume's dimensions are assumed; only the 270 x 330 mm head size was read.
- **Model limits.** Beam posts, shell roof, pinned at four corners. Yield was cut to 0.875 because the element overstated bending strength by 10-14 % in my check. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available. That equals 985 kg falling 1.2 m, but only 118 kg falling 10 m.
- **Mounts.** 870 kN pull and 316 kN shear per corner; four M30 class 10.9 bolts are used to 0.74.

### What happens in a roll
Rigid body, hard ground; legs and boom do not crush (A).

| Slope | Cab downhill | Cab uphill |
|---|---|---|
| 25 deg | cab edge hits at 6.8 m/s, up to 1 636 kJ | boom lands first, cab takes 234 kJ |
| 15 deg | up to 1 218 kJ | stops on boom and knees |

With all feet holding, the machine tips only at 60 deg of lean. A roll therefore needs lost ground or two lost legs on one side or end.

### Operating controls until the risk is closed
1. **No crew above 10 deg.** Slope trials are uncrewed, by pendant from outside the zone with the cab locked empty (EX5, PL d, in E's design).
2. **Crewed work on benches of 10 deg or less.** If a corner pair fails there, the frame corner lands at about 26 deg of lean. That is a hard drop, not a roll (static geometry only).
3. **Cab on the uphill side** when crossing a slope; face up or down it where possible. Lean trip (section 3), a slope limit from measured friction, and no walking without the full landing test.
4. **Edge line** set by the geotechnical engineer, nobody below the machine, and a four-point belt interlocked with walking and cutting.
5. **Seven-leg walking** only up to 10 deg, with the crew off, to reach a safe place. Above that the machine locks and is recovered.
6. **Uphill rope as an option.** Holding a corner-pair loss on 25 deg needs about 229 kN, static. Forestry winches have recorded 296 kN (S-D26). It only works along the fall line.

### What would have to be true for a chartered engineer to accept it
- **Prevention:** no single fault can cost two legs on one side or end; SF01-03 reach PL e with an assessor's report; the one-leg-lost test is passed on 25 deg, uncrewed, with the machine moving.
- **Ground:** each route is surveyed and proof-loaded, so losing two feet at once is not credible.
- **Protection:** a roll simulation with crushing legs, checked by a test, puts no more than 290 kJ into the cab. That is **82 % less** than the rigid result. Otherwise a stronger roll bar on the torso must land first.
- **Standards:** the ROPS case below is agreed and one frame has passed a physical test.
- **Client:** the remaining risk is accepted in writing, with the slope hours stated.

If these cannot be met, crewed 25 deg walking should not go ahead.

### ROPS case
ISO 3471 excludes excavators and does not mention legged machines, but says it may guide others. ISO 12117-2 (excavators) stops at 50 t; I have not read its equations. The commonly quoted form gives 402 kN and 165 kJ at our mass (TO VERIFY). Proposal: apply the higher of both and test one frame to destruction.

## 3. Lean limit and required levels
**Lean limit, 25 deg slope, 0.12 m uphill shift, one leg lost.** Hip reliefs open between 332 and 350 bar.

| Lean to gravity | Margin left | Hip pressure at worst reach, common / my own model |
|---|---|---|
| 20 deg (normal) | 0.29 m | 294 / 303 bar |
| 21 deg (requested trip) | 0.25 m | 310 / 309 bar |
| 21.8 deg (21, lean sensor 0.8 deg low) | 0.22 m | **323 / 315 bar, pass** |
| 22 deg (trip now) | 0.21 m | 326 / 316 bar, pass |
| 22.8 deg (22, lean sensor 0.8 deg low) | 0.19 m | **339 / 321 bar, fail / pass** |
| 22 deg, shift truly 0.074 m at its 0.10 m trip | 0.19 m | **338 (E) / 324 bar, fail / pass** |

**Is 338 bar acceptable? Yes for uncrewed trials, no with a crew.** It needs the lean limit, the shift limit, a two-sigma sensor error and a lost leg together. In the poses actually walked, even both sensor errors at once use only 0.78 of the cylinder limits. But the worst reach can occur on rough ground, so I do not rely on that until a rig proves it. A 21 deg trip gives 322 bar for this case, and 335 with both errors stacked. E must check a 21 deg trip for false stops.

**Leg functions.** E reaches PL e by numbers: SF01 8.5e-8, SF02 8.1e-8, SF03 7.1e-8 per hour. All three drop to d at 95 % coverage or 5 % common cause.
- **Diagonal pairs work.** A lost controller now leaves 0.94 m at 10 deg and 0.29 m at 25 deg. A corner pair left -0.29 and -0.84 m.
- **The lost-leg margin is still not credited.** It is static only. Two legs lost from a shared cause come to 1.3e-8 per hour at a 2 % share (A), and pass 1e-7 at 15 %. Dirty oil still reaches every leg.

**Ruling: yaw hold is PL d (S2, F2, P1).** A leg that loses its sideways hold does not drop. It still carries its weight, so the support area stays the same. My limit-load check on 25 deg (`yaw_free.py`: static, flat ground, friction 0.7) shows what the other legs then need:

| Yaw hold lost on | Share of cylinder limits needed | Holds? |
|---|---|---|
| none / one leg | 0.30 / 0.44 (0.56 at friction 0.6) | Yes |
| both legs of a corner | 0.89 | Yes, just |
| four legs of one side / all eight | none possible in 58 / 100 % of positions | **No** |

Compare hip or knee hold: losing a corner pair tips the machine. PL d holds only if the yaw valves shut by spring, walking stops on a yaw fault, and no shared part serves one whole side. A yaw joint driven the wrong way can drag a loaded foot. A leg it strikes can resist 379 kNm against 330, but the impact is not calculated.

**Ruling: feed-force limiter (EX4) is PL e (S2, F2, P2).** The force peaks in under 0.1 s and nobody can react. The machine slides from 155 kN and can tip from 282 kN in the worst direction.

| Case | Force | Result |
|---|---|---|
| Limiter works, feed 20 mm/s, 100 ms (E) | 133 kN | Below M2 (141) |
| Feed stop fails, speed cap holds, reliefs act (C) | 172 kN | Slides, does not tip |
| **Limiter works, speed cap has failed, 110 mm/s (C)** | **302 kN** | **Can tip** |
| Arm valve jammed open, 110 mm/s (E) | 330 kN | Can tip |
| Reliefs only: pulling back (C) / worst pose (B) | 470 / 523 kN | Slides / can tip |

**Is it enough? Yes, if:** B adds the second arm shut-off (CR-E12; without it, PL d); the pins reach 300 years a channel; the pull-back lock-out runs in the HIMatrix units; 100 ms is measured on the real arm; and an assessor accepts that the same units guard legs and arm. E then has 8.8e-8 per hour, 12 % below the limit, or 4.7e-8 with 300-year pins. Reliefs are a second layer with no credit. Pushes on the arm behind the pins are not sensed.

**Ruling: the 24 mm/s feed-speed trip is PL e, not d.** E argues that it matters only after a feed valve has jammed. But one ordinary spool or software fault is enough, the next hard band follows within seconds, and the force limiter alone then lets 302 kN through. E now has PL d, 7.1e-7, so this is **not met**. PL d is acceptable only if a fixed orifice in the cutting feed line makes more than 24 mm/s physically impossible. I prefer the orifice.

**Package B's valve-fault claim: confirmed on the current circuit.** At 100 ms a 197 / 124 kN leg keeps 78 / 72 % of its load on normal ground and 57 / **46 %** on bare rock. At 85 ms it is 64 / 54 % on rock, and at 200 ms 14 / 0 %. **Design to 46 %, and prove the 100 ms closing time.**

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up. Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release.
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
| Cooling (R16 cab) / 24 V supply | 2.8 / 5.3 kW | 4.5 / 6 kW | Pass |

**Vibration.** The machine rocks at about 1.4-3.5 Hz, and the drum turns at 1.08 Hz with harmonics in that band.

| Cutting force swing, energy at drum speed and 2-3 times it (A) | A(8) at 65 rpm | Cutting allowed | A(8), best speed 45-65 rpm | Cutting allowed |
|---|---|---|---|---|
| 25 % | 0.49 | 4.8 h (all) | 0.35 | 4.8 h |
| 50 % | 0.89 | 1.2 h | 0.56 | **3.7 h** |

- **Drum speed is adjustable from 45 to 65 rpm** (applied). Set it away from the resonance measured on each bench.
- **At full resonance only 0.7 h is allowed.** A softer seat was calculated and rejected: it amplifies drum-speed motion by 1.16 or more.
- **Restriction:** a seat meter stops cutting at the daily dose. Measured 0.56 m/s2 allows the full 4.8 h, 0.7 allows 3.1 h, 0.9 allows 1.9 h. Two operators sharing a shift may each take 0.86.

**Failed door seal: fixed by design.** Alone it would give 237-1 187 ug/m3. A second seal and a 180 m3/h boost blower now hold 28 Pa even at four times the allowed leak. If pressure still falls below 20 Pa, the cutter stops within 1.5 min, adding 4 ug/m3 to the shift average. Then work stops until repaired.

## 6. Escape, fire, rockfall, recovery, ice
**Escape (R19, R27).** Package A is right that the left ladder head is under the cab at positive slew. I also found that the left door opens 0.13 m outside the walkway at slew 0, and 0.45 m past its front end at -20 deg. So it counts only from -5 to 0 deg. A **rear cab door** (0.6 x 1.3 m) now replaces the push-out window.

| Route | Open at slew | Base | +20 % | +50 % |
|---|---|---|---|---|
| **Rear door, left ladder** | -40 to 0 deg | 22-23 s | 27-28 | 33-34 |
| **Rear door, right ladder** | 0 to +40 deg | 23-24 | 28-29 | 35-37 |
| Roof hatch and descent line | all | 23 | 28 | 34 |
| Left door and ladder | -5 to 0 deg | 21 | 25 | 32 |
| Machine on its side: roof hatch, 0.6-1.7 m up | - | 23 | 28 | - |

- **Two separate ways out exist at every slew angle:** rear door and roof hatch. The rear door faces the engine, so the hatch is the way out of a fire there.
- **Needed:** a step from the torso ledge (z 2.95 m) to the hip frame (2.13 m), and a walk-on cover over the valves on the crossing. A and B must check the clash (CR-D10).
- **Limits.** From -30 to -40 deg the right ladder takes 25-26 s, or 30-31 slowed, so it is only a second choice. Both ladders must drop by themselves: dropping one by hand takes the slowed time to 31 s, which fails. A lamp shows which ladder is open.

**Restriction:** no crewed operation until timed drills at -40, 0 and +40 deg slew give 25 s or less. My step times are estimates.

**Fire.** A burst rail hose feeds 16-19 l, about 700 MJ. A broken tank line would add 480 l, or about 20 l with the agreed shut-off valves. Linear heat and optical detection releases agent automatically in the engine and valve bays; candidate Dafo Forrex, quantity from the maker.

**Rockfall (R24).** At the 6 m cut the cab is 4.38 m from the face: outside the cut zone but inside the 5.7 m catch width. Inspect each shift, cut from the top down, leave no undercut, and refuse loose slabs taller than 4.7 m.

**Recovery (R26).** One leg at a time from B's outside port, with hand pump, trapped key and frame stands. Pull is 525 kN on the level and 793 kN up 25 deg.

**Ice and wet (R28).** The slope limit is 25 deg at friction 0.6, 21 at 0.5, 17 at 0.4 and 7 at 0.15. Do not cut below 0.55.

## 7. People and safety functions
**Decision on SF09.** For one prototype in a fixed trial area, a fence with trapped keys is a sufficient main measure, because it does not depend on detecting anyone. It works like this:
1. The machine stops and the master key is taken from it. That kills walking, slewing and cutting (EX2).
2. The key opens the gate. Each person takes a personnel key; the master key stays trapped until all are back.
3. The operator goes in last, locks the gate from inside, and carries the master key to the machine.
4. A zone controller outside does the head count and holds a radio stop. A 10 s sounder precedes motion.

**Equipment:** Fortress Interlocks amGardpro or mGard gate locks and key exchange (maker claims PL e; outdoor rating TO VERIFY), and Cattron Safe-E-Stop (SIL 3; IP67 or IP30 depending on the page). Blaxtair cameras warn only. Set the fence beyond the measured throw distance; start at 50 m (A).

**What remains:** a missed person, a climbed fence, a copied key, a radio blind spot. **Work outside a fence stays at 10 of 25 and is not permitted** until a proven detection system exists.

| PL | Functions (`safety_functions.csv`) |
|---|---|
| **e** | SF01 leg release; SF02 load holding; SF03 landing proof; **EX4 feed force; EX6 feed speed. Assessor needed** |
| **d** | SF02a yaw hold; SF04 lean and shift; SF05 start; SF06 emergency stop; SF07 operator belted; SF08 cutter stop; SF09 empty zone; SF10 slew; SF11 slip; SF12 slope; SF13 arm holding; SF14 fire; SF15 dead-leg release |
| **d** | EX1 maintenance key; EX2 exclusion key; EX3 radio stop; EX5 uncrewed trial mode |
| **c / b** | SF16 foot cameras, SF17 seat levelling / SF18 cab air |

## 8. Risk results and law
`fmea.csv` has 46 failure modes and `risk_register.csv` 46 hazards. Scores are my judgement and need a team review. **Still high (FMEA score of 1 000):** roll with the cab downhill 160, ground collapse 120, bench edge 100, rock over 11.6 kJ 100, foot slip 96. Eleven rows stay at 80 or more. New ones are early relief opening (closed by CR-D8), the HIMatrix units all wrong together, and seven-leg walking.

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even self-built. The research exclusion covers temporary laboratory use, not a quarry |
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units are listed and need an approved body without a designated standard. Annex I 3.4.3-3.4.4 ask for tests of each structure type. Parts built into our own machine: TO VERIFY |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| Quarries Regs 1999/2024 regs 12-15, 18, 22, 30-34; PUWER 1998/2306; LOLER 1998/2307 | User duties, lifting, faces, benches, rescue, permits, danger areas, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677, Pressure Systems 2000/128 reg 8 | Section 5 limits; accumulator examination scheme probably needed (TO VERIFY) |

**Sign-off:** chartered mechanical and geotechnical engineers, functional safety assessor, approved body, pressure-system competent person, fire-system maker.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R17 ROPS / FOPS | 168 mm / 35 mm | 362 / 210 mm | 54 / 83 % | Pass by calculation; **real roll not survivable, open** |
| R18 noise, dust | 74-79 dB(A), 27 ug/m3 | 80, 100 | 1-6 dB, 73 % | Pass if assumptions hold |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction; may cost cutting hours |
| R19 / R27 | 22-24 s; 27-29 slow | 30 s | 4-11 % slow | Pass by estimate, nearest open ladder; drill needed |
| R24 | 4.38 m from the face | outside cut zone | - | Pass with the face rule |
| EX4 force limiter / EX6 speed trip | e by numbers / d | e / e | 12 % / - | Pass on paper with CR-E12 / **Not met** |
| Lean trip with one sensor error | 339 bar at 22 deg; 323 at 21 | 332 bar | -2 %; 3 % | **Fail at 22, pass at 21** |
| R01 / R26 / R28 | Methods defined | - | - | Mock-up, drill, friction test needed |
| Mass | 2 397 kg | 2 400 | 0.1 % | Pass, no growth left |

## 10. +/-20 %
ROPS loads +20 %: finite element 197 mm, passes; the hand method is 15 % over on longitudinal force. FOPS energy +20 %: 39 mm, passes. Escape steps +20 % pass, **+50 % fail** (33-37 s). Force swing 25 to 50 %: cutting falls to 3.7 h, or 1.2 h at fixed 65 rpm. Cab mass +20 %: 2 876 kg, **over budget**.

## 11. Better if money allows
Costs and masses are judgement. None is in the frozen design, and **none of it removes a safety condition.** Only 3 kg is left in the cab budget.

| Option | What it improves | Rough cost, GBP | Added mass |
|---|---|---|---|
| **1. Drive slopes from a remote cab** | Removes the person from the roll-over risk; does not protect the machine | 1-2 M | about 50 kg |
| 2. Roll frame round the cab | First impact of a 25 deg roll, see below | 1-2 M with tests | 4.4-5.6 t |
| 3. Active cab or seat platform | May hold vibration under 0.5 without cutting limits; must be tested at 1-4 Hz | 150-300 k | 150-300 kg |
| 4. Second camera set, radar and thermal | Sight in dust and dark; one full set can fail | 100-200 k | 40 kg |
| 5. Second fire system, fire wall behind the cab | Rear door stays usable longer; one system can fail | 80-150 k | 250 kg |
| 6. Worn tags plus radar around the machine | Second layer behind the fence; a step towards work outside it | 300-500 k | 60 kg |
| **7. More testing** | Three frames broken, a full-size roll test, a leg and valve rig, a cab mock-up on a motion table | 2-4 M | none |

**Buy 7 and 1 first:** only testing can close most open items.

**What could survive the 1 636 kJ impact?** (It was 1 614 at the earlier mass.) Force is energy x 1.25 divided by the distance the structure may crush.

| Structure | Crush, m | Force; mean deceleration | Mass |
|---|---|---|---|
| Today's cab | 0.36 | 1 054 kN | 975 kg frame; absorbs 22 % |
| Same shape, S690 steel, 5.4 x stronger | 0.36 | 5 650 kN; 7.5 g | 2.5 t frame, plus mounts for 4 660 kN each |
| Roll frame 0.45 m outside the cab | 0.61 | 2 970 kN; 3.7 g | 3.7 t; 5.6 t with torso reinforcement |
| Roll frame 0.75 m outside the cab | 0.99 | 1 570 kN; 2.0 g | 2.9 t; 4.4 t with reinforcement |

- **On paper, a separate roll frame could take the first impact** and leave the operator space intact. A crushable pad on today's cab would need to be 2.3 m deep.
- **It is not proof of survival.** The roll goes on to three more impacts, the last near 3 100 kJ on the uphill knees. Hits from the front, side rocks and a second turn are not covered. Steel this strong may crack at such bending.
- **It does not fit the frozen machine.** With the trip at 21 deg and a lean sensor error, the legs can take only 2.2 t more, before counting the higher centre of mass. The wide frame also has to clear legs, ladders and transport width.

## 12. Change requests, assumptions, next step
CR-D5 to D7 are applied. New:
- **CR-D8 (lead, E, B):** lean trip at 21 deg, as it covers either sensor error; check for false stops.
- **CR-D9 (E, B, C):** feed-speed trip at PL e, or a fixed orifice; EX4 conditions in section 3.
- **CR-D10 (A, B):** step, walk-on cover, self-dropping ladders with lamps, and a rear cab door; about 70 kg from the access line (estimate). A's right-hand ladder set is now out of my `bom.yaml`.

**Assumed:** protected-volume size, rigid roll, cutter noise, dust, stiffness, damping, force content, step times, common-cause share. **TO VERIFY first:** ISO 13849-1, 12117-2, 3164; cutter force spectrum; key-lock ratings; tube size in S355NH; approved-body view.

**Next step:** put section 2 to a chartered engineer and section 3 to an assessor before the machine is built. Build a plywood cab for timed drills.
