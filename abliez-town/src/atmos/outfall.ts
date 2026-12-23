/** SMALL OUTFALLS (shot 1): water from a pipe mouth. A sheet that tears into strands, and the spray it turns into: big-fall motion, scaled down and played faster. The big falls off the Wall are in falls.ts */
import * as THREE from 'three';
import type { Leak } from '../arch-high/wallplan';
import { hash2 } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { AMBER_GLSL } from './amber';
import { VT, fallTime } from './falls';
import { noiseTextures } from './noise3d';

/** one ribbon per leak and layer, turned to the lens in the shader: water that tears into strands, and the mist it turns into */
export function makeOutfalls(leaks: Leak[], gain: number, scale: number): THREE.Mesh {
  const P: number[] = [], A: number[] = [], B: number[] = [], C: number[] = [], I: number[] = [], NS = 30;
  leaks.forEach((l, i) => { for (const layer of [1, 0]) { const n0 = P.length / 3, seed = hash2(i, 5) * 40 + layer * 7; for (let j = 0; j <= NS; j++) for (const s of [-1, 1]) { const u = j / NS, y = l.fall * Math.pow(u, 1.25), tf = fallTime(y, VT * Math.sqrt(scale)), out = (2 + 4 * l.strength) * tf * 0.8 + (layer ? 3 * scale : 0); P.push(l.pos[0] + l.out[0] * out, l.pos[1] - y, l.pos[2] + l.out[2] * out); A.push(s, y, l.fall, l.width); B.push(tf, layer, seed, l.strength); C.push(l.kind === 'gate' ? 1 : 0.15, 0, 0.9); if (j && s > 0) { const b = n0 + j * 2; I.push(b - 2, b - 1, b + 1, b - 2, b + 1, b); } } } });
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
