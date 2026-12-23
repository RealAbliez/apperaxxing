/** SHOTS 4 and 5, the city from above: the sea over everything, water coming off the Wall, mist lying between the districts. */
import type { CityContext, ShotId, V3 } from '../core/types';
import { GATES, PLAN, R } from '../arch-high/wallplan';
import { WALL } from '../core/canon';
import { groundY } from '../layout/fabric';
import { SHOTS } from '../layout/shots';
import { makeOcean } from './ocean';
import { LEAKS, makeFalls, sprayPlumes, type Fall } from './falls';
import { SHIPS, shipAt } from '../layout/plan';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

/** metres in front of the crest arc the water needs at height y, when it left the Wall at y0: the face steps out going down, so this never cuts into a ledge */
const outside = (s: number, y0: number, slope: number) => (y: number) => [0, 15, 30, 45, 60].reduce((a, k) => a + PLAN.zAt(s, Math.max(0, y - k)), 0) / 5 + 5 + slope * (y0 - y);
/** THE fall of the last picture: over the high ledge in the dark bay between the painted letters and gate 8, wider and longer than any other, with nothing beside it */
const HERO: Fall = (() => { const s = 886, a = s / R, y0 = 784; return { pos: PLAN.wp(s, y0 + 3, 3), out: [-Math.sin(a), 0, Math.cos(a)], width: 19, fall: y0 - 20, strength: 1, a, kind: 'crack', z0: PLAN.zAt(s, y0 + 3), clear: outside(s, y0, 0.11), lean: 10, cut: 0.95, gain: 1.75, lit: 0.5, cloud: 1.15 } as Fall; })();
/** what the lens needs from the leaks. Gate 8 pours a torn curtain, gate 6 one thread the wind takes, gate 7 a middling fall; cracks and the plug run long and thin; the rest stay damp threads */
const FALLS: Fall[] = [HERO, ...LEAKS.map((l): Fall => {
  const z0 = WALL.radius - Math.hypot(l.pos[0] - WALL.cx, l.pos[2] - WALL.cz), gate = l.kind === 'gate' ? GATES.findIndex(g => Math.abs(g.a - l.a) < 0.02) : -1, main = gate >= 0 && l.width > 15, f: Fall = { ...l, z0, clear: outside(l.a * R, l.pos[1], gate >= 0 ? 0.13 : l.kind === 'crack' ? 0.16 : 0.03) };
  if (main && gate === 1) return { ...f, width: l.width * 1.5, strength: 0.85, lean: 16, cut: 0.9, gain: 1, pos: [l.pos[0] + 8 * l.out[2], l.pos[1], l.pos[2] - 8 * l.out[0]] };
  if (main && gate === 2) return { ...f, width: l.width * 0.7, strength: 0.8, lean: 66, cut: 0.72, gain: 0.85 };
  if (main) return { ...f, width: l.width * 0.8, strength: 0.85, lean: 36, cut: 0.8, gain: 0.9 };
  if (gate >= 0) return { ...f, width: l.width * 0.7, strength: 0.32, lean: 24, cut: 0.6, gain: 0.8 };
  if (l.kind === 'plug' && l.fall > 600) return { ...f, width: 13, strength: 0.8, lean: 46, cut: 0.75, gain: 0.85, cloud: 0.8 };
  if (l.kind === 'crack' && l.pos[1] > 480 && l.strength > 0.4) return { ...f, fall: l.pos[1] /* all the way down, past the ledges */, width: 9, strength: l.a > 0.05 && l.a < 0.1 ? 0.4 : 0.65, lean: l.a < 0 ? 34 : 12, cut: l.a < 0 ? 0.7 : 0.6, gain: 0.8, cloud: 0.8 };
  return { ...f, strength: l.strength * 0.5, lean: 10, cut: 0.6, gain: 0.7 };
})];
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
/** sea smoke round the hulls: their foot dissolves into the glitter instead of being cut out of it */
const shipHaze = (): Plume[] => SHIPS.filter(q => q.shots.includes(5)).map((q, i) => { const { p } = shipAt(q, 28.5), far = q.back > 1000; return { p: [p[0], p[1] + (far ? 9 : 30), p[2] + (far ? 60 : 20)], H: 0, r0: 0, k: 0, v: 0, dens: far ? 0.0030 : 0.0016, bank: [q.length * 0.95, far ? 34 : 60, far ? 170 : 60], drift: [5, 0, 3], seed: 301 + i * 2.3, tile: 210, wisp: 0.2, sky: 0.02 }; });
export async function buildReveal(ctx: CityContext) {
  const c5 = SHOTS[4].camera(27); if (ctx.shots.includes(5)) { const sea = makeOcean([c5.pos[0], 0, c5.pos[2]]); ctx.addForward(sea.mesh, { shots: [5], name: 'atmos/ocean' }); ctx.addForward(sea.haze, { shots: [5], name: 'atmos/horizon' }); ctx.onUpdate(sea.set, [5]); }
  const S = ([4, 5] as ShotId[]).filter(s => ctx.shots.includes(s)); ctx.addForward(makeFalls(FALLS, 0.17), { shots: S, name: 'atmos/falls' });
  for (const s of S) { const cam = SHOTS[s - 1].camera(s === 5 ? 27 : 20); late(ctx, s, bank => [{ obj: makeSteam([...sprayPlumes(FALLS, 0.6), ...banks(), ...(s === 5 ? shipHaze() : [])], bank, cam.pos, 4, true) }]); }
}
