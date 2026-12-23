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
* 19:10 everything exists: `tools/flora/build_all.sh [quick]` rebuilds all green from the newest raw models (quick = without the gate tree trunk). trees.py = gate tree, small trees (`PLACES`), far islands; scatter.py = lawn, bridge joints, shrubs, sockets, undercity. Next: look at all cameras, performance (ivy leaf count), weakest picture first.
* 19:40 second pass: denser bridge ivy, lighter court plants, calmer crowns from afar, clipped topiary, beard under the gate tree, bigger chunks + REACH in index.ts for fewer draw calls. Next: check pictures g, then details.
* 20:30 complete version in the engine, all six cameras checked, console clean. After ANY change of castle, court, island or alley models: `tools/flora/build_all.sh` (plants stand where the old model was until then).
  Knobs: ivy = `guides()` in grow_ivy.py; lawn/bridge/court = `upper()` in scatter.py, alley = `lower()`; tree places = `PLACES`, `FAR` in skeleton.py; light = `LOOKS` in shader.ts; thinning = `LOD`, `REACH` in index.ts.
  Next: findings of the critic; Low quality still has more triangles than wanted.
* 19:40 critic round 1: (all in `tools/flora/build_all.sh`)
  - far ivy = new look `clump` (grow_ivy.py "from afar": dark mass, middle green, light tops); single leaves vanish at `SWAP` metres (index.ts) and the clumps appear. Curtain walls: `plant()` in `guides()`.
  - terrace frame: small shade leaves (`small`), ivy tongues know `leaf`, `sun`. Court greens no longer brightened, because the court has sun now.
  - tower trees at `SKT_plant_tree_*` (trees.py `tower_trees`), bracket fungus `blender/flora/fungus.py` (places from scatter.py lower), `SKT_ivy_stop_*` honoured in the alley, centroid varyings.
* 20:00 round 1 finished: SWAP = 48 m, calmer ivy from afar, bigger chunks (252-322 calls), moss needs a seat. `tools/flora/build_all.sh` ran from start to end in 2 minutes. Leaves on the wall are at full detail below 48 m only.
  Open: triangles in s_court (3.04 M in all, plants about 0.7 M); the two distances overlap between 48 and 80 m.
* 20:40 critic round 2 (all in `tools/flora/build_all.sh`; ivy only: `grow_ivy.py` + `ivy_stems.py`, ground only: `scatter.py upper|lower`):
  - atlas: broad ivy leaves, calmer IVY ramp, new teal flowers (they took the place of the unused shelf cells). `atlas.py --cells ivy,strand,flower --encode`
  - ivy: leaves lie on level stone, dark cards only where all their corners lie on ivy, `drop` = how far strands may hang (bridge 0.85 m), highlights only on the top edge (`high`), far clumps light only on the top fifth (`part`), `espalier()` = old plants under the battlements of the south wall.
  - ground: `hem` = turf border of all paving, `meadow()` = planned drifts, flowers, shrubs (east lawn, Halfway Rock), `hang()` = roots and cliff as s_down sees them, eave of s_up found through the picture, beard on the lip, flowers in groups with an edge. New look `drift` (no thinning up to 70 m).
  - trees: style `twist` (skeleton.py), planned trees on other islands in `ISLE`. `tools/flora/count.py [low]` = plant triangles per camera, `tools/flora/eye.py` = what a camera sees at a picture position.
* 20:55 round 2 finished: ledges get leaves that bend over their edge, no leaves closer than 2.35 m to the s_bridge camera, no dark cards on the bridge, Low = half of the cards (setQuality). Pictures: shots/tmp/flora/r2/g, h, final. Run `tools/flora/build_all.sh quick` after the last change of castle, bridge, islands or alley.
* 23:05 critic round 3 (all in `tools/flora/build_all.sh quick`):
  - zones: `zone()` in cards.py marks every card as court side / outside / both, `hiddenZone()` in index.ts hides the side behind the 14 m walls. s_court 751k -> about 390k plant triangles. count.py knows it too and prints the calls per look.
  - south wall ivy = `fan()` in grow_ivy.py: fingers of (s, height, width of the green), bare 30 cm stems (`stem`), `flush` keeps buttresses bare, banners (cloth_royal) keep 0.65 m free. Smaller far clumps for them (`shrink`, `glow`).
  - s_bridge: right parapet bare, one strand in the lower right corner, found through the picture (`seen()`), `flat` = leaves close to the stone.
  - s_down: `held()` and `backed()` in `hang()`: moss, ferns and vines only where rock or root lies under and behind them.
  - court: `BOUQUETS` and `FANS` in scatter.py = flower groups and fern fans at the focal points. Alley fungus sits 5 cm deep and only on flat wall.
* 23:30 round 3 finished: fans measure their bay between two buttresses on the raw wall, so they follow a rebuild; joints in the court paving stay calm (`between` in scatter.py); near leaves never stand alone (cov > .16, close neighbours). Pictures: shots/tmp/flora/r3/z (hero, alley), r3/y (bridge, court, down, up).
  After the last change of castle, bridge, islands or alley run once more: `tools/flora/build_all.sh quick` (2 minutes).
* 23:35 fans: lighter leaf clusters where the towers' shadow falls (`dim` in the far clumps), tapering fingers for the plant right of the culvert. Final pictures: shots/tmp/flora/r3/end2 (hero), r3/end3 (bridge), r3/y/s_court.png.
