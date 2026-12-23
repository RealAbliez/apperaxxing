/** What all effects share: the painted atlas, soft contact with the scene, instanced quads. */
import { BufferAttribute, CustomBlending, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, OneFactor, OneMinusSrcAlphaFactor, ZeroFactor, type BufferGeometry, type ShaderMaterial } from 'three';

/** Cells of the atlas, see tools/vfx/paint_atlas.py. */
export const CELL = { smoke: 0, halo: 8, ring: 10, spark: 12, drop: 13, bubble: 14, mote: 15 } as const;

/** Both stages. vZ holds the two numbers that turn stored depth into metres. */
export const SCENE_DEPTH = /* glsl */ `
uniform highp sampler2D uSceneDepth;
float sceneDist(ivec2 p, vec2 z) {
  float d = texelFetch(uSceneDepth, p, 0).r;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    return z.y / max(d + z.x, 1e-7);
  #else
    return z.y / (d * 2.0 - 1.0 + z.x);
  #endif
}
`;

export const ATLAS = /* glsl */ `
uniform sampler2D uAtlas;
/** cell 0..15, q = -1..1 across it. r value, g coverage, b how long the spot lasts */
vec3 atlas(float cell, vec2 q) { return texture(uAtlas, (vec2(mod(cell, 4.0), floor(cell * 0.25)) + clamp(q * 0.5 + 0.5, 0.01, 0.99)) * 0.25).rgb; }
`;

/** Repeatable random numbers. */
export function random(seed: number): () => number {
  let s = seed >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/** Premultiplied paint: alpha 0 adds light, alpha 1 covers. The alpha already in the frame (how solid the picture is) is only ever lowered. */
export function premultiplied(m: ShaderMaterial): ShaderMaterial {
  m.blending = CustomBlending; m.blendSrc = OneFactor; m.blendDst = OneMinusSrcAlphaFactor; m.blendSrcAlpha = ZeroFactor; m.blendDstAlpha = OneMinusSrcAlphaFactor;
  return m;
}

/** Rows of vec4 values, one row per instance, that become instanced attributes. */
export class Rows {
  private readonly data: number[][];
  count = 0; private keep = 0;
  constructor(private readonly names: string[]) { this.data = names.map(() => []); }
  add(...values: [number, number, number, number][]): void { values.forEach((v, i) => this.data[i].push(...v)); this.count++; }

  /** Mixes the order from row `keep` on, so that a lower quality level can simply draw fewer of those. */
  shuffle(r: () => number, keep = 0): this {
    this.keep = keep;
    for (let i = this.count - 1; i > keep; i--) {
      const j = keep + Math.floor(r() * (i + 1 - keep));
      for (const d of this.data) for (let k = 0; k < 4; k++) { const t = d[i * 4 + k]; d[i * 4 + k] = d[j * 4 + k]; d[j * 4 + k] = t; }
    }
    return this;
  }

  mesh(name: string, shape: BufferGeometry | null, material: ShaderMaterial, order: number): Mesh<InstancedBufferGeometry> {
    const g = new InstancedBufferGeometry();
    if (shape) { g.setIndex(shape.index); for (const [k, a] of Object.entries(shape.attributes)) g.setAttribute(k, a); }
    else { g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); }
    this.names.forEach((n, i) => g.setAttribute(n, new InstancedBufferAttribute(new Float32Array(this.data[i]), 4)));
    g.instanceCount = this.count;
    const m = new Mesh(g, material); m.name = `VFX_${name}`; m.renderOrder = order; m.frustumCulled = false; m.matrixAutoUpdate = false; m.userData.count = this.count; m.userData.keep = this.keep;
    return m;
  }
}
