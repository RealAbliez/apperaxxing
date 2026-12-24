/** Turns the tables into uniforms. One look for the page; maps are baked when the city is built */
import * as THREE from 'three';
import type { CityContext, CityLight, Look, RGB, ShotId, V3 } from '../core/types';
import { v3 as v } from '../core/kit';
import { SHOTS } from '../layout/shots';
import { LOOK_GLSL, GRADE_GLSL } from './glsl';
import { bakeMaps, type Maps } from './maps';
import { fogVolume, skyNoise } from './noise';
import { dirOf, type ShotLook, type Tables, type Window } from './table';
import shot1 from './shot1';
import shot2 from './shot2';
import shot3 from './shot3';
import shot4 from './shot4';
import shot5 from './shot5';

export const TABLES: Tables = { 1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5 };
/** live tuning (src/lighting/tools): globalThis.NEVERTIDE_LOOK = { 2: { post: { exposure: 1.4 }, lights: { rim: { power: 80 } } } } is laid over the table */
type Over = Record<string, unknown>;
const over = (a: unknown, b: unknown): unknown => { if (b === undefined) return a; if (Array.isArray(a) && b && typeof b === 'object' && !Array.isArray(b)) return a.map(x => { const o = (b as Over)[(x as { name?: string; match?: string }).name ?? (x as { match?: string }).match ?? '']; return o ? over(x, o) : x; }).concat(((b as Over).add as unknown[]) ?? []); if (a && b && typeof a === 'object' && typeof b === 'object' && !Array.isArray(b)) { const o: Over = { ...(a as Over) }; for (const k of Object.keys(b)) o[k] = over(o[k], (b as Over)[k]); return o; } return b; };
export function table(s: ShotId): ShotLook { const o = (globalThis as { NEVERTIDE_LOOK?: Record<number, unknown> }).NEVERTIDE_LOOK?.[s]; return o ? over(TABLES[s], o) as ShotLook : TABLES[s]; }

const v3 = () => ({ value: new THREE.Vector3() }), v4 = () => ({ value: new THREE.Vector4() });
const U = {
  uLkVol: { value: null as THREE.Texture | null }, uLkSky: { value: null as THREE.Texture | null }, uLkMapA: { value: null as THREE.Texture | null }, uLkMapB: { value: null as THREE.Texture | null }, uLkRect: v4(), uLkF1: v4(), uLkF2: v4(), uLkF3: v4(), uLkF4: v4(), uLkOff: v3(), uLkPh: v3(),
  uLkGlow: v3(), uLkBase: v3(), uLkASky: v3(), uLkFar: v3(), uLkMoonD: v3(), uLkMoonC: v3(), uLkEye: v3(), uLkH: v4(), uLkZen: v3(), uLkHor: v3(), uLkHalo: v3(), uLkHaloD: v3(), uLkCloud: v3(), uLkCity: v3(), uLkBankD: v3(), uLkBank: v3(), uLkS: v4(), uLkG1: v4(), uLkG2: v4(), uLkGS: v3(), uLkGM: v3(), uLkGH: v3(), uLkD0: v4(), uLkD1: v4(), uLkD2: v4(), uLkE0: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uLkE1: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uLkE2: { value: [0, 1, 2, 3].map(() => new THREE.Vector2()) }, uLkP0: v4(), uLkP1: v4(), uLkP2: v4(), uLkV0: v4(), uLkV1: v4(), uLkV2: v4(), uLkW0: v4(), uLkW1: v4(), uLkW2: v4(),
};
const maps = new Map<ShotId, Maps>(); let blank: Maps | null = null;
const need = () => { U.uLkVol.value ??= fogVolume(); U.uLkSky.value ??= skyNoise(); if (!blank) { const t = (r: number, g: number, b: number, a: number) => { const d = new THREE.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); d.needsUpdate = true; return d; }; blank = { a: t(120, 60, 20, 255), b: t(128, 0, 0, 255) }; } };
/** called at the end of the city build, when every lamp is known */
export function bake(ctx: CityContext, lights: CityLight[], leaks: Parameters<typeof bakeMaps>[3]) { need(); for (const s of ctx.shots) { const o = maps.get(s); o?.a.dispose(); o?.b.dispose(); maps.set(s, bakeMaps(s, table(s), lights, leaks)); } }

const mod1 = (x: number) => x - Math.floor(x), set = (u: { value: THREE.Vector3 }, c: RGB | V3, k = 1) => u.value.set(c[0] * k, c[1] * k, c[2] * k);
/** where a point of the world lands on the finished picture (0..1), lens distortion included */
function onFilm(s: ShotId, t: number, p: V3, dist: number): [number, number] {
  const c = SHOTS[s - 1].camera(t), f = v.norm(v.sub(c.target, c.pos)), r = v.norm(v.cross(f, [0, 1, 0])), u = v.cross(r, f), d = v.sub(p, c.pos), z = v.dot(d, f), k = c.focal / 18, A = 804 / 1920, x = v.dot(d, r) / z * k, y = v.dot(d, u) / z * k / A, q = 1 + dist * ((x * x + y * y * A * A) / (1 + A * A) - 1);
  return [x / q * 0.5 + 0.5, y / q * 0.5 + 0.5];
}
/** a flat patch in the world as it lies on the film: its middle, and the matrix from picture to patch */
function patch(s: ShotId, t: number, w: { at: V3; right: V3; up: V3 }, dist: number): [number[], number[]] {
  const o = onFilm(s, t, w.at, dist), a = onFilm(s, t, v.add(w.at, w.right), dist), b = onFilm(s, t, v.add(w.at, w.up), dist), ax = a[0] - o[0], ay = a[1] - o[1], bx = b[0] - o[0], by = b[1] - o[1], D = ax * by - ay * bx;
  return [[o[0], o[1]], [by / D, -bx / D, -ay / D, ax / D]];
}
function applyWet(s: ShotId, t: number, w: ShotLook['wet'], dist: number) {
  if (!w) { U.uLkV0.value.set(0, 0, 0, 0); return; }
  const [o, m] = patch(s, t, w, dist); U.uLkV0.value.set(o[0], o[1], 1, 0); U.uLkV1.value.set(...m as [number, number, number, number]); U.uLkV2.value.set(...w.gain, w.from);
}
function applyWindow(s: ShotId, t: number, w: Window | undefined, dist: number) {
  if (!w) { U.uLkW2.value.set(1, 9, 1, 0); U.uLkW1.value.set(0, 0, 0, 0); U.uLkW0.value.set(0, 0, 0, 0); return; }
  const [o, m] = patch(s, t, w, dist); U.uLkW0.value.set(o[0], o[1], 1, 0); U.uLkW1.value.set(...m as [number, number, number, number]); U.uLkW2.value.set(w.gain, w.weak[0], w.weak[1], w.stain);
}
export function apply(s: ShotId, t: number) {
  need(); const L = table(s), f = L.fog, h = L.haze, k = L.sky, g = L.grade, m = maps.get(s) ?? blank!, [x0, z0, x1, z1] = L.map; U.uLkMapA.value = m.a; U.uLkMapB.value = m.b; U.uLkRect.value.set(x0, z0, 1 / (x1 - x0), 1 / (z1 - z0));
  U.uLkF1.value.set(f.sigma, f.fall, f.ground, f.lumpy); U.uLkF2.value.set(f.layer, f.top, 1 / f.soft, f.billow); U.uLkF3.value.set(f.air, 1 / f.airFall, f.steam, 1 / f.steamFall); U.uLkF4.value.set(1 / f.tile[0], 1 / f.tile[1], f.steamY, 0);
  U.uLkOff.value.set(mod1(0.13 - f.wind[0] * t / f.tile[0]), mod1(0.37 - f.wind[1] * t / f.tile[1]), mod1(0.71 - f.wind[2] * t / f.tile[0])); U.uLkPh.value.set(f.g1, f.share, f.g2);
  set(U.uLkGlow, h.glow); set(U.uLkBase, h.base); set(U.uLkASky, h.sky); set(U.uLkFar, h.far); U.uLkMoonC.value.set(h.moon, 0, 0); U.uLkH.value.set(1 / h.glowFall, h.skyFrom, 1 / (h.skyTo - h.skyFrom), 1 / h.farDist); set(U.uLkEye, SHOTS[s - 1].camera(t).pos); const d = h.deep; if (d) { U.uLkD0.value.set(...d.near, d.from); U.uLkD1.value.set(...d.far, 1 / (d.to - d.from)); U.uLkD2.value.set(d.top, 1 / d.fall, d.thick, 0); } else { U.uLkD1.value.set(0, 0, 0, 0); U.uLkD2.value.set(0, 0, 0, 0); }
  for (let i = 0; i < 4; i++) { const e = L.airs?.[i]; if (e) { U.uLkE0.value[i].set(...e.at, 1 / (e.r * e.r)); U.uLkE1.value[i].set(...(e.color ?? [0, 0, 0] as RGB), 1 / (e.h * e.h)); U.uLkE2.value[i].set(e.hold ?? 0, e.dim ?? 0); } else U.uLkE0.value[i].set(0, 0, 0, 0); }
  const q = L.pool; if (q) { U.uLkP0.value.set(...q.at(t), 1 / (q.r * q.r)); U.uLkP1.value.set(...q.color, 1 / (q.h * q.h)); U.uLkP2.value.set(q.hold, 0, 0, 0); } else { U.uLkP0.value.set(0, 0, 0, 0); U.uLkP1.value.set(0, 0, 0, 0); U.uLkP2.value.set(0, 0, 0, 0); }
  set(U.uLkMoonD, dirOf(L.moon.az, L.moon.el)); set(U.uLkHaloD, dirOf(...(k.haloAt ?? [L.moon.az, L.moon.el] as [number, number]))); set(U.uLkZen, k.zenith); set(U.uLkHor, k.horizon); set(U.uLkHalo, k.haloColor, k.halo); set(U.uLkCloud, k.cloud); set(U.uLkCity, k.city); set(U.uLkBankD, dirOf(...k.bank)); set(U.uLkBank, k.bankColor); U.uLkS.value.set(k.cover, k.bankTight, mod1(0.0011 * t), mod1(0.0006 * t));
  const a = g.contrast, mi = Math.pow(0.18, a), W = Math.pow(g.white, a), b = (mi / 0.18 - W) / (mi - W); U.uLkG1.value.set(a, g.white, g.toe, g.sat); U.uLkG2.value.set(g.bleed, b, W * (1 - b), g.shadowSat ?? 1); set(U.uLkGS, g.shadow); set(U.uLkGM, g.mid); set(U.uLkGH, g.high); applyWindow(s, t, L.window, L.post.distortion); applyWet(s, t, L.wet, L.post.distortion);
}
export function createLook(): Look {
  need(); return {
    glsl: LOOK_GLSL, uniforms: U as unknown as Record<string, THREE.IUniform>, apply,
    moon: s => { const m = table(s).moon; return { dir: dirOf(m.az, m.el), irradiance: [m.color[0] * m.power, m.color[1] * m.power, m.color[2] * m.power], angularRadius: m.size }; },
    dome: s => table(s).dome, post: s => table(s).post, gradeGlsl: GRADE_GLSL,
  };
}
