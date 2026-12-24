# Package B: actuators and power
Repair 8. Params P2-1.0, INTERFACES P2-3.3. Run `python calc.py` (eleven parts one after another, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. All costs are estimates.**

## 1. Decisions

- **The power group is now sized for 80 t: 0.275 m/s level, 0.107 up and 0.104 down 25 deg. That is 10 / 7 / 4 % above R07, on ground that gives 12 mm.** The level 10 % has no reserve: engine 93 %, limiters 99 %, 2 bar left on the swing rail, and it needs my foot path. With an even path it is 0.259 (4 %); the reviewer gets 0.264.
- **Hip limiter 26 l/min instead of 38 (package E, D-43): fits, with four limits.** Level 0.261 and 25 deg 0.106 m/s with 5 mm/s of height control. **On 10 deg only 0.12 m/s if the body is levelled, on 25 deg sideways 0.028.** Section 2.
- **Press-down on slopes cut from 170 to 114 l/min (package E, repair 3); the level keeps 170.** Bypass V3 gets two cap stages in series, so one jammed cap or one stuck level valve changes nothing. **R07 still passes at 12 mm of give, but on ground that gives 27 mm the slope speed is 0.092 to 0.098 m/s: fails.** Section 2.
- **Engine advised: Cummins X12, 373 kW at 1 800 rpm, run at 1 750, pumps in line, no splitter box.** Saves 160 kg and 3 % of the power. Through-drive data come from copies of Rexroth's sheets: **TO VERIFY.**
- **Weight: bored piston rods adopted, 1 228 kg off the 40 leg cylinders.** With new tanks and 100 l less oil: **power 6 773 kg (was 6 884, limit 7 100), leg 1 103 kg (was 1 248, limit 1 250).** Arm and slew cylinders lose 224 kg more. Section 5.
- **Shared feed cap: 12 l/min again (D-46).** The 203 kN behind my 10 l/min came from a pose the arm cannot reach. My arm figures below are still for 10.
- **R1 closed by calculation:** the limiter test can be read at every port with sensor errors added as root sum square. **If all errors add up straight (0.40 deg), two joint readings cannot be told apart:** knee rod with LE on (0.33 deg gap) and knee bore, level (0.34). 77 s for eight legs.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks, Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 15 flow limiters per leg.

| Flow limiters, l/min (CR-E23) | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair (was 38) | **26** | **26** | 19 / 16 / 9 |
| Knee bore, in; out | 38; 38 | 38; **66** | 14; 57 / 15; 13 / 0; 32 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 7 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 49 / 20 / 20 |

- Two valves in series (LV1, LV2), one per safety set, open the level setting. **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 and the +30 l/min knee rod limiter. Safety set 1 gives the supply and set 2 the return. Two diagonal pairs open at once shuts all.
- **Part, two in series for both ways: Danfoss 2CFRC60** (4-40 l/min in steps of 1, 350 bar, reverse check, 0.29 kg) or Sun FCDB (0.4-45, fixed orifice). 26 is inside both ranges. **Neither maker gives the flow when stuck wide open:** about 102 l/min at 216 bar by my estimate (149 at 38). Two Danfoss FR5-10 of 13 l/min side by side would cut one jam to about 73. **TO VERIFY.**

### Hip limiter 26 l/min (`calc_hip26.py`)
Power, rails and swing do not notice the change: the same speeds with 38 and 26. The limiters alone, worst leg, at both masses:

| m/s with 0 / 5 mm/s of height control | Hip 38 | **Hip 26** | Package E, hip 26 |
|---|---|---|---|
| Level ahead | 0.282 / 0.269 | **0.282 / 0.261** | 0.271 / 0.259 |
| **10 deg ahead, body levelled by 5 deg** | 0.220 / 0.189 | **0.151 / 0.119** | 0.247 / 0.239 |
| 25 deg ahead, levelled by 5 deg | 0.114 / 0.106 | **0.114 / 0.106** | 0.127 / 0.119 |
| Sideways: level; 10 deg | 0.062 / 0.057; 0.058 / 0.053 | **0.058 / 0.046; 0.047 / 0.037** | -; 0.053 / 0.042 |
| **Sideways, 25 deg** (swing time allows 0.044) | 0.053 / 0.045 | **0.036 / 0.028** | 0.042 / 0.033 |

- **Package E's 10 deg figure is too high:** it leaves out the climb of a levelled body against the ground, 22 mm/s. With the body parallel to the ground 0.258 is possible.
- **Height control, 5 mm/s wanted:** 5.7 left at 0.25 level, 5.0 at 0.26, **2.6 at 0.275 (fails)**; 7.3 at 0.10 on 25 deg, **2.8 at 0.11 (fails)**.
- **Limiter stuck shut, level:** knee: the foot is pushed sideways at 86 mm/s until it slips at about 77 kN (reviewer 88); hip: +22 kN per 0.1 s (reviewer 27). E's trip locks the machine. Limiters stuck open: section 8.

### Press-down 114 l/min on slopes (`calc_slope_land.py`)
**Circuit, E's idea with one change.** Two stages in series in the V3 line, each an 88 l/min cap (FAR1-16) with a 56 l/min cap (2CFRC60) beside it behind a switch check. LV1 (safety set 1) opens the switch of stage 1; **a new valve LV3 (set 2) opens that of stage 2.** With one common signal a jammed cap would hide behind its twin; with two, each stage is tested alone. 88 + 26 = 114, 144 + 26 = 170.

- **LV1 or LV3 stuck in the level setting on a slope:** one stage passes 144, the other holds 88, so it stays 114. Found before walking: all three switches must show no pressure before ground over 10 deg is released. **Both stuck, or one stuck and the other stage's 88 cap jammed: 170 or more; E's 170 case fails (411-424 kN).**
- **Pressure is enough:** 100 bar left at the end of the press-down, two stages need 28.

| 25 deg, 12 mm of give: next leg may lift after, s (up / down); speed, m/s | 76.5 t | 78 t | 80 t |
|---|---|---|---|
| 170 l/min, before | 0.51 / 0.52; 0.113 / 0.113 | 0.52 / 0.53; 0.113 / 0.110 | 0.54 / 0.55; 0.112 / 0.108 |
| 114 l/min, nothing else changed | 0.59 / 0.60; 0.107 / 0.104 | 0.61 / 0.62; 0.106 / 0.103 | 0.63 / 0.64; 0.104 / **0.101** |
| **114 l/min, 1.2 mm pilot nozzle: chosen** | 0.54 / 0.56; 0.111 / 0.108 | 0.56 / 0.57; 0.110 / 0.107 | **0.58 / 0.59; 0.108 / 0.104** |
| Chosen, ground gives 27 mm | 0.69 / 0.70; **0.098 / 0.096** | - | 0.72 / 0.73; **0.095 / 0.092** |

- **The nozzle** in the hip prefill valves (maker's is 0.8 mm) lets the next leg lift 0.05 s sooner. **TO VERIFY with Rexroth.** Height control of 5 mm/s caps all of these at 0.106.
- **Soft ground: a 1.1 m slope stride restores R07,** 0.103 / 0.101 at 80 t and 27 mm; with height control 0.102 at most. A and E must check stroke, reach and tipping first. **Lift 0.20 m gains 0.001 at most; full flow before contact gains nothing:** the bores fill from the ring until then.

### Standstill limiter test (R1), for hip limiters of 26 l/min
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** SE off, WE and V1 on, P1 at 300 bar, one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting). The reading is rail pressure less port pressure. **Outflow:** SE and V1 on, WE off; the reading is the turn of the joint.

| Port | Spool open | Good | Stuck open | Stuck shut | Error of the good reading: 1 % sensors / 2.5 % / all add up |
|---|---|---|---|---|---|
| **In, bar:** hip pair (also V3 shut), knee bore, each yaw bore | 6-8 % | 80 | 244 | 0 | 14 / 24 / 46 |
| Yaw bores, level setting | 15 % | 90 | 207 | 13 | 15 / 25 / 48 |
| **V3, each stage alone:** LE and LV1 on, then LE and LV3 | 25 % | 80 | 178 | 4 | 14 / 24 / 46 |
| V3, both level caps: LE, LV1, LV3 on | 38 % | 80 | 154, both; **80, one** | 36, one | 14 / 24 / 46 |
| **Out, deg:** hip pair, LE on, 0.60 s (was 0.40) | - | 0.44 | 0.98 | 0 | 0.14 |
| Knee bore, 0.40 s | - | 0.74 | 2.29 | 0 | 0.14 |
| Knee rod, 0.60 s | - | 1.17 | 1.57 | 0 | 0.14 |
| Yaw bores, each, 0.40 s | - | 1.58 | 5.21 | 0 | 0.14 |
| Knee bore, level, 0.25 s | - | 0.80 | 1.51 | 0.46 | 0.14 |
| Yaw bores, level, each, 0.25 s | - | 2.64 | 4.91 | 0.98 | 0.14 |
| Knee rod with LE on, 0.50 s | - | 2.52 | 2.85 | 0.98 | 0.14 |

- **Pass band 36 to 120 bar (level setting 45 to 120, V3 caps 52 to 106).** The errors now include 5 % of limiter setting. The tightest joint readings are 0.33 and 0.34 deg apart: enough for 0.28 deg of error (root sum square), **not for 0.40 (all added).** The inflow reading needs the CMA200's own port sensors, because the cylinder sensors sit behind the limiter: TO VERIFY. Spool opening right to 5 % of itself: TO VERIFY.
- **Limit:** a part jammed half open can still pass. In a fault a hip limiter could let 50 l/min through (wide open 102, estimate). **One jammed 56 cap cannot be seen;** it does no harm until its twin jams too, and that is seen. **A part that jams during the walk is not found until the next test;** the other stage covers it.
- **A 4CK300 in the V3 line lets oil in only;** the hip outflow test, done with LE on, proves it shut. Time 9.6 s a leg, 77 s for all (was 71).

**Every chamber in every state** (10 chambers, 7 states, `leg.json`): **none is without a way out, a way in and a relief.**

### Landing with the knee counted (R2)
Swing pilots go off 0.05 s before the planned contact, so the prefill valves have 0.02 s left to seat. If the foot meets ground early, add 0.05 s.

**Foot ready after 0.27 s level / 0.35 s slope on hard ground, 0.35 / 0.46 with 12 mm of give, 0.44 / 0.61 with 27 mm** (103 / 130 kN). The hip bores set the time (0.15 / 0.27 s at 12 mm), not the knee rod (0.11 / 0.09).

- **Load from pressure:** p_net = p_hip bore - 0.266 x (p_hip rod 1 + p_corner); 0.41 to 0.55 bar per kN, by reach.
- **The stance rail margin is 20 bar.** Two landing feet pull that rail down 11 to 14 bar in 0.15 s, so P1 must react within that time.

## 3. Flow, power and speed at 80 t
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.76 / 0.53 / 5.16 | 0.74 / 0.60 / 10.7 | as up |
| P2 of 466 l/min; swing rail needed / held, bar | 403; 134 / 192 | 200; 160 / 199 | 206; 156 / 199 |
| Prefill ring at the corners, bar (limit 16) | 12.6-14.8 | 12.8-15.0 | 10.4-13.6 |
| Stance rail, l/min incl. preload | 281 at 186 bar | 356 at 199 | 223 at 199 |
| **Engine, incl. 35 kW auxiliaries, of 345 (95 %)** | **297 kW** | **253 kW** | **210 kW** |
| **Speed limit, m/s (margin)** | **0.275 (10 %)** | **0.107 (7 %)** | **0.104 (4 %)** |

- **What lowers the level limit:** even foot path 0.259; 170 l/min per spool, not 200: 0.260; 1.0 m stride 0.254; no P3 0.242. +/-20 % on mass, foot lift, ground resistance or load sharing stays above 0.25 (329 kW at most). **Downhill at 0.10 is now tight:** if the CMA200's 200 l/min is per section and not per spool, 0.098, **fails**; 20 % more line loss, a poor prefill installation or 20 % more foot lift leaves it 1 to 4 bar short.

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

**Mass of the power group with other choices (limit 7 100 kg):** chosen 6 773; X12 with splitter Liebherr PVG 450 D 7 025 and 0.273 m/s, a real fallback; **Volvo TAD1385VE 7 131 and with splitter 7 389, both fail.**


## 5. Pressures, holding, cylinders at 80 t
| Check | Result | Limit | |
|---|---|---|---|
| Hip / knee / yaw, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % |
| Lost leg, settled; legs hold (relief shuts at 90 %) | 372 kN; 14 / 7 % below shutting | 373 | Pass, nothing to spare |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |

- **Five failures at 80 t (lost leg peak, foothold rule, three faults) are in section 8.** **Load fix, no new hydraulic parts:** CR-B26.
- **RV5 341 bar, proved to open at 332-350** and to shut at 90 %. Parts rated 350 bar see 375 for a moment.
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

- **All pass, with yield / 1.5 as the limit, but the leg rods lose about 30 % of their reserve. No weld on a bored rod;** it would use 0.77 of the hip rod's life. Steel values and fatigue classes are from memory: **TO VERIFY.**
- **Carbon-wound barrels:** option, in no mass here. **Tanks: stainless steel, 2.5 mm, 222 kg;** aluminium rejected, a burning oil pool holes it in about 3 minutes.
- **100 l less oil: pass by calculation, two conditions.** The suctions need two 200 mm wells, and the oil stays 24 s, not 31. **A full-size air release test must prove it;** if it fails, 87 kg of oil come back. Tanks and oil together save 117 kg.

## 6. Slew, cutter, feed and the new arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 342 bar = 72 kN.
- **New arm (package H):** stick 260/180 and tilt 240/140 fit one 200 l/min spool each. Bore caps: stick 17.2, tilt 13.9 l/min. Shared cap: D-46, three jams 190 kN of 200. **If the shared cap sticks open: 242 kN, fails;** test it before each cut.
- **Locked arm cylinders:** RV9 sits before the holding valves and does not protect them against H's 541 bar. Holding valves need their own relief, 380 bar; cylinders 525 bar proof.
- **Feed supply:** 179.5 bar needed at most, 210 allowed. **185 bar +/-4 % fails (177.6), so it is now 194 bar +/-4 %: 186 to 202.** If the reducer sticks open, the supply sensor shuts SV1 and SV3 at 205 bar.

## 7. Package C's requests CR-C16 and CR-C17 (`calc_arm_level.py`)
| Request | Check against the circuit | Part | kg |
|---|---|---|---|
| Shared 12 l/min cap | Old arm: 33 mm/s, not 49-66. **New arm: 12 again, D-46** | Rexroth 2FRM 6 B, 16Q, +/-0.32 l/min | 1.3 |
| 3 micron filter, no bypass | Goes after the cap, before SV1. Stops cutting when clogged | HYDAC DF 60, BH4HC, **TO VERIFY** | 9 with pipes |
| Slew damper | At 30 % swing 111 kNm, at 50 % 127, relief shuts to 147. **Works fully only if both slew lines are trapped at 70 bar before cutting;** without that 127 and 153. Without levelling the relief opens at 30 % (167) | 2 x HYDAC SBO210-1.4, 30 bar, 2.5 mm orifice, **TO VERIFY** | 18.8 |
| Tilt pull relief 51 to 75 bar | New spring and seal. **Static push rises from 222 to 260 kN (accidental limit 200) if both trips are dead** | Rexroth DB 20 K | 0 |
| Level the body, up to 5 deg | 43 l at 130 l/min, **35 s** each way at 15 mm/s; stroke left 64 mm or more | No new part | 0 |


## 8. Requirements
| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 80 t, 12 mm of give | 0.275 / 0.107 / 0.104 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 10 / 7 / 4 % |
| **R07 on 25 deg, ground gives 27 mm** | 0.095 / 0.092 at 80 t; 0.098 / 0.096 at 76.5 | 0.10 | **Fails**; 1.1 m stride 0.103 / 0.101 |
| **Downhill, CMA200 rated per section** | 0.098 m/s | 0.10 | **Fails; ask Danfoss** |
| **Slope with both level valves of V3 stuck** | 170 l/min, 411-424 kN (package E) | 373 | **Fails**; switches find it before walking |
| **10 % speed margin with an even foot path** | 0.259 level | 0.275 | **Not met** |
| R08, moving legs, one computer fault | 20 mm; about 365 kN at 80 t | 30 mm; 373 | Pass in the model; **rig test needed** |
| **Same, one limiter or the level setting already stuck** | 401 / 382 kN at 76.5 t; 409-419 at 80 t | 373 | **Fails** here; E's new command check removes the 401 (D-43, provisional) |
| **Same, hip limiter jammed open, not found by the test** | Hip 26, package E: 356 kN at 76.5 t; 80 t on 25 deg 409 kN even without the jam | 373 | Pass at 76.5 t; **fails at 80 t** |
| **Same, load signals frozen, 80 t** | 374-379 kN (reviewer 383) | 373 | **Fails** |
| **Lost leg, peak, 80 t** | 484 kN | 463 | **Fails** |
| **280 bar foothold rule, 80 t** | 0.692 bar per kN allowed, 0.722 needed | - | **Fails** |
| Height control, hip 26: 0.25 level, 0.10 on 25 deg | 5.7; 7.3 mm/s | 5 | Pass; **fails at 0.275 and 0.11 (2.6; 2.8)** |
| **10 deg at level speed, body levelled, hip 26** | 0.12 m/s | 0.25 (package E 0.239) | **Fails** |
| **Static push, both trips dead** | 260 kN | 200 | **Fails** |
| **R11 output, 50 / 75 / 100 MPa** | 25.8 / 16.9 / 9.1 t/h | 30 / 20 / 10 | **Fails** (package C) |
| **R07 with a part out or soft ground** | No P3: 0.065 downhill; one accumulator 0.235; ground resistance doubled 0.225 | 0.10; 0.25; 0.25 | **Fails** |
| **Cold start, -10 deg C, no heating** | 7.7 kW available | 11.2 | **Fails**; with block heater 5.5, passes |
| **Hip cartridge jammed wide open** | 102 l/min by estimate | 130 (review E: 149 gives 396 kN) | **Not proven; ask Danfoss.** Holds if control starts at 8.6 bar or more |
| **Limiter test, all errors added straight** | 0.33 and 0.34 deg gaps; short by: level yaw limiter shut 3 bar, V3 88 cap open 14 and shut 1, both 56 caps open 33 | 0.40 deg; 0 bar | **Fails** at six readings; shut ones only cost speed |
| V3 cap jammed during a walk, then set A fails late in a landing, 25 deg | E: 306-332 settled, 320-345 peak | 373 | Pass in E's model: caps in series |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| Normal feed peak, pins 7 kN low | 139.9 kN | 141 | Pass, 1 % |
| R15 / R16 | 1.19 shifts HVO / 60-64 deg C | 1 / 70 | Pass; engine heat data unread |
| Power / leg mass | 6 773 / 1 103 kg | 7 100 / 1 250 | Pass, 5 / 12 % |

## 9. TO VERIFY and requests
| Item | Exact question for the maker |
|---|---|
| Cummins X12 | 1 979 Nm continuous at 1 750 rpm on HVO? Heat, derating at 35 deg C, dry mass, aftertreatment mass, load from a 1.45 m pump line at the flywheel? |
| A15VLO280 | 1 750 rpm at full stroke with 0 bar inlet? 1 600 Nm through P1, 40 Nm for P3? |
| Flow limiters, Danfoss 2CFRC60 and FAR1-16, Sun FCDB | Lowest pressure drop for +/-5 % at 88, 56, 30, 26 and 19 l/min? **2CFRC60 set to 26: flow at 216 bar with its spool jammed wide open, new and worn; is it under 130 l/min?** The same for FAR1-16 at 88? Flow at 400 mm2/s? |
| V2, V3 (Rexroth LC 25, LC 16) | Which cover gives a check a pilot can shut, and a two-way stop? Closing time? |
| Cylinders | Short build with a 95 / 120 / 80 mm bored one-piece rod in 34CrNiMo6? Plug life? Seal on a rod that gets 0.09 mm thinner at 350 bar? Lift end stop for 1 530 and 3 600 kN pull? |
| Others | CMA200 flow per spool and accuracy at 5 % opening; HAB sheets; closing time and life of checks and prefill valves; **1.2 mm pilot nozzle in the ZSF 40;** heater mats |

- **CR-B32 (E):** rerun 10 deg with the climb counted, or walk there with the body parallel to the ground if tipping allows; sideways at 0.028 m/s on 25 deg; rerun V3 stuck open with the two stages and check. **CR-B33 (E, A):** transfer 0.60 s on slopes, switch rule for LV1, LV2, LV3, and a 1.1 m slope stride. **Position sensor: rod drawing data and a closed 20 x 3 mm guide tube are proposed in `components.yaml`;** the sensor head in the short cylinder base is the open point.
- **CR-B25 (lead):** INTERFACES: power 6 773 kg, leg 1 103 kg, feed supply 194 bar, oil tank 380 l. **CR-B26 (lead, A, E):** 485 / 385 kN and 293 bar for 80 t.
- **CR-B21 (A):** 4.1 m2 of cooler, room for a 1.45 m pump line. **CR-B29 (C, H):** static 260 kN with the new tilt relief; take C-HY-01 to 03 off the list. **CR-B30 (C, H):** new line caps, 380 bar relief in the arm holding valves; rerun jams and output with H's arm; use the bored cylinder masses. **CR-B31 (A, D):** stainless tanks, two suction wells 200 mm below the oil tank floor.
- **Assumed:** pump efficiency 0.90, oil stiffness 1.2 GPa, level resistance 0.15, leakage 5 %; hardware about GBP 1.34 M, tests 0.74 M.

**Next step:** get the Rexroth and Cummins answers, then test one leg before ordering eight.
