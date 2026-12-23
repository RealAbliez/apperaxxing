/** Things people carry: umbrellas, net bags, crates, baskets. Built in local frames that figures attach to their hands. */
import * as THREE from 'three';
import type { V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { Rng, lerp, noise1, noise2, smoothstep } from '../core/rng';
import { cap, ell, polygonise, smin, type SDF } from './sdf';

/** add a meshed distance field to a builder. uv: cylindrical metres */
export function addSdf(b: GeoBuilder, f: SDF, lo: V3, hi: V3, cell: number, o: { uvScale?: number; tint?: (p: V3) => [number, number, number] } = {}) {
  const m = polygonise(f, lo, hi, cell), n = m.pos.length / 3, id = new Int32Array(n), k = o.uvScale ?? 1; for (let i = 0; i < n; i++) { const p: V3 = [m.pos[i * 3], m.pos[i * 3 + 1], m.pos[i * 3 + 2]], N: V3 = [m.nor[i * 3], m.nor[i * 3 + 1], m.nor[i * 3 + 2]]; let ao = 1; for (const h of [0.02, 0.05]) ao -= Math.max(0, h * 0.9 - f(p[0] + N[0] * h, p[1] + N[1] * h, p[2] + N[2] * h)) * 6; if (o.tint) b.set({ tint: o.tint(p) }); id[i] = b.vert(p, N, (p[0] + p[2] * 0.6) * k, (p[1] + p[2] * 0.35) * k, b.s.wear, Math.max(0.2, ao)); }
  for (let i = 0; i < m.idx.length; i += 3) b.tri(id[m.idx[i]], id[m.idx[i + 1]], id[m.idx[i + 2]]); return b;
}
export interface UmbrellaOpt { radius?: number; panels?: number; color?: string; patch?: string; seed?: number; seg?: [number, number]; shaft?: number; plain?: boolean }
/** origin at the hand, shaft along +Y; canopy apex at `shaft`. Cloth panels sag between ribs, the edge is scalloped, one panel has been replaced */
export function umbrella(b: GeoBuilder, o: UmbrellaOpt = {}) {
  const r = new Rng(o.seed ?? 5), R = o.radius ?? 0.54, N = o.panels ?? 8, S = o.shaft ?? 0.86, H = R * 0.46, [nr, na] = o.seg ?? [12, 8], bent = r.int(0, N - 1), pk = r.int(0, N - 1);
  /** rib curve: arc length share t from apex to tip */
  const rib = (k: number, t: number): V3 => { const a = 6.2831853 * k / N, bend = Math.abs(((k - bent) % N + N) % N) < 0.01 ? 0.035 * smoothstep(0.55, 1, t) : 0, rr = R * Math.sin(t * 1.12) / Math.sin(1.12), y = S - H * (1 - Math.cos(t * 1.25)) / (1 - Math.cos(1.25)) - bend; return [Math.cos(a) * rr, y, Math.sin(a) * rr]; };
  const sheet = (k: number, t: number, u: number): V3 => { const A = rib(k, t), C = rib((k + 1) % N, t), p = v3.lerp(A, C, u), s = 4 * u * (1 - u), q = Math.hypot(p[0], p[2]) || 1e-6, out = Math.hypot(A[0], A[2]) / Math.max(1e-6, q); void out; const lift = -0.030 * s * Math.sin(Math.min(1, t) * 2.3) * smoothstep(-0.02, 0.5, t) * R / 0.54, scal = t > 0.86 ? 0.060 * s * (t - 0.86) / 0.14 : 0; return [p[0] * (1 - scal), p[1] + lift + scal * 0.25 * R, p[2] * (1 - scal)]; };
  const fancy = !o.plain, UU = fancy ? [0, 0.022, 0.05, 0.11, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.89, 0.95, 0.978, 1] : Array.from({ length: na + 1 }, (_, j) => j / na), sd = o.seed ?? 5;
  /** the cloth is stretched between the ribs: it pulls into shallow folds that start at the tips and at the crown and die out in the middle */
  const taut = (k: number, t: number, u: number): V3 => { const p = sheet(k, t, u); if (!fancy) return p; const e = Math.min(u, 1 - u), f = 0.0042 * Math.sin(e * 46 + k * 1.9) * Math.exp(-e * 5.5) * smoothstep(0.45, 1, t) + 0.0008 * Math.sin(u * 13 + k) * smoothstep(0.42, 0.2, t) * smoothstep(0.03, 0.2, t) + 0.006 * (noise2(u * 3 + k * 7, t * 3, sd) - 0.5) * smoothstep(0, 0.15, e) * smoothstep(0.15, 0.65, t); return [p[0], p[1] + f, p[2]]; };
  const nrm = (k: number, t: number, u: number): V3 => { const e = 0.012, n = v3.norm(v3.cross(v3.sub(taut(k, t, Math.min(1, u + e)), taut(k, t, Math.max(0, u - e))), v3.sub(taut(k, Math.min(1, t + e), u), taut(k, t - e, u)))); return n[1] < 0 ? [-n[0], -n[1], -n[2]] : n; };
  for (let k = 0; k < N; k++) {
    const isP = o.patch && k === pk; b.with({ cls: 'cloth', mat: MAT.fabric, tint: isP ? o.patch! : o.color ?? PALETTE.bone, aux: [k * 1.7, 0.0015, sd + k * 0.37, 3], grime: 0.12, wear: 0 }, () => {
      const col = [...b.s.tint] as [number, number, number], RT = [0.03, 0.10, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.935, 0.95, 0.965, 1], id: number[][] = []; const nr = RT.length - 1, nu = UU.length - 1; for (let i = 0; i <= nr; i++) { const t = RT[i], row: number[] = []; for (let j = 0; j <= nu; j++) { const u = UU[j], p = taut(k, t, u), n = nrm(k, t, u), edge = smoothstep(0.945, 0.955, t) * (t < 0.99 ? 1 : 0.6), e = Math.min(u, 1 - u);
          // what shows through: the rib and its stretcher as a soft dark band, two thicknesses at the crown and hem, tide marks where water stood
          const ribS = fancy ? 0.62 * smoothstep(0.075, 0.015, e) + 0.16 * smoothstep(0.2, 0.05, e) : 0, tide = fancy ? 0.24 * smoothstep(0.45, 0.62, noise2(u * 2.4 + k * 5, t * 3.4, sd + 3)) + 0.20 * smoothstep(0.70, 0.92, t) : 0, dk = lerp(1, 0.5, edge) * (1 - ribS) * (1 - tide) * (t < 0.12 ? 0.6 : 1) * (fancy ? 0.90 + 0.16 * noise2(k * 3.3, 1, sd) : 1); b.s.tint = [col[0] * dk, col[1] * dk * (1 - 0.05 * tide), col[2] * dk * (1 - 0.22 * tide)]; row.push(b.vert(p, n, 0.5 + (u - 0.5) * 0.077 * t * R, 0.5 + 0.1 * t * R, 0, 1)); /* metres / 10 round the middle of the sheet: the cloth shader's edge puckers belong to tarpaulins, not to a stretched canopy */ } id.push(row); }
      for (let i = 0; i < nr; i++) for (let j = 0; j < nu; j++) { b.tri(id[i][j], id[i + 1][j], id[i + 1][j + 1]); b.tri(id[i][j], id[i + 1][j + 1], id[i][j + 1]); }
    });
    if (fancy) b.with({ cls: 'surface', mat: MAT.blackGlass, tint: '#ffffff', grime: 0, flags: 1 }, () => { // rain on proofed cloth: beads, and runs that have found their way to the hem
      for (let i = 0; i < 34; i++) { const t = 0.12 + 0.85 * Math.sqrt(r.next()), u = r.range(0.06, 0.94), q = 0.0016 + 0.0026 * r.next() ** 2, n = nrm(k, t, u); b.ellipsoid(v3.add(taut(k, t, u), v3.mul(n, q * 0.35)), [q, q, q * 1.15], 5, 3); }
      for (let i = 0, m = r.int(2, 4); i < m; i++) { let u = r.range(0.12, 0.88); const t0 = r.range(0.35, 0.75), t1 = r.chance(0.6) ? 0.995 : r.range(0.8, 0.95), P: V3[] = []; for (let j = 0; j <= 9; j++) { const t = lerp(t0, t1, j / 9); u += r.range(-0.012, 0.012) + (u - 0.5) * -0.006; P.push(v3.add(taut(k, t, u), v3.mul(nrm(k, t, u), 0.0008))); } b.tube(P, (_t, i_) => 0.0011 + 0.0007 * (i_ / 9), 4); b.ellipsoid(P[9], [0.0036, 0.0042, 0.0036], 6, 4); }
    });
    if (o.plain) continue;
    // hem roll and stitched seam: slim cords that catch the light
    b.with({ cls: 'surface', mat: MAT.fabric, tint: isP ? '#3c2a22' : '#4a4438', grime: 0.4 }, () => { b.tube(Array.from({ length: na + 1 }, (_, j) => sheet(k, 1, j / na)), 0.0032, 4); b.tube(Array.from({ length: nr + 1 }, (_, i) => v3.add(sheet(k, lerp(0.03, 1, i / nr), 0), [0, 0.0025, 0])), 0.0034, 4); });
    b.with({ cls: 'surface', mat: MAT.bareSteel, tint: '#8d9092', grime: 0.3 }, () => { b.tube(Array.from({ length: 9 }, (_, i) => v3.add(rib(k, i / 8), [0, -0.006, 0])), 0.0026, 4); const q = v3.add(rib(k, 0.52), [0, -0.008, 0]); b.tube([[Math.cos(6.2831853 * k / N) * 0.012, S - 0.30, Math.sin(6.2831853 * k / N) * 0.012], q], 0.0024, 4); });
    b.with({ cls: 'surface', mat: MAT.plastic, tint: '#1b1a18' }, () => { const tip = rib(k, 1), d = v3.norm(v3.sub(tip, rib(k, 0.93))); b.cyl(v3.sub(tip, v3.mul(d, 0.008)), v3.add(tip, v3.mul(d, 0.02)), 0.0042, 0.0034, 6); b.ellipsoid(v3.add(tip, v3.mul(d, 0.022)), [0.005, 0.005, 0.005], 6, 4); });
    if (r.chance(0.75)) { const tip = rib(k, 1), h = r.range(0.004, 0.009); b.with({ cls: 'surface', mat: MAT.blackGlass, tint: '#c9ccc8', grime: 0 }, () => b.ellipsoid(v3.add(tip, [0, -0.012 - h, 0]), [0.0042, h, 0.0042], 6, 5)); } // a drip about to fall
  }
  b.with({ cls: 'surface', mat: MAT.plastic, tint: '#3a332b', grime: 0, flags: 1 }, () => { b.cyl([0, -0.02, 0], [0, S - 0.02, 0], 0.0066, 0.006, 8); b.cyl([0, S - 0.012, 0], [0, S + 0.045, 0], 0.007, 0.003, 8, { bevel: 0.002 }); b.cyl([0, S - 0.33, 0], [0, S - 0.28, 0], 0.013, 0.012, 10, { bevel: 0.003 }); b.cyl([0, S + 0.001, 0], [0, S + 0.006, 0], 0.026, 0.02, 12, { bevel: 0.002 }); });
  b.with({ cls: 'surface', mat: MAT.wood, tint: '#5a3319', grime: 0.3 }, () => b.tube([[0, 0.05, 0], [0, -0.06, 0], [0, -0.10, 0.002], [0, -0.135, 0.016], [0, -0.150, 0.042], [0, -0.138, 0.068], [0, -0.110, 0.078]], (t) => 0.0125 - 0.002 * t, 8, { caps: true }));
}
/** string bag. Origin at the hand, hangs down. Contents: citrus, a fish tail wrapped in paper, greens, a bottle */
export function netBag(b: GeoBuilder, seed = 3) {
  const r = new Rng(seed), top = -0.20, C: V3 = [0, top - 0.155, 0], rad = (y: number, a: number) => { const v = (y - (top - 0.31)) / 0.31; return (0.018 + 0.112 * Math.pow(Math.sin(Math.PI * Math.pow(Math.min(1, Math.max(0.02, v)), 0.72)), 0.75)) * (1 + 0.10 * Math.sin(a * 2 + 1) + 0.05 * Math.sin(a * 5)); };
  const surf = (v: number, a: number): V3 => { const y = lerp(top - 0.305, top, v), q = rad(y, a); return [Math.cos(a) * q * 1.12, y, Math.sin(a) * q * 0.82]; };
  b.with({ cls: 'surface', mat: MAT.fabric, tint: '#a79c84', grime: 0.3 }, () => { const n = 13; for (const s of [1, -1]) for (let k = 0; k < n; k++) b.tube(Array.from({ length: 15 }, (_, i) => surf(i / 14, 6.2831853 * k / n + s * i / 14 * 1.75)), 0.0019, 3); b.tube(Array.from({ length: 21 }, (_, i) => surf(1, 6.2831853 * i / 20)), 0.004, 4);
    for (const s of [1, -1]) b.tube([surf(1, s * 0.5), [0.045, top + 0.06, s * 0.018], [0.016, top + 0.14, s * 0.012], [0, top + 0.205, s * 0.004], [-0.016, top + 0.14, s * 0.012], [-0.045, top + 0.06, s * 0.018], surf(1, Math.PI - s * 0.5)], 0.0048, 5); });
  const lump = (p: V3, q: number, tint: string, mat: number = MAT.plastic) => b.with({ cls: 'surface', mat, tint, grime: 0.15 }, () => b.ellipsoid(v3.add(C, p), [q, q * 0.93, q], 12, 8));
  lump([0.052, -0.095, 0.018], 0.041, '#c8701c'); lump([-0.035, -0.105, 0.022], 0.040, '#d07a22'); lump([0.012, -0.090, -0.034], 0.041, '#c26a1a'); lump([0.075, -0.028, -0.008], 0.039, '#cb7420'); lump([0.004, -0.035, 0.036], 0.040, '#b9651c');
  b.with({ cls: 'surface', mat: MAT.paper, tint: PALETTE.bone, grime: 0.35 }, () => addSdf(b, (x, y, z) => { const q = smin(cap(x, y, z, v3.add(C, [-0.055, -0.03, -0.02]), v3.add(C, [-0.02, 0.17, -0.012]), 0.045, 0.030), ell(x, y, z, v3.add(C, [-0.05, -0.02, -0.02]), [0.05, 0.07, 0.04]), 0.02); return q - 0.006 * Math.sin(x * 110 + y * 60) * Math.sin(y * 70 + z * 50); }, v3.add(C, [-0.13, -0.12, -0.09]), v3.add(C, [0.05, 0.22, 0.06]), 0.009));
  b.with({ cls: 'surface', mat: MAT.blackGlass, tint: '#22382a', grime: 0.1 }, () => b.lathe(v3.add(C, [0.062, -0.03, -0.045]), v3.norm([0.12, 1, 0.05]), [[0.026, 0], [0.030, 0.01], [0.030, 0.12], [0.012, 0.165], [0.012, 0.20], [0.014, 0.202], [0.014, 0.215]], 10, { caps: true }));
  b.with({ cls: 'foliage', mat: MAT.fabric, tint: '#46612e', aux: [0, 0.3, 4, 0], grime: 0.1 }, () => { for (let i = 0; i < 15; i++) { const a = r.range(0, 6.28), l = r.range(0.17, 0.30), w = r.range(0.010, 0.019), B0 = v3.add(C, [0.015 + r.range(-0.02, 0.02), 0.06, 0.02 + r.range(-0.02, 0.02)]), d: V3 = [Math.cos(a) * 0.35, 1, Math.sin(a) * 0.35], s: V3 = [Math.sin(a), 0, -Math.cos(a)]; let prev: number[] | null = null; for (let j = 0; j <= 5; j++) { const t = j / 5, p = v3.add(B0, v3.add(v3.mul(d, l * t), [Math.cos(a) * 0.09 * t * t, -0.10 * t * t, Math.sin(a) * 0.09 * t * t])), ww = w * (0.4 + 1.5 * t * (1 - t) * 1.6) * (1 - 0.6 * t), row = [-1, 1].map(q => b.vert(v3.add(p, v3.mul(s, ww * q)), v3.norm([Math.cos(a), 0.4, Math.sin(a)]), (q + 1) / 2, t)); if (prev) { b.tri(prev[0], prev[1], row[1]); b.tri(prev[0], row[1], row[0]); } prev = row; } } });
}
/** matrix with +Y along `up`, twisted so +Z leans toward `fwd` */
export const aim = (p: V3, up: V3, fwd: V3 = [0, 0, 1]) => { const y = v3.norm(up), x = v3.norm(v3.cross(y, fwd)), z = v3.cross(x, y); return new THREE.Matrix4().set(x[0], y[0], z[0], p[0], x[1], y[1], z[1], p[1], x[2], y[2], z[2], p[2], 0, 0, 0, 1); };
void noise1;
