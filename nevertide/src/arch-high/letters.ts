/** Giant stencil capitals painted on concrete: a dozen letters from straight strokes with stencil bridges. Unit height, subdivided so the paint can wear off with the wall's own stains. */
import type { GeoBuilder } from '../core/kit';
import type { P2, T3 } from './util';
const S = 0.17, W = 0.62; type Q4 = [P2, P2, P2, P2];
const r = (x0: number, y0: number, x1: number, y1: number): Q4 => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const c = 0.15, L = r(0, c, S, 1 - c), Rt = r(W - S, c, W, 1 - c), g = 0.035, m = W / 2;
const top = [r(c, 1 - S, m - g, 1), r(m + g, 1 - S, W - c, 1)], bot = [r(c, 0, m - g, S), r(m + g, 0, W - c, S)];
const tl: Q4 = [[0, 1 - c], [S, 1 - c - 0.01], [c + 0.03, 1 - S], [c, 1]], tr: Q4 = [[W - S, 1 - c - 0.01], [W, 1 - c], [W - c, 1], [W - c - 0.03, 1 - S]], bl: Q4 = [[c, 0], [c + 0.03, S], [S, c + 0.01], [0, c]], br: Q4 = [[W - c - 0.03, S], [W - c, 0], [W, c], [W - S, c + 0.01]];
const G: Record<string, Q4[]> = {
  O: [L, Rt, ...top, ...bot, tl, tr, bl, br],
  G: [L, ...top, ...bot, tl, tr, bl, br, r(W - S, c, W, 0.46), r(m + 0.02, 0.46 - S * 0.85, W - S - 0.02, 0.46), r(W - S, 0.76, W, 1 - c)],
  D: [r(0, 0, S, 1), r(S + g, 1 - S, W - c, 1), r(S + g, 0, W - c, S), Rt, tr, br],
  H: [r(0, 0, S, 1), r(W - S, 0, W, 1), r(S + g, 0.42, W - S - g, 0.42 + S)],
  L: [r(0, 0, S, 1), r(S + g, 0, W, S)], T: [r(0, 1 - S, m - S / 2 - g, 1), r(m + S / 2 + g, 1 - S, W, 1), r(m - S / 2, 0, m + S / 2, 1)],
  E: [r(0, 0, S, 1), r(S + g, 1 - S, W, 1), r(S + g, 0.42, W * 0.86, 0.42 + S), r(S + g, 0, W, S)],
  A: [[[0, 0], [S, 0], [m - 0.01, 1], [m - S * 0.6, 1]], [[W - S, 0], [W, 0], [m + S * 0.6, 1], [m + 0.01, 1]], r(m - 0.12, 0.24, m + 0.12, 0.24 + S * 0.85)],
  S: [...top, ...bot, tl, br, r(0, 0.56, S, 1 - c), r(W - S, c, W, 0.44), r(W - S, 0.76, W, 1 - c), tr, bl, r(0, c, S, 0.24), [[0, 0.56], [S, 0.5], [W, 0.44], [W - S, 0.5]], [[0.03, 0.46], [W - S, 0.42], [W - 0.03, 0.54], [S, 0.58]]],
  '7': [r(0, 1 - S, W, 1), [[0.12, 0], [0.12 + S * 1.08, 0], [W, 1 - S - 0.02], [W - S * 1.12, 1 - S - 0.02]]],
  '8': [...top, ...bot, tl, tr, bl, br, r(0, c, S, 0.44), r(0, 0.58, S, 1 - c), r(W - S, c, W, 0.44), r(W - S, 0.58, W, 1 - c), r(S * 0.7, 0.43, W - S * 0.7, 0.43 + S * 0.85)],
  '6': [...top, ...bot, tl, tr, bl, br, L, r(W - S, c, W, 0.46), r(W - S, 0.76, W, 1 - c), r(S + g, 0.44, W - S * 0.6, 0.44 + S * 0.9)],
};
export const textWidth = (t: string, h: number) => (t.length * (W + 0.17) - 0.17) * h;
/** left edge at x, baseline y. zf gives the surface depth at height y; paint(x, y) returns the tint at that spot */
export function stencil(b: GeoBuilder, text: string, x: number, y: number, h: number, zf: (x: number, y: number) => number, paint: (x: number, y: number) => T3, cell = 5) {
  for (const ch of text) {
    for (const q of G[ch] ?? []) {
      const P = q.map(p => [x + p[0] * h, y + p[1] * h] as P2), nu = Math.max(1, Math.round(Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]) / cell)), nv = Math.max(1, Math.round(Math.hypot(P[3][0] - P[0][0], P[3][1] - P[0][1]) / cell)), id: number[][] = [];
      for (let j = 0; j <= nv; j++) { const row: number[] = []; for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, X = (P[0][0] * (1 - u) + P[1][0] * u) * (1 - v) + (P[3][0] * (1 - u) + P[2][0] * u) * v, Y = (P[0][1] * (1 - u) + P[1][1] * u) * (1 - v) + (P[3][1] * (1 - u) + P[2][1] * u) * v; b.s.tint = paint(X, Y); row.push(b.vert([X, Y, zf(X, Y)], [0, 0.05, 1], X, Y)); } id.push(row); }
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { b.tri(id[j][i], id[j][i + 1], id[j + 1][i + 1]); b.tri(id[j][i], id[j + 1][i + 1], id[j + 1][i]); }
    }
    x += (W + 0.17) * h;
  }
}
