# Package B: actuators and power
Repair 7. Params P2-1.0, INTERFACES P2-3.2. Run `python calc.py` (ten parts one after another, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. All costs are estimates.**

## 1. Decisions

- **The power group is now sized for 80 t: 0.275 m/s level, 0.112 up and 0.112 down 25 deg. That is 10 / 12 / 12 % above R07, on soft ground.** The level 10 % has no reserve: engine 93 %, limiters 99 %, 2 bar left on the swing rail, and it needs my foot path. With an even path it is 0.259 (4 %); the reviewer gets 0.264.
- **Hip limiter 26 l/min instead of 38 (package E, D-43): fits, with four limits.** Level 0.261 and 25 deg 0.106 m/s with 5 mm/s of height control. **On 10 deg only 0.12 m/s if the body is levelled, on 25 deg sideways 0.028, and the slope transfer time at 80 t grows past 0.53 s.** Section 2.
- **New fault found in my circuit and fixed: nothing capped the hip bypass V3.** A jammed spool could have pushed about 480 l/min into a landing leg, not 170. Two Danfoss FAR1-16 caps of 72 l/min added (144 + 26 = 170), and a check against outflow, 5.6 kg a leg.
- **Engine advised: Cummins X12, 373 kW at 1 800 rpm, run at 1 750, pumps in line, no splitter box.** Saves 160 kg and 3 % of the power. Through-drive data come from copies of Rexroth's sheets: **TO VERIFY.**
- **Weight: bored piston rods adopted, 1 228 kg off the 40 leg cylinders.** With new tanks and 100 l less oil: **power 6 767 kg (was 6 884, limit 7 100), leg 1 100 kg (was 1 248, limit 1 250).** Arm and slew cylinders lose 224 kg more. Section 5.
- **New arm: the shared feed cap must drop from 12 to 10 l/min.** With 12, two jammed spools give 39 mm/s and about 203 kN of 200: **fails.**
- **R1 closed by calculation:** the limiter test can be read at every port with sensor errors added as root sum square. **If all errors add up straight (0.40 deg), two joint readings cannot be told apart:** knee rod with LE on (0.33 deg gap) and knee bore, level (0.34). 71 s for eight legs.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks, Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 15 flow limiters per leg.

| Flow limiters, l/min (CR-E23) | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair (was 38) | **26** | **26** | 19 / 16 / 9 |
| Knee bore, in; out | 38; 38 | 38; **66** | 14; 57 / 15; 13 / 0; 32 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 7 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 49 / 20 / 20 |

- Two valves in series (LV1, LV2), one per safety set, open the level setting. **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 (170 l/min) and, new, the +30 l/min knee rod limiter. Safety set 1 gives the supply and set 2 the return. Two diagonal pairs open at once shuts all.
- **Part, two in series for both ways: Danfoss 2CFRC60** (4-40 l/min in steps of 1, 350 bar, reverse check, 0.29 kg) or Sun FCDB (0.4-45, fixed orifice). 26 is inside both ranges. **Neither maker gives the flow when stuck wide open:** about 102 l/min at 216 bar by my estimate (149 at 38). Two Danfoss FR5-10 of 13 l/min side by side would cut one jam to about 73. **TO VERIFY.**

### Hip limiter 26 l/min and press-down 230 (`calc_hip26.py`)
Power, rails and swing do not notice the change: 0.275 / 0.112 / 0.112 m/s at 76.5 and 80 t, as before. The limiters alone, worst leg, at both masses:

| m/s with 0 / 5 mm/s of height control | Hip 38 | **Hip 26** | Package E, hip 26 |
|---|---|---|---|
| Level ahead | 0.282 / 0.269 | **0.282 / 0.261** | 0.271 / 0.259 |
| 10 deg ahead, body parallel to the ground | as level, engine 0.258 | **as level, engine 0.258** | - |
| **10 deg ahead, body levelled by 5 deg** | 0.220 / 0.189 | **0.151 / 0.119** | 0.247 / 0.239 |
| 25 deg ahead, body levelled by 5 deg | 0.114 / 0.106 | **0.114 / 0.106** | 0.127 / 0.119 |
| Sideways: level; 10 deg | 0.062 / 0.057; 0.058 / 0.053 | **0.058 / 0.046; 0.047 / 0.037** | -; 0.053 / 0.042 |
| **Sideways, 25 deg** (swing time allows 0.046) | 0.053 / 0.045 | **0.036 / 0.028** | 0.042 / 0.033 |

- **Package E's 10 deg figure is too high.** Its body moves along its own plane. A body levelled by 5 deg must also climb against the ground, 22 mm/s at 0.25 m/s, and the hip limiter has no room for that.
- **Height control, 5 mm/s wanted:** 5.7 left at 0.25 level, 5.0 at 0.26, **2.6 at 0.275 (fails)**; 7.3 at 0.10 on 25 deg, **2.8 at 0.11 (fails)**.
- **Times:** swing 0.76 / 0.82 s and landing 0.35 / 0.38 s stay, because neither goes through this limiter. Letting a leg down before lift does. Next leg ready, of 0.53 s: 76.5 t 0.40 level, 0.51 up, 0.52 down; **80 t 0.40, 0.54, 0.55: fails on 25 deg.** With 0.56 s on slopes the speed is 0.110 up, 0.108 down.
- **230 l/min on the level is possible:** spool at 121 % of its rating (150 allowed), 33 bar lost, P1 inside 95 % engine power. If P1 does not react the stance rail falls to 175 bar at 12 mm of give and 169 at 27 mm; 166 is needed. **Gain only 0.04 to 0.05 s,** because the 49 l/min knee rod limiter then sets the time. It needs a third V3 cap of 60 l/min, opened only by LV1 and LV2 (2 kg a leg, not in the mass), and a fault run with a larger flow if that cap jams.
- **Limiter stuck shut, level:** knee: the foot is pushed sideways at 86 mm/s until it slips at about 77 kN (reviewer 88); hip: +22 kN per 0.1 s (reviewer 27). E's trip locks the machine. Limiters stuck open: section 8.

### Standstill limiter test (R1), for hip limiters of 26 l/min
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** SE off, WE and V1 on, P1 at 300 bar, one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting). The reading is rail pressure less port pressure. **Outflow:** SE and V1 on, WE off; the reading is the turn of the joint.

| Port | Spool open | Good | Stuck open | Stuck shut | Error of the good reading: 1 % sensors / 2.5 % / all add up |
|---|---|---|---|---|---|
| **In, bar:** hip pair (also V3 shut), knee bore, each yaw bore | 6-8 % | 80 | 244 | 0 | 14 / 24 / 46 |
| Yaw bores, level setting | 15 % | 90 | 207 | 13 | 15 / 25 / 48 |
| **V3 caps, new:** LE on, hip limiter and both caps | 38 % | 80 | 205, one cap | 27, one cap | 14 / 24 / 46 |
| **Out, deg:** hip pair, LE on, 0.60 s (was 0.40) | - | 0.44 | 0.98 | 0 | 0.14 |
| Knee bore, 0.40 s | - | 0.74 | 2.29 | 0 | 0.14 |
| Knee rod, 0.60 s | - | 1.17 | 1.57 | 0 | 0.14 |
| Yaw bores, each, 0.40 s | - | 1.58 | 5.21 | 0 | 0.14 |
| Knee bore, level, 0.25 s | - | 0.80 | 1.51 | 0.46 | 0.14 |
| Yaw bores, level, each, 0.25 s | - | 2.64 | 4.91 | 0.98 | 0.14 |
| Knee rod with LE on, 0.50 s | - | 2.52 | 2.85 | 0.98 | 0.14 |

- **Pass band 36 to 120 bar (level setting 45 to 120, V3 caps 52 to 106).** The errors now include 5 % of limiter setting. The tightest joint readings are 0.33 and 0.34 deg apart: enough for 0.28 deg of error (root sum square), **not for 0.40 (all added).** The inflow reading needs the CMA200's own port sensors, because the cylinder sensors sit behind the limiter: TO VERIFY. Spool opening right to 5 % of itself: TO VERIFY.
- **Limit:** a part jammed half open can still pass. In a fault a hip limiter could let 50 l/min through (wide open 102, estimate) and a V3 cap 139 instead of 72 (wide open 283). **A part that jams during the walk is not found;** the press-down of 0.15 s is too short to read a cap.
- **V3 needed a check as well:** the caps let oil flow back freely, so V3 stuck open could have let the leg sink without a limit. A 4CK300 in series now lets oil in only; the hip outflow test, done with LE on, proves it shut. Time 8.8 s a leg, 71 s for all (was 67).

### Every chamber in every state
10 chambers in 7 states, listed in `leg.json` and shown in the circuit: **none is without a way out, a way in and a relief.** While a foot is pressed down the knee rod drains through both limiters (49 l/min), hip rod 1 and the yaw rods through their spools; hip rod 2 always hangs on the prefill ring.

### Landing with the knee counted (R2)
The knee must lengthen 0.19 to 0.30 mm per mm of foot travel. Two fixes: the knee rod limiter above, and the swing pilots go off 0.05 s before the planned contact, so the prefill valves have 0.02 s left to seat. If the foot meets ground early, add 0.05 s.

**Foot ready after 0.27 s level / 0.30 s slope on hard ground, 0.35 / 0.38 with 12 mm of give, 0.44 / 0.47 with 27 mm** (103 / 130 kN; old circuit 0.53 / 0.49 with 12 mm). The hip bores set the time (0.15-0.18 s at 12 mm), not the knee rod (0.09-0.11).

- **Load from pressure:** p_net = p_hip bore - 0.266 x (p_hip rod 1 + p_corner). The constants 0.47 and 0.50 bar per kN hold **only at 1.6 m reach** (0.41 to 0.55 from 1.4 to 1.86 m, reviewer), so package E must use the joint angles. The ankle gauges stay the main measure.
- **The stance rail margin is 20 bar, not 30** as in the first issue (30 costs 5 kW and 0.002 m/s). Two landing feet pull that rail down 11 to 14 bar in 0.15 s, so P1 must react within that time. AC1 is precharged to 150 bar.

## 3. Flow, power and speed at 80 t
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.76 / 0.53 / 5.16 | 0.82 / 0.53 / 10.8 | as up |
| P2 of 466 l/min; swing rail needed / held, bar | 403; 134 / 192 | 199; 140 / 199 | 202; 122 / 201 |
| Prefill ring at the corners, bar (limit 16) | 12.6-14.8 | 12.9-14.9 | 10.6-13.5 |
| Stance rail, l/min incl. preload | 281 at 186 bar | 342 at 199 | 222 at 200 |
| **Engine, incl. 35 kW auxiliaries, of 345 (95 %)** | **297 kW** | **251 kW** | **207 kW** |
| **Speed limit, m/s (margin)** | **0.275 (10 %)** | **0.112 (12 %)** | **0.112 (12 %)** |

- **What lowers the level limit:** even foot path 0.259; 170 l/min per spool, not 200: 0.260; 1.0 m stride 0.254; no P3 0.242. +/-20 % on mass, foot lift, ground resistance or load sharing stays above 0.25 (329 kW at most).

## 4. Larger engine package (client approved)
| Part | Choice | Mass, kg | Cost, GBP |
|---|---|---|---|
| **Engine** | **Cummins X12 Stage V.** Torque only has to stay flat below 1 800 rpm: 363 kW at 1 750. Need: 297 kW at 0.25, 336 at 0.275 | 930 dry (862 on the maker's page) + 60 fluids | 85 000 |
| Aftertreatment; exhaust, mounts | Maker lists 87 kg for the unit; 180 allowed | 180 + 190 | 38 000 |
| Pump line, no splitter box | 2 x A15VLO280 and P3 in line. P1's through drive carries 1 596 Nm of 1 915-2 225, the input 3 156 of 5 780 | 296 + 20 + 75 | 47 900 |
| P3 | Rexroth PVV5-1X/154, 252 l/min, on P2 | 34 | 2 100 |
| Rail and accumulators | Swing rail 210 bar, precharge 160; Rexroth HAB 2 x 32 l and 20 l | 170 + 53 | 6 600 |
| Cooler | 316 kW oil, 558 kW in all, 4.1 m2 | 1 203 | 68 000 |
| Fuel | 470 l tank: 1.19 shifts on HVO, 1.26 on diesel | 569 with DEF | 8 000 |

**Mass of the power group with other choices (limit 7 100 kg):** chosen 6 767; X12 with splitter Liebherr PVG 450 D 7 025 and 0.273 m/s, a real fallback; **Volvo TAD1385VE 7 131 and with splitter 7 389, both fail.**

- **Heat:** tank 60 deg C at 0.25 and 64 at 0.275 m/s with 35 deg C air. With a cooler 10 % short 63 and 67 (warn 65, stop 68).

## 5. Pressures, holding, cylinders at 80 t
| Check | Result | Limit | |
|---|---|---|---|
| Hip / knee / yaw, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % |
| Lost leg, settled; legs hold (relief shuts at 90 %) | 372 kN; 14 / 7 % below shutting | 373 | Pass, nothing to spare |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |

- **Five failures at 80 t (lost leg peak, foothold rule, three faults) are in section 8.** The fault loads are scaled from package E's; E must rerun them. **Load fix, no new hydraulic parts:** legs and ground at 485 kN peak and 385 settled, foothold rule 293 bar (CR-B26).
- **RV5 341 bar, proved to open at 332-350** and to shut at 90 %. Parts rated 350 bar see 375 for a moment; makers must accept that.
- **Locked, hold, power off:** two shut seats in every loaded port. 87 faults and 3 741 pairs: no valve, pilot or controller fault releases neighbours. **Moving stance:** both stages are open by command; limiters cap the sink at 67-104 mm/s and package E's trip shuts in 74 ms: 15-20 mm sink, 89 mm slide on 25 deg (needs friction 0.92; some slip is likely).
- **SF02:** one leg 6.6e-8 per hour, PL e by numbers; eight legs 5.3e-7, **PL d.** Per leg or per machine is for the assessor. No maker gives closing time or life.

| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm; **bore in the rod** | 190/130 x 590; **95** | 220/160 x 640; **120** | 160/110 x 420; **80** | 140/90 x 870; **60** |
| Dead length available / Liebherr series, m | 0.55 / 0.72 | 0.654 / 0.80 | 0.47 / 0.62 | - |

Stroke left with rough ground, placing error and lift: hip 10 / 8 mm, knee 11 / 11. **No maker has confirmed the short builds.**

### Weight (`calc_weight.py`)
**Bored rods, adopted.** Rod and eye are one forging in 34CrNiMo6. The bore is drilled from the piston end, stops 140 mm before the eye, has a pointed end and is shut by a plug. Loads: 375 bar on the legs, package H's 260 kN case on the arm; stress includes pin friction and bending; solid rods in 42CrMo4.

| Cylinder | Hip | Knee | Yaw | Lift (2) | Stick | Tilt | Slew (2) |
|---|---|---|---|---|---|---|---|
| Rod / bore, mm | 130/95 | 160/120 | 110/80 | 140/70 | 180/125 | 140/70 | 90/60 |
| Stress, solid; bored, MPa | 169, 300 | 133, 255 | 143, 258 | 184, 219 | 83, 134 | 135, 163 | 87, 131 |
| Yield / stress, same | 3.3, 2.3 | 4.1, 2.8 | 3.8, 2.7 | 3.0, 3.2 | 6.0, 4.5 | 4.1, 4.3 | 6.3, 5.4 |
| Buckling (3.5 needed) | 11.4 | 15.6 | 13.8 | 6.7 | 15.6 | 31 | 8.6 |
| Fatigue damage (limit 1) | 0.10 | 0.00 | 0.06 | 0.75 | 0.37 | 0.55 | - |
| New mass, kg (saved) | 201 (33) | 284 (55) | 127 (17) | 342 (32) | 592 (108) | 281 (12) | 130 (20) |

- **All pass, with yield / 1.5 as the limit. But the leg rods lose about 30 % of their reserve;** better steel wins back only part of it.
- **No weld on a bored rod:** a weld across the bored part of the hip rod would use 0.77 of its life. The eye joint stays solid: damage under 0.01 if screwed.
- Steel values and fatigue classes are from memory: **TO VERIFY.**
- **Carbon-wound barrels: option, in no mass here.** About 860 kg net by my estimate (I: 633 to 1 386). A maker must confirm pressure peaks, 900 000 cycles, short dead lengths, stone hits and inspection.
- **Aluminium tanks: rejected.** In burning oil a bare 6 mm wall loses half its strength in about 33 s and has a hole in 3 minutes; the crew needs 30 to 36 s to get out.  **Stainless steel, 2.5 mm with pressed ribs, weighs 222 kg** and does not melt.
- **100 l less oil: pass by calculation, two conditions.** The suctions need two 200 mm wells, and the oil stays 24 s, not 31. **A full-size air release test must prove it;** if it fails, 87 kg of oil come back. Tanks and oil together save 117 kg.

## 6. Slew, cutter, feed and the new arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 342 bar = 72 kN. 65 / 55 / 45 rpm need 405 / 343 / 280 l/min.
- **Package C's new trip** (0.1 s mean, 89 kN at 13 mm/s or 96 at 10 mm/s) repeats in my runs: 139.9 and 139.5 kN of 141 with pins 7 kN low. Jammed spools, force trip only: 154 kN (one) and 167 (three) of 200 in my few cases.
- **New arm (package H):** stick 260/180 and tilt 240/140 fit one 200 l/min spool each; oil 144 l, not 143. Bore caps: stick 17.2, tilt 13.9 l/min (were 17.5 and 15.3). **Shared cap 10 l/min:** two or three jams 34 mm/s, about 186 kN of 200 (C's 187 scaled). Descent at 13 mm/s wanted: 11.9, not 12.4 mm/s. **If the shared cap sticks open: 242 kN, fails;** test it before each cut.
- **Locked arm cylinders:** RV9 sits before the holding valves and does not protect them against H's 541 bar. Holding valves need their own relief, 380 bar; cylinders 525 bar proof.
- **Feed supply:** 179.5 bar needed at most, 210 allowed. **185 bar +/-4 % fails (177.6), so it is now 194 bar +/-4 %: 186 to 202.** It may drift 7.5 % down or 8.2 % up. If the reducer sticks open, the supply sensor shuts SV1 and SV3 at 205 bar.
- **R11 is package C's: 25.8 / 16.9 / 9.1 t/h against 30 / 20 / 10, a fail.**

## 7. Package C's requests CR-C16 and CR-C17 (`calc_arm_level.py`)
| Request | Check against the circuit | Part | kg |
|---|---|---|---|
| Shared 12 l/min cap | Old arm: 33 mm/s, not 49-66. **New arm: 10 l/min needed** (section 6) | Rexroth 2FRM 6 B, 16Q, +/-0.32 l/min | 1.3 |
| 3 micron filter, no bypass | Goes after the cap, before SV1. Stops cutting when clogged | HYDAC DF 60, BH4HC, **TO VERIFY** | 9 with pipes |
| Slew damper | At 30 % swing 111 kNm, at 50 % 127, relief shuts to 147. **Works fully only if both slew lines are trapped at 70 bar before cutting;** without that 127 and 153. Without levelling the relief opens at 30 % (167) | 2 x HYDAC SBO210-1.4, 30 bar, 2.5 mm orifice, **TO VERIFY** | 18.8 |
| Tilt pull relief 51 to 75 bar | New spring and seal. **Static push rises from 222 to 260 kN (accidental limit 200) if both trips are dead** | Rexroth DB 20 K | 0 |
| Level the body, up to 5 deg | 43 l at 130 l/min, **35 s** each way at 15 mm/s; stroke left 64 mm or more | No new part | 0 |

- **Conflict with R1:** levelling opens both holding stages, so the limiter test must come **before the body is levelled back.**

## 8. Requirements
| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 80 t | 0.275 / 0.112 / 0.112 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 10 / 12 / 12 % |
| **10 % speed margin with an even foot path** | 0.259 level | 0.275 | **Not met** |
| R08, moving legs, one computer fault | 20 mm; about 365 kN at 80 t | 30 mm; 373 | Pass in the model; **rig test needed** |
| **Same, one limiter or the level setting already stuck** | 401 / 382 kN at 76.5 t; 409-419 at 80 t | 373 | **Fails** here; E's new command check removes the 401 (D-43, provisional) |
| **Same, hip limiter jammed open, not found by the test** | Hip 26, package E: 356 kN at 76.5 t; 80 t on 25 deg 409 kN even without the jam | 373 | Pass at 76.5 t; **fails at 80 t** |
| **Same, load signals frozen, 80 t** | 374-379 kN (reviewer 383) | 373 | **Fails** |
| **Lost leg, peak, 80 t** | 484 kN | 463 | **Fails** |
| **280 bar foothold rule, 80 t** | 0.692 bar per kN allowed, 0.722 needed | - | **Fails** |
| Height control, hip 26: 0.25 level, 0.10 on 25 deg | 5.7; 7.3 mm/s | 5 | Pass; **fails at 0.275 and 0.11 (2.6; 2.8)** |
| **Slope transfer time, 80 t, hip 26** | 0.54 up, 0.55 down | 0.53 s | **Fails**; 0.56 s gives 0.108 m/s |
| **10 deg at level speed, body levelled, hip 26** | 0.12 m/s | 0.25 (package E 0.239) | **Fails** |
| **Static push, both trips dead** | 260 kN | 200 | **Fails** |
| **R11 output, 50 / 75 / 100 MPa** | 25.8 / 16.9 / 9.1 t/h | 30 / 20 / 10 | **Fails** (package C) |
| **R07 with a part out or soft ground** | No P3: 0.066 downhill; one accumulator 0.235; ground resistance doubled 0.225 | 0.10; 0.25; 0.25 | **Fails** |
| **Cold start, -10 deg C, no heating** | 7.7 kW available | 11.2 | **Fails**; with block heater 5.5, passes |
| **Hip cartridge jammed wide open** | 102 l/min by estimate | 130 (review E: 149 gives 396 kN) | **Not proven; ask Danfoss.** Holds if control starts at 8.6 bar or more |
| **Limiter test, all errors added straight** | 0.33 and 0.34 deg gaps; level yaw limiter shut 3 bar, V3 cap shut 28 bar short | 0.40 deg; 0 bar | **Fails** at four readings; the two shut ones only cost speed |
| **V3 cap jammed during a walk, then a computer fault** | Review E: 381-485 kN | 373 | **Fails**; the test before the walk finds it, not during |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| Normal feed peak, pins 7 kN low | 139.9 kN | 141 | Pass, 1 % |
| R15 / R16 | 1.19 shifts HVO / 60-64 deg C | 1 / 70 | Pass; engine heat data unread |
| Power / leg mass | 6 767 / 1 100 kg | 7 100 / 1 250 | Pass, 5 / 12 % |

## 9. TO VERIFY and requests
| Item | Exact question for the maker |
|---|---|
| Cummins X12 | 1 979 Nm continuous at 1 750 rpm on HVO? Heat, derating at 35 deg C, dry mass, aftertreatment mass, load from a 1.45 m pump line at the flywheel? |
| A15VLO280 | 1 750 rpm at full stroke with 0 bar inlet? 1 600 Nm through P1, 40 Nm for P3? |
| Flow limiters, Danfoss 2CFRC60 and FAR1-16, Sun FCDB | Lowest pressure drop for +/-5 % at 72, 30, 26 and 19 l/min? **2CFRC60 set to 26: flow at 216 bar with its spool jammed wide open, new and worn; is it under 130 l/min?** The same for FAR1-16 at 72? Flow at 400 mm2/s? |
| V2, V3 (Rexroth LC 25, LC 16) | Which cover gives a check a pilot can shut, and a two-way stop? Closing time? |
| Cylinders | Short build with a 95 / 120 / 80 mm bored one-piece rod in 34CrNiMo6? Plug life? Seal on a rod that gets 0.09 mm thinner at 350 bar? Lift end stop for 1 530 and 3 600 kN pull? |
| Others | CMA200 flow per spool and accuracy at 5 % opening; HAB sheets; closing time and life of checks and prefill valves; heater mats |

- **CR-B32 (E):** rerun 10 deg with the climb counted, or walk there with the body parallel to the ground if tipping allows; sideways at 0.028 m/s on 25 deg; V3 cap jammed. V3 with its check: rerun V3 stuck open, and a cap passing 139 l/min. **Position sensor: rod drawing data and a closed 20 x 3 mm guide tube are proposed in `components.yaml`;** the sensor head in the short cylinder base is the open point.
- **CR-B25 (lead):** INTERFACES: power 6 767 kg, leg 1 100 kg, feed supply 194 bar, oil tank 380 l. **CR-B26 (lead, A, E):** 485 / 385 kN and 293 bar for 80 t.
- **CR-B21 (A):** 4.1 m2 of cooler, and room for an engine and pump line about 1.45 m longer than the engine. **CR-B29 (C, H):** static 260 kN with the new tilt relief; take C-HY-01 to 03 off the list. **CR-B30 (C, H):** shared cap 10 l/min, new line caps, 380 bar relief in the arm holding valves; rerun jams and output with H's arm; use the bored cylinder masses. **CR-B31 (A, D):** stainless tanks, two suction wells 200 mm below the oil tank floor.
- **Assumed:** pump efficiency 0.90, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %, 80 t with the same centre of mass, legs and gait. Hardware about GBP 1.33 M, tests 0.74 M.

**Next step:** get the Rexroth through-drive and Cummins torque answers first; they decide the mass. Then build one leg and prove limiters, landing, trip and reliefs before ordering eight.
