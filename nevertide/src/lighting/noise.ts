/** Small tileable noise volumes, made once. Fog and sky read them instead of computing noise per sample. */
import * as THREE from 'three';
import { hash3 } from '../core/rng';
/** 3D gradient noise that repeats every `n` cells */
function grad(n: number, seed: number) {
  const G = new Float32Array(n * n * n * 3); for (let i = 0; i < n * n * n; i++) { const z = 1 - 2 * hash3(i, seed, 1), a = 6.2831853 * hash3(i, seed, 2), s = Math.sqrt(1 - z * z); G[i * 3] = s * Math.cos(a); G[i * 3 + 1] = s * Math.sin(a); G[i * 3 + 2] = z; }
  const q = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
  return (x: number, y: number, z: number) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), fx = x - i, fy = y - j, fz = z - k, u = q(fx), v = q(fy), w = q(fz); let s = 0; for (let c = 0; c < 8; c++) { const a = c & 1, b = c >> 1 & 1, d = c >> 2, o = (((k + d) % n * n + (j + b) % n) * n + (i + a) % n) * 3; s += (a ? u : 1 - u) * (b ? v : 1 - v) * (d ? w : 1 - w) * (G[o] * (fx - a) + G[o + 1] * (fy - b) + G[o + 2] * (fz - d)); } return s; };
}
/** r = soft billows with wisps, spread over 0..1 with mean 0.5 */
export function fogVolume(N = 64): THREE.Data3DTexture {
  const f = [[3, 1], [6, 0.52], [12, 0.30], [24, 0.15]].map(([n, a], i) => ({ n, a, g: grad(n, 11 + i) })), v = new Float32Array(N * N * N); let o = 0, lo = 9, hi = -9;
  for (let k = 0; k < N; k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let s = 0; const w = 0.35 * f[0].g(i / N * 3, j / N * 3, (k / N * 3 + 1.5) % 3); for (const { n, a, g } of f) { const d = n < 12 ? 0 : w; s += a * g(((i / N + d * 0.3 + 1) % 1) * n, ((j / N + 1) % 1) * n, ((k / N + d * 0.3 + 1) % 1) * n); } v[o++] = s; lo = Math.min(lo, s); hi = Math.max(hi, s); }
  const s = Float32Array.from(v).sort(), a = s[Math.floor(s.length * 0.01)], b = s[Math.floor(s.length * 0.99)], d = new Uint8Array(v.length); for (let i = 0; i < v.length; i++) d[i] = Math.round(255 * Math.min(1, Math.max(0, (v[i] - a) / (b - a))));
  const t = new THREE.Data3DTexture(d, N, N, N); t.format = THREE.RedFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
/** clouds and gusts: r = billow fbm, g = finer independent fbm. Tiles */
export function skyNoise(N = 512): THREE.DataTexture {
  const d = new Uint8Array(N * N * 2), layer = (seed: number, base: number, oct: number) => { const f = Array.from({ length: oct }, (_, i) => ({ n: base << i, a: Math.pow(0.54, i), g: grad(Math.min(base << i, 64), seed + i) })), v = new Float32Array(N * N); let o = 0; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let s = 0; for (const { n, a, g } of f) s += a * g((i / N * n) % Math.min(n, 64), (j / N * n) % Math.min(n, 64), 0.37 + a); v[o++] = s; } const s = Float32Array.from(v).sort(), a = s[Math.floor(s.length * 0.004)], b = s[Math.floor(s.length * 0.996)]; return v.map(x => Math.min(1, Math.max(0, (x - a) / (b - a)))); };
  const A = layer(41, 4, 6), B = layer(77, 8, 5); for (let i = 0; i < N * N; i++) { d[i * 2] = Math.round(A[i] * 255); d[i * 2 + 1] = Math.round(B[i] * 255); }
  const t = new THREE.DataTexture(d, N, N, THREE.RGFormat, THREE.UnsignedByteType); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.unpackAlignment = 1; t.anisotropy = 4; t.needsUpdate = true; return t;
}
