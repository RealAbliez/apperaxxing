/** Shared helpers for the high architecture: masses, facades, tone, lamps. All metres. */
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE, lin } from '../core/canon';
import { Rng, clamp, lerp } from '../core/rng';
import type { CityContext, RGB, ShotId, V3 } from '../core/types';

export type P2 = [number, number];
export type T3 = [number, number, number];
export const hexT = (h: string): T3 => { const n = parseInt(h.slice(1), 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
export const mixT = (a: T3, b: T3, k: number): T3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export const mulT = (a: T3, k: number): T3 => [clamp(a[0] * k), clamp(a[1] * k), clamp(a[2] * k)];
export const cx = v3.cross, nz = v3.norm, sb = v3.sub, ad = v3.add, ml = v3.mul, ln = v3.len;

/** matt paints and plasters seen across the city. Muted, wet, sea-worn. */
export const WALLS: { tint: string; mat: number }[] = [
  { tint: '#7d7f78', mat: MAT.concrete }, { tint: '#6a6d68', mat: MAT.stainedConcrete }, { tint: '#8b8576', mat: MAT.stainedConcrete }, { tint: '#59625f', mat: MAT.concrete },
  { tint: '#5d4a40', mat: MAT.brick }, { tint: '#6e5648', mat: MAT.brick }, { tint: '#47403c', mat: MAT.brick }, { tint: '#8f8268', mat: MAT.plaster }, { tint: '#5f7068', mat: MAT.plaster },
  { tint: '#76605a', mat: MAT.plaster }, { tint: '#45605a', mat: MAT.tile }, { tint: '#6f7476', mat: MAT.tile }, { tint: '#a59a84', mat: MAT.plaster }, { tint: '#4d5256', mat: MAT.paintedMetal },
];
export const ROOFS: { tint: string; mat: number }[] = [
  { tint: '#6b6e6c', mat: MAT.concrete }, { tint: '#4b4e50', mat: MAT.asphalt }, { tint: '#7e7c74', mat: MAT.concrete }, { tint: '#5b5148', mat: MAT.rustMetal }, { tint: '#56615c', mat: MAT.corrugated }, { tint: '#64605a', mat: MAT.asphalt }, { tint: '#8a8778', mat: MAT.concrete },
];
export const PAINTS = ['#8E2F22', '#2E6B62', '#1F4A45', '#D8CFBC', '#6B3A22', '#7a6a3f', '#4a5560', '#8c8a80', '#9a5a34', '#3f4a3a'];

/** counter-clockwise footprint seen from above with z down the page: south edge first, walking +x */
export const rect = (w: number, d: number, x = 0, z = 0): P2[] => [[x - w / 2, z + d / 2], [x + w / 2, z + d / 2], [x + w / 2, z - d / 2], [x - w / 2, z - d / 2]];
export const chamfer = (P: P2[], c: number | number[]): P2[] => { const n = P.length, o: P2[] = []; for (let i = 0; i < n; i++) { const k = typeof c === 'number' ? c : c[i % c.length], p = P[i]; if (k <= 0) { o.push(p); continue; } const a = P[(i + n - 1) % n], b = P[(i + 1) % n], la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]); o.push([p[0] + (a[0] - p[0]) * k / la, p[1] + (a[1] - p[1]) * k / la], [p[0] + (b[0] - p[0]) * k / lb, p[1] + (b[1] - p[1]) * k / lb]); } return o; };
/** move every edge outward by d (negative = inward) */
export const offset = (P: P2[], d: number): P2[] => { const n = P.length; return P.map((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n]; let e0x = p[0] - a[0], e0z = p[1] - a[1], e1x = b[0] - p[0], e1z = b[1] - p[1]; const l0 = Math.hypot(e0x, e0z) || 1, l1 = Math.hypot(e1x, e1z) || 1; e0x /= l0; e0z /= l0; e1x /= l1; e1z /= l1; const n0: P2 = [-e0z, e0x], n1: P2 = [-e1z, e1x]; let nx = n0[0] + n1[0], nzz = n0[1] + n1[1]; const l = Math.hypot(nx, nzz) || 1; nx /= l; nzz /= l; const k = Math.max(0.35, nx * n0[0] + nzz * n0[1]); return [p[0] + nx * d / k, p[1] + nzz * d / k] as P2; }); };
export const scaleP = (P: P2[], sx: number, sz = sx, x = 0, z = 0, r = 0): P2[] => { const c = Math.cos(r), s = Math.sin(r); return P.map(p => { const a = p[0] * sx, b = p[1] * sz; return [a * c - b * s + x, a * s + b * c + z]; }); };
export const boundsP = (P: P2[]) => { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const p of P) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } return { x0, x1, z0, z1, w: x1 - x0, d: z1 - z0 }; };

export interface Fac { style: number; bay?: number; floor?: number; lit?: number; seed?: number }
/** wall between two footprints (same point count). fac = null: plain surface. Each edge may be skipped or styled by `side` */
export function walls(b: GeoBuilder, A: P2[], y0: number, B: P2[], y1: number, fac: Fac | null, side?: (i: number) => Fac | null | false) {
  const n = A.length;
  for (let i = 0; i < n; i++) {
    const f = side ? side(i) : fac; if (f === false) continue; const j = (i + 1) % n, a: V3 = [A[i][0], y0, A[i][1]], c: V3 = [A[j][0], y0, A[j][1]], d: V3 = [B[j][0], y1, B[j][1]], e: V3 = [B[i][0], y1, B[i][1]];
    const w = Math.hypot(c[0] - a[0], c[2] - a[2]), w1 = Math.hypot(d[0] - e[0], d[2] - e[2]); if (w < 0.05 && w1 < 0.05) continue;
    if (!f) { b.quad(a, c, d, e, { n: n4(a, c, d, e) }); continue; }
    fquad(b, a, c, d, e, f);
  }
}
/** normal from the diagonals: right even when one edge has shrunk to a point */
export const n4 = (a: V3, c: V3, d: V3, e: V3): V3 => nz(cx(sb(d, a), sb(e, c)));
/** facade on any planar quad a b c d (bottom-left, bottom-right, top-right, top-left) */
export function fquad(b: GeoBuilder, a: V3, c: V3, d: V3, e: V3, f: Fac, v0 = 0) {
  const w = Math.max(ln(sb(c, a)), 0.01), bay = f.bay ?? 3.4, k = Math.max(1, Math.round(w / bay));
  b.with({ cls: 'facade', flags: f.style, aux: [w / k, f.floor ?? 3.6, f.seed ?? b.rng.next() * 1000, f.lit ?? 0.3] }, () => { b.quad(a, c, d, e, { uv: [0, v0], n: n4(a, c, d, e) }); });
}
/** horizontal polygon (convex or nearly), up = facing the sky */
export function flat(b: GeoBuilder, P: P2[], y: number, up = true) {
  const [u, v] = b.uvOff(), n: V3 = [0, up ? 1 : -1, 0], i = P.map(p => b.vert([p[0], y, p[1]], n, u + p[0], v - p[1])); for (let k = 1; k + 1 < i.length; k++) up ? b.tri(i[0], i[k], i[k + 1]) : b.tri(i[0], i[k + 1], i[k]);
}
/** ring between two outlines at one height */
export function ringFlat(b: GeoBuilder, O: P2[], I: P2[], y: number, up = true) { const n = O.length; for (let i = 0; i < n; i++) { const j = (i + 1) % n, a: V3 = [O[i][0], y, O[i][1]], c: V3 = [O[j][0], y, O[j][1]], d: V3 = [I[j][0], y, I[j][1]], e: V3 = [I[i][0], y, I[i][1]]; up ? b.quad(a, c, d, e, { n: [0, 1, 0] }) : b.quad(c, a, e, d, { n: [0, -1, 0] }); } }
/** belt course / cornice / balcony slab: a projecting band around an outline */
export function band(b: GeoBuilder, P: P2[], y: number, out: number, h: number, under = true) { const O = offset(P, out); walls(b, O, y, O, y + h, null); ringFlat(b, O, P, y + h); if (under) ringFlat(b, O, P, y, false); }
/** projecting band without its underside: 4 triangles an edge */
export function bandS(b: GeoBuilder, P: P2[], y: number, out: number, h: number) { const O = offset(P, out); walls(b, O, y, O, y + h, null); ringFlat(b, O, P, y + h); }
/** flat roof with a real parapet: upstand, coping, inner face */
export function roof(b: GeoBuilder, P: P2[], y: number, ph = 1.1, th = 0.5, r?: { tint: string | T3; mat: number; grime?: number }) {
  const I = offset(P, -th), O = offset(P, 0.18); walls(b, O, y - 0.5, O, y + ph, null); ringFlat(b, O, I, y + ph); for (let i = 0; i < P.length; i++) { const j = (i + 1) % P.length; b.quad([I[j][0], y, I[j][1]], [I[i][0], y, I[i][1]], [I[i][0], y + ph, I[i][1]], [I[j][0], y + ph, I[j][1]]); }
  b.with({ ...(r ?? {}), grime: r?.grime ?? 0.55 }, () => flat(b, I, y));
}
/** cheap box without a bottom. 10 triangles */
export const bx = (b: GeoBuilder, x: number, y: number, z: number, w: number, h: number, d: number, omit = 'y') => b.box([x, y + h / 2, z], [w, h, d], { omit });
/** box beam from p to q. 8 triangles, square section */
export function beam(b: GeoBuilder, p: V3, q: V3, w: number, h = w, caps = false) {
  const t = nz(sb(q, p)), U = nz(cx(Math.abs(t[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0], t)), V = cx(t, U), c = (o: V3, s: number, k: number): V3 => ad(o, ad(ml(U, s * w / 2), ml(V, k * h / 2)));
  const s: [number, number][] = [[-1, -1], [1, -1], [1, 1], [-1, 1]]; for (let i = 0; i < 4; i++) { const a = s[i], e = s[(i + 1) % 4]; b.quad(c(p, a[0], a[1]), c(p, e[0], e[1]), c(q, e[0], e[1]), c(q, a[0], a[1])); }
  if (caps) { b.quad(c(p, -1, -1), c(p, -1, 1), c(p, 1, 1), c(p, 1, -1)); b.quad(c(q, -1, -1), c(q, 1, -1), c(q, 1, 1), c(q, -1, 1)); }
}
/** open lattice girder: 4 chords, zigzag on the sides. ~ 8*(4+4n) triangles */
export function lattice(b: GeoBuilder, p: V3, q: V3, s: number, n: number, t = s * 0.12, taper = 1) {
  const d = nz(sb(q, p)), U = nz(cx(Math.abs(d[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0], d)), V = cx(d, U), at = (k: number, i: number): V3 => { const w = s / 2 * lerp(1, taper, k), g = [[-1, -1], [1, -1], [1, 1], [-1, 1]][i & 3]; return ad(v3.lerp(p, q, k), ad(ml(U, g[0] * w), ml(V, g[1] * w))); };
  for (let i = 0; i < 4; i++) beam(b, at(0, i), at(1, i), t); for (let k = 0; k < n; k++) for (let i = 0; i < 4; i++) beam(b, at(k / n, i + (k & 1)), at((k + 1) / n, i + 1 - (k & 1)), t * 0.6);
}
/** small glowing solid: lamp heads, beacons, rows of lights. radiance in scene units */
export function lamp(b: GeoBuilder, p: V3, s: number, color: string | T3, rad: number, seed = 0) { const c = color === SODIUM ? LAMP : color === EMBER ? LAMP_OLD : color; b.with({ cls: 'tube', tint: c as string, aux: [rad, seed, 0, 0] }, () => b.box(p, [s, s, s], { omit: '' })); }
/** flat strip that glows. rows of windows far away, lit galleries, street beds. Per-corner colours blend, so ends can fade to black */
export function glowQuad(b: GeoBuilder, a: V3, c: V3, d: V3, e: V3, rad: number, col: [T3, T3, T3, T3], seed = 0) {
  b.with({ cls: 'tube', aux: [rad, seed, 0, 0] }, () => { const n = nz(cx(sb(c, a), sb(e, a))), w = ln(sb(c, a)), h = ln(sb(e, a)); const i = [a, c, d, e].map((p, k) => { b.s.tint = col[k]; return b.vert(p, n, k === 1 || k === 2 ? w : 0, k > 1 ? h : 0); }); b.tri(i[0], i[1], i[2]); b.tri(i[0], i[2], i[3]); });
}
export const SODIUM = hexT(PALETTE.sodium), EMBER = hexT(PALETTE.ember), TUNG = hexT(PALETTE.tungsten), GOLD = hexT(PALETTE.gold), CORAL = hexT(PALETTE.coral), BLACK: T3 = [0, 0, 0];
/** a lamp seen from far away burns paler than the light it throws */
const LAMP = hexT('#FFBE74'), LAMP_OLD = hexT('#F0913E');
export const WARMWHITE = hexT('#FFE3BC');
export const LS = { sodium: lin(PALETTE.sodium) as RGB, ember: lin(PALETTE.ember) as RGB, tungsten: lin(PALETTE.tungsten) as RGB, gold: lin(PALETTE.gold) as RGB, coral: lin(PALETTE.coral) as RGB };

/** Builders by place: one GeoBuilder per grid cell, so culling works and draws stay few */
export class Chunks {
  map = new Map<string, GeoBuilder>();
  constructor(public name: string, public cell: number, public seed = 1) {}
  at(x: number, z: number, tag = ''): GeoBuilder { const k = `${Math.floor(x / this.cell)}_${Math.floor(z / this.cell)}${tag}`; let b = this.map.get(k); if (!b) this.map.set(k, b = new GeoBuilder(this.name + k)); return b; }
  flush(ctx: CityContext, shots: ShotId[], o: { cast?: boolean } = {}) { let n = 0; for (const [k, b] of this.map) { n += b.triangles; ctx.add(b.build(ctx.materials, `${this.name}:${k}`), { shots, ...o }); } this.map.clear(); return n; }
}
/** emitter radius that keeps a light's own brightness at or below about 25: wet surfaces mirror the emitter, and a point source would leave a firefly */
export const soft = (power: number, r: number) => Math.max(r, Math.sqrt(power / 78));
export const need = (ctx: CityContext, s: ShotId[]): ShotId[] => s.filter(x => ctx.shots.includes(x));
export { Rng, clamp, lerp };
