import type * as THREE from 'three';
export type V3 = [number, number, number];
export type RGB = [number, number, number];
export type ShotId = 1 | 2 | 3 | 4 | 5;
export const ALL_SHOTS: ShotId[] = [1, 2, 3, 4, 5];

export interface CameraState {
  pos: V3; target: V3;
  /** radians, for tiny handheld/drone roll */
  roll?: number;
  /** real lens in mm on a 36 x 15.07 mm (2.39:1) gate */
  focal: number;
  /** f-number; aperture diameter = focal/fstop (mm). Large-format feel allowed: say so in the shot. */
  fstop: number;
  /** metres, distance to the plane in focus along the view axis */
  focus: number;
  near: number; far: number;
}
export interface ShotDef {
  id: ShotId; name: string; start: number; end: number;
  /** world height of the one planar mirror for this shot (street film or canal). null = none */
  reflectY: number | null;
  /** region the sky-dome shadow map covers; may move with time */
  shadowCenter: V3; shadowRadius: number;
  /** pure function of film time in seconds */
  camera(t: number): CameraState;
}

/** Point/spot/sphere light. Units: `power` is radiant intensity: irradiance on a facing surface at d metres = color*power/d². */
export interface CityLight {
  pos: V3; color: RGB; power: number;
  /** emitter radius in metres: area-light jitter, and clamps the 1/d² singularity */
  radius: number;
  dir?: V3; cosInner?: number; cosOuter?: number;
  shots: ShotId[];
  /** key lights are evaluated in EVERY pass; the others are partitioned across passes */
  key?: boolean;
  /** key lights only: gets a jittered shadow map every pass (keep to 1-3 per shot) */
  shadow?: boolean;
  /** metres; light is ignored beyond this. default: where irradiance < 0.002 */
  range?: number;
  /** multiplier on its glow in fog. default 1 */
  fog?: number;
  /** flicker seed shared with its emissive mesh. 0/undefined = steady */
  flicker?: number;
  /** moving/animated lights: mutate pos/power as a pure function of film time */
  update?(self: CityLight, t: number): void;
  /** diffuse-only bounce fill (no highlight, wrapped cosine). Fills do not glow in fog */
  fill?: boolean;
  /** multiplier on its mirror-like highlight, default 1. 0 = never seen reflected: for lights that only tint the air and still glow in fog */
  spec?: number;
  name?: string;
}

export interface AddOpts {
  shots?: ShotId[];
  /** default true */ cast?: boolean;
  /** drawn in the planar reflection. default true */ reflect?: boolean;
  name?: string;
}
/** forward objects are blended after lighting: rain, steam sprites, hologram points, glows */
export type RenderKind = 'opaque' | 'forward';

export interface CityContext {
  root: THREE.Group;
  lights: { add(l: CityLight): CityLight; all: CityLight[] };
  materials: MaterialLib;
  /** static or animated opaque object using a G-buffer material */
  add(obj: THREE.Object3D, o?: AddOpts): void;
  /** forward additive/alpha object; its material must follow the forward contract */
  addForward(obj: THREE.Object3D, o?: AddOpts): void;
  /** pure function of film time; called before every PASS. Only called while one of `shots` is on screen. */
  onUpdate(fn: (t: number, shot: ShotId) => void, shots?: ShotId[]): void;
  /** the shots actually being built this session: skip work for the others */
  shots: ShotId[];
  /** call regularly in long loops so the page never freezes */
  yield(label?: string): Promise<void>;
}
export interface CityModule { name: string; build(ctx: CityContext): Promise<void> }

/** material classes = GeoBuilder buckets */
export type MatClass = 'surface' | 'facade' | 'window' | 'sign' | 'tube' | 'foliage' | 'cloth' | 'street' | 'water';
export type MaterialLib = Record<MatClass, THREE.Material> & {
  /** shared uniforms every G-buffer material uses: uTime etc. */
  uniforms: Record<string, THREE.IUniform>;
};

// ---------- renderer and look contracts ----------
export interface PostParams {
  exposure: number;            // linear multiplier before tone mapping
  bloom: number; halation: number; // energy fractions 0..~0.2
  distortion: number; aberration: number; vignette: number; grain: number;
}
/** Agent 6 implements this (src/lighting/index.ts: export function createLook(): Look). Agent 1 consumes it. */
export interface Look {
  /** GLSL defining:  vec3 skyRadiance(vec3 dir);            background and dome light, dir = unit view/sample direction
   *                  float fogSigma(vec3 p);                 extinction per metre at world p (uses uLookTime for drift)
   *                  vec3 fogAmbient(vec3 p, vec3 viewDir);  unshadowed in-scattered radiance (city glow below, moonlight above)
   *                  float fogPhase(float cosTheta);         phase function for key lights and moon */
  glsl: string;
  uniforms: Record<string, THREE.IUniform>;
  apply(shot: ShotId, t: number): void;
  moon(shot: ShotId): { dir: V3; irradiance: RGB; angularRadius: number };
  /** strength of the sky dome as a diffuse light (its occlusion is true AO) */
  dome(shot: ShotId): number;
  post(shot: ShotId, t: number): PostParams;
  /** GLSL defining vec3 grade(vec3 c, vec2 uv): exposed scene-linear in, display-linear 0..1 out (tone map + palette grade) */
  gradeGlsl: string;
}
export type DebugView = 'beauty' | 'raw' | 'albedo' | 'normal' | 'rough' | 'emissive' | 'depth' | 'light' | 'sky' | 'fog' | 'reflect';
export interface RenderOpts {
  shot: ShotId; t: number; w: number; h: number; passes: number;
  /** [x, y, w, h] in full-frame pixels, y down: renders only that window of the w x h frame at full resolution */
  crop?: [number, number, number, number];
  /** overrides the shot camera */
  cam?: CameraState; view?: DebugView;
  onPass?(i: number, n: number): void; signal?: AbortSignal;
}
/** Agent 1 implements this (src/renderer/index.ts: export async function createRenderer(gl, look): Promise<FilmRendererAPI>). */
export interface FilmRendererAPI {
  /** progressive use (STILL mode): begin, then step() until done, present() whenever a picture is wanted */
  begin(city: unknown, o: RenderOpts): Promise<void>;
  step(): Promise<{ done: boolean; pass: number; total: number }>;
  present(): void;
  /** begin + all steps + present */
  renderFrame(city: unknown, o: RenderOpts): Promise<void>;
  dispose(): void;
}
