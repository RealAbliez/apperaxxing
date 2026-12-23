/** Atmosphere module: sun, ambient, shadows, sky, fog, post-processing and the blend between worlds. */
import { Box3, Vector3 } from 'three';
import type { Ctx, KingdomModule } from '../../core/types';
import { hex } from '../../core/uniforms';
import { buildLightVolume } from './lightvolume';
import { FramePipeline } from './post';
import { KeyShadows } from './shadows';
import { createSky } from './sky';

export class Atmosphere implements KingdomModule {
  readonly name = 'atmosphere' as const;
  readonly shadows: KeyShadows;
  readonly pipeline: FramePipeline;
  private readonly keyLow = new Vector3(-0.32, 0.86, 0.40).normalize();
  private readonly sunCol = hex('#FFE2BC', 2.35);
  private readonly lowCol = hex('#8FC7C4', 0.62);

  constructor(ctx: Pick<Ctx, 'renderer' | 'U' | 'layout' | 'quality'>) {
    this.shadows = new KeyShadows(ctx.renderer, ctx.U);
    this.pipeline = new FramePipeline(ctx.renderer, ctx.U);
    ctx.U.uSunDir.value.fromArray(ctx.layout.sun.toSun).normalize();
    ctx.layout.shafts.slice(0, 4).forEach((s, i) => {
      ctx.U.uShaftTop.value[i].set(...s.top, s.r0);
      ctx.U.uShaftBottom.value[i].set(...s.bottom, s.r1);
    });
    this.shadows.setSize(ctx.quality.shadowMapSize, ctx.quality.shadowCascades);
  }

  init(ctx: Ctx): void { ctx.scene.add(createSky(ctx)); }

  ready(ctx: Ctx): void {
    const [cx, cz] = ctx.layout.undercity.basin.center;
    buildLightVolume(ctx.U, ctx.lights.baked, new Box3(new Vector3(cx - 128, -4, cz - 128), new Vector3(cx + 128, 52, cz + 112)), 1.25);
  }

  setQuality(ctx: Ctx): void { this.shadows.setSize(ctx.quality.shadowMapSize, ctx.quality.shadowCascades); }

  update(ctx: Ctx, dt: number): void {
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
    g.uExposure.value = 0.92 + (1.7 - 0.92) * m;
    g.uSaturation.value = 1.1 + 0.06 * m;
    g.uBloom.value = 0.12 + 0.16 * m;
    g.uVignette.value = 0.24 + 0.14 * m;
    g.uAoTint.value.copy(hex('#5A4A78')).lerp(hex('#142A38'), m);
  }
}
