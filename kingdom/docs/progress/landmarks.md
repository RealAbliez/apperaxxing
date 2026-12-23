# landmarks (4b): the Bearer, the old nave, the city

Files: `blender/undercity/land_*.py` -> `public/assets/undercity/land_*`, code `src/modules/undercity/landmarks.ts`, pictures in `shots/tmp/landmarks/`.

## State
- 12:35 read all documents, baseline pictures in `shots/tmp/landmarks/base/`.

## Next
1. rough hand in the engine  2. rough city plan, ground, houses  3. rough nave  4. lights and sprites  5. refine each, hand first

- hand + plinth + life in engine (land_bearer.glb). Rebuild: `/opt/kingdom/venv/bin/python blender/undercity/land_bearer.py 0.12 40000`. Next: city (land_city.py), nave.

- city v1 in engine: land_plan.py (plan), land_city.py [houses|ground|street|data] -> land_houses/ground/street.glb + land_city.json; landmarks.ts draws it. Next: tune lights, nave (land_nave.py), fallen spire, refine.
- nave in engine: land_nave.py -> land_nave.glb. Next: fallen spire (land_spire.py), green water shader for the palm, brighter far glitter, smoke sockets, close-up checks, qa.
- spire, palm water, far glitter in engine. All items of the brief exist. Now refining: s_down balance, qa, hand close-up, street rows, triangles.
- refined: far amber vein, lamp cages, closed street row, canal water, bridge masonry, lane heights, posts. qa run on all models, console and types clean. Rebuild order: land_bearer.py 0.12 40000; land_nave.py; land_spire.py; land_city.py houses ground street data. Next: houses at bridge ends, kerb across the canal junction, triangle counts of H03 H05 H09 H10 H11 H13.

## Round 1 of the art critic (23 Dec, evening)
- NEW `src/modules/undercity/above.ts`: above y = 128 every painted mesh of the basin gets its own material: roofs near #566268, walls near #343D45, light pools baked with the houses in the way, thin haze over the town, one patch of evening sun with the shadow of the hand on a new sundial square north of it. Files `land_above.png`, `land_sun.png`, `land_pools.json`: `/opt/kingdom/venv/bin/python blender/undercity/land_above.py` (5 s, after `land_city.py data`).
- `landmarks.ts`: from above 60 to 80 % of the single sparks are gone, one soft breath of light per pool (31).
- `land_plan.py`: chain feet are free (11 x 11 m), lanes and canal bend around them (`refine`), houses at bridge ends and on the sundial square are gone (`tidy`), kerbs stop where canals meet and leave the pool. House variants moved to `land_city_plan.py`.
- Rebuild order: land_city.py houses / ground data / street (three calls), then land_above.py, then tools/atmosphere/bake_lights.py.
- Canals: stone quay walls, cobbled towpath and mud skirt cover the coarse banks (`quay` in land_city.py ground); the water mirrors lamps. Squares: 40 to 50 stalls and nine lantern stumps (`stall`, `squares` in land_city.py street, places in `land_plan.market`), also as blockers in land_above.py.
- `above.ts` swaps cloth too. qa run on ground and street: no real faults; the "loose" groups stand on the ground mesh.
- Next: triangle counts of H03 H05 H09 H10 H11 H13; hour stones are hard to see from above; land_street.glb is one mesh over the whole town (46 k), split it for culling. Pictures: `shots/tmp/landmarks/r1/` (before = s_down.png, after = g/s_down.png).

## Round 2 of the art critic (23 Dec, night)
- `land_city_plan.py`: 20 new models after the first 14 (tags `row`, `mid`, `big`, `shed`): inn, guild house with bell turret, bath with a round copper roof, tenement round a yard, tannery; L-shapes; row houses with party walls. A cluster is a list of `wings` (use `lk.wings(PLAN[v])`), built with `lk.build_any`.
- `land_plan.py plots()`: main street unchanged (old variants only), then big houses, rows of 3 to 5, single houses, second rows, sheds. `yards()` = open places for `life()` in land_city.py (trees, washing, awnings). `RING`, `ring_open()` = ring wall. Soft heaps beyond 104 m are part of `ground()`; the combed ledges are gone.
- NEW `land_ruins.py` -> `land_ruins.glb`: broken ring wall with tower stumps, two broken arches of 62 m span, fallen ribs in the mist. Paint.A = depth in the mist.
- `land_above.py`: channel B of `land_sun.png` = how high the shadow of the neighbours reaches (soft light from the south-west).
- `above.ts`: two-tone gables, mended places, eaves in #A07C58 near a light pool, 25 % darker elsewhere, pale chimneys, own look for ruins (`RUIN`), wide strokes and violet on the empty slopes.
- `landmarks.ts`: all simple houses are ONE mesh with an index list written new when the camera moves (`join`), one mesh for shadows. About 80 draw calls fewer than instancing every variant.
- `land_street.glb` in four parts (North, South, West, East), no triangles without area.
- Rebuild: `land_city.py houses`, `land_city.py ground data`, `land_city.py street`, `land_above.py`, `land_ruins.py` (each under 45 s), then tools/atmosphere/bake_lights.py and tools/bake_world.py lower (lead).
- 21:00 squares now try a bath or a tenement first; copper domes keep their colour from above; six smoking chimneys only, away from the main street (the new plumes of agent 7 are very bright from above). Pictures: before `shots/tmp/landmarks/r2/base/`, after `shots/tmp/landmarks/r2/k/s_down.png`, eye level `r2/j/`.
- Open: only two baths found room; near models of the big houses have 4 to 7 k triangles; trees in the yards are simple clumps (keep 20 m from street and alley).

## Round 3 of the art critic
- The pale "igloo" in s_up was the east end of the ROSE WALL (land_nave.py), not the fallen spire (that one lies at -46, 140). NEW `land_fallen.py`: head of a castle tower that fell into the rose wall; `land_nave.py` calls it and leaves the gap. Rebuild: `land_nave.py` (5 s).
- `above.ts`: courses, mended sheets, broken ridge, few skylights on all simple houses (from paint.g: 0.9 at the eave, 0 at the ridge), two-colour awnings; `townCloud()` = full mist while the camera is between about 150 and 230 m.
- `.build/landmarks/ray.py <camera or x,y,z,lx,ly,lz,fov> px,py` = which undercity mesh is seen.
- `land_city.py street`: `goods()` = boxes with round fruit, cabbages and loaves instead of faceted lumps; `flanks()` = timber framing, wall lamp, firewood, barrels or canvas at 14 bare house sides around the square of the hand and at the main street; posts and crates of the yards are plain boxes with a painted edge. 113.6 k -> 107.0 k triangles. Nave with tower 70.7 k -> 82.7 k. Rebuild: `land_city.py street` (43 s), `land_nave.py` (5 s). New lamps glow without a new bake; run tools/atmosphere/bake_lights.py for soft occlusion.
- Pictures: before `shots/tmp/landmarks/r3/a/b_*.png`, after `r3/z/`.
