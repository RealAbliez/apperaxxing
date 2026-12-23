/** THE HERO OF SHOT 2: a woman with a patched umbrella and a net bag, walking slowly toward the noodle stall. */
import * as THREE from 'three';
import type { CityContext, V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { noise1 } from '../core/rng';
import { Figure, type FigureSpec } from './figure';
import { walk, type Solved } from './rig';
import { aim, netBag, umbrella } from './carry';
export const HERO_SPEC: FigureSpec = {
  seed: 1, build: { H: 1.67, shoulder: 0.90, girth: 0.97, hip: 1.02 }, coat: 'long', head: 'bun', scarf: true, hoodDown: true, belt: true, hem: 0.29, flare: 1.05, cell: 0.0145, detail: 1,
  col: { coat: '#5b4a38', scarf: PALETTE.rustRed, legs: '#15191c', boots: '#2a3a34' },
  armR: { flex: 0.75, abd: 0.30, twist: 0.45, elbow: 1.35 }, armL: { flex: 0.05, abd: 0.30, twist: 0.2, elbow: 0.12 },
};
export const HERO_GAIT = { speed: 0.72, step: 0.53 };
const TAU = Math.PI * 2;
/** returns the figure and its update; local time s = 0 at the start of the shot. The figure's group is placed by the caller, facing +Z */
export function buildHero(ctx: CityContext, o: { cell?: number; speed?: number; step?: number } = {}) {
  const G = { speed: o.speed ?? HERO_GAIT.speed, step: o.step ?? HERO_GAIT.step }, slow = G.speed < 0.6 ? 1 : 0;
  const f = new Figure({ ...HERO_SPEC, ...(o.cell ? { cell: o.cell } : {}) }, ctx), ub = new GeoBuilder(21), nb = new GeoBuilder(22);
  umbrella(ub, { radius: 0.56, color: '#cdbf9f', patch: PALETTE.rust, seed: 8, shaft: 0.90 }); netBag(nb);
  const um = ub.build(ctx.materials, 'life/umbrella'), bag = nb.build(ctx.materials, 'life/netbag');
  // the wrist strap of the bag cuts across the fingers: a short bar of rope inside the fist hides the join
  const cyc = (t: number) => G.speed * t / (2 * G.step);
  f.attach(um, (s, t) => { const g = grip(s, 'R', 0.075), head = s.j.top, ph = TAU * cyc(t - 0.12), top: V3 = [head[0] * 0.75 - 0.045 + 0.012 * Math.cos(ph), g[1] + 0.86, head[2] - 0.02 + 0.010 * Math.sin(2 * ph) + 0.02 * (noise1(t * 0.6, 4) - 0.5)]; return aim(g, v3.sub(top, g), [0.35, 0, 1]).multiply(new THREE.Matrix4().makeRotationY(0.3 + 0.12 * (noise1(t * 0.35, 9) - 0.5))); });
  f.attach(bag, (s, t) => { const g = grip(s, 'L', 0.085), ph = TAU * cyc(t - 0.22); return aim(g, [0.03 + 0.045 * Math.cos(ph), 1, 0.075 * Math.cos(ph + 0.4)], [0.4, 0, 1]).multiply(new THREE.Matrix4().makeRotationY(0.25 * Math.cos(ph - 0.8))); });
  const upd = (s: number, start = 0) => f.update(walk(f.b, { ...G, duty: slow ? 0.68 : 0.64, seed: 5, start, phase: 0.08, lean: 0.05, hunch: 0.10, sway: slow ? 0.027 : 0.021, bob: slow ? 0.009 : 0.013, headDown: 0.13, toeOut: 0.10, width: 0.07,
    armR: (t, c) => ({ hand: [-0.150, 1.235 + 0.006 * Math.cos(2 * TAU * c + 0.8), 0.215], pole: [-0.34, -1, -0.30], grip: [0.5, -1.25, 0] }),
    armL: (t, c) => ({ flex: 0.02 + 0.085 * Math.cos(TAU * c + 2.9), abd: 0.135 + 0.01 * Math.sin(TAU * c), twist: 0.15, elbow: 0.10 + 0.03 * Math.cos(TAU * c + 2.4), wrist: 0.05 }) }, s), s);
  return { f, um, bag, update: upd };
}
/** centre of the closed fist */
export function grip(s: Solved, side: 'L' | 'R', d: number): V3 { const w = side === 'L' ? s.j.wrL : s.j.wrR, h = side === 'L' ? s.j.haL : s.j.haR; return v3.add(w, v3.mul(v3.norm(v3.sub(h, w)), d)); }
void MAT;
