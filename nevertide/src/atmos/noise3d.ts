/** Tiling 3D noise, made once on the CPU. Every volume, sheet of spray and wave patch in this folder reads from these two textures. */
import * as THREE from 'three';
import { Rng } from '../core/rng';

/** gradient noise on a torus of `per` cells: value about -1..1 */
function gradients(seed: number) { const r = new Rng(seed), g = new Float32Array(256 * 3), p = new Uint8Array(512); for (let i = 0; i < 256; i++) { const z = r.range(-1, 1), a = r.range(0, 6.283185), s = Math.sqrt(1 - z * z); g.set([s * Math.cos(a), s * Math.sin(a), z], i * 3); p[i] = i; } for (let i = 255; i > 0; i--) { const j = r.int(0, i); [p[i], p[j]] = [p[j], p[i]]; } p.copyWithin(256, 0, 256); return { g, p }; }
/** adds `amp` * f(perlin) for a whole N^3 grid */
function layer(out: Float32Array, N: number, per: number, amp: number, seed: number, f: (v: number) => number) {
  const { g, p } = gradients(seed), ax = new Int32Array(N), fx = new Float32Array(N), w = new Float32Array(N); for (let i = 0; i < N; i++) { const x = i / N * per; ax[i] = Math.floor(x); fx[i] = x - ax[i]; const t = fx[i]; w[i] = t * t * t * (t * (t * 6 - 15) + 10); }
  const at = (h: number, x: number, y: number, z: number) => { h *= 3; return g[h] * x + g[h + 1] * y + g[h + 2] * z; };
  for (let k = 0, o = 0; k < N; k++) { const z0 = ax[k], z1 = (z0 + 1) % per, c = fx[k], wz = w[k]; for (let j = 0; j < N; j++) { const y0 = ax[j], y1 = (y0 + 1) % per, b = fx[j], wy = w[j], h00 = p[z0] + y0, h01 = p[z0] + y1, h10 = p[z1] + y0, h11 = p[z1] + y1, q00 = p[h00], q01 = p[h01], q10 = p[h10], q11 = p[h11];
    for (let i = 0; i < N; i++, o++) { const x0 = ax[i], x1 = (x0 + 1) % per, a = fx[i], wx = w[i];
      const n00 = at(p[q00 + x0], a, b, c), n10 = at(p[q00 + x1], a - 1, b, c), n01 = at(p[q01 + x0], a, b - 1, c), n11 = at(p[q01 + x1], a - 1, b - 1, c), m00 = at(p[q10 + x0], a, b, c - 1), m10 = at(p[q10 + x1], a - 1, b, c - 1), m01 = at(p[q11 + x0], a, b - 1, c - 1), m11 = at(p[q11 + x1], a - 1, b - 1, c - 1);
      const u0 = n00 + wx * (n10 - n00), u1 = n01 + wx * (n11 - n01), v0 = m00 + wx * (m10 - m00), v1 = m01 + wx * (m11 - m01), A = u0 + wy * (u1 - u0), B = v0 + wy * (v1 - v0); out[o] += amp * f(1.45 * (A + wz * (B - A))); } } }
}
const half = THREE.DataUtils.toHalfFloat;
function tex(N: number, ch: Float32Array[]): THREE.Data3DTexture {
  const d = new Uint16Array(N * N * N * 4); for (let c = 0; c < 4; c++) { const s = ch[c]; for (let i = 0; i < s.length; i++) d[i * 4 + c] = half(s[i]); }
  const t = new THREE.Data3DTexture(d, N, N, N); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
let made: { noise: THREE.IUniform; curl: THREE.IUniform } | null = null;
/**
 * noise: r = soft fbm (features 1/4 of the tile and smaller), g = finer fbm (1/8), b = wisps: thin bright sheets on dark (1/4), a = second soft fbm. All about 0..1, mean near 0.5 (b: near 0.35)
 * curl: rgb = divergence-free flow, about -1..1 (features 1/3 of the tile), a = fine fbm
 */
export function noiseTextures() {
  if (made) return made; const N = 64, ch = [0, 1, 2, 3].map(() => new Float32Array(N ** 3)), id = (v: number) => v;
  for (const [c, per, amp, s] of [[0, 4, 0.30, 1], [0, 8, 0.17, 2], [0, 16, 0.09, 3], [0, 32, 0.045, 4], [1, 8, 0.31, 5], [1, 16, 0.18, 6], [1, 32, 0.10, 7], [3, 3, 0.32, 11], [3, 6, 0.17, 12], [3, 12, 0.09, 13]] as const) layer(ch[c], N, per, amp, s, id);
  for (const [per, amp, s] of [[4, 0.58, 21], [8, 0.29, 22], [16, 0.15, 23]] as const) layer(ch[2], N, per, amp, s, v => { const r = 1 - Math.min(1, Math.abs(v) * 1.9); return r * r; });
  for (const c of [0, 1, 3]) for (let i = 0; i < ch[c].length; i++) ch[c][i] += 0.5;
  const M = 32, P = [0, 1, 2].map(i => { const a = new Float32Array(M ** 3); layer(a, M, 3, 1, 31 + i, id); layer(a, M, 6, 0.42, 41 + i, id); return a; }), C = [0, 1, 2, 3].map(() => new Float32Array(M ** 3)), I = (x: number, y: number, z: number) => ((z + M) % M * M + (y + M) % M) * M + (x + M) % M; let rms = 0;
  for (let z = 0, o = 0; z < M; z++) for (let y = 0; y < M; y++) for (let x = 0; x < M; x++, o++) { const dx = (a: Float32Array) => a[I(x + 1, y, z)] - a[I(x - 1, y, z)], dy = (a: Float32Array) => a[I(x, y + 1, z)] - a[I(x, y - 1, z)], dz = (a: Float32Array) => a[I(x, y, z + 1)] - a[I(x, y, z - 1)]; C[0][o] = dy(P[2]) - dz(P[1]); C[1][o] = dz(P[0]) - dx(P[2]); C[2][o] = dx(P[1]) - dy(P[0]); rms += C[0][o] ** 2 + C[1][o] ** 2 + C[2][o] ** 2; }
  rms = Math.sqrt(rms / M ** 3 / 3); for (let c = 0; c < 3; c++) for (let i = 0; i < C[c].length; i++) C[c][i] *= 0.5 / rms; layer(C[3], M, 8, 0.5, 51, id);
  return made = { noise: { value: tex(N, ch) }, curl: { value: tex(M, C) } };
}
