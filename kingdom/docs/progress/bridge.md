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
