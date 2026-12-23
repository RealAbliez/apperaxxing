# islands (agent 2): log
Space: hero models are relative to anchor hero; `blender/islands/hero_shape.py` holds coast, lawn height, outcrops, clip and recess.
Code: `index.ts` places GLBs (`*_Grass` meshes get the swaying cloth program), `hanging.ts` chains/roots/vines/drifting rocks (positions in `placement.json`, written by hanging.py), `water.ts` falls, stream, mist, `water` material.
## Rebuild (python = /opt/kingdom/venv/bin/python, each under a minute, in this order)
1. `blender/islands/hero_body.py [shelves|under]` -> .build/islands/hero_{shelves,under}.npz (`--look` = quick preview)
2. `hero_south.py 0.3 20500` -> hero_south.glb (tree ledge, buttress, fall shelf, outcrops), then `hero_build.py` -> hero.glb (drops hidden faces, plant sockets by rays)
3. `small.py <id>`: abbey sundered wick orrery twins farA farB, `small.py halfway` (with halfway.py: shrine, path, meadow, vines)
4. `hanging.py [roots|vines|chains|rocks]` (rays against the rocks of 1-3; run `chains` again when the underside changes)
## Generator (round 2): `strata.py`
* `shelf` = one course of angular blocks with slanted upper rim and undercut; three courses step inwards, `shards` = pointed blades below, `spire` = one big mass that ends in a point
* `column` (round 3) = one hanging slab of slate: broken every 6-12 m x k, a side keeps its plane for 1-3 pieces and then loses a whole flake, plates (`flakes`) run past the breaks, blunt end. `spire` = 3-6 columns of different length around an axis, `shards` = a row of columns. k = scale of the steps, tip/end = width of the blunt end
* `tones` = value plan, one tint per facet (lift, contrast, vary; `far=True` darker set for the underside). Goes into `mesh.add(..., facet=)`
## Round 2 of the critic: done
* hero, ledge, buttress, all small islands rebuilt from shelves and points; underside = 8 masses instead of hundreds of prisms
* roots: no upward arms any more, thin arms look for the deepest crevice and creep down; vines (`grass.vine`) in 8 groups on hero, 3 on Halfway, laid onto the rock by rays
* Halfway: swell, path with sunk flagstones, tufts, 6 points
* side falls: `veils()` in water.ts, four broad sheets turned half to the south; gate fall: longer strokes; POOL_FRAG: teal base, sky gradient, few long strokes across the view, dark rim
* s_down: two rocks at lower left (filter `corner` in hanging.py), uneven heads, draped moss (`drape`)
## Round 3 of the critic
Backup of scripts and models before this round: `.build/islands/r3_src/`.
* all hanging points (hero, ledge, buttress, small and far islands) rebuilt from slabs (`column`, `spire`, `shards`)
* hole in s_hero: thicker core behind shelf 2, and `outer()` in hero_build.py keeps two rings of neighbours of every visible face
* stream: stone channel and sill in hero_south.py (part of ISL_HeroOutcrops), tongue in water.ts `bed()`, fall starts at the end of the sill, long pale strokes in POOL_FRAG for running water
* moss on the ledges of the deep points (`moss` in hero_build.py), clinging roots on the three points (hanging.py roots, list after the main loop)
* shrine stones: `stone_ivory`, one painted stone per side, enlarged about 4 to 5 times (qa.py reports it as stretch; rock paint was too dark in shade)
* quick look without the engine: `.build/islands/pv.py`, crops: `.build/islands/crop.py`
* outcrops: `settle()` in hero_south.py sinks every loose piece into the lawn; two outcrops moved inwards from the rim. Check: `.build/islands/loose.py`
* FAR palette in strata.py warmer and flatter; drifting rocks end blunt (hanging.py rocks)
* full order after a change of the hero: hero_body, hero_south, hero_build, small.py <ids>, hanging.py roots, vines, chains, rocks (each under a minute)
* final pictures: `shots/tmp/islands/h/` (s_down, s_hero), `g/` (s_up, s_bridge, s_court), before: `b/`
## Still open
* end of the main point turns from sunlit to teal at about y = 140: that is the change from upper to lower light
* side falls start without a channel
* flat pale panel (tower foundation) west of the buttress, seen only from the south-west below
* light planes cannot get lighter than the rock paint (Tint only darkens)
* no LODs for the distant islands
* checks: `.build/islands/ray.py <cam> x,y` (1280x720) says which mesh a pixel sees; `.build/islands/stat.py picture x0 y0 x1 y1` prints value steps
* chain 3 (to the Sundered Keep) missed the new rock; hanging.py now searches the nearest rock around the layout's end point (moved 6 m east, 6 m north). Layout.json still has the old end point
* the pale panel at the tower foot: not identified yet, foundation is a guess
