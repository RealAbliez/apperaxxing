/**
 * THE CITY FABRIC AND THE CROWN: a few thousand lots with their own grain by district, heights shaped for the five cameras, and which shot sees which lot.
 * Lot frame: centre (x, z), yaw = clockwise from north; w runs across (local right), d along (local forward). y0 = foot, h = height above y0.
 */
import type { ShotId, V3 } from '../core/types';
import { ALL_SHOTS } from '../core/types';
import { CROWN, DROP, SPINDLE, WALL } from '../core/canon';
import { Rng, clamp, fbm2, lerp, noise1, smoothstep } from '../core/rng';
import { TETHER_LENGTH, TETHER_PIERS, TETHER_RADIUS, tetherAt, tetherNear } from './tether';
import { DROP_END, DROP_FRONTAGES } from './drop';
import { HULLS, SIDE_CANALS } from './lowtide';
import { LANES, whaleSpine } from './routes';
import { SHOTS } from './shots';

export type District = 'dropside' | 'lowbank' | 'ropeyards' | 'crownfoot' | 'spindlefoot' | 'midtown' | 'seawall' | 'flats' | 'landmark' | 'pier';
export type StyleKey = 'tenement' | 'slab' | 'tower' | 'shed' | 'shophouse' | 'stack' | 'office' | 'plant' | 'crushed' | 'dark';
export type Tier = 'near' | 'mid' | 'far';
export interface Lot { id: number; x: number; z: number; w: number; d: number; yaw: number; y0: number; h: number; storeys: number; district: District; style: StyleKey; tier: Tier; /** largest scale at which any camera sees it, pixels per metre at 1920 wide */ ppm: number; /** share of lit windows */ lit: number; seed: number; shots: ShotId[]; /** cut down by the fallen Tether and rebuilt under it */ crushed?: boolean; pier?: number; name?: string }

// ---------- THE CROWN: composed from the shot 5 camera. u = across the view, v = away from it. Its visual centre sits on the right-hand third and leaves a gap for the whale ----------
export interface CrownTower { id: number; x: number; z: number; w: number; d: number; yaw: number; h: number; /** 1 blade, 2 twin slab with a slot, 3 three pieces that nearly touch */ pieces: 1 | 2 | 3; hero?: boolean; name?: string; seed: number }
const CA = 39 * Math.PI / 180, CR = [Math.cos(CA), Math.sin(CA)], CF = [Math.sin(CA), -Math.cos(CA)];
export const CROWN_TOWERS: CrownTower[] = ([
  // skyline, left to right: three low, a gap, two rising, THE peak, one shoulder, a wide gap, the second peak, then steps down
  [-560, 40, 54, 48, 446, 1], [-468, -60, 60, 50, 548, 2], [-398, 90, 48, 46, 430, 1], [-232, -20, 66, 54, 702, 3, 'Vesper Hydraulic'], [-150, 80, 50, 46, 540, 1], [-8, 30, 78, 64, 930, 3, 'Orlo-March'], [92, -50, 52, 46, 626, 2, 'Quill & Tarn'],
  [286, 50, 62, 52, 800, 2, 'Ascendant Freight'], [372, -40, 50, 46, 566, 1], [478, 90, 54, 48, 486, 1], [556, 10, 48, 48, 442, 3], [664, 120, 46, 44, 420, 1],
  // depth: lower towers tucked behind and in front of the groups, so the gaps between them stay open
  [-300, 330, 50, 46, 520, 2], [-62, 340, 52, 48, 604, 1], [-172, -270, 54, 48, 420, 1], [368, -290, 50, 48, 448, 2], [560, -250, 48, 44, 424, 1],
] as [number, number, number, number, number, 1 | 2 | 3, string?][]).map(([u, v, w, d, h, pieces, name], id) => ({ id, x: CROWN.x + CR[0] * (u + 80) + CF[0] * v, z: CROWN.z + CR[1] * (u + 80) + CF[1] * v, w, d, yaw: CA + (id % 4 - 1.5) * 0.05, h, pieces, hero: h > 700, name, seed: 1500 + id }));
export const CROWN_BASE = 22;

/** general ground level: flooded in the south, a shelf at the Drop, falling again to the foot of the Wall */
export const groundY = (x: number, z: number) => lerp(0, 13, smoothstep(60, -140, z)) - 6 * smoothstep(-1700, -2700, z);

// ---------- landmarks, placed by hand ----------
type L = [name: string, x: number, z: number, w: number, d: number, yaw: number, top: number, style: StyleKey, lit: number];
export const LANDMARKS: L[] = [
  ['Blind Tower', 84, 70, 36, 34, 0.04, 334, 'dark', 0.012], // hides the whale at the start of shot 4; almost no lights
  ['Watch House', 154, 182, 46, 44, -0.06, 277.5, 'tenement', 0.3], // the roof under the shot 4 camera
  // the Shoulder: the valley of towers the whale swims through; their south and west faces take its light
  ['Shoulder A', 296, -122, 42, 40, -0.35, 356, 'tower', 0.16], ['Shoulder B', 330, -262, 46, 38, -0.2, 300, 'slab', 0.26], ['Shoulder C', 428, -300, 50, 46, -0.3, 384, 'tower', 0.2], ['Shoulder D', 330, -448, 44, 44, -0.1, 288, 'stack', 0.3], ['Shoulder E', 246, -520, 40, 42, 0.15, 272, 'tower', 0.3],
  ['Shoulder F', 128, -442, 42, 38, 0.05, 240, 'slab', 0.34], ['Shoulder G', 92, -640, 48, 44, 0.2, 262, 'tower', 0.26], ['Shoulder H', 500, -600, 52, 46, -0.2, 344, 'tower', 0.24], ['Shoulder I', 214, -330, 38, 40, 0.1, 226, 'stack', 0.36], ['Shoulder J', -84, -520, 44, 40, -0.1, 214, 'tenement', 0.36], ['Shoulder K', 388, -760, 46, 46, 0.3, 306, 'office', 0.34],
  // the Ropewalks: dead concrete towers in the southern flats where the elevator's cable was once spun. Only shot 5 sees them: their heads are its foreground
  ['Ropewalk A', -2052, 1075, 88, 60, 0.34, 948, 'dark', 0.006], ['Ropewalk B', -1846, 944, 84, 56, 0.52, 804, 'dark', 0.006], ['Ropewalk C', -1715, 1165, 104, 62, 0.38, 880, 'dark', 0.006], ['Ropewalk D', -1504, 803, 88, 58, 0.5, 712, 'dark', 0.006], ['Ropewalk E', -1459, 1289, 98, 60, 0.42, 896, 'dark', 0.006],
  ['Drop End', 0, DROP_END.z - DROP_END.d / 2, DROP_END.w, DROP_END.d, 0, DROP_END.top, 'plant', 0.2],
];
/** set for shots 1 and 4, struck for shot 5: from the south-west they cut the line of the Tether */
export const NOT_IN_5 = ['Blind Tower', 'Watch House'];
/** roof under the shot 4 camera: parapet, tank, aerials and one person watching. local to Watch House */
export const WATCH_ROOF = { x: 154, z: 182, w: 46, d: 44, yaw: -0.06, y: 277.5, watcher: [138.7, 277.5, 177.8] as V3, tank: [160, 277.5, 172] as V3 };

/** Wide lit streets: arcs concentric with the Wall and boulevards that aim at the Spindle. From above they are the glowing veins that give the city its order. Lamps every `lamp` metres on both kerbs */
export interface Avenue { pts: [number, number][]; half: number; lamp: number; kind: 'ring' | 'ray'; glow: number }
export const AVENUES: Avenue[] = (() => {
  const A: Avenue[] = []; for (const [i, r] of [3560, 3980, 4420, 4860, 5280, 5680].entries()) A.push({ pts: Array.from({ length: 61 }, (_, k) => { const a = -0.62 + k * 0.0235; return [WALL.cx + r * Math.sin(a), WALL.cz - r * Math.cos(a)] as [number, number]; }), half: i % 2 ? 10 : 13, lamp: 30, kind: 'ring', glow: i % 2 ? 0.6 : 1 });
  for (let i = 0; i < 22; i++) { const a = (i + 0.5 * noise1(i * 3.7, 9)) / 22 * Math.PI * 2, main = i % 3 === 1; A.push({ pts: Array.from({ length: 30 }, (_, k) => [SPINDLE.x + Math.sin(a) * (200 + k * 105), SPINDLE.z - Math.cos(a) * (200 + k * 105)] as [number, number]).filter(([x, z]) => Math.hypot(x, z) < 2700 && Math.hypot(x - WALL.cx, z - WALL.cz) < WALL.radius - 330 && !(Math.abs(x) < 240 && z > -480) && !(Math.abs(x) < 345 && z > 60)), half: main ? 13 : 9, lamp: 30, kind: 'ray', glow: main ? 1 : 0.55 }); }
  return A.filter(a => a.pts.length > 1);
})();
// ---------- generator ----------
interface Cand { x: number; z: number; w: number; d: number; yaw: number; dist: District; h?: number; style?: StyleKey; lit?: number; name?: string; pier?: number; y0?: number }
type Map2 = (u: number, v: number) => { x: number; z: number; yaw: number };
const hyp = Math.hypot, dSeg = (x: number, z: number, a: [number, number], b: [number, number]) => { const vx = b[0] - a[0], vz = b[1] - a[1], k = clamp(((x - a[0]) * vx + (z - a[1]) * vz) / (vx * vx + vz * vz)); return hyp(x - a[0] - vx * k, z - a[1] - vz * k); };
const wallR = (x: number, z: number) => hyp(x - WALL.cx, z - WALL.cz);
const inDrop = (x: number, z: number) => Math.abs(x) < 232 && z > -478 && z < 62, inLow = (x: number, z: number) => Math.abs(x) < 340 && z >= 62;
const dCrown = (x: number, z: number) => hyp(x - CROWN.x, z - CROWN.z), dSpin = (x: number, z: number) => hyp(x - SPINDLE.x, z - SPINDLE.z);
/** the ground shot 5 can see, plus everything near the other cameras; nothing else is built */
const wanted = (x: number, z: number) => { const f = (x + 2000) * 0.539 - (z - 2000) * 0.842; return hyp(x, z) < 760 || (f > 2350 && hyp(x, z) < 3300 && wallR(x, z) < WALL.radius - WALL.batter - 60); };
const obbHit = (a: Cand, b: Cand, m: number) => { // separating axes on both boxes, m = clearance
  const dx = b.x - a.x, dz = b.z - a.z, ax = [Math.cos(a.yaw), Math.sin(a.yaw)], bx = [Math.cos(b.yaw), Math.sin(b.yaw)], A = [[ax[0], ax[1], a.w / 2], [ax[1], -ax[0], a.d / 2]], B = [[bx[0], bx[1], b.w / 2], [bx[1], -bx[0], b.d / 2]];
  for (const [ux, uz] of [...A, ...B]) { const ra = A.reduce((s, q) => s + Math.abs(q[0] * ux + q[1] * uz) * q[2], 0), rb = B.reduce((s, q) => s + Math.abs(q[0] * ux + q[1] * uz) * q[2], 0); if (Math.abs(dx * ux + dz * uz) > ra + rb + m) return false; } return true;
};

/** Highest roof allowed at (x, z) so the pictures work: sky under the Tether in shots 1 and 3, a clear stage for the whale in shot 4 */
const capAt = (() => {
  const cams = [{ c: SHOTS[0].camera(5.99), max: 1500, gap: 2.2 }, { c: SHOTS[2].camera(16.99), max: 900, gap: 3 }].map(o => { const T: { az: number; el: number }[] = []; for (let s = 0; s < TETHER_LENGTH; s += 12) { const p = tetherAt(s), dx = p[0] - o.c.pos[0], dz = o.c.pos[2] - p[2], dh = hyp(dx, dz); if (dz < 20) continue; T.push({ az: Math.atan2(dx, dz), el: Math.atan2(p[1] - o.c.pos[1], dh) - TETHER_RADIUS / dh }); } return { ...o, T }; });
  const c4 = SHOTS[3].camera(22.99);
  return (x: number, z: number): number => {
    let cap = 1e9; for (const o of cams) { const dx = x - o.c.pos[0], dz = o.c.pos[2] - z, D = hyp(dx, dz), az = Math.atan2(dx, dz); if (dz < 20 || D > o.max) continue; let el = 9; for (const q of o.T) if (Math.abs(q.az - az) < 0.03) el = Math.min(el, q.el); if (o.max === 1500) el = Math.min(el, (az < -0.05 ? 13.2 : 15.5) * Math.PI / 180); if (o.max === 1500 && D > 560 && Math.abs(dx / D - 0.008) < 0.045) el = 7.2 * Math.PI / 180; /* the slot of sky over the Drop stays open */ if (el < 9) cap = Math.min(cap, o.c.pos[1] + Math.tan(el - o.gap * Math.PI / 180) * D); }
    const dx = x - c4.pos[0], dz = c4.pos[2] - z, D = hyp(dx, dz), az = Math.atan2(dx, dz) * 57.3; if (dz > 25 && D < 1150 && az > -29 && az < 29) cap = Math.min(cap, c4.pos[1] + Math.tan((-3.4 + 7 * smoothstep(15, 25, az)) / 57.3) * D);
    return cap;
  };
})();
/** where people pay for height: metres of typical roof above ground */
function heightField(x: number, z: number): number {
  const drop = dSeg(x, z, [0, -70], [0, -330]), ridge = dSeg(x, z, [60, -260], [CROWN.x, CROWN.z]), south = smoothstep(-60, 330, z), wall = smoothstep(WALL.radius - 900, WALL.radius - 170, wallR(x, z)), sp = dSpin(x, z), far = smoothstep(1700, 2900, hyp(x, z)), west = smoothstep(-250, -900, x + z * 0.15);
  let h = 62 + 78 * Math.exp(-((drop / 170) ** 2)) + 112 * Math.exp(-((ridge / 270) ** 2)) + 66 * Math.exp(-((dCrown(x, z) / 620) ** 2)) + 34 * Math.exp(-((sp / 620) ** 2));
  h *= 0.72 + 0.62 * fbm2(x / 420 + 7, z / 420 + 3, 3, 5); h = lerp(h, 26, south * 0.92); h = lerp(h, 34, wall * 0.85); h = lerp(h, 20, far * 0.85); h *= 1 - 0.22 * west; return h;
}
function districtOf(x: number, z: number): District {
  if (hyp(x, z) > 2550) return 'flats'; if (WALL.radius - wallR(x, z) < 620) return 'seawall'; if (inLow(x, z)) return 'lowbank'; if (dCrown(x, z) < 640) return 'crownfoot'; if (dSpin(x, z) < 720) return 'spindlefoot'; if (inDrop(x, z)) return 'dropside'; if (x < -420 && z > -1500) return 'ropeyards'; return 'midtown';
}

function make(): Lot[] {
  const rng = new Rng('fabric'), acc: Cand[] = [], grid = new Map<number, number[]>(), G = 80, key = (i: number, j: number) => (i + 500) * 2000 + j + 500;
  const hits = (c: Cand, m: number) => { const r = hyp(c.w, c.d) / 2 + 6; for (let i = Math.floor((c.x - r) / G); i <= Math.floor((c.x + r) / G); i++) for (let j = Math.floor((c.z - r) / G); j <= Math.floor((c.z + r) / G); j++) for (const k of grid.get(key(i, j)) ?? []) if (obbHit(c, acc[k], m)) return true; return false; };
  const put = (c: Cand) => { const r = hyp(c.w, c.d) / 2; for (let i = Math.floor((c.x - r) / G); i <= Math.floor((c.x + r) / G); i++) for (let j = Math.floor((c.z - r) / G); j <= Math.floor((c.z + r) / G); j++) { const k = key(i, j); if (!grid.has(k)) grid.set(k, []); grid.get(k)!.push(acc.length); } acc.push(c); };
  for (const p of TETHER_PIERS) put({ x: p.x, z: p.z, w: p.w, d: p.d, yaw: p.yaw, dist: 'pier', h: p.topY - groundY(p.x, p.z) + 4, style: 'crushed', pier: p.id, lit: 0.3 });
  for (const [name, x, z, w, d, yaw, top, style, lit] of LANDMARKS) put({ x, z, w, d, yaw, dist: 'landmark', h: top - groundY(x, z) + 4, style, lit, name });
  // boulevards that aim at the Spindle, on top of each district's own grain
  const rays = AVENUES.filter(a => a.kind === 'ray').map(a => ({ a: Math.atan2(a.pts[1][0] - SPINDLE.x, -(a.pts[1][1] - SPINDLE.z)), half: a.half })), rings = AVENUES.filter(a => a.kind === 'ring').map(a => ({ r: wallR(...a.pts[0]), half: a.half }));
  const lanePts = LANES.filter(l => l.id !== 'drop' && l.id !== 'spindle').flatMap(l => l.path.pts.map(p => p));
  const whale: V3[] = []; for (let t = 17; t <= 23; t += 0.5) for (let k = -1; k <= 1; k += 0.25) whale.push(whaleSpine(t, k));
  const cams = [SHOTS[2], SHOTS[3]].flatMap(s => [0, 0.25, 0.5, 0.75, 1].map(k => s.camera(lerp(s.start, s.end - 0.01, k)).pos));
  const blocked = (c: Cand): boolean => {
    const { x, z } = c, r = Math.max(c.w, c.d) / 2, R = hyp(c.w, c.d) / 2;
    if (!wanted(x, z)) return true; const ex = Math.abs(Math.cos(c.yaw)) * c.w / 2 + Math.abs(Math.sin(c.yaw)) * c.d / 2, ez = Math.abs(Math.sin(c.yaw)) * c.w / 2 + Math.abs(Math.cos(c.yaw)) * c.d / 2;
    if (Math.abs(x) - ex < 27.5 && z - ez < 40 && z + ez > DROP.zEnd - 32) return true; if (Math.abs(x) - ex < 36 && z + ez > 34) return true; // canyon; canal and hull berths
    if (dSpin(x, z) - R < SPINDLE.rBase + 34 || wallR(x, z) + R > WALL.radius - WALL.batter - 26) return true;
    for (const s of SIDE_CANALS) for (let i = 0; i + 1 < s.pts.length; i++) if (dSeg(x, z, s.pts[i], s.pts[i + 1]) < s.half + r + 3) return true;
    for (const t of CROWN_TOWERS) if (obbHit(c, { x: t.x, z: t.z, w: t.w, d: t.d, yaw: t.yaw, dist: 'crownfoot' }, 13)) return true;
    const sd = dSpin(x, z); if (sd < 3200) { const a = Math.atan2(x - SPINDLE.x, -(z - SPINDLE.z)), L = c.dist === 'lowbank' || c.dist === 'dropside'; if (!L) { for (const q of rays) { let e = Math.abs(a - q.a) % (Math.PI * 2); if (e > Math.PI) e = Math.PI * 2 - e; if (e < 0.6 && Math.sin(e) * sd < q.half + r * 0.85) return true; } const wr = wallR(x, z); for (const q of rings) if (Math.abs(wr - q.r) < q.half + r * 0.8) return true; } }
    return hits(c, 0.25);
  };
  /** split a block until its pieces are about `target` metres, leaving alleys on the first cuts and party walls on the last */
  const bsp = (u0: number, v0: number, u1: number, v1: number, map: Map2, target: number, r: Rng, dist: District | null, depth = 0) => {
    const w = u1 - u0, d = v1 - v0, big = Math.max(w, d); if (big > target * r.range(1.15, 1.75) && depth < 7) { const k = r.range(0.36, 0.64), gap = depth < 1 ? r.range(4.5, 7) : depth < 2 ? r.range(1.5, 4) : r.range(0, 1.1); if (w > d) { const m = lerp(u0, u1, k); bsp(u0, v0, m - gap / 2, v1, map, target, r, dist, depth + 1); bsp(m + gap / 2, v0, u1, v1, map, target, r, dist, depth + 1); } else { const m = lerp(v0, v1, k); bsp(u0, v0, u1, m - gap / 2, map, target, r, dist, depth + 1); bsp(u0, m + gap / 2, u1, v1, map, target, r, dist, depth + 1); } return; }
    if (Math.min(w, d) < 7 || r.chance(0.045)) return; const p = map((u0 + u1) / 2, (v0 + v1) / 2), c: Cand = { x: p.x + r.range(-0.8, 0.8), z: p.z + r.range(-0.8, 0.8), w: w * r.range(0.9, 1), d: d * r.range(0.9, 1), yaw: p.yaw + r.gauss(0, 0.018), dist: dist ?? districtOf(p.x, p.z) };
    if (blocked(c)) { c.w *= 0.62; c.d *= 0.62; if (Math.min(c.w, c.d) < 8 || blocked(c)) return; } put(c);
  };
  const blocks = (r: Rng, u0: number, u1: number, v0: number, v1: number, bu: [number, number], bv: [number, number], st: [number, number], map: Map2, ok: (x: number, z: number) => boolean, target: (x: number, z: number) => number, dist: District | null = null) => {
    for (let v = v0; v < v1;) { const dv = r.range(...bv), sv = r.range(...st); for (let u = u0 - r.range(0, bu[0]); u < u1;) { const du = r.range(...bu), m = map(u + du / 2, v + dv / 2); if (ok(m.x, m.z) && wanted(m.x, m.z)) bsp(u, v, u + du, v + dv, (a, b) => { const q = map(a, b); return ok(q.x, q.z) ? q : { x: 1e5, z: 1e5, yaw: 0 }; }, target(m.x, m.z), r, dist); u += du + r.range(...st); } v += dv + sv; }
  };
  // 1. Dropside: rows parallel to the canyon, small and tall
  blocks(rng.fork('dropside'), -482, 62, -240, 240, [34, 72], [38, 54], [5, 9], (u, v) => ({ x: v, z: u, yaw: Math.PI / 2 }), inDrop, () => 21);
  // 2. Lowbank: terraces that step along the canal
  blocks(rng.fork('low'), 62, 560, -345, 345, [30, 66], [26, 44], [6, 11], (u, v) => ({ x: v + 7 * Math.sin(u / 60), z: u, yaw: Math.PI / 2 }), inLow, () => 17);
  // 3. Spindlefoot: rings round the stump
  blocks(rng.fork('spindle'), 0, 1, 205, 720, [1, 1], [44, 70], [10, 18], (u, v) => ({ x: SPINDLE.x, z: SPINDLE.z, yaw: 0 }), () => false, () => 36);
  { const r = rng.fork('spindle2'); for (let v = 210; v < 720;) { const dv = r.range(44, 70); const n = Math.round(2 * Math.PI * v / r.range(80, 110)); for (let i = 0; i < n; i++) { const L = 2 * Math.PI * v / n; bsp(i * L + 5, v, (i + 1) * L - 5, v + dv, (a, b) => { const q = a / v, x = SPINDLE.x + Math.sin(q) * b, z = SPINDLE.z - Math.cos(q) * b; return dCrown(x, z) < 640 || inDrop(x, z) ? { x: 1e5, z: 1e5, yaw: 0 } : { x, z, yaw: q }; }, 34, r, 'spindlefoot'); } v += dv + r.range(10, 18); } }
  // 4. Crownfoot: an engineered grid, turned to face the money
  blocks(rng.fork('crown'), -660, 660, -660, 660, [70, 104], [64, 92], [14, 22], (u, v) => ({ x: CROWN.x + CR[0] * u + CF[0] * v, z: CROWN.z + CR[1] * u + CF[1] * v, yaw: CA }), (x, z) => dCrown(x, z) < 640 && !inDrop(x, z), () => 40, 'crownfoot');
  // 5. everything else: ring streets concentric with the Wall
  blocks(rng.fork('rings'), -3400, 3900, 2700, WALL.radius - 150, [70, 150], [58, 96], [10, 21], (u, v) => { const a = u / v, w = 16 * (noise1(u / 260, 77) - 0.5) + 9 * (noise1(u / 90, 78) - 0.5), r = v + w; return { x: WALL.cx + r * Math.sin(a), z: WALL.cz - r * Math.cos(a), yaw: a + 0.05 * (noise1(u / 260 + 0.5, 77) - 0.5) }; }, (x, z) => !inDrop(x, z) && !inLow(x, z) && dCrown(x, z) >= 640 && dSpin(x, z) >= 725, (x, z) => { const D = hyp(x + 100, z + 200); return D < 700 ? 27 : hyp(x, z) > 2550 ? 78 : D < 1500 ? 40 : 52; });

  // ---------- heights ----------
  const lots: Lot[] = []; for (const c of acc) {
    const id = lots.length, r = new Rng(id * 7 + 5), g = c.y0 ?? groundY(c.x, c.z), y0 = g - 4, R = hyp(c.w, c.d) / 2, T = tetherNear(c.x, c.z); let h = c.h ?? 0, crushed = false, style = c.style, lit = c.lit ?? 0;
    if (!h) {
      h = heightField(c.x, c.z) * Math.exp(r.gauss(0, 0.27)); const slim = Math.min(c.w, c.d); if (r.chance(0.035) && c.dist !== 'flats' && c.dist !== 'lowbank') h *= r.range(1.5, 2.1); if (h > slim * 6.5) h = slim * 6.5; h = clamp(h, 7, 330);
      if (c.dist === 'flats' && r.chance(0.55)) h = r.range(5, 14); let top = Math.min(g + h, Math.max(g + 8, capAt(c.x, c.z)) * r.range(0.9, 1));
      if (T.d < TETHER_RADIUS + R + 5) { const lim = Math.min(T.y, tetherAt(T.s - R - 30)[1], tetherAt(T.s + R + 30)[1]) - TETHER_RADIUS - r.range(3, 14); if (top > lim || (Math.min(c.w, c.d) * 10 > lim && r.chance(0.35))) { top = Math.max(g + 6, lim); crushed = true; } } // some were rebuilt right up to its belly
      for (const p of whale) if (hyp(p[0] - c.x, p[2] - c.z) < R + 62) top = Math.min(top, p[1] - 58); for (const p of lanePts) if (hyp(p[0] - c.x, p[2] - c.z) < R + 34) top = Math.min(top, p[1] - 12); for (const p of cams) if (hyp(p[0] - c.x, p[2] - c.z) < R + 14) top = Math.min(top, p[1] - 9);
      h = Math.max(5, top - y0);
      style = crushed ? 'crushed' : c.dist === 'crownfoot' ? r.weighted([['office', 5], ['slab', 3], ['tower', 2]] as const) : c.dist === 'flats' || c.dist === 'seawall' ? r.weighted([['shed', 5], ['plant', 3], ['tenement', 2]] as const) : c.dist === 'lowbank' ? r.weighted([['shophouse', 5], ['tenement', 3], ['shed', 2], ['stack', 1]] as const) : h > 130 ? r.weighted([['tower', 5], ['slab', 2], ['stack', 2]] as const) : r.weighted([['tenement', 6], ['stack', 3], ['slab', 2], ['shophouse', 2], ['plant', 1]] as const);
      const busy = smoothstep(0.34, 0.68, fbm2(c.x / 430 + 11, c.z / 430, 3, 21)), glowDrop = Math.exp(-((dSeg(c.x, c.z, [0, 30], [0, -330]) / 190) ** 2)); // light comes in quarters, not evenly: bright round the Drop and the Crown's foot, dark in the Ropeyards and under the Wall
      lit = clamp((style === 'plant' || style === 'shed' ? 0.06 : c.dist === 'crownfoot' ? 0.36 : 0.26) * (0.12 + 1.15 * busy + 0.9 * glowDrop) * (({ ropeyards: 0.35, seawall: 0.4, flats: 0.35, spindlefoot: 0.75 } as Partial<Record<District, number>>)[c.dist] ?? 1), 0.008, 0.55); if (r.chance(0.07)) lit = 0.01;
    }
    lots.push({ id, x: c.x, z: c.z, w: c.w, d: c.d, yaw: c.yaw, y0, h, storeys: Math.max(1, Math.round((h - 4) / 3.6)), district: c.dist, style: style!, tier: 'far', ppm: 0, lit, seed: 5000 + id, shots: [], ...(crushed && { crushed }), ...(c.pier !== undefined && { pier: c.pier }), ...(c.name && { name: c.name }) });
  }
  visibility(lots); return lots.filter(l => l.shots.length);
}

const PROBES = [1, 0.88, 0.76, 0.62, 0.46, 0.28].flatMap(e => [[-1, -1, e], [1, -1, e], [1, 1, e], [-1, 1, e], [0, -1, e], [0, 1, e], [-1, 0, e], [1, 0, e]]);
/** which shot sees which lot: frustum test plus ray marching over a 6 m height map, at three moments of each shot */
function visibility(lots: Lot[]) {
  const C = 6, X0 = -2700, Z0 = -3050, W = 1130, H = 700, M = new Float32Array(W * H);
  const fill = (x: number, z: number, w: number, d: number, yaw: number, top: number) => { const c = Math.cos(yaw), s = Math.sin(yaw), R = hyp(w, d) / 2; for (let i = Math.max(0, Math.floor((x - R - X0) / C)); i <= Math.min(W - 1, Math.ceil((x + R - X0) / C)); i++) for (let j = Math.max(0, Math.floor((z - R - Z0) / C)); j <= Math.min(H - 1, Math.ceil((z + R - Z0) / C)); j++) { const px = X0 + (i + 0.5) * C - x, pz = Z0 + (j + 0.5) * C - z; if (Math.abs(px * c + pz * s) < w / 2 && Math.abs(px * s - pz * c) < d / 2) { const k = j * W + i; if (M[k] < top) M[k] = top; } } };
  for (const l of lots) fill(l.x, l.z, l.w, l.d, l.yaw, l.y0 + l.h * 0.94); for (const f of DROP_FRONTAGES) fill(f.side * (DROP.halfWidth + f.depth / 2 - 1), (f.z0 + f.z1) / 2, f.depth, f.z0 - f.z1, 0, f.top); for (const h of HULLS) fill(h.x, h.z, h.beam * 0.8, h.length * 0.8, h.yaw, h.free); for (const t of CROWN_TOWERS) fill(t.x, t.z, t.w, t.d, t.yaw, t.h * 0.7);
  for (const sh of SHOTS) for (const k of sh.id === 3 || sh.id === 5 ? [0, 0.35, 0.7, 0.999] : [0, 0.5, 0.999]) {
    const c = sh.camera(lerp(sh.start, sh.end, k)), f = [0, 1, 2].map(i => (c.target[i] - c.pos[i]) / 100), fh = hyp(f[0], f[2]), r = [-f[2] / fh, 0, f[0] / fh], u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]], kx = 18 / c.focal * 1.05, ky = 7.54 / c.focal * 1.08, px = 1920 * c.focal / 36;
    for (const l of lots) {
      const dx = l.x - c.pos[0], dz = l.z - c.pos[2], D = hyp(dx, dz), R = hyp(l.w, l.d) / 2; if (D > R + 5 && dx * f[0] + dz * f[2] < -R) continue; const ppm = px / Math.max(8, D - R); if (l.shots.includes(sh.id) && l.ppm >= ppm) continue;
      const cs = Math.cos(l.yaw), sn = Math.sin(l.yaw), top = l.y0 + l.h; let seen = false;
      for (const [a, b, e] of PROBES) {
        const x = l.x + cs * a * l.w * 0.5 + sn * b * l.d * 0.5, z = l.z + sn * a * l.w * 0.5 - cs * b * l.d * 0.5, y = l.y0 + l.h * e, q = [x - c.pos[0], y - c.pos[1], z - c.pos[2]], dd = q[0] * f[0] + q[1] * f[1] + q[2] * f[2]; if (dd < 1) continue; if (Math.abs(q[0] * r[0] + q[2] * r[2]) > kx * dd + 3 || Math.abs(q[0] * u[0] + q[1] * u[1] + q[2] * u[2]) > ky * dd + 3) continue;
        const L = hyp(q[0], q[2]) || 1, sx = -q[0] / L, sz = -q[2] / L, sy = -q[1] / L; let ok = true; for (let s = 7; s < L - 6; s += 6) { const Y = y + 1.5 + sy * s; if (Y > 420) break; const i = Math.floor((x + sx * s - X0) / C), j = Math.floor((z + sz * s - Z0) / C); if (i >= 0 && j >= 0 && i < W && j < H && M[j * W + i] > Y) { const o = x + sx * s - l.x, p = z + sz * s - l.z; if (Math.abs(o * cs + p * sn) < l.w / 2 + 4 && Math.abs(o * sn - p * cs) < l.d / 2 + 4) continue; ok = false; break; } } if (ok) { seen = true; break; }
      }
      if (seen) { if (!l.shots.includes(sh.id)) l.shots.push(sh.id); l.ppm = Math.max(l.ppm, ppm); }
    }
  }
  for (const l of lots) if (NOT_IN_5.includes(l.name ?? '')) l.shots = l.shots.filter(q => q !== 5); // they would stand across the Tether
  for (const l of lots) { l.tier = l.ppm > 6 ? 'near' : l.ppm > 1.6 ? 'mid' : 'far'; l.shots.sort(); }
}

let cache: Lot[] | null = null;
/** the whole ordinary city. Built once (about half a second), then cached */
export const fabric = (): Lot[] => cache ??= make();

/** Stepped massing shared by the blockout and the final buildings, so the silhouettes the shots were composed with do not change. Local frame: x across, z back (-z = forward), y from y0. */
export interface Block { x: number; z: number; w: number; d: number; y0: number; y1: number; part: 'foot' | 'body' | 'step' | 'roof' }
export function lotMass(l: Pick<Lot, 'w' | 'd' | 'h' | 'style' | 'seed'>): Block[] {
  const r = new Rng(l.seed * 31 + 7), { w, d, h } = l, B: Block[] = [], add = (x: number, z: number, bw: number, bd: number, y0: number, y1: number, part: Block['part']) => { if (y1 - y0 > 0.4) B.push({ x, z, w: bw, d: bd, y0, y1, part }); };
  const side = () => r.pick([[1, 0], [-1, 0], [0, 1], [0, -1]] as const); if (l.style === 'shed') { add(0, 0, w, d, 0, h * 0.82, 'body'); add(w * r.range(-0.15, 0.15), 0, w * r.range(0.3, 0.6), d * 0.94, h * 0.82, h, 'roof'); return B; }
  const f = Math.min(h * 0.3, r.range(6, 11) + 4); add(0, 0, w, d, 0, f, 'foot'); const k = r.range(0.86, 0.97), bw = w * k, bd = d * k, t1 = h > 24 ? h * r.range(0.56, 0.86) : h * 0.9;
  if (l.style === 'stack') { let y = f, cx = 0, cz = 0, sw = bw, sd = bd; while (y < h - 3) { const n = Math.min(h - y, r.range(9, 26)); add(cx, cz, sw, sd, y, y + n, y + n > h - 6 ? 'step' : 'body'); y += n; const s = side(); sw = clamp(sw * r.range(0.82, 1.1), w * 0.5, w * 1.04); sd = clamp(sd * r.range(0.82, 1.1), d * 0.5, d * 1.04); cx = s[0] * (w - sw) * r.range(0.1, 0.5); cz = s[1] * (d - sd) * r.range(0.1, 0.5); } }
  else if (l.style === 'dark') { add(0, 0, w * 0.97, d * 0.97, f, h * 0.975, 'body'); add(w * 0.12, 0, w * 0.5, d * 0.6, h * 0.975, h, 'roof'); } // a blank slab to the top: it has to hide a whale
  else { add(0, 0, bw, bd, f, t1, 'body'); const s = side(), sw = bw * (s[0] ? r.range(0.5, 0.8) : r.range(0.8, 0.98)), sd = bd * (s[1] ? r.range(0.5, 0.8) : r.range(0.8, 0.98)), sx = s[0] * (bw - sw) / 2, sz = s[1] * (bd - sd) / 2, t2 = h * (l.style === 'tower' ? r.range(0.93, 0.97) : r.range(0.9, 0.96)); add(sx, sz, sw, sd, t1, t2, 'step'); add(sx + sw * r.range(-0.2, 0.2), sz + sd * r.range(-0.2, 0.2), sw * r.range(0.25, 0.5), sd * r.range(0.25, 0.5), t2, h, 'roof'); }
  return B;
}
export const ALL = ALL_SHOTS;
