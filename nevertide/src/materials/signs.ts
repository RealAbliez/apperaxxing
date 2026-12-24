/** Signs with real depth. API in docs/ARCHITECTURE.md; every option is explained in README.md. Local frame: centred on the origin, facing +Z, wall at z = 0. */
import type { CityContext, RGB, ShotId, V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE, lin } from '../core/canon';
import { Rng, clamp, hashStr } from '../core/rng';
import { FONTS, cleanText, glyphOutlines, layoutText, type FontName, type FontStyle } from './font';
import { SignAtlas, ledBitmap, type Bar, type Face, type Line } from './signAtlas';
export { strokeText, TITLE_FONT, FONTS, tidemarkIndex } from './font';
export type SignStyle = 'neon' | 'channel' | 'lightbox' | 'blade' | 'led' | 'painted' | 'enamel' | 'stencil' | 'poster' | 'sticker';
export interface SignOpts {
  text: string; style: SignStyle; height: number; color?: string; face?: string; vertical?: boolean; tidemark?: boolean | string; sub?: string;
  bracket?: 'wall' | 'arm' | 'hang' | 'roof' | 'none'; double?: boolean; power?: number; flicker?: number; light?: boolean; key?: boolean; shots: ShotId[];
  /** extras (optional): lettering, damage 0..1, box depth in metres, second colour, no backing panel */
  font?: FontName; age?: number; depth?: number; color2?: string; panel?: boolean; seed?: number;
}
/** sign-bucket kinds, aAux.z */
export const SIGN_KIND = { plain: 0, lightbox: 1, channel: 2, led: 3, painted: 4, enamel: 5, poster: 6, sticker: 7, decal: 8 } as const;
const DEFAULT_FONT: Record<SignStyle, FontName[]> = { neon: ['neon'], channel: ['grot', 'block', 'rounded'], lightbox: ['block', 'condensed', 'rounded', 'gothic'], blade: ['block', 'condensed', 'rounded'], led: ['block'], painted: ['block', 'roman', 'condensed'], enamel: ['condensed', 'gothic', 'block'], stencil: ['stencil'], poster: ['condensed', 'block', 'roman'], sticker: ['block', 'condensed'] };
const luma = (h: string) => { const c = lin(h); return c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722; };
const mix3 = (a: RGB, b: RGB, t: number): RGB => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
let own: SignAtlas | null = null;
export const atlasOf = (ctx: CityContext): SignAtlas => (ctx.materials as unknown as { signs?: SignAtlas }).signs ?? (own ??= new SignAtlas());

/** arrange main line(s), sub line and Tidemark. Metres, origin bottom-left of the content box (no margins) */
function compose(o: SignOpts, font: FontStyle, subFont: FontStyle) {
  const h = o.height, rows = cleanText(o.text).split(/[|\n]/), lines: Line[] = [], tide = o.tidemark ? cleanText(typeof o.tidemark === 'string' ? o.tidemark : o.text).replace(/[|\n]/g, ' ') : ''; let W = 0, H = 0;
  if (o.vertical) {
    const L = rows.map(r => layoutText(r, { font, vertical: true })), gap = 0.45 * h; let x = 0; H = Math.max(...L.map(l => l.height)) * h; const th = tide ? Math.min(0.62 * h, H / (layoutText(tide, { tidemark: true, vertical: true }).height)) : 0;
    if (tide) { const t = layoutText(tide, { tidemark: true, vertical: true }); lines.push({ text: tide, font, x: 0, y: H - t.height * th, h: th, ch: 1, tide: true, vertical: true }); x = th + gap * 0.8; }
    rows.forEach((r, i) => { lines.push({ text: r, font, x, y: H - L[i].height * h, h, ch: 0, vertical: true }); x += L[i].width * h + gap; }); W = x - gap;
    if (o.sub) { const s = layoutText(o.sub, { font: subFont }), sh = Math.min(0.4 * h, W / s.width); lines.forEach(l => l.y += sh * 2); H += sh * 2; lines.push({ text: cleanText(o.sub), font: subFont, x: (W - s.width * sh) / 2, y: 0, h: sh, ch: 1 }); }
  } else {
    const L = rows.map(r => layoutText(r, { font })); W = Math.max(...L.map(l => l.width)) * h; const parts: (() => void)[] = []; let y = 0; const sub = o.sub ? layoutText(o.sub, { font: subFont }) : null;
    if (sub) { const sh = Math.min(0.42 * h, W * 1.0 / sub.width), tr = 0; lines.push({ text: cleanText(o.sub!), font: subFont, x: (W - sub.width * sh) / 2, y: 0, h: sh, ch: 1, track: tr }); y = sh + 0.42 * h; }
    for (let i = rows.length - 1; i >= 0; i--) { lines.push({ text: rows[i], font, x: (W - L[i].width * h) / 2, y, h, ch: 0 }); y += h * 1.42; } y -= h * 0.42;
    if (tide) { const t = layoutText(tide, { tidemark: true }), th = Math.min(0.5 * h, W / t.width); y += 0.42 * h; lines.push({ text: tide, font, x: (W - t.width * th) / 2, y, h: th, ch: 1, tide: true }); y += th; } H = y; void parts;
  }
  return { lines, W, H };
}
/** small steel transformer or junction box with a conduit that goes into the wall */
function feed(b: GeoBuilder, r: Rng, from: V3, s: number, wall = 0) {
  b.with({ cls: 'surface', mat: MAT.paintedMetal, tint: r.pick(['#5A5F5E', '#6B6A60', '#3E4A4A']), grime: 0.7 }, () => { const x = from[0] + r.sign() * s * 0.2, y = from[1] - s * 0.4; b.box([x, y, wall + 0.05], [0.16, 0.22, 0.1], { bevel: 0.008 }); b.with({ mat: MAT.rubber, tint: '#2A2A2A' }, () => { b.tube([from, [from[0] + (x - from[0]) * 0.3, from[1] - 0.05, wall + 0.05], [x, y + 0.2, wall + 0.06], [x, y + 0.1, wall + 0.06]], 0.009, 5); b.tube([[x + 0.03, y - 0.1, wall + 0.05], [x + 0.03, y - 0.3, wall + 0.03], [x + 0.05 * r.sign(), y - 0.6 - r.next() * 0.8, wall + 0.015]], 0.011, 5, { caps: true }); }); });
}
/** L-brackets, arms, chains or roof frame. (w,h) of the body, zf = its back plane */
function mount(b: GeoBuilder, r: Rng, kind: string, w: number, h: number, zb: number, d: number) {
  b.with({ cls: 'surface', mat: MAT.paintedMetal, tint: '#3A3D3D', grime: 0.85, flags: 0 }, () => {
    if (kind === 'wall') { const n = Math.max(2, Math.round(w / 1.2)); for (let i = 0; i < n; i++) for (const s of [-1, 1]) { const x = -w / 2 + w * (i + 0.5) / n; if (zb > 0.03) b.box([x, s * h * 0.34, zb / 2], [0.05, 0.05, zb], { bevel: 0.004, omit: 'z' }); b.box([x, s * h * 0.34, 0.005], [0.12, 0.1, 0.01]); } }
    if (kind === 'hang') for (const s of [-1, 1]) { const x = s * w * 0.4; b.tube([[x, h / 2, zb + d / 2], [x, h / 2 + 0.35 + 0.4 * h, zb + d / 2]], 0.008, 5); b.box([x, h / 2 + 0.012, zb + d / 2], [0.07, 0.024, Math.min(d, 0.08)], { bevel: 0.004 }); }
    if (kind === 'roof') { const n = Math.max(2, Math.round(w / 1.6)); for (let i = 0; i < n; i++) { const x = -w / 2 + w * (i + 0.5) / n, y0 = -h / 2 - 0.9 - 0.25 * h; b.tube([[x, y0, zb - 0.03], [x, h * 0.42, zb - 0.03]], 0.032, 6); b.tube([[x, h * 0.25, zb - 0.05], [x, y0, zb - 0.6 - 0.45 * h]], 0.026, 5); b.box([x, y0 + 0.02, zb - 0.3 - 0.22 * h], [0.09, 0.05, 0.8 + 0.5 * h], { bevel: 0.006 }); } for (const y of [-0.3, 0.3]) b.tube([[-w * 0.49, y * h, zb - 0.03], [w * 0.49, y * h, zb - 0.03]], 0.024, 5); b.tube([[-w * 0.45, -h / 2 - 0.8, zb - 0.03], [0, h * 0.3, zb - 0.05], [w * 0.45, -h / 2 - 0.8, zb - 0.03]], 0.014, 4); }
  });
}
export function addSign(b: GeoBuilder, ctx: CityContext, o: SignOpts): { width: number; height: number } {
  const st = o.style; if (st === 'channel' && o.bracket === 'arm') o = { ...o, bracket: 'wall' }; const seed = o.seed ?? (hashStr(o.text + st) % 9973) / 10, r = new Rng(hashStr(o.text + '|' + st + '|' + (o.seed ?? ''))), atlas = atlasOf(ctx), h = o.height, age = o.age ?? 0.5;
  const vertical = o.vertical ?? st === 'blade', opts = { ...o, vertical }, fname = o.font ?? DEFAULT_FONT[st][hashStr(o.text) % DEFAULT_FONT[st].length], font: FontStyle = FONTS[fname], subFont: FontStyle = st === 'neon' ? FONTS.neon : fname === 'roman' ? FONTS.roman : fname === 'condensed' ? FONTS.gothic : FONTS.condensed;
  const bracket = o.bracket ?? (st === 'blade' ? 'arm' : st === 'painted' || st === 'stencil' || st === 'poster' || st === 'sticker' ? 'none' : 'wall'), P = o.power ?? 1, fl = o.flicker ?? 0, col = o.color ?? (st === 'neon' || st === 'channel' || st === 'led' ? PALETTE.sodium : PALETTE.rustRed); const { lines, W, H } = compose(opts, font, subFont);
  let bw = W, bh = H, emit = 0, lc: RGB = lin(col), zf = 0.1; // outer size, emitted power estimate, its colour, front plane
  const quad = (x0: number, y0: number, x1: number, y1: number, z: number, uv: (x: number, y: number) => [number, number], flip = false) => { const i = (flip ? [[x1, y0], [x0, y0], [x0, y1], [x1, y1]] : [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]).map(([x, y]) => { const t = uv(x, y); return b.vert([x, y, z], [0, 0, flip ? -1 : 1], t[0], t[1]); }); b.tri(i[0], i[1], i[2]); b.tri(i[0], i[2], i[3]); };
  /** full rectangular face from the atlas */
  const faceQuad = (id: number, kind: number, tint: string, rad: number, x0: number, y0: number, x1: number, y1: number, z: number, flip = false) => { const R = atlas.rows, k = id * 20; b.with({ cls: 'sign', tint, aux: [rad, fl, kind, id], mat: 0, wear: 0 }, () => quad(x0, y0, x1, y1, z, (x, y) => { let u = (x - x0) / (x1 - x0); if (flip) u = 1 - u; return [R[k] + u * R[k + 2], R[k + 1] + (y - y0) / (y1 - y0) * R[k + 3]]; }, flip)); };
  const mkFace = (w: number, hh: number, ox: number, oy: number, extra: Partial<Face> = {}): number => atlas.add({ w, h: hh, lines: lines.map(l => ({ ...l, x: +(l.x + ox).toFixed(4), y: +(l.y + oy).toFixed(4) })), seed, ...extra });
  const body = (fn: () => void, w = bw) => { if (bracket === 'arm') b.at([0, 0, armC(w)], fn, Math.PI / 2); else fn(); };
  const metal = (tint: string, fn: () => void, grime = 0.55, mat: number = MAT.paintedMetal) => b.with({ cls: 'surface', mat, tint, grime, wear: 0, flags: 0 }, fn);

  if (st === 'neon') {
    const m = 0.28 * h, tr = clamp(0.0055 + 0.0075 * h, 0.005, 0.016), so = 0.035 + tr * 2; bw = W + 2 * m; bh = H + 2 * m; const panel = (o.panel ?? true) && bracket !== 'none', pd = panel ? 0.07 : 0, z0 = bracket === 'wall' ? 0.045 : bracket === 'none' ? 0 : -0.05; zf = z0 + pd + so;
    body(() => {
      if (panel) { metal(o.face ?? '#17191A', () => { b.box([0, 0, z0 + pd / 2], [bw, bh, pd], { bevel: 0.006 }); b.with({ tint: '#2B2D2C' }, () => { for (const s of [-1, 1]) { b.box([0, s * (bh / 2 - 0.012), z0 + pd + 0.008], [bw, 0.024, 0.02], { bevel: 0.003 }); b.box([s * (bw / 2 - 0.012), 0, z0 + pd + 0.008], [0.024, bh, 0.02], { bevel: 0.003 }); } }); }, 0.5); mount(b, r, bracket === 'arm' ? '' : bracket, bw, bh, z0, pd); }
      const col2 = o.color2 ?? PALETTE.tungsten; let len = 0;
      for (const l of lines) {
        const L = layoutText(l.text, { font: FONTS.neon, tidemark: l.tide, vertical: l.vertical, weight: 0.1 }), c = l.ch ? col2 : col, sc = l.h, rr = l.ch ? Math.min(tr, 0.0055 + 0.006 * sc) : tr, rad = (l.ch ? 7 : 10) * P, dbl = sc > 0.62;
        for (const g of L.glyphs) {
          const failing = r.next() < 0.03 * age * 2, f = failing ? 0.55 : fl; let prev: V3 | null = null;
          for (const s of g.shape.strokes) {
            const at = (p: [number, number], z: number): V3 => [l.x - W / 2 + (g.x + p[0]) * sc, l.y - H / 2 + (g.y + p[1]) * sc, z]; let pts = s.pts.map(p => at(p, zf)); if (s.dot) pts = [v3.add(pts[0], [-rr * 1.6, -rr, 0]), v3.add(pts[0], [rr * 1.6, rr, 0])];
            for (const off of dbl ? [-1, 1] : [0]) {
              const q = off ? pts.map((p, i): V3 => { const a = pts[Math.max(0, i - 1)], c2 = pts[Math.min(pts.length - 1, i + 1)], dx = c2[0] - a[0], dy = c2[1] - a[1], k = Math.hypot(dx, dy) || 1; return [p[0] - dy / k * off * rr * 2.1, p[1] + dx / k * off * rr * 2.1, p[2]]; }) : pts; let line = q;
              if (s.closed) { const cut = Math.max(1, Math.round(q.length * 0.02)); line = q.slice(cut, q.length - cut); } // a ring is one tube with a small gap where both ends turn back
              const n = line.length, d0 = v3.norm(v3.sub(line[0], line[1])), d1 = v3.norm(v3.sub(line[n - 1], line[n - 2])), bend = (p: V3, d: V3): V3[] => [v3.add(p, [d[0] * rr * 1.2, d[1] * rr * 1.2, -rr * 0.5]), v3.add(p, [d[0] * rr * 2, d[1] * rr * 2, -rr * 2])]; const e0 = bend(line[0], d0), e1 = bend(line[n - 1], d1);
              b.with({ cls: 'tube', tint: c, aux: [rad * (failing ? 0.7 : 1), f, 0, rr], wear: 0 }, () => { b.tube([...e0.slice(0, 1), ...line, ...e1.slice(0, 1)], rr, 7); }); b.with({ cls: 'tube', tint: c, aux: [rad * 0.22, f, 1, rr] }, () => { b.tube([e0[0], e0[1]], rr, 6); b.tube([e1[0], e1[1]], rr, 6); });
              b.with({ cls: 'surface', mat: MAT.rubber, tint: '#1C1C1C', grime: 0.4 }, () => { for (const [e, d] of [[e0, d0], [e1, d1]] as [V3[], V3][]) b.tube([v3.add(e[1], [0, 0, rr * 0.6]), [e[1][0] + d[0] * rr, e[1][1] + d[1] * rr, z0 + pd - 0.002]], rr * 1.45, 6, { caps: true }); });
              for (let i = 1; i < n; i++) len += v3.len(v3.sub(line[i], line[i - 1]));
              if (n > 2 || v3.len(v3.sub(line[0], line[n - 1])) > 0.2) { const mid = line[Math.floor(n * 0.45)] ?? line[0], p = n === 2 ? v3.lerp(line[0], line[1], 0.42) : mid; b.with({ cls: 'surface', mat: MAT.ceramic, tint: '#C9C4B8', grime: 0.4 }, () => { b.cyl([p[0], p[1], z0 + pd], [p[0], p[1], zf - rr * 0.6], rr * 0.5, rr * 0.5, 5, { caps: false }); b.cyl([p[0], p[1], zf - rr * 1.5], [p[0], p[1], zf + rr * 0.1], rr * 1.25, rr * 1.25, 7, { caps: false }); }); }
              if (prev && off <= 0) b.with({ cls: 'surface', mat: MAT.rubber, tint: '#141414', grime: 0.4 }, () => b.tube([prev!, [prev![0], prev![1], zf - rr * 3.4], [line[0][0], line[0][1], zf - rr * 3.4], [line[0][0], line[0][1], zf - rr * 2.4]], rr * 0.75, 5)); // painted-out crossover
              prev = [line[n - 1][0], line[n - 1][1], zf - rr * 2.4];
            }
          }
        }
      }
      emit = len * tr * 2 * 11 * P; feed(b, r, [bw * 0.3, -bh / 2, z0 + 0.02], Math.min(1, bh), bracket === 'wall' ? 0 : z0 - 0.02);
      if (bracket === 'arm') armTo(b, r, bw, bh, z0 + pd / 2);
    });
  } else if (st === 'channel') {
    const dep = o.depth ?? clamp(0.18 * h, 0.05, 0.22), z0 = 0.05, side = o.face ?? '#2A2C2B'; zf = z0 + dep; bw = W; bh = H;
    body(() => {
      for (const l of lines) {
        const f = typeof l.font === 'string' ? FONTS[l.font] : l.font, L = layoutText(l.text, { font: f, tidemark: l.tide, vertical: l.vertical }), c = l.ch ? o.color2 ?? col : col, sc = l.h, d = l.ch ? dep * 0.6 : dep;
        for (const g of L.glyphs) {
          const id = g.tide !== undefined ? 'tm' + g.tide + 0.12 : f.name + g.ch, outs = glyphOutlines(g.shape, id), gx = l.x - W / 2 + g.x * sc, gy = l.y - H / 2 + g.y * sc, dead = r.next() < 0.035 * age * 2, pad = 0.18, face = atlas.add({ w: +((g.w + 2 * pad) * sc).toFixed(4), h: +((1.3 + pad) * sc).toFixed(4), lines: [{ text: g.ch, font: f, x: +(pad * sc).toFixed(4), y: +(0.3 * sc).toFixed(4), h: sc, ch: 0, tide: l.tide }], ppm: Math.min(80 / sc, 700) }), R = atlas.rows, k = face * 20, ppm = R[k + 11];
          b.at([gx, gy, z0], () => { for (const q of outs) { const S2 = (a: [number, number][]) => a.map(p => [p[0] * sc, p[1] * sc] as [number, number]), out = S2(q.outer), holes = q.holes.map(S2);
            metal(side, () => { const lip = Math.min(0.012, f.h * sc * 0.13); rim(b, out, d, lip); holes.forEach(hh => rim(b, hh, d, lip, true)); }, 0.6);
            b.with({ cls: 'sign', tint: c, aux: [(dead ? 0.12 : 3.8) * P, dead ? 0 : fl, SIGN_KIND.channel, face], mat: 0, wear: 0 }, () => flatShape(b, out, holes, d - 0.006, (x, y) => [R[k] + (x + pad * sc) * ppm, R[k + 1] + (y + 0.3 * sc) * ppm])); } });
          if (!dead) emit += g.w * sc * sc * 0.42 * 4.4 * P;
          metal('#4A4B48', () => { for (const y of [0.25, 0.75]) b.cyl([gx + g.w * sc * 0.5, gy + y * sc, 0], [gx + g.w * sc * 0.5, gy + y * sc, z0], 0.012, 0.012, 5, { caps: false }); });
        }
      }
      if (!vertical) metal('#3B3E3D', () => { b.box([0, -H / 2 + h * 0.35, z0 / 2], [W * 0.98, 0.09, z0 * 0.9], { bevel: 0.006 }); }); feed(b, r, [W * 0.3, -H / 2, 0.02], Math.min(1, h)); if (bracket === 'roof' || bracket === 'hang') mount(b, r, bracket, W, H, z0, dep);
    });
  } else if (st === 'lightbox' || st === 'blade' || st === 'led') {
    const isLed = st === 'led', double = o.double ?? (st === 'blade' || bracket === 'arm' || bracket === 'hang'), dep = o.depth ?? clamp(isLed ? 0.09 : 0.12 + 0.08 * h, 0.09, 0.32), fr = clamp(0.03 + 0.03 * h, 0.025, 0.07); let bg = o.face ?? (o.color && !isLed ? o.color : PALETTE.bone), ink = o.face && o.color ? o.color : luma(bg) > 0.25 ? '#2A1712' : PALETTE.bone, fid: number;
    if (isLed) { const bm = ledBitmap(cleanText(o.text)), pitch = h / 7; bw = bm.cols * pitch; bh = bm.rows * pitch; fid = atlas.add({ w: bw, h: bh, lines: [], led: bm, seed }); bg = col; } else {
      const mx = 0.42 * h, my = 0.34 * h; bw = W + 2 * mx; bh = H + 2 * my; const bars: Bar[] = [], pick = hashStr(o.text) % 4; if (pick === 1) bars.push({ x: 0.05 * h, y: 0.05 * h, w: bw - 0.1 * h, h: bh - 0.1 * h, ch: 1, r: 0.12 * h, line: 0.035 * h }); if (pick === 2 && !vertical) { bars.push({ x: 0, y: 0, w: bw, h: 0.13 * h, ch: 1 }); } if (pick === 3 && vertical) bars.push({ x: 0, y: bh - 0.12 * h, w: bw, h: 0.12 * h, ch: 1 }, { x: 0, y: 0, w: bw, h: 0.12 * h, ch: 1 });
      fid = mkFace(bw, bh, mx, my, { bars, color2: lin(ink), color3: lin(o.color2 ?? ink), param: [age, vertical ? 1 : 0, dep] }); lc = mix3(lin(bg), lin(ink), 0.22); }
    const OW = bw + 2 * fr, OH = bh + 2 * fr, z0 = bracket === 'wall' ? 0.05 : bracket === 'none' ? 0 : -dep / 2; zf = z0 + dep; const rad = (isLed ? 9 : 3.2) * P;
    body(() => {
      metal(o.face && !isLed ? '#4B4E4B' : r.pick(['#35393A', '#4E4A42', '#3C2A25', '#2C3A38']), () => { boxShell(b, OW, OH, z0, dep, fr, double); if (OH > 1.2) for (const s of [-1, 1]) b.box([s * (OW / 2 + 0.004), 0, z0 + dep / 2], [0.01, OH * 0.96, dep * 0.3], { bevel: 0.003 }); if (st !== 'led') b.box([0, OH / 2 + 0.012, z0 + dep / 2], [OW * 1.01, 0.024, dep + 0.05], { bevel: 0.006 }); }, 0.65); // rain cap
      const yy = 0; faceQuad(fid, isLed ? SIGN_KIND.led : SIGN_KIND.lightbox, bg, rad, -bw / 2, yy - bh / 2, bw / 2, yy + bh / 2, zf - 0.014); if (double) faceQuad(fid, isLed ? SIGN_KIND.led : SIGN_KIND.lightbox, bg, rad, -bw / 2, -bh / 2, bw / 2, bh / 2, z0 + 0.014, true);
      emit = bw * bh * rad * (isLed ? 0.12 : 0.55); if (bracket !== 'arm') mount(b, r, bracket, OW, OH, z0, dep); else armTo(b, r, OW, OH, z0 + dep / 2);
      if (bracket !== 'arm' && bracket !== 'none') feed(b, r, [OW * 0.32, -OH / 2, z0 + dep / 2], Math.min(1, OH), bracket === 'wall' ? 0 : z0);
    }, OW); bw = OW; bh = OH;
  } else {
    const deco = hashStr(o.text) % 5, ground = o.face ?? (st === 'painted' ? r.pick(['#1F4A45', '#D8CFBC', '#2B2A28', '#6B2A20', '#27424A']) : st === 'enamel' ? r.pick(['#D8CFBC', '#1F4A45', '#6B2A20']) : '#CFC5AE'), ink = o.color ?? (luma(ground) > 0.2 ? r.pick(['#6B2219', '#1B1D1E', '#173A37']) : r.pick([PALETTE.bone, '#D9A25A'])), mx = (st === 'enamel' ? 0.42 : 0.5) * h, my = 0.42 * h, bare = st === 'stencil' || (st === 'painted' && (o.panel === false || (o.panel === undefined && bracket === 'none' && !o.face))); bw = W + 2 * mx; bh = H + 2 * my; const bars: Bar[] = [];
    if (st === 'enamel' || (st === 'painted' && !bare && deco < 3)) bars.push({ x: 0.1 * h, y: 0.1 * h, w: bw - 0.2 * h, h: bh - 0.2 * h, ch: 1, r: st === 'enamel' ? 0.16 * h : deco === 1 ? 0.22 * h : 0, line: 0.032 * h }); if (st === 'poster' && deco % 2) bars.push({ x: mx, y: my * 0.45, w: W, h: 0.05 * h, ch: 1 });
    const extra: Line[] = st === 'painted' && deco % 2 === 0 ? lines.filter(l => l.ch === 0).map(l => ({ ...l, x: l.x + 0.055 * h, y: l.y - 0.055 * h, ch: 2 as const })) : [];
    const fid = atlas.add({ w: bw, h: bh, seed, bars, color2: lin(ink), color3: lin(o.color2 ?? (luma(ground) > 0.2 ? '#8A5A34' : '#14100E')), param: [age, 0, 0], lines: [...extra, ...lines].map(l => ({ ...l, x: +(l.x + mx).toFixed(4), y: +(l.y + my).toFixed(4) })) }); const kind = st === 'enamel' ? SIGN_KIND.enamel : st === 'poster' ? SIGN_KIND.poster : st === 'sticker' ? SIGN_KIND.sticker : bare ? SIGN_KIND.decal : SIGN_KIND.painted;
    body(() => {
      if (bare) { zf = 0.007; faceQuad(fid, kind, ink, 0, -bw / 2, -bh / 2, bw / 2, bh / 2, zf); }
      else if (st === 'painted') { const z0 = bracket === 'wall' || bracket === 'none' ? 0.02 : -0.015, t = 0.03; zf = z0 + t; b.with({ cls: 'surface', mat: r.chance(0.5) ? MAT.wood : MAT.paintedMetal, tint: ground, grime: 0.6 }, () => b.box([0, 0, z0 + t / 2], [bw, bh, t], { bevel: 0.005 })); faceQuad(fid, kind, ground, 0, -bw / 2 + 0.005, -bh / 2 + 0.005, bw / 2 - 0.005, bh / 2 - 0.005, zf + 0.0015); if (o.double || bracket === 'arm' || bracket === 'hang') faceQuad(fid, kind, ground, 0, -bw / 2 + 0.005, -bh / 2 + 0.005, bw / 2 - 0.005, bh / 2 - 0.005, z0 - 0.0015, true); if (bracket === 'arm') armTo(b, r, bw, bh, z0); else mount(b, r, bracket, bw, bh, z0, t); }
      else if (st === 'enamel') { const z0 = bracket === 'wall' || bracket === 'none' ? 0.012 : 0, rr = Math.min(0.16 * h + 0.004, bh * 0.2), t = 0.012, pl = rrect(bw, bh, rr); zf = z0 + t; b.at([0, 0, z0], () => { metal('#4A2A1C', () => { rim(b, pl, t, 0.004); flatShape(b, pl, [], 0, (x, y) => [x, y], true); }, 0.8); const R = atlas.rows, k = fid * 20, ppm = R[k + 11]; b.with({ cls: 'sign', tint: ground, aux: [0, 0, kind, fid], mat: 0 }, () => flatShape(b, pl, [], t, (x, y) => [R[k] + (x + bw / 2) * ppm, R[k + 1] + (y + bh / 2) * ppm])); if (o.double || bracket === 'arm' || bracket === 'hang') b.at([0, 0, 0], () => b.with({ cls: 'sign', tint: ground, aux: [0, 0, kind, fid], mat: 0 }, () => flatShape(b, pl, [], 0.001, (x, y) => [R[k] + (x + bw / 2) * ppm, R[k + 1] + (y + bh / 2) * ppm])), Math.PI); });
        metal('#7A6A58', () => { for (const x of [-1, 1]) for (const y of [-1, 1]) b.cyl([x * (bw / 2 - rr * 0.9), y * (bh / 2 - rr * 0.9), zf - 0.002], [x * (bw / 2 - rr * 0.9), y * (bh / 2 - rr * 0.9), zf + 0.005], 0.009, 0.007, 8); }, 0.9, MAT.rustMetal); if (bracket === 'arm') armTo(b, r, bw, bh, z0); else mount(b, r, bracket === 'wall' || bracket === 'none' ? '' : bracket, bw, bh, z0, t); }
      else { zf = 0.006; const lean = st === 'sticker' ? 0.06 : 0.02; b.at([0, 0, 0], () => { if (st === 'poster') { const w2 = bw * 1.04, h2 = bh * 1.05; faceQuad(atlas.add({ w: w2, h: h2, lines: [], seed: seed + 3, color2: [0.05, 0.05, 0.05], param: [age, 1, 0] }), kind, r.pick(['#A79A80', '#8B8F86', '#9C7B5C']), 0, -w2 / 2 + 0.03, -h2 / 2 - 0.02, w2 / 2 + 0.03, h2 / 2 - 0.02, 0.004); } faceQuad(fid, kind, ground, 0, -bw / 2, -bh / 2, bw / 2, bh / 2, zf); }, 0, 0, (r.next() - 0.5) * 2 * lean); }
    });
  }
  if ((o.light ?? true) && emit > 0.02) { const n = Math.max(1, Math.min(4, Math.round((vertical ? bh : bw) / 1.5))), two = bracket === 'arm' || (o.double ?? false) || bracket === 'hang'; for (let i = 0; i < n; i++) { const t = (i + 0.5) / n - 0.5, off = zf + 0.25 * Math.min(bw / n, bh) + 0.05, p: V3 = vertical ? [0, t * bh, off] : [t * bw, 0, off], q: V3 = bracket === 'arm' ? [0, vertical ? t * bh : 0, armC(bw) + (vertical ? 0 : t * bw)] : p; ctx.lights.add({ pos: b.toWorld(q), color: normCol(lc), power: emit / n * Math.max(...lc), radius: clamp(0.5 * Math.min(bw, bh), 0.05, 1.2), ...(two ? {} : { dir: b.dirToWorld([0, 0, 1]), cosInner: 0.3, cosOuter: -0.15 }), shots: o.shots, key: o.key, flicker: fl || undefined, name: 'sign:' + o.text }); } }
  return { width: bw, height: bh };
}
const normCol = (c: RGB): RGB => { const m = Math.max(...c, 1e-4); return [c[0] / m, c[1] / m, c[2] / m]; };
/** projecting signs: body() has turned the sign so that its local +x points INTO the wall (-z of the caller) ... so arms run along x */
const armC = (w: number) => w / 2 + 0.35;
function armTo(b: GeoBuilder, r: Rng, w: number, h: number, z: number) { b.with({ cls: 'surface', mat: MAT.paintedMetal, tint: '#303333', grime: 0.85 }, () => { const xw = w / 2 + 0.35; for (const s of [-1, 1]) { b.box([(w / 2 + xw) / 2 - w * 0.12, s * h * 0.36, z], [xw - w / 2 + w * 0.24, 0.045, 0.045], { bevel: 0.005 }); b.box([xw - 0.008, s * h * 0.36, z], [0.016, 0.16, 0.12], { bevel: 0.003 }); } b.tube([[xw, h * 0.36 + 0.35, z], [w * 0.1, h / 2, z]], 0.008, 5); b.with({ mat: MAT.rubber, tint: '#202020' }, () => b.tube([[w / 2 - 0.02, -h * 0.2, z], [w / 2 + 0.15, -h * 0.28, z + 0.04], [xw - 0.03, -h * 0.1, z + 0.05], [xw - 0.01, h * 0.2, z + 0.06]], 0.01, 5)); }); }
/** hollow box with a frame lip round the front (and back) face */
function boxShell(b: GeoBuilder, w: number, h: number, z0: number, d: number, fr: number, dbl: boolean) { const z = z0 + d / 2; for (const s of [-1, 1]) { b.box([0, s * (h - fr) / 2, z], [w, fr, d], { bevel: Math.min(0.008, fr * 0.2) }); b.box([s * (w - fr) / 2, 0, z], [fr, h - fr * 1.9, d], { bevel: Math.min(0.008, fr * 0.2), omit: 'yY' }); } if (!dbl) b.box([0, 0, z0 + 0.006], [w * 0.99, h * 0.99, 0.012]); }
/** wall of an extruded outline with a rolled front edge */
function rim(b: GeoBuilder, ring: [number, number][], d: number, lip: number, hole = false) {
  const n = ring.length, [u0, v0] = b.uvOff(), nor = ring.map((p, i) => { const a = ring[(i + n - 1) % n], c = ring[(i + 1) % n], x0 = p[0] - a[0], y0 = p[1] - a[1], x1 = c[0] - p[0], y1 = c[1] - p[1], l0 = Math.hypot(x0, y0) || 1, l1 = Math.hypot(x1, y1) || 1; return { a: [y0 / l0, -x0 / l0], b: [y1 / l1, -x1 / l1], m: [y0 / l0 + y1 / l1, -x0 / l0 - x1 / l1] }; }); let L = 0; void hole;
  for (let i = 0; i < n; i++) { const p = ring[i], q = ring[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 1e-6) continue; const sm = (k: number, own: number[]): V3 => { const N = nor[k], c = N.a[0] * N.b[0] + N.a[1] * N.b[1]; if (c < 0.75) return [own[0], own[1], 0]; const m = Math.hypot(N.m[0], N.m[1]) || 1; return [N.m[0] / m, N.m[1] / m, 0]; }, na = sm(i, nor[i].b), nb = sm((i + 1) % n, nor[i].b), a = b.vert([p[0], p[1], 0], na, u0 + L, v0), c = b.vert([q[0], q[1], 0], nb, u0 + L + l, v0), e = b.vert([q[0], q[1], d], nb, u0 + L + l, v0 + d, 0.8), f = b.vert([p[0], p[1], d], na, u0 + L, v0 + d, 0.8); b.tri(a, c, e); b.tri(a, e, f);
    const inn = (k: number, r: [number, number]): V3 => { const N = nor[k], m = Math.hypot(N.m[0], N.m[1]) || 1; return [r[0] - N.m[0] / m * lip, r[1] - N.m[1] / m * lip, d]; }, g = b.vert([p[0], p[1], d], [0, 0, 1], u0 + L, v0 + d, 1), h2 = b.vert([q[0], q[1], d], [0, 0, 1], u0 + L + l, v0 + d, 1), j = b.vert(inn((i + 1) % n, q), [0, 0, 1], u0 + L + l, v0 + d + lip, 0.6), k = b.vert(inn(i, p), [0, 0, 1], u0 + L, v0 + d + lip, 0.6); b.tri(g, h2, j); b.tri(g, j, k); L += l; }
}
import { ShapeUtils, Vector2 } from 'three';
function flatShape(b: GeoBuilder, out: [number, number][], holes: [number, number][][], z: number, uv: (x: number, y: number) => [number, number], back = false) { const V = (a: [number, number][]) => a.map(p => new Vector2(p[0], p[1])), o = V(out), hs = holes.map(V), T = ShapeUtils.triangulateShape(o, hs), all = o.concat(...hs), i = all.map(p => { const t = uv(p.x, p.y); return b.vert([p.x, p.y, z], [0, 0, back ? -1 : 1], t[0], t[1]); }); for (const t of T) back ? b.tri(i[t[0]], i[t[2]], i[t[1]]) : b.tri(i[t[0]], i[t[1]], i[t[2]]); }
function rrect(w: number, h: number, r: number): [number, number][] { const P: [number, number][] = []; for (const [cx, cy, a0] of [[w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, 1], [-w / 2 + r, -h / 2 + r, 2], [w / 2 - r, -h / 2 + r, 3]]) for (let i = 0; i <= 5; i++) { const a = (a0 + i / 5) * Math.PI / 2; P.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } return P; }
