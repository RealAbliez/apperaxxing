/** The small things: drips and their rings, bubbles, sparks, motes in the light, fireflies. One draw call. */
import type { Vector3, Mesh, Texture } from 'three';
import type { Ctx } from '../../core/types';
import { ATLAS, CELL, premultiplied, random, Rows, SCENE_DEPTH } from './common';

const VERT = /* glsl */ `
in vec4 aAt;     // place, own number
in vec4 aRun;    // metres to fall or rise, seconds per round, place in the round, kind
in vec4 aHue;    // colour, size
in vec4 aMore;   // motes: half size of the box. sparks: first speed. bubbles: radius of the column. water: direction of the lip x z, half width, throw or puddle
out vec2 vQ; out vec3 vWP; flat out vec4 vC; flat out vec4 vK; flat out vec2 vZ; flat out vec4 vM;   // colour + strength; cell, how much it covers, light 0..2, kind; water: height or size, half width, own number, puddle
void main() {
  float kind = aRun.w, s = aAt.w, turn = uTime / aRun.y + aRun.z, f = fract(turn), t = f * aRun.y, k = fract(s * 7.31 + floor(turn) * 0.618), size = aHue.w, power = 1.0;
  vec3 p = aAt.xyz, along = vec3(0.0); vec2 q = position.xy; bool flat_ = false; float cell = ${CELL.mote}.0, cover = 0.0, light = 1.0, glint = 1.0;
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
  } else if (kind > 9.5) {                                                     // moths: quick loops round the lamp, wings blur
    float w = uTime * (1.5 + 0.9 * s) * (s < 0.5 ? 1.0 : -1.0) + s * 60.0, far = 0.80 + 0.45 * sin(uTime * 0.83 + s * 25.0);
    vec3 o = vec3(cos(w) + 0.35 * sin(w * 2.7), 0.55 * sin(w * 1.37 + s * 9.0) + 0.25 * sin(w * 3.9) + 0.15, sin(w) + 0.35 * cos(w * 2.3)); o *= aMore.xyz * far; o.xz += normalize(o.xz + 1e-4) * 0.16; p += o;
    float turn = w * 1.3 + s * 7.0, flap = 0.30 + 0.70 * abs(sin(uTime * (15.0 + 6.0 * s) + s * 40.0)); q.x *= flap; q = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * q; light = 0.0; cover = 0.95;
    glint = mix(0.10, 0.95, smoothstep(0.25, -0.35, dot(normalize(o), normalize(cameraPosition - aAt.xyz)))) / (0.7 + 2.0 * dot(o, o));       // dark against the lamp, gold beside and behind it
  } else if (kind > 8.5) {                                                     // drops thrown up where water lands: a new hop each round
    float a = s * 6.2832 + k * 6.2832, up = aRun.y * 4.9; p += vec3(cos(a), 0.0, sin(a)) * (0.05 + 0.40 * k) * f + vec3(aMore.x, 0.0, aMore.y) * aMore.z * (k * 2.0 - 1.0); p.y += up * t - 4.9 * t * t; cover = 0.6; light = 1.0; power = 1.0 - 0.4 * f;
  } else if (kind > 7.5) {                                                     // ripples on the water, lying flat, long side along the curtain
    flat_ = true; cover = 1.0; q = aMore.xy * position.x + vec2(-aMore.y, aMore.x) * position.y;
  } else if (kind > 6.5) {                                                     // a torn curtain of falling water, hung from a lip
    vec2 to = normalize(cameraPosition.xz - p.xz), right = vec2(to.y, -to.x), out_ = vec2(-aMore.y, aMore.x); float y = 0.5 - 0.5 * q.y, wide = size * (0.35 + 0.65 * abs(dot(right, aMore.xy)));
    p.xz += right * q.x * wide * (1.0 + 0.15 * y) + out_ * aMore.w * sqrt(y); p.y -= aRun.x * y; light = 1.0; cover = 0.85;
  } else {                                                                     // fireflies: wander, glow up, fade
    float w = uTime * 0.21 + s * 50.0; p += vec3(sin(w * 1.7) + 0.5 * sin(w * 3.1), 0.55 * sin(w * 1.3 + 2.0) + 0.5, cos(w * 1.1) + 0.5 * sin(w * 2.7 + 1.0)) * aMore.xyz;
    power = smoothstep(-0.25, 0.6, sin(uTime * (0.55 + 0.35 * s) + s * 40.0)) ; light = 0.0;
  }
  vec4 v = viewMatrix * vec4(p, 1.0); float dist = -v.z, px = projectionMatrix[1][1] * 0.5 * uResolution.y / max(dist, 0.1), least = kind < 0.5 ? 4.5 : kind < 1.5 ? 2.0 : kind > 4.5 && kind < 5.5 ? 2.6 : 3.0;
  bool mote = kind > 4.5 && kind < 5.5; float most = mote ? 0.0030 * uResolution.y : 1e4;     // dust right before the eye must not turn into a pale disc
  bool sheet = kind > 6.5 && kind < 8.5; if (sheet) least = 0.0;
  float want = clamp(size * px, least, max(most, least)), grow = want / max(size * px, 1e-4); power *= pow(min(1.0 / grow, 1.0), 1.25) * (mote ? smoothstep(1.0, 3.2, dist) : smoothstep(0.25, 1.4, dist)); size *= grow;
  if (kind < 0.5 && grow > 1.0) q.y /= grow;
  if (kind > 6.5 && kind < 7.5) {}
  else if (flat_) { p.xz += q * size; v = viewMatrix * vec4(p, 1.0); }
  else if (dot(along, along) > 0.0) { vec2 a = (mat3(viewMatrix) * along).xy; float l = length(a); a = l > 1e-3 ? a / l : vec2(1.0, 0.0); v.xy += (a * q.x * (1.0 + l * 0.55) + vec2(-a.y, a.x) * q.y) * size; }
  else v.xy += q * size;
  vM = vec4(kind > 7.5 ? size : aRun.x, aMore.w > 0.5 && kind > 7.5 ? t - hang - fall : aMore.z, s, aMore.w);   // under a drip: seconds since the drop fell in
  vWP = p; vQ = position.xy; vC = vec4(aHue.rgb * glint, power); vK = vec4(cell, cover, light, kind); vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = power < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * v;
}`;

const FRAG = /* glsl */ `
${SCENE_DEPTH}${ATLAS}
in vec2 vQ; in vec3 vWP; flat in vec4 vC; flat in vec4 vK; flat in vec2 vZ; flat in vec4 vM;
layout(location = 0) out vec4 outColor;
void main() {
  vec3 t = atlas(vK.x, vQ); float a = t.g * vC.a, low = kLow(vWP.y); vec3 c = vC.rgb * (0.25 + 1.1 * t.r), dir;
  float cover = vK.y;
  if (vK.w > 9.5) {          // a moth: four wings and a body
    vec2 q = vec2(abs(vQ.x), vQ.y); float up = length((q - vec2(0.46, 0.24)) * vec2(1.0, 1.55) + vec2(0.0, -q.x * 0.35)), lo = length((q - vec2(0.32, -0.32)) * vec2(1.25, 1.2)), body = length(q * vec2(5.5, 1.35));
    a = vC.a * max(max(1.0 - smoothstep(0.38, 0.48, up), 1.0 - smoothstep(0.30, 0.38, lo)), 1.0 - smoothstep(0.5, 0.62, body)); c = vC.rgb * (0.55 + 0.75 * smoothstep(0.1, 0.45, up)) * mix(0.35, 1.0, smoothstep(0.05, 0.16, q.x));
  } else if (vK.w > 8.5) { float r = dot(vQ, vQ); a = vC.a * (1.0 - smoothstep(0.35, 0.95, r)); c = vC.rgb * (0.7 + 0.5 * step(0.0, vQ.x + vQ.y)); }
  else if (vK.w > 7.5) {     // two rings that run outwards, each a light crest with a dark foot, and the churn in the middle
    vec2 m = vQ * vM.x, h; bool drip = vM.w > 0.5; float hw = drip ? 0.0 : vM.y * 0.8, R = vM.x - hw; h = vec2(sign(m.x) * max(abs(m.x) - hw, 0.0), m.y); float d = length(h), ang = atan(m.y * 1.6, m.x + 0.0001), wob = (kNoise2(vec2(cos(ang), sin(ang)) * 1.7 + vM.z * 30.0 + uTime * 0.5) - 0.5) * 0.14; d = d / R + wob * smoothstep(0.1, 0.5, d / R);
    float crest = 0.0, foot = 0.0;
    for (int i = 0; i < 2; i++) {
      float g = drip ? vM.y / 1.7 - float(i) * 0.17 : fract(uTime * 0.72 + vM.z + float(i) * 0.5);
      if (g < 0.0 || g > 1.0) continue;
      float at_ = 0.12 + 0.80 * sqrt(g), n = kNoise2(vec2(cos(ang), sin(ang)) * 2.6 + float(i) * 7.0 + vM.z * 90.0), w = mix(0.04, 0.085, g) * (0.45 + 1.1 * n), torn = smoothstep(0.30, 0.56, n + 0.22 * (1.0 - g)), life = pow(1.0 - g, 1.1) * smoothstep(0.0, 0.08, g) * torn;
      crest += life * (1.0 - smoothstep(w * 0.45, w, abs(d - at_))); foot += life * (1.0 - smoothstep(w * 0.5, w * 1.3, abs(d - at_ + w * 1.5)));
    }
    float churn = drip ? 0.0 : (1.0 - smoothstep(0.05, 0.34, d + (kNoise2(m * 17.0 + vec2(uTime * 1.9, -uTime * 1.3)) - 0.5) * 0.34)) * (0.55 + 0.45 * kNoise2(m * 24.0 - uTime * 2.0));
    crest = min(crest, 1.0); foot *= 1.0 - crest; float wet = 0.0;
    if (vM.w > 0.5 && vM.w < 1.5) wet = 0.80 * (1.0 - smoothstep(0.62, 0.74, length(vQ * vec2(0.85, 1.15)) + (kNoise2(vQ * 2.3 + vM.z * 20.0) - 0.5) * 0.45));      // a puddle of its own under the drip
    float all = max(max(crest * 0.72, foot * 0.50) * (drip ? 0.48 : 1.0), max(churn * 0.80, wet)); if (wet > 0.0) all = min(all, wet);
    c = mix(mix(vec3(0.045, 0.085, 0.10), vC.rgb * 0.62, churn), vC.rgb * mix(0.62, 1.0, kNoise2(m * 9.0 + vM.z * 40.0)), crest); a = all; cover = 1.0;
  } else if (vK.w > 6.5) {   // water stretches as it falls: first a sheet, then strands, then beads. f runs in seconds of fall, so every tear speeds up on its way down
    float y = 0.5 - 0.5 * vQ.y, sec = sqrt(y * vM.x / 4.9), f = (sec - uTime) * 5.0 + vM.z * 40.0, X = vQ.x * vM.y * 11.0 + vM.z * 70.0;
    float edge = 0.94 - 0.20 * y + (kNoise2(vec2(vM.z * 50.0 + sign(vQ.x) * 3.0, f * 0.8)) - 0.5) * 0.46, in_ = 1.0 - smoothstep(edge - 0.16, edge, abs(vQ.x) + 0.06);
    float strand = kNoise2(vec2(X * 0.9 + sin(f * 0.35) * 0.4, f * 0.30)), tear = kNoise2(vec2(X * 1.7 + 11.0, f * 1.15)), bead = kNoise2(vec2(X * 3.0 + 5.0, f * 3.0));
    float body = strand * 0.62 + tear * 0.38, need = mix(0.14, mix(0.44, 0.50, smoothstep(0.08, 0.2, vM.y)), smoothstep(0.02, 0.80, y)), k = smoothstep(need, need + 0.10, mix(body, body * 0.50 + bead * 0.52, smoothstep(0.30, 0.75, y)));
    a = in_ * k * smoothstep(0.0, 0.03, y) * mix(0.72, 0.92, y); float lit = smoothstep(0.51, 0.59, tear * 0.55 + strand * 0.25 + bead * 0.20 + 0.10 * y);
    c = mix(vC.rgb * vec3(0.36, 0.47, 0.52), vC.rgb * 1.02, lit * 0.85 + 0.15 * y);
  } else if (vK.w > 4.5) { float r = dot(vQ, vQ); a = vC.a * (vK.w > 5.5 ? exp(-r * 22.0) + 0.16 * exp(-r * 4.0) : exp(-r * 7.0)) * (1.0 - r) * step(r, 1.0); c = vC.rgb; }   // too small on screen for a painting
  if (a < 0.004) discard;
  if (vK.z > 0.5) {
    vec3 l;
    if (low > 0.5) l = kVolume(vWP, vec3(0.0), dir).rgb * 1.2 + uShaftColor * kShaft(vWP, vec3(-0.35, 0.80, 0.45), 0.0) * 0.8 + (vK.z < 1.5 ? uLoSky * 1.2 : vec3(0.0));
    else l = uSunColor * kKeyShadow(vWP, uSunDir, distance(vWP, cameraPosition), 0.1) + (vK.z < 1.5 ? uUpSky * 1.2 : vec3(0.0));
    c *= l;
  }
  vec3 through = kFog(vec3(1.0), vWP) - kFog(vec3(0.0), vWP);
  outColor = vec4(c * through * a, a * cover);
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

  /** Water over a lip: a torn curtain, two running rings where it lands and drops thrown up by it. `out` = away from the lip (level), `reach` = radius of the rings. */
  curtain(at: Vector3, out: Vector3, h: number, half: number, thrown: number, reach: number, drops: number): void {
    const s = this.r(), tx = out.z, tz = -out.x, x = at.x + out.x * thrown, z = at.z + out.z * thrown, y = at.y - h;
    this.rows.add([at.x, at.y, at.z, s], [h, 1, 0, 7], [0.86, 0.98, 1.0, half], [tx, tz, half, thrown]);
    this.rows.add([x, y + 0.02, z, s], [0, 1, 0, 8], [0.86, 0.97, 1.0, reach + half * 0.8], [tx, tz, half, 0]);
    for (let i = 0; i < drops; i++) this.rows.add([x, y, z, this.r()], [0, 0.20 + 0.16 * this.r(), this.r(), 9], [0.95, 1.05, 1.08, 0.014 + 0.012 * this.r()], [tx, tz, half * 0.7, 0]);
  }

  moths(at: Vector3, n: number, reach: number): void {
    for (let i = 0; i < n; i++) this.rows.add([at.x, at.y, at.z, this.r()], [0, 1, 0, 10], [1.0, 0.66, 0.34, 0.034 + 0.016 * this.r()], [reach, reach * 0.8, reach, 0]);
  }

  /** A slow drip into standing water: two rings run out, a few drops hop. `at` = where it lets go, `moment` = a time in seconds at which it lands, `own` = it has made its own small puddle. */
  ripple(at: Vector3, h: number, period: number, moment: number, reach: number, own: boolean, size = 0.03): void {
    const s = this.r(), hang = Math.max(period - Math.sqrt(h / 4.9) - 0.7, 0.05), ph = (((hang + Math.sqrt(h / 4.9) - moment) / period) % 1 + 1) % 1, hue: RGB = [0.72, 0.90, 0.95];
    this.rows.add([at.x, at.y - h + 0.018, at.z, s], [h, period, ph, 8], [...hue, reach], [1, 0, 0, own ? 1 : 2]);
    this.rows.add([at.x, at.y, at.z, s], [h, period, ph, 0], [...hue, size], [0, 0, 0, 0]);
    for (let i = 0; i < 4; i++) this.rows.add([at.x, at.y, at.z, this.r()], [h, period, ph, 2], [...hue, 0.018], [0, 0, 0, 0]);
  }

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
