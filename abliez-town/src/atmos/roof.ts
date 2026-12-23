/** What the rain lands on. Looks straight down on everything built so far and keeps the highest surface below a ceiling, on a fine grid: awnings, tarps, stalls, crates, the deck. */
import * as THREE from 'three';
import type { V3 } from '../core/types';
import { Rng } from '../core/rng';

export interface RoofMap { x0: number; z0: number; cell: number; nx: number; nz: number; h: Float32Array; at(x: number, z: number): number; uniforms: Record<string, THREE.IUniform> }
export function roofMap(root: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, cell: number, ground: number, ceil: number, yieldFn?: () => Promise<void>): Promise<RoofMap> { return build(root, x0, x1, z0, z1, cell, ground, ceil, yieldFn); }
async function build(root: THREE.Object3D, x0: number, x1: number, z0: number, z1: number, cell: number, ground: number, ceil: number, yieldFn?: () => Promise<void>): Promise<RoofMap> {
  const nx = Math.ceil((x1 - x0) / cell), nz = Math.ceil((z1 - z0) / cell), h = new Float32Array(nx * nz).fill(ground); root.updateMatrixWorld(true); const M: THREE.Matrix4[] = [], G: THREE.BufferGeometry[] = [], tmp = new THREE.Matrix4(), box = new THREE.Box3(), want = new THREE.Box3(new THREE.Vector3(x0, ground + 0.05, z0), new THREE.Vector3(x1, ceil, z1));
  root.traverse(o => { const m = o as THREE.InstancedMesh; if (!m.isMesh || !m.geometry.attributes.position || (m.material as THREE.Material).depthWrite === false) return; const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); const add = (x: THREE.Matrix4) => { box.copy(g.boundingBox!).applyMatrix4(x); if (box.intersectsBox(want)) { M.push(x.clone()); G.push(g); } }; if (m.isInstancedMesh) for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, tmp); add(tmp.premultiply(m.matrixWorld)); } else add(m.matrixWorld); });
  const v = [0, 0, 0, 0, 0, 0, 0, 0, 0];
  for (let q = 0; q < G.length; q++) {
    if (yieldFn && q % 8 === 0) await yieldFn(); const p = G[q].attributes.position, ix = G[q].index, n = ix ? ix.count : p.count, e = M[q].elements, P = p.array as Float32Array;
    for (let t = 0; t < n; t += 3) {
      let lo = 1e9, hi = -1e9, ax = 1e9, bx = -1e9, az = 1e9, bz = -1e9;
      for (let k = 0; k < 3; k++) { const i = (ix ? ix.array[t + k] : t + k) * 3, a = P[i], b = P[i + 1], c = P[i + 2], x = (e[0] * a + e[4] * b + e[8] * c + e[12] - x0) / cell, y = e[1] * a + e[5] * b + e[9] * c + e[13], z = (e[2] * a + e[6] * b + e[10] * c + e[14] - z0) / cell; v[k * 3] = x; v[k * 3 + 1] = y; v[k * 3 + 2] = z; lo = Math.min(lo, y); hi = Math.max(hi, y); ax = Math.min(ax, x); bx = Math.max(bx, x); az = Math.min(az, z); bz = Math.max(bz, z); }
      if (hi < ground + 0.03 || hi > ceil || bx < 0 || az > nz || bz < 0 || ax > nx) continue;
      const D = (v[3] - v[0]) * (v[8] - v[2]) - (v[6] - v[0]) * (v[5] - v[2]); { const i = Math.floor((v[0] + v[3] + v[6]) / 3), k = Math.floor((v[2] + v[5] + v[8]) / 3); if (i >= 0 && k >= 0 && i < nx && k < nz) h[k * nx + i] = Math.max(h[k * nx + i], (v[1] + v[4] + v[7]) / 3); } if (Math.abs(D) < 1e-6) continue;
      for (let k = Math.max(0, Math.floor(az)); k <= Math.min(nz - 1, bz); k++) for (let i = Math.max(0, Math.floor(ax)); i <= Math.min(nx - 1, bx); i++) { const X = i + 0.5 - v[0], Z = k + 0.5 - v[2], u = (X * (v[8] - v[2]) - (v[6] - v[0]) * Z) / D, w = ((v[3] - v[0]) * Z - X * (v[5] - v[2])) / D; if (u < -0.01 || w < -0.01 || u + w > 1.01) continue; const y = v[1] + u * (v[4] - v[1]) + w * (v[7] - v[1]); if (y > h[k * nx + i]) h[k * nx + i] = y; }
    }
  }
  const t = new THREE.DataTexture(h, nx, nz, THREE.RedFormat, THREE.FloatType); t.needsUpdate = true;
  return { x0, z0, cell, nx, nz, h, at(x, z) { const i = Math.floor((x - x0) / cell), k = Math.floor((z - z0) / cell); return i < 0 || k < 0 || i >= nx || k >= nz ? ground : h[k * nx + i]; }, uniforms: { uRoof: { value: t }, uRoofB: { value: new THREE.Vector4(x0, z0, 1 / cell, ground) } } };
}
export const ROOF_GLSL = /* glsl */`
uniform highp sampler2D uRoof;uniform vec4 uRoofB;
float roofY(vec2 xz){ivec2 i=ivec2(floor((xz-uRoofB.xy)*uRoofB.z)),n=textureSize(uRoof,0);return i.x<0||i.y<0||i.x>=n.x||i.y>=n.y?uRoofB.w:texelFetch(uRoof,i,0).r;}
`;
export interface Edge { /** where the water lets go */ p: V3; /** height it lands on */ land: number; /** how much of a low corner this is, metres below its neighbours */ low: number }
/** points on the rims of awnings and roofs, low ones first: that is where water collects and falls */
export function dripEdges(R: RoofMap, minY: number, seed: string, n: number, z0: number, z1: number): Edge[] {
  const r = new Rng(seed), { nx, nz, h } = R, out: Edge[] = [], cand: { i: number; k: number; land: number; low: number }[] = [], D = Math.max(2, Math.round(0.16 / R.cell)), at = (i: number, k: number) => h[Math.max(0, Math.min(nz - 1, k)) * nx + Math.max(0, Math.min(nx - 1, i))];
  for (let k = D; k < nz - D; k++) for (let i = D; i < nx - D; i++) { const y = h[k * nx + i], z = R.z0 + (k + 0.5) * R.cell; if (y < minY || z < z0 || z > z1) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const g = at(i + a * D, k + b * D), g1 = at(i + a, k + b); if (y - g > 0.9 && y - g1 > 0.9) { let s = 0, c = 0; for (let w = -9; w <= 9; w++) { const q = at(i + b * w, k + a * w); if (Math.abs(q - y) < 0.5) { s += q; c++; } } if (c > 6) cand.push({ i: i + a, k: k + b, land: g1, low: s / c - y }); break; } } }
  cand.sort((a, b) => b.low - a.low); const free = (x: number, z: number, d: number) => out.every(q => (q.p[0] - x) ** 2 + (q.p[2] - z) ** 2 > d * d);
  for (const pass of [0, 1]) for (let t = 0; t < 6000 && out.length < (pass ? n : n * 0.45) && cand.length; t++) { const c = pass ? r.pick(cand) : cand[Math.floor(cand.length * 0.12 * r.next())], x = R.x0 + (c.i + r.next()) * R.cell, z = R.z0 + (c.k + r.next()) * R.cell, y = Math.max(at(c.i - 1, c.k), at(c.i + 1, c.k), at(c.i, c.k - 1), at(c.i, c.k + 1)); if (free(x, z, pass ? 0.09 : 0.3) && y > c.land + 0.8) out.push({ p: [x, Math.min(y, 40), z], land: c.land, low: c.low }); }
  return out;
}
