/** THINGS THAT MOVE ON FIXED PATHS: flying traffic, cargo drones, ships on the sea above, birds. All positions are pure functions of film time. */
import type { ShotId, V3 } from '../core/types';
import { LEVEL, SPINDLE, WALL } from '../core/canon';
import { Rng, hash2, lerp } from '../core/rng';
import { WHALE_BEAT, forward, whaleAt } from './hero';

export interface Path { pts: V3[]; len: number; cum: number[] }
const mk = (pts: V3[]): Path => { // Catmull-Rom, resampled every ~1/12 of a span
  const g = (i: number) => pts[Math.max(0, Math.min(pts.length - 1, i))], o: V3[] = [];
  for (let i = 0; i + 1 < pts.length; i++) for (let k = i ? 1 : 0; k <= 12; k++) { const u = k / 12, a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2); o.push([0, 1, 2].map(j => 0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u * u * u)) as V3); }
  const cum = [0]; for (let i = 1; i < o.length; i++) cum.push(cum[i - 1] + Math.hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1], o[i][2] - o[i - 1][2])); return { pts: o, len: cum[cum.length - 1], cum };
};
export function pathAt(p: Path, s: number): { p: V3; dir: V3 } {
  s = Math.max(0, Math.min(p.len - 1e-3, s)); let a = 0, b = p.cum.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (p.cum[m] <= s) a = m; else b = m; } const A = p.pts[a], B = p.pts[b], l = p.cum[b] - p.cum[a] || 1, k = (s - p.cum[a]) / l;
  return { p: [lerp(A[0], B[0], k), lerp(A[1], B[1], k), lerp(A[2], B[2], k)], dir: [(B[0] - A[0]) / l, (B[1] - A[1]) / l, (B[2] - A[2]) / l] };
}
/** one ordered lane. Vehicles keep `spacing` metres apart (a third of the slots are empty), all at one speed. `files` lanes side by side, `gap` metres apart */
export interface Lane { id: string; path: Path; speed: number; spacing: number; files: number; gap: number; fill: number; kind: 'cars' | 'freight'; /** cars bunch up and leave gaps: seen from far away, an even lane reads as a string of fairy lights */ loose?: boolean; seed: number; shots: ShotId[] }
const helix: V3[] = Array.from({ length: 25 }, (_, i) => { const a = i / 24 * Math.PI * 3.2 + 1.9, r = 235 - i * 1.5; return [SPINDLE.x + Math.cos(a) * r, 300 + i * 23, SPINDLE.z + Math.sin(a) * r] as V3; });
export const LANES: Lane[] = [
  { id: 'drop', path: mk([[-4.6, 97, 160], [-4.6, 96, 30], [-4.4, 94, -40], [-4.8, 94, -130], [-3, 96, -230], [-6, 120, -330], [-20, 170, -460]]), speed: 17, spacing: 23, files: 1, gap: 0, fill: 0.8, kind: 'cars', seed: 1, shots: [1, 3] }, // up the canyon, passing 6 m from the lens of shot 3
  { id: 'rim', path: mk([[-520, 184, -10], [-300, 176, -60], [-120, 168, -104], [0, 164, -117], [110, 166, -124], [230, 172, -176], [300, 177, -192], [470, 188, -215], [640, 198, -240]]), speed: 24, spacing: 20, files: 2, gap: 5.5, fill: 0.72, kind: 'cars', seed: 2, shots: [3] }, // over the canyon and under the Tether
  { id: 'crown', path: mk([[-1500, 330, 260], [-1000, 352, -60], [-560, 372, -330], [-120, 392, -560], [260, 420, -760], [540, 455, -960], [612, 498, -1262], [660, 520, -1700]]), speed: 42, spacing: 46, files: 2, gap: 9, fill: 0.75, kind: 'cars', loose: true, seed: 3, shots: [4, 5] }, // the artery: a string of lights below the whale, leading to the Crown
  { id: 'wall', path: mk(Array.from({ length: 15 }, (_, i) => { const a = -0.34 + i * 0.07, r = WALL.radius - 330; return [WALL.cx + r * Math.sin(a), 430 + 20 * Math.sin(i), WALL.cz - r * Math.cos(a)] as V3; })), speed: 38, spacing: 150, files: 1, gap: 0, fill: 0.5, kind: 'freight', seed: 4, shots: [4, 5] },
  { id: 'spindle', path: mk(helix), speed: 26, spacing: 52, files: 1, gap: 0, fill: 0.7, kind: 'cars', seed: 5, shots: [5] }, // slow climb round the stump: gives it size
];
export interface Vehicle { p: V3; dir: V3; seed: number; /** 0 car, 1 van, 2 bus, 3 freight */ type: number }
export function laneVehicles(l: Lane, t: number): Vehicle[] {
  const o: Vehicle[] = [], off = l.speed * t; const i0 = Math.ceil(-off / l.spacing), i1 = Math.floor((l.path.len - off) / l.spacing);
  for (let f = 0; f < l.files; f++) for (let i = i0; i <= i1; i++) { const h = hash2(i, l.seed * 97 + f); if (h > l.fill * (l.kind === 'freight' ? 0.3 + 1.4 * hash2(Math.floor(i / 4), l.seed * 11) : l.loose ? [0.08, 0.5, 1.3, 1.2][Math.floor(4 * hash2(Math.floor((i + 2 * f) / 4), l.seed * 11 + f))] : 1)) continue; /* freight runs in loose convoys with long gaps, not as an even string of lamps */ const s = i * l.spacing + off + (hash2(i, l.seed * 131 + f) - 0.5) * l.spacing * (l.kind === 'freight' || l.loose ? 0.7 : 0.35) + f * l.spacing * 0.4; if (s < 0 || s > l.path.len) continue; const q = pathAt(l.path, s), n = Math.hypot(q.dir[0], q.dir[2]) || 1, e = (f - (l.files - 1) / 2) * l.gap; o.push({ p: [q.p[0] - q.dir[2] / n * e, q.p[1] + f * 1.2 + (l.kind === 'freight' ? (hash2(i, l.seed * 53) - 0.5) * 34 : 0) /* no two at one height: from afar they made a ruled row of lamp pairs */, q.p[2] + q.dir[0] / n * e], dir: q.dir, seed: Math.floor(h * 1e6), type: l.kind === 'freight' ? 3 : hash2(i, 7 + f) < 0.7 ? 0 : hash2(i, 7 + f) < 0.92 ? 1 : 2 }); }
  return o;
}
/** cargo drones with slung loads: slower, alone, each on its own loop between two roofs */
export const DRONES: { path: Path; speed: number; phase: number; seed: number; shots: ShotId[] }[] = [
  { path: mk([[-60, 150, -150], [-10, 138, -118], [30, 134, -96], [90, 156, -60]]), speed: 7, phase: 20, seed: 1, shots: [3] }, { path: mk([[70, 292, 120], [120, 300, 150], [190, 306, 120], [260, 318, 40]]), speed: 9, phase: 40, seed: 2, shots: [4] },
  { path: mk([[250, 300, -60], [214, 286, -160], [140, 280, -300], [60, 300, -480]]), speed: 11, phase: 90, seed: 3, shots: [4] }, { path: mk([[-1960, 1290, 2700], [-1880, 1306, 2655], [-1800, 1316, 2620], [-1690, 1322, 2590]]), speed: 11, phase: 0, seed: 4, shots: [5] },
];
/** s along the path; the loop is long enough that no drone turns round inside its shot */
export const droneAt = (i: number, t: number) => { const d = DRONES[i]; return pathAt(d.path, (d.speed * (t - 12) + d.phase) % d.path.len); };

/** ships on the ocean behind the Wall, moving along the arc. back = metres behind the inner crest line. From below you see only their mast and deck lights over the edge */
export interface Ship { a0: number; back: number; speed: number; length: number; deck: number; mast: number; seed: number; shots: ShotId[] }
export const SHIPS: Ship[] = [
  { a0: -0.02, back: 150, speed: 7, length: 240, deck: 78, mast: 96, seed: 1, shots: [4, 5] }, { a0: 0.17, back: 170, speed: -6, length: 190, deck: 74, mast: 92, seed: 2, shots: [4, 5] }, { a0: 0.36, back: 160, speed: 6, length: 260, deck: 80, mast: 100, seed: 3, shots: [5] },
  { a0: 0.09, back: 2500, speed: 8, length: 280, deck: 30, mast: 52, seed: 4, shots: [5] }, { a0: 0.29, back: 3600, speed: -9, length: 300, deck: 30, mast: 55, seed: 5, shots: [5] }, { a0: 0.48, back: 5200, speed: 8, length: 260, deck: 28, mast: 50, seed: 6, shots: [5] },
];
export function shipAt(s: Ship, t: number): { p: V3; heading: number } { const r = WALL.radius + s.back, a = s.a0 + s.speed * t / r; return { p: [WALL.cx + r * Math.sin(a), LEVEL.ocean, WALL.cz - r * Math.cos(a)], heading: a + (s.speed > 0 ? Math.PI / 2 : -Math.PI / 2) }; }

/** gull flocks: centre path + per-bird offsets. They give the big things their size */
export const FLOCKS: { from: V3; to: V3; t0: number; t1: number; count: number; spread: number; seed: number; shots: ShotId[] }[] = [
  { from: [96, 296, 60], to: [232, 312, -30], t0: 17, t1: 23, count: 11, spread: 16, seed: 1, shots: [4] }, { from: [-1880, 1240, 2230], to: [-1790, 1322, 2180], t0: 23, t1: 30, count: 9, spread: 22, seed: 2, shots: [5] }, { from: [30, 168, -150], to: [-50, 176, -120], t0: 12, t1: 17, count: 8, spread: 14, seed: 3, shots: [3] },
];
export function birdAt(f: number, i: number, t: number): { p: V3; flap: number } { const F = FLOCKS[f], k = (t - F.t0) / (F.t1 - F.t0), h = (j: number) => hash2(i * 13 + j, F.seed * 71) - 0.5; return { p: [0, 1, 2].map(j => lerp(F.from[j], F.to[j], k) + h(j) * F.spread * (j === 1 ? 0.5 : 1.6) + Math.sin(t * (0.5 + 0.3 * h(5)) + h(6) * 9) * 1.6) as V3, flap: Math.sin(t * (17 + 5 * h(7)) + h(8) * 6) }; }

/** points down the whale's spine for lights, clearance tests and the blockout: k from +1 (nose) to -1 (tail flukes) */
export function whaleSpine(t: number, k: number): V3 { const w = whaleAt(t), f = forward(w.heading, w.pitch), b = 2 * Math.PI * t / WHALE_BEAT, a = Math.max(0, 0.25 - k), wave = 26 * a * a * Math.sin(b - 1.9 * a); return [w.pos[0] + f[0] * 150 * k, w.pos[1] + f[1] * 150 * k + wave, w.pos[2] + f[2] * 150 * k]; }
/** body half-width / half-height in metres at spine position k */
export const whaleRadius = (k: number): [number, number] => { const u = (1 - k) / 2, r = 27 * Math.pow(Math.sin(Math.PI * Math.min(1, Math.pow(u, 0.62) * 0.985 + 0.012)), 0.85) + 2.2; return [r * 1.02, r]; };
