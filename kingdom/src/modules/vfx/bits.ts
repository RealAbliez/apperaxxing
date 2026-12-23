/** The small things: drips and their rings, bubbles, sparks, motes in the light, fireflies. One draw call. */
import type { Vector3, Mesh, Texture } from 'three';
import type { Ctx } from '../../core/types';
import { ATLAS, CELL, premultiplied, random, Rows, SCENE_DEPTH } from './common';

const VERT = /* glsl */ `
in vec4 aAt;     // place, own number
in vec4 aRun;    // metres to fall or rise, seconds per round, place in the round, kind
in vec4 aHue;    // colour, size
in vec4 aMore;   // motes: half size of the box. sparks: first speed. bubbles: radius of the column
out vec2 vQ; out vec3 vWP; flat out vec4 vC; flat out vec4 vK; flat out vec2 vZ;   // colour + strength; cell, how much it covers, light 0..2, kind
void main() {
  float kind = aRun.w, s = aAt.w, turn = uTime / aRun.y + aRun.z, f = fract(turn), t = f * aRun.y, k = fract(s * 7.31 + floor(turn) * 0.618), size = aHue.w, power = 1.0;
  vec3 p = aAt.xyz, along = vec3(0.0); vec2 q = position.xy; bool flat_ = false; float cell = ${CELL.mote}.0, cover = 0.0, light = 1.0;
  float fall = sqrt(aRun.x / 4.9), hang = max(aRun.y - fall - 0.7, 0.05);       // drips: gather, let go, splash
  if (kind < 0.5) {                                                            // the drop
    float g = t - hang; cell = ${CELL.drop}.0; cover = 0.55;
    if (g < 0.0) { p.y -= size * 1.2; size *= 0.25 + 0.75 * smoothstep(0.0, 1.0, f * aRun.y / hang); q.y *= 1.1; }
    else if (g < fall) { p.y -= 4.9 * g * g + size; q.y *= 1.4 + min(g * 9.8, 9.0) * 0.55; }
    else power = 0.0;
  } else if (kind < 1.5) {                                                     // its ring
    float g = (t - hang - fall) / 0.7; cell = ${CELL.ring}.0 + step(0.5, k); flat_ = true; cover = 0.25;
    p.y -= aRun.x - 0.025; size *= 0.2 + 1.0 * sqrt(max(g, 0.0)); power = g > 0.0 ? (1.0 - g) * (1.0 - g) * smoothstep(0.0, 0.06, g) : 0.0;
  } else if (kind < 2.5) {                                                     // drops thrown up by it
    float g = t - hang - fall, a = s * 6.2832 + k * 2.0; cell = ${CELL.mote}.0; cover = 0.3;
    p += vec3(cos(a) * 0.35, 0.0, sin(a) * 0.35) * g; p.y += -aRun.x + 1.25 * g - 4.9 * g * g; power = g > 0.0 && g < 0.27 ? 1.0 : 0.0;
  } else if (kind < 3.5) {                                                     // bubbles climb before the glass of their column
    vec3 c = cameraPosition - p; vec2 to = normalize(c.xz), side = vec2(-to.y, to.x); float x = (k * 2.0 - 1.0) * 0.72 + 0.10 * sin(t * 3.0 + s * 30.0);
    p.xz += (to * sqrt(1.0 - min(x * x, 0.95)) + side * x) * aMore.x; p.y += aRun.x * f; cell = ${CELL.bubble}.0; light = 0.0; cover = 0.0;
    size *= (0.5 + 0.8 * fract(k * 5.0)) * (0.55 + 0.45 * f); power = smoothstep(0.0, 0.05, f) * (1.0 - smoothstep(0.96, 1.0, f));
  } else if (kind < 4.5) {                                                     // sparks: all of one burst start together, each dies on its own
    float life = 0.35 + 0.55 * fract(s * 91.7), g = t / life; vec3 v = aMore.xyz * (0.6 + 0.8 * fract(s * 53.3 + k));
    p += v * t * (1.0 - 0.25 * t) + vec3(0.0, -4.9, 0.0) * t * t; along = v + vec3(0.0, -9.8, 0.0) * t; cell = ${CELL.spark}.0; light = 0.0;
    power = g < 1.0 ? (1.0 - g * g) : 0.0; size *= 1.0 - 0.5 * g;
  } else if (kind < 5.5) {                                                     // motes drift through their box and come back on the other side
    vec3 way = vec3(uWind.x * 0.10, -0.03, uWind.y * 0.10) + vec3(sin(s * 40.0), sin(s * 71.0) * 0.5, cos(s * 53.0)) * 0.05;
    vec3 w = fract(p + way * uTime / (2.0 * aMore.xyz)) * 2.0 - 1.0;
    p = vec3(aRun.x, aRun.y, aRun.z) + w * aMore.xyz + vec3(sin(uTime * 0.31 + s * 20.0), sin(uTime * 0.23 + s * 33.0), cos(uTime * 0.27 + s * 11.0)) * 0.12;
    vec3 e = smoothstep(vec3(1.0), vec3(0.72), abs(w)); power = e.x * e.y * e.z * (0.55 + 0.45 * sin(uTime * (0.6 + s) + s * 60.0)); light = 2.0;
  } else if (kind > 6.5) {                                                     // a thread of falling water
    p.y -= aRun.x * 0.5; along = vec3(0.0); q.y *= aRun.x * 0.5 / size; light = 1.0; cover = 0.35;
    p.x += sin(uTime * 1.7 + s * 30.0 + q.y * size * 3.0) * 0.012;
  } else {                                                                     // fireflies: wander, glow up, fade
    float w = uTime * 0.21 + s * 50.0; p += vec3(sin(w * 1.7) + 0.5 * sin(w * 3.1), 0.55 * sin(w * 1.3 + 2.0) + 0.5, cos(w * 1.1) + 0.5 * sin(w * 2.7 + 1.0)) * aMore.xyz;
    power = smoothstep(-0.25, 0.6, sin(uTime * (0.55 + 0.35 * s) + s * 40.0)) ; light = 0.0;
  }
  vec4 v = viewMatrix * vec4(p, 1.0); float dist = -v.z, px = projectionMatrix[1][1] * 0.5 * uResolution.y / max(dist, 0.1), least = kind < 0.5 ? 4.5 : kind < 1.5 ? 2.0 : kind > 4.5 && kind < 5.5 ? 2.6 : kind > 6.5 ? 1.0 : 3.0;
  bool mote = kind > 4.5 && kind < 5.5; float most = mote ? 0.0030 * uResolution.y : 1e4;     // dust right before the eye must not turn into a pale disc
  float want = clamp(size * px, least, max(most, least)), grow = want / max(size * px, 1e-4); power *= pow(min(1.0 / grow, 1.0), 1.25) * (mote ? smoothstep(1.0, 3.2, dist) : smoothstep(0.25, 1.4, dist)); size *= grow;
  if ((kind < 0.5 || kind > 6.5) && grow > 1.0) q.y /= grow;
  if (flat_) { p.xz += q * size; v = viewMatrix * vec4(p, 1.0); }
  else if (dot(along, along) > 0.0) { vec2 a = (mat3(viewMatrix) * along).xy; float l = length(a); a = l > 1e-3 ? a / l : vec2(1.0, 0.0); v.xy += (a * q.x * (1.0 + l * 0.55) + vec2(-a.y, a.x) * q.y) * size; }
  else v.xy += q * size;
  vWP = p; vQ = position.xy; vC = vec4(aHue.rgb, power); vK = vec4(cell, cover, light, kind); vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = power < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * v;
}`;

const FRAG = /* glsl */ `
${SCENE_DEPTH}${ATLAS}
in vec2 vQ; in vec3 vWP; flat in vec4 vC; flat in vec4 vK; flat in vec2 vZ;
layout(location = 0) out vec4 outColor;
void main() {
  vec3 t = atlas(vK.x, vQ); float a = t.g * vC.a, low = kLow(vWP.y); vec3 c = vC.rgb * (0.25 + 1.1 * t.r), dir;
  if (vK.w > 6.5) {   // strokes that stretch as they fall and break into beads near the end
    float y = 0.5 - 0.5 * vQ.y, f = sqrt(y) * 3.0 - uTime * 5.2 + vWP.x * 7.0, n = kNoise2(vec2(vQ.x * 1.6 + vWP.z * 9.0, f * 1.5)), w = (0.55 + 0.45 * n) * (1.0 - 0.45 * y);
    a = vC.a * (1.0 - smoothstep(w * 0.6, w, abs(vQ.x))) * smoothstep(0.75 * y * y, 0.75 * y * y + 0.35, n + 0.25) * 0.75; c = vC.rgb * (0.35 + 0.9 * smoothstep(0.35, 0.75, n));
  } else if (vK.w > 4.5) { float r = dot(vQ, vQ); a = vC.a * (vK.w > 5.5 ? exp(-r * 22.0) + 0.16 * exp(-r * 4.0) : exp(-r * 7.0)) * (1.0 - r) * step(r, 1.0); c = vC.rgb; }   // too small on screen for a painting
  if (a < 0.004) discard;
  if (vK.z > 0.5) {
    vec3 l;
    if (low > 0.5) l = kVolume(vWP, vec3(0.0), dir).rgb * 1.2 + uShaftColor * kShaft(vWP, vec3(-0.35, 0.80, 0.45), 0.0) * 0.8 + (vK.z < 1.5 ? uLoSky * 1.2 : vec3(0.0));
    else l = uSunColor * kKeyShadow(vWP, uSunDir, distance(vWP, cameraPosition), 0.1) + (vK.z < 1.5 ? uUpSky * 1.2 : vec3(0.0));
    c *= l;
  }
  vec3 through = kFog(vec3(1.0), vWP) - kFog(vec3(0.0), vWP);
  outColor = vec4(c * through * a, a * vK.y);
}`;

type RGB = [number, number, number];

export class Bits {
  readonly rows = new Rows(['aAt', 'aRun', 'aHue', 'aMore']);
  private readonly r = random(137); private fixed = 0;

  /** A drop every few seconds, its ring and two thrown drops. `h` = metres down to the ground, `ring` false when it falls into nothing. */
  drip(at: Vector3, h: number, period: number, ring = true, size = 0.028): void {
    const s = this.r(), ph = this.r(), hue: RGB = [0.62, 0.80, 0.84];
    this.rows.add([at.x, at.y, at.z, s], [h, period, ph, 0], [...hue, size], [0, 0, 0, 0]);
    if (!ring) return;
    this.rows.add([at.x, at.y, at.z, s], [h, period, ph, 1], [...hue, 0.17], [0, 0, 0, 0]);
    for (let i = 0; i < 3; i++) this.rows.add([at.x, at.y, at.z, this.r()], [h, period, ph, 2], [...hue, 0.014], [0, 0, 0, 0]);
  }

  thread(at: Vector3, h: number, width: number): void { this.rows.add([at.x, at.y, at.z, this.r()], [h, 1, 0, 7], [0.80, 0.92, 0.96, width], [0, 0, 0, 0]); }

  bubbles(foot: Vector3, height: number, radius: number, n: number): void {
    for (let i = 0; i < n; i++) this.rows.add([foot.x, foot.y, foot.z, this.r()], [height, height / (0.22 + 0.2 * this.r()), this.r(), 3], [0.75, 1.0, 0.55, 0.055], [radius, 0, 0, 0]);
  }

  /** `first` = a moment in seconds at which a burst begins */
  sparks(at: Vector3, dir: Vector3, period: number, n: number, first: number): void {
    const ph = 1 - (first / period) % 1;
    for (let i = 0; i < n; i++) {
      const j = (): number => (this.r() - 0.5) * 1.5;
      this.rows.add([at.x, at.y, at.z, this.r()], [0, period, ph - 0.34 * this.r() ** 1.5 / period, 4], [3.6, 1.6 + 0.8 * this.r(), 0.42, 0.024], [dir.x * 1.2 + j(), dir.y * 1.2 + 0.7 + j() * 0.7, dir.z * 1.2 + j(), 0]);
    }
  }

  motes(centre: Vector3, half: Vector3, n: number, hue: RGB, size = 0.016): void {
    for (let i = 0; i < n; i++) this.rows.add([this.r(), this.r(), this.r(), this.r()], [centre.x, centre.y, centre.z, 5], [...hue, size * (0.6 + 0.9 * this.r())], [half.x, half.y, half.z, 0]);
  }

  fireflies(at: Vector3, n: number): void {
    for (let i = 0; i < n; i++) this.rows.add([at.x, at.y, at.z, this.r()], [0, 1, 0, 6], [1.05, 1.2, 0.45, 0.11], [0.4 + 0.3 * this.r(), 0.35, 0.4 + 0.3 * this.r(), 0]);
  }

  /** Everything added from here on may be thinned out on lower quality. */
  loose(): void { this.fixed = this.rows.count; }

  mesh(ctx: Ctx, atlas: Texture): Mesh {
    const m = premultiplied(ctx.materials.createShader({ name: 'bits', vertex: VERT, fragment: FRAG, transparent: true, depthWrite: false, doubleSided: true, uniforms: { uAtlas: { value: atlas } } }));
    return this.rows.shuffle(this.r, this.fixed).mesh('Bits', null, m, 35);
  }
}
