/**
 * WATERFALLS off the Wall, at every place arch-high says it leaks (LEAKS). Built for 3 to 6 km: a sheet at the lip, tearing into threads, then into veils that hang and drift.
 * Motion is real: water accelerates to a terminal speed (heavy clumps about 60 m/s, veils about 14), so a 430 m fall takes some ten seconds and looks slow because it is big.
 */
import * as THREE from 'three';
import { LEAKS, type Leak } from '../arch-high/wallplan';
import type { V3 } from '../core/types';
import { hash2 } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { AMBER_GLSL } from './amber';
import { noiseTextures } from './noise3d';
import type { Plume } from './steam';

const VT = 60, G = 9.81;
/** seconds to fall y metres for a clump with terminal speed vt */
export const fallTime = (y: number, vt = VT) => vt / G * Math.acosh(Math.exp(Math.min(60, y * G / (vt * vt))));
/** a leak as the lens should see it */
export interface Fall extends Leak { /** metres the wind has carried it sideways at the foot, + = right on screen */ lean?: number; /** share of the drop after which the water is mostly mist */ cut?: number; /** metres in front of the crest arc at height y: keeps the water outside a face that leans out toward its foot, and clear of the buttresses */ clear?: (y: number) => number; /** lip in the same measure */ z0?: number; /** 0 = no cloud where it lands */ cloud?: number }
const reachOut = (l: Fall, y: number, scale = 1) => { const o = (2 + 4 * l.strength) * fallTime(y, VT * Math.sqrt(scale)) * 0.8; return l.clear ? Math.max(o, l.clear(l.pos[1] - y) - (l.z0 ?? 0)) : o; };
/** one ribbon per leak and layer, turned to the lens in the shader: water that tears into strands, and the mist it turns into */
export function makeFalls(leaks: Fall[], gain: number, scale = 1): THREE.Mesh { // scale < 1: the same water, seen at a small outfall
  const P: number[] = [], A: number[] = [], B: number[] = [], C: number[] = [], I: number[] = [], NS = 30;
  leaks.forEach((l, i) => { for (const layer of [1, 0]) { const n0 = P.length / 3, seed = hash2(i, 5) * 40 + layer * 7; for (let j = 0; j <= NS; j++) for (const s of [-1, 1]) { const u = j / NS, y = l.fall * Math.pow(u, 1.25), tf = fallTime(y, VT * Math.sqrt(scale)), out = reachOut(l, y, scale) + (layer ? 3 * scale : 0); P.push(l.pos[0] + l.out[0] * out, l.pos[1] - y, l.pos[2] + l.out[2] * out); A.push(s, y, l.fall, l.width); B.push(tf, layer, seed, l.strength); C.push(l.kind === 'gate' ? 1 : 0.15, l.lean ?? 0, l.cut ?? 0.9); if (j && s > 0) { const b = n0 + j * 2; I.push(b - 2, b - 1, b + 1, b - 2, b + 1, b); } } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); const N = noiseTextures();
  const m = new THREE.Mesh(g, makeForwardMaterial({ uniforms: { uN3: N.noise, uCurl: N.curl, uGain: { value: gain }, uSc: { value: scale } },
    vertexShader: /* glsl */`precision highp sampler3D;in vec4 aA,aB;in vec3 aC;uniform sampler3D uCurl;uniform float uSc;out vec4 vA;out vec3 vW;out vec4 vK;flat out vec4 vS;
void main(){vec3 p=position,e=p-uCam;float d=length(e),y=aA.y,u=y/aA.z,mist=aB.y,lip=aA.w*.5;vec3 sd=normalize(cross(e,vec3(0.,1.,0.)));
  float w=mist>.5?lip*.9+y*(.085+.05*aB.w)+6.*uSc*smoothstep(0.,60.*uSc,y):lip*(1.-.20*smoothstep(0.,40.*uSc,y))+y*.030,mn=.75*d/uPxPerRad,W=max(w,mn);
  /* wind: little at the lip, more the finer the water gets; slow gusts swing the lower half */
  float sway=texture(uCurl,vec3(aB.z,(aB.x-uTime)*.022,.3)).x*y*(mist>.5?.060:.026)+aC.y*pow(u,1.7)*(mist>.5?1.35:1.);p+=sd*(aA.x*W+sway);
  vA=vec4(aA.x,y,aB.x,w);vS=vec4(aB.y,aB.z,aB.w,lip);vK=vec4(w/W,aC.x,u,aC.z);vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: /* glsl */`
precision highp float;precision highp sampler3D;in vec4 vA,vK;in vec3 vW;flat in vec4 vS;uniform sampler3D uN3;uniform float uGain,uSc;
${AMBER_GLSL}
void main(){
  float ts=sqrt(uSc),x=vA.x,y=vA.y/uSc,w=vA.w/uSc,sd=vS.y,st=vS.z,lip=vS.w/uSc,u=vK.z,cut=vK.w,a,T=uTime/ts,tf=vA.z/ts,k=1.;/* small falls are big falls played faster */
  if(vS.x<.5){ /* falling water. b is constant along the path of one clump; q numbers the strands, so they fan out as the sheet widens */
    float b=tf-T,br=smoothstep(8.,75.,y),q=x*(lip+.012*y);q+=(texture(uN3,vec3(q/70.+sd,b*.05,sd)).a-.5)*(6.+lip*.7)*u;
    vec4 S=texture(uN3,vec3(q/34.+sd,b*.034,sd)),F=texture(uN3,vec3(q/13.+sd*3.,b*.15+S.g*.3,sd*1.7)),Q=texture(uN3,vec3(q/60.,b*.30,sd*2.3));
    float edge=1.-smoothstep(.35,1.,abs(x)+(F.g-.5)*1.1*br+(S.a-.5)*.7*br),th=mix(.12,.45,br)+.26*smoothstep(.12,cut,u)-.10*st;
    a=smoothstep(th,th+.17,S.r*.56+F.r*.30+F.b*.22+(Q.r-.5)*.42)*edge;a*=1.-.92*smoothstep(cut*.45,cut*1.1,u);
    a=mix(a,edge*.95,1.-smoothstep(2.,24.,y));a*=smoothstep(0.,2.5,y)*(.5+.5*st);k=mix(1.25,.85,smoothstep(0.,60.,y));
  }else{ /* mist torn off it: slower, wider, downwind; by the foot nearly all the water is here */
    float b=y/13.-T,m=x*w,e=max(0.,exp(-3.4*x*x)-.034);vec4 S=texture(uN3,vec3(m/120.+sd,b*.020,sd+T*.004)),F=texture(uN3,vec3(m/42.+sd+S.r*.5,b*.043,sd*1.3));
    a=e*smoothstep(.30,.80,S.r*.55+F.r*.40+F.b*.12)*smoothstep(.03,.30+.5*cut,u)*smoothstep(1.,.60,u)*(.26+.50*st);k=.62;}
  float soft=clamp((sceneDistance(gl_FragCoord.xy)-length(vW-uCam))*.05/uSc+.25,0.,1.),f=fogTransmittance(vW);a*=vK.x*soft;
  vec3 L=vec3(.70,.84,1.)*uGain*k*(.72+.5*smoothstep(150.,700.,vW.y))+toAmber(fogAmbient(vW,normalize(vW-uCam)))*.9+vec3(1.,.42,.11)*.075*vK.y*exp(-y/34.);
  if(a<.002)discard;oColor=vec4(L*a*f,a*f);
}` })); m.frustumCulled = false; m.name = 'falls'; m.renderOrder = -3; return m;
}
/** wide soft clouds where the big falls land: in front of the buttresses, so nothing but their own density gives them an edge */
export function sprayPlumes(leaks: Fall[], minStrength: number): Plume[] {
  return leaks.filter(l => l.strength >= minStrength && l.cloud !== 0).flatMap((l, i) => { const s = l.strength * (l.cloud ?? 1), o = l.pos[1] - l.fall, out = reachOut(l, l.fall), le = l.lean ?? 0, at = (k: number, y: number, side = 0): V3 => [l.pos[0] + l.out[0] * (out + k) + l.out[2] * (le + side), o + y, l.pos[2] + l.out[2] * (out + k) - l.out[0] * (le + side)], r = 105 + 90 * s + l.width;
    const c = (p: V3, k: number, dens: number, sky: number, n: number): Plume => ({ p, H: 0, r0: 0, k: 0, v: 0, dens, sky, bank: [r * k, r * k * 0.52, r * k * 0.7], drift: [3, 0, 4], seed: 31 + i * 3.1 + n, tile: 150 * k + 60, wisp: 0.3 });
    return [c(at(135, 84), 1, 0.019 * s, 0.10 * s, 0), c(at(190, 58, r * 0.75), 1.25, 0.0085 * s, 0.058 * s, 1)]; }); // buttresses stand 140 to 165 m proud of the face
}
export { LEAKS };
