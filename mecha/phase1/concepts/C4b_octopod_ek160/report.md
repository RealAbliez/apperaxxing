# C4b: octopod with KEMROC EK 160 (lead-owned, recommended)
C4's machine with the smaller cutter, no rear spades and a wider cut at 6 m. Leg, frame, torso and power calculations are in `../C4_octopod_highforce/report.md`; everything below was rerun for C4b. Reproduce with `python common/firstpass.py <concept.yaml>`, `sensitivity.py C4b <case>` and `variants.py <case>` from `phase1/`. All results are static or quasi-static hand-calculation level. No dynamics, FEA or physical test has been run.

| Item | Value |
|---|---|
| Mass with 15 % growth | 72.8 t (73-76 t: review D weighs leg cylinders up to 2.9 t heavier) |
| Footprint; largest module | feet 9.5 x 6.8 m; about 22 t (frame and power pack, no spades) |
| Engine | 294 kW needed on the level; 405 kW fitted (Volvo Penta TAD1385VE), sized for the EK 220 |
| Fuel | 344 L per 8 h shift |
| Net cutting rate at 50 / 75 / 100 MPa | 33-48 / 21-31 / 11-18 t/h |
| Shift average (60 % cutting) at 50 / 75 / 100 MPa | 20-29 / 13-19 / 6-11 t/h |
| Cost, common basis | GBP 48.0 M at 150 person-years and 30 % contingency; no quotations |

## Requirements
| ID | Result | Status |
|---|---|---|
| R01, R02 | Cab in torso; eight legs, torso, two arms | Pass by layout |
| R03 | 1.90 m margin on 25 deg (needs 0.30) | Pass |
| R04 | Slip factor 1.50 (needs 1.3); 1.20 if friction is 20 % lower | Pass, sensitive |
| R05, R12 | 0.65 m foot lift; cuts 0.5-6.0 m high, +/-2.8 m wide | Pass (kinematic, level ground) |
| R06 | 149 kPa standing, 421 kPa worst foot | Pass if load sharing works |
| R07 | 0.25 / 0.10 m/s | Pass only with the leg-swing circuit, which is unproven |
| R08 | 1.90 m with joints locked | Pass (static) |
| R09 | 0.25 m margin after losing a leg on 25 deg; 351 kN on the worst leg | Pass (static), if 5 deg levelling holds |
| R10 | Table rating 120 MPa; KEMROC's mining page says up to 80 MPa | **Not assessable until a trial** |
| R13 | 3.05 / 1.88 locked axis; 2.90 / 1.49 any direction, no stabilisers | Pass |
| R14 | 1.98 / 1.49 locked axis; 1.88 / **1.04** any direction, no stabilisers | Pass, thin (review D: 1.05) |
| R15, R20, R23 | One tank per shift; raking 1.2 m3/min (estimate); modules under 40 t | Pass by estimate |
| R16-R19, R24, R26-R28 | | Not assessed yet |
| R21 | GBP 48.0 M; 56 M or more at 200 person-years (review D) | **Not demonstrated** |
| R22 | Main parts on sale; swing manifold is a new assembly | Pass, with integration risk |
| R25 | Turning passes; **stepping on a 25 deg slope fails as sized** | **Fail, first Phase 2 job** |
| R29 | 2.06 / 1.44 with a leg lost while cutting, any direction (review D) | Pass |

R25: with one foot 0.15 m off the slope plane, hip pressure is 354 bar against a 320 bar design limit; with a 0.5 m step, 596 bar. Bigger hip cylinders and a different slope-step gait are needed.

## +/-20 % inputs
Tipping / sliding. "Any" is the full force in every direction in space; "axis" is only the directions this horizontal-axis cutter can produce.

| Change | LC1 any (1.5 / 1.3) | LC2 any (1.1 / 1.0) | LC2 axis | Other |
|---|---|---|---|---|
| None | 2.90 / 1.49 | 1.88 / 1.04 | 1.98 / 1.49 | leg lost 0.25 m |
| Mass +20 % | 3.48 / 1.68 | 2.26 / 1.23 | 2.37 / 1.66 | hip about 363 bar (C4 value scaled by torque), over the 350 relief: **fail** |
| Mass -20 % | 2.32 / **1.26 fail** | 1.50 / **0.82 fail** | 1.58 / 1.27 | |
| Force +20 % | 2.42 / 1.30 | 1.57 / **0.86 fail** | 1.65 / 1.31 | |
| Friction -20 % | 2.90 / **1.19 fail** | 1.88 / **0.83 fail** | 1.98 / 1.19 | walking slip 1.20: **fail** |
| Centre of mass 0.05 m back and sideways, 0.10 m up | 2.86 / 1.48 | 1.85 / 1.03 | 1.95 / 1.49 | leg lost 0.17 m |

Every cutting case passes for directions the cutter can physically produce. For force in any direction, sliding fails when friction or mass is 20 % low, or force 20 % high.

If the chain slows and pulls its full 80 kN, LC1 is 1.88 / 1.04 any direction. R13 sets the force at rated power, so this counts as R14. Holding 1.3 there would need a relief near 64 kN (review D), which could lower the rock rating. The rear spades can return if rig-measured friction is low.

## Assumptions and TO VERIFY
Everything listed in C4's report, plus: EK 160 rating in massive 100 MPa limestone; pick tip angle; foot friction and ground stiffness; leg linkage dimensions in `concept.yaml` are first sizes, not a design.
