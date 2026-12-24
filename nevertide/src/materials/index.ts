import * as THREE from 'three';
import type { MatClass, MaterialLib } from '../core/types';
import { GBUF_FRAG_HEAD, GBUF_VERT, GLSL_COMMON } from '../core/glsl';
import { buildTextures, type TextureLib } from './textures';
import { MATLIB_GLSL, SURFACE_FRAG } from './lib.glsl';
import { INTERIOR_GLSL } from './interior.glsl';
import { FACADE_FRAG } from './facade.glsl';
import { CLOTH_FRAG, CLOTH_VERT, FOLIAGE_DEPTH, FOLIAGE_FRAG, FOLIAGE_VERT, STREET_FRAG, WATER_FRAG, WINDOW_FRAG } from './misc.glsl';
import { RIPPLE_GLSL } from './ripples';
import { SIGN_FRAG, TUBE_FRAG } from './signShader';
import { SignAtlas } from './signAtlas';
export interface FilmMaterials extends MaterialLib { signs: SignAtlas; textures: TextureLib }
export async function createMaterials(gl: THREE.WebGLRenderer, o: { res?: number } = {}): Promise<FilmMaterials> {
  const tex = await buildTextures(gl, o.res ?? 1024), signs = new SignAtlas(4); console.log(`[build] textures ${tex.ms} ms`);
  const uniforms: Record<string, THREE.IUniform> = { uTime: { value: 0 }, uTexA: { value: tex.A }, uTexB: { value: tex.B }, uNoise: { value: tex.noise }, ...signs.uniforms };
  const H = GBUF_FRAG_HEAD + GLSL_COMMON, M = MATLIB_GLSL, bend = (f: string) => GBUF_VERT.replace('void main(){', f + 'void main(){'), DD = { 'DEFORM(p,n)': 'bend(p,n)' };
  const mk = (name: string, aux: boolean, frag: string, p: Partial<THREE.ShaderMaterialParameters> = {}) => { const { defines, ...r } = p; return new THREE.ShaderMaterial({ name, glslVersion: THREE.GLSL3, uniforms, vertexShader: GBUF_VERT, fragmentShader: H + frag, defines: { ...(aux ? { HAS_AUX: 1 } : {}), ...defines }, ...r }); };
  /** depth-only twin: same vertices, same holes, no colour */
  const twin = (m: THREE.ShaderMaterial, frag = 'void main(){}') => { m.userData.depth = new THREE.ShaderMaterial({ name: m.name + ':depth', glslVersion: THREE.GLSL3, uniforms, vertexShader: m.vertexShader, fragmentShader: H.replace(/layout\(location=\d\) out vec4 g\w+;[^\n]*\n/g, '').replace(/void writeG[^\n]*\n/, '') + frag, defines: { ...m.defines }, side: m.side, colorWrite: false }); return m; };
  const D = THREE.DoubleSide, lib: Record<MatClass, THREE.Material> = {
    surface: mk('surface', false, M + SURFACE_FRAG),
    facade: mk('facade', true, M + INTERIOR_GLSL + FACADE_FRAG),
    window: mk('window', true, M + INTERIOR_GLSL + WINDOW_FRAG),
    sign: mk('sign', true, SIGN_FRAG, { side: D, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }),
    tube: mk('tube', true, TUBE_FRAG),
    foliage: twin(mk('foliage', true, M + FOLIAGE_FRAG, { side: D, vertexShader: bend(FOLIAGE_VERT), defines: DD }), FOLIAGE_DEPTH),
    cloth: twin(mk('cloth', true, M + CLOTH_FRAG, { side: D, vertexShader: bend(CLOTH_VERT), defines: DD })),
    street: mk('street', true, M + RIPPLE_GLSL + 'float bx(vec2 p,vec2 c,vec2 h){vec2 q=abs(p-c)-h;return length(max(q,0.))+min(max(q.x,q.y),0.);}\n' + STREET_FRAG, { defines: { AUX_BLEND: 1 } }),
    water: mk('water', false, M + RIPPLE_GLSL + WATER_FRAG),
  };
  return Object.assign(lib, { uniforms, signs, textures: tex }) as FilmMaterials;
}
