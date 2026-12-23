/**
 * Light in the air, marched at reduced resolution: evening sun between the towers (from the shadow maps) and the glow of
 * lanterns in the haze of the Lees (from the light volume). It only adds light; what the air takes away is kFog's job.
 */
import { GLSL3, HalfFloatType, Matrix4, NearestFilter, Vector2, Vector3, WebGLRenderTarget, type PerspectiveCamera, type Texture, type WebGLRenderer } from 'three';
import { K_COMMON, K_UNIFORMS } from '../../core/glsl';
import type { QualitySettings } from '../../core/quality';
import type { SharedUniforms } from '../../core/uniforms';
import { K_ATMOSPHERE } from './glsl';
import { DEPTH_FUNCS, Pass } from './pass';

export class AirMarch {
  private a: WebGLRenderTarget | null = null; private b: WebGLRenderTarget | null = null;
  private readonly march: Pass; private readonly blur: Pass;
  private readonly full = new Vector2(1, 1); private scale = 0;
  /** Strength of the sun above and of the lanterns below. */
  readonly strength = { value: new Vector2(1, 1) };

  constructor(U: SharedUniforms) {
    this.march = new Pass('air-march', /* glsl */ `
      ${K_UNIFORMS}\n${K_COMMON}\n${K_ATMOSPHERE}\n${DEPTH_FUNCS}
      uniform mat4 uCamWorld; uniform vec3 uEye; uniform vec2 uStrength;
      float bayer(vec2 p) { ivec2 q = ivec2(p) & 3; int v = q.x ^ q.y; return (float(((v & 1) << 3) | ((q.y & 1) << 2) | (v & 2) | ((q.y & 2) >> 1)) + 0.5) / 16.0; }
      float sunAt(vec3 p, float d) {
        int i = d < uShadowInfo[0].x * 0.94 ? 0 : d < uShadowInfo[1].x * 0.94 ? 1 : 2;
        if (uShadowInfo[i].w < 0.5) return 1.0;
        vec3 c = (uShadowMat[i] * vec4(p, 1.0)).xyz;
        if (any(lessThan(c, vec3(0.0))) || any(greaterThan(c, vec3(1.0)))) return 1.0;
        return i == 0 ? texture(uShadowMap[0], c) : i == 1 ? texture(uShadowMap[1], c) : texture(uShadowMap[2], c);
      }
      void main() {
        vec3 v = viewPos(vUv); float D = length(v), low = kLow(uEye.y), j = bayer(gl_FragCoord.xy), w = -v.z / D; vec3 dir = normalize(mat3(uCamWorld) * v), sum = vec3(0.0);
        if (low < 0.98 && uStrength.x > 0.0) {
          float end = min(D, 330.0), g = 0.58, c = dot(dir, uSunDir), full = 0.0, lit = 0.0, prev = 0.0;
          for (int i = 0; i < STEPS; i++) {
            float s = (float(i) + 1.0) / float(STEPS), t1 = end * s * sqrt(s), t = mix(prev, t1, j), dt = t1 - prev; prev = t1;
            vec3 p = uEye + dir * t; float dens = (0.25 + exp(-max(p.y - uGap.w, 0.0) / 80.0)) * smoothstep(uGap.w - 25.0, uGap.w + 15.0, p.y) * dt;   // nothing glows below the clouds
            lit += dens * sunAt(p, t * w);
          }
          float phase = pow((1.0 - g) * (1.0 - g) / (1.0 + g * g - 2.0 * g * c), 1.5) + 0.012;
          sum += vec3(1.0, 0.70, 0.36) * (1.0 - exp(-lit * phase * 0.017)) * 0.62 * uStrength.x * (1.0 - low) * (1.0 - 0.85 * smoothstep(0.25, 0.60, -dir.y));   // no golden veil over the teal below
        }
        // from above the ray starts where it meets the roofs, so every street of lanterns glows up through the mist
        float from = uEye.y > 60.0 && dir.y < -0.08 ? (uEye.y - 46.0) / -dir.y : 0.0, gain = from > 0.0 ? mix(17.0, 1.0, low) : low;
        if (gain > 0.02 && from < D && uLightVolScale + uBakeOn > 0.0) {
          float end = min(D - from, 95.0), prev = 0.0;
          for (int i = 0; i < STEPS; i++) {
            float s = (float(i) + 1.0) / float(STEPS), t1 = end * s * sqrt(s), t = mix(prev, t1, j), dt = t1 - prev; prev = t1;
            vec3 p = uEye + dir * (from + t), l = vec3(0.0);
            if (uBakeOn > 0.5) { vec3 q = (p - uBakeMin) / uBakeSize; float k = kInBox(q); if (k > 0.0) { vec3 v = texture(uBakeVol, q).rgb; l += v * v * 6.0 * k; } }
            if (uLightVolScale > 0.0) { vec3 q = (p - uLightVolMin) / uLightVolSize; float k = kInBox(q); if (k > 0.0) { vec3 v = texture(uLightVol, q).rgb; l += v * v * uLightVolScale * k; } }
            float lum = kLuma(l); l *= lum / (lum + mix(0.10, 0.85, low));                        // a halo around each lamp, not a brown veil over the whole street
            sum += l * (0.30 + 0.70 * exp(-max(p.y, 0.0) / 9.0)) * exp(-t * 0.011) * dt * 0.0080 * uStrength.y * gain;
          }
        }
        outColor = vec4(sum, D * w);
      }`, { ...(U as unknown as Record<string, { value: unknown }>), tDepth: { value: null }, uInvProj: { value: new Matrix4() }, uTexel: { value: new Vector2() }, uCamWorld: { value: new Matrix4() }, uEye: { value: new Vector3() }, uStrength: this.strength }, { STEPS: 14 });
    // the jitter repeats every 4 x 4 pixels, so a 4 x 4 box removes it exactly; depth keeps silhouettes apart
    this.blur = new Pass('air-blur', /* glsl */ `
      uniform sampler2D tSrc;
      void main() {
        ivec2 c = ivec2(gl_FragCoord.xy), hi = textureSize(tSrc, 0) - 1; float z = texelFetch(tSrc, c, 0).a; vec4 s = vec4(0.0);
        for (int y = -2; y < 2; y++) for (int x = -2; x < 2; x++) { vec4 q = texelFetch(tSrc, clamp(c + ivec2(x, y), ivec2(0), hi), 0); float k = 1.0 / (1.0 + abs(q.a - z) / z * 40.0); s += vec4(q.rgb, 1.0) * k; }
        outColor = vec4(s.rgb / s.a, z);
      }`, { tSrc: { value: null } });
    this.march.material.glslVersion = GLSL3;
  }

  resize(w: number, h: number, q: QualitySettings): void {
    this.a?.dispose(); this.b?.dispose(); this.a = this.b = null; this.full.set(w, h);
    this.scale = q.volumetricSteps === 0 ? 0 : q.level === 'high' ? 2 : 3; if (!this.scale) return;
    const make = (): WebGLRenderTarget => new WebGLRenderTarget(Math.max(1, Math.ceil(w / this.scale)), Math.max(1, Math.ceil(h / this.scale)), { type: HalfFloatType, depthBuffer: false, minFilter: NearestFilter, magFilter: NearestFilter });
    this.a = make(); this.b = make();
    if (this.march.material.defines.STEPS !== q.volumetricSteps) { this.march.material.defines.STEPS = q.volumetricSteps; this.march.material.needsUpdate = true; }
  }

  /** Returns light (rgb) with view depth (a), or null when the quality level has no marching. */
  render(r: WebGLRenderer, camera: PerspectiveCamera, depth: Texture): Texture | null {
    if (!this.a || !this.b) return null;
    const u = this.march.material.uniforms;
    u.tDepth.value = depth; u.uInvProj.value.copy(camera.projectionMatrixInverse); u.uCamWorld.value.copy(camera.matrixWorld); u.uEye.value.setFromMatrixPosition(camera.matrixWorld);
    this.march.render(r, this.a);
    this.blur.material.uniforms.tSrc.value = this.a.texture; this.blur.render(r, this.b);
    return this.b.texture;
  }
}
