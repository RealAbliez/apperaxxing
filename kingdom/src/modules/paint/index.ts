/** Paint module: the shared painterly material, its texture arrays and the brush map. Owned by the paint agent. */
import {
  AdditiveBlending, type BufferAttribute, DataArrayTexture, DataTexture, DoubleSide, FrontSide, GLSL3, LinearFilter, LinearMipmapLinearFilter,
  Mesh, NoColorSpace, NormalBlending, RepeatWrapping, RGBAFormat, ShaderMaterial, SRGBColorSpace, UnsignedByteType,
  Color, type Material, type Object3D, type Texture, Vector4,
} from 'three';
import { K_COMMON, K_UNIFORMS, K_WIND } from '../../core/glsl';
import { SURFACE_LAYERS, type MaterialLibrary, type SpecialId, type SurfaceId } from '../../core/materials';
import type { SharedUniforms } from '../../core/uniforms';
import { K_ATMOSPHERE } from '../atmosphere/glsl';
import { K_PAINT } from './glsl';
import { SURFACE_FRAG, SURFACE_VERT } from './surface';

/** Flat stand-in colour, tiles per metre, gloss, metal, dab strength. */
const LAYER_DEFAULTS: Record<SurfaceId, [string, number, number, number, number]> = {
  stone_ivory: ['#DCCBA8', 0.25, 0.0, 0, 0.20], stone_trim: ['#E8D8B6', 0.25, 0.04, 0, 0.14],
  stone_frieze: ['#E8D8B6', 1.0, 0.04, 0, 0.12], paving_ivory: ['#BFAE8F', 0.25, 0.05, 0, 0.16],
  slate_teal: ['#3F8283', 1 / 3, 0.16, 0, 0.18], gold_aged: ['#C9973F', 0.5, 0.9, 1, 0.18],
  rock_cliff: ['#9C8674', 0.125, 0.0, 0, 0.18], turf: ['#5F8D3B', 0.2, 0.0, 0, 0.30],
  bark: ['#73594A', 0.4, 0.0, 0, 0.26], cloth_royal: ['#1F5F68', 1.0, 0.05, 0, 0.12],
  stone_ruin: ['#566268', 0.2, 0.05, 0, 0.22], cobble_wet: ['#424A4F', 0.25, 0.55, 0, 0.22],
  mud: ['#3B3A3C', 0.25, 0.35, 0, 0.25], wood_plank: ['#64493A', 0.4, 0.03, 0, 0.18],
  wood_beam: ['#4E382F', 0.4, 0.03, 0, 0.18], metal_rust: ['#8C4A2A', 0.4, 0.25, 0.4, 0.2],
  metal_dark: ['#3B454C', 0.5, 0.45, 0.7, 0.2], plaster_grime: ['#85786A', 0.25, 0.0, 0, 0.22],
  shingle_scrap: ['#54443F', 0.4, 0.1, 0, 0.2], cloth_patch: ['#C9B9A0', 0.5, 0.0, 0, 0.16],
  rope: ['#8A7250', 1.0, 0.0, 0, 0.1], moss: ['#6F8438', 0.4, 0.0, 0, 0.3],
  door_royal: ['#4A5A50', 0.5, 0.08, 0, 0.14], bone_plaster: ['#6E7A78', 0.125, 0.04, 0, 0.13],
  sign_atlas: ['#8A6A4A', 0.5, 0.02, 0, 0.12], glass_stained: ['#D9A860', 1.0, 0.5, 0, 0.06],
  brick_soot: ['#6A4038', 0.4, 0.02, 0, 0.2], copper_green: ['#4F8F7C', 0.5, 0.45, 0.6, 0.18], glass_window: ['#FFC27A', 1.0, 0.4, 0, 0.06],
};

function placeholderArrays(): { albedo: DataArrayTexture; data: DataArrayTexture } {
  const n = 4, layers = 32;
  const a = new Uint8Array(n * n * 4 * layers), d = new Uint8Array(n * n * 4 * layers).fill(255);
  const c = new Color();
  for (const [id, layer] of Object.entries(SURFACE_LAYERS)) {
    c.set(LAYER_DEFAULTS[id as SurfaceId][0]).convertLinearToSRGB();
    for (let i = 0; i < n * n; i++) {
      const o = (layer * n * n + i) * 4;
      a[o] = c.r * 255; a[o + 1] = c.g * 255; a[o + 2] = c.b * 255; a[o + 3] = 255;
      d[o + 1] = 128;
    }
  }
  const make = (px: Uint8Array<ArrayBuffer>, srgb: boolean) => {
    const t = new DataArrayTexture(px, n, n, layers);
    t.format = RGBAFormat; t.type = UnsignedByteType; t.wrapS = t.wrapT = RepeatWrapping;
    t.minFilter = t.magFilter = LinearFilter; t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; t.needsUpdate = true;
    return t;
  };
  return { albedo: make(a, true), data: make(d, false) };
}

/** Stand-in brush map made of overlapping dabs, each with one threshold, one value shift and one tilt. */
function placeholderBrush(size = 512): DataTexture {
  const px = new Float32Array(size * size * 4).fill(0.5);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < 1500; k++) {
    const cx = rnd() * size, cy = rnd() * size, ang = (rnd() - 0.5) * 1.5 + 0.5;
    const L = 26 + rnd() * 34, W = 7 + rnd() * 9, ca = Math.cos(ang), sa = Math.sin(ang);
    const v = [rnd(), rnd(), rnd(), rnd()], phase = rnd() * 9;
    const R = Math.ceil(L);
    for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) {
      const u = (x * ca + y * sa) / L, w = (-x * sa + y * ca) / W;
      if (Math.abs(u) > 1 || Math.abs(w) > 1) continue;
      const bristle = 0.72 + 0.28 * Math.sin(w * 11 + phase + Math.sin(u * 3 + phase));
      const al = Math.min(1, (1 - Math.abs(w) ** 3) * 1.6) * Math.min(1, (1 - Math.abs(u) ** 4) * 1.5) * bristle * 0.92;
      const o = ((((cy + y) | 0) + size) % size * size + (((cx + x) | 0) + size) % size) * 4;
      for (let c = 0; c < 4; c++) px[o + c] += (v[c] - px[o + c]) * al;
    }
  }
  const out = new Uint8Array(px.length);
  for (let i = 0; i < px.length; i++) out[i] = Math.max(0, Math.min(255, px[i] * 255));
  const t = new DataTexture(out, size, size, RGBAFormat, UnsignedByteType);
  t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.anisotropy = 4; t.colorSpace = NoColorSpace; t.needsUpdate = true;
  return t;
}

/** Per layer: flat stand-in colour (linear) and 1 while no painting is loaded. */
const uLayerFlat = { value: Array.from({ length: 32 }, () => new Vector4(0.5, 0.5, 0.5, 1)) };

/**
 * Per layer, for paintings made of stones, planks or tiles: how much each single one differs in value (x), warmth (y) and tilt (z).
 * The number of every stone is in the data map, so no two repeats of a tile look the same.
 */
const VARIETY: Partial<Record<SurfaceId, [number, number, number]>> = {
  stone_ivory: [0.075, 0.050, 0.045], stone_trim: [0.040, 0.030, 0.020], paving_ivory: [0.080, 0.050, 0.030], slate_teal: [0.130, 0.070, 0.060],
  stone_ruin: [0.100, 0.050, 0.050], brick_soot: [0.130, 0.060, 0.040], cobble_wet: [0.110, 0.050, 0.060], wood_plank: [0.140, 0.050, 0.030],
  wood_beam: [0.100, 0.040, 0.030], metal_rust: [0.100, 0.050, 0.035], shingle_scrap: [0.150, 0.060, 0.060], door_royal: [0.060, 0.030, 0.015],
};
const uLayerVariety = {
  value: Array.from({ length: 32 }, (_, layer) => {
    const v = (Object.entries(VARIETY) as [SurfaceId, [number, number, number]][]).find(([id]) => SURFACE_LAYERS[id] === layer)?.[1];
    return new Vector4(...(v ?? [0, 0, 0]), 0);
  }),
};

/** Called by the loader: these layers have a painting now. */
export function markPainted(ids: SurfaceId[]): void { for (const id of ids) uLayerFlat.value[SURFACE_LAYERS[id]].w = 0; }

/** glTF counts V from the top, Blender and patterns.json from the bottom. Turn it back once per geometry, so paint is never upside down. */
const turned = new WeakSet<object>();
function turnUv(mesh: Mesh): void {
  const uv = mesh.geometry.getAttribute('uv') as BufferAttribute | undefined;
  if (!uv || turned.has(uv)) return;
  turned.add(uv);
  for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
  uv.needsUpdate = true;
}

const DEFAULT_ATTRIBUTES = { aPaint: [1, 0, 0.5, 0], aTint: [1, 1, 1, 0], uv: [0, 0], normal: [0, 1, 0] };

export function createMaterialLibrary(U: SharedUniforms): MaterialLibrary {
  const arrays = placeholderArrays();
  U.uPaintAlbedo.value = arrays.albedo;
  U.uPaintData.value = arrays.data;
  U.uBrush.value = placeholderBrush();
  for (const [id, layer] of Object.entries(SURFACE_LAYERS)) {
    const d = LAYER_DEFAULTS[id as SurfaceId];
    U.uLayerInfo.value[layer].set(d[1], d[2], d[3], d[4]);
    const flat = new Color(d[0]);
    uLayerFlat.value[layer].set(flat.r, flat.g, flat.b, 1);
  }

  const uDebug = { value: Number(new URLSearchParams(location.search).get('dbg') ?? 0) };

  const createShader: MaterialLibrary['createShader'] = (o) => {
    const m = new ShaderMaterial({
      name: o.name,
      glslVersion: GLSL3,
      defines: { ...(o.defines ?? {}) },
      // shared uniforms are passed by reference, so one update reaches every material
      uniforms: { ...(U as unknown as Record<string, { value: unknown }>), uDebug, uLayerFlat, uLayerVariety, ...(o.uniforms ?? {}) } as ShaderMaterial['uniforms'],
      vertexShader: `${K_UNIFORMS}\n${K_COMMON}\n${K_WIND}\n${o.vertex}`,
      fragmentShader: `precision highp sampler2DArray;\nprecision highp sampler3D;\nprecision highp sampler2DShadow;\n${K_UNIFORMS}\n${K_COMMON}\n${K_ATMOSPHERE}\n${K_PAINT}\n${o.fragment}`,
      transparent: o.transparent ?? o.additive ?? false,
      blending: o.additive ? AdditiveBlending : NormalBlending,
      depthWrite: o.depthWrite ?? !(o.transparent || o.additive),
      side: o.doubleSided ? DoubleSide : FrontSide,
      alphaToCoverage: o.alphaToCoverage ?? false,
    });
    m.defaultAttributeValues = { ...m.defaultAttributeValues, ...DEFAULT_ATTRIBUTES } as unknown as typeof m.defaultAttributeValues;
    return m;
  };

  const surface = createShader({ name: 'surface', vertex: SURFACE_VERT, fragment: SURFACE_FRAG });
  const cloth = createShader({ name: 'cloth', vertex: SURFACE_VERT, fragment: SURFACE_FRAG, doubleSided: true, defines: { KINGDOM_CLOTH: 1 } });

  const EMISSIVE_VERT = /* glsl */ `
    in vec4 aPaint; in vec4 aTint; out vec3 vWP; out vec3 vN; centroid out vec3 vTint; centroid out vec4 vPaint; out vec2 vUvM;
    void main() {
      mat4 M = modelMatrix;
      #ifdef USE_INSTANCING
        M = modelMatrix * instanceMatrix;
      #endif
      vec4 wp = M * vec4(position, 1.0); vWP = wp.xyz; vN = normalize(mat3(M) * normal); vTint = aTint.rgb; vPaint = aPaint; vUvM = uv;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`;
  const glow = createShader({
    name: 'glow', vertex: EMISSIVE_VERT, uniforms: { uGlow: { value: 2.4 } },
    fragment: /* glsl */ `
      in vec3 vWP; in vec3 vN; centroid in vec3 vTint; centroid in vec4 vPaint; layout(location = 0) out vec4 outColor; uniform float uGlow;
      void main() {
        float core = pow(kSat(dot(normalize(vN), normalize(cameraPosition - vWP))), 1.5);
        float ph = vPaint.b * 40.0; float fl = 0.86 + 0.14 * sin(uTime * 7.3 + ph) * sin(uTime * 3.1 + ph * 1.7);
        vec3 c = mix(vTint, mix(vTint, vec3(1.0, 0.95, 0.85) * max(vTint.r, max(vTint.g, vTint.b)), 0.35), core) * uGlow * fl * (0.55 + 0.6 * core);
        outColor = vec4(kFog(c, vWP), 1.0);
      }`,
  });

  const special = new Map<string, Material>([['glow', glow]]);

  const get = (id: SurfaceId | SpecialId): Material => {
    if (id === 'cloth_royal' || id === 'cloth_patch') return cloth;
    if (id in SURFACE_LAYERS) return surface;
    return special.get(id) ?? surface;
  };

  return {
    surface, cloth, get, createShader,
    assign(object: Object3D) {
      object.traverse((o) => {
        if (!(o as Mesh).isMesh) return;
        const mesh = o as Mesh;
        const name = (Array.isArray(mesh.material) ? mesh.material[0] : mesh.material).name.replace(/\.\d+$/, '');
        mesh.material = name === 'surface' ? surface : name === 'cloth' ? cloth : get(name as SurfaceId);
        if (mesh.material === surface || mesh.material === cloth) turnUv(mesh);
      });
    },
    setTextures(t: { albedo?: Texture; data?: Texture; brush?: Texture }) {
      if (t.albedo) U.uPaintAlbedo.value = t.albedo;
      if (t.data) U.uPaintData.value = t.data;
      if (t.brush) U.uBrush.value = t.brush;
    },
  };
}
