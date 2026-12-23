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

## Sample round 1 (critic's fixes)
- s_court: `courtlight.ts` (new). `LANE` = place and width of the sunlit lane; `shadows.setLane` drops casters west of `LANE.east` out of the shadow maps inside it (torn edge, two bars; the foliage shadow shaders get the same test). `courtLight()` makes one 3D texture at start-up: amber pool per wall lantern, warm bounce from the lane on the lowest metres. `kVolume` reads it above y = 90 and adds glow on the lit ground. One more sampler (`uCourtVol`).
- s_down: `kDeepAir` has thin air over the city (`clear`), torn mist outside it (`outer`), soft cap for plazas; `kAmbient` lights roofs, not lanes, while the camera is above. Cloud banks at the opening: 30 large heads with warped outlines instead of 84 + 50 small ones.
- s_hero, s_bridge: sun 1.31 / 1.04 / 0.525, contrast above 1.42 (paint got half-tones at the same time), sun drains out of the hero rock below y = 299 (`deep` in `kKeyShadow`), sky and far banks away from the sun are darker (`away` in `dome.ts`, end of `kCloudPaint`).
- Stripes on the ground from above: not light and not mist (tested with `--only`). They are in the mesh `UND_Basin` (`blender/undercity/land_city.py`, `ground()`): the 4.6 m rubble steps beyond 112 m are sampled on a square grid with 3 to 12 m cells, so they alias into rows of knots. Hidden under 92 % mist here; the cure is there. The pale disc behind the hand is the modelled square `DIAL` with the hand's shadow, on purpose.
- `centroid out/in` in the cloud shell. Mist in the opening is lilac and fades near the camera.
- lights baked again (command above, 22 s). Again after the next change of alley, landmarks or city.
- no rebuild needed for the rest: all in the shaders. Crops and mean colours: `node tools/atmosphere/crop.mjs out.jpg 2 a.png:x,y,w,h ...`

## Sample round 2 (critic's fixes, no rebuild needed: all in the shaders)
- s_hero: `kCloudOver` = soft cloud shadow over the east side (centre 58, 52; radii 39, 34; fades out 20 to 34 m above the yard). `kSunSeen`, `kCloudVeil`, `kAmbTone` carry it from `kKeyShadow` through `kVolume` to `kAmbient` (this order of calls). Far sunlit planes get extra gold (`gold` in `kVolume`, keep it small: the paint shader has its own zones for far stone), western rock planes get light from the cloud sea. Sky ripens to gold towards the sun (`glow` in dome.ts).
- `brush` pass in post.ts: Kuwahara, 4 squares of 3 x 3 (36 colour reads, 1 depth), from 45 m, full at 90 m, a third beyond 280 m, never on sky; strong contrasts (windows, lamps, gold) stay. Off on Low. Compare with `--query brush=0`. Movement test (0.2 m, flow-aligned rest inside the castle): 1.72 with, 2.13 without; view down 1.74 / 1.92, so it does not crawl.
- `edgeLight` in the composite: thin light on silhouettes on the light's side, 3 depth reads, warm above when looking against the sun, cool below (stone head, roof ridges). `rim` in post.ts, set in index.ts.
- s_down: `kDeepAir` hides the ground outside the city completely (its rows of rubble were the ripples), tall things still stand out; slow turning mist, violet low corners, `uCorner` tints the corners of the picture when looking down.
- s_up: haze before the islands 0.8 -> 0.58. s_court: warm-violet to blue-violet up the walls, light on copings.
- lights baked again (command above, 22 s) at 20:40, while the alley was still changing: bake once more after its last change.
- Final pictures of this round: `shots/tmp/atmosphere/r3/fin/`, before: `shots/tmp/atmosphere/r3/a/` and `shots/sample_r2/`. Low and Medium: `r3/q.jpg`. Fall: `r3/fall/sheet3.jpg`.
- Values set in this round: brush step 70 % (10 % on strong contrast), extra far gold 0.40, far shade 0.64/0.64/0.79, city gain from above 8.6 (goes to 1 while the camera sinks into the clouds).
## Open
In the cloud layer (y 160 to 215) the roofs of `above.ts` take less mist than walls and chains around them, so the town looks like a dark disc: that shader has to take the full `kFog`.

## Sample round 3 (critic's fixes, no rebuild needed: all in the shaders)
- s_court: `courtbeams.ts` (new) = five beams over the west wall and one through the stair arch (table `BEAMS`, strength `full`, colour in FRAG). Six quads, one draw call, all quality levels, fade out when the camera leaves the yard (40 to 58 m from its middle). `kWestWall` in glsl2.ts = mask of that wall: warm foot, blue violet under the battlements. Tall warm wash on west wall foot and gate front in `courtLight()`.
- s_hero: `kNorthMist` (glsl2.ts) = warm mist before the violet banks in the north, used by the painted sky (dome.ts) and by the cloud heads (cloudglsl.ts) with the same colour. The big banks there are in the painting, not in the mesh.
- edges: new last pass `edges` (post.ts): edge search in the manner of FXAA 3.11, brightness in alpha (composite and brush write it), 5 reads on calm pixels, 14 to 24 on edges. Low keeps the short one. Measured against a 2 x 2 supersampled picture on the strong edges of s_hero (error x 1000): no smoothing 42, old 57, new 48: the old one mainly blurred. Compare with `--query aa=old` and `aa=off`.
- edgeLight: three depth steps, only on broad things (looks 3 and 7 widths inwards), not on foliage, half as strong above. `--query rim=0` switches it off.
- lights baked again at the end of this round (command above, 27 s). Again after the next change of alley, landmarks or city lamps. Pictures: `shots/tmp/atmosphere/r4/fin/`, before: `r4/a/`; Low and Medium `r4/q.jpg`.
