# Caelhold

A floating royal kingdom and the lantern-lit city in its shadow, as an explorable real-time 3D scene.
Three.js r188 (`WebGLRenderer`), TypeScript, Vite. Models are made in Blender by script, textures are painted by code, nothing is downloaded.

## Run it

```bash
npm install
npm run dev
```

Open the address it prints. Click the picture to look around with the mouse.

**State: steps 1 and 2 of 6 (layout, and one finished sample per world).** So far you can only fly around:

| Key | Does |
|---|---|
| W A S D + mouse | fly |
| Space / left Ctrl | up / down |
| left Shift | five times faster |
| 1 to 6 | jump to the six review cameras |

Add `?q=low`, `?q=medium` or `?q=high` to the address to change the quality level, and `?blockout=all` to see the grey-box layout of both worlds.
Add `?bench=1` to measure FPS and GPU time on your own computer at 1920 x 1080 (about 90 seconds; the results stay in your browser).
Walking with collision, the opening flight, sound and a settings menu come in step 5.

## Where things are

| Folder | What |
|---|---|
| `STYLE_GUIDE.md` | how everything has to look: palette, scale, shapes, painting rules, budgets |
| `docs/CONTRACT.md` | how the parts fit together: files, names, vertex data, sockets, commands |
| `docs/briefs/` | the task of each builder |
| `src/core/` | app, asset loading, quality levels, shared shader code |
| `src/modules/<area>/` | one module per area: paint, atmosphere, islands, castles, flora, undercity, vfx, player |
| `src/world/layout.json` | every position, size and camera. The single source of truth |
| `blender/<area>/` | Blender scripts and their `.blend` files |
| `tools/` | texture painter, light baker, plant growers, screenshot and packing tools |
| `public/assets/` | finished, compressed models and textures |
| `reviews/`, `shots/` | the art critic's reviews and the pictures they are based on |

## Pictures from the review cameras

```bash
npm run dev
```

```bash
node tools/shot.mjs --shots hero,bridge,courtyard,down,street,up --out shots/tmp/now --q high
```
