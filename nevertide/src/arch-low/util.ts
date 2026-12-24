/** Shared helpers for the low city: style presets, parametric sheets, lamps. All local frames: wall behind at z = 0, +Z faces the street, +X to the viewer's right. */
import * as THREE from 'three';
import type { CityContext, CityLight, ShotId, V3 } from '../core/types';
import { GeoBuilder, v3, type StyleOpt } from '../core/kit';
import { MAT, PALETTE, lin } from '../core/canon';
import { Rng, clamp, fbm2, lerp, noise2 } from '../core/rng';

/** everything a part needs: where geometry goes, where lights go, which shots, how detailed */
export interface K { b: GeoBuilder; ctx: CityContext; r: Rng; shots: ShotId[]; /** 0 hero, 1 mid, 2 far */ lod: number; /** the flying shots only. 1: leave out ends and backs nobody sees; 2: beyond about 35 m, where a crate is a box and a wave of tin is in the material */ lite?: 0 | 1 | 2 }
export const mk = (ctx: CityContext, seed: number | string, shots: ShotId[], lod = 0, lite: 0 | 1 | 2 = 0): K => { const b = new GeoBuilder(seed); if (lite) LITE.add(b); return { b, ctx, r: new Rng(seed + ':k'), shots, lod, lite }; };
const LITE = new WeakSet<GeoBuilder>();

const S = (mat: number, tint: string, grime: number, o: StyleOpt = {}): StyleOpt => ({ cls: 'surface', mat, tint, grime, wear: 0, flags: 0, ...o });
/** natural materials carry their own colour and only want a gentle multiplier: keep the hue of the note I wrote down, lift it close to white */
const nat = (hex: string) => { const c = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255), m = Math.max(...c, 0.01); return '#' + c.map(v => Math.round(255 * clamp((1 + 0.45 * (v / m - 1)) * (0.66 + 0.36 * m), 0, 1)).toString(16).padStart(2, '0')).join(''); };
export const paint = (tint: string = PALETTE.kelp, g = 0.5, o?: StyleOpt) => S(MAT.paintedMetal, tint, g, o);
export const rust = (g = 0.7, tint = '#8a5a3c', o?: StyleOpt) => S(MAT.rustMetal, nat(tint), g, o);
export const steel = (g = 0.35, tint = '#9a9c98', o?: StyleOpt) => S(MAT.bareSteel, nat(tint), g, o);
export const conc = (g = 0.6, tint = '#77766e', o?: StyleOpt) => S(MAT.stainedConcrete, nat(tint), g, o);
export const plaster = (tint = '#8d8676', g = 0.6, o?: StyleOpt) => S(MAT.plaster, tint, g, o);
export const tile = (tint = '#2f5e56', g = 0.45, o?: StyleOpt) => S(MAT.tile, tint, g, o);
export const brick = (tint = '#7a5a48', g = 0.6, o?: StyleOpt) => S(MAT.brick, nat(tint), g, o);
export const wood = (tint = '#6b4d35', g = 0.5, o?: StyleOpt) => S(MAT.wood, nat(tint), g, o);
export const plastic = (tint = '#8b8f88', g = 0.4, o?: StyleOpt) => S(MAT.plastic, tint, g, o);
export const rubber = (g = 0.3, tint = '#1b1c1d', o?: StyleOpt) => S(MAT.rubber, nat(tint), g, o);
export const hull = (tint = '#6a4030', g = 0.6, o?: StyleOpt) => S(MAT.hullPlate, tint, g, o);
export const ceramic = (tint = '#d6cfbd', g = 0.25, o?: StyleOpt) => S(MAT.ceramic, tint, g, o);
export const brass = (g = 0.4, tint = '#a5813f', o?: StyleOpt) => S(MAT.brass, nat(tint), g, o);
export const paper = (tint = '#cfc4a8', g = 0.4, o?: StyleOpt) => S(MAT.paper, nat(tint), g, o);
export const skinMat = (g = 0.5, tint = '#2a2c2e', o?: StyleOpt) => S(MAT.cableSkin, nat(tint), g, o);

export const PAINTS = ['#2E6B62', '#1F4A45', '#8E2F22', '#55402f', '#46565a', '#857a5f', '#a3967a', '#3a3f42', '#6d5b38', '#274a52', '#5f2a22', '#6f7468'];
export const PLASTERS = ['#8d8676', '#6f7468', '#7b6a5a', '#586a66', '#978a74', '#5b5550', '#6a5f63', '#74796f'];
export const TARPS = ['#8E2F22', '#2b5a55', '#6f6a5c', '#8a6a3a', '#3d4a4f', '#a3927a', '#4b2b28', '#50614f'];

/** grid surface. f(u,v) -> local point, u,v 0..1. Normal = dU x dV. uv: 'm' metres (surface buckets), 'n' 0..1 (cloth) */
export function sheet(b: GeoBuilder, f: (u: number, v: number) => V3, nu: number, nv: number, o: { uv?: 'm' | 'n'; /** the part of 0..1 that u covers: the cloth shader lays five folds over a full 0..1, far too many for a rag */ span?: [number, number]; both?: boolean; wear?: (u: number, v: number) => number; ao?: (u: number, v: number) => number; size?: [number, number]; skip?: (i: number, j: number) => boolean; aux?: (u: number, v: number) => [number, number, number, number] } = {}) {
  const P: V3[][] = []; for (let j = 0; j <= nv; j++) { const row: V3[] = []; for (let i = 0; i <= nu; i++) row.push(f(i / nu, j / nv)); P.push(row); }
  const [u0, v0] = b.uvOff(), W = o.size?.[0] ?? v3.len(v3.sub(P[nv >> 1][nu], P[nv >> 1][0])), H = o.size?.[1] ?? v3.len(v3.sub(P[nv][nu >> 1], P[0][nu >> 1]));
  for (const side of o.both ? [1, -1] : [1]) {
    const id: number[][] = [];
    for (let j = 0; j <= nv; j++) { const row: number[] = []; for (let i = 0; i <= nu; i++) {
      const du = v3.sub(P[j][Math.min(nu, i + 1)], P[j][Math.max(0, i - 1)]), dv = v3.sub(P[Math.min(nv, j + 1)][i], P[Math.max(0, j - 1)][i]), n = v3.norm(v3.cross(du, dv)), u = i / nu, v = j / nv;
      if (o.aux) b.s.aux = o.aux(u, v);
      row.push(b.vert(P[j][i], side > 0 ? n : v3.mul(n, -1), o.uv === 'n' ? (o.span ? lerp(o.span[0], o.span[1], u) : u) : u0 + u * W, o.uv === 'n' ? v : v0 + v * H, o.wear ? o.wear(u, v) : b.s.wear, o.ao ? o.ao(u, v) : 1));
    } id.push(row); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { if (o.skip?.(i, j)) continue; const [p, q, r, s] = [id[j][i], id[j][i + 1], id[j + 1][i + 1], id[j + 1][i]]; if (side > 0) { b.tri(p, q, r); b.tri(p, r, s); } else { b.tri(p, r, q); b.tri(p, s, r); } }
  }
}
/** profile [y,z][] (bottom to top faces +Z) swept from x0 to x1 */
export function sweepX(b: GeoBuilder, pr: [number, number][], x0: number, x1: number, o: { caps?: boolean } = {}) {
  const [u0, v0] = b.uvOff(); let L = 0;
  for (let i = 0; i + 1 < pr.length; i++) { const [y0, z0] = pr[i], [y1, z1] = pr[i + 1], l = Math.hypot(y1 - y0, z1 - z0); if (l < 1e-6) continue; const n: V3 = [0, -(z1 - z0) / l, (y1 - y0) / l]; const q = ([[x0, y0, z0, 0, L], [x1, y0, z0, x1 - x0, L], [x1, y1, z1, x1 - x0, L + l], [x0, y1, z1, 0, L + l]] as number[][]).map(a => b.vert([a[0], a[1], a[2]], n, u0 + a[3], v0 + a[4])); b.tri(q[0], q[1], q[2]); b.tri(q[0], q[2], q[3]); L += l; }
}
/** flat bar between two points: a real rectangular section, for frames and struts */
export function bar(b: GeoBuilder, p: V3, q: V3, w: number, d: number, bevel = 0) {
  const D = v3.sub(q, p), L = v3.len(D); if (L < 1e-4) return; const c = v3.lerp(p, q, 0.5), z = v3.norm(D), up: V3 = Math.abs(z[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0], x = v3.norm(v3.cross(up, z)), y = v3.cross(z, x);
  b.push(new THREE.Matrix4().makeBasis(new THREE.Vector3(...x), new THREE.Vector3(...y), new THREE.Vector3(...z)).setPosition(...c)); b.box([0, 0, 0], [w, d, L], LITE.has(b) && L > 5 * Math.max(w, d) ? { omit: 'zZ' } : { bevel }); b.pop();
}
/** hex-ish bolt head */
export const bolt = (b: GeoBuilder, p: V3, n: V3, r = 0.012) => b.cyl(p, v3.add(p, v3.mul(n, r * 0.9)), r, r * 0.8, 6, { caps: true });
export const ring = (b: GeoBuilder, c: V3, ax: V3, R: number, r: number, seg = 16, s2 = 5) => { const t: V3 = Math.abs(ax[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], U = v3.norm(v3.cross(t, ax)), V = v3.cross(ax, U), P: V3[] = []; for (let i = 0; i <= seg; i++) { const a = i / seg * 6.28318530718; P.push(v3.add(c, v3.add(v3.mul(U, Math.cos(a) * R), v3.mul(V, Math.sin(a) * R)))); } b.tube(P, r, s2); };
export const j = (r: Rng, a: number) => (r.next() - 0.5) * 2 * a;
export const rot = (d: number) => d * Math.PI / 180;

/** glowing solid: radiance on the tube bucket */
export const glow = (hexc: string, radiance: number, flick = 0): StyleOpt => ({ cls: 'tube', tint: hexc, aux: [radiance, flick, 0, 0] });

export interface LampOpt { color?: string; power?: number; radius?: number; key?: boolean; shadow?: boolean; range?: number; flick?: number; dir?: V3; cos?: [number, number]; fog?: number; fill?: boolean; name?: string; shots?: ShotId[] }
/** register a light at a local point of the builder */
export function light(k: K, p: V3, o: LampOpt = {}): CityLight {
  const l: CityLight = { pos: k.b.toWorld(p), color: lin(o.color ?? PALETTE.tungsten), power: o.power ?? 3, radius: o.radius ?? 0.06, shots: o.shots ?? k.shots, flicker: o.flick ?? 0, key: o.key, shadow: o.shadow, range: o.range, fog: o.fog, fill: o.fill, name: o.name };
  if (o.dir) { l.dir = v3.norm(k.b.dirToWorld(o.dir)); l.cosInner = o.cos?.[0] ?? 0.8; l.cosOuter = o.cos?.[1] ?? 0.4; }
  return k.ctx.lights.add(l);
}

/** corrugated sheet, real waves. bl bottom-left, facing +Z, waves run vertically */
export function corr(b: GeoBuilder, x: number, y: number, z: number, w: number, h: number, r: Rng, o: { pitch?: number; amp?: number; nv?: number; bend?: number; seg?: number; both?: boolean } = {}) {
  const p = o.pitch ?? 0.076, n = Math.max(2, Math.round(w / p)), s = o.seg ?? 4, a = o.amp ?? 0.018, sd = r.int(1, 9999), bend = o.bend ?? 0.02;
  sheet(b, (u, v) => { const X = u * w; return [x + X, y + v * h, z + a * Math.sin(u * n * 6.28318) + (noise2(u * w * 1.3, v * h * 1.1, sd) - 0.5) * bend * 2 * (0.3 + Math.abs(v - 0.5) * 1.4)]; }, n * s, o.nv ?? 3, { size: [w, h], both: o.both });
}
/** roller shutter curtain hanging from yTop down to yBot, with slats, bottom bar and dents */
export function shutterCurtain(k: K, x0: number, x1: number, yBot: number, yTop: number, z: number, tint: string, o: { dent?: number; pitch?: number } = {}) {
  const { b, r } = k, h = yTop - yBot, p = o.pitch ?? 0.082, n = Math.max(3, Math.round(h / p)), sd = r.int(1, 9999), de = o.dent ?? 0.02, w = x1 - x0;
  if (k.lod > 0) { b.with(paint(tint, 0.6, { mat: MAT.corrugated }), () => b.quad([x0, yBot, z], [x1, yBot, z], [x1, yTop, z], [x0, yTop, z])); }
  else b.with(paint(tint, 0.6), () => sheet(b, (u, v) => { const s = v * n, f = s - Math.floor(s), bulge = 0.017 * Math.pow(Math.sin(Math.PI * clamp(f, 0, 1)), 0.6); const X = x0 + u * w; return [X, yBot + v * h, z + bulge + (noise2(X * 1.1, Math.floor(s) * 0.22, sd) - 0.5) * de * 2 + (noise2(X * 0.4 + 9, Math.floor(s), sd + 3) - 0.5) * 0.006]; }, 8, n * 5, { size: [w, h] }));
  b.with(paint(tint, 0.7, { wear: 0.4 }), () => { b.box([(x0 + x1) / 2, yBot - 0.035, z + 0.01], [w - 0.02, 0.075, 0.05], { bevel: 0.008 }); });
  if (k.lod === 0) b.with(steel(0.5), () => { b.box([(x0 + x1) / 2 + j(r, w * 0.15), yBot - 0.02, z + 0.05], [0.16, 0.03, 0.03], { bevel: 0.006 }); });
}
/** louvre panel */
export function louvre(k: K, x: number, y: number, w: number, h: number, tint: string, z = 0) {
  const { b, r } = k; b.with(paint(tint, 0.7), () => {
    for (const [cx, cy, sx, sy] of [[x, y + h / 2, w, 0.05], [x, y - h / 2, w, 0.05], [x - w / 2, y, 0.05, h + 0.05], [x + w / 2, y, 0.05, h + 0.05]]) b.box([cx, cy, z + 0.03], [sx, sy, 0.06], { bevel: k.lod ? 0 : 0.006 });
    const n = Math.max(3, Math.round(h / 0.07)); for (let i = 0; i < n; i++) { const yy = y - h / 2 + (i + 0.5) * h / n; b.at([x, yy, z + 0.025], () => b.box([0, 0, 0], [w - 0.04, 0.008, 0.07], {}), 0, 0.65 + j(r, 0.06), j(r, 0.012)); }
  }); b.with(paint('#101010', 0.9, { ao: 0.2 }), () => b.quad([x - w / 2, y - h / 2, z + 0.004], [x + w / 2, y - h / 2, z + 0.004], [x + w / 2, y + h / 2, z + 0.004], [x - w / 2, y + h / 2, z + 0.004]));
}
export { MAT, PALETTE, lin, v3, clamp, lerp, noise2, fbm2, Rng, GeoBuilder, THREE };
export type { V3, ShotId, CityContext, StyleOpt };
