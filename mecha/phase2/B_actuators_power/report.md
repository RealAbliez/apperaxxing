# Package B: actuators and power
Repair 10, with the 90 t study (section 9; D-66). Params P2-1.0, INTERFACES P2-3.11. **Sections 1 to 8 are the 80 t design; 90 t does not fit it yet.** Run `python calc.py` (twelve parts one after another, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. All costs are estimates.**

## 1. Decisions

- **Speed at 80 t and at 78 t: 0.265 m/s level, 0.106 up and 0.108 down 25 deg: 6 / 6 / 8 % above R07, on ground that gives 12 mm.** The 10 % level margin (0.275) is **no longer met**: package G's legs are heavier (2 787 kg each, D-50). A level transfer of 0.48 s, not 0.53, would restore it if package E agrees. Downhill first failed (0.099) and passes after two changes: **slope transfer 0.57 s, not 0.60, and a new downhill foot path** (CR-B34).
- **Hip limiter: two 14 l/min cartridges side by side** for each direction, not one of 28. One stuck wide open passes 70 to 107 l/min of the 130 allowed; only a start of control at 3.2 bar or less would break it. Knee bore 44 on slopes and 78 on the level, as CR-E35.
- **Dirt in the pilot oil (CR-E36) is not solved:** oil that holds both stages of a leg open still fails (package E, 464 to 639 kN). Filters, water sensor and the switch on V3 stay. **The Sun checks and HAWE pilots are out again (D-60): nobody publishes their closing time.** This gives up the second make; and Danfoss prints no closing time either. So the 74 ms trip is **not proven** (section 2).
- **Second shared feed cap in series, behind the filter:** two or three jams 186 kN; **with one cap stuck open 188 kN of 200, passes** (was 212 to 240). Section 6.
- **Engine: Cummins X12, 373 kW at 1 800 rpm, run at 1 750, pumps in line, no splitter box.** Through-drive data come from copies of Rexroth's sheets: **TO VERIFY.**
- **Mass: power 6 873 kg (was 6 870, limit 7 100), leg services 1 112 kg (unchanged, limit 1 250). Arm cylinders 93 kg heavier:** lift and tilt rods are solid now. Bored rods save 1 174 kg on the 40 leg cylinders (was 1 228). Section 5.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks (both stages), Rexroth ZSF 40 prefill valves, M-3SEW 6 pilots, 17 flow limiters per leg. V2's mass is in the V1 and pilot blocks (B-CV-02).

| Flow limiters, l/min (CR-E35, D-58) | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair (was 26) | **2 x 14** | **2 x 14** | 18 / 15 / 8 |
| Knee bore, in; out (was 38; 38, level 66) | **44; 44** | 44; **78** | 14; 58 / 18; 11 / 0; 35 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 8 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 50 / 20 / 20 |

- Two valves in series (LV1, LV2), one per safety set, open the level setting. **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 and the +30 l/min knee rod limiter. Safety set 1 gives the supply and set 2 the return. Two diagonal pairs open at once shuts all.
- **Part, two in series for both ways: Danfoss 2CFRC60**, 350 bar, 0.29 kg, set in steps of 1 l/min. Range 4-40 for 14, the knee's level part 34, 26.5 and 19; range 6-60 for 44.
- **Tolerance: package E assumes +/-5 %; Danfoss prints none.** Its curve falls about 8 % between 40 and 300 bar. **Bench setting at 150 bar and a check at 40 and 300 are needed; +/-5 % is not proven.**
- **One stuck wide open at 216 bar (orifice law, no maker figure):** hip pair 70 l/min if control starts at 14 bar, 92 at 7, 107 at 5. Knee: 173 (44 part) and 134 (34 part). Slope speed and height control do not change.

| Limiters alone, worst leg; m/s with 0 / 5 mm/s of height control (`calc_hip26.py`) | Old set 26, 38/66 | **New set 28, 44/78** | Package E, new set, 5 mm/s |
|---|---|---|---|
| Level, or 10 deg with the body parallel to the ground | 0.277 / 0.265 | **0.327 / 0.293** | 0.270; 0.260 |
| 10 deg ahead, body levelled | 0.150 / 0.119 | **0.161 / 0.130** | 0.130 |
| 25 deg ahead, any slope direction | 0.106 / 0.098 | **0.108 / 0.108** | 0.106 |

- **Height control left (5 mm/s wanted):** 8.0 at 0.25 level, 6.2 at 0.275, 7.6 at 0.10 and 6.6 at 0.106 on 25 deg: all pass. **Fails: 10 deg at 0.25 with the body levelled (limit 0.13), 25 deg sideways above 0.027.**

### Press-down 116 l/min on slopes, 172 level (`calc_slope_land.py`)
Two cap stages in series in the V3 line, each 88 l/min (FAR1-16) with 56 more (2CFRC60) behind a switch check. LV1 (safety set 1, Rexroth) opens the switch of stage 1, LV3 (set 2, HAWE, not part of any trip) that of stage 2. 88 + 28 = 116; 144 + 28 = 172. The caps start to control at 18 to 20 bar: two need 40, 96 are left.

- **LV1 or LV3 stuck in the level setting on a slope:** still 116. All three switches must show no pressure before ground over 10 deg is released. **Both stuck, or both 56 caps wide open: fails in package E's model (419-474 kN).**

| 25 deg: next leg may lift after, s (up / down); speed, m/s | 76.5 t | 78 t | 80 t |
|---|---|---|---|
| **12 mm of give, 1.2 mm pilot nozzle: chosen** | 0.52 / 0.53; 0.110 / 0.110 | 0.54 / 0.55; 0.109 / 0.109 | **0.56 / 0.56; 0.107 / 0.108** |
| **FAR1-16 at -10 %: 106 l/min** | 0.54 / 0.54; 0.109 / 0.109 | 0.55 / 0.56; 0.108 / 0.108 | **0.57 / 0.58; 0.106 / 0.107** |
| FAR1-16 at +10 %: 126 l/min | 0.49 / 0.50; 0.114 / 0.113 | 0.51 / 0.51; 0.113 / 0.112 | 0.52 / 0.53; 0.110 / 0.110 |
| Chosen, **27 mm of give** | 0.67 / 0.68; **0.097 / 0.098** | - | 0.71 / 0.71; **0.095 / 0.095** |

- **The gait uses 0.57 s: at -10 % the downhill step at 80 t comes 0.01 s late.** R07 holds up to 0.65 s. Level press-down is 159 to 185 l/min; the level speed stays 0.265. **Package E ran 116 and 172: it must run 126 and 185.** The 1.2 mm nozzle is **TO VERIFY with Rexroth** (0.8 mm: 0.60 s, 0.103 m/s).
- **Soft ground, 27 mm: fails** (0.093 with caps at -10 %). A 1.1 m stride gives 0.101 at 80 t, but package E allows it only up to 78 t (378 kN of 373).

### Dirt in the pilot oil (CR-E36) and closing time
- **Kept:** 18 HYDAC DFZ 30 filters of 3 micron (part 2062076), water sensor AS 1200, closed switch on V3. Dirt from the drain side and varnish still pass. Both stages share one oil.
- **Closing time.** Pilot M-3SEW 6: off in 10 to 15 ms (maker). **Seat 40 ms: assumed; no maker prints it.** One pilot valve must empty 12 checks. At its rated 25 l/min that leaves **1.4 cm3 a check** for 40 ms. With the only pilot volumes I found, 2.5 cm3 for a small Rexroth check and 10.8 for a large one, the whole trip would take 104 to 263 ms. Package E passes at 75 ms late in a landing and 105 elsewhere, and fails at 130. If Danfoss gives more than 1.4 cm3, each stage needs a larger pilot valve or one for each joint: about 32 kg and GBP 8 000 (estimate).
- **A third stop without pilot oil (idea, not in the design):** each safety set cuts the 24 V of the CMA200 banks, two switches in series per bank; about 4 kg, GBP 5 000 (estimate). **Whether the spools then centre and block, and how fast: TO VERIFY with Danfoss.** They use the same oil, so it may not be independent of dirt.

### Standstill limiter test (R1), new limiter set
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** SE off, WE and V1 on, P1 at 300 bar, one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting). The reading is rail pressure less port pressure. **Outflow:** SE and V1 on, WE off; the reading is the turn of the joint.

| Port | Spool open | Good | Stuck open | Stuck shut | Error of the good reading: 1 % sensors / 2.5 % / all add up |
|---|---|---|---|---|---|
| **In, bar:** hip pair, one of two cartridges (also V3 shut) | 6 % | 80 | 215 | 20 | 14 / 24 / 46 |
| Knee bore, each yaw bore | 6-10 % | 80 | 244 | 0 | 14 / 24 / 46 |
| Yaw bores, level setting | 15 % | 90 | 207 | 13 | 15 / 25 / 48 |
| **V3, each stage alone:** LE and LV1 on, then LE and LV3 | 26 % | 80 | 176 | 5 | 27 with 2.5 % |
| V3, both level caps: LE, LV1, LV3 on | 38 % | 80 | 136, both; **80, one** | 36, one | 27 with 2.5 % |

**Outflow, turn of the joint in deg, good / stuck open / stuck shut** (error 0.14): hip pair, one of two, LE on, 0.80 s 0.65 / 1.04 / 0.32; knee bore 0.40 s 0.86 / 2.67 / 0; knee rod 0.60 s 1.18 / 1.60 / 0; each yaw bore 0.40 s 1.58 / 5.21 / 0; level setting 0.25 s: knee bore 0.95 / 1.83 / 0.54, each yaw bore 2.64 / 4.91 / 0.98; knee rod with LE on 0.50 s 2.54 / 2.89 / 0.98.

- **The test sees every line limiter stuck open or shut, and each 88 cap of V3,** with errors added as root sum square. Both 56 caps open are seen only if each reading is compared with the one stored when the caps were new (4 bar clear; without that 5 bar short). **If all errors add up straight, readings overlap** for: knee rod with LE on, one hip or level yaw cartridge shut, V3 88 cap open or shut, both 56 caps open.
- Pass band 36 to 120 bar (level 45 to 120, V3 caps 52 to 106); needs the CMA200's port sensors and spool opening right to 5 %: **TO VERIFY.** **Not seen:** a hip cartridge jammed part open (at most 51 l/min in, 63 out in a fault, of 130), one jammed 56 cap (its twin still holds), and a part that jams during the walk. 9.8 s a leg, 79 s for all.

**Every chamber in every state** (10 chambers, 7 states, `leg.json`): **none is without a way out, a way in and a relief.**

### Landing with the knee counted (R2)
**Foot ready after 0.27 s level / 0.35 s slope on hard ground, 0.35 / 0.46 with 12 mm of give, 0.44 / 0.61 with 27 mm** (103 / 130 kN). The hip bores set the time, not the knee rod. Two landing feet pull the stance rail down 11 to 14 of 20 bar in 0.15 s: P1 must react in that time.


## 3. Flow, power and speed at 80 t
![Flows](gait_flows.png)

| | Level 0.25 | Up 25 deg, 0.10 | Down 25 deg, 0.10 |
|---|---|---|---|
| Swing / transfer / cycle, s | 0.76 / 0.53 / 5.16 | 0.78 / 0.57 / 10.8 | as up |
| P2 of 466 l/min; swing rail needed / held, bar | 395; 154 / 192 | 198; 166 / 199 | 208; 139 / 201 |
| Prefill ring at the corners, bar (limit 16) | 12.6-14.8 | 12.9-15.0 | 10.3-13.3 |
| Stance rail, l/min incl. preload | 280 at 186 bar | 359 at 195 | 217 at 195 |
| **Engine, incl. 35 kW auxiliaries, of 345 (95 %)** | **293 kW** (291 at 78 t) | **251 kW** (248) | **207 kW** (205) |
| **Speed limit, m/s (margin)** | **0.265 (6 %)**, also at 78 t | **0.106 (6 %)**, also at 78 t | **0.108 (8 %)**, also at 78 t |

- **What lowers the limits:** 1.0 m stride on the level 0.247, **fails**; parts out: section 8. Mass, foot lift or ground resistance +/-20 % stay above 0.25 (313 kW at most). **Downhill:** 20 % more line loss or a poor prefill installation leaves it 1 to 4 bar short.

## 4. Larger engine package (client approved)
| Part | Choice | Mass, kg | Cost, GBP |
|---|---|---|---|
| **Engine** | **Cummins X12 Stage V.** Torque only has to stay flat below 1 800 rpm: 363 kW at 1 750. Need: 293 kW at 0.25; 0.275 would need 354 of 345 with the present transfer | 930 dry (862 on the maker's page) + 60 fluids | 85 000 |
| Aftertreatment; exhaust, mounts | Maker lists 87 kg for the unit; 180 allowed | 180 + 190 | 38 000 |
| Pump line, no splitter box | 2 x A15VLO280 and P3 (Rexroth PVV5-1X/154, 252 l/min) in line. P1's through drive carries 1 596 Nm of 1 915-2 225, the input 3 156 of 5 780 | 296 + 34 + 20 + 75 | 50 000 |
| Cooler | 335 kW oil, 578 kW in all, 4.3 m2 | 1 247 | 68 000 |
| Fuel | 470 l tank: 1.20 shifts on HVO | 569 with DEF | 8 000 |

**Mass of the power group with other choices (limit 7 100 kg):** chosen 6 873. **All fallbacks fail:** X12 with splitter Liebherr PVG 450 D 7 131, Volvo TAD1385VE 7 237, with splitter 7 495.

**The pumps can ask for 3 156 Nm; the engine gives about 1 980.** So the pumps' power limiter must work at all times, or the engine stalls. Its reaction time is not known: asked of Rexroth.

## 5. Pressures, holding, cylinders at 80 t
| Check | Result | Limit | |
|---|---|---|---|
| Hip / knee / yaw, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % |
| Lost leg, settled; legs hold (relief shuts at 90 %) | 372 kN; 14 / 7 % below shutting | 373 | Pass in my model; **382-390 on 25 deg rock by D-63: fails** |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |

**Released poses on 25 deg** (lean 21 deg, uphill shift 0.30 m at its trips 0.26 and 0.34, ankle 1.53 m below the hip pin; package E's code; true directions are far lower, `leg.json`):

| Bar, 78 / 80 t | Foot, kN | Hip | Knee | Yaw |
|---|---|---|---|---|
| Walking, plus 0.47 of the load sideways | 255 / 261 | 225 / 231 | 263 / 270 | 286 / 293 |
| **Leg lost, plus 0.38 of the load sideways** | 361 / 370 | 278 / 285 | 259 / 265 | **316 / 324** |

- **Yaw after a lost leg: passes, relief may open, leg turns up to 0.6 deg.** At 324 bar the relief (304) opens, but the leg still holds 132 of 141 kN sideways and the others take the rest (review C); package E's real directions give 298. **Package G must take 299 kNm on the leg.** Hip and knee stay below 332.
- **Stroke left** with 0.15 m rough ground, 0.05 m placing error and 0.25 m lift: hip 10 in, 32 out; **knee 8 at both ends**, mm. Pass, but thin.
- **RV5 341 bar, proved to open at 332-350** and to shut at 90 %. Parts rated 350 bar see 375 for a moment.
- **Locked, hold, power off:** two shut seats in every loaded port. 87 faults and 3 741 pairs: no valve, pilot or controller fault releases neighbours. **Moving stance:** both stages are open by command; limiters cap the sink at 77 (slope) and 130 mm/s (level) and package E's trip, if it shuts in 74 ms, leaves 15-20 mm sink, 89 mm slide on 25 deg (needs friction 0.92; some slip is likely).
- **SF02:** one leg 6.6e-8 per hour, PL e by numbers; eight legs 5.3e-7, **PL d.** Per leg or per machine is for the assessor. No maker gives closing time or life.

| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm; **bore in the rod** | 190/130 x 590; **95** | 220/160 x 640; **120** | 160/110 x 420; **75** | 140/90 x 870; **60** |
| Dead length, m; Liebherr's series. **No maker has confirmed the short builds** | 0.55; 0.72 | 0.654; 0.80 | 0.47; 0.62 | - |

### Weight (`calc_weight.py`)
**Bored rods, adopted for legs, stick and slew; lift and tilt rods are solid.** All in 34CrNiMo6, rod and eye one forging. The bore is drilled from the piston end, stops 140 mm before the eye and has a pointed end. **The plug rests on a step in the bore** (5 mm, yaw and slew 3): 375 bar pushes it with 325 kN at the hip, 498 at the knee. Fatigue now counts pin friction (0.15) bending the rod, its full moment turning round with every load: an upper bound.

| Cylinder | Hip | Knee | Yaw | Lift (2) | Stick | Tilt | Slew (2) |
|---|---|---|---|---|---|---|---|
| Rod / bore, mm | 130/95 | 160/120 | 110/**75** | 140, **solid** | 180/**115** | 140, **solid** | 90/60 |
| Yield / stress: old solid rod, now | 3.3, 2.3 | 4.1, 2.8 | 3.8, 3.0 | 3.0, 3.8 | 6.0, 5.0 | 4.1, 5.2 | 6.3, 5.4 |
| **Fatigue with pin friction (limit 1)**; bore of repair 9 | 0.48 | 0.00 | 0.13 | 0.61; 2.14 | 0.56; 1.12 | 0.45; 1.58 | - |
| Piston nose, nut preloaded; eye, MPa (limit 467, stick 400) | 431; 59 | 284; 79 | 280; 123 | 183; 166 | 206; 113 | 154; 140 | 182; 43 |
| Mass, kg (saved) | 202 (32) | 285 (54) | 129 (15) | **374** (0) | **609** (91) | **293** (0) | 130 (20) |

- **All pass, with yield / 1.5 as the limit and buckling 7.0 or more (3.5 needed). No weld on a bored rod;** the hip rod would fail (3.0). Eye size is assumed; steel values and fatigue classes are from memory: **TO VERIFY.**
- **Tanks: stainless steel, 2.5 mm. 100 l less oil: a full-size air release test must prove it.** If it fails, 87 kg come back.

## 6. Slew, cutter, feed and the new arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 342 bar = 72 kN.
- **New arm (package H):** stick 260/180 and tilt 240/140 fit one 200 l/min spool each. Bore caps: stick 17.2, tilt 13.9 l/min:

| Shared cap | Two or three jams | Force of 200 kN allowed: mine / package C | Down the face, 13 mm/s wanted |
|---|---|---|---|
| **Two in series, 12 and 12.9 l/min, chosen** | 33.5 mm/s | 186 / 190, pass | 12.4 mm/s (package C 12.3) |
| **Same, first cap stuck open** (second: 13.4 at most) | 35.5 mm/s | **188, pass** (review C 186-190) | - |
| Both stuck open | 49 / 66 mm/s | **240 / 212 and 237, fails** | - |

- One jam: 25 mm/s. Heat 7 kW. **Test before each cut:** two spools open in the air. The sensor between the caps must read low, then jump to about 188 bar when the test valve TV feeds past the first cap. So each cap is proved alone. **Both trips dead: 271 to 302 kN (package C), fails.**
- **Second cap:** Danfoss 2CFRC60, bench-set to stay inside 12.5 to 13.4 l/min; **that window is not proven.** A fixed Danfoss FR5-10 of 14 l/min +/-10 % would give 203 kN and fails.
- **Feed supply: 201.7 bar +/-4 %, 193.6 to 209.8;** 193.5 needed at most with two caps, 210 allowed. No room is left. The trip of the supply sensor moves from 205 to 212 bar.

## 7. Package C's requests CR-C16 and CR-C17 (`calc_arm_level.py`)
- **Two shared caps with a 3 micron filter between them, no bypass** (section 6; cutting stops when it clogs): Rexroth 2FRM 6 B 16Q, Danfoss 2CFRC60, test valve M-3SEW 6, sensor, HYDAC DF 60 BH4HC, **TO VERIFY**; 13.3 kg.
- **Slew damper:** at 30 % swing 111 kNm, at 50 % 127, relief shuts to 147. **Works fully only if both slew lines are trapped at 70 bar before cutting and the body is levelled;** if not, the relief opens at 30 %. 2 x HYDAC SBO210-1.4, 30 bar, 2.5 mm orifice, **TO VERIFY**; 18.8 kg.
- **Level the body, 5 deg:** 42 l at 127 l/min, **35 s** each way at 15 mm/s; stroke left 43 mm (13 with a foot also lifted). No new part.

## 8. Requirements
| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 78 and 80 t, 12 mm of give | 0.265 / 0.106 / 0.108 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 6 / 6 / 8 % |
| **10 % margin, level** | 0.265 | 0.275 | **Not met**; transfer 0.48 s would restore it |
| **R07 on 25 deg, ground gives 27 mm** | 0.095 at 80 t; 0.097 at 76.5 | 0.10 | **Fails**; 1.1 m stride 0.101, not allowed at 80 t |
| **R07 on rubble with refused feet (package E)** | 0.245-0.248 at 12 mm; 0.193 and 0.087 at 20 mm | 0.25; 0.10 | **Fails** |
| **Downhill, CMA200 rated per section** | 0.099 m/s | 0.10 | **Fails; ask Danfoss** |
| **Oil holds both valve stages of a leg open** (package E, 80 t) | 464-506 settled, 568-639 peak | 373; 463 | **Fails**; critical with crew aboard while walking |
| **Trip, 74 ms: closing time of the holding checks** | 40 ms assumed; 104-263 ms in all with other valves' volumes | 75 late in a landing, 105 | **Not proven**; Danfoss, then rig |
| **V3: LV1 and LV3 both stuck; both 56 caps wide open** (package E) | 419 / 448; 419 / 474 | 373; 463 | **Fails**; found at standstill, two makes |
| R08, moving legs, one computer fault; with V3 stuck open or a limiter jammed, 76.5 t (E) | 20 mm, about 365 kN; 368 | 30 mm; 373 | Pass in the model; **80 t with a jam and press-down 126 / 185 not run; rig test needed** |
| **Same, load reading frozen in both sets, 80 t, 25 deg** (package E) | 399 | 373 | **Fails** |
| **Lost leg, 80 t**, peak; on 25 deg rock settled / peak (D-63) | 484; 382-390 / 516 kN | 463; 373 / 520 once | **Fails** |
| **280 bar foothold rule, 80 t** | 0.692 bar per kN allowed, 0.722 needed | - | **Fails** |
| **10 deg at level speed, body levelled** | 0.130 m/s | 0.25 | **Fails**; body parallel to the ground passes |
| **Both caps stuck open; both trips dead** | 240; 271-302 kN | 200 | **Fails** |
| **R11 output, 50 / 75 / 100 MPa** | 25.8 / 16.9 / 9.1 t/h | 30 / 20 / 10 | **Fails** (package C) |
| **R07 with a part out or soft ground** | No P3: 0.244 and 0.065 downhill; one accumulator 0.239; ground resistance doubled 0.226 | 0.10; 0.25; 0.25 | **Fails** |
| **Cold start, -10 C, no heating** | 7.7 kW | 11.2 | **Fails**; with block heater passes |
| **Limiter test, all errors added straight** | Readings overlap at six places | No overlap | **Fails**; shut ones only cost speed |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| R15 / R16; power / leg mass | 1.20 shifts HVO / 58-64 deg C; 6 873 / 1 112 kg | 1 / 70; 7 100 / 1 250 | Pass; engine heat data unread |

## 9. 90 t study (D-66, `calc_90t.py`)
Foot loads 293 kN walking, 440 settled, 580 once. Yaw after a lost leg: package E's 298 bar at 80 t, scaled. **The bores belong to the lead (params), so parts list and masses above are still the 80 t design.**

| At 90 t | Present bores 190/130, 220/160, 160/110 | **Proposed: hip 200/140, knee 230/175, yaw 170/115** | Limit |
|---|---|---|---|
| Walking, worst reach and height: hip / knee / yaw, bar | 289 / **349** / **325** | 261 / 319 / 285 | 332 / 332 / 304 |
| Lost leg, true directions | 200 / 205 / **335** | 181 / 188 / 294 | same |
| Same, side push 0.38 any way | **339** / 316 / **386** | 306 / 323 / **338** | same; yaw relief may open |
| Lost leg in time: peak hip / knee, bar | 406 / 443; **knee relief stays open** | 371 / 408; reliefs shut | parts rated 350: **makers to confirm** |
| Rod MPa; buckling; fatigue | 300; 11.4; 0.57 | 292; 13.2; 0.46 | 400-467; 3.5; 1 |
| Engine level / up / down, kW; P2, l/min | 304 / 266 / 216; 395 | 320 / 272 / 236; 431 | 345; 466 |
| Press-down on slopes, l/min; next leg after, s | 116; 0.65 / 0.66 | 128; 0.58 / 0.59 | - |
| **Speed level / up / down, m/s** | 0.265 / **0.099 / 0.099** | 0.262 / 0.103 / 0.104 | 0.25 / 0.10 / 0.10 |
| Leg services / power, kg | 1 112 / 6 873 | 1 206 / 6 907 | 1 250 / 7 100 |
| **Highest mass, t** (caps at -10 %: 92) | yaw 81.6, knee 85.7, slope speed 88, hip 88.2 | **93** (yaw 93.0, slope speed 93, knee 93.7, hip 97.7) | 90 |

- **Engine, pumps and cooler stay** (oil heat with 15 % spare 328 of 335 kW): most of the power swings the legs, not the machine. The engine reaches 345 kW near 110 t. R07 fails first on the slope, through landing time, not power. At 86 / 88 t with the new bores: 316 / 318 kW, 0.107 / 0.106 m/s.
- **Limiters, same cylinder speeds, l/min:** hip pair 31, knee bore 48 and 85, knee rod 19, yaw 30 and 80; V3 caps 97 + 60: press-down 117-139 on slopes, 174-202 level. Relief settings stay. RV8 (250 l/min) would see 273: **TO VERIFY.**
- **Fails at 90 t:** ground giving 27 mm (0.090; 0.097 with 1.1 m stride). Other fails of section 8 stay; leg faults are not rerun at 90 t.
- **CR-B37 (lead):** these bores; about 750 kg more on the machine. **CR-B38 (G):** barrels 12 mm wider (package G has 10 mm clearance at the yaw barrel, 6 are used); side moment 341 kNm x cos(yaw), was 299. **CR-B39 (E), rerun at 90 t:** limiter set, press-down at 139 and 202, lost leg with yaw relief, foothold rule (440 kN must stay under 332 bar), hidden jams, 0.59 s transfer, 1.1 m stride.

## 10. TO VERIFY and requests
Questions to makers: `maker_questions.md`. Also open: cylinder makers (short build, one-piece rod with stepped bore and plug, seal on a rod that gets 0.09 mm thinner at 375 bar), HYDAC (DFZ 30: 23 or 80 l/min), HAB accumulator sheets, heater mats.

- **CR-B34 (E, A):** slope transfer 0.57 s and the new downhill foot path; level transfer 0.48 s if the 10 % margin is wanted; rerun hidden limiter jams at 80 t and press-down at 126 and 185 l/min. **CR-B35 (E):** 18 filter switches, 8 V3 switches, a water sensor, the sensor between the feed caps and the test valve TV for the signal list; feed trip 212 bar.
- **CR-B25 (lead):** power 6 873 kg, leg 1 112 kg, feed supply 201.7 bar, oil tank 380 l. **CR-B21 (A):** 4.3 m2 of cooler, 1.45 m pump line. **CR-B29 (C):** take C-HY-01 to 03 off the list. **CR-B36 (H, C):** lift cylinder 374 kg each, stick 609, tilt 293. Assumed: pump efficiency 0.90, level resistance 0.15, leakage 5 %. Hardware about GBP 1.36 M, tests 0.74 M.
