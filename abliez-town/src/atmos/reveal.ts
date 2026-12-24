/** SHOTS 4 and 5, the city from above: the sea over everything, water coming off the Wall, mist lying between the districts. */
import type { CityContext, ShotId, V3 } from '../core/types';
import { GATES, PLAN, R, type Leak } from '../arch-high/wallplan';
import { MAT, WALL } from '../core/canon';
import { groundY } from '../layout/fabric';
import { SHOTS } from '../layout/shots';
import { makeOcean } from './ocean';
import * as THREE from 'three';
import { GeoBuilder, v3 } from '../core/kit';
import { LEAKS, makeFalls, sprayPlumes, type Fall } from './falls';
import { SHIPS, shipAt } from '../layout/plan';
import { makeSteam, type Plume } from './steam';
import { late } from './stage';

/** metres in front of the crest arc the water needs at height y, when it left the Wall at y0: the face steps out going down, so this never cuts into a ledge */
const outside = (s: number, y0: number, slope: number) => (y: number) => [0, 15, 30, 45, 60].reduce((a, k) => a + PLAN.zAt(s, Math.max(0, y - k)), 0) / 5 + 5 + slope * (y0 - y);
/** THE fall of the last picture: over the high ledge in the dark bay between the painted letters and gate 8, wider and longer than any other, with nothing beside it */
const HERO: Fall = (() => { const s = 886, a = s / R, y0 = 784; return { pos: PLAN.wp(s, y0 + 3, 3), out: [-Math.sin(a), 0, Math.cos(a)], width: 19, fall: y0 - 20, strength: 1, a, kind: 'crack', z0: PLAN.zAt(s, y0 + 3), clear: outside(s, y0, 0.11), lean: 10, cut: 0.95, gain: 1.42, mist: 1.75, lit: 0.5, cloud: 1.15, rag: 6 } as Fall; })();
/** gate 6 pours one fall, off the middle, on a girder that hangs across it: the stem above, a heavy branch off the low end and a thin one over the high end, which the wind takes */
const SNAG_Y = 328, radial = (p: V3) => Math.hypot(p[0] - WALL.cx, p[2] - WALL.cz), STEM: Leak = (() => { const l = LEAKS.find(q => q.kind === 'gate' && q.width > 15 && Math.abs(GATES[2].a - q.a) < 0.02)!, d = 10; /* clear of the buttress */ return { ...l, pos: [l.pos[0] + d * l.out[2], l.pos[1], l.pos[2] - d * l.out[0]] }; })(), STEM_Z = WALL.radius - radial(STEM.pos);
const branch = (dx: number, dz: number, y: number, o: Partial<Fall>): Fall => ({ ...STEM, pos: [STEM.pos[0] + STEM.out[0] * dz + STEM.out[2] * dx, y, STEM.pos[2] + STEM.out[2] * dz - STEM.out[0] * dx], fall: y, z0: STEM_Z + dz, clear: outside(STEM.a * R, y, 0.42) /* by the foot the spray hangs in front of both buttresses, or they would cut it to a strip */, lit: 0.35, rag: 7, soft: true, ...o });
/** what the lens needs from the leaks. Gate 8 pours a torn curtain, gate 6 breaks on a girder and splits, gate 7 a middling fall; cracks and the plug run long and thin; the rest stay damp threads */
const FALLS: Fall[] = [HERO, ...LEAKS.map((l): Fall => {
  const z0 = WALL.radius - radial(l.pos), gate = l.kind === 'gate' ? GATES.findIndex(g => Math.abs(g.a - l.a) < 0.02) : -1, main = gate >= 0 && l.width > 15, f: Fall = { ...l, z0, clear: outside(l.a * R, l.pos[1], gate >= 0 ? 0.13 : l.kind === 'crack' ? 0.16 : 0.03) };
  if (main && gate === 1) return { ...f, width: l.width * 1.5, strength: 0.85, lean: 16, cut: 0.9, gain: 1, pos: [l.pos[0] + 8 * l.out[2], l.pos[1], l.pos[2] - 8 * l.out[0]] };
  if (gate === 2) return main ? branch(-10, 6, 322, { width: 15, strength: 0.9, lean: 0, cut: 0.85 }) : branch(13, 24, 337, { width: 4.5, strength: 0.38, lean: 66, cut: 0.4, gain: 0.9 });
  if (main) return { ...f, width: l.width * 0.8, strength: 0.85, lean: 36, cut: 0.8, gain: 0.9 };
  if (gate >= 0) return { ...f, width: l.width * 0.7, strength: 0.32, lean: 24, cut: 0.6, gain: 0.8 };
  if (l.kind === 'plug' && l.fall > 600) { const at = outside(l.a * R, l.pos[1], 0), jet = 205; return { ...f, width: 15, strength: 0.8, lean: 4, cut: 0.6, gain: 0.85, cloud: 0.8, rag: 9, jet, clear: y => at(y) + jet * (1 - Math.exp((y - l.pos[1]) / 170)) /* clear of the buttress west of it, whose edge used to cut the veil like a ruler */ }; }
  if (l.kind === 'crack' && l.pos[1] > 480 && l.strength > 0.4) return { ...f, fall: l.pos[1] /* all the way down, past the ledges */, width: 9, strength: l.a > 0.05 && l.a < 0.1 ? 0.4 : 0.65, lean: l.a < 0 ? 34 : 12, cut: l.a < 0 ? 0.7 : 0.6, gain: 0.8, cloud: 0.8, rag: l.a < 0 ? 7 : 12 /* a burst main, and a plug that let go: arch-high/wall.ts */ };
  return { ...f, strength: l.strength * 0.5, lean: 10, cut: 0.6, gain: 0.7 };
}), { ...STEM, width: 14, strength: 0.85, fall: STEM.pos[1] - SNAG_Y + 4, cut: 4, gain: 0.95, z0: STEM_Z, clear: outside(STEM.a * R, STEM.pos[1], 0.13), cloud: 0 }]; // last in the list, so the others keep their seeds
/** the girder under gate 6, wedged between the Wall and nothing: a stop log that came down with the last repair. In the frame of the leak: [right, up from the sea bed, out from the crest arc] */
function snag(): GeoBuilder {
  const l = STEM, b = new GeoBuilder('snag'), at = (dx: number, y: number, z: number): V3 => { const r = z - STEM_Z; return [l.pos[0] + l.out[0] * r + l.out[2] * dx, y, l.pos[2] + l.out[2] * r - l.out[0] * dx]; }, A = at(-25, 313, 64), E = at(21, 340, 116);
  const bar = (p: V3, q: V3, w: number, h: number) => { const d = new THREE.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]), n = d.length(), x = d.normalize(), z = new THREE.Vector3().crossVectors(x, new THREE.Vector3(0, 1, 0)).normalize(), y = new THREE.Vector3().crossVectors(z, x), m = new THREE.Matrix4().makeBasis(x, y, z).setPosition((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2); b.push(m); b.box([0, 0, 0], [n, h, w]); b.pop(); };
  b.set({ mat: MAT.rustMetal, tint: '#9a7a60', grime: 0.5 }); bar(A, E, 9, 2.2); bar([A[0], A[1] - 7.5, A[2]], [E[0], E[1] - 7.5, E[2]], 9, 2.2); bar([A[0], A[1] - 3.7, A[2]], [E[0], E[1] - 3.7, E[2]], 2.4, 7);
  for (let i = 1; i < 7; i++) { const t = i / 7, p = v3.lerp(A, E, t); bar([p[0], p[1], p[2]], [p[0], p[1] - 7.5, p[2] + 0.01], 8.4, 1); }
  b.set({ mat: MAT.paintedMetal, tint: '#9a8c6c', grime: 0.6 }); const p = at(11, 334, 105), q = at(22, 340, 113), u = at(20, 308, 108), v = at(13, 314, 104); b.quad(v, u, q, p); b.quad(p, q, u, v); // a torn skin plate still hangs from its outer end
  b.set({ mat: MAT.bareSteel, tint: '#3a3d40' }); b.tube([at(19, 339, 114), at(24, 380, 100), at(30, 436, 82)], 0.9, 5); return b;
}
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
/** the puff where gate 6's water strikes the girder */
const burst = (): Plume[] => { const l = STEM, r = 16; return [{ p: [l.pos[0] + l.out[0] * r, SNAG_Y + 7, l.pos[2] + l.out[2] * r], H: 0, r0: 0, k: 0, v: 0, dens: 0.05, bank: [25, 17, 17], drift: [2.5, 0, 2], seed: 401, tile: 46, wisp: 0.1, sky: 0.42, amb: 1.2 }]; };
/** sea smoke round the hulls: their foot dissolves into the glitter instead of being cut out of it */
const shipHaze = (): Plume[] => SHIPS.filter(q => q.shots.includes(5)).map((q, i) => { const { p } = shipAt(q, 28.5), far = q.back > 1000; return { p: [p[0], p[1] + (far ? 9 : 30), p[2] + (far ? 60 : 20)], H: 0, r0: 0, k: 0, v: 0, dens: far ? 0.0030 : 0.0016, bank: [q.length * 0.95, far ? 34 : 60, far ? 170 : 60], drift: [5, 0, 3], seed: 301 + i * 2.3, tile: 210, wisp: 0.2, sky: 0.02 }; });
export async function buildReveal(ctx: CityContext) {
  const c5 = SHOTS[4].camera(27); if (ctx.shots.includes(5)) { const sea = makeOcean([c5.pos[0], 0, c5.pos[2]]); ctx.addForward(sea.mesh, { shots: [5], name: 'atmos/ocean' }); ctx.addForward(sea.haze, { shots: [5], name: 'atmos/horizon' }); ctx.onUpdate(sea.set, [5]); }
  const S = ([4, 5] as ShotId[]).filter(s => ctx.shots.includes(s)); ctx.addForward(makeFalls(FALLS, 0.17), { shots: S, name: 'atmos/falls' }); if (S.includes(5)) ctx.add(snag().build(ctx.materials, 'atmos/snag'), { shots: [5] });
  for (const s of S) { const cam = SHOTS[s - 1].camera(s === 5 ? 27 : 20); late(ctx, s, bank => [{ obj: makeSteam([...sprayPlumes(FALLS, 0.6), ...burst(), ...banks(), ...(s === 5 ? shipHaze() : [])], bank, cam.pos, 4, true) }]); }
}
