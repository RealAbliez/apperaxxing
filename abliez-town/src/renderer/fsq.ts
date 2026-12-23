/** Full-screen passes, render targets, GPU sync and the profiler. */
import * as THREE from 'three';
import { QUAD_VERT } from './shaders';
export type Uni = Record<string, THREE.IUniform>;
export const F16 = THREE.HalfFloatType, F32 = THREE.FloatType;
export interface TexSpec { type?: THREE.TextureDataType; format?: THREE.PixelFormat; linear?: boolean; /** mip chain, filled by Gpu.mipmaps() */ mips?: boolean }
/** colour targets with per-attachment formats. depth: false, or a shared/new 32-bit float depth texture */
export function target(w: number, h: number, specs: TexSpec[], depth: THREE.DepthTexture | boolean = false): THREE.WebGLRenderTarget {
  const rt = new THREE.WebGLRenderTarget(w, h, { count: specs.length, depthBuffer: !!depth, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false });
  rt.textures.forEach((t, i) => { const s = specs[i]; t.type = s.type ?? F16; t.format = s.format ?? THREE.RGBAFormat; if (s.linear) t.minFilter = t.magFilter = THREE.LinearFilter; if (s.mips) { t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.mipmapsAutoUpdate = false; } });
  if (depth) rt.depthTexture = depth === true ? new THREE.DepthTexture(w, h, THREE.FloatType) : depth; return rt;
}
export function fsMaterial(frag: string, uniforms: Uni, o: { defines?: Record<string, unknown>; blend?: 'add' | 'fog' | 'none' } = {}): THREE.RawShaderMaterial {
  const b = o.blend ?? 'none'; return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: QUAD_VERT, fragmentShader: frag, uniforms, defines: (o.defines ?? {}) as Record<string, any>, depthTest: false, depthWrite: false,
    ...(b === 'none' ? { blending: THREE.NoBlending } : { blending: THREE.CustomBlending, transparent: true, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: b === 'add' ? THREE.OneFactor : THREE.SrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor }) });
}
/** let the browser breathe without the 4 ms clamp of nested timeouts */
const chan = new MessageChannel(); const waiters: (() => void)[] = []; chan.port1.onmessage = () => waiters.shift()?.(); export const tick = () => new Promise<void>(r => { waiters.push(r); chan.port2.postMessage(0); });
export class Gpu {
  private scene = new THREE.Scene(); private cam = new THREE.Camera(); private quad: THREE.Mesh; ctx: WebGL2RenderingContext; software: boolean; floatBlend: boolean; name: string;
  profile = false; stages = new Map<string, number>(); private tiles = new Map<string, number>(); budget = 60; lost = false; private probe: THREE.WebGLRenderTarget; private t0 = 0;
  constructor(public gl: THREE.WebGLRenderer) {
    const g = this.ctx = gl.getContext() as WebGL2RenderingContext; g.getExtension('EXT_color_buffer_float'); this.floatBlend = !!g.getExtension('EXT_float_blend'); g.getExtension('OES_texture_float_linear'); const e = g.getExtension('WEBGL_debug_renderer_info'); this.name = String(e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)); this.software = /swiftshader|llvmpipe|software|basic render/i.test(this.name);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.quad = new THREE.Mesh(geo); this.quad.frustumCulled = false; this.scene.add(this.quad); this.scene.matrixWorldAutoUpdate = false; this.cam.matrixWorldAutoUpdate = false; this.probe = target(1, 1, [{ type: THREE.UnsignedByteType }]); gl.initRenderTarget(this.probe);
  }
  /** wait until everything issued so far has run. Resolves false if the context died. */
  async sync(): Promise<boolean> { const g = this.ctx, s = g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE, 0); if (!s) return false; g.flush(); for (let i = 0; ; i++) { if (g.isContextLost()) { this.lost = true; return false; } const r = g.clientWaitSync(s, 0, 0); if (r === g.ALREADY_SIGNALED || r === g.CONDITION_SATISFIED) break; if (i > 200 && !document.hidden) await new Promise(q => setTimeout(q, 2)); else await tick(); /* timers crawl in a hidden tab, and an export must not */ } g.deleteSync(s); return true; }
  /** draw one full-screen triangle at once */
  now(mat: THREE.Material, rt: THREE.WebGLRenderTarget | null, face = 0) { this.quad.material = mat; this.gl.setRenderTarget(rt, face); this.gl.render(this.scene, this.cam); }
  /** the same, for heavy stages. Splits into tiles, and waits between them, once a stage has proved slower than the budget */
  async draw(stage: string, mat: THREE.Material, rt: THREE.WebGLRenderTarget) {
    const n = this.tiles.get(stage) ?? 1; if (n <= 1) return this.now(mat, rt);
    rt.scissorTest = true; for (let i = 0; i < n; i++) { const y0 = Math.floor(rt.height * i / n), y1 = Math.floor(rt.height * (i + 1) / n); rt.scissor.set(0, y0, rt.width, y1 - y0); this.now(mat, rt); if (i < n - 1) await this.sync(); }
    rt.scissorTest = false; rt.scissor.set(0, 0, rt.width, rt.height);
  }
  /** learn how long a stage takes (called on the first passes of a frame size), then choose its tile count */
  learn(stage: string, ms: number) { const n = this.tiles.get(stage) ?? 1, one = ms / n; if (!this.software && one > this.budget) this.tiles.set(stage, Math.min(64, Math.ceil(n * one / this.budget * 1.3))); }
  forget() { this.tiles.clear(); }
  /** profiler: really waits for the GPU */
  start() { if (this.profile) { this.block(); this.t0 = performance.now(); } }
  mark(stage: string) { if (!this.profile) return; this.block(); const t = performance.now(); this.stages.set(stage, (this.stages.get(stage) ?? 0) + t - this.t0); this.t0 = t; }
  block() { this.gl.readRenderTargetPixels(this.probe, 0, 0, 1, 1, new Uint8Array(4)); }
  report(passes: number, label: string) { if (!this.profile) return; let sum = 0; const s = [...this.stages].map(([k, v]) => { sum += v / passes; return `${k} ${(v / passes).toFixed(1)}`; }).join('  '); console.log(`[prof] ${label}: ${sum.toFixed(0)} ms/pass  |  ${s}`); this.stages.clear(); }
  mipmaps(t: THREE.Texture, cube = false) { const p = (this.gl as unknown as { properties: { get(o: object): { __webglTexture: WebGLTexture } } }).properties.get(t), g = this.ctx, k = cube ? g.TEXTURE_CUBE_MAP : g.TEXTURE_2D; this.gl.state.bindTexture(k, p.__webglTexture); g.generateMipmap(k); this.gl.state.unbindTexture(); }
  /** hang the shared depth texture on a target only while forward objects need it: with it attached, WebGL forbids reading it in the same draw */
  depth(rt: THREE.WebGLRenderTarget, on: boolean) { const g = this.ctx, p = (this.gl as unknown as { properties: { get(o: object): { __webglTexture: WebGLTexture } } }).properties.get(rt.depthTexture!); this.gl.setRenderTarget(rt); g.framebufferTexture2D(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.TEXTURE_2D, on ? p.__webglTexture : null, 0); }
  dispose() { this.quad.geometry.dispose(); this.probe.dispose(); }
}
