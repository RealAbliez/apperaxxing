/** SHOTS 1, 3 and 4: the boatman and the moored lantern boats, figures on bridges and stilts, the watcher on the roof. */
import * as THREE from 'three';
import type { CityContext, ShotId, V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { hash2, smoothstep } from '../core/rng';
import { BOAT, MOORED, STILTS, WALKERS, WATCH_ROOF, boatAt, walkerAt } from '../layout/plan';
import { lanternBoat } from './craft';
import { HOLD, brolly, holdArm, passerBy, person, stroll } from './people';
import { stand, walk, type Pose } from './rig';
import { Figure } from './figure';
import { aim } from './carry';
import { propLod } from './props';
const E = new THREE.Euler(), TAU = Math.PI * 2;
/** SHOT 1. Boat and man share one group that rides layout's boatAt(t) */
export async function stageCanal(ctx: CityContext) {
  const S: ShotId[] = [1], M = ctx.materials, g = new THREE.Group(), b = new GeoBuilder(41); propLod(1.3); lanternBoat(b, { length: BOAT.length, beam: BOAT.beam, lantern: BOAT.lantern, seed: 3 }); b.with({ cls: 'surface', mat: MAT.wood, grime: 0.7, tint: '#ffffff' }, () => { for (let i = 0; i < 5; i++) b.box([0, BOAT.man[1] - 0.015, -BOAT.man[2] - 0.30 + i * 0.15], [0.98 - i * 0.09, 0.03, 0.14], { bevel: 0.004 }); }); g.add(b.build(M, 'life/boat'));
  const f = new Figure({ seed: 81, build: { H: 1.72, shoulder: 1.03, girth: 1.0, hip: 0.98 }, coat: 'mid', head: 'brim', hem: 0.60, col: { coat: '#3a3a30', legs: '#17191c', head: '#4a4232' }, armR: { flex: 0.8, abd: 0.2, twist: 0.4, elbow: 0.9 }, armL: { flex: 0.8, abd: 0.2, twist: 0.4, elbow: 0.9 }, cell: 0.018 }, ctx); f.group.position.set(BOAT.man[0], BOAT.man[1], -BOAT.man[2]); f.group.rotation.y = Math.PI; g.add(f.group);
  const pole = new GeoBuilder(42); pole.with({ cls: 'surface', mat: MAT.wood, tint: '#ffffff', grime: 0.5 }, () => pole.tube([[0, -3.3, 0], [0.012, -1, 0], [0, 1.35, 0]], u => 0.021 - 0.005 * u, 7, { caps: true }));
  /** one push every 2.6 s, in step with the surge in boatAt */
  const stroke = (t: number) => { const c = ((t / 2.6 + 0.15) % 1 + 1) % 1, k = c < 0.62 ? smoothstep(0, 0.62, c) : 1 - smoothstep(0.62, 1, c), lift = c > 0.62 ? Math.sin(Math.PI * (c - 0.62) / 0.38) : 0, d = v3.norm([0.16, 1, -0.06 + 0.52 * k]), G: V3 = [-0.33, 1.20 + 0.20 * lift - 0.06 * k, 0.20 + 0.10 * k]; return { k, lift, d, G }; };
  f.attach(pole.build(M, 'life/pole'), (_s, t) => { const q = stroke(t); return aim(q.G, q.d, [0, 0, 1]); });
  ctx.add(g, { shots: S }); g.matrixAutoUpdate = false; ctx.onUpdate(t => {
    const p = boatAt(t), q = stroke(t), hi = v3.add(q.G, v3.mul(q.d, 0.26)), lo = v3.sub(q.G, v3.mul(q.d, 0.20)); g.matrix.makeRotationFromEuler(E.set(p.pitch, -p.heading, -p.roll, 'YXZ')).setPosition(...p.pos); g.matrixWorldNeedsUpdate = true;
    f.update(stand(f.b, { seed: 12, stance: 0.13, footZ: [0.16, -0.16], footYaw: [0.1, 0.5], lean: 0.05 + 0.13 * q.k, hunch: 0.14 + 0.10 * q.k, drop: 0.02 + 0.03 * q.k, turn: -0.22 + 0.10 * q.k, head: [0.12, -0.02 - 0.1 * q.k, 0], armR: () => ({ hand: hi, pole: [-1, -0.7, -0.3], world: true, grip: [0.6, -1.2, 0.2] }), armL: () => ({ hand: lo, pole: [0.5, -1, -0.2], world: true, grip: [-0.8, -1.2, 0] }) }, t), t); g.updateMatrixWorld(true);
  }, S); await ctx.yield('boat');
  // moored boats: one bucket, they only breathe with the water, so three groups with three phases
  for (let q = 0; q < 3; q++) { const c = new GeoBuilder(43 + q), y: number[] = []; propLod(2.5); for (const [i, m] of MOORED.entries()) { if (i % 3 !== q) continue; const near = m.z > 330; propLod(near ? 1.6 : 2.5); c.at([m.x, 0, m.z], () => lanternBoat(c, { length: m.length, lantern: [0.1, m.lanternY, m.length * 0.37], lit: m.lit, seed: m.seed, lod: near ? 0 : 1 }), -m.yaw); y.push(m.z); if (m.lit) ctx.lights.add({ pos: [m.x + Math.sin(m.yaw) * m.length * 0.37, m.lanternY, m.z - Math.cos(m.yaw) * m.length * 0.37], color: [1, 0.52, 0.2], power: 5, radius: 0.18, range: 22, shots: S, name: 'moored lantern' }); } const G = c.build(M, 'life/moored' + q); ctx.add(G, { shots: S, cast: q < 3 }); ctx.onUpdate(t => { G.position.y = 0.03 * Math.sin(t * (1.1 + 0.17 * q) + q * 2.1); }, S); await ctx.yield('moored'); }
  propLod(1);
  // people on the stilt walks: alone or in twos, lamp to lamp
  let n = 0; for (const w of STILTS) for (let i = 0; i + 1 < w.pts.length && n < 12; i++) { const h = hash2(i, w.seed * 31); if (h > 0.62) continue; const A = w.pts[i], C = w.pts[i + 1], d = v3.sub(C, A), L = Math.hypot(d[0], d[2]), dir = h < 0.3 ? 1 : -1, u = 0.2 + 0.5 * hash2(i, 5 + w.seed), p = v3.lerp(A, C, u), hd = Math.atan2(d[0] * dir, -d[2] * dir), near = p[2] > 330, slope = d[1] / L * dir; if (L < 9) continue; n++;
    for (let k = 0; k < (hash2(i, 77) < 0.35 ? 2 : 1); k++) { const spec = passerBy(500 + n * 7 + k, { cell: near ? 0.034 : 0.05, detail: 0, away: dir > 0 }), sp = 0.7 + 0.3 * hash2(n, 3), side = (k - 0.3) * 0.5; const fg = person(ctx, spec, { p: [p[0] + Math.cos(hd) * side, p[1] + 0.03, p[2] + Math.sin(hd) * side + k * 0.25], heading: hd, shots: S, act: h < 0.12 ? (f, t) => stand(f.b, { seed: n, lean: 0.12, hunch: 0.2 }, t) : stroll({ speed: sp, step: 0.5, seed: n + k, phase: n * 0.3 + k * 0.45 }, 0) }); if (h >= 0.12) ctx.onUpdate(t => { fg.group.position.y = p[1] + 0.03 + slope * sp * t; }, S); } await ctx.yield('stilts'); }
}
/** SHOTS 1 and 3: whoever is crossing the bridges, and shot 3's street far below */
export async function stageBridges(ctx: CityContext) {
  let n = 0; for (const w of WALKERS) { const shots = w.shots.filter(s => (s === 1 || s === 3) && ctx.shots.includes(s)); if (!shots.length || n > 17) continue; n++; const spec = passerBy(600 + w.seed, { cell: 0.052, detail: 0, ...(w.umbrella ? { armR: HOLD, coat: 'mid' as const } : {}) }), t0 = shots.includes(1) ? 0 : 12, p = walkerAt(w, t0);
    person(ctx, spec, { p, heading: w.heading, shots, act: w.speed ? stroll({ speed: w.speed, step: 0.40 + 0.18 * w.speed, seed: w.seed, phase: w.seed * 0.17, ...(w.umbrella ? { armR: holdArm(-1, spec.build.H) } : {}) }, t0) : (f, t) => stand(f.b, { seed: w.seed, lean: 0.14, hunch: 0.22, ...(w.umbrella ? { armR: holdArm(-1, spec.build.H)(0, 0) } : {}) }, t), with: w.umbrella ? f => brolly(ctx, f, { color: ['#a08d6c', '#7b3f2a', '#8f8369', '#46565a'][w.seed % 4], seed: w.seed, seg: [5, 3] }) : undefined }); if (n % 3 === 0) await ctx.yield('bridges'); }
}
/** SHOT 4: somebody who comes up here every night. Coat, bare head, one hand on the rail. The wind of the whale's passing reaches the coat */
export async function stageRoof(ctx: CityContext) {
  const q = WATCH_ROOF.watcher, pass = (t: number) => smoothstep(18.5, 21, t) * (1 - 0.4 * smoothstep(22, 23.5, t));
  person(ctx, { seed: 91, build: { H: 1.69, shoulder: 0.95, girth: 0.97, hip: 1.0 }, coat: 'long', head: 'bob', scarf: true, hem: 0.30, flare: 1.1, belt: true, col: { coat: '#4a3d30', scarf: PALETTE.rust, legs: '#15191c', boots: '#22302c' }, armR: { flex: 0.5, abd: 0.25, twist: 0.3, elbow: 0.5 }, cell: 0.019 }, { p: [q[0], q[1] + 0.2, q[2]], heading: -0.06, shots: [4], act: (f, t): Pose => {
    const g = pass(t), P = stand(f.b, { seed: 14, weight: 0.4, lean: 0.03, hunch: 0.05, stance: 0.10, footZ: [0.03, -0.06], turn: -0.25 + 0.45 * smoothstep(17, 23, t), head: [-0.30 + 0.60 * smoothstep(17, 23, t), -0.28 - 0.06 * g, 0], armR: { flex: 0.62, abd: 0.20, twist: 0.2, elbow: 0.35 } }, t), c0 = P.cloth!; P.cloth = s => { const [x, z, a] = c0(s), w = g * s * s; return [x + w * (0.055 + 0.020 * Math.sin(t * 3.1 - s * 3) + 0.012 * Math.sin(t * 5.3 - s * 5)), z - w * (0.05 + 0.018 * Math.sin(t * 2.7 - s * 2.6)), a]; }; return P; } }); await ctx.yield('watcher');
}
void walk; void TAU;
