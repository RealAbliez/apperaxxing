# castle_corner (agent 1a): log

Owner of `blender/castles/` (not bridge*/court*), `src/modules/castles/corner.ts`, `public/assets/castles/` (not bridge*/court*).

## Plan
1. `blender/castles/parts.py` (shared parts kit) -> 2. ivy tower + gatehouse rough in engine -> 3. turret, walls -> 4. skyline -> 5. second passes.

## Agreements for neighbours
* Wall-walk level: y = 314 (14 m above the courtyard) on both curtain walls.
* West wall: the inner parapet is left open for the last 4 m next to the ivy tower, so the wall-walk stair (1b) arrives there. Tower door faces that spot.
* Passage floor x -24..-16, z 62.5..69.5 at y = 300 is in `gatehouse.glb`.

## State
* `blender/castles/towers.py`: class Tower (shaft, crown, roof, place). Ivy tower and gatehouse exist and are in the engine.
  Rebuild: `for f in corner_tower gatehouse; do /opt/kingdom/venv/bin/python blender/castles/$f.py; done` (3 s each). Shots: `shots/tmp/castles/go.sh <sheet> <width> <cols> <shot.mjs args>`; triangle audit `shots/tmp/castles/tri.py <script>`.
  Next: east turret, curtain walls, south front + skyline, then second passes.
* `turret.py`, `walls.py [east|west]` exist and are in the engine (turret, wall_east with culvert at x = 22, opening z -0.95..2.25, wall_west). Next: south front + skyline (`skyline.py`), then second passes.
* COMPLETE FIRST VERSION of everything in the engine: `skyline.py [hall|keep|east|west]` adds hall with portal and rose, terrace 2, all skyline towers, far curtain walls.
  Rebuild all: `P=/opt/kingdom/venv/bin/python; for f in corner_tower gatehouse turret walls "skyline.py hall" ...; do $P blender/castles/$f; done`. Next: qa.py, second passes on s_bridge, s_court, s_hero.
* Second pass done: vertex colour wash on walls (parts.wash), lit windows (parts.LIT), readable friezes and recess panels (parts.panel). Next: cut triangles (524k -> about 440k), inner banners, close-up checks.
* parts.finish replaces kit.finish (wall points under raised stones no longer smear dark shade). Next: trim triangles, last close-up checks, report.
* STATE AT REPORT: all brief items exist, 483,666 tris, 12.1 MB packed, tsc clean, console clean. .blend sources saved next to the scripts.
  Rebuild (each a few seconds): `P=/opt/kingdom/venv/bin/python; cd blender/castles; $P corner_tower.py; $P gatehouse.py; $P turret.py; $P walls.py; $P skyline.py` (walls: east|west, skyline: hall|keep|east|west singly).
  Next if continued: skyline is 195k of a 120k budget (hall 94k, crown tower 24k); treetops on keepE / east are code-shaped lumps; not checked: walking the colliders, black silhouette render.

## Round 1 of the critic loop
* Rebuild everything: `P=/opt/kingdom/venv/bin/python; cd blender/castles; for f in corner_tower gatehouse turret walls skyline; do $P $f.py; done` (15 s), afterwards agent 3's `tools/flora/build_all.sh`.
* parts.wash: broad calm washes, warmer darker foot, single rain runs (`runs`, hand `f.cols` to skin), `inner` = warm bounce at the foot of courtyard walls, violet above, `tone` per wall. Tints are cut at 1 by the packer: only darken.
* parts.lampglass + LIT: yellow panes of the painted sun are `glass_window` cells (they glow), plus a SKT_light_window socket in front of every lit window.
* walls.py: `gallery` (slate roof over the wall-walk), `bay` (balcony with canopy, door and banner). parts.relief: heraldic shield (ivy tower, courtyard side).
* skyline.py: AIR = cooler, greyer ivory for everything behind the gate; P.FAR = fewer bevel rings; leaf blobs gone, SKT_plant_tree_01.. on keepE and east (extras height).
* kit.sweep turns end caps inwards (lead informed); parts.py closes them itself.
* STATE AT REPORT (round 1): nine models 429,324 tris, about 11.1 MB. skyline.py `air()` = distance colour by the way a point faces the sun (stronger in full sun). Sheet: shots/tmp/castles/before_after.jpg. tsc and console clean.
  Next if continued: qa still lists "flicker" (0.1 to 0.2 %, buttress weatherings at z about 5.1) and 296 slivers in the skyline; the south windows of the gate could use lampglass too. Old script versions: .build/castles/bak/ (may be deleted).

## Round 2 of the critic loop (new s_hero)
* Rebuild as before: `P=/opt/kingdom/venv/bin/python; cd blender/castles; for f in corner_tower gatehouse turret walls skyline; do $P $f.py; done`. Old script versions: .build/castles/bak3/.
* parts.skin(hide=.40): wall points under frames take the shade of the open wall next to them (they caused the dark smudges). Far models: AOLOW floor for occlusion, wash without rain runs, never below LEAST on faces that can see the sun.
* ruin.py: the broken east tower as a torn shell. SKT_plant_tree_01 moved inside at (-2.7, 1.0): agent 3 must run tools/flora/trees.py + blender/flora/small_trees.py, the old tree stands too high now.
* parts.tallglass (panels amber / teal), stepped_buttress, band_course, band kind 'broad', wash zones = value steps on courtyard walls.
* parts.sunside: large light / half-tone / shade colour by the way a face looks at the sun, on every finished part (P.NEAR for the gate corner, stronger defaults for the skyline). Replaces skyline AIR.
* parts.RELIEF = 0.76: fewer raised stones. Total of the nine models: 428,439. No triangles without area left (parts._build turns pinched quads into triangles).
* Crown tower: tower(ring=(start, gallery, count)) = tall corbels with arches, thick gold moulding. Shield on the ivy tower: dark teal, gold rim, own light socket SKT_light_window_90.
* STATE AT REPORT (round 2): nine models 428,439 tris, 11.96 MB, no slivers, tsc and console clean. Before/after: shots/tmp/castles/r3/final_ba.jpg. After a rebuild: lead's tools/bake_world.py upper, agent 3's tools/flora/build_all.sh.
  Next if continued: medallions in the hall windows are plain shapes from closer than about 40 m; ruin is narrow seen from the east; flicker finds left (hall 13.6 m2, others below 7 m2, 0.00 to 0.11 % of samples).

## Round 3 of the critic loop
* Rebuild: `.build/castles/all4.sh [corner_tower gatehouse turret walls skyline]` (= the five scripts in blender/castles, prints triangles). Old script versions: .build/castles/bak4/. Afterwards agent 3's `tools/flora/build_all.sh quick`.
* parts.tallglass: one picture behind a whole tall window (amber fan, teal head with pale strokes, colours in `GL`); window(lit=False) = dark teal with a slanting reflection. Hall: windows 0 and 3 are unlit. Two crossbars, 25 cm mullion.
* parts.patches: breaks up even masonry (blocks 1.6x larger in patches, about 40 % calm dressed stone); returns the rectangles for stones(avoid=...). Used by walls, gatehouse, Tower.big (corner tower, turret). RELIEF = 0.55 pays for it.
* parts.gable: FAR coping in long pieces, `bud` = size of the few chunky crockets. towers 'broad' band is 1.25 m high in the skyline.
* walls.py: plinth to ZP = 3.15 m (all walls), Wall.quoins (big stones round a slit), Wall.mend (closed breach), Wall.turret (stair turret, west wall L - 5.8), Wall.pennant. South wall, local x: buttresses 6.6 14.4 22.6 cv+7; arches 3.6 9.1 12 | cv+10 cv+13; banners cv-4.5 cv+4.35; mended patch cv+15.2..18.9. SKT_ivy_stop on banners and buttress fronts.
* Camera tools: .build/castles/ray.py (pixel to surface), proj.py (point to pixel).
* STATE AT REPORT (round 3): nine models about 427,000 tris, tsc and console clean. Before/after: shots/tmp/castles/r4/before_after.jpg. Finished; open: wall_west was rebuilt after the last ivy run (stair turret door), hidden double faces inside the hall gable (15 m2, not visible).
