/** Lab scenes for this folder: --scene hero | crowd | props | vehicles | whale | title */
import type { CityContext, CityModule, ShotId } from '../core/types';
import { ALL_SHOTS } from '../core/types';
import { GeoBuilder } from '../core/kit'; import { MAT, PALETTE, lin } from '../core/canon';
import { Figure, type FigureSpec } from './figure'; import { sit, stand, walk } from './rig'; import { PROPS, put, gullG } from './props'; import { buildHero } from './heroFigure'; import { makeWhale } from './whale'; import * as THREE from 'three';
const mod = (name: string, build: (ctx: CityContext) => Promise<void>): CityModule => ({ name, build });
const A = ALL_SHOTS as ShotId[];
/** wet floor, a glowing stall front behind the subject, moonish fill */
export function labSet(ctx: CityContext, o: { back?: boolean; z?: number; y?: number } = {}) {
  const b = new GeoBuilder(3), z = o.z ?? -6, y = o.y ?? 0; b.set({ mat: MAT.asphalt }); b.with({ cls: 'street', mat: MAT.asphalt }, () => b.quad([-12, y, 8], [12, y, 8], [12, y, -14], [-12, y, -14]));
  if (o.back ?? true) { b.with({ cls: 'tube', tint: PALETTE.tungsten, aux: [0.9, 0, 0, 0] }, () => b.quad([-5, y + 0.4, z], [5, y + 0.4, z], [5, y + 3.4, z], [-5, y + 3.4, z])); ctx.lights.add({ pos: [0, y + 2.2, z + 0.6], color: lin(PALETTE.tungsten), power: 40, radius: 0.8, shots: A, key: true, shadow: true }); }
  ctx.lights.add({ pos: [-5, y + 5, 5], color: lin(PALETTE.moon), power: 90, radius: 0.5, shots: A, key: true }); ctx.add(b.build(ctx.materials, 'lab'), {});
}
export const CREW: FigureSpec[] = [
  { seed: 1, build: { H: 1.67, shoulder: 0.93, girth: 0.98, hip: 1.02 }, coat: 'long', head: 'bun', scarf: true, hoodDown: true, col: { coat: '#4a3b2c', scarf: PALETTE.rustRed, legs: '#14181b', boots: '#22302c' } },
  { seed: 2, build: { H: 1.80, shoulder: 1.06, girth: 1.06, hip: 1.0 }, coat: 'mid', head: 'hood', col: { coat: '#33402f', legs: '#1a1d22' }, pack: true },
  { seed: 3, build: { H: 1.58, shoulder: 0.95, girth: 1.12, hip: 1.08 }, coat: 'poncho', head: 'brim', col: { coat: '#6d6a5b', legs: '#20201f', head: '#2b2a26' }, coatMat: MAT.tarp },
  { seed: 4, build: { H: 1.74, shoulder: 1.0, girth: 0.95, hip: 0.95 }, coat: 'jacket', head: 'beanie', col: { coat: '#1d2a33', legs: '#2b2620', head: '#5b2a20' }, stripe: true },
  { seed: 5, build: { H: 1.70, shoulder: 1.02, girth: 1.14, hip: 1.05 }, coat: 'shirt', head: 'short', apron: true, col: { coat: '#6a6459', legs: '#17191c', apron: PALETTE.bone }, boots: 'shoes' },
  { seed: 6, build: { H: 1.63, shoulder: 0.94, girth: 1.0, hip: 1.05 }, coat: 'puffer', head: 'bob', col: { coat: '#57231b', legs: '#15181d' }, boots: 'shoes' },
  { seed: 7, build: { H: 1.76, shoulder: 1.04, girth: 1.0, hip: 0.98 }, coat: 'jacket', head: 'cap', col: { coat: '#4b4f46', legs: '#1b1f26', head: '#23303a' } },
];
/** the real city with the blockout versions of my things switched off */
const real = (name: string, mods: string[]) => mod(name, async ctx => { const L = await import('../layout/index'), F = L.BLOCKOUT; for (const k of ['whale', 'people', 'traffic', 'title', 'boat']) F[k] = false; if (mods.includes('archLow')) for (const k of ['drop', 'stalls', 'signs']) F[k] = false; const { MODULES } = await import('../core/registry'); for (const m of MODULES) if (mods.includes(m.name)) { const t0 = performance.now(); try { await (await m.load()).build(ctx); } catch (e) { console.error('module failed', m.name, e); } console.log('[build] ' + m.name, Math.round(performance.now() - t0), 'ms'); } });
export const SCENES: Record<string, CityModule> = {
  lifeOnly: real('lifeOnly', ['life']), city: real('city', ['layout', 'life', 'lighting']), cityLow: real('cityLow', ['layout', 'archLow', 'life', 'lighting']), cityAll: real('cityAll', ['layout', 'archHigh', 'archLow', 'life', 'lighting', 'atmos']),
  whale: mod('whale', async ctx => { const w = makeWhale(); ctx.addForward(w.points); const I = new THREE.Matrix4().makeTranslation(0, 800, 0); ctx.onUpdate(t => w.update(t, I)); const b = new GeoBuilder(3); b.box([0, 0, 0], [10, 10, 10]); ctx.add(b.build(ctx.materials, 'dummy')); }),
  hero: mod('hero', async ctx => { labSet(ctx, { z: -5 }); const h = buildHero(ctx); h.f.group.rotation.y = Math.PI; ctx.add(h.f.group); console.log('[build] hero tris', h.f.tris); ctx.onUpdate(t => h.update(t - 6, -0.72 * (t - 6))); }),
  props: mod('props', async ctx => { labSet(ctx, { z: -9 }); ctx.lights.add({ pos: [3, 5, 7], color: lin(PALETTE.tungsten), power: 60, radius: 0.6, shots: A, key: true, shadow: true }); const b = new GeoBuilder(3), N = Object.keys(PROPS); let q = 0; for (const [i, n] of N.entries()) { const hang = /hanging|squid|Lantern|ladles|scale/.test(n), x = (i % 10 - 4.5) * 1.05, z = 4 - Math.floor(i / 10) * 1.35, t0 = b.triangles; put(b, n, [x, hang ? 1.1 : 0, z], 0.35); console.log('[build] prop', n, b.triangles - t0); q++; } void q; b.append(gullG(), new THREE.Matrix4().makeTranslation(4, 1.3, -1.4).multiply(new THREE.Matrix4().makeScale(1, 1, 1))); ctx.add(b.build(ctx.materials, 'props')); }),
  sit: mod('sit', async ctx => { labSet(ctx, { z: -4 }); const b = new GeoBuilder(3); b.with({ mat: MAT.wood, tint: '#6f5238' }, () => b.box([0, 1.08, -0.6], [6, 0.05, 0.4])); const acts = ['eat', 'talk', 'drink', 'eat', 'rest'] as const; for (const [i, c] of [1, 5, 6, 0, 3].entries()) { const x = (i - 2) * 0.95; b.with({ mat: MAT.plastic, tint: '#8E2F22' }, () => { b.cyl([x, 0.64, 0], [x, 0.69, 0], 0.16, 0.17, 16); b.cyl([x, 0, 0], [x, 0.64, 0], 0.03, 0.03, 8); }); const f = new Figure({ ...CREW[c], cell: 0.02, ...(c === 0 ? { coat: 'mid' as const } : {}) }, ctx); f.group.position.set(x, 0, 0); f.group.rotation.y = Math.PI; ctx.add(f.group); ctx.onUpdate(t => f.update(sit(f.b, { seat: 0.69, counter: [1.1, 0.5], seed: i + 1, act: acts[i] }, t), t)); } ctx.add(b.build(ctx.materials, 'bench')); }),
  gait: mod('gait', async ctx => { // eight moments of one stride: upper row from behind, lower row from the side
    labSet(ctx, { z: -3 }); for (let r = 0; r < 2; r++) for (let k = 0; k < 8; k++) { const f = new Figure({ ...CREW[r ? 6 : 0], cell: 0.026 }, ctx); f.group.position.set((k - 3.5) * 0.95, r ? 0 : 2.2, 0); f.group.rotation.y = r ? Math.PI / 2 : Math.PI; ctx.add(f.group); ctx.onUpdate(t => { const u = (k / 8) * 2 * 0.52 / 0.72; void t; f.update(walk(f.b, { speed: 0.72, step: 0.52, start: -0.72 * u }, u), u); }); await ctx.yield(); }
  }),
  crowd: mod('crowd', async ctx => {
    labSet(ctx); let i = 0; for (const s of CREW) { const f = new Figure(s, ctx); f.group.position.set((i - 3) * 1.0, 0, 0); f.group.rotation.y = Math.PI; console.log('[build] person', s.coat, s.head, f.tris); ctx.add(f.group); const k = i; ctx.onUpdate(t => f.update(k % 2 ? stand(f.b, { seed: k }, t) : walk(f.b, { speed: 0.8, step: 0.52, seed: k, phase: k * 0.13, start: -0.8 * t }, t), t)); i++; await ctx.yield(); }
  }),
};
