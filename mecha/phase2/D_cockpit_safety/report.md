# Package D: cockpit and safety
Params P2-0.3. Reproduce with `python calc.py` (25 s), `python visibility.py` (5 s) and `python rops_fe.py base|plus20|t10` (60 s each, CalculiX). Sources (S-D#) are in `sources.md`. **Everything here is calculated. Nothing has been built, tested or agreed with an engineer or approved body.**

## 1. Decisions
- **The cab meets the ISO 3471 and FOPS level II loads by calculation**, at 2 373 kg against 2 400. Neither standard covers a legged machine.
- **A real roll down a 25 deg slope is worse than the standard.** If the cab side is downhill, the cab edge hits with up to 1 557 kJ. The frame can absorb about 362 kJ. Survival cannot be claimed, so the design must prevent the roll.
- **The leg-loss case has almost no margin on 25 deg.** The worst surviving leg needs 343 bar and its relief is set at 350. A relief opening 5 % low would let a second leg sink. See CR-D1.
- **Level the seat, not the cab.** The seat and controls roll by +/-12 deg. This cuts the sideways lean from 20 to 8 deg for 120 kg.
- **19 cameras are needed.** The operator cannot see any right-hand foot directly.
- **Escape:** left door to the ground in 24 s, roof hatch in 29 s (estimates; limit 30 s). The rear window is a third way out.
- **Three safety functions need PL e**, twelve PL d, two PL c and one PL b (section 7).

## 2. Protective structure (R17)
Frame: RHS 200 x 120 x 12.5 in S355NH, four posts with roof and floor rings, and a 10 mm roof plate. Loads are the crawler row above 59.5 t at 75 590 kg.

| Load, in order | Required | Hand calculation | Finite element |
|---|---|---|---|
| Lateral force | 756 kN | 926 kN plastic load | 1 053 kN reached |
| Lateral energy | 153 kJ | met at 174 mm | met at 166 mm |
| Vertical | 1 482 kN | 10 472 kN squash | held, 10 mm more drop |
| Longitudinal | 605 kN | 637 kN | held at 22 mm |

- **Operator space.** A post reaches the operator's protected volume at 362 mm of roof movement, so 166 mm leaves 196 mm. The volume is taken upright. Most of its dimensions are assumed; only the 270 x 330 mm head size was read.
- **Finite-element model.** Beam posts and shell roof, pinned at four corners. Yield was cut to 0.875 of nominal because the box-beam element overstated bending strength by 10-14 % in my own check. Welds, mounts and the floor plate are not modelled.
- **Roof (FOPS level II, 11.6 kJ).** The plate dents 35 mm with 210 mm available. That energy equals 985 kg falling 1.2 m, but only 118 kg (a 0.36 m cube) falling 10 m.
- **Mounts.** Each corner sees 869 kN pull and 316 kN shear at 1.2 overstrength. Four M30 class 10.9 bolts per corner are used to 0.74. The torso must take these forces (package A).
- **Option.** A 10 mm wall also passes (196 mm, 895 kN) and saves about 180 kg. I kept 12.5 mm because of the +20 % case.

### What happens in a roll
A rigid-body roll with inelastic impacts on hard ground; legs and boom do not crush (A).

| 25 deg slope | First cab impact | Cab must absorb | Capacity |
|---|---|---|---|
| Cab downhill | after 127 deg of roll, 6.7 m/s | up to 1 557 kJ | 362 kJ; 77 % must go elsewhere |
| Cab uphill | boom lands first, then cab at 184 deg | 84 kJ | 362 kJ |

With all feet holding, the machine tips only at 62 deg of lean, so a roll needs lost ground or more than one lost leg. **Rule: keep the cab on the uphill side when crossing a slope.** On 15 deg the downhill figure is still 1 144 kJ.

### Case for the chartered engineer
1. No ROPS standard covers legged machines. ISO 3471 excludes excavators too, but says it may guide other machines. Its scope assumes 0-16 km/h and hard clay up to 30 deg.
2. ISO 12117-2 (excavators over 6 t) is closer in layout, since the cab sits beside a boom. Its scope stops below 50 t and I have not read its load equations. The commonly quoted form gives 396 kN and 163 kJ at our mass, 7 % more energy than ISO 3471. Our frame has 2.2 times that (TO VERIFY).
3. Proposal: apply the higher of both standards, test one frame to destruction, and support it with a roll simulation with deforming legs. Ask for agreement that prevention is the main protection.

## 3. Lean, levelling and the lost-leg claim
| Case on 25 deg | Lean to gravity | Margin after a lost leg | Hip of worst survivor |
|---|---|---|---|
| Levelling 5 deg | 20 deg | 0.243 m | 343 bar |
| Levelling 4 deg | 21 deg | 0.202 m | 359 bar, **above relief** |
| No levelling | 25 deg | 0.034 m | 426 bar, **sinks** |

- The lean limit is 20.4 deg, only 0.4 deg above nominal. **Without levelling, limit the slope to 20 deg.**
- A 190 mm hip bore would give 308 bar and a lean limit of 22.8 deg.

**Test of package B's claim (72 % of load kept, 12 mm drop).**
- The arithmetic checks: I get 74 % on B's own basis.
- The figure depends on foot and ground stiffness of 10 MN/m. On firm rock the foot has less spring, so the same oil loss sheds more load.

| Load kept if valves shut in | 0.10 s | 0.15 s | 0.20 s | 0.30 s |
|---|---|---|---|---|
| 10 MN/m (B) | 74 % | 62 % | 52 % | 34 % |
| 30 MN/m, firm bench (A) | 63 % | 48 % | 35 % | 15 % |
| 100 MN/m, bare rock (A) | 57 % | 40 % | 26 % | 7 % |

**Use 57 %, not 72 %.** Statically the fault is survivable at any reaction time: it can be no worse than a fully lost leg, which passes with 5 deg levelling. Dynamics are for Phase 4. The claim fails if a second fault is hidden, so every holding valve needs a leak-down test at start-up. It does not cover a broken valve seat or cylinder.

## 4. Operator space, view and controls (R01)
- **Fit.** The cab is 1.70 x 1.40 x 1.75 m outside. Clear width is 1.00 m and floor to roof 1.65 m. A 5th-95th percentile fit needs the mock-up; no percentile data were read.
- **Layout.** Left lever: slew and stick. Right lever: boom and cutter tilt. Pedals: walk forward and turn. A separate enable lever stops motion when released. Emergency stop on the right console and at three ground points.
- **Glazing.** Polycarbonate all round, with an ISO 10262 level II front guard. A 25 kg block bouncing at 7 m/s carries 612 J against 11 600.
- **Levelling the whole cab** was rejected: it puts a moving joint in the ROPS load path and there is no mass left for it. The seat locks if a roll is detected.

![Visibility](visibility.png)

| Share visible, walking | Operator alone | With cameras |
|---|---|---|
| Ground on the 12 m circle | 49 % | 100 % at 1.0 m height |
| Ground 1 m from the machine | 26 % | 100 % at 1.0 m height; 99 % with one camera lost |
| Right-hand feet, all four | 0 % | 93-97 % of the ring around each foot |
| Left-hand feet | 8-41 % | 94-99 % |
| 6 m cut, lower rear of drum / upper edge | 100 % / 0 % | 100 % / 47 % |
| 0.5 m cut, lower rear / upper edge | 0 % / 0 % | 27 % / 67 % |

- Alone, the widest blind strip is 6.3 m against the 0.2 m target in HSE RR1156, so cameras are essential.
- **The upper edge of the 6 m cut stays about half hidden**, and the low cut is mostly hidden by the tool. Package E should add a drum position display.

## 5. Health (R16 cab, R18)
| Item | Result | Limit | Status |
|---|---|---|---|
| Daily noise, cutter 118 dB(A) sound power (A), cab reduction 27 dB | 74.4 dB(A) | 80 | Pass if assumptions hold |
| Same, cutter 124 and reduction 22 | 78.9 | 80 | Pass, thin |
| Silica in cab, 50 mg/m3 outside at 20 % quartz (A) | 27 ug/m3 | 100 | Pass |
| Silica with a failed door seal | 237-1 187 ug/m3 | 100 | **Fail:** alarm needed |
| Vibration A(8), 25 % force swing | 0.37-0.42 m/s2 | 0.5 | Pass by assumption |
| Vibration, 50 % force swing or soft footing | 0.62-0.64 | 0.5 | **Fail** |
| Cooling at 35 deg C / heating at -10 | 2.0 / 1.7 kW | 4.5 kW unit | Pass |
| Cab supply at 24 V | 5.3 kW | 6 kW | Pass |

- **Noise:** no cutter noise data was found. The engine part (73 dB(A)) comes from a Cat 374, which has more power. Outside, staff need hearing protection within 32 m; 85 dB(A) reaches 18 m.
- **Dust:** 60 m3/h of fresh air through an H13 filter holds 50 Pa if leaks stay under 30 cm2. HSE suggests about 10 Pa. Wind at 10 m/s makes 60 Pa, so gusts can push dust in. Field cabs give protection factors of only 2.5-84, far below my calculated 370.
- **Vibration:** walking is capped at 0.49 m/s2, which is a requirement on the gait (E). Cutting must stay below 0.56. If tests fail, a suspended cab floor is needed.

## 6. Escape, fire, rockfall, recovery, ice
**Attitudes (R19)**

| Machine | Ways out |
|---|---|
| Upright | Left door, walkway, ladder between L2 and L3; or roof hatch with descent line |
| On its left side (door down) | Roof hatch, rear window |
| On its right side | Roof hatch, door overhead, rear window |
| Upside down | Rear window, door |

With all steps 20 % slower the door route takes 29 s and the hatch 35 s, which **fails 30 s**. Only a drill can settle this.

**Fire (R27)**
- **Fuel to feed a fire:** 550 l of fuel and 1 095 l of oil. A rail hose burst feeds a fire with 16-19 l, about 700 MJ. A broken tank line would add 480 l, or about 20 l with shut-off valves. **These valves are mandatory.**
- **Flash point:** 218 deg C does not protect against a spray hitting the exhaust.
- **System:** linear heat detection plus an optical detector, automatic release in the engine and valve bays, and manual release in the cab and on the ground. Candidate: Dafo Forrex. Agent quantity needs the maker.
- **Order of actions:** legs lock, engine stops, tank valves shut, accumulators dump, agent releases.

**Rockfall (R24)**
- At the 6 m cut the cab front is 4.38 m from the face, outside the cut zone but **inside the 5.7 m catch width**. The roof and the face rule must cover the difference.
- A standing slab up to 4.7 m tall cannot reach the cab when it falls.
- **Face rule:** inspect before each shift, cut from the top down, never leave an undercut, and refuse any loose slab taller than 4.5 m.

**Recovery (R26).** One leg at a time is released from B's outside port with a hand pump and a trapped key, with stands under the frame. Dragging the machine up 25 deg needs 784 kN; on the level it needs 519 kN.

**Ice and wet (R28)**

| Measured friction | 0.7 | 0.6 | 0.5 | 0.4 | 0.3 | 0.15 (ice) |
|---|---|---|---|---|---|---|
| Slope limit, slip factor 1.3 | 28 (cap 25) | 25 | 21 | 17 | 13 | 7 deg |

Cutting needs a bench friction of 0.51, and 0.56 to hold a stall. Below 0.56, do not cut.

## 7. Safety functions for package E
Full list with triggers and stopping behaviour: `safety_functions.csv`. Levels come from the ISO 13849-1 risk graph.

| PL | Functions |
|---|---|
| **e** | SF01 leg release inhibit; SF02 leg load holding (0.10 s, works with no power); SF03 landing proof before the next lift |
| **d** | SF04 lean limit 20.4 deg; SF05 no unexpected start; SF06 emergency stop; SF07 operator present and belted; SF08 cutter stop and interlock; SF09 person detection; SF10 slew limit; SF11 stop on slip or lost leg; SF12 slope and friction limit; SF13 arm load holding; SF14 fire; SF15 dead-machine leg release |
| **c / b** | SF16 foot-camera check, SF17 seat levelling / SF18 cab air alarm |

I found no person-detection product proven to PL d outdoors in dust. **The fenced zone and permit are the main protection; detection is an aid.**

## 8. Risk results and law
`fmea.csv` has 30 failure modes and `risk_register.csv` 40 hazards. Scores are my judgement and need a team review. **Risks that stay high:**
- Roll-over with the cab downhill (FMEA score 160 of 1 000).
- Ground collapse under two downhill feet (120), or the bench edge failing (100).
- Rock above 11.6 kJ on the cab (100).
- Foot slip on wet or mixed ground (96).
- A relief opening early, or a leg breaking, on a 25 deg slope (80 each).

| Law | What it means here |
|---|---|
| Supply of Machinery (Safety) Regs 2008/1597, regs 2, 3, 7 | Apply on first use, even for a self-built prototype. The research exclusion covers temporary laboratory use only; a quarry is not a laboratory |
| Regs 10-12 and Annex IV | The builder may self-certify most of it. **ROPS, FOPS, person-detection devices and safety logic units are Annex IV items.** Without a designated standard they need an approved body (type examination or full quality assurance). Whether this applies to parts built into our own machine: TO VERIFY with an approved body |
| Annex I 3.4.3, 3.4.4 | Appropriate tests for each type of structure, so a physical test is needed |
| SI 2026/867, in force 20 January 2027 | Great Britain will also accept the EU route under Regulation 2023/1230. Choose the route before the technical file starts |
| PUWER 1998/2306 regs 4-6, 9, 12, 14-18, 26 | Quarry's duties as user: suitability, inspection, training, controls, roll-over protection |
| LOLER 1998/2307 regs 4, 8, 9 | Only when lifting, for example legs or tool in service |
| Quarries Regs 1999/2024 regs 12-15, 18, 22, 30-34 | Face inspection, benches, rescue, permits, danger areas, geotechnical assessment |
| Noise 2005/1643, Vibration 2005/1093, COSHH 2002/2677 | Limits in section 5 |
| Pressure Systems 2000/128 reg 8 | Accumulators probably need a written examination scheme (TO VERIFY) |

**Sign-off needed:** chartered mechanical engineer (ROPS case, leg-loss case, lifting points), chartered geotechnical engineer (bench and face), approved body (above), competent person (pressure vessels), fire-system maker.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R01 | One seat, 1.00 m clear width | 5th-95th percentile | - | Not shown until the mock-up |
| R16 cab | 2.0 kW cooling, 1.7 kW heating | 4.5 kW unit | over 50 % | Pass by calculation |
| R17 ROPS | 166 mm at 153 kJ and 1 053 kN | 362 mm; 756 kN | 54 %; 39 % | Pass by calculation; engineer's agreement and test needed |
| R17 FOPS | 35 mm | 210 mm | 83 % | Pass by calculation; test needed |
| R18 noise / dust | 74-79 dB(A) / 27 ug/m3 | 80 / 100 | 1-6 dB / 73 % | Pass if assumptions hold |
| R18 vibration | 0.37-0.64 m/s2 | 0.5 | none | **Not shown** |
| R19 | 2 routes in every attitude | 2, one on its side | - | Pass on layout; drill needed |
| R24 | Cab 4.38 m from the face | outside cut zone | - | Pass with the face rule |
| R26 | One leg at a time, 784 kN pull | nobody underneath | - | Method defined; drill needed |
| R27 | 24 s door, 29 s hatch | 30 s | 20 %, 3 % | **Not shown:** estimated times |
| R28 | Slope limit from measured friction | warn before limit | 80 % warning | Method defined; test needed |
| Mass | 2 373 kg | 2 400 | 1 % | Pass, no room for growth |

## 10. +/-20 %
| Change | Result |
|---|---|
| ROPS loads +20 % | Finite element: 195 mm lateral, 44 mm longitudinal, passes. By hand, longitudinal use is 1.14 without hardening |
| ROPS loads -20 % | Hand: 141 mm, longitudinal use 0.76 |
| FOPS energy +20 % | 39 mm dent, passes |
| Escape +20 % | Door 29 s; **hatch 35 s fails** |
| Cab mass +20 % | 2 848 kg: **over budget** by 448 kg |

## 11. Change requests, assumptions, what fails
**Change requests**
- **CR-D1 (lead, B):** leg-loss margin. Use a 190 mm hip bore (308 bar), or raise the relief above 361 bar if parts allow it, or limit the slope to 24 deg until tested.
- **CR-D2 (lead, A):** cab centre y from 1.10 to 1.15 m; step the torso deck down to z = 2.95 m for y above 0.40 m, or it clashes with the cab.
- **CR-D3 (A):** walkway and ladder between L2 and L3, and cab mount loads as in section 2.
- **CR-D4 (B):** remote shut-off valves on every tank outlet. Leak-down test of holding valves.

**Main assumptions:** protected-volume size, rigid roll model, 118 dB(A) cutter, 27 dB cab reduction, dust levels, foot stiffness, 25 % cutting force swing, escape step times.

**TO VERIFY first:** ISO 12117-2 and ISO 3164 text; relief valve tolerance; cutter noise and thrown-rock data from KEMROC; tube size in S355NH; fire-agent quantity; approved-body view on Annex IV.

**Cannot be shown until a mock-up or test:** operator fit, real visibility, escape time, noise, vibration, cab pressure, valve closing time, frame collapse behaviour, friction on site.

**Fails or is thin:** vibration if cutting force swings 50 %; hatch escape at +20 %; dust with a failed seal; roll with the cab downhill; relief 5 % low after a lost leg.

**Next step:** a plywood cab mock-up with timed escape drills in all four attitudes. In parallel, put the ROPS case to an engineer.
