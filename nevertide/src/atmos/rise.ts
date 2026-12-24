/** SHOT 3, the rise: rain that streams down past a climbing lens, vents breathing off the walls, thin floors of mist between them. */
import type { CityContext, V3 } from '../core/types';
import { DROP_LAMPS, dropFace } from '../layout/drop';
import { SHOTS } from '../layout/shots';
import { Rng } from '../core/rng';
import { dropUniforms, makeRain } from './rain';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

export function risePlumes(): Plume[] {
  const r = new Rng('rise-steam'), o: Plume[] = []; // vents sit near lamps: steam nobody can see is wasted
  for (const l of DROP_LAMPS) { if (!l.shots.includes(3) || l.p[1] < 42 || l.p[1] > 150 || l.p[2] > -38 || l.p[2] < -150 || !r.chance(0.42)) continue; const z = l.p[2] - r.range(-2, 2), y = l.p[1] - r.range(1.5, 4), x = dropFace(l.side, z, y); o.push({ p: [x - l.side * 0.3, y, z], H: r.range(5, 11), r0: r.range(0.18, 0.35), k: r.range(0.17, 0.26), v: r.range(0.9, 1.5), dens: r.range(1.0, 1.9), lean: [-l.side * r.range(1, 2.6), r.range(0.5, 2.5)], wisp: 0.6, seed: 1 + o.length }); }
  for (const [y, z, d] of [[58, -84, 0.014], [83, -104, 0.012], [112, -128, 0.011], [140, -170, 0.010]] as const) o.push({ p: [0, y, z], H: 0, r0: 0, k: 0, v: 0, dens: d, bank: [9, 7, 26], drift: [0.1, 0, 1.0], seed: 80 + y, tile: 17, wisp: 0.35 });
  return o;
}
export async function buildRise(ctx: CityContext) {
  const cam = SHOTS[2].camera(14.5), amb: V3 = [0.009, 0.011, 0.013]; let set: ((t: number) => void) | null = null;
  late(ctx, 3, bank => {
    const D = dropUniforms(ctx, { ambient: amb, haze: 0.007, grid: bank.grid([-12, 40, -120], [12, 210, -16], 3.6) }, bank); set = t => D.set(t, 3);
    const rain = makeRain({ seed: 'rain3', slant: [0.25, 0, 0.7], haze: 0.007, ambient: amb, roof: null, grid: {}, layers: [{ box: [8, 7, 9], n: 9000, from: 1.0, gain: 3.4 }, { box: [22, 18, 28], n: 32000, from: 6, gain: 8 }, { box: [40, 40, 70], n: 20000, from: 24, gain: 26 }] }, D.u);
    return [{ obj: makeSteam(risePlumes(), bank, cam.pos, 5) }, { obj: rain, reflect: false }];
  }, t => set?.(t));
}
