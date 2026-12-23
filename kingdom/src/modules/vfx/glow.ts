/** Lamp glow: a small hot core and a wide painted halo at every lamp, flickering out of step. */
import { Color, type Mesh, type Texture } from 'three';
import { LIGHT_COLORS, LIGHT_CORES } from '../../core/lights';
import type { Ctx, Socket } from '../../core/types';
import { ATLAS, CELL, premultiplied, Rows, SCENE_DEPTH } from './common';

const VERT = /* glsl */ `
${SCENE_DEPTH}
in vec4 aPos;    // centre, radius of the wide halo
in vec4 aHue;    // falloff colour, power
in vec4 aCore;   // core colour, core radius
in vec4 aBeat;   // kind (0 lamp, 1 fire, 2 tube, 3 vat, 4 window), own number, facing x, z
out vec2 vQ; flat out vec3 vWide, vHot; flat out vec4 vInfo; flat out vec2 vZ;
float beat(float kind, float s) {
  float t = uTime + s * 97.0, f;
  float slow = sin(t * (1.1 + s)) * sin(t * 0.53 + s * 9.0), dip = pow(kSat(sin(t * (0.23 + 0.2 * s)) * sin(t * 0.91 + s * 31.0)), 14.0);
  if (kind < 0.5) f = 0.94 + 0.07 * slow + 0.03 * sin(t * 6.1) - 0.42 * dip;
  else if (kind < 1.5) f = 0.86 + 0.12 * sin(t * 8.3 + sin(t * 3.7) * 2.0) + 0.12 * sin(t * 3.1 + s * 5.0);
  else if (kind < 2.5) f = 0.97 + 0.03 * sin(t * 41.0) - 0.7 * step(0.985, sin(t * 0.37)) * step(0.0, sin(t * 29.0));
  else if (kind < 3.5) f = 0.86 + 0.14 * sin(t * 0.85) + 0.04 * sin(t * 2.3);
  else f = 0.97 + 0.05 * slow;
  return f;
}
void main() {
  vec3 p = aPos.xyz, toCam = cameraPosition - p; float d = length(toCam), low = kLow(p.y);
  vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  vec4 v = viewMatrix * vec4(p, 1.0), c = projectionMatrix * v;
  vec2 ndc = c.xy / max(c.w, 1e-3), px = (ndc * 0.5 + 0.5) * uResolution;
  float scale = projectionMatrix[1][1] * 0.5 * uResolution.y / max(-v.z, 0.1), seen = 0.0;
  // how much of the lamp itself can be seen: five looks at the depth of the picture around it. Its own body does not count
  for (int i = 0; i < 5; i++) {
    vec2 o = vec2(i == 1 ? 1.0 : i == 2 ? -1.0 : 0.0, i == 3 ? 1.0 : i == 4 ? -1.0 : 0.0) * max(0.16 * scale, 1.0);
    ivec2 q = ivec2(clamp(px + o, vec2(0.0), uResolution - 1.0));
    seen += step(-v.z - 0.75, sceneDist(q, vZ)) * 0.2;
  }
  float r = aPos.w, want = max(r * scale, 5.0), grow = want / (r * scale);      // never under a few pixels: far lamps stay warm dots
  float face = aBeat.z == 0.0 && aBeat.w == 0.0 ? 1.0 : smoothstep(-0.05, 0.6, dot(aBeat.zw, normalize(toCam.xz + 1e-4)));
  float power = aHue.w * beat(aBeat.x, aBeat.y) * seen * face * smoothstep(0.3, 5.0, d) / pow(grow, 1.1);
  vWide = aHue.rgb * power; vHot = aCore.rgb * power * (aBeat.x > 3.5 ? 0.0 : 1.0);
  vInfo = vec4(-v.z, r, r / aCore.w, aBeat.y);
  vQ = position.xy; v.xy += position.xy * r * grow;
  gl_Position = seen * face < 0.01 || v.z > -0.2 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * v;
}`;

const FRAG = /* glsl */ `
${SCENE_DEPTH}${ATLAS}
in vec2 vQ; flat in vec3 vWide, vHot; flat in vec4 vInfo; flat in vec2 vZ;
layout(location = 0) out vec4 outColor;
void main() {
  float r = length(vQ); if (r > 1.0) discard;
  float a = vInfo.w * 6.28 + uTime * 0.03, cs = cos(a), sn = sin(a);
  float stroke = atlas(${CELL.halo}.0 + step(0.5, fract(vInfo.w * 7.0)), mat2(cs, sn, -sn, cs) * vQ).r;
  float front = smoothstep(vInfo.x - vInfo.y * 1.1, vInfo.x - vInfo.y * 0.25, sceneDist(ivec2(gl_FragCoord.xy), vZ));   // things before the lamp stay dark
  float core = exp(-r * r * vInfo.z * vInfo.z);
  vec3 c = vWide * stroke * stroke * 0.40 * front + vHot * core * 0.8;
  outColor = vec4(min(c, vec3(1.7)), 0.0);
}`;

const KIND: Record<string, number> = { amber: 0, fire: 1, magenta: 2, violet: 2, green: 3, window: 4 };

export function makeGlow(ctx: Ctx, sockets: Socket[], vats: Socket[], atlas: Texture): Mesh {
  const rows = new Rows(['aPos', 'aHue', 'aCore', 'aBeat']), hue = new Color(), core = new Color();
  sockets.forEach((s, i) => {
    const key = s.detail.split('_')[0], kind = KIND[key] ?? 0, up = s.position.y > 150, p = Number(s.extras.intensity ?? 1) * s.scale, glow = Math.min(p, 1.5);
    hue.set(LIGHT_COLORS[key] ?? LIGHT_COLORS.amber); core.set(LIGHT_CORES[key] ?? LIGHT_CORES.amber);
    // above, the sun is still up: lamps are only lit, below they are what one sees by
    const wide = kind === 3 ? 3.0 + glow : kind === 4 ? 2.2 : key === 'violet' ? 1.3 : up ? 1.5 : 1.7 + 1.3 * glow, power = (up ? 0.34 : 0.52) * (0.6 + 0.4 * glow) * (kind === 4 ? 0.5 : kind === 3 ? 0.36 : kind === 2 ? 0.8 : 1);
    // a light in front of a vat belongs to the vat: its glow sits in the glass, not in the air before it
    const vat = kind === 3 ? vats.find((v) => Math.hypot(v.position.x - s.position.x, v.position.z - s.position.z) < 1.9 && Math.abs(v.position.y - s.position.y) < 5) : undefined, home = vat ? vat.position : s.position;
    const turned = kind === 4, push = turned ? 0.25 : 0;
    rows.add([home.x + s.forward.x * push, s.position.y, home.z + s.forward.z * push, wide], [hue.r, hue.g, hue.b, power], [core.r, core.g, core.b, kind === 3 ? 0.7 : 0.32],
      [kind, (i * 0.618034 + 50 + s.position.x * 0.13) % 1, turned ? s.forward.x : 0, turned ? s.forward.z : 0]);
  });
  const m = premultiplied(ctx.materials.createShader({ name: 'lamp-glow', vertex: VERT, fragment: FRAG, transparent: true, depthWrite: false, uniforms: { uAtlas: { value: atlas } } }));
  m.depthTest = false;   // the shader looks at the depth itself, so a halo is never cut in half by the wall behind it
  return rows.mesh('Glow', null, m, 40);
}
