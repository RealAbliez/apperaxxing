# islands (agent 2): log
Space: hero models are relative to anchor hero; `blender/islands/hero_shape.py` holds coast, lawn height, outcrops, clip and recess.
Code: `index.ts` places GLBs (`*_Grass` meshes get the swaying cloth program), `hanging.ts` chains/roots/drifting rocks (positions in `placement.json`, written by hanging.py), `water.ts` falls, stream, mist, `water` material.
## Rebuild (python = /opt/kingdom/venv/bin/python, each under a minute)
1. `blender/islands/hero_body.py 0.7 3`, `hero_south.py 0.3 15500` -> hero_south.glb, then `hero_build.py` -> hero.glb (plant sockets are dropped onto both rocks by rays)
2. `small.py <id>` one island at a time: abbey sundered wick orrery twins farA farB, and `small.py halfway` (with halfway.py: shrine, boulders)
3. `hanging.py [roots|chains|rocks]` (casts rays at the rocks of 1 and 2)
## Round 1 of the critic
* grass lip: `turf.lawn` = torn sod with wedges of 0.5-2 m, soil sheet closes every island from below (no tube, no sky through the lawn); `grass.py` = tufts and locks of real blades along the edge
* slit in s_down closed with a core in hero_body.py; the slit in s_up is closed by the soil sheet
* small islands: rim course + main course + ledge, pointed teeth, hanging roots, grass edge
* big roots: `claws` + `crack_stones` in hanging.py: a knee into the cliff, 4 arms that creep over the rock, split stones around it; 0.6-1.7 m rootlets under the whole west and south lip
* water: strands and extra veils drift with `LEE` (same direction as uWind) and fade; tall torn mist veils instead of round puffs
* drifting rocks: caps with blades (`ISL_Rock_*_Grass`)
* checks: `.build/islands/ray.py <cam> x,y` (1280x720) says which mesh a pixel sees and through what
## Still open
* caps of drifting rocks seen from close above look like mushrooms; thin rootlets break into dots at medium quality; LODs for the distant islands
