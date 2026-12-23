# Materials, windows, signs: how to use them

`createMaterials(gl)` returns the nine buckets, `uniforms` (shared `uTime`), `signs` (the sign atlas) and `textures`. You only pick numbers on the builder: `b.with({ cls, mat, tint, grime, ao, wear, flags, aux }, () => ...)`.

## Tint: read this first
- **Natural materials** (concrete, stainedConcrete, rustMetal, bareSteel, paleStone, blackGlass, brick, wood, rubber, cableSkin, asphalt, mossRock, paper, brass, skin): leave the tint **white**. It is a gentle multiplier; `#C8C8C8` = 20 % darker. Do not pass a palette colour, it goes too dark.
- **Painted materials** (paintedMetal, corrugated, tile, plaster, plastic, fabric, hullPlate, ceramic, tarp): the tint **is** the paint colour (sRGB). Rust, primer, grout, cracks and brick under blown plaster keep their own colour. White = off-white paint. Use muddy, mid-dark colours: `#5D7C78 #3E5A60 #6B2A20 #B7A184 #8FA79A #4B4E4B`.

## surface
`grime` 0-1 drives dirt in hollows, streaks, rust runs and chipped edges (0.3 cared for, 0.5 normal, 0.8 neglected). `ao` (and `aoFn`) also starts streaks: **dark AO under a ledge makes the wall below it streaky**, so set it. `wear` is set to 1 on chamfers by `box({bevel})`; bevel everything that is seen closer than 30 m. Wear shows as knocks and rubs in patches, about a third of an edge at grime 0.5. AO may be ramped across a whole part: the shader keeps the dark for the last of the ramp.
Vertical faces run with water, upward faces hold film and moss, both automatically.

| flag (add them up) | effect |
|---|---|
| 1 shelter | dry: under roofs, inside the Tether, in rooms |
| 2 soaked | constantly wet: under leaks, tide line, falls |
| 4 clean | Crown: no rust runs, little dirt, no moss |
| 8 algae | green-black growth on walls too |
| 16 rot90 | turns the texture 90 degrees: planks and brushed steel run along u, use it for posts and vertical boards |
| 32 world uv | texture from world position (dominant axis): lofts, hulls, anything with poor uv |
| 64 salt | white salt bloom |

Texture sizes, metres per tile: ribs of `corrugated` run along v, 75 mm; `wood` 150 mm planks along u; `tile` 150 mm; `brick` 240 x 80 mm; `concrete` 150 mm boards with tie holes, pour line every 3 m; `stainedConcrete` pour line and lime curtain every 5 m (v = 0 on the line); `hullPlate` 3 x 1.5 m plates; `cableSkin` 125 mm tows; `paleStone` 1.2 x 0.6 m slabs.

## facade: window styles (`b.facade(..., { style, bay, floor, seed, lit })`, wall material = `mat`)
| # | what | good `mat` | bay m |
|---|---|---|---|
| 0 | punched flats, sills, AC boxes | plaster, concrete, tile | 2.8-3.6 |
| 1 | ribbon office, whole floors lit or dark | concrete, tile | 3-4 |
| 2 | Crown curtain wall: black glass, brass fins, gold rooms | blackGlass | 3 |
| 3 | Crown tall slots in stone, 0.55 m deep, two per 3 m | paleStone | 3 |
| 4 | tenement: odd sizes, bricked-up openings, patch panels | brick, plaster | 2.8-3.4 |
| 5 | industrial steel sashes, dirty, broken panes | concrete, brick | 4-5 |
| 6 | loggia flats: 1.25 m deep balcony, rail, washing, plants, door and window behind | plaster, concrete | 3.8-4.6 |
| 7 | portholes with brass rings | hullPlate | 1.8-2.6 |
| 8 | Wall homes: tiny, scattered | stainedConcrete, corrugated | 2.2-3 |
| 9 | blank service wall, rare grilles, a few bulkhead lamps (`lit` = lamps) | stainedConcrete | 3-4 |
| 10 | shop fronts: open shops or roller shutters. One or two storeys only | tile, plaster | 3.4-4.5 |
| 11 | stair tower: continuous glass strip with flights | tile, concrete | 3-4 |
| 12 | pod flats: round-cornered windows, one panel per bay | paintedMetal, plastic | 2.8-3.4 |
| 13 | perforated screens with lamps behind (parking, plant) | concrete | 3.6 |
| 14 | glasshouse floors full of plants, fogged | paintedMetal | 3.8 |
| 15 | Tether cabins: irregular, amber, patched | cableSkin, paintedMetal | 2.4-3 |

`lit` = share of lit rooms: 0.2 asleep, 0.35 normal, 0.6 busy. Lit rooms already clump. `seed`: any number, one per wall. `floor` 3.6 (2.8-3.2 for 7, 8, 15). Use whole storeys of height. Facades cost no triangles: put real balconies, ducts and boxes over them where the camera is closer than about 40 m.

## window: single panes (`b.window(bl, r, u, w, h, { style, seed, lit, depth, tint })`), closer than 25 m
`style` = room type; 99 = by seed. `lit` 0-1 (0 dark, 0.35 cosy, 0.6 normal, 1 shop). `depth` in metres. `tint` multiplies the light (leave white). You build the frame and reveal.

0 living, 1 kitchen, 2 bedroom with washing line, 3 workshop, 4 bar (bottles, drinkers), 5 office, 6 corridor, 7 shop, 8 stairwell, 9 greenhouse, 10 laundry/baths, 11 storage, 12 canteen kitchen (strip light, steam), 13 empty, 14 shrine (candles, dark red), 15 coats on a rail (Second Skin).

## street (lies on the shot's `reflectY`)
`mat` = asphalt, tile, concrete or wood; `aux: [film, 0, 0, 0]`: a thin reflecting film lies nearly everywhere; `film` sets the share of standing water: 0.2 few puddles and some dry-ish islands, 0.35 small puddles, 0.5 normal, 0.8 mostly water. Covers, gullies, patches, leaves and paper come by themselves from world position. Rings from `ripples.ts`.

## cloth: uv 0-1 on the sheet (v = 1 at the top), tessellate about 12 x 16
`mat` fabric or tarp, `tint` = dye, `aux: [phase, amplitude m, seed, pin]`; pin 0 top edge, 1 left edge (flag), 2 top corners, 3 all round (awning, tarp roof), 4 top and bottom. `flags` pattern: 0 plain, 1 stripes, 2 band, 3 check, 4 printed bars. Amplitude 0.02 sheltered, 0.08 breeze.

## foliage: one quad per leaf, uv 0-1 (v = 0 at the stalk)
`flags` leaf: 0 broad, 1 blade, 2 fern, 3 round, 4 ivy. `aux: [phase, stiffness 0-1, seed, 0]`. White tint = natural greens.

## tube: `aux: [radiance, flicker seed, 0, 0]`, radiance 8-20. `aux.z = 1`: dim end piece.
## sign bucket for your own glowing panels: `aux: [radiance, flicker seed, 0, 0]`, uv in metres, tint = colour.

## Signs (`addSign`, see ARCHITECTURE.md)
`|` in `text` starts a new line. Extras: `font`, `age` 0-1 (damage, default 0.5; hero signs 0.2), `depth`, `color2` (second colour), `panel: false` (no backing), `seed`.
- **neon** `color` = tube. **channel** `color` = letter faces, `face` = metal sides. **led** `color` = lamps; `height` = the seven lamp rows.
- **lightbox / blade**: `face` = acrylic, `color` = lettering. Only `color` given: that colour glows and the lettering is dark or bone.
- **painted, enamel, poster, sticker**: `face` = ground, `color` = lettering, unlit. **stencil**, and painted without `face`: paint straight on the wall.
- `bracket: 'arm'` (default for blade) turns the sign to face along the wall (two-sided) and carries it out on arms; the origin is then the fixing point on the wall. All others are centred on the origin and face +Z.
- Fonts: block, grot (wide, heavy), condensed, gothic (light board lettering), roman (thick and thin, Crown and old shops), rounded, neon, stencil, title.
- `strokeText(text, { font, height, track, tidemark, align })` returns centrelines and filled outlines with holes in metres. `TITLE_FONT` is the film title.
