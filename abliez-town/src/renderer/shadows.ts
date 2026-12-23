/** Shadow maps of one pass: two orthographic maps (dome, moon) and an atlas of cones and cube faces for local lights. */
import * as THREE from 'three';
import type { City } from '../core/city';
import { LAYER } from '../core/city';
import type { V3 } from '../core/types';
import type { RendererConfig } from './config';
import { target, Uni } from './fsq';
import type { Lit } from './lights';
import { basis, vec, View } from './view';
const VERT = /* glsl */`void main(){vec4 w=vec4(position,1.);
#ifdef USE_INSTANCING
w=instanceMatrix*w;
#endif
gl_Position=projectionMatrix*(viewMatrix*(modelMatrix*w));}`;
const plain = () => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: 'void main(){}' });
const setup = (m: THREE.Material) => { m.side = THREE.DoubleSide; m.colorWrite = false; m.polygonOffset = true; m.polygonOffsetFactor = 1.2; m.polygonOffsetUnits = 1; m.forceSinglePass = true; return m; };
const FACES: { F: V3; U: V3; cx: number; cy: number }[] = [{ F: [1, 0, 0], U: [0, 1, 0], cx: 0, cy: 0 }, { F: [-1, 0, 0], U: [0, 1, 0], cx: 1, cy: 0 }, { F: [0, 1, 0], U: [0, 0, 1], cx: 2, cy: 0 }, { F: [0, -1, 0], U: [0, 0, 1], cx: 0, cy: 1 }, { F: [0, 0, 1], U: [0, 1, 0], cx: 1, cy: 1 }, { F: [0, 0, -1], U: [0, 1, 0], cx: 2, cy: 1 }];
const FACE_TAN = Math.tan(45.8 * Math.PI / 180);
export const MAX_SLOTS = 16;
/** layers for the depth pass before each G-buffer */
export const PRE = { main: 29, reflect: 30 } as const;
interface Entry { o: THREE.Mesh; cast: boolean; main: THREE.Material | THREE.Material[]; depth: THREE.Material | THREE.Material[]; pre: THREE.Material | THREE.Material[] }
export class Shadows {
  dome!: THREE.WebGLRenderTarget; moon!: THREE.WebGLRenderTarget; atlas!: THREE.WebGLRenderTarget; slots = new Float32Array(4 * 4 * MAX_SLOTS); slotTex: THREE.DataTexture; faces = 0;
  private view = new View(); private size = ''; private d0 = setup(plain()); private d1 = setup(plain()); private list: Entry[] = []; private known = new WeakMap<THREE.Mesh, Entry>(); private pres = new Map<THREE.Material, THREE.Material>();
  constructor(private gl: THREE.WebGLRenderer, public u: Uni) { this.slotTex = new THREE.DataTexture(this.slots, 4, MAX_SLOTS, THREE.RGBAFormat, THREE.FloatType); this.slotTex.needsUpdate = true; }
  configure(c: RendererConfig) {
    const k = [c.domeMap, c.moonMap, c.atlas].join(); if (k === this.size) return; this.free(); this.size = k; const map = (n: number) => target(Math.max(1, n), Math.max(1, n), [{ type: THREE.UnsignedByteType, format: THREE.RedFormat }], true); this.dome = map(c.domeMap); this.moon = map(c.moonMap); this.atlas = map(c.atlas);
    this.u.uDomeMap.value = this.dome.depthTexture; this.u.uMoonMap.value = this.moon.depthTexture; this.u.uAtlas.value = this.atlas.depthTexture; this.u.uSlots.value = this.slotTex;
  }
  /** find the casters once per frame; materials are swapped for their depth twins around the shadow stage. Entries are kept, so playback allocates nothing here */
  collect(city: City) { this.list.length = 0; this.walk(city.scene); }
  private walk(o: THREE.Object3D) {
    if (!o.visible) return; const m = o as THREE.Mesh; if (m.material && m.geometry) { let e = this.known.get(m); if (!e || e.main !== m.material) this.known.set(m, e = this.entry(m)); if (e.cast) this.list.push(e); }
    for (let i = 0; i < o.children.length; i++) this.walk(o.children[i]);
  }
  private entry(m: THREE.Mesh): Entry {
    const pick = (x: THREE.Material) => { const t = x.userData?.depth as THREE.Material | undefined; return t ? setup(t) : (m as unknown as THREE.InstancedMesh).isInstancedMesh ? this.d1 : this.d0; };
    const cast = m.layers.isEnabled(LAYER.cast), mm = m.material, all = Array.isArray(mm) ? mm : [mm], depth = all.map(pick), pre = cast ? all.map((x, i) => this.preOf(x, depth[i])) : depth;
    const solid = cast && all.every(x => !x.transparent && (x.userData?.depth || !/\bdiscard\b/.test((x as THREE.ShaderMaterial).fragmentShader ?? ''))); for (const [from, to] of [[LAYER.main, PRE.main], [LAYER.reflect, PRE.reflect]]) if (solid && m.layers.isEnabled(from)) m.layers.enable(to); else m.layers.disable(to);
    return Array.isArray(mm) ? { o: m, cast, main: mm, depth, pre } : { o: m, cast, main: mm, depth: depth[0], pre: pre[0] };
  }
  begin() { for (const e of this.list) { e.main = e.o.material; e.o.material = e.depth; } } end() { for (const e of this.list) e.o.material = e.main; }
  /** the same swap for the depth pass that runs before a G-buffer: afterwards only visible pixels run the costly surface shaders */
  beginPre() { for (const e of this.list) { e.main = e.o.material; e.o.material = e.pre; } }
  /** depth-only version of a surface material: its own vertex shader, so that both passes land on exactly the same depth (or its twin, when it has one). Pushed back a hair for safety */
  private preOf(m: THREE.Material, d: THREE.Material): THREE.Material {
    let c = this.pres.get(m); if (c) return c; const own = !m.userData?.depth && (m as THREE.ShaderMaterial).isShaderMaterial, from = (own ? m : d) as THREE.ShaderMaterial, a = from.clone(); c = a; if (from.uniforms) a.uniforms = from.uniforms;
    if (own) { a.fragmentShader = 'void main(){}'; a.userData = {}; } a.onBeforeCompile = from.onBeforeCompile; a.customProgramCacheKey = from.customProgramCacheKey; a.side = m.side; a.colorWrite = false; a.polygonOffset = true; a.polygonOffsetFactor = 1; a.polygonOffsetUnits = 16; this.pres.set(m, c); return c;
  }
  private draw(city: City, rt: THREE.WebGLRenderTarget, x = 0, y = 0, w = rt.width, h = rt.height, clear = true) { rt.viewport.set(x, y, w, h); rt.scissor.set(x, y, w, h); rt.scissorTest = true; this.gl.setRenderTarget(rt); if (clear) this.gl.clear(false, true, false); this.view.cam.layers.set(LAYER.cast); this.gl.render(city.scene, this.view.cam); }
  /** orthographic map over a sphere of the world, looking from `dir` (toward the light). spin and off (0..1) move the texel grid between passes, so its steps average out */
  ortho(city: City, which: 'dome' | 'moon', dir: V3, c: V3, R: number, spin: number, off: [number, number], slope: number) {
    const rt = this[which], n = rt.width, name = which === 'dome' ? 'uDome' : 'uMoon', [X, Y] = basis(dir, spin * 6.283185), tw = 2 * R / n, back = R * 2 + 400; let e = vec.mad(c, dir, R + back); e = vec.mad(vec.mad(e, X, (off[0] - 0.5) * tw), Y, (off[1] - 0.5) * tw);
    this.view.pose(e, X, Y, [-dir[0], -dir[1], -dir[2]]).ortho(R, 0, 2 * R + back).finish(); this.draw(city, rt); const m = this.u[name + 'M'].value as THREE.Matrix4; m.makeTranslation(0.5, 0.5, 0.5).multiply(new THREE.Matrix4().makeScale(0.5, 0.5, 0.5)).multiply(this.view.vp);
    (this.u[name + 'I'].value as THREE.Vector4).set(tw, 2 * R + back, slope, 1); (this.u[name + 'X'].value as THREE.Vector3).set(...X); (this.u[name + 'Y'].value as THREE.Vector3).set(...Y);
  }
  /** `seen`: points spread over what the cameras can see; faces that light none of them are skipped */
  local(city: City, lits: Lit[], cfg: RendererConfig, seen: Float32Array, count: number) {
    const n = cfg.atlas / cfg.faceTile, used = new Uint8Array(n * n), big = Math.max(1, Math.round(cfg.spotTile / cfg.faceTile)); this.faces = 0; this.slots.fill(0);
    const find = (w: number, h: number) => { for (let y = 0; y + h <= n; y++) for (let x = 0; x + w <= n; x++) { let ok = true; for (let j = 0; ok && j < h; j++) for (let i = 0; i < w; i++) if (used[(y + j) * n + x + i]) { ok = false; break; } if (ok) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) used[(y + j) * n + x + i] = 1; return [x * cfg.faceTile, y * cfg.faceTile]; } } return null; };
    const rt = this.atlas, gl = this.gl; lits.forEach((L, s) => {
      const l = L.v.l, near = Math.min(1.5, Math.max(0.04, l.radius * 0.9)), far = Math.max(near * 4, Math.min(L.range, L.v.key ? cfg.keyShadowRange : cfg.guestShadowRange)), half = l.dir && l.cosOuter !== undefined ? Math.acos(Math.max(-1, Math.min(1, l.cosOuter))) + 0.03 : 9, cone = half < 1.13; const at = cone ? find(big, big) : find(3, 2);
      if (!at) { this.slots.set([1, 1, 1e9, 1e9 + 1], s * 16); return; } // atlas full: nothing blocks
      if (cone) { const F = l.dir!, [a, b] = basis([-F[0], -F[1], -F[2]]), tn = Math.tan(half), sz = big * cfg.faceTile; this.slots.set([2, 1 / tn, near, far, at[0], at[1], sz, 0, ...a, 0, ...b, 0], s * 16); this.view.pose(L.pos, a, b, F).persp(1 / tn, 1 / tn, 0, 0, near, far).finish(); this.draw(city, rt, at[0], at[1], sz, sz); this.faces++; return; }
      const sz = cfg.faceTile; this.slots.set([1, 1 / FACE_TAN, near, far, at[0], at[1], sz, 0], s * 16); const hit = new Uint8Array(6); for (let q = 0; q < count * 3; q += 3) { const x = seen[q] - L.pos[0], y = seen[q + 1] - L.pos[1], z = seen[q + 2] - L.pos[2]; if (x * x + y * y + z * z > L.range * L.range) continue; const ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z); hit[ax >= ay && ax >= az ? (x < 0 ? 1 : 0) : ay >= az ? (y < 0 ? 3 : 2) : z < 0 ? 5 : 4] = 1; }
      rt.viewport.set(at[0], at[1], sz * 3, sz * 2); rt.scissor.copy(rt.viewport); rt.scissorTest = true; gl.setRenderTarget(rt); gl.clear(false, true, false);
      FACES.forEach((f, i) => { if (!hit[i]) return; if (l.dir && f.F[0] * l.dir[0] + f.F[1] * l.dir[1] + f.F[2] * l.dir[2] < -0.72) return; const R = vec.cross(f.F, f.U); this.view.pose(L.pos, R, f.U, f.F).persp(1 / FACE_TAN, 1 / FACE_TAN, 0, 0, near, far).finish(); this.draw(city, rt, at[0] + f.cx * sz, at[1] + f.cy * sz, sz, sz, false); this.faces++; });
    }); this.slotTex.needsUpdate = true;
  }
  private free() { for (const t of [this.dome, this.moon, this.atlas]) if (t) { t.depthTexture?.dispose(); t.dispose(); } this.size = ''; }
  dispose() { this.free(); this.slotTex.dispose(); this.d0.dispose(); this.d1.dispose(); for (const m of this.pres.values()) m.dispose(); this.pres.clear(); this.list = []; }
}
