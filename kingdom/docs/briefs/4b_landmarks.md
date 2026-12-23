# Agent 4b: the Bearer, the old nave and the city around them

You build what makes the undercity a *place*: the colossal stone hand everybody lives under, the ribs of the cathedral-city it belonged to, and the ember-bed of roofs that fills the basin.
Own: `blender/undercity/land*.py`, `src/modules/undercity/landmarks.ts`, `public/assets/undercity/land*`. Agent 4a builds Tallow Row (centre line `undercity.alley.points`) in detail: keep everything of yours at least 9 m away from that line between z = 122 and z = 192. Their parts kit (`blender/undercity/parts.py`) may help you later.

## Pictures you are building for
* **`s_down`** and `down`: from the cliff 300 m above. Through torn cloud you see a dark bowl full of tiny warm lights: the main street is one bright amber vein, side alleys are threads, a green pool here, a magenta corner there, and in the middle a giant stone hand reaching up at you.
* **`s_up`** and `up`: from the alleys: the hand stands in the haze above the roofs, sun on its fingertips, the island above it, chains on both sides.
* `s_alley`: silhouettes of roofs, chimneys and broken arches layered in the haze behind Tallow Row.
* `street`: (blockout stage) the main street runs straight to the hand.

## 1. The Bearer (`undercity.bearer`, at (-2, 80), 42 m high, turned 10 degrees)
40-55 k triangles, `bone_plaster`. A right hand, upright, the palm turned to the main street (south), slightly cupped, fingers curling a little towards the viewer, wrist rising out of a stepped old-kingdom plinth: it once carried the island. **Proportions are tested, keep them:** palm 13.5 m wide and 6 m thick (`palm`), from about y = 8 to y = 23; middle fingers reach 42 m; thumb on the east side, its tip 11 m from the wrist's axis at y = 26; clear gaps of sky between all fingers (see `bearer()` in `src/blockout/lower.ts` and `shots/blockout/street.jpg`). Real anatomy, simplified into big planes: wrist with tendons, heel of the hand, thumb muscle, three joints per finger with slight swelling, flat nails, deep creases in the palm. Fingers bent and uneven; the index finger is broken off above its first joint, the lost piece lies on the plaza to the south-east. **Not bamboo:** each finger tapers evenly from root to a rounded tip with a flat nail; joints are slight swellings with a crease on the palm side, never balls. Weathered, cracked in long lines, repaired by the people who live here: iron bands, timber scaffolds, ladders, two platforms with huts at the wrist and between the fingers, strings of lanterns, prayer ribbons. In the palm a pool of glowing green water that seeps along the fingers and drips (`SKT_light_green`, `SKT_drip`).
Sculpt it with `blender/lib/sculpt.py`; `blender/lib/examples/hand.py` is a first rough hand in the right proportions, take it over and make it yours (its creases are too weak, its nails sit wrongly, the palm is flat). Keep crisp plane changes. `kit.finish` with a long distance (10 m). It must read as a hand from every side, from 20 m and from 300 m. Own design, no known statue.

## 2. The old nave (`undercity.naveArches`, `arch`)
Rows of colossal pointed ribs (24 m high, 3.2 m piers, blocks of 1-2 m, `stone_ruin`) that once were a cathedral over the main street; most are broken. **The one at z = 142 is complete, narrower (piers 6.2 m from the centre line) and 19 m high: from the street it frames the hand.** Keep the space beside it free of houses (west z 133-152, east z 134-157: only low stalls, rubble, fallen drums) and the houses north of it low (east side: one storey at z 122-134, two at z 104-122), so that every finger and the thumb stay visible. Nothing may stand between the piers and the hand above 8 m. Fragments of vault, a hanging boss, column drums on the ground, one leaning wall with an empty rose window, 25 m high, behind the hand as a backdrop. 60-80 k triangles together.

## 3. The city
* **House kit for distance:** 10-12 stacked-house variants (900-1800 triangles), crooked, 1-5 storeys, sagging roofs, chimneys, lean-tos, stairs, pipes; painted materials; windows as small quads (`glass_window`, about 35 % lit, colours in Tint, 85 % amber).
* **Placement** (Python, saved as compact JSON or a binary): rows along the main street (7.6 m wide, clear, straight view to the hand), smaller lanes that meander, blocks that climb the sides of the basin and thin out, small squares, a canal or gap here and there. Not a grid, not random noise: a grown town with a clear main street. About 450-650 houses drawn as `InstancedMesh` per variant, chunked, with a far version for anything beyond 160 m. Whole city under 700 k triangles from above, much less at street level.
* **Ground:** the basin (`undercity.basin`) with mud, cobbles on street and plaza, rubble slopes at the rim where the old walls end, dark water in the lowest corner.
* **Lights for the view from above:** for every lit window and lantern group register `ctx.lights.add` sparingly (at most about 350, grouped, stronger on the main street: three times brighter than the alleys). In addition, a cheap layer of small soft glow sprites (one instanced draw call, additive, at least 1.5 pixels large at any distance, brightness clamped) at lamps and windows so the city glitters from 300 m. Vary brightness and flicker slightly.
* **Fallen spire** (`undercity.fallenSpire`): the top of a Caelhold tower, pale stone and teal slates, lying broken across roofs, with people living in it.
* Smoke columns (sockets `SKT_smoke_*`), about 12.

## Rules
* Palette lower world; everything a little darker and simpler with distance; detail only where a review camera comes close.
* Colliders: hand plinth and wrist, arches, houses along the main street (boxes), ground surface (`groundHeight` as in `src/blockout/lower.ts`, take it over).
* Order: hand rough in engine from three sides → city placement rough, seen from `s_down` and `down` → hand detail → arches → houses → lights and sprites → fallen spire → second pass.

## Check
`--shots s_down,down,s_up,up,s_alley,street --only undercity,atmosphere,islands` (add `--blockout upper` until the islands exist). From above: can you point at the main street and the hand in a thumbnail? From below: does the hand touch your heart a little?

## Notes from the lead (added while you work)
* 18:12: the hand in `s_up` and the glowing street net in `s_down` are excellent. In `s_down` the city is still faint: stronger light pools at the squares, a few roofs with lit edges, the hand readable as a hand.
