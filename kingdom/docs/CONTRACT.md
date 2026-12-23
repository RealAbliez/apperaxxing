# Technical contract

Read `STYLE_GUIDE.md` first (what it should look like), then this file (how the pieces fit), then your own brief in `docs/briefs/`.
Run every command from `/home/user/apperaxxing/kingdom`.

---

## 1. Who owns what

| Agent | Code module | Blender / tools | Assets |
|---|---|---|---|
| 1a gate corner, skyline · 1b bridge, courtyard | `src/modules/castles/` (`corner.ts` · `bridge.ts`) | `blender/castles/` | `public/assets/castles/` |
| 2 islands, rocks, waterfalls | `src/modules/islands/` | `blender/islands/` | `public/assets/islands/` |
| 3 trees, ivy, grass, wind | `src/modules/flora/` | `blender/flora/` | `public/assets/flora/` |
| 4a Tallow Row · 4b landmarks and city | `src/modules/undercity/` (`alley.ts` · `landmarks.ts`) | `blender/undercity/` | `public/assets/undercity/` |
| 5 painterly shader, materials, textures | `src/modules/paint/` | `tools/paint/` | `public/assets/paint/` |
| 6 lighting, sky, post-processing | `src/modules/atmosphere/` | `tools/atmosphere/` | `public/assets/atmosphere/` |
| 7 animation and VFX | `src/modules/vfx/` | `tools/vfx/` | `public/assets/vfx/` |
| 8 controls, collision, sound | `src/modules/player/` | `tools/audio/` | `public/assets/audio/` |
| 9 art critic | writes only `reviews/` | | |
| **lead** | `src/core/`, `src/main.ts`, `src/world/`, `src/blockout/`, `src/modules/viewer/`, `index.html` | `blender/lib/`, `tools/*.mjs`, all config | |

**Write only inside your own folders.** If you need a change in a shared file, describe it in your report (exact text if you can); do not edit it.
**Never run git.** The lead commits. Never delete or overwrite another agent's files. Several agents work in this same folder at the same time.

---

## 2. Space and anchors

* three.js world: +X east, +Y up, **+Z south**, metres. Blender: `(x, y, z) = (X, -Z, Y)`. The front of a part faces **-Y in Blender = +Z (south) in the world**.
* `src/world/layout.json` is the single source of truth for positions, sizes, cameras. Read it from Blender scripts too. Never hard-code a number that is in it.
* **Assemblies are authored in place, relative to an anchor**, so they never need placement code:
  * upper world, anchor `hero` = (0, 300, 0): Blender x = X, y = -Z, z = Y - 300
  * undercity, anchor `lees` = (0, 0, 0): Blender x = X, y = -Z, z = Y
* Repeated things (rocks, grass, leaves, props used many times) are authored at the origin and instanced from your module.

---

## 3. Commands

```bash
# type-check (must stay clean)
npx tsc --noEmit
# run a Blender script (background Blender 5.3 as a Python module: no window, bpy works as usual)
/opt/kingdom/venv/bin/python blender/<agent>/<script>.py
# look at ONE or several GLBs alone, in the real shader and light (world upper or lower)
node tools/shot.mjs --view castles/tower.glb --world upper --orbit "30,8,1.2;-50,20,1.1" --name tower --out shots/tmp/castles --size 960x540 --q medium
node tools/shot.mjs --view castles/tower.glb --world upper --near "2,3,9,0,5,0,45" --out shots/tmp/castles        # close-up, relative to the model origin
# look at the real scene from a named camera, or from anywhere (absolute world coordinates)
node tools/shot.mjs --shots s_hero,s_bridge --out shots/tmp/castles --size 960x540 --q medium
node tools/shot.mjs --at "x,y,z,lookx,looky,lookz,fov;x2,y2,..." --name test --out shots/tmp/castles   # several cameras in one run are much faster than several runs
# only some modules (faster), or with the grey-box backdrop
node tools/shot.mjs --shots s_alley --only undercity --blockout lower
# grey boxes for your NEIGHBOURS only: name a world and take out your own piece and everything that already exists as a real model
#   upper = islands, castle, bridge, far, tree, falls, people    lower = ground, city, alley, nave, bearer, links, people2
node tools/shot.mjs --shots s_hero,s_court --blockout upper,-castle          # 1a
node tools/shot.mjs --shots s_bridge --blockout upper,-bridge                # 1b
node tools/shot.mjs --shots s_alley,s_up --blockout all,-alley               # 4a
node tools/shot.mjs --shots s_down,street --blockout all,-nave,-bearer,-city # 4b
# debug views: 1 albedo, 2 normals, 3 baked occlusion, 4 edge mask, 5 brush
node tools/shot.mjs --view castles/tower.glb --dbg 4
# craft check on raw models: stretched paint, loose pieces, double faces that flicker, inside-out parts (under a second; give neighbours together)
/opt/kingdom/venv/bin/python tools/qa.py .build/castles/corner_tower.glb .build/castles/gatehouse.glb
# several pictures on one sheet
node tools/sheet.mjs shots/tmp/castles/sheet.jpg a.png b.png c.png --cols 2 --width 900
```

* A dev server already runs on port 5173. **Do not start, stop or restart it.** There is no hot reload: every shot loads the latest files.
* Look at your pictures with the Read tool. **Look often, and look hard.** Numbers never tell you if it is beautiful.
* This machine has 4 CPU cores, no GPU (software rendering) and several agents. `shot.mjs` queues itself (2 at a time). Keep other heavy work to one process at a time.
* Keep every command under about a minute. Split long jobs. Work at 960x540 or smaller; use 1920x1080 only for a final check. Use `--q low` when you check shapes, `--q high` when you check the final look.
* Put your temporary files in `shots/tmp/<agent>/` or `.build/<agent>/`.
* Do not install packages. Installed: three 0.188, three-mesh-bvh, gltf-transform 4.5, meshoptimizer, ktx2-encoder, sharp (Node); bpy 5.3, numpy, scipy, numba, opencv, pillow, trimesh, embreex, pygltflib (Python).
* Never fetch images, models, sounds or textures from the internet. Everything is made here.

---

## 4. Models

### 4.1 Pipeline
Blender script → `kit.export('<area>/<name>.glb')` → raw file in `.build/<area>/<name>.glb` (uncompressed, readable with trimesh) → `tools/pack.mjs` → `public/assets/<area>/<name>.glb` (merged, meshopt). Also save the source with `kit.save('blender/<agent>/<name>.blend')`.
Split big assemblies into objects of at most about 40 m, so they can be culled.

### 4.2 The kit: `blender/lib/kit.py`
Read its docstring and signatures first (400 lines). It makes bevelled, slightly crooked solids and does all the bookkeeping:
`Part.block / hexa / plank / prism / lathe / sweep / tube / blob / field / voussoirs / solid / mesh`, `merge` (copy a part with a matrix and fresh variation), `deform / wobble / lean`, `socket`, `collider`, then `build()`, `kit.finish()`, `kit.save()`, `kit.export()`.

**Its one big idea:** every texture has a table of painted cells (`blender/lib/patterns.json`: stones, planks, tiles, in metres). The kit maps each modelled stone onto one painted stone, and `field()` raises real blocks exactly where the painting shows one. So painted edges and modelled edges always agree. Keep it that way: **UVs are metres**, never stretched more than about 25 %. Solids do this by themselves: a big masonry block gets several level courses of whole painted stones, a small one the inside of a single stone; pass `grain='x'|'y'|'z'` when a block lies on its side. Run `tools/qa.py` on every model before you call it finished.

Three things that are easy to get wrong:
* **Closed round walls:** give the wall a length in UV metres that is a multiple of 8 (scale u inside `surf`), so painting and brush marks meet without a seam, and put the start of u on the side nobody looks at (north-east above).
* **Openings:** `field(skip=...)` only keeps the raised stones away; the wall surface itself continues. Leave real holes by building the wall from panels around the opening, then add reveals.
* Raised stones look best in groups (corners, foot, around openings, under the crown) with calm wall between, not sprinkled evenly.

**Loose stones** (rubble, stepping stones, fallen blocks): pass `single=True` to `block`, `hexa`, `prism` or `solid` with `stone_ivory`. Every side then shows one painted stone. Without it a big block gets several painted stones with joints, which is right for masonry only. Not with `stone_trim`: its bands have painted joints.

**Carved and grown shapes: `blender/lib/sculpt.py`** (read its docstring). Cliffs, statues, trunks, broken stone: shapes are added to, cut from and melted into a distance field, then turned into clean triangles where flat planes get few and edges many, with a band of edge light along every chiselled edge. Working examples you can start from: `blender/lib/examples/rock.py` and `hand.py` (each about 10 seconds); for the kit `tower.py` and `parts.py` in the same folder. Look at them with `--view test/example_rock.glb`.

You may write your own helpers in your folder. If you make a mesh without the kit, it must carry the same data:

### 4.3 Vertex data
| Blender attribute (FLOAT_COLOR, face corner) | Channel | Meaning |
|---|---|---|
| `Paint` (first, active) | R | ambient occlusion, 1 = open (kit.finish ray-traces it) |
| | G | edge highlight, 1 on the crest of a bevel or ridge, 0 on flat faces |
| | B | random value per stone / plank / leaf, 0..1 |
| | A | **overgrowth**: 0 clean, 1 fully covered. The shader turns it into moss above and grime below, broken up by brush marks. Put it on ledges, wall feet, north sides, under drips. *On cloth and leaves it is the sway weight instead: 0 where it is fixed, 1 at the free end.* |
| `Tint` | RGB | multiplies the painted colour (1,1,1 = unchanged). For glowing materials it is the light colour |
| `UVMap` | u, v | metres (or 0..1 across the whole piece for `cloth_royal`, `glass_*`, and V of `stone_frieze`) |

Organic meshes (rock, statues, trunks) have no bevels: compute G from convex curvature, and R with `kit.finish`.

### 4.4 Materials
Name Blender materials exactly like this; the packer turns the name into a texture layer.

`stone_ivory` castle walls · `stone_trim` carved ivory · `stone_frieze` ornament band · `paving_ivory` flagstones · `slate_teal` roofs · `gold_aged` · `rock_cliff` (tri-planar, UVs ignored) · `turf` · `bark` (V along the branch) · `cloth_royal` banner (UV 0..1, V = 0 at the bottom hem) · `door_royal` · `glass_stained` (UV 0..1) · `moss`
`stone_ruin` old-kingdom blocks · `bone_plaster` statues (projected in the shader like rock, UVs ignored) · `cobble_wet` · `mud` · `wood_plank`, `wood_beam` (U along the grain) · `metal_rust` · `metal_dark` · `copper_green` · `brick_soot` · `plaster_grime` · `shingle_scrap` · `cloth_patch` (colour from Tint) · `rope` · `sign_atlas` (4 x 4 picture signs, cell = 0.5 x 0.5 m) · `glass_window` (UV 0..1, Tint = light colour, dark Tint = unlit)
`glow` bulbs, tubes, vats, embers (Tint = colour, no texture)

All of them except `glow` are drawn by **one** shared material, so a whole building is one draw call. Do not add materials.

### 4.5 Sockets (Blender empties; `p.socket(name, at, r, scale, **extras)`)
`SKT_<kind>_<detail>_<nn>`; local -Y = forward, local +Z = up (Blender).

| Kind | Detail | Used by |
|---|---|---|
| `light` | `amber`, `green`, `magenta`, `violet`, `window`, `fire`; extras `radius` (m, default 7), `intensity` (1 = lantern) | 6 bakes it, 7 adds the glow sprite |
| `banner` | `large`, `small`, `pennant` | 1 (cloth is modelled by 1 in `cloth_royal`) |
| `steam`, `smoke`, `spark`, `drip`, `bubble`, `mist` | free text | 7 |
| `sound` | `hammer`, `crowd`, `bell`, `creak`, `steam`, `drip`, `waterfall`, `birds` | 8 |
| `ivy` | `root` (where a stem starts), `stop` (sphere to avoid, extra `radius`) | 3 |
| `plant` | `fern`, `grass`, `flower`, `moss`, `mushroom`: a crack or ledge where something should grow | 3 |

### 4.6 Collision
`p.collider(name, size, at, r)` or `p.collider_mesh(...)`: simple closed boxes and ramps. Everything the player can walk on or bump into needs one. Steps get a ramp.

---

## 5. Code modules

One class per folder, exported from `index.ts`, implementing `KingdomModule` (`src/core/types.ts`): `load` (fetch through `ctx.assets`), `init` (add to the scene), `ready` (everything exists), `update(ctx, dt, t)`, `setQuality`. A broken module disables itself and logs an error; it must never break the page.

* `ctx.place('castles/x.glb', 'hero')` loads, adds, and registers shadows, colliders, sockets and lights. Use it for every static assembly.
* Shadows: three.js lights and `castShadow` are **not** used. Register casters with `ctx.shadows.add(object, { wind })`.
* `ctx.lights.add(...)` for small lights that do not come from a socket.
* A material that other builders' models need too (`water`): `ctx.assets.provide('water', material)` in your `load`. Every mesh with that Blender material name gets it, in all models.
* Everything animated is a function of the time `t` passed to `update` or of `uTime`, so screenshots are repeatable.
* Respect `ctx.quality` (Low, Medium, High): `foliageDensity`, `lodScale`, `volumetricSteps`...
* No per-frame allocations. Dispose what you replace.
* Modules never import each other. Shared data goes through `ctx`.

### 5.1 Shaders
Every custom material is made with `ctx.materials.createShader({ name, vertex, fragment, uniforms, ... })` (GLSL ES 3.0: `in`/`out`, `layout(location = 0) out vec4 outColor;`). The shared uniforms and this library are already in scope:

| Function | What it does |
|---|---|
| `kWind(worldPos, weight, flutter, phase)` | world-space sway offset (vertex shader) |
| `kLow(y)` | 0 in the upper world, 1 in the undercity |
| `kBrush(uvMetres, viewDist)` | brush marks: R threshold, G value variation, BA dab tilt |
| `kPlanar(worldPos, normal)` | metres on the dominant plane, for things without UVs |
| `kDabNormal(n, brush, amount)` | tilts the normal per brush dab |
| `kPaintLight(KSurface s, worldPos, brush, viewDist)` | the whole painterly light model: key light, shadow, ambient, baked small lights, shafts, gloss, rim |
| `kKeyShadow`, `kAmbient`, `kVolume`, `kShaft`, `kFog(color, worldPos)` | the parts of it; **always end with `kFog`** |
| `kNoise2`, `kNoise3`, `kHash..`, `kSat`, `kLuma` | helpers |

Output is linear HDR. Tone mapping, grading and sRGB encoding happen once, at the end of the frame. Never do them in a material.

### 5.1b Never use an API from memory
The user asked for this explicitly. If a call is not shown in this contract, look it up in the installed version first: `node_modules/three/src`, `node_modules/three/examples/jsm`, `node_modules/@types/three`; for Blender, numpy and others `help(...)` or `inspect.signature(...)` in the project's Python.

### 5.2 three.js r188 facts we verified in the source (do not rely on memory)
* `WebGLRenderer({ reversedDepthBuffer: true })` is on. The define `USE_REVERSED_DEPTH_BUFFER` exists in every shader. If you write depth yourself, handle both cases (see `sky.ts`).
* `PCFSoftShadowMap` no longer exists; `SunLight` is only an addon; we use neither. `outputBufferType` exists. `Timer` is in core. `alphaToCoverage` works on `ShaderMaterial` with our MSAA target.
* Sampler arrays need constant indices in GLSL ES 3.0. A fullscreen pass needs a real camera object.
* `KTX2Loader` (from `ctx.assets.texture(path)`) returns compressed textures with mip levels.

---

## 6. The finished sample (current stage)

A castle corner with bridge, tree and ivy, and one undercity alley, to final quality. It is built at its final place, so nothing is thrown away later.

### Upper: the gate corner (three.js coordinates)
| Piece | Where | Owner |
|---|---|---|
| South-west "ivy" tower | (-33, 300, 62), r 6.6 (8.9 at the foot), shaft 40, roof 23 | 1a |
| Gatehouse, arch 7.6 x 11.5, 7 deep | (-20, 300, 66), z from 62.5 to 69.5 | 1a |
| East gate turret | (-10, 300, 66), r 3.7, shaft 24, roof 14 | 1a |
| Curtain walls, 14 high, 3.4 thick, wall-walk on top | east: (-6, 66) to the south-east tower (47, 57), with a culvert arch at x = 22; west: (-36, 57) to the west tower (-60, 8) | 1a |
| South front and skyline towers, great hall | `heroCastle` in the layout, simpler detail | 1a |
| Courtyard ground, stair to the wall-walk, fountain, great stair | north of the gate | 1b |
| Gate bridge, 6 wide, 4 spans, 2.6 m gap | (-20, 300, 69.5) to (-16, 299, 126.5); gap centre at 58 % | 1b |
| Hero island: top, rim, layered rock | centre (0, 300, -10), radii 92 x 79 | 2 |
| Tree ledge, Halfway Rock, floating rocks, roots, giant chains | `ledge`, `islands.halfway`, `chains` in the layout | 2 |
| Gate waterfall | top (22, 298.5, 68), 5.5 wide, 175 drop | 2 |
| The gate tree | `layout.tree`: foot (4.5, 300, 77), 15.5 high, canopy 14.5 wide | 3 |
| Ivy on tower, gatehouse, wall, bridge; grass, ferns, flowers, moss | wherever there is a reason to grow | 3 |

**Contact rules**
* Courtyard and gate threshold are exactly y = 300. The island's top is at 299.9 inside the walls and within 0.3 m of 300 just outside them. Castle foundations go down at least 3 m, the ivy tower's to 286: it stands half over the edge on a rock buttress made by agent 2.
* The bridge deck starts flush with the gate threshold and ends at y = 299 on Halfway Rock (agent 2 keeps a flat 7 m wide landing there).
* Bridges float: piers taper to broken stubs below the deck; nothing reaches the ground.

### Lower: Tallow Row
| Piece | Where | Owner |
|---|---|---|
| Alley, 4 m wide, about 45 m long | centre line `undercity.alley.points`, z = 189 to z = 122; straight to the arch, then left | 4a |
| Broken old-kingdom arch across the alley | z = 151.4, 13 high, 2x castle scale | 4a |
| 8-10 stacked shacks, alchemy shop, market stall, stairs, rope bridge, pipes, laundry, signs, props | both sides | 4a |
| A giant stone face, half buried, used as somebody's front door | one side, near the stall | 4a |
| Ground: wet cobbles, puddles, gutter | whole alley plus 2 m under every wall | 4a |

| The Bearer, the old nave, the city that fills the basin | `undercity.*` in the layout | 4b |

Behind and above it: haze, the gap in the clouds, the hero island's underside, a sun shaft landing in the alley near (28, 137) (agent 6), drips and steam (agent 7, later).

### Review cameras
`s_hero` (corner from the air), `s_bridge` (bridge at eye height), `s_court` (from the terrace inside, looking back at the gate), `s_down` (from the bridge gap to the undercity), `s_alley` (undercity street level), `s_up` (from the alley to the island). They stand in for the six final cameras until the whole world exists. Everything visible in them must be finished.

---

## 7. Your report
Your final message goes to the lead, not to the user. Keep it under 500 words: what you built (files), triangle and size numbers, what you checked and saw, **what is still weak in your own work**, and exact requests for other agents or shared files. Be honest: a hidden problem costs more than a reported one.
