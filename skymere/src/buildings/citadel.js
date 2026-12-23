import { C } from '../kit/palette.js';
import { TAU, lerp, smooth, v3 } from '../kit/math.js';
export const info = { name: 'The Citadel', blurb: 'x', seed: 11 };
export function build(b) {
  const T = (x, z, r, y0, deck, h, o = {}) => b.at([x, 0, z], () => { b.lathe('stone', [[r + (o.bat || 0), y0], [r, y0 + 14], [r * .95, deck - 2], [r * 1.22, deck], [r * 1.22, deck + 1.5]], { color: C.ivory }); const q = o.up || 4; b.cyl('stone', r * .86, q, { pos: [0, deck, 0], color: C.cream }); b.at([0, deck + q, 0], () => b.spire({ r: r * .9, h, flare: .7, over: r * .25, color: o.c || C.royal, finialSize: r * .4 })); });
  const outer = [[10.5, 50, 6, 32, 20], [35, 43, 6, 25, 17], [58, 14, 7.5, 27, 16], [52, -28, 5.5, 40, 24], [24, -55, 6.5, 26, 18], [-14, -60, 5.5, 34, 20], [-46, -38, 7, 44, 26], [-61, 2, 6, 26, 18], [-39, 41, 7, 32, 22], [-10.5, 50, 6, 32, 20]];
  outer.forEach(([x, z, r, d, h]) => T(x, z, r, -16, d, h, { bat: 2.5 }));
  for (let i = 0; i < 9; i++) { const a = outer[i], c = outer[i + 1], L = Math.hypot(a[0] - c[0], a[1] - c[1]); b.along([a[0], 0, a[1]], [c[0], 0, c[1]], 1, () => b.box('stone', L, 33, 3, { pos: [0, -16, 0] })); }
  const slab = (P, y0, y1, m, c) => b.extrude(m, P.map(p => [p[0], -p[1]]), y1 - y0, { rot: [-Math.PI / 2, 0, 0], pos: [0, (y0 + y1) / 2, 0], color: c });
  slab(outer, 0, 8, 'cobble', C.ash);
  slab([[-12, 27], [12, 27], [34, 22], [44, 4], [41, -22], [22, -40], [-14, -42], [-34, -28], [-42, -4], [-34, 22]], 7, 20, 'stone', C.sand);
  b.box('stone', 18, 26, 12, { pos: [0, 8, 49] }); b.at([0, 34, 49], () => b.gable(18, 12, { h: 10, mat: 'scales', color: C.royal }));
  // halls
  const hall = (x, z, w, d, y0, h, rh, rot = 0, c = C.royal) => b.at({ pos: [x, y0, z], rot }, () => { b.box('stone', w, h, d, { color: C.cream }); b.extrude('stone', [[-w / 2, h], [w / 2, h], [0, h + rh * .95]], d - .3, { color: C.cream }); b.at([0, h, 0], () => b.gable(w, d, { h: rh, mat: 'scales', color: c, curve: .4 })); });
  hall(-18, 6, 17, 30, 20, 19, 19); hall(23, 9, 13, 28, 20, 14, 14, Math.PI / 2, C.midnight); hall(3, 7, 14, 14, 20, 30, 17); hall(0, -30, 14, 44, 20, 15, 15, Math.PI / 2, C.midnight);
  b.at([36, 20, -14], () => { b.cyl('stone', 7, 12); b.dome('scales', 7.4, 8, { pos: [0, 12, 0], color: C.azure, ribs: {}, finial: true }); });
  b.lathe('stone', [[19, 20], [16.5, 36]], { sides: 8, pos: [4, 0, -8], color: C.sand });
  // the keep
  b.at([4, 0, -8], () => { b.lathe('stone', [[9.6, 20], [8.8, 80], [10.8, 84], [10.8, 86.2]], { sides: 8 }); b.cyl('stone', 6.6, 12, { sides: 8, pos: [0, 84, 0], color: C.cream }); b.ring(8, 0, () => b.tube('stone', [[0, 95, 6.4], [0, 100, 8.0], [0, 106, 7.6], [0, 112, 5.4]], .5, { smooth: 10 })); b.lathe('crystal', [[0, 96], [3, 101], [3, 105], [0, 113]], { sides: 6, glow: 1 }); for (const q of [.5, -.6]) b.torus('metal', 12, .4, { pos: [0, 104, 0], rot: [Math.PI / 2 + q, .5, 0], color: C.gold }); b.cyl('stone', 6, 2, { pos: [0, 111.5, 0] }); b.at([0, 113, 0], () => b.spire({ r: 6, h: 33, flare: .75, over: 1.6, finialSize: 2.2 })); });
  T(-10, -13, 4.6, 20, 82, 28, { c: C.azure, up: 6 }); T(21, -12, 5, 20, 68, 27, { c: C.royal, up: 5 }); T(-5, 6, 3.4, 20, 62, 19, { c: C.azure }); T(14, 1, 3.4, 20, 52, 19, { c: C.midnight }); T(6, -23, 4.4, 20, 76, 26, { c: C.midnight });
  T(-30, -14, 4.6, 20, 54, 23); T(37, 4, 4.2, 20, 43, 20, { c: C.azure }); T(-14, -36, 3.8, 20, 50, 20, { c: C.azure }); T(24, -31, 4.2, 20, 57, 22); T(-29, 21, 2.6, 20, 42, 13, { c: C.azure }); T(-7, 21, 2.6, 20, 46, 13, { c: C.azure });
  b.box('stone', 13, 24, 6, { pos: [0, -16, 60] }); b.mirror(() => b.tube('stone', [[6, 5, 59], [12, 4, 61], [14.5, 2, 65], [12, -1, 70], [7, -2, 72]], 2.5, { smooth: 14 }));
}
