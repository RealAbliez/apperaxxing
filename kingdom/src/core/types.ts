import type { Camera, Color, Object3D, PerspectiveCamera, Scene, Vector3, WebGLRenderer } from 'three';
import type { AssetStore, LoadedModel } from './assets';
import type { Layout } from './layout';
import type { QualitySettings } from './quality';
import type { SharedUniforms } from './uniforms';
import type { MaterialLibrary } from './materials';

/** One agent, one folder, one module. See docs/CONTRACT.md. */
export interface KingdomModule {
  readonly name: ModuleName;
  /** Fetch assets. Use ctx.assets so the loading screen shows real progress. Must not touch the scene. */
  load?(ctx: Ctx): Promise<void>;
  /** Build objects and add them to ctx.scene. Register shadows, colliders, lights, sounds. */
  init?(ctx: Ctx): void | Promise<void>;
  /** Called once after every module has finished init (sockets, lights and colliders are complete). */
  ready?(ctx: Ctx): void | Promise<void>;
  /** Called every frame. `t` is scene time in seconds: everything animated must be a function of `t`. */
  update?(ctx: Ctx, dt: number, t: number): void;
  /** Called after init and whenever the player changes the quality level. */
  setQuality?(ctx: Ctx, q: QualitySettings): void;
}

export type ModuleName =
  | 'paint' | 'atmosphere' | 'islands' | 'castles' | 'flora' | 'undercity' | 'vfx' | 'player' | 'blockout' | 'viewer';

/** Marker placed in Blender as an empty called SKT_<kind>_<detail>_<nn>. Position is in world space. */
export interface Socket {
  name: string;
  kind: string;
  detail: string;
  position: Vector3;
  /** Unit vector: the empty's local +Y in three.js space (local +Z in Blender). */
  up: Vector3;
  /** Unit vector: the empty's local +Z in three.js space (local -Y in Blender), "facing". */
  forward: Vector3;
  scale: number;
  /** Which GLB it came from. */
  source: string;
  extras: Record<string, unknown>;
}

export interface ShadowRegistry {
  /** Register an object (and its children) as a shadow caster. Transparent and glow meshes are skipped. */
  add(object: Object3D, options?: { wind?: boolean }): void;
  /** Call after static casters were added, moved or removed. */
  invalidate(): void;
}

export interface CollisionRegistry {
  /** Meshes the player can stand on and bump into. Geometry is read in world space. */
  addStatic(object: Object3D): void;
}

/** A small light that is baked into the light volume. Costs nothing at run time. */
export interface BakedLight { position: Vector3; color: Color; /** metres */ radius: number; /** about 1 for a lantern */ intensity: number }

export interface LightRegistry {
  /** Register during init. The atmosphere module bakes everything once all modules are initialised. */
  add(light: BakedLight): void;
  readonly baked: BakedLight[];
}

/** Everything a module may use. Modules never import each other. */
export interface Ctx {
  readonly renderer: WebGLRenderer;
  readonly scene: Scene;
  readonly camera: PerspectiveCamera;
  readonly U: SharedUniforms;
  readonly layout: Layout;
  readonly assets: AssetStore;
  readonly materials: MaterialLibrary;
  readonly shadows: ShadowRegistry;
  readonly collision: CollisionRegistry;
  readonly lights: LightRegistry;
  /** Put a GLB into the scene at an anchor ('hero' = 0,300,0 or 'lees' = 0,0,0) or a position, and register everything it brings:
   *  shadows, COL_ colliders, SKT_ sockets (in world space) and SKT_light lights. Returns the model that was placed. */
  place(path: string, at: string | [number, number, number], options?: { shadow?: boolean; collide?: 'col' | 'mesh' | 'none' }): Promise<LoadedModel>;
  /** All sockets from all loaded GLBs. Filled during `init`, complete once every module has been initialised. */
  readonly sockets: Socket[];
  quality: QualitySettings;
  /** 0 = the camera is in the upper world, 1 = in the undercity. Smoothed. */
  worldMix: number;
  /** True while taking deterministic screenshots: no input, no sound, fixed time. */
  readonly shotMode: boolean;
}

/** The atmosphere module also draws the frame. */
export interface FrameRenderer {
  render(ctx: Ctx, camera: Camera, dt: number): void;
  resize(width: number, height: number, pixelRatio: number): void;
}
