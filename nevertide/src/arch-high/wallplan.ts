/** The Wall on paper: bays, buttresses, terraces, stains and leaks. Pure and cheap, so other modules can read LEAKS without building geometry. s = arc length in metres from due north, + = east. */
import { WALL } from '../core/canon';
import { Rng, clamp, fbm2, hash2, lerp, noise1, noise2, smoothstep } from '../core/rng';
import type { V3 } from '../core/types';
import type { T3 } from './util';

export const R = WALL.radius;
export type BayType = 'flat' | 'arch' | 'slots' | 'gate' | 'pipes' | 'plug' | 'letters';
export interface Terrace { y: number; d: number }
export interface Bay { s0: number; s1: number; type: BayType; sec: number; seed: number; gate?: number }
export interface Buttress { s: number; w: number; kind: 'major' | 'rib' | 'shaft'; d: number; slim?: boolean; /** snapped off at `top` */ broken?: boolean; /** 0..1, how far this rib sinks into shadow */ dim?: number; /** a break placed by hand where a camera looks: a spalled corner or a length gone altogether, from y0 to y1 */ hurt?: { kind: 'spall' | 'gap'; y0: number; y1: number }; /** 0 = never built, or gone */ top: number; seed: number; sec: number }
export interface Section { s0: number; s1: number; terraces: Terrace[]; tone: T3; seed: number; damp: number }
export interface Gate { a: number; w: number; h: number; sill: number; label: string }
export interface Leak { /** lip where water leaves the concrete */ pos: V3; /** unit vector away from the Wall */ out: V3; width: number; /** metres it falls before it hits a ledge or the foot */ fall: number; /** 0..1: 1 = a gate that never closed, 0.2 = a weep that wets the wall */ strength: number; a: number; kind: 'gate' | 'plug' | 'sluice' | 'crack' }
interface Stain { s: number; w: number; y0: number; y1: number; kind: 'damp' | 'lime' | 'algae' | 'rust'; k: number; seed: number }

export const GATES: Gate[] = [
  { a: -0.142, w: 132, h: 140, sill: 430, label: 'GATE 7' }, // left of the Spindle in shot 5, left third of shot 4
  { a: 0.192, w: 96, h: 104, sill: 520, label: '8' },
  { a: 0.545, w: 116, h: 122, sill: 450, label: '6' },
];
export const LETTERS = { a: 0.066, w: 540 };
export const PLUG = { a: -0.236, w: 230 };
/** how far the canon face stands in front of the crest line at height y */
export const batter = (y: number) => WALL.batter * (1 - clamp(y / WALL.height)) ** 1.35;

function plan() {
  const r = new Rng({ state: 0xd000f0d }), sections: Section[] = [], bays: Bay[] = [], butts: Buttress[] = [], stains: Stain[] = [], leaks: Leak[] = [];
  const S0 = -0.5 * R, S1 = 0.9 * R, fixed = [...GATES.map((g, i) => ({ s: g.a * R, w: g.w + 112, type: 'gate' as BayType, gate: i })), { s: LETTERS.a * R, w: LETTERS.w, type: 'letters' as BayType, gate: -1 }, { s: PLUG.a * R, w: PLUG.w, type: 'plug' as BayType, gate: -1 }].sort((a, b) => a.s - b.s);
  // cut the arc into bays between the fixed ones; widths drift
  const cuts: { s0: number; s1: number; type: BayType; gate?: number }[] = []; let s = S0, last: BayType = 'flat', run = 0;
  const fill = (to: number) => { const L = to - s, n = Math.max(1, Math.round(L / 142)); let ws = Array.from({ length: n }, () => r.range(0.7, 1.35)); const t = ws.reduce((a, b) => a + b); ws = ws.map(w => w / t * L); for (const w of ws) { let type: BayType; do type = r.weighted([['flat', 3], ['arch', 3.2], ['slots', 1.8], ['pipes', 1.3]] as const); while (type === last && (type !== 'flat' || run > 0)); run = type === last ? run + 1 : 0; last = type; cuts.push({ s0: s, s1: s + w, type }); s += w; } };
  for (const f of fixed) { fill(f.s - f.w / 2); cuts.push({ s0: s, s1: s + f.w, type: f.type, gate: f.gate }); s += f.w; } fill(S1);
  // sections run between major buttresses: every 2 to 5 bays, always beside a gate
  let sec: Section | null = null, since = 0;
  const open = (c: number): Section => { const pale = sections.length % 2 === 0, tn = (pale ? r.pick([[0.96, 0.95, 0.88], [1.02, 0.99, 0.9], [0.92, 0.93, 0.9]] as T3[]) : r.pick([[0.45, 0.47, 0.46], [0.51, 0.51, 0.48], [0.41, 0.44, 0.44]] as T3[])); const ys = r.shuffle([r.range(150, 235), r.range(330, 420), r.range(560, 660), r.range(760, 850)]).slice(0, r.int(1, 3)).sort((a, b) => a - b); return { s0: c, s1: c, terraces: ys.map(y => ({ y: Math.round(y / 5) * 5, d: y < 430 ? r.range(16, 46) : r.range(7, 20) })), tone: tn, seed: r.int(1, 1e6), damp: r.range(0.1, 1) }; };
  cuts.forEach((c, i) => {
    const prev = cuts[i - 1], major = !sec || c.type === 'gate' || prev?.type === 'gate' || c.type === 'plug' || (since >= 2 && r.chance(0.45)) || since >= 4;
    if (major) { if (sec) { sec.s1 = c.s0; } sec = open(c.s0); sections.push(sec); since = 0; if (c.type === 'gate' || c.type === 'letters' || c.type === 'plug') sec.terraces = sec.terraces.filter(t => t.y < 330 || t.y > 850); }
    since++; const id = sections.length - 1;
    if (c.type === 'letters') sec!.terraces = sec!.terraces.filter(t => t.y < 330 || t.y > 850);
    const k = major ? 'major' : r.weighted([['rib', 5], ['shaft', 2]] as const), giant = major && (c.type === 'gate' || prev?.type === 'gate' || r.chance(0.22));
    butts.push({ s: c.s0, w: giant ? r.range(78, 104) : k === 'major' ? r.range(30, 52) : k === 'rib' ? r.range(12, 24) : r.range(20, 28), kind: k, slim: c.type === 'gate' || prev?.type === 'gate', d: giant ? r.range(130, 190) : k === 'major' ? r.range(60, 118) : k === 'rib' ? r.range(22, 52) : r.range(18, 30), top: k === 'major' ? 1000 : r.weighted([[r.range(560, 800), 1.4], [955, 2]]), seed: r.int(1, 1e6), sec: id });
    bays.push({ ...c, sec: id, seed: r.int(1, 1e6) }); sec!.s1 = c.s1;
  });
  // no two ribs alike: some never built, some snapped off half way, widths from a pilaster to a tower, all a little off their marks. From each rib's own seed, so the leaks stay where they are
  butts.forEach((B, i) => { const h = (k: number) => hash2(B.seed % 9973, k); if (B.kind === 'major') { if (!B.slim) B.w *= lerp(0.72, 1.55, h(1) ** 1.4); return; } const west = B.s < 300; /* the marching row left of the Spindle keeps its beat */ if (bays[i].type === 'letters' || (!west && h(2) < 0.2)) { B.top = 0; return; } B.s += (h(3) - 0.5) * (west ? 12 : 30); B.w *= Math.exp(west ? lerp(-0.22, 0.34, h(4)) : lerp(-0.45, 0.5, h(4))); B.d *= lerp(0.9, 1.6, h(5)); if (h(6) < (west ? 0.1 : 0.28)) { B.broken = true; B.top = lerp(260, 640, h(7)); } });
  // the breaks one can see over the whale and between the towers in shot 5, one to a rib, never two alike side by side
  for (const [i, kind, y0, y1] of [[10, 'spall', 640, 742], [11, 'gap', 668, 726], [13, 'spall', 742, 872], [18, 'gap', 560, 622], [21, 'spall', 430, 540], [32, 'spall', 690, 800], [35, 'gap', 690, 752], [39, 'spall', 540, 640]] as const) { const B = butts[i]; if (B && B.top > 0) { B.hurt = { kind, y0, y1 }; B.broken = false; if (B.top < y1 + 60) B.top = 955; } }
  for (const [i, k] of [[9, 0.8], [11, 0.3], [12, 0.85], [16, 0.8], [22, 0.6]] as const) if (butts[i]) butts[i].dim = k; // some of the marching row stand in the shade of their neighbours
  // a gate's section must not have terraces across the leaf
  for (const b of bays) if (b.type === 'gate' || b.type === 'letters' || b.type === 'plug') sections[b.sec].terraces = sections[b.sec].terraces.filter(t => t.y < 330 || t.y > 850);
  const secAt = (q: number) => { for (const x of sections) if (q >= x.s0 && q < x.s1) return x; return sections[q < 0 ? 0 : sections.length - 1]; };
  const zAt = (q: number, y: number) => { let z = batter(y); for (const t of secAt(q).terraces) if (y < t.y) z += t.d; return z; };
  const wp = (q: number, y: number, extra = 0): V3 => { const a = q / R, z = zAt(q, y) + extra; return [(R - z) * Math.sin(a), y, WALL.cz - (R - z) * Math.cos(a)]; };
  const leak = (q: number, y: number, width: number, strength: number, kind: Leak['kind'], extra: number) => {
    const a = q / R, below = secAt(q).terraces.filter(t => t.y < y - 12).map(t => t.y).pop() ?? 0, far = strength > 0.55 ? 0 : below; leaks.push({ pos: wp(q, y, extra), out: [-Math.sin(a), 0, Math.cos(a)], width, fall: y - far, strength, a, kind });
    stains.push({ s: q, w: width * 1.5 + 5, y0: y + 4, y1: 0, kind: 'damp', k: 1, seed: r.int(1, 999) }, { s: q + width * 0.9, w: width * 0.8 + 4, y0: y, y1: y - r.range(200, 420), kind: 'algae', k: 0.95, seed: r.int(1, 999) }, { s: q - width * 0.95, w: width * 0.7 + 3, y0: y, y1: y - r.range(120, 360), kind: 'algae', k: 0.8, seed: r.int(1, 999) }, { s: q - width * 1.6, w: width * 0.4 + 2.5, y0: y + 2, y1: y - r.range(80, 260), kind: 'lime', k: 0.9, seed: r.int(1, 999) });
  };
  GATES.forEach((g, i) => { const q = g.a * R; leak(q - g.w * 0.31, g.sill - 2, g.w * 0.17, i === 0 ? 1 : 0.7, 'gate', 26); leak(q + g.w * 0.36, g.sill - 2, g.w * 0.07, 0.6, 'gate', 26); if (i === 0) leak(q + g.w * 0.06, g.sill - 2, 9, 0.45, 'gate', 26); });
  leak(PLUG.a * R - 62, 655, 20, 0.85, 'plug', 5); leak(PLUG.a * R + 40, 655, 7, 0.4, 'plug', 5); leak(PLUG.a * R + 84, 722, 4, 0.3, 'crack', 1);
  for (const b of bays) {
    const q = lerp(b.s0, b.s1, r.range(0.3, 0.7)); if (b.type === 'gate' || b.type === 'plug') continue;
    if (r.chance(0.34)) leak(q, r.range(300, 830), r.range(3, 9), r.range(0.25, 0.6), r.chance(0.6) ? 'sluice' : 'crack', 3);
    const n = r.int(3, 7); for (let i = 0; i < n; i++) { const y0 = r.chance(0.5) ? r.range(560, 965) : (r.pick(sections[b.sec].terraces)?.y ?? 960) - 1; stains.push({ s: r.range(b.s0, b.s1), w: Math.exp(r.range(0.9, 3.5)), y0, y1: y0 - Math.exp(r.range(4, 6.4)), kind: r.weighted([['damp', 5], ['lime', 3.6], ['algae', 1.6], ['rust', 1.4]] as const), k: r.range(0.4, 1), seed: r.int(1, 999) }); }
  }
  // three or four enormous old stains, the largest tonal shapes on the Wall
  for (const [q, w, y0, y1, kind, k] of [[-0.195, 110, 990, 60, 'damp', 0.9], [-0.085, 90, 960, 330, 'lime', 0.62], [0.0, 120, 985, 120, 'damp', 0.85], [0.135, 100, 960, 260, 'lime', 0.55], [0.245, 150, 985, 0, 'damp', 0.9], [0.32, 120, 965, 420, 'lime', 0.7], [0.41, 160, 980, 60, 'damp', 0.8], [0.62, 130, 975, 300, 'lime', 0.6], [0.7, 170, 985, 40, 'damp', 0.85], [-0.31, 120, 975, 300, 'damp', 0.7], [0.105, 70, 990, 180, 'damp', 0.95], [0.16, 64, 992, 40, 'damp', 0.95], [0.215, 54, 800, 120, 'lime', 0.8], [0.285, 84, 990, 90, 'damp', 0.95], [0.37, 60, 985, 330, 'lime', 0.8], [-0.03, 52, 760, 60, 'lime', 0.7], [-0.115, 58, 990, 240, 'damp', 0.95]] as const) stains.push({ s: q * R, w, y0, y1, kind, k, seed: r.int(1, 999) });
  const bins = new Map<number, Stain[]>(); for (const t of stains) for (let i = Math.floor((t.s - t.w * 3) / 40); i <= Math.floor((t.s + t.w * 3) / 40); i++) { if (!bins.has(i)) bins.set(i, []); bins.get(i)!.push(t); }
  return { sections, bays, butts, stains, leaks, bins, secAt, zAt, wp };
}
export const PLAN = plan();
/** what the water comes out of. s, y = the lip */
export interface Source { s: number; y: number; w: number; kind: 'burst' | 'crack' | 'pipe' | 'plug' | 'sluice'; seed: number }
/** every fall that is not a gate or the old plug needs a wound to come from. The first is the great fall of shot 5, whose place is fixed in atmos/reveal.ts (HERO) */
export const SOURCES: Source[] = [{ s: 886, y: 784, w: 19, kind: 'burst', seed: 3 }, ...PLAN.leaks.filter(l => l.kind === 'crack' || l.kind === 'sluice').filter(l => !PLAN.bays.some(b => b.type === 'plug' && l.a * R > b.s0 && l.a * R < b.s1)).map((l, i): Source => ({ s: l.a * R, y: l.pos[1], w: Math.max(l.width, 6), kind: l.kind === 'sluice' ? 'sluice' : (['crack', 'plug'] as const)[i % 2], seed: 10 + i }))];
for (const q of SOURCES) { if (Math.abs(q.s + 718) < 12) q.kind = 'pipe'; if (Math.abs(q.s - 3638) < 12) q.kind = 'plug'; }
const wounds = new Map<number, Source[]>(); for (const q of SOURCES) for (let i = Math.floor((q.s - 130) / 60); i <= Math.floor((q.s + 130) / 60); i++) wounds.set(i, [...(wounds.get(i) ?? []), q]);
/** the wet round a wound: a black halo, then a stain that widens as it runs down. 1 = dry */
export function wet(s: number, y: number) { let k = 1; for (const q of wounds.get(Math.floor(s / 60)) ?? []) { const u = s - q.s, v = y - q.y - 6, g = q.w > 15 ? 98 : 26 + q.w * 2.2, n = 0.55 + 0.9 * noise2(s / 13 + q.seed, y / 80, 3); if (v > -20) k = Math.min(k, lerp(q.kind === 'burst' ? 0.55 : 0.2, 1, smoothstep(0.45, 1.25, Math.hypot(u, v * 0.62) / (g * n)))); else { const h = (g * 0.72 - v * 0.055) * n, f = smoothstep(620, 90, -v); k = Math.min(k, lerp(1, lerp(1, 0.24, f), smoothstep(1.3, 0.55, Math.abs(u) / h))); } } return k; }
/** where water leaves the Wall. Agent 8 hangs waterfalls here */
export const LEAKS: Leak[] = PLAN.leaks;

const DAMP: T3 = [0.21, 0.245, 0.245], LIME: T3 = [0.93, 0.915, 0.85], ALGAE: T3 = [0.20, 0.245, 0.19], RUST: T3 = [0.44, 0.27, 0.16];
/** the Wall went up in three building campaigns, years apart, each from another quarry. The joint between two steps up and down from bay to bay */
function campaign(sec: Section, s: number, y: number) { const j = (i: number, a: number, c: number) => lerp(a, c, noise1(sec.seed * 0.013 + i * 7.7, 21)) + 46 * Math.round(3 * (noise1(s / 150, 60 + i) - 0.5)), k = (i: number) => [0.8, 1.16, 0.92, 1.24, 0.74][(sec.seed + i * 2) % 5]; return y < j(0, 200, 380) ? k(0) * 0.9 : y < j(1, 540, 740) ? k(1) : k(2) * 1.06; }
/** the pale light rakes in from the west: every buttress leaves a long shade on the face to its right. 0 in the shade .. 1 open. Painted, because no shadow map reaches six kilometres */
export function rake(s: number, y: number) { let k = 1; for (const B of PLAN.butts) { const u = s - B.s - B.w * 0.42; if (u < -4 || u > 260 || y > B.top) continue; const L = (B.d + 24) * (1.15 - 0.5 * y / 1000) * (B.kind === 'major' ? 0.95 : 0.8); k = Math.min(k, smoothstep(L * 0.82, L * 1.12, u) + 0.12 * clamp(u / L)); } return clamp(k); }
/** painted tone of the concrete, sRGB tint, at arc length s and height y. `pour` shifts it per lift */
export function tone(s: number, y: number, pour = 0, open = false): T3 {
  const sec = PLAN.secAt(s), m = fbm2(s / 230, y / 340, 4, 11), m2 = fbm2(s / 34, y / 120, 3, 23), v = noise2(s / 7.5, y / 300, 5), v2 = noise2(s / 19, y / 420, 6);
  let k = 0.9 + (m - 0.5) * 1.05 + (m2 - 0.5) * 0.42 + pour; k *= campaign(sec, s, y); if (open) k *= 0.42 + 0.58 * rake(s, y); { const q = Math.abs(s - LETTERS.a * R) / (LETTERS.w / 2); if (q < 1.3 && y > 440 && y < 900) k = lerp(k, 0.5 * k * 0.66 / Math.max(...sec.tone), smoothstep(440, 580, y) * smoothstep(900, 780, y) * smoothstep(1.3, 0.92, q + 0.2 * (noise2(s / 40, y / 60, 9) - 0.5))); } for (let i = 1; i < 3; i++) { const g = GATES[i], u = Math.abs(s - g.a * R), v = y - g.sill - g.h; if (u < 72 && v > 48 && v < 190) k *= lerp(1, 0.24, smoothstep(72, 58, u) * smoothstep(48, 60, v) * smoothstep(190, 176, v)); } /* dark plate behind a gate's number */ const c: T3 = [sec.tone[0] * k, sec.tone[1] * k, sec.tone[2] * k];
  const mix = (t: T3, w: number) => { w = clamp(w); c[0] += (t[0] - c[0]) * w; c[1] += (t[1] - c[1]) * w; c[2] += (t[2] - c[2]) * w; };
  mix(DAMP, smoothstep(0.56, 0.82, v) * 0.36 * (0.3 + 0.7 * sec.damp)); mix(LIME, smoothstep(0.7, 0.9, v2) * 0.24);
  for (const t of sec.terraces) { const d = t.y - y; if (d > 0 && d < 130) mix(DAMP, smoothstep(130 * (0.25 + 0.75 * noise1(s / 11, t.y | 0)), 0, d) * 0.6); }
  { const d = 972 - y; if (d > 0) mix(DAMP, smoothstep(160 * (0.15 + 0.85 * noise1(s / 14, 77) ** 1.6), 0, d) * 0.62); }
  mix(ALGAE, smoothstep(250 + 130 * noise1(s / 60, 4), 30, y) * 0.75);
  for (const t of PLAN.bins.get(Math.floor(s / 40)) ?? []) {
    if (y > t.y0 || y < t.y1) continue; const u = (t.y0 - y) / (t.y0 - t.y1), wob = (noise1(y / 70, t.seed) - 0.5) * t.w * 0.7, wd = t.w * (0.55 + 0.6 * noise1(y / 95, t.seed + 7)) * (t.kind === 'lime' ? 0.8 + 0.5 * u : 1), x = Math.abs(s - t.s - wob) / wd; if (x > 1.5) continue;
    const e = smoothstep(1.35, 0.35, x + 0.5 * (noise2(s / 5.5, y / 150, t.seed) - 0.5)), f = smoothstep(0, 0.03, u) * (1 - smoothstep(0.45 + 0.4 * noise1(s / 6, t.seed + 3), 1, u)); mix(t.kind === 'damp' ? DAMP : t.kind === 'lime' ? LIME : t.kind === 'algae' ? ALGAE : RUST, e * f * t.k);
  }
  const q = open ? wet(s, y) : 1; return [curve(c[0] * q), curve(c[1] * q), curve(c[2] * q)]; // the wet of an open wound lies over every older stain
}
/** the material multiplies concrete by the tint as is, so the painted tone is opened up here: stains stay deep, lime stays bright */
const curve = (v: number) => 0.02 + 0.97 * (1 - Math.exp(-2.5 * Math.max(0, v) ** 2.1));
