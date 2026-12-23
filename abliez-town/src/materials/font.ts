/**
 * Our own lettering. Every letter is a skeleton of strokes in a unit box; a FontStyle turns skeletons into weight, contrast and width.
 * The solid shape is a signed distance function (so any style can go into the sign atlas or be traced into outlines for extrusion).
 * TIDEMARK is the city's second script: a waterline with things standing in the air above it and hanging in the sea below it.
 */
import { clamp, lerp } from '../core/rng';
export type P2 = [number, number];
/** end cuts: s square, projecting half a stroke (straight stems) / x run on and get cut flat by the cap or base line (diagonals) / b cut square at the point / r round */
type Cap = 's' | 'x' | 'b' | 'r';
export interface Stroke { pts: P2[]; c0: Cap; c1: Cap; /** 1 = always thick, 0 = always thin, undefined = by direction */ k?: number; closed?: boolean; /** a dot: square block */ dot?: boolean }
type Side = 's' | 'o' | 'd' | 'c' | 't'; // straight, round, diagonal, open, overhang
interface Glyph { w: number; l: Side; r: Side; st: Stroke[]; /** x positions (0..1) of stencil bridges, [x, y0, y1] */ br?: [number, number, number][] }

class Pen {
  p: P2[] = []; constructor(x: number, y: number) { this.p.push([x, y]); }
  get e() { return this.p[this.p.length - 1]; }
  L(x: number, y: number) { this.p.push([x, y]); return this; }
  C(ax: number, ay: number, bx: number, by: number, x: number, y: number, n = 14) { const [x0, y0] = this.e; for (let i = 1; i <= n; i++) { const t = i / n, s = 1 - t; this.p.push([s * s * s * x0 + 3 * s * s * t * ax + 3 * s * t * t * bx + t * t * t * x, s * s * s * y0 + 3 * s * s * t * ay + 3 * s * t * t * by + t * t * t * y]); } return this; }
  /** quarter turn leaving horizontally */ H(x: number, y: number, k = K) { const [a, b] = this.e; return this.C(a + (x - a) * k, b, x, y - (y - b) * k, x, y, 10); }
  /** quarter turn leaving vertically */ V(x: number, y: number, k = K) { const [a, b] = this.e; return this.C(a, b + (y - b) * k, x - (x - a) * k, y, x, y, 10); }
}
let K = 0.5523; // roundness of quarter turns: 0.55 ellipse, 0.7 squarish
const pen = (x: number, y: number) => new Pen(x, y);
const S = (p: Pen, caps = 'ss', k?: number): Stroke => ({ pts: p.p, c0: caps[0] as Cap, c1: caps[1] as Cap, k });
const ln = (a: number, b: number, c: number, d: number, caps = 'ss', k?: number): Stroke => S(pen(a, b).L(c, d), caps, k);
const dot = (x: number, y: number): Stroke => ({ pts: [[x, y], [x, y]], c0: 's', c1: 's', dot: true });
const ring = (cx: number, cy: number, rx: number, ry: number, r = ry): Stroke => { const s = S(pen(cx, cy + ry).H(cx - rx, cy + ry - r).L(cx - rx, cy - ry + r).V(cx, cy - ry).H(cx + rx, cy - ry + r).L(cx + rx, cy + ry - r).V(cx, cy + ry)); s.closed = true; return s; };

/** r = vertical radius of round letters as a share of the cap height (0.5 = full oval, smaller = straight-sided, for condensed faces) */
function skeletons(r: number, k: number): Record<string, Glyph> {
  K = k; const q = Math.min(r, 0.26), R = 1 - r; const g: Record<string, Glyph> = {};
  const G = (c: string, w: number, l: Side, rr: Side, st: Stroke[], br?: [number, number, number][]) => { g[c] = { w, l, r: rr, st, br }; };
  G('A', 0.8, 'd', 'd', [ln(0.5, 1, 0, 0, 'xx', 0), ln(0.5, 1, 1, 0, 'xx', 1), ln(0.17, 0.29, 0.83, 0.29, 'bb')], [[0.5, 0.12, 0.42]]);
  G('B', 0.68, 's', 'o', [ln(0, 0, 0, 1), S(pen(0, 1).L(0.46, 1).H(0.91, 0.765).V(0.46, 0.53).L(0, 0.53), 'sb'), S(pen(0.4, 0.53).L(0.5, 0.53).H(1, 0.265).V(0.5, 0).L(0, 0), 'bs')], [[0.42, -0.1, 1.1]]);
  G('C', 0.74, 'o', 'c', [S(pen(1, 0.71).L(1, Math.max(0.71, R)).V(0.52, 1).H(0, R).L(0, r).V(0.52, 0).H(1, Math.min(0.29, r)).L(1, 0.29), 'bb')], [[0.52, -0.1, 1.1]]);
  G('D', 0.74, 's', 'o', [ln(0, 0, 0, 1), S(pen(0, 1).L(0.4, 1).H(1, R).L(1, r).V(0.4, 0).L(0, 0))], [[0.42, -0.1, 1.1]]);
  G('E', 0.58, 's', 'c', [ln(0, 0, 0, 1), ln(0, 1, 1, 1), ln(0, 0.52, 0.84, 0.52), ln(0, 0, 1, 0)], [[0.36, -0.1, 1.1]]);
  G('F', 0.55, 's', 'c', [ln(0, 0, 0, 1), ln(0, 1, 1, 1), ln(0, 0.49, 0.82, 0.49)], [[0.36, 0.3, 1.1]]);
  G('G', 0.78, 'o', 's', [S(pen(0.99, 0.73).L(0.99, Math.max(0.73, R)).V(0.52, 1).H(0, R).L(0, r).V(0.52, 0).H(1, Math.min(0.3, r)).L(1, 0.44), 'bs'), ln(0.58, 0.44, 1, 0.44, 'bs')], [[0.52, -0.1, 1.1]]);
  G('H', 0.74, 's', 's', [ln(0, 0, 0, 1), ln(1, 0, 1, 1), ln(0, 0.51, 1, 0.51)], [[0.5, 0.3, 0.7]]);
  G('I', 0, 's', 's', [ln(0, 0, 0, 1)]);
  G('J', 0.5, 'c', 's', [S(pen(1, 1).L(1, q + 0.02).V(0.49, 0).H(0, q).L(0, 0.27), 'sb')], [[0.5, -0.1, 0.4]]);
  G('K', 0.7, 's', 'd', [ln(0, 0, 0, 1), ln(0.98, 1, 0, 0.35, 'xb', 0), ln(0.33, 0.57, 1, 0, 'bx', 1)], [[0.24, 0.1, 0.9]]);
  G('L', 0.54, 's', 'c', [ln(0, 0, 0, 1), ln(0, 0, 1, 0)], [[0.4, -0.1, 0.4]]);
  G('M', 0.92, 's', 's', [ln(0, 0, 0, 1, 'ss', 0), ln(0, 1, 0.5, 0, 'xx', 1), ln(1, 1, 0.5, 0, 'xx', 0), ln(1, 0, 1, 1, 'ss', 1)], [[0.5, -0.1, 0.5]]);
  G('N', 0.76, 's', 's', [ln(0, 0, 0, 1, 'ss', 0), ln(0, 1, 1, 0, 'xx', 1), ln(1, 0, 1, 1, 'ss', 0)], [[0.5, 0.2, 0.8]]);
  G('O', 0.8, 'o', 'o', [ring(0.5, 0.5, 0.5, 0.5, r)], [[0.5, -0.1, 1.1]]);
  G('P', 0.64, 's', 'o', [ln(0, 0, 0, 1), S(pen(0, 1).L(0.48, 1).H(1, 0.735).V(0.48, 0.47).L(0, 0.47))], [[0.44, 0.3, 1.1]]);
  G('Q', 0.8, 'o', 'o', [ring(0.5, 0.5, 0.5, 0.5, r), ln(0.6, 0.27, 1.02, -0.05, 'bb')], [[0.44, -0.1, 1.1]]);
  G('R', 0.68, 's', 'd', [ln(0, 0, 0, 1), S(pen(0, 1).L(0.47, 1).H(0.95, 0.745).V(0.47, 0.49).L(0, 0.49)), ln(0.44, 0.49, 1, 0, 'bx', 1)], [[0.42, 0.3, 1.1]]);
  G('S', 0.64, 'c', 'c', [S(pen(0.95, 0.75).L(0.95, 0.765).V(0.5, 1).H(0.035, 0.755).C(0.035, 0.52, 1, 0.53, 1, 0.262).V(0.5, 0).H(0, 0.235).L(0, 0.255), 'bb')], [[0.5, -0.1, 1.1]]);
  G('T', 0.68, 't', 't', [ln(0, 1, 1, 1), ln(0.5, 0, 0.5, 1)]);
  G('U', 0.72, 's', 's', [S(pen(0, 1).L(0, Math.min(r, 0.42)).V(0.5, 0).H(1, Math.min(r, 0.42)).L(1, 1))], [[0.5, -0.1, 0.4]]);
  G('V', 0.78, 'd', 'd', [ln(0, 1, 0.5, 0, 'xx', 1), ln(1, 1, 0.5, 0, 'xx', 0)], [[0.5, -0.1, 0.5]]);
  G('W', 1.14, 'd', 'd', [ln(0, 1, 0.26, 0, 'xx', 1), ln(0.5, 1, 0.26, 0, 'xx', 0), ln(0.5, 1, 0.74, 0, 'xx', 1), ln(1, 1, 0.74, 0, 'xx', 0)], [[0.26, -0.1, 0.5], [0.74, -0.1, 0.5]]);
  G('X', 0.74, 'd', 'd', [ln(0.02, 1, 1, 0, 'xx', 1), ln(0.97, 1, 0, 0, 'xx', 0)], [[0.5, 0.3, 0.7]]);
  G('Y', 0.74, 'd', 'd', [ln(0, 1, 0.5, 0.44, 'xb', 1), ln(1, 1, 0.5, 0.44, 'xb', 0), ln(0.5, 0, 0.5, 0.46)]);
  G('Z', 0.68, 'c', 'c', [ln(0.05, 1, 0.94, 1, 'sx'), ln(0.94, 1, 0.05, 0, 'xx', 1), ln(0.05, 0, 1, 0, 'xs')], [[0.5, 0.2, 0.8]]);
  const r0 = Math.min(r, 0.42);
  G('0', 0.66, 'o', 'o', [ring(0.5, 0.5, 0.5, 0.5, r0)], [[0.5, -0.1, 1.1]]);
  G('1', 0.32, 'c', 's', [ln(1, 0, 1, 1), ln(1, 1, 0, 0.72, 'xb')]);
  G('2', 0.62, 'c', 'c', [S(pen(0.02, 0.7).L(0.02, 0.73).V(0.5, 1).H(0.97, 0.735).C(0.97, 0.5, 0.36, 0.34, 0.05, 0), 'bx'), ln(0.05, 0, 1, 0, 'xs')], [[0.5, -0.1, 1.1]]);
  G('3', 0.63, 'c', 'o', [S(pen(0.03, 0.76).L(0.03, 0.78).V(0.48, 1).H(0.94, 0.765).V(0.46, 0.53), 'bb'), S(pen(0.3, 0.53).L(0.48, 0.53).H(1, 0.265).V(0.48, 0).H(0, 0.235).L(0, 0.255), 'bb')], [[0.48, -0.1, 1.1]]);
  G('4', 0.68, 'd', 's', [ln(0.76, 0, 0.76, 1), ln(0.76, 1, 0.04, 0.25, 'xx', 0), ln(0.04, 0.25, 1, 0.25, 'xs')], [[0.5, 0, 1.1]]);
  G('5', 0.63, 'c', 'o', [ln(0.12, 1, 0.94, 1), ln(0.12, 1, 0.07, 0.5, 'xs'), S(pen(0.07, 0.5).C(0.18, 0.6, 0.34, 0.635, 0.48, 0.635).H(1, 0.315).V(0.48, 0).H(0, 0.23).L(0, 0.25), 'bb')], [[0.5, -0.1, 1.1]]);
  G('6', 0.66, 'o', 'o', [ring(0.5, 0.31, 0.5, 0.31), S(pen(0.93, 0.76).V(0.54, 1).H(0, 0.6).L(0, 0.31), 'bb')], [[0.5, -0.1, 1.1]]);
  G('7', 0.6, 'c', 'd', [ln(0, 1, 0.94, 1, 'sx'), ln(0.94, 1, 0.3, 0, 'xx')]);
  G('8', 0.66, 'o', 'o', [ring(0.5, 0.765, 0.45, 0.235), ring(0.5, 0.265, 0.5, 0.265)], [[0.5, -0.1, 1.1]]);
  G('9', 0.66, 'o', 'o', [ring(0.5, 0.69, 0.5, 0.31), S(pen(0.07, 0.24).V(0.46, 0).H(1, 0.4).L(1, 0.69), 'bb')], [[0.5, -0.1, 1.1]]);
  G('&', 0.86, 'o', 'd', [S(pen(1, 0).L(0.27, 0.62).C(0.12, 0.76, 0.14, 1, 0.42, 1).C(0.72, 1, 0.76, 0.72, 0.5, 0.6).C(0.26, 0.5, 0, 0.44, 0, 0.23).C(0, 0.06, 0.17, 0, 0.36, 0).C(0.68, 0, 0.88, 0.2, 0.94, 0.45), 'xb')], [[0.4, -0.1, 0.3]]);
  G("'", 0, 's', 's', [ln(0, 1, 0, 0.74, 'sb')]); G('.', 0, 's', 's', [dot(0, 0)]); G(',', 0.1, 'c', 's', [dot(1, 0), ln(1, 0.02, 0.35, -0.17, 'bb')]);
  G('!', 0, 's', 's', [ln(0, 1, 0, 0.33, 'sb'), dot(0, 0)]); G('?', 0.56, 'c', 'c', [S(pen(0, 0.72).L(0, 0.74).V(0.48, 1).H(1, 0.745).C(1, 0.54, 0.5, 0.53, 0.5, 0.31), 'bb'), dot(0.5, 0)]);
  G('-', 0.36, 'c', 'c', [ln(0, 0.47, 1, 0.47)]); G('/', 0.42, 'd', 'd', [ln(0, 0, 1, 1, 'xx')]); G(':', 0, 's', 's', [dot(0, 0.02), dot(0, 0.62)]);
  G('+', 0.5, 'c', 'c', [ln(0, 0.47, 1, 0.47, 'bb'), ln(0.5, 0.22, 0.5, 0.72, 'bb')]); G('>', 0.9, 'c', 'd', [ln(0, 0.47, 0.96, 0.47, 'bb'), ln(0.62, 0.8, 1, 0.47, 'bs'), ln(0.62, 0.14, 1, 0.47, 'bs')]); G('<', 0.9, 'd', 'c', [ln(1, 0.47, 0.04, 0.47, 'bb'), ln(0.38, 0.8, 0, 0.47, 'bs'), ln(0.38, 0.14, 0, 0.47, 'bs')]);
  G('^', 0.62, 'd', 'd', [ln(0.5, 0, 0.5, 0.95, 'bb'), ln(0, 0.6, 0.5, 1, 'bs'), ln(1, 0.6, 0.5, 1, 'bs')]);
  return g;
}

// ---------- Tidemark ----------
/** line levels: the waterline sits at mid height; 'air' elements stand on it, 'sea' elements hang from it */
const W0 = 0.46;
type TM = Stroke[];
const flat = (a = 0, b = 1, y = W0): Stroke => ln(a, y, b, y, 'bb');
/** one wave: rises, falls, settles */
const wave = (y = W0, a = 0, b = 1, h = 0.13): Stroke => { const m = (a + b) / 2, d = (b - a) / 4; return S(pen(a, y).C(a + d * 0.7, y, a + d * 0.6, y + h, m - d * 0.35, y + h, 8).C(m + d * 0.6, y + h, m + d * 0.1, y - h * 0.55, m + d * 1.15, y - h * 0.55, 8).C(m + d * 1.6, y - h * 0.55, b - d * 0.3, y, b, y, 6), 'bb'); };
const up = (x: number, y = 1): Stroke => ln(x, W0, x, y, 'bb'), down = (x: number, y = 0): Stroke => ln(x, W0, x, y, 'bb');
/** half hook opening down, like a hull turned over: from (a,y) over to (b,y) */
const capH = (a: number, b: number, y: number, h: number): Stroke => { K = 0.58; return S(pen(a, y).V((a + b) / 2, y + h).H(b, y), 'bb'); };
/** half hook opening right */
const rightH = (x: number, y0: number, y1: number, w: number): Stroke => { K = 0.58; return S(pen(x + w, y1).H(x, (y0 + y1) / 2).V(x + w, y0), 'bb'); };
/** quarter hook opening down-right: leaves the line going down, turns to the right */
const quarter = (x: number, y0: number, w: number, h: number): Stroke => { K = 0.58; return S(pen(x, y0).V(x + w, y0 - h), 'bb'); };
/** quarter hook in the air: rises from the line and bends right */
const quarterUp = (x: number, w: number, h: number): Stroke => { K = 0.58; return S(pen(x, W0).V(x + w, W0 + h), 'bb'); };
export const TIDEMARK: TM[] = [
  /* 0 A */[wave(), down(0.82), dot(0.3, 0.86)],
  /* 1 B */[flat(), up(0.08), capH(0.42, 1, W0, 0.4)],
  /* 2 C K */[flat(0.2), up(0.72), quarter(0.24, W0, 0.6, 0.42)],
  /* 3 D */[flat(), capH(0.1, 0.9, 0.02, 0.3), dot(0.82, 0.84)],
  /* 4 E */[wave(), up(0.86), dot(0.2, 0.1)],
  /* 5 F */[flat(), quarterUp(0.12, 0.6, 0.48), down(0.9, 0.12)],
  /* 6 G */[flat(0, 0.86), rightH(0.3, 0.0, W0, 0.62), up(0.1)],
  /* 7 H */[flat(), up(0.12), up(0.48, 0.8), down(0.88)],
  /* 8 I */[wave(), dot(0.5, 0.9), dot(0.5, 0.06)],
  /* 9 J */[flat(), down(0.14), quarterUp(0.5, 0.5, 0.36)],
  /* 10 L */[flat(0, 1, 0.12), capH(0.36, 1, 0.12, 0.62), dot(0.1, 0.56)],
  /* 11 M */[flat(), capH(0, 0.46, W0, 0.42), capH(0.54, 1, W0, 0.42), down(0.5)],
  /* 12 N */[flat(), capH(0.28, 1, W0, 0.46), down(0.1)],
  /* 13 O */[wave(), capH(0.14, 0.86, 0, 0.3)],
  /* 14 P */[flat(), rightH(0.12, W0, 1, 0.62), down(0.84)],
  /* 15 Q */[flat(), rightH(0.12, W0, 1, 0.62), dot(0.5, 0.1), dot(0.86, 0.1)],
  /* 16 R */[flat(), up(0.5), down(0.12), dot(0.84, 0.84)],
  /* 17 S */[wave(0.84), wave(0.16), down(0.5, 0.2)],
  /* 18 T */[flat(0, 1, 0.12), ln(0.28, 0.12, 0.28, 0.98, 'bb'), dot(0.72, 0.58)],
  /* 19 U */[wave(), up(0.14), up(0.5), dot(0.84, 0.08)],
  /* 20 V W */[flat(), down(0.2), down(0.8), capH(0.2, 0.8, W0, 0.4)],
  /* 21 X */[flat(), up(0.86), down(0.14), dot(0.3, 0.84), dot(0.72, 0.1)],
  /* 22 Y */[wave(), up(0.5), down(0.12), down(0.86, 0.14)],
  /* 23 Z */[flat(0, 1, 0.94), flat(0.24, 1), quarter(0.28, W0, 0.7, 0.44)],
];
const TM_MAP: Record<string, number> = {}; 'A,B,CK,D,E,F,G,H,I,J,L,M,N,O,P,Q,R,S,T,U,VW,X,Y,Z'.split(',').forEach((s, i) => { for (const c of s) TM_MAP[c] = i; });
export const tidemarkIndex = (c: string): number => TM_MAP[c.toUpperCase()] ?? -1;

// ---------- styles ----------
export interface FontStyle {
  name: string;
  /** stroke weight of verticals and horizontals, in cap heights */ v: number; h: number;
  /** width factor, extra letter space, round radius, squareness of rounds */ width: number; track: number; r: number; k: number;
  /** round every stroke end and corner */ round?: boolean; stencil?: number; /** small wedge serifs, in cap heights */ serif?: number; /** forward slant (tangent) */ slant?: number;
}
export const FONTS = {
  /** sign-painter's block: heavy stems, lighter horizontals */
  block: { name: 'block', v: 0.215, h: 0.165, width: 1.06, track: 0.0, r: 0.47, k: 0.58 },
  /** heavy and wide, for big channel letters */
  grot: { name: 'grot', v: 0.2, h: 0.175, width: 1.16, track: 0.02, r: 0.46, k: 0.6 },
  /** tall and narrow, straight-sided */
  condensed: { name: 'condensed', v: 0.145, h: 0.125, width: 0.66, track: 0.01, r: 0.25, k: 0.62 },
  /** thin workmanlike board lettering */
  gothic: { name: 'gothic', v: 0.115, h: 0.1, width: 0.86, track: 0.03, r: 0.4, k: 0.6 },
  /** thick-and-thin signwriter's roman with wedge serifs */
  roman: { name: 'roman', v: 0.155, h: 0.05, width: 1.02, track: 0.05, r: 0.5, k: 0.5523, serif: 0.075 },
  /** soft, friendly, one weight */
  rounded: { name: 'rounded', v: 0.17, h: 0.17, width: 0.98, track: 0.02, r: 0.44, k: 0.6, round: true },
  /** single-line tube */
  neon: { name: 'neon', v: 0.07, h: 0.07, width: 0.96, track: 0.07, r: 0.42, k: 0.58, round: true },
  stencil: { name: 'stencil', v: 0.2, h: 0.17, width: 0.98, track: 0.03, r: 0.36, k: 0.62, stencil: 0.065 },
  /** the film title: very wide, fine, quiet */
  title: { name: 'title', v: 0.062, h: 0.044, width: 1.42, track: 0.42, r: 0.5, k: 0.5523 },
} satisfies Record<string, FontStyle>;
export type FontName = keyof typeof FONTS;
export const TITLE_FONT: FontStyle = FONTS.title;
const skelCache = new Map<string, Record<string, Glyph>>();
const skel = (f: FontStyle) => { const key = f.r + '/' + f.k; let s = skelCache.get(key); if (!s) skelCache.set(key, s = skeletons(f.r, f.k)); return s; };

/** one glyph placed in real units (cap height = 1): strokes with half widths, plus its box */
export interface Shaped { w: number; segs: Seg[]; cuts: [number, number, number, number][]; clip: boolean; strokes: { pts: P2[]; closed: boolean; dot: boolean }[]; round: boolean }
interface Seg { ax: number; ay: number; bx: number; by: number; ra: number; rb: number; /** end planes: cut beyond a / beyond b */ ca: boolean; cb: boolean; /** planes for near-terminal neighbours */ pl?: number[][]; box?: boolean }
const shapeCache = new Map<string, Shaped>();
export function shapeGlyph(ch: string, f: FontStyle): Shaped {
  const key = f.name + f.v + '|' + f.h + '|' + f.width + '|' + ch; const hit = shapeCache.get(key); if (hit) return hit;
  const g = skel(f)[ch] ?? skel(f)['-'], hv = f.v / 2, hh = f.h / 2, W = Math.max(g.w * f.width, 0) + (g.w === 0 ? 0 : 0), Wt = g.w === 0 ? f.v : Math.max(W, f.v * 1.9);
  const X = (u: number) => hv + u * (Wt - 2 * hv), Y = (v: number) => hh + v * (1 - 2 * hh); const segs: Seg[] = [], strokes: Shaped['strokes'] = [];
  const wid = (dx: number, dy: number, k?: number) => { const l = Math.hypot(dx, dy) || 1, s = Math.abs(dy) / l, base = lerp(hh, hv, s * s * (3 - 2 * s)); if (k === undefined || f.serif === undefined) return base; return k ? hv : hh * 1.15; };
  /** the outer edges of other strokes that end at the same point: what a run-on end must be trimmed to (a true mitre) */
  const partners = (st: Stroke, e: number): number[][] => { const p = st.pts[e], far = st.pts[e ? 0 : st.pts.length - 1], out: number[][] = [], F: P2 = [X(far[0]), Y(far[1])], Q: P2 = [X(p[0]), Y(p[1])]; for (const o of g.st) { if (o === st || o.dot || o.closed) continue; const n = o.pts.length; for (const j of [0, n - 1]) if (Math.hypot(o.pts[j][0] - p[0], o.pts[j][1] - p[1]) < 1e-3) { const q = o.pts[j ? n - 2 : 1], dx = X(q[0]) - Q[0], dy = Y(q[1]) - Q[1], l = Math.hypot(dx, dy) || 1; let nx = dy / l, ny = -dx / l; if ((F[0] - Q[0]) * nx + (F[1] - Q[1]) * ny > 0) { nx = -nx; ny = -ny; } const w = wid(dx, dy, o.k); out.push([Q[0] + nx * w, Q[1] + ny * w, nx, ny]); } } return out; };
  for (const st of g.st) {
    let P = st.pts.map(p => [X(p[0]), Y(p[1])] as P2);
    if (st.dot) { const s = Math.max(hv, hh), y = P[0][1] - hh + s; segs.push({ ax: P[0][0], ay: y, bx: P[0][0], by: y, ra: s, rb: s, ca: false, cb: false, box: !f.round }); strokes.push({ pts: [[P[0][0], y], [P[0][0], y]], closed: false, dot: true }); continue; }
    P = P.filter((p, i) => !i || Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 1e-4); strokes.push({ pts: P.map(p => [...p] as P2), closed: !!st.closed, dot: false });
    const n = P.length, solid = !f.round && !st.closed; const dirAt = (i: number): P2 => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)]; return st.closed && (i === 0 || i === n - 1) ? [P[1][0] - P[n - 2][0], P[1][1] - P[n - 2][1]] : [b[0] - a[0], b[1] - a[1]]; };
    const ws = P.map((_, i) => { const d = dirAt(i); return wid(d[0], d[1], st.k); }), first = segs.length;
    if (solid) for (const [i, j, c] of [[0, 1, st.c0], [n - 1, n - 2, st.c1]] as [number, number, Cap][]) { const dx = P[i][0] - P[j][0], dy = P[i][1] - P[j][1], l = Math.hypot(dx, dy) || 1, e = c === 's' ? (Math.abs(dx) > Math.abs(dy) ? hv : hh) : c === 'x' ? 3 * ws[i] : 0; P[i] = [P[i][0] + dx / l * e, P[i][1] + dy / l * e]; }
    for (let i = 0; i + 1 < n; i++) segs.push({ ax: P[i][0], ay: P[i][1], bx: P[i + 1][0], by: P[i + 1][1], ra: ws[i], rb: ws[i + 1], ca: solid && n === 2, cb: solid && n === 2 });
    if (solid) for (const e of [0, 1]) { // flat cut, also for neighbours close to the end so their round joints do not poke through
      const i = e ? n - 1 : 0, j = e ? n - 2 : 1, dx = P[i][0] - P[j][0], dy = P[i][1] - P[j][1], l = Math.hypot(dx, dy) || 1, pl = (e ? st.c1 : st.c0) === 'x' ? partners(st, e ? st.pts.length - 1 : 0) : []; if (n > 2) pl.push([P[i][0], P[i][1], dx / l, dy / l]); let run = 0;
      if (pl.length) for (let s = 0; s < n - 1 && run < ws[i] * 1.2; s++) { const q = segs[first + (e ? n - 2 - s : s)]; run += Math.hypot(q.ax - q.bx, q.ay - q.by); (q.pl ??= []).push(...pl); }
    }
  }
  const cuts: Shaped['cuts'] = []; if (f.stencil && g.br) for (const [x, y0, y1] of g.br) cuts.push([X(x), f.stencil / 2, y0, y1]);
  if (f.serif) for (const st of g.st) if (!st.dot && !st.closed) for (const e of [0, st.pts.length - 1]) { // small wedge serifs on free stem feet and heads, beaks on free arms
    const s = f.serif, p = st.pts[e], q = st.pts[e ? e - 1 : 1], cap = e ? st.c1 : st.c0, shared = g.st.some(o => o !== st && [o.pts[0], o.pts[o.pts.length - 1]].some(r => Math.hypot(r[0] - p[0], r[1] - p[1]) < 1e-3)), dx = Math.abs(p[0] - q[0]) * Wt, dy = Math.abs(p[1] - q[1]), x = X(p[0]), y = Y(p[1]);
    if (dy > dx * 0.8 && (p[1] === 0 || p[1] === 1) && cap !== 'b' && !(shared && 'AVWZMN247'.includes(ch) && !(ch === 'M' || ch === 'N' ? st.k === (ch === 'N' ? 0 : 1) && p[1] === 0 || p[0] === 0 : false))) { const w = wid(dx, dy, st.k) + s, sy = p[1] ? -1 : 1; segs.push({ ax: x - w, ay: y, bx: x + w, by: y, ra: hh, rb: hh, ca: true, cb: true }); for (const k of [-1, 1]) segs.push({ ax: x + k * (w - s * 1.05), ay: y + sy * s * 0.62, bx: x + k * (w - s * 0.25), by: y, ra: hh * 0.55, rb: hh * 0.7, ca: false, cb: false }); }
    else if (dx > dy * 2 && cap === 's' && !shared && 'EFLTZ257'.includes(ch) && (p[0] > 0.7 || ch === 'T' || p[1] === 1)) { const mid = p[1] > 0.1 && p[1] < 0.9, up = p[1] > 0.5 ? -1 : 1, xe = x + (p[0] > 0.5 ? hv - hh * 1.1 : -hv + hh * 1.1); if (mid) segs.push({ ax: xe, ay: y - s, bx: xe, by: y + s, ra: hh, rb: hh, ca: true, cb: true }); else { segs.push({ ax: xe, ay: y - up * hh, bx: xe, by: y + up * s * 2.1, ra: hh * 1.1, rb: hh * 0.7, ca: true, cb: true }); segs.push({ ax: xe - (p[0] > 0.5 ? 1 : -1) * s, ay: y, bx: xe, by: y + up * s, ra: hh * 0.6, rb: hh * 0.6, ca: false, cb: false }); } }
  }
  const out: Shaped = { w: Wt, segs, cuts, clip: !f.round && !',Q/'.includes(ch), strokes, round: !!f.round }; shapeCache.set(key, out); return out;
}
/** signed distance to a glyph, negative inside. Cap height 1, origin bottom-left */
export function sdGlyph(s: Shaped, x: number, y: number): number {
  let d = 9;
  for (const q of s.segs) {
    const ex = q.bx - q.ax, ey = q.by - q.ay, L2 = ex * ex + ey * ey, px = x - q.ax, py = y - q.ay; let e: number;
    if (q.box) { const qx = Math.abs(px) - q.ra, qy = Math.abs(py) - q.ra; e = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0); }
    else if (q.ca && q.cb) { const L = Math.sqrt(L2) || 1, tx = ex / L, ty = ey / L, a = px * tx + py * ty, b = Math.abs(px * ty - py * tx), w = lerp(q.ra, q.rb, clamp(a / L)), qx = Math.abs(a - L / 2) - L / 2, qy = b - w; e = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0); }
    else { const t = L2 > 1e-12 ? clamp((px * ex + py * ey) / L2) : 0; e = Math.hypot(px - ex * t, py - ey * t) - lerp(q.ra, q.rb, t); }
    if (q.pl) for (const c of q.pl) { const k = (x - c[0]) * c[2] + (y - c[1]) * c[3]; if (k > e) e = k; }
    if (e < d) d = e;
  }
  if (s.clip) d = Math.max(d, -y, y - 1);
  for (const c of s.cuts) if (y > c[2] - 0.02 && y < c[3] + 0.02) d = Math.max(d, c[1] - Math.abs(x - c[0]));
  return d;
}
const tmCache = new Map<string, Shaped>();
export function shapeTidemark(i: number, weight = 0.12): Shaped {
  const key = i + '/' + weight; const hit = tmCache.get(key); if (hit) return hit; const h = weight / 2, m = (v: number) => h + v * (1 - weight), segs: Seg[] = [], strokes: Shaped['strokes'] = [];
  for (const st of TIDEMARK[i]) { const P = st.pts.map(p => [m(p[0]), m(p[1])] as P2), n = P.length; strokes.push({ pts: P, closed: false, dot: !!st.dot }); if (st.dot) { segs.push({ ax: P[0][0], ay: P[0][1], bx: P[0][0], by: P[0][1], ra: h * 1.25, rb: h * 1.25, ca: false, cb: false, box: true }); continue; }
    for (const e of [0, n - 1]) { const o = e ? n - 2 : 1, dx = P[e][0] - P[o][0], dy = P[e][1] - P[o][1], l = Math.hypot(dx, dy) || 1; P[e] = [P[e][0] + dx / l * h, P[e][1] + dy / l * h]; }
    const f0 = segs.length; for (let j = 0; j + 1 < n; j++) segs.push({ ax: P[j][0], ay: P[j][1], bx: P[j + 1][0], by: P[j + 1][1], ra: h, rb: h, ca: n === 2, cb: n === 2 });
    if (n > 2) for (const e of [0, n - 1]) { const o = e ? n - 2 : 1, dx = P[e][0] - P[o][0], dy = P[e][1] - P[o][1], l = Math.hypot(dx, dy) || 1; let run = 0; for (let s = 0; s < n - 1 && run < h * 1.3; s++) { const q = segs[f0 + (e ? n - 2 - s : s)]; run += Math.hypot(q.ax - q.bx, q.ay - q.by); (q.pl ??= []).push([P[e][0], P[e][1], dx / l, dy / l]); } } }
  const out: Shaped = { w: 1, segs, cuts: [], clip: false, strokes, round: false }; tmCache.set(key, out); return out;
}

// ---------- setting text ----------
const BEAR: Record<Side, number> = { s: 0.5, o: 0.3, d: 0.06, c: 0.32, t: 0.12 };
const KERN: Record<string, number> = { AV: -.09, VA: -.09, AT: -.09, TA: -.09, AY: -.1, YA: -.1, AW: -.06, WA: -.06, LT: -.12, LY: -.13, LV: -.11, LW: -.07, PA: -.1, FA: -.08, TO: -.03, OT: -.03, YO: -.04, OY: -.04, RT: -.02, RY: -.03, RV: -.02, "L'": -.14, 'P.': -.12, 'F.': -.1, 'T.': -.1, 'V.': -.1, 'Y.': -.11, 'Y,': -.11, 'T,': -.1, KO: -.03, DA: -.03, AD: -.0, OA: -.03, AO: -.03, TT: .03, AC: -.03, AG: -.03, LO: -.02, 'A-': -.02, "Y'": -.02 };
export interface Placed { ch: string; x: number; y: number; w: number; shape: Shaped; tide?: number }
export interface TextOpts { font?: FontStyle | FontName; /** cap height in metres */ height?: number; track?: number; align?: 'left' | 'center'; vertical?: boolean; tidemark?: boolean; weight?: number }
export const cleanText = (t: string) => t.toUpperCase().replace(/[\u2018\u2019\u0060]/g, "'").replace(/[\u2013\u2014]/g, '-').replace(/[\u2192]/g, '>').replace(/[\u2190]/g, '<').replace(/[\u2191]/g, '^');
/** lay text out with cap height 1; returns glyph boxes (origin bottom-left of the line) */
export function layoutText(text: string, o: TextOpts = {}): { glyphs: Placed[]; width: number; height: number } {
  const f: FontStyle = typeof o.font === 'string' ? FONTS[o.font] : o.font ?? FONTS.block, T = cleanText(text), out: Placed[] = []; const sk = skel(f);
  if (o.tidemark) { let x = 0; const w = o.weight ?? 0.12, gap = 0.3; let y = 0; for (const c of T) { const i = tidemarkIndex(c); if (c === ' ') { o.vertical ? y -= 0.6 : x += 0.6; continue; } if (i < 0) { if (/[0-9]/.test(c)) { const s = shapeGlyph(c, FONTS.gothic); out.push({ ch: c, x: o.vertical ? (1 - s.w) / 2 : x, y, w: s.w, shape: s }); o.vertical ? y -= 1.34 : x += s.w + gap; } continue; } out.push({ ch: c, x: o.vertical ? 0 : x, y, w: 1, shape: shapeTidemark(i, w), tide: i }); o.vertical ? y -= 1.36 : x += 1 + gap; } if (o.vertical) { const h = -y - 0.36 + 0; for (const g of out) g.y += h - 1 + 0; return { glyphs: out, width: 1, height: h }; } return { glyphs: out, width: Math.max(0.001, x - gap), height: 1 }; }
  const sp = (0.13 + f.v * 0.62) * (0.6 + 0.4 * Math.min(1.3, f.width)) + (o.track ?? 0) + f.track;
  if (o.vertical) { let y = 0, mw = 0; const step = 1.24 + (o.track ?? 0); for (const c of T) { if (c === ' ') { y -= 0.5; continue; } const s = shapeGlyph(c, f); out.push({ ch: c, x: -s.w / 2, y, w: s.w, shape: s }); y -= step; mw = Math.max(mw, s.w); } const h = -y - (step - 1); for (const g of out) { g.y += h - 1; g.x += mw / 2; } return { glyphs: out, width: mw, height: h }; }
  let x = 0, prev = ''; for (const c of T) {
    if (c === ' ') { x += 0.2 + 0.16 * f.width + sp * 0.5 + f.track * 0.8 + (o.track ?? 0) * 0.8; prev = ''; continue; } const g = sk[c]; if (!g) continue; const s = shapeGlyph(c, f);
    if (prev) x += sp * 2 * (BEAR[sk[prev].r] + BEAR[g.l]) * 0.5 + (f.serif ? ((sk[prev].r === 's' || sk[prev].r === 'd' ? 1 : 0) + (g.l === 's' || g.l === 'd' ? 1 : 0)) * f.serif * 0.8 : 0) + (o.track ?? 0) * 0.5 + f.track * 0.5 + (KERN[prev + c] ?? 0) * f.width; else if (x > 0) x += sp * BEAR[g.l];
    if (!prev && out.length === 0) x = 0; out.push({ ch: c, x, y: 0, w: s.w, shape: s }); x += s.w; prev = c;
  }
  return { glyphs: out, width: Math.max(0.001, x), height: 1 };
}

// ---------- outlines ----------
export interface Outline { outer: P2[]; holes: P2[][] }
const area = (p: P2[]) => { let a = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; a += p[i][0] * q[1] - q[0] * p[i][1]; } return a / 2; };
const inside = (p: P2, r: P2[]) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > p[1]) !== (r[j][1] > p[1]) && p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
function simplify(p: P2[], tol: number): P2[] {
  const n = p.length; if (n < 8) return p; const keep = new Uint8Array(n); let far = 0, fd = 0; for (let i = 1; i < n; i++) { const d = Math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1]); if (d > fd) { fd = d; far = i; } } keep[0] = keep[far] = 1;
  const go = (a: number, b: number) => { const A = p[a], B = p[b % n], dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy) || 1e-9; let m = 0, mi = -1; for (let i = a + 1; i < b; i++) { const d = Math.abs((p[i][0] - A[0]) * dy - (p[i][1] - A[1]) * dx) / l; if (d > m) { m = d; mi = i; } } if (m > tol && mi > 0) { keep[mi] = 1; go(a, mi); go(mi, b); } }; go(0, far); go(far, n); return p.filter((_, i) => keep[i]);
}
const outCache = new Map<string, Outline[]>();
/** trace a glyph (grown by `grow`) into polygons with holes, cap height 1 */
export function glyphOutlines(s: Shaped, id: string, grow = 0, res = 72, tol = 0.0035): Outline[] {
  const key = id + '|' + grow + '|' + res; const hit = outCache.get(key); if (hit) return hit; const m = 0.12 + grow, x0 = -m, y0 = -m - 0.12, nx = Math.ceil((s.w + 2 * m) * res) + 1, ny = Math.ceil((1.12 + 2 * m) * res) + 1, F = new Float32Array(nx * ny);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const v = sdGlyph(s, x0 + i / res, y0 + j / res) - grow; F[j * nx + i] = v === 0 ? 1e-7 : v; }
  const next = new Map<number, number>(), pos = new Map<number, P2>(); const E = (i: number, j: number, v: number) => (j * nx + i) * 2 + v; // edge id: v0 = horizontal, 1 = vertical
  const pt = (i: number, j: number, v: number) => { const e = E(i, j, v); if (!pos.has(e)) { const a = F[j * nx + i], b = v ? F[(j + 1) * nx + i] : F[j * nx + i + 1], t = a / (a - b); pos.set(e, [x0 + (i + (v ? 0 : t)) / res, y0 + (j + (v ? t : 0)) / res]); } return e; };
  for (let j = 0; j + 1 < ny; j++) for (let i = 0; i + 1 < nx; i++) { const a = F[j * nx + i] < 0, b = F[j * nx + i + 1] < 0, c = F[(j + 1) * nx + i + 1] < 0, d = F[(j + 1) * nx + i] < 0, k = (a ? 1 : 0) | (b ? 2 : 0) | (c ? 4 : 0) | (d ? 8 : 0); if (!k || k === 15) continue; const B = () => pt(i, j, 0), R = () => pt(i + 1, j, 1), T = () => pt(i, j + 1, 0), L = () => pt(i, j, 1), go = (p: number, q: number) => next.set(p, q); // inside on the left
    switch (k) { case 1: go(B(), L()); break; case 2: go(R(), B()); break; case 3: go(R(), L()); break; case 4: go(T(), R()); break; case 5: go(B(), L()); go(T(), R()); break; case 6: go(T(), B()); break; case 7: go(T(), L()); break; case 8: go(L(), T()); break; case 9: go(B(), T()); break; case 10: go(R(), B()); go(L(), T()); break; case 11: go(R(), T()); break; case 12: go(L(), R()); break; case 13: go(B(), R()); break; case 14: go(L(), B()); break; } }
  const rings: P2[][] = []; while (next.size) { const s0 = next.keys().next().value as number; let e = s0; const r: P2[] = []; for (let g = 0; g < 1e5; g++) { r.push(pos.get(e)!); const n = next.get(e); next.delete(e); if (n === undefined || n === s0) break; e = n; } if (r.length > 5) rings.push(simplify(r, tol)); }
  const outs: Outline[] = rings.filter(r => area(r) > 1e-5).map(r => ({ outer: r, holes: [] })); for (const r of rings) if (area(r) < -1e-5) { const o = outs.find(o => inside(r[0], o.outer)); if (o) o.holes.push(r); } outCache.set(key, outs); return outs;
}
export interface TextShape { width: number; height: number; /** centrelines, metres */ polylines: { pts: P2[]; closed: boolean; glyph: number }[]; /** filled shapes, metres */ outlines: Outline[]; glyphs: { ch: string; x: number; y: number; w: number }[] }
/** Text as centrelines and as filled outlines, in metres. Origin: centre of the block (align 'left': left end of the baseline). */
export function strokeText(text: string, o: TextOpts & { outlines?: boolean; grow?: number; res?: number } = {}): TextShape {
  const h = o.height ?? 1, f = typeof o.font === 'string' ? FONTS[o.font] : o.font ?? FONTS.block, L = layoutText(text, o), ox = o.align === 'left' ? 0 : -L.width / 2, oy = o.align === 'left' ? 0 : -L.height / 2; const polylines: TextShape['polylines'] = [], outlines: Outline[] = [];
  L.glyphs.forEach((g, i) => { const m = (p: P2): P2 => [(p[0] + g.x + ox) * h, (p[1] + g.y + oy) * h]; for (const s of g.shape.strokes) polylines.push({ pts: s.pts.map(m), closed: s.closed, glyph: i }); if (o.outlines ?? true) for (const q of glyphOutlines(g.shape, g.tide !== undefined ? 'tm' + g.tide + (o.weight ?? .12) : f.name + g.ch, (o.grow ?? 0), o.res)) outlines.push({ outer: q.outer.map(m), holes: q.holes.map(r => r.map(m)) }); });
  return { width: L.width * h, height: L.height * h, polylines, outlines, glyphs: L.glyphs.map(g => ({ ch: g.ch, x: (g.x + ox) * h, y: (g.y + oy) * h, w: g.w * h })) };
}
