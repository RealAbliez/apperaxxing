/** THE WALL. A kilometre of concrete with forty years of repairs. Built bay by bay in flat local frames: x along the arc (east +), y up, z out toward the city. */
import { GeoBuilder } from '../core/kit';
import { MAT, WALL } from '../core/canon';
import { clamp, fbm2, hash2, lerp, noise1, noise2, smoothstep } from '../core/rng';
import type { CityContext, ShotId, V3 } from '../core/types';
import { BLACK, CORAL, EMBER, LS, PAINTS, Rng, SODIUM, TUNG, beam, bx, fquad, hexT, lamp, lattice, mixT, mulT, need, soft, type T3 } from './util';
import { GATES, LETTERS, PLAN, PLUG, R, batter, tone, type Bay, type Buttress, type Section } from './wallplan';
import { stencil, textWidth } from './letters';

const H = WALL.height, CW = WALL.crestWidth;
/** run fn in the wall frame at arc length s: origin on the crest arc at y = 0 */
export function frame(b: GeoBuilder, s: number, fn: () => void) { const a = s / R; b.at([R * Math.sin(a), 0, WALL.cz - R * Math.cos(a)], fn, -a); }
const seq = (a: number, c: number, step: number) => { const n = Math.max(1, Math.round((c - a) / step)); return Array.from({ length: n + 1 }, (_, i) => lerp(a, c, i / n)); };
/** construction lifts: horizontal courses 5 to 15 m high, split at terraces */
function lifts(sec: Section): number[] { const r = new Rng(sec.seed), o = [0], big = sec.s0 / R > 0.42 ? 2 : 1; const T = [...sec.terraces.map(t => t.y), 965]; for (const t of T) { let y = o[o.length - 1]; while (y < t - 17) { y += 5 * r.int(1, 3) * big; if (y < t - 4) o.push(y); } if (t - y > 0.1) o.push(t); } return o; }

interface Hole { x0: number; x1: number; y0: number; ys: number; crown: number; depth: number }
/** one horizontal strip of wall with its own vertices, so each lift can change colour at its joint while stains run through */
function strip(b: GeoBuilder, X: number[], yb: (i: number) => number, yt: (i: number) => number, zf: (y: number) => number, s: number, pour: number, dark = 1) {
  let p = -1, q = -1; const u0 = s; for (let i = 0; i < X.length; i++) {
    const y0 = yb(i), y1 = Math.max(y0 + 0.01, yt(i)), z0 = zf(y0 + 0.01), z1 = zf(y1 - 0.01), n: V3 = [0, clamp((z0 - z1) / (y1 - y0), -0.5, 0.5), 1];
    b.s.tint = mulT(tone(s + X[i], y0 + 0.2, pour, dark === 1), dark); const a = b.vert([X[i], y0, z0], n, u0 + X[i], y0); b.s.tint = mulT(tone(s + X[i], y1 - 0.2, pour, dark === 1), dark); const c = b.vert([X[i], y1, z1], n, u0 + X[i], y1);
    if (i) { b.tri(p, a, c); b.tri(p, c, q); } p = a; q = c;
  }
}
function face(b: GeoBuilder, bay: Bay, sec: Section, holes: Hole[]) {
  const s = (bay.s0 + bay.s1) / 2, hw = (bay.s1 - bay.s0) / 2 + 0.6, rows = lifts(sec), zf = (y: number) => { let z = batter(y); for (const t of sec.terraces) if (y < t.y) z += t.d; return z; };
  b.set({ mat: MAT.stainedConcrete, grime: 0.5, ao: 1 }); const spans: { x0: number; x1: number; h?: Hole }[] = []; let x = -hw; for (const h of holes) { spans.push({ x0: x, x1: h.x0 }, { x0: h.x0, x1: h.x1, h }); x = h.x1; } spans.push({ x0: x, x1: hw });
  for (const sp of spans) {
    const X = seq(sp.x0, sp.x1, (sp.h ? 7 : 8.5) * (s / R > 0.42 ? 1.5 : 1)), h = sp.h;
    for (let k = 0; k + 1 < rows.length; k++) {
      let y0 = rows[k], y1 = rows[k + 1]; const pour = (hash2(k + bay.seed, 5) - 0.5) * 0.17; b.s.grime = 0.12 + 0.3 * hash2(k, bay.seed); b.s.mat = MAT.stainedConcrete;
      if (h) { if (y1 <= h.y0 + 0.1) { /* below the sill */ } else if (y0 < h.crown) { if (y0 < h.y0) strip(b, X, () => y0, () => h.y0, zf, s, pour); if (y1 > h.crown) { const f = (i: number) => archY(h, X[i]); strip(b, X, f, () => y1, zf, s, pour); } continue; } }
      strip(b, X, () => y0, () => y1, zf, s, pour);
    }
    if (h) { // the back of the recess, its cheeks and its soffit
      b.s.ao = 0.8; const zb = (y: number) => zf(y) - h.depth, B = seq(h.x0, h.x1, 9), ys = seq(h.y0, h.crown + 2, 14); for (let k = 0; k + 1 < ys.length; k++) strip(b, B, () => ys[k], () => ys[k + 1], zb, s + 300, (hash2(k, bay.seed + 3) - 0.5) * 0.2, 0.46);
      const sd = (x: number, e: number, y0: number, y1: number) => { b.s.tint = mulT(tone(s + x, y0, 0), e > 0 ? 0.4 : 1.25); const p: V3[] = [[x, y0, zf(y0 + .1) - h.depth], [x, y0, zf(y0 + .1)], [x, y1, zf(y1 - .1)], [x, y1, zf(y1 - .1) - h.depth]]; e < 0 ? b.quad(p[0], p[1], p[2], p[3]) : b.quad(p[1], p[0], p[3], p[2]); };
      const cy = seq(h.y0, h.ys, 22); for (let k = 0; k + 1 < cy.length; k++) { sd(h.x0, 1, cy[k], cy[k + 1]); sd(h.x1, -1, cy[k], cy[k + 1]); }
      for (let i = 0; i + 1 < X.length; i++) { const a = archY(h, X[i]), c = archY(h, X[i + 1]); b.s.tint = mulT(tone(s + X[i], a, 0), 0.75); b.quad([X[i], a, zf(a) - h.depth], [X[i + 1], c, zf(c) - h.depth], [X[i + 1], c, zf(c)], [X[i], a, zf(a)]); }
      b.s.tint = mulT(tone(s, h.y0, 0), 1.05); if (h.y0 > 1) b.quad([h.x0, h.y0, zf(h.y0 + .1)], [h.x1, h.y0, zf(h.y0 + .1)], [h.x1, h.y0, zf(h.y0 + .1) - h.depth], [h.x0, h.y0, zf(h.y0 + .1) - h.depth]); b.s.ao = 1;
    }
  }
  return { s, hw, zf, rows };
}
const archY = (h: Hole, x: number) => { const c = (h.x0 + h.x1) / 2, w = (h.x1 - h.x0) / 2, u = clamp(1 - ((x - c) / w) ** 2); return h.ys + (h.crown - h.ys) * Math.sqrt(u); };

/** a mended hut on struts. ~40 to 70 triangles */
export function hut(b: GeoBuilder, r: Rng, w: number, h: number, d: number, glow = 1) {
  const wall = r.pick([MAT.corrugated, MAT.paintedMetal, MAT.wood, MAT.plaster, MAT.rustMetal]), t = mulT(hexT(r.pick(PAINTS)), r.range(0.55, 1)); b.set({ mat: wall, tint: t, grime: r.range(0.4, 0.9) }); b.box([0, h / 2, d / 2 - 0.4], [w, h, d], { omit: 'z' });
  b.set({ mat: r.pick([MAT.corrugated, MAT.tarp, MAT.rustMetal]), tint: mulT(hexT(r.pick(PAINTS)), 0.8), grime: 0.7 }); const s = r.range(0.2, 0.9), o = 0.6; b.quad([-w / 2 - o, h, d + o * 0.6], [w / 2 + o, h + r.range(-.2, .2), d + o * 0.6], [w / 2 + o, h + s + 0.4, -1], [-w / 2 - o, h + s + 0.4, -1]); b.quad([-w / 2 - o, h - .25, d + o * .6], [w / 2 + o, h - .25, d + o * .6], [w / 2 + o, h, d + o * .6], [-w / 2 - o, h, d + o * .6]);
  b.set({ mat: MAT.wood, tint: '#5a4a3a' }); for (const e of [-1, 1]) beam(b, [e * w * 0.36, 0, d * 0.8], [e * w * 0.36, -d * 0.9, -0.5], 0.3);
  const n = w > 4.6 ? 2 : 1; for (let i = 0; i < n; i++) { const ww = r.range(0.9, 1.7), x = (n > 1 ? (i - 0.5) * w * 0.5 : r.range(-.2, .2) * w) - ww / 2; b.window([x, h * 0.36, d - 0.36], [1, 0, 0], [0, 1, 0], ww, h * 0.4, { lit: r.chance(0.62) ? r.range(0.45, 1) * glow : 0.02, depth: 3, style: r.int(0, 8), tint: r.chance(0.8) ? '#ffd2a0' : '#ffe6c8' }); }
  if (r.chance(0.3)) { b.set({ mat: MAT.wood, tint: '#6b5a48' }); b.box([0, -0.1, d + 0.5], [w * 0.9, 0.2, 1.6]); b.box([0, 0.9, d + 1.3], [w * 0.9, 0.1, 0.1]); }
  if (r.chance(0.16)) b.with({ cls: 'cloth', mat: MAT.fabric, tint: mulT(hexT(r.pick(PAINTS)), 1.1), aux: [r.next() * 6, 0.1, r.next(), 1] }, () => { b.quad([-w * .4, h * .25, d + 1], [w * .1, h * .25, d + 1], [w * .1, h * .7, d + 1], [-w * .4, h * .7, d + 1]); });
}
/** a hanging village: rows that drift, thicker in the middle, joined by catwalks, ladders and a few brighter lamps */
function village(b: GeoBuilder, r: Rng, cx0: number, y0: number, w: number, h: number, zf: (x: number, y: number) => number, lights: Lit[]) {
  let n = 0, y = y0; const k = r.next() * 99; while (y < y0 + h) {
    const v = (y - y0) / h, half = w / 2 * lerp(0.35, 1, v ** 0.7) * r.range(0.4, 1.15), c = cx0 + (noise1(y / 15, k) - 0.5) * w * 0.75; let x = c - half; const row = r.range(3.1, 4.6);
    while (x < c + half) { const hw = r.range(3, 7.5); if (r.chance(0.8) && noise2((x + k * 9) / 13, y / 7, 5) > 0.36) { const yy = y + r.range(-0.9, 0.9), hh = r.range(2.5, 3.6) * (r.chance(0.12) ? 1.8 : 1), X = x + hw / 2; b.at([X, yy, zf(X, yy) + r.range(-0.3, 0.8)], () => hut(b, r, hw, hh, r.range(2.4, 5)), r.range(-0.09, 0.09)); n++; } x += hw + r.range(0.1, 2.4) * (r.chance(0.2) ? 4 : 1); }
    if (r.chance(0.55)) { b.set({ mat: MAT.wood, tint: '#57493b', grime: 0.8 }); const yy = y - 0.3; b.quad([c - half, yy, zf(c - half, yy) + 5.6], [c + half * .8, yy, zf(c + half * .8, yy) + 5.6], [c + half * .8, yy, zf(c + half * .8, yy)], [c - half, yy, zf(c - half, yy)]); b.quad([c - half, yy - .4, zf(c - half, yy) + 5.6], [c + half * .8, yy - .4, zf(c + half * .8, yy) + 5.6], [c + half * .8, yy, zf(c + half * .8, yy) + 5.6], [c - half, yy, zf(c - half, yy) + 5.6]); }
    if (r.chance(0.6)) { const X = c + r.range(-1, 1) * half; b.set({ mat: MAT.bareSteel, tint: '#777' }); beam(b, [X, y, zf(X, y) + 3], [X + r.range(-3, 3), y + row * r.range(1, 2.6), zf(X, y + row) + 3], 0.5, 0.2); }
    if (r.chance(0.4)) { const X = c + r.range(-1, 1) * half; lamp(b, [X, y + 2, zf(X, y) + 6.4], 0.7, r.chance(0.7) ? SODIUM : TUNG, 14); } y += row;
  }
  lights.push({ x: cx0, y: y0 + h * 0.45, z: zf(cx0, y0 + h * 0.45) + 20, p: 160 + n * 9, r: 7, c: LS.sodium });
  return n;
}
interface Lit { x: number; y: number; z: number; p: number; r: number; c: [number, number, number]; name?: string; /** floodlight: local aim, half angle in degrees */ aim?: V3; half?: number; fill?: boolean }
/** a floodlight washing up the concrete, with its lamp head */
function flood(b: GeoBuilder, L: Lit[], x: number, y: number, z: number, p: number, half: number, c: [number, number, number], lean = 0.16, side = 0, arm = 30) { // it stands off on an outrigger, so the wash is wide and has no hot spot
  const Z = z + arm; L.push({ x, y, z: Z, p: p * 0.5, r: 2.4, c, aim: [side, 1, -lean - arm * 0.007], half: half + arm * 0.45 }); b.set({ mat: MAT.paintedMetal, tint: '#3c4042' }); b.box([x, y - 1.4, Z], [5, 2.4, 3]); beam(b, [x, y - 1.6, z - 6], [x, y - 1.6, Z], 1.2); beam(b, [x, y - 12, z - 6], [x, y - 2.2, lerp(z, Z, 0.7)], 0.9); lamp(b, [x, y + 0.2, Z], 1.7, c === LS.tungsten ? TUNG : SODIUM, 26); }

function buttress(b: GeoBuilder, B: Buttress, r: Rng, lights: Lit[]) {
  const secL = PLAN.sections[B.sec], secR = secL, rows: number[] = [0]; while (rows[rows.length - 1] < B.top - 14) rows.push(rows[rows.length - 1] + 5 * r.int(1, 3)); rows.push(B.top);
  // a few large breaks, straight concrete between them: a corner spalled to the bars, a length of rib gone altogether, a pour patched in another grey
  const rk = new Rng(B.seed + 5), big = B.kind === 'major', at = (lo: number, hi: number, a: number, c: number) => { const y0 = rk.range(lo, hi) * B.top; return { y0, y1: Math.min(B.top - 6, y0 + rk.range(a, c)) }; };
  const H = B.hurt, spalls = H ? (H.kind === 'spall' ? [{ y0: H.y0, y1: H.y1, e: 0, d: Math.min(17, B.w * 0.42) }] : []) : Array.from({ length: rk.chance(big ? 0.6 : 0.3) ? 1 : 0 }, () => ({ ...at(0.14, 0.84, 26, 72), e: rk.chance(0.75) ? 0 : 1, d: Math.min(rk.range(6, 14), B.w * 0.3) })), gap = H ? (H.kind === 'gap' ? H : null) : big && rk.chance(0.2) ? at(0.4, 0.8, 26, 46) : null, pours = Array.from({ length: rk.int(1, big ? 3 : 2) }, () => ({ ...at(0.08, 0.88, 34, 110), k: rk.chance(0.5) ? rk.range(1.22, 1.5) : rk.range(0.5, 0.7) }));
  { const add: number[] = []; for (const v of [...spalls, ...(gap ? [gap] : []), ...pours]) for (const y of [v.y0, v.y1]) add.push(y - 0.7, y + 0.7); const keep = rows.filter((y, i) => i === 0 || i === rows.length - 1 || !add.some(q => Math.abs(q - y) < 2.4)); rows.length = 0; rows.push(...[...keep, ...add.filter(q => q > 4 && q < B.top - 4)].sort((p, q) => p - q)); }
  const inG = (y: number) => gap !== null && y > gap.y0 && y < gap.y1, chip = (y: number, e: number) => { let k = 0; for (const v of spalls) if (v.e === e && y > v.y0 && y < v.y1) k = v.d * (0.72 + 0.28 * (y - v.y0) / (v.y1 - v.y0)); return k; }, /** rust water runs down for hundreds of metres from every break */ wept = (y: number) => { let k = 1; for (const v of [...spalls, ...(gap ? [gap] : [])]) if (y < v.y0) k *= lerp(0.34, 1, smoothstep(0, 330, v.y0 - y)); return k; }, poured = (y: number) => { let k = 1; for (const v of pours) if (y > v.y0 && y < v.y1) k = v.k; return k; };
  // depth in front of the canon face: leaning flights separated by setbacks
  const st: { y0: number; y1: number; d0: number; d1: number; w: number }[] = []; const n = B.kind === 'major' ? r.int(3, 4) : B.kind === 'rib' ? r.int(2, 3) : 1; let y = 0, d = B.d + 22, w = B.w;
  for (let i = 0; i < n; i++) { const tgt = B.top * ((i + 1) / n + r.range(-0.07, 0.07)), y1 = i === n - 1 ? B.top : rows.filter(q => q > y + 40).reduce((a, q) => Math.abs(q - tgt) < Math.abs(a - tgt) ? q : a, 1e9), d1 = i === n - 1 ? (B.kind === 'major' ? (B.slim ? 14 : 24) : B.kind === 'shaft' ? B.d + 18 : Math.max(16, d * 0.62)) : d * (B.slim ? 0.5 : r.range(0.66, 0.82)); st.push({ y0: y, y1, d0: d, d1, w }); y = y1; d = d1 - r.range(5, 12) * (B.kind === 'major' ? 1 : 0.5); w *= r.range(0.84, 0.94); if (d < 16) d = 16; }
  const s = B.s, Z = (q: typeof st[0], yy: number) => batter(yy) + lerp(q.d0, q.d1, (yy - q.y0) / (q.y1 - q.y0));
  b.set({ mat: MAT.stainedConcrete, ao: 1 });
  /** what eighty years of leaks do to a rib: long black runs, a stretch or two that never dries, the shadow of the crest on its head, slime on its foot */
  const mx = (q: number) => Math.max(...PLAN.secAt(q).tone), bal = clamp(((mx(s - 30) + mx(s + 30)) / 2 / mx(s + 700)) ** 1.9, 0.3, 1.1) * (s > 700 ? 0.8 : 1.2); // never paler than the wall it stands on
  const sd = B.seed % 997, weather = (u: number, y: number) => bal * poured(y) * wept(y) * (1 - 0.7 * smoothstep(0.46, 0.66, noise2(u / 15 + sd, y / 620 + sd))) * (1 - 0.5 * smoothstep(0.6, 0.68, noise2(u / 4.6 + sd * 3, y / 900))) * lerp(0.3, 1.12, smoothstep(0.3, 0.66, noise1(y / 290 + sd * 0.37, sd))) * (1 - 0.6 * smoothstep(820, 985, y)) * (1 - 0.4 * smoothstep(330, 70, y));
  for (const q of st) {
    const h = q.w / 2, c = q.w * 0.14, rs = rows.filter(v => v > q.y0 + 1 && v < q.y1 - 1); rs.unshift(q.y0); rs.push(q.y1);
    for (let k = 0; k + 1 < rs.length; k++) {
      const y0 = rs[k], y1 = rs[k + 1], z0 = Z(q, y0), z1 = Z(q, y1), pour = (hash2(k, B.seed) - 0.5) * 0.1, ym = (y0 + y1) / 2; b.s.grime = 0.3 + 0.5 * hash2(k, B.seed + 1);
      const O = (y: number, zz: number): [number, number][] => { const a = chip(y, 0), e = chip(y, 1), z = inG(y) ? zz * 0.38 : zz; return [[-h, 8], [-h, z - c - a], [-h + c * 0.8 + a, z], [h - c * 0.8 - e, z], [h, z - c - e], [h, 8]]; }, A = O(y0, z0), C = O(y1, z1);
      for (let e = 0; e < 5; e++) { const side = e === 0 || e === 4, deep = Math.abs(A[e][1] - A[e + 1][1]), m = e === 0 ? Math.max(1, Math.round(deep / 15)) : e === 4 ? Math.max(1, Math.round(deep / 40)) : e === 2 && q.w > 20 ? Math.round(q.w / 11) : 1;
        const raw = (e === 1 && chip(ym, 0) > 0) || (e === 3 && chip(ym, 1) > 0) || inG(ym); for (let i = 0; i < m; i++) { const f = (P: [number, number][], y: number, t: number): V3 => [lerp(P[e][0], P[e + 1][0], t), y, lerp(P[e][1], P[e + 1][1], t)], P = [f(A, y0, i / m), f(A, y0, (i + 1) / m), f(C, y1, (i + 1) / m), f(C, y1, i / m)]; const nn = crossN(P[0], P[1], P[3]);
          const id = P.map(v => { b.s.tint = mulT(tone(s + v[0] + (side ? v[2] * 0.7 * Math.sign(v[0]) : 0) + 700, v[1], pour), weather(v[0] + v[2], v[1]) * (nn[0] < -0.3 ? 1.12 : nn[0] > 0.3 ? 0.4 : 0.84)); if (raw) b.s.tint = mulT([b.s.tint[0], b.s.tint[1] * 0.86, b.s.tint[2] * 0.74], 0.5); return b.vert(v, nn, v[0] + v[2] * (side ? 1 : 0) + s, v[1], e === 1 || e === 3 ? 0.5 : 0); }); b.tri(id[0], id[1], id[2]); b.tri(id[0], id[2], id[3]); } }
    }
    // the bars the concrete left behind
    b.set({ mat: MAT.rustMetal, tint: '#6b3d28', grime: 0.7 }); for (const v of spalls) if ((v.y0 + v.y1) / 2 > q.y0 && (v.y0 + v.y1) / 2 < q.y1) { const e = v.e ? 1 : -1, P = (t: number, y: number): V3 => [e * (h - (c * 0.8 + v.d) * t), y, Z(q, y) - (c + v.d) * (1 - t) + 1.4]; for (const t of [0.15, 0.4, 0.65, 0.9]) if (!r.chance(0.18)) beam(b, P(t, v.y0 - 1), P(t, v.y1 + 1), 1.1); for (let y = v.y0 + 7; y < v.y1; y += 11) beam(b, P(0.1, y), P(0.92, y), 0.7); }
    if (gap && (gap.y0 + gap.y1) / 2 > q.y0 && (gap.y0 + gap.y1) / 2 < q.y1) { const zf = Z(q, (gap.y0 + gap.y1) / 2); const bar = (x: number, z: number) => { const bx1 = r.gauss(0, 2.4), bz = r.range(-1, 5), my = lerp(gap.y0, gap.y1, r.range(0.35, 0.65)); beam(b, [x, gap.y0 - 2, z], [x + bx1, my, z + bz], 1.25); if (!r.chance(0.3)) beam(b, [x + bx1, my, z + bz], [x, gap.y1 + 2, z], 1.25); }; for (let i = 0; i < 7; i++) bar(lerp(-0.82, 0.82, i / 6) * h, zf * 0.95 - c * 0.5); for (let i = 1; i < 5; i++) bar(-h * 0.92, zf * lerp(0.5, 0.92, i / 5)); }
    b.set({ mat: MAT.stainedConcrete, ao: 1 });
    const zt = Z(q, q.y1); b.s.tint = mulT(tone(s, q.y1 - 3, 0.1), 1.1); b.quad([-h, q.y1, zt], [h, q.y1, zt], [h, q.y1, 0], [-h, q.y1, 0]); // setback
    if (q !== st[st.length - 1]) { b.s.tint = tone(s, q.y1, 0.12); b.box([0, q.y1 + 0.6, zt + 0.2], [q.w + 2.4, 3.2, 2.2]); if (B.kind === 'major' && r.chance(0.75)) { const n = r.chance(0.25) ? 1 : 0; for (let i = 0; i < n; i++) lamp(b, [r.range(-h, h), q.y1 + 4, zt - 1], 1.1, SODIUM, 16); if (r.chance(0.55)) { b.set({ mat: MAT.concrete }); hutBlock(b, r, 0, q.y1, zt - 7, q.w * 0.5); } } }
    if (B.kind === 'major') { // rebates and a service slit up the front
      b.set({ mat: MAT.stainedConcrete, grime: 0.8, tint: '#34383a' }); const x = -h * 0.35, m = Math.round((q.y1 - q.y0) / 34); for (let i = 0; i < m; i++) { if (noise1((q.y0 + i * 34) / 90, B.seed) < 0.6 || inG(q.y0 + (i + 0.5) * 34)) continue; const ya = lerp(q.y0, q.y1, (i + 0.25) / m), yb = lerp(q.y0, q.y1, (i + 0.7) / m); fquad(b, [x, ya, Z(q, ya) + 0.25], [x + 5, ya, Z(q, ya) + 0.25], [x + 5, yb, Z(q, yb) + 0.25], [x, yb, Z(q, yb) + 0.25], { style: 5, bay: 2.5, floor: 5, lit: 0.12 }); } b.set({ mat: MAT.stainedConcrete });
    }
  }
  const zTop = Z(st[st.length - 1], B.top);
  if (B.broken) { // where it snapped: teeth of concrete, bars bent over, a slab that has not fallen yet
    for (let i = 0; i < 9; i++) { const w = B.w / 6, x = lerp(-0.42, 0.42, i / 8) * B.w; b.set({ mat: MAT.stainedConcrete, tint: mulT(tone(s + x + 700, B.top - 8, 0), r.range(0.3, 0.75)), grime: 0.8 }); b.at([x, B.top - 2, zTop * r.range(0.3, 0.8)], () => b.box([0, 0, 0], [w, r.range(8, 44), zTop * r.range(0.25, 0.6)]), 0, 0, r.range(-0.16, 0.16)); }
    b.set({ mat: MAT.rustMetal, tint: '#5a4034' }); for (let i = 0; i < 8; i++) { const x = r.range(-0.5, 0.5) * B.w, z = zTop * r.range(0.4, 1); beam(b, [x, B.top, z], [x + r.range(-9, 9), B.top + r.range(12, 34), z + r.range(2, 12)], 0.8); } return; }
  if (B.kind === 'major') head(b, r, s, B.w * 0.9, zTop, lights, B.seed, gateSide(B.s));
  else if (B.top < 900) { b.set({ mat: MAT.concrete, tint: tone(s, B.top - 5, 0.1) }); bx(b, 0, B.top, zTop * 0.55, B.w * 0.8, r.range(8, 16), zTop * 0.6); lamp(b, [0, B.top + 3, zTop], 1.1, SODIUM, 14); }
}
const crossN = (a: V3, c: V3, d: V3): V3 => { const u = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(n[0], n[1], n[2]) || 1; return [n[0] / l, n[1] / l, n[2] / l]; };
/** pump house / valve house: a stepped block with a lit strip */
function hutBlock(b: GeoBuilder, r: Rng, x: number, y: number, z: number, w: number) {
  const h = r.range(7, 15), d = r.range(8, 13); b.s.tint = mulT(b.s.tint as T3, 1.05); bx(b, x, y, z, w, h, d); bx(b, x + w * r.range(-.2, .2), y + h, z, w * 0.55, h * 0.45, d * 0.7); fquad(b, [x - w / 2 + 0.6, y + h * .3, z + d / 2 + .08], [x + w / 2 - .6, y + h * .3, z + d / 2 + .08], [x + w / 2 - .6, y + h * .8, z + d / 2 + .08], [x - w / 2 + .6, y + h * .8, z + d / 2 + .08], { style: 5, bay: 3, floor: h * 0.5, lit: 0.5 });
}
/** what stands on a major buttress above the crest: silhouettes against the ocean */
/** 1 = the hoist house stands on this buttress, 2 = the counterweight tower on the far side of the same gate */
const gateSide = (s: number) => { for (const g of GATES) { const d = s - g.a * R, h = g.w / 2 + 56; if (Math.abs(d + h) < 3) return 1; if (Math.abs(d - h) < 3) return 2; } return 0; };
function head(b: GeoBuilder, r: Rng, s: number, w: number, z: number, lights: Lit[], seed: number, gate = 0) {
  const k = seed % 4, t = tone(s, 940, 0.12), dark = mulT(t, 0.8), zc = z - 30; b.set({ mat: MAT.stainedConcrete, tint: t, grime: 0.5 });
  bx(b, 0, 985, z / 2 - 14, w + 12, 24, z + 40); bx(b, 0, 1009, zc, w * 0.92, 14, 52); let top = 1023;
  if (gate > 0) { // a hoist house over a gate or an old lift shaft: two slab towers of different height, a machine hall hung between them, bracing where the second tower has moved
    const e = seed % 2 ? 1 : -1, h1 = r.range(74, 128) * (gate === 2 ? 0.55 : 1), h2 = h1 * (gate === 2 ? r.range(0.9, 1.25) : r.range(0.45, 0.7)), W = w * 0.2; bx(b, e * w * 0.33, 1023, zc, W, h1, 34); bx(b, -e * w * 0.35, 1023, zc, W * 1.15, h2, 30); b.s.tint = dark; bx(b, e * w * 0.33, 1023 + h1, zc, W * 1.35, 7, 40); bx(b, -e * w * 0.35, 1023 + h2, zc + 2, W * 1.5, 5, 38); bx(b, -e * w * 0.02, 1023 + h2 * 0.52, zc, w * 0.74, h2 * 0.34, 24); bx(b, -e * w * 0.1, 1023 + h2 * 0.86, zc - 3, w * 0.3, 7, 14); for (let i = 1; i < 6; i++) bx(b, e * w * 0.33, 1023 + h1 * i / 6, zc, W + 1.6, 1.6, 35.6);
    fquad(b, [-w * 0.32, 1023 + h2 * 0.58, zc + 12.3], [w * 0.28, 1023 + h2 * 0.58, zc + 12.3], [w * 0.28, 1023 + h2 * 0.78, zc + 12.3], [-w * 0.32, 1023 + h2 * 0.78, zc + 12.3], { style: 5, bay: 5, floor: 6, lit: 0.6 }); b.set({ mat: MAT.rustMetal, tint: '#6a5a4c' }); for (let i = 0; i < 3; i++) beam(b, [(i - 1) * w * 0.13, 1023, zc + 6], [(i - 1) * w * 0.13, 1023 + h2 * 0.52, zc + 6], 2.4); beam(b, [-w * 0.24, 1023, zc + 8], [w * 0.22, 1023 + h2 * 0.5, zc + 8], 1.6); beam(b, [w * 0.24, 1023, zc + 8], [-w * 0.22, 1023 + h2 * 0.5, zc + 8], 1.6); b.set({ mat: MAT.stainedConcrete, tint: t }); top = 1030 + h1; }
  else if (k === 0) { bx(b, -w * 0.12, 1023, zc, w * 0.56, 34, 34); b.s.tint = dark; bx(b, -w * 0.12, 1057, zc, w * 0.7, 9, 42); bx(b, w * 0.3, 1023, zc, w * 0.2, 22, 22); top = 1066; }
  else if (k === 1) { b.cyl([0, 1023, zc], [0, 1062, zc], w * 0.3, w * 0.26, 12); b.s.tint = dark; b.cyl([0, 1062, zc], [0, 1071, zc], w * 0.4, w * 0.4, 12); bx(b, -w * 0.32, 1023, zc + 6, w * 0.18, 30, 14); top = 1071; }
  else if (k === 2) { for (const e of [-1, 1]) bx(b, e * w * 0.3, 1023, zc, w * 0.22, 46, 26); b.s.tint = dark; bx(b, 0, 1056, zc, w * 0.9, 10, 20); top = 1069; }
  else { bx(b, 0, 1023, zc - 4, w * 0.74, 20, 36); bx(b, w * 0.1, 1043, zc - 6, w * 0.45, 16, 26); top = 1059; }
  fquad(b, [-w * 0.34, 1011, zc + 26.2], [w * 0.34, 1011, zc + 26.2], [w * 0.34, 1021, zc + 26.2], [-w * 0.34, 1021, zc + 26.2], { style: 5, bay: 4, floor: 5, lit: 0.45 });
  b.set({ mat: MAT.bareSteel, tint: '#6a6f72' }); const mx = gate > 0 ? (seed % 2 ? 1 : -1) * w * 0.33 : r.range(-.2, .2) * w; lattice(b, [mx, top, zc], [mx, top + r.range(22, 46), zc], 3.4, 5, 0.6, 0.25); if (hash2(seed, 9) < 0.42) { lamp(b, [mx, top + 47, zc], 2.4, CORAL, 26, 0.31); lights.push({ x: mx, y: top + 47, z: zc, p: 500, r: 2, c: LS.coral }); }
  if (r.chance(0.6)) lights.push({ x: 0, y: 1012, z: z + 22, p: 900, r: 4, c: LS.sodium }), lamp(b, [0, 1007, z + 8], 1.8, SODIUM, 22);
}
/** cantilever crane, standing on the crest road */
function crane(b: GeoBuilder, r: Rng, x: number, z: number, h: number, jib: number, yaw: number) {
  const t = r.pick(['#7a4a2a', '#8E2F22', '#8a8264', '#5c6466']); b.at([x, 1000, z], () => { b.set({ mat: MAT.paintedMetal, tint: t, grime: 0.7 }); for (const e of [-1, 1]) for (const f of [-1, 1]) beam(b, [e * 7, 0, f * 7], [e * 2.6, h * 0.42, f * 2.6], 1.3); beam(b, [-7, 0.8, 7], [7, 0.8, 7], 1.4); beam(b, [-7, 0.8, -7], [7, 0.8, -7], 1.4); lattice(b, [0, h * 0.42, 0], [0, h, 0], 5, 5, 0.8);
    b.at([0, h, 0], () => { lattice(b, [-jib * 0.36, 2.5, 0], [jib, 2.5, 0], 4.6, 13, 0.75, 1); beam(b, [0, 5, 0], [0, 17, 0], 1.6); beam(b, [0, 16, 0], [jib * 0.72, 5, 0], 0.55); beam(b, [0, 16, 0], [-jib * 0.33, 5, 0], 0.55); b.s.tint = [0.36, 0.37, 0.37]; b.box([-jib * 0.31, 0, 0], [9, 7, 6]); b.box([5, -1.5, 3.4], [4, 4, 3]); const q = jib * r.range(0.45, 0.85); beam(b, [q, 0, 0], [q, -h * r.range(0.4, 0.8), 0], 0.35); lamp(b, [jib, 5, 0], 1.5, CORAL, 14, 0.21); }, yaw); });
}
function crest(b: GeoBuilder, bay: Bay, r: Rng) {
  const s = (bay.s0 + bay.s1) / 2, hw = (bay.s1 - bay.s0) / 2 + 0.6, X = seq(-hw, hw, 14), up = 14; b.set({ mat: MAT.stainedConcrete, grime: 0.6 });
  const stripQ = (y0: number, z0: number, y1: number, z1: number, n: V3, k: number) => { let p = -1, q = -1; for (const x of X) { b.s.tint = mulT(tone(s + x, Math.min(y0, 968), 0), k); const a = b.vert([x, y0, z0], n, x, y0 - z0); b.s.tint = mulT(tone(s + x, Math.min(y1, 971), 0), k); const c = b.vert([x, y1, z1], n, x, y1 - z1); if (p >= 0) { b.tri(p, a, c); b.tri(p, c, q); } p = a; q = c; } };
  stripQ(960, 5, 976, up, [0, -0.5, 0.86], 0.72); stripQ(976, up, 996, up, [0, 0, 1], 1.12); stripQ(996, up + 1.6, 1004, up + 1.6, [0, 0, 1], 1.3); stripQ(1004, up + 1.6, 1004, up - 1, [0, 1, 0], 1.35); stripQ(1000, up - 1, 1000, -CW, [0, 1, 0], 0.95);
  b.s.tint = [0.5, 0.5, 0.48]; b.quad([hw, 1000, up - 1], [-hw, 1000, up - 1], [-hw, 1004, up - 1], [hw, 1004, up - 1]); b.box([0, 1002, -CW], [hw * 2, 7, 3]); b.quad([hw, 860, -CW - 1.5], [-hw, 860, -CW - 1.5], [-hw, 1000, -CW - 1.5], [hw, 1000, -CW - 1.5]);
  b.s.tint = [0.42, 0.43, 0.42]; b.box([0, 1000.7, -26], [hw * 2, 1.4, 1.2]); b.box([0, 1000.7, -52], [hw * 2, 1.4, 1.2]); // road barriers, crane rail
  const n = Math.round(hw * 2 / 11); for (let i = 0; i < n; i++) if (!r.chance(0.07)) { const x = lerp(-hw, hw, (i + 0.5) / n); b.s.tint = mulT(tone(s + x, 966, 0), 1.05); b.box([x, 967, 9], [3, 15, 10]); }
  const m = Math.round(hw * 2 / 38); for (let i = 0; i < m; i++) { const x = lerp(-hw, hw, (i + 0.5) / m) + r.range(-3, 3); b.set({ mat: MAT.bareSteel, tint: '#5b6062' }); beam(b, [x, 1000, -28], [x, 1011, -28], 0.7); if (r.chance(noise1((s + x) / 130, 91) > 0.5 ? 0.75 : 0.06)) lamp(b, [x, 1011, -26.5], 1.3, r.chance(0.8) ? SODIUM : EMBER, 15, r.chance(0.1) ? r.next() : 0); }
}
/** lamps, pipes and doors along the terraces */
function terraces(b: GeoBuilder, bay: Bay, sec: Section, hw: number, s: number, r: Rng, lights: Lit[]) {
  for (const t of sec.terraces) {
    let z = batter(t.y); for (const u of sec.terraces) if (u.y > t.y) z += u.d; const zf = z + t.d; b.set({ mat: MAT.stainedConcrete, grime: 0.7, tint: mulT(tone(s, t.y + 4, 0.08), 1.08) });
    b.quad([-hw, t.y, zf], [hw, t.y, zf], [hw, t.y, z], [-hw, t.y, z]); b.box([0, t.y + 0.4, zf + 0.7], [hw * 2, 4.4, 2.4]); // walk and parapet
    if (r.chance(0.72)) { const a = r.range(-1, 0.1) * hw, c = r.range(0.2, 1) * hw; b.set({ mat: MAT.stainedConcrete, tint: '#3a3d3c', grime: 0.9 }); fquad(b, [a, t.y + 0.5, z + 0.3], [c, t.y + 0.5, z + 0.3], [c, t.y + 7.5, z + 0.3], [a, t.y + 7.5, z + 0.3], { style: 5, bay: 5, floor: 7, lit: 0.2 }); }
    const clump = noise1(s / 210, t.y | 0), n = Math.round(hw * 2 / 19), pack: number[] = []; for (let i = 0; i < n; i++) if (r.next() < (clump - 0.6) * 3.4) { const x = lerp(-hw, hw, (i + 0.5) / n); lamp(b, [x, t.y + 6.1, zf - 2.4], 1.05, r.chance(0.75) ? SODIUM : EMBER, 12, r.chance(0.08) ? r.next() : 0); b.set({ mat: MAT.paintedMetal, tint: '#34383a', grime: 0.7 }); b.box([x, t.y + 7, zf - 2.4], [3.4, 0.7, 3.4]); beam(b, [x, t.y, zf - 0.4], [x, t.y + 7, zf - 0.4], 0.5); pack.push(x); }
    // each few lamps share one light under their shades: a soft pool on the walk and a scallop on the wall, no ball of glare in the haze
    for (let i = 0; i < pack.length; i += 3) { const g = pack.slice(i, i + 3); lights.push({ x: g.reduce((a, q) => a + q, 0) / g.length, y: t.y + 5.4, z: zf - 2.4, p: 36 * g.length, r: 2.2, c: LS.sodium, aim: [0, -1, -0.5], half: 62 }); }
    if (r.chance(0.6)) { const rr = r.range(1, 2.6), y = t.y - r.range(6, 14); b.set({ mat: r.pick([MAT.rustMetal, MAT.paintedMetal]), tint: r.pick(PAINTS), grime: 0.8 }); b.cyl([-hw, y, zf + rr + 0.8], [hw, y - r.range(-1, 1), zf + rr + 0.8], rr, rr, 7, { caps: false }); for (let x = -hw + 8; x < hw; x += 17) b.box([x, y, zf + rr], [2, rr * 2.6, rr * 2.4]); }
  }
}
/** zigzag stair with a lamp on some landings */
function zigzag(b: GeoBuilder, r: Rng, x: number, y0: number, y1: number, zf: (x: number, y: number) => number) {
  const w = r.range(16, 26), h = r.range(9, 13); let y = y0, d = 1; while (y < y1) { const yy = Math.min(y + h, y1), xa = x - d * w / 2, xb = x + d * w / 2; b.set({ mat: MAT.concrete, tint: mulT(tone(PLAN.bays[0].s0, 700, 0), 1.0), grime: 0.6 }); b.s.tint = [0.55, 0.55, 0.52]; beam(b, [xa, y, zf(xa, y) + 2.2], [xb, yy, zf(xb, yy) + 2.2], 2.6, 1.5); b.box([xb, yy, zf(xb, yy) + 2], [5, 1.4, 4.6]); if (r.chance(0.12)) lamp(b, [xb, yy + 3, zf(xb, yy) + 4], 0.95, SODIUM, 13); y = yy; d = -d; }
}
function gateBay(b: GeoBuilder, bay: Bay, sec: Section, r: Rng, lights: Lit[]) {
  const g = GATES[bay.gate!], hw = g.w / 2, y0 = g.sill, y1 = g.sill + g.h, hole: Hole = { x0: -hw, x1: hw, y0, ys: y1, crown: y1 + 0.1, depth: 30 }, f = face(b, bay, sec, [hole]), s = f.s, z = f.zf(y0 + 1), zb = z - 30;
  const asleep = bay.gate === 0; // the whale's head passes in front of this one: no lamps, no red, only its shape and its water
  const paint = asleep ? '#35332f' : bay.gate === 1 ? '#2b5650' : '#6a6048';
  // steel leaf: a shallow barrel of plates, girders and uprights
  const nx = 10, ny = 9, bulge = (v: number) => zb + 4 + 13 * Math.sin(Math.PI * (0.12 + 0.8 * v)); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const xa = lerp(-hw, hw, i / nx), xb = lerp(-hw, hw, (i + 1) / nx), ya = lerp(y0, y1, j / ny), yb = lerp(y0, y1, (j + 1) / ny), wear = fbm2(i * 0.6 + bay.seed, j * 0.5, 3); b.set({ mat: wear > 0.56 ? MAT.rustMetal : MAT.paintedMetal, tint: mixT(mulT(hexT(paint), 0.8 + 0.5 * r.next()), [0.42, 0.26, 0.17], smoothstep(0.42, 0.7, wear + 0.18 * (1 - j / ny))), grime: 0.8 }); b.quad([xa, ya, bulge(j / ny)], [xb, ya, bulge(j / ny)], [xb, yb, bulge((j + 1) / ny)], [xa, yb, bulge((j + 1) / ny)]); }
  for (let j = 0; j <= ny; j++) { b.set({ mat: MAT.rustMetal, tint: mulT(hexT(paint), 0.75) }); b.box([0, lerp(y0 + 1.5, y1 - 1.5, j / ny), bulge(j / ny) + 1.4], [g.w, 2.6, 3.4]); } for (let i = 0; i <= 5; i++) { const x = lerp(-hw + 2, hw - 2, i / 5); for (let j = 0; j < 3; j++) beam(b, [x, lerp(y0, y1, j / 3), bulge(j / 3) + 1.5], [x, lerp(y0, y1, (j + 1) / 3), bulge((j + 1) / 3) + 1.5], 2.6, 4); }
  // piers and guide slots, lintel, hoist house
  b.set({ mat: MAT.stainedConcrete, grime: 0.5 }); for (const e of [-1, 1]) { b.s.tint = tone(s + e * hw, y1, 0.12); b.box([e * (hw + 5), (y0 + y1) / 2 + 14, z + 3], [13, g.h + 74, 22]); b.s.tint = [0.24, 0.25, 0.25]; b.box([e * (hw - 1.2), (y0 + y1) / 2, z - 6], [3, g.h, 7]); }
  b.s.tint = tone(s, y1 + 12, 0.16); b.box([0, y1 + 10, z + 4], [g.w + 34, 22, 26]); b.box([0, y1 + 23, z + 6], [g.w + 40, 5, 32]); b.s.tint = mulT(tone(s, y1 + 30, 0), 0.86); bx(b, 0, y1 + 25.5, z + 4, g.w * 0.86, 17, 20); for (let i = 0; i < 5; i++) { const x = lerp(-.36, .36, i / 4) * g.w; b.set({ mat: MAT.corrugated, tint: '#59544c' }); b.quad([x - g.w * .085, y1 + 42.5, z + 14], [x + g.w * .085, y1 + 42.5, z + 14], [x + g.w * .085, y1 + 49, z + 4], [x - g.w * .085, y1 + 49, z + 4]); }
  fquad(b, [-g.w * 0.41, y1 + 29, z + 14.2], [g.w * 0.41, y1 + 29, z + 14.2], [g.w * 0.41, y1 + 40, z + 14.2], [-g.w * 0.41, y1 + 40, z + 14.2], { style: 5, bay: 4, floor: 5.5, lit: asleep ? 0 : 0.72 });
  for (const e of [-1, 1]) { b.set({ mat: MAT.rustMetal, tint: '#5a4438' }); b.cyl([e * g.w * 0.3, y1 + 52, z + 2], [e * g.w * 0.3, y1 + 52, z + 6], 7, 7, 14); b.set({ mat: MAT.bareSteel, tint: '#333' }); beam(b, [e * g.w * 0.3 + 6, y1 + 50, z + 8], [e * g.w * 0.3 + 6, y1 - 20, z - 8], 0.9); }
  // spill lip: a trough on brackets, undercroft of raking struts
  b.set({ mat: MAT.stainedConcrete }); b.s.tint = tone(s, y0 - 6, 0.05); b.box([0, y0 - 5, z + 12], [g.w + 26, 9, 30]); for (let i = 0; i < 7; i++) { const x = lerp(-hw - 4, hw + 4, i / 6); b.s.tint = tone(s + x, y0 - 40, 0); beam(b, [x, y0 - 8, z + 24], [x, y0 - 62, batter(y0 - 62) + 1], 5, 6); } b.s.tint = [0.2, 0.21, 0.2]; 
  if (!asleep) {
  for (let i = 0; i < 5; i++) { const x = lerp(-.4, .4, i / 4) * g.w; lamp(b, [x, y1 + 8, z + 18.4], 1.8, SODIUM, 26); lights.push({ x, y: y1 - 8, z: z + 20, p: 1500, r: 4, c: LS.sodium }); }
  for (const e of [-1, 1]) { lamp(b, [e * (hw + 6), y1 + 54, z + 14], 3, CORAL, 24, 0.41); lights.push({ x: e * (hw + 6), y: y1 + 55, z: z + 20, p: 260, r: 3, c: LS.coral }); lights.push({ x: e * g.w * 0.3, y: y1 + 62, z: z + 44, p: 1500, r: 5, c: LS.tungsten }); lamp(b, [e * g.w * 0.3, y1 + 52, z + 20], 1.6, TUNG, 24); } for (const e of [-1, 1]) { flood(b, lights, e * hw * 0.72, y0 + 5, z + 22, 13000, 34, LS.sodium, 0.34); flood(b, lights, e * (hw - 8), y0 - 150, batter(y0 - 150) + 46, 34000, 20, LS.sodium, 0.13); }
  }
  if (!asleep) flood(b, lights, 0, y1 + 66, f.zf(y1 + 66) + 4, 9000, 30, LS.tungsten, 0.2);
  const L = g.label, lh = L.length > 1 ? 33 : 78, tw = textWidth(L, lh); label(b, L, -tw / 2 + (L.length > 1 ? 9 : 6), y1 + 74, lh, s, f.zf, bay.seed, asleep ? 0.3 : 0.95);
  return f;
}
function label(b: GeoBuilder, text: string, x: number, y: number, h: number, s: number, zf: (y: number) => number, seed: number, keep: number) {
  b.set({ mat: MAT.stainedConcrete, grime: 0.1 }); const P: T3 = [1, 0.96, 0.84]; stencil(b, text, x, y, h, (_, yy) => zf(yy) + 0.45, (xx, yy) => { const t = tone(s + xx, yy, 0), w = smoothstep(0.22, 0.42, fbm2((xx + seed) / 17, yy / 34, 3, 9)) * (0.72 + 0.28 * noise2(xx / 3.5, yy / 60, seed)); return mixT(t, P, clamp(w * keep * (0.8 + 0.4 * (t[0] + t[1])))); }, h / 9);
}

function bayBody(b: GeoBuilder, bay: Bay, r: Rng, lights: Lit[]) {
  const sec = PLAN.sections[bay.sec], hw = (bay.s1 - bay.s0) / 2, free = hw - 14; let f: ReturnType<typeof face>, huts = 0; const onFace = (y: number) => (_x: number, yy: number) => f.zf(yy) + 0;
  if (bay.type === 'gate') f = gateBay(b, bay, sec, r, lights);
  else if (bay.type === 'arch') {
    const w = Math.min(free * 0.86, r.range(34, 52)), y0 = r.chance(0.5) ? r.range(20, 70) : r.range(190, 330), crown = r.range(620, 880), h: Hole = { x0: -w, x1: w, y0, ys: crown - w * r.range(0.8, 1.15), crown, depth: r.range(20, 34) }; f = face(b, bay, sec, [h]);
    b.set({ mat: MAT.stainedConcrete }); for (let y = y0 + r.range(60, 120); y < h.ys - 20; y += r.range(70, 150)) { b.s.tint = tone(f.s, y, 0); b.box([0, y, f.zf(y) - h.depth * 0.45], [w * 2, r.range(5, 9), h.depth * 0.6]); if (r.chance(0.6)) for (let i = 0; i < 5; i++) if (r.chance(0.16)) lamp(b, [lerp(-w, w, (i + .5) / 5), y + 5, f.zf(y) - 6], 1, SODIUM, 13); }
    if (r.chance(0.03)) flood(b, lights, r.range(-.4, .4) * w, y0 + 5, f.zf(y0 + 5) - 5, 26000, 26, r.chance(0.75) ? LS.sodium : LS.tungsten, 0.1);
    if (r.chance(0.62)) { const n = r.int(1, 2); for (let i = 0; i < n; i++) huts += village(b, r, r.range(-.2, .2) * w, y0 + 6 + i * r.range(120, 200), w * 1.7, r.range(40, 90), (_, y) => f.zf(y) - h.depth + 1, lights); }
    else { const n = r.int(2, 3), rr = w / n * 0.42; for (let i = 0; i < n; i++) penstock(b, r, lerp(-w, w, (i + .5) / n), y0, h.ys - r.range(0, 120), rr, y => f.zf(y) - h.depth + rr + 2); lights.push({ x: 0, y: y0 + 30, z: f.zf(y0 + 30) + 4, p: 900, r: 6, c: LS.ember }); }
  } else if (bay.type === 'slots') {
    const n = hw > 70 ? 4 : 3, y0 = r.range(120, 260), crown = r.range(690, 900), holes: Hole[] = []; for (let i = 0; i < n; i++) { const c = lerp(-free, free, (i + 0.5) / n), w = free / n * r.range(0.44, 0.56); holes.push({ x0: c - w, x1: c + w, y0: y0 + r.range(-20, 20), ys: crown - w * 0.7 - (i % 2) * r.range(0, 50), crown: 0, depth: r.range(13, 22) }); } for (const h of holes) h.crown = h.ys + (h.x1 - h.x0) * 0.35; f = face(b, bay, sec, holes);
    for (const h of holes) { for (let y = h.y0 + r.range(20, 60); y < h.ys; y += r.range(44, 70)) { b.set({ mat: MAT.stainedConcrete, tint: tone(f.s + h.x0, y, 0) }); b.box([(h.x0 + h.x1) / 2, y, f.zf(y) - h.depth * 0.5], [h.x1 - h.x0, 4, h.depth * 0.55]); } if (r.chance(0.4)) { b.set({ mat: MAT.stainedConcrete, tint: '#4a4d4b' }); const ya = r.range(h.y0 + 20, h.ys - 180), yb = ya + r.range(70, 150); fquad(b, [h.x0 + 1, ya, f.zf(ya) - h.depth + .5], [h.x1 - 1, ya, f.zf(ya) - h.depth + .5], [h.x1 - 1, yb, f.zf(yb) - h.depth + .5], [h.x0 + 1, yb, f.zf(yb) - h.depth + .5], { style: 8, bay: 3.4, floor: 3.4, lit: 0.42 }); } }
  } else {
    f = face(b, bay, sec, []);
    if (bay.type === 'pipes') { const n = r.int(3, 4), rr = free / n * r.range(0.3, 0.42), yT = r.range(520, 730); for (let i = 0; i < n; i++) penstock(b, r, lerp(-free, free, (i + 0.5) / n), 0, yT - r.range(0, 60), rr, y => f.zf(y) + rr + 1.5); b.set({ mat: MAT.concrete, tint: tone(f.s, yT, 0.1) }); bx(b, 0, yT - 4, f.zf(yT) + 11, free * 2.05, 26, 26); bx(b, 0, yT + 22, f.zf(yT) + 7, free * 1.5, 11, 18); fquad(b, [-free, yT + 6, f.zf(yT) + 24.3], [free, yT + 6, f.zf(yT) + 24.3], [free, yT + 15, f.zf(yT) + 24.3], [-free, yT + 15, f.zf(yT) + 24.3], { style: 5, bay: 5, floor: 4.5, lit: 0.55 }); lights.push({ x: 0, y: yT - 24, z: f.zf(yT) + 40, p: 1800, r: 8, c: LS.sodium }); if (r.chance(0.05)) flood(b, lights, r.range(-.6, .6) * free, 130, f.zf(130) + rr * 2 + 16, 30000, 22, LS.sodium, 0.14); }
    if (bay.type === 'letters') { const h = 88, a = 'HOLD', c = 'THE SEA', x = -textWidth(c, h) / 2; label(b, a, x, 690, h, f.s, f.zf, 3, 0.9); label(b, c, x, 572, h, f.s, f.zf, 8, 0.86); for (const [k, p] of [[-0.02, 17000], [0.26, 16000], [0.52, 5200], [0.76, 16000], [1.02, 13000]] as const) { const X = x + k * textWidth(c, h), y = 540, z = f.zf(y); b.set({ mat: MAT.bareSteel, tint: '#555' }); b.box([X, y, z + 14], [26, 1.4, 1.4]); beam(b, [X, y, z], [X, y, z + 14], 1); for (const e of [-9, 0, 9]) if (r.chance(0.7)) lamp(b, [X + e, y + 1.4, z + 14], 1.7, EMBER, 30); flood(b, lights, X, y + 4, z + 20, p * 11, 40, LS.sodium, 0.16, 0, 84); } }
    if (bay.type === 'plug') plug(b, r, f, lights);
    if (bay.type === 'flat' && r.chance(0.02)) { const t = r.pick(sec.terraces)?.y ?? 0, y = Math.max(60, t); flood(b, lights, r.range(-.5, .5) * free, y + 5, f.zf(y + 1) + 11, 22000, 24, r.chance(0.7) ? LS.sodium : LS.tungsten, 0.15); }
    if (bay.type === 'flat') { const n = r.int(2, 5); for (let i = 0; i < n; i++) { const w = r.range(8, 30), h = r.range(8, 40), x = r.range(-free + w / 2, free - w / 2), y = r.range(120, 900), z = f.zf(y); b.set({ mat: r.chance(0.6) ? MAT.concrete : MAT.rustMetal, tint: mulT(tone(f.s + x, y, 0), r.range(0.72, 1.35)), grime: 0.5 }); b.box([x, y, z], [w, h, 1.8]); } }
  }
  // villages on the open face, clumped by a slow noise so there are long bare stretches
  if (bay.type !== 'gate' && bay.type !== 'letters' && bay.type !== 'plug') { const k = noise1(f.s / 420, 31); if (k > 0.58 && Math.abs((bay.s0 + bay.s1) / 2 / R - GATES[0].a) > 0.05) { const n = r.int(1, 2); for (let i = 0; i < n; i++) { const tr = sec.terraces.filter(t => t.y < 440), hang = tr.length && r.chance(0.6), h = r.range(14, 52), y = hang ? r.pick(tr).y - h - 2 : r.range(60, 330), w = r.range(34, free * 1.8); if (bay.type === 'flat' || bay.type === 'pipes') huts += village(b, r, r.range(-.3, .3) * free, y, w, h, (_, yy) => f.zf(yy) + (bay.type === 'pipes' ? free / 4 : 0), lights); } } }
  if (bay.type !== 'gate' && bay.type !== 'plug' && r.chance(0.42)) zigzag(b, r, r.sign() * (free - 8), r.range(20, 200), r.range(380, 900), (_, y) => f.zf(y));
  terraces(b, bay, sec, hw + 0.6, f.s, r, lights); return huts;
}
function penstock(b: GeoBuilder, r: Rng, x: number, y0: number, y1: number, rr: number, z: (y: number) => number) {
  const m = r.chance(0.5) ? MAT.rustMetal : MAT.paintedMetal, t = hexT(r.pick(['#5a4a3e', '#4c5a54', '#6b4a36', '#5c6062', '#7a7466'])), Y = seq(y0, y1, 42); for (let i = 0; i + 1 < Y.length; i++) { b.set({ mat: m, tint: mulT(t, r.range(0.75, 1.2)), grime: r.range(0.5, 1) }); b.cyl([x, Y[i], z(Y[i])], [x, Y[i + 1], z(Y[i + 1])], rr, rr, 9, { caps: false }); b.cyl([x, Y[i + 1] - 2, z(Y[i + 1])], [x, Y[i + 1] + 1.5, z(Y[i + 1])], rr * 1.18, rr * 1.18, 9); if (i % 2) { b.set({ mat: MAT.concrete, tint: '#777872' }); b.box([x, Y[i], z(Y[i]) - rr * 0.4], [rr * 2.9, 7, rr * 1.6]); } }
}
/** where the Wall broke in '19: newer concrete, straps, bolts and a scaffold nobody took down */
function plug(b: GeoBuilder, r: Rng, f: ReturnType<typeof face>, lights: Lit[]) {
  const O: [number, number][] = [[-92, 672], [-40, 656], [66, 652], [98, 700], [88, 842], [34, 884], [-66, 872], [-100, 800]], z = (y: number) => f.zf(y), t: T3 = [0.74, 0.735, 0.70]; b.set({ mat: MAT.concrete, grime: 0.4 });
  const c: [number, number] = [-2, 768]; for (let i = 0; i < 8; i++) { const a = O[i], e = O[(i + 1) % 8]; const P = [c, a, e].map(p => [p[0], p[1], z(p[1]) + 5] as V3), id = P.map(p => { b.s.tint = mixT(mulT(t, 0.85 + 0.3 * noise2(p[0] / 30, p[1] / 40, 4)), tone(f.s + p[0], p[1], 0), 0.4); return b.vert(p, [0, 0.1, 1], p[0], p[1]); }); b.tri(id[0], id[1], id[2]); b.s.tint = mulT(t, 0.6); b.quad([a[0], a[1], z(a[1]) - 1], [e[0], e[1], z(e[1]) - 1], [e[0], e[1], z(e[1]) + 5], [a[0], a[1], z(a[1]) + 5]); }
  for (let i = 0; i < 5; i++) { const y = 690 + i * 42 + r.range(-6, 6), w = i === 4 ? 70 : 118; b.set({ mat: MAT.rustMetal, tint: mulT([0.55, 0.36, 0.25], r.range(0.7, 1.2)), grime: 0.9 }); beam(b, [-w, y + r.range(-3, 3), z(y) + 6.5], [w, y + r.range(-3, 3), z(y) + 6.5], 2.6, 7); for (let x = -w + 6; x < w; x += 16) b.box([x, y, z(y) + 8.4], [3, 3, 2]); } for (const x of [-60, -6, 52]) { b.s.tint = [0.42, 0.29, 0.22]; beam(b, [x, 660, z(660) + 8], [x + r.range(-5, 5), 880, z(880) + 8], 2.2, 6); }
  b.set({ mat: MAT.bareSteel, tint: '#6b6e6e' }); for (let x = -88; x < 92; x += 15) beam(b, [x, 628, z(628) + 12], [x, 664 + 10 * hash2(x, 3), z(664) + 12], 0.7); for (const y of [630, 642, 654]) { beam(b, [-90, y, z(y) + 12], [92, y, z(y) + 12], 1); b.quad([-90, y, z(y) + 14], [92, y, z(y) + 14], [92, y, z(y)], [-90, y, z(y)]); } for (let x = -80; x < 90; x += 21) if (r.chance(0.7)) lamp(b, [x, 658, z(658) + 13], 1.2, SODIUM, 18); lights.push({ x: -20, y: 650, z: z(650) + 34, p: 2600, r: 6, c: LS.sodium }); flood(b, lights, -40, 646, z(646) + 30, 24000, 34, LS.tungsten, 0.2); flood(b, lights, 62, 646, z(646) + 26, 12000, 26, LS.sodium, 0.2);
}
/** inclined lift: a long diagonal across the bays, the only slope on the Wall */
function incline(b: GeoBuilder, r: Rng, s0: number, s1: number, y0: number, y1: number, lights: Lit[]) {
  frame(b, (s0 + s1) / 2, () => { const h = (s1 - s0) / 2, z = (y: number) => batter(y) + 74, P = (k: number): V3 => [lerp(-h, h, k), lerp(y0, y1, k), z(lerp(y0, y1, k))], n = 12; for (let i = 0; i < n; i++) { b.set({ mat: MAT.rustMetal, tint: '#5b4a40', grime: 0.8 }); const p = P(i / n), q = P((i + 1) / n); beam(b, [p[0], p[1], p[2] - 3], [q[0], q[1], q[2] - 3], 1.5, 2.6); beam(b, [p[0], p[1], p[2] + 3], [q[0], q[1], q[2] + 3], 1.5, 2.6); b.set({ mat: MAT.concrete, tint: '#777872' }); beam(b, q, [q[0], Math.max(0, q[1] - 34), batter(q[1] - 34) + 6], 3.4); lamp(b, [p[0], p[1] + 5, p[2] + 3], 0.95, SODIUM, 13); } const c = P(0.63); b.set({ mat: MAT.paintedMetal, tint: '#8E2F22' }); b.box([c[0], c[1] + 5, c[2]], [15, 7, 7]); fquad(b, [c[0] - 7, c[1] + 4, c[2] + 3.6], [c[0] + 7, c[1] + 4, c[2] + 3.6], [c[0] + 7, c[1] + 7.6, c[2] + 3.6], [c[0] - 7, c[1] + 7.6, c[2] + 3.6], { style: 1, bay: 2, floor: 3.6, lit: 1 }); lights.push({ x: c[0], y: c[1], z: c[2] + 14, p: 400, r: 3, c: LS.tungsten }); });
}

export async function buildWall(ctx: CityContext, range?: [number, number]) {
  const W: [number, number, ShotId[]][] = [[-0.2, 0.12, [1, 3, 4, 5]], [-0.36, 0.38, [4, 5]], [-0.37, 0.84, [5]]]; // which shots can see an arc angle
  const shotsFor = (a: number): ShotId[] => need(ctx, [...new Set(W.filter(w => a > w[0] && a < w[1]).flatMap(w => w[2]))]); let b: GeoBuilder | null = null, n = 0, tag: ShotId[] = [], huts = 0, tris = 0; const emit = (sh: ShotId[], s: number, L: Lit[]) => { const a = s / R; for (const l of L) { const z = l.z, c = Math.cos(a), si = Math.sin(a); const n = l.aim ? Math.hypot(...l.aim) : 1, d = l.aim, h = (l.half ?? 30) * Math.PI / 180; ctx.lights.add({ pos: [R * si + l.x * c - z * si, l.y, WALL.cz - R * c + l.x * si + z * c], color: l.c, power: l.p, radius: soft(l.p, l.r), shots: sh, name: l.name ?? 'wall', ...(l.fill && { fill: true, fog: 0 }), ...(d && { dir: [(d[0] * c - d[2] * si) / n, d[1] / n, (d[0] * si + d[2] * c) / n] as V3, cosOuter: Math.cos(h), cosInner: Math.cos(h * 0.35), fog: 0.6 }) }); } };
  const flush = () => { if (b && b.triangles) { tris += b.triangles; ctx.add(b.build(ctx.materials, `wall:${n++}`), { shots: tag }); } b = null; };
  for (let i = 0; i < PLAN.bays.length; i++) {
    const bay = PLAN.bays[i], s = (bay.s0 + bay.s1) / 2, a = s / R; if (range && (a < range[0] || a > range[1])) continue; const sh = shotsFor(a); if (!sh.length) { flush(); continue; } if (b && (sh.join() !== tag.join() || b.triangles > 26000)) flush(); tag = sh; b ??= new GeoBuilder('wall' + i); const B = b, r = new Rng(bay.seed), L: Lit[] = [];
    frame(B, s, () => { huts += bayBody(B, bay, r, L); crest(B, bay, r); if (r.chance(0.3) && bay.type !== 'gate') crane(B, r, r.range(-20, 20), -40, r.range(46, 78), r.range(52, 96), r.range(-0.6, 0.6) + (r.chance(0.5) ? Math.PI : 0)); });
    emit(sh, s, L); const L2: Lit[] = []; const rib = PLAN.butts[i]; if (rib.top > 0) { frame(B, rib.s, () => buttress(B, rib, new Rng(rib.seed), L2)); emit(sh, rib.s, L2); } await ctx.yield('the Wall');
  }
  flush(); for (let a = -0.4; a < 0.86; a += 0.1) { const sh = shotsFor(a); if (sh.length && !range) emit(sh, a * R, [{ x: 0, y: 170, z: 560, p: 30000 * (0.6 + 0.8 * noise1(a * 9, 5)), r: 60, c: [1, 0.66, 0.42], fill: true, name: 'wall-bounce' }]); }
  for (const [s0, s1, y0, y1] of [[-760, -440, 40, 400], [1720, 2080, 40, 420]] as const) { const a = (s0 + s1) / 2 / R, sh = shotsFor(a); if (!sh.length || (range && (a < range[0] || a > range[1]))) continue; const c = new GeoBuilder('incline' + s0), L: Lit[] = []; incline(c, new Rng(s1), s0, s1, y0, y1, L); ctx.add(c.build(ctx.materials, 'wall:incline'), { shots: sh }); emit(sh, (s0 + s1) / 2, L); tris += c.triangles; }
  console.log(`[build] wall ${tris} tris, ${huts} huts, ${PLAN.leaks.length} leaks`);
}
