# Interface document, revision P1-0.1 (lead-owned; change requests to the lead)
Status: Phase 1. Coordinate system and rules are fixed. Mass, joint, load, power and data allocations are filled in when a concept is chosen.

## 1. Coordinate system (fixed)
Right-handed. X forward (toward rock face), Y left, Z up. Origin: on the ground plane directly under the hip-frame centre at nominal stance. SI units; CAD in mm. Legs L1..Ln front to rear on the left, R1..Rn on the right. Arms: AC = cutting arm, AB = brace/rake arm. Joint names: `<leg>_yaw`, `<leg>_hip`, `<leg>_knee`; `waist_yaw`.
Positive rotation is right-handed about the joint axis; pitch joints positive about +Y.

## 2. Assemblies
HF hip frame (chassis) | LG leg assemblies | TS torso and cab | AC cutting arm and tool | AB brace arm | PW power and fluid | CS control and sensors.

## 3. Allocations: mass, joint positions, mounts, loads, power, data
To be issued as P1-0.2 with the recommended concept.
