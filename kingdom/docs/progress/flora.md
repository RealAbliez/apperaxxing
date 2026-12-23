# Flora log (trees, ivy, grass, wind)

## Idea
Everything green is the same primitive: a bent, folded **card** drawn from one painted atlas. One instance = one leaf, leaf cluster, frond, tuft or flower.
Python bakes all cards into world-space chunks (`public/assets/flora/*.bin`), the module only draws them. One vertex and fragment program, one atlas.

## Files
* `tools/flora/atlas.py` paints the atlas, `tools/flora/encode.mjs` writes `leaves.ktx2` (own mips that keep their coverage)
* (more to come)

## State
* started: reading done, baseline pictures in `shots/tmp/flora/v0`
