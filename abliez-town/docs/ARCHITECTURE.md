# Architecture and working rules

Offline accumulation renderer in Three.js r188 / WebGL2. Everything is generated in code. Read `CITY_BIBLE.md` first, then `src/core/*` (short, commented).

## Folders
| Folder | Owner | Exports |
|---|---|---|
| `src/core` | director | types, canon numbers, rng, GeoBuilder kit, GLSL contract, City container |
| `src/renderer` | agent 1 | `createRenderer(gl, look)`; `video.ts` for export |
| `src/layout` | agent 2 | `shots.ts` (cameras), `plan.ts` (lots, routes), default module (blockout) |
| `src/arch-high` | agent 3 | default module: Wall, Crown, Spindle, city fabric |
| `src/arch-low` | agent 4 | default module: Drop, Tether, Lowtide |
| `src/materials` | agent 5 | `createMaterials(gl)`; `signs.ts` |
| `src/lighting` | agent 6 | `createLook()`, default module (key, fill lights) |
| `src/life` | agent 7 | default module: props, vehicles, people, whale |
| `src/atmos` | agent 8 | default module: rain, water, steam; `sound.ts` |
| `src/app` | director | page, lab |

**Write only inside your own folder.** If a shared file needs a change, say exactly what in your final report. Do not `git commit`, `npm install`, or start servers. Other agents are working at the same time.

## Hard rules
1. Pure function of film time `t` (seconds, 0-30) and fixed seeds. No `Math.random`, `Date`, `performance.now` for content. `onUpdate(fn)` must give the same result for the same `t` whatever was called before: it is called out of order, up to 256 times per frame.
2. Metres, Y up, -Z north (toward the Wall). Take positions from `core/canon.ts` and `layout/plan.ts`.
3. Geometry comes from `GeoBuilder`. Use `ctx.add(builder.build(ctx.materials,'name'), {shots:[..]})`. Chunk by place so frustum culling works. Repeated things: `buildInstanced`.
4. Only build what the requested shots need: `ctx.shots`. Tag everything with `shots`.
5. Budget per shot, everything together: about 2.5 M triangles, 1500 draws. Your module's share is in your brief. We render on a CPU rasteriser: 2 M triangles cost 0.5 s per pass per view, and there are 3 to 4 views.
6. `await ctx.yield()` in long loops. A module should build in under 8 s.
7. Every glowing thing that should light its surroundings also registers a `CityLight` with matching colour and the same `flicker` seed.

## Units of light
Linear, scene-referred. 1.0 = a white card under the key light. Moon irradiance about 0.2. Street lamp: power 30-80 at 4 m. Lit sign faces 2-8, neon tube cores 8-25, room interiors 0.3-3, far windows 0.5-4. `CityLight.power` is radiant intensity: irradiance = color * power / d^2.

## G-buffer (see `core/glsl.ts`)
`gAlbedo` rgb linear albedo, a perceptual roughness. `gNormal` xyz world normal, a metalness (negative = translucency). `gEmissive` rgb radiance, a planar-mirror mask (only for surfaces lying on the shot's `reflectY` plane: the wet street film or canal water). Depth in a 32-bit depth texture. One material per bucket; vertex deformation goes in a `DEFORM` macro/function and the material's `userData.depth` holds a depth-only twin with the same deformation.

### Buckets and `aAux`
| Bucket | uv | aAux | aMat |
|---|---|---|---|
| surface | metres | none | x MAT id, y flags, z grime, w AO |
| facade | metres on the wall, v = 0 at its foot | bay width, floor height, seed, share lit | x wall MAT, y window style 0-15 |
| window | metres from bottom-left | width, height, seed, brightness 0-1 | x room depth x10, y room type |
| sign | atlas uv | radiance, flicker seed, kind, spare | |
| tube | metres | radiance, flicker seed, spare | |
| foliage | 0-1 on the leaf | bend phase, stiffness, seed, spare | |
| cloth | 0-1 on the sheet | wind phase, amplitude, seed, pinned edge | x MAT fabric or tarp |
| street | metres | film thickness 0-1, spare | x MAT asphalt/tile/etc |
| water | metres | none | |

**Facade window styles:** 0 punched flats; 1 ribbon office; 2 curtain wall, black glass (Crown); 3 tall slots in stone (Crown); 4 bricked and patched tenement with some panels; 5 loading/industrial with few lights; 6 balcony-door flats; 7 portholes (hulls); 8 Wall homes, tiny; 9 blank service wall with rare vents; 10-15 free, agent 5 documents them.

Wear (`aTint.a`) is 1 on chamfers: materials brighten or rust there.

## Render tool
```
node tools/render.mjs --shot 2 --t 8.5 --w 960 --passes 16 --out out/me/x.png
```
Options are listed at the top of `tools/render.mjs`. Use `--modules a,b` for only your work, `--cam` for a free camera, `--crop x,y,w,h` for full-resolution detail, `--jobs file.json` for several images from one page load, `--renderer baseline` for the quick viewer.
**4 CPU cores are shared by everyone.** Renders queue. While iterating stay at 960 px or smaller and 4-8 passes, batch images with `--jobs`, one render command at a time. Then open the PNG and look at it critically. Never report something as done that you have not looked at.
`npx tsc --noEmit` must be clean for your folder.
