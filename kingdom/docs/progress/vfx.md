# vfx (7): log
Code `src/modules/vfx/`: `common.ts` (atlas cells, depth, instanced rows), `glow.ts`, `puffs.ts`, `bits.ts` (drips, rings, bubbles, sparks, motes, fireflies), `leaves.ts`, `birds.ts`, `ground.ts` (what lies below a point), `index.ts` (where everything starts).
Rebuild atlas: `/opt/kingdom/venv/bin/python tools/vfx/paint_atlas.py && node tools/atmosphere/encode.mjs .build/vfx/atlas.png public/assets/vfx/atlas.ktx2 --mode uastc --linear --rdo 1.0`
Pictures: `.build/vfx/s.sh <name> <shots> "<at cameras>" [--t 24]` -> `shots/tmp/vfx/<name>/sheet.jpg`
## State
- every effect of the brief is in the engine: 5 draw calls (glow, puffs, bits, leaves, birds), about 3.5 k triangles; the start costs about 0.3 s (rays that find the ground).
- everything is a function of `uTime`; flock places and spark bursts are set so that something happens at t = 20.
- leaves have a smallest and largest size on screen; glows look at the depth copy themselves (no depth test).
## Next (after the critic)
- steam and haze colours when the light bake changes, leaf hues, a few more birds if wanted.
## Sample round 2 (cut off by a usage limit, finished by the lead)
- `birds.ts`: pale pair in warm grey with dark wing tips, flock of 8 round the Bearer's fingertips in the sunbeam (s_up).
- `bits.ts`: moths dark against the lamp and gold beside it, slow drips with two rings and thrown drops, fountain as short torn curtains (`curtain`).
- `index.ts`: town smoke is a soft warm breath (power 0.15, up to 9.5 m wide), not a bright tube; landing mist of the great fall is round and faint (as torn strokes it looked like a snowflake); `VEILS` between island and town.
- `puffs.ts`: clumps above 3 to 7 m thin out from their middle, or the straight borders of their cards show.
- `leaves.ts`: leaves in the undercity 0.30 as bright as above, or they read as stray yellow lights.
