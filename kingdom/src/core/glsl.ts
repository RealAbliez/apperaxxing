/**
 * Shared GLSL. Everything here is prefixed `k` so agents can add their own helpers without clashes.
 * Include order in every material: K_UNIFORMS, K_COMMON, K_ATMOSPHERE, K_PAINT, K_WIND (vertex).
 */
import { MAX_CASCADES, MAX_POINT_LIGHTS, MAX_SHAFTS } from './uniforms';

export const K_UNIFORMS = /* glsl */ `
uniform float uTime;
uniform float uWorldMix;
uniform vec2 uResolution;
uniform vec3 uKeyDir;
uniform vec3 uKeyColor;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uUpSky, uUpSide, uUpBounce, uUpShade;
uniform vec3 uLoSky, uLoSide, uLoBounce, uLoShade;
uniform mat4 uShadowMat[${MAX_CASCADES}];
uniform vec4 uShadowInfo[${MAX_CASCADES}];
uniform float uShadowTexel;
uniform vec4 uShaftTop[${MAX_SHAFTS}];
uniform vec4 uShaftBottom[${MAX_SHAFTS}];
uniform vec3 uShaftColor;
uniform vec4 uPointPos[${MAX_POINT_LIGHTS}];
uniform vec3 uPointColor[${MAX_POINT_LIGHTS}];
uniform vec3 uLightVolMin;
uniform vec3 uLightVolSize;
uniform float uLightVolScale;
uniform float uFogUpDensity, uFogLoDensity, uFogLoTop, uFogLoSoft;
uniform vec3 uFogUpCool, uFogUpWarm, uFogLoNear, uFogLoFar;
uniform vec4 uWind;
uniform vec4 uLayerInfo[32];
`;

export const K_COMMON = /* glsl */ `
#define kSat(x) clamp(x, 0.0, 1.0)
const float K_PI = 3.14159265359;
float kLuma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
float kHash11(float p) { p = fract(p * 0.1031); p *= p + 33.33; p *= p + p; return fract(p); }
float kHash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec2 kHash22(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy); }
float kHash13(vec3 p3) { p3 = fract(p3 * 0.1031); p3 += dot(p3, p3.zyx + 31.32); return fract((p3.x + p3.y) * p3.z); }
float kNoise2(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(kHash12(i), kHash12(i + vec2(1, 0)), f.x), mix(kHash12(i + vec2(0, 1)), kHash12(i + vec2(1, 1)), f.x), f.y);
}
float kNoise3(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(kHash13(i), kHash13(i + vec3(1,0,0)), f.x), mix(kHash13(i + vec3(0,1,0)), kHash13(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(kHash13(i + vec3(0,0,1)), kHash13(i + vec3(1,0,1)), f.x), mix(kHash13(i + vec3(0,1,1)), kHash13(i + vec3(1,1,1)), f.x), f.y), f.z);
}
/** 0 above the clouds, 1 in the undercity. By world height, so both worlds are lit correctly in one frame. */
float kLow(float y) { return 1.0 - smoothstep(105.0, 215.0, y); }
`;

/** Wind for everything that sways: foliage, banners, laundry, ropes. Call in the vertex shader. */
export const K_WIND = /* glsl */ `
/** Returns a world-space offset. weight: 0 at the fixed end, 1 at the free end. flutter: 0 for branches, 1 for leaves and cloth. */
vec3 kWind(vec3 wp, float weight, float flutter, float phase) {
  float t = uTime;
  vec2 dir = uWind.xy;
  float calm = mix(1.0, 0.35, kLow(wp.y));            // sheltered air below
  float travel = dot(wp.xz, dir) * 0.055;
  float gust = 0.55 + 0.45 * sin(t * 0.43 * uWind.w - travel + phase * 1.7) * sin(t * 0.19 * uWind.w + travel * 0.37 + phase);
  float sway = sin(t * (0.9 + 0.35 * fract(phase * 3.7)) * uWind.w - travel * 1.8 + phase * 6.2831);
  float flick = sin(t * (3.6 + 1.9 * fract(phase * 7.3)) + dot(wp, vec3(1.3, 0.7, 1.1)) + phase * 17.0);
  float amp = uWind.z * calm * weight * weight;
  vec3 o = vec3(dir.x, 0.0, dir.y) * (gust * 0.62 + sway * 0.24) * amp;
  o += vec3(-dir.y, 0.35, dir.x) * flick * 0.09 * flutter * amp * (0.4 + gust);
  o.y -= dot(o.xz, o.xz) * 0.22;                       // bend, do not stretch
  return o;
}
`;
