import * as THREE from 'three';
import type { City } from '../core/city';
import { LAYER } from '../core/city';
import type { CameraState, DebugView, FilmRendererAPI, Look, RenderOpts, ShotDef, V3 } from '../core/types';
import { FPS, SHUTTER } from '../core/canon';
import { SHOTS } from '../layout/shots';
import { DEFAULTS, GPU, PREVIEW, RendererConfig, SHOT_CONFIG } from './config';
import { forwardUniforms, setForwardLook } from './forward';
import { F16, F32, fsMaterial, Gpu, target, tick, Uni } from './fsq';
import { LightPlan, LightTable, MAX_LIGHTS, planLights, Probe, Visit } from './lights';
import { Post } from './post';
import { blueNoise, DIM, discPoint, lensPoint, lobeTable, pixelJitter, sample2 } from './sampling';
import { ACCUM_FRAG, COPY_FRAG, FOG_FRAG, LIT_FRAG, LIT_VERT, REFL_FRAG } from './shaders';
import { MAX_SLOTS, PRE, Shadows } from './shadows';
import { basis, lens, vec, View } from './view';

/** everything one eye needs: G-buffer, lit picture + eye distance, HDR picture that forward objects blend into */
class Buffers {
  g: THREE.WebGLRenderTarget; lit: THREE.WebGLRenderTarget; hdr: THREE.WebGLRenderTarget; z: THREE.DepthTexture;
  constructor(gpu: Gpu, public w: number, public h: number, mips = false) { this.z = new THREE.DepthTexture(w, h, THREE.FloatType); this.g = target(w, h, [{ type: F16 }, { type: F16 }, { type: F16 }], this.z); this.lit = target(w, h, [{ type: F16, mips: !mips }, { type: F32, format: THREE.RedFormat }]); this.hdr = target(w, h, [{ type: F16, mips }], this.z); gpu.gl.initRenderTarget(this.g); gpu.depth(this.hdr, false); }
  dispose() { this.g.dispose(); this.lit.dispose(); this.hdr.dispose(); this.z.dispose(); }
}
interface Job { city: City; o: RenderOpts; cfg: RendererConfig; def: ShotDef; plan: LightPlan; i: number; N: number; full: [number, number]; win: [number, number, number, number]; out: [number, number, number, number]; mir: { x: number; y0: number; y1: number } | null; view: DebugView }
const VIEWS: Record<string, [number, 'g0' | 'g1' | 'g2' | 'dist' | 'lit' | 'hdr']> = { albedo: [1, 'g0'], normal: [2, 'g1'], rough: [3, 'g0'], emissive: [1, 'g2'], depth: [4, 'dist'], light: [1, 'lit'], sky: [1, 'lit'], reflect: [1, 'hdr'], fog: [1, 'hdr'] };
const CUBE: [V3, V3, V3][] = [[[0, 0, -1], [0, -1, 0], [1, 0, 0]], [[0, 0, 1], [0, -1, 0], [-1, 0, 0]], [[1, 0, 0], [0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, -1], [0, -1, 0]], [[1, 0, 0], [0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, -1, 0], [0, 0, -1]]];
/** Films with few passes: slide the dither of fog, reflections and shadows a little every frame (evenly, so that a few neighbouring frames together are smooth).
 *  Left alone it would stay in the same place on the screen, like a dirty window. Pixel, lens, shutter and lamp samples stay fixed: edges and small lamps must not twinkle. */
const moveNoise = (frame: number, ...pairs: [number, number][]) => { const g = [.7548776662, .5698402910, .8191725134, .6710436067, .5497004779, .8566748839, .7338918566, .6287067210, .5385972572, .8812714616]; pairs.forEach((p, k) => { p[0] = (p[0] + frame * g[2 * k]) % 1; p[1] = (p[1] + frame * g[2 * k + 1]) % 1; }); };
const V = (value: unknown) => ({ value }), v3 = () => V(new THREE.Vector3()), v4 = () => V(new THREE.Vector4()), v2 = () => V(new THREE.Vector2()), m4 = () => V(new THREE.Matrix4());

export class FilmRenderer implements FilmRendererAPI {
  gpu: Gpu; private u: Uni; private look: Look; private bn = blueNoise(); private lobe = lobeTable(); private lights = new LightTable(); private shadows: Shadows; private post: Post;
  private main: Buffers | null = null; private mirror: Buffers | null = null; private env: THREE.WebGLCubeRenderTarget | null = null; private sum: THREE.WebGLRenderTarget[] = []; private cur = 0;
  private mats = new Map<string, THREE.RawShaderMaterial>(); private job: Job | null = null; private learned: [string, number] = ['', 0]; private eye = new View(); private mirEye = new View();
  private cache: { city: City | null; n: number; probes: Map<string, Probe[]>; plans: Map<string, LightPlan>; env: string } = { city: null, n: 0, probes: new Map(), plans: new Map(), env: '' };
  constructor(private gl: THREE.WebGLRenderer, look: Look) {
    this.gpu = new Gpu(gl); gl.autoClear = false; this.look = look; setForwardLook(look);
    this.u = { ...look.uniforms, uR0: v3(), uRX: v3(), uRY: v3(), uEye: v3(), uF: v3(), uNF: v2(), uM3: v4(), uRXY0: v2(), uRXYs: v2(), uVP: m4(), uWin: v2(), gA: V(null), gN: V(null), gE: V(null), gZ: V(null), uBN: V(this.bn), uLobe: V(this.lobe), uS0: v4(), uS1: v4(), uS2: v4(), uN: V(64), uMove: V(0),
      uDomeMap: V(null), uMoonMap: V(null), uAtlas: V(null), uLights: V(this.lights.tex), uSlots: V(null), uDomeM: m4(), uMoonM: m4(), uDomeI: v4(), uMoonI: v4(), uDomeX: v3(), uDomeY: v3(), uDomeDir: v3(), uDomeK: V(0), uMoonX: v3(), uMoonY: v3(), uMoonDir: v3(), uMoonE: v3(), uNL: V(0), uNK: V(0), uNS: V(0), uNG: V(0), uNFl: V(0), uDomeOut: V(0.55), uDomeSoft: V(0),
      uTaps: V(4), uContact: V(0), uKeyContact: V(0), uView: V(0), uEnv: V(null), uEnvOn: V(0), uEmCap: V(1e5), uLit: V(null), uDist: V(null), uMir: V(null), uMirZ: V(null), uMVP: m4(), uMR0: v3(), uMRX: v3(), uMRY: v3(), uMEye: v3(), uMM3: v4(), uMRXY0: v2(), uMRXYs: v2(), uPlane: V(0), uMirPx: V(1), uPx: V(1), uClamp: V(24), uEnvSize: V(192), uMirOn: V(0), uSsr: V(0),
      uKeyS: V(2), uFogFar: V(1e4), uT0: V(0), uSrc: V(null), uMode: V(0), uCoc: v4(), uField: v4(), uLensP: v2(), uPrev: V(null) };
    this.shadows = new Shadows(gl, this.u); this.post = new Post(this.gpu, look);
  }

  // ---------- shader variants ----------
  private mat(k: 'lit' | 'lit2' | 'fog' | 'fog2' | 'refl' | 'copy' | 'accum', steps = 0): THREE.RawShaderMaterial {
    const id = k + steps; let m = this.mats.get(id); if (m) return m; const L = this.look.glsl, u = this.u;
    if (k === 'lit' || k === 'lit2') { m = fsMaterial(LIT_FRAG(L), u, { defines: k === 'lit' ? {} : { SECONDARY: 1, ...(steps ? { OBLIQUE: 1 } : {}) } }); m.vertexShader = LIT_VERT(L); }
    else if (k === 'fog' || k === 'fog2') m = fsMaterial(FOG_FRAG(L), u, { defines: { STEPS: steps, ...(k === 'fog2' ? { OBLIQUE: 1 } : {}) }, blend: 'fog' });
    else if (k === 'refl') m = fsMaterial(REFL_FRAG, u); else if (k === 'copy') m = fsMaterial(COPY_FRAG, u); else m = fsMaterial(ACCUM_FRAG, u, this.gpu.floatBlend ? { blend: 'add' } : { defines: { PINGPONG: 1 } });
    this.mats.set(id, m); return m;
  }
  private useView(v: View, b: Buffers) {
    const u = this.u, r = v.rays(b.w, b.h), P = v.P; u.uR0.value.set(...r.r0); u.uRX.value.set(...r.rx); u.uRY.value.set(...r.ry); u.uEye.value.set(...v.eye); u.uF.value.set(...v.F); u.uNF.value.set(v.near, v.far); u.uM3.value.set(P[2], P[6], P[10], P[14]); u.uRXY0.value.set((P[8] - 1) / P[0], (P[9] - 1) / P[5]); u.uRXYs.value.set(2 / b.w / P[0], 2 / b.h / P[5]); u.uVP.value.copy(v.vp);
    u.gA.value = b.g.textures[0]; u.gN.value = b.g.textures[1]; u.gE.value = b.g.textures[2]; u.gZ.value = b.z; u.uLit.value = b.lit.textures[0]; u.uDist.value = b.lit.textures[1];
  }
  private drawScene(city: City, v: View, rt: THREE.WebGLRenderTarget, layer: number) { const gl = this.gl; gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(true, true, false); if (this.job?.cfg.prepass) { this.shadows.beginPre(); v.cam.layers.set(layer === LAYER.reflect ? PRE.reflect : PRE.main); gl.render(city.scene, v.cam); this.shadows.end(); } v.cam.layers.set(layer); gl.render(city.scene, v.cam); }
  private drawForward(city: City, v: View, b: Buffers, layer: number, t: number, pass: number, N: number) {
    const f = forwardUniforms; if (!city.forward.children.some(c => c.visible)) return; const a = sample2(pass, DIM.fwd), c = sample2(pass, DIM.fwd + 4); if (this.job!.cfg.moveNoise) moveNoise(Math.round(this.job!.o.t * 24), a, c); f.uTime.value = t; f.uPassDt.value = SHUTTER / N; f.uCam.value.set(...v.eye); f.uRand.value.set(a[0], a[1], c[0], c[1]); f.uViewport.value.set(...this.job!.full); f.uPxPerRad.value = v.P[5] * b.h / 2; f.uFwdDist.value = b.lit.textures[1]; f.uFwdPlane.value.set(this.job!.def.reflectY ?? 0, layer === LAYER.reflect ? 1 : 0);
    this.gpu.depth(b.hdr, true); v.cam.layers.set(layer); this.gl.render(city.forward, v.cam); this.gpu.depth(b.hdr, false);
  }

  // ---------- begin ----------
  async begin(cityIn: unknown, o: RenderOpts) {
    const city = cityIn as City, extra = o as RenderOpts & { config?: Partial<RendererConfig> }; const N = Math.max(1, Math.round(o.passes)), over = (city.root.userData.shot ?? {}) as Partial<ShotDef>, base = SHOTS[o.shot - 1]; const def: ShotDef = { ...base, ...over, id: o.shot };
    const cfg: RendererConfig = { ...DEFAULTS, ...(this.gpu.software ? {} : GPU), ...(SHOT_CONFIG[o.shot] ?? {}), ...(N <= 4 ? PREVIEW : {}), ...(N <= 4 && !this.gpu.software ? { prepass: false } : {}) /* few pixels: drawing everything twice costs more than it saves */, ...(extra.config ?? {}) }; this.gpu.profile = cfg.profile || !!(globalThis as { NEVERTIDE_PROF?: boolean }).NEVERTIDE_PROF; this.gpu.budget = cfg.tileBudgetMs;
    if (o.cam) { const c = o.cam; def.camera = () => c; if (!over.shadowCenter && Math.hypot(...vec.sub(c.pos, base.shadowCenter)) > base.shadowRadius) { def.shadowCenter = c.target; def.shadowRadius = Math.max(30, 1.5 * Math.hypot(...vec.sub(c.target, c.pos))); } }
    if (!over.camera && !o.cam) def.camera = t => base.camera(t); city.setShot(o.shot); city.scene.matrixWorldAutoUpdate = city.forward.matrixWorldAutoUpdate = false;
    const W = Math.round(o.w), H = Math.round(o.h), m = o.crop ? 48 : 0, c = (o.crop ?? [0, 0, W, H]).map(Math.round), x0 = Math.max(0, c[0] - m) & ~15, x1 = Math.min(W, c[0] + c[2] + m), yB = H - (c[1] + c[3]), y0 = Math.max(0, yB - m) & ~15, /* on the mip grid of the full frame */ y1 = Math.min(H, yB + c[3] + m), w = x1 - x0, h = y1 - y0;
    if (!this.main || this.main.w !== w || this.main.h !== h) { this.main?.dispose(); this.main = new Buffers(this.gpu, w, h); this.sum.forEach(s => s.dispose()); this.sum = Array.from({ length: this.gpu.floatBlend ? 1 : 2 }, () => target(w, h, [{ type: F32 }])); this.gpu.forget(); }
    this.shadows.configure(cfg); if (this.cache.city !== city || this.cache.n !== city.lights.all.length) { this.dropEnvs(); this.cache = { city, n: city.lights.all.length, probes: new Map(), plans: new Map(), env: '' }; }
    const job: Job = this.job = { city, o, cfg, def, plan: null as unknown as LightPlan, i: 0, N, full: [W, H], win: [x0, y0, w, h], out: [c[0], yB, c[2], c[3]], mir: null, view: o.view ?? 'beauty' };
    this.shadows.collect(city); const key = o.shot + (o.cam ? JSON.stringify(o.cam) + o.t : '') + (over.camera ? 'x' : ''), pk = `${key}|${N}|${cfg.guests}|${cfg.lightsPerPass}`;
    try {
      let probes = this.cache.probes.get(key); if (!probes) this.cache.probes.set(key, probes = this.probe(job)); let plan = this.cache.plans.get(pk); if (!plan) { city.update(o.cam ? o.t : (def.start + def.end) / 2); /* lamps that travel are ranked where they are at mid-shot, whatever frame came before */ this.cache.plans.set(pk, plan = planLights(city.shotLights(o.shot), probes, N, cfg)); } job.plan = plan;
      if (this.gpu.profile) console.log(`[prof] lights: ${plan.total} total, ${plan.keys} key, ${plan.guests} guests, ${plan.plain} plain, ${plan.dropped} dropped (${(plan.lost * 100).toFixed(2)}% of the light); ${this.gpu.name}`);
      const ek = key + cfg.envSize; if (this.cache.env !== ek) { this.env = this.envs.get(ek) ?? null; if (!this.env) this.captureEnv(job, ek, probes); this.cache.env = ek; }
      city.update(o.t); // things that follow other things read last update's state: make that this frame's, so a frame never depends on the one rendered before it
    } finally { city.scene.matrixWorldAutoUpdate = city.forward.matrixWorldAutoUpdate = true; }
    // the part of the frame where the mirror plane can be seen, with room for rough reflections of lamps outside the picture
    if (def.reflectY !== null) {
      let hi = -9, any = false; for (const t of [o.t - SHUTTER, o.t, o.t + SHUTTER]) { const s = def.camera(t), v = this.eye.lookAt(s).persp(...lens(s.focal, W, H), 0, 0); if (v.eye[1] <= def.reflectY + 0.01) continue; any = true; for (const x of [-1.15, 1.15]) hi = Math.max(hi, Math.abs(v.U[1]) < 1e-3 ? 1 : -(v.F[1] + v.R[1] * x / v.P[0]) / v.U[1] * v.P[5]); }
      if (any && hi > -1) { const y0 = -1 - cfg.mirrorMargin, y1 = Math.min(1, hi + 0.04), x = 1 + 0.4 * cfg.mirrorMargin, q = (n: number) => Math.max(16, Math.ceil(n / 16) * 16), mw = q(W * cfg.mirrorScale * x), mh = q(H * cfg.mirrorScale * (y1 - y0) / 2); job.mir = { x, y0, y1 }; if (!this.mirror || this.mirror.w !== mw || this.mirror.h !== mh) { this.mirror?.dispose(); this.mirror = new Buffers(this.gpu, mw, mh, true); } }
    }
    const old = this.gl.getClearAlpha(), oc = this.gl.getClearColor(new THREE.Color()); this.gl.setClearColor(0, 0); for (const s of this.sum) { this.gl.setRenderTarget(s); this.gl.clear(true, false, false); } this.gl.setClearColor(oc, old); this.cur = 0; this.gl.setRenderTarget(null);
  }
  /** real surface points seen at three moments of the shot: what the light ranking is based on */
  private probe(j: Job): Probe[] {
    const w = 144, h = 60, b = new Buffers(this.gpu, w, h), rt = target(w, h, [{ type: F32 }]), out: Probe[] = [], T = j.o.cam ? [j.o.t] : [0.1, 0.5, 0.9].map(k => j.def.start + k * (j.def.end - j.def.start)); const m = fsMaterial(`precision highp float;uniform highp sampler2D gA,gZ;uniform vec3 uR0,uRX,uRY,uEye;uniform vec2 uNF;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy);float z=texelFetch(gZ,p,0).r;vec3 a=texelFetch(gA,p,0).rgb;o=z>=1.?vec4(0.):vec4(uEye+(uR0+gl_FragCoord.x*uRX+gl_FragCoord.y*uRY)*(uNF.x*uNF.y/((uNF.y-uNF.x)*(1.-z)+uNF.x)),.1+dot(a,vec3(.33)));}`, this.u);
    for (const t of T) { j.city.update(t); j.city.scene.updateMatrixWorld(); const s = j.def.camera(t), v = this.eye.lookAt(s).persp(...lens(s.focal, w, h), 0, 0).finish(); this.drawScene(j.city, v, b.g, LAYER.main); this.useView(v, b); this.gpu.now(m, rt); const d = new Float32Array(w * h * 4); this.gl.readRenderTargetPixels(rt, 0, 0, w, h, d); let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 0) { d.copyWithin(n, i, i + 4); d[n + 3] /= w * h; n += 4; } out.push(d.slice(0, n)); }
    b.dispose(); rt.dispose(); m.dispose(); return out;
  }
  /** what glossy surfaces see when the picture itself cannot tell them: one cube around the middle of the shot, simply lit */
  private envs = new Map<string, THREE.WebGLCubeRenderTarget>(); /** one cube per shot, so playback does not stop at a cut it has seen */
  private dropEnvs() { for (const e of this.envs.values()) e.dispose(); this.envs.clear(); this.env = null; }
  private captureEnv(j: Job, key: string, probes: Probe[]) {
    const { city, def, cfg } = j, u = this.u, n = cfg.envSize, t = j.o.cam ? j.o.t : (def.start + def.end) / 2, s = def.camera(t); { if (this.envs.size > 7) this.dropEnvs(); this.env = new THREE.WebGLCubeRenderTarget(n, { type: F16, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, mipmapsAutoUpdate: false, depthBuffer: false }); this.gl.initRenderTarget(this.env); this.envs.set(key, this.env); }
    { const a = sample2(0, DIM.noise), b = sample2(0, DIM.misc), c = sample2(0, DIM.ssr), f = sample2(0, DIM.fog), r = sample2(0, DIM.refl); u.uN.value = 1; u.uMove.value = 0; u.uS0.value.set(a[0], a[1], b[0], b[1]); u.uS1.value.set(b[1], c[1], c[0], f[0]); u.uS2.value.set(r[0], r[1], f[1], c[0]); u.uMirOn.value = 0; u.uSsr.value = 0; u.uKeyS.value = 1; u.uPlane.value = 0; u.uMirPx.value = 1; u.uPx.value = 2 / n; u.uClamp.value = cfg.clampRefl; } // nothing left over from the last pass of another shot
    city.update(t); city.scene.updateMatrixWorld(); this.look.apply(def.id, t); this.moonSetup(j, 0, 1); this.domeSetup(j, 0, 1, false); const near = planLights(city.shotLights(def.id), probes, 1, { ...cfg, lightsPerPass: 60 }).passes[0].slice(0, MAX_LIGHTS); u.uNL.value = this.lights.fill(near, t, () => 0, () => -1); this.rows();
    const b = new Buffers(this.gpu, n, n), v = new View(); u.uTaps.value = 3; u.uContact.value = u.uKeyContact.value = 0; u.uView.value = 0; u.uEnvOn.value = 0; u.uEmCap.value = 5; u.uWin.value.set(0, 0); u.uFogFar.value = Math.min(s.far, 2e4); u.uDomeDir.value.set(0.2, 0.9, 0.35).normalize(); u.uDomeK.value = 2.2 * this.look.dome(def.id); (u.uDomeI.value as THREE.Vector4).w = 0; u.uDomeOut.value = 0.4; u.uEnv.value = null;
    CUBE.forEach(([R, U, F], f) => { v.pose(s.pos, R, U, F).persp(1, 1, 0, 0, Math.max(0.05, s.near), s.far).finish(); this.drawScene(city, v, b.g, LAYER.main); this.useView(v, b); this.gpu.now(this.mat('lit2'), b.lit); u.uSrc.value = b.lit.textures[0]; this.gpu.now(this.mat('copy'), b.hdr); this.gpu.now(this.mat('fog', 6), b.hdr); u.uSrc.value = b.hdr.texture; this.gpu.now(this.mat('copy'), this.env!, f); });
    this.gpu.mipmaps(this.env!.texture, true); b.dispose(); u.uDomeOut.value = 0.55; u.uSrc.value = null;
  }
  private rows() { const n = this.u.uNL.value; this.u.uNK.value = this.lights.shadowedKeys; this.u.uNS.value = this.lights.shadowed; this.u.uNG.value = this.lights.shadowed + this.lights.glowing; this.u.uNFl.value = n - this.lights.fills; }
  private moonSetup(j: Job, i: number, N: number) {
    const mo = this.look.moon(j.def.id), u = this.u, on = Math.max(...mo.irradiance) > 0 && j.cfg.moonMap > 0; u.uMoonE.value.set(...mo.irradiance); const d0 = vec.norm(mo.dir), [a, b] = basis(d0), q = discPoint(sample2(i, DIM.moon)), k = Math.tan(mo.angularRadius), d = vec.norm(vec.mad(vec.mad(d0, a, q[0] * k), b, q[1] * k)); u.uMoonDir.value.set(...d); if (!on) { u.uMoonI.value.w = 0; return; }
    const g = sample2(i, DIM.grid); this.shadows.begin(); this.shadows.ortho(j.city, 'moon', d, j.def.shadowCenter, j.def.shadowRadius, g[0], [g[1], sample2(i, DIM.grid + 1)[0]], 1.3 * k / Math.sqrt(N)); this.shadows.end();
  }
  private domeSetup(j: Job, i: number, N: number, map: boolean) {
    const u = this.u, q = sample2(i, DIM.sky), y = -0.5 + Math.sqrt(0.25 + 2 * q[0]), r = Math.sqrt(Math.max(0, 1 - y * y)), p = 6.2831853 * q[1], d: V3 = [r * Math.cos(p), Math.max(y, 0.004), r * Math.sin(p)]; u.uDomeDir.value.set(...d).normalize(); u.uDomeK.value = this.look.dome(j.def.id) * 6.2831853 / (0.5 + y); u.uDomeSoft.value = N < 8 ? 0.55 : 0; if (!map || !j.cfg.domeMap) { u.uDomeI.value.w = 0; return; }
    const g = sample2(i, DIM.grid + 2); this.shadows.ortho(j.city, 'dome', d, j.def.shadowCenter, j.def.shadowRadius, g[0], [g[1], sample2(i, DIM.grid + 3)[0]], Math.min(0.3, 0.75 * Math.sqrt(2 / N)));
  }

  // ---------- one pass ----------
  async step() {
    const j = this.job; if (!j) throw new Error('step() before begin()'); if (j.o.signal?.aborted || this.gpu.lost) return { done: true, pass: j.i, total: j.N }; if (j.i >= j.N) return { done: true, pass: j.N, total: j.N };
    const G = this.gpu, tag = `${j.win[2]}x${j.win[3]}:${j.o.shot}:${j.N > 4}`; if (tag !== this.learned[0]) this.learned = [tag, 2]; const learn = !G.software && this.learned[1]-- > 0; j.city.scene.matrixWorldAutoUpdate = j.city.forward.matrixWorldAutoUpdate = false;
    try { await this.pass(j, j.i, learn); } finally { j.city.scene.matrixWorldAutoUpdate = j.city.forward.matrixWorldAutoUpdate = true; }
    j.i++; j.o.onPass?.(j.i, j.N); if (j.i === j.N) G.report(j.N, `shot ${j.o.shot} ${j.full.join('x')} ${j.N} passes`); await G.sync(); await tick(); return { done: j.i >= j.N, pass: j.i, total: j.N };
  }
  private async pass(j: Job, i: number, learn: boolean) {
    const { city, cfg, def, N, o } = j, G = this.gpu, u = this.u, main = this.main!, [W, H] = j.full, view = j.view; let tl = 0;
    const heavy = async (name: string, m: THREE.Material, rt: THREE.WebGLRenderTarget) => { if (learn) { await G.sync(); tl = performance.now(); } await G.draw(name, m, rt); if (learn) { await G.sync(); G.learn(name, performance.now() - tl); } G.mark(name); };
    G.start(); let time = o.t + (sample2(i, DIM.time)[0] - 0.5) * SHUTTER; if (time < def.start) time = 2 * def.start - time; /* the shutter never opens before the cut: things jump there (the whale) */ if (time >= def.end) time = Math.max(def.start, 2 * def.end - time - 1e-6); city.update(time); city.scene.updateMatrixWorld(); city.forward.updateMatrixWorld(); this.look.apply(def.id, time);
    // camera of this pass
    const s: CameraState = def.camera(time), [sx, sy] = lens(s.focal, W, H), px = pixelJitter(sample2(i, DIM.pixel)), lu = lensPoint(sample2(i, DIM.lens)), rad = N > 1 ? s.focal / s.fstop / 2000 : 0, lx = lu[0] * rad, ly = lu[1] * rad, e = this.eye.lookAt(s); e.eye = vec.mad(vec.mad(e.eye, e.R, lx), e.U, ly);
    e.persp(sx, sy, sx * lx / s.focus + 2 * px[0] / W, sy * ly / s.focus + 2 * px[1] / H, s.near, s.far); const uncropped = Float64Array.from(e.P); let mv: View | null = null;
    const fresh = i === 0 || !cfg.reuse, mirror = fresh && i % cfg.mirrorEvery === 0; if (j.mir && !mirror) mv = this.mirEye; else if (j.mir) { mv = this.mirEye.mirrorOf(e, def.reflectY!); mv.crop(-j.mir.x, j.mir.x, j.mir.y0, j.mir.y1); mv.clipBelow(def.reflectY! + 0.0005).finish(); }
    e.P.set(uncropped); const [wx, wy, ww, wh] = j.win; e.crop(2 * wx / W - 1, 2 * (wx + ww) / W - 1, 2 * wy / H - 1, 2 * (wy + wh) / H - 1).finish();
    // per-pass numbers
    const a = sample2(i, DIM.noise), b = sample2(i, DIM.misc), c = sample2(i, DIM.ssr), f = sample2(i, DIM.fog), r = sample2(i, DIM.refl); if (cfg.moveNoise) moveNoise(Math.round(o.t * 24), a, b, c, f, r); u.uS0.value.set(a[0], a[1], b[0], b[1]); u.uS1.value.set(b[1], c[1], c[0], f[0]); u.uS2.value.set(r[0], r[1], f[1], c[0]); u.uN.value = N; u.uMove.value = cfg.moveNoise ? Math.round(o.t * 24) * .6180339887 % 1 : 0;
    // lights and shadow maps
    const vis: Visit[] = j.plan.passes[i]; let slots = 0; const mp = def.reflectY; u.uNL.value = this.lights.fill(vis, time, p => { if (!mv) return 0; const q = mv.project(p); if (!q || p[1] < mp!) return 0; return Math.min(1, Math.max(0, (1 - Math.max(Math.abs(q[0]), Math.abs(q[1]))) / 0.04)); }, v => v.shadow && slots < MAX_SLOTS ? slots++ : -1, !fresh); this.rows(); G.mark('update');
    if (fresh) this.moonSetup(j, i, N); G.mark('moon'); this.shadows.begin(); this.domeSetup(j, i, N, true); G.mark('dome');
    if (fresh && this.lights.shadowed) this.shadows.local(city, this.lights.list.slice(0, Math.min(MAX_SLOTS, this.lights.shadowed)), cfg, this.seen, this.seenPoints(e, mp)); this.shadows.end(); G.mark('local');
    const dbg = view === 'beauty' || view === 'raw' ? null : VIEWS[view]; u.uView.value = view === 'light' ? 1 : view === 'sky' ? 2 : view === 'reflect' ? 3 : 0; u.uTaps.value = cfg.shadowTaps; u.uEnv.value = this.env!.texture; u.uEnvSize.value = cfg.envSize; u.uFogFar.value = Math.min(s.far, 2e4); u.uPlane.value = def.reflectY ?? 0;
    // planar mirror
    if (mv && this.mirror && mirror) {
      const b = this.mirror, keep = u.uView.value; this.drawScene(city, mv, b.g, LAYER.reflect); G.mark('mirror geo'); this.useView(mv, b); u.uWin.value.set(0, 0); u.uContact.value = u.uKeyContact.value = 0; u.uEnvOn.value = 1; u.uEmCap.value = 1e5; u.uView.value = 0; await heavy('mirror light', this.mat('lit2', 1), b.lit); u.uSrc.value = b.lit.textures[0]; G.now(this.mat('copy'), b.hdr); u.uKeyS.value = 1; await heavy('mirror fog', this.mat('fog2', Math.max(4, cfg.fogSteps >> 1)), b.hdr);
      this.drawForward(city, mv, b, LAYER.reflect, time, i, N); G.mipmaps(b.hdr.texture); u.uView.value = keep; const q = mv.rays(b.w, b.h), P = mv.P; u.uMir.value = b.hdr.texture; u.uMirZ.value = b.z; u.uMVP.value.copy(mv.vp); u.uMR0.value.set(...q.r0); u.uMRX.value.set(...q.rx); u.uMRY.value.set(...q.ry); u.uMEye.value.set(...mv.eye); u.uMM3.value.set(P[2], P[6], P[10], P[14]); u.uMRXY0.value.set((P[8] - 1) / P[0], (P[9] - 1) / P[5]); u.uMRXYs.value.set(2 / b.w / P[0], 2 / b.h / P[5]); u.uMirPx.value = 2 / (b.h * P[5]); G.mark('mirror fwd');
    } u.uMirOn.value = mv ? 1 : 0;
    // the picture
    this.drawScene(city, e, main.g, LAYER.main); G.mark('main geo'); this.useView(e, main); u.uPx.value = 2 / (main.h * e.P[5]); u.uWin.value.set(wx, wy); u.uContact.value = cfg.contactSteps; u.uKeyContact.value = cfg.keyContactSteps; u.uSsr.value = cfg.ssrSteps; u.uKeyS.value = cfg.fogKeySamples; u.uClamp.value = cfg.clampRefl;
    await heavy('light', this.mat('lit'), main.lit); if (!dbg || dbg[1] === 'hdr') {
      if (view === 'fog') { this.gl.setRenderTarget(main.hdr); this.gl.setClearColor(0, 0); this.gl.clear(true, false, false); } else { G.mipmaps(main.lit.textures[0]); await heavy('reflect', this.mat('refl'), main.hdr); }
      if (view !== 'reflect') await heavy('fog', this.mat('fog', cfg.fogSteps), main.hdr); if (!dbg) this.drawForward(city, e, main, LAYER.main, time, i, N); G.mark('forward');
    }
    // sum
    u.uSrc.value = !dbg ? main.hdr.texture : dbg[1] === 'dist' ? main.lit.textures[1] : dbg[1] === 'lit' ? main.lit.textures[0] : dbg[1] === 'hdr' ? main.hdr.texture : main.g.textures[+dbg[1][1]]; u.uMode.value = dbg ? dbg[0] : 0; const px1 = rad * sx * W / 2, dia = Math.hypot(1, H / W), cap = 24 * W / 1920; u.uCoc.value.set(1.15 * px1 / Math.sqrt(N), 1 / s.focus, cap, N >= 32 && rad > 0 ? 0.3 : 0);
    const worst = u.uCoc.value.x * Math.max(Math.abs(1 / Math.max(s.near, 0.5) - 1 / s.focus), 1 / s.focus); u.uTaps.value = !dbg && cfg.dofTaps && worst > 0.6 ? cfg.dofTaps : 0; u.uField.value.set(2 / W / dia, 2 / W / dia, (2 * wx / W - 1) / dia, (2 * wy / H - 1) * H / W / dia); u.uLensP.value.set(lu[0], lu[1]);
    if (G.floatBlend) await heavy('accumulate', this.mat('accum'), this.sum[0]); else { u.uPrev.value = this.sum[this.cur].texture; this.cur ^= 1; await heavy('accumulate', this.mat('accum'), this.sum[this.cur]); u.uPrev.value = null; } u.uSrc.value = null; this.gl.setRenderTarget(null);
  }
  /** points spread through the volume the camera (and the mirror) sees, for choosing cube faces */
  private seen = new Float32Array(3 * 3000);
  private seenPoints(e: View, h: number | null): number {
    const o = this.seen, { eye: E, F, R, U, P } = e, far = Math.min(e.far, 500), top = o.length - 6; o[0] = E[0]; o[1] = E[1]; o[2] = E[2]; let n = 3;
    for (let k = 0; k < 45; k++) { const a = ((k % 9 * 0.25 - 1) * 1.05 + P[8]) / P[0], b = (((k / 9 | 0) * 0.5 - 1) * 1.05 + P[9]) / P[5], x = F[0] + a * R[0] + b * U[0], y = F[1] + a * R[1] + b * U[1], z = F[2] + a * R[2] + b * U[2];
      for (let d = 0.6; d < far && n <= top; d *= 1.5) { o[n] = E[0] + d * x; o[n + 1] = E[1] + d * y; o[n + 2] = E[2] + d * z; n += 3; if (h !== null && o[n - 2] < h) { o[n] = o[n - 3]; o[n + 1] = 2 * h - o[n - 2]; o[n + 2] = o[n - 1]; n += 3; } } }
    return n / 3;
  }

  // ---------- output ----------
  present() {
    const j = this.job; if (!j || !this.main) return; const [x, y, w, h] = j.out, gl = this.gl, size = gl.getDrawingBufferSize(new THREE.Vector2()); if (size.x !== w || size.y !== h) { gl.setPixelRatio(1); gl.setSize(w, h, false); }
    this.look.apply(j.def.id, j.o.t); this.post.run(this.sum[this.cur].texture, this.main.w, this.main.h, j.full, -j.win[0], -j.win[1], x, y, this.look.post(j.def.id, j.o.t), Math.round(j.o.t * FPS), j.view !== 'beauty');
  }
  async renderFrame(city: unknown, o: RenderOpts) { await this.begin(city, o); for (; ;) { const r = await this.step(); if (o.signal?.aborted) return; if (r.done) break; } this.present(); }
  dispose() { this.main?.dispose(); this.mirror?.dispose(); this.dropEnvs(); for (const s of this.sum) s.dispose(); for (const m of this.mats.values()) m.dispose(); this.mats.clear(); this.shadows.dispose(); this.lights.tex.dispose(); this.bn.dispose(); this.lobe.dispose(); this.post.dispose(); this.gpu.dispose(); this.main = this.mirror = null; this.env = null; this.sum = []; this.job = null; }
}
