/** Stub materials + a tiny deferred viewer, so geometry can be judged before the real materials and renderer land. Not used in the film. */
import * as THREE from 'three';
import type { CameraState, MaterialLib, MatClass, ShotId } from './types';
import { GBUF_FRAG_HEAD, GBUF_VERT, GLSL_COMMON } from './glsl';
import { GATE_W, MOON_DIR, PALETTE, lin } from './canon';
import type { City } from './city';
export function stubMaterials(): MaterialLib {
  const uniforms = { uTime: { value: 0 } }, H = GBUF_FRAG_HEAD + GLSL_COMMON;
  const mk = (aux: boolean, body: string, side: THREE.Side = THREE.FrontSide) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, defines: aux ? { HAS_AUX: 1 } : {}, vertexShader: GBUF_VERT, fragmentShader: H + `void main(){vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;vec3 T=toLin(vTint.rgb);${body}}`, side });
  const surf = `float n=fbm(vUv*1.7+vMat.x*3.1),g=vMat.z/255.;vec3 a=T*mix(.42,.16,g*n)*mix(.3,1.,vMat.w/255.);writeG(a+vTint.a*.05,mix(.75,.35,n),N,0.,vec3(0),0.);`;
  const fac = `vec2 c=vUv/vAux.xy,i=floor(c),f=fract(c);float w=step(.16,f.x)*step(f.x,.84)*step(.25,f.y)*step(f.y,.86),r=hash12(i+vAux.z),on=step(1.-vAux.w,r);vec3 e=mix(vec3(1.,.62,.28),vec3(1.,.8,.5),hash12(i+9.))*on*(.3+1.6*hash12(i+3.));writeG(mix(T*.3,vec3(.01),w),mix(.7,.12,w),N,0.,e*w,0.);`;
  const lib = {
    surface: mk(false, surf), facade: mk(true, fac), window: mk(true, `vec2 f=vUv/vAux.xy;float b=step(.04,f.x)*step(f.x,.96)*step(.04,f.y)*step(f.y,.96);writeG(vec3(.02),.1,N,0.,b*T*vec3(1.,.68,.36)*vAux.w*(.6+.8*hash12(floor(vUv*3.)+vAux.z)),0.);`),
    sign: mk(true, `writeG(T*.2,.3,N,0.,T*vAux.x*flicker(vAux.y,uTime),0.);`), tube: mk(true, `writeG(T*.2,.3,N,0.,T*vAux.x*flicker(vAux.y,uTime),0.);`),
    foliage: mk(true, surf, THREE.DoubleSide), cloth: mk(true, surf, THREE.DoubleSide), street: mk(true, `writeG(vec3(.03),.25,N,0.,vec3(0),1.);`), water: mk(false, `writeG(vec3(.004,.008,.009),.06,N,0.,vec3(0),1.);`),
  } as Record<MatClass, THREE.Material>;
  return Object.assign(lib, { uniforms }) as MaterialLib;
}
export const cameraFrom = (c: CameraState, cam = new THREE.PerspectiveCamera(), w = 1920, h = 804) => { cam.near = c.near; cam.far = c.far; cam.aspect = w / h; cam.fov = 2 * Math.atan(GATE_W * h / w / 2 / c.focal) * 180 / Math.PI; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.target); if (c.roll) cam.rotateZ(c.roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); return cam; };
export class BaselineRenderer {
  cam = new THREE.PerspectiveCamera(); quad: THREE.Mesh; qs = new THREE.Scene(); qc = new THREE.Camera(); mat: THREE.ShaderMaterial;
  constructor(public gl: THREE.WebGLRenderer) {
    gl.autoClear = false; this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { A: { value: null }, B: { value: null }, C: { value: null }, D: { value: null }, uInv: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uMoon: { value: new THREE.Vector3(...MOON_DIR) }, uL: { value: Array.from({ length: 48 }, () => new THREE.Vector4()) }, uLc: { value: Array.from({ length: 48 }, () => new THREE.Vector4()) }, uExp: { value: 1 } }, vertexShader: `out vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0,1);}`, fragmentShader: `precision highp float;in vec2 q;out vec4 o;uniform sampler2D A,B,C,D;uniform mat4 uInv;uniform vec3 uCam,uMoon;uniform vec4 uL[48],uLc[48];uniform float uExp;
void main(){vec4 a=texture(A,q),b=texture(B,q),e=texture(C,q);float z=texture(D,q).r;vec4 h=uInv*vec4(vec3(q,z)*2.-1.,1.);vec3 P=h.xyz/h.w,V=P-uCam;float d=length(V);V/=d;vec3 fogC=mix(vec3(.020,.032,.036),vec3(.012,.022,.034),smoothstep(-.05,.35,V.y));vec3 c;if(z>=1.){c=fogC;d=1e5;}else{vec3 N=b.xyz;c=e.rgb+a.rgb*(vec3(.17,.21,.26)*.5*max(dot(N,uMoon),0.)+vec3(.05,.075,.09)*(.6+.4*N.y));for(int i=0;i<48;i++){if(uL[i].w<=0.)break;vec3 L=uL[i].xyz-P;float r2=dot(L,L)+uLc[i].w;L=normalize(L);vec3 E=uLc[i].rgb*uL[i].w/r2;c+=E*(a.rgb/3.14159*max(dot(N,L),0.)+.02*pow(max(dot(N,normalize(L-V)),0.),40.));}
float dy=V.y*d,k=1./140.,f=.0011*exp(-max(uCam.y,0.)*k)*(abs(dy)>.01?(1.-exp(-dy*k))/(dy*k):1.)*d+.00006*d;c=mix(fogC,c,exp(-f));}
c*=uExp;c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1);}` });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); this.quad.frustumCulled = false; this.qs.add(this.quad);
  }
  async render(city: City, shot: ShotId, t: number, cs: CameraState, w: number, h: number, ss = 2) {
    const gl = this.gl; gl.setPixelRatio(1); gl.setSize(w, h, false); const rt = new THREE.WebGLRenderTarget(w * ss, h * ss, { count: 3, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: new THREE.DepthTexture(w * ss, h * ss, THREE.FloatType) });
    city.setShot(shot); city.update(t); cameraFrom(cs, this.cam, w, h); gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(true, true, true); gl.render(city.scene, this.cam);
    const u = this.mat.uniforms, L = city.shotLights(shot).map(l => ({ l, k: l.power / (30 + (l.pos[0] - cs.pos[0]) ** 2 + (l.pos[1] - cs.pos[1]) ** 2 + (l.pos[2] - cs.pos[2]) ** 2) })).sort((a, b) => b.k - a.k).slice(0, 48);
    for (let i = 0; i < 48; i++) { const l = L[i]?.l; u.uL.value[i].set(...(l?.pos ?? [0, 0, 0]), l?.power ?? 0); u.uLc.value[i].set(...(l?.color ?? [0, 0, 0]), (l?.radius ?? 0) ** 2 + 0.05); }
    u.A.value = rt.textures[0]; u.B.value = rt.textures[1]; u.C.value = rt.textures[2]; u.D.value = rt.depthTexture; u.uInv.value.multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse).invert(); u.uCam.value.copy(this.cam.position); gl.setRenderTarget(null); gl.render(this.qs, this.qc); rt.dispose();
  }
}
