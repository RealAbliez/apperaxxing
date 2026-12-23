# atmosphere (6): light, sky, clouds, air, post
Code `src/modules/atmosphere/`, painters and light bake `tools/atmosphere/`, files `public/assets/atmosphere/`, pictures `shots/tmp/atmosphere/`.
## Rebuild
* sky: `/opt/kingdom/venv/bin/python tools/atmosphere/paint_sky.py`, sea: `.../paint_sea.py`, cloud heads: `.../paint_puffs.py` (23 s, writes `.build/atmosphere/puffs.png`)
* encode heads: `node tools/atmosphere/encode.mjs .build/atmosphere/puffs.png public/assets/atmosphere/puffs.ktx2 --mode uastc --linear --rdo 1.0` (100 s)
* lights of the undercity (again after every change of alley or landmarks): see the end of this file
## State
- 18:15 view down is teal with sheets of mist (`kDeepAir`), beams fade when seen from above, ceiling from below is one soft mass with a torn, transparent rim (no puffs), sky in the gap shows its strokes, calmer cloud heads, contrast curve in the grade (s_hero spread 0.49), fall strip smooth.
## Next
Low and Medium, close look at clouds and horizon, city readable from above, light bake.
- 18:40 city readable from above (`kDeepAir` gain, march starts at the roofs), halos instead of a brown veil in the streets (`march.ts`), pools with darkness between them (`kVolume`), Low keeps shadows on far towers (2 cascades: 44 / 420 m), rim frays into vapour, light bake reads alley + landmarks + city plan.
- lights: `/opt/kingdom/venv/bin/python tools/atmosphere/bake_lights.py` (about 25 s). Needs the raw GLBs in `.build/undercity/` and `public/assets/undercity/land_city.json`. When more than a quarter of the baked lamps has moved, the engine ignores the file and falls back to light without shadow: bake again.
- 19:10 all items of the brief are in the engine; final sheets `shots/tmp/atmosphere/fin/sheet.jpg` (High) and `q2.jpg` (Low left, Medium right). Ambient below a little stronger, shade above a little bluer, sun disc softer.
## Next
Bake the lights again after the last change of alley or landmarks. Then: city streets at Low from above, alley values if lamps change.
