# Agent 4a: Tallow Row, the sample alley

You build forty-five metres of crooked, glowing, lived-in alley. It is poor, clever, warm and beautiful. It must feel as if somebody closed a shutter one second before you came around the corner.
Own: `blender/undercity/` (except files starting with `land`), `src/modules/undercity/alley.ts`, `public/assets/undercity/` (except `land*`). Agent 4b builds the giant hand, the old nave and the city around you.

## Pictures you are building for
The plan is tested in grey boxes: see `shots/tmp/alley/s_alley.png`, `s_up.png`, `back.png` and `tallowRow()` in `src/blockout/lower.ts` (every plot with its numbers). Keep that composition.
1. **`s_alley`** (camera at (34.9, 1.7, 185.8), looking north): a narrow canyon of leaning houses. Left foreground a giant half-buried **stone face** whose mouth is somebody's front door, warm light behind its teeth. Right foreground a **market stall** with a patched awning in front of an amber shop window. Middle: the canyon narrows, laundry and a rope bridge overhead, a broken old-kingdom arch twice as big as anything people build today. **Focal point: the neon-green alchemy shop that closes the view straight ahead behind the arch**, steam curling through its light. A giant chain hangs in the strip of teal haze above.
2. **`s_up`** (camera at (30.6, 1.55, 145.6), at the turn, looking up to the north-west): roof edges, a stub of the arch, a rope and pipes as a dark frame; beyond them the hand of the Bearer, two giant chains, and the island in the bright hole in the clouds. The houses on the north-west side are low here (roofs below about 5 m), so the view opens.
3. **Back view** (`--at "27.4,1.7,134,33,3.6,150,64"`): the alley seen from its other end, with the arch and the shop's side. Must be finished too. No stage-set backs within 12 m of the path.

## Plan (three.js x, z; centre line in `undercity.alley.points`, 4 m wide)
The alley runs straight north from z = 189 to z = 152, passes under the arch at z = 151.4, meets the alchemy shop and turns left (north-west) towards the Drizzle. "Set back" is measured from the edge of the 4 m path.
West side, south to north:
* **W0** z 192-183: two quiet storeys, set back 1 m: dark frame at the picture's edge.
* **W1** z 180.5-172.5: **the Face.** Old-kingdom statue head (`bone_plaster`, about 7 m high), centre 4.7 m from the centre line, sunk to the chin, tilted back about 12 degrees and **turned about 35 degrees towards the south, so the camera sees a three-quarter view**: calm, eyes closed, one cheek broken away, nose worn. The open mouth is a door with a crooked lamp and two steps; a shack sits on its brow like a hat, a stove pipe comes out behind the ear, plants in tins on the lower lip. Sculpt it with `blender/lib/sculpt.py` (see `examples/hand.py`): big planes first, then lids, nostrils, lips, one long crack. Your own face: not from any film, game or real monument.
* **W2** z 171.6-163.4: candle-maker's house, 3 storeys, timber, racks of hanging candles, awning.
* **W3** z 162.6-154: four storeys, each overhanging the last by 0.4-0.8 m, propped by raking beams, a cantilevered box window, a ladder.
* west pier of the **arch** (z = 151.4, 13 m to the crown if it were whole, `stone_ruin` blocks of 1-2 m, `voussoirs`): this half springs far over the alley; the east one is a stump. Ribs stick out; shacks lean on it; a **rope bridge** (y about 6.5) and laundry hang between the stumps.
* **W4** z 148.6-142.4: one storey, set back 0.5 m, with an outside stair (22 steps) to a platform and the rope bridge.
* **W5, W6** z 141-124: low sheds, water tanks, pipes with a drip, set back 0.8-1 m.
East side:
* **E0** z 192-183: two storeys, set back 1 m, dark.
* **E1** z 181.4-172.8, set back 2.2 m: **market stall** in front, 2.6 m from the centre line: posts, patched awning (`cloth_patch`, colours in Tint), a counter with sloped crates of odd vegetables, dried fish, jars with small glowing things, scales, baskets, sacks. Behind it a shop with a wide amber window.
* **E2** z 171.6-163.8: three storeys, plaster and patches, shutters, a pulley with a basket.
* **E3** z 163-154.8: four storeys leaning over the alley (about 5 degrees), rusted sheets, a magenta sign (tube shaped like a moth or a cup) and a stack of pipes.
* east pier of the arch.
* **E4: the alchemy shop**, centre (36.4, 143.6), front facing south and turned about 17 degrees towards the west, 8 m wide, two storeys, chimney to 13 m: it closes the view. Big round window (2.7 m) with thick bars, behind it green vats and glass columns; a copper still on a balcony, coiled pipes, a leaning brick chimney, rows of coloured bottles, a glowing green tube sign (bottle), barrels with green drips, a steam vent.
* **E5, E6** z 138.5-122: tanks and a workshop front, set back 0.9 m; the alley opens towards the Drizzle.
Heights vary between 5 and 13 m; the skyline must not be a straight edge.

## Kit first (`blender/undercity/parts.py`)
Storey box from splayed frames (trapezoids, never boxes): corner posts, sagging beams, wall skins from single planks, rust sheets with overlapping edges and rivets, plaster with exposed laths, patched holes; crooked doors (2.05 x 0.95) and windows with muntins (`glass_window`, Tint = light colour, about half of them lit), shutters, sills with tins of plants; roofs of real scrap shingles, sheets and planks, sagging ridge, gutters; props, brackets, balconies, ladders, stairs, pipes with flanges and valves, tanks, chimneys, awnings, rope and plank bridges, laundry (cloth with sway weights), lanterns (3 types), picture signs (`sign_atlas`), bottles, jars, crates, barrels, buckets, baskets, brooms, sacks, tins, a birdcage, wind vanes. 200-1200 triangles per prop.
Then **assemble by hand**, not by random scatter: each house has an owner and a trade; its clutter tells which.

## Light
Sockets `SKT_light_*` with radius and intensity: amber 70 %, green around E4 (2-3 lights), one magenta at E3, one violet in a side gap. Groups of light with 6-10 m of real darkness between them. Every light has a lamp, a window or a vat you can see. `glow` material for bulbs, tubes and liquids; keep the glowing shapes small.

## Ground
`cobble_wet`, laid in shallow waves, sunk in the middle to a gutter with a trickle, puddles (own small shader in your module: dark mirror with soft vertical streaks of the lamp colours from `kVolume`, ragged painted edges), planks over the gutter, straw, a few old-kingdom paving slabs (2 m) between the cobbles. Ground continues 2 m under every wall and 6 m beyond both ends.

## Rules
* Style guide section 4, "The Lees": top-heavy, leaning, trapezoids, three layers of clutter (structure, services, life). 60 % calm: big plain wall areas in shade between the dense spots.
* 250-320 k triangles for the whole alley, split into GLBs of 10-15 m. Repeated props instanced or merged.
* Colours stay in the palette: walls are dark and cool, warmth comes from light.
* Paint.A = grime: high at the foot of walls, under drips and eaves.
* Colliders for houses, stall, stairs (ramps), bridge, arch, props bigger than a bucket. Sockets: `steam`, `smoke`, `drip`, `spark`, `bubble`, `sound`, `plant` (6-10 places for ferns and fungi).
* Order: rough volumes in engine from both cameras → light plan → arch, Face, alchemy shop → houses → stall and props → ground → second pass on the weakest third.

## Check
`--shots s_alley,s_up --only undercity,atmosphere` and with neighbours; also the back view and a view from a roof. Blurred thumbnail: does the green shop win? Is there one dark, quiet area on each side?

## Notes from the lead (added while you work)
* 18:12: the stone face, the stall and the lit windows are excellent. The middle of `s_alley` is too dark and too empty: between the face and the far green light there is nothing to read. Add 3 or 4 warm lamps at different heights that light walls and ground, laundry across the alley at 5 to 7 m against the lighter sky, one lit doorway on the left behind the face, wet stones that reflect the lamps.
* 18:15, `s_up` at full size is a superb picture. Faults: (1) three thick cables end in mid-air (picture positions 440,645 / 610,915 / 110,240 of 1920x1080): every cable needs a real support at both ends (pole, wall hook, roof ridge) and must be thinner, 3 to 4 cm. (2) The two dark posts at the left are heavy bars across the picture: move them 1 m to the left or make them slimmer.
* 18:26: puddles, sacks, stall and lamps are excellent. In `s_alley` the houses in the middle melt into one dark mass: give them lighter details that catch the lamps (door frames, sign boards, pale washing, a balcony with a lantern) at 15 to 30 m from the camera.
* 18:57: lamps at the focal points raised by the lead (door of the face 1.5, stall 1.4, middle lamps about 1.0) and baked again: the picture is excellent now, keep this balance. Open: the lamp reflection in the puddles is a speckled orange patch. It should be a few long, soft vertical strokes that break into dashes at the edge. The arch does not show in `s_alley`: a covered footbridge or washing line with pale cloth across the alley, 15 to 25 m away and 5 to 7 m up, would give the middle a clear layer.
