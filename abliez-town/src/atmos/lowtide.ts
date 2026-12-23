/** SHOT 1, the canal: breath on the water, lit steam in the mouth of the Drop, three outfalls, drizzle round the lamps. The water itself is canal.ts */
import type { CityContext, V3 } from '../core/types';
import { MOUTH, STILTS } from '../layout/lowtide';
import { SHOTS } from '../layout/shots';
import { Rng } from '../core/rng';
import type { Leak } from '../arch-high/wallplan';
import { makeOutfalls } from './outfall';
import { dropUniforms, makeRain } from './rain';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

export function canalPlumes(): Plume[] {
  const r = new Rng('canal-mist'), o: Plume[] = [], [gx, gy, gz] = MOUTH.glow;
  // the lit slot: steam from forty storeys of kitchens leaning out over the water
  o.push({ p: [gx - 4, 15, gz + 14], H: 62, r0: 5, k: 0.20, v: 2.2, dens: 0.050, lean: [10, 34], wisp: 0.4, seed: 1, fade: 0.4 }, { p: [gx + 5, 17, gz + 6], H: 74, r0: 6, k: 0.18, v: 2.5, dens: 0.045, lean: [-8, 40], wisp: 0.45, seed: 2, fade: 0.4 }, { p: [gx, gy - 6, gz + 24], H: 0, r0: 0, k: 0, v: 0, dens: 0.018, bank: [24, 17, 26], drift: [0.2, 0, 1.0], seed: 3, tile: 26, wisp: 0.3 });
  // spray where the outfalls strike
  MOUTH.outfalls.forEach(([x, y, R], i) => o.push({ p: [x, 0.1, MOUTH.z + 5], H: y * 1.5, r0: 1.4 + R, k: 0.42, v: 1.1, dens: 0.16, lean: [1, 5], wisp: 0.3, seed: 5 + i, fade: 0.4 }));
  // mist lying on the canal in torn rafts, thicker far off, drifting south with the air that falls out of the Drop
  for (let z = 384; z > 70; z -= r.range(16, 30)) { const far = (400 - z) / 330; o.push({ p: [r.range(-12, 12), 0.65 + 1.3 * far, z], H: 0, r0: 0, k: 0, v: 0, dens: 0.060 - 0.028 * far, bank: [r.range(9, 16), 0.75 + 1.7 * far, r.range(9, 17)], drift: [r.range(-0.06, 0.1), 0, r.range(0.25, 0.5)], seed: 10 + o.length, tile: 7 + 9 * far, wisp: 0.35 }); }
  // stove pipes and bilge vents along the banks
  for (const s of [-1, 1]) for (let z = 372; z > 90; z -= r.range(28, 52)) o.push({ p: [s * r.range(19, 25), r.range(5, 13), z], H: r.range(7, 13), r0: 0.28, k: 0.17, v: 1.1, dens: 1.1, lean: [r.range(-1, 2), r.range(2, 5)], wisp: 0.6, seed: 40 + o.length });
  void STILTS; return o;
}
export async function buildLowtideAir(ctx: CityContext) {
  const cam = SHOTS[0].camera(3), amb: V3 = [0.009, 0.010, 0.011]; let set: ((t: number) => void) | null = null;
  ctx.addForward(makeOutfalls(MOUTH.outfalls.map(([x, y, R]): Leak => ({ pos: [x, y - R * 0.7, MOUTH.z + 1.2], out: [0, 0, 1], width: R * 1.5, fall: y - R * 0.7, strength: 0.9, a: 0, kind: 'gate' })), 0.05, 0.03), { shots: [1] });
  late(ctx, 1, bank => {
    const D = dropUniforms(ctx, { ambient: amb, haze: 0.006, grid: bank.grid([-30, -1, 290], [30, 17, 404], 3.4) }, bank); set = t => D.set(t, 1);
    const rain = makeRain({ seed: 'rain1', slant: [0.3, 0, 0.6], haze: 0.006, ambient: amb, roof: null, grid: {}, layers: [{ box: [6, 5, 7], n: 6000, from: 1.0, gain: 3.2 }, { box: [18, 11, 22], n: 26000, from: 5, gain: 5 }, { box: [44, 18, 62], n: 24000, from: 22, gain: 22 }] }, D.u);
    return [{ obj: makeSteam(canalPlumes(), bank, cam.pos, 5) }, { obj: rain, reflect: false }];
  }, t => set?.(t));
}
