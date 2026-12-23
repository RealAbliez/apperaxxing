# Tallow Row: progress log (key tallow_row)

## State
Everything of the brief exists in the engine in a first version: houses, Face, arch + rope bridge, alchemy shop, stall, washing, cables, pipes, stair, tanks, signs, props, sockets, colliders.
Rebuild all: `/opt/kingdom/venv/bin/python blender/undercity/build.py` (30 s), or by group: south face stall life_s mid upper arch shop life_n north ground.
Second pass done: puddle shader in alley.ts, light plan, Face with a lit room, clear view to the green shop, qa.py run.
Review round 1 worked in (see below). Next: critic's findings of round 2. Known: about 370 k triangles; the arch crown shows only as a sliver in s_alley (frozen layout).

## Files (blender/undercity)
* `parts.py` kit of beams, skins, openings, roofs. `props.py` lamps, signs, goods. `houses.py` one function per plot + PLOTS. `street.py` ground. `face.py` W1. `arch.py` arch + bridge. `alchemy.py` E4. `stall.py` market stall. `life.py` washing, cables, pipes, clutter per plot. `build.py` groups -> `public/assets/undercity/alley_<group>.glb`.
* `src/modules/undercity/alley.ts` loads the groups.
* helpers: `.build/tallow/b.sh <groups>` builds quietly, `.build/tallow/s.sh <name> s_alley,s_up "<at cameras>"` shoots a sheet.

## Review round 1: what was changed (each line: rebuild command)
* **Face** (`build.py face`, 20 s): head is now made of blocks. `COURSES`, `UPRIGHT`, `CRACKS`, `CRACK_W` at the top of `face.py` place joints and cracks; `joints(P)` is used twice, once to carve (displace) and once to paint (dark joint, light edge, own hue per block). Lids: one tilted shell each, rim curve `X, Z`, shadow line under it snapped to the surface. No edge bands in the sculpt (`edge=0`): the edge light comes from `joints`.
* **Puddles** (`build.py ground` + shader in `alley.ts`): sheets share the UV of the cobbles, so the shader reads the painted stones: stones stand out of the water near the edge, dark wet rim around it (transparent). Lamp strokes use polar coordinates seen from the viewer; world coordinates were the reason for the old "barcode".
* **Covered footbridge** `footbridge.py`, part of group `life_s`: z = 172.4, floor 4.95 m, roof 7.6 m, pale washing, one lamp below, one inside.
* **E2** lit window in the south wall (group `mid`), lamp instead of a bare light socket (group `life_s`). All house backs are boards now, not one dark sheet (groups south, mid, upper, north).
* **E4** west wall lighter, lit window below and a lit box window above: visible in s_up (group `shop`).
* **Cables** (`life.py`, `strung`, `anchor`, `pole`): 3.4 cm, every end on an iron arm with insulator or on a pole. Stair rail of W4: 4 cm iron posts and one line (group `life_n`).
* `build.py settle()`: plant sockets that hang in the air slide to the nearest surface.
* After these builds the lead has to run: `tools/bake_world.py lower`, `tools/atmosphere/bake_lights.py`, flora scatter/ivy for the undercity.
* helpers: `.build/tallow/n.sh name "cameras"` full scene sheet, `.build/tallow/pick.py s_up "x,y;x,y"` which model is at a pixel, `.build/tallow/chk.py` sockets and double faces, `.build/tallow/ends.py` nearest wall to cable ends.
