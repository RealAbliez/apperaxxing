# Concept file schema (`concept.yaml`) for `firstpass.py`
Frame: X forward, Y left, Z up, origin on ground under hip-frame centre. Lengths m, masses kg, forces kN.
See `test_firstpass.py` for a minimal valid example.

| Key | Meaning |
|---|---|
| `name` | concept name |
| `legs` | list of `{id, foot: [x,y]}`; nominal foot centres |
| `stabilisers` | optional extra `[x,y]` supports (outriggers, spades, brace-arm foot) credited only in the LC2 stall case |
| `spade_shear_kN` | optional horizontal resistance per stabiliser, with basis, credited only in LC2 |
| `foot_area_m2` | bearing area per foot |
| `leg_geometry` | `coxa_m, femur_m, tibia_m, nominal_reach_m` (femur joint to foot, horizontal), `femur_joint_height_m` |
| `body_level_capability_deg` | slope the legs can fully level out (checked against leg reach) |
| `gait` | `stride_m`, `phases`: list of lists of leg ids swinging; each leg swings once per cycle. Optional `body_shift_xy_per_phase` |
| `masses` | list of `{name, kg, pos: [x,y,z], pos_walk?, pos_mine?, basis}`. The 15 % growth allowance is added by the calculator: do NOT add it yourself |
| `tool` | `type` (drum, chain, wheel, breaker), `model`, `power_kW`, `max_cutting_force_kN`, `ucs_limit_MPa`, `cut_points: {name: [x,y,z]}`, optional `face_normal: {name: [x,y,z]}` (unit vector out of rock, toward machine; default [-1,0,0]). drums, chains and wheels also give `drum_diameter_m`, `rpm`. Breakers give `feed_force_kN` and `breaker_rate_m3_h: {50:,75:,100:}` with sources |
| `drive` | `speed_level_m_s, speed_slope_m_s, actuation_efficiency, tool_drive_efficiency, engine_to_drive_efficiency, aux_kW, hold_kW` |

`cut_points` must include at least: `high` (z = 6.0 m), `low` (z = 0.5 m), and one at maximum forward reach, plus one at maximum side reach (with its `face_normal`).
`null` for "after losing a stance leg" means only 3 or fewer feet were down, so losing one always falls.

Revision P1-0.2: `mining` results are given for `axis_horizontal` (pass/fail basis for R13/R14) and `any` (information). Chains do not generate sideways feed; drums and wheels do.

## Revision P1-0.4 additions (required for C1 and C4)
- `slew: {axis: [x,y], arm_offset_y: y}`: slew axis and the arm's sideways offset from it (left positive) at zero slew. Tool heading and slewed CoG are then derived; `face_normal` is ignored.
- `slews: true` on every mass item that turns with the torso.
- `worst_leg_static_kN_after_loss`: smallest achievable worst-foot load after losing a leg. The leg cylinders must hold it at or below 350 bar.
- `low_net_t_h`: low output estimate; quote output as a range from this to `net_t_h`.
- `tool.force_cap_kN` (optional, CR-04): motor relief setting as chain force. LC1 is then checked at this force, and the UCS rating falls to between `rating x k` (low estimate) and `rating x k^0.51` (high), k = cap / maker's maximum force.
