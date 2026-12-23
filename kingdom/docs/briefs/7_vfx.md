# Agent 7: animation and effects

You make both worlds breathe. Everything is quiet, layered and slightly out of step: no two things move in sync, nothing shouts.
Own: `src/modules/vfx/`, `tools/vfx/`, `public/assets/vfx/`.

## Rules
* Every effect starts at a socket or at a reason in `layout.json`. Read sockets from `ctx.sockets` in `ready` (kinds in the contract, section 4.5).
* Everything is a function of `t` (`uTime`), so a screenshot at `--t 20` always looks the same. Phases come from the position.
* Painted, not photographic: puffs, sparks and glows are drawn with a small painted atlas (make it with the stroke painter in `tools/paint/engine.py`): 4-6 smoke dabs with bristle edges, a soft lamp halo made of strokes, a leaf, a spark, a drip, a splash ring.
* Instanced, few draw calls (one per material), sizes clamped, soft against geometry (fade by scene depth or by distance to the wall), fog through `kFog`. Counts scale with `ctx.quality.foliageDensity`; budget on High: under 25 draw calls, 60 k triangles, little overdraw.
* No real-time lights.

## Effects for the sample, in order of value
1. **Lamp glow.** At every `SKT_light_*`: a small hot core halo and a wide faint one, in the lamp's colour, flickering gently (two slow waves plus rare dips; candles more, tubes with a tiny buzz, green vats slow like breathing). Size grows slowly with distance, so lamps stay visible as warm dots from 300 m, brightness clamped so they never white out. Hidden behind walls (depth test with a small offset towards the camera).
2. **Steam and smoke** (`steam`, `smoke`): slow painted puffs that rise, widen, thin out and take the light of the lamps around them (`kVolume`) and of the sun above. Vents pulse at different rhythms.
3. **Drips** (`drip`): a stretched drop falls every 2-6 s, a splash ring where it lands. Bubbles in the green vats (`bubble`).
4. **Falling leaves** around the gate tree and along the bridge: 40-70 leaves drifting on a slow curl field, turning, a few sliding along the ground; some fall past the edge into the depth.
5. **Dust and light motes** in the sun shafts and in the gate passage; a few fireflies near the ferns in the alley.
6. **Sparks** (`spark`): short bursts every few seconds.
7. **Birds:** two flocks of 7-12 simple birds (two-bone wing flap in the vertex shader) circling the towers at different heights, and a pair crossing below the bridge. Small dark strokes, never close to the camera.
8. **Mist** where the waterfall breaks up (`mist`), if agent 2 has not covered it.
9. Laundry, banners and pennants already sway through `kWind`; check that they look alive and tell the lead what to tune.

## Check
`s_alley`, `s_up`, `s_bridge`, `s_hero` at `--t 20`, `21.3`, `24`, `33`: compare neighbours for sync. Turn your module off (`--hide vfx`) and on: the picture must get richer, not busier. In a blurred thumbnail the focal point of each view must still win.
