/** SHOT 2, the market street: steam that backlights the umbrella figure, light rain, splashes, drips. Positions follow layout/drop.ts and the stalls of arch-low. */
import type { CityContext, V3 } from '../core/types';
import { STALL_ANCHORS } from '../arch-low/stalls';
import { STREET } from '../layout/drop';
import { SHOTS } from '../layout/shots';
import { makeSteam, type Plume } from './steam';
import { dropUniforms, makeDrips, makeRain, makeSplashes } from './rain';
import { dripEdges, roofMap } from './roof';
import { late } from './stage';

export function streetPlumes(): Plume[] {
  const N = STALL_ANCHORS.find(a => a.kind === 'noodles') as unknown as { steam?: V3[]; p: V3 }, pots = N.steam ?? [[-3.4, 15.4, -29.9], [-2.9, 15.4, -29.9], [-1.4, 15.4, -29.9]] as V3[], Y = STREET, o: Plume[] = [];
  // the kitchen: three pots breathe up into the hood, and what the hood misses rolls out under the awning toward us
  pots.forEach((p, i) => { o.push({ p: [p[0], p[1] - 0.04, p[2]], H: [2.0, 1.5, 2.1][i], r0: 0.17, k: 0.24, v: 0.62 + 0.07 * i, dens: [2.8, 1.2, 3.2][i], lean: [0.25 - 0.1 * i, 0.95], wisp: 0.62, seed: 1 + i }); });
  o.push({ p: [-2.3, Y + 2.15, -27.9], H: 0, r0: 0, k: 0, v: 0, dens: 0.55, bank: [2.4, 0.75, 1.15], drift: [0.10, 0, 0.16], wisp: 0.85, seed: 5, tile: 1.8 });
  // close behind her shoulder, inside the backlight: this is what draws her rim. The grate beside her only sends thin veils across the gap, so the street reads through them
  o.push({ p: [0.42, Y + 0.02, -26.9], H: 1.9 /* measured: at 4.6 m it hung gold across the gap, close to the lens, and hid the tall house */, r0: 0.28, k: 0.22, v: 0.8, dens: 0.42, lean: [0.35, 0.6], wisp: 1, seed: 7, fade: 0.6, tile: 1.9, sky: 0.05 }, { p: [-0.15, Y + 0.02, -27.2], H: 3.2, r0: 0.16, k: 0.25, v: 0.75, dens: 1.3, lean: [-1.2, 0.5], wisp: 0.9, seed: 6.3, fade: 0.6 }, { p: [-0.72, Y, -25.9], H: 2.9, r0: 0.34, k: 0.2, v: 0.6, dens: 1.15, lean: [-0.3, 0.3], wisp: 0.7, seed: 8, tile: 1.6 });
  // extractor stack, high over the stall, into the light of the board and the coral sign
  o.push({ p: [-2.05, Y + 5.45, -30.45], H: 6.5, r0: 0.24, k: 0.2, v: 1.5, dens: 2.6, lean: [1.5, 1.9], wisp: 0.6, seed: 9, fade: 0.5 });
  // other trades: grill smoke, tea urns, kelp boilers
  o.push({ p: [4.6, Y + 1.05, -26.4], H: 3.0, r0: 0.3, k: 0.2, v: 0.8, dens: 1.1, lean: [-0.6, 0.7], wisp: 0.75, seed: 11 }, { p: [3.2, Y + 1.15, -41.0], H: 2.6, r0: 0.25, k: 0.26, v: 0.7, dens: 1.8, lean: [-0.3, 0.9], seed: 12 }, { p: [-2.0, Y + 1.1, -48.2], H: 3.2, r0: 0.3, k: 0.26, v: 0.8, dens: 1.7, lean: [0.4, 1.0], seed: 13 }, { p: [2.2, Y + 1.1, -56], H: 3.6, r0: 0.35, k: 0.26, v: 0.8, dens: 1.5, lean: [-0.4, 1.2], seed: 14 });
  // drains and wall vents up the street: each one sets the thing behind it back a step
  o.push({ p: [1.25, Y, -37.4], H: 5.0, r0: 0.4, k: 0.24, v: 0.8, dens: 0.30, lean: [0.5, 1.5], wisp: 0.85, seed: 15, sky: 0.05 }, { p: [-0.6, Y, -52.5], H: 3.4, r0: 0.6, k: 0.27, v: 0.9, dens: 0.26, lean: [0.9, 2.2], wisp: 0.6, seed: 16, sky: 0.05 }, { p: [1.6, Y, -67], H: 3.6, r0: 0.9, k: 0.3, v: 1.0, dens: 0.20, lean: [-1, 3], wisp: 0.5, seed: 17, sky: 0.05 });
  o.push({ p: [-6.6, Y + 4.6, -34.6], H: 4.8, r0: 0.2, k: 0.25, v: 0.9, dens: 1.9, lean: [1.7, 1.2], wisp: 0.6, seed: 18 }, { p: [6.4, Y + 5.2, -38.4], H: 5.4, r0: 0.22, k: 0.24, v: 1.0, dens: 0.65, lean: [-1.6, 1.4], wisp: 0.8, seed: 19 });
  // spray and breath along the deck, and the soft end of the street under the Knuckle
  o.push({ p: [0.3, Y + 0.42, -33], H: 0, r0: 0, k: 0, v: 0, dens: 0.10, bank: [5.5, 0.62, 8], drift: [0.05, 0, 0.35], wisp: 0.25, seed: 21, tile: 3.2 }, { p: [0.2, Y + 0.9, -72], H: 0, r0: 0, k: 0, v: 0, dens: 0.05, bank: [6.5, 1.5, 9] /* knee to head height: the tall house behind must stand clear of it, or the canyon loses its forty storeys */, drift: [0.1, 0, 0.5], wisp: 0.3, seed: 22, tile: 8 });
  return o;
}
export async function buildStreet(ctx: CityContext) {
  const cam = SHOTS[1].camera(9), Y = STREET; await ctx.yield('rain'); const roof = await roofMap(ctx.root, -9.5, 9.5, -92, -13, 0.08, Y, Y + 6.6, () => ctx.yield('rain'));
  const edges = dripEdges(roof, Y + 1.9, 'drips2', 230, -46, -16.5); let set: ((t: number) => void) | null = null;
  late(ctx, 2, bank => {
    const D = dropUniforms(ctx, { ambient: [0.012, 0.011, 0.010], haze: 0.016, grid: bank.grid([-10, Y - 0.5, -92], [10, Y + 13, -12], 1.6) }, bank); set = t => D.set(t, 2, true);
    const rain = makeRain({ seed: 'rain2', slant: [0.75, 0, 0.55], haze: 0.016, ambient: [0.012, 0.011, 0.010], roof, grid: {}, calm: { z: -27.6, box: [-4.7, -0.25, 13.9, 15.75] } /* the guests at the counter and the woman with the umbrella; the blue gap right of them stays as it is */, layers: [{ box: [8, 5, 6], n: 9000, from: 3.4, gain: 9 }, { box: [13, 9, 17], n: 30000, from: 5, gain: 20 }, { box: [18, 15, 36], n: 26000, from: 18, gain: 62 }] }, D.u);
    const drips = makeDrips(edges, 'drip2', D.u, 14), splash = makeSplashes({ n: 5200, x: [-6.8, 6.8], z: [-38, -16.5], seed: 'splash2', roof, gain: 4, drips: drips.hits }, D.u);
    return [{ obj: makeSteam(streetPlumes(), bank, cam.pos) }, { obj: rain, reflect: false }, { obj: drips.mesh, reflect: false }, { obj: splash, reflect: false }];
  }, t => set?.(t));
}
