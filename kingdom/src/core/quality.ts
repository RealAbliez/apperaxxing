export type QualityLevel = 'low' | 'medium' | 'high';

export interface QualitySettings {
  level: QualityLevel;
  /** Hard cap on device pixel ratio. */
  maxPixelRatio: number;
  msaa: 0 | 2 | 4;
  shadowMapSize: number;
  shadowCascades: 1 | 2 | 3;
  ambientOcclusion: boolean;
  /** Ray-march steps for haze and light shafts. 0 switches to cheap mesh shafts only. */
  volumetricSteps: number;
  bloom: boolean;
  /** Multiplier on grass, ivy, leaves and particles. */
  foliageDensity: number;
  /** Multiplier on level-of-detail switch distances. */
  lodScale: number;
  realtimeLights: number;
  anisotropy: number;
}

export const QUALITY: Record<QualityLevel, QualitySettings> = {
  low: {
    level: 'low', maxPixelRatio: 1, msaa: 0, shadowMapSize: 1024, shadowCascades: 2, ambientOcclusion: false,
    volumetricSteps: 0, bloom: true, foliageDensity: 0.4, lodScale: 0.6, realtimeLights: 2, anisotropy: 2,
  },
  medium: {
    level: 'medium', maxPixelRatio: 1.25, msaa: 2, shadowMapSize: 1536, shadowCascades: 3, ambientOcclusion: true,
    volumetricSteps: 14, bloom: true, foliageDensity: 0.7, lodScale: 0.85, realtimeLights: 4, anisotropy: 4,
  },
  high: {
    level: 'high', maxPixelRatio: 1.5, msaa: 4, shadowMapSize: 2048, shadowCascades: 3, ambientOcclusion: true,
    volumetricSteps: 24, bloom: true, foliageDensity: 1, lodScale: 1, realtimeLights: 6, anisotropy: 8,
  },
};

export function parseQuality(value: string | null | undefined, fallback: QualityLevel = 'high'): QualityLevel {
  return value === 'low' || value === 'medium' || value === 'high' ? value : fallback;
}
