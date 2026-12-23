/** Casting: turns a FigureSpec plus an action into somebody standing in the city. All motion is a pure function of film time. */
import * as THREE from 'three';
import type { CityContext, ShotId, V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { Rng, noise1 } from '../core/rng';
import { Figure, type FigureSpec } from './figure';
import { walk, type ArmFK, type GaitOpt, type Pose } from './rig';
import { aim, umbrella } from './carry';
import { grip } from './heroFigure';
const TAU = Math.PI * 2;
export const HOLD: ArmFK = { flex: 0.75, abd: 0.30, twist: 0.45, elbow: 1.35 };
export interface Cast { p: V3; /** radians clockwise from north */ heading: number; shots: ShotId[]; act: (f: Figure, t: number) => Pose; cast?: boolean; with?: (f: Figure) => void }
export function person(ctx: CityContext, spec: FigureSpec, o: Cast): Figure {
  // the damp gets into everybody's lungs: scarves and masks are worn over the nose. (No face is ever visible in this film.)
  const f = new Figure({ snood: ['#2a2622', '#3a2a24', '#23303a', '#33352c', '#1f2628'][spec.seed % 5], ...spec }, ctx); f.group.position.set(...o.p); f.group.rotation.y = Math.PI - o.heading; o.with?.(f); ctx.add(f.group, { shots: o.shots, cast: o.cast ?? true }); ctx.onUpdate(t => f.update(o.act(f, t), t), o.shots); return f;
}
/** a plain umbrella over the right (or left) shoulder. lean > 0 tips it forward, which also hides whoever comes toward the lens */
export function brolly(ctx: CityContext, f: Figure, o: { color?: string; seed?: number; lean?: number; side?: 'L' | 'R'; toward?: number; radius?: number; seg?: [number, number] } = {}) {
  const b = new GeoBuilder(o.seed ?? 4), sd = o.seed ?? 4; umbrella(b, { radius: o.radius ?? 0.54, color: o.color ?? PALETTE.bone, seed: sd, plain: true, shaft: 0.84, seg: o.seg ?? [6, 4] }); const s0 = o.side ?? 'R', sx = s0 === 'R' ? 1 : -1;
  f.attach(b.build(ctx.materials, 'life/brolly'), (s, t) => { const g = grip(s, s0, 0.075), h = s.j.top, top: V3 = [h[0] * 0.8 + (o.toward ?? 0) - sx * 0.03, g[1] + 0.84, h[2] + (o.lean ?? 0) + 0.02 * (noise1(t * 0.7, sd) - 0.5)]; return aim(g, v3.sub(top, g), [0.3, 0, 1]); });
}
/** arm that carries an umbrella, in chest bind space */
export const holdArm = (sx: 1 | -1, H: number) => (_t: number, c: number) => { const k = H / 1.72; return { hand: [sx * 0.150 * k, (1.27 + 0.006 * Math.cos(2 * TAU * c + 0.8)) * k, 0.22 * k] as V3, pole: [sx * 0.34, -1, -0.30] as V3, grip: [-sx * 0.5, -1.25, 0] as [number, number, number] }; };
export const stroll = (g: GaitOpt, t0: number) => (f: Figure, t: number) => walk(f.b, g, t - t0);
/** a wardrobe for the crowd: everything people own that keeps water out. Muddy, no two the same */
const COATS = ['#3b352c', '#2e3a33', '#4a3a2c', '#263039', '#54504a', '#4b2620', '#3e4447', '#5a5140', '#2a2622', '#39424a'];
export function passerBy(seed: number, o: Partial<FigureSpec> & { away?: boolean } = {}): FigureSpec {
  const r = new Rng('pb' + seed), H = r.range(1.56, 1.84), coat = o.coat ?? r.weighted([['long', 3], ['mid', 4], ['jacket', 2], ['poncho', 2], ['puffer', 1]] as const), head = o.head ?? (coat === 'poncho' ? r.pick(['hood', 'brim'] as const) : o.away === false ? r.pick(['hood', 'hood', 'brim'] as const) : r.weighted([['hood', 4], ['cap', 1], ['beanie', 2], ['bun', 1], ['bob', 2], ['brim', 1]] as const));
  return { seed, build: { H, shoulder: r.range(0.9, 1.06), girth: r.range(0.93, 1.14), hip: r.range(0.95, 1.08) }, coat, head, scarf: r.chance(0.35) && head !== 'hood' && coat !== 'poncho', pack: coat !== 'poncho' && r.chance(0.22), hoodDown: false, coatMat: coat === 'poncho' ? MAT.tarp : undefined, boots: r.chance(0.6) ? 'wellies' : 'shoes', col: { coat: r.pick(COATS), legs: r.pick(['#17191c', '#22211f', '#1b2026']), head: r.pick(['#2b2a26', '#4b2620', '#23303a']), scarf: r.pick([PALETTE.rust, '#6d6a5b', '#7b3f2a']), pack: r.pick(['#3b3f30', '#2a2d33', '#4d3a28']) }, ...o };
}
