# Agent 4a: Tallow Row, the sample alley

You build forty-five metres of crooked, glowing, lived-in alley. It is poor, clever, warm and beautiful. It must feel as if somebody closed a shutter one second before you came around the corner.
Own: `blender/undercity/` (except files starting with `land`), `src/modules/undercity/alley.ts`, `public/assets/undercity/` (except `land*`). Agent 4b builds the giant hand, the old nave and the city around you.

## Pictures you are building for
1. **`s_alley`** at (33.3, 1.7, 177), looking north: a narrow canyon of leaning houses. Left foreground a giant half-buried stone face whose mouth is somebody's front door, warm light behind its teeth. Right foreground a market stall with a patched awning. Middle: a broken old-kingdom arch, twice as big as anything people build today, spanning the alley, with a rope bridge and laundry slung between its stumps. **Focal point: the neon-green alchemy shop at the bend behind the arch**, steam curling through its light. Beyond it haze and a hint of a sun shaft.
2. **`s_up`** at (35.4, 1.5, 141), looking up to the north-west: roof edges, pipes and laundry as a dark frame around a hazy teal gap with the island far above. West side is low here (roofs below about 6 m), so the view opens.
3. The same alley walked in the other direction must be finished too. No stage-set backs within 12 m of the path.

## Plan (three.js x, z; alley centre line in `undercity.alley.points`, 4 m wide)
West side, south to north:
* **W1** z 179-172: candle-maker's house, 3 storeys, timber and rust, awning, racks of hanging candles.
* **W2** z 171-163: **the Face.** Old-kingdom statue head (`bone_plaster`, 6.5-7 m high), sunk to the chin and tilted back about 12 degrees, calm, eyes closed, one cheek broken away, nose worn. The open mouth is a door with a crooked lamp and two steps; a shack sits on its brow like a hat, a stove pipe comes out behind the ear, plants in tins on the lower lip. Sculpt it from an implicit surface or layered forms with a voxel remesh. Your own face: not from any film, game or real monument.
* **W3** z 162-153: four storeys, each overhanging the last by 0.4-0.8 m, propped by raking beams, a cantilevered box window, a ladder.
* west pier of the **arch** (z about 150, 13 m to the crown if it were whole, `stone_ruin` blocks of 1-2 m, `voussoirs`): one half springs far over the alley, the other is a stump; ribs stick out; shacks lean on it.
* **W4** z 147-138: one storey plus a stair (22 steps, along the wall) up to a platform and the **rope bridge** (y about 6.5) that crosses to the east side.
* **W5** z 137-127: low sheds, water tanks, pipes with a drip.
East side:
* **E1** z 179-172: three storeys, plaster and patches, shutters, a pulley with a basket.
* **E2** z 171-164: **market stall** pushing 1 m into the alley: posts, patched awning (`cloth_patch`, colours in Tint), a counter with sloped crates of odd vegetables, dried fish, jars with small glowing things, scales, baskets, sacks; behind it a shop with a wide amber window.
* **E3** z 163-154: four storeys leaning over the alley (about 5 degrees), rusted sheets, a magenta sign (tube shaped like a moth or a cup) and a stack of pipes.
* east pier of the arch.
* **E4** z 147-137: **the alchemy shop.** Its front turns to face you across the bend. Big round window with thick bars, behind it green vats and glass columns; a copper still on a balcony, coiled pipes, a leaning brick chimney, rows of coloured bottles, a glowing green tube sign (bottle), barrels with green drips, a steam vent.
* **E5** z 136-126: tanks and a workshop front; the alley opens towards the Drizzle.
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
`--shots s_alley,s_up --only undercity,atmosphere` and with neighbours; also `--at "31.6,1.7,131,36.4,3.4,152,64"` (looking back) and a view from a roof. Blurred thumbnail: does the green shop win? Is there one dark, quiet area on each side?
