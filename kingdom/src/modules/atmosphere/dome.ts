/** The painted sky: one panorama for the visible band, one round map for the zenith, and the sun's own glow on top. */
import { BackSide, ClampToEdgeWrapping, LinearFilter, LinearMipmapLinearFilter, Mesh, RepeatWrapping, SphereGeometry, type Texture } from 'three';
import type { Ctx } from '../../core/types';
import { K_TONE } from './look';

/** Must match E_TOP, E_BOT and CAP in tools/atmosphere/paint_sky.py. */
const E_TOP = 56, E_BOT = -8, CAP = 44;

export async function loadSky(ctx: Ctx): Promise<{ band: Texture; cap: Texture }> {
  const [band, cap] = await Promise.all([ctx.assets.texture('atmosphere/sky_band.ktx2'), ctx.assets.texture('atmosphere/sky_cap.ktx2')]);
  for (const t of [band, cap]) { t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.wrapT = ClampToEdgeWrapping; t.needsUpdate = true; }
  band.wrapS = RepeatWrapping; cap.wrapS = ClampToEdgeWrapping;
  return { band, cap };
}

export function createDome(ctx: Ctx, tex: { band: Texture; cap: Texture }): Mesh {
  const mat = ctx.materials.createShader({
    name: 'sky', depthWrite: false,
    uniforms: { tBand: { value: tex.band }, tCap: { value: tex.cap } },
    vertex: /* glsl */ `out vec3 vDir;
      void main() {
        vDir = position; gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position * 1000.0, 1.0);
        #ifdef USE_REVERSED_DEPTH_BUFFER
          gl_Position.z = 0.0;
        #else
          gl_Position.z = gl_Position.w * 0.999999;
        #endif
      }`,
    fragment: /* glsl */ `
      in vec3 vDir; layout(location = 0) out vec4 outColor;
      uniform sampler2D tBand, tCap; uniform float uPaintGain;
      ${K_TONE}
      void main() {
        vec3 d = normalize(vDir);
        float el = degrees(asin(clamp(d.y, -1.0, 1.0))), az = atan(d.x, -d.z) / (2.0 * K_PI);
        // two copies of the azimuth with the jump in different places: the smoother one never shows the seam
        float a0 = fract(az), a1 = fract(az + 0.5) - 0.5;
        float u = fwidth(a0) < fwidth(a1) + 1e-6 ? a0 : a1;
        vec3 c = texture(tBand, vec2(u, clamp((${E_TOP.toFixed(1)} - el) / ${(E_TOP - E_BOT).toFixed(1)}, 0.001, 0.999))).rgb;
        float hi = smoothstep(46.0, 54.0, el);
        if (hi > 0.0) c = mix(c, texture(tCap, 0.5 + 0.5 * vec2(d.x, d.z) / max(length(d.xz), 1e-4) * (90.0 - el) / ${CAP.toFixed(1)}).rgb, hi);
        // away from the sun the evening sky is already deep: it sets off the lit towers
        float away = smoothstep(0.35, -0.55, dot(normalize(d.xz + 1e-4), normalize(uSunDir.xz))) * (1.0 - uWorldMix);
        c *= mix(vec3(1.0), mix(vec3(0.86, 0.86, 0.95), vec3(0.62, 0.78, 0.86), smoothstep(3.0, 36.0, el)), away);   // the lower value must match kCloudPaint
        // towards the sun the greens of the evening ripen to gold
        float glow = pow(0.5 + 0.5 * dot(d, uSunDir), 3.0) * (1.0 - uWorldMix); { float y = kLuma(c); vec3 g = c * vec3(1.17, 0.90, 0.62); c = mix(c, g * (y / max(kLuma(g), 1e-3)), min(glow * 1.5, 1.0) * smoothstep(62.0, 8.0, el) * mix(0.35, 1.0, smoothstep(0.32, 0.66, y))); }
        c = mix(c, pow(vec3(0.960, 0.800, 0.715), vec3(2.2)), 0.66 * kNorthMist(d));   // same mist as in kCloudPaint
        c = kUntone(c) * uPaintGain;
        // real light on top of the painting, so the sun can bloom
        float sun = max(dot(d, uSunDir), 0.0);
        c += vec3(1.0, 0.80, 0.48) * (pow(sun, 60.0) * 0.35 + pow(sun, 700.0) * 1.6) + vec3(1.0, 0.86, 0.60) * (pow(sun, 5000.0) * 2.2 + smoothstep(0.99972, 0.99990, sun) * 5.0);
        // seen from the undercity the gap is one glow of evening air: gold low in the west, paler overhead; the strokes stay visible in it
        float below = kLow(cameraPosition.y);
        vec3 dark = mix(uFogLoNear, uFogLoFar, 0.35) * 0.55;
        if (below > 0.0) {
          float west = 0.5 + 0.5 * dot(normalize(d.xz + 1e-4), normalize(uSunDir.xz)), l = kLuma(c) / uPaintGain;
          vec3 gold = mix(vec3(0.93, 0.66, 0.36), vec3(1.0, 0.80, 0.46), west);
          gold = mix(gold, vec3(0.86, 0.84, 0.66), smoothstep(46.0, 80.0, el) * 0.75) * (0.12 + 1.75 * l * l + 0.35 * l) * uPaintGain;
          float down = 1.0 - smoothstep(12.0, 26.0, el); c = mix(c, mix(gold, dark, down), below * mix(0.68, 1.0, down));
        }
        // from above, whatever lies below the horizon is seen through the opening: the dark air of the Lees
        if (el < -2.6 && below < 1.0) {
          vec3 floor_ = cameraPosition + d * (cameraPosition.y / max(-d.y, 0.05));
          c = mix(c, kDeepAir(vec3(0.010, 0.022, 0.026), vec3(floor_.x, 0.0, floor_.z), d, kLowHaze(cameraPosition, floor_)), (1.0 - smoothstep(-4.5, -2.6, el)) * (1.0 - below));
        }
        // level with the clouds or below them, there is no horizon to see, only the dark under the ceiling
        c = mix(c, dark, (1.0 - smoothstep(3.0, 13.0, el)) * (1.0 - smoothstep(uGap.w - 14.0, uGap.w + 10.0, cameraPosition.y)));
        // inside the cloud layer the mist hides the sky as well
        if (uCloudFog > 1e-4) c = mix(c, mix(kAir(d) * vec3(0.92, 0.88, 0.95), mix(uFogLoNear, uFogLoFar, 0.6) * 2.0 + uFogGold * 0.05 * kSat(d.y + 0.3), below), 1.0 - exp(-uCloudFog * 420.0));
        outColor = vec4(c, 0.0);
      }`,
  });
  mat.side = BackSide;
  const dome = new Mesh(new SphereGeometry(1, 48, 32), mat);
  dome.name = 'sky-dome'; dome.frustumCulled = false; dome.renderOrder = 100;   // last of the solid things: only the free pixels are shaded
  return dome;
}
