// Builder: collects geometry, lights and effects for one building.
// Conventions: metres, Y up, front of a building faces +Z, parts sit on y = 0 with x/z centred unless noted.
import * as G from './geo.js';
import { C } from './palette.js';
import { LAYER } from './layers.js';
import { rng, TAU, lerp, clamp, smooth, spline, v3, fbm3, noise3 } from './math.js';

const DEF = { stone: C.ivory, rubble: C.ash, brick: C.rose, marble: C.marble, plaster: C.chalk, planks: C.oak, timber: C.timber, scales: C.royal, shingles: C.coral, thatch: C.honey, cobble: C.ash, rock: '#8f8791', grass: C.grass, dirt: C.sand, bark: '#6f5646', metal: C.iron, filigree: C.gold, cloth: C.bannerRed, crystal: C.aether, glass: C.window, stained: '#ffffff', lava: C.ember, plain: C.cream, leaf: C.leaf };
const GLOW = { glass: .75, stained: .8, crystal: .7, lava: 1 };
const col = c => { if (Array.isArray(c)) return c; const v = parseInt(c.slice(1), 16); return [(v >> 16) / 255, (v >> 8 & 255) / 255, (v & 255) / 255]; };

class Grow {
  constructor(T, n) { this.a = new T(n); this.n = 0; }
  room(k) { if (this.n + k > this.a.length) { const b = new this.a.constructor(Math.max(this.a.length * 2, this.n + k)); b.set(this.a); this.a = b; } }
  done() { return this.a.slice(0, this.n); }
}
class Chunk {
  constructor() { this.p = new Grow(Float32Array, 3000); this.nr = new Grow(Int8Array, 4000); this.uv = new Grow(Float32Array, 2000); this.col = new Grow(Uint8Array, 4000); this.mat = new Grow(Uint8Array, 4000); this.idx = new Grow(Uint32Array, 6000); }
  done() { return { position: this.p.done(), normal: this.nr.done(), uv: this.uv.done(), color: this.col.done(), mat: this.mat.done(), index: this.idx.done() }; }
}

const I4 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
export function mul(a, b) { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; }
/** Matrix from {pos:[x,y,z], rot: yaw | [x,y,z], scale: s | [x,y,z]}. Yaw is applied last, so rot:[tilt, heading, roll]. */
export function matrix({ pos = [0, 0, 0], rot = 0, scale = 1 } = {}) {
  const [x, y, z] = Array.isArray(rot) ? rot : [0, rot, 0], [a, b, c] = Array.isArray(scale) ? scale : [scale, scale, scale];
  const cx = Math.cos(x), sx = Math.sin(x), cy = Math.cos(y), sy = Math.sin(y), cz = Math.cos(z), sz = Math.sin(z);
  return [(cy * cz + sy * sx * sz) * a, cx * sz * a, (-sy * cz + cy * sx * sz) * a, 0, (-cy * sz + sy * sx * cz) * b, cx * cz * b, (sy * sz + cy * sx * cz) * b, 0, sy * cx * c, -sx * c, cy * cx * c, 0, pos[0], pos[1], pos[2], 1];
}
export const xform = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];

export class Builder {
  constructor(seed = 1) { this.r = rng(seed); this.C = C; this.m = I4; this.stack = []; this.chunks = {}; this.layer = 'solid'; this.lights = []; this.fx = []; this.parts = []; this.colliders = []; }

  // ------------------------------------------------------------- transforms
  /** Run fn with a local transform. b.at({pos, rot, scale}, () => {...}) or b.at([x,y,z], fn) */
  at(t, fn) { const s = this.m; this.m = mul(this.m, matrix(Array.isArray(t) ? { pos: t } : t)); const o = fn(this); this.m = s; return o; }
  /** n copies on a circle, each facing outwards (+Z points away from the centre). fn(i, angle) */
  ring(n, radius, fn, { start = 0, arc = TAU, y = 0 } = {}) { const full = arc > TAU - 1e-4; for (let i = 0; i < n; i++) { const a = start + (full ? i / n : n === 1 ? .5 : i / (n - 1)) * arc; this.at({ pos: [Math.sin(a) * radius, y, Math.cos(a) * radius], rot: a }, () => fn(i, a)); } }
  /** n copies between two points. Local +X runs along the line, +Z is its right-hand outside. fn(i, t) */
  along(a, c, n, fn, { inset = 0 } = {}) { const d = v3.sub(c, a), yaw = Math.atan2(-d[2], d[0]); for (let i = 0; i < n; i++) { const t = n === 1 ? .5 : lerp(inset, 1 - inset, i / (n - 1)); this.at({ pos: v3.lerp(a, c, t), rot: yaw }, () => fn(i, t)); } }
  /** Mirror fn on both sides of x = 0. side is 1 then -1; geometry is mirrored for you. */
  mirror(fn) { for (const s of [1, -1]) this.at({ scale: [s, 1, 1] }, () => fn(s)); }
  /** Small decoration that may be hidden from far away. Use it for anything under about 0.4 m. */
  detail(fn) { const s = this.layer; if (s === 'solid') this.layer = 'detail'; fn(this); this.layer = s; }
  /** A moving piece. build(sub) fills it around its own pivot; update(node, t, dt) animates node.position / rotation / scale. */
  part(t, build, update) { const s = new Builder(1); s.r = this.r; const m = mul(this.m, matrix(Array.isArray(t) ? { pos: t } : t)); build(s); this.parts.push({ m, b: s, update }); return s; }

  // ------------------------------------------------------------- raw geometry
  /** Add {p,n,uv,i} (or a THREE.BufferGeometry) with material name mat.
   *  o: pos, rot, scale, color, glow 0..1, tint 1|2 (per-house recolour slot), sway 0..1, moss 0..1, uv:[du,dv] offset, uvScale */
  add(mat, g, o = {}) {
    const L = LAYER[mat]; if (!L) throw new Error('unknown material ' + mat);
    if (g.isBufferGeometry) g = { p: g.attributes.position.array, n: g.attributes.normal.array, uv: g.attributes.uv ? g.attributes.uv.array : new Float32Array(g.attributes.position.count * 2), i: g.index ? g.index.array : Array.from({ length: g.attributes.position.count }, (_, k) => k) };
    const name = mat === 'leaf' ? 'leaf' : this.layer, ch = this.chunks[name] ||= new Chunk();
    const m = o.pos || o.rot || o.scale ? mul(this.m, matrix(o)) : this.m, nv = g.p.length / 3;
    const c0 = m[5] * m[10] - m[6] * m[9], c1 = m[6] * m[8] - m[4] * m[10], c2 = m[4] * m[9] - m[5] * m[8], c3 = m[2] * m[9] - m[1] * m[10], c4 = m[0] * m[10] - m[2] * m[8], c5 = m[1] * m[8] - m[0] * m[9], c6 = m[1] * m[6] - m[2] * m[5], c7 = m[2] * m[4] - m[0] * m[6], c8 = m[0] * m[5] - m[1] * m[4];
    const det = m[0] * c0 + m[1] * c1 + m[2] * c2, sg = det < 0 ? -1 : 1;
    const [r, gg, b] = col(o.color || DEF[mat]), glow = o.glow ?? GLOW[mat] ?? 0, us = (o.uvScale || 1) / L.size;
    const wood = mat === 'planks' || mat === 'timber' || mat === 'bark', [du, dv] = o.uv || (wood ? [this.r() * 9, this.r() * 9] : [0, 0]);
    const jit = o.jitter === undefined ? (wood ? .10 : 0) : o.jitter, k = 1 + (this.r() * 2 - 1) * jit;
    for (const x of [ch.p, ch.nr, ch.uv, ch.col, ch.mat]) x.room(nv * 4); ch.idx.room(g.i.length);
    const base = ch.p.n / 3, P = ch.p, N = ch.nr, U = ch.uv, K = ch.col, M = ch.mat;
    for (let q = 0; q < nv; q++) {
      const x = g.p[q * 3], y = g.p[q * 3 + 1], z = g.p[q * 3 + 2], a = g.n[q * 3], e = g.n[q * 3 + 1], f = g.n[q * 3 + 2];
      P.a[P.n++] = m[0] * x + m[4] * y + m[8] * z + m[12]; P.a[P.n++] = m[1] * x + m[5] * y + m[9] * z + m[13]; P.a[P.n++] = m[2] * x + m[6] * y + m[10] * z + m[14];
      let i = (c0 * a + c3 * e + c6 * f) * sg, j = (c1 * a + c4 * e + c7 * f) * sg, l = (c2 * a + c5 * e + c8 * f) * sg; const w = 127 / (Math.hypot(i, j, l) || 1);
      N.a[N.n++] = i * w; N.a[N.n++] = j * w; N.a[N.n++] = l * w; N.n++;
      U.a[U.n++] = g.uv[q * 2] * us + du; U.a[U.n++] = g.uv[q * 2 + 1] * us + dv;
      const cc = g.c; K.a[K.n++] = clamp(r * k * (cc ? cc[q * 3] : 1)) * 255; K.a[K.n++] = clamp(gg * k * (cc ? cc[q * 3 + 1] : 1)) * 255; K.a[K.n++] = clamp(b * k * (cc ? cc[q * 3 + 2] : 1)) * 255; K.a[K.n++] = clamp(g.glow ? g.glow[q] : glow) * 255;
      M.a[M.n++] = L.index; M.a[M.n++] = o.tint || 0; M.a[M.n++] = clamp(g.s ? g.s[q] : (o.sway || 0)) * 255; M.a[M.n++] = clamp(g.moss ? g.moss[q] : (o.moss || 0)) * 255;
    }
    const X = ch.idx; for (let q = 0; q < g.i.length; q += 3) { X.a[X.n++] = base + g.i[q]; X.a[X.n++] = base + g.i[q + (det < 0 ? 2 : 1)]; X.a[X.n++] = base + g.i[q + (det < 0 ? 1 : 2)]; }
    return this;
  }

  // ------------------------------------------------------------- solids
  /** Box, softened edges by default. o.bevel, o.taper (top scale, number or [x,z]), o.grain 'x'|'y'|'z' for wood. */
  box(mat, w, h, d, o = {}) { const mn = Math.min(w, h, d), wood = mat === 'planks' || mat === 'timber'; const grain = o.grain || (wood ? (w >= h && w >= d ? 'x' : d >= h ? 'z' : 'y') : 'y'); return this.add(mat, G.box(w, h, d, { bevel: o.bevel ?? (mn > .1 ? Math.min(.14, mn * .12) : 0), taper: o.taper, grain, open: o.open }), o); }
  /** Beam between two points, thickness t (and depth t2). */
  beam(mat, a, c, t = .2, t2 = t, o = {}) { const d = v3.sub(c, a), l = v3.len(d), yaw = Math.atan2(d[0], d[2]), pitch = Math.acos(clamp(d[1] / l, -1, 1)); return this.at({ pos: a, rot: [pitch, yaw, 0] }, () => this.box(mat, t, l, t2, { grain: 'y', ...o })); }
  /** Cylinder or tapered drum. o.top radius, o.seg, o.sides (flat-sided polygon). */
  cyl(mat, r, h, o = {}) { const t = o.top ?? r, b = o.bevel ?? 0, p = [[0, 0], [r - b, 0]]; if (b) p.push([r, b], [lerp(r, t, 1 - b / h), h - b]); else p[1] = [r, 0], p.push(); p.push([t - b, h], [0, h]); if (o.open) { p.shift(); p.pop(); } return this.lathe(mat, p, o); }
  /** Spin a [[radius, y], ...] profile, bottom to top. o.seg, o.sides (faceted), o.arc, o.start, o.crease, o.squash:[x,z] */
  lathe(mat, profile, o = {}) { const R = Math.max(...profile.map(p => p[0])); return this.add(mat, G.lathe(profile, { seg: o.sides || o.seg || clamp(Math.round(6 + R * 3), 8, 40), faceted: !!o.sides, arc: o.arc, start: o.start, crease: o.crease, tile: LAYER[mat].size, repeat: o.repeat, squash: o.squash }), o); }
  /** Extrude an outline [[x,y],...] along Z, centred on z = 0. o.holes, o.bevel */
  extrude(mat, pts, depth, o = {}) { return this.add(mat, G.extrude(pts, depth, o), o); }
  /** Tube through points; radius number or t => r. o.smooth resamples with a spline. */
  tube(mat, pts, radius, o = {}) { return this.add(mat, G.tube(o.smooth ? spline(pts, o.smooth) : pts, radius, { seg: o.seg, cap: o.cap, squash: o.squash }), o); }
  /** Parametric surface f(u,v) -> [x,y,z]. */
  patch(mat, f, nu, nv, o = {}) { return this.add(mat, G.patch(f, nu, nv, o), o); }
  /** Displaced ball; f number or dir => radius. o.detail 1..4, o.flat for facets. */
  blob(mat, f, o = {}) { return this.add(mat, G.blob(f, o.detail ?? 2, { flat: o.flat }), o); }
  sphere(mat, r, o = {}) { const n = o.rings || clamp(Math.round(4 + r * 3), 6, 18), p = []; for (let k = 0; k <= n; k++) { const a = -Math.PI / 2 + k / n * Math.PI; p.push([Math.max(0, Math.cos(a) * r), Math.sin(a) * r]); } return this.lathe(mat, p, { crease: 90, ...o }); }
  torus(mat, R, r, o = {}) { const n = o.seg || clamp(Math.round(10 + R * 5), 12, 48), pts = []; for (let k = 0; k <= n; k++) { const a = k / n * (o.arc || TAU); pts.push([Math.cos(a) * R, Math.sin(a) * R, 0]); } return this.add(mat, G.tube(pts, r, { seg: o.sides || 6, cap: !!o.arc }), o); }   // ring in the XY plane

  // ------------------------------------------------------------- masonry
  /** Wall slab with real openings. w × h × thickness, base centred. openings: [{x, y, w, h, style}] (x centre, y sill).
   *  o.gable = extra height of a pointed gable, or o.outline for a custom shape. */
  wall(mat, w, h, t, openings = [], o = {}) {
    const out = o.outline || (o.gable ? [[-w / 2, 0], [w / 2, 0], [w / 2, h], [0, h + o.gable], [-w / 2, h]] : [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]]);
    const holes = openings.map(q => G.archPts(q.w, q.h, q.style || 'round', q.seg || 8).map(p => [p[0] + q.x, p[1] + Math.max(q.y, .001)]));
    return this.add(mat, G.extrude(out, t, { holes }), o);
  }
  /** Moulded band around a rectangle or circle. ring: {r, sides} or {w, d}; s = height, out = projection. */
  band(mat, { r, w, d, sides }, s = .5, out = .3, o = {}) {
    const prof = R => [[R, 0], [R + out * .35, 0], [R + out * .45, s * .28], [R + out * .85, s * .5], [R + out, s * .56], [R + out, s * .9], [R + out * .85, s], [R, s]];
    if (r) return this.lathe(mat, prof(r), { ...o, sides, seg: o.seg || clamp(Math.round(8 + r * 3), 12, 48) });
    const q = Math.SQRT2 / 2, R = 1; void R; this.box(mat, w + out * 1.0, s * .5, d + out * 1.0, { bevel: s * .12, ...o }); return this.at([0, s * .45, 0], () => this.box(mat, w + out * 2, s * .55, d + out * 2, { bevel: s * .14, ...o }));
  }
  /** Battlements around a circle/polygon {r, sides} or along a line {from, to}. */
  crenels(mat, { r, sides, from, to }, { w = 1, h = 1.1, d = .5, gap = .75, cap = true, ...o } = {}) {
    const one = () => { this.box(mat, w, h, d, o); if (cap) this.at([0, h, 0], () => this.box(mat, w * 1.14, h * .17, d * 1.28, { bevel: .05, ...o })); };
    if (from) return this.along(from, to, Math.max(2, Math.round((v3.len(v3.sub(to, from)) + gap) / (w + gap))), one, { inset: w / 2 / v3.len(v3.sub(to, from)) });
    if (!sides) return this.ring(Math.max(4, Math.round(TAU * r / (w + gap))), r - d / 2, one);
    const s = Math.PI / sides, a = r * Math.cos(s), L = 2 * r * Math.sin(s); this.ring(sides, a - d / 2, () => this.crenels(mat, { from: [-L / 2, 0, 0], to: [L / 2, 0, 0] }, { w, h, d, gap, cap, ...o }));
  }
  /** Stepped stone brackets under an overhang; tops at y = 0. Same ring/line options as crenels. */
  corbels(mat, { r, from, to }, { n, w = .4, h = 1, out = .7, ...o } = {}) {
    const one = () => { this.box(mat, w, h * .4, out, { ...o, pos: [0, -h * .4, out / 2] }); this.box(mat, w * .86, h * .36, out * .66, { ...o, pos: [0, -h * .76, out * .33] }); this.box(mat, w * .72, h * .26, out * .36, { ...o, pos: [0, -h, out * .18] }); };
    if (from) return this.along(from, to, n || Math.round(v3.len(v3.sub(to, from)) / (w * 2.4)), one); return this.ring(n || Math.round(TAU * r / (w * 2.4)), r, one);
  }
  /** Corner quoins or plain pilaster of alternating blocks, height h. */
  quoins(mat, h, { w = .9, d = .9, step = .6, ...o } = {}) { const n = Math.max(1, Math.round(h / step)); for (let k = 0; k < n; k++) { const q = k % 2 ? .78 : 1; this.box(mat, w * q, h / n * .96, d * (k % 2 ? 1 : .78), { bevel: .06, ...o, pos: [0, k * h / n, 0] }); } }
  /** Stepped buttress against a wall behind it (wall face at z = 0). */
  buttress(mat, h, { w = 1.4, out = 2, steps = 3, cap = C.ash, ...o } = {}) {
    for (let k = 0; k < steps; k++) { const y0 = h * k / steps, y1 = h * (k + 1) / steps, d = out * (1 - k / steps * .72); this.box(mat, w * (1 - k * .07), y1 - y0, d, { bevel: .08, ...o, pos: [0, y0, d / 2] }); const d2 = k < steps - 1 ? out * (1 - (k + 1) / steps * .72) : .05; const e = d + .12; this.extrude('stone', [[d2, 0], [e, 0], [e, .12], [d2, .12 + (e - d2) * 1.1]].map(p => [-p[0], p[1]]), w * (1 - k * .07) + .24, { color: cap, pos: [0, y1 - .02, 0], rot: Math.PI / 2 }); }
  }
  /** Round-the-corner column. style: plain, bands, cluster, twist. h includes base and capital. */
  pillar(mat, h, r, { style = 'plain', trim, ...o } = {}) {
    const t = trim || { mat, ...o }, tm = t.mat || mat, b = r * .9, seg = o.seg || 12;
    this.lathe(tm, [[0, 0], [r * 1.55, 0], [r * 1.55, b * .35], [r * 1.35, b * .5], [r * 1.42, b * .72], [r * 1.12, b], [r, b]], { ...o, ...t, seg });
    if (style === 'cluster') this.ring(6, r * .62, () => this.lathe(mat, [[r * .42, b * .9], [r * .4, h - b]], { ...o, seg: 7 }));
    else if (style === 'twist') { const n = 26, k = 4; this.patch(mat, (u, v) => { const a = u * TAU, tw = a + v * h / r * .55, R = r * (.84 + .16 * Math.abs(Math.cos(tw * k / 2))); return [Math.sin(a) * R, b * .9 + v * (h - 1.9 * b), Math.cos(a) * R]; }, 24, n, { du: TAU * r, dv: h, ...o }); }
    else this.lathe(mat, [[r, b * .9], [r * 1.02, h * .4], [r * .86, h - b * .9]], { ...o, seg });
    if (style === 'bands') for (const q of [.33, .66]) this.lathe(tm, [[r, 0], [r * 1.16, .05], [r * 1.16, .22], [r, .27]], { ...o, ...t, seg, pos: [0, h * q, 0] });
    this.lathe(tm, [[r * .86, h - b * 1.35], [r * 1.05, h - b * 1.25], [r * .95, h - b * 1.05], [r * 1.35, h - b * .5], [r * 1.5, h - b * .42]], { ...o, ...t, seg }); this.box(tm, r * 3.1, b * .44, r * 3.1, { ...o, ...t, pos: [0, h - b * .44, 0] });
  }
  /** Railing with turned balusters along a list of points. */
  balustrade(mat, pts, { h = 1.05, gap = .5, posts = true, ...o } = {}) {
    for (let k = 0; k < pts.length - 1; k++) { const a = pts[k], c = pts[k + 1], L = v3.len(v3.sub(c, a)), n = Math.max(1, Math.round(L / gap)), dy = c[1] - a[1];
      const rail = (y, w, t) => this.beam(mat, v3.add(a, [0, y, 0]), v3.add(c, [0, y, 0]), w, t, { bevel: .04, ...o }); rail(h - .08, .26, .15); rail(.1, .24, .14);
      for (let j = 0; j < n; j++) { const p = v3.lerp(a, c, (j + .5) / n); this.lathe(mat, [[.05, .15], [.095, .3], [.105, .42], [.045, .62], [.06, h - .16]], { ...o, seg: 6, pos: p }); } void dy; }
    if (posts) pts.forEach(p => { this.box(mat, .42, h + .12, .42, { ...o, pos: p }); this.box(mat, .54, .12, .54, { bevel: .03, ...o, pos: [p[0], p[1] + h + .1, p[2]] }); });
  }
  /** Straight flight climbing towards -Z from z = 0. Returns {h, d}. */
  stairs(mat, w, rise, { run = .34, step = .18, sides = 0, ...o } = {}) { const n = Math.max(1, Math.round(rise / step)); for (let k = 0; k < n; k++) this.box(mat, w, rise / n * (k + 1), run * 1.04, { bevel: .03, ...o, pos: [0, 0, -run * (k + .5)] }); if (sides) this.mirror(() => this.extrude(mat, [[0, 0], [run * n, 0], [run * n, rise + .5], [run * n - .5, rise + .5], [0, .5]].map(p => [p[0], p[1]]), sides, { ...o, pos: [w / 2 + sides / 2, 0, 0], rot: Math.PI / 2 })); return { h: rise, d: run * n }; }
  /** Curved stair wrapping a drum of radius r. */
  spiral(mat, r, w, rise, { turns = 1, step = .2, start = 0, dir = 1, thick = .3, ...o } = {}) { const n = Math.round(rise / step), da = turns * TAU / n; for (let k = 0; k < n; k++) { const a = start + dir * k * da; this.at({ pos: [Math.sin(a) * (r + w / 2), k * rise / n - thick, Math.cos(a) * (r + w / 2)], rot: a }, () => this.box(mat, (r + w) * da * 1.12, thick + rise / n, w, { bevel: .03, ...o })); } }

  // ------------------------------------------------------------- openings
  /** Window facing +Z, origin at the middle of the sill, back of the frame on z = 0.
   *  o: w, h, style, frame (material), frameColor, glass 'glass'|'stained', color, glow, bars:[nx,ny], tracery, sill, hood, shutters (colour), box (flower box), deep */
  window(o = {}) {
    const { w = 1.2, h = 2, style = 'round', frame = 'stone', frameColor = C.cream, glass = 'glass', bars = [2, 3], tracery = false, sill = true, hood = false, shutters, box, rim = .2, deep = .3 } = o;
    const pts = G.archPts(w, h, style, 8), circ = style === 'circle';
    const lit = o.glow ?? (glass === 'stained' ? .85 : this.r() < .22 ? .12 : this.r.range(.6, 1)), color = o.color || (glass === 'stained' ? '#ffffff' : this.r.pick([C.window, C.lamp, C.candle, '#ffa04a']));
    this.extrude(frame, G.offsetPts(pts, rim), deep, { holes: [pts], bevel: .05, color: frameColor, pos: [0, 0, deep / 2], tint: o.frameTint });
    this.add(glass, G.extrude(pts, .02, { back: false, sides: false }), { color, glow: lit, pos: [0, 0, deep * .25], uv: [this.r(), this.r()], uvScale: o.glassScale });
    this.detail(() => {
      const m = o.barMat || (frame === 'timber' ? 'timber' : 'metal'), bc = o.barColor || (frame === 'timber' ? frameColor : C.iron), z = deep * .38, t = Math.min(.09, w * .05);
      const inW = y => { if (circ) { const q = (y - h / 2) / (h / 2); return w * Math.sqrt(Math.max(0, 1 - q * q)); } const top = pts.filter(p => p[1] >= y - 1e-6).map(p => p[0]); return top.length ? 2 * Math.max(...top.map(Math.abs)) : 0; };
      const topAt = x => { let y = 0; for (let k = 0; k < pts.length; k++) { const a = pts[k], c = pts[(k + 1) % pts.length]; if ((a[0] - x) * (c[0] - x) <= 0 && Math.abs(a[0] - c[0]) > 1e-6) y = Math.max(y, lerp(a[1], c[1], (x - a[0]) / (c[0] - a[0]))); } return y; };
      for (let k = 1; k < bars[0]; k++) { const x = (k / bars[0] - .5) * w, y1 = topAt(x), y0 = circ ? h - y1 : 0; if (y1 - y0 > .1) this.box(m, t, y1 - y0, t, { color: bc, bevel: 0, pos: [x, y0, z] }); }
      for (let k = 1; k < bars[1]; k++) { const y = k / bars[1] * h * (circ ? 1 : .94), q = inW(y); if (q > .1) this.box(m, q, t, t, { color: bc, bevel: 0, pos: [0, y, z] }); }
      if (tracery) { const q = w * .25, yy = style === 'pointed' ? h - w * .62 : h - w * .5; for (const [x, y, r] of [[0, yy + q * .55, q * .62], [-q, yy - q * .5, q * .72], [q, yy - q * .5, q * .72]]) this.torus(frame, r, t * .9, { color: frameColor, seg: 14, sides: 5, pos: [x, y, z + .02] }); }
    });
    if (sill && !circ) this.box(frame, w + rim * 3.2, .18, deep + .28, { color: frameColor, pos: [0, -.18, (deep + .28) / 2] });
    if (hood) { const outer = G.offsetPts(pts, rim + .2), inner = G.offsetPts(pts, rim + .02), keep = q => q[1] > h * .42; const ring = outer.filter(keep), back = inner.filter(keep); if (ring.length > 2) this.extrude(frame, [...ring, ...back.reverse()], deep + .22, { color: o.hoodColor || frameColor, pos: [0, 0, (deep + .22) / 2] }); }
    if (shutters) this.mirror(() => { this.at({ pos: [w / 2 + rim + .04, 0, deep * .5], rot: -.42 }, () => { const sw = w * .5; this.box('planks', sw, h * .96, .07, { color: shutters, bevel: 0, grain: 'y', pos: [sw / 2, 0, 0], tint: o.shutterTint }); this.detail(() => { for (const y of [.14, .74]) this.box('timber', sw, .12, .06, { color: shutters, bevel: 0, pos: [sw / 2, h * y, .055], tint: o.shutterTint }); }); }); });
    if (box) this.at([0, -.36, deep + .3], () => this.flowerBox(w + rim * 2, typeof box === 'string' ? box : undefined));
  }
  /** Door facing +Z, origin at the middle of the threshold. o: w, h, style, frame, frameColor, color (planks), iron, double, steps, glow (light above) */
  door(o = {}) {
    const { w = 1.3, h = 2.4, style = 'round', frame = 'stone', frameColor = C.cream, color = C.walnut, iron = C.iron, double = w > 2, rim = .28, deep = .42 } = o, pts = G.archPts(w, h, style, 10);
    const out = G.offsetPts(pts, rim), U = [...out.slice(1), out[0], pts[0], ...pts.slice(1).reverse()].map(p => [p[0], Math.max(p[1], 0)]); this.extrude(frame, U, deep, { bevel: .05, color: frameColor, pos: [0, 0, deep / 2] });   // horseshoe outline, open at the threshold
    this.add('planks', G.extrude(pts, .1, { back: false }), { color, pos: [0, 0, deep * .3] });
    this.detail(() => { const z = deep * .3 + .08; for (const y of [.18, .5, .78]) { const q = Math.min(w, 2 * Math.max(...pts.filter(p => p[1] >= h * y).map(p => p[0]))); this.box('metal', q * .92, .1, .05, { color: iron, bevel: 0, pos: [0, h * y, z] }); const n = Math.max(3, Math.round(w / .4)); for (let k = 0; k < n; k++) this.blob('metal', .035, { detail: 0, color: iron, pos: [(k / (n - 1) - .5) * q * .8, h * y + .05, z + .04] }); } if (double) this.box('timber', .06, h * .97, .06, { color: C.charred, bevel: 0, pos: [0, 0, z] }); for (const x of double ? [-.16, .16] : [w * .32]) this.torus('metal', .1, .018, { color: C.brass, seg: 10, sides: 4, pos: [x, h * .42, z + .06] }); });
    if (o.steps) for (let k = 0; k < o.steps; k++) this.box('stone', w + rim * 2 + .5 + (o.steps - k) * .5, .17, .4 + (o.steps - k) * .36, { color: o.stepColor || C.ash, pos: [0, -.17 * (o.steps - k), deep / 2 + (.4 + (o.steps - k) * .36) / 2 - .1], bevel: .04 });
    if (o.glow) this.at([0, h + rim + .5, deep], () => this.lantern('wall', { size: .8 }));
  }
  /** Arcade: a wall strip of n arches, total width w, height h. */
  arcade(mat, w, h, t, n, { style = 'round', pier = .26, top = .16, pillars, ...o } = {}) { const cw = w / n, aw = cw * (1 - pier), ah = h * (1 - top); this.wall(mat, w, h, t, Array.from({ length: n }, (_, k) => ({ x: (k + .5) * cw - w / 2, y: 0, w: aw, h: ah, style })), o); if (pillars) for (let k = 0; k <= n; k++) this.at([k * cw - w / 2, 0, 0], () => this.pillar(pillars.mat || mat, ah - aw * .5, pillars.r || cw * pier * .42, { ...o, ...pillars })); }

  // ------------------------------------------------------------- roofs
  /** Gable roof over a w (x) × d (z) footprint, ridge along Z, so a gable faces +Z. Base at the wall top.
   *  o: h, over (front/back overhang), eave (side overhang), curve 0..1 (bell-cast flare), sag, thick, mat, color, tint, verge (bargeboard colour), ridge */
  gable(w, d, o = {}) {
    const { h = w * .75, over = .5, eave = .55, curve = .35, sag = 0, thick = .2, mat = 'shingles', color = DEF[mat], verge = C.timber, ridge = true } = o, hw = w / 2 + eave, drop = eave * h / (w / 2) * (1 - curve * .75), nS = curve ? 6 : 2, nZ = sag ? 6 : 1, L = d + over * 2;
    const prof = t => [hw * (1 - t), -drop + (h + drop) * lerp(t, t * t, curve * .62)];
    const y = (z, t) => -sag * (1 - (2 * z - 1) ** 2) * (.35 + .65 * t); let len = 0; const S = [0]; for (let k = 1; k <= 24; k++) { const a = prof((k - 1) / 24), c = prof(k / 24); len += Math.hypot(a[0] - c[0], a[1] - c[1]); S.push(len); }
    const arcl = t => { const q = t * 24, i = Math.min(23, Math.floor(q)); return lerp(S[i], S[i + 1], q - i); };
    for (const s of [1, -1]) {
      const g = G.geo(), nrm = (t, side) => { const a = prof(Math.max(0, t - .01)), c = prof(Math.min(1, t + .01)), l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [s * (c[1] - a[1]) / l * side, -(c[0] - a[0]) / l * side, 0]; };
      for (const [side, off] of [[1, thick], [-1, 0]]) { const b0 = g.p.length / 3; for (let j = 0; j <= nZ; j++) for (let k = 0; k <= nS; k++) { const t = k / nS, z = j / nZ, p = prof(t), n = nrm(t, 1); G.vert(g, [p[0] * s + n[0] * off, p[1] + n[1] * off + y(z, t), (z - .5) * L], nrm(t, side), z * L, arcl(t)); } for (let j = 0; j < nZ; j++) for (let k = 0; k < nS; k++) { const a = b0 + j * (nS + 1) + k, c = a + nS + 1; g.i.push(a, a + 1, c + 1, a, c + 1, c); } }
      for (let j = 0; j < nZ; j++) { const n = nrm(0, 1), q = [j, j + 1].flatMap(k => [[0, thick], [0, 0]].map(([t, off]) => { const p = prof(t); return G.vert(g, [p[0] * s + n[0] * off, p[1] + n[1] * off + y(k / nZ, 0), (k / nZ - .5) * L], [s * .7, -.7, 0], k / nZ * L, off); })); g.i.push(q[0], q[1], q[3], q[0], q[3], q[2]); }
      G.orient(g); this.add(mat, g, { color, tint: o.tint });
      if (verge) for (const e of [1, -1]) { const bw = o.vergeW || .3, pts = [], bot = []; for (let k = 0; k <= nS; k++) { const t = k / nS, p = prof(t), n = nrm(t, 1); pts.push([p[0] * s + n[0] * (thick + .05), p[1] + n[1] * (thick + .05) + y(e > 0 ? 1 : 0, t)]); bot.push([p[0] * s - n[0] * bw * (1 - .0 * t), p[1] - n[1] * bw + y(e > 0 ? 1 : 0, t)]); } this.extrude('timber', [...pts, ...bot.reverse()], .14, { color: verge, pos: [0, 0, e * L / 2], tint: o.vergeTint }); }
    }
    if (ridge) { const n = Math.max(2, Math.round(L / .7)); this.detail(() => { for (let k = 0; k < n; k++) { const z = (k + .5) / n; this.box(mat, .34, .16, L / n * .97, { color, tint: o.tint, bevel: .05, pos: [0, h + thick * .9 + y(z, 1), (z - .5) * L] }); } }); }
  }
  /** Pointed roof with a concave witch-hat sweep. r (round) or w,d (rectangular). sides: 4, 6, 8… or 0 for round. flare 0..1. */
  spire(o = {}) {
    const { r, w, d = w, h = 8, sides = w ? 4 : 0, flare = .5, mat = 'scales', color = DEF[mat], over = .5, thick = .22, finial = true, finialColor = C.gold, tip = .06, ribs } = o;
    const R = (r || w / 2 / Math.cos(Math.PI / 4) * Math.SQRT1_2 * Math.SQRT2) + over * (w ? Math.SQRT2 : 1), n = o.rows || 9, prof = [[Math.max(.01, R - over * 1.1), -.02], [R - .04, -thick * .2], [R, thick * .5]];
    for (let k = 1; k <= n; k++) { const t = k / n; prof.push([lerp(R, tip, lerp(t, 1 - (1 - t) ** 2.1, flare)), thick * .5 + h * t]); }
    const sq = w ? [1, (d / 2 + over) / (w / 2 + over)] : null; this.lathe(mat, prof, { ...o, sides: sides || undefined, seg: o.seg || clamp(Math.round(10 + R * 3), 14, 40), color, squash: sq, crease: 30, pos: undefined, rot: undefined });
    if (ribs) { const k = sides || ribs.n || 8; this.ring(k, 0, () => this.tube(ribs.mat || 'metal', prof.slice(2).map(p => [0, p[1] + .02, p[0] + .02]), t => (ribs.r || .09) * (1 - t * .6), { color: ribs.color || C.gold, seg: 5, cap: false }), { start: 0 }); }
    if (finial) this.at([0, h + thick * .5, 0], () => this.finial(o.finialSize || clamp(R * .32, .5, 3), { color: finialColor }));
  }
  /** Dome of radius r and height h. onion bulges and tapers to a point. ribs: {n, color} */
  dome(mat, r, h, o = {}) {
    const n = o.rows || 12, prof = []; for (let k = 0; k <= n; k++) { const t = k / n; if (o.onion) { const a = t * Math.PI; const q = t < .62 ? 1 + .20 * Math.sin(t / .62 * Math.PI) : 1; prof.push([Math.max(.02, r * q * (t < .5 ? Math.cos((t * .62) * Math.PI * .5) : Math.cos(.31 * Math.PI * .5 + (t - .5) * 2 * (Math.PI / 2 - .31 * Math.PI * .5)) * (1 - .34 * smooth(.6, .92, t)))), h * (t ** 1.02)]); void a; } else prof.push([Math.max(.001, Math.cos(t * Math.PI / 2) * r), Math.sin(t * Math.PI / 2) * h]); }
    this.lathe(mat, prof, { crease: 60, seg: clamp(Math.round(14 + r * 2.4), 16, 56), ...o });
    if (o.ribs) this.ring(o.ribs.n || 8, 0, () => this.tube(o.ribs.mat || 'metal', prof.map(p => [0, p[1], p[0] + .02]), o.ribs.r || r * .025, { color: o.ribs.color || C.gold, seg: 5, cap: false }), { y: (o.pos || [0, 0, 0])[1] });
    if (o.finial) this.at([0, h + (o.pos ? o.pos[1] : 0) - .05, 0], () => this.finial(o.finial === true ? r * .3 : o.finial, { color: o.finialColor }));
  }
  /** Turned gold spike. s = overall size. kind: spike, star, moon, orb */
  finial(s = 1, { color = C.gold, kind = 'spike' } = {}) {
    this.lathe('metal', [[s * .16, -s * .1], [s * .2, 0], [s * .1, s * .12], [s * .07, s * .2], [s * .19, s * .36], [s * .2, s * .44], [s * .15, s * .56], [s * .05, s * .66], [s * .045, s * .95], [s * .09, s * 1.04], [s * .035, s * 1.14], [0, s * 2]], { color, seg: 8 });
    if (kind === 'orb') this.sphere('crystal', s * .24, { color: C.aether, glow: 1, seg: 10, rings: 6, pos: [0, s * 1.3, 0] });
    if (kind === 'star') this.at([0, s * 1.55, 0], () => { for (const a of [0, Math.PI / 2]) { const p = []; for (let k = 0; k < 8; k++) { const q = k / 8 * TAU, R = k % 2 ? s * .13 : s * (k % 4 ? .34 : .5); p.push([Math.sin(q) * R, Math.cos(q) * R]); } this.extrude('metal', p, s * .08, { color, rot: a }); } });
    if (kind === 'moon') { const p = []; for (let k = 0; k <= 12; k++) { const a = -1.25 * Math.PI / 1 * .5 + k / 12 * 1.25 * Math.PI + Math.PI; p.push([Math.cos(a) * s * .42, Math.sin(a) * s * .42]); } for (let k = 12; k >= 0; k--) { const a = -1.25 * Math.PI * .5 + k / 12 * 1.25 * Math.PI + Math.PI; p.push([Math.cos(a) * s * .30 + s * .11, Math.sin(a) * s * .30]); } this.extrude('metal', p, s * .1, { color, pos: [0, s * 1.6, 0], rot: [0, 0, -Math.PI / 2 * 0] }); }
  }

  // ------------------------------------------------------------- light
  /** Register a warm (or any colour) light at a local position. intensity ~1 for a hand lantern, ~4 for a street lamp, 10+ for a bonfire; radius in metres. */
  light(pos, { color = C.lamp, intensity = 2, radius = 10, halo = 1, flicker = .15 } = {}) { const s = Math.cbrt(Math.abs(this.det())); this.lights.push({ pos: xform(this.m, pos), color: col(color), intensity, radius: radius * s, halo: halo * s, flicker }); }
  det() { const m = this.m; return m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]); }
  /** Lantern. kind: 'hang' (origin at the hook), 'wall' (bracket on a wall at z = 0), 'post' (stands on the ground, o.h tall), 'table'. */
  lantern(kind = 'hang', o = {}) {
    const { size = 1, color = C.lamp, metal = C.iron, h = 3.6, intensity, radius } = o, s = size * .5;
    const body = () => { this.detail(() => { this.lathe('metal', [[s * .12, s * 1.55], [s * .62, s * 1.12], [s * .56, s * 1.02], [s * .1, s * 1.0]], { color: metal, sides: 6 }); this.lathe('metal', [[s * .15, -s * .06], [s * .44, 0], [s * .44, s * .1], [s * .2, s * .12]], { color: metal, sides: 6 }); this.ring(6, s * .42, () => this.box('metal', s * .07, s * 1.0, s * .07, { color: metal, bevel: 0, taper: 1.0, pos: [0, .06 * s, 0] })); }); this.lathe('glass', [[s * .34, s * .1], [s * .44, s * 1.02]], { color, glow: 1, sides: 6, uvScale: .2 }); this.light([0, s * .6, 0], { color, intensity: intensity ?? (kind === 'post' ? 4 : 2.2) * size, radius: radius ?? (kind === 'post' ? 13 : 9) * Math.sqrt(size), halo: size }); };
    if (kind === 'hang') { this.detail(() => this.box('metal', .035, s * .7, .035, { color: metal, bevel: 0, pos: [0, -s * .7, 0] })); this.at([0, -s * 2.2, 0], body); }
    else if (kind === 'wall') { this.detail(() => { this.box('metal', .16, .5 * size, .06, { color: metal, bevel: 0, pos: [0, -.1, .03] }); this.tube('metal', [[0, .1, .05], [0, .34 * size, .22 * size], [0, .36 * size, .5 * size], [0, .22 * size, .6 * size]], .028 * size, { color: metal, smooth: 8, seg: 5 }); }); this.at([0, -s * 1.45 + .2 * size, .6 * size], body); }
    else if (kind === 'post') { this.lathe('stone', [[.36, 0], [.36, .3], [.24, .42], [0, .42]], { color: o.base || C.ash, sides: 6 }); this.lathe('metal', [[.12, .4], [.15, .5], [.08, .66], [.065, h * .6], [.1, h * .62], [.055, h * .66], [.05, h]], { color: metal, seg: 7 }); if (o.arms) this.ring(o.arms, 0, () => { this.tube('metal', [[0, h * .82, 0], [0, h * .98, .35], [0, h * 1.0, .75], [0, h * .93, .85]], .035, { color: metal, smooth: 8, seg: 5 }); this.at([0, h * .93, .85], () => this.at([0, -s * 1.6, 0], body)); }); else this.at([0, h - .02, 0], body); }
    else body();
  }
  /** Festive string of small lights between two points. */
  stringLights(a, c, { sag = 1, n = 9, colors = [C.lamp, C.candle], size = .13 } = {}) { const P = t => { const p = v3.lerp(a, c, t); p[1] -= sag * 4 * t * (1 - t); return p; }; this.detail(() => { this.tube('cloth', Array.from({ length: 13 }, (_, k) => P(k / 12)), .018, { color: C.charred, seg: 3, cap: false }); for (let k = 0; k < n; k++) { const p = P((k + .5) / n); this.blob('crystal', size, { detail: 1, color: colors[k % colors.length], glow: 1, pos: [p[0], p[1] - size, p[2]] }); } }); for (let k = 0; k < n; k += 3) this.light(P((k + .5) / n), { color: colors[k % colors.length], intensity: .9, radius: 6, halo: .3 }); }

  // ------------------------------------------------------------- cloth
  /** Hanging banner facing +Z, top centre at the origin, hangs down. tail: swallow, point, square. emblem: sun, moon, star, tower, none */
  banner(w = 1.2, h = 3.5, { color = C.bannerBlue, trim = C.bannerGold, tail = 'swallow', emblem = 'sun', pole = true, sway = .5 } = {}) {
    const nx = 6, ny = 10, end = u => tail === 'square' ? 1 : tail === 'point' ? 1 - .16 * Math.abs(u * 2 - 1) : 1 - .15 * (1 - Math.abs(u * 2 - 1));
    const sheet = (u0, u1, v0, v1, z, c, a = nx, b = ny) => { const g = G.patch((u, v) => { const U = lerp(u0, u1, u), V = lerp(v0, v1, v); return [(U - .5) * w, -V * h * end(U), z + Math.sin(U * 9 + V * 2) * .035 * V]; }, a, b, { du: (u1 - u0) * w, dv: (v1 - v0) * h }); for (let k = 0; k < g.n.length; k += 3) if (g.n[k + 2] < 0) { g.n[k] *= -1; g.n[k + 1] *= -1; g.n[k + 2] *= -1; } G.orient(g); g.s = g.uv.filter((_, k) => k % 2).map(() => 0); for (let k = 0; k < g.s.length; k++) g.s[k] = sway * clamp(-g.p[k * 3 + 1] / h) ** 1.3; this.add('cloth', g, { color: c }); };
    sheet(0, 1, 0, 1, 0, color); sheet(.0, .11, 0, 1, .012, trim, 1); sheet(.89, 1, 0, 1, .012, trim, 1); sheet(0, 1, .0, .035, .014, trim, nx, 1);
    if (emblem !== 'none') { const cy = -h * .4, R = w * .24, sw = sway * .4 ** 1.3, put = p => { const g = G.extrude(p, .03, { back: false }); g.s = new Array(g.p.length / 3).fill(sw); this.add('metal', g, { color: trim, pos: [0, cy, .03] }); }; const star = (n, a, c) => Array.from({ length: n * 2 }, (_, k) => { const q = k / (n * 2) * TAU, r = k % 2 ? c : a; return [Math.sin(q) * r, Math.cos(q) * r]; });
      if (emblem === 'sun') put(star(12, R, R * .62)); if (emblem === 'star') put(star(4, R * 1.2, R * .36)); if (emblem === 'moon') { const p = []; for (let k = 0; k <= 12; k++) { const a = .6 + k / 12 * 5.08; p.push([Math.cos(a) * R, Math.sin(a) * R]); } for (let k = 12; k >= 0; k--) { const a = .6 + k / 12 * 5.08; p.push([Math.cos(a) * R * .72 + R * .26, Math.sin(a) * R * .74]); } put(p); } if (emblem === 'tower') put([[-.5, -1], [.5, -1], [.42, .4], [.62, .5], [.62, 1], [.3, 1], [.3, .75], [.14, .75], [.14, 1], [-.14, 1], [-.14, .75], [-.3, .75], [-.3, 1], [-.62, 1], [-.62, .5], [-.42, .4]].map(q => [q[0] * R, q[1] * R])); }
    if (pole) this.detail(() => { this.box('timber', w * 1.25, .1, .1, { color: C.walnut, bevel: 0, pos: [0, -.02, 0] }); this.mirror(() => this.blob('metal', .09, { detail: 1, color: C.gold, pos: [w * .66, .03, 0] })); });
  }
  /** Pennant flying from a pole of height h (origin at the pole foot). */
  flag(h = 4, { w = 2.6, fh = 1.1, color = C.bannerRed, trim = C.gold, tail = true } = {}) { this.lathe('timber', [[.08, 0], [.05, h]], { color: C.walnut, seg: 6 }); this.at([0, h, 0], () => this.blob('metal', .13, { detail: 1, color: trim })); const g = G.patch((u, v) => [u * w, h - .15 - v * fh * (tail ? 1 - u * .82 : 1) - (tail ? u * fh * .41 : 0), Math.sin(u * 5) * .12 * u], 10, 3, { du: w, dv: fh }); g.s = []; for (let k = 0; k < g.p.length; k += 3) g.s.push(clamp(g.p[k] / w) * .9); this.add('cloth', g, { color }); }
  /** Striped canvas awning on a wall at z = 0: width w, reach out, falling by drop. */
  awning(w, out = 1.8, { drop = .7, colors = [C.bannerRed, C.bannerCream], n = Math.round(w / .5), posts = false, h = 2.6 } = {}) { for (let k = 0; k < n; k++) { const c = colors[k % colors.length], x0 = -w / 2 + k * w / n, x1 = x0 + w / n; this.patch('cloth', (u, v) => [lerp(x0, x1, u), -drop * (v + .22 * Math.sin(v * Math.PI)), v * out], 1, 4, { color: c, flip: true, du: w / n, dv: out }); const g = G.patch((u, v) => [lerp(x0, x1, u), -drop - v * (.32 * Math.sin(u * Math.PI) ** .5 + .06), out + .01], 4, 1, { du: w / n, dv: .3 }); g.s = Array.from({ length: g.p.length / 3 }, (_, q) => clamp((-drop - g.p[q * 3 + 1]) * .5)); this.add('cloth', g, { color: c }); } if (posts) this.mirror(() => this.box('timber', .12, h - drop, .12, { pos: [w / 2 - .1, -h, out - .05] })); }
  /** Hanging chain from a to c. */
  chain(a, c, { sag = 0, link = .3, r = .05, color = C.iron } = {}) { const L = v3.len(v3.sub(c, a)) + sag, n = Math.max(2, Math.round(L / link)), P = t => { const p = v3.lerp(a, c, t); p[1] -= sag * 4 * t * (1 - t); return p; }; for (let k = 0; k < n; k++) { const p = P(k / n), q = P((k + 1) / n), d = v3.sub(q, p), l = v3.len(d); this.at({ pos: v3.lerp(p, q, .5), rot: [Math.acos(clamp(d[1] / l, -1, 1)), Math.atan2(d[0], d[2]), 0] }, () => this.torus('metal', link * .36, r, { color, seg: 8, sides: 4, scale: [.62, 1.55, 1], rot: k % 2 ? Math.PI / 2 : 0 })); } }

  // ------------------------------------------------------------- plants and rock
  /** Cloud of leaf cards filling an ellipsoid. size = card size, n = count. */
  foliage(r, { n = 24, size, color = C.leaf, sway = .35, vary = .16, squash = [1, .8, 1], shell = .55, flat = 0 } = {}) {
    const R = this.r, s = size || r * 1.05, g = G.geo(); g.c = []; g.s = [];
    for (let k = 0; k < n; k++) {
      const y = 1 - 2 * (k + .5) / n, a = k * 2.39996 + R() * .7, q = Math.sqrt(1 - y * y), d = [Math.cos(a) * q, y, Math.sin(a) * q], rad = r * lerp(shell, 1, R()), p = [d[0] * rad * squash[0], d[1] * rad * squash[1], d[2] * rad * squash[2]];
      const z = v3.norm([d[0] + R.range(-.6, .6), d[1] * .7 + R.range(-.4, .6) + flat, d[2] + R.range(-.6, .6)]), x = v3.norm(v3.cross(Math.abs(z[1]) > .9 ? [1, 0, 0] : [0, 1, 0], z)), yy = v3.cross(z, x), ro = R() * TAU, c = Math.cos(ro), si = Math.sin(ro), hs = s * R.range(.7, 1.15) / 2;
      const U = [x[0] * c + yy[0] * si, x[1] * c + yy[1] * si, x[2] * c + yy[2] * si], W = [yy[0] * c - x[0] * si, yy[1] * c - x[1] * si, yy[2] * c - x[2] * si], lum = (1 + R.range(-vary, vary)) * lerp(.72, 1.12, d[1] * .5 + .5) * lerp(.8, 1.05, (rad / r - shell) / (1 - shell + 1e-6)), hue = R.range(-vary, vary) * .6, b = g.p.length / 3;
      for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const P = [p[0] + (U[0] * i + W[0] * j) * hs, p[1] + (U[1] * i + W[1] * j) * hs, p[2] + (U[2] * i + W[2] * j) * hs]; const nn = v3.norm([P[0] / squash[0] + d[0] * r * .4, P[1] / squash[1] + d[1] * r * .4 + r * .25, P[2] / squash[2] + d[2] * r * .4]); G.vert(g, P, nn, i * .5 + .5, j * .5 + .5); g.c.push(lum * (1 + hue), lum, lum * (1 - hue)); g.s.push(sway); } g.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    this.add('leaf', g, { color });
  }
  /** Tree of height h. kind: round, pine, blossom, cypress, birch, willow, autumn, spirit (glowing). */
  tree(kind = 'round', h = 7, o = {}) {
    const R = this.r, K = { round: [C.leaf, '#6f5646'], blossom: [C.blossom, '#5b4040'], pine: [C.deepLeaf, '#5a4335'], cypress: ['#3f6b3f', '#5a4335'], birch: [C.lime, '#c9c2b6'], willow: ['#8fb04c', '#5f4b3a'], autumn: [C.autumn, '#5b4036'], spirit: [C.spiritLeaf, '#7d7a92'] }[kind], color = o.color || K[0], bark = o.bark || K[1], lean = [R.range(-.1, .1) * h, R.range(-.1, .1) * h];
    if (kind === 'pine') { this.tube('bark', [[0, -.3, 0], [0, h * .9, 0]], t => h * .035 * (1 - t * .8), { color: bark, seg: 6 }); const n = o.tiers || 6; for (let k = 0; k < n; k++) { const t = k / n; this.at([0, h * (.2 + t * .74), 0], () => this.foliage(h * .27 * (1 - t * .8), { n: Math.round(11 - t * 5), size: h * .30 * (1 - t * .68), color, squash: [1, .32, 1], shell: .5, flat: .7, sway: .15 })); } return; }
    if (kind === 'cypress') { this.tube('bark', [[0, -.3, 0], [0, h * .3, 0]], h * .025, { color: bark, seg: 5 }); for (let k = 0; k < 5; k++) { const t = k / 4; this.at([0, h * (.18 + t * .68), 0], () => this.foliage(h * .12 * (1 - t * .55), { n: 9, size: h * .2 * (1 - t * .4), color, squash: [1, 1.7, 1], sway: .1 })); } return; }
    const top = [lean[0], h * .55, lean[1]], th = h * (kind === 'birch' ? .022 : .045);
    this.tube('bark', [[R.range(-.1, .1), -.4, 0], [lean[0] * .2, h * .2, lean[1] * .1], [lean[0] * .7, h * .4, lean[1] * .8], top], t => th * (1.35 - t * .85 + .9 * Math.max(0, .12 - t) * 6), { color: bark, seg: 8, smooth: 8 });
    const nb = o.blobs || (kind === 'birch' ? 5 : 6), rr = h * (kind === 'birch' ? .17 : .23);
    for (let k = 0; k < nb; k++) { const a = k / (nb - 1) * TAU + R() * .6, hub = k === 0, q = hub ? 0 : h * R.range(.19, .27), p = [top[0] + Math.cos(a) * q, hub ? h * .82 : h * R.range(.55, .74), top[2] + Math.sin(a) * q]; this.tube('bark', [v3.lerp([lean[0] * .5, h * .35, lean[1] * .5], top, R()), v3.lerp(top, p, .5), p], t => th * .5 * (1 - t * .7), { color: bark, seg: 5, smooth: 4, cap: false }); this.at(p, () => this.foliage(rr * R.range(.85, 1.15), { n: o.cards || 22, color, squash: [1, .78, 1], sway: .3 })); if (kind === 'willow') this.at([p[0], p[1] - h * .16, p[2]], () => this.foliage(rr * .8, { n: 9, color, squash: [1, 1.7, 1], sway: .8 })); }
    if (kind === 'spirit') this.light([0, h * .7, 0], { color, intensity: 3, radius: h * 1.6, halo: 2.4 });
  }
  bush(r = .8, o = {}) { this.at([0, r * .5, 0], () => this.foliage(r, { n: 16, squash: [1, .75, 1], color: C.leaf, sway: .15, ...o })); }
  /** Climbing leaves on a wall at z = 0, spreading over w × h from the bottom centre. */
  ivy(w = 2, h = 3, { color = C.ivy, density = 5, size = .75, flowers } = {}) { const R = this.r, n = Math.round(w * h * density), g = G.geo(); g.c = []; g.s = []; for (let k = 0; k < n; k++) { const v = R() ** 1.35, e = (1 - v * .55) * (.75 + .5 * noise3(v * 4, 2, 5, 3)), x = (R() + R() - 1) * w * .62 * e, y = v * h, z = R.range(.05, .22), s = size * R.range(.6, 1.1) / 2, a = R() * TAU, c = Math.cos(a) * s, d = Math.sin(a) * s, tl = R.range(-.12, .12), l = R.range(.75, 1.15), b = g.p.length / 3, f = flowers && R() < .22; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { G.vert(g, [x + i * c - j * d, y + i * d + j * c, z + (i + j) * tl * s * 2], v3.norm([i * .25, .45 + j * .2, 1]), i * .5 + .5, j * .5 + .5); g.c.push(...(f ? col(flowers).map((q, m) => q / Math.max(.05, col(color)[m]) * l) : [l, l, l * .95])); g.s.push(.12); } g.i.push(b, b + 1, b + 2, b, b + 2, b + 3); } this.add('leaf', g, { color }); }
  flowerBox(w = 1.4, color) { this.box('planks', w, .28, .34, { color: C.walnut, bevel: .03 }); const n = Math.round(w / .24), R = this.r; for (let k = 0; k < n; k++) this.at([(k + .5) / n * w - w / 2, .34, R.range(-.04, .08)], () => this.foliage(.2, { n: 3, size: .42, color: k % 2 ? C.leaf : color || R.pick([C.blossom, C.coral, C.goldLeaf, C.lilac]), sway: .1 })); }
  /** Boulder of radius r; moss 0..1 grows grass on its top. */
  boulder(r = 1, { moss = .3, color, squash = .75, detail = 2, seed = Math.floor(this.r() * 999) } = {}) { this.add('rock', G.blob(d => { const n = 1 + .38 * fbm3(d[0] * 1.6 + seed, d[1] * 1.6, d[2] * 1.6, 3) + .10 * Math.round(fbm3(d[0] * 3 + seed, d[1] * 4, d[2] * 3, 2) * 3); return [d[0] * r * n, d[1] * r * n * squash, d[2] * r * n]; }, detail, { flat: detail < 3 }), { moss, color }); }
  /** Floating island: flat top of radius r at y = 0, rocky root hanging depth below. Grass grows on level parts. Returns the SDF used. */
  island({ r = 12, depth = r * 1.3, seed = 1, cell = Math.max(.5, r / 26), color, moss = 1, top = .5, squash = 1, flat = .72, spikes = .35 } = {}) {
    const f = (x, y, z) => { const zz = z / squash, q = Math.hypot(x, zz), a = Math.atan2(zz, x), w = fbm3(x / r * 1.6 + seed, y / r * 1.1, zz / r * 1.6, 4, seed); const rim = r * (.92 + .16 * fbm3(Math.cos(a) * 1.3 + seed, 0, Math.sin(a) * 1.3, 3, seed)); const t = clamp(-y / depth), body = rim * (1 - t) ** .62 * (1 - .28 * smooth(0, .25, t)) * (1 + w * .42 * smooth(0, .15, t)); const strata = .035 * r * Math.sin(y / r * 26 + w * 5) * smooth(.02, .1, t); const sp = spikes * r * Math.max(0, fbm3(x / r * 3.2 + seed * 3, 4, zz / r * 3.2, 2, seed)) * smooth(.05, .5, t) * (1 - t); const side = (q - body - strata - sp) * .72; const lvl = y - top * fbm3(x / r * 2.4, 9, zz / r * 2.4, 3, seed + 5) * smooth(1, flat, q / rim) * smooth(flat * .35, flat, q / rim) + .16 * r * smooth(flat, 1.02, q / rim) ** 2 * .45; return Math.max(side, lvl, -y - depth); };
    const g = G.surfaceNets(f, [-r * 1.35, -depth * 1.02, -r * 1.35 * squash], [r * 1.35, r * .22, r * 1.35 * squash], cell); this.add('rock', g, { moss, color }); return f;
  }
  /** Cluster of n crystals up to height h. */
  crystals(h = 3, { n = 5, color = C.aether, glow = .8, spread = .5, light = true } = {}) { const R = this.r; for (let k = 0; k < n; k++) { const q = k ? R.range(.35, .75) : 1, a = R() * TAU, H = h * q, r = H * R.range(.11, .16), t = k ? R.range(.25, .6) : R.range(0, .1); this.at({ pos: k ? [Math.sin(a) * h * spread * .3, -.1 * h, Math.cos(a) * h * spread * .3] : [0, -.1 * h, 0], rot: [t, a, 0] }, () => this.lathe('crystal', [[r * .7, 0], [r, H * .62], [r * .62, H * .86], [0, H]], { sides: 6, color, glow })); } if (light) this.light([0, h * .5, 0], { color, intensity: 1.6 * Math.sqrt(h), radius: 4 + h * 2.6, halo: h * .5 }); }

  // ------------------------------------------------------------- props
  barrel(s = 1, { color = C.oak } = {}) { this.lathe('planks', [[0, 0], [.33 * s, 0], [.43 * s, .35 * s], [.43 * s, .65 * s], [.33 * s, s], [0, s]], { color, seg: 10, crease: 50 }); this.detail(() => { for (const y of [.14, .38, .62, .86]) this.lathe('metal', [[(.39 + .06 * Math.sin(y * Math.PI)) * s, -.035 * s], [(.405 + .06 * Math.sin(y * Math.PI)) * s, 0], [(.39 + .06 * Math.sin(y * Math.PI)) * s, .035 * s]], { color: C.iron, seg: 10, pos: [0, y * s, 0] }); }); }
  crate(s = 1, { color = C.honey } = {}) { this.box('planks', s * .92, s * .92, s * .92, { color, bevel: 0, pos: [0, .04 * s, 0] }); this.detail(() => { for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) this.box('timber', .1 * s, s, .1 * s, { color: C.oak, bevel: 0, pos: [x * .46 * s, 0, z * .46 * s] }); for (const y of [0, .9]) for (const q of [1, -1]) { this.box('timber', s, .1 * s, .1 * s, { color: C.oak, bevel: 0, pos: [0, y * s, q * .46 * s] }); this.box('timber', .1 * s, .1 * s, s, { color: C.oak, bevel: 0, pos: [q * .46 * s, y * s, 0] }); } }); }
  sack(s = .8, { color = C.sand } = {}) { this.lathe('cloth', [[0, 0], [.42 * s, .02], [.5 * s, .3 * s], [.4 * s, .7 * s], [.14 * s, .86 * s], [.2 * s, s], [0, .97 * s]], { color, seg: 9, crease: 80 }); }
  bench(w = 1.8, { color = C.oak } = {}) { this.box('planks', w, .09, .42, { color, pos: [0, .44, 0] }); this.mirror(() => this.box('timber', .1, .44, .36, { pos: [w * .4, 0, 0] })); }
  /** Swinging tavern-style sign on a bracket from a wall at z = 0. draw(b) may add an emblem, front face at z = 0. */
  sign(w = 1.1, h = .9, { color = C.walnut, draw } = {}) { this.detail(() => { this.box('metal', .06, .06, w + .5, { bevel: 0, pos: [0, .1, (w + .5) / 2] }); this.tube('metal', [[0, -.4, .04], [0, -.2, .4], [0, .1, w * .8]], .025, { smooth: 6, seg: 4 }); }); this.at({ pos: [0, -h - .08, w / 2 + .4], rot: Math.PI / 2 }, () => { this.box('planks', w, h, .1, { color, bevel: .03 }); this.box('metal', w + .1, .07, .13, { color: C.brass, bevel: 0, pos: [0, h - .04, 0] }); if (draw) for (const a of [0, Math.PI]) this.at({ pos: [0, h / 2, a ? -.06 : .06], rot: a }, () => draw(this)); }); }

  // ------------------------------------------------------------- effects
  /** Chimney smoke. */
  smoke(pos, { size = 1, color = '#cfc6cf', rate = 1 } = {}) { this.fx.push({ type: 'smoke', pos: xform(this.m, pos), size, color: col(color), rate }); }
  /** Drifting glowing motes inside a radius. */
  sparkle(pos, { n = 24, radius = 4, color = C.aether, size = .12, rise = .6 } = {}) { this.fx.push({ type: 'sparkle', pos: xform(this.m, pos), n, radius, color: col(color), size, rise }); }
  /** Flame. */
  fire(pos, { size = 1, color = C.hearth } = {}) { this.fx.push({ type: 'fire', pos: xform(this.m, pos), size, color: col(color) }); this.light(v3.add(pos, [0, size * .7, 0]), { color, intensity: 6 * size, radius: 12 * Math.sqrt(size), halo: size * 1.6, flicker: .4 }); }
  /** Falling water from a lip: pts = path of the lip centre downwards [[x,y,z],...], w = width. */
  waterfall(pts, w = 3, { mist = 1, speed = 1, color = '#bfe9f5' } = {}) { this.fx.push({ type: 'waterfall', pts: pts.map(p => xform(this.m, p)), w, mist, speed, color: col(color) }); }
  /** Flat water surface: outline [[x,z],...] at height y. */
  water(outline, y = 0, { color } = {}) { this.fx.push({ type: 'pool', pts: outline.map(p => xform(this.m, [p[0], y, p[1]])), color: color && col(color) }); }
  /** Soft vertical shaft of light. */
  beamOfLight(pos, { r = 1, h = 40, color = C.aether, strength = .5 } = {}) { this.fx.push({ type: 'beam', pos: xform(this.m, pos), r, h, color: col(color), strength }); }

  // ------------------------------------------------------------- output
  finish() {
    const out = { chunks: {}, lights: this.lights, fx: this.fx, parts: this.parts.map(p => ({ matrix: p.m, asset: p.b.finish(), update: p.update })) }; let tris = 0, verts = 0;
    for (const k in this.chunks) { const c = out.chunks[k] = this.chunks[k].done(); tris += c.index.length / 3; verts += c.position.length / 3; }
    out.parts.forEach(p => { tris += p.asset.stats.tris; verts += p.asset.stats.verts; }); out.stats = { tris: Math.round(tris), verts, lights: this.lights.length + out.parts.reduce((s, p) => s + p.asset.stats.lights, 0) }; return out;
  }
}
