/** Steam, smoke and mist: painted clumps that rise, widen and come apart stroke by stroke. */
import { Vector3, type Mesh, type Texture } from 'three';
import type { Ctx } from '../../core/types';
import { ATLAS, premultiplied, random, Rows, SCENE_DEPTH } from './common';

const VERT = /* glsl */ `
in vec4 aFrom;   // where it starts, own number
in vec4 aWay;    // where it goes, life in seconds
in vec4 aSize;   // first and last radius, strength, albedo
in vec4 aRun;    // place in the row 0..1, seconds between bursts (0 = steady), how much wind it catches, warmth
in vec4 aMore;   // glow of the fire below, how much the wind draws it out (1 = round)
out vec2 vQ; out vec3 vWP; flat out vec4 vP; flat out vec3 vG; flat out vec2 vL; flat out vec2 vZ;
void main() {
  float s = aFrom.w, turn = uTime / aWay.w + aRun.x, age = fract(turn), born = uTime - age * aWay.w, n = floor(turn), k = fract(s * 13.7 + n * 0.618);
  float burst = aRun.y > 0.0 ? 0.22 + 0.78 * smoothstep(-0.1, 0.55, sin(born * 6.2832 / aRun.y + s * 6.2832) + 0.35 * sin(born * 2.31 + s * 40.0)) : 0.8 + 0.2 * sin(born * 0.7 + s * 20.0);
  float out_ = 1.0 - pow(1.0 - age, 1.7);
  vec3 c = aFrom.xyz + aWay.xyz * out_;
  float a1 = k * 6.2832 + age * 2.2, loose = age * length(aWay.xyz);
  float stray = fract(k * 23.7 + s * 3.1);                                                 // every clump goes its own way, or they stand on each other like balls
  c += vec3(cos(a1), 0.25 * sin(a1 * 2.0), sin(a1)) * loose * (0.05 + 0.20 * stray);
  c.xz += uWind.xy * aRun.z * age * age * (0.8 + 0.3 * sin(uTime * 0.31 + s * 5.0));
  vec2 lead = normalize(aWay.xz + uWind.xy * aRun.z + 1e-4), bow = vec2(-lead.y, lead.x);   // a drawn-out plume bends to and fro, each in its own way
  float swing = aMore.w > 1.0 ? length(aWay.xz) * 0.30 : 0.0, ph = s * 40.0 - uTime * 0.16, bend = sin(age * (3.2 + 2.0 * s) + ph) - sin(ph), slope = cos(age * (3.2 + 2.0 * s) + ph) * (3.2 + 2.0 * s) * age;
  c.xz += bow * swing * age * bend;
  float r = mix(aSize.x, aSize.y, sqrt(age)) * (0.5 + 1.0 * k * k + 0.35 * stray);
  c += vec3(cos(k * 44.0), 0.5 * sin(k * 71.0), sin(k * 44.0)) * r * 0.62 * smoothstep(0.02, 0.22, age);        // off the axis by about half its own size: a column with holes, not a stack
  float ang = (k - 0.5) * 1.5 + (age - 0.5) * (s < 0.5 ? 0.7 : -0.7), flip = fract(k * 7.0) < 0.5 ? -1.0 : 1.0;
  vec4 v = viewMatrix * vec4(c, 1.0); vec2 q = mat2(cos(ang), sin(ang), -sin(ang), cos(ang)) * position.xy;
  if (aMore.w > 1.0) {   // drawn out along its way, so it reads as torn strokes
    vec2 a = (mat3(viewMatrix) * (aWay.xyz + vec3(uWind.x, 0.0, uWind.y) * aRun.z * age * 1.6 + vec3(bow.x, 0.0, bow.y) * swing * (bend + slope))).xy; float l = length(a) / max(length(aWay.xyz), 1e-3); a = l > 1e-3 ? normalize(a) : vec2(1.0, 0.0); ang *= 0.35;
    float s_ = mix(1.0, aMore.w, kSat(l * 1.4)); q = mat2(cos(ang), sin(ang), -sin(ang), cos(ang)) * position.xy; q = vec2(q.x * s_, q.y / sqrt(s_)); q = mat2(a, vec2(-a.y, a.x)) * q;
  }
  vG = aMore.rgb * (aWay.w > 40.0 ? 1.0 : pow(1.0 - age, 3.5));      // the slow veils of haze have a light of their own
  v.xy += q * r; vWP = c + (vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * q.x + vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) * q.y) * r;
  vQ = vec2(position.x * flip, position.y);
  float dist = -v.z;
  vP = vec4(floor(fract(k * 3.31 + s) * 8.0), age, aSize.z * (0.7 + 0.6 * fract(k * 11.0)) * burst * smoothstep(0.0, 0.10, age) * smoothstep(r * 0.4, r * 0.4 + 2.2, dist), r);
  vL = vec2(aSize.w, aRun.w); vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = vP.z < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * v;
}`;

const FRAG = /* glsl */ `
${SCENE_DEPTH}${ATLAS}
in vec2 vQ; in vec3 vWP; flat in vec4 vP; flat in vec2 vL; flat in vec2 vZ; flat in vec3 vG;
layout(location = 0) out vec4 outColor;
void main() {
  vec3 t = atlas(vP.x, vQ);
  float gone = mix(0.02, 0.86, pow(vP.y, 1.25)), a = t.g * smoothstep(gone, gone + 0.34, t.b) * vP.z * mix(smoothstep(1.0, 0.82, max(abs(vQ.x), abs(vQ.y))), kSat(1.0 - dot(vQ, vQ)), smoothstep(3.0, 7.0, vP.w));   // big veils thin out from their middle, or their cards would show     // strokes at the rim go first
  if (a < 0.006) discard;
  a *= kSat((sceneDist(ivec2(gl_FragCoord.xy), vZ) - 1.0 / gl_FragCoord.w) / (vP.w * 0.8));
  float low = kLow(vWP.y), v = mix(smoothstep(0.18, 0.78, t.r), 0.5, 0.34 + 0.38 * smoothstep(0.1, 0.8, vP.y)); vec3 dir, c;
  vec3 paint = mix(vec3(0.62, 0.72, 0.76), vec3(0.95, 0.80, 0.66), vL.y) * vL.x;
  if (low > 0.5) {
    // chimney smoke (no warmth of its own) stays grey over the lamps
    vec3 lamp = kVolume(vWP, vec3(0.0), dir).rgb; float much = kLuma(lamp); lamp = mix(lamp, vec3(much), mix(0.60, 0.18, kSat(vL.y * 5.0))) * mix(0.55, 1.15, kSat(vL.y * 5.0)) / (1.0 + 0.9 * much); float lit = kSat(0.5 + dot(vec3(vQ, 0.0) * 0.5, dir));
    float beam = kShaft(vWP, vec3(-0.35, 0.80, 0.45), (t.r - 0.5) * 0.6);
    c = paint * (mix(uLoShade * 0.9, uLoSky * 1.15 + uLoSide * 0.35, v) + lamp * (0.35 + 0.95 * v * (0.6 + 0.8 * lit)) + uShaftColor * beam * (0.15 + 0.6 * v));
  } else {
    float sun = kKeyShadow(vWP, uSunDir, distance(vWP, cameraPosition), 0.5);
    c = paint * (mix(uUpSide, uUpSky + uUpBounce * 0.5, v) + uSunColor * sun * (0.2 + 0.6 * v));
  }
  c += vG * (1.15 - 0.7 * v);      // the hearth shines into it from below
  outColor = vec4(kFog(c, vWP) * a, a);
}`;

/** One place where something rises. */
export interface Plume {
  at: Vector3; way: Vector3; life: number; from: number; to: number; power: number; albedo: number; count: number;
  /** seconds between bursts, 0 = steady */ burst?: number; wind?: number; warm?: number;
  /** light of the fire below it */ glow?: [number, number, number]; /** drawn out by the wind, 1 = round */ torn?: number;
}

export function makePuffs(ctx: Ctx, plumes: Plume[], atlas: Texture): Mesh {
  const rows = new Rows(['aFrom', 'aWay', 'aSize', 'aRun', 'aMore']), r = random(71);
  for (const p of plumes) {
    const s = r();
    for (let i = 0; i < p.count; i++) rows.add([p.at.x, p.at.y, p.at.z, s], [p.way.x, p.way.y, p.way.z, p.life], [p.from, p.to, p.power, p.albedo], [(i + 0.85 * r()) / p.count + s, p.burst ?? 0, p.wind ?? 0, p.warm ?? 0], [...(p.glow ?? [0, 0, 0]) as [number, number, number], p.torn ?? 1]);
  }
  const m = premultiplied(ctx.materials.createShader({ name: 'puffs', vertex: VERT, fragment: FRAG, transparent: true, depthWrite: false, uniforms: { uAtlas: { value: atlas } } }));
  return rows.shuffle(r).mesh('Puffs', null, m, 30);
}
