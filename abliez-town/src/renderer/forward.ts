/**
 * Forward objects: rain, steam sprites, hologram points, glows. Contract in docs/ARCHITECTURE.md.
 * Drawn after lighting into the HDR pass buffer, depth-tested against the G-buffer, never writing depth.
 * The same material is also drawn into the planar reflection (LAYER.reflect): uCam, uPxPerRad and sceneDistance() then refer to the mirrored eye.
 */
import * as THREE from 'three';
import type { Look } from '../core/types';
import { SHUTTER } from '../core/canon';
import { assemble } from './glslutil';

/** shared by every forward material; the renderer writes them before each forward draw */
export const forwardUniforms = {
  uTime: { value: 0 }, uPassDt: { value: SHUTTER / 64 }, uCam: { value: new THREE.Vector3() }, uRand: { value: new THREE.Vector4(0.5, 0.5, 0.5, 0.5) },
  uViewport: { value: new THREE.Vector2(1920, 804) }, uPxPerRad: { value: 1920 }, uFwdDist: { value: null as THREE.Texture | null }, /** mirrored view: height of the water, 1 */ uFwdPlane: { value: new THREE.Vector2() },
};
const COMMON = /* glsl */`
uniform float uTime;uniform float uPassDt;uniform vec3 uCam;uniform vec4 uRand;uniform vec2 uViewport;uniform float uPxPerRad;
`;
const FRAG = /* glsl */`
uniform highp sampler2D uFwdDist;
uniform vec2 uFwdPlane;
/* three-point Gauss-Legendre optical depth from the eye (in a reflection: from the water) to a world point */
float fogTransmittance(vec3 w){vec3 a=uFwdPlane.y>.5?mix(uCam,w,clamp((uFwdPlane.x-uCam.y)/max(w.y-uCam.y,1e-4),0.,1.)):uCam,d=w-a;return exp(-length(d)*(.2777778*(fogSigma(a+d*.1127017)+fogSigma(a+d*.8872983))+.4444444*fogSigma(a+d*.5)));}
float sceneDistance(vec2 fc){return texelFetch(uFwdDist,clamp(ivec2(fc),ivec2(0),textureSize(uFwdDist,0)-1),0).r;}
`;
/** used until a renderer registers the real look */
const NO_LOOK = 'float fogSigma(vec3 p){return 0.;}\n';
const assembleForward = (lookGlsl: string, body: string) => assemble('precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;', COMMON, lookGlsl, FRAG, body);
let look: Look | null = null; const pending = new Set<THREE.ShaderMaterial>();
/** called once by createRenderer: its fog functions are compiled into every forward material */
export function setForwardLook(l: Look) { look = l; for (const m of pending) m.needsUpdate = true; pending.clear(); }

export interface ForwardMaterialOpts { vertexShader: string; fragmentShader: string; uniforms?: Record<string, THREE.IUniform>; defines?: Record<string, unknown>; side?: THREE.Side }
export function makeForwardMaterial(o: ForwardMaterialOpts): THREE.ShaderMaterial {
  const out = /\bout\s+(?:\w+\s+)?vec4\s+oColor\b/.test(o.fragmentShader) ? '' : 'layout(location=0) out vec4 oColor;\n';
  const m = new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3, defines: { ...(o.defines ?? {}) }, uniforms: { ...forwardUniforms, ...(o.uniforms ?? {}) },
    vertexShader: COMMON + o.vertexShader, fragmentShader: assembleForward(NO_LOOK, out + o.fragmentShader),
    side: o.side ?? THREE.DoubleSide, forceSinglePass: true, transparent: true, depthTest: true, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
  });
  m.onBeforeCompile = p => { if (look) { Object.assign(p.uniforms, look.uniforms); p.fragmentShader = assembleForward(look.glsl, out + o.fragmentShader); } else pending.add(m); };
  m.customProgramCacheKey = () => look ? 'fwd-look' : 'fwd-bare';
  return m;
}
