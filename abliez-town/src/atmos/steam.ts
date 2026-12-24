/**
 * STEAM AND MIST as small ray-marched volumes, never as cards. Each plume is a box in which the shader marches a density field that is a pure function of (position, t):
 * a rising, spreading, meandering column, folded by two rounds of divergence-free flow so it curls instead of boiling, and cut by a condensation threshold that rises with height,
 * so it thins into wisps and dissolves at the edges as real steam does. Light comes from the shot's own lamps through a forward-scattering phase, with one self-shadow sample.
 * Few steps per pass; every pass starts them elsewhere, so 64 passes integrate several hundred.
 */
import * as THREE from 'three';
import type { V3 } from '../core/types';
import { SHUTTER, WALL } from '../core/canon';
import { createLook } from '../lighting/index';
import { makeForwardMaterial } from '../renderer/forward';
import { BANK_GLSL, PHASE_GLSL, type LightBank } from './lights';
import { noiseTextures } from './noise3d';
import { AMBER_GLSL } from './amber';

export interface Plume {
  /** mouth of the source */ p: V3;
  /** metres it rises before it is gone */ H: number;
  /** radius at the source, and metres it widens per metre */ r0: number; k: number;
  /** rise speed m/s */ v: number;
  /** extinction per metre at the source */ dens: number;
  /** where the top has drifted to, metres [x, z] */ lean?: [number, number];
  /** 0 = smooth mist, 1 = thin sheets and threads */ wisp?: number;
  seed: number;
  /** pale light from the open sky on its upper side, self-shadowed: gives a bank a shaped top */ sky?: number;
  /** size of the noise tile in metres; default from the radius */ tile?: number;
  /** flat bank instead of a column: half axes in metres, centred on p. H, r0 and k are ignored */ bank?: V3;
  /** velocity of a bank, m/s */ drift?: V3;
  /** 0..1: how far the underside and the rim of a bank are eaten into wisps, so that it never ends on a level line. default 0 */ torn?: number;
  /** multiplies lamp light / ambient light */ glow?: number; amb?: number;
  /** how much a column snakes, 0..1. default 1 */ snake?: number;
  /** how fast it is gone with height, 0..1. default 0.5. A bank only knows 1: it fades out toward its top */ fade?: number;
}
const VERT = /* glsl */`
in vec4 iA,iB,iC,iD,iE,iF,iG;in vec4 iH;
flat out vec4 vA,vB,vC,vD,vE,vF,vG,vH;out vec3 vW;
void main(){vA=iA;vB=iB;vC=iC;vD=iD;vE=iE;vF=iF;vG=iG;vH=iH;vW=iD.xyz+position*2.*iE.xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
/* A: base xyz, H (of a bank: torn) | B: r0,k,v,dens | C: lean xz, wisp, seed | D: box centre, tile | E: box half, fade | F: lamps 0-3 | G: lamps 4-5, glow, amb | H: bank half axes (y > 0 = bank), or x = how much a column snakes; w: light from the sky ; bank drift packed in C.xy */
export const PLUME_FRAG = (steps: number, city = false) => /* glsl */`
precision highp float;precision highp int;precision highp sampler3D;
flat in vec4 vA,vB,vC,vD,vE,vF,vG,vH;in vec3 vW;uniform sampler3D uN3,uCurl;uniform vec3 uMoonL,uMoonI;
${BANK_GLSL}${PHASE_GLSL}${city ? AMBER_GLSL : ''}
float body(vec3 p){
  vec3 q=p-vA.xyz;float puff=.6,t=uTime,sd=vC.w,ti=1./vD.w,h,v,r,e;vec3 c;
  if(vH.y>0.){ /* a bank: a flattened heap, moving sideways */
    vec3 a=q/vH.xyz;e=dot(a.xz,a.xz);h=a.y*.5+.5;if(e>1.||h<=0.||h>=1.)return 0.;v=.05*vD.w;c=(q-vec3(vC.x,0.,vC.y)*t)*ti+sd*vec3(.71,.13,.37);
  }else{
    h=q.y/vA.w;if(h<=0.||h>=1.)return 0.;v=vB.z;r=vB.x+vB.y*q.y;q.xz-=vC.xy*h*(.12+.88*h);
    puff=texture(uN3,vec3(sd*.37,(q.y-v*t)/(vD.w*2.6),sd*.21+.02*t)).r+.55*(texture(uN3,vec3(sd*.71+.3,(q.y-v*1.12*t)/(vD.w*1.1),.6)).r-.5);r*=.72+.62*smoothstep(.30,.72,puff);
    /* the column snakes: two slow waves that ride up with the steam and grow with height, never in step with a neighbour's */
    float s=(q.y-v*.8*t)/(r*.35+vD.w*.42),g=1.-exp(-q.y/(vB.x*7.));q.xz-=vH.x*g*r*(.40*vec2(sin(s*1.9+sd*7.),sin(s*1.63+sd*11.+1.))+.17*vec2(sin(s*4.3+sd*3.+t*.31),cos(s*3.7+sd*5.-t*.27)));
    e=dot(q.xz,q.xz)/(r*r);if(e>3.2)return 0.;c=vec3(q.x,q.y-v*t,q.z)*ti+sd*vec3(.71,.13,.37);
  }
  c.y*=.88;float ev=v*t*ti;
  vec3 w=texture(uCurl,c*.42+vec3(.1,.13*ev,.02*t)).xyz;c+=w*.170;    /* large folds */
  w=texture(uCurl,c*1.45+vec3(.3,-.30*ev,.1)).xyz;c+=w*.052;          /* each finer round slips past the one before: this is the curling */
  w=texture(uCurl,c*3.6+vec3(.7,.45*ev,.4)).xyz;c+=w*.010;
  vec4 A=texture(uN3,c),B=texture(uN3,c*2.7+.37);float wi=vC.z,n=mix(A.r,A.b*1.2+.06,wi)+(mix(B.g,B.b*1.15,wi)-.45)*mix(.45,.72,wi);
  if(vH.y>0.){float top=.35+.65*smoothstep(1.,.0,h),th=mix(.30,.74,h)+.30*e,fl=0.,wd=.22;
    if(vA.w>0.){ /* the floor hangs at a different height every sixty metres or so, and thins from there up */
      float g=texture(uN3,vec3(c.x*.55+.2,.31,c.z*.55)).r;fl=vA.w*.40*smoothstep(.30,.68,g);float lo=1.-smoothstep(fl,fl+.36,h);th+=vA.w*(.30*lo*lo+.06*e);wd=mix(.22,.28,vA.w);}
    return vB.w*smoothstep(0.,wd,n-th+.12)*smoothstep(fl,fl+.16+.12*vA.w,h)*top*(1.-e)*(vE.w>.9?smoothstep(1.,.62,h):1.);}
  /* vapour thins as the column widens; what is left condenses only where it is thick enough, so the edge breaks up instead of blurring */
  float sh=exp(-e*1.35),th=mix(.12,.16+1.05*vE.w,h*h*.45+h*.55),d=sh*(.34+1.35*n)-th-(1.-smoothstep(.30,.64,puff))*.36*smoothstep(0.,.35,h);
  return d<=0.?0.:vB.w*d*(.55+2.2*d)*smoothstep(0.,.03,h)*smoothstep(1.,.55,h)*(.10+.90*vB.x/(vB.x+vB.y*q.y));
}
void main(){
  vec3 ro=uCam,rd=normalize(vW-uCam),inv=1./rd,a=(vD.xyz-vE.xyz-ro)*inv,b=(vD.xyz+vE.xyz-ro)*inv,lo=min(a,b),hi=max(a,b);
  float t0=max(max(lo.x,lo.y),max(lo.z,.05)),t1=min(min(hi.x,hi.y),min(hi.z,sceneDistance(gl_FragCoord.xy)));if(t1<=t0+1e-3)discard;
  float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),np=${SHUTTER.toFixed(8)}/uPassDt,am=np<12.?1.:1.5/np,A=(ig-.5)*am,A2=(fract(ig*13.7)-.5)*am/* the passes stratify the march; a full-step dither per pixel never averages out and shows as dots. Few passes (preview) still need it */,j=fract(uRand.x+A),j2=fract(uRand.y+A2),dt=(t1-t0)/${steps}.,T=1.,W=0.,pick=t0;
  for(int i=0;i<${steps};i++){float s=t0+dt*(float(i)+j),d=body(ro+rd*s);if(d<=0.)continue;float e=exp(-d*dt),w=T*(1.-e);T*=e;W+=w;float u=j2*W;if(u<w){pick=s;j2=u/w;}else j2=(u-w)/max(W-w,1e-6);}
  if(W<.0008)discard;
  vec3 P=ro+rd*pick,S=${city ? 'toAmber(fogAmbient(P,rd))' : 'fogAmbient(P,rd)'}*vG.w*1.6;float best=0.;vec3 bu=vec3(0.),bl=vec3(0.);
  for(int i=0;i<6;i++){float id=i<4?vF[i]:vG[i-4];if(id<0.)break;vec3 u;float d;vec3 l=lampAt(int(id),P,u,d);float E=max(l.r,max(l.g,l.b));l/=1.+E*.07;/* far from its lamp, steam is lit by everything around it: weak light goes grey and a little cold */l=mix(vec3(.82,1.,1.16)*dot(l,vec3(.2126,.7152,.0722)),l,.25+.75*smoothstep(.3,2.6,E));l*=mistPhase(-dot(u,rd))*vG.z;float m=max(l.r,max(l.g,l.b));if(m>best){S+=bl;best=m;bu=u;bl=l;}else S+=l;}
  if(best>0.){float L=vH.y>0.?vH.y:1.6*(vB.x+vB.y*(P.y-vA.y));float d=body(P-bu*L*(.1+.9*fract(uRand.z+A2)));bl*=.25+.75*exp(-d*L*.9);S+=bl;}
  if(vH.w>0.){float ry=vH.y>0.?vH.y:vA.w*.4,d=body(P+vec3(-.35,.9,.25)*ry*.45),k=vH.y>0.?clamp((P.y-vA.y)/ry*.5+.5,0.,1.):1.;S+=vH.w*vec3(.60,.76,.92)*(.10+.90*k*k)*exp(-d*ry*1.1);}
  /* the moon, where the Wall does not stand in its way */
  if(uMoonI.g>0.){float back=${WALL.radius.toFixed(1)}-length(P.xz-vec2(${WALL.cx.toFixed(1)},${WALL.cz.toFixed(1)})),lim=${WALL.height.toFixed(1)}-back*uMoonL.y/length(uMoonL.xz);S+=uMoonI*mistPhase(dot(uMoonL,rd))*smoothstep(-30.,50.,P.y-lim)*2.;}
  float f=fogTransmittance(P);oColor=vec4(S*W*f,W*f);
}`;
/** all plumes of one shot in one draw, far ones first */
export function makeSteam(list: Plume[], bank: LightBank, eye: V3, steps = 6, moonlit = false): THREE.Mesh {
  const d2 = (p: V3) => (p[0] - eye[0]) ** 2 + (p[1] - eye[1]) ** 2 + (p[2] - eye[2]) ** 2, L = [...list].sort((a, b) => d2(b.p) - d2(a.p)), n = L.length;
  const A = [0, 1, 2, 3, 4, 5, 6, 7].map(() => new Float32Array(n * 4));
  L.forEach((o, i) => {
    const b = o.bank, R = o.r0 + o.k * o.H, le = o.lean ?? [0, 0], m = R * 2.5; let c: V3, h: V3;
    if (b) { c = o.p; h = b; } else { const x0 = Math.min(0, le[0]) - m, x1 = Math.max(0, le[0]) + m, z0 = Math.min(0, le[1]) - m, z1 = Math.max(0, le[1]) + m; c = [o.p[0] + (x0 + x1) / 2, o.p[1] + o.H / 2, o.p[2] + (z0 + z1) / 2]; h = [(x1 - x0) / 2, o.H / 2, (z1 - z0) / 2]; }
    const at = (u: number): V3 => b ? [o.p[0] + (u - 0.5) * b[0], o.p[1] + (u - 0.5) * b[1], o.p[2]] : [o.p[0] + le[0] * u, o.p[1] + o.H * u, o.p[2] + le[1] * u], lamps = bank.strongest([at(0.1), at(0.35), at(0.65)], 6), s = b ? [o.drift?.[0] ?? 0, o.drift?.[2] ?? 0] : le;
    A[0].set([...o.p, b ? o.torn ?? 0 : o.H], i * 4); A[1].set([o.r0, o.k, o.v, o.dens], i * 4); A[2].set([s[0], s[1], o.wisp ?? 0.6, o.seed * 1.37 % 19], i * 4); A[3].set([...c, o.tile ?? 3.4 * (o.r0 + o.k * o.H * 0.45)], i * 4); A[4].set([...h, o.fade ?? 0.5], i * 4); A[5].set(lamps.slice(0, 4), i * 4); A[6].set([lamps[4], lamps[5], o.glow ?? 1, o.amb ?? 1], i * 4); A[7].set(b ? [...b, o.sky ?? 0] : [o.snake ?? 1, 0, 0, o.sky ?? 0], i * 4);
  });
  const g = new THREE.InstancedBufferGeometry(), box = new THREE.BoxGeometry(1, 1, 1); g.setAttribute('position', box.getAttribute('position')); g.setIndex(box.getIndex()); 'ABCDEFGH'.split('').forEach((k, i) => g.setAttribute('i' + k, new THREE.InstancedBufferAttribute(A[i], 4))); g.instanceCount = n;
  const N = noiseTextures(), moon = createLook().moon(bank.shot), open = moonlit ? moon.irradiance : [0, 0, 0] as V3, mat = makeForwardMaterial({ vertexShader: VERT, fragmentShader: PLUME_FRAG(steps, moonlit), uniforms: { ...bank.uniforms, uN3: N.noise, uCurl: N.curl, uMoonL: { value: new THREE.Vector3(...moon.dir) }, uMoonI: { value: new THREE.Vector3(...open) } }, side: THREE.BackSide });
  mat.depthTest = false; // the far side of the box may be inside a wall: the march ends at sceneDistance() instead
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.name = 'steam'; return mesh;
}
