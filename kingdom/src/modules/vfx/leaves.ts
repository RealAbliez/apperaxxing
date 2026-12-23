/** Leaves on the wind: they let go of the great tree, sail over the bridge, lie on the stones for a while, or fall past the edge into the Lees. */
import { BufferAttribute, BufferGeometry, Color, Vector3, type Mesh } from 'three';
import type { Ctx } from '../../core/types';
import { random, Rows } from './common';
import type { Ground } from './ground';

const VERT = /* glsl */ `
in vec4 aFrom;   // where it lets go, own number
in vec4 aTo;     // where it comes to rest, metres it slides afterwards
in vec4 aRun;    // seconds in the air, seconds at rest, place in the round, length
in vec4 aHue;    // colour, how far it sways
out vec3 vWP, vN; out vec2 vUv2; flat out vec4 vHue;
mat3 turn(vec3 a) {
  vec3 c = cos(a), s = sin(a);
  return mat3(c.y, 0.0, -s.y, 0.0, 1.0, 0.0, s.y, 0.0, c.y) * mat3(1.0, 0.0, 0.0, 0.0, c.x, s.x, 0.0, -s.x, c.x) * mat3(c.z, s.z, 0.0, -s.z, c.z, 0.0, 0.0, 0.0, 1.0);
}
void main() {
  float s = aFrom.w, round_ = aRun.x + aRun.y, t = fract(uTime / round_ + aRun.z) * round_, f = min(t / aRun.x, 1.0), rest = max(t - aRun.x, 0.0), air = 1.0 - smoothstep(0.93, 1.0, f);
  float free = smoothstep(0.0, 0.06, f) * (1.0 - smoothstep(0.80, 1.0, f)) * aHue.w;
  vec3 p = mix(aFrom.xyz, aTo.xyz, f);
  float w = uTime * (0.9 + 0.5 * s) + s * 40.0;                                 // the pendulum of a falling leaf, on top of slow eddies
  p += vec3(sin(w * 1.25), abs(sin(w * 1.25)) * 0.35, cos(w * 0.93 + s * 9.0)) * free * 0.55;
  p.xz += vec2(sin(p.y * 0.21 + s * 6.0 + uTime * 0.13), cos(p.y * 0.17 + s * 4.0 - uTime * 0.11)) * free * 1.3;
  float gust = smoothstep(0.25, 0.95, sin(uTime * 0.37 + dot(aTo.xz, uWind.xy) * 0.05) * 0.5 + 0.5), slide = rest > 0.0 ? smoothstep(0.0, aRun.y, rest) * (0.7 + 0.3 * gust) : 0.0;
  p.xz += uWind.xy * aTo.w * slide;
  vec3 a = vec3(1.1 * sin(w * 1.25 + 0.6) + sin(w * 0.7), w * 1.1 + s * 20.0, 0.9 * cos(w * 1.7)) * vec3(air, 1.0, air);
  if (rest > 0.0 || air < 1.0) a.y = mix(s * 20.0 + aTo.w * slide * 2.0, a.y, air);
  mat3 M = turn(a); float size = clamp(aRun.w, max(0.0095 * min(distance(p, cameraPosition), 50.0), 0.0056 * min(distance(p, cameraPosition), 150.0)), 0.024 * distance(p, cameraPosition) + 0.10 * (1.0 - air)) * smoothstep(0.0, 0.03, f) * (1.0 - (aRun.y < 0.5 ? smoothstep(0.88, 1.0, f) : smoothstep(aRun.y - 1.2, aRun.y - 0.1, rest)));
  vec3 q = position; q.y += (0.16 * position.x * position.x + 0.22 * position.z * position.z) * (1.5 + (0.5 * sin(w * 2.0) - 0.5) * air);
  size *= 1.0 - smoothstep(0.02, 0.2, uWorldMix) * step(45.0, p.y);                  // seen from the town the leaves of the islands would hang in the air like drops
  p += M * q * size; p.y += 0.055 * (1.0 - air);
  vWP = p; vN = M * normalize(vec3(-position.x * 0.5, 1.0, -position.z * 0.7)); vUv2 = position.xz; vHue = vec4(aHue.rgb, s);
  gl_Position = size < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;

const FRAG = /* glsl */ `
in vec3 vWP, vN; in vec2 vUv2; flat in vec4 vHue;
layout(location = 0) out vec4 outColor;
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vWP); if (dot(N, V) < 0.0) N = -N;
  float low = kLow(vWP.y), rib = 1.0 - smoothstep(0.03, 0.09, abs(vUv2.y)), half_ = step(0.0, vUv2.y);
  vec3 c = vHue.rgb * (0.82 + 0.28 * half_ + 0.35 * rib), l, dir;
  if (low < 0.5) {
    float sun = kKeyShadow(vWP, N, distance(vWP, cameraPosition), 0.06), nl = dot(N, uSunDir);
    l = kAmbient(N, 0.0) * 1.1 + uSunColor * sun * (smoothstep(0.0, 0.5, nl) * 0.9 + smoothstep(0.0, 0.6, -nl) * 0.45 + 0.15);   // light also shines through
  } else l = kAmbient(N, 1.0) + kVolume(vWP, N, dir).rgb + uShaftColor * kShaft(vWP, vec3(-0.35, 0.80, 0.45), 0.0);
  outColor = vec4(kFog(c * l * mix(0.86, 0.30, low), vWP), 1.0);
}`;

function leaf(): BufferGeometry {
  // a pointed oval along x with a stalk, folded along the middle
  const p = [[-0.62, 0, 0], [-0.34, 0, 0], [0.62, 0, 0], [-0.16, 0, 0.30], [0.26, 0, 0.25], [-0.16, 0, -0.30], [0.26, 0, -0.25], [-0.62, 0, 0.03]], g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array(p.flat()), 3)); g.setIndex([0, 7, 1, 1, 3, 4, 1, 4, 2, 1, 6, 5, 1, 2, 6]);
  return g;
}

export function makeLeaves(ctx: Ctx, ground: Ground): Mesh {
  const rows = new Rows(['aFrom', 'aTo', 'aRun', 'aHue']), r = random(2024), wind = ctx.U.uWind.value, tree = ctx.layout.tree, bridge = ctx.layout.bridges.find((b) => b.id === 'gate')!;
  const hues = ['#B4BC62', '#9DAE5C', '#86A056', '#D2AE62', '#DBBE74', '#BFC07A', '#CFA85E', '#C8A45C'].map((h) => new Color(h)), a = new Vector3(), b = new Vector3(), c = new Color();
  const add = (from: Vector3, drop: number, speed: number, drift: number, scale: number, rest = 5 + 6 * r()): void => {
    a.copy(from); const time = drop / speed; b.set(a.x + wind.x * drift * time * 0.55, a.y - drop, a.z + wind.y * drift * time * 0.55);
    // follow the slanted path in steps until something is under it
    let land = false; const p = new Vector3(), n = 6;
    for (let i = 0; i < n && !land; i++) {
      p.lerpVectors(a, b, i / n); const step = drop / n, d = ground.below(p, step * 1.02);
      if (d !== null) { b.set(p.x, p.y - d, p.z); land = true; }
    }
    const fall = Math.max((a.y - b.y) / speed, 1.2); c.copy(hues[Math.floor(r() * hues.length)]);
    rows.add([a.x, a.y, a.z, r()], [b.x, b.y, b.z, land ? 0.1 + 0.3 * r() : 0], [fall, land ? rest : 0.1, r(), scale * (0.8 + 0.5 * r())], [c.r, c.g, c.b, land ? 1 : 1.5]);
  };
  const from = new Vector3(), foot = tree.pos;
  for (let i = 0; i < 58; i++) {                       // out of the crown
    const t = r() * 6.283, q = Math.sqrt(r()) * tree.canopy * 0.5;
    from.set(foot[0] + Math.cos(t) * q, foot[1] + tree.height * (0.45 + 0.35 * r()), foot[2] + Math.sin(t) * q); add(from, i < 24 ? 55 : 22, 0.8 + 0.4 * r(), 1.2 + 1.0 * r(), 0.38);
  }
  for (let i = 0; i < 44; i++) {                       // carried over the bridge from the ivy of the tower
    const f = r(), x = bridge.from[0] + (bridge.to[0] - bridge.from[0]) * f, z = bridge.from[2] + (bridge.to[2] - bridge.from[2]) * f;
    from.set(x - 9 + 9 * r(), 304 + 8 * r(), z - 3 + 5 * r()); add(from, i % 4 ? 14 : 40, 0.65 + 0.35 * r(), 1.2 + 0.8 * r(), 0.34);
  }
  for (let i = 0; i < 8; i++) { from.set(-22 + 14 * r(), 306 + 3 * r(), 38 + 20 * r()); add(from, 12, 0.6 + 0.2 * r(), 0.6, 0.26); }
  for (let i = 0; i < 7; i++) { from.set(26 + 6 * r(), 11 + 5 * r(), 134 + 18 * r()); add(from, 18, 0.5 + 0.2 * r(), 0.12, 0.17); }     // some come down all the way, through the gap in the clouds
  const m = ctx.materials.createShader({ name: 'falling-leaves', vertex: VERT, fragment: FRAG, doubleSided: true });
  return rows.shuffle(r).mesh('Leaves', leaf(), m, 0);
}
