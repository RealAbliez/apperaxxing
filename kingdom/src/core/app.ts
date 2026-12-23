/** Renderer, module loading, frame order and the deterministic screenshot mode. Owned by the lead. */
import { Object3D, PerspectiveCamera, Scene, Timer, Vector3, WebGLRenderer } from 'three';
import { Atmosphere } from '../modules/atmosphere';
import { createMaterialLibrary } from '../modules/paint';
import { AssetStore } from './assets';
import { layout } from './layout';
import { parseQuality, QUALITY, type QualityLevel } from './quality';
import type { BakedLight, Ctx, KingdomModule, ModuleName } from './types';
import { createSharedUniforms } from './uniforms';

/** Modules are imported one by one, so a broken module disables itself instead of the whole page. */
const LOADERS: Partial<Record<ModuleName, () => Promise<KingdomModule>>> = {
  blockout: async () => new (await import('../blockout')).Blockout(),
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
      sockets: [], quality, worldMix: 0,
      shotMode: this.params.has('shot'),
    };
    addEventListener('error', (e) => this.errors.push(String(e.message)));
    addEventListener('unhandledrejection', (e) => this.errors.push(String(e.reason)));
  }

  async start(onProgress: (fraction: number, label: string) => void): Promise<void> {
    const { ctx } = this;
    ctx.assets.onProgress = onProgress;
    const only = this.params.get('only')?.split(',');
    const hide = new Set(this.params.get('hide')?.split(',') ?? []);
    const wanted = (Object.keys(LOADERS) as ModuleName[]).filter((n) => (!only || only.includes(n) || n === 'player') && !hide.has(n));
    const made = await Promise.all(wanted.map(async (n) => {
      try { return await LOADERS[n]!(); } catch (e) { this.fail(n, e); return null; }
    }));
    this.modules = [this.atmosphere, ...made.filter((m): m is KingdomModule => !!m)];
    await Promise.all(this.modules.map(async (m) => { try { await m.load?.(ctx); } catch (e) { this.fail(m.name, e); } }));
    for (const m of this.modules) { try { await m.init?.(ctx); } catch (e) { this.fail(m.name, e); } }
    for (const m of this.modules) { try { await m.ready?.(ctx); } catch (e) { this.fail(m.name, e); } }
    this.applyQuality(ctx.quality.level);
    this.resize();
    addEventListener('resize', () => this.resize());
    if (ctx.shotMode) this.installShotApi(); else this.loop();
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
    const w = this.host.clientWidth || innerWidth, h = this.host.clientHeight || innerHeight;
    const dpr = this.ctx.shotMode ? 1 : Math.min(devicePixelRatio, quality.maxPixelRatio);
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h);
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

  private loop(): void {
    this.timer.connect(document);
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
