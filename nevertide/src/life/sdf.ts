/** Signed distance modelling: smooth organic shapes (coats, hoods, boots, bags, cats, fish) meshed with surface nets. */
import type { V3 } from '../core/types';
export type SDF = (x: number, y: number, z: number) => number;
export const smin = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
export const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);
/** tapered capsule */
export function cap(x: number, y: number, z: number, a: V3, b: V3, ra: number, rb: number): number {
  const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2], l = bx * bx + by * by + bz * bz || 1e-9;
  let t = (px * bx + py * by + pz * bz) / l; t = t < 0 ? 0 : t > 1 ? 1 : t; const dx = px - bx * t, dy = py - by * t, dz = pz - bz * t; return Math.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t);
}
/** ellipsoid, first-order distance */
export function ell(x: number, y: number, z: number, c: V3, r: V3): number {
  const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], q = Math.sqrt(a * a + b * b + d * d); if (q < 1e-4) return -Math.min(r[0], r[1], r[2]);
  const g = Math.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2) / q; return (q - 1) / g;
}
/** rounded box */
export function rbox(x: number, y: number, z: number, c: V3, h: V3, r: number): number {
  const a = Math.abs(x - c[0]) - h[0] + r, b = Math.abs(y - c[1]) - h[1] + r, d = Math.abs(z - c[2]) - h[2] + r; return Math.hypot(Math.max(a, 0), Math.max(b, 0), Math.max(d, 0)) + Math.min(Math.max(a, b, d), 0) - r;
}
export interface Mesh { pos: number[]; idx: number[]; nor: number[] }
/** naive surface nets on a block-culled grid, vertices projected back on the true surface */
export function polygonise(f: SDF, lo: V3, hi: V3, cell: number, lip = 1.7): Mesh {
  const B = 4, nb = [0, 1, 2].map(i => Math.max(1, Math.ceil((hi[i] - lo[i]) / cell / B))), n = nb.map(k => k * B), sx = n[0] + 1, sy = n[1] + 1, sz = n[2] + 1, V = new Float32Array(sx * sy * sz).fill(NaN);
  const at = (i: number, j: number, k: number) => i + sx * (j + sy * k), X = (i: number) => lo[0] + i * cell, Y = (j: number) => lo[1] + j * cell, Z = (k: number) => lo[2] + k * cell, act: [number, number, number][] = [], rad = cell * B * 0.8661 * lip;
  for (let c = 0; c < nb[2]; c++) for (let b = 0; b < nb[1]; b++) for (let a = 0; a < nb[0]; a++) {
    if (Math.abs(f(X(a * B + 2), Y(b * B + 2), Z(c * B + 2))) > rad) continue; act.push([a, b, c]);
    for (let k = 0; k <= B; k++) for (let j = 0; j <= B; j++) for (let i = 0; i <= B; i++) { const q = at(a * B + i, b * B + j, c * B + k); if (V[q] !== V[q]) V[q] = f(X(a * B + i), Y(b * B + j), Z(c * B + k)); }
  }
  const id = new Map<number, number>(), pos: number[] = [], nor: number[] = [], idx: number[] = [], e = cell * 0.35;
  const cellVert = (i: number, j: number, k: number): number => {
    const key = at(i, j, k), got = id.get(key); if (got !== undefined) return got; let px = 0, py = 0, pz = 0, m = 0; const v = [0, 0, 0, 0, 0, 0, 0, 0]; for (let c = 0; c < 8; c++) v[c] = V[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))];
    for (let c = 0; c < 8; c++) for (const b of [1, 2, 4]) if (!(c & b)) { const d = c | b, va = v[c], vb = v[d]; if ((va < 0) === (vb < 0) || va !== va || vb !== vb) continue; const t = va / (va - vb); px += (c & 1) + (b === 1 ? t : 0); py += (c >> 1 & 1) + (b === 2 ? t : 0); pz += (c >> 2) + (b === 4 ? t : 0); m++; }
    m = m || 1; let x = X(i) + px / m * cell, y = Y(j) + py / m * cell, z = Z(k) + pz / m * cell, gx = 0, gy = 1, gz = 0;
    for (let s = 0; s < 2; s++) { const d = f(x, y, z); gx = f(x + e, y, z) - f(x - e, y, z); gy = f(x, y + e, z) - f(x, y - e, z); gz = f(x, y, z + e) - f(x, y, z - e); const l = Math.sqrt(gx * gx + gy * gy + gz * gz) || 1, st = Math.max(-0.5 * cell, Math.min(0.5 * cell, d * 2 * e / l)); gx /= l; gy /= l; gz /= l; if (s === 0) { x -= gx * st; y -= gy * st; z -= gz * st; } }
    const r = pos.length / 3; pos.push(x, y, z); nor.push(gx, gy, gz); id.set(key, r); return r;
  };
  const quad = (a: number, b: number, c: number, d: number, flip: boolean) => { if (flip) { const s = b; b = d; d = s; } const D = (p: number, q: number) => (pos[p * 3] - pos[q * 3]) ** 2 + (pos[p * 3 + 1] - pos[q * 3 + 1]) ** 2 + (pos[p * 3 + 2] - pos[q * 3 + 2]) ** 2; if (D(a, c) < D(b, d)) idx.push(a, b, c, a, c, d); else idx.push(a, b, d, b, c, d); };
  for (const [a, b, c] of act) for (let k = c * B; k < c * B + B; k++) for (let j = b * B; j < b * B + B; j++) for (let i = a * B; i < a * B + B; i++) {
    const v = V[at(i, j, k)]; const s = v < 0;
    if (j && k) { const w = V[at(i + 1, j, k)]; if (w === w && (w < 0) !== s) quad(cellVert(i, j - 1, k - 1), cellVert(i, j, k - 1), cellVert(i, j, k), cellVert(i, j - 1, k), !s); }
    if (i && k) { const w = V[at(i, j + 1, k)]; if (w === w && (w < 0) !== s) quad(cellVert(i - 1, j, k - 1), cellVert(i - 1, j, k), cellVert(i, j, k), cellVert(i, j, k - 1), !s); }
    if (i && j) { const w = V[at(i, j, k + 1)]; if (w === w && (w < 0) !== s) quad(cellVert(i - 1, j - 1, k), cellVert(i, j - 1, k), cellVert(i, j, k), cellVert(i - 1, j, k), !s); }
  }
  return { pos, idx, nor };
}
