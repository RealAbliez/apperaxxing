/** Sign faces: every distinct face gets a rectangle in one signed-distance atlas plus a row of numbers. Drawn once per distinct sign, on the CPU, from our own font. */
import * as THREE from 'three';
import { FONTS, layoutText, sdGlyph, type FontName, type FontStyle, type Placed, type Shaped } from './font';
export const SPREAD = 10; // texels of distance on either side of an edge
/** wide rather than tall: many graphics chips stop at 8192 texels an edge, and a texture over the limit uploads as nothing, so every sign goes blank */
export const ATLAS_W = 4096, ATLAS_MAX_H = 8192;
/** one line of lettering on a face; metres, origin = face bottom-left */
export interface Line { text: string; font: FontStyle | FontName; x: number; y: number; h: number; ch: 0 | 1 | 2; tide?: boolean; vertical?: boolean; weight?: number; track?: number; grow?: number }
export interface Bar { x: number; y: number; w: number; h: number; ch: 0 | 1 | 2; /** corner radius */ r?: number; /** >0: outline only, of this stroke width */ line?: number }
export interface Face { w: number; h: number; lines: Line[]; bars?: Bar[]; /** texels per metre; default from the tallest line */ ppm?: number; color2?: [number, number, number]; color3?: [number, number, number]; seed?: number; param?: [number, number, number]; /** dot-matrix: one texel per lamp */ led?: { cols: number; rows: number; on: Uint8Array } }
const bmp = new Map<string, { d: Float32Array; w: number; h: number }>();
function glyphBitmap(s: Shaped, id: string, px: number) {
  const key = id + '@' + px; let b = bmp.get(key); if (b) return b; const m = SPREAD + 1, w = Math.ceil(s.w * px) + 2 * m, h = Math.ceil(px * 1.2) + 2 * m, d = new Float32Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) d[j * w + i] = sdGlyph(s, (i + 0.5 - m) / px, (j + 0.5 - m) / px - 0.2) * px; bmp.set(key, b = { d, w, h }); return b;
}
export class SignAtlas {
  h = 1024; data = new Uint8Array(ATLAS_W * this.h * 4); tex: THREE.DataTexture; rows = new Float32Array(1024 * 4 * 5); table: THREE.DataTexture; n = 1; private x = 4; private y = 4; private row = 0; private cache = new Map<string, number>();
  uniforms: { uSigns: THREE.IUniform; uFaces: THREE.IUniform };
  constructor(private aniso = 4) { this.tex = this.mk(); this.table = new THREE.DataTexture(this.rows, 5, 1024, THREE.RGBAFormat, THREE.FloatType); this.table.needsUpdate = true; this.uniforms = { uSigns: { value: this.tex }, uFaces: { value: this.table } }; }
  private mk() { const t = new THREE.DataTexture(this.data, ATLAS_W, this.h, THREE.RGBAFormat, THREE.UnsignedByteType); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = this.aniso; t.needsUpdate = true; return t; }
  private alloc(w: number, h: number): [number, number] {
    if (this.x + w + 4 > ATLAS_W) { this.x = 4; this.y += this.row + 4; this.row = 0; } let nh = this.h; while (this.y + h + 4 > nh) nh += 1024;
    if (nh > ATLAS_MAX_H) throw new Error('sign atlas full'); if (nh !== this.h) { const d = new Uint8Array(ATLAS_W * nh * 4); d.set(this.data); this.data = d; this.h = nh; this.tex.dispose(); this.tex = this.mk(); this.uniforms.uSigns.value = this.tex; }
    const r: [number, number] = [this.x, this.y]; this.x += w + 4; this.row = Math.max(this.row, h); return r;
  }
  /** returns the face id used in aAux.w */
  add(f: Face): number {
    const key = JSON.stringify({ ...f, led: f.led ? Array.from(f.led.on).join('') : 0 }); const hit = this.cache.get(key); if (hit) return hit; const id = this.n++; if (id >= 1024) return 1; let ppm: number, W: number, H: number, x0: number, y0: number;
    if (f.led) { W = f.led.cols; H = f.led.rows; [x0, y0] = this.alloc(W, H); ppm = W / f.w; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = ((y0 + j) * ATLAS_W + x0 + i) * 4; this.data[o] = f.led.on[j * W + i] ? 255 : 0; this.data[o + 1] = f.led.on[j * W + i] > 1 ? 255 : 0; } }
    else {
      const tall = Math.max(0.01, ...f.lines.map(l => l.h)); ppm = f.ppm ?? Math.min(66 / tall, 560); ppm = Math.min(ppm, 1960 / f.w, 1960 / f.h); W = Math.ceil(f.w * ppm); H = Math.ceil(f.h * ppm); [x0, y0] = this.alloc(W, H); const D = [0, 1, 2].map(() => new Float32Array(W * H).fill(SPREAD));
      for (const l of f.lines) { const font = typeof l.font === 'string' ? FONTS[l.font] : l.font, L = layoutText(l.text, { font, tidemark: l.tide, vertical: l.vertical, weight: l.weight, track: l.track }), px = Math.max(6, Math.round(l.h * ppm)), T = D[l.ch], m = SPREAD + 1, gr = (l.grow ?? 0) * ppm;
        for (const g of L.glyphs) { const b = glyphBitmap(g.shape, g.tide !== undefined ? 'tm' + g.tide + (l.weight ?? 0.12) : (/[0-9]/.test(g.ch) && l.tide ? 'gothic' : font.name) + g.ch, px), gx = Math.round((l.x + g.x * l.h) * ppm) - m, gy = Math.round((l.y + (g.y - 0.2) * l.h) * ppm) - m; for (let j = Math.max(0, -gy); j < b.h && gy + j < H; j++) for (let i = Math.max(0, -gx); i < b.w && gx + i < W; i++) { const o = (gy + j) * W + gx + i, v = b.d[j * b.w + i] - gr; if (v < T[o]) T[o] = v; } } }
      for (const b of f.bars ?? []) { const T = D[b.ch], cx = (b.x + b.w / 2) * ppm, cy = (b.y + b.h / 2) * ppm, r = (b.r ?? 0) * ppm, hw = b.w / 2 * ppm - r, hh = b.h / 2 * ppm - r; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const qx = Math.abs(i + 0.5 - cx) - hw, qy = Math.abs(j + 0.5 - cy) - hh; let v = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r; if (b.line) v = Math.abs(v + b.line * ppm / 2) - b.line * ppm / 2; const o = j * W + i; if (v < T[o]) T[o] = v; } }
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = ((y0 + j) * ATLAS_W + x0 + i) * 4; for (let c = 0; c < 3; c++) this.data[o + c] = Math.max(0, Math.min(255, 127.5 - D[c][j * W + i] / SPREAD * 127.5)); this.data[o + 3] = 255; }
    }
    this.rows.set([x0, y0, W, H, f.w, f.h, f.seed ?? id * 1.37, SPREAD / ppm, ...(f.color2 ?? [0.02, 0.02, 0.02]), ppm, ...(f.color3 ?? [0.3, 0.05, 0.03]), 0, ...(f.param ?? [0, 0, 0]), 0], id * 20); this.tex.needsUpdate = this.table.needsUpdate = true; this.cache.set(key, id); return id;
  }
}
/** 5 x 7 lamp font for dot-matrix signs: rows top to bottom, 5 bits each */
const L57: Record<string, string> = { A: 'EHHVHHH', B: 'UHHUHHU', C: 'EHGGGHE', D: 'UHHHHHU', E: 'VGGUGGV', F: 'VGGUGGG', G: 'EHGNHHE', H: 'HHHVHHH', I: 'E44444E', J: '72222IC', K: 'HIKOKIH', L: 'GGGGGGV', M: 'HRLLHHH', N: 'HHPLJHH', O: 'EHHHHHE', P: 'UHHUGGG', Q: 'EHHHLID', R: 'UHHUKIH', S: 'FGGE11U', T: 'V444444', U: 'HHHHHHE', V: 'HHHHHA4', W: 'HHHLLLA', X: 'HHA4AHH', Y: 'HHHA444', Z: 'V1248GV', 0: 'EHJLPHE', 1: '4C4444E', 2: 'EH1248V', 3: 'V24211E'.replace('211', '1H'.padEnd(3, 'E')).slice(0, 7), 4: '26AIV22', 5: 'VGU11HE', 6: '68GUHHE', 7: 'V124888', 8: 'EHHEHHE', 9: 'EHHF12C', '-': '000V000', '.': '00000CC', "'": 'CC48000'.slice(0, 7), '!': '4444404', '?': 'EH12404', '&': 'CIKOLID'.replace('KO', 'K8'), '/': '01248G0', ':': '0CC0CC0', ',': '0000C48', '>': '84212 48'.replace(' ', '').slice(0, 7), '<': '248G842', '+': '044V440' };
L57['3'] = 'V2421HE'; L57['8'] = 'EHHEHHE'; L57['>'] = '8421248';
const D32 = '0123456789ABCDEFGHIJKLMNOPQRSTUV';
export function ledBitmap(text: string, pad = 2): { cols: number; rows: number; on: Uint8Array } {
  const T = text.toUpperCase().replace(/[\u2019]/g, "'"), cols = Math.max(8, T.length * 6 - 1 + pad * 2), rows = 7 + 2 * pad, on = new Uint8Array(cols * rows); [...T].forEach((c, k) => { const g = L57[c]; if (!g) return; for (let r = 0; r < 7; r++) { const v = D32.indexOf(g[r]); for (let i = 0; i < 5; i++) if (v >> (4 - i) & 1) on[(rows - 1 - pad - r) * cols + pad + k * 6 + i] = 1; } }); return { cols, rows, on };
}
export type { Placed };
