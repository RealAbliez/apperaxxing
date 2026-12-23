/** Renderer, module loading, frame order and the deterministic screenshot mode. Owned by the lead. */
import { Object3D, PerspectiveCamera, Scene, Timer, Vector3, WebGLRenderer } from 'three';
import { Atmosphere } from '../modules/atmosphere';
import { createMaterialLibrary } from '../modules/paint';
import { loadPaint } from '../modules/paint/load';
import { AssetStore, type LoadedModel } from './assets';
import { layout } from './layout';
import { bakedLight } from './lights';
import { parseQuality, QUALITY, type QualityLevel } from './quality';
import type { BakedLight, Ctx, KingdomModule, ModuleName } from './types';
import { createSharedUniforms } from './uniforms';

/** Modules are imported one by one, so a broken module disables itself instead of the whole page. */
const LOADERS: Partial<Record<ModuleName, () => Promise<KingdomModule>>> = {
  blockout: async () => new (await import('../blockout')).Blockout(),
  islands: async () => new (await import('../modules/islands')).Islands(),
  castles: async () => new (await import('../modules/castles')).Castles(),
  undercity: async () => new (await import('../modules/undercity')).Undercity(),
  flora: async () => new (await import('../modules/flora')).Flora(),
  vfx: async () => new (await import('../modules/vfx')).Vfx(),
  viewer: async () => new (await import('../modules/viewer')).Viewer(),
  player: async () => new (await import('../modules/player')).Player(),
};

export interface FrameInfo { calls: number; triangles: number; geometries: number; textures: number; programs: number; errors: string[]; modules: string[] }

export class App {
  readonly ctx: Ctx;
  readonly atmosphere: Atmosphere;
  private modules: KingdomModule[] = [];
  private readonly timer = new Timer();
  private readonly errors: string[] = [];
  private readonly params = new URLSearchParams(location.search);
  /** Drawing size that ignores the window, for the speed test. */
  fixedSize: [number, number] | null = null;

  constructor(private readonly host: HTMLElement) {
    const level = parseQuality(this.params.get('q'), 'high');
    const renderer = new WebGLRenderer({ antialias: false, powerPreference: 'high-performance', reversedDepthBuffer: true, stencil: false });
    renderer.info.autoReset = false;
    host.appendChild(renderer.domElement);
    const U = createSharedUniforms();
    const materials = createMaterialLibrary(U);
    const statics: Object3D[] = [], baked: BakedLight[] = [];
    const quality = { ...QUALITY[level] };
    const sun = this.params.get('sun')?.split(',').map(Number); // ?sun=x,y,z tries another sun direction
    if (sun?.length === 3) layout.sun.toSun = sun as [number, number, number];
    this.atmosphere = new Atmosphere({ renderer, U, layout, quality });
    const camera = new PerspectiveCamera(60, 16 / 9, 0.12, 9000);
    this.ctx = {
      renderer, scene: new Scene(), camera, U, layout, materials,
      assets: new AssetStore(renderer, () => materials),
      shadows: this.atmosphere.shadows,
      collision: { addStatic: (o) => { statics.push(o); } },
      lights: { baked, add: (l) => { baked.push(l); } },
      place: (path, at, options) => this.place(path, at, options),
      sockets: [], quality, worldMix: 0,
      shotMode: this.params.has('shot'),
    };
    addEventListener('error', (e) => this.errors.push(String(e.message)));
    addEventListener('unhandledrejection', (e) => this.errors.push(String(e.reason)));
  }

  async start(onProgress: (fraction: number, label: string) => void): Promise<void> {
    const { ctx } = this;
    ctx.assets.onProgress = (f, label) => onProgress(f * 0.85, label);
    const only = this.params.get('only')?.split(',');
    const hide = new Set(this.params.get('hide')?.split(',') ?? []);
    const viewing = this.params.has('view');
    // ?view= shows single models; the blockout only loads when it is asked for (?blockout=upper,lower or all)
    const active = (n: ModuleName): boolean => {
      if (n === 'player') return true;
      if (viewing) return n === 'viewer';
      if (n === 'viewer' || hide.has(n)) return false;
      return only ? only.includes(n) : n !== 'blockout' || this.params.has('blockout');
    };
    const wanted = (Object.keys(LOADERS) as ModuleName[]).filter(active);
    const made = await Promise.all(wanted.map(async (n) => {
      try { return await LOADERS[n]!(); } catch (e) { this.fail(n, e); return null; }
    }));
    this.modules = [this.atmosphere, ...made.filter((m): m is KingdomModule => !!m)];
    await Promise.all([loadPaint(ctx).catch((e: unknown) => this.fail('paint', e)), ...this.modules.map(async (m) => { try { await m.load?.(ctx); } catch (e) { this.fail(m.name, e); } })]);
    for (const [i, m] of this.modules.entries()) {
      try { await m.init?.(ctx); } catch (e) { this.fail(m.name, e); }
      onProgress(0.85 + (0.15 * (i + 1)) / this.modules.length, 'build');
      if (!ctx.shotMode) await new Promise((r) => setTimeout(r)); // lets the browser show the progress
    }
    for (const m of this.modules) { try { await m.ready?.(ctx); } catch (e) { this.fail(m.name, e); } }
    this.applyQuality(ctx.quality.level);
    this.resize();
    addEventListener('resize', () => this.resize());
    if (ctx.shotMode) { this.installShotApi(); return; }
    if (!this.goTo(this.params.get('cam') ?? location.hash.slice(1))) this.goTo('s_bridge');
    this.timer.connect(document);
    this.resume();
  }

  private async place(path: string, at: string | [number, number, number], o: { shadow?: boolean; collide?: 'col' | 'mesh' | 'none' } = {}): Promise<LoadedModel> {
    const { ctx } = this, model = await ctx.assets.model(path), pos = typeof at === 'string' ? layout.anchors[at as 'hero' | 'lees'] : at;
    if (!pos) throw new Error(`Unknown anchor "${String(at)}"`);
    model.root.position.fromArray(pos); model.root.updateMatrixWorld(true); ctx.scene.add(model.root);
    if (o.shadow !== false) ctx.shadows.add(model.root);
    const how = o.collide ?? (model.colliders.length ? 'col' : 'none');
    if (how === 'mesh') ctx.collision.addStatic(model.root); else if (how === 'col') model.colliders.forEach((c) => ctx.collision.addStatic(c));
    for (const s of model.sockets) {
      const w = { ...s, position: s.position.clone().add(model.root.position) }; ctx.sockets.push(w);
      const l = bakedLight(w); if (l) ctx.lights.add(l);
    }
    return model;
  }

  private fail(name: string, e: unknown): void {
    const text = e instanceof Error ? `${e.message}` : String(e);
    this.errors.push(`[${name}] ${text}`);
    console.error(`Module "${name}" failed:`, e);
  }

  applyQuality(level: QualityLevel): void {
    this.ctx.quality = { ...QUALITY[level] };
    for (const m of this.modules) m.setQuality?.(this.ctx, this.ctx.quality);
    this.resize();
  }

  resize(): void {
    const { renderer, camera, quality } = this.ctx;
    const [w, h] = this.fixedSize ?? [this.host.clientWidth || innerWidth, this.host.clientHeight || innerHeight];
    const dpr = this.ctx.shotMode || this.fixedSize ? 1 : Math.min(devicePixelRatio, quality.maxPixelRatio);
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    this.atmosphere.pipeline.resize(Math.round(w * dpr), Math.round(h * dpr), quality);
  }

  private frame(dt: number, t: number, still = false): void {
    const { ctx } = this;
    ctx.renderer.info.reset();
    ctx.U.uTime.value = t;
    for (const m of this.modules) m.update?.(ctx, dt, t);
    ctx.camera.updateMatrixWorld();
    ctx.scene.updateMatrixWorld();
    this.atmosphere.shadows.update(ctx.camera, still);
    this.atmosphere.pipeline.render(ctx.scene, ctx.camera, ctx.quality);
  }

  /** Puts the camera at a named view of the layout. */
  goTo(view: string): boolean {
    const c = layout.cameras[view], { camera } = this.ctx; if (!c) return false;
    camera.fov = c.fov; camera.position.fromArray(c.pos); camera.updateProjectionMatrix(); camera.lookAt(new Vector3().fromArray(c.look)); return true;
  }

  step(dt: number, t: number): void { this.frame(dt, t); }
  stop(): void { this.ctx.renderer.setAnimationLoop(null); }

  resume(): void {
    this.ctx.renderer.setAnimationLoop((now) => {
      this.timer.update(now);
      this.frame(Math.min(this.timer.getDelta(), 0.1), this.timer.getElapsed());
    });
  }

  /** window.__kingdom.shot(id | {pos,look,fov}, time) renders one exact frame and returns it as a PNG data URL. */
  private installShotApi(): void {
    const { ctx } = this;
    const look = new Vector3();
    const info = (): FrameInfo => ({
      calls: ctx.renderer.info.render.calls, triangles: ctx.renderer.info.render.triangles,
      geometries: ctx.renderer.info.memory.geometries, textures: ctx.renderer.info.memory.textures,
      programs: ctx.renderer.info.programs?.length ?? 0, errors: [...this.errors], modules: this.modules.map((m) => m.name),
    });
    const shot = (id: string | { pos: number[]; look: number[]; fov: number }, t = 20): { png: string; info: FrameInfo; ms: number } => {
      const s = typeof id === 'string' ? ctx.layout.cameras[id] : id;
      if (!s) throw new Error(`Unknown camera "${id}". Known: ${Object.keys(ctx.layout.cameras).join(', ')}`);
      ctx.camera.fov = s.fov;
      ctx.camera.position.fromArray(s.pos);
      ctx.camera.updateProjectionMatrix();
      ctx.camera.lookAt(look.fromArray(s.look));
      const t0 = performance.now();
      for (let i = 0; i < 2; i++) this.frame(1 / 60, t + i / 60, true);
      const png = ctx.renderer.domElement.toDataURL('image/png');
      return { png, info: info(), ms: performance.now() - t0 };
    };
    (window as unknown as Record<string, unknown>).__kingdom = { shot, info, cameras: ctx.layout.cameras, ctx, app: this };
  }
}
