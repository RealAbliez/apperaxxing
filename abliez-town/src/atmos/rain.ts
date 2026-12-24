/**
 * RAIN. Every drop is one thin quad: a real drop of 0.6 to 2.4 mm falling at its real speed, drawn as long as it travels in one pass, so the average over the shutter is one unbroken streak.
 * You see it where lamps stand behind it (forward scattering), hardly at all elsewhere. Drops wrap inside boxes that ride with the camera; they fade near the box walls, so nothing pops.
 * They stop on awnings, tarps and the deck (roof.ts) and on the umbrella.
 */
import * as THREE from 'three';
import type { CameraState, CityContext, ShotDef, ShotId, V3 } from '../core/types';
import { SHUTTER } from '../core/canon';
import { Rng } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { figureAt } from '../layout/hero';
import { SHOTS } from '../layout/shots';
import { BANK_GLSL, PHASE_GLSL, type LightBank } from './lights';
import { ROOF_GLSL, type Edge, type RoofMap } from './roof';

export interface RainLayer { /** box in metres: across, up, along the view */ box: V3; n: number; /** box starts this far in front of the lens */ from: number; /** visual gain: how many real drops one stands for */ gain: number }
export interface RainOpts { layers: RainLayer[]; seed: string; /** mean slant m/s */ slant: V3; /** haze per metre used to dim far drops */ haze: number; ambient: V3; umbrella?: boolean; /** lamps by grid cell */ grid: Record<string, THREE.IUniform>; roof: RoofMap | null; /** a window [x0, x1, y0, y1] on the plane z: rain seen through it (in front of dark or red coats) is thinner, half as bright, and every drop has its own slant */ calm?: { z: number; box: [number, number, number, number] } }

/** shared by rain, splashes and drips */
const HEAD = /* glsl */`
precision highp float;precision highp sampler3D;
uniform sampler3D uLGrid;uniform vec3 uLMin,uLMax,uAmb;uniform vec2 uLens;uniform float uHaze;uniform vec3 uFwd,uAnchor;
${BANK_GLSL}${PHASE_GLSL}
/* light a clear drop at p sends to the eye, per unit of its cross-section */
vec3 dropLight(vec3 p,vec3 toEye){
  vec3 k=(p-uLMin)/(uLMax-uLMin);if(any(lessThan(k,vec3(0.)))||any(greaterThanEqual(k,vec3(1.))))return uAmb;vec4 id=texelFetch(uLGrid,ivec3(k*vec3(textureSize(uLGrid,0))),0);vec3 s=uAmb;
  for(int i=0;i<4;i++){if(id[i]<.5)break;vec3 u;float d;vec3 e=lampAt(int(id[i]-.5),p,u,d);float c=dot(u,toEye);s+=e/(1.+max(e.r,max(e.g,e.b))/5.)*(.55*hg(c,.86)+.33*hg(c,.45)+.12*.0796);}
  for(int i=0;i<2;i++){if(uMovers[i]<0.)break;vec3 u;float d;vec3 e=lampAt(int(uMovers[i]),p,u,d);float c=dot(u,toEye);s+=e/(1.+max(e.r,max(e.g,e.b))/5.)*(.55*hg(c,.86)+.33*hg(c,.45)+.0096);}
  return s;
}
/* DEFOCUS WITHOUT DOTS. Each pass looks through another point of the lens, so a tiny bright thing out of focus lands as one dot per pass. Here a drop is moved to cancel that offset exactly:
   every pass then draws it on the same straight line, and its blur is drawn as real width: half the circle of confusion, in metres at the drop */
vec3 unlens(vec3 p){return (uCam-uAnchor)*(1.-dot(p-uAnchor,uFwd)/uLens.y);}
float blur(float d){return uLens.x*abs(d-uLens.y)/uLens.y*.5;}
/* the nearest drops would be wide faint smears over the whole picture: they are left out */
float nearFade(float d){return smoothstep(.0044,.0016,blur(d)/d*step(d,uLens.y));}
`;
const FRAG = /* glsl */`
in vec2 vQ;flat in vec3 vC;
void main(){float a=(1.-vQ.x*vQ.x)*smoothstep(1.,.62,abs(vQ.y));oColor=vec4(vC*a,0.);}`;
const quad = (g: THREE.InstancedBufferGeometry) => { g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const fwd = (cam: (t: number) => CameraState, t: number) => { const c = cam(t), f = [0, 1, 2].map(i => c.target[i] - c.pos[i]), l = Math.hypot(...f); return { c, f: f.map(v => v / l) as V3 }; };

/** lens and camera numbers every drop shader needs, as pure functions of t */
export function dropUniforms(ctx: CityContext, o: { ambient: V3; haze: number; grid: Record<string, THREE.IUniform> }, bank: LightBank) {
  const camera = (shot: ShotId) => (ctx.root.userData.shot as Partial<ShotDef> | undefined)?.camera ?? SHOTS[shot - 1].camera;
  const u: Record<string, THREE.IUniform> = { ...bank.uniforms, ...o.grid, uAmb: { value: new THREE.Vector3(...o.ambient) }, uHaze: { value: o.haze }, uLens: { value: new THREE.Vector2(0.02, 10) }, uFwd: { value: new THREE.Vector3() }, uCamV: { value: new THREE.Vector3() }, uAnchor: { value: new THREE.Vector3() }, uUmb: { value: new THREE.Vector4(0, -99, 0, 0) } };
  const set = (t: number, shot: ShotId, umbrella = false) => { const cam = camera(shot), { c, f } = fwd(cam, t), a = cam(t - 0.01).pos, b = cam(t + 0.01).pos; u.uLens.value.set(c.focal / c.fstop / 1000, c.focus); u.uFwd.value.set(...f); u.uAnchor.value.set(...c.pos); u.uCamV.value.set((b[0] - a[0]) / 0.02, (b[1] - a[1]) / 0.02, (b[2] - a[2]) / 0.02); if (umbrella) { const p = figureAt(t).umbrella; u.uUmb.value.set(p[0], p[1], p[2], 0.6); } };
  return { u, set };
}
export function makeRain(o: RainOpts, U: Record<string, THREE.IUniform>): THREE.Mesh {
  const n = o.layers.reduce((a, l) => a + l.n, 0), A = new Float32Array(n * 4), B = new Float32Array(n * 4), C = new Float32Array(n * 2), r = new Rng(o.seed); let q = 0;
  for (const l of o.layers) for (let i = 0; i < l.n; i++, q++) { const d = 0.6 + 1.5 * Math.pow(r.next(), 2.2) + (r.next() < 0.04 ? 0.7 : 0), v = 9.65 - 10.3 * Math.exp(-0.6 * d); /* Atlas: fall speed from diameter in mm */ A.set([r.next(), r.next(), r.next(), d * 0.0005], q * 4); B.set([...l.box, v], q * 4); C.set([l.from, l.gain], q * 2); }
  const g = quad(new THREE.InstancedBufferGeometry()); g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(B, 4)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(C, 2)); g.instanceCount = n;
  const m = new THREE.Mesh(g, makeForwardMaterial({
    uniforms: { ...U, ...(o.roof?.uniforms ?? {}), uSlant: { value: new THREE.Vector3(...o.slant) }, uCalm: { value: new THREE.Vector4(...(o.calm?.box ?? [0, 0, 0, 0])) }, uCalmZ: { value: o.calm?.z ?? 0 } }, defines: { ...(o.roof ? { ROOF: 1 } : {}), ...(o.calm ? { CALM: 1 } : {}) },
    vertexShader: HEAD + (o.roof ? ROOF_GLSL : '') + /* glsl */`
in vec4 iA,iB;in vec2 iC;uniform vec3 uCamV,uSlant;uniform vec4 uUmb,uCalm;uniform float uCalmZ;out vec2 vQ;flat out vec3 vC;
void main(){
  gl_Position=vec4(2.,2.,2.,1.);float rad=iA.w,h=fract(iA.x*57.3+iA.z*31.7);vec3 F=normalize(vec3(uFwd.x,uFwd.y*.6,uFwd.z)),R=normalize(cross(F,vec3(0.,1.,0.))),Y=vec3(0.,1.,0.);
  /* wrap in a world-aligned box that rides ahead of the lens */
  vec3 B=iB.xyz,ctr=uAnchor+F*(iC.x+B.z*.5),vel=vec3(uSlant.x*(.7+.6*h),-iB.w,uSlant.z*(.7+.6*h));B.xz=abs(vec2(R.x,R.z))*iB.x+abs(vec2(F.x,F.z))*iB.z;
  vec3 k=fract(iA.xyz+(vel*uTime-ctr)/B),p=ctr+(k-.5)*B;
  vec3 e=p-uCam;float d=length(e);if(dot(e,uFwd)<.25)return;vec3 f3=min(k,1.-k)*2.,edge=smoothstep(vec3(0.),vec3(.12),f3);float fade=edge.x*edge.z*edge.y*nearFade(d);if(fade<.004)return;
  #ifdef ROOF
  if(p.y<roofY(p.xz))return;
  #endif
  vec2 um=p.xz-uUmb.xz;if(p.y<uUmb.y+.05&&dot(um,um)<uUmb.w*uUmb.w)return;
  float calm=0.;
  #ifdef CALM
  {vec2 q=uAnchor.xy+(p-uAnchor).xy*((uCalmZ-uAnchor.z)/(p.z-uAnchor.z)),a=smoothstep(uCalm.xz-.35,uCalm.xz+.1,q),b=smoothstep(uCalm.yw+.35,uCalm.yw-.1,q);calm=a.x*a.y*b.x*b.y;
  float g=fract(iA.y*83.1+iA.x*19.7),om=6.2832*(.9+.8*g),ph=om*uTime+g*61.;p+=R*(calm*.085*sin(ph));vel+=R*(calm*.085*om*cos(ph));} /* gusts between the stalls: a few centimetres of sway, a few degrees of slant */
  #endif
  vec3 rel=vel-uCamV;float len=length(rel),hl=len*uPassDt*1.15+rad;/* each pass overlaps its neighbours: the streak is one even line */vec3 ax=rel/len,sd=cross(ax,e/d);float sl=length(sd);if(sl<.05)return;sd/=sl;
  float w0=rad*.8,px=mix(1.,.72,calm),w=length(vec2(max(w0,px*d/uPxPerRad),blur(d)));p+=unlens(p);float bright=(.25+2.25*h*h)*mix(1.,.5*px,calm);/* uneven, mean 1 */float hh=hl+(w-w0);vQ=position.xy;p+=sd*position.x*w+ax*position.y*hh;
  vC=dropLight(p,-e/d)*(iC.y*3.14159*rad*rad/(4.*w*hh)*1.85*bright*fade*exp(-d*uHaze));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`, fragmentShader: FRAG })); m.frustumCulled = false; m.name = 'rain'; return m;
}
/** where a splash happens: x, z inside the area, chosen anew every period */
export interface SplashOpts { n: number; x: [number, number]; z: [number, number]; seed: string; roof: RoofMap; gain: number; drips: { p: V3; period: number; phase: number }[] }
export function makeSplashes(o: SplashOpts, U: Record<string, THREE.IUniform>): THREE.Mesh {
  const n = o.n + o.drips.length, A = new Float32Array(n * 4), B = new Float32Array(n * 4), r = new Rng(o.seed);
  for (let i = 0; i < o.n; i++) { A.set([0, -1e3, 0, r.next()], i * 4); B.set([r.range(0.16, 0.4), r.next() * 97, Math.exp(r.gauss(0, 0.35)) * 0.015, 0], i * 4); } o.drips.forEach((d, j) => { const i = o.n + j; A.set([...d.p, d.phase], i * 4); B.set([d.period, r.next() * 97, r.range(0.024, 0.042), 1], i * 4); });
  const g = quad(new THREE.InstancedBufferGeometry()); g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, makeForwardMaterial({
    uniforms: { ...U, ...o.roof.uniforms, uArea: { value: new THREE.Vector4(o.x[0], o.z[0], o.x[1] - o.x[0], o.z[1] - o.z[0]) }, uGain: { value: o.gain } },
    vertexShader: HEAD + ROOF_GLSL + /* glsl */`
in vec4 iA,iB;uniform vec4 uArea;uniform float uGain;out vec2 vQ;flat out vec3 vC;flat out vec3 vS;
float h1(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
void main(){
  gl_Position=vec4(2.,2.,2.,1.);float c=uTime/iB.x+iA.w,n=floor(c),age=(c-n)*iB.x,life=iB.w>.5?.17:.10;if(age>life)return;vec3 p=iA.xyz;float s=h1(vec3(iB.y,mod(n,997.),3.1));
  if(p.y<-500.){p.x=uArea.x+uArea.z*h1(vec3(iB.y,mod(n,997.),1.7));p.z=uArea.y+uArea.w*h1(vec3(iB.y+7.,mod(n,997.),5.3));p.y=roofY(p.xz);}
  vec3 e=p-uCam;float d=length(e),a=age/life;if(e.y>.0||d>32.||d<.8)return;float R=iB.z*(.6+.8*s)*(.45+1.5*sqrt(a));vec3 sd=normalize(cross(vec3(0.,1.,0.),e));
  float mn=1.1*d/uPxPerRad+blur(d),W=max(R,mn);p+=unlens(p);vQ=vec2(position.x,position.y*.5+.5);vS=vec3(a,s,smoothstep(.5,1.3,mn/R));p+=sd*position.x*W+vec3(0.,(position.y*.5+.5)*max(R*1.15,mn*1.4)+.002,0.);
  vC=dropLight(p,-e/d)*(uGain*(1.-a)*(1.-a)*exp(-d*uHaze)*min(1.,R*R/(W*W))*nearFade(d)*.16);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`, fragmentShader: /* glsl */`
in vec2 vQ;flat in vec3 vC;flat in vec3 vS;
void main(){float x=abs(vQ.x),y=vQ.y,a=vS.x;/* a crown seen from the side: a rim of jets leaning out, and beads thrown from their tips */
  float rim=exp(-pow((x-(.30+.42*y))*7.,2.))*smoothstep(.95,.1,y)*(.55+.45*sin(vQ.x*19.+vS.y*40.)),foot=exp(-y*7.)*(1.-x*x)*.7,b=0.;
  for(int i=0;i<4;i++){float k=float(i)+.5,h=fract(sin(k*12.9+vS.y*78.)*43758.5);vec2 o=vec2((h*2.-1.)*(.35+.6*a),(.45+.5*fract(h*7.))*4.*a*(1.02-a*.95)),q=vQ-o;b+=exp(-dot(q,q)*150.)*1.5;}
  vec2 o=vec2(vQ.x,y*2.-1.);/* too small or too soft to have a shape: a plain spot of the same light */oColor=vec4(vC*mix((rim*(1.-.6*a)+foot+b)*smoothstep(1.,.8,x),.75*exp(-3.*dot(o,o))*smoothstep(1.,.7,max(x,abs(o.y))),vS.z),0.);}` })); m.frustumCulled = false; m.name = 'splashes'; return m;
}
/** slow fat drips from rims, cables and pipes, and thin ropes of runoff from the lowest corners */
export function makeDrips(edges: Edge[], seed: string, U: Record<string, THREE.IUniform>, gain: number): { mesh: THREE.Mesh; hits: { p: V3; period: number; phase: number }[] } {
  const r = new Rng(seed), A: number[] = [], B: number[] = [], hits: { p: V3; period: number; phase: number }[] = [];
  edges.forEach((e, i) => { const fall = Math.max(0.3, e.p[1] - e.land), tf = Math.sqrt(2 * fall / 9.4), rope = i % 9 === 4, low = i < edges.length * 0.45, per = rope ? 0.055 : low ? r.range(0.16, 0.9) : r.range(0.6, 3.4), ph = r.next(), k = Math.max(1, Math.ceil(tf / per)), size = rope ? 0.0012 : r.range(0.0016, 0.0026); for (let j = 0; j < k; j++) { A.push(...e.p, e.land); B.push(per * k, (ph + j) / k, size, tf); } hits.push({ p: [e.p[0], e.land, e.p[2]], period: rope ? 0.19 : per, phase: (ph - tf / per) % 1 + 1 }); });
  const g = quad(new THREE.InstancedBufferGeometry()); g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array(A), 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(new Float32Array(B), 4)); g.instanceCount = A.length / 4;
  const m = new THREE.Mesh(g, makeForwardMaterial({ uniforms: { ...U, uGain: { value: gain } }, vertexShader: HEAD + /* glsl */`
in vec4 iA,iB;uniform float uGain;out vec2 vQ;flat out vec3 vC;
void main(){
  gl_Position=vec4(2.,2.,2.,1.);float a=fract(uTime/iB.x+iB.y)*iB.x;if(a>iB.w)return;float v=9.4*a;vec3 p=vec3(iA.x,iA.y-.5*9.4*a*a,iA.z);p.x+=.03*a;p.z+=.05*a;
  vec3 e=p-uCam;float d=length(e),hl=v*uPassDt*1.15+iB.z*1.3,w=length(vec2(max(iB.z,1.0*d/uPxPerRad),blur(d)));p+=unlens(p);vec3 sd=normalize(cross(vec3(0.,1.,0.),e));vQ=position.xy;float hh=hl+(w-iB.z);p+=sd*position.x*w+vec3(0.,position.y*hh,0.);
  vC=dropLight(p,-e/d)*(uGain*3.14159*iB.z*iB.z/(4.*w*hh)*1.85*nearFade(d)*exp(-d*uHaze));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`, fragmentShader: FRAG })); m.frustumCulled = false; m.name = 'drips'; return { mesh: m, hits };
}
