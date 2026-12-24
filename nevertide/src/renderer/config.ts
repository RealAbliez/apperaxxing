import type { ShotId } from '../core/types';
/** Everything that trades time for quality. Defaults suit both a software rasteriser and a real GPU; `gpu` raises them when a hardware renderer is found. */
export interface RendererConfig {
  /** dome shadow map edge in texels; 0 = no dome occlusion */ domeMap: number;
  /** moon shadow map edge in texels; 0 = moon unshadowed */ moonMap: number;
  /** edge of the square atlas shared by the key and guest lights */ atlas: number;
  /** tile edge of a cone light, and of each of the six faces of an omni light */ spotTile: number; faceTile: number;
  /** key lights that get a shadow map each pass; more are evaluated unshadowed */ maxShadowKeys: number;
  /** non-key lights that get a rolling shadow map in each pass */ guests: number;
  /** casters farther than this many metres from a key / guest light are ignored (cost control) */ keyShadowRange: number; guestShadowRange: number;
  /** unshadowed partitioned lights evaluated per pass */ lightsPerPass: number;
  /** planar mirror: resolution relative to the frame, and extra picture beyond the frame edge (fraction of the half-height) */ mirrorScale: number; mirrorMargin: number;
  /** filter taps per shadowed light once a blocker is found */ shadowTaps: number;
  /** screen-space march toward the dome sample (contact occlusion), 0 = off */ contactSteps: number;
  /** screen-space march toward the first shadowed key light, 0 = off */ keyContactSteps: number;
  /** screen-space reflection march for glossy surfaces off the mirror plane, 0 = environment only */ ssrSteps: number;
  /** fog march steps; key lights in fog use this many shadowed equiangular samples each */ fogSteps: number; fogKeySamples: number;
  /** residual lens blur taps per pass (fills the gaps between lens samples), 0 = off */ dofTaps: number;
  /** lay down depth first, so that hidden pixels never run a surface shader */ prepass: boolean;
  /** the mirror, the moon's and the lamps' shadow maps of the first pass serve every pass (playback only) */ reuse: boolean;
  /** a new picture for the planar mirror every so many passes; 1 = every pass */ mirrorEvery: number;
  /** share every lamp out over the passes even when there are fewer than 16 of them (otherwise: only the strongest lamps, the same ones in every pass, for steady playback) */ allLights: boolean;
  /** films with few passes: the dither of fog and reflections moves from frame to frame instead of staying put on the screen */ moveNoise: boolean;
  /** environment cube edge in texels */ envSize: number;
  /** largest radiance one reflected sample may carry (no fireflies). See shaders.ts */ clampRefl: number;
  /** milliseconds a full-screen draw may take before it is split into tiles */ tileBudgetMs: number;
  /** print ms per stage per pass */ profile: boolean;
}
export const DEFAULTS: RendererConfig = {
  domeMap: 2048, moonMap: 2048, atlas: 4096, spotTile: 1024, faceTile: 512, maxShadowKeys: 4, guests: 2, keyShadowRange: 90, guestShadowRange: 28, lightsPerPass: 56,
  mirrorScale: 0.75, mirrorMargin: 0.35, shadowTaps: 4, contactSteps: 8, keyContactSteps: 6, ssrSteps: 12, fogSteps: 8, fogKeySamples: 2, dofTaps: 10, prepass: true, reuse: false, mirrorEvery: 1, allLights: false, moveNoise: false, envSize: 192, clampRefl: 24, tileBudgetMs: 60, profile: false,
};
export const GPU: Partial<RendererConfig> = { domeMap: 4096, moonMap: 4096, guests: 4, lightsPerPass: 96, mirrorScale: 1, shadowTaps: 6, contactSteps: 12, keyContactSteps: 8, ssrSteps: 24, fogSteps: 14, fogKeySamples: 3, dofTaps: 16, envSize: 256 };
/** live playback: a handful of passes, stable rather than exact */
export const PREVIEW: Partial<RendererConfig> = { domeMap: 1024, moonMap: 1024, atlas: 2048, spotTile: 512, faceTile: 256, maxShadowKeys: 2, guests: 0, lightsPerPass: 24, mirrorScale: 0.5, shadowTaps: 2, contactSteps: 5, keyContactSteps: 0, ssrSteps: 8, fogSteps: 5, fogKeySamples: 1, dofTaps: 8, reuse: true };
/** the whole film on a machine without a graphics card: about 10 passes a frame. Every lamp must still get its turn, or the haze loses its colour */
export const FILM_CPU: Partial<RendererConfig> = { allLights: true, moveNoise: true, lightsPerPass: 96, guests: 5, mirrorEvery: 2, fogSteps: 5, fogKeySamples: 1 };
/** per shot */
export const SHOT_CONFIG: Partial<Record<ShotId, Partial<RendererConfig>>> = {
  4: { keyShadowRange: 400, guestShadowRange: 80 },
  5: { keyShadowRange: 600, guestShadowRange: 120, dofTaps: 0, guests: 0 /* from kilometres away nobody sees a street lamp's shadow; spend the passes on smooth light instead */ },
};
