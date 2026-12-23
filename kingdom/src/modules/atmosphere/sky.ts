/** Sky dome and cloud sea. Version 0 stands in for the painted sky. Owned by the atmosphere agent. */
import { BackSide, BufferAttribute, BufferGeometry, Group, Mesh, SphereGeometry, Vector3 } from 'three';
import { hex } from '../../core/uniforms';
import type { Ctx } from '../../core/types';

export function createSky(ctx: Ctx): Group {
  const g = new Group();
  g.name = 'sky';

  const dome = new Mesh(
    new SphereGeometry(1, 48, 32),
    ctx.materials.createShader({
      name: 'sky', depthWrite: false,
      uniforms: {
        uZenith: { value: hex('#4C8CA0', 0.95) }, uMid: { value: hex('#A8CBC2', 1.05) }, uHorizon: { value: hex('#FBD8A0', 1.35) },
        uGlow: { value: hex('#FFE9B8', 2.6) }, uCloudLit: { value: hex('#FFF0D6', 1.5) }, uCloudShade: { value: hex('#A894B6', 0.95) },
      },
      vertex: /* glsl */ `out vec3 vDir; void main() { vDir = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position * 1000.0, 1.0); gl_Position = p;
        #ifdef USE_REVERSED_DEPTH_BUFFER
          gl_Position.z = 0.0;
        #else
          gl_Position.z = gl_Position.w * 0.999999;
        #endif
      }`,
      fragment: /* glsl */ `
        in vec3 vDir; layout(location = 0) out vec4 outColor;
        uniform vec3 uZenith, uMid, uHorizon, uGlow, uCloudLit, uCloudShade;
        float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * kNoise2(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
        void main() {
          vec3 d = normalize(vDir);
          float h = d.y;
          float sun = max(dot(d, uSunDir), 0.0);
          vec3 c = mix(uHorizon, uMid, smoothstep(0.0, 0.22, h));
          c = mix(c, uZenith, smoothstep(0.15, 0.75, h));
          c += uGlow * (pow(sun, 7.0) * 0.32 + pow(sun, 90.0) * 0.7 + smoothstep(0.9994, 0.9997, sun) * 6.0);
          vec2 q = vec2(atan(d.z, d.x) * 2.2, h * 6.5);
          float n = fbm(q * vec2(1.0, 1.6) + vec2(uTime * 0.002, 0.0));
          float m = smoothstep(0.50, 0.66, n) * smoothstep(0.02, 0.12, h) * (1.0 - smoothstep(0.35, 0.8, h));
          float lit = smoothstep(-0.05, 0.12, n - fbm(q * vec2(1.0, 1.6) + uSunDir.xy * 0.18));
          c = mix(c, mix(uCloudShade, uCloudLit, lit) + uGlow * 0.12 * pow(sun, 4.0), m * 0.8);
          // below the horizon the dome is haze; from the undercity everything is dim teal cloud
          c = mix(c, kFog(uHorizon * 0.9, cameraPosition + vec3(d.x, 0.0, d.z) * 3000.0), smoothstep(0.01, -0.06, h));
          vec3 under = mix(uFogLoFar, uCloudShade * 0.35, smoothstep(0.1, 0.8, h));
          c = mix(c, under, uWorldMix);
          outColor = vec4(c, 1.0);
        }`,
    }),
  );
  dome.material.side = BackSide;
  dome.frustumCulled = false;
  dome.renderOrder = -100;
  g.add(dome);

  // cloud sea: a polar grid, dense near the opening and coarse at the horizon
  const { cloudHole, cloudTop } = ctx.layout.levels;
  const rings = 90, seg = 220, pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= rings; i++) {
    const r = cloudHole.radius * 0.55 + 4200 * Math.pow(i / rings, 3.1) + (i / rings) * 260;
    for (let j = 0; j <= seg; j++) {
      const a = (j / seg) * Math.PI * 2;
      pos.push(cloudHole.center[0] + Math.cos(a) * r, cloudTop, cloudHole.center[1] + Math.sin(a) * r);
      if (i < rings && j < seg) { const k = i * (seg + 1) + j; idx.push(k, k + 1, k + seg + 1, k + 1, k + seg + 2, k + seg + 1); }
    }
  }
  const geo = new BufferGeometry();
  geo.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
  geo.setIndex(idx);
  const sea = new Mesh(geo, ctx.materials.createShader({
    name: 'cloud-sea', transparent: true, doubleSided: true, depthWrite: false,
    uniforms: {
      uHole: { value: new Vector3(cloudHole.center[0], cloudHole.center[1], cloudHole.radius) },
      uLit: { value: hex('#FFF0D6', 1.45) }, uMidC: { value: hex('#EBC1A2', 1.05) }, uShadeC: { value: hex('#A894B6', 0.85) }, uDeep: { value: hex('#6C7DA0', 0.6) },
    },
    vertex: /* glsl */ `
      out vec3 vWP; out float vH; uniform vec3 uHole;
      float bill(vec2 p) { float s = 0.0, a = 0.55; for (int i = 0; i < 4; i++) { s += a * (1.0 - abs(2.0 * kNoise2(p) - 1.0)); p = p * 2.1 + 3.7; a *= 0.48; } return s; }
      void main() {
        vec3 p = (modelMatrix * vec4(position, 1.0)).xyz;
        float n = bill(p.xz * 0.0085 + uTime * 0.0012);
        float r = distance(p.xz, uHole.xy);
        float rim = 1.0 - smoothstep(uHole.z * 0.7, uHole.z * 1.5, r);
        p.y += (n - 0.6) * 46.0 - rim * 26.0;
        vH = n; vWP = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
      }`,
    fragment: /* glsl */ `
      in vec3 vWP; in float vH; layout(location = 0) out vec4 outColor; uniform vec3 uHole, uLit, uMidC, uShadeC, uDeep;
      void main() {
        vec3 n = normalize(cross(dFdx(vWP), dFdy(vWP))); if (n.y < 0.0) n = -n;
        float dist = distance(cameraPosition, vWP);
        vec4 b = kBrush(vWP.xz * 0.05, dist * 0.08);
        float lit = kRamp(dot(n, uSunDir) * 1.5 - 0.1 + (b.r - 0.5) * 0.5);
        vec3 c = mix(uShadeC, uMidC, smoothstep(0.0, 0.5, lit)); c = mix(c, uLit, smoothstep(0.45, 1.0, lit));
        c = mix(uDeep, c, smoothstep(0.35, 0.75, vH + (b.g - 0.5) * 0.15));
        float r = distance(vWP.xz, uHole.xy) / uHole.z + (vH - 0.6) * 0.9 + (b.r - 0.5) * 0.12;
        float a = smoothstep(0.80, 1.12, r);
        a *= mix(0.97, 0.9, uWorldMix);
        vec3 under = mix(uFogLoFar * 1.15, uLit * 0.5, (1.0 - smoothstep(0.95, 1.35, r)) * 0.55);
        c = cameraPosition.y < vWP.y ? under : c;
        outColor = vec4(kFog(c, vWP), a);
      }`,
  }));
  sea.name = 'cloud-sea';
  sea.frustumCulled = false;
  sea.renderOrder = 10;
  g.add(sea);
  return g;
}
