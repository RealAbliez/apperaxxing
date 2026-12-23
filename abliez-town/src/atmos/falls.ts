/**
 * WATERFALLS off the Wall, at every place arch-high says it leaks (LEAKS). Built for 3 to 6 km: a sheet at the lip, tearing into threads, then into veils that hang and drift.
 * Motion is real: water accelerates to a terminal speed (heavy clumps about 60 m/s, veils about 14), so a 430 m fall takes some ten seconds and looks slow because it is big.
 */
import * as THREE from 'three';
import { LEAKS, type Leak } from '../arch-high/wallplan';
import type { V3 } from '../core/types';
import { hash2 } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { noiseTextures } from './noise3d';
import type { Plume } from './steam';

const VT = 60, G = 9.81;
/** seconds to fall y metres for a clump with terminal speed vt */
export const fallTime = (y: number, vt = VT) => vt / G * Math.acosh(Math.exp(Math.min(60, y * G / (vt * vt))));
/** one ribbon per leak and layer, turned to the lens in the shader */
export function makeFalls(leaks: Leak[], gain: number, scale = 1): THREE.Mesh { // scale < 1: the same water, seen at a small outfall
  const P: number[] = [], A: number[] = [], B: number[] = [], C: number[] = [], I: number[] = [], NS = 26;
  leaks.forEach((l, i) => { for (const layer of [1, 0]) { const n0 = P.length / 3, v0 = 2 + 4 * l.strength, seed = hash2(i, 5) * 40 + layer * 7; for (let j = 0; j <= NS; j++) for (const s of [-1, 1]) { const u = j / NS, y = l.fall * Math.pow(u, 1.25), tf = fallTime(y, VT * Math.sqrt(scale)), out = v0 * tf * 0.8 + (layer ? 3 * scale : 0); P.push(l.pos[0] + l.out[0] * out, l.pos[1] - y, l.pos[2] + l.out[2] * out); A.push(s, y, l.fall, l.width); B.push(tf, layer, seed, l.strength); C.push(l.kind === 'gate' ? 1 : 0.15, l.a); if (j && s > 0) { const b = n0 + j * 2; I.push(b - 2, b - 1, b + 1, b - 2, b + 1, b); } } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 2)); g.setIndex(I); const N = noiseTextures();
  const m = new THREE.Mesh(g, makeForwardMaterial({ uniforms: { uN3: N.noise, uCurl: N.curl, uGain: { value: gain }, uSc: { value: scale } },
    vertexShader: /* glsl */`precision highp sampler3D;in vec4 aA,aB;in vec2 aC;uniform sampler3D uCurl;uniform float uSc;out vec4 vA;out vec3 vW;out vec2 vK;flat out vec3 vS;
void main(){vec3 p=position,e=p-uCam;float d=length(e),y=aA.y,mist=aB.y;vec3 sd=normalize(cross(e,vec3(0.,1.,0.)));
  float w=mist>.5?aA.w*.62+y*(.045+.035*aB.w)+3.*uSc*smoothstep(0.,60.*uSc,y):aA.w*.5*(1.-.28*smoothstep(0.,50.*uSc,y))+y*.016,mn=.75*d/uPxPerRad,W=max(w,mn);
  float sway=(texture(uCurl,vec3(aB.z,(aB.x-uTime)*.022,.3)).x*.055+.035)*y*(mist>.5?1.:.35);p+=sd*(aA.x*W+sway);
  vA=vec4(aA.x,y,aB.x,w);vS=vec3(aB.y,aB.z,aB.w);vK=vec2(w/W,aC.x);vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: /* glsl */`
precision highp float;precision highp sampler3D;in vec4 vA;in vec3 vW;in vec2 vK;flat in vec3 vS;uniform sampler3D uN3;uniform float uGain,uSc;
void main(){
  float ts=sqrt(uSc),x=vA.x,y=vA.y/uSc,w=vA.w/uSc,sd=vS.y,st=vS.z,m=x*w,a,T=uTime/ts,tf=vA.z/ts;/* small falls are big falls played faster */
  if(vS.x<.5){ /* falling water. b is constant along the path of one clump */
    float b=tf-T,br=smoothstep(12.,120.,y);vec4 S=texture(uN3,vec3(m/17.+sd,b*.105,sd)),F=texture(uN3,vec3(m/5.2+sd*3.,b*.21+S.r*.35,sd*1.7)),Q=texture(uN3,vec3(m/44.,b*.42,sd*2.3));
    float edge=1.-smoothstep(.45,1.,abs(x)+(F.g-.5)*.7*br),th=mix(.10,.45,br)+.15*smoothstep(90.,420.,y)-.14*st;a=smoothstep(th,th+.22,F.r*.55+S.b*.45+(Q.r-.5)*.55)*edge;a*=mix(1.,.55,smoothstep(60.,460.,y));a=mix(a,edge*.92,1.-smoothstep(4.,45.,y));a*=smoothstep(0.,2.5,y)*(.5+.5*st);
  }else{ /* veil torn off it, slower, spreading downwind */
    float b=y/13.-T,e=1.-x*x;vec4 S=texture(uN3,vec3(m/70.+sd,b*.022,sd+T*.004)),F=texture(uN3,vec3(m/24.+sd+S.r*.4,b*.047,sd*1.3));a=e*e*smoothstep(.34,.86,S.r*.55+F.r*.55)*smoothstep(8.,170.,y)*(.24+.44*st);}
  float soft=clamp((sceneDistance(gl_FragCoord.xy)-length(vW-uCam))*.06/uSc+.35,0.,1.),f=fogTransmittance(vW);a*=vK.x*soft;
  vec3 L=vec3(.62,.80,1.)*uGain*(.72+.5*smoothstep(150.,700.,vW.y))+fogAmbient(vW,normalize(vW-uCam))*.9+vec3(1.,.42,.11)*.075*vK.y*exp(-y/34.);
  if(a<.002)discard;oColor=vec4(L*a*f,a*f);
}` })); m.frustumCulled = false; m.name = 'falls'; m.renderOrder = -3; return m;
}
/** slow clouds of spray where the big falls land */
export function sprayPlumes(leaks: Leak[], minStrength: number): Plume[] {
  return leaks.filter(l => l.strength >= minStrength).flatMap((l, i) => { const s = l.strength, o = l.pos[1] - l.fall, tf = fallTime(l.fall), out = (2 + 4 * s) * tf * 0.8, at = (k: number, y: number): V3 => [l.pos[0] + l.out[0] * (out + k), o + y, l.pos[2] + l.out[2] * (out + k)];
    return [{ p: at(20, 0), H: 150 + 130 * s, r0: 16 + l.width * 0.9, k: 0.34, v: 7, dens: 0.045 * s, sky: 0.05 * s, snake: 0.4, lean: [46 + 20 * s, 60] as [number, number], wisp: 0.35, seed: 31 + i, fade: 0.42, tile: 150 + 60 * s }, ...(s > 0.55 ? [{ p: at(110, 26), H: 0, r0: 0, k: 0, v: 0, dens: 0.014 * s, sky: 0.045 * s, bank: [190 + 120 * s, 44, 150 + 60 * s] as V3, drift: [3.2, 0, 4] as V3, seed: 61 + i, tile: 230, wisp: 0.2 }] : [])] as Plume[]; });
}
export { LEAKS };
