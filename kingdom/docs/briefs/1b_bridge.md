# Agent 1b: gate bridge, floating stones, courtyard ground

You build the way in: a bridge that has no right to still be standing, and the first ten steps inside the gate.
Own: `blender/castles/bridge*.py`, `blender/castles/court*.py`, `src/modules/castles/bridge.ts`, `public/assets/castles/bridge*`, `court*`. Agent 1a builds the gatehouse, towers and walls and writes `blender/castles/parts.py` (windows, lanterns, banners, merlons, corbels): import from it once it exists, do not edit it.

## 1. The gate bridge (`layout.bridges[0]`)
From (-20, 300, 69.5) to (-16, 299, 126.5): 57 m long, 6 m clear width, rises 1.6 m in the middle, four pointed spans, one gap of 2.6 m at 58 % of the length. 50-60 k triangles.
* **Structure:** fat ribbed arches (three ribs per span, `arch_order` style), spandrel walls of big blocks with a round opening above each pier, a carved string course under the deck, corbels carrying the parapet.
* **Piers do not reach the ground. They come apart in the air:** below the springing each pier narrows and breaks into separate stones that hang under it, each a little further apart, smaller and more tilted, until the last ones are single blocks 12-16 m below. This is the signature idea of the whole kingdom; make it graceful, not messy.
* **Deck:** worn flagstones (`paving_ivory`), a paler path in the middle, edges sunken and mossy (Paint.A), a few lifted slabs. Must feel hand-laid. No visible tiling.
* **Parapet:** 1.1 m high, 0.6 m thick, coping stones with uneven joints; at each pier a small bay with a stone post and a gold lantern (`SKT_light_amber`, 3 m high). Some copings missing. On the west side just before the gap 2.5 m of parapet has fallen: only the footing remains.
* **The gap:** two torn edges of separate stones, thicknesses visible, ribs broken in the air. Drifting between and below them 14-18 stones, from 0.4 to 1.8 m, that clearly once belonged to it. A few wedge stones keep the curve of the missing arch, so the eye completes it.
* Two tall banner poles at the gate end with `cloth_royal` banners.
* Sockets: `SKT_ivy_root` at both ends and at two piers, `SKT_plant_*` at parapet feet and cracks, `SKT_drip` under the arches.

## 2. Floating stones
4-5 stone models at the origin (`bridge_stones.glb`, 80-250 triangles each, broken faces rough, cut faces clean), placed by a JSON list or sockets and drawn as `InstancedMesh` with a slow bob and turn (6-14 s, all phases different, 5-25 cm). The bridge itself stays perfectly still. Update the matrices from `t` only. Shadows: they are small, a static shadow is fine.

## 3. Courtyard ground and life (view `s_court`)
The picture (`shots/tmp/lead4/courtc_1.png`): standing on the first terrace behind its balustrade, you look down into a cool violet courtyard; fountain in front on the right, a path leads to the gate, and through the arch the bridge glows in full sun. The whole ground is visible from here, so paving, lawn edges and small life must carry the picture.
From the threshold at y = 300 inwards, about 26 x 26 m around (-20, 50), softly ending in lawn (agent 2 and 3 do lawn and grass; the island top is at 299.9):
* Paving that fans out from the gate and becomes a 7 m path towards the great stair (`heroCastle.stairs[0]`, foot at (1, 41)) and a second, narrower one to the fountain (-21.5, 42). In front of the gate a circle in the paving with the emblem laid in darker and golden stones.
* **Stair to the wall-walk** along the inside of the west wall, from about (-44, 36) up to the ivy tower's door at 14 m, two flights, thick solid balustrade, a small arch under the landing with a wooden door.
* **Fountain** (`heroCastle.fountain`, (-21.5, 42)), radius 4.2, on a round paved place of 8.5 m radius; it is seen through the gate arch from the bridge: eight-sided basin, a stem of three carved bowls, gold crown on top, water surface for agent 2's water material (name the material `water`), wet moss.
* Against the wall between tower and gate: a gardener's lean-to with teal slates and timber posts, a wall spout with a stone trough, two stone benches, big planters with topiary sockets, a hand-cart with flower pots, stacked firewood. All chunky, rounded, a little crooked. 25-35 k triangles in all.
* The first terrace (`terraces[1]`, y = 7, south edge at z = 30): retaining wall with a blind arcade 5.4 m high, balustrade, floor (paving near the edge, lawn behind), and the **great stair**: 12 m wide, 35 steps, solid stepped cheeks with planters. It is the second focal point of the wide courtyard view. Then the **upper flight** (`stairs[1]`, 10 m wide, z 25 to 11, rises to y = 16) with a landing 15 m wide up to the hall's portal at z = 7. The second terrace itself, its wall and the portal are agent 1a's.

## Rules
* All positions from `src/world/layout.json`. Deck height function: write it once and share it (the player walks on it; the flora agent needs it: also export the deck as a clean collider).
* No plain boxes: every step, coping and slab is a `kit` solid with bevels and its own painted cell.
* Colliders for deck (with the hole at the gap), parapets, stairs (ramps), basin, benches.
* Order: bridge structure and broken piers rough in engine first (check `s_bridge`, `s_hero`, `s_down`), then detail, then courtyard, then stones.

## Check
`--shots s_bridge,s_hero,s_down,s_court,bridge,courtyard --blockout upper`; from below: `--at "-46,284,120,-18,298,98,60"`. Then ask: would I dare to walk over it?

## Notes from the lead (added while you work)
* 12:43, first test arch: arch, wall and corbels look very good. The loose blocks showed painted joints as if they were made of several stones. The kit now has `single=True` (contract, "Loose stones"); check that your own `chunk()` and `solid()` do the same.
* 18:12: bridge deck, parapets and lanterns are excellent. `s_court` is blocked: a ball on a pillar stands exactly in the middle of the picture and hides the gate, and the ball is a coarse polyhedron. Open the rail there (a break, or steps going down), keep the lower half of the picture free, put something beautiful to the left or right edge only (urn with flowers, part of an arch). Balls need at least 20 segments.
