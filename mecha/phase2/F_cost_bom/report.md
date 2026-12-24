# Package F: bill of materials, cost and programme
Run `python run_all.py` (about 20 s): it reads the five `bom.yaml` files and rewrites every table and figure here. Inputs and their basis are in `cost_inputs.yaml`, sources (S-F#) in `sources.md`. **GBP excluding VAT, prices of December 2026 unless marked "money of the day". There is no quotation behind any figure.** VAT is assumed reclaimable; it still ties up to GBP 0.8 M in the largest quarter.

## 1. Decision summary
1. **Expect about GBP 62 M, and plan on 78 M** (P50 and P80, money of the day). **The chance of finishing within GBP 50 M is 17 %.** The client has made 50 M a reference, not a limit, so this is information, not a failure.
2. Without risk the plan costs GBP 41.6 M at today's prices, or 45.0 M with inflation, using 191 person-years over 68 months. Phase 1 assumed 150 person-years.
3. **People and time drive the cost, not steel.** Engineering is 57 % of the base. The machine's parts are GBP 3.2 M. A 20 % dearer machine moves the P80 by about GBP 1.5 M, so buy the right part.
4. **Median finish is month 88, about 7.3 years,** not 68 months. About GBP 18 M (P80 28 M) is spent before eight legs are ordered.
5. **I recommend adding GBP 6.5 M of upgrades** (section 7). They avoid about 4.2 M of expected trouble. The average net cost is 3.2 M, because upgrades overrun too, and the P80 goes from 78 to 80 M. A smaller first set costs 3.4 M and avoids 3.1 M.

## 2. Bill of materials
`BOM.csv` and `BOM.xlsx`: 182 rows, GBP 4.25 M; the machine itself is 3.08 M. The estimate adds 5 % because custom parts tend to cost more than guessed.
- **Price basis:** 151 rows by class, 9 by weight, 13 by workshop hours, 3 from published prices, 0 quotations.
- **Duplicates removed:** D-24: duplicate of B-TK-03 (tank shut-off valves); C-HI-02: duplicate of E-23 (hitch load pin); E-06: 8 leg pilot-line transmitters removed, counted in B-SN-01; B-LV-16: duplicate of E-26 (pilot-line pressure switches). E and B still both count eight of the pilot-line sensors.
- **Test items kept out of the machine:** B-TS-01, B-TS-02, B-TS-03. They are in the rig lines of section 4 instead, at my higher figures.
- **Different price methods:** packages used GBP 12 to 20 per kg for S690 work. All 13 weldments are now priced one way (section 3).
- **Gaps I added:** arm control valve (B lists metering banks for the legs only), water tank and water, belly and bay covers, fuel and coolant fill, fasteners, paint, drum speed sensor, recovery kit, jigs, lifting gear, transport frames, flushing, spares.
- **Interface question:** E specifies ankle load pins, but A's ankle is a 180 mm ball with no pin. A and E must agree how the foot load is measured.

| Mass line, kg | Budget | BOM | Difference |
|---|---|---|---|
| Boom and stick | 5 700 | 5 544 | -156 |
| Slew set | 1 450 | 1 215 | -235 |
| Power and fluid | 6 600 | 6 420 | -180 |
| Hip frame | 10 050 | 10 558 | +508 |
| Access, guards, water | 1 500 | 1 326 | -174 |
| 7 other lines, each within 50 kg | 41 228 | 41 184 | -44 |
| **Total** | **66 528** | **66 246** | **-282** |

The machine fits its base budget, but **the hip frame line is 508 kg over**, because nobody had counted fasteners, paint and markings. 5 rows still have no mass (C-HV-01, C-HV-03, C-WA-01, C-HV-02, D-04). The 15 % growth allowance is untouched.

## 3. Prototype cost
| Item | GBP M |
|---|---|
| Parts and fabrication, with the 5 % | 3.24 |
| Assembly, factory test and rework: 22 000 h at GBP 55 | 1.21 |
| Jigs, lifting gear, transport frames, flushing | 0.71 |
| **Prototype** | **5.15** |
| Spares, long-lead parts included | 0.34 |

**S690 weldments, 33.7 t:** plate GBP 147 k; 4 250 h of coded welding at 65; 1 604 h of large machining at 95; 357 h of weld testing at 85; consumables and margin 90 k. That is GBP 20.7 per kg against 20 in params. Hours per tonne are my estimate, 1.5 to 3 times ordinary steelwork.

**Real machines, GBP thousand per tonne:** this prototype 78; a new 72 t excavator about 5 (series, dealer listing); tunnel boring machines about 8 to 20; the Army's Terrier digger about 179, development spread over 60 vehicles. None is a close match. This whole programme is about 629.

**Second long-lead parts:** a slew ring, two hip cylinders, one knee, one yaw, a pump and a leg valve bank are in the spares. Each has a lead of 6 months or more and costs less than one lost month. The rig leg becomes the spare leg.

## 4. Development cost
**Staff rate:** GBP 117 875 own staff: salary 65 000 (survey mean 62 000), National Insurance 9 000, pension and benefits 8 100, overhead 55 % of salary. A quarter of the team is contractors at 150 000. **Blended 125 906**; technicians 82 000. The project's 120 000 is confirmed for own staff only.

| Work | Person-years | GBP M |
|---|---|---|
| Controls, sensors, software, functional safety, electrics | 63 | 7.9 |
| Programme management, planning, purchasing, commercial | 23 | 2.9 |
| Structures: legs, frame, torso, fatigue, drawings, weld engineering | 18 | 2.3 |
| Chief engineer, systems, configuration, quality | 17 | 2.1 |
| Hydraulics, engine, cooling, commissioning support | 17 | 2.1 |
| Trials engineers | 10 | 1.3 |
| Rig design and test: foot, cylinder, one-leg, cab | 10 | 1.2 |
| Trials and workshop technicians | 9 | 0.7 |
| Cutting arm, tool, rake arm, production study | 7 | 0.9 |
| Cab; Product safety; Machine dynamics; Geotechnical and quarry operations | 18 | 2.2 |
| **Total** | **191** (P50 with risk 235) | **23.7** |

**Package E's 49.5 person-years for controls is too low; I use 63 (range 49-91).** Safety software goes from 7.5 to 11: about 12 000 lines at 1 000 to 1 700 a person-year. Functional safety goes from 5 to 7, for 18 functions and several assessor rounds. Trials go from 7 to 9, because trials last nearly two years. The difference is GBP 1.7 M.

| Other costs | Contents, GBP thousand | GBP M |
|---|---|---|
| Early trials and rigs | Cutting trial 180, foot rig 260, cylinder rig 360, one-leg rig 950, rig leg 222, bench and driver simulator 430, cab mock-up 110 (GBP k) | 2.5 |
| Safety and approval | Assessor 230, approved body and chartered engineers 220, independent review 120, ROPS/FOPS test 130, roll test 400 | 1.1 |
| Trials | Trial ground with 25 deg ramp 620, tether and cranes 440, quarry 768, hardware changes 486, fence and instruments 172, consumables 200, transport 190 | 2.9 |
| Facilities and overheads | Hall 2 350 plus fit-out 550, software 1 305, insurance 1 024, legal, audit and disposal 380, travel and training 360 | 6.0 |

## 5. Budget
![Budget](fig_budget.png)

| Money of the day, GBP M | P10 | P50 | P80 | P90 | Within 50 M |
|---|---|---|---|---|---|
| Result | 47 | **62** | **78** | 87 | **17 %** |
| At December 2026 prices | - | 57 | 69 | - | 29 % |

- **Method:** 20 000 runs, fixed seed. Every line, duration and rate is a triangle of low, likely and high; 16 risk events add cost and delay to the schedule network. Delay costs the standing team, hall, insurance and licences.
- **Correlation:** 0.3 between all lines through one shared factor, 0.15 for events. With 0 the P80 is 68 M and the chance within 50 M is 0.2 %; with 0.6 they are 84 M and 27 %.
- **Inflation:** official forecast, 2.2 to 3.0 % a year for pay and 2.0 to 3.4 % for prices. It adds GBP 3.4 M to the base.
- **Contingency:** P80 is 72 % above the base. A flat 20 % would give 54 M and is not enough. Published records agree: RAND found 46 % average growth, and the Treasury table allows 10 to 200 % for equipment development.
- **Chance of finishing within** 60 / 70 / 80 / 90 M: 43 / 67 / 83 / 92 %.
- **Not counted:** R&D tax credit, worth up to about 15 % of qualifying UK cost if the company qualifies (TO VERIFY by a tax adviser).

### Ten biggest cost risks
| | Risk | Chance | Cost if it happens, GBP M | Delay, months | Average, GBP M |
|---|---|---|---|---|---|
| 1 | One-leg rig forces a leg redesign | 50 % | 4.0 | 6 | 2.0 |
| 2 | Real gait or leg-loss behaviour differs from calculation | 40 % | 4.3 | 5 | 1.7 |
| 3 | Faults found at commissioning | 60 % | 2.8 | 3 | 1.7 |
| 4 | Machine falls or is badly damaged in trials | 15 % | 9.0 | 8 | 1.4 |
| 5 | Cab test fails or roll bar must be added | 40 % | 1.8 | 2 | 0.7 |
| 6 | S690 cracking or distortion, large parts repaired | 35 % | 1.6 | 2 | 0.6 |
| 7 | Cutting force swing above 25 %, arm or cab changed | 30 % | 1.8 | 2 | 0.5 |
| 8 | Assessor rejects the PL e design | 40 % | 1.3 | 0 | 0.5 |
| 9 | Cutter fails or is too weak in 100 MPa rock | 30 % | 1.6 | 0 | 0.5 |
| 10 | Fire on the machine | 5 % | 8.7 | 7 | 0.4 |

Chances and sizes are my judgement. Costs include the delay on the finish date.

### +/-20 % on the five biggest drivers: P50 / P80 in GBP M (chance within 50 M)
| Driver | -20 % | +20 % |
|---|---|---|
| Staff rate | 56 / 69 (33 %) | 69 / 86 (7 %) |
| All task durations | 58 / 72 (27 %) | 67 / 83 (10 %) |
| Engineering effort without controls | 58 / 72 (27 %) | 67 / 83 (10 %) |
| Facilities and overheads | 61 / 75 (21 %) | 64 / 80 (14 %) |
| Controls and software effort | 60 / 75 (22 %) | 64 / 80 (13 %) |

## 6. Schedule
![Schedule](fig_schedule.png)

**Critical path:** A0, A2, G1, B1, B3, B4, B5, G2, D1, E1, E2, G3, F2, G4, H1, G5. The frame and the legs' cylinders finish within 0.4 months of each other. **Long-lead items:** hip frame 36 weeks; cylinders, torso and slew ring 30; leg weldments, engine, valves and cutter 26. Cylinder and valve samples are ordered in month 3, before Gate 1.

| Gate | Month likely (date); median with risk | Spent, GBP M | Committed, GBP M | Spent with risk, P50 / P80 | Go only if |
|---|---|---|---|---|---|
| G1 tool cuts and feet grip | 10 (Feb 2028); 12 | 4.9 | 7.5 | 5 / 6 | Net rate above 0 for 10 h at 95-110 MPa; measured friction at least 0.56 on bench rock. Fail: change tool or feet, or stop |
| G2 order eight legs and frame | 30 (Oct 2029); 37 | 17.7 | 22.5 | 22 / 28 | Leg rig: valves shut within 0.10 s, landing test, 0.1 million steps, cylinders to length. **No order for eight legs or the frame before this** |
| G3 release to uncrewed trials | 51 (Jun 2031); 64 | 34.3 | 35.7 | 44 / 53 | Factory test passed, safety software released, uncrewed mode proven |
| G4 crew on board, 10 deg or less | 59 (Feb 2032); 75 | 39.7 | 41.0 | 53 / 66 | Uncrewed level, 10 and 25 deg and lost-leg tests passed; ROPS and FOPS test passed; drills 25 s or less; assessor report |
| G5 slope decision and acceptance | 68 (Dec 2032); 88 | 44.8 | 44.8 | 62 / 78 | Package D section 2 conditions met for crewed slopes, or 10 deg becomes permanent |

"Committed" is money spent, orders placed at the gate, and the cost of stopping there (three months' pay, six months' hall). Quarterly cash flow is in `Budget.xlsx`. **Nobody rides above 10 deg until package D's conditions are met.** The uncrewed 25 deg tests come before any crew.

## 7. Upgrades: where more money buys a better or safer machine
None is in the base. "Avoided" is the average cost saved through lower risk, from the same 20 000 runs. Points are safety 0-5 + machine quality 0-5 + risk avoided 0-5; the bold figure is points per GBP M and sets the rank. Points, and how far each upgrade lowers a risk, are my judgement.

| Rank | Upgrade | Improves | Cost, GBP M | Avoided, GBP M | Mass | Months | Points; **per GBP M** |
|---|---|---|---|---|---|---|---|
| 1 | Next slew ring up and thicker plate at the parts with under 5 % margin (U12) | Slew ring in a roll, frame and femur stress, growth | 0.1-0.5 | 0.2 | +600 to +1 500 kg, out of the 15 % growth; leg pressures must be rerun | -0.0 | 2+4+1; **27** |
| 2 | S690 weld programme: full-size joint fatigue tests and a trial leg and frame section (U11) | Fatigue life, weld repair risk | 0.2-0.6 | 0.4 | 0 | -0.6 | 2+4+2; **24** |
| 3 | Endurance on the one-leg rig: full 0.68 million steps while the machine is being made (U1) | R08, R09, fatigue, holding-valve life | 0.2-0.7 | 0.3 | 0 | -0.3 | 3+4+2; **21** |
| 4 | Anchor winch and rope for slope trials, forestry type (U13) | R03 trials, fall risk; package D option 7 | 0.3-0.8 | 0.5 | +100 to +200 kg attachment; winch stays off board | -0.4 | 4+2+3; **18** |
| 5 | Longer cutting trial: four rocks, EK 160 and EK 220 side by side, 60 h more (U7) | R10, R11, R18, tool choice | 0.3-0.7 | 0.3 | 0; an EK 220 would add about 2.3 t (S2b) | +0.2 | 1+5+1; **17** |
| 6 | Second cylinder maker in parallel: own design, six more prototypes, one million cycles on each type (U6) | R05, R08, R22, short-build risk | 0.3-0.9 | 0.4 | 0; confirms the cylinder mass | -0.5 | 3+4+2; **16** |
| 7 | PL e units for the leg-pair and main controllers, position-monitored holding valves (U5) | SF01, SF02, SF03, feed limiter | 0.3-1.0 | 0.2 | +20 to +60 kg; controls line has no spare | +0.0 | 4+3+1; **15** |
| 8 | Independent dynamics model by a second team and a second safety assessor (U8) | R03, R08, R09, R25, PL e case | 0.4-1.0 | 0.6 | 0 | -0.6 | 4+2+3; **14** |
| 9 | Full spare leg, arm cylinders and valve bank, new and tested (U3) | Trial days lost to breakdown, R26 | 0.2-0.5 | 0.4 | 0 (off board) | -0.6 | 0+2+2; **12** |
| 10 | Small-scale eight-legged walker, about 1 t, to prove gait and lost-leg software first (U9) | R03, R05, R09, R25, gait software | 0.7-1.9 | 1.4 | 0 | -1.6 | 4+4+5; **11** |
| 11 | Second one-leg rig: two test programmes side by side (U2) | R07, R08, one-leg-rig risk | 0.8-1.9 | 1.0 | 0 | -2.4 | 2+3+5; **8** |
| 12 | Full-scale roll test with crushable legs, two more ROPS frames, roll bar on the torso (U4) | R17, R03 with crew, roll case of package D | 0.9-2.8 | 0.4 | +300 to +600 kg roll bar | -0.6 | 5+3+2; **6** |
| 13 | Dedicated test site for four years: 25 deg slope, benches, steps, rock face, next to the hall (U10) | R03 to R09, R24, R28, trial hours | 1.3-3.6 | 0.3 | 0 | -0.2 | 3+3+2; **3** |

| Set | Likely cost, GBP M | Avoided, GBP M | Average net, GBP M | P50 / P80 | Within 50 M | Months |
|---|---|---|---|---|---|---|
| First set: low cost, little added mass: U1, U6, U7, U9, U11, U13 | 3.4 | 3.1 | 0.7 | 63 / 77 | 13 % | -3 |
| Recommended: first set plus roll, PL e and independent checks: U1, U4, U5, U6, U7, U8, U9, U11, U12, U13 | 6.5 | 4.2 | 3.2 | 66 / 80 | 8 % | -4 |
| Everything: U1, U2, U3, U4, U5, U6, U7, U8, U9, U10, U11, U12, U13 | 10.3 | 5.5 | 6.2 | 69 / 83 | 3 % | -6 |

- **Take the recommended set.** The roll test (U4) ranks low per pound, but it is the only upgrade that tests the whole-machine roll, the weakest part of package D's case. The base has a mock-up test only.
- **U12 needs the lead:** the extra mass must come out of growth, and the leg pressures must be rerun.
- **U10 is the poorest value** unless later machines will use the site. **U2 only buys time.**

## 8. Requirements
| ID | Value | Reference | Status |
|---|---|---|---|
| R21 cost to one working prototype | P50 62 M, P80 78 M, 17 % chance within 50 M | GBP 50 M | **Information only** (client decision): expect to exceed it |
| R22 every part has a real supplier | 25 bought machine rows have no maker or model chosen; custom cylinders and manifolds have makers but no confirmed drawing | At least one each | **Not shown yet** |

## 9. Checks, assumptions, TO VERIFY
- **Checks passed:** base cost recomputed by separate sums straight from the inputs (GBP 41.641 M, same); BOM total recomputed from the CSV (same); cash flow adds up to the base; P80 from each half of the runs 77.6 and 77.7 M; no row without a price basis. These catch arithmetic errors, not wrong estimates.
- **Possible double count:** hardware changes in trials may overlap with the commissioning and gait risks. Without that line P50 / P80 are 62 / 77 M.
- **Assumed:** funding on 1 April 2027; one team, five-day weeks; all durations, effort and risk chances; hall of 2 000 m2; insurers will cover the trials at the stated cost; the client provides rock but charges for the quarry.
- **TO VERIFY first, by cost effect:** staff plan and contractor share with a real employer; quotations for short cylinders, cutter, S690 fabrication, metering valves and cab; assessor's scope and fee; insurance terms; whether the approved body accepts the ROPS case; planning rules for a 25 deg trial ramp; plate price and hours per tonne with two fabricators.
- **Not done:** no supplier contacted; ONS pay tables, NAO report and the 2026 salary survey were blocked by network settings and are quoted from excerpts.
