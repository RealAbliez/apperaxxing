/**
 * Fixed-seed low-discrepancy numbers. Every 2D pair is an independently Owen-scrambled, independently shuffled Sobol (0,2)-sequence
 * (Burley 2020), so for power-of-two N each pair is perfectly stratified in 1D and 2D and different pairs do not correlate.
 * Nothing here depends on the frame: the same N gives the same numbers for all 720 frames, so residual noise never crawls.
 */
import * as THREE from 'three';
const rev = (x: number) => { x = ((x >>> 1) & 0x55555555) | ((x & 0x55555555) << 1); x = ((x >>> 2) & 0x33333333) | ((x & 0x33333333) << 2); x = ((x >>> 4) & 0x0f0f0f0f) | ((x & 0x0f0f0f0f) << 4); x = ((x >>> 8) & 0x00ff00ff) | ((x & 0x00ff00ff) << 8); return ((x >>> 16) | (x << 16)) >>> 0; };
const lk = (x: number, seed: number) => { x = (x + seed) | 0; x ^= Math.imul(x, 0x6c50b47c); x ^= Math.imul(x, 0xb82f1e52); x ^= Math.imul(x, 0xc7afe638); x ^= Math.imul(x, 0x8d22f6e6); return x >>> 0; };
const owen = (x: number, seed: number) => rev(lk(rev(x), seed));
const mix = (a: number, b: number) => { let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 0x7f4a7c15, 0xc2b2ae35); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15; return h >>> 0; };
/** second Sobol dimension (the first is the van der Corput bit reversal) */
const DIR2 = (() => { const v = new Uint32Array(32); v[0] = 0x80000000; for (let i = 1; i < 32; i++) v[i] = (v[i - 1] ^ (v[i - 1] >>> 1)) >>> 0; return v; })();
const sobol2 = (i: number) => { let x = 0; for (let b = 0; i; i >>>= 1, b++) if (i & 1) x ^= DIR2[b]; return x >>> 0; };
/** dimension pairs */
export const DIM = { pixel: 0, lens: 1, time: 2, sky: 3, moon: 4, fog: 5, refl: 6, misc: 7, fwd: 8, ssr: 9, noise: 10, grid: 11, light: 16 } as const;
export function sample2(i: number, dim: number): [number, number] {
  const j = owen(i, mix(dim, 11)); return [owen(rev(j), mix(dim, 23)) / 4294967296, owen(sobol2(j), mix(dim, 37)) / 4294967296];
}

const gaussInv = (u: number): number => { // Acklam's inverse normal CDF, plenty for a pixel filter
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239], b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572],
    c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783], d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  if (u < 0.02425) { const q = Math.sqrt(-2 * Math.log(u)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  if (u > 0.97575) return -gaussInv(1 - u);
  const q = u - 0.5, r = q * q; return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
};
/** pixel filter by importance sampling: Gaussian, sigma 0.48 px, cut at 1.3 px. All samples then weigh the same. */
export function pixelJitter(u: [number, number]): [number, number] { const lo = 0.0034, f = (x: number) => gaussInv(lo + (1 - 2 * lo) * x) * 0.48; return [f(u[0]), f(u[1])]; }

/** point on the lens, unit radius: nine soft blades, slightly narrower than tall */
export function lensPoint(u: [number, number]): [number, number] {
  const a = 2 * u[0] - 1, b = 2 * u[1] - 1; let r = 0, th = 0; if (a !== 0 || b !== 0) { if (Math.abs(a) > Math.abs(b)) { r = a; th = Math.PI / 4 * (b / a); } else { r = b; th = Math.PI / 2 - Math.PI / 4 * (a / b); } }
  if (r < 0) { r = -r; th += Math.PI; } const n = 9, seg = 2 * Math.PI / n, k = ((th + 0.21) % seg + seg) % seg - seg / 2, poly = Math.cos(seg / 2) / Math.cos(k); r *= 0.55 + 0.45 * poly;
  return [r * Math.cos(th) * 0.93, r * Math.sin(th)];
}
/** point in the unit ball (or, with `disc`, on the unit disc) for area lights */
export function ballPoint(u: [number, number], w: number): [number, number, number] { const z = 1 - 2 * u[0], s = Math.sqrt(Math.max(0, 1 - z * z)), p = 2 * Math.PI * u[1], r = Math.cbrt(w); return [r * s * Math.cos(p), r * s * Math.sin(p), r * z]; }
export function discPoint(u: [number, number]): [number, number] { const r = Math.sqrt(u[0]), p = 2 * Math.PI * u[1]; return [r * Math.cos(p), r * Math.sin(p)]; }

/** 64 x 64 tileable blue noise, four independent channels: void-and-cluster (Ulichney). RGBA32F, nearest, repeat. */
export function blueNoise(): THREE.DataTexture {
  const S = 64, n = S * S, out = new Float32Array(n * 4), R = 6, sig = 1.5, K: number[] = []; for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) K.push(Math.exp(-(x * x + y * y) / (2 * sig * sig)));
  for (let ch = 0; ch < 4; ch++) {
    const e = new Float32Array(n), on = new Uint8Array(n), rank = new Int32Array(n).fill(-1); const put = (i: number, s: number) => { const X = i % S, Y = (i / S) | 0; let k = 0; for (let y = -R; y <= R; y++) { const yy = ((Y + y + S) % S) * S; for (let x = -R; x <= R; x++) e[yy + (X + x + S) % S] += s * K[k++]; } };
    const tight = () => { let b = -1, v = -1; for (let i = 0; i < n; i++) if (on[i] && e[i] > v) { v = e[i]; b = i; } return b; }, empty = () => { let b = -1, v = 1e9; for (let i = 0; i < n; i++) if (!on[i] && e[i] < v) { v = e[i]; b = i; } return b; };
    const n0 = 400; let placed = 0; for (let k = 0; placed < n0; k++) { const i = mix(k, 101 + ch) % n; if (!on[i]) { on[i] = 1; put(i, 1); placed++; } }
    for (let g = 0; g < 4000; g++) { const c = tight(); on[c] = 0; put(c, -1); const v = empty(); on[v] = 1; put(v, 1); if (v === c) break; }
    const on0 = on.slice(), e0 = e.slice(); for (let r = n0 - 1; r >= 0; r--) { const c = tight(); on[c] = 0; put(c, -1); rank[c] = r; } on.set(on0); e.set(e0);
    for (let r = n0; r < n; r++) { const v = empty(); on[v] = 1; put(v, 1); rank[v] = r; } for (let i = 0; i < n; i++) out[i * 4 + ch] = (rank[i] + 0.5) / n;
  }
  const t = new THREE.DataTexture(out, S, S, THREE.RGBAFormat, THREE.FloatType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t;
}

/** total reflectance of the GGX lobe as scale and bias on F0, by roughness (x) and N.V (y): 32 x 32, RG16F, linear */
export function lobeTable(): THREE.DataTexture {
  const S = 32, n = 256, out = new Uint16Array(S * S * 2), lam = (a: number, c: number) => 0.5 * (Math.sqrt(1 + a * a * (1 / (c * c) - 1)) - 1), P = Array.from({ length: n }, (_, i) => sample2(i, 90));
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const r = (x + 0.5) / S, a = Math.max(r * r, 1e-4), nv = (y + 0.5) / S, vx = Math.sqrt(1 - nv * nv), lv = lam(a, nv); let A = 0, B = 0; const hl = Math.hypot(a * vx, nv), hx = a * vx / hl, hz = nv / hl;
    for (const u of P) { const R = Math.sqrt(u[0]), p = 6.283185307 * u[1], t1 = R * Math.cos(p), s = 0.5 * (1 + hz), t2 = (1 - s) * Math.sqrt(1 - t1 * t1) + s * R * Math.sin(p), t3 = Math.sqrt(Math.max(0, 1 - t1 * t1 - t2 * t2)); // tangent frame of h: T = y, B = h x T = (-hz, 0, hx)
      let mx = a * (-hz * t2 + hx * t3), my = a * t1, mz = Math.max(1e-6, hx * t2 + hz * t3); const l = Math.hypot(mx, my, mz); mx /= l; my /= l; mz /= l; const vh = vx * mx + nv * mz, nl = 2 * vh * mz - nv; if (nl <= 1e-5) continue; const w = (1 + lv) / (1 + lv + lam(a, nl)), f = (1 - Math.min(1, Math.max(0, vh))) ** 5; A += w * (1 - f); B += w * f; }
    out[(y * S + x) * 2] = THREE.DataUtils.toHalfFloat(A / n); out[(y * S + x) * 2 + 1] = THREE.DataUtils.toHalfFloat(B / n);
  }
  const t = new THREE.DataTexture(out, S, S, THREE.RGFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
