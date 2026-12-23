/** Cameras with explicit matrices: off-axis lens shear, sub-pixel jitter, crop windows, mirrored views, light views. Nothing here touches three's own camera maths. */
import * as THREE from 'three';
import type { CameraState, V3 } from '../core/types';
import { GATE_W } from '../core/canon';
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: V3): V3 => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const vec = { sub, dot, cross, norm, mad: (a: V3, b: V3, s: number): V3 => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s] };

/** a view: eye, right/up/forward axes, projection. `cam` is what three renders with. */
export class View {
  cam = new THREE.Camera(); eye: V3 = [0, 0, 0]; R: V3 = [1, 0, 0]; U: V3 = [0, 1, 0]; F: V3 = [0, 0, -1]; near = 0.1; far = 1000;
  /** column-major projection, as three stores it */ P = new Float64Array(16); vp = new THREE.Matrix4(); inv = new THREE.Matrix4();
  constructor() { this.cam.matrixAutoUpdate = this.cam.matrixWorldAutoUpdate = false; }
  pose(eye: V3, R: V3, U: V3, F: V3) { this.eye = eye; this.R = R; this.U = U; this.F = F; return this; }
  lookAt(c: CameraState) { const F = norm(sub(c.target, c.pos)); let R = norm(cross(F, [0, 1, 0])), U = cross(R, F); if (c.roll) { const s = Math.sin(c.roll), k = Math.cos(c.roll), r = R; R = [k * r[0] + s * U[0], k * r[1] + s * U[1], k * r[2] + s * U[2]]; U = [k * U[0] - s * r[0], k * U[1] - s * r[1], k * U[2] - s * r[2]]; } this.near = c.near; this.far = c.far; return this.pose(c.pos, R, U, F); }
  /** sx, sy = 1/tan(half angle). shx, shy: the picture shifts by this much in NDC */
  persp(sx: number, sy: number, shx: number, shy: number, near = this.near, far = this.far) { const P = this.P.fill(0); this.near = near; this.far = far; P[0] = sx; P[5] = sy; P[8] = -shx; P[9] = -shy; P[10] = -(far + near) / (far - near); P[11] = -1; P[14] = -2 * far * near / (far - near); return this; }
  ortho(half: number, near: number, far: number) { const P = this.P.fill(0); this.near = near; this.far = far; P[0] = P[5] = 1 / half; P[10] = -2 / (far - near); P[14] = -(far + near) / (far - near); P[15] = 1; return this; }
  /** keep only the NDC window [x0,x1] x [y0,y1] and stretch it over the target */
  crop(x0: number, x1: number, y0: number, y1: number) { const P = this.P, a = 2 / (x1 - x0), b = 2 / (y1 - y0), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; for (let c = 0; c < 4; c++) { P[c * 4] = a * (P[c * 4] - cx * P[c * 4 + 3]); P[c * 4 + 1] = b * (P[c * 4 + 1] - cy * P[c * 4 + 3]); } return this; }
  /** mirror another view in the plane y = h. The image comes out flipped left-right, so triangle winding is untouched; project with `vp` and it lines up by itself. */
  mirrorOf(v: View, h: number) { const m = (d: V3): V3 => [d[0], -d[1], d[2]], n = (d: V3): V3 => [-d[0], d[1], -d[2]]; this.pose([v.eye[0], 2 * h - v.eye[1], v.eye[2]], n(v.R), m(v.U), m(v.F)); this.P.set(v.P); this.P[8] = -this.P[8]; this.near = v.near; this.far = v.far; return this; }
  /** Lengyel's oblique near plane: clip everything below y = h. Call last. */
  clipBelow(h: number) {
    const P = this.P, C = [this.R[1], this.U[1], -this.F[1], this.eye[1] - h]; // plane normal +y seen from this eye
    const qx = (Math.sign(C[0]) + P[8]) / P[0], qy = (Math.sign(C[1]) + P[9]) / P[5], qw = (1 + P[10]) / P[14], s = 2 / (C[0] * qx + C[1] * qy - C[2] + C[3] * qw);
    P[2] = C[0] * s; P[6] = C[1] * s; P[10] = C[2] * s + 1; P[14] = C[3] * s; return this;
  }
  finish() {
    const c = this.cam, { R, U, F, eye: e } = this; c.matrixWorld.set(R[0], U[0], -F[0], e[0], R[1], U[1], -F[1], e[1], R[2], U[2], -F[2], e[2], 0, 0, 0, 1);
    c.matrixWorldInverse.set(R[0], R[1], R[2], -dot(R, e), U[0], U[1], U[2], -dot(U, e), -F[0], -F[1], -F[2], dot(F, e), 0, 0, 0, 1);
    c.projectionMatrix.fromArray(this.P); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); this.vp.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.inv.copy(this.vp).invert(); return this;
  }
  /** world ray for buffer pixel (x, y): ray = r0 + x * rx + y * ry, scaled so its component along F is 1 */
  rays(w: number, h: number) { const P = this.P, { R, U, F } = this, ax = 2 / w / P[0], ay = 2 / h / P[5], bx = (P[8] - 1) / P[0], by = (P[9] - 1) / P[5]; return { r0: [0, 1, 2].map(i => F[i] + R[i] * bx + U[i] * by) as V3, rx: R.map(v => v * ax) as V3, ry: U.map(v => v * ay) as V3 }; }
  /** NDC of a world point, or null behind the eye */
  project(p: V3): [number, number, number] | null { const d = sub(p, this.eye), x = dot(d, this.R), y = dot(d, this.U), z = dot(d, this.F); if (z <= 1e-6) return null; return [(this.P[0] * x - this.P[8] * z) / z, (this.P[5] * y - this.P[9] * z) / z, z]; }
}
/** scale factors of the film lens on the 36 mm wide gate, square pixels */
export const lens = (focal: number, w: number, h: number): [number, number] => { const sx = 2 * focal / GATE_W; return [sx, sx * w / h]; };
/** any two axes square to d */
export function basis(d: V3, spin = 0): [V3, V3] { const a: V3 = Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]; const x = norm(cross(a, d)), y = cross(d, x), c = Math.cos(spin), s = Math.sin(spin); return [[0, 1, 2].map(i => c * x[i] + s * y[i]) as V3, [0, 1, 2].map(i => c * y[i] - s * x[i]) as V3]; }
