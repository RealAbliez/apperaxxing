/**
 * Evening sun in the air of the castle yard: a few broad beams that come over the west wall between the battlements, and one through the arch
 * under the stair. Same direction on the map as the sun, but steeper, as a painter would draw them, so that they land on the sunlit lane around the fountain.
 * One soft ribbon per beam that turns its broad side to the camera; it starts behind the wall top, so the battlements cut it into shape. Only seen from inside the yard.
 */
import { BufferAttribute, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, Vector3 } from 'three';
import type { Ctx } from '../../core/types';
import { K_CLOUD } from './cloudglsl';

const VERT = /* glsl */ `
in vec4 aTop, aBottom; in vec2 aLook;      // look: strength, own number
out vec2 vQ; out vec3 vWP; flat out vec2 vZ; flat out vec4 vInfo;
void main() {
  vec3 ax = aBottom.xyz - aTop.xyz; float len = length(ax); ax /= len;
  float h = position.y, r = mix(aTop.w, aBottom.w, h); vec3 c = aTop.xyz + ax * h * len, side = cross(ax, normalize(cameraPosition - c)); float turn = length(side); side /= max(turn, 1e-3);
  vWP = c + side * position.x * 2.0 * r; vQ = vec2(position.x * 2.0, h); vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  vInfo = vec4(aLook.x * smoothstep(0.10, 0.45, turn), r, aLook.y, len);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWP, 1.0);
}`;
const FRAG = /* glsl */ `
in vec2 vQ; in vec3 vWP; flat in vec2 vZ; flat in vec4 vInfo; layout(location = 0) out vec4 outColor;
uniform float uYardBeam;
void main() {
  float x = vQ.x + (kNoise2(vec2(vQ.y * 2.6, vInfo.z * 7.0)) - 0.5) * 0.16, core = kSat(1.0 - x * x); core = core * core * (3.0 - 2.0 * core);      // broad and soft, one flank a little firmer than the other
  float t = uTime * 0.010 + vInfo.z * 5.3, m = vQ.y * vInfo.w;
  float s = kNoise2(vec2(x * 1.7 + t, vInfo.z * 9.0 + m * 0.035)) * 0.7 + kNoise2(vec2(x * 4.4 - t * 1.6, m * 0.06 + vInfo.z)) * 0.3;      // a few wide strokes along the beam, never stripes
  float mist = 0.78 + 0.44 * kNoise3(vWP * 0.16 + vec3(uTime * 0.04, uTime * 0.015, 0.0));
  float a = core * (0.50 + 0.80 * smoothstep(0.25, 0.75, s)) * mist * smoothstep(0.0, 0.07, vQ.y) * mix(1.30, 0.44, smoothstep(0.10, 0.80, vQ.y)) * (1.0 - smoothstep(0.84, 1.0, vQ.y));
  a *= kSoft(vZ, 1.4) * smoothstep(2.5, 11.0, distance(vWP, cameraPosition)) * vInfo.x;
  outColor = vec4(vec3(1.0, 0.63, 0.27) * a * uYardBeam, 1.0);
}`;

/** Elevation of the drawn beams, degrees. Foot of the beam on the floor of the yard (x, z), height where it crosses the wall top or the arch, radius at both ends, strength. */
const EL = 27;
interface Beam { x: number; z: number; from: number; r0: number; r1: number; k: number; el?: number }
const BEAMS: Beam[] = [
  { x: -11.0, z: 45.6, from: 317.5, r0: 0.9, r1: 1.5, k: 0.9 },
  { x: -12.5, z: 41.2, from: 317.5, r0: 1.7, r1: 2.6, k: 1.0 },
  { x: -15.0, z: 37.6, from: 317.5, r0: 0.7, r1: 1.2, k: 0.8 },
  { x: -18.0, z: 33.6, from: 317.5, r0: 1.8, r1: 2.8, k: 0.9 },
  { x: -23.0, z: 32.2, from: 317.5, r0: 0.8, r1: 1.3, k: 0.7 },
  { x: -26.0, z: 47.4, from: 305.2, r0: 1.1, r1: 1.6, k: 0.62, el: 17 },
];

export class CourtBeams {
  readonly mesh: Mesh; private readonly strength = { value: 0 };
  /** Set lower to test. */
  full = 0.42;

  constructor(ctx: Ctx) {
    const s = ctx.U.uSunDir.value, flat = Math.hypot(s.x, s.z), n = BEAMS.length, a = new Float32Array(n * 4), b = new Float32Array(n * 4), l = new Float32Array(n * 2);
    BEAMS.forEach((q, i) => {
      const e = (q.el ?? EL) * Math.PI / 180, up = q.from - 300, back = up / Math.tan(e), k = 1.24;      // starts a little outside, behind the stone
      a.set([q.x + s.x / flat * back * k, 300 + up * k, q.z + s.z / flat * back * k, q.r0], i * 4); b.set([q.x - s.x / flat * back * 0.06, 300 - up * 0.06, q.z - s.z / flat * back * 0.06, q.r1], i * 4); l.set([q.k, i + 0.37], i * 2);
    });
    const g = new InstancedBufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
    g.setAttribute('aTop', new InstancedBufferAttribute(a, 4)); g.setAttribute('aBottom', new InstancedBufferAttribute(b, 4)); g.setAttribute('aLook', new InstancedBufferAttribute(l, 2));
    this.mesh = new Mesh(g, ctx.materials.createShader({ name: 'court-beams', vertex: VERT, fragment: `${K_CLOUD}\n${FRAG}`, uniforms: { uYardBeam: this.strength }, additive: true, transparent: true, depthWrite: false, doubleSided: true }));
    this.mesh.name = 'court-beams'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 19; this.mesh.matrixAutoUpdate = false;
  }

  /** The beams belong to the yard: they fade away while the camera leaves it. */
  update(eye: Vector3): void { const d = Math.hypot(eye.x + 22, eye.y - 304, eye.z - 40), k = Math.min(1, Math.max(0, (58 - d) / 18)); this.strength.value = this.full * k * k * (3 - 2 * k); this.mesh.visible = k > 0; }
}
