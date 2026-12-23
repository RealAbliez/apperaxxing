# paint (agent 5): log
Files: `tools/paint/` (engine.py = brush, common.py = habits, layers_*.py = one function per layer, build.py, encode.mjs), `src/modules/paint/` (glsl.ts = light model, surface.ts = surface shader, index.ts = library and layer table, load.ts).
Rebuild: `/opt/kingdom/venv/bin/python tools/paint/build.py --layers all --encode` (or `--layers a,b`), about 3 minutes for everything.
Cell layouts come from `blender/lib/patterns.json` and must not change.

## State
* All 29 layers, brush map, shader, loader in the engine.
* 17:58 new calm `rock_cliff`: broad strokes along layers; the shader tilts all layers by one dip (`DIP`) and gives beds of 3 to 9 m their own tone. Lichen on `bark` and verdigris on `gold_aged` are soft patches now, gold has far fewer slivers.

## Next
bone_plaster and shaft edge on the hand, shadow edges close up, moss overgrowth, close-ups of every layer on real models.
* 18:05 bone_plaster calmer (broad vertical strokes, no twig cracks), light shaft edge uses the broad dabs, cast shadow edges use larger shapes, edge light fades beyond 45 m, turf is calm from 5 m on.
* 18:10 moss is now rounded cushions with a dark rim; white sparks and black dots on far bevels fixed (centroid + clamp in surface.ts; other shaders with vertex data need the same); stones differ more in shade, warm and cool strokes in shade.
* 18:20 coloured light is tamed in `kPigment` so neon does not turn walls into one hue. Next: check neon, final looks, report.
* 18:26 cliffs and statues: neighbouring projections fade into each other, cliff layers run on without patchwork. Everything of the brief exists.
## Left for a next round
A split and a shelf in `rock_cliff` meet as a T close up; GPU cost only counted, not measured; other shaders need the centroid fix.

## Round 2 (after the first review)
Backup of the scripts before this round: `.build/paint/bak/`.
* Pepper dots: the shader compared computed floats for equality to pick the second projection, so the choice was random per pixel. Order is decided once now (`project`, `axis`, `next` in surface.ts). Both sides of a ridge read other paint (no mirror image). `kBrushG` takes explicit derivatives: no dashed lines at projection seams.
* `rock_cliff`: strokes of different length and direction, chiselled planes, no rows of small cracks; seen from below every region has its own stroke direction. `bone_plaster`: chiselled planes. `stone_ivory`: half-tone dabs in the stones. Rebuild: `/opt/kingdom/venv/bin/python tools/paint/build.py --layers rock_cliff,bone_plaster,stone_ivory --encode`.
* Shader (no rebuild): `kSunPaint` = pigment for the sun only (half-tone groups, contrast back in full sun), lit ivory capped, wood gain above, darks above never below about 12 %.
* Rock faces seen at a grazing angle fade to one broad tone (`graze` in surface.ts), otherwise the eye squeezes strokes into planks. Big brush marks on rock run across its layers (`SLANT`).
* `kSunPaint` works fully only in full sun, 45 % in raking light, so the bridge view keeps its warm stone. Trim has less sun gain than wall stone.
* Checked in the complete scene: all six cameras, console clean, tsc clean. Pictures: `shots/tmp/paint/r5/`, before: `shots/tmp/paint/r1a/` and `shots/sample_r1b/`.
## Left
Region borders in rock paint are visible as soft patches within about 10 m. GPU cost still only counted, not measured.

## Round 3 (after the second review)
Backup of scripts and shader before this round: `.build/paint/bak3/`. Before pictures: `shots/tmp/paint/s3a/`.
Rebuild of everything repainted: `/opt/kingdom/venv/bin/python tools/paint/build.py --layers rock_cliff,bone_plaster,paving_ivory,stone_ruin,stone_ivory,metal_rust,copper_green,bark --encode` (40 s).
* `rock_cliff` new (`ledges` in layers_nature.py): three slanted beds cut into leaning facets, one tone each, light torn upper edge, diagonal strokes, dark foot. No outlines, or it turns into crazy paving. The shader keeps "up" up on faces (regions lean 20 degrees at most, half are mirrored) and gives planes a tone by where they look.
* Masonry: hue drifts from stone to stone, never inside a stone. `paving_ivory`: four tones, light upper left edge, darker heart, 3 cracks. `bone_plaster`, `stone_ruin` calmer. `metal_rust`, `copper_green`: fewer, broader strokes. `bark`: longer strands, 40 % less contrast.
* Shader, dressed stone beyond 34 to 72 m (`afar` in surface.ts): joints fade, masonry only hinted at in loose groups; `kZone` in glsl.ts then lays four fixed tones (light, half-tone, shade, deep shade) side by side. Those four colours are the place to tune s_hero.
* Joints thinner than two pixels fade to `#5B5560` (`thin`). Edge light stronger within 30 m.
* `kCalm` (glsl.ts, set in surface.ts): on dressed slabs and blocks the brush works only at borders. Bump, value, rim, lantern light and soot no longer break up inside one stone; that was the real source of the "camouflage" on slabs, not the painting.
* In the zones, walls the sun only grazes leave their own spotty shadow out (`clean`), and a flat wall never gets a brushed border (`turn`).
* After pictures: `shots/tmp/paint/s3h/` (hero, court, bridge, alley), `shots/tmp/paint/s3f/` (down, up). Crops: before `s3a/sheet1.jpg`, after `s3f/z.jpg`.
## Left
GPU cost not measured; `afar` adds one albedo read on dressed stone, new rock tone adds none. Cyan silhouette lines in the undercity come from the rim pass in atmosphere/post.ts, not from Paint G.
