/**
 * Painted falling water. Every strand is a curved ribbon that follows the arc of the fall. The strokes are laid out in *falling time*
 * instead of metres: they start short at the lip and stretch out the faster the water gets, just as a painter pulls them longer.
 */
import { BufferAttribute, BufferGeometry, Group, Mesh, Vector3, type ShaderMaterial } from 'three';
import type { Ctx } from '../../core/types';

const HEAD = /* glsl */ `
uniform highp sampler2D uSceneDepth;
/** 0 where the card touches something solid, 1 when it is 'range' metres in front of it. */
float softEdge(vec2 z, float range) {
  float d = texelFetch(uSceneDepth, ivec2(gl_FragCoord.xy), 0).r;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    float a = z.y / (d + z.x), b = z.y / (gl_FragCoord.z + z.x);
  #else
    float a = z.y / (d * 2.0 - 1.0 + z.x), b = z.y / (gl_FragCoord.z * 2.0 - 1.0 + z.x);
  #endif
  return kSat((a - b) / range);
}
/** Water in the light of the world it is in: pale gold in the sun, lilac and teal in the shade, blue-green far below. */
vec3 paintWater(float value, float thick, float sun, float y) {
  vec3 deep = vec3(0.105, 0.235, 0.265), teal = vec3(0.270, 0.405, 0.430), foam = vec3(0.84, 0.86, 0.85);
  vec3 c = mix(mix(deep, teal, smoothstep(0.12, 0.42, value)), foam, smoothstep(0.42, 0.78, value) * (1.0 - 0.35 * thick));
  vec3 up = c * mix(vec3(0.60, 0.59, 0.80), vec3(1.36, 1.14, 0.86), sun);
  vec3 down = c * vec3(0.17, 0.30, 0.32);
  return mix(up, down, kLow(y));
}
`;

const FALL_VERT = /* glsl */ `
in vec4 aFlow;   // across 0..1, metres fallen since the source, own number, how solid the strand is here
in vec2 aSpan;   // width in metres, falling time
out vec4 vFlow; out vec2 vSpan; out vec3 vWP; out vec3 vN; flat out vec2 vZ;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  float loose = smoothstep(6.0, 90.0, aFlow.y);
  wp.xyz += kWind(wp.xyz, loose, 0.0, aFlow.z) * 1.6;
  vFlow = aFlow; vSpan = aSpan; vWP = wp.xyz; vN = normal; vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const FALL_FRAG = /* glsl */ `
in vec4 vFlow; in vec2 vSpan; in vec3 vWP; in vec3 vN; flat in vec2 vZ;
layout(location = 0) out vec4 outColor;
void main() {
  float dist = distance(cameraPosition, vWP), x = (vFlow.x - 0.5) * vSpan.x, fallen = vFlow.y, id = vFlow.z * 37.0, tau = vSpan.y;
  float far = kSat(dist / 220.0);
  // three layers of strokes at their own speeds; far away only the broad ones are left
  x *= mix(1.0, 0.5, far);
  float wob = (kNoise2(vec2(tau * 1.1 - uTime * 0.9, id)) - 0.5) * 0.7;
  float a = kNoise2(vec2((x + wob) * 1.25 + id, tau * 0.55 - uTime * 0.60));
  float b = kNoise2(vec2((x - wob * 0.6) * 3.4 + id * 1.7, tau * 0.85 - uTime * 0.95));
  float c = kNoise2(vec2(x * 8.0 + id * 2.3, tau * 1.3 - uTime * 1.5));
  vec4 br = texture(uBrush, vec2(x * 0.34 + id, tau * 0.30 - uTime * 0.33));
  float strokes = a * 0.46 + b * mix(0.34, 0.26, far) + c * mix(0.20, 0.08, far) + (br.r - 0.5) * 0.34;
  float side = abs(vFlow.x * 2.0 - 1.0);
  // the sheet is whole at the lip, opens into bundles, then threads, then nothing
  float open = 1.0 - vFlow.w;
  float hold = side * side * 0.62 + open * 0.86 - 0.22 + (br.g - 0.5) * 0.16;
  float body = smoothstep(hold - 0.02, hold + 0.16 + 0.18 * open, strokes + 0.10 * (1.0 - side));
  float veil = (1.0 - side * side) * mix(0.55, 0.20, open) * smoothstep(1.0, 0.72, open) * smoothstep(0.18, 0.55, a + (br.g - 0.5) * 0.3);
  float alpha = max(body * mix(0.97, 0.62, open), veil);
  alpha *= smoothstep(0.0, 0.12, vFlow.w) * softEdge(vZ, 0.8);
  vec3 look = normalize(cameraPosition - vWP); alpha *= smoothstep(0.04, 0.30, abs(dot(normalize(cross(dFdx(vWP), dFdy(vWP))), look)));   // a ribbon seen from its edge is a line of dots
  if (alpha < 0.012) discard;
  vec3 toCam = normalize(cameraPosition - vWP), n = normalize(vN); n *= sign(dot(n, toCam) + 1e-4);
  float j = br.r - 0.5, sun = kKeyShadow(vWP + n * 0.5, uSunDir, dist, 0.4);
  sun = smoothstep(0.15, 0.85, sun + j * 0.4) * (0.45 + 0.55 * smoothstep(-0.25, 0.45, dot(n, uSunDir) + j * 0.3)) * (1.0 - uWorldMix * 0.5);
  float foamy = strokes * 1.02 - 0.10 + 0.30 * smoothstep(0.35, 1.0, open) + 0.16 * smoothstep(0.55, 0.95, side) + 0.35 * exp(-pow(abs(fallen - 9.5) / 1.6, 2.0));
  float thick = (1.0 - side) * vFlow.w * smoothstep(9.0, 1.0, fallen);
  float glint = smoothstep(0.66, 0.74, b * 0.6 + br.r * 0.45) * sun * smoothstep(0.3, 0.8, vFlow.w);
  vec3 col = paintWater(foamy, thick, sun, vWP.y) + vec3(0.75, 0.58, 0.32) * glint * (1.0 - kLow(vWP.y));
  outColor = vec4(kFog(col, vWP), alpha);
}`;

const MIST_VERT = /* glsl */ `
in vec4 aPuff;   // corner x, y, size, own number
in vec3 aMove;   // drift per life, life in seconds, strength
out vec3 vWP; out vec4 vPuff; flat out float vA; flat out float vVeil; flat out vec2 vZ;
void main() {
  float life = fract(uTime / aMove.y + aPuff.w), s = aPuff.z * (0.62 + 0.75 * life);
  vec3 c = position + vec3(uWind.x, 0.0, uWind.y) * life * aMove.x + vec3(sin(aPuff.w * 40.0), 0.0, cos(aPuff.w * 40.0)) * life * aMove.x * 0.4; c.y += (0.35 - life) * aMove.x * 0.35;
  vec3 v = normalize(cameraPosition - c), r = normalize(cross(vec3(0.0, 1.0, 0.0), v) + vec3(1e-4, 0.0, 0.0)), u = cross(v, r);
  // small ones are spray and turn; big ones are veils: tall, thin, all leaning the way the wind goes
  float veil = smoothstep(4.0, 6.0, aPuff.z), a = mix(aPuff.w * 6.28 + life * 0.5, sin(aPuff.w * 40.0) * 0.16, veil), lean = dot(vec3(uWind.x, 0.0, uWind.y), r) * 0.55 * veil;
  vec2 q = mat2(cos(a), sin(a), -sin(a), cos(a)) * (aPuff.xy * mix(vec2(1.0), vec2(0.42, 1.5), veil)); q.x -= lean * q.y;
  vWP = c + (r * q.x + u * q.y) * s; vPuff = vec4(aPuff.xy, aPuff.w, life); vVeil = veil; vA = aMove.z * smoothstep(0.0, 0.22, life) * (1.0 - smoothstep(0.5, 1.0, life)) * smoothstep(4.0, 22.0, distance(cameraPosition, c));
  vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWP, 1.0);
}`;
const MIST_FRAG = /* glsl */ `
in vec3 vWP; in vec4 vPuff; flat in float vA; flat in float vVeil; flat in vec2 vZ; layout(location = 0) out vec4 outColor;
void main() {
  float r = length(vPuff.xy), id = vPuff.z * 19.0;
  vec4 br = texture(uBrush, vPuff.xy * 0.42 + id);
  float bend = (kNoise2(vec2(vPuff.y * 1.4 + id, id)) - 0.5) * 0.7;
  vec2 g = mix(vPuff.xy * 2.1, vec2((vPuff.x + bend) * 4.6, vPuff.y * 0.9 - vPuff.w * 0.9), vVeil);   // threads that run down the veil
  float puff = kNoise2(g + id + vPuff.w * 0.8) * 0.6 + kNoise2(g * 2.1 - id) * 0.25 + br.r * 0.30;
  float a = smoothstep(mix(0.18, 0.34, vVeil), mix(0.80, 0.86, vVeil), (1.0 - r) * mix(0.55 + 0.95 * puff, 2.0 * puff, vVeil)) * vA * softEdge(vZ, 5.0) * (1.0 - 0.6 * uWorldMix);
  if (a < 0.006) discard;
  float sun = smoothstep(0.2, 0.8, kKeyShadow(vWP, uSunDir, distance(cameraPosition, vWP), 0.6) + (br.r - 0.5) * 0.5) * (1.0 - uWorldMix * 0.4);
  outColor = vec4(kFog(paintWater(0.62 + 0.25 * puff, 0.0, sun * (0.6 + 0.4 * puff), vWP.y), vWP), a);
}`;

/** Still or gently moving water: fountain bowls, the stream, pools in other builders' models (Blender material "water"). */
const POOL_VERT = /* glsl */ `
in vec4 aPaint; out vec3 vWP; centroid out vec3 vN; centroid out float vAo;
void main() { vec4 wp = modelMatrix * vec4(position, 1.0); vWP = wp.xyz; vN = normalize(mat3(modelMatrix) * normal); vAo = aPaint.r; gl_Position = projectionMatrix * viewMatrix * wp; }`;
const POOL_FRAG = /* glsl */ `
in vec3 vWP; centroid in vec3 vN; centroid in float vAo; uniform vec2 uFlow; layout(location = 0) out vec4 outColor;
void main() {
  float dist = distance(cameraPosition, vWP), speed = length(uFlow), low = kLow(vWP.y); vec3 V = normalize(cameraPosition - vWP);
  // strokes lie across the line of sight on still water, and along the current on a stream
  vec2 along = speed > 0.01 ? uFlow / speed : normalize(vec2(-V.z, V.x) + vec2(1e-4, 0.0)); vec2 across = vec2(-along.y, along.x), p = vWP.xz - uFlow * uTime, q = vec2(dot(p, along), dot(p, across));
  vec4 br = texture(uBrush, q * vec2(0.20, 0.62) + 0.013 * uTime);
  float drift = uTime * 0.10, bow = (kNoise2(q * vec2(0.35, 0.5) + 4.0) - 0.5) * 0.9;
  // long pale strokes in loose groups, never on more than about a seventh of the surface
  float row = kNoise2(vec2(q.x * 0.55 + 9.0, (q.y + bow * 0.4) * 5.5 + drift)), group = kNoise2(vec2(q.x * 0.30 - drift * 0.5, q.y * 0.75 + 31.0));
  float stroke = smoothstep(0.66, 0.74, row * 0.80 + group * 0.34 + (br.r - 0.5) * 0.22) * smoothstep(0.35, 0.62, group);
  if (speed > 0.01) {   // running water: two or three long pale strokes with the current
    float lane = kNoise2(vec2(q.x * 0.13 + 3.0, (q.y + bow * 0.25) * 1.7 + 0.6)), fray = (br.r - 0.5) * 0.16;
    stroke = smoothstep(0.60, 0.67, lane + fray); row = lane;
  }
  float dark = smoothstep(0.60, 0.72, kNoise2(vec2(q.x * 0.42 + 50.0, (q.y + bow * 0.4) * 3.4 - drift)) + (br.g - 0.5) * 0.18);   // a few deeper strokes between them
  vec3 n = normalize(vN + vec3(along.x, 0.0, along.y) * (br.b - 0.5) * 0.06 + vec3(across.x, 0.0, across.y) * ((br.a - 0.5) * 0.16 + (row - 0.5) * 0.10));
  float fres = pow(1.0 - kSat(dot(normalize(vN), V)), 2.2) * (1.0 - 0.65 * min(speed, 1.0));
  float sun = kKeyShadow(vWP + vN * 0.05, vN, dist, 0.1); sun = smoothstep(0.15, 0.85, sun + (br.r - 0.5) * 0.4);
  // #24545C is the base; the sky lies on it as one soft gradient, lighter and warmer towards the far edge
  vec3 deep = vec3(0.0176, 0.0887, 0.1070), base = mix(deep * 2.9, deep * 3.6, sun), sky = mix(vec3(0.30, 0.52, 0.52), vec3(0.92, 0.84, 0.62), smoothstep(0.22, 0.75, fres + (br.g - 0.5) * 0.08));
  if (speed > 0.01) base = mix(vec3(0.085, 0.150, 0.185), vec3(0.190, 0.300, 0.310), sun);   // running water has the colours of the fall it feeds
  vec3 up = mix(base, sky, kSat(0.10 + 0.85 * fres)); up *= 1.0 - 0.24 * dark;
  up = mix(up, mix(vec3(0.46, 0.62, 0.66), vec3(1.0, 0.92, 0.72), sun), stroke * mix(0.55, 0.70, sun));
  float steep = smoothstep(0.92, 0.60, normalize(vN).y) * min(speed, 1.0);   // where the stream bends over the sill it turns pale
  up = mix(up, mix(vec3(0.42, 0.50, 0.58), vec3(0.95, 0.90, 0.76), sun), steep * smoothstep(0.30, 0.62, kNoise2(vec2(q.x * 0.3, q.y * 2.4)) + (br.r - 0.5) * 0.3) * 0.7);
  vec3 down = mix(vec3(0.012, 0.034, 0.040), vec3(0.09, 0.17, 0.17), kSat(0.08 + fres * 0.8)) * (1.0 - 0.2 * dark) + vec3(0.05, 0.10, 0.10) * stroke;
  vec3 c = mix(up, down, low);
  float rim = smoothstep(0.30, 0.86, vAo + (br.r - 0.5) * 0.16); c *= mix(vec3(0.40, 0.44, 0.56), vec3(1.0), rim);   // the stone edge lies on the water as a dark band
  float g = smoothstep(0.93, 0.985, dot(reflect(-V, n), uSunDir) + (br.r - 0.5) * 0.08) * sun * (1.0 - low);
  outColor = vec4(kFog(c + vec3(1.6, 1.25, 0.75) * g, vWP), 1.0);
}`;

/** Where the wind carries falling water. Must point the same way as uWind. */
const LEE = new Vector3(0.86, 0, 0.5).normalize();

interface Strand { at: Vector3; out: Vector3; speed: number; width: number; spread: number; from: number; length: number; solid: number; seed: number; curl: number; whole?: boolean; /** metres the wind has carried the end of this strand */ drift?: number; /** falls without a rock shelf: stays broad for the first half, then tears */ veil?: boolean }

export class Water {
  private fall!: ShaderMaterial;
  private mist!: ShaderMaterial;
  private stream!: ShaderMaterial;

  load(ctx: Ctx): void {
    const pool = ctx.materials.createShader({ name: 'water', vertex: POOL_VERT, fragment: `${HEAD}\n${POOL_FRAG}`, uniforms: { uFlow: { value: [0, 0] } } });
    this.stream = ctx.materials.createShader({ name: 'stream', vertex: POOL_VERT, fragment: `${HEAD}\n${POOL_FRAG}`, uniforms: { uFlow: { value: [0.12, 1.5] } } });
    this.fall = ctx.materials.createShader({ name: 'waterfall', vertex: FALL_VERT, fragment: `${HEAD}\n${FALL_FRAG}`, transparent: true, depthWrite: false, doubleSided: true });
    this.mist = ctx.materials.createShader({ name: 'waterfall-mist', vertex: MIST_VERT, fragment: `${HEAD}\n${MIST_FRAG}`, transparent: true, depthWrite: false, doubleSided: true });
    ctx.assets.provide('water', pool);
  }

  init(ctx: Ctx): void {
    const group = new Group(); group.name = 'islands-water';
    ctx.layout.waterfalls.forEach((w, k) => {
      const home = ctx.layout.islands.find((i) => i.id === (w.id === 'abbeyFall' ? 'abbey' : 'hero'))!, top = new Vector3(...w.top);
      const out = w.id === 'gateFall' ? new Vector3(0.05, 0, 1).normalize() : new Vector3(top.x - home.pos[0], 0, top.z - home.pos[2]).normalize().multiplyScalar(0.75).add(new Vector3(0, 0, 0.8)).normalize(), side = new Vector3(out.z, 0, -out.x);
      const gate = w.id === 'gateFall', S: Strand[] = [], W = w.width, D = w.drop, p = (s: number, y: number, o: number) => top.clone().addScaledVector(side, s * W).addScaledVector(out, o).setY(top.y + y);
      const shelf = w.id === 'gateFall' ? 9 : 0, lip = w.id === 'gateFall' ? 0.96 : 0.2;
      if (!gate) this.veils(S, p, out, side, D, k);
      if (gate) S.push({ at: p(0, lip, 0.55), out, speed: 1.75, width: W * 0.76, spread: 0.12, from: 0, length: shelf ? shelf + 0.6 : D * 0.9, solid: 1, seed: 0.13 + k, curl: 0.5, whole: shelf > 0 }, { at: p(0.03, lip - 0.06, 0.40), out, speed: 1.6, width: W * 0.66, spread: 0.10, from: 0, length: shelf ? shelf + 0.4 : D * 0.6, solid: 0.9, seed: 0.57 + k, curl: 0.35, whole: shelf > 0 });
      const edge = shelf ? 4.9 : 0.4, y0 = shelf ? -shelf + 0.5 : -1;
      // unequal strands: one carries most of the water, the thin ones break up first
      if (gate) ([[-0.06, 0.62, 1.0, 1.0, 3.3], [0.40, 0.34, 0.72, 0.9, 3.9], [-0.55, 0.26, 0.60, 0.85, 2.7], [0.78, 0.16, 0.40, 0.75, 4.4], [0.16, 0.5, 0.86, 0.62, 2.2], [-0.30, 0.18, 0.48, 0.8, 4.6]] as const).forEach(([s, wd, len, solid, speed], i) => S.push({ at: p(s, y0 + (i % 3) * 0.25, edge - Math.abs(s) * 1.1), out: out.clone().addScaledVector(side, s * 0.22).normalize(), speed, width: W * wd * 1.25, spread: 0.030 + 0.012 * i, from: shelf, length: (D - shelf) * len, solid, seed: 0.21 * i + 0.9 + k, curl: 0.7, drift: 2 + 2.6 * i }));
      // veils that peel off lower down, each carried further than the one before, and lose themselves
      if (gate) ([[0.18, 0.28, 0.40, 0.50, 7], [-0.22, 0.40, 0.34, 0.42, 11], [0.45, 0.50, 0.32, 0.36, 16], [0.05, 0.60, 0.28, 0.30, 21]] as const).forEach(([s, start, len, solid, drift], i) => S.push({ at: p(s, -D * start * 0.8, edge + 1.2 + 6 * start), out: out.clone().addScaledVector(side, s * 0.3).normalize(), speed: 1.2, width: W * (0.7 + 0.25 * i), spread: 0.07, from: D * start * 0.8, length: D * len, solid, seed: 0.37 * i + 0.45 + k, curl: 0.5, drift }));
      group.add(this.ribbons(S, w.id));
      const puffs: [Vector3, number, number, number, number][] = [];
      if (shelf) for (let i = 0; i < 16; i++) puffs.push([p(((i * 0.37) % 1) * 1.5 - 0.75, -shelf + 0.3 + (i % 3) * 0.6, 3.0 + (i % 4) * 0.9), 2.0 + (i % 3) * 0.9, 3, 5 + (i % 4), 0.75]);
      if (!gate) for (let i = 0; i < 9; i++) puffs.push([p(((i * 0.618) % 1 - 0.5) * 2.4, -D * (0.42 + 0.055 * i), 4 + i * 0.5).addScaledVector(LEE, 2 + i * 0.9), 6 + 0.8 * i, 6, 14 + (i % 4) * 2, 0.42 - 0.025 * i]);
      else for (let i = 0; i < 11; i++) {   // along the path of the veils, torn and thin
        const f = 0.30 + 0.62 * (i / 10), y = D * f, away = (5 + 13 * ((i * 0.618) % 1)) * Math.max(0, (y - 14) / 100) ** 1.5;
        puffs.push([p(((i * 0.37) % 1 - 0.5) * 1.4, -y, 5 + 7 * f).addScaledVector(LEE, away), 6.5 + 7 * f, 7, 15 + (i % 5) * 2, 0.34 - 0.18 * f]);
      }
      group.add(this.puffs(puffs, w.id));
      ctx.sockets.push({ name: `SKT_sound_waterfall_${k}`, kind: 'sound', detail: 'waterfall', position: p(0, -shelf, 2), up: new Vector3(0, 1, 0), forward: out.clone(), scale: 1, source: 'islands', extras: { radius: w.width * 12 } });
      [[shelf || 4, 1], [D * 0.75, 2]].forEach(([y, s], i) => ctx.sockets.push({ name: `SKT_mist_fall_${k * 2 + i}`, kind: 'mist', detail: 'fall', position: p(0, -y, 4 + i * 8), up: new Vector3(0, 1, 0), forward: out.clone(), scale: s, source: 'islands', extras: {} }));
    });
    group.add(this.bed());
    ctx.scene.add(group);
  }

  /** The falls at the sides: four broad veils that leave the lip next to each other, widen, tear and drift away as mist. */
  private veils(S: Strand[], p: (s: number, y: number, o: number) => Vector3, out: Vector3, side: Vector3, D: number, k: number): void {
    // place on the lip in metres, width, how far it falls (part of the drop), how solid, speed, drift
    ([[-2.3, 1.5, 0.62, 0.95, 1.5, 5], [-0.3, 2.5, 0.86, 1.0, 2.1, 7], [1.9, 1.9, 0.72, 0.98, 1.7, 9], [3.5, 1.0, 0.46, 0.85, 2.5, 5]] as const).forEach(([x, width, len, solid, speed, drift], i) =>
      S.push({ at: p(0, 0.25 - 0.12 * (i % 2), -0.5).addScaledVector(side, x), out: out.clone().addScaledVector(side, x * 0.05).normalize(), speed, width, spread: 0.028 + 0.006 * i, from: 0, length: D * len, solid, seed: 0.31 * i + 0.17 + k, curl: 0.8, drift, veil: true }));
  }

  /** The stream from the culvert over the sill: one sheet in a stone channel, its end bends down as a tongue, just behind the first metre of the fall. */
  private bed(): Mesh {
    const flat = 14, bend = 8, n = flat + bend, m = 9, pos: number[] = [], nor: number[] = [], paint: number[] = [], idx: number[] = [];
    for (let i = 0; i <= n; i++) for (let j = 0; j < m; j++) {
      const u = (j / (m - 1)) * 2 - 1, f = Math.min(i / flat, 1), t = Math.max(0, i - flat) / bend * 0.62, fray = 1 + 0.22 * Math.sin(j * 2.4 + 1);   // t = falling time
      const z = 61.8 + f * 6.75 + 1.7 * t * fray, w = 1.80 + 0.12 * Math.sin(z * 1.9) + 0.22 * f * f + 0.5 * t, y = 299.50 - 0.10 * f - 0.07 * Math.max(0, f - 0.7) - 4.5 * (t * fray) ** 2 + 0.05 * (1 - u * u);
      pos.push(22 + u * w + 0.12 * Math.sin(z * 0.9), y, z); nor.push(u * 0.12, 1, 5.3 * t); paint.push(1 - 0.55 * Math.abs(u) ** 6, 0, 0.5, 0);
      if (i < n && j < m - 1) { const a = i * m + j; idx.push(a, a + m, a + 1, a + 1, a + m, a + m + 1); }
    }
    const g = new BufferGeometry(); ([['position', pos, 3], ['normal', nor, 3], ['aPaint', paint, 4]] as const).forEach(([k, v, s]) => g.setAttribute(k, new BufferAttribute(new Float32Array(v), s))); g.setIndex(idx);
    const mesh = new Mesh(g, this.stream); mesh.name = 'ISL_Stream'; return mesh;
  }

  private ribbons(strands: Strand[], name: string): Mesh {
    const COL = 9, pos: number[] = [], nor: number[] = [], flow: number[] = [], span: number[] = [], idx: number[] = [], G = 9.0;
    for (const s of strands) {
      const rows = Math.max(12, Math.round(s.length / 3.2)), base = pos.length / 3, side = new Vector3(s.out.z, 0, -s.out.x), t0 = Math.sqrt((2 * s.from) / G);
      for (let i = s.from ? -3 : 0; i <= rows; i++) {   // rows below 0 run over the rock shelf before the water drops again
        const back = Math.max(0, -i) * 0.95, f = (Math.max(i, 0) / rows) ** 1.35, y = s.length * f, t = Math.sqrt((2 * y) / G + (s.from ? 0.04 : 0)), run = s.speed * Math.min(t, 1.3 + 0.35 * t), w = s.width * (1 + s.spread * y / Math.max(s.width, 1) * 1.6) * (i <= 0 ? 0.94 : 1);
        const lean = 0.35 * Math.sin(s.seed * 9 + y * 0.06) * Math.min(y / 25, 1.6), fade = s.solid * (s.veil ? 1 - 0.30 * f - 0.70 * Math.max(0, (f - 0.35) / 0.65) ** 1.5 : s.whole ? 1 - 0.35 * f * f : (1 - Math.max(0, (f - 0.10) / 0.90)) ** 0.85 * (i === -3 ? 0.1 : 1)) * (s.from > 12 ? Math.min(1, Math.max(0, f) / 0.22) : 1);
        for (let j = 0; j < COL; j++) {
          const u = j / (COL - 1), q = u * 2 - 1, bulge = s.curl * (1 - q * q) * Math.min(w * 0.2, 1.6);
          const p = s.at.clone().addScaledVector(side, q * w / 2 + lean).addScaledVector(s.out, run + bulge * (back ? 0.3 : 1) - back); p.y -= y - back * 0.12;
          if (s.drift) { const h = Math.max(0, (s.from + y - 14) / 100), sway = 1 + 0.18 * Math.sin(y * 0.05 + s.seed * 20); p.addScaledVector(LEE, (s.from > 12 ? 5 * h ** 1.5 + s.drift * (y / s.length) ** 1.5 : s.drift * h ** 1.5) * sway); }
          const nn = s.out.clone().addScaledVector(side, q * s.curl * 1.1); nn.y = i < 3 && !s.from ? 1 - i * 0.3 : back ? 1.6 : 0.12; nn.normalize();
          pos.push(p.x, p.y, p.z); nor.push(nn.x, nn.y, nn.z); flow.push(u, (s.whole || s.from || s.veil ? 0 : 12) + s.from + y - back, s.seed % 1, fade); span.push(w, t0 + t - back * 0.14);
          if (i < rows && j < COL - 1) { const a = base + (i + (s.from ? 3 : 0)) * COL + j; idx.push(a, a + COL, a + 1, a + 1, a + COL, a + COL + 1); }
        }
      }
    }
    const g = new BufferGeometry();
    ([['position', pos, 3], ['normal', nor, 3], ['aFlow', flow, 4], ['aSpan', span, 2]] as const).forEach(([n, a, k]) => g.setAttribute(n, new BufferAttribute(new Float32Array(a), k)));
    g.setIndex(idx); const m = new Mesh(g, this.fall); m.name = `ISL_Fall_${name}`; m.renderOrder = 2; return m;
  }

  /** centre, size, drift in metres, life in seconds, strength */
  private puffs(list: [Vector3, number, number, number, number][], name: string): Mesh {
    const pos: number[] = [], puff: number[] = [], move: number[] = [], idx: number[] = [];
    list.forEach(([c, size, drift, life, power], i) => {
      for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(c.x, c.y, c.z); puff.push(x, y, size, (i * 0.7548) % 1); move.push(drift, life, power); }
      const a = i * 4; idx.push(a, a + 1, a + 2, a, a + 2, a + 3);
    });
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('aPuff', new BufferAttribute(new Float32Array(puff), 4)); g.setAttribute('aMove', new BufferAttribute(new Float32Array(move), 3)); g.setIndex(idx);
    const m = new Mesh(g, this.mist); m.name = `ISL_Mist_${name}`; m.renderOrder = 3; g.computeBoundingSphere(); g.boundingSphere!.radius += 30; return m;
  }
}
