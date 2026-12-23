# islands (agent 2): log
Space: hero models are relative to anchor hero; `blender/islands/hero_shape.py` holds coast, lawn height, outcrops, clip and recess.
Code: `index.ts` places GLBs, `hanging.ts` chains/roots/drifting rocks (positions in `placement.json`, written by hanging.py), `water.ts` falls, stream, mist, `water` material.
## Rebuild (python = /opt/kingdom/venv/bin/python, each under a minute)
1. `blender/islands/hero_body.py 0.7 3`, then `hero_build.py` -> hero.glb
2. `hero_south.py 0.3 15500` -> hero_south.glb (ledge, buttress, waterfall shelf, outcrops)
3. `small.py` (all distant islands) and `small.py halfway` (with halfway.py: shrine, boulders)
4. `hanging.py` (roots chains rocks; needs 1-3 because it casts rays at them)
## State
* every item of the brief is in the engine; second pass done on water, shelf, roots, gorge of the Sundered Keep, chains. Six sample cameras clean.
## Next (after the critic)
* tops of the big roots still look a little like cut logs from close by; thin rootlets break into dots at medium quality
* LODs for the distant islands; people-sized detail on Halfway Rock
