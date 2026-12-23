/** Birds: two flocks around the towers, a pair under the bridge, a few in the light below the island. A handful of strokes with a slow two-part wing. */
import { BufferAttribute, BufferGeometry, type Mesh } from 'three';
import type { Ctx } from '../../core/types';
import { random, Rows } from './common';

const VERT = /* glsl */ `
in vec4 aRound;  // centre of the circle, own number
in vec4 aFly;    // radius, turns per second (sign = direction), place on the circle 0..1, wing span
in vec4 aSelf;   // own place in the flock, stretch of the circle (negative = a pale bird)
in float aWing;  // 0 body, 1 at the wrist, 2 at the tip
out vec3 vWP; out vec2 vWing; flat out float vPale;
vec3 path(float t) {
  float a = (t * aFly.y + aFly.z) * 6.2832, s = aRound.w;
  vec3 p = aRound.xyz + vec3(cos(a) * aFly.x, 0.0, sin(a) * aFly.x * abs(aSelf.w));
  p.y += sin(a * 2.0 + aRound.x) * aFly.x * 0.07 + sin(a * 3.0) * aFly.x * 0.03;
  vec3 o = aSelf.xyz; float w = t * 0.35 + s * 30.0;
  return p + o + vec3(sin(w), 0.6 * sin(w * 1.3 + 1.0), cos(w * 0.8)) * 1.4;       // nobody keeps the exact distance
}
void main() {
  float s = aRound.w, span = aFly.w; vec3 p = path(uTime), v = path(uTime + 0.15) - p, v2 = path(uTime + 0.8) - path(uTime + 0.65);
  vec3 f = normalize(v), r = normalize(cross(f, vec3(0.0, 1.0, 0.0))); float bank = clamp(dot(v2 - v, r) * 5.0, -0.7, 0.7);
  r = normalize(r - vec3(0.0, bank, 0.0)); vec3 u = cross(r, f);
  float beat = uTime * (2.4 + 0.7 * s) * 6.2832 * 0.55 + s * 30.0, glide = smoothstep(-0.1, 0.5, sin(uTime * (0.45 + 0.2 * s) + s * 44.0));   // a few beats, then a long glide
  float a1 = mix(sin(beat) * 0.75 + 0.10, 0.20, glide), a2 = mix(sin(beat - 1.0) * 0.65, -0.12, glide);
  vec3 q = position; float side = sign(q.x), x = abs(q.x);
  if (aWing > 0.5) {
    const float wrist = 0.21; float in_ = min(x, wrist), out_ = max(x - wrist, 0.0);
    q.x = side * (in_ * cos(a1) + out_ * cos(a1 + a2)); q.y += in_ * sin(a1) + out_ * sin(a1 + a2);
  }
  vec3 wp = p + (r * q.x + u * q.y + f * q.z) * span; vWP = wp; vWing = vec2(abs(position.x) * 2.0, position.z); vPale = aSelf.w < 0.0 ? 1.0 : 0.0;
  gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
}`;

const FRAG = /* glsl */ `
in vec3 vWP; in vec2 vWing; flat in float vPale; layout(location = 0) out vec4 outColor;
void main() {
  vec3 N = normalize(cross(dFdx(vWP), dFdy(vWP))); float low = kLow(vWP.y);
  float sun = smoothstep(0.1, 0.7, abs(dot(N, uSunDir))) * (1.0 - low);
  vec3 c = mix(vec3(0.060, 0.066, 0.105), vec3(0.42, 0.27, 0.19), sun * 0.6) * mix(1.0, 0.6, low);
  if (vPale > 0.5) {      // warm grey, lighter on the shoulders, dark wing tips and tail band
    float x = vWing.x + (kNoise2(vWing * vec2(9.0, 24.0)) - 0.5) * 0.14, tip = smoothstep(0.58, 0.72, x), tail = smoothstep(-0.20, -0.27, vWing.y) * (1.0 - tip);
    c = mix(vec3(0.25, 0.235, 0.215), vec3(0.42, 0.395, 0.345), smoothstep(0.02, 0.10, vWing.y) * (1.0 - 0.6 * x)); c *= 0.62 + 0.5 * smoothstep(0.1, 0.9, abs(N.y));
    c = mix(c, vec3(0.050, 0.055, 0.066), max(tip, tail * 0.7));
  }
  outColor = vec4(kFog(c, vWP), 1.0);
}`;

function bird(): BufferGeometry {
  // x across, z forward, in wing spans. Body: a long diamond with a forked tail
  const v: number[] = [], w: number[] = [], idx: number[] = [], P = (x: number, y: number, z: number, k: number): number => { v.push(x, y, z); w.push(k); return w.length - 1; };
  const beak = P(0, 0, 0.27, 0), top = P(0, 0.045, 0.08, 0), belly = P(0, -0.045, 0.06, 0), l = P(-0.045, 0, 0.08, 0), r = P(0.045, 0, 0.08, 0), rump = P(0, 0.005, -0.14, 0), t1 = P(-0.075, 0, -0.33, 0), t2 = P(0.075, 0, -0.33, 0), t0 = P(0, 0, -0.25, 0);
  idx.push(beak, l, top, beak, top, r, beak, belly, l, beak, r, belly, top, l, rump, top, rump, r, belly, rump, l, belly, r, rump, rump, t1, t0, rump, t0, t2);
  for (const s of [-1, 1]) {
    const a = P(s * 0.02, 0.012, 0.135, 1), b = P(s * 0.02, 0.012, -0.03, 1), c = P(s * 0.21, 0.012, 0.165, 1), d = P(s * 0.21, 0.012, -0.015, 1), e = P(s * 0.36, 0.012, 0.09, 1), f = P(s * 0.5, 0.012, -0.05, 1), g = P(s * 0.34, 0.012, -0.045, 1);
    idx.push(a, b, d, a, d, c, c, d, g, c, g, e, e, g, f);
  }
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(v), 3)); g.setAttribute('aWing', new BufferAttribute(new Float32Array(w), 1)); g.setIndex(idx); return g;
}

export function makeBirds(ctx: Ctx): Mesh {
  const rows = new Rows(['aRound', 'aFly', 'aSelf']), r = random(9);
  /** n birds on one circle; `at` = where the flock is at 20 s, in turns */
  const flock = (n: number, c: [number, number, number], radius: number, speed: number, at: number, span: number, spread: number, stretch = 1): void => {
    const rate = speed / (6.2832 * radius), start = at - 20 * rate;
    for (let i = 0; i < n; i++) rows.add([c[0], c[1], c[2], r()], [radius, rate, start + (r() - 0.5) * spread * 1.6 / radius / 6.2832 * 2, span * (0.88 + 0.24 * r())], [(r() - 0.5) * spread, (r() - 0.5) * spread * 0.5, (r() - 0.5) * spread, stretch]);
  };
  flock(9, [-6, 362, 40], 46, 7.5, 0.16, 1.9, 15, 0.9);           // round the gate and the ivy tower
  flock(11, [-12, 348, 10], 57, -8.5, 0.44, 1.9, 18, 1.0);        // wider, round the whole keep
  flock(2, [-13, 268, 108], 26, 6.0, 0.93, 2.1, 7, -0.7);           // the pale pair that crosses below the bridge
  flock(5, [16, 88, 104], 30, -6.0, 0.70, 1.5, 12, 0.8);          // in the light between the island and the Lees
  flock(8, [-15.4, 49.5, 76.4], 26, 5.5, 0.150, 2.3, 9, 1.0);          // round the Bearer's fingertips, through the great sunbeam (seen from the alley)
  return rows.mesh('Birds', bird(), ctx.materials.createShader({ name: 'birds', vertex: VERT, fragment: FRAG, doubleSided: true }), 0);
}
