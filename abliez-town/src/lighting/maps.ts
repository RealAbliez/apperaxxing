/**
 * Two small ground maps per shot, baked from the lights that really exist in it.
 *   A rgb  the glow all lamps together put into the mist (light that has scattered more than once), a unused
 *   B r    how thick the mist lies (0.5 = normal), g steam from stalls and grates, b how much taller it stands (falls at the foot of the Wall)
 */
import * as THREE from 'three';
import type { CityLight, ShotId } from '../core/types';
import { WALL } from '../core/canon';
import { clamp, fbm2, smoothstep } from '../core/rng';
import type { ShotLook } from './table';

export interface Maps { a: THREE.DataTexture; b: THREE.DataTexture }
const W = 160, H = 160;
/** separable blur, sigma in cells */
function blur(src: Float32Array, sx: number, sy: number) {
  const pass = (s: Float32Array, sig: number, dx: number, n: number, m: number, dy: number) => { if (sig < 0.3) return s; const o = new Float32Array(s.length), R = Math.min(n - 1, Math.ceil(sig * 2.6)), k = Array.from({ length: R + 1 }, (_, i) => Math.exp(-i * i / (2 * sig * sig))), t = k[0] + 2 * k.slice(1).reduce((a, b) => a + b, 0); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { let v = 0; for (let q = -R; q <= R; q++) { const p = i + q; if (p >= 0 && p < n) v += k[Math.abs(q)] * s[(j * dy + p * dx) * 3 + c]; } o[(j * dy + i * dx) * 3 + c] = v / t; } return o; };
  return pass(pass(src, sx, 1, W, H, W), sy, W, H, W, 1);
}
const tex = (d: Uint8Array | Uint16Array, half: boolean) => { const t = new THREE.DataTexture(d as unknown as Uint8Array<ArrayBuffer>, W, H, THREE.RGBAFormat, half ? THREE.HalfFloatType : THREE.UnsignedByteType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t; };
export function bakeMaps(shot: ShotId, L: ShotLook, lights: CityLight[], leaks: { pos: readonly number[]; strength: number; fall: number }[]): Maps {
  const [x0, z0, x1, z1] = L.map, cw = (x1 - x0) / W, ch = (z1 - z0) / H, raw = new Float32Array(W * H * 3), low = x1 - x0 > 600 ? 220 : 1e9; // seen from above, only lamps down in the streets light the street mist: floods high on the Wall would drown them
  for (const l of lights) { if (!l.shots.includes(shot) || l.fill || l.update || l.name === 'whale' || l.fog === 0) continue; const i = Math.floor((l.pos[0] - x0) / cw), j = Math.floor((l.pos[2] - z0) / ch); if (i < 0 || j < 0 || i >= W || j >= H) continue; for (let c = 0; c < 3; c++) raw[(j * W + i) * 3 + c] += l.power * l.color[c] * Math.exp(-Math.max(0, l.pos[1] - 60) / low); }
  const n = blur(raw, L.blur[0] / cw, L.blur[0] / ch), f = blur(raw, L.blur[1] / cw, L.blur[1] / ch), a = new Uint16Array(W * H * 4), b = new Uint8Array(W * H * 4), lum: number[] = [];
  for (let i = 0; i < W * H; i++) { const v = (k: number) => 0.45 * n[i * 3 + k] + 0.55 * f[i * 3 + k]; lum.push(0.2126 * v(0) + 0.7152 * v(1) + 0.0722 * v(2)); }
  const ref = Math.max(1e-9, lum.slice().sort((p, q) => p - q)[Math.floor(W * H * 0.97)]); // 1 = the busiest streets, whatever the number of lamps
  for (let i = 0; i < W * H; i++) for (let k = 0; k < 4; k++) a[i * 4 + k] = THREE.DataUtils.toHalfFloat(k > 2 ? 1 : Math.min(2.2, (0.45 * n[i * 3 + k] + 0.55 * f[i * 3 + k]) / ref * Math.pow(Math.max(1e-6, lum[i] / ref), L.glowGamma - 1)));
  const big = x1 - x0 > 600; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const x = x0 + (i + 0.5) * cw, z = z0 + (j + 0.5) * ch; let d = 0.5, g = 0, t = 0;
    if (big) { // banks of mist kilometres wide; piled up at the foot of the Wall and thickest under the falls
      const q0 = fbm2(x / 760 + 3.1, z / 760 + 8.7, 3, 71); d = 0.5 * (0.22 + 1.75 * smoothstep(0.28, 0.72, q0)); const w = WALL.radius - WALL.batter - Math.hypot(x - WALL.cx, z - WALL.cz), near = smoothstep(800, 40, w); d += 0.24 * near; t = 0.22 * smoothstep(0.35, 0.75, q0) + 0.45 * near; if (w < 900) for (const q of leaks) { const r = Math.hypot(x - q.pos[0], z - q.pos[2]), k = q.strength * smoothstep(420, 60, r); d += 0.13 * k; t += 0.55 * k * clamp(q.fall / 300); }
    } else d = 0.5 * (0.7 + 0.6 * fbm2(x / 9 + 3.1, z / 9 + 8.7, 3, 71));
    for (const [px, pz, r, k] of L.fog.puffs) { const q = ((x - px) ** 2 + (z - pz) ** 2) / (r * r); if (q < 6) g += k * Math.exp(-q * 1.4); }
    b.set([Math.round(255 * clamp(d)), Math.round(255 * clamp(g)), Math.round(255 * clamp(t)), 255], (j * W + i) * 4);
  }
  return { a: tex(a, true), b: tex(b, false) };
}
