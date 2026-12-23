# bridge (agent 1b): log
Files: `blender/castles/bridge_lib.py` (helpers, deck height `deck(s)`, `place()`), `bridge.py` (gate bridge), `bridge_stones.py`, `court*.py`, `src/modules/castles/bridge.ts`. Pictures: `shots/tmp/bridge/`.
* DONE v1: bridge (89k tris) and floating stones in the engine. Rebuild: `/opt/kingdom/venv/bin/python blender/castles/bridge.py`, then `.../bridge_stones.py`. Next: courtyard ground (`court_ground.py`), terrace + stairs (`court_terrace.py`), wall stair + life (`court_life.py`).
* DONE v1: `court_ground.py` (paving, emblem disc, fountain, water), `court_terrace.py` (arcade, balustrade, great stair, terrace floor, upper flight), both in the engine. Next: open the rail in front of the s_court camera, cut triangles, then `court_life.py` (wall stair, lean-to, spout, benches, cart, firewood).
* DONE v1: `court_life.py` (wall stair, lean-to, spout, benches, planters, cart) in the engine. Next: look, fix, cut triangles.
* second pass done: pierced parapet, wall-stair windows, low seat in front of s_court. Checking: dark slots in the bay seen from s_down, gap from walking height.
* v3: fountain copings, bigger quatrefoils, garden culled beyond 130 m. Rebuild all: `for f in bridge bridge_stones court_ground court_terrace court_life; do /opt/kingdom/venv/bin/python blender/castles/$f.py; done`
* sockets for ivy roots and plants on the bridge added. State: complete; open points are in the report (triangles over the brief, drifting stones plain up close).
* REVIEW ROUND 1 (after `reviews/sample_round1.md`), all in the engine:
  - new `broken.py`: broken stones, chipped copings and post caps cut from a distance field (`Broken.tear / crack / carve`, `coping()`, `cap()`); test sheet `castles/dev/broken.glb`.
  - `bridge_stones.py`: 6 torn shapes (A..F, 170-390 tris), 23 copies instead of 37, close to the break. `bridge.py`: torn gap walls, carved and chipped copings where visitors come close (`NEAR`), post caps, end posts.
  - `bridge_lib.py`: every flagstone gets ONE painted stone that lies the way the stone lies (`pick_cell`, `turned`), painted cracks on one stone in six; `cull()` removes faces nobody can see (they still darken the joints through `kit.finish(occluders=...)`).
  - `court_life.py`: wall stair with string course, two niches, carved roundel, lamp beside the arch, worn steps. Lamp sockets radius 6, intensity 1.0.
  - double faces repaired, all `.blend` sources saved. Triangles: bridge 80 k, courtyard with terrace 139 k.
  - Rebuild: `for f in bridge bridge_stones court_ground court_terrace court_life; do /opt/kingdom/venv/bin/python blender/castles/$f.py; done` (15 s each), then `tools/flora/build_all.sh` (ivy and plants stand on these stones).
  - state: complete, looked at in s_court, s_bridge, s_hero, s_down and around the gap; pictures `shots/tmp/bridge/r1/` (before/, f3/).
* REVIEW ROUND 2 (after `reviews/sample_round2.md`), all in the engine. Rebuild: the same five scripts as above, 15 s each; then the plants (`tools/flora/build_all.sh quick`), because paving, bay and copings changed.
  - `broken.py`: `carved()` = coping with drip, fat roll, groove and low ridge (knocked-off corner, chips, crack, torn end). Used near the visitor on the bridge and on the terrace seat.
  - `bridge.py`: `breach()` replaces the broken post and copings of the east bay at pier 3 (the "boulder"): courses that step down to the footing, four fallen stones, all lower than the coping. Straight copings beside s_bridge 0.98 to 1.28 m, three tones (`COPE`).
  - `bridge.py`: `pier()` = solid heart (rock_cliff loft) to the tip, stepped courses, 9 missing stones per pier; `PH` = course heights, `TIP` = lowest point (bridge_stones.py hangs its crumbs there). `archivolt()` = roll and hood without joints on the east arches, wedge stones between; the west side has plain wedge stones only (triangles).
  - `court_lib.py`: `lawn()` reads the height of the turf from `.build/islands/hero.glb`; `path(sunk=True)` lets slabs into it (about 2 cm proud), `earth()` = soil and moss in the joints, `SLAB` = four tones in groups, `gone` = share of missing slabs (turf there). Run court_ground.py again when the island top changes.
  - `court_ground.py`: `inlay()` = flat gold crown over half a sun, turned towards the s_court camera. It is merged after `cull()`: before, the cull took away the stones under it.
  - `court_terrace.py`: seat with carved copings; no moss from the general pass there.
  - Triangles: bridge and courtyard just under 80 k and 140 k. Pictures: `shots/tmp/bridge/r2/` (before/).
* REVIEW ROUND 3 (after `reviews/sample_round3.md`), all in the engine. Rebuild: the same five scripts, then the plants (`tools/flora/build_all.sh quick`): walls and paving changed.
  - new `masonry.py`: `mass()` = one dressed stone with worn edges, own tone, calm paint turned 0/90/180/270 degrees (`calm()`); breaks are chiselled planes (`fracture()`). `courses()` = two courses and coping slabs along two plan lines with gaps; `post()` = pedestal; `fallen()`; `hearts()` puts the mortar in AFTER `cull()`. Test sheet `castles/dev/masonry.glb`.
  - `bridge.py`: `southwall()` = both parapets from the gap to the island end (1.5 m gap and three fallen blocks beside s_bridge), bays 2 and 3 and all pedestals in the same masonry. `breach()` and `baycoping()` are gone. `dusk()` = violet fall on the lower piers, moss clumps on them.
  - joints: a strip of earth 8 to 12 mm below the slabs (bridge deck, `earth()`, `ground()`), `stone(soft=...)` darkens the last 5 cm of a slab, `worn()` = one slab in four lost a corner. `brushed()` = calm gold for the crown.
  - `bridge.ts`: drifting stones cast no shadow, the garden is hidden from the bridge (draw calls).
  - `court_terrace.py`: `seat()` = one heavy `mass()` slab each instead of the grooved copings. Emblem: dark joints. Triangles: bridge 79 k, courtyard with terrace 138 k; s_bridge 333 draw calls. Pictures `shots/tmp/bridge/r3/` (before/, e/ and g/ final).
  - mortar also between the copings (`courses()`, third row of the heart): without it the joints were open to the background.
