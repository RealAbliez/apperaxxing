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
