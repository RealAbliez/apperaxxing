# vfx (7): log
Code `src/modules/vfx/`: `common.ts` (atlas cells, depth, instanced rows), `glow.ts`, `puffs.ts`, `bits.ts` (drips, rings, bubbles, sparks, motes, fireflies), `leaves.ts`, `birds.ts`, `ground.ts` (what lies below a point), `index.ts` (where everything starts).
Rebuild atlas: `/opt/kingdom/venv/bin/python tools/vfx/paint_atlas.py && node tools/atmosphere/encode.mjs .build/vfx/atlas.png public/assets/vfx/atlas.ktx2 --mode uastc --linear --rdo 1.0`
Pictures: `.build/vfx/s.sh <name> <shots> "<at cameras>" [--t 24]` -> `shots/tmp/vfx/<name>/sheet.jpg`
## State
- all effects of the brief are in the engine (5 draw calls), tuned once for lamps, puffs, leaves, birds; fountain threads. Next: steam in s_alley, sparks, time comparison, on/off comparison, quality levels.
