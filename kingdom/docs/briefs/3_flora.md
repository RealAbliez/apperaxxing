# Agent 3: trees, ivy, grass, wind

You bring the green. Plants decide whether Caelhold looks alive or like a clean model. They must look painted, lush and *placed by nature*: everything grows out of a crack, a corner, a ledge or good soil.
Own: `src/modules/flora/`, `blender/flora/`, `tools/flora/` (new folder, yours), `public/assets/flora/`.

## Pictures you are building for
* `s_bridge`: at the right of the gate a twisted old tree leaning out over the abyss, sun shining through its leaves; ivy pouring over the tower on the left and over the parapet beside you; grass and ferns in the cracks at your feet.
* `s_hero`: green cascades down pale stone; clear canopy masses with light tops and cool undersides.
* `s_court` (from the terrace inside, looking down into the violet courtyard, `shots/tmp/lead4/courtc_1.png`): the whole lawn is visible from above. Long grass and ferns at the wall feet, a mown calm middle, flower drifts by the fountain, ivy tongues on the inner faces of tower and gatehouse, clipped shrubs and pots by the stair, creepers over the balustrade right in front of the camera.
* `s_alley`: a few hardy ferns, moss and shelf fungi near pipes and drips.

## 1. The gate tree (`layout.tree`, 15.5 m high, canopy 14.5 m wide)
* **Trunk:** ancient and theatrical. Three or four strands twist around each other like rope, open into a hollow near the foot, then split into 4-5 heavy limbs that bend like elbows. 2.6 m thick at the root flare. Roots grip the ledge like fingers and spill over the rim (agent 2 builds the ledge at `layout.ledge`). Build it with `blender/lib/sculpt.py` (`limb` with a small blend, `displace` for ridges along the strands; see `blender/lib/examples/`), or with sweeps joined by a voxel remesh. `bark` needs UVs with V along the branch: compute them per limb from the curve it belongs to, without visible stretching (write the UVs yourself after `Sculpt.surface()` / `decimate()`, then `Part.mesh`). 14-18 k triangles.
* **Canopy:** 4-5 clear masses like clouds, separated by sky holes, lower on the windward side. Each mass is a shell of leaf-cluster cards (0.9-1.5 m, 2-6 triangles, slightly bent), denser at the top and rim, sparse below, with normals taken from the mass (rounded shading) blended with the card's own. 3500-6000 cards.
* **Leaf cards:** paint an atlas (8 clusters, 1024 or 2048) with your own stroke painter or with `tools/paint/engine.py` once it exists: each cluster is 9-16 big, simple, slightly folded leaves with 2-3 brush strokes each, light rim, cool shade, a few warm leaves (gold, coral). Clean alpha edge, colours bled outwards under the alpha, mip levels that keep their coverage.
* **Shading:** `leaf_canopy` shader through `ctx.materials.createShader`: `kPaintLight` with `translucency`, light top and dark teal underside from an occlusion value per card (depth inside the mass), colour drift per mass, backlit glow at the sun side, brush break-up. Sharp alpha with `alphaToCoverage`: `alpha = clamp((a - 0.5) / max(fwidth(a), 1e-4) + 0.5, 0.0, 1.0)`. It must read as painted foliage: masses first, single leaves only at the edges and up close.
* **Shadows:** set `material.userData.shadowMaterial` to an alpha-tested depth material (see `src/modules/atmosphere/shadows.ts` for the vertex code and conventions), so the canopy throws dappled light on the wall and lawn.
* The generator is parametric (`tree(seed, height, style)`): also make two smaller relatives (a broad one, and a tall slim one) for the courtyard, the island rim and the distant islands, plus round shrubs from the same cards. A cheap far version for anything beyond 150 m.

## 2. Ivy (`tools/flora/grow_ivy.py`, one command, under a minute)
Grow real ivy on the real walls. Read raw castle meshes from `.build/castles/*.glb` and the rock from `.build/islands/*.glb` (trimesh + embreex). From each `SKT_ivy_root` a stem climbs: it follows the surface with small steps, prefers up, shade, corners and joints, avoids `SKT_ivy_stop` spheres and openings, branches, jumps small ledges, and where it reaches a top edge it spills over and hangs 0.5-2.5 m. Output: tapered stem strips (thick at the foot, 3-6 cm) and leaf positions with size, normal and tint, packed compactly.
* Shape: fans and tongues with bare stone between them, never an even carpet, never a rectangle. Dense near old stems, thinning at the tips. About 45 % of the ivy tower's lower south and west side, one long arm reaching up to the balcony, a veil over the gatehouse's left shoulder, a curtain over the east wall, garlands wrapping the bridge parapet and its broken piers.
* Leaves: 3-4 painted ivy leaf shapes in the atlas, 14-26 cm (oversized), instanced, folded along the middle, overlapping like roof tiles, tilted a little out from the wall. 30-45 k leaves, chunked for culling, thinned by `foliageDensity` and distance (bigger but fewer leaves far away).
* While the castle does not exist yet, develop on `public/assets/test/kit.glb` / `.build/test/kit.glb`; when `.build/castles/corner_tower.glb` and `gatehouse.glb` appear, switch to them, and **grow again on the final models at the end**.

## 3. Ground plants
* **Placement by reason** (`tools/flora/scatter.py`): cast a fine grid of rays down onto island, bridge and courtyard; find wall feet (distance to a steep face), paving cracks and edges, inner corners, ledges, the grass lip. Large fern in the corner, tufts around it, small grass further out, moss last. Lawn: short grass with drifts of long grass along walls, around rocks and roots, and at the island's rim. Paths stay clear.
* **Grass:** clumps of 6-10 bent blades (24-60 triangles), colour from the ground's green at the root to light yellow-green at the tip, normals mostly up so it shades like the lawn. Two or three lengths (0.15, 0.4, 0.8 m). In patches with calm lawn between. Instanced in chunks of about 12 m.
* **Ferns** (0.4-1.1 m), **flowers** (small drifts of 5-20 in coral, butter, lilac, white: never everywhere), **moss cushions** in joints, trailing plants over the bridge edge, a few small mushrooms.
* Undercity: ferns, shelf fungus and moss at `SKT_plant_*` sockets in Tallow Row, dark teal-green, quiet.

## 4. Wind
Everything uses `kWind` with a weight that is 0 at the root. Canopies move as masses (slow) plus leaf flutter (fast, small); ivy only flutters; grass bends in travelling gusts. Different phase per plant. You may propose improvements to `kWind` (it lives in the lead's `src/core/glsl.ts`): describe them in your report.

## Performance
Target below 0.9 M triangles for all plants in one frame on High, a third of that on Low. Instanced, chunked, frustum culled, few materials (one atlas for all leaves if possible). Alpha cards cost overdraw: large, few cards far away.

## Order
Leaf atlas and tree rough in engine (compare with the pictures) → tree final → grass and ferns on the island (use the blockout until agent 2 delivers) → ivy grower on the test tower → everything again on the final castle, bridge and island → undercity → second pass on the weakest picture.

## Check
Squint: do you see 4-5 light-topped masses, or noise? Is there bare stone for the eye to rest? Could you explain every plant? Would a painter have painted it this way?

## Notes from the lead (added while you work)
* 12:42, first leaf atlas: excellent, exactly the right hand (folded leaves, light half and shade half, few strokes). One flaw: several drawings are cut off in a straight line at the border of their cell (all grass tufts left and right, the broad leaf, the moss cushions, one coral flower). That shows as vertical cuts in the scene. Scale them so everything ends inside the cell with a little air.
* The two ferns look like fish bones: give the fronds more leaflets that overlap, alternate left and right, and let the tip curl.
* 17:55: your shader did not compile (`cast` is a reserved word in GLSL ES 3.0); the lead renamed it to `cover`. The five crown masses of the gate tree look very good at a distance.
* The user asked for trees modelled in Blender and exported as GLB. So trunk, limbs, roots and thick ivy stems come from `blender/flora/` (sculpt library) as GLB; only leaves, grass and flowers may be cards placed by code.
* 18:12: gate tree, bridge ivy and foreground leaves are excellent in `s_bridge`. The wall ivy in `s_hero` and `s_court` consists of separate round islands with nothing in between, and in the shade it is almost black. It has to climb: connected stems, one main trunk per plant, dense low down, thin fingers at the top, gaps that show the wall, hanging ends; in shade a clear blue-green with readable leaves.
* 18:57, alley: the pale mushrooms at the pipe on the right of `s_alley` (picture position 1180,470 of 1280x720) look like floating coins: fewer, larger, clearly growing out of wall or pipe, in dull violet or cyan.
