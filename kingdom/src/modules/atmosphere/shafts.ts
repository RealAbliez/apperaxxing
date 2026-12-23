/** The few sunbeams that reach the Lees: one soft ribbon per beam that always turns its broad side to the camera, plus drifting dust. */
import { BufferAttribute, DynamicDrawUsage, Group, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, Vector3, type BufferGeometry } from 'three';
import type { Ctx } from '../../core/types';
import { K_CLOUD } from './cloudglsl';

const BEAM_VERT = /* glsl */ `
in vec4 aTop, aBottom;
out vec2 vQ; out vec3 vWP; flat out vec2 vZ; flat out vec3 vInfo;
void main() {
  vec3 ax = aBottom.xyz - aTop.xyz; float len = length(ax); ax /= len;
  float h = position.y, r = mix(aTop.w, aBottom.w, h); vec3 c = aTop.xyz + ax * h * len;
  vec3 v = normalize(cameraPosition - c), side = cross(ax, v); float turn = length(side); side /= max(turn, 1e-3);
  vWP = c + side * position.x * 2.0 * r * 1.15; vQ = vec2(position.x * 2.0, h);
  vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]); vInfo = vec3(smoothstep(0.14, mix(0.45, 0.80, smoothstep(150.0, 215.0, cameraPosition.y)), turn), r, float(gl_InstanceID));
  gl_Position = projectionMatrix * viewMatrix * vec4(vWP, 1.0);
}`;
const BEAM_FRAG = /* glsl */ `
in vec2 vQ; in vec3 vWP; flat in vec2 vZ; flat in vec3 vInfo; layout(location = 0) out vec4 outColor;
uniform float uBeam;
void main() {
  float above = smoothstep(150.0, 215.0, cameraPosition.y);   // from the bridges only the landing light shows, never a stick with an end
  float x = abs(vQ.x), core = 1.0 - x * x; core *= core;
  // a beam is a bundle of rays: broad brushed streaks along it, sliding very slowly
  float t = uTime * 0.012 + vInfo.z * 3.7;
  float s = kNoise2(vec2(vQ.x * 3.2 + t, vInfo.z * 9.0 + vQ.y * 0.7)) * 0.65 + kNoise2(vec2(vQ.x * 8.5 - t * 1.7, vQ.y * 1.5)) * 0.35;
  float mist = 0.72 + 0.5 * kNoise3(vWP * 0.085 + vec3(uTime * 0.05, uTime * 0.02, 0.0));
  float a = core * (0.25 + 1.05 * smoothstep(0.22, 0.78, s)) * mist * mix(smoothstep(0.0, 0.34, vQ.y), smoothstep(0.50, 0.95, vQ.y) * 0.26, above) * (1.0 - smoothstep(0.93, 1.0, vQ.y)) * vInfo.x;
  a *= kSoft(vZ, vInfo.y * 0.8) * smoothstep(1.5, 14.0, distance(vWP, cameraPosition));
  float haze = 0.45 + 0.75 * smoothstep(0.15, 1.0, vQ.y);                 // brighter where the haze is thick
  outColor = vec4(uShaftColor * a * haze * uBeam, 1.0);
}`;
const DUST_VERT = /* glsl */ `
in vec4 aSeed;      // along the beam, angle, radius, own number
in vec4 aTop, aBottom;
out float vA; out vec2 vQ;
void main() {
  vec3 ax = aBottom.xyz - aTop.xyz; float len = length(ax); ax /= len; vec3 s = normalize(cross(ax, vec3(0.0, 0.0, 1.0))), u = cross(s, ax);
  float h = fract(aSeed.x + uTime * 0.0035 * (0.5 + aSeed.w)), r = mix(aTop.w, aBottom.w, h) * sqrt(aSeed.z) * 0.85, a = aSeed.y * 6.2831 + uTime * 0.03 * (aSeed.w - 0.5);
  vec3 c = mix(aTop.xyz, aBottom.xyz, h) + (s * cos(a) + u * sin(a)) * r + vec3(sin(uTime * 0.31 + aSeed.w * 40.0), sin(uTime * 0.23 + aSeed.y * 40.0), cos(uTime * 0.27 + aSeed.w * 23.0)) * 0.35;
  vec4 p = viewMatrix * vec4(c, 1.0); float d = -p.z, size = clamp(0.018 + 0.03 * aSeed.w, d * 0.0011, d * 0.0030);      // never a disc in front of the eye
  p.xy += position.xy * vec2(1.0, 1.0) * size * 2.0 - vec2(0.0, size); vQ = position.xy * 2.0 - vec2(0.0, 1.0);
  vA = smoothstep(1.2, 4.0, d) * (1.0 - smoothstep(30.0, 55.0, d)) * (0.35 + 0.65 * sin(uTime * (0.5 + aSeed.w) + aSeed.y * 50.0) * 0.5 + 0.3) * smoothstep(0.0, 0.1, h);
  gl_Position = vA < 0.01 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * p;
}`;
const DUST_FRAG = /* glsl */ `
in float vA; in vec2 vQ; layout(location = 0) out vec4 outColor; uniform float uBeam;
void main() { float d = 1.0 - dot(vQ, vQ); if (d <= 0.0) discard; outColor = vec4(uShaftColor * d * vA * 1.3 * uBeam, 1.0); }`;

export class Sunbeams {
  readonly group = new Group();
  readonly strength = { value: 0.13 };
  private readonly dust: InstancedBufferGeometry;
  private readonly motes = 520;

  constructor(ctx: Ctx) {
    const { shafts } = ctx.layout, n = shafts.length, quad = (): InstancedBufferGeometry => {
      const g = new InstancedBufferGeometry();
      g.setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g;
    };
    const ends = (count: number, pick: (i: number) => number): [Float32Array, Float32Array] => {
      const a = new Float32Array(count * 4), b = new Float32Array(count * 4);
      for (let i = 0; i < count; i++) { const s = shafts[pick(i)]; a.set([...s.top, s.r0], i * 4); b.set([...s.bottom, s.r1], i * 4); }
      return [a, b];
    };
    const add = (g: BufferGeometry, name: string, vertex: string, fragment: string, order: number): void => {
      const m = new Mesh(g, ctx.materials.createShader({ name, vertex, fragment: `${K_CLOUD}\n${fragment}`, uniforms: { uBeam: this.strength }, additive: true, transparent: true, depthWrite: false, doubleSided: true }));
      m.frustumCulled = false; m.renderOrder = order; m.matrixAutoUpdate = false; this.group.add(m);
    };
    const beams = quad(), [t, b] = ends(n, (i) => i); beams.setAttribute('aTop', new InstancedBufferAttribute(t, 4)); beams.setAttribute('aBottom', new InstancedBufferAttribute(b, 4)); beams.instanceCount = n;
    add(beams, 'sunbeams', BEAM_VERT, BEAM_FRAG, 20);
    this.dust = quad(); const [dt, db] = ends(this.motes * n, (i) => i % n), seed = new Float32Array(this.motes * n * 4); let q = 9;
    for (let i = 0; i < seed.length; i++) { q = (q * 16807) % 2147483647; seed[i] = q / 2147483647; }
    this.dust.setAttribute('aTop', new InstancedBufferAttribute(dt, 4)); this.dust.setAttribute('aBottom', new InstancedBufferAttribute(db, 4)); this.dust.setAttribute('aSeed', new InstancedBufferAttribute(seed, 4).setUsage(DynamicDrawUsage));
    add(this.dust, 'dust', DUST_VERT, DUST_FRAG, 21);
    this.setQuality(ctx); this.group.name = 'sunbeams';
  }

  setQuality(ctx: Ctx): void { this.dust.instanceCount = Math.round(this.motes * ctx.layout.shafts.length * ctx.quality.foliageDensity); }
  update(eye: Vector3): void { this.group.visible = eye.y < 330; }
}
