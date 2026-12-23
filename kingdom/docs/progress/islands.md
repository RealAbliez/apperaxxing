# islands (agent 2): log
Space: hero models are relative to anchor hero; `blender/islands/hero_shape.py` holds coast, lawn height, outcrops, clip and recess.
Code: `index.ts` places GLBs (`*_Grass` meshes get the swaying cloth program), `hanging.ts` chains/roots/vines/drifting rocks (positions in `placement.json`, written by hanging.py), `water.ts` falls, stream, mist, `water` material.
## Rebuild (python = /opt/kingdom/venv/bin/python, each under a minute, in this order)
1. `blender/islands/hero_body.py [shelves|under]` -> .build/islands/hero_{shelves,under}.npz (`--look` = quick preview)
2. `hero_south.py 0.3 19500` -> hero_south.glb (tree ledge, buttress, fall shelf, outcrops), then `hero_build.py` -> hero.glb (drops hidden faces, plant sockets by rays)
3. `small.py <id>`: abbey sundered wick orrery twins farA farB, `small.py halfway` (with halfway.py: shrine, path, meadow, vines)
4. `hanging.py [roots|vines|chains|rocks]` (rays against the rocks of 1-3; run `chains` again when the underside changes)
## Generator (round 2): `strata.py`
* `shelf` = one course of angular blocks with slanted upper rim and undercut; three courses step inwards, `shards` = pointed blades below, `spire` = one big mass that ends in a point
* `tones` = value plan, one tint per facet (lift, contrast, vary; `far=True` darker set for the underside). Goes into `mesh.add(..., facet=)`
## Round 2 of the critic: done
* hero, ledge, buttress, all small islands rebuilt from shelves and points; underside = 8 masses instead of hundreds of prisms
* roots: no upward arms any more, thin arms look for the deepest crevice and creep down; vines (`grass.vine`) in 8 groups on hero, 3 on Halfway, laid onto the rock by rays
* Halfway: swell, path with sunk flagstones, tufts, 6 points
* side falls: `veils()` in water.ts, four broad sheets turned half to the south; gate fall: longer strokes; POOL_FRAG: teal base, sky gradient, few long strokes across the view, dark rim
* s_down: two rocks at lower left (filter `corner` in hanging.py), uneven heads, draped moss (`drape`)
## Still open
* flat pale panel (tower foundation) west of the buttress, seen only from the south-west below
* light planes cannot get lighter than the rock paint (Tint only darkens)
* no LODs for the distant islands
* checks: `.build/islands/ray.py <cam> x,y` (1280x720) says which mesh a pixel sees; `.build/islands/stat.py picture x0 y0 x1 y1` prints value steps
* chain 3 (to the Sundered Keep) missed the new rock; hanging.py now searches the nearest rock around the layout's end point (moved 6 m east, 6 m north). Layout.json still has the old end point
* the pale panel at the tower foot: not identified yet, foundation is a guess
