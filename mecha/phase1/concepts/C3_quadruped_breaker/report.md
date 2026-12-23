# C3 Quadruped breaker: concept report (params/firstpass P1-0.2)

All results are calculations: `results.json` (firstpass) and `extra_calcs.py` (section numbers quoted as X1-X12). Nothing has been simulated dynamically or tested. Grades: A read at source, B search excerpt, (A) assumption. S-numbers refer to `mecha/sources/SOURCES.md`.

## 1. Description
A 55.1 t four-legged machine (15 % growth included). A central Stage V diesel drives four pumps. The slewing torso carries the cab, a main arm with an Epiroc HB 4100 breaker, and a brace/rake arm. Four fold-down **arrest pads** sit between the legs. They ride 0.12-0.20 m above the ground while walking and are set down as outriggers when mining.

**Leg layout.** Feet at x ±3.3, y ±2.6 m; yaw, hip and knee per leg (12 joints). Four legs mean fewer joints than six or eight, but one foot in the air leaves three. A crawl is therefore only stable if the body moves up to 1.0 m sideways before each pair of steps; without that shift the margin is -0.58 m on 25 deg (X11). Mammal-type legs (reach 1.2 m, hip joint 1.7 m up) keep hip torque down. The body levels 14 deg of the 25 deg slope.

**Gait.** Two swings with the body still, then one body move on four feet. Stride is 2.2 m level, 1.4 m on slopes.

**Force limits are passive.** The breaker sits on a hydraulic feed slide (40 kN feed, 80 kN relief). Slew relief is 415 kNm (64-80 kN at the tip) and boom-down relief 130 kNm (63-80 kN). At 100 kN sideways the machine slides (FoS 0.96), so these reliefs are safety-critical.

## 2. Key figures
| Figure | Value | Basis |
|---|---|---|
| Mass / weight | 55.1 t / 541 kN | firstpass, 28 items |
| CoG height walking / mining | 2.30 / 2.41 m | firstpass |
| Worst leg load (x1.3 dynamic) | 402 kN | firstpass |
| Hip / knee / yaw torque, calculator | 1525 / 888 / 558 kNm | firstpass, reach to 2.5 m |
| Same, true hip positions and gait | 912 / 822 / 317 kNm | X3, reach 0.69-1.85 m |
| Slope margin 25 deg / level | 0.349 / 0.796 m | firstpass |
| LC1 tipping / sliding | 2.73 / 1.80 | firstpass, no stabilisers |
| LC2 tipping / sliding | 1.75 / 1.07 | firstpass; 1.37 / 1.10 without pads |
| Walking speed level / 25 deg | 0.253 / 0.133 m/s | X5, flow limited |
| Engine need / fitted | 225 / 250 kW | firstpass / Volvo Penta (B) |
| Energy, fuel per shift | 857 kWh, 238 L | firstpass; 400 L tank |
| Oil cooler / engine heat | 131 / 150 kW, 12.2 m3/s air | X6; engine fraction (A) |
| Net output, massive, 50/75/100 MPa | 7.5 / 7.0 / 5.5 m3/h (19 / 17 / 14 t/h) | X2 |
| Shift-average output (60 % cutting) | 11 / 10 / 8 t/h | duty in params |

### Can the hip carry the worst torque?
Yes, after a change. The earlier 2 x 180/125 cylinders were short of torque and could not close. Now 2 x 200/140 mm, stroke 1027 mm, arm 0.63-1.00 m:
- **Worst calculator pose:** 1524 kNm needs 340 bar, against 350 bar relief. In the real gait workspace capacity is 1.58 x need.
- **Pins and bearings:** 1070 kN per cylinder; 100 mm pin 68 MPa shear; SKF GE 100 static factor 2.9; 180 mm hip pin 51 MPa.
- **Structure:** femur box 420x320x16 S690 at 292 MPa (FoS 2.4); tibia 295 MPa (FoS 2.3). Static only; fatigue and weld details are not assessed.
- **Candidate:** Liebherr 380 bar series, bore 100-220, rod 65-150, stroke to 2300 mm (B). That a 200/140 pairing is offered, and its mass, are TO VERIFY.
- **Knee, marginal:** 1 x 220/150 covers the gait by only 1.03. It cannot hold the calculator's extreme 2.5 m reach, foot 2.75 m down pose (729 bar), so leg travel must be limited to the gait envelope.
- **Yaw, marginal:** 2 x 160/110 gives 537 kNm against 558 (calculator) and 1.31 x the gait need.

### Breaker rate: source, equation, inputs
Input is 96 kW (S6). No maker publishes a UCS rating or a rate for massive limestone.
1. [Aksoy form, via MDPI 2025](https://www.mdpi.com/2076-3417/15/20/11257) (B), slope: NBR = 282.29 P^0.036 GSI^-0.73 BPI^-0.17; P in kW, BPI = UCS/5.1 (A). GSI 85 gives 8.8/8.2/7.8 m3/h.
2. Energy model (A): 0.65 P / (0.35 UCS MJ/m3) = 12.8/8.6/6.4 m3/h.
3. **Massive (used):** the lower of 1 and 2, x0.85 for horizontal working (A) = **7.5/7.0/5.5 m3/h**.
4. **Jointed (information):** 30-76 / 28-60 / 26-51 t/h. Low end is Aksoy at GSI 45. High end is [Bilgin 1996](https://web.itu.edu.tr/~bilgin/p149_s.pdf) (B; excerpts give the coefficient as 4.24 or 4.26), 4.24 P[hp] RMCI^-0.567 with RMCI = UCS (RQD/100)^(2/3), at RQD 50, scaled by 0.46 to match a [limestone works in Tallinn](https://www.thyssenkrupp.com/en/newsroom/press-releases/new-krupp-hydraulic-hammer-used-to-mine-limestone-3284.html) (B: 240-300 t per 8 h, 80-120 MPa). The scaling assumes RQD 50 and 60-75 % utilisation. S8 gives 70-90 t/h in fissured rock.

**The massive rate is an extrapolation.** One [published chart summary](https://hrcak.srce.hr/file/348954) (B) puts rock above GSI 60 in the blasting class, outside normal breaker practice. Output depends more on jointing than on UCS. A quarry trial with a hired HB 4100 on a 50 t excavator would settle this cheaply before any commitment.

### Near-vertical face, flyrock, vibration
- **Face:** the [Rammer 4099E manual](https://www.manualslib.com/manual/3792298/Rammer-4099e.html) (A) requires the tool square to the rock, feed in line and at most 15 s per spot. Horizontally the breaker's weight does not help, so all feed comes from the machine. Calculated recoil is 18-21 kN; 40 kN feed is about twice that. A smooth massive face offers no free edge, so work must progress from an edge or top down. Cutting low first undercuts rock above the cab.
- **Flyrock:** fragments at 10/15/20 m/s (A) from 6 m travel 15/28/46 m. Needs a guard, laminated glazing and an exclusion zone of at least 50 m (proposal).
- **Noise:** 103-105 dB(A) outside the cab; 21-23 dB attenuation needed. 79 dB(A) at 100 m may be a planning issue.
- **Vibration:** a 1.5 Hz cab mount passes 12 %/3 % at 4.7/9.2 Hz blow rates, but gait sway (about 0.2 Hz) passes in full. A [2025 quarry study](https://link.springer.com/article/10.1007/s42452-025-07308-3) (B) found breaker operators above 0.5 m/s2 A(8).

### R08 power loss and R09 loss of a leg
**R08.** Load-holding valves lock every joint. The body moves only on four feet; at peak speed it overruns 0.42 m (level) or 0.33 m (slope) against 2.30 or 0.91 m of margin. In a swing it overruns 0.05 m against 0.35 m.

**R09.** Losing a stance leg in a swing leaves two feet: the machine always starts to fall. Belly contact alone fails (32 deg at normal height). A 0.30 m ride height would hold about 8 deg, but only on a prepared floor and with no 0.5 m step. The arrest pads catch it (link 2.5 m, constant-force absorber 420 kN, stroke 0.35 m):

| Case (pad clearance 0.20 m) | Tilt | Energy | Stroke | Margin after |
|---|---|---|---|---|
| Level, swing / body move | 5.7 / 4.6 deg | 150 / 63 kJ | 0.24 / 0.13 m | 0.60 / 0.21 m |
| 25 deg, swing / body move | 6.0 / 6.1 deg | 198 / 97 kJ | 0.26 / 0.17 m | 0.24 / 0.13 m |
| 25 deg at 0.5 m edge, swing / body move | 6.0 / 7.5 deg | 200 / 107 kJ | 0.27 / 0.20 m | 0.24 / 0.13 m |

Landing load is at most 420 kN per pad, 1260 kN on three (2.3 x weight). The first pad link (2.05 m) failed at the slope edge, so it was lengthened. **Conditions:** the pads must track the ground, and an interlock must block any step unless all four read 0.20 m or less; one unlowered pad over a 0.5 m drop gives 15 deg and fails. The model is quasi-static with firm ground and rigid legs. Pads on soft rubble, a pad failing with the leg, and slewed-arm positions are not covered.

## 3. Main parts
| Part | Maker, model | Mass | Grade |
|---|---|---|---|
| Breaker | Epiroc HB 4100, 96 kW, 250-320 l/min | 4100 kg | A (S6) |
| Alternative breakers | Rammer [4099E](https://www.rammer.com/en/products/hydraulic-hammers/excellence-line/large-range/4099e/) 93 kW; 3288E 67 kW | 3380; 2350 kg | A |
| Engine | [Volvo Penta D8](https://volvopenta.com/industrial/industrial-engines/off-road-engine-range/d8-eu-stage-v) TAD884VE, 250 kW | 703 kg dry | B |
| Pumps x4 | Bosch Rexroth A11VLO190 (RE 92500) | 125 kg each (A) | TO VERIFY |
| Hip, knee, yaw cylinders | [Liebherr 380 bar series](https://www.liebherr.com/en-us/components/solutions/hydraulic-cylinder-and-piston-accumulator/hydraulic-cylinder-series-production-ranges/380-bar-4308549) | 500, 630, 225 kg (A, scaled from RE 17332) | B range; mass TO VERIFY |
| Cylinder bearings | [SKF GE 100 ES-2RS](https://uk.rs-online.com/web/p/plain-bearings/2176678), C0 3050 kN | - | B |
| Load-holding valves | Rexroth MHRB 22, 400 l/min | - | B |
| Slew drives x2 | Liebherr [DAT 350](https://www.liebherr.com/en-nz/p/dat350-5855734) | 312 kg each | B |
| Slew ring, feed slide, pads, cab cell | Made to order, no model selected | 850, 450, 1860, 1900 kg | (A) |

## 4. Requirements
| ID | Value | Result |
|---|---|---|
| R01, R02 | Cab in torso; legs, torso, two arms | Layout meets; no CAD yet |
| R03 | 0.349 m vs 0.30 | PASS, marginal (CoG +20 %: 0.237, fails) |
| R04 | 1.50 vs 1.3 | PASS (friction -20 %: 1.2, fails) |
| R05 | 0.65 m lift; no infeasible poses | PASS by calculation |
| R06 | 155 / 462 kPa vs 200 / 500 | PASS (mass +20 %: about 554, fails) |
| R07 | 0.253 / 0.133 m/s vs 0.25 / 0.10 | PASS, marginal; two pumps give 0.136 / 0.086, fails |
| R08 | See above | PASS by calculation |
| R09 | 7.5 deg worst vs 10 | PASS by calculation, conditional on pads and interlock; FAILS without them |
| R10 | No maker UCS rating; 5.5 m3/h calculated | NOT ASSESSABLE; must be shown by trial |
| R11 (T) | 14 t/h net at 100 MPa massive | Reported |
| R12 | 0.5-6.0 m | PASS, arm kinematics |
| R13 | 2.73 / 1.80 vs 1.5 / 1.3 | PASS |
| R14 | 1.75 / 1.07 vs 1.1 / 1.0 | PASS, sliding marginal |
| R15 | 238 L vs 400 L tank | PASS |
| R16 | Coolers sized at 35 deg C | NOT ASSESSABLE; cold start and derating open |
| R17 | ROPS lateral 543 kN, 110 kJ (S1 crawler row) | NOT ASSESSABLE; no cell design |
| R18 | See above | NOT ASSESSABLE; vibration likely to FAIL without shift limits |
| R19 | Roof and rear exits intended | NOT ASSESSABLE |
| R20 | 0.73 m3/min vs 0.5 | PASS by calculation, bucket fill and cycle (A) |
| R21 | GBP 45.2 M incl. 25 % | PASS, uncertain |
| R22 | No novel components; cylinders to order | PASS subject to TO VERIFY list |
| R23 | Frame 2.9 m wide, bolted legs | PASS by layout |

**Sensitivity, +/-20 % (X11).** LC2 sliding falls below 1.0 at mass -20 % (0.96) or friction -20 % (0.94). At mass +20 % the engine is short (265 kW needed), and the knee and the calculator hip pose exceed relief. Rock strength -/+20 % at 100 MPa gives 17.0 / 11.4 t/h.

## 5. Cost to prototype (GBP M)
| Item | Cost | Rate |
|---|---|---|
| Engineering, 42 people x 4.5 years | 22.7 | 120k per person-year, params |
| Structures, 31 t including spares and test leg | 0.62 | 20 per kg, params |
| Cylinders 0.75, hydraulics 0.60, engine 0.25, breakers 0.35, cab 0.80, controls and simulator 1.80 | 4.55 | (A), no quotes |
| Test rigs 2.60, certification tests 0.80 | 3.40 | (A) |
| Assembly, 12 people x 1.25 years | 1.80 | params |
| Quarry trials 2.20, tooling, transport, insurance 0.90 | 3.10 | (A) |
| Subtotal / contingency 25 % / **total** | 36.2 / 9.0 / **45.2** | |

## 6. Top 8 risks
1. Massive limestone may not break at a useful rate; the 5.5 m3/h is extrapolated.
2. R09 rests wholly on four pads, their ground sensing and an untested absorber.
3. Operator vibration over 8 h.
4. Margins on R03, R06, R07, R14 and the knee are thin; mass growth beyond 15 % breaks several at once.
5. Rockfall and flyrock onto a cab standing at the toe of the face.
6. Walking needs about 1050 l/min mean and 2040 l/min peak, with complex regeneration.
7. Fatigue of legs under breaker impact and gait cycles.
8. No machinery standard covers a crewed legged machine.

## 7. Assumptions
Friction 0.70/0.60, duty split, efficiencies and dynamic factors from params. Mine: breaker efficiency 0.65, piston 230 kg, rebound 0.3; specific energy 0.35 UCS; horizontal factor 0.85; GSI 85/45; accumulators add 40 % peak flow; 1.6 s swing; 0.114 g body acceleration; oil cooler sized on calculated losses; pad ground firm; all (A) masses in `concept.yaml`; all (A) costs.

## 8. TO VERIFY
Liebherr bore/rod pairings, loads and masses; A11VLO190 mass and speed on this duty; TAD884VE curve, heat rejection and derating; HB 4100 behaviour horizontally and its feed force; Bilgin and Aksoy original papers; Tallinn rock jointing; absorber supplier; ISO 3449/12117-2 contents; foot friction by rig; all prices.

## 9. Change requests and challenges to the lead
1. **R09 finding.** "Always falls" is right for bare legs, but not with ready pads. I ask the lead to check X8 independently.
2. `joints()` applies 0.47 x vertical load horizontally on every leg, straight sideways and at full reach. This gives 1525 kNm against 912 in the actual gait.
3. firstpass has no hydraulic flow check. Flow, not power, set this machine's speed; it affects every hydraulic concept.
4. Allow separate stride and shift for level and slope, and direction-dependent breaker force.
5. firstpass fails on a relative path from the concept folder; use `.resolve()`.
6. R10 asks for a maker's UCS rating that breakers do not have; a trial criterion is needed.
