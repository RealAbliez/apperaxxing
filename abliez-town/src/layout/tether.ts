/**
 * THE TETHER: the fallen cable as a curve, what holds it up, where its skin is torn, and the railway inside.
 * `s` is always metres along the centreline from the socket on the Spindle (s = 0) to the drowned end in Lowtide (s = TETHER_LENGTH).
 * Local frame at s: t = along (+s), side = horizontal, to the right when looking along +s (this is the south-west side, the one every camera sees), up = side x t.
 * Angles round the tube are in degrees: 0 = side, 90 = up, -90 = underside, 180 = the hidden north-east side.
 */
import type { ShotId, V3 } from '../core/types';
import { TETHER } from '../core/canon';
import { Rng, clamp, lerp } from '../core/rng';

/** canon up to the Drop. South of it the cable is hung over two more dead towers and rises toward the shot 5 camera before it drops into the drowned flats (canon.ts still has the older, lower tail) */
const P: V3[] = [...TETHER.path.slice(0, 9), [304, 306, 240], [384, 408, 470], [398, 470, 740], [330, 14, 1060]], sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
/** centripetal Catmull-Rom through the canon points: no loops, no overshoot */
function rawAt(i: number, u: number): V3 {
  const g = (k: number): V3 => k < 0 ? [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1], 2 * P[0][2] - P[1][2]] : k >= P.length ? sub([2 * P[P.length - 1][0], 2 * P[P.length - 1][1], 2 * P[P.length - 1][2]], P[P.length - 2]) : P[k];
  const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), t0 = 0, t1 = t0 + Math.sqrt(len(sub(b, a))), t2 = t1 + Math.sqrt(len(sub(c, b))), t3 = t2 + Math.sqrt(len(sub(d, c))), t = lerp(t1, t2, u), o: V3 = [0, 0, 0];
  for (let k = 0; k < 3; k++) {
    const A1 = ((t1 - t) * a[k] + (t - t0) * b[k]) / (t1 - t0), A2 = ((t2 - t) * b[k] + (t - t1) * c[k]) / (t2 - t1), A3 = ((t3 - t) * c[k] + (t - t2) * d[k]) / (t3 - t2), B1 = ((t2 - t) * A1 + (t - t0) * A2) / (t2 - t0), B2 = ((t3 - t) * A2 + (t - t1) * A3) / (t3 - t1);
    o[k] = ((t2 - t) * B1 + (t - t1) * B2) / (t2 - t1);
  } return o;
}
const N = 40, TAB: { s: number; p: V3 }[] = []; { let s = 0, q: V3 | null = null; for (let i = 0; i + 1 < P.length; i++) for (let k = i ? 1 : 0; k <= N; k++) { const p = rawAt(i, k / N); if (q) s += len(sub(p, q)); TAB.push({ s, p }); q = p; } }
export const TETHER_RADIUS = TETHER.radius;
export const TETHER_LENGTH = TAB[TAB.length - 1].s;
/** centreline point at arc length s */
export function tetherAt(s: number): V3 {
  s = clamp(s, 0, TETHER_LENGTH); let a = 0, b = TAB.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (TAB[m].s <= s) a = m; else b = m; }
  const A = TAB[a], B = TAB[b], k = (s - A.s) / (B.s - A.s || 1); return [lerp(A.p[0], B.p[0], k), lerp(A.p[1], B.p[1], k), lerp(A.p[2], B.p[2], k)];
}
export interface TetherFrame { p: V3; t: V3; side: V3; up: V3 }
export function tetherFrame(s: number): TetherFrame {
  const t = norm(sub(tetherAt(s + 4), tetherAt(s - 4))), h = Math.hypot(t[0], t[2]) || 1, side: V3 = [-t[2] / h, 0, t[0] / h];
  return { p: tetherAt(s), t, side, up: [side[1] * t[2] - side[2] * t[1], side[2] * t[0] - side[0] * t[2], side[0] * t[1] - side[1] * t[0]] };
}
/** point at angle `deg` round the tube and radius r */
export function tetherPoint(s: number, deg: number, r = TETHER_RADIUS): V3 { const f = tetherFrame(s), c = Math.cos(deg * Math.PI / 180) * r, u = Math.sin(deg * Math.PI / 180) * r; return [f.p[0] + f.side[0] * c + f.up[0] * u, f.p[1] + f.side[1] * c + f.up[1] * u, f.p[2] + f.side[2] * c + f.up[2] * u]; }
/** nearest centreline point in plan view: d = horizontal distance, y = centreline height there */
export function tetherNear(x: number, z: number): { s: number; d: number; y: number } {
  let m = 1e18, r = TAB[0]; for (const q of TAB) { const e = (q.p[0] - x) ** 2 + (q.p[2] - z) ** 2; if (e < m) { m = e; r = q; } } return { s: r.s, d: Math.sqrt(m), y: r.p[1] };
}
/** s where the centreline passes over x = 0, the middle of the Drop */
export const S_DROP = (() => { let r = 0; for (const q of TAB) if (q.p[0] < 0) r = q.s; return r; })();

/** crushed and rebuilt towers that carry the cable. topY is the bottom of the saddle: the tube sinks about 6 m into it */
export interface Pier { id: number; s: number; x: number; z: number; w: number; d: number; yaw: number; topY: number; seed: number }
export const TETHER_PIERS: Pier[] = ([[-1160, 58, 50, -5], [-890, 52, 46, 4], [-652, 50, 54, -4], [-398, 46, 48, 6], [-214, 36, 44, -2], [-86, 40, 38, 5], [66, 52, 46, -3], [300, 66, 54, 4], [668, 92, 78, -5]] as const).map(([z, w, d, off], i) => {
  let s = 0; for (const q of TAB) if (q.p[2] < z) s = q.s; const f = tetherFrame(s);
  return { id: i, s, x: f.p[0] + f.side[0] * off, z: f.p[2] + f.side[2] * off, w, d, yaw: Math.atan2(f.t[0], -f.t[2]) + (i % 2 ? 0.12 : -0.09), topY: f.p[1] - TETHER_RADIUS + 6, seed: 900 + i };
});

/** a torn window in the skin: from s0 to s1 metres, from angle a0 to a1 degrees. kind says what glows inside */
export interface Tear { s0: number; s1: number; a0: number; a1: number; kind: 'rooms' | 'bar' | 'rail' | 'ribs' | 'market' | 'dark'; /** 0..1 how brightly it is lived in */ glow: number; seed: number; hero?: boolean; shots: ShotId[] }
export const TETHER_TEARS: Tear[] = (() => {
  const S = S_DROP, T: Tear[] = [
    // over the Drop, composed for shot 3 (seen from below and from the south) and shot 1
    { s0: S - 74, s1: S - 22, a0: -118, a1: -34, kind: 'rail', glow: 0.8, seed: 1, hero: true, shots: [1, 3] },
    { s0: S - 12, s1: S + 46, a0: -96, a1: -8, kind: 'rail', glow: 1, seed: 2, hero: true, shots: [1, 3, 5] },
    { s0: S - 58, s1: S - 8, a0: -14, a1: 38, kind: 'rooms', glow: 0.9, seed: 3, hero: true, shots: [1, 3, 5] },
    { s0: S + 60, s1: S + 128, a0: -112, a1: -30, kind: 'rail', glow: 0.7, seed: 4, hero: true, shots: [1, 3] },
    { s0: S + 66, s1: S + 112, a0: -12, a1: 44, kind: 'bar', glow: 1, seed: 5, hero: true, shots: [1, 5] },
    { s0: S - 168, s1: S - 96, a0: -70, a1: 26, kind: 'market', glow: 0.9, seed: 6, hero: true, shots: [1, 3, 5] },
    { s0: S - 296, s1: S - 206, a0: -48, a1: 52, kind: 'rooms', glow: 0.8, seed: 7, hero: true, shots: [1, 3, 5] },
  ]; const r = new Rng('tears');
  // the rest of its length: long tears with quiet black skin between, thinning toward the steep part under the Spindle
  const wild = (s: number, end: number) => { while (s < end) { const L = r.range(34, 96), c = r.range(-38, 34), h = r.range(26, 52); if (s + L < S - 306 || s > S + 140) T.push({ s0: s, s1: s + L, a0: c - h, a1: c + h, kind: r.weighted([['rooms', 5], ['ribs', 2], ['bar', 1], ['rail', 2], ['dark', 1]] as const), glow: r.range(0.35, 1), seed: 10 + T.length, shots: s < S ? [1, 3, 5] : [5] }); s += L + r.range(26, 120); } return s; };
  const tail = wild(330, 2998);
  for (let s = 60; s < 330; s += r.range(60, 110)) T.push({ s0: s, s1: s + r.range(16, 40), a0: r.range(-60, -20), a1: r.range(0, 50), kind: 'ribs', glow: r.range(0.1, 0.4), seed: 60 + T.length, shots: [1, 5] });
  wild(tail, TETHER_LENGTH - 90); // the raised tail, added last so that everything above it keeps its place
  return T;
})();

/** The railway: single track low on the south-west side, so it shows through the underside tears. `off` = [side, up] of the rail head from the centreline */
export const TRAIN = { cars: 7, carLength: 14, gap: 0.9, width: 2.7, height: 3.3, speed: 24, off: [10, -20] as [number, number] };
export const TRAIN_LENGTH = TRAIN.cars * (TRAIN.carLength + TRAIN.gap);
/** s of the train's nose. It comes down the cable; at t = 15.6 its middle is exactly over the Drop */
export const trainNose = (t: number) => S_DROP + TRAIN_LENGTH / 2 + TRAIN.speed * (t - 15.6);
/** centre of car i (0 = first) at rail-head height, and its frame */
export function trainCar(i: number, t: number): TetherFrame { const f = tetherFrame(trainNose(t) - (i + 0.5) * (TRAIN.carLength + TRAIN.gap)), [a, b] = TRAIN.off; return { ...f, p: [f.p[0] + f.side[0] * a + f.up[0] * b, f.p[1] + f.side[1] * a + f.up[1] * b, f.p[2] + f.side[2] * a + f.up[2] * b] }; }
