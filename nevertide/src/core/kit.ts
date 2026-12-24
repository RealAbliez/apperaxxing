/**
 * GeoBuilder: one builder, many material buckets. Everything solid in the film is made here.
 * Vertex layout (all buckets): position f32x3, normal i16x4n, uv f32x2 (METRES on surfaces), aTint u8x4n (rgb sRGB tint, a = edge wear),
 * aMat u8x4 (x material id, y style/flags, z grime 0-255, w ambient occlusion 0-255), aAux f32x4 (bucket specific, see docs/ARCHITECTURE.md).
 */
import * as THREE from 'three';
import type { MatClass, MaterialLib, V3 } from './types';
import { MAT } from './canon';
import { Rng, clamp, lerp } from './rng';

const AUX: Partial<Record<MatClass, true>> = { facade: true, window: true, sign: true, tube: true, foliage: true, cloth: true, street: true };

class Bucket {
  pos = new Float32Array(3072); nor = new Int16Array(4096); uv = new Float32Array(2048); tint = new Uint8Array(4096); mat = new Uint8Array(4096);
  aux: Float32Array | null; idx = new Uint32Array(6144); n = 0; ni = 0;
  constructor(hasAux: boolean) { this.aux = hasAux ? new Float32Array(4096) : null; }
  growV(k: number) {
    if ((this.n + k) * 3 <= this.pos.length) return;
    const c = Math.max(this.pos.length / 3 * 2, this.n + k);
    const g = <T extends Float32Array | Int16Array | Uint8Array>(a: T, s: number): T => { const b = new (a.constructor as any)(c * s) as T; b.set(a as any); return b; };
    this.pos = g(this.pos, 3); this.nor = g(this.nor, 4); this.uv = g(this.uv, 2); this.tint = g(this.tint, 4); this.mat = g(this.mat, 4); if (this.aux) this.aux = g(this.aux, 4);
  }
  growI(k: number) { if (this.ni + k <= this.idx.length) return; const b = new Uint32Array(Math.max(this.idx.length * 2, this.ni + k)); b.set(this.idx); this.idx = b; }
}
export interface Style { mat: number; tint: [number, number, number]; grime: number; ao: number; wear: number; flags: number; aux: [number, number, number, number]; cls: MatClass }
export type StyleOpt = Partial<Omit<Style, 'tint'>> & { tint?: string | [number, number, number] };
export interface BoxOpt { bevel?: number; /** faces to leave out, any of 'x','X','y','Y','z','Z' (lower = negative side) */ omit?: string; style?: StyleOpt }

const hex = (h: string): [number, number, number] => { const n = parseInt(h.slice(1), 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, s: number): V3 => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const v3 = { sub, add, mul, dot, cross, len, norm, lerp: (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)] };

export class GeoBuilder {
  buckets = new Map<MatClass, Bucket>();
  rng: Rng;
  s: Style = { mat: MAT.concrete, tint: [1, 1, 1], grime: 0.35, ao: 1, wear: 0, flags: 0, aux: [0, 0, 0, 0], cls: 'surface' };
  /** optional per-vertex ambient occlusion, evaluated on the transformed position; multiplies style.ao */
  aoFn: ((p: V3, n: V3) => number) | null = null;
  private m = new THREE.Matrix4(); private nm = new THREE.Matrix3(); private stack: THREE.Matrix4[] = []; private sstack: Style[] = [];
  constructor(seed: number | string = 1) { this.rng = new Rng(seed); }

  // ---------- state ----------
  set(o: StyleOpt): this { const { tint, ...r } = o; Object.assign(this.s, r); if (tint) this.s.tint = typeof tint === 'string' ? hex(tint) : tint; return this; }
  /** run fn with a temporary style */
  with(o: StyleOpt, fn: () => void): this { this.sstack.push({ ...this.s, aux: [...this.s.aux] }); this.set(o); fn(); this.s = this.sstack.pop()!; return this; }
  push(m?: THREE.Matrix4): this { this.stack.push(this.m.clone()); if (m) { this.m.multiply(m); this.nm.getNormalMatrix(this.m); } return this; }
  pop(): this { this.m = this.stack.pop()!; this.nm.getNormalMatrix(this.m); return this; }
  /** run fn in a local frame at p, yawed by ry (then pitched rx, rolled rz) */
  at(p: V3, fn: () => void, ry = 0, rx = 0, rz = 0, scale: number | V3 = 1): this {
    const sc = typeof scale === 'number' ? new THREE.Vector3(scale, scale, scale) : new THREE.Vector3(...scale);
    this.push(new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), sc)); fn(); return this.pop();
  }
  /** current local -> world */
  toWorld(p: V3): V3 { const v = new THREE.Vector3(...p).applyMatrix4(this.m); return [v.x, v.y, v.z]; }
  dirToWorld(d: V3): V3 { const v = new THREE.Vector3(...d).transformDirection(this.m); return [v.x, v.y, v.z]; }
  get triangles() { let n = 0; for (const b of this.buckets.values()) n += b.ni / 3; return n; }

  // ---------- raw ----------
  bucket(c: MatClass = this.s.cls) { let b = this.buckets.get(c); if (!b) this.buckets.set(c, b = new Bucket(!!AUX[c])); return b; }
  vert(p: V3, n: V3, u: number, v: number, wear = this.s.wear, ao = 1): number {
    const b = this.bucket(); b.growV(1); const i = b.n++, e = this.m.elements, k = this.nm.elements, s = this.s;
    const x = e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12], y = e[1] * p[0] + e[5] * p[1] + e[9] * p[2] + e[13], z = e[2] * p[0] + e[6] * p[1] + e[10] * p[2] + e[14];
    let nx = k[0] * n[0] + k[3] * n[1] + k[6] * n[2], ny = k[1] * n[0] + k[4] * n[1] + k[7] * n[2], nz = k[2] * n[0] + k[5] * n[1] + k[8] * n[2]; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    b.pos[i * 3] = x; b.pos[i * 3 + 1] = y; b.pos[i * 3 + 2] = z;
    b.nor[i * 4] = nx * 32767; b.nor[i * 4 + 1] = ny * 32767; b.nor[i * 4 + 2] = nz * 32767;
    b.uv[i * 2] = u; b.uv[i * 2 + 1] = v;
    b.tint[i * 4] = clamp(s.tint[0]) * 255; b.tint[i * 4 + 1] = clamp(s.tint[1]) * 255; b.tint[i * 4 + 2] = clamp(s.tint[2]) * 255; b.tint[i * 4 + 3] = clamp(wear) * 255;
    const a = s.ao * ao * (this.aoFn ? this.aoFn([x, y, z], [nx, ny, nz]) : 1);
    b.mat[i * 4] = s.mat; b.mat[i * 4 + 1] = s.flags; b.mat[i * 4 + 2] = clamp(s.grime) * 255; b.mat[i * 4 + 3] = clamp(a) * 255;
    if (b.aux) b.aux.set(s.aux, i * 4);
    return i;
  }
  tri(a: number, b: number, c: number) { const k = this.bucket(); k.growI(3); k.idx[k.ni++] = a; k.idx[k.ni++] = b; k.idx[k.ni++] = c; }
  /** planar quad, counter-clockwise seen from outside. uv in metres from corner a (a->b is u, a->d is v) */
  quad(a: V3, b: V3, c: V3, d: V3, o: { uv?: [number, number]; n?: V3; wear?: number } = {}): this {
    const n = o.n ?? norm(cross(sub(b, a), sub(d, a))), [u0, v0] = o.uv ?? this.uvOff();
    const U = norm(sub(b, a)), V = norm(cross(n, U)); const f = (p: V3): [number, number] => { const q = sub(p, a); return [u0 + dot(q, U), v0 + dot(q, V)]; };
    const w = o.wear ?? this.s.wear, i = [a, b, c, d].map(p => { const t = f(p); return this.vert(p, n, t[0], t[1], w); });
    this.tri(i[0], i[1], i[2]); this.tri(i[0], i[2], i[3]); return this;
  }
  /** a different texture offset for each part, so nothing repeats in step */
  uvOff(): [number, number] { return [this.rng.next() * 37.13, this.rng.next() * 29.71]; }

  // ---------- solids ----------
  /** box centred at c. bevel > 0 gives chamfers that share face normals, so edges catch light smoothly (44 triangles) */
  box(c: V3, size: V3, o: BoxOpt = {}): this {
    if (o.style) { const st = o.style; return this.with(st, () => this.box(c, size, { ...o, style: undefined })); }
    const [w, h, d] = [size[0] / 2, size[1] / 2, size[2] / 2], bv = Math.min(o.bevel ?? 0, w * 0.45, h * 0.45, d * 0.45), om = o.omit ?? '';
    const F: [string, V3, V3, V3, number, number, number][] = [ // key, normal, u axis, v axis, half extents along n,u,v
      ['X', [1, 0, 0], [0, 0, -1], [0, 1, 0], w, d, h], ['x', [-1, 0, 0], [0, 0, 1], [0, 1, 0], w, d, h],
      ['Y', [0, 1, 0], [1, 0, 0], [0, 0, -1], h, w, d], ['y', [0, -1, 0], [1, 0, 0], [0, 0, 1], h, w, d],
      ['Z', [0, 0, 1], [1, 0, 0], [0, 1, 0], d, w, h], ['z', [0, 0, -1], [-1, 0, 0], [0, 1, 0], d, w, h]];
    const wear: Record<string, number> = {};
    for (const [k, n, u, v, hn, hu, hv] of F) {
      if (om.includes(k)) continue; const [u0, v0] = this.uvOff();
      const P = (su: number, sv: number): V3 => [c[0] + n[0] * hn + u[0] * su * (hu - bv) + v[0] * sv * (hv - bv), c[1] + n[1] * hn + u[1] * su * (hu - bv) + v[1] * sv * (hv - bv), c[2] + n[2] * hn + u[2] * su * (hu - bv) + v[2] * sv * (hv - bv)];
      const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => this.vert(P(a, b), n, u0 + (a + 1) * hu, v0 + (b + 1) * hv));
      this.tri(q[0], q[1], q[2]); this.tri(q[0], q[2], q[3]);
      if (bv > 0) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = P(a, b); const sg = [0, 1, 2].map(i => Math.sign(p[i] - c[i])).join(); wear[k + sg] = this.vert(p, n, u0 + (a + 1) * hu, v0 + (b + 1) * hv, 1); }
    }
    if (bv > 0) {
      const K = (ax: number, s: number) => 'xyz'[ax] === undefined ? '' : (s > 0 ? 'XYZ' : 'xyz')[ax];
      for (let a = 0; a < 3; a++) for (let b = a + 1; b < 3; b++) for (const sa of [-1, 1]) for (const sb of [-1, 1]) {
        const e = 3 - a - b, S = (se: number) => { const g = [0, 0, 0]; g[a] = sa; g[b] = sb; g[e] = se; return g.join(); }, A = K(a, sa), B = K(b, sb);
        if (om.includes(A) || om.includes(B)) continue; const i = wear[A + S(-1)], j = wear[A + S(1)], k = wear[B + S(1)], l = wear[B + S(-1)];
        // (a,b,e) is right-handed when (a,b) = (0,1),(1,2); left-handed for (0,2)
        const flip = (sa * sb > 0) === !(a === 0 && b === 2); if (flip) { this.tri(i, l, k); this.tri(i, k, j); } else { this.tri(i, j, k); this.tri(i, k, l); }
      }
      for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) { const A = K(0, x), B = K(1, y), C = K(2, z), s = [x, y, z].join(); if (om.includes(A) || om.includes(B) || om.includes(C)) continue; if (x * y * z > 0) this.tri(wear[A + s], wear[B + s], wear[C + s]); else this.tri(wear[A + s], wear[C + s], wear[B + s]); }
    }
    return this;
  }
  /** cone/cylinder from p0 to p1. bevel rounds the rims */
  cyl(p0: V3, p1: V3, r0: number, r1 = r0, seg = 12, o: { caps?: boolean; bevel?: number; style?: StyleOpt } = {}): this {
    if (o.style) { const st = o.style; return this.with(st, () => this.cyl(p0, p1, r0, r1, seg, { ...o, style: undefined })); }
    const L = len(sub(p1, p0)), b = Math.min(o.bevel ?? 0, L * 0.4, r0 * 0.6 || 1, r1 * 0.6 || 1), pr: [number, number][] = b > 0 ? [[r0 - b, 0], [r0, b], [r1, L - b], [r1 - b, L]] : [[r0, 0], [r1, L]];
    return this.lathe(p0, norm(sub(p1, p0)), pr, seg, { caps: o.caps ?? true });
  }
  /** revolve profile [[radius, distance along axis], ...] around axis from p. Adjacent segments get split normals when they bend more than 35 degrees */
  lathe(p: V3, axis: V3, prof: [number, number][], seg = 16, o: { caps?: boolean; arc?: number; start?: number } = {}): this {
    const w = norm(axis), t: V3 = Math.abs(w[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], U = norm(cross(t, w)), V = cross(w, U), arc = o.arc ?? Math.PI * 2, st = o.start ?? 0, [u0, v0] = this.uvOff();
    const segN: [number, number][] = []; for (let i = 0; i + 1 < prof.length; i++) { const dr = prof[i + 1][0] - prof[i][0], da = prof[i + 1][1] - prof[i][1], l = Math.hypot(dr, da) || 1; segN.push([da / l, -dr / l]); }
    let vv = v0;
    for (let i = 0; i + 1 < prof.length; i++) {
      const sm = (a: number, b: number): [number, number] => { if (a < 0 || b >= segN.length) return segN[clamp(a < 0 ? b : a, 0, segN.length - 1)]; const A = segN[a], B = segN[b]; if (A[0] * B[0] + A[1] * B[1] < 0.82) return segN[i]; const x = A[0] + B[0], y = A[1] + B[1], l = Math.hypot(x, y); return [x / l, y / l]; };
      const n0 = sm(i - 1, i), n1 = sm(i, i + 1), sl = Math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]), R = Math.max(prof[i][0], prof[i + 1][0]);
      let pa = -1, pb = -1;
      for (let k = 0; k <= seg; k++) {
        const a = st + arc * k / seg, c = Math.cos(a), s = Math.sin(a), D: V3 = [U[0] * c + V[0] * s, U[1] * c + V[1] * s, U[2] * c + V[2] * s], at = (j: number): V3 => [p[0] + D[0] * prof[j][0] + w[0] * prof[j][1], p[1] + D[1] * prof[j][0] + w[1] * prof[j][1], p[2] + D[2] * prof[j][0] + w[2] * prof[j][1]], N = (n: [number, number]): V3 => [D[0] * n[0] + w[0] * n[1], D[1] * n[0] + w[1] * n[1], D[2] * n[0] + w[2] * n[1]];
        const x = this.vert(at(i), N(n0), u0 + R * arc * k / seg, vv), y = this.vert(at(i + 1), N(n1), u0 + R * arc * k / seg, vv + sl);
        if (k) { this.tri(pa, x, y); this.tri(pa, y, pb); } pa = x; pb = y;
      }
      vv += sl;
    }
    if (o.caps) for (const e of [0, prof.length - 1]) { const [r, h] = prof[e]; if (r < 1e-5) continue; const n = mul(w, e ? 1 : -1), c0: V3 = add(p, mul(w, h)), c = this.vert(c0, n, u0, v0); let q = -1; for (let k = 0; k <= seg; k++) { const a = st + arc * k / seg, x = this.vert([c0[0] + (U[0] * Math.cos(a) + V[0] * Math.sin(a)) * r, c0[1] + (U[1] * Math.cos(a) + V[1] * Math.sin(a)) * r, c0[2] + (U[2] * Math.cos(a) + V[2] * Math.sin(a)) * r], n, u0 + Math.cos(a) * r, v0 + Math.sin(a) * r); if (k) e ? this.tri(c, q, x) : this.tri(c, x, q); q = x; } }
    return this;
  }
  /** round tube along points (parallel-transport frames). r may vary along it */
  tube(pts: V3[], r: number | ((t: number, i: number) => number), seg = 6, o: { caps?: boolean; closed?: boolean } = {}): this {
    if (pts.length < 2) return this; const N = pts.length, [u0, v0] = this.uvOff(); let T = norm(sub(pts[1], pts[0])), U = norm(cross(Math.abs(T[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], T)), L = 0; let prev: number[] = [];
    for (let i = 0; i < N; i++) {
      const nx = norm(sub(pts[Math.min(N - 1, i + 1)], pts[Math.max(0, i - 1)])); const ax = cross(T, nx), s = len(ax); if (s > 1e-6) { const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...norm(ax)), Math.asin(clamp(s))); const u = new THREE.Vector3(...U).applyQuaternion(q); U = [u.x, u.y, u.z]; } T = nx; U = norm(sub(U, mul(T, dot(U, T)))); const V = cross(T, U);
      if (i) L += len(sub(pts[i], pts[i - 1])); const R = typeof r === 'number' ? r : r(i / (N - 1), i), ring: number[] = [];
      for (let k = 0; k <= seg; k++) { const a = 6.283185307 * k / seg, D = add(mul(U, Math.cos(a)), mul(V, Math.sin(a))); ring.push(this.vert(add(pts[i], mul(D, R)), D, u0 + R * a, v0 + L)); }
      if (i) for (let k = 0; k < seg; k++) { this.tri(prev[k], prev[k + 1], ring[k + 1]); this.tri(prev[k], ring[k + 1], ring[k]); } prev = ring;
      if (o.caps && (i === 0 || i === N - 1)) { const n = mul(T, i ? 1 : -1), c = this.vert(pts[i], n, u0, v0), q = Array.from({ length: seg + 1 }, (_, k) => { const a = 6.283185307 * k / seg; return this.vert(add(pts[i], mul(add(mul(U, Math.cos(a)), mul(V, Math.sin(a))), R)), n, Math.cos(a) * R, Math.sin(a) * R); }); for (let k = 0; k < seg; k++) i ? this.tri(c, q[k], q[k + 1]) : this.tri(c, q[k + 1], q[k]); }
    }
    return this;
  }
  /** pipe with mitred, rounded elbows through the corner points, with optional flange rings */
  pipe(corners: V3[], r: number, o: { seg?: number; elbow?: number; flangeEvery?: number; style?: StyleOpt } = {}): this {
    if (o.style) { const st = o.style; return this.with(st, () => this.pipe(corners, r, { ...o, style: undefined })); }
    const e = o.elbow ?? r * 2.5, P: V3[] = [corners[0]];
    for (let i = 1; i + 1 < corners.length; i++) { const a = norm(sub(corners[i - 1], corners[i])), b = norm(sub(corners[i + 1], corners[i])), k = Math.min(e, len(sub(corners[i - 1], corners[i])) * 0.45, len(sub(corners[i + 1], corners[i])) * 0.45), A = add(corners[i], mul(a, k)), B = add(corners[i], mul(b, k)); for (let j = 0; j <= 4; j++) { const t = j / 4; P.push(add(add(mul(A, (1 - t) * (1 - t)), mul(corners[i], 2 * t * (1 - t))), mul(B, t * t))); } }
    P.push(corners[corners.length - 1]); this.tube(P, r, o.seg ?? 8, { caps: true });
    if (o.flangeEvery) for (let i = 0; i + 1 < corners.length; i++) { const d = sub(corners[i + 1], corners[i]), L = len(d), u = norm(d); for (let s = o.flangeEvery * (0.4 + 0.4 * this.rng.next()); s < L - e; s += o.flangeEvery * (0.85 + 0.3 * this.rng.next())) { const q = add(corners[i], mul(u, s)), h = Math.max(0.03, r * 0.35); this.cyl(q, add(q, mul(u, h)), r * 1.35, r * 1.35, o.seg ?? 8, { bevel: h * 0.2 }); } }
    return this;
  }
  /** hanging cable */
  cable(a: V3, b: V3, sag: number, r = 0.02, n = 12, seg = 4): this { const P: V3[] = []; for (let i = 0; i <= n; i++) { const t = i / n, p = v3.lerp(a, b, t); p[1] -= sag * 4 * t * (1 - t); P.push(p); } return this.tube(P, r, seg); }
  /** extrude a closed 2D outline (counter-clockwise, metres, xy) by depth along +z from z = 0, with a front bevel. Concave outlines fine */
  extrude(outline: [number, number][], depth: number, o: { bevel?: number; back?: boolean; holes?: [number, number][][] } = {}): this {
    const bv = o.bevel ?? 0, V = (a: [number, number][]) => a.map(p => new THREE.Vector2(p[0], p[1])); let pts = V(outline); if (THREE.ShapeUtils.area(pts) < 0) pts = pts.reverse(); const holes = (o.holes ?? []).map(V), faces = THREE.ShapeUtils.triangulateShape(pts, holes), all = pts.concat(...holes), [u0, v0] = this.uvOff();
    const inset = (R: THREE.Vector2[], b: number) => R.map((p, i) => { const a = R[(i + R.length - 1) % R.length], c = R[(i + 1) % R.length], e0 = p.clone().sub(a).normalize(), e1 = c.clone().sub(p).normalize(), n = new THREE.Vector2(-e0.y - e1.y, e0.x + e1.x), l = n.length() || 1; n.divideScalar(l); const k = Math.max(0.4, n.dot(new THREE.Vector2(-e0.y, e0.x))); return p.clone().addScaledVector(n, b / k); });
    const front = bv > 0 && !holes.length ? inset(pts, bv) : all, f = front.map(p => this.vert([p.x, p.y, depth], [0, 0, 1], u0 + p.x, v0 + p.y)); for (const t of faces) this.tri(f[t[0]], f[t[1]], f[t[2]]);
    if (o.back) { const k = all.map(p => this.vert([p.x, p.y, 0], [0, 0, -1], u0 + p.x, v0 + p.y)); for (const t of faces) this.tri(k[t[0]], k[t[2]], k[t[1]]); }
    const side = (R: THREE.Vector2[], Fr: THREE.Vector2[] | null) => { let L = 0; for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length], e = b.clone().sub(a), l = e.length(); if (l < 1e-6) continue; const n: V3 = [e.y / l, -e.x / l, 0], zt = depth - (Fr ? bv : 0), i0 = this.vert([a.x, a.y, 0], n, u0 + L, v0), i1 = this.vert([b.x, b.y, 0], n, u0 + L + l, v0), i2 = this.vert([b.x, b.y, zt], n, u0 + L + l, v0 + zt), i3 = this.vert([a.x, a.y, zt], n, u0 + L, v0 + zt); this.tri(i0, i1, i2); this.tri(i0, i2, i3); if (Fr) { const j0 = this.vert([a.x, a.y, zt], n, u0 + L, v0 + zt, 1), j1 = this.vert([b.x, b.y, zt], n, u0 + L + l, v0 + zt, 1), A = Fr[i], B = Fr[(i + 1) % R.length], j2 = this.vert([B.x, B.y, depth], [0, 0, 1], u0 + L + l, v0 + depth, 1), j3 = this.vert([A.x, A.y, depth], [0, 0, 1], u0 + L, v0 + depth, 1); this.tri(j0, j1, j2); this.tri(j0, j2, j3); } L += l; } };
    side(pts, bv > 0 && !holes.length ? front as THREE.Vector2[] : null); for (const h of holes) side(THREE.ShapeUtils.area(h) > 0 ? h.slice().reverse() : h, null); return this;
  }
  /** skin a list of equal-length closed rings (counter-clockwise seen from the end they travel toward). Smooth normals */
  loft(rings: V3[][], o: { capStart?: boolean; capEnd?: boolean; closed?: boolean } = {}): this {
    const R = rings.length, N = rings[0].length, cl = o.closed ?? true, [u0, v0] = this.uvOff(), M = cl ? N + 1 : N, g: number[][] = []; const at = (i: number, k: number) => rings[clamp(i, 0, R - 1)][cl ? (k + N) % N : clamp(k, 0, N - 1)]; let vv = 0;
    for (let i = 0; i < R; i++) { const row: number[] = []; let uu = 0; if (i) vv += len(sub(at(i, 0), at(i - 1, 0))); for (let k = 0; k < M; k++) { if (k) uu += len(sub(at(i, k), at(i, k - 1))); const n = norm(cross(sub(at(i, k + 1), at(i, k - 1)), sub(at(i + 1, k), at(i - 1, k)))); row.push(this.vert(at(i, k), n, u0 + uu, v0 + vv)); } g.push(row); }
    for (let i = 0; i + 1 < R; i++) for (let k = 0; k + 1 < M; k++) { this.tri(g[i][k], g[i][k + 1], g[i + 1][k + 1]); this.tri(g[i][k], g[i + 1][k + 1], g[i + 1][k]); }
    const cap = (i: number, end: boolean) => { const r = rings[i], c = mul(r.reduce((a, b) => add(a, b), [0, 0, 0] as V3), 1 / N), n0 = norm(cross(sub(r[1], r[0]), sub(c, r[0]))), n = end ? n0 : mul(n0, -1), m = this.vert(c, n, u0, v0), q = r.map(p => this.vert(p, n, u0 + p[0], v0 + p[2])); for (let k = 0; k < N; k++) end ? this.tri(m, q[k], q[(k + 1) % N]) : this.tri(m, q[(k + 1) % N], q[k]); };
    if (o.capStart) cap(0, false); if (o.capEnd) cap(R - 1, true); return this;
  }
  ellipsoid(c: V3, r: V3, nu = 12, nv = 8): this { const g: number[][] = [], [u0, v0] = this.uvOff(); for (let j = 0; j <= nv; j++) { const b = Math.PI * (j / nv - 0.5), row: number[] = []; for (let i = 0; i <= nu; i++) { const a = -6.283185307 * i / nu, d: V3 = [Math.cos(b) * Math.cos(a), Math.sin(b), Math.cos(b) * Math.sin(a)]; row.push(this.vert([c[0] + d[0] * r[0], c[1] + d[1] * r[1], c[2] + d[2] * r[2]], norm([d[0] / r[0], d[1] / r[1], d[2] / r[2]]), u0 - a * r[0], v0 + b * r[1])); } g.push(row); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { this.tri(g[j][i], g[j][i + 1], g[j + 1][i + 1]); this.tri(g[j][i], g[j + 1][i + 1], g[j + 1][i]); } return this; }

  // ---------- special buckets ----------
  /** one interior-mapped window pane. bl = bottom-left seen from outside, r/u = unit right/up, size in metres. style: room type 0-255. lit 0 dark .. 1 bright */
  window(bl: V3, r: V3, u: V3, w: number, h: number, o: { seed?: number; lit?: number; depth?: number; style?: number; tint?: string } = {}): this {
    const n = cross(r, u), p = (a: number, b: number): V3 => add(bl, add(mul(r, a), mul(u, b)));
    return this.with({ cls: 'window', flags: o.style ?? 0, tint: o.tint ?? '#ffffff', aux: [w, h, o.seed ?? this.rng.next() * 1000, o.lit ?? 0.6], mat: Math.round((o.depth ?? 4) * 10) }, () => { const i = [[0, 0], [w, 0], [w, h], [0, h]].map(([a, b]) => this.vert(p(a, b), n, a, b)); this.tri(i[0], i[1], i[2]); this.tri(i[0], i[2], i[3]); });
  }
  /** wall with a procedural grid of inset windows. uv in metres; v = 0 at bl. bay/floor in metres. lit = share of lit rooms. style 0-15, see ARCHITECTURE.md */
  facade(bl: V3, r: V3, u: V3, w: number, h: number, o: { bay?: number; floor?: number; seed?: number; lit?: number; style?: number; v0?: number; u0?: number } = {}): this {
    const n = cross(r, u), p = (a: number, b: number): V3 => add(bl, add(mul(r, a), mul(u, b))), u0 = o.u0 ?? 0, v0 = o.v0 ?? 0, bay = o.bay ?? 3.2, k = Math.max(1, Math.round(w / bay)); // whole bays only: windows never cut by a corner
    return this.with({ cls: 'facade', flags: o.style ?? 0, aux: [w / k, o.floor ?? 3.6, o.seed ?? this.rng.next() * 1000, o.lit ?? 0.35] }, () => { const i = [[0, 0], [w, 0], [w, h], [0, h]].map(([a, b]) => this.vert(p(a, b), n, u0 + a, v0 + b)); this.tri(i[0], i[1], i[2]); this.tri(i[0], i[2], i[3]); });
  }

  // ---------- small architecture ----------
  railing(a: V3, b: V3, o: { h?: number; post?: number; bars?: number; r?: number; mesh?: boolean } = {}): this {
    const h = o.h ?? 1.05, L = len(sub(b, a)), n = Math.max(1, Math.round(L / (o.post ?? 1.6))), r = o.r ?? 0.022, bars = o.bars ?? 3, up = (p: V3, y: number): V3 => [p[0], p[1] + y, p[2]];
    for (let i = 0; i <= n; i++) { const p = v3.lerp(a, b, i / n), j = (this.rng.next() - 0.5) * 0.02; this.tube([p, [p[0] + j, p[1] + h, p[2] + j]], r, 5); }
    this.tube([up(a, h), up(b, h)], r * 1.3, 6, { caps: true }); for (let k = 1; k < bars; k++) this.tube([up(a, h * k / bars), up(b, h * k / bars)], r * 0.7, 4); return this;
  }
  /** straight flight from a (foot) to b (head) */
  stairs(a: V3, b: V3, width: number, o: { rail?: boolean; open?: boolean } = {}): this {
    const n = Math.max(1, Math.round((b[1] - a[1]) / 0.18)), flat: V3 = [b[0] - a[0], 0, b[2] - a[2]], f = norm(flat), s = cross([0, 1, 0], f), run = len(flat) / n, rise = (b[1] - a[1]) / n, yaw = Math.atan2(f[0], f[2]);
    for (let i = 0; i < n; i++) this.at([a[0] + f[0] * run * (i + 0.5), a[1] + rise * (i + 1) - 0.03, a[2] + f[2] * run * (i + 0.5)], () => { this.box([0, 0, 0], [width, 0.06, run * 1.12], { bevel: 0.008 }); if (!o.open) this.box([0, -rise / 2, -run / 2], [width, rise, 0.03]); }, yaw);
    for (const e of [-1, 1]) { const q = (p: V3, y: number): V3 => [p[0] + s[0] * width / 2 * e, p[1] + y, p[2] + s[2] * width / 2 * e]; this.tube([q(a, 0), q(b, 0)], 0.07, 4); if (o.rail ?? true) this.railing(q(a, 0.05), q(b, 0.05), { post: 1.2 }); } return this;
  }
  ladder(p: V3, h: number, right: V3 = [1, 0, 0], w = 0.42): this { const a = add(p, mul(right, -w / 2)), b = add(p, mul(right, w / 2)); for (const q of [a, b]) this.tube([q, [q[0], q[1] + h, q[2]]], 0.022, 5); for (let y = 0.3; y < h; y += 0.3) this.tube([[a[0], a[1] + y, a[2]], [b[0], b[1] + y, b[2]]], 0.013, 4); return this; }

  // ---------- output ----------
  /** copy everything from another builder through a matrix */
  append(o: GeoBuilder, m?: THREE.Matrix4): this {
    const M = this.m.clone(); if (m) M.multiply(m); const nm = new THREE.Matrix3().getNormalMatrix(M), v = new THREE.Vector3();
    for (const [c, s] of o.buckets) { const d = this.bucket(c), base = d.n; d.growV(s.n); d.growI(s.ni); for (let i = 0; i < s.n; i++) { v.fromArray(s.pos, i * 3).applyMatrix4(M).toArray(d.pos, (base + i) * 3); v.set(s.nor[i * 4], s.nor[i * 4 + 1], s.nor[i * 4 + 2]).applyMatrix3(nm).normalize().multiplyScalar(32767); d.nor[(base + i) * 4] = v.x; d.nor[(base + i) * 4 + 1] = v.y; d.nor[(base + i) * 4 + 2] = v.z; } d.uv.set(s.uv.subarray(0, s.n * 2), base * 2); d.tint.set(s.tint.subarray(0, s.n * 4), base * 4); d.mat.set(s.mat.subarray(0, s.n * 4), base * 4); if (d.aux && s.aux) d.aux.set(s.aux.subarray(0, s.n * 4), base * 4); for (let i = 0; i < s.ni; i++) d.idx[d.ni + i] = s.idx[i] + base; d.n += s.n; d.ni += s.ni; } return this;
  }
  geometry(c: MatClass): THREE.BufferGeometry | null {
    const b = this.buckets.get(c); if (!b || !b.ni) return null; const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(b.pos.slice(0, b.n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(b.nor.slice(0, b.n * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(b.uv.slice(0, b.n * 2), 2));
    g.setAttribute('aTint', new THREE.BufferAttribute(b.tint.slice(0, b.n * 4), 4, true)); g.setAttribute('aMat', new THREE.BufferAttribute(b.mat.slice(0, b.n * 4), 4, false)); if (b.aux) g.setAttribute('aAux', new THREE.BufferAttribute(b.aux.slice(0, b.n * 4), 4));
    g.setIndex(new THREE.BufferAttribute(b.n < 65536 ? new Uint16Array(b.idx.subarray(0, b.ni)) : b.idx.slice(0, b.ni), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
  }
  /** one mesh per bucket used */
  build(lib: MaterialLib, name = ''): THREE.Group { const G = new THREE.Group(); G.name = name; for (const c of this.buckets.keys()) { const g = this.geometry(c); if (g) { const m = new THREE.Mesh(g, lib[c]); m.name = name + ':' + c; m.matrixAutoUpdate = false; G.add(m); } } return G; }
  /** one InstancedMesh per bucket. tints: optional per-instance colour multiplier (linear) */
  buildInstanced(lib: MaterialLib, mats: THREE.Matrix4[], name = '', tints?: THREE.Color[]): THREE.Group {
    const G = new THREE.Group(); G.name = name; for (const c of this.buckets.keys()) { const g = this.geometry(c); if (!g) continue; const m = new THREE.InstancedMesh(g, lib[c], mats.length); m.name = name + ':' + c; mats.forEach((x, i) => m.setMatrixAt(i, x)); if (tints) tints.forEach((t, i) => m.setColorAt(i, t)); m.computeBoundingSphere(); G.add(m); } return G;
  }
}
