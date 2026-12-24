# C1: six legs, central diesel, hydraulic (fix 1, against calculator and requirements P1-0.4)

> **Lead note after recheck D.** With force in any direction, stall sliding is 0.91 against 1.0, so **R14 fails** (LC1 any direction is 2.13 / 1.35, a pass). The `any` figures below come from an earlier, incomplete sweep. Checked at 480 instants, the leg-loss margin is 0.032 m on 25 deg and 0.007 m on the level, and a sudden loss can tip the machine. R09 is **not demonstrated**. Not selected.

## 1. What changed and why
Independent review found the leg cylinders over pressure inside their own stance range, the mass 5-6 t light, and a machine that could go over after losing a leg if the ground under the lifted foot was 0.15 m low. All three are fixed on paper. The price is 11 t.

| Figure | Before (P1-0.2) | Now (P1-0.4) |
|---|---|---|
| Mass; one leg before growth | 62.3 t; 3.55 t | **73.3 t; 4.85 t** |
| Hip, knee, yaw torque, kNm | 768, 610, 264 | 876, 604, 282 |
| Peak cylinder pressure at design load, bar (limit 320) | 323, 345, 298 over part of the range (reviewer: 377 hip, 395 knee) | **304, 285, 299 over every pose** |
| Leg steel at design load, MPa (limit 180) | 200-230, side bending ignored | 170 femur, 170 tibia, side bending and twist included |
| Slope margin, 25 deg | 1.14 m | 1.47 m |
| **Margin after losing a stance leg**, 25 deg / level | -0.53 / -0.17 m | **+0.08 / +0.06 m** |
| Highest leg load after the loss | 374 kN | 377 / 370 kN (389 kN in my timed simulation), needing at most 210 bar of 350 |
| Worst / standing foot pressure | 459 / 170 kPa | 419 / 184 kPa, foot area 0.60 to 0.65 m2 |
| LC1 tipping / sliding | 1.67 / 1.51 | 2.16 / 1.82 |
| LC2 tipping / sliding | 1.17 / 1.07 | 1.40 / 1.32 |

Part of the LC1/LC2 gain is not design: the calculator now derives the tool heading, and EK 160 speed rose from 60 to 65 rpm (S2b), which lowers working force from 56.2 to 51.9 kN. The old design scores 2.17 / 1.69 and 1.41 / 1.23 on that basis.

## 2. The design
A slewing torso carries the cab front centre, a cutting arm on the right shoulder with a KEMROC EK 160 chain cutter, and a brace/rake arm on the left. One 285 kW diesel drives four equal pumps. Six legs with yaw, hip and knee joints, two cylinders each (36 leg cylinders).

- **Footprint 5.4 x 4.8 m, middle feet at 5.8 m** (was 6.6 x 5.0 m). Leg-loss margin barely depends on footprint in my optimisation: a 6.6 x 5.0 m footprint gave the same result within 0.01 m in a trial run. A smaller one needs less foot height range, so the body can be levelled further.
- **Levelling 23.5 deg** (was 15). This is the strongest lever for leg loss. A longer femur (2.4 m, was 1.8), tibia 2.2 m and new pin positions make it possible; the old hip geometry could not.
- **Front and rear legs point 75 deg outward**, nearly sideways, which cuts hip and knee travel and oil flow.
- **Hip cylinders 2 x 180/125, knee 2 x 190/130, yaw 2 x 140/90 mm.**
- **Torso frame 5.6 t** (was 4.3), scaled from the Cat 374 swing frame at 6.45 t.
- **Passive slew relief at 300 kNm.** Stall needs 266 kNm; 744 kNm would slide or tip the machine. The relief therefore opens first, by a factor of 2.5, with no control action (R13).

## 3. Losing a leg, or all power
**How it stays stable.** One leg is in the air at a time (order L3, L2, L1, R3, R2, R1). Before each lift the body sways up to 0.30 m so that the weight sits inside *any* four of the five remaining feet. A linear programme finds the sway path with the lowest body speed that holds the margin at every instant and slope direction, within 0.05 g. The lifted foot is not needed to catch the machine, so low ground under it no longer matters.

| Gait | Speed | Stride, sway | Margin after loss, firstpass / my timed simulation | Pressure needed after loss |
|---|---|---|---|---|
| 25 deg slope | 0.102 m/s | 1.6 m, 0.30 m | **+0.08 / +0.058 m** | 210 bar |
| Level | 0.252 m/s | 2.0 m, 0.23 m | **+0.06 / +0.061 m** | 170 bar |
| Step crossing, level, 0.65 m lift | 0.102 m/s | 1.6 m, 0.30 m | +0.134 / +0.136 m | 186 bar |

Pressure is checked pose by pose for each surviving leg, using the load split that minimises it. Legs that reach relief yield and pass load on, so such a split is reachable, but that settling is not simulated.

**This is a thin margin and it depends on control.**
- A centre-of-gravity error of 0.05 m leaves +0.03 m on the slope and +0.01 m on level ground. More sway buys more margin: a sway path exists for 0.30 m on the slope at 0.10 m/s, but with more oil flow and leg range, which I have not sized. On level ground the limit is about 0.08 m at 0.25 m/s and 0.15 m at 0.20 m/s.
- Levelling of only 21 deg instead of 23.5 loses the slope margin (-0.01 m).
- **There is no passive fallback.** If the sway is missing and the foot lands on ground 0.15 m low, my estimate of final tilt is 11 deg on level and 14 deg on the slope, both over the 10 deg limit. Sway and levelling are therefore safety functions: the machine must refuse to lift a leg until the sway is measured as complete.
- The analysis is quasi-static. The sudden load transfer needs a dynamic simulation and a drop test.

**All power lost (R08).** Valves on each cylinder lock every joint. Five feet are down and the margin is at least 1.47 m (1.42 m in my simulation). At an assumed 1 ml/min leakage the body sinks under 1 mm in 10 minutes.

## 4. Hydraulics and power
Swaying a 73 t body with cylinders sized for the design leg load takes much more oil: peak 1 819 l/min (was 930), above 1 623 l/min for only 5 % of the time.

| Item | Value |
|---|---|
| Pumps | 4 x 190 cc at 1 980 rpm, 1 430 l/min (was 3) |
| Accumulators | 50 l; worst step needs 4.4 l and 192 kJ, about 15 l and 300 kJ usable |
| Shaft power | cutting 238 kW; level walk 262 kW mean, 526 kW peak; slope 208 mean, 441 peak |
| Engine | 285 kW: 9 % above level-walk mean. Peaks come from the accumulators |
| Oil heat | 226 kW walking, 56 kW cutting; cooler 230 kW, so **no margin for continuous level walking** |
| Fuel | 317 L/shift (firstpass), 320 L with my walking power; 400 L tank |

Two pressure rails (loaded and swinging legs), a by-passed cylinder in swing, and regenerative extension are kept. The foot peaks at 3.3 m/s in the level swing, which is fast.

**Output** (calculator, low to high): 33-48 t/h at 50 MPa, 21-31 at 75, **10.8-17.7 at 100 MPa** net while cutting. The low figure uses the three chain-cutter field rates found (S13).

## 5. Main parts
| Part | Maker, model | Mass kg | Grade |
|---|---|---|---|
| Cutter | KEMROC EK 160, 150 kW, 80 kN, 65 rpm | 3 650 | A (S2, S2b) |
| Engine | Volvo Penta TAD1182VE Stage V, 285 kW at 1 800 rpm | 1 036 dry (a newer sheet says 1 057) | A |
| Pumps, 4 off | Bosch Rexroth A11VO190, limit 2 100 rpm | about 100 each | B, 1997 edition |
| Main valves | Bosch Rexroth M7-22, 380/420 bar, 400 l/min | 19.5 per section | A |
| Slew drives, 3 off | GFB 36 T3 (Rexroth, now ZF), 17.5 kNm | 225 each | B/C |
| Slew bearing | Liebherr KUD01600 | 323 or 274, sources differ | B, TO VERIFY |
| Holding valves | Bucher ESV, 420 bar | in leg services | B |
| Knee cylinders | 190/130, the bore and rod of the Hitachi ZX490 arm cylinder | 409 (own estimate) | size B |
| Hip 180/125, yaw 140/90 cylinders | excavator type, made to order | 357, 150 (own estimates) | maker TO VERIFY |

If only mill-type cylinders are available (Rexroth CDH2 table, itself blocked for new use and rated 250 bar), hip and knee sets add roughly 0.35 t per leg, about 2.5 t in total with growth.

## 6. Requirements
| ID | Result | Status |
|---|---|---|
| R01, R02 | cab in torso; legs, torso, two arms | pass by layout, no CAD |
| R03 | 1.47 m | pass |
| R04 | 1.50 at friction 0.70 (1.32 with 0.05 g, reviewer A) | pass |
| R05 | 0.65 m lift, level, no infeasible poses | pass on level ground |
| R06 | 184 / 419 kPa | pass; relies on active load sharing |
| R07 | 0.252 / 0.102 m/s | pass, no reserve |
| R08 | 1.47 m | pass |
| R09 | +0.08 m slope, +0.06 m level; 210 of 350 bar | **pass on static margin, thin; depends on sway control** |
| R10 | maker's rating 120 MPa, but maker's mining page says up to 80 MPa | **not assessable until a cutting trial** |
| R11 | 10.8-17.7 t/h net at 100 MPa | target |
| R12 | 0.5-6.0 m reached | pass (kinematics) |
| R13 | 2.16 / 1.82; passive slew relief | pass |
| R14 | 1.40 / 1.32, no brace credit | pass |
| R15 | 1.25 shifts per tank | pass |
| R16 | cooler sized at 35 deg C; cold start not studied | not assessable yet |
| R17 | 733 kN lateral, 149 kJ, 1 438 kN vertical | not assessable; above the 50 t scope of ISO 12117-2 (excerpt) |
| R18, R19 | no noise, vibration, dust or cab layout data | not assessable yet |
| R20 | 0.88 m3/min | pass on assumed cycle |
| R21 | GBP 41.5 M; 49-57 M with reviewer C's 200-250 person-years | **not demonstrated** |
| R22 | all parts exist; leg cylinders and manifolds made to order | pass, confirm quotes |
| R23 | heaviest module 33.5 t (all legs), 3.0 m wide | pass |
| R24 | cut point about 1.8 m ahead of the front feet; FOPS II cab | not assessable; needs face survey rule |
| R25 | slope checked in 24 directions, walking straight only | not assessed: turning, transitions, steps on a slope |
| R26 | each leg has hand-pump ports and manual lock release (design intent) | not assessed |
| R27 | suppression mass carried; 520 L of oil near the engine | not assessed |
| R28 | friction limits known: 0.61 on 25 deg, about 0.46 for LC2 | not assessed; needs ground sensing |

## 7. Sensitivity (+/-20 %)
| Change | LC1 tip / slide | LC2 tip / slide | Other |
|---|---|---|---|
| Friction -20 % / +20 % | 2.16 / 1.45; 2.16 / 2.18 | 1.40 / 1.05; 1.40 / 1.58 | slope slip **1.20 fail**; 1.80 |
| Mass -20 % | 1.73 / 1.58 | 1.12 / **0.95 fail** | hip 701 kNm |
| Mass +20 % | 2.59 / 1.98 | 1.68 / 1.55 | hip 1 051 kNm, about 365 bar: **fail**; 503 kPa: **fail** |
| CoG height -20 % / +20 % | 2.23 / 1.82; 2.09 / 1.81 | 1.44 / 1.33; 1.35 / 1.31 | leg-loss margin 0.11; 0.05 m |
| Rock +20 % (60/90/120 MPa) | unchanged | unchanged | 28-40 / 14-22 / 6-11 t/h |
| Rock -20 % (40/60/80 MPa) | unchanged | unchanged | 41-60 / 28-40 / 19-28 t/h |

With worn picks (information) LC1 is 1.69 / 1.57. For any force direction, sliding is 1.47 in LC1 and 1.02 in LC2. Other KEMROC tools on this machine still fail: EKT 160 drum LC2 sliding 0.71, KR 165 0.66, EK 220 chain 0.36.

## 8. Cost to prototype (GBP M, my assumptions except the common staff and steel rates)
Engineering, 150 person-years at 120k: 18.0. Steel, 33 t at 20/kg: 0.66. Hydraulics 1.5. Engine, electrics, sensors 0.9. Cutter 0.45. Cab and tests 0.7. Leg and foot rigs 2.0. Hardware-in-loop rig 1.2. Assembly hall 2.2. Trials 1.8. Assessment and insurance 1.2. Transport and rework 1.3. Subtotal 31.9, contingency 30 % 9.6, **total 41.5**.

## 9. Still failing, marginal or open
1. **Leg loss depends on sway and levelling control**, with 0.06-0.08 m to spare. No passive fallback.
2. **EK 160 in 100 MPa rock is unproven.** Needs a trial.
3. Friction 20 % low fails slope slip. Test on a foot rig first.
4. Hip cylinders at 304 bar leave about 5 % for growth beyond the 15 % allowance.
5. Only 0.16 m of ground clearance under the uphill hip on 25 deg; rubble may touch it.
6. Cooler and engine have almost no reserve in continuous level walking.
7. Four cylinders above each femur, and the coxa (700 kg, an estimate with no stress check), are unproven until CAD.
8. Not done: dynamics, turning gait, steps on a slope, losing a leg while cutting, fatigue, FE. No CAD or multibody model exists.

## 10. Assumptions and TO VERIFY
Common assumptions are in params.yaml. Mine: overrunning loads draw 30 % of flow; yaw swing at 150 bar; walking drag 0.05 g; pump efficiency 0.88; cylinder mass from tube and rod geometry; steel factors 1.5 and 1.4 for lugs; hoses and line oil 1 380 kg; cab 2 000 kg; rake cycle 30 s at 45 % fill; auxiliaries 28 kW. To verify: pump, drive and bearing data from current sheets, bearing moment capacity, cylinder supplier, engine rating at 35 deg C and 400 m.

Rerun from the repository root: `python mecha/phase1/common/firstpass.py mecha/phase1/concepts/C1_hexapod_hydraulic/concept.yaml`, then `python mecha/phase1/concepts/C1_hexapod_hydraulic/extra_calcs.py` (85-110 s on 4 cores).
