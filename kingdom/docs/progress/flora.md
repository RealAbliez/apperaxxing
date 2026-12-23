# Flora log (trees, ivy, grass, wind)

## Idea
Everything green is the same primitive: a bent, folded **card** drawn from one painted atlas. One instance = one leaf, leaf cluster, frond, tuft or flower.
Python bakes all cards into world-space chunks (`public/assets/flora/*.bin`), the module only draws them. One vertex and fragment program, one atlas.

## Files
* `tools/flora/atlas.py` paints the atlas, `tools/flora/encode.mjs` writes `leaves.ktx2` (own mips that keep their coverage)
* (more to come)

## State
* started: reading done, baseline pictures in `shots/tmp/flora/v0`
* 18:20 atlas fixed (nothing cut off, new ferns, ivy leaves, strands, box, lawn, heather): `tools/flora/atlas.py --cells <names|all> --encode`
* 18:25 trunk: `blender/flora/gate_tree.py gate` -> `flora/tree_gate.glb` (17 k), curves in `tools/flora/skeleton.py`; leaves: `tools/flora/trees.py`. In the engine, looks right. Next: ivy on the real raw castles, then scatter.
* 18:45 ivy: `tools/flora/grow_ivy.py` (drawing = `guides()`), then `blender/flora/ivy_stems.py`; both read the newest raw castles, run them again whenever a wall changes. `tools/flora/world.py` = raw models as one ray scene. Next: `tools/flora/scatter.py` (grass, ferns, flowers), shrubs, undercity.
