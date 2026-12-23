/** THE ROPEWALKS: pylons in the southern flats where the elevator's cable was spun, strand by strand, over great wheels. Dead since the snap; a few families live on the heads. Foreground of shot 5, so the top hundred metres carry the detail. */
import { GeoBuilder } from '../core/kit';
import { MAT } from '../core/canon';
import type { V3 } from '../core/types';
import { CORAL, Rng, SODIUM, TUNG, bandS, beam, bx, flat, hexT, lamp, lattice, lerp, mulT, rect, scaleP, walls, type P2, type T3 } from './util';

export interface Rope { /** world points where strands leave the wheel */ a: V3; id: number }
interface Glint { p: V3; w: number; r: number; c: 'sodium' | 'tungsten' | 'ember' }
const CONC: T3[] = [[0.62, 0.61, 0.57], [0.54, 0.55, 0.53], [0.66, 0.63, 0.57], [0.5, 0.51, 0.5], [0.58, 0.57, 0.52]], STEEL = hexT('#6d5546'), OLD = hexT('#5a4438');

/** a spinning wheel seen face on: grooved rim, inner ring, crossed spokes, hub. from..to in turns when part of it has fallen */
function wheel(b: GeoBuilder, c: V3, R: number, r: Rng, from = 0, to = 1) {
  const full = to - from >= 1, n = Math.round(44 * (to - from)), P = (rad: number, z: number, k: number): V3 => { const q = lerp(from, to, k) * Math.PI * 2; return [c[0] + Math.cos(q) * rad, c[1] + Math.sin(q) * rad, c[2] + z]; }, ring = (rad: number, z: number, t: number, seg = 6) => { const p: V3[] = []; for (let i = 0; i < (full ? n : n + 1); i++) p.push(P(rad, z, i / n)); b.tube(p, t, seg, { closed: full, caps: !full }); };
  b.set({ mat: MAT.rustMetal, tint: STEEL, grime: 0.7 }); ring(R, -1.5, 0.75); ring(R, 1.5, 0.75); ring(R - 1.3, 0, 1.15); ring(R * 0.62, 0, 0.5, 5); const s = 11;
  for (let i = 0; i < s; i++) { const k = (i + 0.5) / s; if (!full && r.chance(0.2)) continue; const o = 0.035; for (const z of [-1.7, 1.7]) { const a = P(2.6, z, k + (z > 0 ? o : -o)), e = P(R - 1.2, z * 0.35, k); beam(b, a, e, 0.75, 0.6); } if (!full && r.chance(0.35)) { const e = P(R - 1, 0, k); beam(b, e, [e[0] + r.range(-2, 2), e[1] - r.range(4, 9), e[2] + 1], 0.35); } }
  b.set({ mat: MAT.bareSteel, tint: '#5d5a56' }); b.cyl([c[0], c[1], c[2] - 5], [c[0], c[1], c[2] + 5], 2.3, 2.3, 14); b.cyl([c[0], c[1], c[2] - 2.4], [c[0], c[1], c[2] + 2.4], 3.6, 3.6, 14);
}
/** steel A-frames in front of and behind a wheel, with a walkway round the bearing */
function yoke(b: GeoBuilder, x: number, y0: number, yc: number, R: number, r: Rng) {
  b.set({ mat: MAT.paintedMetal, tint: '#74503a', grime: 0.9 }); for (const z of [-5.4, 5.4]) { for (const e of [-1, 1]) { beam(b, [x + e * R * 0.62, y0, z * 1.5], [x + e * 1.4, yc + 2, z], 2, 1.7); beam(b, [x + e * R * 0.36, lerp(y0, yc, 0.42), z * 1.3], [x - e * R * 0.2, lerp(y0, yc, 0.68), z * 1.15], 0.8); } beam(b, [x - R * 0.36, lerp(y0, yc, 0.42), z * 1.3], [x + R * 0.36, lerp(y0, yc, 0.42), z * 1.3], 1.1); b.box([x, yc, z], [5.6, 4.6, 2.2]); b.box([x, yc - 3, z + Math.sign(z) * 1.8], [11, 0.3, 2.6]); }
  b.set({ mat: MAT.rustMetal, tint: OLD }); b.railing([x - 5.4, yc - 2.8, 8.4], [x + 5.4, yc - 2.8, 8.4], { h: 1.2, post: 1.8, bars: 2, r: 0.07 }); void r;
}
/** strands that ran over the wheel and now hang */
function hanging(b: GeoBuilder, c: V3, R: number, side: number, len: number, n: number, r: Rng) {
  for (let i = 0; i < n; i++) { b.set({ mat: MAT.cableSkin, tint: mulT([0.42, 0.42, 0.42], r.range(0.7, 1.2)) }); const z = c[2] + (i / Math.max(1, n - 1) - 0.5) * 2.4, L = len * r.range(0.35, 1), p: V3[] = []; for (let k = 0; k <= 8; k++) { const q = Math.PI / 2 - side * k / 8 * Math.PI / 2; p.push([c[0] + Math.cos(q) * (R + 1), c[1] + Math.sin(q) * (R + 1), z]); } const dx = r.gauss(0, 2.4), dz = r.range(1, 6); for (let k = 1; k <= 7; k++) { const u = k / 7; p.push([c[0] + side * (R + 1) + dx * u * u, c[1] - L * u, z + dz * u * u]); } b.tube(p, r.range(0.28, 0.5), 5); }
}
/** a hut on the head: tin, tarp, one warm window, a pipe */
function shack(b: GeoBuilder, x: number, y: number, z: number, r: Rng, lit: boolean, L: Glint[]) {
  const w = r.range(4, 7), h = r.range(2.6, 3.4), d = r.range(3.4, 5); b.at([x, y, z], () => { b.set({ mat: r.pick([MAT.corrugated, MAT.wood, MAT.paintedMetal]), tint: r.pick(['#6b5a48', '#4f5f5a', '#7a4a34', '#6e6a5c']), grime: 0.8 }); bx(b, 0, 0, 0, w, h, d); b.set({ mat: MAT.corrugated, tint: '#5e5a52' }); b.quad([-w / 2 - .5, h - 0.1, d / 2 + 0.9], [w / 2 + .5, h - 0.1, d / 2 + 0.9], [w / 2 + .5, h + 0.9, -d / 2 - .3], [-w / 2 - .5, h + 0.9, -d / 2 - .3]); b.cyl([w * 0.3, h, -d * 0.2], [w * 0.3, h + 2.2, -d * 0.2], 0.16, 0.16, 6);
    b.window([-w * 0.3, 1, d / 2 + 0.04], [1, 0, 0], [0, 1, 0], w * 0.36, 1.1, { lit: lit ? 1 : 0 }); if (lit) { lamp(b, [w * 0.32, h - 0.4, d / 2 + 0.7], 0.34, r.chance(0.6) ? TUNG : SODIUM, 26); L.push({ p: b.toWorld([w * 0.32, h - 0.6, d / 2 + 1.6]), w: 90, r: 0.6, c: 'tungsten' }); } if (r.chance(0.5)) { b.set({ mat: MAT.plastic, tint: '#3c5560' }); b.cyl([-w / 2 - 1.2, 0, 0.6], [-w / 2 - 1.2, 1.7, 0.6], 0.8, 0.8, 10); } }, r.range(-0.3, 0.3));
}

/** local frame: +z towards the camera of shot 5, y = 0 the ground. Nothing but masts and jibs rises above H */
export function ropewalk(b: GeoBuilder, w: number, d: number, H: number, id: number, L: Glint[]): Rope[] {
  const r = new Rng(`ropewalk${id}`), tint = CONC[id % 5], R = [21, 19, 13.5, 0, 24][id % 5], ys = R ? H - 2 * R - 21 : H - 34, out: Rope[] = [], legW = w * 0.27, legX = w * 0.35, lean = r.range(-0.02, 0.02) * w, c = (k: number) => mulT(tint, k);
  // legs: two battered slabs with buttress ribs, lifts of concrete, slots; stained from every ledge
  const tops = id % 5 === 3 ? [ys + 26, ys - 46] : [ys, ys];
  [-1, 1].forEach((e, q) => { const T = tops[q], n = 14, P = (y: number): P2[] => { const k = 1.34 - 0.34 * Math.min(1, y / (H * 0.82)); return rect(legW * k, d * 0.62 * k, e * legX + lean * y / H, 0); };
    for (let i = 0; i < n; i++) { const a = 1 - (1 - i / n) ** 1.7, z = 1 - (1 - (i + 1) / n) ** 1.7, y0 = T * a, y1 = T * z; b.set({ mat: MAT.stainedConcrete, tint: c(r.range(0.82, 1.12)), grime: 0.75 }); walls(b, P(y0), y0, P(y1), y1, null, j => j % 2 === 0 && r.chance(0.55) ? { style: 9, bay: 6.4, floor: 7.5, lit: i > 10 ? 0.02 : 0 } : null); bandS(b, P(y1), y1 - 1.7, 0.9, 1.7); }
    for (const f of [-0.5, 0, 0.5]) { b.set({ mat: MAT.stainedConcrete, tint: c(0.94), grime: 0.8 }); const A = P(0), B = P(T), x0 = e * legX + f * (A[1][0] - A[0][0]), x1 = e * legX + lean + f * (B[1][0] - B[0][0]); beam(b, [x0, 0, A[0][1] + 0.6], [x1, T - (f ? 0 : 30), B[0][1] + 0.6], f ? 3.2 : 1.8, 3.4); }
    flat(b, P(T), T); });
  // cross walls: deep where the machinery stood, thin between. One has dropped a corner
  const mid = legX * 2 - legW + 2, lost = r.int(1, 3); for (let k = 0; k < 6; k++) { const y = ys - 40 - k * r.range(58, 84), h = k % 2 ? 5 : 13; if (y < 60) break; b.set({ mat: MAT.stainedConcrete, tint: c(r.range(0.75, 0.95)), grime: 0.8 }); b.at([lean * y / H, y, 0], () => { b.box([0, 0, 0], [mid + 2, h, d * 0.5]); b.box([0, h / 2 + 0.5, d * 0.25], [mid, 1, 1]); if (k % 2 === 0) { b.set({ mat: MAT.rustMetal, tint: STEEL }); for (let q = 0; q < 5; q++) b.cyl([(q - 2) * mid * 0.17, h / 2, d * 0.14], [(q - 2) * mid * 0.17, h / 2, d * 0.14 + 6], 1.7, 1.7, 10); } }, 0, 0, k === lost ? r.sign() * 0.05 : 0); }
  // guide strands in the slot between the legs
  for (let q = 0; q < 9; q++) { const x = lerp(-0.42, 0.42, q / 8) * mid + r.gauss(0, 0.5), y1 = ys - 2, y0 = r.chance(0.35) ? ys - r.range(40, 260) : 120; b.set({ mat: MAT.cableSkin, tint: [0.4, 0.4, 0.4] }); b.tube([[x, y1, d * 0.29], [x + r.gauss(0, 0.6), lerp(y1, y0, 0.5), d * 0.3 + r.range(0, 2)], [x + r.gauss(0, 1.6), y0, d * 0.3 + r.range(0, 5)]], 0.42, 5); }
  // the head
  if (R) {
    b.at([lean, ys, 0], () => { b.set({ mat: MAT.stainedConcrete, tint: c(1.02), grime: 0.7 }); b.box([0, 7, 0], [w * 0.99, 14, d * 0.78]); b.set({ tint: c(0.86) }); b.box([0, 1.4, 0], [w * 1.03, 2.8, d * 0.84]); b.box([0, 14.6, 0], [w * 1.05, 1.6, d * 0.9]); for (let q = 0; q < 13; q++) if (q !== 5) b.box([lerp(-0.47, 0.47, q / 12) * w, 8.4, d * 0.4], [1.5, 10.6, 1.8]);
      const Y = 15.4, zf = d * 0.45; b.set({ mat: MAT.stainedConcrete, tint: c(0.9) }); for (const e of [-1, 1]) { const a = -0.52 * w, g = r.range(-0.1, 0.25) * w; b.box([(a + g) / 2, Y + 0.7, e * zf], [g - a, 1.4, 0.7]); b.box([(g + 6 + 0.52 * w) / 2, Y + 0.7, e * zf], [0.52 * w - g - 6, 1.4, 0.7]); b.set({ mat: MAT.rustMetal, tint: OLD }); b.railing([g, Y, e * zf], [g + 6, Y, e * zf], { h: 1.2, post: 2, bars: 2, r: 0.06 }); b.set({ mat: MAT.stainedConcrete, tint: c(0.9) }); b.box([e * w * 0.522, Y + 0.7, 0], [0.7, 1.4, d * 0.9]); }
      const wx = id % 5 === 2 ? [-w * 0.24, w * 0.2] : [r.range(-0.1, 0.1) * w]; wx.forEach((x, i) => { const RR = i ? R * 0.86 : R, yc = Y + RR + 4.4, C: V3 = [x, yc, 0]; if (id % 5 === 1) wheel(b, C, RR, r, 0.05, 0.62); else b.at(C, () => wheel(b, [0, 0, 0], RR, r), r.range(-0.05, 0.05)); yoke(b, x, Y, yc, RR, r); if (id % 5 !== 1) { hanging(b, C, RR, 1, 150, 5, r); hanging(b, C, RR, -1, 90, 4, r); } out.push({ a: b.toWorld([x, yc + RR + 1, 0]), id }, { a: b.toWorld([x + RR + 1, yc, 1]), id }); });
      // machine house, winch drums, stair head, pipes, tanks
      const hx = id % 2 ? -w * 0.36 : w * 0.37, P = rect(w * 0.2, d * 0.5, hx, -d * 0.1); b.set({ mat: MAT.concrete, tint: c(0.8), grime: 0.8 }); walls(b, P, Y, P, Y + 12, { style: 5, bay: 4, floor: 6, lit: 0.05 }); bandS(b, P, Y + 11.4, 0.6, 1.4); flat(b, P, Y + 12); b.set({ mat: MAT.corrugated, tint: '#5b4a40' }); bx(b, hx - 2, Y + 12, -d * 0.16, w * 0.1, 5, d * 0.22); for (let q = 0; q < 3; q++) { b.set({ mat: MAT.rustMetal, tint: STEEL }); b.cyl([-hx * 0.96 + q * 6 - 6, Y + 3.2, -d * 0.3], [-hx * 0.96 + q * 6 - 6, Y + 3.2, -d * 0.3 + 8], 2.8, 2.8, 14); bx(b, -hx * 0.96 + q * 6 - 6, Y, -d * 0.3 + 4, 3, 1.4, 9); }
      b.set({ mat: MAT.rustMetal, tint: '#6b4a38' }); b.pipe([[-w * 0.47, Y + 0.7, d * 0.3], [w * 0.1, Y + 0.7, d * 0.3], [w * 0.1, Y + 0.7, -d * 0.36], [w * 0.46, Y + 0.7, -d * 0.36]], 0.5, { seg: 6 }); for (let q = 0; q < 26; q++) { const x = r.range(-0.48, 0.48) * w, z = r.range(-0.4, 0.4) * d; b.set({ mat: r.pick([MAT.concrete, MAT.rustMetal, MAT.tarp, MAT.wood]), tint: r.pick(['#5b564c', '#6b4a38', '#3f4a4a', '#6a5a44']) }); b.at([x, Y, z], () => bx(b, 0, 0, 0, r.range(0.8, 3), r.range(0.4, 1.6), r.range(0.8, 2.4)), r.range(0, 3)); }
      const n = id % 5 === 1 ? 5 : id % 5 === 4 ? 2 : 4; for (let q = 0; q < n; q++) shack(b, -hx * 0.9 + r.range(-0.12, 0.12) * w, Y, lerp(0.02, 0.36, q / n) * d + 2, r, r.chance(0.7), L);
      // a jib crane left standing, an aerial, a mast with the only official light
      const jx = -Math.sign(hx) * w * 0.44; b.set({ mat: MAT.paintedMetal, tint: '#7d6238', grime: 0.9 }); lattice(b, [jx, Y, -d * 0.3], [jx, Y + 24, -d * 0.3], 2.4, 9, 0.32); lattice(b, [jx, Y + 22, -d * 0.3], [jx - Math.sign(jx) * -19, Y + 29, -d * 0.3 + 4], 1.5, 9, 0.24, 0.5); b.set({ mat: MAT.bareSteel, tint: '#55524e' }); b.cable([jx + Math.sign(jx) * 18, Y + 28.6, -d * 0.3 + 4], [jx + Math.sign(jx) * 18.4, Y + 6, -d * 0.3 + 4], 0.3, 0.09, 3, 3);
      lattice(b, [hx, Y + 12, -d * 0.2], [hx, Y + 12 + 26, -d * 0.2], 1.3, 10, 0.2, 0.4); if (id % 5 !== 2) lamp(b, [hx, Y + 39, -d * 0.2], 0.9, CORAL, 24, 0.37); for (const e of [-3, 4]) { b.set({ mat: MAT.bareSteel, tint: '#77736c' }); b.cyl([hx + e, Y + 12, d * 0.05], [hx + e, Y + 12 + r.range(5, 10), d * 0.05], 0.12, 0.06, 5); } });
  } else { // the broken one: a leg snapped short, a floor hanging, rods bent over like reeds
    const T = tops[0]; b.set({ mat: MAT.stainedConcrete, tint: c(0.8), grime: 0.9 }); for (let q = 0; q < 9; q++) bx(b, -legX + lerp(-0.45, 0.45, q / 8) * legW, T - 1, r.range(-0.25, 0.25) * d, legW * 0.13, r.range(1, 9), d * r.range(0.1, 0.3)); for (let q = 0; q < 7; q++) bx(b, legX + lerp(-0.42, 0.42, q / 6) * legW, tops[1] - 1, r.range(-0.2, 0.2) * d, legW * 0.16, r.range(2, 13), d * r.range(0.15, 0.4));
    b.at([lerp(-legX, legX, 0.42), T - 58, 0], () => b.box([0, 0, 0], [mid * 0.94, 9, d * 0.5]), 0, 0, -0.42); b.set({ mat: MAT.rustMetal, tint: OLD }); for (const [x, y, n] of [[-legX, T, 26], [legX, tops[1], 34]] as const) for (let q = 0; q < n; q++) { const X = x + r.range(-0.5, 0.5) * legW, Z = r.range(-0.3, 0.3) * d, h = r.range(4, 15), k = r.range(-6, 9); b.tube([[X, y - 2, Z], [X + k * 0.12, y + h * 0.6, Z + 0.4], [X + k * 0.5, y + h, Z + 1], [X + k, y + h * r.range(0.7, 1), Z + 2]], 0.24, 4); }
    b.set({ mat: MAT.bareSteel, tint: '#55524e' }); lattice(b, [-legX, T, -d * 0.1], [-legX + 3, T + 30, -d * 0.1], 2, 9, 0.3, 0.5); lamp(b, [-legX + 3, T + 31, -d * 0.1], 0.9, CORAL, 24, 0.37); shack(b, -legX, T, d * 0.12, r, true, L); out.push({ a: b.toWorld([-legX, T - 3, d * 0.2]), id });
  }
  void scaleP; return out;
}
/** the ropes that still cross from tower to tower: long sagging lines, washing and lanterns on one of them */
export function ropes(get: (x: number, z: number) => GeoBuilder, R: Rope[]) {
  const r = new Rng('ropes'), by = (id: number) => R.filter(x => x.id === id); const span = (i: number, j: number, n: number, sag: number, lanterns = false) => { const A = by(i)[0], B = by(j)[0]; if (!A || !B) return; for (let q = 0; q < n; q++) { const a: V3 = [A.a[0] + q * 0.8, A.a[1] - q * 1.1, A.a[2] + q * 0.7], c: V3 = [B.a[0] + q * 0.7, B.a[1] - q * 1.2, B.a[2] + q * 0.8], b = get((a[0] + c[0]) / 2, (a[2] + c[2]) / 2); b.set({ mat: MAT.cableSkin, tint: [0.42, 0.42, 0.42], grime: 0.5 }); const s = sag * (1 + q * 0.09 + r.range(-.04, .04)); b.cable(a, c, s, q === 0 ? 0.75 : 0.42, 34, 6);
    if (lanterns && q === 1) for (let k = 5; k < 30; k++) if (r.chance(0.6)) { const t = k / 34, y = lerp(a[1], c[1], t) - s * 4 * t * (1 - t); lamp(b, [lerp(a[0], c[0], t), y - 1.4, lerp(a[2], c[2], t)], 0.6, r.chance(0.7) ? TUNG : SODIUM, 14); } } };
  span(0, 1, 3, 46); span(0, 2, 4, 52, true); span(2, 4, 3, 40); span(1, 3, 2, 58); span(2, 1, 2, 70);
}
