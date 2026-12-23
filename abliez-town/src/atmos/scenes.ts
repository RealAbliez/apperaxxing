/** Lab scenes: --scene rain | steam (built sets), ocean | falls | canal | rise | street | streetBare | whole (the real city with the blockout stand-ins of my things switched off) */
import type { CityContext, CityModule, ShotDef, ShotId, V3 } from '../core/types';
import { ALL_SHOTS } from '../core/types';
import { GeoBuilder } from '../core/kit';
import { MAT, PALETTE, lin } from '../core/canon';
import { makeSteam } from './steam';
import { late } from './stage';
import { dripEdges, roofMap } from './roof';
import { dropUniforms, makeDrips, makeRain, makeSplashes } from './rain';

const A = ALL_SHOTS as ShotId[], mod = (name: string, build: (ctx: CityContext) => Promise<void>): CityModule => ({ name, build });
const cam = (ctx: CityContext, o: Partial<ShotDef>) => { ctx.root.userData.shot = o; };
/** a wet alley at night: one warm lamp behind the subject, a dim one to the side */
function alley(ctx: CityContext) {
  const b = new GeoBuilder(3); b.with({ cls: 'street', mat: MAT.asphalt, aux: [0.5, 0, 0, 0] }, () => b.quad([-12, 0, 8], [12, 0, 8], [12, 0, -14], [-12, 0, -14]));
  b.set({ mat: MAT.concrete, grime: 0.6 }); b.box([0, 4, -9], [24, 8, 0.4], { bevel: 0.05 }); b.box([-6.5, 4, -3], [0.5, 8, 12], { bevel: 0.05 }); b.set({ mat: MAT.paintedMetal, tint: '#3a3f42' }); b.box([1.9, 0.9, -0.4], [0.5, 1.8, 0.3], { bevel: 0.1 }); b.box([-2, 0.45, -1.5], [2.4, 0.9, 0.7], { bevel: 0.03 }); b.cyl([-1.4, 0.9, -1.5], [-1.4, 1.35, -1.5], 0.26, 0.26, 24); b.cyl([-2.3, 0.9, -1.5], [-2.3, 1.3, -1.5], 0.24, 0.24, 24);
  const lamp = (p: V3, c: string, power: number, key = false) => { b.with({ cls: 'tube', tint: c, aux: [14, 0, 0, 0] }, () => b.ellipsoid(p, [0.12, 0.09, 0.12], 16, 10)); ctx.lights.add({ pos: p, color: lin(c), power, radius: 0.12, shots: A, key, shadow: key }); };
  lamp([-1.1, 2.6, -3.0], PALETTE.tungsten, 26, true); lamp([3.6, 3.4, -6.2], PALETTE.sodium, 30, true); lamp([-5.6, 3.2, 1.5], PALETTE.ember, 8); ctx.add(b.build(ctx.materials, 'alley'));
  cam(ctx, { reflectY: 0, shadowCenter: [0, 2, -3], shadowRadius: 18, camera: () => ({ pos: [0.2, 1.6, 7], target: [0, 1.7, -4], focal: 40, fstop: 2, focus: 8.6, near: 0.1, far: 400 }) });
}
/** the real city with the blockout stand-ins of my things switched off */
const real = (name: string, mods: string[], off: string[]) => mod(name, async ctx => { const F = (await import('../layout/index')).BLOCKOUT; for (const k of off) F[k] = false; const { MODULES } = await import('../core/registry'); for (const m of MODULES) if (mods.includes(m.name)) { const t0 = performance.now(); try { await (await m.load()).build(ctx); } catch (e) { console.error('module failed', m.name, e); } console.log('[build] ' + m.name, Math.round(performance.now() - t0), 'ms'); } });
const LOW = ['whale', 'people', 'traffic', 'title', 'boat', 'drop', 'stalls', 'signs', 'ocean', 'water'], ALLMODS = ['layout', 'archHigh', 'archLow', 'life', 'atmos', 'lighting'];
export const SCENES: Record<string, CityModule> = {
  steam: mod('steam', async ctx => {
    alley(ctx); late(ctx, ctx.shots[0], bank => [{ obj: makeSteam([
      { p: [-1.4, 1.36, -1.5], H: 2.6, r0: 0.2, k: 0.2, v: 0.75, dens: 3.2, lean: [0.7, 0.3], seed: 1 }, { p: [-2.3, 1.3, -1.5], H: 2.2, r0: 0.18, k: 0.22, v: 0.7, dens: 2.6, lean: [0.8, 0.2], seed: 2 },
      { p: [2.4, 0.02, -2.6], H: 4.2, r0: 0.34, k: 0.17, v: 1.0, dens: 2.2, lean: [0.9, 0.9], seed: 3 }], bank, [0.2, 1.6, 7]) }]);
  }),
  rain: mod('rain', async ctx => {
    alley(ctx); const roof = await roofMap(ctx.root, -8, 8, -9, 6, 0.08, 0, 5), edges = dripEdges(roof, 0.7, 'lab', 60, -8, 5), amb: V3 = [0.012, 0.011, 0.010]; let set = (_t: number) => {};
    late(ctx, ctx.shots[0], bank => { const D = dropUniforms(ctx, { ambient: amb, haze: 0.01, grid: bank.grid([-9, -0.5, -10], [9, 9, 8], 1.6) }, bank); set = t => D.set(t, ctx.shots[0]); const dr = makeDrips(edges, 'lab', D.u, 3); return [{ obj: makeRain({ seed: 'lab', slant: [0.2, 0, 0.5], haze: 0.01, ambient: amb, roof, grid: {}, layers: [{ box: [5, 4.2, 6], n: 9000, from: 0.6, gain: 3 }, { box: [13, 9, 15], n: 30000, from: 4, gain: 4 }] }, D.u), reflect: false }, { obj: dr.mesh }, { obj: makeSplashes({ n: 5000, x: [-6, 6], z: [-8, 4], seed: 'lab', roof, gain: 1, drips: dr.hits }, D.u) }]; }, t => set(t));
  }),
  street: real('street', ['layout', 'archLow', 'life', 'atmos', 'lighting'], LOW),
  streetBare: real('streetBare', ['layout', 'archLow', 'atmos', 'lighting'], LOW),
  canal: real('canal', ['layout', 'archLow', 'life', 'atmos', 'lighting'], [...LOW, 'lowtide']),
  rise: real('rise', ['layout', 'archLow', 'life', 'atmos', 'lighting'], LOW),
  /** sea and crest in front of a plain Wall */
  ocean: real('ocean', ['layout', 'atmos', 'lighting'], ['ocean', 'water', 'whale', 'title', 'traffic', 'people']),
  /** the same with the real Wall, Crown and Spindle */
  falls: real('falls', ['layout', 'archHigh', 'atmos', 'lighting'], ['ocean', 'water', 'title', 'wall', 'crown', 'spindle', 'fabric']),
  whole: real('whole', ALLMODS, [...LOW, 'wall', 'crown', 'spindle', 'fabric', 'tether', 'lowtide', 'lights']),
};
