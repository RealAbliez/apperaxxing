/** Atmosphere module: sun, ambient, shadows, sky, fog, post-processing and the blend between worlds. */
import { Box3, Vector3, Vector4, type DataTexture, type ShaderMaterial, type Texture } from 'three';
import type { Ctx, KingdomModule } from '../../core/types';
import { hex, type SharedUniforms } from '../../core/uniforms';
import { loadAir, plainAir } from './air';
import { CloudSea, loadClouds, type CloudAssets } from './clouds';
import { CourtBeams } from './courtbeams';
import { COURT_RANGE, LANE, courtLight } from './courtlight';
import { createDome, loadSky } from './dome';
import { ATMO2 } from './glsl';
import { buildLightVolume, emptyVolume, loadBake, missingLights, type LightBake } from './lightvolume';
import { EXPOSURE, LOOK } from './look';
import { FramePipeline } from './post';
import { KeyShadows } from './shadows';
import { Sunbeams } from './shafts';
import { createSky } from './sky';

/** A colour as it shall look on the screen, not converted to linear light. */
const paint = (h: string): Vector3 => new Vector3(parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)).divideScalar(255);

/** Uniforms this module adds to the shared set. Declared in glsl.ts, so every material has them. */
function ownUniforms(layout: Ctx['layout']) {
  const { cloudHole, cloudTop } = layout.levels;
  return {
    uAirMap: { value: plainAir() as DataTexture },
    uGap: { value: new Vector4(cloudHole.center[0], cloudHole.center[1], cloudHole.radius, cloudTop) },
    uCloudFog: { value: 0 },
    uFogLoCorner: { value: hex('#2E2549', 0.55) },
    uFogGold: { value: hex('#FBD8A0', 1.0) },
    /** Depth of everything opaque, copied before the first transparent object is drawn. */
    uSceneDepth: { value: null as Texture | null },
    uBakeVol: { value: emptyVolume() }, uBakeDir: { value: emptyVolume() }, uBakeMin: { value: new Vector3() }, uBakeSize: { value: new Vector3(1, 1, 1) }, uBakeOn: { value: 0 },
    uCourtVol: { value: emptyVolume() }, uCourtMin: { value: new Vector4() }, uCourtSize: { value: new Vector3(1, 1, 1) }, uLaneLine: { value: new Vector4(0, 0, 1, 0) }, uLaneHalf: { value: LANE.half },
    uCloudCol: { value: ['#FBDBA8', '#E8B596', '#A894B6', '#6C7DA0'].map(paint) },
    uCloudSun: { value: new Vector3() },
    uPaintGain: { value: 1 },
  };
}
export type AtmosphereUniforms = SharedUniforms & ReturnType<typeof ownUniforms>;

export class Atmosphere implements KingdomModule {
  readonly name = 'atmosphere' as const;
  readonly shadows: KeyShadows;
  readonly pipeline: FramePipeline;
  private readonly own: ReturnType<typeof ownUniforms>;
  private readonly keyLow = new Vector3(-0.32, 0.86, 0.40).normalize();
  private readonly edge = new Vector3(); private readonly gapDir = new Vector3(-0.70, 0.70, 0.10).normalize();
  private readonly sunCol = hex('#FFE2BC', 2.35);
  private readonly lowCol = hex('#8FC7C4', 0.62);
  private sky: Awaited<ReturnType<typeof loadSky>> | null = null;
  private cloudTex: CloudAssets | null = null;
  private clouds: CloudSea | null = null;
  private bake: LightBake | null = null;
  private beams: Sunbeams | null = null;
  private yard: CourtBeams | null = null;

  constructor(ctx: Pick<Ctx, 'renderer' | 'U' | 'layout' | 'quality'>) {
    this.own = ownUniforms(ctx.layout);
    Object.assign(ctx.U, this.own);
    this.shadows = new KeyShadows(ctx.renderer, ctx.U);
    this.pipeline = new FramePipeline(ctx.renderer, ctx.U);
    ctx.U.uSunDir.value.fromArray(ctx.layout.sun.toSun).normalize();
    ctx.layout.shafts.slice(0, 4).forEach((s, i) => {
      ctx.U.uShaftTop.value[i].set(...s.top, s.r0);
      ctx.U.uShaftBottom.value[i].set(...s.bottom, s.r1);
    });
    this.shadows.setSize(ctx.quality.shadowMapSize, ctx.quality.shadowCascades);
    const s = ctx.U.uSunDir.value, flat = Math.hypot(s.x, s.z), el = 26 * Math.PI / 180;
    this.own.uCloudSun.value.set(s.x / flat * Math.cos(el), Math.sin(el), s.z / flat * Math.cos(el));
    if (ATMO2) { this.applyLook(ctx.U); this.shadows.setLane(LANE.middle, LANE.half, LANE.east, LANE.lowest); }
  }

  private applyLook(U: SharedUniforms): void {
    const { up, low } = LOOK;
    this.sunCol.copy(up.key); this.lowCol.copy(low.key); this.keyLow.copy(low.keyDir);
    U.uSunColor.value.copy(up.key);
    U.uUpSky.value.copy(up.sky); U.uUpSide.value.copy(up.side); U.uUpBounce.value.copy(up.bounce); U.uUpShade.value.copy(up.shade);
    U.uLoSky.value.copy(low.sky); U.uLoSide.value.copy(low.side); U.uLoBounce.value.copy(low.bounce); U.uLoShade.value.copy(low.shade);
    U.uFogUpDensity.value = up.fogDensity; U.uShaftColor.value.copy(low.shaft);
  }

  async load(ctx: Ctx): Promise<void> {
    // materials made before this module existed share the old uniform list: hand them the new entries too
    for (const m of [ctx.materials.surface, ctx.materials.cloth, ctx.materials.get('glow') as ShaderMaterial]) Object.assign(m.uniforms, this.own);
    if (!ATMO2) return;
    const [air, sky, clouds, bake] = await Promise.all([loadAir(ctx), loadSky(ctx), loadClouds(ctx), loadBake(ctx)]);
    this.bake = bake;
    this.own.uAirMap.value = air; this.sky = sky; this.cloudTex = clouds;
  }

  init(ctx: Ctx): void {
    if (this.sky && this.cloudTex) {
      this.clouds = new CloudSea(ctx, this.cloudTex, this.pipeline.copyDepth);
      this.beams = new Sunbeams(ctx); this.yard = new CourtBeams(ctx);
      ctx.scene.add(createDome(ctx, this.sky), this.clouds.group, this.beams.group, this.yard.mesh);
    } else ctx.scene.add(createSky(ctx));
  }

  ready(ctx: Ctx): void {
    if (ATMO2) {
      const u = this.own, s = ctx.U.uSunDir.value, f = Math.hypot(s.x, s.z), c = courtLight(ctx, ctx.lights.baked);
      u.uCourtVol.value = c.map; u.uCourtMin.value.set(c.min.x, c.min.y, c.min.z, COURT_RANGE); u.uCourtSize.value.copy(c.size);
      u.uLaneLine.value.set(LANE.middle * Math.abs(s.z) / f, LANE.middle * Math.abs(s.x) / f, s.x / f, s.z / f);
    }
    const [cx, cz] = ctx.layout.undercity.basin.center, rest = this.bake && missingLights(this.bake, ctx.lights.baked), o = this.own;
    if (this.bake && rest) { o.uBakeVol.value = this.bake.colour; o.uBakeDir.value = this.bake.dir; o.uBakeMin.value.fromArray(this.bake.min); o.uBakeSize.value.fromArray(this.bake.size); o.uBakeOn.value = 1; }
    buildLightVolume(ctx.U, rest ?? ctx.lights.baked, new Box3(new Vector3(cx - 128, -4, cz - 128), new Vector3(cx + 128, 52, cz + 112)), 1.25);
  }

  setQuality(ctx: Ctx): void { this.shadows.setSize(ctx.quality.shadowMapSize, ctx.quality.shadowCascades); this.clouds?.setQuality(ctx); this.beams?.setQuality(ctx); }

  update(ctx: Ctx, dt: number, t: number): void {
    const { blendHigh, blendLow } = ctx.layout.levels;
    const y = ctx.camera.position.y;
    const target = 1 - Math.min(1, Math.max(0, (y - blendLow) / (blendHigh - blendLow)));
    const smooth = target * target * (3 - 2 * target);
    ctx.worldMix = ctx.shotMode ? smooth : ctx.worldMix + (smooth - ctx.worldMix) * (1 - Math.exp(-dt * 2.5));
    const m = ctx.worldMix, U = ctx.U;
    U.uWorldMix.value = m;
    // the key light fades out in the cloud layer, changes direction while nobody can see it, and fades back in
    const lower = m > 0.5;
    const fade = Math.min(1, Math.abs(m - 0.5) * 2.6);
    U.uKeyDir.value.copy(lower ? this.keyLow : U.uSunDir.value);
    U.uKeyColor.value.copy(lower ? this.lowCol : this.sunCol).multiplyScalar(fade);
    U.uSunColor.value.copy(this.sunCol);
    const g = this.pipeline.grade;
    if (this.clouds) {
      // falling through the cloud layer: light mist in the opening, blind white inside the cloud itself
      const c = ctx.camera.position, f = this.clouds.field, d = (y - (f.top - 10)) / 27, inside = Math.min(1, Math.max(0, (f.inland(c.x, c.z) + 12) / 30));
      this.own.uCloudFog.value = Math.exp(-d * d) * (0.0085 + 0.055 * inside);
    }
    this.clouds?.update(ctx.camera, t); this.beams?.update(ctx.camera.position); this.yard?.update(ctx.camera.position);
    if (ATMO2) {
      this.own.uPaintGain.value = 1 / (EXPOSURE.up + (EXPOSURE.low - EXPOSURE.up) * m);
      g.uExposure.value = EXPOSURE.up + (EXPOSURE.low - EXPOSURE.up) * m;
      g.uSaturation.value = 1.04 + 0.04 * m; g.uContrast.value = 1.42 - 0.36 * m; g.uLift.value.set(0.004, 0.005, 0.009);
      g.uBloom.value = 0.05 + 0.10 * m; g.uVignette.value = 0.10 + 0.16 * m;
    } else {
      g.uExposure.value = 0.92 + (1.7 - 0.92) * m;
      g.uSaturation.value = 1.1 + 0.06 * m;
      g.uBloom.value = 0.12 + 0.16 * m;
      g.uVignette.value = 0.24 + 0.14 * m;
    }
    { const e = ctx.camera.matrixWorld.elements; g.uCorner.value.w = 0.75 * (1 - m) * Math.min(1, Math.max(0, (e[9] - 0.55) / 0.3)); }   // looking down into the Lees the corners sink into violet
    {   // edge light: the low sun above, the pale gap in the clouds below. Strongest when we look against it
      const v = this.edge.copy(m < 0.5 ? U.uSunDir.value : this.gapDir).transformDirection(ctx.camera.matrixWorldInverse), l = Math.hypot(v.x, v.y) || 1, R = this.pipeline.rim, k = Math.min(1, Math.abs(m - 0.5) * 3);
      R.uRim.value.x = v.x / l; R.uRim.value.y = v.y / l;
      if (m < 0.5) { const s = Math.min(1, Math.max(0, (0.12 - v.z) / 0.35)); R.uRim.value.w = k * (0.06 + 0.44 * s); R.uRimCol.value.set(0.62, 0.40, 0.19); } else { R.uRim.value.x *= 0.3; R.uRim.value.y = Math.sqrt(1 - R.uRim.value.x ** 2); R.uRim.value.w = k * 0.42; R.uRimCol.value.set(0.075, 0.125, 0.135); }   // below only top edges catch the pale sky: ridges, chimneys, the brow of the stone head
    }
    g.uAoTint.value.copy(hex('#5A4A78')).lerp(hex('#142A38'), m);
  }
}
