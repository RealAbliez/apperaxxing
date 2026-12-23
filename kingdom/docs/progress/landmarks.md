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
