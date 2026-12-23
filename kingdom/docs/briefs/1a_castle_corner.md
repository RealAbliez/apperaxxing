# Agent 1a: gate corner, south front and skyline

You build the face of Caelhold: the first thing anyone sees. It has to look proud, old, a little crooked and expensive.
Own: `blender/castles/` (except files starting with `bridge` or `court`), `src/modules/castles/corner.ts`, `public/assets/castles/` (except `bridge*`, `court*`). Agent 1b builds the bridge and the courtyard ground next to you and will import your parts kit, so write the kit first and keep its function names stable.

## The two pictures you are building for
1. **`s_bridge`**, eye height on the bridge: a tall pale gatehouse with a deep pointed arch, evening light glowing through the passage from the courtyard behind. Gold and stained glass catch the sun. On the left a fat tower rises over your head and its crown flares out on heavy corbels; on the right a thin turret leans the other way. Behind them spires step up to one tall open stone crown.
2. **`s_hero`**, from the air, south-west: a clear, irregular silhouette against the sky. West faces are in full sun, south faces in half-tone, so depth and overhang matter: every ledge throws a shadow.

3. **`s_court`**, from the terrace inside, looking back at the gate: the courtyard faces of tower, gatehouse, turret and both walls, all in violet shade, with the sunlit bridge glowing through the arch. These inner faces fill the picture: windows with warm light behind them, a wall-walk stair door, a gold sun disc, brackets with lanterns, a balcony, ivy sockets.

Sun comes from `layout.sun.toSun` (west-south-west, 18 degrees). Design with it.

## 1. Parts kit first: `blender/castles/parts.py`
Parametric functions that add to a `kit.Part`, each with a `detail` level (2 = hero, 1 = seen from 60 m and more, 0 = skyline) and a `seed`:
* `tower(p, at, r, h, roof, top, lean, detail, seed, ...)`: base 1.36 r curving in to r at about 0.3 h, slight pinch at 0.6 h, then the crown flares to 1.28 r. Shaft from `Part.field` on a curved surface (raised blocks concentrated at the foot, around openings and under the crown; calm in between). Two or three string courses at irregular heights, one of them carved (`stone_frieze`), one thin gold. Stair windows: narrow pointed slots every 5.5 m that climb around the shaft. Crown: 14-18 chunky corbels with small pointed arches between them, a gallery, thick merlons (about 1.3 m wide, 1.7 m high) with little gabled caps, one of them broken.
* Roof tops as in `src/blockout/upper.ts` (`towerShape`), same proportions: `witch` (tall, concave, kicked-out eave, bent tip), `needle`, `helm` (stepped, eight-sided), `ogee` (onion), `crown` (eight flying stone ribs under a pinnacle, with a gold sun hanging inside), `garden` (open parapet with planting), `broken`. **Slates are real steps:** every 2-3 painted rows the roof steps out by 6-9 cm, edges uneven, a few slates missing or slipped. Gold gutter band at the eave, gold ribs on special roofs, two to four dormers with their own small roofs, a finial with the open-crown-and-sun emblem, a pennant.
* `window(p, ...)`: narrow slot; single lancet with stained glass; two-light window with tracery and a small quatrefoil; round rose window. All with deep reveals (0.4-0.7 m), a fat sill, a hood mould and voussoirs. Glass: `glass_stained`, UV 0..1 over each light, set 0.3 m back.
* `balcony`, `buttress`, `merlons`, `corbels`, `string_course`, `frieze`, `arch_order` (stepped pointed arch), `door`, `gable` (with chunky crockets and a finial), `banner` (rod with gold ends, cloth in `cloth_royal` with 6 x 14 cells or more so it can sway; sway weight in Paint.A), `lantern_bracket` (gold cage, amber `glow` core, `SKT_light_amber`), `gargoyle spout` (a simple bird-like form, your own design).

## 2. The gate corner, detail 2 (positions in `heroCastle` in the layout; contract section 6)
* **Ivy tower** (-33, 62): 35-45 k triangles. One main balcony on its south-west side at about y = 324, one tall two-light window under it, a long royal banner (2.6 x 9 m) on the south face below the crown, stair door on the wall-walk side. Foot goes down to y = 286. Leave the lower south and east faces calm: ivy will cover them (`SKT_ivy_root` at the foot in two places, `SKT_ivy_stop` spheres at windows, balcony and banner).
* **Gatehouse** (-20, 66), 7 deep, about 30-40 k: three stepped arch orders, giant keystone with the emblem, carved frieze above it, a shallow gallery with three stained-glass lancets, steep gable with a small rose window, two slim pinnacle buttresses that lean in. In the passage: ribbed vault, half-raised portcullis (thick dark iron, gold tips), two open timber gates (`door_royal`, gold straps and studs), a lantern on each side. The passage is open: you must see through to the courtyard. Its paved floor (x -24 to -16, z 62.5 to 69.5, y = 300) is yours; the bridge deck starts at z = 69.5 and the courtyard paving at z = 62.5, both by agent 1b. The **north side** (courtyard side) is just as finished: arch, wall-walk door, two windows, a clock-like gold sun disc.
* **East turret** (-10, 66).
* **Curtain walls** both sides, 14 high, 3.4 thick, finished on both faces: battered foot, a buttress about every 8 m, blind pointed arcade on the outer face, arrow slits, string course, wall-walk with parapet and merlons (one bay with a missing merlon and a patch of newer stone), drains. East wall runs all the way to the south-east tower (47, 57) and has a low round **culvert arch at x = 22** (3.6 m wide, 2.4 m high, iron bars, wet moss) where a stream leaves the courtyard and becomes the gate waterfall. West wall runs to the west tower (-60, 8).

## 3. South front and skyline, detail 1 and 0
With the same kit: towers `se`, `west`, `chapel`, `keepW`, `keepE`, `crown`, `crownS`, `north`, the great hall with its **rose window facing south** (11 m across, stained glass, the calm focal point of every wide view), below it the **great portal** (`heroCastle.portal`: foot at (0, 316, 7), door 5 m wide, 8 m high, three stepped arches, a canopy gable, two statues of your own design or two banner poles; the great stair leads straight to it), hall roof, and the second terrace (`terraces[2]`, y = 16) with its retaining wall and floor. (The first terrace, y = 7, with arcade, floor and great stair is agent 1b's.) They stand 50-120 m behind the gate and complete the silhouette. At most 9 k triangles per tower, 120 k together. No blank boxes: at that distance the eye needs windows, bands, gold edges and roof steps, not stones.

## Rules
* Every wall field uses real painted blocks (`Part.field`), and the openings are cut by building around them (use `skip` and separate panels), never by z-fighting overlays.
* Paint.A (overgrowth) 0.3-0.9 at wall feet, on ledges, north sides and under drains; 0 on sunlit calm faces.
* Everything wobbles a little (`wobble`, `lean`), nothing is mirrored.
* Colliders: towers (8-sided prism), walls, passage sides, gates, wall-walk floor and parapets.
* Split into GLBs of at most about 40 m: `corner_tower`, `gatehouse`, `wall_east`, `wall_west`, `sky_keep`, `sky_towers`...
* Order: kit → gatehouse and ivy tower rough in engine (check both pictures) → detail → walls → skyline → second detail pass where the pictures are weakest. **Get a first complete version of the raw files `.build/castles/corner_tower.glb` and `gatehouse.glb` early**: the ivy grower needs them.

## Check
`--shots s_hero,s_bridge,s_court,hero,bridge` with `--blockout upper` while neighbours are missing; close-ups with `--view`. Flat black silhouette test. Then the honest question: is this a castle somebody would travel to see?

## Notes from the lead (added while you work)
* 18:12, first complete corner: silhouettes, gate, towers and banners are excellent in `s_bridge` and `s_hero`. Keep them.
* `s_hero`: the south wall and the ivy tower are one even cream value. Give the wall two or three calm tone steps (bays, water streaks under the ledges, warmer foot), so the tower stands in front of the wall instead of melting into it.
