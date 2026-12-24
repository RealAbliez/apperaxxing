/** THE HERO OF SHOT 2: a woman with a patched umbrella and a net bag, walking slowly toward the noodle stall. */
import * as THREE from 'three';
import type { CityContext, V3 } from '../core/types';
import { GeoBuilder, v3 } from '../core/kit';
import { MAT, PALETTE } from '../core/canon';
import { hash2, noise1 } from '../core/rng';
import { Figure, type FigureSpec } from './figure';
import { walk, type Solved } from './rig';
import { makeForwardMaterial } from '../renderer/forward';
import { aim, canopyOf, netBag, umbrella } from './carry';
export const HERO_SPEC: FigureSpec = {
  seed: 1, build: { H: 1.67, shoulder: 0.90, girth: 0.97, hip: 1.02 }, coat: 'long', head: 'bun', scarf: true, hoodDown: true, belt: true, hem: 0.29, flare: 0.74, cell: 0.0135, detail: 1, rich: true, close: true, glove: '#5c4a3a',
  col: { coat: '#6f5b45', scarf: PALETTE.rustRed, legs: '#15191c', boots: '#2a3a34' },
  armR: { flex: 0.52, abd: 0.68, twist: -0.3, elbow: 1.95 }, armL: { flex: 0.05, abd: 0.30, twist: 0.2, elbow: 0.12 },
};
export const HERO_GAIT = { speed: 0.72, step: 0.53 };
const TAU = Math.PI * 2, SHAFT = 0.735;
/** returns the figure and its update; local time s = 0 at the start of the shot. The figure's group is placed by the caller, facing +Z */
export function buildHero(ctx: CityContext, o: { cell?: number; speed?: number; step?: number; /** where the lens is, in her own space: what it never sees is left out */ lens?: { t: number; eyes: V3[] }[] } = {}) {
  const G = { speed: o.speed ?? HERO_GAIT.speed, step: o.step ?? HERO_GAIT.step }, slow = G.speed < 0.6 ? 1 : 0;
  const f = new Figure({ ...HERO_SPEC, ...(o.cell ? { cell: o.cell } : {}) }, ctx), ub = new GeoBuilder(21), nb = new GeoBuilder(22);
  const UMB = { radius: 0.56, color: '#f1e4c4', patch: '#b8683e', seed: 8, shaft: SHAFT, dark: [0.977, -0.212] as [number, number] /* toward the lens */ }, top = canopyOf(UMB); umbrella(ub, UMB); netBag(nb);
  const um = ub.build(ctx.materials, 'life/umbrella'), bag = nb.build(ctx.materials, 'life/netbag');
  // the wrist strap of the bag cuts across the fingers: a short bar of rope inside the fist hides the join
  const cyc = (t: number) => G.speed * t / (2 * G.step);
  // she carries it at the shoulder: the fist stands clear of her outline, the shaft leans in over her head
  f.attach(um, (s, t) => { const g = f.hold(s, 'R'), head = s.j.top, ph = TAU * cyc(t - 0.12), top: V3 = [head[0] * 0.7 - 0.108 + 0.012 * Math.cos(ph), g[1] + SHAFT, head[2] + 0.015 + 0.010 * Math.sin(2 * ph) + 0.02 * (noise1(t * 0.6, 4) - 0.5)]; return aim(g, v3.sub(top, g), [0.35, 0, 1]).multiply(new THREE.Matrix4().makeRotationY(1.02 + 0.12 * (noise1(t * 0.35, 9) - 0.5))); });
  f.attach(bag, (s, t) => { const g = grip(s, 'L', 0.085), ph = TAU * cyc(t - 0.22); return aim(g, [0.03 + 0.045 * Math.cos(ph), 1, 0.075 * Math.cos(ph + 0.4)], [0.4, 0, 1]).multiply(new THREE.Matrix4().makeRotationY(0.25 * Math.cos(ph - 0.8))); });
  const pose = (s: number, start = 0) => walk(f.b, { ...G, duty: slow ? 0.68 : 0.64, seed: 5, start, phase: 0.08, lean: 0.05, hunch: 0.10, sway: slow ? 0.027 : 0.021, bob: slow ? 0.009 : 0.013, headDown: 0.13, toeOut: 0.10, width: 0.07,
    armR: (t, c) => ({ hand: [-0.348, 1.450 + 0.006 * Math.cos(2 * TAU * c + 0.8), 0.232], pole: [-0.42, -1, -0.06], dir: [0.50, 0.42, 0.75], edge: [-0.14, -1, 0.05] }),
    armL: (t, c) => ({ flex: 0.02 + 0.085 * Math.cos(TAU * c + 2.9), abd: 0.135 + 0.01 * Math.sin(TAU * c), twist: 0.15, elbow: 0.10 + 0.03 * Math.cos(TAU * c + 2.4), wrist: 0.05 }) }, s);
  if (o.lens) f.cull(o.lens.map(v => ({ p: pose(v.t), ...v })));
  // ---- water leaving her: beads that hang from the hem, drops that let go of hem and umbrella. They keep her speed, so in her space they fall straight down
  const hem = f.hemVerts(26), one = new GeoBuilder(23), lit = new GeoBuilder(24), R8 = 0.56, tips = Array.from({ length: 20 }, (_, k) => { const a = k < 8 ? TAU * k / 8 : TAU * hash2(k, 21), c = k < 8 ? 1 : 0.94; return new THREE.Vector3(Math.cos(a) * R8 * c, SHAFT - R8 * 0.46 - 0.018, Math.sin(a) * R8 * c); }) /* the eight tips, and a dozen places along the hem */, E = [...hem.filter((_, i) => i % 2 === 0).map(i => ({ i, tip: -1 })), ...Array.from({ length: 20 }, (_, k) => ({ i: -1, tip: k }))], nB = hem.length;
  one.with({ cls: 'surface', mat: MAT.blackGlass, tint: '#ffffff', grime: 0, flags: 1 }, () => one.ellipsoid([0, 0, 0], [1, 1, 1], 7, 5)); lit.with({ cls: 'sign', mat: 0, tint: [1, 0.90, 0.76], aux: [1.3, 0, 0, 0], grime: 0 }, () => lit.ellipsoid([0, 0, 0], [1, 1, 1], 7, 5)); // off the canopy they fall through the stall light and carry it
  const many = (g: GeoBuilder, n: number, name: string) => { const o = g.buildInstanced(ctx.materials, Array.from({ length: n }, () => new THREE.Matrix4()), name); o.traverse(q => { q.frustumCulled = false; }); f.group.add(o); return o.children as THREE.InstancedMesh[]; }, coat = E.filter(e => e.i >= 0), rim = E.filter(e => e.i < 0), wet = many(one, nB + coat.length, 'life/drips'), fall = many(lit, rim.length, 'life/umbrellaDrips'), mm = new THREE.Matrix4(), q0 = new THREE.Quaternion(), pp = new THREE.Vector3(), sc = new THREE.Vector3();
  const set = (im: THREE.InstancedMesh, k: number, x: number, y: number, z: number, a: number, b: number) => im.setMatrixAt(k, mm.compose(pp.set(x, y, z), q0, sc.set(a, b, a)));
  // drops running down the streams of the canopy: they gather, let go and hurry to the rim, each in its own time
  const run = new GeoBuilder(25); run.with({ cls: 'sign', mat: 0, tint: [1, 0.90, 0.76], aux: [0.20, 0, 0, 0], grime: 0 }, () => run.ellipsoid([0, 0, 0], [1, 1, 1], 7, 5)); const ways = top.streams.flatMap((g, k) => g.filter(q => q.s > 0.86 && Math.abs(q.u - 0.5) < 0.34).map(q => ({ k, q }))), runs = many(run, ways.length, 'life/umbrellaRuns'), bx = new THREE.Vector3(), by = new THREE.Vector3(), bz = new THREE.Vector3(), rm = new THREE.Matrix4();
  const flow = (s: number) => { for (const im of runs) { ways.forEach(({ k, q }, i) => { const T = 1.3 + 2.4 * hash2(i, 31), x = ((s / T + hash2(i, 32)) % 1 + 1) % 1, t = q.t + (0.995 - q.t) * Math.pow(x, 2.2), at = (t: number) => bz.set(...top.taut(k, t, top.path(q, t))), v = (0.995 - q.t) * 2.2 * Math.pow(x, 1.2) / T; const a = at(Math.max(0.05, t - 0.01)).clone(), c = at(t).clone(), N0 = top.nrm(k, t, top.path(q, t)); by.copy(c).sub(a).normalize(); bx.set(...N0).cross(by).normalize(); bz.crossVectors(bx, by); const w = 0.0021 + 0.0012 * hash2(i, 33), g = Math.min(1, x * 6); rm.makeBasis(bx, by, bz).scale(sc.set(w * g, (w + 0.014 * Math.min(1, v)) * g + 1e-5, 0.0012 * g + 1e-5)).setPosition(c); im.setMatrixAt(i, rm.premultiply(um.matrix)); }); im.instanceMatrix.needsUpdate = true; } };
  const drips = (s: number) => {
    flow(s);
    const drop = (im: THREE.InstancedMesh, at: number, e: { i: number; tip: number }, k: number, a: number) => { const T = 0.9 + 1.7 * hash2(k, 11), u = ((s / T + hash2(k, 12)) % 1 + 1) % 1 * T, base = e.i >= 0 ? f.where(e.i) : pp.copy(tips[e.tip]).applyMatrix4(um.matrix).toArray() as V3, y = base[1] - 0.012 - 4.9 * u * u; if (y < 0.004) set(im, at, 0, -9, 0, 1e-4, 1e-4); else set(im, at, base[0], y, base[2], a, a + 0.012 * Math.min(1, u * 4)); };
    for (const im of wet) { hem.forEach((v, k) => { const w = f.where(v), g = 0.0028 + 0.0016 * hash2(k, 5); set(im, k, w[0], w[1] - g * 1.1, w[2], g, g * 1.9); }); coat.forEach((e, k) => drop(im, nB + k, e, k, 0.0036)); im.instanceMatrix.needsUpdate = true; }
    for (const im of fall) { rim.forEach((e, k) => drop(im, k, e, k + coat.length, 0.0042)); im.instanceMatrix.needsUpdate = true; }
  };
  // ---- under her soles the wet deck sees no light: without this the stall's reflection shines through between boot and ground
  const sg = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), sm = makeForwardMaterial({ vertexShader: `out vec2 q;out float k;void main(){q=position.xz;k=length(modelMatrix[1].xyz);gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`, fragmentShader: `in vec2 q;in float k;void main(){float r=length(q);if(r>1.)discard;oColor=vec4(0.,0.,0.,k*.94*smoothstep(1.,.45,r));}` }); sm.polygonOffset = true; sm.polygonOffsetFactor = -2; sm.polygonOffsetUnits = -8;
  const soles = new THREE.Group(), pads = [0, 1].map(() => { const m = new THREE.Mesh(sg, sm); m.matrixAutoUpdate = false; m.frustumCulled = false; soles.add(m); return m; }); soles.matrixAutoUpdate = false; soles.name = 'life/soles';
  const press = (world: THREE.Matrix4) => { const j = f.sol.j; soles.matrix.copy(world); ([[j.anL, j.ballL], [j.anR, j.ballR]] as V3[][]).forEach(([a, c], i) => { const l = Math.hypot(c[0] - a[0], c[2] - a[2]) || 1, dx = (c[0] - a[0]) / l, dz = (c[2] - a[2]) / l, k = Math.max(0.01, Math.exp(-Math.max(0, c[1] - 0.024) / 0.035)), L_ = 0.19, W_ = 0.078; /* column 1 is flat, so its length carries the strength */ pads[i].matrix.set(dz * W_, 0, dx * L_, c[0] - dx * 0.035, 0, k, 0, 0.006, -dx * W_, 0, dz * L_, c[2] - dz * 0.035, 0, 0, 0, 1); }); soles.updateMatrixWorld(true); };
  const upd = (s: number, start = 0) => { f.update(pose(s, start), s); drips(s); };
  return { f, um, bag, update: upd, /** forward object: add with ctx.addForward; press() after the figure's world matrix is set */ soles, press };
}
/** centre of the closed fist */
export function grip(s: Solved, side: 'L' | 'R', d: number): V3 { const w = side === 'L' ? s.j.wrL : s.j.wrR, h = side === 'L' ? s.j.haL : s.j.haR; return v3.add(w, v3.mul(v3.norm(v3.sub(h, w)), d)); }
void MAT;
