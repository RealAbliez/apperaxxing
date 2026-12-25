# Package B: actuators and power, 90 t
Repair 11. Design mass 90 t (D-66), leg cylinders of D-67, INTERFACES P2-3.12. `params.yaml` still holds the old bores and 76.5 t; my scripts set the new values themselves (`legflow.py`). Run `python calc.py` (eleven parts, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. Package E has not run its fault models at 90 t. All costs are estimates.**

## 1. Decisions

- **Speed at 90 t: 0.262 m/s level, 0.102 up and 0.104 down 25 deg: 5 / 2 / 4 % above R07, on ground that gives 12 mm.** The 10 % level margin (0.275) is **not met**: it needs 386 kW of 345.
- **Leg cylinders: hip 200/140, knee 230/175, yaw 170/115.** They carry up to **93 t** (yaw 93.0, slope speed 93, knee 93.7, hip 97.7); 92 t with the flow caps at -10 %. The old bores stopped at 81.6 t.
- **Limiters keep the cylinder speeds of the agreed set,** so all flows grow with the piston areas. Slope transfer is now 0.60 s, not 0.57.
- **Yaw rod relief RV8 stays one DBDS 20 a rod.** The rod pushes out 273 l/min, but the relief sees at most 151 of its 250 (section 5).
- **Peaks of 380 and 409 bar after a lost leg meet parts rated 350.** No relief can clip them. **Six part types have no published rating that high: asked of the makers** (section 5).
- **Engine, pumps and cooler stay:** Cummins X12, 320 of 345 kW at 0.25 m/s.
- **Mass: power 6 909 kg (limit 7 100), leg services 1 207 kg (limit 1 250): 757 kg more on the eight legs** than at 80 t. Hardware about GBP 1.41 M (was 1.36), tests 0.75 M.
- **Dirt in the pilot oil is not solved, and the closing time of the holding checks is not proven** (section 2).

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks (both stages), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 17 flow limiters per leg.

| Flow limiters, l/min | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair, two side by side | **15 + 16** | 15 + 16 | 20 / 17 / 9 |
| Knee bore, in; out | **48; 48** | 48; **85** | 16; 63 / 19; 12 / 0; 38 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 8 / 0 |
| Each yaw bore | **30** (22 mm/s) | **80** (59 mm/s) | 56 / 22 / 22 |

- LV1 and LV2 in series, one per safety set, open the level setting. **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 and the +30 l/min knee rod limiter. Two diagonal pairs open at once shuts all.
- **Part: Danfoss 2CFRC60,** set in steps of 1 l/min. Range 4-40 for 15, 16, 19, 30 and 37 (knee level part); range 6-60 for 48, 50 (yaw level part) and 60. **Package E assumes +/-5 %; Danfoss prints none:** bench setting needed, not proven.
- **One stuck wide open at 216 bar (orifice law, no maker figure):** hip pair 79 l/min if control starts at 14 bar, 105 at 7, 121 at 5; the 130 allowed is reached at 4.2 bar or less. Knee: 189 (48 part) and 145 (37 part).

| Limiters alone, worst leg (`calc_hip26.py`) | m/s with 0 / 5 mm/s of height control | Height control left, mm/s (5 wanted) |
|---|---|---|
| Level, or 10 deg with the body parallel to the ground | 0.326 / 0.293 | 8.0 at 0.25 |
| **10 deg ahead, body levelled** | 0.161 / **0.130** | **Fails at 0.25**; 6.6 at 0.12 |
| 25 deg ahead, any slope direction | 0.108 / 0.108 | 7.6 at 0.10 |
| **25 deg sideways** | 0.033 / **0.027** | **Fails above 0.027** |

**10 deg uphill in the level gait needs 362 of 345 kW: at most 0.239 m/s,** whatever the body does.

### Press-down 128 l/min on slopes, 188 level (`calc_slope_land.py`)
Two cap stages in series in the V3 line, each 97 l/min (FAR1-16) with 60 more (2CFRC60, the top of its range) behind a switch check. LV1 (safety set 1, Rexroth) opens the switch of stage 1, LV3 (set 2, HAWE) that of stage 2. The two stages need 40 bar to control; 92 are left on slopes, 97 level. **LV1 or LV3 stuck in the level setting on a slope:** still 128.

| 25 deg: next leg may lift after, s (up / down); speed, m/s | 86 t | 90 t | 92 t |
|---|---|---|---|
| **12 mm of give, 128 l/min: design** | 0.55 / 0.56; 0.108 / 0.107 | **0.58 / 0.59; 0.103 / 0.104** | 0.60 / 0.61; 0.101 / 0.102 |
| **FAR1-16 at -10 %: 117 l/min** | - | **0.60 / 0.61; 0.102 / 0.103** | 0.61 / 0.62; 0.100 / 0.102 |
| FAR1-16 at +10 %: 139 l/min | - | 0.55 / 0.56; 0.108 / 0.107 | 0.57 / 0.58; 0.106 / 0.106 |
| **27 mm of give** | 0.70 / 0.71; **0.092 / 0.095** | 0.74 / 0.74; **0.090 / 0.092** | - |

- These speeds take the transfer as short as the foot allows. The gait uses 0.60 s in both directions: 0.102 / 0.104. At -10 % the downhill step comes 0.01 s late.
- **Soft ground, 27 mm: fails.** A 1.1 m stride gives 0.099 / 0.097 and still fails.
- **The 1.2 mm pilot nozzle in the prefill valves is needed now:** with the maker's 0.8 mm the speed is 0.098. **TO VERIFY with Rexroth.**
- Level press-down is 174 to 202 l/min with the tolerance; the level speed stays 0.260 or more. Two feet landing on ground that gives 27 mm pull the stance rail down to 172 bar, 171 are needed: one bar left. A 32 l AC1 would give 179.
- **Foot ready after** 0.28 s level / 0.36 slope on hard ground, 0.36 / 0.47 with 12 mm of give, 0.45 / 0.62 with 27 mm (116 / 146 kN).

### Dirt in the pilot oil (CR-E36) and closing time
- **Kept:** 18 HYDAC DFZ 30 filters of 3 micron, water sensor AS 1200, closed switch on V3. Dirt from the drain side and varnish still pass. Both stages share one oil.
- **Closing time.** Pilot M-3SEW 6: off in 10 to 15 ms (maker). **Seat 40 ms: assumed; no maker prints it.** One pilot valve must empty 12 checks: at 25 l/min that leaves **1.4 cm3 a check.** With the pilot volumes of two other Rexroth checks, 2.5 and 10.8 cm3, the whole trip would take 104 to 263 ms. Package E passes at 75 ms late in a landing and 105 elsewhere, and fails at 130. If Danfoss gives more than 1.4 cm3: larger pilot valves, about 32 kg and GBP 8 000 (estimate).
- **A third stop without pilot oil (idea, not in the design):** each safety set cuts the 24 V of the CMA200 banks; about 4 kg, GBP 5 000 (estimate). **Whether the spools then centre and block: TO VERIFY with Danfoss.**

### Standstill limiter test
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting); the reading is rail less port pressure. **Outflow:** the reading is the turn of the joint.

| Inflow, bar | Spool open | Good | Stuck open | Stuck shut |
|---|---|---|---|---|
| Hip pair, one of two cartridges (also V3 shut) | 7 % | 80 | 213 | 21 |
| Knee bore, each yaw bore; yaw level setting | 7-11 %; 17 % | 80; 90 | 244; 207 | 0; 13 |
| **V3, each stage alone:** LV1, then LV3 | 29 % | 80 | 173 | 5 |
| V3, both level caps: LV1 and LV3 on | 42 % | 80 | 136, both; **80, one** | 37, one |

**Outflow, deg, good / stuck open / stuck shut** (error 0.14): hip pair, one of two, 0.80 s 0.64 / 1.01 / 0.33; knee bore 0.40 s 0.86 / 2.51 / 0; knee rod 0.60 s 1.21 / 1.74 / 0; each yaw bore 0.40 s 1.58 / 5.29 / 0; level setting 0.25 s: knee bore 0.95 / 1.75 / 0.54, yaw bore 2.64 / 4.96 / 0.98; knee rod with LE on 0.50 s 2.60 / 3.04 / 1.01.

- **The test sees every line limiter stuck open or shut, and each 97 cap of V3,** with errors added as root sum square. Both 60 caps open are seen only against the reading stored when they were new (3 bar clear with 2.5 % sensors). **If all errors add up straight, readings overlap** for one hip or level yaw cartridge shut, the 97 cap open or shut, and both 60 caps open.
- Pass band 36 to 120 bar (level 45 to 120, V3 caps 52 to 106). **Not seen:** a hip cartridge jammed part open (at most 56 l/min in, 71 out in a fault, of 130), one jammed 60 cap (its twin still holds), and a part that jams during the walk. 9.8 s a leg, 79 s for all.

**Every chamber in every state** (10 chambers, 7 states, `leg.json`): **none is without a way out, a way in and a relief.**

## 3. Flow, power and speed at 90 t
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.76 / 0.53 / 5.16 | 0.74 / 0.60 / 10.74 | as up |
| P2 of 466 l/min; swing rail needed / held, bar | 431; 149 / 191 | 214; 178 / 198 | 258; 163 / 200 |
| Prefill ring at the corners, bar (limit 16) | 12.5-14.9 | 12.7-15.1 (**15.8 at a valve**) | 9.6-13.0 |
| Stance rail, l/min incl. preload | 311 at 191 bar | 395 at 193 | 251 at 193 |
| **Engine, incl. 35 kW auxiliaries, of 345 (95 %)** | **320 kW** | **272 kW** | **237 kW** |
| **Speed limit, m/s (margin)** | **0.262 (5 %)** | **0.102 (2 %)** | **0.104 (4 %)** |

- Auxiliaries come to 36 kW, not 35: 1 kW more on the engine.
- **What lowers the level limit under 0.25: fails with** 1.0 m stride (0.249), foot lift +20 % (0.243), transfer +20 % (0.238), stance rail 60 bar higher (0.242). Mass or valve losses +20 % stay above. **Downhill:** 20 % more line loss leaves the swing 5 bar short, a poor prefill installation 11.
- **To gain margin (package E):** level transfer 0.48 s gives 0.269; 0.44 s on firm ground 0.272, and 0.114 / 0.113 on slopes.

## 4. Engine package (client approved)
| Part | Choice | Mass, kg | Cost, GBP |
|---|---|---|---|
| **Engine** | **Cummins X12 Stage V,** 363 kW at 1 750 rpm if its torque stays flat (**TO VERIFY**). Need 320 kW = 1 748 Nm for hours | 930 dry (862 on the maker's page) + 60 fluids | 85 000 |
| Aftertreatment; exhaust, mounts | Maker lists 87 kg for the unit; 180 allowed | 180 + 190 | 38 000 |
| Pump line, no splitter box | 2 x A15VLO280 and P3 (Rexroth PVV5-1X/154, 252 l/min) in line. P1's through drive carries 1 596 Nm of 1 915-2 225, the input 3 156 of 5 780: **TO VERIFY** | 296 + 34 + 20 + 75 | 50 000 |
| Cooler | 335 kW oil (285 at 0.25 m/s: 17 % spare; 8 % at the engine's 95 %), 577 kW in all, 4.3 m2 | 1 247 | 68 000 |
| Fuel | 470 l tank: 1.17 shifts on HVO | 569 with DEF | 8 000 |

**Other choices fail the 7 100 kg:** X12 with splitter 7 167, Volvo TAD1385VE 7 272, with splitter 7 530. **The pumps can ask for 3 156 Nm; the engine gives 1 980.** Their power limiter must work at all times; its reaction time is asked of Rexroth.

## 5. Pressures, holding, cylinders
| Bar at 90 t: hip / knee / yaw | Result | Relief 332 / 332 / 304 |
|---|---|---|
| Walking 293 kN, worst reach and height | 261 / 319 / 285 | Pass; 4 % left at the knee |
| Walking, side push 0.47 of the load any way, released poses | 234 / 310 / 289 | Pass |
| **Lost leg 440 kN settled,** true directions | 181 / 188 / 294 | Pass |
| **Same, side push 0.38 any way** | 306 / 323 / **338** | Yaw relief may open; leg turns up to 0.6 deg and still holds |
| Same at the worst reach of `loads.json` | **337** hip | **Must be barred by package E's foothold rule** |
| **Lost leg 580 kN once, in time** | **peak 371-380 / 409 / 353** | Hip and knee reliefs open 0.2-0.6 s, foot sinks 2-4 mm, **legs hold in all 24 directions**; the knee settles at 315 bar, where its relief shuts: no margin |

**RV8, one yaw rod relief (`calc_hold.py` section 6).** Power lost at full swing: the spools shut in 55 ms and the oil in the line gives way, so the relief sees 151 l/min, 184 with a 10 % faster swing, 234 if the spools shut at once. Peak 355 to 368 bar of 400. DBDS 30 passes 330 l/min but only up to 315 bar. **The pressure rise at these flows is TO VERIFY.**

**Parts that see the peak: 380 bar hip, 409 knee, 355 yaw rod**

| Part | Published | Result |
|---|---|---|
| Leg cylinders | Designed for 380 / 410 / 375 | OK by calculation; cylinder makers |
| RV5 (DBDS 4); RV8 (DBDS 20) | 500; 400 | OK |
| V1 to V3 (LC); port sensors (DST P92S) | 420; 600 | OK |
| **4CK120,** hip bores | 350 | **Question.** Higher rated sister 4CKD90, 420 bar, passes only 90 of the 107 l/min |
| **4CK300,** knee bore; yaw rods | 350 | **Question** |
| **ZSF 40,** port B | 350 | **Question** |
| **2CFRC60; Parker 787TC hose;** moving stance only | 350 | **Question** |
| **CMA200 port,** moving stance only | 380 (listing) | Hip at the limit; **knee above it: question** |
| V3 caps (FAR1-16, 2CFRC60) | 350 | Not reached: check CV3 keeps the pressure out |

A relief cannot help hip and knee: its 1.5 mm orifice, which stops a stuck relief from dropping the leg, passes 5 to 9 l/min. 409 bar is 1.17 times the rating, at most five times in 5 000 h [A]: that is an argument, not a rating.

- **Locked, hold, power off:** two shut seats in every loaded port. 87 faults and 3 741 pairs: no valve, pilot or controller fault releases neighbours. **Moving stance:** both stages are open by command; the limiters cap the sink at 77 mm/s (slope) and 130 (level); with package E's trip, if it shuts in 74 ms, 15-20 mm sink and 89 mm slide on 25 deg (needs friction 0.92; some slip is likely).
- **SF02:** one leg 6.6e-8 per hour, PL e by numbers; eight legs 5.3e-7, **PL d.** Per leg or per machine is for the assessor.
- **Stroke left** with rough ground, placing error and lift: hip 10 in, 32 out; **knee 8 at both ends**, mm: thin.

### Cylinders and weight (`calc_weight.py`)
Bored rods for legs, stick and slew; lift and tilt solid. 34CrNiMo6, rod and eye one forging, drilled from the piston end, plug on a step, **no weld**.

| Cylinder | Hip (16) | Knee (8) | Yaw (16) | Lift (2) | Stick | Tilt | Slew (2) |
|---|---|---|---|---|---|---|---|
| Bore/rod x stroke, mm | **200/140 x 590** | **230/175 x 640** | **170/115 x 420** | rod 140 | rod 180 | rod 140 | 140/90 x 870 |
| Bore in the rod, mm | 105 | 140 | 85 | solid | 115 | solid | 60 |
| Rod stress at peak / limit, MPa | 296 / 467 | 295 / 400 | 272 / 467 | 184 / 467 | 120 / 400 | 138 / 467 | 131 / 467 |
| Buckling (3.5 needed) | 13.0 | 16.1 | 14.4 | 7.0 | 16.8 | 33.1 | 8.6 |
| Fatigue with pin friction (limit 1) | 0.45 | 0.01 | 0.35 | 0.61 | 0.56 | 0.51 | - |
| Mass (saved by the bore), kg | 224 (38) | 312 (71) | 142 (18) | 374 | 609 (91) | 300 | 130 (20) |
| Dead length here; Liebherr series, m | 0.55; 0.75 | 0.654; 0.80 | 0.47; 0.71 | - | - | - | - |

**No maker has confirmed the short builds. 230/175 and 170/115 are not in Liebherr's series:** seals are asked. Steel values and fatigue classes are from memory: **TO VERIFY.** **Package H's requests:** the tilt rod eye takes the 150 mm bore, but only with 280 mm outside, not H's 260 (fatigue 0.49 against 1.63 of 1; +7 kg). The lift barrel can end 185 mm before the rod pin: stroke 1.04 m and buckling 7.0 stay, 11 mm of length to spare on assumed piston and head lengths; maker to confirm. Stainless tanks; 100 l less oil needs a full-size air release test.

## 6. Slew, cutter and cutting feed (no change with the mass)
- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 72 kN. Slew damper, body levelling (35 s each way) and stroke for it as filed (CR-C16, CR-C17; `calc_arm_level.py` rerun at 90 t).
- **Two shared feed caps in series, 12 and 12.9 l/min, with the 3 micron filter between:** two or three jams 186 kN (package C 190) of 200; with the first cap stuck open 188. **Both stuck open 240, both trips dead 271 to 302: fails.** The test before each cut proves each cap alone. The window 12.5 to 13.4 l/min of the second cap is **not proven**.
- **Feed supply 201.7 bar +/-4 %, 193.6 to 209.8;** 193.5 needed, 210 allowed: no room left. Trip of the supply sensor 212 bar.

## 7. Requirements
"E" = package E's result at 80 t or less. "Scaled" = E's load times 90 t over the mass it ran, not run.

| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 12 mm of give | 0.262 / 0.102 / 0.104 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 5 / 2 / 4 % |
| **10 % margin, level** | 0.262 | 0.275 | **Not met** |
| **R07 on 25 deg, ground gives 27 mm** | 0.090 / 0.092 | 0.10 | **Fails** |
| **R07 on rubble with refused feet** (E) | 0.245-0.248 at 12 mm; 0.193 and 0.087 at 20 mm | 0.25; 0.10 | **Fails** already at 80 t |
| **Downhill, CMA200 rated per section; or 170 l/min a spool** | 0.098; 0.096 (level 0.240) | 0.10; 0.25 | **Fails; ask Danfoss** |
| **R07 with a part out** | No P3: 0.227 level, 0.060 down; one accumulator 0.234; ground resistance doubled 0.196 | 0.25; 0.10 | **Fails** |
| **10 deg at level speed** | 0.130 body levelled; 0.239 body parallel | 0.25 | **Fails** |
| **Peak of 409 bar on 350 bar parts** | Section 5 | Rating | **Not proven**; makers |
| **Oil holds both valve stages of a leg open** (E) | 464-506 settled, 568-639 peak; more at 90 t | 440; 580 | **Fails**; critical with crew aboard while walking |
| **Trip, 74 ms: closing time of the checks** | 40 ms assumed; 104-263 ms with other valves' volumes | 75 late in a landing, 105 | **Not proven** |
| **V3: LV1 and LV3 both stuck; both level caps open** (E) | 419 / 448; 419 / 474, scaled 471 / 504; 471 / 533 | 440; 580 | **Fails**; found at standstill |
| R08, one computer fault, a limiter jammed (E, 76.5 t) | 20 mm; 368 kN, scaled 433 | 30 mm; 440 | **Not run at 90 t;** 2 % left |
| **Same, load reading frozen in both sets, 25 deg** (E) | 399, scaled 449 | 440 | **Fails** by scaling |
| Foothold rule, 332 bar at 440 kN | 287 bar in the gait's steepest foothold | 332 | Pass; E's rule still says 280 bar |
| **Both feed caps open; both trips dead** | 240; 271-302 kN | 200 | **Fails** |
| **R11 output, 50 / 75 / 100 MPa** (package C) | 25.8 / 16.9 / 9.1 t/h | 30 / 20 / 10 | **Fails** |
| **Cold start, -10 C, no heating** | 7.7 kW | 11.2 | **Fails**; with block heater passes |
| **Limiter test, all errors added straight** | Readings overlap | No overlap | **Fails**; section 2 |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| R15 / R16; power / leg mass | 1.17 shifts HVO / 61-66 deg C; 6 909 / 1 207 kg | 1 / 70; 7 100 / 1 250 | Pass; engine heat data unread |

## 8. Open points and requests
Questions to makers: `maker_questions.md`, issue 2. Also open: HYDAC (DFZ 30: 23 or 80 l/min), HAB accumulator sheets, heater mats. Assumed: pump efficiency 0.90, level resistance 0.15, leakage 5 %.

- **CR-B39 (E): reruns at 90 t, when the controls are decided.** This is the whole list:
  1. Limiters 31 / 48 / 85 / 19 (49) / 30 / 80 l/min, with one hidden jam (hip 56 in, 71 out; one wide open up to 130).
  2. Press-down at 139 on slopes and 202 level; both level caps open.
  3. Lost leg with the yaw relief; computer fault; load reading frozen; oil holding both stages; all against 440 and 580 kN.
  4. Foothold rule: 440 kN must stay under 332 bar at the hip.
  5. Slope transfer 0.60 s and the downhill foot path; stride 1.1 m; level transfer 0.48 s.
  6. Walk on rubble; height control 5 mm/s; load from pressure with 0.255, not 0.266.
  7. Signals: 18 filter switches, 8 V3 switches, water sensor, sensor PF and valve TV between the feed caps, feed trip 212 bar.
- **CR-B40 (lead):** put the D-67 bores in params; power 6 909 kg, leg services 1 207 kg each. It replaces CR-B25 and CR-B37. **CR-B21 (A):** 4.3 m2 of cooler, 1.45 m pump line. **CR-B29 (C):** take C-HY-01 to 03 off the list. **CR-B36 (H, C):** lift 374 kg each, stick 609, **tilt 300 with a 280 mm rod eye** (H's list). The arm cylinders are counted in H's list only; C's list still shows older ones, C-CY-01 to 03. **CR-B38 (G):** done by D-67.
