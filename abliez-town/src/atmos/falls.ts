/**
 * WATERFALLS off the Wall, at every place arch-high says it leaks (LEAKS). Built for 3 to 6 km: water that frays at the lip into strands, loses spray to the wind, and hangs as a veil by the last third.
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

export const VT = 60; const G = 9.81;
/** seconds to fall y metres for a clump with terminal speed vt */
export const fallTime = (y: number, vt = VT) => vt / G * Math.acosh(Math.exp(Math.min(60, y * G / (vt * vt))));
/** a leak as the lens should see it */
export interface Fall extends Leak { /** metres the wind has carried it sideways at the foot, + = right on screen */ lean?: number; /** share of the drop after which the water is mostly mist */ cut?: number; /** metres in front of the crest arc at height y: keeps the water outside a face that leans out toward its foot, and clear of the buttresses */ clear?: (y: number) => number; /** lip in the same measure */ z0?: number; /** 0 = no cloud where it lands */ cloud?: number; /** brightness against the others */ gain?: number; /** warm lamps at the lip, 0..1 */ lit?: number; /** the lip is a broken edge: metres by which thin threads start beside and below it before they join the fall */ rag?: number; /** brightness of the cloud at its foot, if not the same as `gain` */ mist?: number; /** its cloud fades out upward instead of ending at the top of its box */ soft?: boolean; /** it leaves under pressure and is already this many metres out where others still hug the face: its cloud needs that much less room */ jet?: number }
const reachOut = (l: Fall, y: number) => { const o = (2 + 4 * l.strength) * fallTime(y) * 0.8; return l.clear ? Math.max(o, l.clear(l.pos[1] - y) - (l.z0 ?? 0)) : o; };
/** one ribbon per leak, turned to the lens in the shader. Three kinds of water are laid over each other in it: strands that fray from the lip on, each at its own speed; spray the wind tears off their side; and the veil they turn into */
export function makeFalls(leaks: Fall[], gain: number): THREE.Mesh {
  const P: number[] = [], A: number[] = [], B: number[] = [], C: number[] = [], I: number[] = [], NS = 36;
  leaks.forEach((l, i) => { const n0 = P.length / 3, seed = hash2(i, 5) * 40; for (let j = 0; j <= NS; j++) for (const s of [-1, 1]) { const y = l.fall * Math.pow(j / NS, 1.25), out = reachOut(l, y); P.push(l.pos[0] + l.out[0] * out, l.pos[1] - y, l.pos[2] + l.out[2] * out); A.push(s, y, l.fall, l.width); B.push(fallTime(y), l.gain ?? 1, seed, l.strength); C.push(l.lit ?? (l.kind === 'gate' ? 1 : 0.15), l.lean ?? 0, l.cut ?? 0.8, l.rag ?? 0); if (j && s > 0) { const b = n0 + j * 2; I.push(b - 2, b - 1, b + 1, b - 2, b + 1, b); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const N = noiseTextures();
  const m = new THREE.Mesh(g, makeForwardMaterial({ uniforms: { uN3: N.noise, uCurl: N.curl, uGain: { value: gain } },
    vertexShader: /* glsl */`in vec4 aA,aB,aC;out vec4 vA;out vec3 vW,vK;flat out vec4 vS;
void main(){vec3 p=position,e=p-uCam,sd=normalize(cross(e,vec3(0.,1.,0.)));float y=aA.y,u=y/aA.z,W=aA.w*.5+14.+y*.24;
  p+=sd*(aA.x*W+aC.y*pow(u,1.7)); /* the wind: little at the lip, more the longer the water has been in the air */
  vA=vec4(aA.x*W,y,aB.x,u);vS=vec4(aB.y,aB.z,aB.w,aA.w*.5);vK=aC.xzw;vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: /* glsl */`
precision highp float;precision highp sampler3D;in vec4 vA;in vec3 vW,vK;flat in vec4 vS;uniform sampler3D uN3,uCurl;uniform float uGain;
${AMBER_GLSL}
float h1(float n){return fract(sin(n*12.9898+4.1)*43758.5453);}
/* one set of strands, vr times as fast as the heaviest water. b is constant along the path of one clump, so everything drawn from it falls with it */
float strands(float X,float y,float tf,float w,float lip,float vr,float cell,float sd){
  float b=tf/vr-uTime,q=X/w*(lip+.034*y);q+=(texture(uN3,vec3(q/60.+sd,b*.09,sd)).a-.5)*min(y*.10,9.);
  vec4 F=texture(uN3,vec3(q/(cell*3.4)+sd*3.,b*.30,sd*1.7)),S=texture(uN3,vec3(q/(cell*7.)+sd,b*.13,sd*.7));float s=0.;
  for(int k=0;k<2;k++){ /* clumps like rockets: a sharp heavy head below, a tail that thins upward, then a gap */
    float c=q/cell+float(k)*.5+(F.g-.5)*.7,id=floor(c),r=h1(id+sd*7.+float(k)*31.),P=1.5+1.9*h1(id*1.7+sd+float(k)*11.),f=fract(b/P+r*9.+(F.r-.5)*.5);
    s+=smoothstep(.5,.12,abs(fract(c)-.5))*pow(f,1.3)*smoothstep(1.,.90,f)*(.45+.9*h1(id*3.1+sd*2.+floor(b/P+r*9.)));}
  float br=smoothstep(1.,26.,y),e=1.-smoothstep(.42,1.,abs(X)/w+(F.g-.5)*1.5*br+(S.a-.5)*.8*br);
  return e*mix(.62+.5*F.r,smoothstep(.16,.80,s*.85+(S.r-.5)*.95+(F.b-.35)*.35),br);
}
void main(){
  float X=vA.x,y=vA.y,tf=vA.z,u=vA.w,sd=vS.y,st=vS.z,lip=vS.w,cut=vK.y,far=smoothstep(cut*.30,cut*1.05,u);
  float sw=texture(uCurl,vec3(sd,(tf-uTime)*.045,.3)).x,sw2=texture(uCurl,vec3(sd*1.3,(tf*2.4-uTime)*.022,.7)).x; /* slow gusts; the finer water swings further */
  float w=lip+y*.038,a1=strands(X-sw*y*.030,y,tf,w,lip,1.,4.6,sd),a2=strands(X-sw*y*.045-y*.012,y,tf,w*1.25+1.,lip,.66,6.4,sd+5.3);
  float A=clamp(a1*.80+a2*.55*smoothstep(4.,40.,y),0.,1.)*(.35+.60*st)*(1.-.88*far);
  float h=vK.z*1.5*clamp(texture(uN3,vec3(X/26.+sd*2.,.37,sd)).g*2.-.5,0.,1.);A*=smoothstep(h,h+2.5,y);if(cut>2.)A*=smoothstep(1.,.92,u); /* cut > 2: it strikes something and ends there */
  if(vK.z>0.&&y<50.){ /* a broken lip: threads leave the crack beside the mouth, each from its own height, and run into the fall */
    float q=X/(1.-.5*smoothstep(0.,46.,y)),hw=lip+vK.z,t=0.;for(int k=0;k<2;k++){float c=q/3.8+float(k)*.5+sd,id=floor(c),r=h1(id*1.9+sd+float(k)*17.),s0=vK.z*1.9*h1(id*2.7+sd*3.+float(k)*5.);
      t=max(t,smoothstep(.5,.10,abs(fract(c)-.5))*smoothstep(1.,.72,abs(q)/hw)*smoothstep(.08,.45,r)*smoothstep(s0,s0+3.,y));}
    A=max(A,t*(.40+.65*texture(uN3,vec3(q/16.+sd,(tf-uTime)*.45,sd*1.1)).r)*(.25+.60*st)*smoothstep(50.,24.,y));}
  /* side spray: leaves the edge of the falling water and slants away downwind, slower than the water it came from */
  float xs=X-sw*y*.030-w*.45,b3=y/27.-uTime,n3=xs-y*.30;vec4 Q=texture(uN3,vec3(n3/52.+sd,b3*.17,sd+.2)),Q2=texture(uN3,vec3(n3/20.+sd,b3*.45+Q.r*.4,sd+.6));
  float ws=6.+w*.85+y*.060,B=smoothstep(-.7,.25,xs/ws)*exp(-max(xs,0.)/ws*1.5)*smoothstep(.36,.80,Q.b*.62+Q2.r*.42+(Q.r-.5)*.5)*smoothstep(5.,60.,y)*(1.-.70*far)*(.26+.62*st);
  /* the veil: nearly all of the water by the last third. It hangs, folds and drifts */
  float wv=lip+5.+y*(.080+.045*st),xv=(X-sw2*y*.075-y*.022)/wv,b2=y/13.-uTime,m=xv*wv;vec4 V=texture(uN3,vec3(m/190.+sd-uTime*.006,b2*.030,sd+uTime*.004)),V2=texture(uN3,vec3(m/70.+sd+V.r*.6,b2*.075,sd*1.3+uTime*.006));
  float e=max(0.,exp(-2.6*xv*xv*(1.+.9*(V2.r-.5)))-.05),C=e*smoothstep(.22,.82,V.r*.55+V2.r*.34+V2.b*.22)*smoothstep(.02,.24+.40*cut,u)*(y<u*400.?smoothstep(1.,.55,u+(V.r-.5)*.4):smoothstep(1.,.86,u))*(.20+.58*st); /* short falls are seen down to the foot: let theirs dissolve */
  float a=1.-(1.-A)*(1.-B)*(1.-C),k=(A*1.+B*.80+C*mix(.62,.84,V2.r))/max(A+B+C,1e-4);
  float soft=clamp((sceneDistance(gl_FragCoord.xy)-length(vW-uCam))*.05+.25,0.,1.),f=fogTransmittance(vW);a*=soft;if(a<.002)discard;
  /* moonlit grey-blue, never white; warm only where lamps stand at the lip */
  vec3 L=vec3(.66,.80,.96)*uGain*vS.x*k*(.80+.35*smoothstep(150.,700.,vW.y))+toAmber(fogAmbient(vW,normalize(vW-uCam)))*.9+vec3(1.,.42,.11)*.055*vK.x*exp(-y/40.);
  oColor=vec4(L*a*f,a*f);
}` })); m.frustumCulled = false; m.name = 'falls'; m.renderOrder = -3; return m;
}
/** where the big falls land: a heap of spray thrown up in front of the buttresses, and a wider, thinner skirt round it. Tops stand clear of the even fog layer, lit by the sky and by the lamps near the foot */
export function sprayPlumes(leaks: Fall[], minStrength: number): Plume[] {
  return leaks.filter(l => l.strength >= minStrength && l.cloud !== 0).flatMap((l, i) => { const s = l.strength * (l.cloud ?? 1), g = l.mist ?? l.gain ?? 1, o = l.pos[1] - l.fall, out = reachOut(l, l.fall), le = l.lean ?? 0, at = (k: number, y: number, side0 = 0, side = side0 - k * 0.42 /* shot 5 looks 25 degrees east: a cloud nearer to the lens has to stand further west to stay under its fall */): V3 => [l.pos[0] + l.out[0] * (out + k) + l.out[2] * (le + side), o + y, l.pos[2] + l.out[2] * (out + k) - l.out[0] * (le + side)], r = 66 + 62 * s + l.width, k0 = l.kind === 'gate' ? 172 : 110 - Math.min(90, l.jet ?? 0), hero = l.strength > 0.95;
    const c = (p: V3, b: V3, dens: number, sky: number, n: number): Plume => ({ p, H: 0, r0: 0, k: 0, v: 0, dens, sky: sky * g, bank: b, drift: [3, 0, 4], seed: 38 + i * 3.1 + n, tile: (170 + r * 1.1) * (hero ? 0.8 : 1), wisp: hero ? 0.45 : 0, amb: 1.5, fade: l.soft ? 1 : 0.5, torn: l.soft ? 0.85 : hero ? 0.65 : 0.6 });
    // what runs out from under the heap, over the roofs and down the streets toward us: low, patchy tongues, thinner the further they get
    const spill = Array.from({ length: 6 }, (_, j): Plume => { const h = (n: number) => hash2(i * 13 + j, 40 + n), k = k0 + 70 + 88 * j + 60 * h(0), w = 0.86 ** j, ry = 30 + 22 * h(1); return { p: at(k, ry + 6, (h(2) - 0.5) * r * (1.6 + 0.35 * j) + k * 0.1), H: 0, r0: 0, k: 0, v: 0, dens: 0.032 * s * w, sky: 0.28 * s * g * w, bank: [r * (0.45 + 0.5 * h(3)), ry, r * (0.6 + 0.7 * h(4))], drift: [3, 0, 5], seed: 611 + i * 7.3 + j * 2.9, tile: 130 + 90 * h(5), wisp: 0.25, amb: 1.5 * w, torn: 0.35 }; });
    return [...spill, c(at(k0, 122), [r * 1.15, 126, r * 0.8], (hero ? 0.012 : 0.018) * s, (hero ? 0.55 : 0.70) * s, 0), c(at(k0 + 60, 98, r * 0.25), [r * 2.2, 92, r], 0.013 * s, 0.32 * s, 1)]; }); // buttresses stand 140 to 165 m proud of the face
}
export { LEAKS };
