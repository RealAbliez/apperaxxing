/** Everything that flies, floats or hovers, put on the paths of layout/routes.ts. Far craft are threads of light; near craft are models. */
import * as THREE from 'three';
import type { CityContext, ShotId, V3 } from '../core/types';
import { GeoBuilder } from '../core/kit';
import { PALETTE, lin } from '../core/canon';
import { hash2, noise1 } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { createLook } from '../lighting/index';
import { DRONES, FLOCKS, LANES, SHIPS, birdAt, droneAt, laneVehicles, shipAt } from '../layout/plan';
import { CRAFT, LOAD_LAMPS, WING0, drone, gull, ship, shipLamps, slungLoad } from './craft';
const E = new THREE.Euler(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P0 = new THREE.Vector3(), S1 = new THREE.Vector3();
/** a cloud of small lamps: energy is kept when a lamp is smaller than a pixel, so far threads stay thin, ordered and steady */
export class Lamps {
  pts: THREE.Points; private a: Record<'position' | 'aC' | 'aD', Float32Array>; private n = 0; private max: number;
  constructor(max: number, o: { minPx?: number } = {}) {
    this.max = max; const g = new THREE.BufferGeometry(), mk = (k: string, s: number) => { const f = new Float32Array(max * s); g.setAttribute(k, new THREE.BufferAttribute(f, s).setUsage(THREE.DynamicDrawUsage)); return f; }; this.a = { position: mk('position', 3), aC: mk('aC', 4), aD: mk('aD', 3) };
    // aC = colour, lamp radius in metres; aD = beam direction (zero = shines all round)
    const m = makeForwardMaterial({ uniforms: { uMin: { value: o.minPx ?? 1.5 } }, vertexShader: `in vec4 aC;in vec3 aD;uniform float uMin;out vec3 vC,vW;
void main(){vec3 w=position,e=uCam-w;float d=length(e),px=2.*aC.w*uPxPerRad/d,s=max(px,uMin*uViewport.x/1920.);float b=length(aD)>.01?.10+1.9*pow(max(0.,dot(normalize(aD),e/d)),3.):1.;vC=aC.rgb*b*(px*px)/(s*s);vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);gl_PointSize=s*2.2;}`,
      fragmentShader: `in vec3 vC,vW;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;oColor=vec4(vC*max(exp(-r*4.2)-.015,0.)*1.9*fogTransmittance(vW),0.);}` });
    this.pts = new THREE.Points(g, m); this.pts.frustumCulled = false; this.pts.name = 'life/lamps';
  }
  begin() { this.n = 0; }
  add(p: V3, c: readonly number[], k: number, r: number, d?: V3, sgn = 1) { const n = this.n; if (n >= this.max) return; this.n++; const { position, aC, aD } = this.a; for (let j = 0; j < 3; j++) { position[n * 3 + j] = p[j]; aC[n * 4 + j] = c[j] * k; aD[n * 3 + j] = d ? d[j] * sgn : 0; } aC[n * 4 + 3] = r; }
  end() { const g = this.pts.geometry; g.setDrawRange(0, this.n); for (const k of ['position', 'aC', 'aD']) g.attributes[k].needsUpdate = true; }
}
const HEAD = lin('#ffdfb4'), TAIL = lin(PALETTE.coral), AMB = lin(PALETTE.sodium);
const craftMat = (p: V3, dir: V3, t: number, seed: number) => { const h = Math.atan2(dir[0], -dir[2]), y = Math.asin(Math.max(-1, Math.min(1, dir[1]))), a = hash2(seed, 3) * 9; E.set(y + 0.015 * Math.sin(t * 1.3 + a), -h + 0.012 * Math.sin(t * 0.7 + a * 2), 0.03 * Math.sin(t * 0.9 + a) + 0.02 * (noise1(t * 1.7, seed % 97) - 0.5), 'YXZ'); return M.compose(P0.set(p[0], p[1] + 0.12 * Math.sin(t * 1.1 + a), p[2]), Q.setFromEuler(E), S1.set(1, 1, 1)); };
const LEN = [4.9, 5.6, 12.4, 19], HALFW = [0.34, 0.7, 0.8, 0.9];

export async function buildTraffic(ctx: CityContext) {
  for (const l of LANES) {
    const shots = l.shots.filter(s => ctx.shots.includes(s)); if (!shots.length) continue; const near = l.id === 'drop', models = shots.filter(s => s !== 5), n = Math.ceil(l.path.len / l.spacing + 2) * l.files;
    if (models.length) for (const ty of l.kind === 'freight' ? [3] : [0, 1, 2]) for (let v = 0; v < (near && ty < 2 ? 2 : 1); v++) {
      const b = new GeoBuilder('craft' + ty + v); CRAFT[ty](b, near ? 0 : 1, v + 1); const N = Math.ceil(n * [0.8, 0.5, 0.35, 1][ty]), tints = Array.from({ length: N }, (_, i) => { const k = 0.65 + 0.5 * hash2(i, ty * 7 + l.seed), w = hash2(i, 91) - 0.5; return new THREE.Color(k * (1 + 0.3 * w), k, k * (1 - 0.3 * w)); });
      const g = b.buildInstanced(ctx.materials, Array.from({ length: N }, () => new THREE.Matrix4()), `life/${l.id}${ty}${v}`, near ? undefined : tints); g.traverse(o => { o.frustumCulled = false; }); ctx.add(g, { shots: models, cast: near });
      ctx.onUpdate(t => { const q = laneVehicles(l, t).filter(c => c.type === ty && (!near || ty === 2 || c.seed % 2 === v)).slice(0, N); for (const im of g.children as THREE.InstancedMesh[]) { q.forEach((c, i) => im.setMatrixAt(i, craftMat(c.p, c.dir, t, c.seed))); im.count = q.length; im.instanceMatrix.needsUpdate = true; } }, models); await ctx.yield('craft');
    }
    // lamps: two heads, two tails, a belly light. In shot 5 each craft is a few pixels of warm light in a line of others
    const lm = new Lamps(n * 6, { minPx: shots.includes(5) ? 1.7 : 1.4 }); ctx.addForward(lm.pts, { shots });
    ctx.onUpdate(t => { lm.begin(); for (const c of laneVehicles(l, t)) { const h = Math.atan2(c.dir[0], -c.dir[2]), rx = Math.cos(h), rz = Math.sin(h), a = LEN[c.type] / 2 + 0.1, w = HALFW[c.type], big = c.type === 3 ? 2.2 : 1, at = (f: number, r: number, y: number): V3 => [c.p[0] + c.dir[0] * f + rx * r, c.p[1] + y + c.dir[1] * f, c.p[2] + c.dir[2] * f + rz * r]; for (const s of [-1, 1]) { lm.add(at(a, s * w, -0.1), HEAD, 34 * big, 0.17, c.dir); lm.add(at(-a, s * w, 0.1), TAIL, 13 * big, 0.13, c.dir, -1); } lm.add(at(0, 0, -0.9), AMB, (c.type === 2 ? 16 : 5) * big, 0.22); if (c.type > 1) lm.add(at(-a * 0.5, 0, 1.4), AMB, 9 * big, 0.2); } lm.end(); }, shots);
  }
}
export async function buildDrones(ctx: CityContext) {
  for (const [i, d0] of DRONES.entries()) {
    const d = { ...d0, shots: d0.shots.filter(s => s !== 5) }; // shot 5 only passes one 340 m off: 30 pixels, too small to read as anything
    if (!d.shots.some(s => ctx.shots.includes(s))) continue; const g = new THREE.Group(), a = new GeoBuilder('dr' + i), b = new GeoBuilder('sl' + i); drone(a); slungLoad(b, i + 1); const A = a.build(ctx.materials, 'life/drone' + i), B = b.build(ctx.materials, 'life/sling' + i); B.position.y = -0.36; g.add(A, B); ctx.add(g, { shots: d.shots }); const at = new THREE.Vector3(), lit = LOAD_LAMPS.map(p => ctx.lights.add({ name: 'load lamp', pos: [0, 0, 0], color: lin(PALETTE.sodium), power: 2.2, radius: 0.05, range: 7, shots: d.shots, key: true })); const lm = new Lamps(5); ctx.addForward(lm.pts, { shots: d.shots });
    ctx.onUpdate(t => { const q = droneAt(i, t), h = Math.atan2(q.dir[0], -q.dir[2]); g.position.set(...q.p); g.rotation.set(-0.09 + 0.02 * Math.sin(t * 1.9 + i), -h + 0.05 * Math.sin(t * 0.6 + i), 0.03 * Math.sin(t * 1.4 + i * 2), 'YXZ'); B.rotation.set(0.12 + 0.07 * Math.sin(t * 1.55 + i * 3), 0.15 * Math.sin(t * 0.5 + i), 0.06 * Math.sin(t * 1.62 + i), 'YXZ'); g.updateMatrixWorld(true); lit.forEach((l, k) => { at.set(...LOAD_LAMPS[k]).applyMatrix4(B.matrixWorld); l.pos = [at.x, at.y, at.z]; }); lm.begin(); lm.add([q.p[0] + q.dir[0], q.p[1], q.p[2] + q.dir[2]], HEAD, 14, 0.12, q.dir); if ((t * 0.9 + i * 0.37) % 1 < 0.16) lm.add([q.p[0], q.p[1] + 0.5, q.p[2]], TAIL, 40, 0.16); for (const l of lit) lm.add(l.pos, AMB, 5, 0.07); lm.end(); }, d.shots); await ctx.yield('drones');
  }
}
/** far ships, repainted over their own depth. Nine kilometres of moonlit air would leave them paler than the sea they sit on; here they get the sea's own haze (the formula of atmos/ocean.ts): near-black hulls, a dim deckhouse, moonlight along what faces up, a few lit cabins */
function farPaint(g: THREE.Group, shots: ShotId[], ctx: CityContext) {
  const moon = createLook().moon(5), F = new THREE.Group(); F.matrixAutoUpdate = false; F.matrix = g.matrix; F.name = 'life/shipFar';
  const mk = (cabins: boolean) => { const m = makeForwardMaterial({ uniforms: { uML: { value: new THREE.Vector3(...moon.dir) }, uMI: { value: new THREE.Vector3(...moon.irradiance) } }, side: THREE.FrontSide,
    vertexShader: `in vec4 aTint;out vec3 vW,vN,vT;out vec2 vQ;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=mat3(modelMatrix)*normal;vT=aTint.rgb;vQ=uv;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `in vec3 vW,vN,vT;in vec2 vQ;uniform vec3 uML,uMI;
void main(){vec3 n=normalize(vN),e=vW-uCam;float d=length(e);vec3 rd=e/d,a=vT*vT;float l=dot(a,vec3(.3,.5,.2)),house=smoothstep(.10,.30,l);a*=mix(.38,1.25,house);
  vec3 R=a*(.80*skyRadiance(normalize(n+vec3(0.,.6,0.)))+uMI*max(dot(n,uML),0.)*.318);
  ${cabins ? 'vec2 c=floor(vQ/vec2(4.8,3.));float h=fract(sin(dot(c,vec2(12.9,78.2)))*43758.5);R+=step(.80,h)*vec3(1.,.62,.28)*.05;' : ''}
  R=mix(skyRadiance(normalize(vec3(rd.x,.012,rd.z)))*.92,R,exp(-max(0.,d-5000.)/52000.));float T=fogTransmittance(vW);R=R*T+(1.-T)*(.5*fogAmbient(uCam+rd*d*.2,rd)+.5*fogAmbient(uCam+rd*d*.7,rd));oColor=vec4(R,1.);}` }); m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -8; return m; };
  const plain = mk(false), lit = mk(true); for (const c of g.children as THREE.Mesh[]) { const q = new THREE.Mesh(c.geometry, c.name.endsWith(':facade') ? lit : plain); q.matrixAutoUpdate = false; q.frustumCulled = false; q.renderOrder = -3; F.add(q); }
  ctx.addForward(F, { shots, reflect: false }); return F;
}
export async function buildShips(ctx: CityContext) {
  for (const s of SHIPS) {
    if (!s.shots.some(q => ctx.shots.includes(q))) continue; const b = new GeoBuilder('ship' + s.seed); ship(b, s); const g = b.build(ctx.materials, 'life/ship' + s.seed); g.matrixAutoUpdate = false; ctx.add(g, { shots: s.shots, cast: false }); const far = s.back > 1000 ? farPaint(g, s.shots, ctx) : null; const lamps = shipLamps(s), lm = new Lamps(lamps.length, { minPx: 1.8 }), v = new THREE.Vector3(), cs = lamps.map(l => lin(l[1])); ctx.addForward(lm.pts, { shots: s.shots, reflect: false });
    ctx.onUpdate(t => { const q = shipAt(s, t); g.matrix.makeRotationY(-q.heading).multiply(M.makeRotationZ(0.006 * Math.sin(t * 0.5 + s.seed))).setPosition(...q.p); g.updateMatrixWorld(true); far?.updateMatrixWorld(true); lm.begin(); lamps.forEach((l, i) => { v.set(...l[0]).applyMatrix4(g.matrix); lm.add([v.x, v.y, v.z], cs[i], 26 * l[2], 1.5); }); lm.end(); }, s.shots); await ctx.yield('ships');
  }
}
export async function buildBirds(ctx: CityContext) {
  for (const [f, F] of FLOCKS.entries()) {
    if (!F.shots.some(q => ctx.shots.includes(q))) continue; const one = new GeoBuilder('gull'); gull(one); const src = one.geometry('surface')!, nv = src.attributes.position.count, all = new GeoBuilder('flock' + f); for (let i = 0; i < F.count; i++) gull(all);
    const geo = all.geometry('surface')!, base = (src.attributes.position.array as Float32Array).slice(), pos = geo.attributes.position as THREE.BufferAttribute, arr = pos.array as Float32Array; pos.setUsage(THREE.DynamicDrawUsage); const m = new THREE.Mesh(geo, ctx.materials.surface); m.frustumCulled = false; m.name = 'life/gulls'; ctx.add(m, { shots: F.shots, cast: false }); const h = Math.atan2(F.to[0] - F.from[0], -(F.to[2] - F.from[2]));
    ctx.onUpdate(t => { for (let i = 0; i < F.count; i++) {
      const A = birdAt(f, i, t), lag = birdAt(f, i, t - 0.05).flap, gl = 0.25 + 0.75 * Math.max(0, Math.min(1, (noise1(t * 0.6 + i * 3.7, 40 + f) - 0.40) * 8)), a1 = 0.16 + 0.55 * A.flap * gl, a2 = a1 * 0.5 - 0.12 + 0.62 * lag * gl, hd = -h + 0.3 * (hash2(i, f + 5) - 0.5), c = Math.cos(hd), s = Math.sin(hd), bank = 0.5 * (noise1(t * 0.5 + i, 60) - 0.5), k = 1.12 + 0.3 * hash2(i, 77);
      for (let v = 0; v < nv; v++) { let x = base[v * 3], y = base[v * 3 + 1]; const z = base[v * 3 + 2], u = Math.abs(x) - WING0; if (u > 0) { const w = Math.min(u, 0.24), o = Math.max(0, u - 0.24); y += Math.sin(a1) * w + Math.sin(a2) * o; x = Math.sign(x) * (WING0 + Math.cos(a1) * w + Math.cos(a2) * o); } y += x * bank; const q = (i * nv + v) * 3; arr[q] = A.p[0] + k * (x * c + z * s); arr[q + 1] = A.p[1] + k * y; arr[q + 2] = A.p[2] + k * (-x * s + z * c); }
    } pos.needsUpdate = true; }, F.shots); await ctx.yield('birds');
  }
}
