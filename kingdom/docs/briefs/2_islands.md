# Agent 2: islands, rocks, roots, chains and falling water

You build the ground that should not be able to float. It has to feel heavy and weightless at once.
Own: `src/modules/islands/`, `blender/islands/`, `public/assets/islands/`.

## Pictures you are building for
* `s_hero` and `hero`: a mountain hanging in the sky, clear stepped silhouette, tapering to three leaning points, sunlit planes against violet shade.
* `s_down`: you stand on the edge and look past enormous tilted rock blades, hanging roots, giant chains and falling water into a dark, glowing city.
* `s_up`: the same mountain from 300 m below, hazy, roots and water reaching down.

## 1. Rock generator (`blender/islands/rock.py`)
**Carved, not noisy.** Use `blender/lib/sculpt.py` (start from `examples/rock.py`; it already looks right at small scale): build the mass from 60-200 overlapping shards (tilted slabs and wedges, long axis pointing down and slightly outwards), arranged in 3-4 shelves that step inwards; strata as real steps, broken by faults; a few deep vertical cracks; big calm planes next to dense edges. The example is a neat upside-down cake: yours must lean, break and taper to points, with blades of very different sizes. Every plane should be readable as one confident brush area. Write Paint.G from convex curvature (broad on big edges), Paint.R with `kit.finish` (distance about 12 m for big forms), Paint.A for moss on upward ledges near the top. `rock_cliff` is tri-planar in the shader, so no UVs are needed.
Bad signs: potato, crumpled paper, uniform spikes, melted wax. Good sign: you can draw it with twenty straight lines.

## 2. Hero island (centre (0, 300, -10), radii 92 x 79, depth 178)
* 60-70 k triangles in four or more chunks for culling. The outline follows `heroCastle.terraces[0].poly` plus 5-14 m of green rim; it is close to an ellipse with bays and headlands, never a circle. South rim between x = -36 and 26 is at z = 68 to 74: the bridge, gatehouse and tree stand there, so the cliff is right behind them.
* Top at y = 299.9 within the walls, gently rolling (up to 1.2 m) on the rim outside them, `turf` with a thick grass lip that overhangs the rock by 0.5-2 m and droops, roots and stones showing under it. No visible polygon edges in the lawn.
* **Rock buttress** under the ivy tower (-33, 62): the tower's foot goes down to y = 286 and must look rooted in rock, not stuck on.
* **Tree ledge** (`layout.ledge`): a jutting shelf with soil and big roots, 9 m radius, connected to the cliff by a thick shoulder. The gate tree grows there and its roots grip the edge.
* Underside: long blades pointing down, three main tips, hollows with deep violet shade.

## 3. Halfway Rock (`islands.halfway`)
12-15 k triangles. A small round islet with a flat 7 m landing at (-16, 299, 126.5) where the bridge ends, a boulder group, a broken wayside shrine (your own design: three standing stones with a gold ring), grass, tapering underside.

## 4. Distant islands
The other islands of the layout from the same generator: 8-14 k triangles each, `far` ones 3-5 k. Rock, turf top, no buildings yet. They are seen through haze, so silhouette is everything: each has its own character (a leaning blade, a double tooth, a flat table with a hole through it, a cluster of three).

## 5. Floating rocks
6-7 models (150-900 triangles, some with a grass cap), about 90 instances around and under the islands and near the bridge: big ones near the rock, small ones drifting further out, following invisible rings, not a cloud of dots. Slow bob and turn in the shader or from `t`, phases all different. Nothing in the player's way.

## 6. Roots
12-16 large hanging roots from the hero island, 35-80 m, one very long (about 170 m, reaching towards the city), tapering, twisting around each other in pairs, plus thinner ones under every grass lip. `bark` material, V along the root. A little sway only in the last third of the thin ones.

## 7. Giant chains (`layout.chains`)
One link model (5.5 x 3.4 m, bar 0.9 m, worn flat at the contact, rust and verdigris streaks through Tint, about 500 triangles), instanced along a hanging curve, alternate links turned by 90 degrees and really passing through each other. Upper end: an iron plate and ring driven into the rock, with cracks. Lower end: an old-kingdom stone block with a ring. The chains never move.

## 8. Water
* Stream: from the culvert in the castle wall (x = 22, z = 63) 4-5 m over stones to the lip.
* **Gate waterfall** (`waterfalls[0]`): leaves the lip as one clear sheet, hits a rock shelf about 9 m down, splits into three to five strands, breaks into threads, and is mist after about 120 m. Own shader (`ctx.materials.createShader`): long flowing brush strokes at two or three speeds, bright foam strokes, soft teal in the thick parts, edges torn by the brush map, thinning to nothing with fall distance; mist as a few large soft cards at the shelf and at the end. It must read as painted water, not as scrolling noise and not as a white ribbon. Same material for the small falls on the west, east and Abbey sides, and for the fountain surface (call `ctx.assets.provide('water', yourPoolMaterial)` in `load`: every mesh with the Blender material `water` gets it).
* `SKT_mist_*` and `SKT_sound_waterfall` sockets.

## Rules
* Contact rules in the contract, section 6. Check with rays that the lawn never pokes through paving (y = 300 inside the gate) and that nothing hovers.
* Colliders: simplified island tops and rims, landing, ledge.
* Tell the flora agent where plants belong: `SKT_plant_*` in cracks and on ledges, `SKT_ivy_root` under the bridge ends.
* Order: generator → hero island rough in engine → shape critique from three cameras → buttress, ledge, Halfway Rock → water → roots, chains, rocks → distant islands → second pass on shapes.

## Notes from the lead (added while you work)
* 17:55, first hero island: the layered blades, the unequal tips and the grass hanging over the rim are exactly right. Wrong: flat brown slabs lying on the lawn (left, centre and right in `s_bridge`) look like wooden boards. Make them real outcrops: tilted, half buried, grass and soil running up against them, or leave them out. The rock painting itself is being calmed by agent 5.
* Loose masonry blocks among the rocks: use `single=True` (contract, "Loose stones").
* 18:12: `s_down` is wonderful (root, chains, waterfall into mist). The far islands in `s_hero` are a bit bare and boxy: one more step of layering, grass lips and hanging roots.
* 18:15, `s_up` at full size: a dark round tube runs along the rim of the islands when seen from below (best visible at the small island on the right and at the left island). It must be a torn grass and root edge or disappear. The waterfall ends in one pale blue blob in front of the rock: let it break into several veils that drift to one side.
