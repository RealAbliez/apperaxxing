# Agent 5: painterly shader, materials, textures

You decide whether this project looks hand-painted or looks like a game prototype. Everything you see on screen passes through your textures and your shader.
Own: `src/modules/paint/`, `tools/paint/`, `public/assets/paint/`. Read `STYLE_GUIDE.md` sections 2 and 5 three times.

## What exists
* `src/modules/paint/glsl.ts`: `KSurface`, `kBrush`, `kPlanar`, `kDabNormal`, `kRamp`, `kPaintLight`. Working first version. Keep these names and signatures: other agents call them.
* `src/modules/paint/surface.ts`: the shared surface material (one material, texture array, layer in `aTint.a`, UV in metres).
* `src/modules/paint/index.ts`: material library with **flat stand-in colours** and a stand-in brush map. `LAYER_DEFAULTS` holds tiles per metre (must equal 1 / `size` in `blender/lib/patterns.json`), gloss, metal, dab strength.
* `blender/lib/patterns.json`: where each painted stone, plank and tile lies (metres in UV space). The modelling kit maps real stones onto these cells, so **paint exactly these cells**.
* 29 layers, listed with ids in `src/core/materials.ts`.

## Deliver, in this order
**P0 (as fast as you can, other agents are waiting to see their models with paint on):** the paint engine, a decent first version of ALL 29 layers, the brush map, KTX2 encoding, and runtime loading. Then report nothing, just continue.
**P1:** bring the layers to final quality, one by one, most visible first: `stone_ivory, slate_teal, paving_ivory, stone_trim, rock_cliff, gold_aged, turf, bark, moss, cloth_royal, glass_stained, door_royal, stone_frieze`, then `wood_plank, metal_rust, cobble_wet, plaster_grime, wood_beam, stone_ruin, shingle_scrap, cloth_patch, sign_atlas, glass_window, copper_green, brick_soot, bone_plaster, metal_dark, mud, rope`.
**P2:** the shader: light steps, shadow edges, rim, distance strokes, overgrowth, close-up relief.

## The paint engine (recommended design)
`tools/paint/engine.py`, numba, run with `/opt/kingdom/venv/bin/python`. It paints like a person: thousands of individual brush strokes on a **wrapping** 1024 x 1024 canvas (work in sRGB-like space, it mixes like paint).
* **Stroke:** centre, angle, length, width, slight curve, one colour, opacity. 8-20 bristles, each with its own shade, start and end, so tips are ragged and the tail runs dry. A faint ridge at the stroke's edge. Each stroke also writes to a height map (thick paint), and to the brush map channels.
* **Design maps first, strokes second:** build a colour design (palette mix per cell, hue drift across the tile, lighter towards the top of each block), an orientation field (along blocks and planks, down roofs and trunks, up grass), a cell id map and a distance-to-joint map. Each stroke takes ONE colour from the design at its centre plus a little hue and value jitter. That is what makes it look painted.
* **Passes:** *wash* (big loose strokes, whole tile) → *form* (medium strokes, clipped to their stone about 80 % of the time so stones stay readable but edges stay lively; 3-6 strokes across a stone) → *joints* (dark, saturated crevice strokes, uneven width, sometimes missing) → *edge lights* (broken lighter warm strokes just inside top and left edges, 2-4 per stone, never a full outline) → *under-edges* (darker saturated strokes at the bottom and right) → *accents* (cracks with a light lower lip, chips, a few colour flecks: rose, butter, lavender in the ivory; verdigris in metal; moss in crevices).
* 60 % calm. Contrast inside one stone is low; contrast between neighbours is modest; accents are rare and confident. If it looks like noise, camouflage or a photo filter, it is wrong. Squint test: from far away the tile should read as one calm colour with gentle variety and no obvious repeat.
* Outputs per layer: `<layer>_a` albedo (sRGB) and `<layer>_d` data (linear): R cavity (1 open, 0 deep joint), G paint height, BA tangent normal xy from the height (soft pillow per stone + strokes + cracks).
* `cloth_royal`: a royal banner, teal field, gold border, the emblem (open crown with three points over a rising sun arc), UV 0..1. `glass_stained`: a tall pointed window with thick leading and a simple radiant pattern, UV 0..1. `glass_window`: small crooked panes with muntins, grime in the corners; painted bright and neutral, because Tint gives the light colour. `sign_atlas`: 16 picture signs (fish, boot, bottle, tooth, key, candle, scissors, eye, bread, gear, mushroom, cup, hammer, moon, snail, flame): bold shapes on worn boards, no letters. `stone_frieze`: carved leaf-and-arc ornament.
* **Brush map** (`brush`, linear, wrapping): layers of dabs, each with one random value per channel: R threshold used to break up light edges, G value variation, BA dab tilt. Strokes must be clearly readable as strokes when they appear at a shadow edge, with bristle ends.

## Encoding and loading
* `ktx2-encoder` (node entry works; example: `encodeToKTX2(bytes, { isUASTC, generateMipmap: true, imageDecoder, needSupercompression, isPerceptual, isSetKTX2SRGBTransferFunc })`, with a `sharp` raw RGBA `imageDecoder`). ETC1S for albedo, and test whether data maps need UASTC. All layers of one array must use the same mode so they transcode to the same GPU format. A full rebuild may take minutes; support `--layers a,b` and run encodes in parallel (max 3).
* Runtime: load the files with `ctx.assets.texture`, join them per mip level into one `CompressedArrayTexture` each (sRGB for albedo), set wrap, trilinear, anisotropy from quality; then `materials.setTextures`. While loading, the flat colours stay. Handle a missing layer file by keeping its flat colour (build the array from what exists). Check the real r188 API in `node_modules/three/src`.
  The paint module is created before the others (`createMaterialLibrary`); write the exact hook you need from the lead (for example `loadPaint(ctx)` exported from `src/modules/paint/index.ts`, called during loading). The lead has already prepared this: `app.ts` calls `loadPaint(ctx)` if you export it from `src/modules/paint/load.ts`.

## Shader goals
* Three soft steps, coloured shade, a thin saturated band at the light-shade border, brush-broken shadow edges (section 5.9 of the style guide). Shadow edges close to the camera must look like deliberate strokes, not like torn paper: large calm shapes, with bristle ends only along the edge.
* Real relief from the data map's normal (derive the tangent frame from screen derivatives of position and UV). Thick paint catching raking light close up. Fade it out with distance.
* `aPaint.g` edge light: broken, warm, 1-2 cm wide in reality, visible from 40 m because it gets a minimum width on screen.
* `aPaint.a` **overgrowth**: 0..1. Above: moss (layer `moss`) creeping out of joints first (use cavity), then over the stone, thicker where the surface faces up. Below: soot and damp. Edges broken by the brush.
* Distance strokes: at 30-300 m walls still show big soft strokes and slow colour drift, and the 4 m tile never shows as a repeat.
* `glass_stained` and `glass_window` glow (layers flagged in `GLOWING_LAYERS`): emissive = albedo x tint x strength; dark tint means unlit glass that reflects sky.
* Colour discipline: no hue may leave the palette because of light multiplication (an amber lantern on a rust wall must not become pure orange-red #FF4000). Consider a soft gamut limit.
* Cost: the surface shader fills most of the screen on a mid-range laptop GPU. At most about 12 texture reads outside shadows. Say what you measured.

## How to check yourself
* Tile preview: 2 x 2 repeats next to the palette, at 100 % and at 25 %. Look for repeats, noise, mud.
* In the engine: `public/assets/test/kit.glb` (tower, wall, arch, planks) with `--view test/kit.glb --world upper` and `--world lower`; the blockout with `--blockout all --shots s_bridge,s_hero,s_alley`; and the other agents' models as they arrive.
* Compare against the words "hand-painted, chunky, calm, confident". Then ask: would an Arcane background painter sign this?

## Notes from the lead (added while you work)
* **Brush seam on round towers.** `kBrush` samples at 0.42 tiles per metre, so where a closed wall meets itself (u = 0 and u = 24 m) the brush marks jump and a vertical line shows in half-light. Use brush tiles of 2, 4, 8, 16 m (powers of two). Modellers make every closed wall a multiple of 8 m around, so the near scales then match. For the far scales blend in a projection that has no seam, or fade them near a seam.
* The light border on the test tower (`test/kit2.glb`, closed tower with window, banner and stepped roof) looks scratched: many thin parallel lines. It should be a few broad dabs with a torn edge.
* A test model with all special cases is at `public/assets/test/kit2.glb`.
* **Lead's look at the first tiles (12:02):** superb start. Stone, slates, rock, door, signs and stained glass set the standard: do not lose their calm and their confident strokes. To improve: `turf` repeats one tuft shape everywhere and reads as fish scales (want broad calm colour patches, tufts only in clusters, about 40 % of the area); `moss` and the lichen on `bark` and verdigris on `gold_aged` look like confetti (want larger, softer dabs that merge, dark underside, a few light ones on top); `paving_ivory` has slightly too many dark slivers in the joints.
* **Second look (12:15):** the stone corner in half-light (`kitc_n1`) is the look of this project: violet shade, brushed shadow edge, calm stones. Protect it. One flaw close up (1 m, `kitc_n2`): square 4 x 4 texel blocks along the shadow edge and in the light. They come from the block compression of the data map `_d` when it is magnified. Relief and light threshold must not show them: encode `_d` without RDO and with separate channels in mind, and let its influence fade where one texel covers more than about 1.5 pixels.
* In deep shade neighbouring stones are almost the same tone: allow about 4 % more value difference and a few warm or cool ones, so large shaded walls stay alive.
* The layout changed at 12:13 (hand, framing arch, hero camera): use fresh pictures.
* `bone_plaster` is used for sculpted statues without useful UVs (the giant hand, a stone face as large as a house): project it in the shader exactly like `rock_cliff`. Test models: `test/example_hand.glb` (lower world) and `test/example_rock.glb` (upper). Both look very good already. On the rock the edge light could be a little warmer and more broken.
* 17:55, first real island in the engine (`--shots s_bridge,s_down --only islands`): **`rock_cliff` is far too busy.** It looks like crumpled paper or shattered glass: small facets of 0.3 to 0.6 m everywhere, all with the same contrast. The models now bring the big chiselled planes themselves, so the painting must stay calm: broad strokes of 1.5 to 4 m that follow the layers (slightly slanted bands), slow colour drift from warm sand to violet grey, only a few long cracks, small chips only near edges (Paint.G). From 60 m away a cliff face must read as one plane with two or three values.
* The stone walls, slates, wood, rust and plaster are excellent. Do not change their character any more, only the open points above.
* 18:15: the calm `rock_cliff` is a great improvement. From below and from far away its long parallel strokes now look a little like wood grain: break them up (strokes of different length, gaps, some cross strokes, wider tone patches).
