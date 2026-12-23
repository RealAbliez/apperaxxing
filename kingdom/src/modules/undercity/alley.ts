/** Tallow Row, the sample alley, with everything in it. */
import { Color, Vector4, type ShaderMaterial } from 'three';
import { SURFACE_LAYERS } from '../../core/materials';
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

/**
 * Standing water, painted: a dark mirror, and under every lamp one long soft stroke that breaks into dabs towards the edge.
 * The mesh carries the metres of the cobbles below it, so the shader knows every painted stone: near the edge more and more of
 * them stand out of the water, and around it the stones are dark and wet. Paint.A runs from 0 in the middle to 1 at the outer border.
 */
function puddle(ctx: Ctx, uLamp: { value: Vector4[] }, uLampColor: { value: Color[] }): ShaderMaterial {
  return ctx.materials.createShader({
    name: 'puddle', uniforms: { uLamp, uLampColor }, transparent: true,
    vertex: /* glsl */ `
      in vec4 aPaint; out vec3 vWP; out vec4 vPaint; out vec2 vUvM;
      void main() { vec4 wp = modelMatrix * vec4(position, 1.0); vWP = wp.xyz; vPaint = aPaint; vUvM = vec2(uv.x, 1.0 - uv.y); gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragment: /* glsl */ `
      in vec3 vWP; in vec4 vPaint; in vec2 vUvM; layout(location = 0) out vec4 outColor;
      uniform vec4 uLamp[${MAX_LAMPS}]; uniform vec3 uLampColor[${MAX_LAMPS}];
      const float COBBLE = ${SURFACE_LAYERS.cobble_wet}.0;
      void main() {
        float dist = distance(cameraPosition, vWP), flow = step(0.5, vPaint.b); vec4 brush = kBrush(vWP.xz, dist);
        float edge = vPaint.a + (kNoise2(vWP.xz * 1.9) - 0.5) * 0.26 + (kNoise2(vWP.xz * 5.5 + 7.0) - 0.5) * 0.10;
        // the stones under the water: how deep inside its outline is this point, and which stone is it
        vec2 t = vUvM * 0.25; float inside = texture(uPaintData, vec3(t, COBBLE), 1.0).r;
        float code = floor(texelFetch(uPaintData, ivec3(ivec2(fract(t) * vec2(textureSize(uPaintData, 0).xy)), int(COBBLE)), 0).g * 255.0 + 0.5);
        float high = fract(sin(code * 12.9898 + floor(t.x) * 4.1 + floor(t.y) * 7.7) * 437.585);
        float stands = smoothstep(-0.06, 0.06, edge - mix(0.42, 0.94, high)) * smoothstep(0.18, 0.62, inside);
        float water = (1.0 - smoothstep(0.76, 0.86, edge)) * (1.0 - stands);
        float rim = (1.0 - smoothstep(0.86, 1.0, edge)) * (1.0 - water);
        if (water + rim < 0.01) discard;

        vec3 V = normalize(cameraPosition - vWP);
        vec2 rp = vWP.xz * 1.3 + vec2(0.0, uTime * mix(0.05, 0.9, flow)), rip = vec2(kNoise2(rp * 2.0), kNoise2(rp * 2.0 + 7.3)) - 0.5;
        vec3 N = normalize(vec3(rip.x * mix(0.030, 0.10, flow), 1.0, rip.y * mix(0.030, 0.10, flow)));
        vec3 R = reflect(-V, N); float fr = pow(1.0 - kSat(V.y), 2.0);
        vec3 dir; vec4 vol = kVolume(vWP + vec3(0.0, 0.5, 0.0), vec3(0.0, 1.0, 0.0), dir);
        // what stands behind the mirror: dark house fronts low down, teal haze higher up, laid down in flat dabs
        vec2 D = vWP.xz - cameraPosition.xz, q = vec2(length(D), atan(D.x, -D.y) * 6.0);      // seen from the viewer: metres away, and sideways
        float wash = kNoise2(vec2(q.x * 4.0, q.y * 0.9) + 3.0);
        vec3 c = vec3(0.0100, 0.0205, 0.0265) * (0.80 + 0.55 * wash) + kAmbient(R, 1.0) * vec3(0.15, 0.23, 0.25) * smoothstep(0.15, 0.80, R.y) * (0.30 + 0.70 * vol.a) * fr;
        // lamps: one upright stroke each, laid down in flat horizontal dabs. It is widest under the lamp and tapers towards the viewer;
        // every dab has its own width and a thin dark gap to the next one (rows keep the same height on screen at every distance)
        float row = 72.0 * (cameraPosition.y - vWP.y) / max(q.x, 0.4) + 1.6 * (kNoise2(vec2(q.y * 2.6, q.x * 1.7)) - 0.5) + uTime * mix(0.05, 0.9, flow), id = floor(row), cell = fract(row);
        vec2 dab = fract(sin(vec2(id * 12.9898, id * 78.233) + 3.1) * 437.585);
        vec2 Rh = normalize(R.xz + 1e-5); float sum = 0.0, core = 0.0; vec3 tone = vec3(0.0);
        for (int i = 0; i < ${MAX_LAMPS}; i++) {
          vec3 L = uLamp[i].xyz - vWP; float d = length(L); if (uLamp[i].w <= 0.0 || d > 26.0) continue; L /= d;
          float side = (Rh.x * L.z - Rh.y * L.x) / max(length(L.xz), 1e-3), front = dot(Rh, L.xz); if (front <= 0.0) continue;
          float below = R.y - L.y, taper = 1.0 - 0.72 * smoothstep(-0.05, 0.42, below);
          float w = ((0.085 + 0.10 * uLamp[i].w) / d + 0.008) * taper * mix(0.62, 1.25, dab.x), e = below / (below > 0.0 ? 0.30 : 0.16); side += (dab.y - 0.5) * w * 0.8;
          float far = smoothstep(26.0, 5.0, d), a = exp(-pow(abs(side / w), 1.6)) * exp(-e * e) * far;
          sum += a; tone += uLampColor[i] * a; core = max(core, exp(-side * side / (w * w * 0.16)) * exp(-e * e * 3.0) * smoothstep(9.0, 3.5, d));
        }
        // gaps between the dabs: a hair line under the lamp, wide where the stroke thins out and where the water ends
        float loose = max(smoothstep(0.25, 0.70, edge), 1.0 - smoothstep(0.08, 0.70, sum)), g = mix(0.10, 0.34, loose) + 0.10 * (brush.r - 0.5), px = clamp(fwidth(row), 0.02, 0.45);
        float dabs = smoothstep(g - px, g + px, cell) * (1.0 - smoothstep(1.0 - px, 1.0, cell)) * mix(1.0, step(0.28, dab.y), loose);
        dabs = mix(dabs, 1.0 - g, smoothstep(0.30, 0.45, fwidth(row)));
        float lit = kSat(sum * 1.15) * kSat(sum * 1.15) * (3.0 - 2.0 * kSat(sum * 1.15)) * mix(0.10, 1.0, dabs) * mix(1.0, 0.45, flow);
        tone /= max(sum, 1e-3);
        c = mix(c, tone * 0.56, kSat(lit * 0.92) * mix(0.55, 1.0, fr));
        c += vec3(1.0, 0.63, 0.25) * kLuma(tone) * smoothstep(0.35, 0.90, core) * dabs * 0.85 * (1.0 - flow);
        // the water climbs the stones: a thin broken light line
        float lip = smoothstep(0.30, 0.55, stands) * (1.0 - smoothstep(0.55, 0.80, stands)) + smoothstep(0.70, 0.78, edge) * (1.0 - smoothstep(0.80, 0.86, edge));
        c += (kAmbient(vec3(0.0, 1.0, 0.0), 1.0) * 0.16 + vol.rgb * 0.10) * lip * step(0.42, brush.g);
        // wet rim: the cobbles themselves, darker and a little richer
        vec3 wet = vec3(0.006, 0.011, 0.015) + vol.rgb * 0.012;
        float alpha = max(water * 0.97, rim * 0.62);
        outColor = vec4(kFog(mix(wet, c, water / max(water + rim, 1e-3)), vWP), alpha);
      }`,
  });
}
