# Package D: cockpit and safety
Params P2-0.8, INTERFACES P2-1.9. Loads at the 76.5 t ceiling; sliding also at the lightest cutting mass, 72.7 t. Run every other `*.py` here first (each 1-70 s; `rops_fe.py` takes `base`, `plus20` or `t10`), then `calc.py` (1 s). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer, assessor or approved body.**

## 1. Decisions
- **OPEN RISK FOR THE CLIENT: nobody can be shown to survive a roll down a 25 deg slope with the cab downhill.** The cab edge would take up to 1 580 kJ and the frame can absorb 362 kJ. Until section 2's conditions are met, **no one rides on slopes above 10 deg**. Money does not change this.
- **NEW OPEN ITEM: one gait computer fault can lower several standing legs at once.** The trip that catches it must be **PL e and must not take its reference from the gait computer.** Today it does.
- **Load holding is PL e per leg, and also PL e per machine for two neighbouring legs.** Losing any one leg needs only PL d per machine.
- **One arm feed spool jamming while moving: PL d is right,** with the second supply shut-off you have accepted.
- **280 bar reach limit: PL d. Wind limit: PL c, not met yet,** because there is only one sensor and it only warns.
- **Seven legs on 25 deg: the machine stays put by calculation. Its recovery is not demonstrated.** Nobody is to be on board there.
- **Change the picks when the push reaches 1.2 times the chain force.**
- **People:** a fenced zone with trapped keys and a radio stop is enough for the trial area. It is **not** enough for normal quarry work.
- **The cab meets the ISO 3471 and FOPS level II loads by calculation,** at 2 397 kg against 2 400.

## 2. Protective structure (R17) and roll-over
Frame: RHS 200 x 120 x 12.5 in S355NH, four posts with roof and floor rings, and a 10 mm roof plate. Loads are the crawler row above 59.5 t at 76.5 t.

| Load, in order | Required | Hand calculation | Finite element |
|---|---|---|---|
| Lateral force | 765 kN | 926 kN plastic load | 1 054 kN reached |
| Lateral energy | 155 kJ | met at 176 mm | met at 168 mm |
| Vertical | 1 500 kN | 10 472 kN squash | held |
| Longitudinal | 612 kN | 637 kN, only 4 % spare | held at 23 mm |

- **Operator space.** A post reaches the operator's protected volume at 362 mm of roof movement. Most of that volume's dimensions are assumed; only the 270 x 330 mm head size was read.
- **Model limits.** Beam posts, shell roof, pinned at four corners; yield cut to 0.875 to correct the element. Welds, mounts and floor plate are not modelled.
- **Roof, 11.6 kJ.** It dents 35 mm with 210 mm available. That equals 985 kg falling 1.2 m, but only 118 kg falling 10 m.
- **Mounts.** 870 kN pull and 316 kN shear per corner; four M30 class 10.9 bolts are used to 0.74.

### What happens in a roll
Rigid body, hard ground; legs and boom do not crush (A). On 25 deg with the cab downhill, its edge hits at 6.7 m/s with up to 1 580 kJ; on 15 deg, 1 169 kJ. With the cab uphill the boom lands first and the cab takes 232 kJ. With all feet holding, the machine tips only at 61 deg of lean. A roll therefore needs lost ground or two lost legs on one side or end.

### Operating controls until the risk is closed
1. **No crew above 10 deg.** Slope trials are uncrewed, by pendant from outside the zone with the cab locked empty (EX5, PL d, in E's design).
2. **Crewed walking on 10 deg or less, and only after SF02b (section 3) is shown on the rig.** If a corner pair fails there, the frame corner lands at about 25 deg of lean. That is a hard drop, not a roll (static geometry only).
3. **Cab on the uphill side** when crossing a slope; face up or down it where possible. Lean trip (section 3), a slope limit from measured friction, and no walking without the full landing test.
4. **Edge line** set by the geotechnical engineer, nobody below the machine, and a four-point belt interlocked with walking and cutting.
5. **Seven-leg walking** only up to 10 deg, crew off, to reach a safe place (section 6).

### What would have to be true for a chartered engineer to accept it
- **Prevention:** no single fault can cost two legs on one side or end; SF01-03 reach PL e with an assessor's report; the one-leg-lost test is passed on 25 deg, uncrewed, with the machine moving.
- **Ground:** each route is surveyed and proof-loaded, so losing two feet at once is not credible.
- **Protection:** a roll simulation with crushing legs, checked by a test, puts no more than 290 kJ into the cab. That is **82 % less** than the rigid result. Otherwise a stronger roll bar on the torso must land first.
- **Standards:** the ROPS case is agreed and one frame has passed a physical test. ISO 3471 excludes excavators and does not mention legged machines. ISO 12117-2 stops at 50 t; its commonly quoted form gives 402 kN and 165 kJ at our mass (not read, TO VERIFY). Proposal: apply the higher of both.
- **Client:** the remaining risk is accepted in writing. Without all five, no crewed walking on 25 deg.

## 3. Lean limit and required levels
**Lean limit: closed.** The trip is 21 deg and the uphill shift 0.20 m, with a trip at 0.16. With both sensors wrong at once (true lean 21.8 deg, shift 0.134 m) and one leg lost, the worst hip reaches 305 bar in package E's model and 301 in mine. Reliefs open at 332 or more. Margin left is 0.15 m (E) or 0.28 m (mine).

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
| **5. Wind limit (SF20)** | S2 F1 P1 | **c** | one sensor, alarm only | **Not met** |
| One leg loses sideways hold (SF02a) | S2 F2 P1 | d | 3.7e-8 | Pass |

**1. Several legs lowered by one fault.** While a standing leg moves, both of its holding stages are open by command. A wrong gait computer can then sink several legs, neighbours included, by 18 to 30 mm before the valves shut in 85-112 ms (my estimate, high side). Two sunk neighbours carry nothing until the body leans up to 1.5 deg more. If the valves shut, the legs catch it; I have not calculated that impact. If they do not, the machine falls. The gait computer is an ordinary computer, so I allow no reduction.
- **The trip must run in both supervisor sets on their own data:** joint angles, tilt and foot loads, against limits stored there. It checks sinking speed, lean speed and whether the distance between standing feet changes. A value the gait computer sent may only be a second check.
- **It must cover yaw too.** With one side's yaw free, 53 % of positions have no balance. The claim that no shared part can do this holds only for locked legs.
- **No crew walks at any slope until this is shown on the rig,** because a corner pair also tips the machine on the level (-0.21 m).

**2. Per leg or per machine? Both.** The hazard is the machine falling, so the count is for the machine. It is designed to stand without any one leg (0.35 m left at the trip), but not without two neighbours (-0.74 m). So "any one leg" may be PL d, while "two neighbours" must be PL e. This credit fails if the foot stands beyond the reach limit, so SF19 is part of it. I do not use it to lower the level of a single leg.

**3. Jammed feed spool.** If the check misses the jam, B's caps hold 25 mm/s and the PL e force limiter still holds 130 kN (E) or 126 (my run). The lightest machine slides from 145 kN and tips from about 264. So the crew stays protected, which is why P1 applies.
- **Is the second shut-off needed? Yes, but for the force limiter, not for the jam.** AV1 and AV2 are already shut while cutting, so today only one channel stops the feed quickly. At 81 ms my run gives 132 kN, and review C finds up to 144 in the stiffest pose. Each channel needs its own *supply* valve and coil supply.
- **Three spools at once is a credible single cause** (dirty oil, or a shared supply), at about 1.5e-8 to 8e-8 per hour (A). But dirt holds spools where they are, so the feed normally stays near 20 mm/s. All three fully open needs a wrong command, which the PL e speed trip holds to 140 kN. The jam case, 145 to 155 kN, can slide the machine but not tip it. Keep the check before each cut, fine filters with a dirt alarm that stops cutting, and separate coil supplies.
- **Do not raise the caps to 30 mm/s (C's request) without a new check:** one jam gives 131 kN, but three give 152 to 164.

**4. Reach limit.** The graph alone gives e. The limit matters only if a leg is also lost, so I lower it one level (S-D29). Both together come to about 5e-10 per hour with a yearly test. Conditions: planned footholds stay below 243 bar anyway, reach is checked against pressure, and no crew above 10 deg.

**5. Wind.** Two sensors of different type, one on a mast above the cab and one at the rear, read as a 3 s gust. Losing one, or a lasting 3 m/s difference, stops work.

| Work | Warn | Stop | What happens |
|---|---|---|---|
| Walking | 16 m/s | 20 m/s | Finish the step, square stop, lock; lock at once at 25 |
| Cutting, sharp picks / picks at the change limit | 15 / 10 m/s | 19 / 13 m/s | Chain stops, arm backs off |

Restart after 10 minutes below the warning level. No slope walk starts if gusts over 16 m/s are forecast; in storms, park square on a level bench. My count of the side area, 39.8 m2, confirms E's 40.

**Pick-change rule.** Sliding factor in any direction, lightest machine, limit 1.3 (R13):

| Push / chain force | 1.0 (sharp) | 1.2 | 1.35 | 1.5 (worn) |
|---|---|---|---|---|
| Sliding factor | 1.47 | **1.37** | 1.29 | **1.22, fails** |
| Wind that uses up the rest | 19 m/s | 13 | 0 | 0 |

Both forces are already measured. **At 1.2 (62 kN push at 52 kN chain force, 10 minute mean) finish the pass and change the set. At 1.3 cutting stops.** If the pins read 6 kN low, 1.2 is really 1.32, still under the 1.34 limit. Also gauge the picks each shift and replace any broken or missing pick at once. The wear length in mm must come from KEMROC (TO VERIFY).

**A leg lost suddenly, 485 kN.** The structure reaches 88 % of an accidental limit (A; its factors are TO VERIFY). In gait poses the next leg sinks 1 mm (B) or 2.8 mm (review C) and holds. At the worst reach it may keep sinking, so the reach limit is essential. Reliefs must shut again at 95 % of opening. Parts rated 350 bar see up to 394. Afterwards: stop, and crack-test the parts A lists before walking.

## 4. Operator space and view (R01)
- **Fit.** 1.70 x 1.40 x 1.75 m outside, 1.00 m clear width, 1.65 m floor to roof. The 5th-95th percentile fit needs a mock-up. Seat and controls roll +/-12 deg, so the felt lean falls from 20 to 8 deg. Four-point belt with one-hand release.
- **Glazing.** Polycarbonate with an ISO 10262 level II front guard.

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

**Vibration.** The machine rocks at about 1.4-3.5 Hz, and the drum turns at 1.08 Hz with harmonics in that band. If the cutting force swings by 25 % (A), all 4.8 h of cutting are allowed. At 50 % it is 1.2 h at a fixed 65 rpm, or **3.6 h** at the best speed between 45 and 65 rpm. **Restriction:** a seat meter stops cutting at the daily dose: 0.56 m/s2 allows 4.8 h, 0.7 allows 3.1, 0.9 allows 1.9.

**Failed door seal: fixed by design.** A second seal and a boost blower hold 28 Pa at four times the allowed leak. Below 20 Pa the cutter stops within 1.5 min. Without them silica could reach 1 187 ug/m3.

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
- **Crew:** none on board above 10 deg. If someone is, stay belted until the display shows all legs locked, unless there is fire. Leave by the rear door and the open ladder, or the hatch line, in a harness. Walk uphill or sideways, never below. Slow steps take 33-36 s, so the 30 s escape is not shown on a slope.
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
| **e** | SF01 leg release; SF02 load holding; **SF02b unplanned leg movement (open)**; SF03 landing proof; EX4 feed force; EX6 feed speed |
| **d** | SF02a yaw hold; SF04 lean and shift; SF05 start; SF06 emergency stop; SF07 operator belted; SF08 cutter stop; SF09 empty zone; SF10 slew; SF11 slip; SF12 slope; SF13 arm holding; SF14 fire; SF15 dead-leg release; **SF19 reach limit**; EX1 maintenance key; EX2 exclusion key; EX3 radio stop; EX5 uncrewed trial mode; **EX6a jammed spool in motion** |
| **c / b** | SF16 foot cameras, SF17 seat levelling, **SF20 wind** / SF18 cab air |

## 8. Risk results and law
`fmea.csv` has 52 failure modes and `risk_register.csv` 49 hazards. Scores are my judgement and need a team review. **Still high (FMEA score of 1 000):** roll with the cab downhill 160, ground collapse 120, bench edge 100, rock over 11.6 kJ 100, foot slip 96, recovery on 25 deg 96. Thirteen rows stay at 80 or more. Early relief opening is closed. New: sudden leg loss, several legs lowered at once, both safety sets wrong together.

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even self-built. The research exclusion covers temporary laboratory use, not a quarry |
| Regs 10-12, Annex IV | ROPS, FOPS, person detection and safety logic units are listed and need an approved body without a designated standard. Annex I 3.4.3-3.4.4 ask for tests of each structure type. Parts built into our own machine: TO VERIFY |
| SI 2026/867, from 20 January 2027 | Great Britain also accepts the EU route under Regulation 2023/1230 |
| Quarries Regs 1999/2024 regs 12-15, 18, 22, 30-34; PUWER 1998/2306; LOLER 1998/2307 | User duties, lifting, faces, benches, rescue, permits, danger areas, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677, Pressure Systems 2000/128 reg 8 | Section 5 limits; accumulator examination scheme probably needed (TO VERIFY) |

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R17 ROPS / FOPS | 168 mm / 35 mm | 362 / 210 mm | 54 / 83 % | Pass by calculation; **real roll not survivable, open** |
| R18 noise, dust | 74-79 dB(A), 27 ug/m3 | 80, 100 | 1-6 dB, 73 % | Pass if assumptions hold |
| R18 vibration | 0.5 m/s2 by cut-off | 0.5 | 0 | Pass by restriction; may cost cutting hours |
| R19 / R27 | 22-24 s; 27-29 slow | 30 s | 4-11 % slow | Pass by estimate, nearest open ladder; drill needed |
| R24 | 4.38 m from the face | outside cut zone | - | Pass with the face rule |
| EX4 / EX6 / EX6a feed safety | e / e / d by numbers | e / e / d | 35-77 % | Pass on paper, second supply valve fitted |
| **SF02b several legs lowered** | trip uses the wrong reference | e | - | **Not met** |
| **SF20 wind stop** | one sensor, alarm only | c | - | **Not met** |
| Lean trip, both sensor errors | 305 bar | 332 bar | 8 % | Pass |
| R13 sliding, worn picks | 1.37 at the change limit; 1.22 worn | 1.3 | 5 %; -6 % | Pass with the pick rule |
| R26 on 25 deg | stands; recovery is a method only | recovered | - | **Not demonstrated** |
| R01 / R28 | Methods defined | - | - | Mock-up, friction test needed |
| Mass | 2 397 kg | 2 400 | 0.1 % | Pass, no growth left |

## 10. +/-20 %
ROPS loads: finite element 197 mm, passes; the hand method is 15 % over lengthways. FOPS energy: 39 mm, passes. Escape steps pass, but **+50 % fails** (33-37 s). Cab mass: 2 876 kg, **over budget**.

## 11. Better if money allows
Costs (GBP) and masses are judgement. None is in the frozen design, and **none of it removes a safety condition.**
- **Buy first: more testing** (2-4 M): three frames broken, a full-size roll test, leg and valve rigs, a cab mock-up on a motion table. Only testing can close most open items.
- **Buy second: a remote cab for slopes** (1-2 M, about 50 kg). It takes the person out of the roll-over risk.
- **Then:** active seat platform (150-300 k, 150-300 kg); second camera set with radar and thermal (100-200 k, 40 kg); second fire system and fire wall (80-150 k, 250 kg); worn tags plus radar (300-500 k, 60 kg).
- **Roll frame 0.45-0.75 m outside the cab** (1-2 M, 4.2-5.4 t). On paper it could take the first 1 580 kJ impact at 1 510-2 850 kN. It is not proof of survival: three more impacts follow, the last above 3 100 kJ. It also does not fit, with only 2.8 t left between ready mass and the 76.5 t ceiling.

## 12. Change requests, assumptions, next step
CR-D5 to D10 are applied. New:
- **CR-D11 (E, B):** unplanned-movement trip SF02b at PL e, own reference, yaw included; recalculate and show it on the rig.
- **CR-D12 (B, E):** second *supply* valve for the feed with its own coil supply. Review C estimates 12 kg, which puts the central valves 9 kg over budget (lead).
- **CR-D13 (E):** second wind sensor of another type, with automatic stop at PL c; wind limit tied to pick wear.
- **CR-D14 (C, E):** pick rule in the controls, with its stop; wear gauge from KEMROC.
- **CR-D15 (A, C):** check the hitch and arm once at 155 kN. **CR-D16 (B):** makers to accept 394 bar peaks; reliefs to shut at 95 %.
- **From A:** my left ladder gets the same alarm latch and damper (in `bom.yaml`). Between -15 and -35 deg slew the new step hangs over up to 18 % of the left ladder landing, so the drills must include that.

**Assumed (main ones):** protected-volume size, rigid roll, cutter noise and dust, force swing, step times, shared-cause share, failure rates, wind shape factor. **TO VERIFY first:** ISO 13849-1, 12117-2, 3164; cutter force spectrum; key-lock ratings; approved-body view.

**Next step:** put section 2 to a chartered engineer and section 3 to an assessor before the machine is built. Build a plywood cab for drills.
