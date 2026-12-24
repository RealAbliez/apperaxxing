/**
 * WHAT THE LENS NEVER SEES. The camera paths are fixed, so every triangle of the far builds can be asked once, at build time: is it ever in frame, turned to us, not behind a
 * nearer wall, and big enough to land on a pixel? What fails in every sampled view of a shot is left out of that shot. Large hidden faces stay: they still block the sky and the moon.
 * Pure function of the plan, no three.js scene needed. If a camera path in src/layout/shots.ts changes, this follows by itself.
 */
import type { CityContext, CityLight, ShotId } from '../core/types';
import { SHOTS } from '../layout/shots';
import { GeoBuilder, type K } from './util';

interface Buck { pos: Float32Array; nor: Int16Array; uv: Float32Array; tint: Uint8Array; mat: Uint8Array; aux: Float32Array | null; idx: Uint32Array; n: number; ni: number }
interface View { m: Float64Array; /** pixels per unit slope at full HD, and for the depth map */ f: number; mirror: boolean; z: Float32Array; far: Float32Array; px: number; py: number; pz: number }
interface Job { k: K; name: string; shots: ShotId[]; cast: boolean }

const W = 480, H = 202, FULL = 1920, MX = 1.06; // depth map size; frame margin for lens distortion, focus blur and shake
const STEP: Record<ShotId, number> = { 1: 0.5, 2: 1, 3: 0.125, 4: 0.5, 5: 0.5 }; // seconds between views: short where the camera is fast and close
const buckets = (b: GeoBuilder) => b.buckets as unknown as Map<string, Buck>;

function viewsOf(S: ShotId): View[] {
  const d = SHOTS.find(s => s.id === S)!, out: View[] = [], n = Math.ceil((d.end - d.start) / STEP[S]);
  for (let i = 0; i <= n; i++) { const c = d.camera(Math.min(d.start + (d.end - d.start) * i / n, d.end - 1e-3)); for (const mirror of d.reflectY !== null && S === 1 ? [false, true] : [false]) {
    let [px, py, pz] = c.pos, [tx, ty, tz] = c.target; if (mirror) { py = 2 * d.reflectY! - py; ty = 2 * d.reflectY! - ty; }
    let fx = tx - px, fy = ty - py, fz = tz - pz; const l = Math.hypot(fx, fy, fz); fx /= l; fy /= l; fz /= l; const h = Math.hypot(fx, fz), rx = -fz / h, rz = fx / h, ux = -rz * fy, uy = rz * fx - rx * fz, uz = rx * fy; // right = f x up, up = right x f
    out.push({ m: new Float64Array([rx, 0, rz, ux, uy, uz, fx, fy, fz]), f: c.focal / 36, mirror, z: new Float32Array(W * H), far: new Float32Array(W * H), px, py, pz }); } } return out;
}

/** depth of the big faces, then the farthest depth in each 3 x 3 neighbourhood: a thing is hidden only if it is behind that everywhere */
function depthMap(v: View, big: { p: Float32Array; i: Uint32Array }[]) {
  const z = v.z.fill(1e9), m = v.m, f = v.f * W, X = new Float64Array(3), Y = new Float64Array(3), Z = new Float64Array(3); for (const { p, i } of big) for (let k = 0; k < i.length; k += 3) {
    let ok = true; for (let e = 0; e < 3; e++) { const q = i[k + e] * 3, x = p[q] - v.px, y = p[q + 1] - v.py, w = p[q + 2] - v.pz, d = m[6] * x + m[7] * y + m[8] * w; if (d < 0.5) { ok = false; break; } X[e] = W / 2 + (m[0] * x + m[1] * y + m[2] * w) / d * f; Y[e] = H / 2 - (m[3] * x + m[4] * y + m[5] * w) / d * f; Z[e] = 1 / d; } if (!ok) continue;
    const x0 = Math.max(0, Math.ceil(Math.min(X[0], X[1], X[2]) - 0.5)), x1 = Math.min(W - 1, Math.floor(Math.max(X[0], X[1], X[2]) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(Y[0], Y[1], Y[2]) - 0.5)), y1 = Math.min(H - 1, Math.floor(Math.max(Y[0], Y[1], Y[2]) - 0.5)); if (x1 < x0 || y1 < y0) continue;
    const ar = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0]); if (ar > -2) continue; /* turned away or tiny: hides nothing */ const ia = 1 / ar, ax = (Y[2] - Y[0]) * ia, ay = -(X[2] - X[0]) * ia, bx = -(Y[1] - Y[0]) * ia, by = (X[1] - X[0]) * ia, za = Z[1] - Z[0], zb = Z[2] - Z[0];
    for (let y = y0; y <= y1; y++) { const dy = y + 0.5 - Y[0]; for (let x = x0; x <= x1; x++) { const dx = x + 0.5 - X[0], a = dx * ax + dy * ay, b = dx * bx + dy * by; if (a < 0 || b < 0 || a + b > 1) continue; const d = 1 / (Z[0] + za * a + zb * b); if (d < z[y * W + x]) z[y * W + x] = d; } } }
  const R = 2, t = new Float32Array(W * H), o = v.far; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let q = 0; for (let e = Math.max(0, x - R); e <= Math.min(W - 1, x + R); e++) q = Math.max(q, z[y * W + e]); t[y * W + x] = q; }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let q = 0; for (let e = Math.max(0, y - R); e <= Math.min(H - 1, y + R); e++) q = Math.max(q, t[e * W + x]); o[y * W + x] = q; }
}

/** faces bigger than `min` square metres */
function bigFaces(b: Buck, min: number) { const p = b.pos, i = b.idx, o: number[] = []; for (let k = 0; k < b.ni; k += 3) if (area(p, i, k) > min) o.push(i[k], i[k + 1], i[k + 2]); return { p, i: Uint32Array.from(o) }; }
const area = (p: Float32Array, i: Uint32Array, k: number) => { const a = i[k] * 3, b = i[k + 1] * 3, c = i[k + 2] * 3, x = p[b] - p[a], y = p[b + 1] - p[a + 1], z = p[b + 2] - p[a + 2], u = p[c] - p[a], v = p[c + 1] - p[a + 1], w = p[c + 2] - p[a + 2]; return 0.5 * Math.hypot(y * w - z * v, z * u - x * w, x * v - y * u); };

/** views in which the box round faces k0..k1 is in frame and not wholly behind something */
function candidates(b: Buck, k0: number, k1: number, vs: View[], out: number[], soft: number) {
  const p = b.pos, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let k = k0; k < k1; k++) { const q = b.idx[k] * 3; for (let e = 0; e < 3; e++) { const w = p[q + e]; if (w < lo[e]) lo[e] = w; if (w > hi[e]) hi[e] = w; } } out.length = 0;
  vs.forEach((v, j) => { const m = v.m; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, zn = 1e9, zf = -1e9; for (let c = 0; c < 8; c++) { const x = (c & 1 ? hi[0] : lo[0]) - v.px, y = (c & 2 ? hi[1] : lo[1]) - v.py, z = (c & 4 ? hi[2] : lo[2]) - v.pz, d = m[6] * x + m[7] * y + m[8] * z; zn = Math.min(zn, d); zf = Math.max(zf, d); if (d > 0.5) { const X = (m[0] * x + m[2] * z) / d * v.f, Y = (m[3] * x + m[4] * y + m[5] * z) / d * v.f; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); } }
    if (zf < 0.5) return; if (zn < 0.5) { out.push(j); return; } if (x0 > 0.5 * MX || x1 < -0.5 * MX || y0 > 0.5 * MX * H / W || y1 < -0.5 * MX * H / W) return;
    const ia = Math.max(0, Math.min(W - 1, Math.floor((x0 + 0.5) * W))), ib = Math.max(0, Math.min(W - 1, Math.floor((x1 + 0.5) * W))), ja = Math.max(0, Math.min(H - 1, Math.floor(H / 2 - y1 * W))), jb = Math.max(0, Math.min(H - 1, Math.floor(H / 2 - y0 * W))), zz = zn * 0.995 - 0.15 - soft; if ((ib - ia) * (jb - ja) > 3000) { out.push(j); return; } for (let r = ja; r <= jb; r++) for (let s = ia; s <= ib; s++) if (zz <= v.far[r * W + s]) { out.push(j); return; } });
}
function keep(b: Buck, cls: string, vs: View[], hint: { v: number }, blocker: number, tiny: number): Uint32Array {
  const p = b.pos, ix = b.idx, two = cls === 'cloth' || cls === 'foliage', glows = cls === 'tube' || cls === 'window' || cls === 'sign', soft = cls === 'cloth' ? 0.4 : 0; const out = new Uint32Array(b.ni); let n = 0;
  // parts = triangles that share vertices. A part too small for a pixel goes as a whole, so nothing gets holes
  const root = new Int32Array(b.n); for (let i = 0; i < b.n; i++) root[i] = i; const find = (a: number) => { while (root[a] !== a) { root[a] = root[root[a]]; a = root[a]; } return a; }; for (let k = 0; k < b.ni; k += 3) { const a = find(ix[k]), c = find(ix[k + 1]); if (a !== c) root[c] = a; const e = find(ix[k + 2]); if (a !== e) root[e] = a; }
  const lo = new Float32Array(b.n * 3).fill(1e9), hi = new Float32Array(b.n * 3).fill(-1e9); for (let i = 0; i < b.n; i++) { const r = find(i) * 3; for (let e = 0; e < 3; e++) { const q = p[i * 3 + e]; if (q < lo[r + e]) lo[r + e] = q; if (q > hi[r + e]) hi[r + e] = q; } }
  const sum = new Float32Array(b.n); for (let k = 0; k < b.ni; k += 3) sum[find(ix[k])] += area(p, ix, k); const small = new Uint8Array(b.n); if (!glows) for (let i = 0; i < b.n; i++) if (root[i] === i) { const q = i * 3, s = Math.hypot(hi[q] - lo[q], hi[q + 1] - lo[q + 1], hi[q + 2] - lo[q + 2]); let m = 0; for (const v of vs) { const d = Math.hypot((lo[q] + hi[q]) / 2 - v.px, (lo[q + 1] + hi[q + 1]) / 2 - v.py, (lo[q + 2] + hi[q + 2]) / 2 - v.pz) - s; const g = v.f * FULL / d; m = Math.max(m, d < 1 ? 99 : s * g > tiny && sum[i] * 0.4 * g * g > tiny * 0.6 ? 99 : 0); if (m > tiny) break; } if (m <= tiny) small[i] = 1; }
  const can: number[] = []; for (let k = 0; k < b.ni; k += 3) { if (k % 144 === 0) candidates(b, k, Math.min(b.ni, k + 144), vs, can, soft);
    const a = ix[k] * 3, c = ix[k + 1] * 3, e = ix[k + 2] * 3; if (small[find(ix[k])]) continue; let seen = false;
    const ax = p[a], ay = p[a + 1], az = p[a + 2], bx = p[c], by = p[c + 1], bz = p[c + 2], cx = p[e], cy = p[e + 1], cz = p[e + 2], nx = (by - ay) * (cz - az) - (bz - az) * (cy - ay), ny = (bz - az) * (cx - ax) - (bx - ax) * (cz - az), nz = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    for (let q = 0; q < can.length && !seen; q++) { const j = can[(hint.v + q) % can.length], v = vs[j], m = v.m, f = v.f; // start with the view that saw the last one
      let x = ax - v.px, y = ay - v.py, z = az - v.pz; if (!two) { const s = nx * x + ny * y + nz * z; if (v.mirror ? s >= 0 : s >= 0) continue; }
      const da = m[6] * x + m[7] * y + m[8] * z, xa = m[0] * x + m[2] * z, ya = m[3] * x + m[4] * y + m[5] * z; x = bx - v.px; y = by - v.py; z = bz - v.pz; const db = m[6] * x + m[7] * y + m[8] * z, xb = m[0] * x + m[2] * z, yb = m[3] * x + m[4] * y + m[5] * z; x = cx - v.px; y = cy - v.py; z = cz - v.pz; const dc = m[6] * x + m[7] * y + m[8] * z, xc = m[0] * x + m[2] * z, yc = m[3] * x + m[4] * y + m[5] * z;
      const zn = Math.min(da, db, dc), zf = Math.max(da, db, dc); if (zf < 0.5) continue; if (zn < 0.5) { seen = true; hint.v = (hint.v + q) % can.length; break; } // crosses the lens plane: keep
      const x0 = Math.min(xa / da, xb / db, xc / dc) * f, x1 = Math.max(xa / da, xb / db, xc / dc) * f, y0 = Math.min(ya / da, yb / db, yc / dc) * f, y1 = Math.max(ya / da, yb / db, yc / dc) * f; if (x0 > 0.5 * MX || x1 < -0.5 * MX || y0 > 0.5 * MX * H / W || y1 < -0.5 * MX * H / W) continue;
      const ia = Math.max(0, Math.min(W - 1, Math.floor((x0 + 0.5) * W))), ib = Math.max(0, Math.min(W - 1, Math.floor((x1 + 0.5) * W))), ja = Math.max(0, Math.min(H - 1, Math.floor(H / 2 - y1 * W))), jb = Math.max(0, Math.min(H - 1, Math.floor(H / 2 - y0 * W))), zz = zn * 0.995 - 0.15 - soft;
      if ((ib - ia) * (jb - ja) > 4000) seen = true; else for (let r = ja; r <= jb && !seen; r++) for (let s = ia; s <= ib; s++) if (zz <= v.far[r * W + s]) { seen = true; break; } if (seen) hint.v = (hint.v + q) % can.length; }
    if (seen || area(p, ix, k) > blocker) { out[n++] = ix[k]; out[n++] = ix[k + 1]; out[n++] = ix[k + 2]; } }
  return out.subarray(0, n);
}
/** the same builder with only these triangles, vertices packed */
function subset(b: Buck, idx: Uint32Array): Buck {
  const map = new Int32Array(b.n).fill(-1), old: number[] = [], I = new Uint32Array(idx.length); for (let i = 0; i < idx.length; i++) { let q = map[idx[i]]; if (q < 0) { q = map[idx[i]] = old.length; old.push(idx[i]); } I[i] = q; } const n = old.length;
  const pick = <T extends Float32Array | Int16Array | Uint8Array>(a: T, s: number): T => { const o = new (a.constructor as any)(n * s) as T; for (let i = 0; i < n; i++) for (let e = 0; e < s; e++) o[i * s + e] = a[old[i] * s + e]; return o; };
  const pos = pick(b.pos, 3), nor = pick(b.nor, 4); heal(pos, nor, I, I.length);
  return { pos, nor, uv: pick(b.uv, 2), tint: pick(b.tint, 4), mat: pick(b.mat, 4), aux: b.aux && pick(b.aux, 4), idx: I, n, ni: I.length };
}
/** a vertex without a normal shades to infinity: give it that of its face */
function heal(pos: Float32Array, nor: Int16Array, I: Uint32Array, ni: number) {
  for (let i = 0; i < ni; i++) { const q = I[i] * 4; if (Math.abs(nor[q]) + Math.abs(nor[q + 1]) + Math.abs(nor[q + 2]) > 9000) continue; const t = i - i % 3, [A, B, C] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], e = [0, 1, 2].map(k => pos[B + k] - pos[A + k]), f = [0, 1, 2].map(k => pos[C + k] - pos[A + k]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(n[0], n[1], n[2]); for (let k = 0; k < 3; k++) nor[q + k] = l > 1e-9 ? n[k] / l * 32767 : k === 1 ? 32767 : 0; }
}
/** shot 2 is never culled, so its builders come through here: heal, then the same test as everyone else */
export function mend(k: K, name: string) { for (const [c, b] of buckets(k.b)) { heal(b.pos, b.nor, b.idx, b.ni); assertSound(b, name + ':' + c); } }

/** One vertex without a normal, or one number that is not finite, blooms into a white disc over a third of the frame, and only from 16 passes up. So the build stops here and says where */
function assertSound(b: Buck, where: string) {
  const bad = (what: string, i: number) => { throw new Error(`arch-low: ${what} at vertex ${i} of ${where}, near ${[0, 1, 2].map(k => b.pos[i * 3 + k]?.toFixed(1))}`); };
  for (let i = 0; i < b.n; i++) {
    if (!Number.isFinite(b.pos[i * 3] + b.pos[i * 3 + 1] + b.pos[i * 3 + 2])) bad('position is not finite', i); if (!Number.isFinite(b.uv[i * 2] + b.uv[i * 2 + 1])) bad('uv is not finite', i);
    if (Math.hypot(b.nor[i * 4], b.nor[i * 4 + 1], b.nor[i * 4 + 2]) < 16000) bad('no normal', i); if (b.aux && !Number.isFinite(b.aux[i * 4] + b.aux[i * 4 + 1] + b.aux[i * 4 + 2] + b.aux[i * 4 + 3])) bad('emission or aux is not finite', i);
  }
}
/** the same for lamps: finite, a normalised colour, a power this folder has a use for, and never within half a metre of a lens */
export function assertLamps(lamps: readonly CityLight[]) {
  for (const l of lamps) {
    const say = (what: string) => { throw new Error(`arch-low: lamp '${l.name ?? 'unnamed'}' at ${l.pos.map(v => +v.toFixed(1))}: ${what}`); };
    if (![...l.pos, ...l.color, l.power, l.radius, l.range ?? 1, l.fog ?? 1].every(Number.isFinite)) say('a value is not finite'); if (Math.min(...l.color) < 0 || Math.max(...l.color) > 1.001) say('colour is not normalised: ' + l.color);
    if (l.power < 0 || l.power > 2e4) say('power ' + l.power); if (l.radius <= 0 || (l.range ?? 1) <= 0) say('radius or range is not positive');
    for (const S of l.shots) { const d = SHOTS[S - 1]; for (let t = d.start; t < d.end; t += 0.25) { const c = d.camera(t).pos; if (Math.hypot(c[0] - l.pos[0], c[1] - l.pos[1], c[2] - l.pos[2]) < 0.5) say(`touches the lens of shot ${S} at t = ${t}`); } }
  }
}

const jobs: Job[] = [];
/** hand a finished builder over. It is added when flush() has seen everything that could stand in front of it */
export const later = (k: K, name: string, shots: ShotId[], cast = true) => { if (k.b.triangles && shots.length) jobs.push({ k, name, shots, cast }); };
export async function flush(ctx: CityContext) {
  for (const S of [...new Set(jobs.flatMap(j => j.shots))].sort()) { const mine = jobs.filter(j => j.shots.includes(S)), vs = viewsOf(S), min = S === 5 ? 20 : 1.2, big = mine.flatMap(j => [...buckets(j.k.b)].filter(([c]) => c === 'surface' || c === 'facade').map(([, b]) => bigFaces(b, min))).filter(q => q.i.length);
    for (const v of vs) { depthMap(v, big); if (vs.indexOf(v) % 8 === 7) await ctx.yield('cull'); }
    const hint = { v: 0 }; for (const j of mine) { const g = new GeoBuilder(1), d = buckets(g); for (const [c, b] of buckets(j.k.b)) { const i = keep(b, c, vs, hint, S === 5 ? 60 : 9, S === 5 ? 0.35 : 0.7); if (i.length) { const q = subset(b, i); assertSound(q, `${j.name}@${S}:${c}`); d.set(c, q); } } if (g.triangles) ctx.add(g.build(ctx.materials, j.name + '@' + S), { shots: [S], cast: j.cast }); await ctx.yield('cull'); } }
  jobs.length = 0;
}
