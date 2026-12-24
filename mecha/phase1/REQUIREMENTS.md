# Requirements, revision P1-0.5 (lead-owned)
M = must (fail means redesign), T = target (scored). "Test" is the eventual proof; "P1 check" is what Phase 1 can show.
Requirements derived by the lead rather than given by the client are marked (D) and need client approval at the gate.

| ID | Requirement | Pass/fail test | Type |
|---|---|---|---|
| R01 | One seated operator in an enclosed cab inside the torso | CAD and mock-up inspection; 5th-95th percentile fit | M |
| R02 | Machine has legs, a torso and two arms: one cutting, one bracing/raking | Inspection | M |
| R03 | Walk on 25 deg slopes in any direction | Projected CoG stays >= 0.30 m inside the support polygon in every gait phase, with 0.05 g horizontal; P1: firstpass `slope25.min_margin_m` | M |
| R04 | Foot slip on 25 deg | Friction safety factor >= 1.3 at the foot-rig-measured friction; P1 at mu 0.70 | M |
| R05 | Cross 0.5 m steps | Foot lift >= 0.65 m with body level; no infeasible leg poses | M |
| R06 | Loose rubble (D) | Mean foot pressure <= 200 kPa standing; <= 500 kPa worst leg with dynamic factor | M |
| R07 | Speed (D) | >= 0.25 m/s level, >= 0.10 m/s on 25 deg | M |
| R08 | Loss of all power at any gait instant | Support margin >= 0 with no active control, joints hydraulically or mechanically locked; never falls | M |
| R09 | Loss of one stance leg mid-step (D) | Stays upright: statically stable, or arrested by an adjacent foot/skid within 10 deg final tilt including leg give. Governing margin: firstpass `min_margin_after_losing_a_stance_leg_m`; checked with the ground under the lifted foot up to 0.15 m lower than expected; if claimed stable, every surviving leg must hold its static load within 350 bar. Dynamic proof in Phase 4 | M |
| R10 | Cut limestone 50-100 MPa | Measured net rate > 0 in a 100 MPa cutting trial. Phase 1 evidence is the maker's UCS rating only; a tool with no rating is 'not assessable' | M |
| R11 | Net cutting output at 100 MPa | Figure to be proposed at gate. Scored | T |
| R12 | Cut from 0.5 m to 6.0 m above foot level | Kinematic check | M |
| R13 | Mining stability, working load (D): bench <= 10 deg any direction, rated-power force x 1.25, **any force direction**, including the yaw (twisting) moment | Tipping FoS >= 1.5 and sliding FoS >= 1.3, no stabiliser credit; P1: `LC1_working.any` and `.axis_horizontal`, both must pass | M |
| R14 | Mining stability, tool stall (D): maker's max force x 1.25, **any force direction**, including yaw | Tipping FoS >= 1.1, sliding >= 1.0; no credit for active control; P1: `LC2_stall.any` and `.axis_horizontal`, both must pass | M |
| R29 | Loss of one stance leg while cutting at R13 load (D) | Tipping FoS >= 1.0 on the remaining feet, so the machine stays up while the cutter is stopped | M |
| R15 | Shift | 8 h duty split of params.yaml on <= 1 refuel | M |
| R16 | -10 to 35 deg C, 400 m altitude | Rated power held at 35 deg C; cold start at -10 deg C | M |
| R17 | Cab protection | ROPS to ISO 3471 crawler equations at machine mass (S1), checked also against ISO 12117-2 (excavators, TO VERIFY); FOPS Level II ISO 3449 (11.6 kJ, TO VERIFY). Neither standard covers legged machines: chartered-engineer agreement needed | M |
| R18 | Operator exposure | Noise <= 80 dB(A) daily; whole-body vibration <= 0.5 m/s2 A(8); respirable crystalline silica and dust below UK limits in pressurised filtered cab | M |
| R19 | Emergency stop and two escape routes, one usable with the machine on its side | Inspection and drill | M |
| R20 | Clear own footing | Brace arm rakes >= 0.5 m3/min from the foot area (D) | M |
| R21 | Development, testing and one prototype | Reference GBP 50 M; going over is acceptable (client, 24 Dec 2026: best product over lowest price). Full cost with >= 20 % contingency must be reported. Was: <= GBP 50 M, M | T |
| R22 | Buildable now | No component below commercial availability; every part has >= 1 real supplier | M |
| R24 | Rockfall (D) | Cab outside the undercut zone; stand-off and FOPS level set by face survey rule; no person or machine under an unsupported undercut | M |
| R25 | Turning, slope transitions and steps on a slope (D) | R03 and R08 margins hold in each manoeuvre; Phase 2 gait check, Phase 4 simulation | M |
| R26 | Recovery (D) | A dead machine can be unlocked leg by leg and moved clear without anyone under it | M |
| R27 | Fire (D) | Fixed detection and suppression at engine and hydraulics; escape < 30 s | M |
| R28 | Wet or icy ground (D) | Working limit set by measured friction; operator told before the limit is reached | M |
| R23 | Transport (D) | Breaks into modules each <= 40 t and <= 3.5 m wide | M |

## Interpretations the client should challenge
1. **Mining stance.** The 25 deg slope applies to walking. Mining is done standing on a bench floor of 10 deg or less.
2. **Two mining load cases.** Rated-power cutting must be stable on the feet alone. Tool stall may use the brace arm and stabilisers, because the relief valve caps stall force passively.
3. **Force directions (original wording restored in P1-0.5).** In P1-0.2 I narrowed R13/R14 to the directions a horizontal-axis cutter can produce, which turned three concepts from fail to pass. The recommended machine passes with force in every direction in space and no stabilisers (stall sliding is thin at 1.04), so the narrowing is withdrawn and no concession is needed. C1 and C4 fail R14 on this wording.
4. **ISO 3471 does not list legged machines or excavators.** The cab is designed to its heaviest applicable row as a stand-in.
