/** SHOTS 4 and 5, the city from above: the sea over everything, water coming off the Wall, mist lying between the districts. */
import type { CityContext, ShotId, V3 } from '../core/types';
import type { Leak } from '../arch-high/wallplan';
import { groundY } from '../layout/fabric';
import { SHOTS } from '../layout/shots';
import { makeOcean } from './ocean';
import { LEAKS, makeFalls, sprayPlumes } from './falls';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

/** what the lens needs from the leaks: three great gates and the longest cracks stand out, the rest stay damp threads */
const BROAD = (l: Leak) => l.kind === 'gate' && l.width > 15 && l.fall > 500; /* one gate pours a whole sheet: moved 9 m along the Wall so it stays inside its opening */
const FALLS: Leak[] = LEAKS.map(l => BROAD(l) ? { ...l, width: l.width * 3, strength: 0.95, pos: [l.pos[0] + 9 * l.out[2], l.pos[1], l.pos[2] - 9 * l.out[0]] as V3 } : l.width > 15 ? { ...l, width: l.width * 1.35, strength: Math.max(l.strength, 0.85) } : l.kind === 'crack' && l.fall > 500 ? { ...l, width: Math.max(l.width, 8), strength: 0.8 } : { ...l, strength: l.strength * 0.55 });
/** mist lying in the streets of shot 5, laid out through the lens: [x on a 960 px frame, metres away, half width, half height, half depth, density, light from the sky]. Rows go from the foot of the Wall toward us; roofs and towers stand out of them,
 * so each row of town separates from the next. Agent 6's fog is the even layer; these are its shapes */
const ROWS: [number, number, number, number, number, number, number][] = [
  [120, 5720, 560, 125, 210, 0.0060, 0.026], [330, 5650, 420, 110, 200, 0.0050, 0.022], [480, 5780, 460, 130, 210, 0.0060, 0.026], [690, 5820, 520, 120, 220, 0.0055, 0.024], [880, 5760, 480, 120, 220, 0.0060, 0.026],
  [40, 5120, 400, 90, 200, 0.0055, 0.022], [285, 5180, 330, 80, 170, 0.0055, 0.022], [500, 5060, 360, 92, 180, 0.0060, 0.026], [805, 5140, 440, 88, 190, 0.0055, 0.024],
  [170, 4640, 330, 78, 160, 0.0050, 0.018], [425, 4560, 270, 80, 150, 0.0060, 0.026], [650, 4660, 400, 92, 170, 0.0065, 0.030], [900, 4600, 330, 80, 160, 0.0055, 0.024],
  [70, 4180, 260, 66, 130, 0.0050, 0.016], [345, 4150, 240, 70, 130, 0.0055, 0.022], [575, 4200, 260, 72, 130, 0.0060, 0.026], [775, 4120, 270, 70, 130, 0.0055, 0.024], [950, 4200, 220, 70, 130, 0.0055, 0.022],
  [215, 3860, 210, 58, 110, 0.0050, 0.016], [470, 3880, 210, 60, 110, 0.0055, 0.022], [690, 3850, 230, 60, 110, 0.0055, 0.022]];
function banks(): Plume[] {
  return ROWS.map(([px, D, rx, ry, rz, dens, sky], i) => { const a = 25 * Math.PI / 180 + Math.atan((px - 480) / 1067), x = -2049 + D * Math.sin(a), z = 2883 - D * Math.cos(a); return { p: [x, groundY(x, z) + 48 + ry * 0.85 /* tops clear of the even fog layer (88 m), which would swallow them */, z] as V3, H: 0, r0: 0, k: 0, v: 0, dens: dens * 1.7, sky: sky * 3, bank: [rx, ry, rz] as V3, drift: [3.4, 0, 2.2] as V3, seed: 101 + i * 1.7, tile: 260 + rx * 0.35, wisp: 0.25, amb: 1.2 }; });
}
export async function buildReveal(ctx: CityContext) {
  const c5 = SHOTS[4].camera(27); if (ctx.shots.includes(5)) ctx.addForward(makeOcean([c5.pos[0], 0, c5.pos[2]]), { shots: [5], name: 'atmos/ocean' });
  const S = ([4, 5] as ShotId[]).filter(s => ctx.shots.includes(s)); ctx.addForward(makeFalls(FALLS, 0.34), { shots: S, name: 'atmos/falls' });
  for (const s of S) { const cam = SHOTS[s - 1].camera(s === 5 ? 27 : 20); late(ctx, s, bank => [{ obj: makeSteam([...sprayPlumes(FALLS, 0.6), ...banks()], bank, cam.pos, 4, true) }]); }
}
