/** SHOTS 4 and 5, the city from above: the sea over everything, water coming off the Wall, mist lying between the districts, roofs steaming. */
import type { CityContext, ShotId, V3 } from '../core/types';
import { CROWN, SPINDLE } from '../core/canon';
import { Rng, clamp } from '../core/rng';
import { fabric } from '../layout/fabric';
import { SHOTS } from '../layout/shots';
import { makeOcean } from './ocean';
import { LEAKS, makeFalls, sprayPlumes } from './falls';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

/** low banks where the ground is open: round the Spindle, along the old ship channel, before the Crown, under the Wall. Agent 6's fog is the even layer; these are its shapes */
function banks(): Plume[] {
  const o: Plume[] = [], b = (x: number, y: number, z: number, rx: number, ry: number, rz: number, d: number) => o.push({ p: [x, y, z], H: 0, r0: 0, k: 0, v: 0, dens: d, bank: [rx, ry, rz], drift: [3.4, 0, 2.6], seed: 101 + o.length * 1.7, tile: Math.max(260, rx * 0.8), wisp: 0.25, amb: 1.25 });
  const [sx, sz] = [SPINDLE.x, SPINDLE.z]; b(sx - 330, 120, sz + 260, 420, 85, 240, 0.0050); b(sx + 270, 135, sz + 420, 380, 80, 260, 0.0042); b(sx + 520, 150, sz + 40, 360, 105, 210, 0.0050);
  b(CROWN.x - 60, 140, CROWN.z + 560, 520, 85, 230, 0.0040); b(CROWN.x + 520, 150, CROWN.z + 180, 420, 95, 300, 0.0042); b(-1180, 105, -900, 460, 70, 420, 0.0044); b(-760, 110, 180, 430, 64, 260, 0.0036); b(80, 120, -520, 420, 66, 220, 0.0036);
  for (const [x, z, k] of [[-1500, -2380, 1], [-620, -2520, 0.9], [260, -2560, 1], [1080, -2460, 0.95], [1900, -2180, 1]]) b(x, 135, z, 560, 105, 230, 0.0046 * k); return o;
}
/** boiler plumes from roofs, chosen among the lots the lens sees */
function roofs(shot: ShotId, n: number): Plume[] {
  const c = SHOTS[shot - 1].camera(shot === 5 ? 28 : 21), f = [c.target[0] - c.pos[0], c.target[2] - c.pos[2]], l = Math.hypot(f[0], f[1]), r = new Rng('roof-steam' + shot), L = fabric().filter(q => { if (!q.shots.includes(shot) || q.h < 40) return false; const x = q.x - c.pos[0], z = q.z - c.pos[2], d = (x * f[0] + z * f[1]) / l, s = Math.abs(x * f[1] - z * f[0]) / l; return d > (shot === 5 ? 1500 : 260) && d < (shot === 5 ? 5200 : 2400) && s < d * 0.42; });
  return Array.from({ length: Math.min(n, L.length) }, (_, i) => { const q = r.pick(L), d = Math.hypot(q.x - c.pos[0], q.z - c.pos[2]), k = clamp(d / 3400, 0.35, 1.2), H = r.range(60, 135) * k; return { p: [q.x + r.range(-0.3, 0.3) * q.w, q.y0 + q.h + 2, q.z + r.range(-0.3, 0.3) * q.d] as V3, H, r0: 2.6 + 1.8 * k, k: 0.24, v: 3.4, snake: 0.3, dens: r.range(0.030, 0.065), lean: [H * r.range(0.35, 0.7), H * r.range(0.35, 0.8)] as [number, number], wisp: 0.35, seed: 201 + i, fade: 0.34, amb: 1.2 }; });
}
export async function buildReveal(ctx: CityContext) {
  const c5 = SHOTS[4].camera(27); if (ctx.shots.includes(5)) ctx.addForward(makeOcean([c5.pos[0], 0, c5.pos[2]]), { shots: [5], name: 'atmos/ocean' });
  const S = ([4, 5] as ShotId[]).filter(s => ctx.shots.includes(s)); ctx.addForward(makeFalls(LEAKS, 0.085), { shots: S, name: 'atmos/falls' });
  for (const s of S) { const cam = SHOTS[s - 1].camera(s === 5 ? 27 : 20); late(ctx, s, bank => [{ obj: makeSteam([...sprayPlumes(LEAKS, 0.4), ...banks(), ...roofs(s, s === 5 ? 46 : 22)], bank, cam.pos, 4, true) }]); }
}
