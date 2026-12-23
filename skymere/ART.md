# Skymere: art direction and building guide

Skymere is a castle city on a plateau above a sea of clouds. A lake sits in the middle, a royal citadel stands on a crag
behind it, and floating islands hang around it. The look is **hand-painted, chunky, romantic high fantasy**: think of the
best stylised AAA games. Big readable silhouettes first, then rich layered detail, then warm light.

## What every building must do

1. **Silhouette first.** Recognisable as a black shape from 400 m. Vary heights, taper things, let roofs sweep and overhang, break symmetry on purpose somewhere. No plain boxes, no plain cylinders.
2. **Three scales of detail.** Big masses → medium parts (buttresses, bays, balconies, dormers, turrets, stairs, bridges, arcades) → small dressing (sills, corbels, straps, lanterns, ivy, crates, banners).
3. **Grounded.** It grows out of the ground: battered fieldstone foot, steps, planting, foundations running **down below y = 0** as far as the brief says, because the site is not flat.
4. **Layered walls.** Never a bare wall over about 6 m wide or 5 m high. Use recesses, pilasters, string courses, arcades, windows with hoods, timber framing, ivy.
5. **Light as decoration.** Windows glow at dusk. Lanterns by doors, along stairs and under eaves. Put lights where people would. They bake into real light on the walls, so they matter a lot. 15 to 90 per landmark.
6. **Exaggerate.** Slightly oversized doors, thick mouldings, fat corbels, steep roofs, bent ridges. Bevels catch light. Real proportions look thin here.
7. **Some motion.** At least one moving part or effect (`b.part`, `b.smoke`, `b.sparkle`, `b.fire`, `b.waterfall`), if it suits the building.
8. **No floating bits, no gaps, no z-fighting.** Overlap parts by 2 to 10 cm. Check from below, from behind and from above: the player can fly anywhere, so the back matters too.

Scale: people are 1.8 m. Doors 2.3 to 3 m (grand ones 4 to 7), storeys 3 to 4 m, parapets 1.1 m, steps 0.18 m, paths 2.5 m or wider.

## The file you write

```js
import { C } from '../kit/palette.js';
import { TAU, lerp, smooth, fbm3, v3, spline } from '../kit/math.js';
export const info = { name: 'Display name', blurb: 'One vivid sentence for the place card.', seed: 3 };   // variants: n if you make several
export function build(b, { variant = 0 } = {}) { ... }
```

Metres, **Y up, the front faces +Z**, the origin is on the ground in the middle of the site. Use only `b.r` for randomness (`b.r()`, `b.r.range(a,b)`, `b.r.int(a,b)`, `b.r.pick(arr)`, `b.r.chance(p)`), never `Math.random`. No DOM and no three.js in building files. Split the work into named functions with short comments. Keep it readable.

`src/buildings/watchtower.js` is the reference: read it first. All helpers live in `src/kit/builder.js` (read it, every method has a one-line comment); shapes are in `src/kit/geo.js`, colours in `src/kit/palette.js`, materials in `src/kit/layers.js`.

## Builder in brief

Transforms nest: `b.at([x,y,z], fn)`, `b.at({pos, rot, scale}, fn)` where `rot` is a yaw in radians or `[tilt, yaw, roll]`; `b.ring(n, radius, (i,angle) => …, {start, arc, y})` (each copy faces outwards, local +Z out); `b.along(from, to, n, fn)`; `b.mirror(fn)`; `b.detail(fn)` for things under ~0.4 m (hidden when far); `b.part({pos,rot}, sub => …, (node, t, dt) => …)` for moving pieces, where you animate `node.position/rotation/scale` around the piece's own origin.

Every solid takes `(material, …sizes, options)`; options: `pos, rot, scale, color, glow (0..1 self-lit), bevel, taper, sides, seg, sway (0..1 wind), moss (rock only)`.

* Solids: `box(m,w,h,d)` `beam(m,a,c,t)` `cyl(m,r,h,{top,sides})` `lathe(m,[[r,y]…],{sides,seg,arc,start,squash})` `extrude(m,[[x,y]…],depth,{holes})` `tube(m,points,radius|t=>r,{smooth})` `patch(m,(u,v)=>[x,y,z],nu,nv)` `blob` `sphere` `torus` (ring in the XY plane)
* Masonry: `wall(m,w,h,t,[{x,y,w,h,style}],{gable,outline})` `band` `crenels` `corbels` `quoins` `buttress` `pillar` `balustrade` `stairs` `spiral` `arcade`
* Openings (sit on a wall face at z = 0, face +Z): `window({w,h,style,frame,frameColor,glass:'glass'|'stained',color,glow,bars,tracery,hood,sill,shutters,box})` `door({w,h,style,double,steps,glow})`. Styles: round, pointed, tudor, flat, circle, ogee, keyhole.
* Roofs: `gable(w,d,{h,curve,sag,over,eave,mat,color,verge})` (ridge along Z) `spire({r|w,d,h,sides,flare,over,mat,color,ribs})` `dome(m,r,h,{onion,ribs,finial})` `finial(s,{kind})`
* Light: `lantern('hang'|'wall'|'post',{size,color})` `light(pos,{color,intensity,radius})` `stringLights(a,c)`
* Cloth and rope: `banner(w,h,{color,emblem,tail})` `flag(h)` `awning(w,out)` `chain(a,c,{sag})`
* Nature: `tree(kind,h)` `bush(r)` `ivy(w,h,{flowers})` `foliage(r,{n,size,color,squash})` `flowerBox` `boulder(r)` `island({r,depth,seed})` `crystals(h,{n,color})`
* Props: `barrel` `crate` `sack` `bench` `sign`
* Effects: `smoke(pos)` `sparkle(pos,{n,radius,color})` `fire(pos,{size})` `waterfall([[x,y,z]…],width)` `water([[x,z]…],y)` `beamOfLight(pos,{r,h,color})`
* Anything else: `b.add(material, {p,n,uv,i}, options)` with a generator from `geo.js` or your own.

Good to know
* `color` is the average colour you will see. Use names from `C`; mix neighbours for variety. Textures already bring block edges, tiles and grain.
* A `sides: n` shape has a flat face towards +Z; that face is at `r * Math.cos(Math.PI / n)` from the centre.
* `spire`/`dome`/`gable` start at the wall top (y = 0). `corbels` hang below y = 0. Wrap things in `b.at` to place them.
* `rock` with `moss: 1` grows grass on level parts.
* Glass and crystals already glow. For runes and magic use `glow` on `plain`/`metal`, or `crystal`.
* `filigree` is raised gold scrollwork: wonderful as trim bands and door panels, too busy on big areas.
* Repeated small parts eat triangles: corbel and crenel rings are 1k to 3k each, balusters 60 each.

## See it

    node tools/shot.mjs <building> <out.jpg> --views "35,12;-140,18;0,4,2.2,.15" --moods golden,night

A view is `azimuth,elevation,zoom,height(0..1)`; azimuth 0 looks at the front. Close-up in building coordinates: `at:0,5,4:from:6,8,20`. Other options: `--size 960x600`, `--v 2` (one variant), `--paved`. It prints triangles, lights and size, then writes a contact sheet. **Look at the picture** and fix what is weak. Moods: dawn, day, golden, twilight, night.
