// Primitive generators. Every generator returns {p, n, uv, i} in metres, Y up, base at y = 0 unless noted.
// uv is in metres too; the builder divides by the texture's real size.
import { ShapeUtils, Vector2 } from '../../vendor/three.module.min.js';
import { TAU, clamp, lerp, v3 } from './math.js';

const { sub, cross, dot, norm } = v3;
export const geo = () => ({ p: [], n: [], uv: [], i: [], c: null, s: null });
export const vert = (g, p, n, u, v) => { g.p.push(p[0], p[1], p[2]); g.n.push(n[0], n[1], n[2]); g.uv.push(u, v); return g.p.length / 3 - 1; };

/** Flip triangles whose winding disagrees with their vertex normals. */
export function orient(g) {
  const { p, n, i } = g;
  for (let k = 0; k < i.length; k += 3) {
    const a = i[k] * 3, b = i[k + 1] * 3, c = i[k + 2] * 3;
    const ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (nx * (n[a] + n[b] + n[c]) + ny * (n[a + 1] + n[b + 1] + n[c + 1]) + nz * (n[a + 2] + n[b + 2] + n[c + 2]) < 0) { const t = i[k + 1]; i[k + 1] = i[k + 2]; i[k + 2] = t; }
  }
  return g;
}

/** Box with softened edges. taper scales the top [x,z]; grain picks the axis wood grain follows. */
export function box(w, h, d, { bevel = 0, taper = 1, grain = 'y', open = '' } = {}) {
  const g = geo(), T = Array.isArray(taper) ? taper : [taper, taper], b = Math.min(bevel, w * .45, h * .45, d * .45);
  const at = (a, s) => {
    const y = s[1] > 0 ? (a === 1 ? h : h - b) : (a === 1 ? 0 : b), k = y / h;
    return [s[0] * (w / 2 * lerp(1, T[0], k) - (a === 0 ? 0 : b)), y, s[2] * (d / 2 * lerp(1, T[1], k) - (a === 2 ? 0 : b))];
  };
  const map = (a, sg, q) => a === 0 ? (grain === 'z' ? [q[1], q[2]] : [-q[2] * sg, q[1]]) : a === 1 ? (grain === 'x' ? [q[2], q[0]] : [q[0], q[2]]) : (grain === 'x' ? [q[1], q[0]] : [q[0] * sg, q[1]]);
  const V = {}, N = {};
  const skip = (a, sg) => open.includes('xyz'[a] + (sg > 0 ? '+' : '-'));
  for (let a = 0; a < 3; a++) for (const sg of [-1, 1]) {
    const o1 = (a + 1) % 3, o2 = (a + 2) % 3, cs = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(c => { const s = [0, 0, 0]; s[a] = sg; s[o1] = c[0]; s[o2] = c[1]; return s; });
    const P = cs.map(s => at(a, s));
    let n = norm(cross(sub(P[1], P[0]), sub(P[3], P[0]))); if (n[a] * sg < 0) n = n.map(x => -x);
    N[a + '' + sg] = n;
    const id = P.map((q, k) => { const [u, v] = map(a, sg, q); const j = vert(g, q, n, u, v); V[a + ':' + cs[k].join()] = j; return j; });
    if (!skip(a, sg)) g.i.push(id[0], id[1], id[2], id[0], id[2], id[3]);
  }
  if (b > 0) {
    const dup = {};
    const D = (owner, os, a, s) => { const k = owner + '|' + a + ':' + s.join(); if (dup[k] === undefined) { const q = at(a, s), [u, v] = map(owner, os, q); dup[k] = vert(g, q, N[a + '' + s[a]], u, v); } return dup[k]; };
    for (const [a, c, e] of [[1, 0, 2], [1, 2, 0], [2, 0, 1]]) for (const sa of [-1, 1]) for (const sc of [-1, 1]) {   // edges owned by face a, shared with face c, running along e
      const s0 = [0, 0, 0], s1 = [0, 0, 0]; s0[a] = s1[a] = sa; s0[c] = s1[c] = sc; s0[e] = -1; s1[e] = 1;
      const A0 = V[a + ':' + s0.join()], A1 = V[a + ':' + s1.join()], B0 = D(a, sa, c, s0), B1 = D(a, sa, c, s1);
      g.i.push(A0, A1, B1, A0, B1, B0);
    }
    for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) { const s = [x, y, z]; g.i.push(V['1:' + s.join()], D(1, y, 0, s), D(1, y, 2, s)); }
  }
  return orient(g);
}

/** Surface of revolution. profile = [[radius, y], ...] bottom to top. faceted gives flat sides for polygonal towers. */
export function lathe(profile, { seg = 20, faceted = false, crease = 38, arc = TAU, start = 0, tile = 4, repeat = 0, squash = null } = {}) {
  const g = geo(), n = profile.length, R = Math.max(...profile.map(p => p[0])), full = arc > TAU - 1e-4;
  const off = start + (faceted ? Math.PI / seg : 0);
  let U = arc * R; if (full) U = repeat ? repeat * tile : Math.max(1, Math.round(U / tile)) * tile;
  const ns = [], V = [0];
  for (let k = 0; k < n - 1; k++) { const dr = profile[k + 1][0] - profile[k][0], dy = profile[k + 1][1] - profile[k][1], l = Math.hypot(dr, dy) || 1e-6; ns.push([dy / l, -dr / l]); V.push(V[k] + l); }
  const cc = Math.cos(crease * Math.PI / 180);
  const sx = squash ? squash[0] : 1, sz = squash ? squash[1] : 1;
  const nrm = (k, side) => { const a = ns[k - 1], c = ns[k]; if (!a) return c; if (!c) return a; if (a[0] * c[0] + a[1] * c[1] < cc) return side ? c : a; const m = [a[0] + c[0], a[1] + c[1]], l = Math.hypot(...m) || 1; return [m[0] / l, m[1] / l]; };
  for (let k = 0; k < n - 1; k++) {
    const [r0, y0] = profile[k], [r1, y1] = profile[k + 1], n0 = nrm(k, 1), n1 = nrm(k + 1, 0);
    if (r0 < 1e-5 && r1 < 1e-5) continue;
    if (!faceted) {
      const base = g.p.length / 3;
      for (let j = 0; j <= seg; j++) {
        const t = j / seg, a = off + t * arc, s = Math.sin(a), c = Math.cos(a);
        const m0 = norm([s * n0[0] / sx, n0[1], c * n0[0] / sz]), m1 = norm([s * n1[0] / sx, n1[1], c * n1[0] / sz]);
        vert(g, [s * r0 * sx, y0, c * r0 * sz], m0, t * U, V[k]); vert(g, [s * r1 * sx, y1, c * r1 * sz], m1, t * U, V[k + 1]);
        if (j < seg) { const q = base + j * 2; if (r0 > 1e-5) g.i.push(q, q + 2, q + 1); if (r1 > 1e-5) g.i.push(q + 1, q + 2, q + 3); }
      }
    } else for (let j = 0; j < seg; j++) {
      const a0 = off + (j - 1) / seg * arc, a1 = off + j / seg * arc, am = (a0 + a1) / 2, sm = Math.sin(am), cm = Math.cos(am), cs = Math.cos(arc / seg / 2);
      const P = [[a0, r0, y0], [a1, r0, y0], [a1, r1, y1], [a0, r1, y1]].map(([a, r, y]) => [Math.sin(a) * r * sx, y, Math.cos(a) * r * sz]);
      let f = norm(cross(sub(P[1], P[0]), sub(P[3], P[0]))); if (v3.len(sub(P[1], P[0])) < 1e-5) f = norm(cross(sub(P[2], P[1]), sub(P[3], P[1])));
      if (dot(f, [sm * ns[k][0] * cs, ns[k][1], cm * ns[k][0] * cs]) < 0) f = f.map(x => -x);
      const w0 = v3.len(sub(P[1], P[0])) / 2, w1 = v3.len(sub(P[2], P[3])) / 2, uo = j * U / seg;
      const q = [vert(g, P[0], f, uo - w0, V[k]), vert(g, P[1], f, uo + w0, V[k]), vert(g, P[2], f, uo + w1, V[k + 1]), vert(g, P[3], f, uo - w1, V[k + 1])];
      if (r0 > 1e-5) g.i.push(q[0], q[1], q[2]); if (r1 > 1e-5) g.i.push(q[0], q[2], q[3]);
    }
  }
  return orient(g);
}

/** Outline of an opening, base at y=0, centred on x. Styles: round, pointed, tudor, flat, circle, ogee, keyhole. */
export function archPts(w, h, style = 'round', seg = 10) {
  const r = w / 2, out = [];
  if (style === 'circle') { for (let k = 0; k < seg * 2; k++) { const a = k / (seg * 2) * TAU; out.push([Math.cos(a) * r, h / 2 + Math.sin(a) * h / 2]); } return out; }
  out.push([-r, 0], [r, 0]);
  if (style === 'flat') return out.concat([[r, h], [-r, h]]);
  if (style === 'round') { const y = Math.max(h - r, 0), ry = h - y; for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI; out.push([Math.cos(a) * r, y + Math.sin(a) * ry]); } return out; }
  if (style === 'pointed') { const rise = Math.min(w * .92, h * .6), y = h - rise, R = (r * r + rise * rise) / (2 * r), th = Math.asin(clamp(rise / R)); for (let k = 0; k <= seg; k++) { const a = k / seg * th; out.push([r - R + Math.cos(a) * R, y + Math.sin(a) * R]); } for (let k = seg - 1; k >= 0; k--) { const a = k / seg * th; out.push([-(r - R + Math.cos(a) * R), y + Math.sin(a) * R]); } return out; }
  if (style === 'tudor') { const rise = Math.min(w * .32, h * .4), y = h - rise; const f = []; for (let k = 0; k <= seg; k++) { const t = k / seg; f.push([r * Math.cos(t * Math.PI / 2) ** .7, y + rise * (.62 * Math.sin(t * Math.PI / 2) + .38 * t)]); } return out.concat(f, f.slice(0, -1).reverse().map(q => [-q[0], q[1]])); }
  if (style === 'ogee') { const rise = Math.min(w * 1.05, h * .62), y = h - rise, f = []; for (let k = 0; k <= seg; k++) { const t = k / seg; f.push([r * (1 - t * t * (3 - 2 * t)) * (1 + .16 * Math.sin(t * Math.PI)), y + rise * (t * .72 + .28 * t ** 4)]); } return out.concat(f, f.slice(0, -1).reverse().map(q => [-q[0], q[1]])); }
  if (style === 'keyhole') { const R = r * 1.18, y = h - R, a0 = -Math.asin(clamp(Math.sqrt(R * R - r * r) / R)); for (let k = 0; k <= seg * 1.4; k++) { const a = lerp(a0, Math.PI - a0, k / (seg * 1.4)); out.push([Math.cos(a) * R, y + Math.sin(a) * R]); } return out; }
  throw new Error('unknown arch style ' + style);
}
export const offsetPts = (pts, d) => {      // grow a closed outline by d (miter joins)
  const n = pts.length, A = area(pts) > 0 ? 1 : -1;
  return pts.map((p, k) => {
    const a = pts[(k + n - 1) % n], c = pts[(k + 1) % n];
    const e1 = [p[0] - a[0], p[1] - a[1]], e2 = [c[0] - p[0], c[1] - p[1]], l1 = Math.hypot(...e1) || 1, l2 = Math.hypot(...e2) || 1;
    const n1 = [e1[1] / l1 * A, -e1[0] / l1 * A], n2 = [e2[1] / l2 * A, -e2[0] / l2 * A]; let m = [n1[0] + n2[0], n1[1] + n2[1]]; const ml = Math.hypot(...m) || 1; m = [m[0] / ml, m[1] / ml];
    const k2 = d / Math.max(.45, m[0] * n1[0] + m[1] * n1[1]); return [p[0] + m[0] * k2, p[1] + m[1] * k2];
  });
};
export const area = pts => pts.reduce((s, p, k) => { const q = pts[(k + 1) % pts.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
const dedupe = pts => pts.filter((p, k) => { const q = pts[(k + 1) % pts.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });

/** Extrude an XY outline along Z, centred on z=0. holes = array of outlines. */
export function extrude(outline, depth, { holes = [], bevel = 0, crease = 34, back = true, sides = true } = {}) {
  const g = geo(), H = holes.map(dedupe), O = dedupe(outline), z = depth / 2, cc = Math.cos(crease * Math.PI / 180);
  if (area(O) < 0) O.reverse(); H.forEach(h => { if (area(h) > 0) h.reverse(); });
  const face = (o, hs, zz, nz) => {
    const all = [o, ...hs].flat(), base = g.p.length / 3, tris = ShapeUtils.triangulateShape(o.map(p => new Vector2(p[0], p[1])), hs.map(h => h.map(p => new Vector2(p[0], p[1]))));
    all.forEach(p => vert(g, [p[0], p[1], zz], [0, 0, nz], p[0] * nz, p[1])); tris.forEach(t => g.i.push(base + t[0], base + t[1], base + t[2]));
  };
  const wall = (o, za, zb, inset) => {      // a skirt between two offset copies of an outline
    const n = o.length, A = area(o) > 0 ? 1 : -1, q = inset ? offsetPts(o, -inset * A * (A > 0 ? 1 : -1)) : o; let s = 0;
    const N = o.map((p, k) => { const c = o[(k + 1) % n], l = Math.hypot(c[0] - p[0], c[1] - p[1]) || 1; return [(c[1] - p[1]) / l, -(c[0] - p[0]) / l]; });
    for (let k = 0; k < n; k++) {
      const j = (k + 1) % n, l = Math.hypot(o[j][0] - o[k][0], o[j][1] - o[k][1]), pick = (a, c) => a[0] * c[0] + a[1] * c[1] > cc ? norm([a[0] + c[0], a[1] + c[1], 0]) : [c[0], c[1], 0];
      const n0 = pick(N[(k + n - 1) % n], N[k]), n1 = pick(N[j], N[k]), tz = inset ? Math.sign(zb - za) : 0, f = m => tz ? norm([m[0], m[1], tz]) : m;
      const a = vert(g, [o[k][0], o[k][1], za], tz ? n0 : n0, s, za), b = vert(g, [o[j][0], o[j][1], za], n1, s + l, za), c = vert(g, [q[j][0], q[j][1], zb], tz ? [0, 0, tz] : f(n1), s + l, zb), d = vert(g, [q[k][0], q[k][1], zb], tz ? [0, 0, tz] : f(n0), s, zb);
      g.i.push(a, b, c, a, c, d); s += l;
    }
  };
  const bv = Math.min(bevel, depth * .45), Oi = bv ? offsetPts(O, -bv) : O;
  face(Oi, H, z, 1); if (back) face(Oi, H, -z, -1);
  if (sides) wall(O, -z + bv, z - bv, 0);
  if (bv) { wall(O, z - bv, z, bv); if (back) wall(O, -z + bv, -z, bv); }
  if (sides) H.forEach(h => wall(h, -z, z, 0));
  return orient(g);
}

/** Tube along points. radius is a number or t => r. */
export function tube(pts, radius = .1, { seg = 7, cap = true, tile = 2, squash = 1 } = {}) {
  const g = geo(), n = pts.length, R = typeof radius === 'function' ? radius : () => radius;
  let up = [0, 1, 0], v = 0; const T = pts.map((p, k) => norm(sub(pts[Math.min(k + 1, n - 1)], pts[Math.max(k - 1, 0)])));
  if (Math.abs(dot(T[0], up)) > .9) up = [1, 0, 0];
  let X = norm(cross(up, T[0]));
  for (let k = 0; k < n; k++) {
    X = norm(sub(X, v3.mul(T[k], dot(X, T[k])))); const Y = cross(T[k], X), r = R(k / (n - 1)); if (k) v += v3.len(sub(pts[k], pts[k - 1]));
    for (let j = 0; j <= seg; j++) { const a = j / seg * TAU, c = Math.cos(a), s = Math.sin(a) * squash, m = norm([X[0] * c + Y[0] * s, X[1] * c + Y[1] * s, X[2] * c + Y[2] * s]); vert(g, [pts[k][0] + (X[0] * c + Y[0] * s) * r, pts[k][1] + (X[1] * c + Y[1] * s) * r, pts[k][2] + (X[2] * c + Y[2] * s) * r], m, j / seg * tile, v); }
    if (k) for (let j = 0; j < seg; j++) { const a = (k - 1) * (seg + 1) + j, b = a + seg + 1; g.i.push(a, a + 1, b + 1, a, b + 1, b); }
  }
  if (cap) for (const [k, s] of [[0, -1], [n - 1, 1]]) { if (R(k / (n - 1)) < .01) continue; const o = k * (seg + 1), nn = v3.mul(T[k], s), c = vert(g, pts[k], nn, 0, 0), first = c + 1; for (let j = 0; j <= seg; j++) vert(g, g.p.slice((o + j) * 3, (o + j) * 3 + 3), nn, Math.cos(j / seg * TAU) * .3, Math.sin(j / seg * TAU) * .3); for (let j = 0; j < seg; j++) g.i.push(c, first + j, first + j + 1); }
  return orient(g);
}

/** Grid patch: f(u, v) -> [x,y,z], u and v in 0..1. Normals are computed. */
export function patch(f, nu = 8, nv = 8, { du = 1, dv = 1, flip = false } = {}) {
  const g = geo(), e = 1e-3;
  for (let j = 0; j <= nv; j++) for (let k = 0; k <= nu; k++) {
    const u = k / nu, v = j / nv, u0 = Math.max(0, u - e), u1 = Math.min(1, u + e), v0 = Math.max(0, v - e), v1 = Math.min(1, v + e);
    let n = norm(cross(sub(f(u1, v), f(u0, v)), sub(f(u, v1), f(u, v0)))); if (flip) n = n.map(x => -x); vert(g, f(u, v), n, u * du, v * dv);
  }
  for (let j = 0; j < nv; j++) for (let k = 0; k < nu; k++) { const a = j * (nu + 1) + k, b = a + nu + 1; g.i.push(a, a + 1, b + 1, a, b + 1, b); }
  return orient(g);
}

/** Subdivided icosphere, optionally displaced by f(dir) -> radius. flat gives faceted rock planes. */
export function blob(f = 1, detail = 2, { flat = false, tile = 4 } = {}) {
  const t = (1 + Math.sqrt(5)) / 2; let P = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(norm);
  let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let d = 0; d < detail; d++) { const m = new Map(), mid = (a, b) => { const k = a < b ? a * 1e6 + b : b * 1e6 + a; if (!m.has(k)) { m.set(k, P.length); P.push(norm(v3.lerp(P[a], P[b], .5))); } return m.get(k); }; F = F.flatMap(([a, b, c]) => { const x = mid(a, b), y = mid(b, c), z = mid(c, a); return [[a, x, z], [b, y, x], [c, z, y], [x, y, z]]; }); }
  const Q = P.map(d => { const r = typeof f === 'function' ? f(d) : f; return Array.isArray(r) ? r : v3.mul(d, r); }), g = geo();
  const N = P.map(() => [0, 0, 0]); F.forEach(q => { const n = cross(sub(Q[q[1]], Q[q[0]]), sub(Q[q[2]], Q[q[0]])); q.forEach(k => { N[k] = v3.add(N[k], n); }); });
  const uv = (p, n) => { const a = n.map(Math.abs); return a[1] > a[0] && a[1] > a[2] ? [p[0], p[2]] : a[0] > a[2] ? [p[2], p[1]] : [p[0], p[1]]; };
  if (flat) F.forEach(q => { const n = norm(cross(sub(Q[q[1]], Q[q[0]]), sub(Q[q[2]], Q[q[0]]))); g.i.push(...q.map(k => vert(g, Q[k], n, ...uv(Q[k], n)))); });
  else { Q.forEach((p, k) => { const n = norm(N[k]); vert(g, p, n, ...uv(p, n)); }); F.forEach(q => g.i.push(...q)); }
  return orient(g);
}

/** Smooth isosurface of an SDF by surface nets. f(x,y,z) < 0 is solid. Normals come from the gradient. */
export function surfaceNets(f, min, max, cell, { snap = 0 } = {}) {
  const nx = Math.ceil((max[0] - min[0]) / cell) + 1, ny = Math.ceil((max[1] - min[1]) / cell) + 1, nz = Math.ceil((max[2] - min[2]) / cell) + 1, W = nx * ny, D = new Float32Array(nx * ny * nz);
  const big = 4, cx = Math.ceil(nx / big) + 1, cy = Math.ceil(ny / big) + 1, cz = Math.ceil(nz / big) + 1, K = new Float32Array(cx * cy * cz), lim = cell * big * 1.9;
  for (let z = 0, q = 0; z < cz; z++) for (let y = 0; y < cy; y++) for (let x = 0; x < cx; x++, q++) K[q] = f(min[0] + x * big * cell, min[1] + y * big * cell, min[2] + z * big * cell);
  for (let z = 0, q = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++, q++) {   // coarse pass skips cells far from the surface
    const k = K[Math.round(x / big) + Math.round(y / big) * cx + Math.round(z / big) * cx * cy];
    D[q] = Math.abs(k) > lim ? k : f(min[0] + x * cell, min[1] + y * cell, min[2] + z * cell);
  }
  const g = geo(), id = new Int32Array(D.length).fill(-1), e = cell * .4;
  for (let z = 0; z < nz - 1; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) {
    const o = x + y * nx + z * W; let m = 0, sx = 0, sy = 0, sz = 0, c = 0;
    const d = [D[o], D[o + 1], D[o + nx], D[o + nx + 1], D[o + W], D[o + W + 1], D[o + W + nx], D[o + W + nx + 1]];
    for (let k = 0; k < 8; k++) if (d[k] < 0) m |= 1 << k; if (m === 0 || m === 255) continue;
    for (const [a, b] of [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]) if ((d[a] < 0) !== (d[b] < 0)) { const t = d[a] / (d[a] - d[b]); sx += lerp(a & 1, b & 1, t); sy += lerp(a >> 1 & 1, b >> 1 & 1, t); sz += lerp(a >> 2, b >> 2, t); c++; }
    const p = [min[0] + (x + sx / c) * cell, min[1] + (y + sy / c) * cell, min[2] + (z + sz / c) * cell];
    const n = norm([f(p[0] + e, p[1], p[2]) - f(p[0] - e, p[1], p[2]), f(p[0], p[1] + e, p[2]) - f(p[0], p[1] - e, p[2]), f(p[0], p[1], p[2] + e) - f(p[0], p[1], p[2] - e)]);
    id[o] = vert(g, p, n, p[0], p[2]);
  }
  for (let z = 1; z < nz - 1; z++) for (let y = 1; y < ny - 1; y++) for (let x = 1; x < nx - 1; x++) {
    const o = x + y * nx + z * W, s = D[o] < 0;
    for (const [st, a, b] of [[1, nx, W], [nx, 1, W], [W, 1, nx]]) if (s !== (D[o + st] < 0)) { const q = [id[o], id[o - a], id[o - a - b], id[o - b]]; if (q.every(k => k >= 0)) g.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
  }
  return orient(g);
}
