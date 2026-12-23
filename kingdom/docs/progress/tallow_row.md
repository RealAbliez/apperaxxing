# Tallow Row: progress log (key tallow_row)

## State
Everything of the brief exists in the engine in a first version: houses, Face, arch + rope bridge, alchemy shop, stall, washing, cables, pipes, stair, tanks, signs, props, sockets, colliders.
Rebuild all: `/opt/kingdom/venv/bin/python blender/undercity/build.py` (30 s), or by group: south face stall life_s mid upper arch shop life_n north ground.
Next: puddle shader, light balance, triangle diet (now 430 k, target 320 k), second pass on the weakest parts, qa.py.

## Files (blender/undercity)
* `parts.py` kit of beams, skins, openings, roofs. `props.py` lamps, signs, goods. `houses.py` one function per plot + PLOTS. `street.py` ground. `face.py` W1. `arch.py` arch + bridge. `alchemy.py` E4. `stall.py` market stall. `life.py` washing, cables, pipes, clutter per plot. `build.py` groups -> `public/assets/undercity/alley_<group>.glb`.
* `src/modules/undercity/alley.ts` loads the groups.
* helpers: `.build/tallow/b.sh <groups>` builds quietly, `.build/tallow/s.sh <name> s_alley,s_up "<at cameras>"` shoots a sheet.
