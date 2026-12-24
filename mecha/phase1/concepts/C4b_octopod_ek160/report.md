# C4b: octopod with KEMROC EK 160 (lead-owned, recommended)
C4's machine with the smaller cutter, no rear spades and a wider cut at 6 m. Leg, frame, torso and power calculations are in `../C4_octopod_highforce/report.md`; everything below was rerun for C4b. Reproduce with `python common/firstpass.py <concept.yaml>`, `sensitivity.py C4b <case>`, `variants.py <case>` and `anydir.py LC1|LC2` from `phase1/`. All results are static or quasi-static hand-calculation level. No dynamics, FEA or physical test has been run.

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
| R13 | 3.16 / 1.88 locked axis; 3.11 / 1.70 any direction, no stabilisers | Pass |
| R14 | 2.05 / 1.49 locked axis; 2.01 / 1.24 any direction, no stabilisers | Pass |
| R15, R20, R23 | One tank per shift; raking 1.2 m3/min (estimate); modules under 40 t | Pass by estimate |
| R16-R19, R24, R26-R28 | | Not assessed yet |
| R21 | GBP 48.0 M; 56 M or more at 200 person-years (review D) | **Not demonstrated** |
| R22 | Main parts on sale; swing manifold is a new assembly | Pass, with integration risk |
| R25 | Turning passes; **stepping on a 25 deg slope fails as sized** | **Fail, first Phase 2 job** |
| R29 | Tipping 2.28 with a leg lost while cutting (review D, before the spades were removed) | Pass |

R25: with one foot 0.15 m off the slope plane, hip pressure is 354 bar against a 320 bar design limit; with a 0.5 m step, 596 bar. Bigger hip cylinders and a different slope-step gait are needed.

## +/-20 % inputs (tipping / sliding; any direction)
| Change | LC1 (1.5 / 1.3) | LC2 (1.1 / 1.0) | Other |
|---|---|---|---|
| None | 3.11 / 1.70 | 2.01 / 1.24 | leg lost 0.25 m |
| Mass +20 % | 3.73 / 1.87 | 2.42 / 1.45 | hip cylinders about 363 bar (C4 value scaled by torque), over the 350 relief: **fail** |
| Mass -20 % | 2.48 / 1.48 | 1.61 / 1.00 | |
| Force +20 % | 2.59 / 1.52 | 1.68 / 1.05 | |
| Friction -20 % | 3.11 / 1.36 | 2.01 / **0.995: fails by 0.5 %** | walking slip 1.20: **fail** |
| Centre of mass 0.05 m back and sideways, 0.10 m up | 3.06 / 1.69 | 1.98 / 1.23 | leg lost 0.17 m |

If the chain slows and pulls its full 80 kN, LC1 is 2.01 / 1.24 any direction and 2.05 / 1.49 locked axis. Sliding then misses 1.3 in the any-direction case, which R13 does not require at that force.

## Assumptions and TO VERIFY
Everything listed in C4's report, plus: EK 160 rating in massive 100 MPa limestone; pick tip angle; foot friction and ground stiffness; leg linkage dimensions in `concept.yaml` are first sizes, not a design.
