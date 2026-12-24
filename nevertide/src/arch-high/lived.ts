/** What eighty years and the people did to the Crown: torn cladding, bare frames, mismatched patches, risers, tanks, shacks under the ledges, scaffolds. Everything is laid on one face of a tower, in metres from the middle of that face. */
import { GeoBuilder } from '../core/kit';
import { MAT } from '../core/canon';
import { clamp, hash2, lerp, noise2, smoothstep } from '../core/rng';
import type { V3 } from '../core/types';
import { EMBER, Rng, SODIUM, TUNG, WARMWHITE, beam, glowQuad, hexT, lamp, mixT, mulT, type P2, type T3 } from './util';
import { hut } from './wall';

/** one face of a shaft: outline at height y and the edge that is meant */
export interface Face { P: (y: number) => P2[]; e: number; y0: number; y1: number; glass: boolean; belts: number[]; seed: number }
export interface Light { p: V3; w: number; r?: number }
/** hand-placed work. v = height as a share of the tower, u = -1..1 across the face, w and h in metres */
export type Work = { kind: 'bare' | 'shacks' | 'scaffold' | 'tanks' | 'risers' | 'boards'; v: number; u: number; w: number; h: number; /** which part of a twin, which edge of the outline */ part?: string; e?: number; glass?: boolean };
/** how one tower has aged: share of the face under patches, number of risers per 100 m of width, colour of its water stains */
export interface Wear { /** 0..1, share of the small lamps and hut windows left dark */ calm?: number; patches: number; risers: number; rust: number; salt: number; soot: number; work: Work[] }

const frame = (f: Face) => {
  const ends = (y: number) => { const q = f.P(clamp(y, f.y0, f.y1)); return [q[f.e], q[(f.e + 1) % q.length]] as const; }, len = (y: number) => { const [a, c] = ends(y); return Math.hypot(c[0] - a[0], c[1] - a[1]); };
  const pt = (x: number, y: number, o: number): V3 => { const [a, c] = ends(y), l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, ux = (c[0] - a[0]) / l, uz = (c[1] - a[1]) / l, t = l / 2 + x; return [a[0] + ux * t - uz * o, y, a[1] + uz * t + ux * o]; };
  const ry = (y: number) => { const [a, c] = ends(y); return Math.atan2(-(c[1] - a[1]), c[0] - a[0]); }; return { len, pt, ry };
};
type Fr = ReturnType<typeof frame>;
const quad = (b: GeoBuilder, F: Fr, x0: number, x1: number, y0: number, y1: number, o: number) => b.quad(F.pt(x0, y0, o), F.pt(x1, y0, o), F.pt(x1, y1, o), F.pt(x0, y1, o));

/** colour of one point of a stone face: black runs, rust and salt below every ledge, soot in clouds. x in metres from the middle, d = metres below the ledge above */
export function soil(t: T3, x: number, y: number, d: number, seed: number, w: Wear): T3 {
  const run = noise2(x / 8 + seed, y / 260 + seed * 0.7), wide = noise2(x / 23 + seed * 1.3, y / 120 + seed), below = Math.exp(-d / lerp(14, 120, noise2(x / 8 + seed * 2.1, seed) ** 1.7));
  let k = 1.04 - 0.62 * smoothstep(0.54, 0.7, run) - 0.3 * smoothstep(0.52, 0.8, wide) - 0.45 * below * smoothstep(0.35, 0.6, noise2(x / 6 + seed * 3, 2)); k *= 1 - w.soot * smoothstep(0.5, 0.75, noise2(x / 30 + seed, y / 75 + seed * 2)); let c = mulT(t, clamp(k, 0.14, 1.04));
  const ru = w.rust * smoothstep(0.5, 0.7, noise2(x / 8.5 + seed * 4, y / 330 + 9)) * (0.25 + 0.95 * below); c = mixT(c, [0.36, 0.19, 0.1], clamp(ru));
  const sa = w.salt * smoothstep(0.58, 0.74, noise2(x / 7 + seed * 5, y / 260 + 4)) * (0.2 + 0.9 * below); return mixT(c, [0.98, 0.96, 0.9], clamp(sa) * 0.8);
}

/** cladding gone: the frame behind it, floor by floor, with torn edges, sheets that have not fallen yet and a worklight or two */
function bare(b: GeoBuilder, F: Fr, r: Rng, X: number, Y: number, w: number, h: number, L: Light[], calm = 0) {
  const cw = 6.4, ch = 7.6, nx = Math.max(2, Math.round(w / cw)), ny = Math.max(2, Math.round(h / ch)), sd = r.next() * 90, on = (i: number, j: number) => { if (i < 0 || j < 0 || i >= nx || j >= ny) return false; const u = (i + 0.5) / nx * 2 - 1, v = (j + 0.5) / ny * 2 - 1; return Math.hypot(u * 0.92, v * 0.96) + 0.75 * (noise2(i * 0.7 + sd, j * 0.55) - 0.5) < 0.98; }, x = (i: number) => X - w / 2 + i * cw, y = (j: number) => Y - h / 2 + j * ch; let lit = 0;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    if (!on(i, j)) continue; b.set({ mat: MAT.concrete, tint: mulT([0.1, 0.095, 0.088], r.range(0.5, 1.5)), grime: 1 }); quad(b, F, x(i), x(i + 1), y(j), y(j + 1), 0.4);
    if (r.chance(0.17)) { const C = r.pick([TUNG, EMBER, WARMWHITE, TUNG]), g = r.range(0.35, 1.7), Z = mulT(C, 0.25), a = F.pt(x(i) + 0.9, y(j) + 1.2, 0.7), c = F.pt(x(i + 1) - 0.9, y(j) + 1.2, 0.7), d = F.pt(x(i + 1) - 0.9, y(j + 1) - 1.6, 0.7), e = F.pt(x(i) + 0.9, y(j + 1) - 1.6, 0.7); const cols: [T3, T3, T3, T3] = r.chance(0.5) ? [C, Z, Z, C] : [Z, Z, C, C], fk = r.chance(0.2) ? 0.41 : 0; if (hash2(i + sd, j) >= calm) { glowQuad(b, a, c, d, e, g, cols, fk); lit++; } }
    else if (r.chance(0.16)) { b.set({ mat: MAT.tarp, tint: r.pick(['#77725f', '#5d5a50', '#6b4a38', '#4b5058']), grime: 0.7 }); quad(b, F, x(i) + r.range(0, 1.5), x(i + 1) - r.range(0, 1.5), y(j) + r.range(0, 3), y(j + 1), 1.9); }
  }
  for (let j = 0; j <= ny; j++) for (let i = 0; i < nx; i++) if (on(i, j) || on(i, j - 1)) { b.set({ mat: MAT.concrete, tint: mulT([0.92, 0.88, 0.8], r.range(0.6, 1.08)), grime: 0.35 }); const s = r.chance(0.08) ? r.range(-2.4, -0.8) : 0; beam(b, F.pt(x(i), y(j), 1.2), F.pt(x(i + 1), y(j) + s, 1.2), 2.4, 2); }
  for (let i = 0; i <= nx; i++) for (let j = 0; j < ny; j++) if (on(i, j) || on(i - 1, j)) { b.set({ mat: r.chance(0.4) ? MAT.rustMetal : MAT.concrete, tint: mulT([0.8, 0.7, 0.6], r.range(0.5, 1)), grime: 0.5 }); beam(b, F.pt(x(i), y(j), 1), F.pt(x(i), y(j + 1), 1), 1.7, 1.4); }
  for (let k = 0; k < Math.round(w * h / 190) + 3; k++) { const i = r.int(0, nx - 1), j = r.int(0, ny - 1); if (on(i, j) && on(i + 1, j) && on(i, j + 1) && on(i - 1, j)) continue; b.at(F.pt(x(i) + cw / 2, y(j) + ch / 2, 2.6), () => { b.set({ mat: r.pick([MAT.paleStone, MAT.paintedMetal, MAT.rustMetal]), tint: r.pick(['#b9b09c', '#8c8474', '#6d4632']), grime: 0.8 }); b.box([0, 0, 0], [r.range(4, 9), r.range(4, 8), 0.7]); }, F.ry(Y), r.range(-0.5, 0.5), r.gauss(0, 0.45)); }
  if (lit) L.push({ p: F.pt(X + r.range(-0.2, 0.2) * w, Y - h * 0.2, 9), w: 240, r: 4 });
}
/** poles, decks and sheets in two layers on brackets */
function scaffold(b: GeoBuilder, F: Fr, r: Rng, X: number, Y: number, w: number, h: number, L: Light[]) {
  const nx = Math.max(3, Math.round(w / 6.5)), ny = Math.max(3, Math.round(h / 8)), x = (i: number) => X - w / 2 + w * i / nx, y = (j: number) => Y - h / 2 + h * j / ny, top = Array.from({ length: nx + 1 }, (_, i) => Math.max(2, ny - Math.round(3.4 * noise2(i * 0.6, w)))), low = Array.from({ length: nx + 1 }, (_, i) => Math.round(2.2 * noise2(i * 0.7, h)));
  const P: T3 = [0.8, 0.75, 0.64]; for (const o of [2.4, 6.6]) for (let i = 0; i <= nx; i++) { b.set({ mat: MAT.rustMetal, tint: mulT(P, r.range(0.6, 1)), grime: 0.6 }); beam(b, F.pt(x(i), y(low[i]) - 2, o), F.pt(x(i), y(top[i]) + r.range(1, 5), o), 1.4); }
  for (let j = 0; j <= ny; j++) for (let i = 0; i < nx; i++) { if (j < Math.max(low[i], low[i + 1]) || j > Math.min(top[i], top[i + 1])) continue; b.set({ mat: MAT.wood, tint: mulT([0.5, 0.43, 0.33], r.range(0.6, 1.1)), grime: 0.7 }); if (r.chance(0.82)) beam(b, F.pt(x(i), y(j), 4.5), F.pt(x(i + 1), y(j) + r.gauss(0, 0.2), 4.5), 4.4, 1.1); if (r.chance(0.35) && j < ny) { b.set({ mat: MAT.rustMetal, tint: mulT(P, 0.8) }); beam(b, F.pt(x(i), y(j), 6.8), F.pt(x(i + 1), y(j + 1), 6.8), 0.7); } if (r.chance(0.2) && j < ny) { b.set({ mat: MAT.tarp, tint: r.pick(['#8a8468', '#6b6552', '#7a4a36', '#59606a']), grime: 0.7 }); quad(b, F, x(i), x(i + 1), y(j) + r.range(0, 2), y(j + 1), 7.2); } }
  lamp(b, F.pt(X, Y + h * 0.1, 8), 1.4, WARMWHITE, 20); L.push({ p: F.pt(X, Y + h * 0.1, 11), w: 260, r: 3 });
}
/** a hamlet hanging from a ledge: thick against it, ragged below, with its props, decks and lamps */
function shacks(b: GeoBuilder, F: Fr, r: Rng, X: number, Y: number, w: number, h: number, L: Light[], calm = 0) {
  const k = r.next() * 99; let n = 0; for (let y = Y - 6; y > Y - h; y -= r.range(4.6, 6.6)) { const v = (Y - y) / h, half = w / 2 * (1 - 0.75 * v ** 1.4) * r.range(0.6, 1.1), c = X + (noise2(y / 14, k) - 0.5) * w * 0.5; let x = c - half; while (x < c + half) { const hw = r.range(5, 11); if (noise2(x / 11 + k, y / 10) > 0.3 + 0.12 * v) { b.at(F.pt(x + hw / 2, y + r.range(-0.7, 0.7), r.range(-0.3, 0.8)), () => hut(b, r, hw, r.range(4, 6.4), r.range(4, 9), hash2(n, k) < calm ? 0.05 : 1.3), F.ry(y) + r.range(-0.07, 0.07)); n++; } x += hw + r.range(0, 2); } if (r.chance(0.6)) { b.set({ mat: MAT.wood, tint: '#57493b', grime: 0.8 }); beam(b, F.pt(c - half - 1, y - 0.3, 3.6), F.pt(c + half + 1, y - 0.3, 3.6), 7, 0.6); } if (r.chance(0.5)) { const p = F.pt(c + r.range(-0.9, 0.9) * half, y + 2.6, 7.6), C = r.pick([SODIUM, TUNG, WARMWHITE]), fk = r.chance(0.12) ? 0.13 : 0; if (hash2(y, k) >= calm) lamp(b, p, 0.9, C, 15, fk); } }
  for (let i = 0; i < w / 7; i++) { b.set({ mat: MAT.rustMetal, tint: '#5a4538', grime: 0.8 }); const x = X + r.range(-0.48, 0.48) * w; beam(b, F.pt(x, Y - r.range(2, h * 0.6), 6), F.pt(x + r.range(-2, 2), Y - h * r.range(0.4, 1) - 6, 0.3), 0.8); }
  L.push({ p: F.pt(X, Y - h * 0.35, 15), w: 90 + n * 9, r: 5 });
}
/** water tanks shouldered onto a ledge */
function tanks(b: GeoBuilder, F: Fr, r: Rng, X: number, Y: number, w: number) {
  for (let x = X - w / 2; x < X + w / 2;) { const R = r.range(2.8, 5.2), h = r.range(6, 12), y = Y + r.range(1, 5), p = F.pt(x + R, y, R + 1.4), q: V3 = [p[0], y + h, p[2]]; b.set({ mat: r.pick([MAT.rustMetal, MAT.paintedMetal, MAT.wood, MAT.paintedMetal]), tint: mulT(hexT(r.pick(['#7a5138', '#8d8674', '#6a5a44', '#59606a', '#9a8f78'])), r.range(0.6, 1.05)), grime: 0.9 }); b.cyl(p, q, R, R, 11); b.cyl(q, [q[0], q[1] + R * 0.42, q[2]], R * 1.04, R * 0.12, 11); b.s.tint = [0.24, 0.17, 0.12]; for (const k of [0.25, 0.7]) b.cyl([p[0], y + h * k, p[2]], [p[0], y + h * k + 0.6, p[2]], R * 1.05, R * 1.05, 11); b.set({ mat: MAT.rustMetal, tint: '#4d3b30' }); for (const e of [-0.7, 0.7]) beam(b, F.pt(x + R + e * R, y - 0.4, 2 * R), F.pt(x + R + e * R, y - 8, 0.2), 0.9); x += 2 * R + r.range(0.4, 5) * (r.chance(0.3) ? 2.4 : 1); }
}
/** pipes that were never in the drawings: up the face, round whatever was in the way, into a hole somebody cut */
function riser(b: GeoBuilder, F: Fr, r: Rng, X: number, y0: number, y1: number) {
  const m = r.int(1, 3), R = r.range(0.9, 1.7), c = mulT(hexT(r.pick(['#7a4d34', '#8d8674', '#5c5a54', '#6a3f2c', '#9a917e'])), r.range(0.55, 1)); let y = y0, x = X; const o = R + 1.1; const at = (k: number, xx: number, yy: number) => F.pt(xx + k * R * 2.7, yy, o); let g = 0;
  while (y < y1 && g++ < 14) { const e = Math.min(y1, y + r.range(26, 62)); for (let k = 0; k < m; k++) { if (k && r.chance(0.12)) continue; b.set({ mat: r.chance(0.6) ? MAT.rustMetal : MAT.paintedMetal, tint: mulT(c, r.range(0.75, 1.15)), grime: 0.9 }); b.cyl(at(k, x, y), at(k, x, e), R, R, 7, { caps: false }); } b.set({ mat: MAT.rustMetal, tint: '#43352b' }); for (let q = y + 8; q < e; q += r.range(15, 26)) beam(b, F.pt(x - R * 1.7, q, o), F.pt(x + (m - 1) * R * 2.7 + R * 1.7, q, o), 2 * R + 1.4, 1.2); y = e; if (r.chance(0.4) && y < y1) { const nx = x + r.sign() * r.range(4, 13); if (Math.abs(nx) < F.len(y) / 2 - 5) { b.set({ mat: MAT.rustMetal, tint: c }); for (let k = 0; k < m; k++) b.cyl(at(k, x, y - R + k * 2.6 * R), at(k, nx, y - R + k * 2.6 * R), R, R, 7); x = nx; } } }
  b.set({ mat: MAT.rustMetal, tint: c }); for (let k = 0; k < m; k++) b.cyl(at(k, x, y), F.pt(x + k * R * 2.7, y + 1, -1), R * 1.1, R * 1.1, 7);
}
/** sheets of whatever was at hand over whatever fell off. On glass: boards, blinds and black holes */
function patches(b: GeoBuilder, F: Fr, f: Face, r: Rng, n: number) {
  const sd = r.next() * 50; for (let i = 0, left = n; i < n * 5 && left > 0; i++) { const y = lerp(f.y0 + 4, f.y1 - 14, r.next()), l = F.len(y) / 2, x = r.range(-0.94, 0.8) * l; if (noise2(x / 26 + sd, y / 55 + sd) < 0.5) continue; left--; const w = Math.min(l - x - 1, r.pick([4.4, 5.6, 8.4, 8.4, 11, 14])), h = Math.min(f.y1 - y - 2, r.pick([4, 7.6, 7.6, 12, 16, 24]) * (f.glass ? 0.7 : 1)); if (w < 3 || h < 3) continue; const hole = r.chance(f.glass ? 0.45 : 0.3);
    if (hole) { b.set({ mat: MAT.concrete, tint: mulT([0.13, 0.12, 0.11], r.range(0.5, 1.2)), grime: 1 }); quad(b, F, x, x + w, y, y + h, 0.45); for (let q = y + 3.8; q < y + h; q += 3.8) { b.set({ mat: MAT.rustMetal, tint: [0.42, 0.33, 0.26] }); beam(b, F.pt(x, q, 0.8), F.pt(x + w, q, 0.8), 0.9); } }
    else { const m = r.pick([MAT.corrugated, MAT.paintedMetal, MAT.hullPlate, MAT.rustMetal, MAT.plaster, MAT.wood]), t = mulT(hexT(r.pick(['#9a917e', '#7a5138', '#5d6066', '#6f6452', '#8c4f36', '#b3a88f', '#4d4a44'])), r.range(0.5, 1.05)); b.set({ mat: m, tint: t, grime: 0.8 }); quad(b, F, x, x + w, y, y + h, 0.9); b.quad(F.pt(x, y, 0), F.pt(x + w, y, 0), F.pt(x + w, y, 0.9), F.pt(x, y, 0.9)); b.set({ mat: MAT.stainedConcrete, tint: [0.12, 0.09, 0.07], grime: 1 }); if (!f.glass) for (let k = 0; k < 2; k++) { const u = x + r.range(0, 0.85) * w, q = r.range(0.8, 2); quad(b, F, u, u + q, y - r.range(8, 34), y, 0.32); } } }
}
/** everything one face carries */
export function age(b: GeoBuilder, f: Face, H: number, part: string, w: Wear, L: Light[]) {
  const F = frame(f), r = new Rng(f.seed), W = F.len((f.y0 + f.y1) / 2); if (W < 16) return;
  patches(b, F, f, r, W * (f.y1 - f.y0) / 1000 * w.patches * (f.glass ? 0.7 : 1)); const n = Math.round(W / 100 * w.risers * (f.glass ? 0.4 : 0.6) * r.range(0.7, 1.4) * clamp((f.y1 - f.y0) / 160, 0.3, 1.4)); for (let i = 0; i < n; i++) { const y0 = lerp(f.y0, f.y1, r.range(0, 0.55)); riser(b, F, r, r.range(-0.42, 0.42) * W, y0, Math.min(f.y1 - 5, y0 + r.range(50, 200))); }
  for (const q of w.work) { const y = q.v * H; if (y < f.y0 || y >= f.y1 || !!q.glass !== f.glass || (q.part && q.part !== part) || (q.e !== undefined && q.e !== f.e)) continue; const near = q.kind === 'shacks' || q.kind === 'tanks' ? f.belts.reduce((a, c) => Math.abs(c - y) < Math.abs(a - y) ? c : a, f.y1) : y, Y = Math.abs(near - y) < 45 ? near : y, l = F.len(Y) / 2, wd = Math.min(q.w, l * 1.9), X = clamp(q.u * l, -l + wd / 2, l - wd / 2);
    if (q.kind === 'bare') bare(b, F, r, X, Y, wd, q.h, L, w.calm); else if (q.kind === 'scaffold') scaffold(b, F, r, X, Y, wd, q.h, L); else if (q.kind === 'shacks') shacks(b, F, r, X, Y - 1, wd, q.h, L, w.calm); else if (q.kind === 'tanks') tanks(b, F, r, X, Y + 2, wd); else if (q.kind === 'risers') { for (let i = 0; i < 3; i++) riser(b, F, r, X + (i - 1) * 7, Y - q.h / 2 + r.range(0, 30), Y + q.h / 2 - r.range(0, 40)); } else patches(b, F, { ...f, y0: Math.max(f.y0, Y - q.h / 2), y1: Math.min(f.y1, Y + q.h / 2) }, r, wd * q.h / 90); }
}
