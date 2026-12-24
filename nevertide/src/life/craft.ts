/** FLYING CRAFT, DRONES, SHIPS, BOATS, GULLS: the models. All face -Z, centred on their own origin. Descended from boats, because the people who built them were. */
import type { V3 } from '../core/types';
import { GeoBuilder, v3, type StyleOpt } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { Rng, clamp, lerp, noise1, noise2 } from '../core/rng';
import { mat, put } from './props';
const TAU = Math.PI * 2, GLOW = (c: string, r: number, f = 0): StyleOpt => ({ cls: 'tube', tint: c, aux: [r, f, 0, 0], grime: 0 });
const HOT = '#ff7a2c', HEAD = '#ffe2ba', TAIL = PALETTE.coral, GLASS: StyleOpt = { cls: 'surface', mat: MAT.blackGlass, tint: '#ffffff', grime: 0.3 };
/** closed ring in the xy plane at z: superellipse between y0 and y1, half width w. e = 2 round .. 8 boxy */
const ring = (z: number, w: number, y0: number, y1: number, e: number, n: number): V3[] => Array.from({ length: n }, (_, i) => { const a = TAU * i / n, c = Math.cos(a), s = Math.sin(a), q = 2 / e; return [Math.sign(c) * Math.pow(Math.abs(c), q) * w, (y0 + y1) / 2 + Math.sign(s) * Math.pow(Math.abs(s), q) * (y1 - y0) / 2, z] as V3; });
/** a ducted lift fan: hooped housing, dark throat, the glow of the burner deep inside, a strut to the hull */
function nacelle(b: GeoBuilder, p: V3, R: number, h: number, root: V3, tint: string, lod: number, tilt = 0) {
  const n = lod ? 9 : 22;
  b.with(mat.paint(tint, 0.75), () => b.at(p, () => { b.lathe([0, -h / 2, 0], [0, 1, 0], lod ? [[R * 0.8, 0], [R, h * 0.25], [R * 1.02, h * 0.8], [R * 0.86, h]] : [[R * 0.78, 0], [R * 0.95, h * 0.18], [R, h * 0.24], [R * 1.03, h * 0.28], [R, h * 0.32], [R, h * 0.66], [R * 1.04, h * 0.70], [R * 1.04, h * 0.86], [R * 0.99, h * 0.97], [R * 0.90, h], [R * 0.84, h * 0.93], [R * 0.82, h * 0.6]], n); }, 0, tilt));
  b.at(p, () => {
    b.with(mat.steel('#3a3634', 0.8), () => { b.lathe([0, h * 0.12, 0], [0, 1, 0], [[R * 0.86, 0], [0.001, 0.001]], n); b.lathe([0, -h * 0.28, 0], [0, -1, 0], [[R * 0.86, 0], [R * 0.45, 0.001]], n); if (!lod) { b.lathe([0, h * 0.12, 0], [0, 1, 0], [[R * 0.22, 0], [R * 0.2, h * 0.2], [R * 0.08, h * 0.32], [0.001, h * 0.34]], 12); for (let i = 0; i < 9; i++) b.at([0, h * 0.24, 0], () => b.box([R * 0.52, 0, 0], [R * 0.62, 0.012, R * 0.22], { bevel: 0.003 }), i * TAU / 9, 0.45); } });
    b.with(GLOW(HOT, 3.5), () => b.lathe([0, -h * 0.30, 0], [0, -1, 0], [[R * 0.44, 0], [0.001, 0.001]], n));
  }, 0, tilt);
  b.with(mat.rust('#ffffff', 0.7), () => { const e: V3 = [p[0] - Math.sign(p[0]) * R * 0.95, p[1], p[2]]; b.tube([root, e], lod ? 0.06 : 0.05, lod ? 4 : 8); if (!lod) { b.tube([v3.add(root, [0, -0.16, 0.18]), v3.add(e, [0, -0.05, 0.02])], 0.026, 6); b.with(mat.rubber(), () => b.tube([v3.add(root, [0, 0.05, -0.1]), v3.add(v3.lerp(root, e, 0.5), [0, 0.13, -0.08]), v3.add(e, [0, 0.03, -0.05])], 0.018, 5)); } });
}
const lamp = (b: GeoBuilder, p: V3, r: number, c: string, rad: number, lod: number, f = 0) => b.with(GLOW(c, rad, f), () => b.ellipsoid(p, [r, r, r * 0.6], lod ? 5 : 10, lod ? 3 : 7));
const skids = (b: GeoBuilder, w: number, y: number, z0: number, z1: number, lod: number) => b.with(mat.steel('#ffffff', 0.7), () => { for (const s of [-1, 1]) { b.tube([[s * w, y + 0.14, z0 - 0.22], [s * w, y + 0.02, z0 - 0.05], [s * w, y, z0 + 0.1], [s * w, y, z1]], lod ? 0.045 : 0.032, lod ? 4 : 7, { caps: true }); for (const z of [lerp(z0, z1, 0.25), lerp(z0, z1, 0.8)]) b.tube([[s * w, y, z], [s * w * 0.72, y + 0.42, z]], 0.026, lod ? 3 : 6); } });

/** 0: the delivery skiff. A river boat with fans where the oars were: upturned bow, wheelhouse, a load under a tarp */
export function skiff(b: GeoBuilder, lod = 0, seed = 1) {
  const r = new Rng('skiff' + seed), t = r.pick(['#46565a', '#6b3a2a', '#5a5f45', '#3f5650']), n = lod ? 10 : 22;
  const S: [z: number, w: number, y0: number, y1: number][] = [[-2.75, 0.10, 0.30, 0.52], [-2.45, 0.42, 0.02, 0.50], [-1.9, 0.72, -0.20, 0.44], [-1.1, 0.88, -0.32, 0.38], [0, 0.94, -0.36, 0.34], [1.2, 0.92, -0.34, 0.34], [2.1, 0.86, -0.24, 0.36], [2.35, 0.80, -0.16, 0.38]];
  b.with({ ...mat.paint(t, 0.7), mat: MAT.hullPlate }, () => b.loft(S.map(s => ring(s[0], s[1], s[2], s[3], 3.4, n)), { capStart: true, capEnd: true }));
  b.with(mat.wood('#b9a58c', 0.7), () => { for (const s of [-1, 1]) b.tube(S.map(q => [s * (q[1] + 0.02), q[3] - 0.10, q[0]] as V3), 0.045, lod ? 4 : 7, { caps: true }); });
  b.with(mat.paint('#c0aa84', 0.65), () => { b.loft([ring(-1.35, 0.60, 0.30, 0.62, 6, n), ring(-0.95, 0.66, 0.30, 1.16, 6, n), ring(-0.75, 0.66, 0.30, 1.24, 6, n), ring(0.25, 0.66, 0.30, 1.22, 6, n)], { capStart: true, capEnd: true }); b.box([0, 1.27, -0.28], [1.44, 0.05, 1.28], { bevel: lod ? 0 : 0.015 }); });
  b.with(GLASS, () => { b.quad([0.56, 0.70, -1.305], [-0.56, 0.70, -1.305], [-0.58, 1.12, -1.0], [0.58, 1.12, -1.0]); b.quad([-0.672, 0.74, -0.86], [-0.672, 0.74, 0.02], [-0.672, 1.12, 0.02], [-0.672, 1.12, -0.80]); b.quad([0.672, 0.74, 0.02], [0.672, 0.74, -0.86], [0.672, 1.12, -0.80], [0.672, 1.12, 0.02]); });
  b.with(GLOW('#ffb468', 0.55), () => b.box([0, 0.72, -1.18], [0.7, 0.03, 0.05]));
  if (lod) b.with(mat.tarp('#6f6a5c'), () => b.box([0, 0.62, 1.2], [1.25, 0.6, 1.5]));
  else {
    b.with(mat.tarp(r.pick(['#6f6a5c', '#7a4a30', '#3b5550']), 0.6), () => { const R: V3[][] = []; for (let i = 0; i <= 10; i++) { const z = 0.42 + i * 0.17; R.push(ring(z, 0.66 + 0.05 * noise2(i, 1, 3), 0.28, 0.80 + 0.22 * noise2(z * 2.2, 3, 7) - (i % 10 === 0 ? 0.2 : 0), 3.2, 18).map(p => [p[0] + 0.05 * (noise2(p[1] * 6, z * 4, 5) - 0.5), p[1], p[2]] as V3)); } b.loft(R, { capStart: true, capEnd: true }); });
    b.with(mat.cloth('#a39271'), () => { for (const z of [0.7, 1.15, 1.6, 1.95]) b.tube([[-0.84, 0.36, z], [-0.68, 0.76, z + 0.02], [-0.3, 1.0, z], [0.3, 1.01, z + 0.03], [0.68, 0.77, z], [0.84, 0.36, z]], 0.011, 5); });
    b.with(mat.steel(), () => { b.tube([[0.5, 1.28, -0.1], [0.52, 1.85, 0.12], [0.6, 2.3, 0.5]], 0.007, 4); b.tube([[-0.6, 1.30, -0.8], [-0.6, 1.42, -0.8], [0.6, 1.42, -0.8], [0.6, 1.30, -0.8]], 0.014, 5); });
    for (let i = 0; i < 5; i++) b.with(mat.paint(r.pick(['#8a7a5a', '#6b2a20', '#4b4e4b']), 0.8), () => b.at([r.sign() * 0.945, r.range(-0.12, 0.14), r.range(-1.2, 1.7)], () => b.box([0, 0, 0], [0.02, r.range(0.16, 0.26), r.range(0.2, 0.5)], { bevel: 0.004 })));
    b.with(mat.rubber('#222222'), () => { for (const s of [-1, 1]) for (const z of [-1.4, 0.6]) b.lathe([s * 0.97, -0.02, z], [1, 0, 0], [[0.15, -0.05], [0.19, -0.03], [0.19, 0.03], [0.15, 0.05], [0.1, 0.03], [0.1, -0.03]], 14); });
  }
  for (const s of [-1, 1]) { nacelle(b, [s * 1.48, 0.16, 1.55], 0.44, 0.52, [s * 0.86, 0.16, 1.5], '#7a7466', lod, 0.10); nacelle(b, [s * 1.36, 0.12, -1.35], 0.33, 0.40, [s * 0.76, 0.12, -1.3], '#7a7466', lod, 0.10); }
  skids(b, 0.62, -0.86, -1.5, 1.4, lod); for (const s of [-1, 1]) { lamp(b, [s * 0.34, 0.30, -2.55], 0.075, HEAD, 26, lod); lamp(b, [s * 0.66, 0.26, 2.42], 0.05, TAIL, 9, lod); } lamp(b, [0, 1.36, -0.2], 0.05, PALETTE.sodium, 9, lod, seed * 3 + 1); lamp(b, [0.05, -0.40, 0.2], 0.05, HEAD, 6, lod);
}
/** 1: the van. A tin box with rounded shoulders, four fans at the corners, a ladder and too much on the roof */
export function van(b: GeoBuilder, lod = 0, seed = 1) {
  const r = new Rng('van' + seed), t = r.pick(['#8c8370', '#4f6a63', '#6a4a36']), n = lod ? 12 : 28;
  b.with(mat.paint(t, 0.7), () => { b.loft([ring(-2.85, 0.80, -0.55, 0.05, 5, n), ring(-2.70, 0.98, -0.78, 0.30, 6, n), ring(-2.05, 1.04, -0.84, 1.05, 7, n), ring(-1.75, 1.05, -0.84, 1.18, 7, n), ring(2.55, 1.05, -0.84, 1.18, 7, n), ring(2.72, 0.98, -0.76, 1.08, 6, n)], { capStart: true, capEnd: true }); if (!lod) for (const s of [-1, 1]) for (const z of [-0.9, 0.7, 2.3]) b.box([s * 1.052, 0.15, z], [0.02, 1.75, 0.05], { bevel: 0.006 }); });
  b.with(GLASS, () => { b.quad([0.84, 0.36, -2.70], [-0.84, 0.36, -2.70], [-0.88, 0.96, -2.13], [0.88, 0.96, -2.13]); for (const s of [-1, 1]) b.box([s * 1.05, 0.62, -1.4], [0.02, 0.5, 0.8]); }); b.with(GLOW('#ffb468', 0.5), () => b.box([0, 0.36, -2.6], [1.2, 0.03, 0.06]));
  if (!lod) { b.with(mat.steel('#ffffff', 0.6), () => { for (const x of [-0.85, 0.85]) b.railing([x, 1.18, -1.4], [x, 1.18, 2.4], { h: 0.18, bars: 1, r: 0.014 }); for (let i = 0; i < 6; i++) b.box([0, -0.5 + i * 0.28, 2.80], [0.42, 0.025, 0.03]); }); put(b, 'crateGoods', [-0.3, 1.2, -0.4], 0.1); put(b, 'tarpRoll', [0.3, 1.2, 0.9], 1.5); put(b, 'basket', [-0.35, 1.2, 0.8], 0); put(b, 'jerrycan', [0.45, 1.2, -0.7], 0.2); }
  else b.with(mat.tarp('#7a4a30'), () => b.box([0, 1.36, 0.5], [1.3, 0.4, 2.2]));
  for (const s of [-1, 1]) { nacelle(b, [s * 1.72, -0.22, 1.9], 0.50, 0.62, [s * 1.02, -0.22, 1.9], '#5e5a50', lod, 0.08); nacelle(b, [s * 1.66, -0.26, -1.75], 0.44, 0.56, [s * 1.02, -0.26, -1.75], '#5e5a50', lod, 0.08); lamp(b, [s * 0.70, -0.22, -2.84], 0.10, HEAD, 22, lod); b.with(GLOW(TAIL, 7), () => b.box([s * 0.84, -0.1, 2.73], [0.10, 0.34, 0.03])); }
  skids(b, 0.8, -1.28, -1.8, 1.8, lod); b.with(GLOW(PALETTE.sodium, 6), () => { for (const x of [-0.6, 0, 0.6]) b.box([x, 1.24, -1.72], [0.14, 0.05, 0.05]); });
}
/** 2: the night bus. Long, lit, full of strangers; luggage on the roof */
export function bus(b: GeoBuilder, lod = 0, seed = 1) {
  const n = lod ? 12 : 26, L = 6.2;
  b.with(mat.paint('#6f3a2a', 0.65), () => b.loft([ring(-L, 0.92, -0.7, 0.35, 4, n), ring(-L + 0.18, 1.18, -0.98, 0.9, 6, n), ring(-L + 0.8, 1.27, -1.05, 1.42, 7, n), ring(L - 0.35, 1.27, -1.05, 1.42, 7, n), ring(L, 1.12, -0.95, 1.25, 5, n)], { capStart: true, capEnd: true }));
  b.with(mat.paint('#b7a184', 0.6), () => { for (const s of [-1, 1]) { b.box([s * 1.275, -0.02, 0], [0.03, 0.10, 2 * L - 1.6], { bevel: lod ? 0 : 0.008 }); b.box([s * 1.275, 1.12, 0], [0.03, 0.08, 2 * L - 1.6]); if (!lod) for (let i = 0; i <= 8; i++) b.box([s * 1.28, 0.55, -5.0 + i * 1.27], [0.035, 1.1, 0.09], { bevel: 0.008 }); } });
  for (const s of [-1, 1]) for (let i = 0; i < 8; i++) { const z = -4.95 + i * 1.27; b.window(s > 0 ? [1.279, 0.06, z + 1.18] : [-1.279, 0.06, z], s > 0 ? [0, 0, -1] : [0, 0, 1], [0, 1, 0], 1.17, 1.02, { style: 6, lit: i === (seed * 3) % 8 ? 0.1 : 0.55, depth: 2.2, seed: seed * 10 + i }); }
  b.with(GLASS, () => b.quad([1.02, 0.22, -L - 0.01], [-1.02, 0.22, -L - 0.01], [-1.08, 1.12, -L + 0.52], [1.08, 1.12, -L + 0.52])); b.with(GLOW(PALETTE.sodium, 3), () => b.box([0, 1.28, -L + 0.62], [1.3, 0.2, 0.05]));
  if (!lod) { b.with(mat.steel('#ffffff', 0.6), () => { for (const x of [-0.9, 0.9]) b.railing([x, 1.42, -3.6], [x, 1.42, 4.6], { h: 0.24, bars: 2, r: 0.014 }); }); const r = new Rng('bus'); for (let z = -3.2; z < 4.3; z += r.range(0.7, 1.0)) put(b, r.pick(['crateGoods', 'tarpRoll', 'cardboard', 'parcelStack', 'basket', 'coolBox', 'bicycle']), [r.range(-0.4, 0.4), 1.44, z], r.range(-0.4, 0.4) + 1.5, { seed: Math.round(z * 10) }); }
  else b.with(mat.tarp('#5a5f58'), () => { b.box([0, 1.62, -1], [1.5, 0.4, 3.4]); b.box([0.1, 1.58, 2.6], [1.3, 0.3, 2.2]); });
  for (const s of [-1, 1]) { for (const z of [-4.3, 0.1, 4.4]) nacelle(b, [s * 1.98, -0.45, z], 0.52, 0.66, [s * 1.24, -0.45, z], '#4b4e4b', lod, 0.06); lamp(b, [s * 0.80, -0.32, -L - 0.02], 0.12, HEAD, 24, lod); b.with(GLOW(TAIL, 7), () => b.box([s * 0.95, 0.1, L + 0.01], [0.12, 0.5, 0.03])); } skids(b, 0.95, -1.5, -4.6, 4.6, lod);
}
/** 3: the water tanker. A riveted tank with a cab at one end; drips all the way across the city */
export function tanker(b: GeoBuilder, lod = 0) {
  const n = lod ? 12 : 30, L = 9.5, R = 1.75;
  b.with({ ...mat.paint('#5b625f', 0.8), mat: MAT.hullPlate }, () => b.lathe([0, 0, L - 0.4], [0, 0, -1], [[0.001, -0.75], [R * 0.6, -0.62], [R * 0.92, -0.25], [R, 0.2], [R, 14.6], [R * 0.92, 15.05], [R * 0.6, 15.42], [0.001, 15.55]], n));
  b.with(mat.rust('#ffffff', 0.8), () => { for (let i = 0; i < 7; i++) b.lathe([0, 0, L - 1.4 - i * 2.2], [0, 0, -1], [[R + 0.01, -0.12], [R + 0.09, -0.08], [R + 0.09, 0.08], [R + 0.01, 0.12]], n); b.box([0, -R - 0.15, 1.6], [1.6, 0.36, 15], { bevel: lod ? 0 : 0.03 }); b.box([0, R + 0.05, 1.6], [0.8, 0.06, 13]); if (!lod) for (const s of [-1, 1]) b.railing([s * 0.45, R + 0.06, -4.6], [s * 0.45, R + 0.06, 8], { h: 0.8, bars: 2, post: 2 }); });
  b.with(mat.paint('#8a5a2c', 0.7), () => b.loft([ring(-L - 0.6, 1.0, -1.2, 0.1, 5, n), ring(-L - 0.35, 1.3, -1.5, 0.6, 6, n), ring(-L + 0.6, 1.45, -1.6, 1.35, 7, n), ring(-L + 1.9, 1.45, -1.6, 1.35, 7, n)], { capStart: true, capEnd: true })); b.with(GLASS, () => b.quad([1.1, 0.3, -L - 0.44], [-1.1, 0.3, -L - 0.44], [-1.2, 1.12, -L + 0.36], [1.2, 1.12, -L + 0.36]));
  for (const s of [-1, 1]) { for (const z of [-6.4, 0.6, 7.2]) nacelle(b, [s * 2.95, -0.7, z], 0.85, 1.0, [s * 1.6, -0.7, z], '#4b4e4b', lod, 0.05); lamp(b, [s * 0.9, -0.6, -L - 0.55], 0.17, HEAD, 26, lod); lamp(b, [s * 0.8, 0.4, L + 0.25], 0.12, TAIL, 10, lod); for (let i = 0; i < 5; i++) lamp(b, [s * (R + 0.08), 0.2, -5.5 + i * 3], 0.06, PALETTE.sodium, 7, lod); }
  b.with(mat.rubber(), () => b.tube([[1.2, -1.4, 6], [1.7, -2.4, 6.6], [1.5, -3.2, 7.2]], 0.07, 6));
}
export const CRAFT = [skiff, van, bus, tanker];

/** cargo drone: battery slab, four hooped rotors, winch. The slung load is separate (origin at the hook) so it can swing */
export function drone(b: GeoBuilder) {
  b.with(mat.paint('#6a6457', 0.7), () => { b.box([0, 0, 0], [1.1, 0.34, 1.5], { bevel: 0.05 }); b.box([0, 0.22, 0.1], [0.8, 0.14, 1.0], { bevel: 0.04 }); });
  b.with(mat.steel('#ffffff', 0.7), () => { for (const x of [-1, 1]) for (const z of [-1, 1]) { b.tube([[x * 0.45, 0.02, z * 0.55], [x * 1.45, 0.14, z * 1.45]], 0.05, 8); b.cyl([x * 1.45, 0.08, z * 1.45], [x * 1.45, 0.34, z * 1.45], 0.10, 0.08, 10, { bevel: 0.01 }); } b.cyl([-0.24, -0.26, 0], [0.24, -0.26, 0], 0.11, 0.11, 12); });
  b.with(mat.plastic('#3a3a36', 0.5), () => { for (const x of [-1, 1]) for (const z of [-1, 1]) { b.lathe([x * 1.45, 0.16, z * 1.45], [0, 1, 0], [[0.84, 0], [0.87, 0.02], [0.87, 0.18], [0.84, 0.20], [0.82, 0.10], [0.84, 0]], 26); for (let i = 0; i < 3; i++) b.at([x * 1.45, 0.29, z * 1.45], () => b.box([0.42, 0, 0], [0.76, 0.012, 0.09]), i * TAU / 3 + x + z * 0.4, 0.2); } });
  lamp(b, [0, -0.02, -0.80], 0.07, HEAD, 16, 0); lamp(b, [-1.45, 0.02, -1.45], 0.05, TAIL, 12, 0); lamp(b, [1.45, 0.02, -1.45], 0.05, PALETTE.bone, 9, 0); for (const x of [-1, 1]) lamp(b, [x * 1.45, 0.02, 1.45], 0.05, TAIL, 8, 0);
}
/** the lamps on the slung load, in its own space: out from two opposite corners, so that each lights the two faces beside it */
export const LOAD_LAMPS: V3[] = [[0.84, -2.62, 0.84], [-0.84, -2.62, -0.84]];
export function slungLoad(b: GeoBuilder, seed: number) {
  const L = 3.6;
  b.with(mat.steel('#ffffff', 0.5), () => { for (const x of [-1, 1]) for (const z of [-1, 1]) b.tube([[0, -0.9, 0], [x * 0.62, -L + 0.95, z * 0.62]], 0.021, 5); b.tube([[0, 0, 0], [0, -0.9, 0]], 0.026, 6); });
  // a dented freight box on a pallet: painted panels in a bare frame, a pale band, two webbing straps, a lamp at each of two corners (LOAD_LAMPS)
  const W = 0.60, y0 = -L + 0.04, H = 1.0, paint = ['#8c8a74', '#b08a4e', '#94664a'][seed % 3], side = (k: number, f: () => void) => b.at([0, y0, 0], f, k * Math.PI / 2);
  b.with(mat.wood('#ffffff', 0.6), () => { b.box([0, -L, 0], [1.32, 0.045, 1.34], { bevel: 0.004 }); for (const z of [-0.58, 0, 0.58]) b.box([0, -L - 0.07, z], [1.32, 0.09, 0.10], { bevel: 0.006 }); });
  b.with(mat.paint(paint, 0.75), () => b.box([0, y0 + H / 2, 0], [2 * W, H, 2 * W], { bevel: 0.02 }));
  for (let k = 0; k < 4; k++) side(k, () => {
    b.with(mat.paint(paint, 0.95), () => { for (let i = 0; i < 5; i++) b.box([-0.42 + i * 0.21, H * 0.5, W + 0.012], [0.085, H - 0.2, 0.03], { bevel: 0.01 }); });
    b.with(mat.paint('#cbbf9f', 0.8), () => b.box([0.02 * (k - 1), H * 0.66, W + 0.031], [2 * W - 0.16, 0.17, 0.008]));
    b.with(mat.rust('#ffffff', 0.8), () => { for (const y of [0.05, H - 0.04]) b.box([0, y, W + 0.012], [2 * W + 0.07, 0.09, 0.05], { bevel: 0.008 }); b.box([W + 0.008, H / 2, W + 0.008], [0.09, H + 0.02, 0.09], { bevel: 0.012 }); });
  });
  b.with(mat.cloth('#c2a868', 0.35), () => { for (const x of [-0.30, 0.31]) { for (const s of [-1, 1]) b.box([x, y0 + H / 2, s * (W + 0.052)], [0.075, H + 0.05, 0.012]); b.box([x, y0 + H + 0.03, 0], [0.075, 0.012, 2 * W + 0.11]); } for (const s of [-1, 1]) b.box([s * (W + 0.052), y0 + H / 2, 0.04], [0.012, H + 0.05, 0.075]); });
  b.with(mat.steel('#ffffff', 0.4), () => { for (const x of [-0.30, 0.31]) for (const s of [-1, 1]) b.box([x, y0 + 0.36, s * (W + 0.066)], [0.11, 0.13, 0.03], { bevel: 0.008 }); for (const p of LOAD_LAMPS) { const u = 0.66 / Math.abs(p[0]); b.tube([[p[0] * u, y0 + H - 0.02, p[2] * u], [p[0] * 0.94, p[1] + 0.09, p[2] * 0.94], [p[0], p[1] + 0.05, p[2]]], 0.014, 5); b.cyl([p[0], p[1] + 0.03, p[2]], [p[0], p[1] + 0.09, p[2]], 0.075, 0.03, 9); } });
  b.with(GLOW(PALETTE.sodium, 9), () => { for (const p of LOAD_LAMPS) b.ellipsoid([p[0], p[1], p[2]], [0.045, 0.05, 0.045], 8, 6); });
}

/** ships on the sea above. A few dozen pixels long, so each is drawn for its outline: sheer that rises to a raked bow and again to the stern, a white bridge
 *  block, a funnel, and what makes its trade: 0 box ship with uneven stacks, 1 bulk carrier with luffed cranes, 2 tanker, low and long */
export interface ShipDef { length: number; deck: number; mast: number; seed: number }
const shipDims = (o: ShipDef) => { const L = o.length, H = o.deck, hw = L * 0.066, kind = o.seed % 3, zb = [0.30, 0.37, 0.385][kind] * L, f = L / 280, bh = [33, 25, 27][kind] * f, sheer = (z: number) => { const u = z / L; return H * 0.94 + f * (13 * Math.pow(clamp((-u - 0.12) / 0.38), 2.1) + 5 * Math.pow(clamp((u - 0.22) / 0.28), 1.8)); }; return { L, H, hw, kind, zb, f, bh, sheer, top: H + bh + 15 * f }; };
export function ship(b: GeoBuilder, o: ShipDef) {
  const { L, hw, kind, zb, f, bh, sheer, top } = shipDims(o), r = new Rng('ship' + o.seed), hullC = ['#33393b', '#4a2a22', '#26302f'][kind], paint = (tint: string): StyleOpt => ({ cls: 'surface', mat: MAT.paintedMetal, tint, grime: 0.6 });
  // sections: [station, half width at deck, half width at the water, how far the stem rakes forward at deck height]
  const S: number[][] = [[-0.5, 0.05, 0.01, 0.045], [-0.475, 0.30, 0.05, 0.036], [-0.43, 0.60, 0.30, 0.022], [-0.36, 0.86, 0.66, 0.008], [-0.25, 1, 0.94, 0], [-0.05, 1, 1, 0], [0.15, 1, 1, 0], [0.32, 1, 0.94, 0], [0.42, 0.96, 0.74, -0.004], [0.475, 0.88, 0.46, -0.012], [0.5, 0.78, 0.30, -0.020]];
  b.with({ cls: 'surface', mat: MAT.hullPlate, tint: hullC, grime: 0.7, flags: 32 }, () => b.loft(S.map(([z, w, wl, rk]) => { const y = sheer(z * L), q = (k: number) => (z - rk * k) * L; return [[hw * wl * 0.8, -3, q(0)], [hw * lerp(wl, w, 0.55), y * 0.55, q(0.55)], [hw * w, y, q(1)], [-hw * w, y, q(1)], [-hw * lerp(wl, w, 0.55), y * 0.55, q(0.55)], [-hw * wl * 0.8, -3, q(0)]] as V3[]; }), { capStart: true, capEnd: true }));
  // forecastle: one step up, breakwater, foremast
  b.with({ cls: 'surface', mat: MAT.hullPlate, tint: hullC, grime: 0.7, flags: 32 }, () => b.loft([-0.485, -0.45, -0.405].map((z, i) => { const w = [0.16, 0.46, 0.72][i] * hw, y = sheer(z * L), k = (z - [0.042, 0.030, 0.016][i]) * L; return [[w, y - 1, k], [w, y + 3.6 * f, k], [-w, y + 3.6 * f, k], [-w, y - 1, k]] as V3[]; }), { capStart: true, capEnd: true }));
  const fz = -0.425 * L; b.with(mat.steel('#ffffff', 0.7), () => { b.tube([[0, sheer(fz), fz], [0, sheer(fz) + 19 * f, fz + 1]], 0.7 * f, 5); b.tube([[0, sheer(fz) + 15 * f, fz], [0, sheer(-0.49 * L) + 4, -0.51 * L]], 0.22, 3); });
  const z0 = -0.36 * L, z1 = zb - 13 * f;
  if (kind === 0) for (let z = z0, k = 0; z < z1 - 6; z += 14.2, k++) { const full = 3.2 + 2.6 * noise1(k * 0.55, o.seed) - (k < 2 ? 1.6 - 0.6 * k : 0); if (r.chance(0.12)) continue; for (let i = 0; i < 7; i++) { const x = lerp(-0.86, 0.86, i / 6) * hw, n = Math.max(0, Math.round(full + r.range(-1.3, 1.0))); for (let j = 0; j < n; j++) b.with({ cls: 'surface', mat: MAT.corrugated, grime: 0.7, tint: r.pick(['#5a3428', '#3f4a4c', '#4e5540', '#6b5a3c', '#393f44', '#7a6f5c']) }, () => b.box([x, sheer(z) + 1.6 + j * 2.8, z], [hw * 0.27, 2.65, 12.4])); } }
  if (kind === 1) { const n = 4; for (let i = 0; i < n; i++) { const z = lerp(z0 + 12, z1 - 14, i / (n - 1)), y = sheer(z), hgt = 21 * f, a = [0.95, 0.42, 1.15, 0.30][(i + o.seed) % 4], len = 31 * f, d = i % 2 ? 1 : -1; b.with(paint('#8a7340'), () => { b.cyl([0, y, z], [0, y + hgt, z], 1.9 * f, 1.5 * f, 9); b.box([0, y + hgt + 1.4 * f, z], [4.4 * f, 3.4 * f, 4.4 * f], { bevel: 0.3 }); const tip: V3 = [r.range(-3, 3), y + hgt * 0.75 + Math.sin(a) * len, z + d * Math.cos(a) * len]; for (const x of [-1, 1]) b.tube([[x * 1.3 * f, y + hgt * 0.75, z + d * 2], tip], 0.55 * f, 4); b.tube([[0, y + hgt + 4 * f, z], tip], 0.16, 3); b.tube([tip, [tip[0], y + 7, tip[2]]], 0.12, 3); }); } for (let i = 0; i < 5; i++) { const z = lerp(z0, z1, (i + 0.5) / 5); b.with(mat.rust(), () => b.box([0, sheer(z) + 1.5, z], [hw * 1.25, 3, L * 0.075], { bevel: 0.4 })); } }
  if (kind === 2) { b.with(mat.rust(), () => { for (const x of [-0.28, -0.12, 0.05, 0.22]) b.tube(Array.from({ length: 9 }, (_, i) => { const z = lerp(z0, z1, i / 8); return [x * hw, sheer(z) + 1.8, z] as V3; }), 0.75, 5); b.box([0, sheer(-0.02 * L) + 3, -0.02 * L], [hw * 1.8, 5, 6]); b.box([0, sheer(0) + 2.5, z0 + 16], [hw * 1.5, 3.4, 3]); }); b.with(paint('#8a8a80'), () => { for (const x of [-0.5, 0.5]) { const z = -0.02 * L, y = sheer(z); b.cyl([x * hw, y, z], [x * hw, y + 15 * f, z], 1.1 * f, 0.9 * f, 8); b.tube([[x * hw, y + 14 * f, z], [x * hw * 0.6, y + 21 * f, z - 15 * f]], 0.6 * f, 4); } b.tube([[0, sheer(0), -0.21 * L], [0, sheer(0) + 13 * f, -0.21 * L]], 0.6 * f, 5); }); }
  // bridge block: storeys that step back, wings right across the beam, funnel behind, radar mast
  const yb = sheer(zb), dp = 15 * f; b.with(paint('#a09f94'), () => { b.box([0, yb + bh * 0.36, zb], [hw * 1.75, bh * 0.72, dp], { bevel: 0.3 }); b.box([0, yb + bh * 0.80, zb - 0.6 * f], [hw * 1.35, bh * 0.22, dp * 0.8], { bevel: 0.3 }); b.box([0, yb + bh * 0.955, zb - 2 * f], [hw * 2.16, bh * 0.12, dp * 0.45], { bevel: 0.2 }); b.box([0, yb + 3, zb + dp * 0.5 + 9 * f], [hw * 1.5, 6, 15 * f]); }); b.with(paint(['#5a3428', '#2f3b3a', '#6b5a3c'][kind]), () => b.at([0, yb, zb + dp * 0.5 + 7 * f], () => b.loft([[0, 3.4], [bh * 0.86, 3.0], [bh * 0.95, 3.2]].map(([y, w], i) => [[w * f, y, -4.2 * f + i * 0.8], [w * f, y, 3.6 * f + i * 0.8], [-w * f, y, 3.6 * f + i * 0.8], [-w * f, y, -4.2 * f + i * 0.8]] as V3[]), { capStart: true, capEnd: true })));
  const FS = { style: 7, bay: 2.4, floor: 3, lit: 0.5 }; for (const n of [-1, 1]) b.facade([n < 0 ? hw * 0.87 : -hw * 0.87, yb, zb + n * (dp / 2 + 0.1)], [n < 0 ? -1 : 1, 0, 0], [0, 1, 0], hw * 1.74, bh * 0.70, { ...FS, seed: o.seed }); for (const s of [-1, 1]) b.facade([s * (hw * 0.875 + 0.1), yb, s > 0 ? zb + dp / 2 : zb - dp / 2], [0, 0, s > 0 ? -1 : 1], [0, 1, 0], dp, bh * 0.70, { ...FS, seed: o.seed + 3 });
  b.with(mat.steel('#ffffff', 0.7), () => { const y = yb + bh, z = zb - 2 * f; for (const x of [-1.6, 1.6]) b.tube([[x * f, y, z], [0, top, z]], 0.5 * f, 4); for (const [h, w] of [[0.45, 5], [0.8, 3]]) b.tube([[-w * f, lerp(y, top, h), z], [w * f, lerp(y, top, h), z]], 0.35 * f, 4); });
}
/** where a ship's lamps are, in its own space: [position, colour, strength] */
export function shipLamps(o: ShipDef): [V3, string, number][] {
  const { L, hw, zb, f, bh, sheer, top, kind } = shipDims(o), r = new Rng('sl' + o.seed), fz = -0.425 * L, A: [V3, string, number][] = [[[0, top, zb - 2 * f], PALETTE.bone, 0.9], [[0, sheer(fz) + 19 * f, fz], PALETTE.bone, 0.8], [[0, lerp(sheer(zb) + bh, top, 0.6), zb], TAIL, 0.4]];
  for (let z = -0.34, i = 0; z < zb / L - 0.06; z += [0.085, 0.13, 0.17][kind], i++) if (r.chance(0.8)) A.push([[r.sign() * hw * 0.9, sheer(z * L) + 5, z * L], PALETTE.sodium, r.range(0.12, 0.42)]); for (let i = 0; i < 6; i++) A.push([[lerp(-hw, hw, i / 5), sheer(zb) + bh * 0.96, zb - 7 * f], PALETTE.tungsten, 0.35]); A.push([[0, sheer(0.49 * L) + 4, 0.49 * L], PALETTE.tungsten, 0.35]); return A;
}

/** Lowtide boat: clinker skiff, 5.5 m, lantern on a bent bow pole, duckboards, a crate or two. Bow at -Z, origin at the waterline */
export function lanternBoat(b: GeoBuilder, o: { length?: number; beam?: number; lantern?: V3; lit?: boolean; seed?: number; lod?: number } = {}) {
  const L = o.length ?? 5.5, B = (o.beam ?? 1.45) / 2, seed = o.seed ?? 1, r = new Rng('boat' + seed), lod = o.lod ?? 0, nu = lod ? 12 : 34, ns = lod ? 4 : 7, t = r.pick(['#5a4636', '#3f5650', '#6b3a2a', '#4b4e4b']);
  const P = (u: number, a: number, s: number): V3 => { const e = Math.abs(2 * u - 1), bow = u < 0.5, w = B * Math.pow(Math.max(0, 1 - Math.pow(e, bow ? 2.2 : 3.4)), bow ? 0.75 : 0.62), yg = 0.40 + (bow ? 0.42 : 0.24) * Math.pow(e, 2.4), yk = -0.20 + 0.42 * Math.pow(e, 5), full = Math.pow(Math.sin(a * Math.PI / 2), 0.62 + 0.5 * e); return [s * (w * full + 0.012), lerp(yk, yg, Math.pow(a, 1.3)), (u - 0.5) * L + (bow ? -0.16 : 0.10) * a * Math.pow(e, 6)]; };
  const strip = (s: number, a0: number, a1: number, lap: number, inner: boolean) => { for (let k = 0; k < nu; k++) { const q = (u: number, a: number, l: number): V3 => { const p = P(u, a, s); return inner ? [p[0] - s * 0.02, p[1] + 0.01, p[2]] : [p[0] + s * l, p[1], p[2]]; }, A = q(k / nu, a0, lap), C = q((k + 1) / nu, a0, lap), D = q((k + 1) / nu, a1, 0), F = q(k / nu, a1, 0); if ((s > 0) !== inner) b.quad(C, A, F, D); else b.quad(A, C, D, F); } };
  for (const s of [-1, 1]) for (let i = 0; i < ns; i++) { const a0 = i / ns, a1 = Math.min(1, (i + 1.15) / ns); b.with(i === ns - 1 ? mat.paint('#b7a184', 0.7) : mat.paint(t, i < 2 ? 0.95 : 0.7), () => strip(s, a0, a1, 0.014, false)); b.with({ ...mat.wood('#ffffff', 0.8), ao: 0.55 }, () => strip(s, a0, a1, 0, true)); }
  b.with(mat.wood('#ffffff', 0.6), () => { const m = lod ? 8 : 19; for (const s of [-1, 1]) b.tube(Array.from({ length: m + 1 }, (_, i) => v3.add(P(i / m, 1, s), [0, 0.01, 0])), 0.026, lod ? 4 : 6); b.tube(Array.from({ length: 9 }, (_, i) => { const p = P(0, i / 8, 1); return [0, p[1] + (i === 8 ? 0.12 : 0), p[2] - 0.015] as V3; }), 0.035, 6, { caps: true }); for (const u of [0.28, 0.55, 0.78]) { const p = P(u, 0.82, 1); b.box([0, p[1], p[2]], [p[0] * 2 - 0.03, 0.03, 0.22], { bevel: 0.005 }); } if (!lod) for (let i = 0; i < 13; i++) b.box([0, -0.06, -L * 0.27 + i * L * 0.045], [B * 1.15, 0.02, L * 0.036], { bevel: 0.004 }); });
  // keel and stern post: they close the seam where the two sides meet
  b.with(mat.paint(t, 0.9), () => { const n = lod ? 5 : 12, mid = (u: number, a: number): V3 => { const p = P(u, a, 1); return [0, p[1], p[2]]; }; b.tube(Array.from({ length: n + 1 }, (_, i) => v3.add(mid(1, 1 - i / n), [0, i ? 0 : 0.05, 0.012])), 0.042, lod ? 5 : 8, { caps: true }); b.tube(Array.from({ length: n + 1 }, (_, i) => mid(1 - 0.5 * i / n, 0)), 0.055, lod ? 5 : 8, { caps: true }); });
  const l = o.lantern ?? [0.12, 2.0, L * 0.38]; b.with(mat.wood('#ffffff', 0.5), () => b.tube([[0, 0.35, -l[2] * 1.02], [0.01, 1.4, -l[2] * 1.03], [0.03, 2.05, -l[2] * 1.02], [0.08, l[1] + 0.22, -l[2]], [l[0], l[1] + 0.20, -l[2]]], 0.019, 6)); if (o.lit !== false) put(b, 'paperLantern', [l[0], l[1] + 0.20, -l[2]], seed, { seed, s: 0.95 });
  put(b, r.pick(['basket', 'fishBox', 'crateGoods']), [0.02, -0.03, -L * 0.17], r.range(-0.3, 0.3), { seed }); put(b, r.pick(['ropeCoil', 'vegCrate', 'bucket']), [0.1, -0.03, L * 0.07], r.range(-1, 1), { seed: seed + 1, s: 0.9 }); if (r.chance(0.5)) put(b, 'tarpRoll', [-0.1, 0.0, L * 0.2], 0.2, { seed, s: 0.8 });
}
/** gull: a body and two bent wings. vehicles.ts moves the wing vertices; WING0 is where the shoulder starts */
export const WING0 = 0.075;
export function gull(b: GeoBuilder) {
  b.with(mat.cloth('#bdbbb2', 0.05), () => { b.ellipsoid([0, 0, 0.02], [0.055, 0.055, 0.20], 7, 6); b.ellipsoid([0, 0.02, -0.19], [0.036, 0.036, 0.055], 6, 5); const T: V3[] = [[0.03, 0, 0.15], [-0.03, 0, 0.15], [-0.065, 0, 0.32], [0.065, 0, 0.32]]; b.quad(T[0], T[1], T[2], T[3]); b.quad(T[1], T[0], T[3], T[2]);
    for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const f = (u: number): [V3, V3] => { const x = s * (WING0 + 0.002 + 0.58 * u), sw = -0.06 * Math.sin(u * 2.4) + 0.20 * u * u, c = 0.155 * Math.pow(1 - u * 0.86, 0.7); return [[x, 0.02, -0.06 + sw], [x, 0.012, -0.06 + sw + c]]; }, [A, B] = f(i / 6), [C, D] = f((i + 1) / 6); b.set({ tint: i > 4 ? '#3a3a38' : '#bdbbb2' }); b.quad(A, B, D, C); b.quad(B, A, C, D); } });
}
