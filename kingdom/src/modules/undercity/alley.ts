/** Tallow Row, the sample alley, with everything in it. */
import { Color, Vector4, type ShaderMaterial } from 'three';
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the undercity anchor (0, 0, 0). */
const MODELS: string[] = ['ground', 'south', 'face', 'stall', 'life_s', 'mid', 'upper', 'arch', 'shop', 'life_n', 'north'].map((n) => `undercity/alley_${n}.glb`);
const MAX_LAMPS = 24;

export class Alley {
  private water?: ShaderMaterial;
  private readonly lamps = { value: Array.from({ length: MAX_LAMPS }, () => new Vector4()) };
  private readonly colors = { value: Array.from({ length: MAX_LAMPS }, () => new Color(0, 0, 0)) };

  update?(ctx: Ctx, dt: number, t: number): void;

  async load(ctx: Ctx): Promise<void> {
    this.water = puddle(ctx, this.lamps, this.colors); ctx.assets.provide('puddle', this.water);
    await Promise.all(MODELS.map((m) => ctx.assets.model(m)));
  }

  async init(ctx: Ctx): Promise<void> {
    for (const m of MODELS) await ctx.place(m, 'lees');
    // the puddles mirror the lamps of this alley as long soft strokes
    let i = 0;
    for (const s of ctx.sockets) {
      if (i >= MAX_LAMPS || s.kind !== 'light' || !s.source.includes('alley_')) continue;
      const tone = LAMP[s.detail.split('_')[0]] ?? LAMP.amber, k = Number(s.extras.intensity ?? 1);
      this.lamps.value[i].set(s.position.x, s.position.y, s.position.z, s.detail.startsWith('window') || k > 1.1 ? 1.1 : 0.32);
      this.colors.value[i].set(tone).multiplyScalar(0.40 + 0.55 * k); i++;
    }
  }
}

const LAMP: Record<string, string> = { amber: '#FF9A40', window: '#FFA048', green: '#5CEB86', magenta: '#F0509F', violet: '#8A5CF0', fire: '#FF8A38' };

/** Standing water: a dark mirror. Sky haze by reflection angle, every lamp as a vertical stroke, a ragged painted edge. */
function puddle(ctx: Ctx, uLamp: { value: Vector4[] }, uLampColor: { value: Color[] }): ShaderMaterial {
  return ctx.materials.createShader({
    name: 'puddle', uniforms: { uLamp, uLampColor },
    vertex: /* glsl */ `
      in vec4 aPaint; out vec3 vWP; out vec4 vPaint;
      void main() { vec4 wp = modelMatrix * vec4(position, 1.0); vWP = wp.xyz; vPaint = aPaint; gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragment: /* glsl */ `
      in vec3 vWP; in vec4 vPaint; layout(location = 0) out vec4 outColor;
      uniform vec4 uLamp[${MAX_LAMPS}]; uniform vec3 uLampColor[${MAX_LAMPS}];
      void main() {
        float dist = distance(cameraPosition, vWP); vec4 brush = kBrush(vWP.xz, dist);
        float edge = vPaint.a + (kNoise2(vWP.xz * 2.6) - 0.5) * 0.55 + (brush.r - 0.5) * 0.16;
        if (edge > 0.80) discard;
        vec3 V = normalize(cameraPosition - vWP); float flow = step(0.5, vPaint.b);
        vec2 rp = vWP.xz * 1.7 + vec2(0.0, uTime * mix(0.05, 0.9, flow));
        vec2 rip = vec2(kNoise2(rp * 2.0), kNoise2(rp * 2.0 + 7.3)) - 0.5;
        vec3 N = normalize(vec3(rip.x * mix(0.022, 0.10, flow), 1.0, rip.y * mix(0.022, 0.10, flow)) + vec3(brush.b - 0.5, 0.0, brush.a - 0.5) * 0.030);
        vec3 R = reflect(-V, N); float fr = 0.16 + 0.84 * pow(1.0 - kSat(V.y), 3.0);
        vec3 dir; vec4 vol = kVolume(vWP + vec3(0.0, 0.5, 0.0), vec3(0.0, 1.0, 0.0), dir);
        // what stands behind the mirror: dark house fronts low down, the teal haze higher up
        vec3 c = mix(vec3(0.010, 0.020, 0.026), kAmbient(R, 1.0) * vec3(0.42, 0.62, 0.66), smoothstep(0.10, 0.75, R.y) * (0.35 + 0.65 * vol.a));
        vec2 Rh = normalize(R.xz + 1e-5), vf = normalize(V.xz + 1e-5);
        // ripples cut every reflection into short horizontal dabs, as a brush would
        vec2 q = vec2(dot(vWP.xz, vf) * 9.0 + uTime * mix(0.12, 1.4, flow), dot(vWP.xz, vec2(-vf.y, vf.x)) * 2.2);
        float dabs = smoothstep(0.34, 0.62, kNoise2(q) * 0.75 + brush.r * 0.35);
        for (int i = 0; i < ${MAX_LAMPS}; i++) {
          vec3 L = uLamp[i].xyz - vWP; float d = length(L); if (uLamp[i].w <= 0.0 || d > 30.0) continue; L /= d;
          float side = abs(Rh.x * L.z - Rh.y * L.x) / max(length(L.xz), 1e-3), front = dot(Rh, L.xz);
          if (front <= 0.0) continue;
          float w = uLamp[i].w * 0.26 / d + 0.010, e = (R.y - L.y) / (0.16 + uLamp[i].w * 0.35 / d);
          c += uLampColor[i] * exp(-side * side / (w * w)) * exp(-e * e) * (1.0 - d / 30.0) * (0.10 + 0.90 * dabs) * (0.7 + 0.5 * brush.g);
        }
        c = c * fr * mix(1.5, 0.8, flow) + vol.rgb * vec3(0.030, 0.028, 0.026);
        // wet rim: a dark line, then a thin light one where the water climbs the stones
        float rim = smoothstep(0.62, 0.80, edge); c = mix(c, vec3(0.012, 0.017, 0.022) + vol.rgb * 0.05, rim * 0.75);
        c += (kAmbient(vec3(0.0, 1.0, 0.0), 1.0) * 0.12 + vol.rgb * 0.10) * smoothstep(0.52, 0.60, edge) * (1.0 - smoothstep(0.60, 0.67, edge)) * step(0.45, brush.g);
        outColor = vec4(kFog(c, vWP), 1.0);
      }`,
  });
}
