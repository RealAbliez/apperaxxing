import { Color, Matrix4, Vector2, Vector3, Vector4, type Data3DTexture, type Texture } from 'three';

/** sRGB hex to linear working colour, optionally scaled to an intensity. */
export function hex(value: number | string, intensity = 1): Color {
  return new Color(value).multiplyScalar(intensity);
}

export const MAX_CASCADES = 3;
export const MAX_SHAFTS = 4;
export const MAX_POINT_LIGHTS = 6;

const v4s = (n: number) => Array.from({ length: n }, () => new Vector4());

/**
 * One set of uniform objects shared *by reference* by every material in the project.
 * Setting U.uTime.value once updates every shader. Never clone these.
 */
export function createSharedUniforms() {
  return {
    uTime: { value: 0 },
    /** 0 = camera in the upper world, 1 = camera in the undercity. */
    uWorldMix: { value: 0 },
    uResolution: { value: new Vector2(1, 1) },

    // ---- key light: golden sun above, cool gap-light below. Direction points from the surface TO the light.
    uKeyDir: { value: new Vector3(-0.9, 0.3, 0.3).normalize() },
    uKeyColor: { value: hex('#FFE2BC', 2.35) },
    /** The sun itself, always the golden one, also while the camera is below. */
    uSunDir: { value: new Vector3(-0.9, 0.3, 0.3).normalize() },
    uSunColor: { value: hex('#FFE2BC', 2.35) },

    // ---- ambient, evaluated per fragment by height: upper set above the clouds, lower set below
    uUpSky: { value: hex('#9CC4CC', 0.62) },
    uUpSide: { value: hex('#A79CC4', 0.44) },
    uUpBounce: { value: hex('#D9B98C', 0.36) },
    uUpShade: { value: hex('#6D6C9A') },
    uLoSky: { value: hex('#5E9EA0', 0.50) },
    uLoSide: { value: hex('#35607A', 0.42) },
    uLoBounce: { value: hex('#5A3F78', 0.36) },
    uLoShade: { value: hex('#1D3A48') },

    // ---- cascaded key shadows (hardware compare depth textures)
    uShadowMap: { value: [null, null, null] as (Texture | null)[] },
    uShadowMat: { value: [new Matrix4(), new Matrix4(), new Matrix4()] },
    /** x: far view distance of the cascade, y: world size of one texel, z: depth bias, w: 1 if active */
    uShadowInfo: { value: v4s(MAX_CASCADES) },
    uShadowTexel: { value: 1 / 2048 },

    // ---- sun shafts reaching the undercity: top.xyz + radius at top, bottom.xyz + radius at bottom
    uShaftTop: { value: v4s(MAX_SHAFTS) },
    uShaftBottom: { value: v4s(MAX_SHAFTS) },
    uShaftColor: { value: hex('#FFE1A6', 5) },

    // ---- a few real-time lights (position.xyz + radius, linear rgb)
    uPointPos: { value: v4s(MAX_POINT_LIGHTS) },
    uPointColor: { value: Array.from({ length: MAX_POINT_LIGHTS }, () => new Vector3()) },

    // ---- baked light volume for the undercity (L0 colour + sky visibility, L1 direction)
    uLightVol: { value: null as Data3DTexture | null },
    uLightVolDir: { value: null as Data3DTexture | null },
    uLightVolMin: { value: new Vector3() },
    uLightVolSize: { value: new Vector3(1, 1, 1) },
    /** Range of the encoded L0 colour. 0 disables the volume. */
    uLightVolScale: { value: 0 },

    // ---- fog. Upper: thin golden air. Lower: a thick haze layer that ends at uFogLowTop.
    uFogUpDensity: { value: 0.00042 },
    uFogUpCool: { value: hex('#B9CFCB', 0.95) },
    uFogUpWarm: { value: hex('#FFDCA4', 1.35) },
    uFogLoDensity: { value: 0.0052 },
    uFogLoTop: { value: 165 },
    uFogLoSoft: { value: 16 },
    uFogLoNear: { value: hex('#17383E', 0.55) },
    uFogLoFar: { value: hex('#2C5A5C', 0.75) },

    // ---- wind: xy = direction on the ground (x, z), z = strength 0..1, w = gust speed
    uWind: { value: new Vector4(0.86, 0.5, 0.55, 1) },

    // ---- painted textures
    uPaintAlbedo: { value: null as Texture | null },
    uPaintData: { value: null as Texture | null },
    /** Tileable brush map. R: light-edge threshold, G: value variation, BA: dab normal tilt. */
    uBrush: { value: null as Texture | null },
    /** Per layer: x tiles per metre, y gloss 0..1, z metal 0..1, w dab-normal strength */
    uLayerInfo: { value: v4s(32) },
  };
}

export type SharedUniforms = ReturnType<typeof createSharedUniforms>;
