# Package B: actuators and power
Params P2-0.2. Reproduce with `python calc.py` (31 s) and `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`. Sources (S-B#) are in `sources.md`. **All results are quasi-static calculations with leg inertia included. No valve dynamics, rig or physical test has been run.**

## 1. Decisions
- **The required speeds can be met.** 0.25 m/s on the level needs 231 kW at the engine; 0.10 m/s up 25 deg needs 223 kW. Limits are 0.275 m/s level, 0.12 up and 0.105 down, so the downhill margin is only 5 %.
- **Swing circuit.** While a leg is in the air, all its cylinder bores float on a 10-16 bar "prefill" rail. Only the small rod sides are driven, from a 150-170 bar rail. Mean swing flow is 365 l/min, against 2 193 l/min mean and 4 329 peak if every cylinder were fed at full area.
- **Every cylinder port is shut by a spring-closed seat valve on the cylinder.** One valve fault costs a stance leg at most 28 % of its load before the leg locks.
- **Engine: Volvo Penta TAD1183VE, 315 kW at 1 700 rpm.** It has the same block and mass as the 285 kW TAD1182VE. It replaces the 405 kW unit.
- **Two main pumps, not three.** P1 feeds the stance legs and arms. P2 feeds the swing rail when walking or the cutter when cutting, never both, so the cutter cannot run while walking.
- **Slew relief 140 bar, cutter relief 345 bar.** Both are passive.

## 2. Leg circuit
![Circuit](circuit.png)

| State | What happens |
|---|---|
| Swing | V1 shuts off the stance rail. Pilots SE and WE open the holding checks (HV) and prefill valves (PF). Hip rod 1, knee rod and yaw rods are metered from the swing rail. Hip rod 2 floats |
| Landing, 0.2 s | WE drops and PF seat. V1 opens and preloads the leg with up to 0.76 l. The next leg may lift only after the bore pressure has risen and held |
| Stance | S1-S5 meter from the stance rail through the HV. On the level the yaw cylinders run regeneratively at about a third of full flow |
| Power loss | SE, WE and V1 spring shut |

Main parts: Danfoss CMA200 valves (200 l/min per spool at 16 bar, 24 ms step, own spool and sensors per port), Rexroth ZSF prefill valves and Sun CKIB, CKGB and CKEB pilot-to-open checks. The knee rod uses two sections because it passes 370 l/min.

### Flow and power through the gait
Leg inertia, gravity on the slope, true linkage, trapezoidal foot path, 0.25 m foot lift, 0.8 m stride. Level pairs run in the order L1+R4, L4+R1, L2+R3, L3+R2.

![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.80 / 0.20 / 4.0 | 0.91 / 0.20 / 8.9 | 0.91 / 0.20 / 8.9 |
| Swing rail, mean / peak l/min | 365 / 1 061 | 174 / 553 | 147 / 432 |
| Swing pressure needed (rail holds 139 or more) | 125 bar | 121 | 111 |
| Stance rail, l/min incl. preload | 271 at 161 bar | 305 at 230 | 203 at 230 |
| Prefill, peak per leg, l/min | 1 269 | 1 038 | 1 301 |
| Lowest bore pressure | 10 bar | 12 | 9 |
| Spare pressure to lower the foot | 8 bar | 14 | 6 |
| Hydraulic power, swing + stance | 97 + 73 kW | 46 + 116 | 39 + 77 |
| **Engine, incl. 35 kW auxiliaries** | **231 kW** | **223 kW** | **170 kW** |

- **What limits speed** is the 6-14 bar left to push oil out of the knee rod side, not the engine or pumps. A 1.0 m stride would allow 0.315 m/s on the level.
- **0.5 m steps (0.65 m lift):** 0.145 m/s level and 0.06 m/s up-slope. R07 is read as normal walking.
- **Sidestepping on 25 deg:** about 0.03 m/s within the fixed 1.50-1.74 m reach. The machine should turn to face or back down the slope.
- **Response:** the oil spring gives the leg yaw 3.7 Hz, against 17.5 Hz for the valve. That is workable with pressure-feedback damping, which E must include.

## 3. Pressures
| Case | Hip | Knee | Yaw | Limit |
|---|---|---|---|---|
| Level gait, every pose, 1.3 factor | 123 | 77 | 58 | 320 |
| 25 deg, every pose and slope direction, 1.3 factor | 241 | 188 | 261 | 320 |
| W1 envelope (adds rough ground and half a step, `loads.json`) | 300 | 309 | 276 | 320 |
| 25 deg, any further leg lost, every pose | 291 | 220 | 271 | 350 |
| W4 envelope (`loads.json`) | **343** | 246 | - | 350 |

Supply is 320 bar. The 1.3 factor is a landing transient carried by the shut holding valves. The static worst case is 238 bar, which leaves 82 bar to move the leg.

## 4. Can one valve fault unload a stance leg?
Only seat valves (HV, PF, RV5) touch cylinder oil. Case: 202 kN static at the worst pose, bores at 230 bar, holding valves shut within 0.10 s.

| Single fault | Effect | Load kept |
|---|---|---|
| Metering spool stuck open to tank | Restrictor OR limits it to 127 l/min; the safety controller drops SE2 and HV shut. Drop 12 mm | 72 % |
| Spool wrongly puts 320 bar on the rod side | Bores rise to 313 bar, below the 350 bar relief; V1 and SE2 drop. Drop 8 mm | 81 % |
| Port relief stuck open | 2 mm orifice limits it to 28 l/min, which P1 replaces; the second hip cylinder is unaffected. Machine stops | 94 % |
| SE1 or SE2 stuck on | The other is in series; the spool is still shut | 100 % |
| WE1 or WE2 stuck on | The other is in series. Pilot pressure of 14-16 bar also cannot open PF against more than about 40 bar in the bore | 100 % |
| HV stuck open | Spool shut; found by the landing test | 100 % |
| PF stuck open after swing | Leg never takes load at landing, so the next leg does not lift | not yet stance |
| Hose burst | OR and HV are on the cylinder; same as row 1 | 72 % |
| V1 stuck open or shut; pump or rail lost | HV hold the leg | 100 % |

**Limits of this proof.**
- The hydraulic interlock does not protect lightly loaded legs, below 35-70 kN depending on pose; those rely on the two pilot valves.
- A seat breaking under load, a burst cylinder, or a stuck relief combined with power loss is not covered. Those cases fall back on R09.
- The 0.10 s budget (sensor 10, controller 20, pilot 30, seat 40 ms) is a target, not a measurement.

**Power loss.** Every pilot valve is spring-vented, V1 and the mode valve close, the pumps destroke and the accumulators dump. No controller is needed. A swinging leg stops on trapped oil: pressure is capped at 350 bar and the foot runs on about 0.10 m. The support margin is 2.60 m on the level with two legs up (0.93 m with a third lost) and 1.89 m on 25 deg.

**Recovery (R26).** Each leg has an external hand-pump port on its pilot block, so it can be released from outside its reach.

## 5. Cylinders
| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm | 180/125 x 570 | 220/160 x 590 | 160/110 x 420 | 140/90 x 870 |
| Peak service push, kN | 763 | 788 | 554 | 237 |
| Buckling factor at 350 bar (rod alone) | 12 | 21 | 13 | 2.6 (5.9 at its relief) |
| Peak speed, m/s; travel in 5 000 h | 0.29; 128 km | 0.33; 147 km | 0.29; 207 km | - |
| Spare stroke each end, mm | 28 | 71 | about 26 | 20 |

- **Supply.** Hip, yaw and slew sizes fall inside Liebherr's 380 bar range (100-220 bore, 65-150 rod). The knee rod does not. A 150 mm rod leaves -3 bar to lower the foot, so the knee is custom-made. No standard part number exists for any of them.
- **Dead length is tight:** 0.395 m for the hip, 0.449 m for the knee. See CR-B1.
- **Stress:** tube hoop 194 MPa at 350 bar with outside/bore 1.2; rod 73 MPa. The maker must prove fatigue for 0.84 million cycles.
- **Cushions** act only outside the walking stroke. A leg at full swing speed carries 3.0 kJ, about 33 bar over 30 mm.
- **Side load:** spherical eyes; 15 kN at the gland, 2.0 MPa on the guide ring.
- **Seals:** travel is modest, but quarry dust governs. Assume rod seals and wipers are replaced at 2 500 h (assumption).

## 6. Slew and cutter limits
**Slew relief 140 bar +/-10 %.**
- It must hold 92 kNm in M1 (58 slope, 34 side force) or 110 at the M2 force. It holds at least 147.
- It opens by 245 kNm, which is 47-66 kN at the tool. With the slew pushing that hard, sliding is 1.65 in M1 (needs 1.3) and 1.36 in M2 (needs 1.0).
- With no cutting force the machine would slide only at 858 kNm.

**Cutter.** KEMROC gives 80 kN at 380 bar.

| Device | Setting | Highest pressure | Chain force |
|---|---|---|---|
| Pump cut-off, with 150 kW power limit | 330 bar | 337 bar | 70.9 kN |
| Relief at the pump block | 345 bar | 367 bar | 77.3 kN |
| Relief at the hitch | 350 bar | 376 bar | 79.1 kN |

The reliefs cannot stop a brief inertia peak from the chain; the 1.25 load factor covers it.

**Arm cylinders (package C).** They share P1 at 320 bar with 350 bar port reliefs. C may use 400 l/min with the cutter off, or 69 kW with it running (130 l/min at 320 bar, 200 l/min at 207). Each C cylinder needs its own holding valve.

## 7. Engine, fuel, cooling
| Engine need, kW | |
|---|---|
| Cutting, 150 kW at the cutter plus arm movement | 243 |
| Level walking / with uneven load sharing (+60 bar) / with ground resistance doubled | 231 / 262 / 299 |

243 kW is 85 % of the TAD1182VE, 77 % of the TAD1183VE and 60 % of the TAD1385VE. The level-ground resistance (0.15 of weight) is my assumption, and doubling it breaks the 285 kW engine, so I chose 315 kW at no extra mass. Volvo approves HVO in all its Stage V engines.

- **Drive:** Liebherr PVG 350 B, two outputs, 385 kW, 160 kg; two Rexroth A11VLO260 with small pumps behind them.
- **Fuel:** 1 281 kWh per shift, 320 l diesel or 337 l HVO. The 550 l tank lasts 1.54 shifts. DEF about 19 l of 40.
- **Cooling at 35 deg C, 400 m:** 196 kW of heat enters the oil on the level, 70 kW when cutting. The cooler is sized for 430 kW (oil 225, coolant 142, charge air 63): 15.6 m3/s of air, 2.0 m2 of core, 26 kW of fan at full duty and 13 kW walking.
- **Cold start at -10 deg C:** HVLP 46 is about 900 mm2/s against the pump's 1 600 limit. Start unloaded, then warm for 12 min. Fit block and tank heaters.
- **Oil:** 1 095 l, of which 480 in the tank; it turns over in 44 s, which is short, so the tank needs an air-separating return.
- **Filtration:** 10 micron absolute on the return, plus pressure filters on both rails.
- **Hoses:** up to 7.8 m/s in pressure lines, 5.3 prefill, 5.2 return, 1.1 suction.
- **Waist:** a hose loop, not a swivel. Seven lines cross +/-40 deg: arm pressure and tank, cutter pressure, return and drain, pilot, and water.
- **24 V:** 132 A, plus 107 A if the cab compressor is electric. Two 150 A alternators, 2 x 225 Ah batteries.
- **UK law:** the accumulators probably need a written scheme of examination under the Pressure Systems Safety Regulations 2000 (TO VERIFY).

## 8. Mass
| | Calculated | Budget |
|---|---|---|
| Per leg: cylinders 1 031, prefill valves 32, holding blocks 30, hoses 50, sensors 10 | 1 152 kg | 1 190 |
| Engine set / cooling / pumps | 1 427 / 791 / 556 | 1 750 / 930 / 800 |
| Fuel / oil and tank / central valves | 651 / 1 283 / 1 459 | 650 / 1 350 / 1 500 |
| **Power total** | **6 166 kg** | **6 980** |

Leg valve banks sit on the hip frame beside each yaw axis, in the central budget. The cylinder figure is the project's mass rule, not a maker's weight. Hardware cost is about GBP 1.0 M; this is an estimate with no quotations.

## 9. Requirements
| ID | Value | Limit | Margin | Status |
|---|---|---|---|---|
| R07 level | 0.25 needed, 0.275 possible | 0.25 m/s | 10 % | Pass by calculation |
| R07 slope, up / down | 0.12 / 0.105 possible | 0.10 m/s | 20 / 5 % | Pass by calculation, thin downhill |
| Service pressure | 309 bar | 320 | 3 % | Pass |
| Lost-leg pressure | 343 bar | 350 | 2 % | Pass |
| R08 | All ports spring-shut; 1.89 m | 0 m | - | Pass by design; rig test needed |
| R15 | 1.54 shifts (HVO) | 1 | 54 % | Pass |
| R16 heat | 430 kW cooler; engine fully rated | 35 deg C | 15 % on oil | **Not proven:** needs Volvo derating and heat data |
| R16 cold | 900 mm2/s | 1 600 | 44 % | Pass for the pumps |
| R22 | Real supplier for each main part | - | - | Pass, except cylinders and coolers are made to specification |
| Leg mass / power mass | 1 152 / 6 166 kg | 1 190 / 6 980 | 3 / 12 % | Pass |

## 10. +/-20 %
| Change | Level / up, kW | Swing pressure needed, bar | Spare on lowering, bar |
|---|---|---|---|
| Base | 231 / 223 | 125 | 6 |
| Machine and leg mass +20 % | 248 / 226 | 140 | 7 |
| Mass -20 % | 222 / 213 | 114 | 4 |
| Valve and line losses +20 % | 231 / 223 | 130 | **0** |
| Foot lift +20 % | 244 / 228 | 140 | **-1: just fails downhill** |
| Ground resistance +20 % | 244 / 223 | 125 | 6 |
| Transfer time +20 % | 233 / 224 | 131 | 3 |

**Mass +20 % fails on pressure:** the W1 knee and hip would reach 371 and 360 bar. The knee has room for only 3.5 % more leg load.

## 11. Assumptions, TO VERIFY, what fails
**Assumed:** pump efficiency 0.90, gearbox 0.97; oil stiffness 1.2 GPa; foot and ground stiffness 10 MN/m; leg mass split from the Phase 2 leg trade; level resistance 0.15; engine heat 45 % to coolant and 20 % to charge air; line losses 6 bar; HV mass, tank, manifold and aftertreatment masses; equal-stiffness load sharing.

**TO VERIFY, most important first**
1. ZSF pilot area ratio, closing time and life at 0.84 million cycles. The 14-16 bar pilot and the 40 bar interlock depend on it.
2. That CMA200 passes 200 l/min per spool, not per section.
3. Cylinder dead lengths and masses, from the maker.
4. TAD1183VE heat rejection, derating and aftertreatment mass.
5. A11VLO260 speed limit with charge pump.
6. A 350 bar direct-acting relief cartridge; Sun's RDFA range stops at 315.
7. Holding-check stability. Sun says these are locking valves, so motion must be controlled by the spools downstream.

**Fails or is thin:** mass +20 %; foot lift +20 % downhill; 0.10 m/s is not available when stepping 0.5 m or sidestepping.

**Next step:** build one leg with this circuit and prove landing, the 0.10 s reaction, each fault in section 4, and the ZSF valve, before ordering eight.
