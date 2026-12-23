# Tallow Row: progress log (key tallow_row)

## State
Everything of the brief exists in the engine in a first version: houses, Face, arch + rope bridge, alchemy shop, stall, washing, cables, pipes, stair, tanks, signs, props, sockets, colliders.
Rebuild all: `/opt/kingdom/venv/bin/python blender/undercity/build.py` (30 s), or by group: south face stall life_s mid upper arch shop life_n north ground.
**Always finish with `/opt/kingdom/venv/bin/python blender/undercity/cull.py`** (3 to 5 min, run it in the background): takes out every triangle nobody can see and packs again. After moving a big piece rebuild ALL groups first, then cull once.
Second pass done: puddle shader in alley.ts, light plan, Face with a lit room, clear view to the green shop, qa.py run.
Review round 1 worked in (see below). Review round 2 worked in (last section). Known: the arch crown shows only as a sliver in s_alley (frozen layout).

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

## Review round 2: what was changed
Rebuild everything touched: `.build/tallow/b.sh face ground life_s life_n south north mid upper` (about 60 s). Afterwards the lead runs `tools/bake_world.py lower`, `tools/atmosphere/bake_lights.py` and the flora scatter again.
* **Door in the mouth** (`face`): frame, boards beside and above it, painted leaf, 5 cm gap with light on the jamb, one small window. `parts.door(gap=, mat=)`. The orange room behind it and the tins in the lips (floating leaves) are gone; one plant and a tin stand on the street.
* **Seams** (`face`): `_joint()` gives every joint a width of 3 to 15 cm along its length and flat triangular chips; chips are painted as fresh stone.
* **Threshold stones** (`face`, `ground`): `face.worn()`, 12 cm, bevelled, UV inside the three calmest painted stones. bone_plaster on level faces makes camouflage patches (no kCalm in the shader), stone_ruin does not.
* **Middle distance** (`life_s`, `life_n`): `life.booth()` = glazed dipping booth of the candle maker with a figure, hand cart at z 166.5, crates with a low lantern at z 161.5.
* **Figures** (`props.figure`, three outlines in `FIGURES`): booth, shop window E1, upper window E1.
* **Corner lower right** (`life_s`, e1): crate, coil, mallet, bottle, tin.
* **South end** (`south`, `life_s`): lanterns at the doors of W0 and E0, light in both doors, one lit upper window at E0.
* **Rust wall in s_up** (`north`): E5 right wall, `sheets(clean=3)` + `plain_rust()` choose plain parts of the painting, tint 0.23.
* **Puddles** (`src/modules/undercity/alley.ts`): strokes are rows of dabs with constant height on screen, own width, dark gaps, taper towards the viewer. Mesh 1,776 triangles lighter.
* Saved triangles: puddle mesh, room in the mouth, rafters behind the houses (`gable`).
* helper: `.build/tallow/blotch.py image box` measures patch contrast. State before this round: `.build/tallow/bak_r3/`.

## Review round 3: what was changed
Rebuild: `.build/tallow/b.sh face`, `.build/tallow/b.sh ground stall life_s`, then `cull.py`. Afterwards the lead runs `tools/bake_world.py lower`, `tools/atmosphere/bake_lights.py` and the flora scatter.
* **cull.py** (new): 338 eyes in the lane, on bridges, roofs, in a ring and in the sky; keeps a triangle if one of its 4 to 7 points is seen from anywhere. Works on the raw GLB after occlusion and normals are finished, so the look stays the same.
* **Head** (`face`): `Planes` = flat chisel cuts over everything convex (width `sp`, depth `dl`), one tone per plane, light on some borders. `Strokes` + `MARKS` = groups of painted brush marks. `refine()` splits the mesh where the paint changes, so marks keep their borders. Paint order is in `paint()` inside `head()`: plane tones, strokes, lid, socket, nostril, joints, carving, rust, edge light. `SUN` = small carved sun, `CRAMPS` + `RUST` = iron cramps.
* **Door** (`face`): gap 2 cm, light 70 % dimmer, bar on the jamb removed. Bell pull, boot scraper, glazed pot.
* **Slabs** (`face`, `ground`): `worn(chips=, wet=)`: two broken corners each, ragged wet edge.
* **Stall** (`stall`): `slate`, `herbs`, `cut_root`, `knife`. **Footbridge** (`life_s`): `chair`; the three cloths moved to make room.
* **Corner left of the head** (`life_s`): `life.drum`, stump of a fluted column and the piece that broke off.
* helper: `.build/tallow/px.py s_alley "x,y;..."` pixel -> place on the head (degrees around, height). State before this round: `.build/tallow/bak_r4/`.
* Rebuild everything and cull: `.build/tallow/all.sh` (6 min, background). State at the end: 368,650 triangles (442 k before this round). Dense looks from the review cameras are part of the cull: narrow gaps need them (`looks()`); water and cloth never hide anything.
* Do not use `stone_trim`, `stone_ruin` or `bone_plaster` for small level things: the flora scatter grows moss on them (cut root slice and chair seat are `cloth_patch` for that reason). `SKT_drip_brow` is gone: fungus grew on the teeth beside it.
