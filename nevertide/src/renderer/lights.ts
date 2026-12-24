/**
 * Which light is evaluated in which pass. Keys: every pass. The rest: ranked by what they add to surfaces the shot really sees,
 * then given c evaluations spread over the N passes, each weighted N / c, so the average over the frame is exact and there is no random picking.
 * The most important ones are 'guests': evaluated ONLY in passes where they own a shadow map, so their light is fully shadowed.
 * The plan belongs to the shot, never to the frame, so it cannot flicker.
 */
import * as THREE from 'three';
import type { CityLight, V3 } from '../core/types';
import { flicker } from '../core/rng';
import type { RendererConfig } from './config';
import { ballPoint, DIM, discPoint, pixelJitter, sample2 } from './sampling';
import { basis } from './view';

export interface Visit { l: CityLight; id: number; w: number; /** visits in the frame, and which one this is */ c: number; k: number; shadow: boolean; key: boolean }
export interface LightPlan { N: number; passes: Visit[][]; keys: number; total: number; dropped: number; guests: number; plain: number; /** share of the ranked importance that was left out */ lost: number }
/** surface points the shot sees: x, y, z, weight */
export type Probe = Float32Array;

const lum = (l: CityLight) => l.power * (0.2126 * l.color[0] + 0.7152 * l.color[1] + 0.0722 * l.color[2]);
export const rangeOf = (l: CityLight) => l.range ?? Math.sqrt(Math.max(0, l.power) * Math.max(...l.color) / 0.002);
/** cone or lobe factor toward unit direction d (light -> point). dir without cosines = a lambertian face (signs, windows) */
export function lobe(l: CityLight, d: V3) { if (!l.dir) return 1; const c = d[0] * l.dir[0] + d[1] * l.dir[1] + d[2] * l.dir[2]; if (l.cosOuter === undefined) return Math.max(0, c); const a = l.cosOuter, b = Math.max(l.cosInner ?? a, a + 1e-3), t = Math.min(1, Math.max(0, (c - a) / (b - a))); return t * t * (3 - 2 * t); }
function importance(l: CityLight, P: Probe): number {
  const I = lum(l), R = rangeOf(l), R2 = R * R; let s = 0; for (let i = 0; i < P.length; i += 4) { const x = P[i] - l.pos[0], y = P[i + 1] - l.pos[1], z = P[i + 2] - l.pos[2], d2 = x * x + y * y + z * z; if (d2 > R2) continue; const d = Math.sqrt(d2) || 1, f = 1 - (d2 / R2) ** 2; s += P[i + 3] * Math.min(6, I * f * f / (d2 + l.radius * l.radius + 0.05)) * lobe(l, [x / d, y / d, z / d]); }
  return s;
}
/** split at most `slots` visits over lights in proportion to importance: each gets lo..N/2, or exactly N */
function allot(imp: number[], slots: number, lo: number, N: number): number[] {
  const at = (k: number) => imp.map(v => { const x = k * v; return x > 0.7 * N ? N : Math.max(lo, Math.min(N >> 1, Math.floor(x))); }), sum = (c: number[]) => c.reduce((a, b) => a + b, 0);
  if (!imp.length) return []; let a = 0, b = N / Math.max(1e-12, Math.min(...imp)); if (sum(at(b)) <= slots) return at(b); for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (sum(at(m)) <= slots) a = m; else b = m; } return at(a);
}
export function planLights(lights: CityLight[], views: Probe[], N: number, cfg: RendererConfig): LightPlan {
  const keys = lights.filter(l => l.key).sort((a, b) => +!!b.shadow - +!!a.shadow), rest = lights.filter(l => !l.key);
  const imp = new Map(rest.map(l => [l, Math.max(0, ...views.map(v => importance(l, v)))])); let ranked = rest.map((l, i) => ({ l, i, v: imp.get(l)! })).sort((a, b) => b.v - a.v || a.i - b.i);
  const top = ranked[0]?.v ?? 0, all = ranked.reduce((s, r) => s + r.v, 0); ranked = ranked.filter(r => r.v > top * 2e-5 && r.v > 1e-6);
  const passes: Visit[][] = Array.from({ length: N }, () => []); let sh = 0; keys.forEach((l, id) => { const shadow = !!l.shadow && !l.fill && sh < cfg.maxShadowKeys; if (shadow) sh++; for (let i = 0; i < N; i++) passes[i].push({ l, id, w: 1, c: N, k: i, shadow, key: true }); });
  if (N < 16 && !cfg.allLights) { // preview: the same strongest lights every pass, scaled up a little for the ones left out
    const take = ranked.slice(0, cfg.lightsPerPass), got = take.reduce((s, r) => s + r.v, 0), w = Math.min(1.4, got > 0 ? all / got : 1); for (let i = 0; i < N; i++) take.forEach((r, j) => passes[i].push({ l: r.l, id: keys.length + j, w: r.l.fill ? 1 : w, c: N, k: i, shadow: false, key: false }));
    return { N, passes, keys: keys.length, total: lights.length, dropped: ranked.length - take.length, guests: 0, plain: take.length, lost: 1 - got / (all || 1) };
  }
  // positions of the passes on the pixel filter: a light's few visits should be spread over it, or its light would be aliased
  const px = Array.from({ length: N }, (_, i) => pixelJitter(sample2(i, DIM.pixel)));
  const place = (set: { l: CityLight; v: number }[], counts: number[], cap: number, shadow: boolean, id0: number) => {
    const load = new Array(N).fill(0); set.forEach((r, j) => { const c = counts[j]; if (!c) return; const got: number[] = [], mine = new Set<number>();
      for (let k = 0; k < c; k++) { const a = Math.floor(k * N / c), b = Math.max(a + 1, Math.floor((k + 1) * N / c)); let best = -1, bs = -1; for (let i = a; i < b; i++) if (load[i] < cap && !mine.has(i)) { let d = 9; for (const g of got) d = Math.min(d, (px[g][0] - px[i][0]) ** 2 + (px[g][1] - px[i][1]) ** 2); d -= 0.02 * load[i]; if (d > bs || best < 0) { bs = d; best = i; } }
        for (let s = 1; best < 0 && s < N; s++) for (const i of [a - s, b - 1 + s]) if (best < 0 && i >= 0 && i < N && load[i] < cap && !mine.has(i)) best = i; if (best < 0) break; got.push(best); mine.add(best); load[best]++; }
      got.sort((a, b) => a - b).forEach((i, k) => passes[i].push({ l: r.l, id: id0 + j, w: N / got.length, c: got.length, k, shadow, key: false })); }); };
  /* a lamp seen in only two passes has only two sub-pixel positions: its light would end in stair steps */ const lo = Math.max(4, N >> 3), lg = N < 16 ? 2 : Math.max(4, N >> 4) /* few passes: better a rough shadow for many lamps than light leaking through walls */, slots = N * cfg.guests, cand = ranked.filter(r => !r.l.fill).slice(0, Math.floor(slots / lg)), isG = new Set(cand.map(r => r.l)), plain = ranked.filter(r => !isG.has(r.l));
  place(cand, allot(cand.map(r => r.v), slots, lg, N), cfg.guests, true, keys.length);
  const cap = cfg.lightsPerPass, room = N * cap, low = Math.max(1, Math.min(lo, Math.floor(room / Math.max(1, plain.length)))), fit = plain.slice(0, room); place(fit, allot(fit.map(r => r.v), room, low, N), cap, false, keys.length + cand.length);
  return { N, passes, keys: keys.length, total: lights.length, dropped: plain.length - fit.length, guests: cand.length, plain: fit.length, lost: 1 - [...cand, ...fit].reduce((s, r) => s + r.v, 0) / (all || 1) };
}

export const LIGHT_W = 6, MAX_LIGHTS = 256;
/** one row of light data as the shaders read it */
export interface Lit { v: Visit; pos: V3; range: number; subR: number }
export class LightTable {
  data = new Float32Array(LIGHT_W * 4 * MAX_LIGHTS); tex: THREE.DataTexture; list: Lit[] = []; /** rows with a shadow map come first, fills last */ shadowedKeys = 0; shadowed = 0; glowing = 0; fills = 0;
  constructor() { this.tex = new THREE.DataTexture(this.data, LIGHT_W, MAX_LIGHTS, THREE.RGBAFormat, THREE.FloatType); this.tex.needsUpdate = true; }
  /** place each light's area sample for this pass. `captured(p)`: 0..1, how surely the planar mirror already shows this emitter */
  fill(visits: Visit[], t: number, captured: (p: V3) => number, slotOf: (v: Visit) => number, /** shadow maps are those of the first pass: shadowed lights must stay where they were */ hold = false) {
    this.list = []; this.shadowedKeys = this.shadowed = this.glowing = this.fills = 0; let n = 0; const glows = (v: Visit) => !v.shadow && !v.l.fill && (v.c < 4 || v.k % 2 === 0), kind = (v: Visit) => v.l.fill ? 3 : v.shadow ? 0 : glows(v) ? 1 : 2; /* every other visit carries the light's glow, doubled */ for (const v of [...visits].sort((a, b) => kind(a) - kind(b))) {
      if (n >= MAX_LIGHTS) break; const l = v.l, vk = hold && v.shadow ? 0 : v.k, u = sample2(vk, DIM.light + 2 * v.id), w = sample2(vk, DIM.light + 2 * v.id + 1); const r = l.radius; let p: V3;
      if (l.dir) { const [a, b] = basis(l.dir), q = discPoint(u); p = [0, 1, 2].map(i => l.pos[i] + r * (a[i] * q[0] + b[i] * q[1])) as V3; } else { const q = ballPoint(u, w[0]); p = [l.pos[0] + r * q[0], l.pos[1] + r * q[1], l.pos[2] + r * q[2]]; }
      const f = l.power * flicker(l.flicker ?? 0, t) * v.w, range = rangeOf(l), subR = Math.max(0.01, r * 1.1 / Math.sqrt(v.c)); if (!(f > 0)) continue;
      const slot = slotOf(v); if (slot >= 0) { this.shadowed++; if (v.key) this.shadowedKeys++; } const g = glows(v), half = g && v.c >= 4, gn = half ? (v.c + 1) >> 1 : v.c, gk = half ? v.k >> 1 : v.k; if (g) this.glowing++; if (l.fill) this.fills++; this.data.set([p[0], p[1], p[2], range, l.color[0] * f, l.color[1] * f, l.color[2] * f, r, ...(l.dir ?? [0, 0, 0]), l.dir ? l.cosOuter ?? 9 : -9, l.cosInner ?? 0, (l.fog ?? 1) * (g ? v.c / gn : 1), v.shadow && !v.key ? Math.min(6, Math.ceil(12 / v.c)) : !v.shadow && v.w > 1.5 ? Math.min(12, Math.ceil(24 / gn)) : 1 /* glow points per visit. Over the frame a guest gets at least 12, a plain lamp 24 (eight still left faint rings round a lamp and ragged edges on lit mist): with two, a glow ended in a hard rim wherever one of them crossed a cone, a mist layer or a wall. Preview passes (weight near 1) keep one */, slot, ...l.pos, subR, captured(l.pos), v.w, l.spec ?? 1 /* the light's own highlight only: never its diffuse, glow, shadow or place in the plan */, (gk + 0.5) / gn], n * LIGHT_W * 4);
      this.list.push({ v, pos: p, range, subR }); n++;
    }
    this.tex.needsUpdate = true; return n;
  }
}
