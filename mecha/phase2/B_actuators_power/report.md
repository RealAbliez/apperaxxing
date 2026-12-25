# Package B: actuators and power
Repair 9. Params P2-1.0, INTERFACES P2-3.9. Run `python calc.py` (eleven parts one after another, each under 60 s of processor time), then `python make_figures.py`. Tags refer to `circuit.svg` and `components.yaml`; sources (S-B#) are in `sources.md`. **Results are quasi-static with leg inertia, except the lost-leg, slide, slewing and jammed-spool models. Nothing has been built or tested, and no assessor has seen the safety figures. All costs are estimates.**

## 1. Decisions

- **Speed at 80 t and at 78 t: 0.265 m/s level, 0.106 up and 0.108 down 25 deg: 6 / 6 / 8 % above R07, on ground that gives 12 mm.** The 10 % level margin (0.275) is **no longer met**: package G's legs are heavier (2 787 kg each, D-50). A level transfer of 0.48 s, not 0.53, would restore about 0.275; package E must agree. Downhill first failed (0.099) and passes after two changes: **slope transfer 0.57 s, not 0.60, and a new downhill foot path** (CR-B34).
- **Limiters of CR-E35 adopted: hip 28, knee bore 44 on slopes and 78 on the level.** Danfoss cartridges exist for all of them. **Not proven: a hip cartridge stuck wide open must pass at most 130 l/min.** I estimate 110, but the maker gives no figure. Section 2.
- **Dirt in the pilot oil (CR-E36): stage B now has valves of another make** (Sun checks, HAWE pilots; LV3 also HAWE), 18 pilot filters of 3 micron, a water sensor and a closed switch on V3. This makes the fault less likely. **It does not remove it: oil that holds both stages of a leg open still fails (package E, 464 to 639 kN).**
- **Shared feed cap 12 l/min (D-46):** two or three jams 33.5 mm/s, 186 kN by my run and 190 by package C's, of 200. **Cap stuck open: 212 to 240 kN, fails.** Section 6.
- **Engine: Cummins X12, 373 kW at 1 800 rpm, run at 1 750, pumps in line, no splitter box.** Through-drive data come from copies of Rexroth's sheets: **TO VERIFY.**
- **Mass: power 6 870 kg (was 6 773, limit 7 100), leg services 1 112 kg (was 1 103, limit 1 250).** The second make and the filters add this. Bored piston rods still save 1 228 kg on the 40 leg cylinders. Section 5.

## 2. Leg circuit
![Circuit](circuit.png)

Main parts: Danfoss CMA200 metering valves, 4CK300 and 4CK120 pilot-to-open checks (stage A), Sun CKIB and CKEB (stage B), Rexroth ZSF 40 prefill valves, Rexroth M-3SEW 6 and HAWE NBVP 16 pilots, 15 flow limiters per leg.

| Flow limiters, l/min (CR-E35, D-58) | Slope, always active | Level under 10 deg | Used at 0.25 level / 0.10 up / 0.10 down |
|---|---|---|---|
| Hip bore pair (was 26) | **28** | **28** | 18 / 15 / 8 |
| Knee bore, in; out (was 38; 38, level 66) | **44; 44** | 44; **78** | 14; 58 / 18; 11 / 0; 35 |
| Knee rod, out | 19 (**49 while a leg swings or lands**) | same | 7 / 8 / 0 |
| Each yaw bore | 26.5 (22 mm/s) | **71 (59 mm/s)** | 50 / 20 / 20 |

- Two valves in series (LV1, LV2), one per safety set, open the level setting. **LE opens three things for the leg whose turn it is:** V2, the hip bypass V3 and the +30 l/min knee rod limiter. Safety set 1 gives the supply and set 2 the return. Two diagonal pairs open at once shuts all.
- **Part, two in series for both ways: Danfoss 2CFRC60**, 350 bar, 0.29 kg, set in steps of 1 l/min. Range 4-40 for 28, the knee's level part 34, 26.5 and 19; range 6-60 for 44. Second source: Sun FCDB, 0.4-45.
- **Tolerance: package E assumes +/-5 %. Danfoss prints none.** Its curve falls about 8 % between 40 and 300 bar, so a setting in the middle already uses +4 / -3 %. **Bench setting at 150 bar and a check at 40 and 300 bar are needed; +/-5 % is not proven.**
- **Stuck wide open at 216 bar (my estimate, orifice law):** hip 110 l/min if control starts at 14 bar, **130 if it starts at 10 bar, 156 at 7 bar.** Knee: 173 (44 part) and 134 (34 part). The hip limit of 130 holds only if control starts at 10.0 bar or more. If Danfoss cannot confirm: two Danfoss FR5-10 of 14 l/min side by side, one jammed gives 79.

| Limiters alone, worst leg; m/s with 0 / 5 mm/s of height control (`calc_hip26.py`) | Old set 26, 38/66 | **New set 28, 44/78** | Package E, new set, 5 mm/s |
|---|---|---|---|
| Level, or 10 deg with the body parallel to the ground | 0.277 / 0.265 | **0.327 / 0.293** | 0.270; 0.260 |
| 10 deg ahead, body levelled | 0.150 / 0.119 | **0.161 / 0.130** | 0.130 |
| 25 deg ahead, any slope direction | 0.106 / 0.098 | **0.108 / 0.108** | 0.106 |
| Sideways: level; 10 deg; 25 deg | 0.045; 0.037; 0.024 (with 5) | **0.049; 0.041; 0.027** (with 5) | 0.051; 0.041-0.048; 0.028 |

- **Height control left (5 mm/s wanted):** 8.0 at 0.25 level, 6.2 at 0.275, 7.6 at 0.10 and 6.6 at 0.106 on 25 deg: all pass. **Fails: 10 deg at 0.25 with the body levelled (limit 0.13), 25 deg sideways above 0.027.**

### Press-down 116 l/min on slopes, 172 level (`calc_slope_land.py`)
Two cap stages in series in the V3 line, each 88 l/min (FAR1-16) with 56 more (2CFRC60) behind a switch check. LV1 (safety set 1, Rexroth) opens the switch of stage 1, LV3 (set 2, HAWE) that of stage 2. 88 + 28 = 116; 144 + 28 = 172.

- **LV1 or LV3 stuck in the level setting on a slope:** still 116. All three switches must show no pressure before ground over 10 deg is released. **Both stuck, or both 56 caps wide open: fails in package E's model (419-474 kN).**

| 25 deg: next leg may lift after, s (up / down); speed, m/s | 76.5 t | 78 t | 80 t |
|---|---|---|---|
| **12 mm of give, 1.2 mm pilot nozzle: chosen** | 0.52 / 0.53; 0.110 / 0.110 | 0.54 / 0.55; 0.109 / 0.109 | **0.56 / 0.56; 0.107 / 0.108** |
| Chosen, **27 mm of give** | 0.67 / 0.68; **0.097 / 0.098** | - | 0.71 / 0.71; **0.095 / 0.095** |

- The gait uses 0.57 s: 0.01 s is left at 80 t. A later leg slows the walk; R07 holds up to 0.65 s. The maker's 0.8 mm nozzle gives 0.60 s and 0.103 m/s; 1.2 mm **TO VERIFY with Rexroth.**
- **Soft ground, 27 mm: fails.** A 1.1 m slope stride gives 0.101 / 0.102 at 80 t, but package E allows it only up to 78 t (378 kN of 373 at 80 t). So at 80 t there is no fix yet.

### Dirt or water in the pilot oil (CR-E36)
| Part, all read in search excerpts only: **TO VERIFY** | For | Number | kg each | GBP each, estimate |
|---|---|---|---|---|
| HYDAC DFZ 30 filter, 3 micron, 315 bar | Each pilot stage of each leg; two for LV1 to LV3 | 18 | 2.9 with plate | 500 |
| Sun CKEB (120 l/min) and CKIB (480 l/min), 350 bar, 3 to 1 | Holding stage B | 32 + 64 | 0.25; 1.17 (sister valve) | 160; 320 |
| HAWE NBVP 16 seat valve, NG6, 400 bar, 20 l/min | SE1, WE1 (stage B) and LV3 | 17 | 1.5 (estimate) | 800 |
| Closed-position switch in the cover of V3 | Each leg | 8 | 0.3 (estimate) | 350 |
| HYDAC AS 1200 water sensor, 4-20 mA, 50 bar | Return line, beside package E's particle counter CS1000 | 1 | 0.3 (estimate) | 700 |

- The filters sit in the supply only. A clogged one slows release, never shutting. **They do not stop dirt from the drain side, or varnish.** Both stages share one oil. No closing time was found for the Sun and HAWE valves, so **the 74 ms trip must be measured again.**

### Standstill limiter test (R1), new limiter set
One leg is lifted 0.1 m; the other seven stay locked behind two shut seats. **Inflow:** SE off, WE and V1 on, P1 at 300 bar, one bore spool **part open** so that the right flow costs 80 bar in it (90 for the level setting). The reading is rail pressure less port pressure. **Outflow:** SE and V1 on, WE off; the reading is the turn of the joint.

| Port | Spool open | Good | Stuck open | Stuck shut | Error of the good reading: 1 % sensors / 2.5 % / all add up |
|---|---|---|---|---|---|
| **In, bar:** hip pair (also V3 shut), knee bore, each yaw bore | 6-10 % | 80 | 244 | 0 | 14 / 24 / 46 |
| Yaw bores, level setting | 15 % | 90 | 207 | 13 | 15 / 25 / 48 |
| **V3, each stage alone:** LE and LV1 on, then LE and LV3 | 26 % | 80 | 176 | 5 | 14 / 24 / 46 |
| V3, both level caps: LE, LV1, LV3 on | 38 % | 80 | 154, both; **80, one** | 36, one | 14 / 24 / 46 |
| **Out, deg:** hip pair, LE on, 0.60 s | - | 0.48 | 1.07 | 0 | 0.14 |
| Knee bore, 0.40 s | - | 0.86 | 2.67 | 0 | 0.14 |
| Knee rod, 0.60 s | - | 1.18 | 1.60 | 0 | 0.14 |
| Yaw bores, each, 0.40 s | - | 1.58 | 5.21 | 0 | 0.14 |
| Knee bore, level, 0.25 s | - | 0.95 | 1.83 | 0.54 | 0.14 |
| Yaw bores, level, each, 0.25 s | - | 2.64 | 4.91 | 0.98 | 0.14 |
| Knee rod with LE on, 0.50 s | - | 2.54 | 2.89 | 0.98 | 0.14 |

- **The test still sees every line limiter stuck open or shut, and each 88 cap of V3,** with errors added as root sum square. **If all errors add up straight, five readings fail:** knee rod with LE on (0.35 deg gap, 0.40 needed), level yaw limiter shut (3 bar short), V3 88 cap open (15) or shut (2), both 56 caps open (33). The knee bore, level, now passes (0.41).
- Pass band 36 to 120 bar (level setting 45 to 120, V3 caps 52 to 106). It needs the CMA200's own port sensors and spool opening right to 5 % of itself: **TO VERIFY.**
- **Not seen:** a hip limiter jammed half open (up to 54 l/min in a fault), one jammed 56 cap (its twin still holds), and a part that jams during the walk. 9.6 s a leg, 77 s for all.

**Every chamber in every state** (10 chambers, 7 states, `leg.json`): **none is without a way out, a way in and a relief.**

### Landing with the knee counted (R2)
**Foot ready after 0.27 s level / 0.35 s slope on hard ground, 0.35 / 0.46 with 12 mm of give, 0.44 / 0.61 with 27 mm** (103 / 130 kN). The hip bores set the time (0.15 / 0.27 s at 12 mm), not the knee rod (0.11 / 0.09).

- **Two landing feet pull the stance rail down 11 to 14 bar in 0.15 s;** the margin is 20 bar, so P1 must react within that time.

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

- **What lowers the limits:** 1.0 m stride on the level 0.247, **fails**; no P3 0.244 and 0.065 downhill, **fails**; one swing accumulator 0.239, **fails**; the CMA200's 200 l/min per section and not per spool 0.099 downhill, **fails**. Mass, foot lift or ground resistance +/-20 % stay above 0.25 (313 kW at most). **Downhill:** 20 % more line loss or a poor prefill installation leaves it 1 to 4 bar short.

## 4. Larger engine package (client approved)
| Part | Choice | Mass, kg | Cost, GBP |
|---|---|---|---|
| **Engine** | **Cummins X12 Stage V.** Torque only has to stay flat below 1 800 rpm: 363 kW at 1 750. Need: 293 kW at 0.25; 0.275 would need 354 of 345 with the present transfer | 930 dry (862 on the maker's page) + 60 fluids | 85 000 |
| Aftertreatment; exhaust, mounts | Maker lists 87 kg for the unit; 180 allowed | 180 + 190 | 38 000 |
| Pump line, no splitter box | 2 x A15VLO280 and P3 (Rexroth PVV5-1X/154, 252 l/min) in line. P1's through drive carries 1 596 Nm of 1 915-2 225, the input 3 156 of 5 780 | 296 + 34 + 20 + 75 | 50 000 |
| Cooler | 335 kW oil, 578 kW in all, 4.3 m2 | 1 247 | 68 000 |
| Fuel | 470 l tank: 1.20 shifts on HVO, 1.26 on diesel | 569 with DEF | 8 000 |

**Mass of the power group with other choices (limit 7 100 kg):** chosen 6 870. **All fallbacks now fail:** X12 with splitter Liebherr PVG 450 D 7 128, Volvo TAD1385VE 7 234, with splitter 7 492.

## 5. Pressures, holding, cylinders at 80 t
| Check | Result | Limit | |
|---|---|---|---|
| Hip / knee / yaw, W1 or W4 | 281 / 312 / 291 bar | Relief 332 / 332 / 304 | Pass, 18 / 7 / 5 % |
| Lost leg, settled; legs hold (relief shuts at 90 %) | 372 kN; 14 / 7 % below shutting | 373 | Pass, nothing to spare |
| Computer fault, limiters working | About 365 kN | 373 | Pass, 2 % |

**Released poses on 25 deg** (lean 21 deg, uphill shift 0.30 m at its trips 0.26 and 0.34, ankle 1.53 m below the hip pin; poses from package E's code):

| Bar, 78 / 80 t | Foot, kN | Hip | Knee | Yaw |
|---|---|---|---|---|
| Walking, with factor 1.3 | 255 / 261 | 129 / 132 | 132 / 135 | 184 / 189 |
| One leg lost, static | 361 / 370 | 165 / 169 | 168 / 173 | 231 / 237 |
| Walking, plus 0.47 of the load sideways | 255 / 261 | 225 / 231 | 263 / 270 | 286 / 293 |
| **Leg lost, plus 0.38 of the load sideways** | 361 / 370 | 278 / 285 | 259 / 265 | **316 / 324** |

- **Yaw relief 304 bar: my any-direction reading fails after a lost leg.** Package E's real directions give 298 at 80 t: passes, 2 % (D-54, D-57). Hip and knee stay below 332.
- **Stroke left** with 0.15 m rough ground, 0.05 m placing error and 0.25 m lift: hip 10 in, 32 out; **knee 8 at both ends**, mm. Pass, but thin.
- **Failures at 80 t (lost leg peak, foothold rule, faults) are in section 8.**
- **RV5 341 bar, proved to open at 332-350** and to shut at 90 %. Parts rated 350 bar see 375 for a moment.
- **Locked, hold, power off:** two shut seats in every loaded port. 87 faults and 3 741 pairs: no valve, pilot or controller fault releases neighbours. **Moving stance:** both stages are open by command; limiters cap the sink at 77 (slope) and 130 mm/s (level) and package E's trip shuts in 74 ms: 15-20 mm sink, 89 mm slide on 25 deg (needs friction 0.92; some slip is likely).
- **SF02:** one leg 6.6e-8 per hour, PL e by numbers; eight legs 5.3e-7, **PL d.** Per leg or per machine is for the assessor. No maker gives closing time or life.

| | Hip (2) | Knee (1) | Yaw (2) | Slew (2 per machine) |
|---|---|---|---|---|
| Bore/rod x stroke, mm; **bore in the rod** | 190/130 x 590; **95** | 220/160 x 640; **120** | 160/110 x 420; **80** | 140/90 x 870; **60** |

Dead length 0.55 / 0.654 / 0.47 m against 0.72 / 0.80 / 0.62 in Liebherr's series. **No maker has confirmed the short builds.**

### Weight (`calc_weight.py`)
**Bored rods, adopted.** Rod and eye are one forging in 34CrNiMo6. The bore is drilled from the piston end, stops 140 mm before the eye, has a pointed end and is shut by a plug. Loads: 375 bar on the legs, package H's 260 kN case on the arm; stress includes pin friction and bending; solid rods in 42CrMo4.

| Cylinder | Hip | Knee | Yaw | Lift (2) | Stick | Tilt | Slew (2) |
|---|---|---|---|---|---|---|---|
| Rod / bore, mm | 130/95 | 160/120 | 110/80 | 140/70 | 180/125 | 140/70 | 90/60 |
| Yield / stress, same | 3.3, 2.3 | 4.1, 2.8 | 3.8, 2.7 | 3.0, 3.2 | 6.0, 4.5 | 4.1, 4.3 | 6.3, 5.4 |
| Fatigue (limit 1) | 0.10 | 0.00 | 0.06 | 0.75 | 0.37 | 0.55 | - |
| Mass, kg (saved) | 201 (33) | 284 (55) | 127 (17) | 342 (32) | 592 (108) | 281 (12) | 130 (20) |

- **All pass, with yield / 1.5 as the limit and buckling 6.7 or more (3.5 needed), but the leg rods lose about 30 % of their reserve. No weld on a bored rod;** it would use 0.77 of the hip rod's life. Steel values and fatigue classes are from memory: **TO VERIFY.**
- **Tanks: stainless steel, 2.5 mm;** a burning oil pool would hole aluminium in about 3 minutes.
- **100 l less oil: a full-size air release test must prove it** (oil stays 24 s, not 31; two 200 mm suction wells). If it fails, 87 kg come back.

## 6. Slew, cutter, feed and the new arm

- **Slew relief 140 bar +/-10 %:** holds 147 kNm. **Cutter relief 324 bar:** at most 342 bar = 72 kN.
- **New arm (package H):** stick 260/180 and tilt 240/140 fit one 200 l/min spool each. Bore caps: stick 17.2, tilt 13.9 l/min. With poses inside H's tilt range (-53 to -11 deg):

| Shared cap | Two or three jams | Force of 200 kN allowed: mine / package C | Down the face, 13 mm/s wanted |
|---|---|---|---|
| **12 l/min, chosen** | 33.5 mm/s | 186 / 190, pass | 12.4 mm/s (package C 12.3) |
| Same, stuck open | 49 / 66 mm/s | **240 / 212 and 237, fails** | - |

- One jam: 25 mm/s. Heat 7 kW at 12.3 l/min from 320 bar (6 before). Test the cap before each cut: 12.6 l/min at most. **Both trips dead: 271 to 302 kN (package C), fails.**
- **Feed supply:** 179.5 bar needed at most, 210 allowed. **185 bar +/-4 % fails (177.6), so it is now 194 bar +/-4 %: 186 to 202.** If the reducer sticks open, the supply sensor shuts SV1 and SV3 at 205 bar.

## 7. Package C's requests CR-C16 and CR-C17 (`calc_arm_level.py`)
| Request | Check against the circuit | Part | kg |
|---|---|---|---|
| Shared 12 l/min cap | Old arm: 33 mm/s, not 49-66. New arm: 33.5 mm/s, D-46 | Rexroth 2FRM 6 B, 16Q, +/-0.32 l/min | 1.3 |
| 3 micron filter, no bypass | Goes after the cap, before SV1. Stops cutting when clogged | HYDAC DF 60, BH4HC, **TO VERIFY** | 9 with pipes |
| Slew damper | At 30 % swing 111 kNm, at 50 % 127, relief shuts to 147. **Works fully only if both slew lines are trapped at 70 bar before cutting and the body is levelled;** without levelling the relief opens at 30 % | 2 x HYDAC SBO210-1.4, 30 bar, 2.5 mm orifice, **TO VERIFY** | 18.8 |
| Level the body, 5 deg | 42 l at 127 l/min, **35 s** each way at 15 mm/s; stroke left 43 mm (13 with a foot also lifted) | No new part | 0 |

## 8. Requirements
| ID | Value | Limit | Status |
|---|---|---|---|
| R07 level / up / down, 78 and 80 t, 12 mm of give | 0.265 / 0.106 / 0.108 m/s | 0.25 / 0.10 / 0.10 | Pass by calculation, 6 / 6 / 8 % |
| **10 % margin, level** | 0.265 | 0.275 | **Not met**; transfer 0.48 s would restore it |
| **R07 on 25 deg, ground gives 27 mm** | 0.095 at 80 t; 0.097 at 76.5 | 0.10 | **Fails**; 1.1 m stride 0.101, not allowed at 80 t |
| **R07 on rubble with refused feet (package E)** | 0.245-0.248 at 12 mm; 0.193 and 0.087 at 20 mm | 0.25; 0.10 | **Fails** |
| **Downhill, CMA200 rated per section** | 0.099 m/s | 0.10 | **Fails; ask Danfoss** |
| **Oil holds both valve stages of a leg open** (package E, 80 t) | 464-506 settled, 568-639 peak | 373; 463 | **Fails**; less likely with two makes and filters, not proven |
| **V3: LV1 and LV3 both stuck; both 56 caps wide open** (package E) | 419 / 448; 419 / 474 | 373; 463 | **Fails**; found at standstill, two makes |
| R08, moving legs, one computer fault | 20 mm; about 365 kN at 80 t | 30 mm; 373 | Pass in the model; **rig test needed** |
| Same, V3 stuck open; one limiter jammed, 76.5 t (E) | 365-368; 367 | 373 | Pass, 5 kN; **limiter at 80 t not run** |
| **Same, load reading frozen in both sets, 80 t, 25 deg** (package E) | 399 | 373 | **Fails** |
| **Lost leg, peak, 80 t** | 484 kN | 463 | **Fails** |
| **280 bar foothold rule, 80 t** | 0.692 bar per kN allowed, 0.722 needed | - | **Fails** |
| Height control: 0.25 level; 0.106 on 25 deg | 8.0; 6.6 mm/s | 5 | Pass |
| **10 deg at level speed, body levelled** | 0.130 m/s | 0.25 | **Fails**; body parallel to the ground passes |
| **Yaw, lost leg on 25 deg, any push** | 324 bar (E 298) | 304 | **Fails**; passes in E's model |
| **Shared cap stuck open; both trips dead** | 240; 271-302 kN | 200 | **Fails** |
| **R11 output, 50 / 75 / 100 MPa** | 25.8 / 16.9 / 9.1 t/h | 30 / 20 / 10 | **Fails** (package C) |
| **R07 with a part out or soft ground** | No P3: 0.244 and 0.065 downhill; one accumulator 0.239; ground resistance doubled 0.226 | 0.10; 0.25; 0.25 | **Fails** |
| **Cold start, -10 C, no heating** | 7.7 kW | 11.2 | **Fails**; with block heater passes |
| **Hip cartridge jammed wide open** | 110 l/min, estimate | 130 | **Not proven; ask Danfoss** |
| **Limiter test, all errors added straight** | Gap 0.35 deg; short by 3, 15, 2 and 33 bar | 0.40 deg; 0 bar | **Fails** at five readings; shut ones only cost speed |
| SF02 hip and knee | PL e per leg, PL d for eight | PL e | **Not proven** |
| R15 / R16 | 1.20 shifts HVO / 58-64 deg C | 1 / 70 | Pass; engine heat data unread |
| Power / leg mass | 6 870 / 1 112 kg | 7 100 / 1 250 | Pass, 3 / 11 % |

## 9. TO VERIFY and requests
| Item | Exact question for the maker |
|---|---|
| Cummins X12 | 1 979 Nm continuous at 1 750 rpm on HVO? Heat, derating at 35 deg C, dry mass, aftertreatment mass, load from a 1.45 m pump line at the flywheel? |
| A15VLO280 | 1 750 rpm at full stroke with 0 bar inlet? 1 600 Nm through P1, 40 Nm for P3? |
| Flow limiters, Danfoss 2CFRC60 and FAR1-16, Sun FCDB | **Tolerance and lowest pressure drop at 88, 56, 44, 34, 30, 28 and 19 l/min? 2CFRC60 set to 28: flow at 216 bar with its spool jammed wide open, new and worn; under 130 l/min?** The same at 44 and for FAR1-16 at 88? Flow at 400 mm2/s? |
| Sun CKIB, CKEB; HAWE NBVP 16 | Closing and switching time, pilot volume, loss at 300 and 120 l/min, mass, type code, life; allowed water and dirt? |
| Cylinders | Short build with a 95 / 120 / 80 mm bored one-piece rod in 34CrNiMo6? Plug life? Seal on a rod that gets 0.09 mm thinner at 350 bar? |
| Others | Covers for V2 (check a pilot can shut) and V3 (two-way stop, switch); CMA200 flow per spool and accuracy at 5 % opening; HAB sheets; closing time and life of checks and prefill valves; **1.2 mm pilot nozzle in the ZSF 40;** heater mats |

- **CR-B34 (E, A):** slope transfer 0.57 s and the new downhill foot path; level transfer 0.48 s if the 10 % margin is wanted; rerun hidden limiter jams at 80 t; measure the 74 ms trip with the new valves. **CR-B35 (E):** 18 filter switches, 8 V3 switches and a water sensor for the signal list.
- **CR-B25 (lead):** power 6 870 kg, leg 1 112 kg, feed supply 194 bar, oil tank 380 l. **CR-B26 (lead, A, E):** 485 / 385 kN and 293 bar for 80 t.
- **CR-B21 (A):** 4.3 m2 of cooler, room for a 1.45 m pump line. **CR-B29 (C):** take C-HY-01 to 03 off the list. 
- **Assumed:** pump efficiency 0.90, level resistance 0.15, leakage 5 %; hardware about GBP 1.38 M, tests 0.74 M.

**Next step:** get the Danfoss, Rexroth and Cummins answers, then test one leg.
