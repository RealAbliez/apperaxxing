/**
 * THE LANTERN WHALE. 300 m of drifting light. The anatomy is a set of parametric surfaces (body, flippers, flukes) baked into a small float atlas
 * (rest position, brightness, normal, spine station). Every point rides a current along one of those surfaces; the vertex shader looks up where it is now,
 * then bends the spine, sculls the flippers, tears the picture where rain crosses it and sheds motes from the trailing edges.
 * Local frame: nose at -Z, up +Y, right +X (same as layout/hero.ts).
 */
import * as THREE from 'three';
import type { CityContext, CityLight, ShotId, V3 } from '../core/types';
import { PALETTE, WHALE, lin } from '../core/canon';
import { Rng, clamp, lerp, smoothstep } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { WHALE_BEAT, whaleAt } from '../layout/hero';
import { whaleRadius, whaleSpine } from '../layout/routes';
const L = WHALE.length, TAU = Math.PI * 2, bump = (x: number, c: number, w: number) => Math.exp(-(((x - c) / w) ** 2)), sg = (x: number, p: number) => Math.sign(x) * Math.pow(Math.abs(x), p);
const curve = (xs: number[], ys: number[]) => (x: number) => { let k = 0; while (k < xs.length - 2 && x > xs[k + 1]) k++; const h = xs[k + 1] - xs[k], t = clamp((x - xs[k]) / h), d = (i: number) => i <= 0 || i >= xs.length - 1 ? 0 : (ys[i + 1] - ys[i - 1]) / (xs[i + 1] - xs[i - 1]), t2 = t * t, t3 = t2 * t, m0 = k === 0 ? (ys[1] - ys[0]) / h : d(k), m1 = k + 1 === xs.length - 1 ? (ys[k + 1] - ys[k]) / h : d(k + 1); return (2 * t3 - 3 * t2 + 1) * ys[k] + (t3 - 2 * t2 + t) * h * m0 + (-2 * t3 + 3 * t2) * ys[k + 1] + (t3 - t2) * h * m1; };
const S = [0, 0.012, 0.03, 0.06, 0.10, 0.15, 0.20, 0.27, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.92, 0.97, 1];
const wW = curve(S, [0.003, 0.018, 0.029, 0.041, 0.053, 0.065, 0.074, 0.083, 0.087, 0.081, 0.067, 0.049, 0.033, 0.0205, 0.0165, 0.0145, 0.008]);
const hU = curve(S, [0.002, 0.007, 0.010, 0.013, 0.018, 0.028, 0.043, 0.061, 0.070, 0.067, 0.057, 0.044, 0.032, 0.0245, 0.0215, 0.0185, 0.010]);
const hD = curve(S, [0.003, 0.019, 0.033, 0.050, 0.067, 0.083, 0.093, 0.095, 0.086, 0.069, 0.051, 0.037, 0.027, 0.0205, 0.0175, 0.0150, 0.008]);
const yC = curve(S, [-0.004, -0.004, -0.003, -0.001, 0.002, 0.004, 0.004, 0.002, 0, 0, 0.002, 0.004, 0.005, 0.004, 0.002, 0, 0]);
/** angle of the mouth line from the top of the head: it climbs behind the chin and drops to a corner under the eye */
const lip = curve([0, 0.02, 0.06, 0.11, 0.155, 0.185, 0.208, 1], [1.62, 1.46, 1.30, 1.24, 1.32, 1.52, 1.86, 1.86]);
const PLEATS = 11;
interface Sm { p: V3; b: number }
/** body: s nose..tail, f angle from the spine -PI..PI */
function body(s: number, f: number): Sm {
  const a = Math.abs(f), mouth = s < 0.215 ? 1 : 0, lp = lip(s), jaw = mouth * smoothstep(lp - 0.05, lp + 0.05, a), up = mouth * (1 - jaw), end = smoothstep(0.215, 0.17, s);
  let w = wW(s) * (1 + 0.055 * jaw * bump(a, lp + 0.22, 0.30) * end - 0.10 * up * smoothstep(0.5, 1.2, a) * end), c = Math.cos(f), n = Math.sin(f), y = c > 0 ? hU(s) * sg(c, 0.92) : hD(s) * sg(c, 0.94);
  let b = 0.060 + 0.05 * smoothstep(0.9, 2.4, a) + 0.05 * bump(s, 0.30, 0.10);
  // throat pleats run from the chin to the navel
  const pl0 = mouth ? lp + 0.16 : lerp(1.62, 1.95, smoothstep(0.21, 0.52, s)), pz = smoothstep(0.02, 0.05, s) * smoothstep(0.60, 0.44, s + 0.10 * Math.abs(a - 2.4) / 1.2), pv = (a - pl0) / (Math.PI - pl0); if (pv > 0 && pz > 0) { const q = Math.pow(0.5 + 0.5 * Math.cos(TAU * (pv * PLEATS + 0.5)), 2.2); w *= 1 + 0.018 * q * pz; y *= 1 + 0.018 * q * pz; b = lerp(b, 0.025 + 0.72 * q * (0.7 + 0.3 * Math.sin(s * 34 + pv * 11)) * (0.55 + 0.45 * pv), pz * smoothstep(0, 0.05, pv)); }
  b += 1.55 * bump(a, lp + 0.02, 0.034) * end * smoothstep(0.004, 0.03, s) * (0.8 + 0.2 * Math.cos(s * 300)) + 0.35 * bump(a, lp - 0.12, 0.03) * end; // jaw line and the lip above it
  const ex = (s - 0.196) / 0.0075, ey = (a - 1.50) / 0.085, er = Math.hypot(ex, ey); b += 1.15 * bump(er, 1.7, 0.45) * smoothstep(0.5, -0.9, ey) + 0.30 * bump(er, 1.6, 0.4) * smoothstep(0.2, 0.9, ey) - 0.05 * bump(er, 0, 1) + 1.5 * bump(er, 0, 0.32); // brow, socket, one spark
  w += 0.0035 * bump(er, 1.0, 1.2);
  const spine = bump(f, 0, 0.055) * smoothstep(0.16, 0.30, s); b += 0.62 * spine * (0.8 + 0.2 * Math.cos(s * 190)) + 0.25 * bump(f, 0, 0.35) * smoothstep(0.55, 0.8, s);
  const fin = smoothstep(0.555, 0.652, s) ** 1.4 * smoothstep(0.682, 0.660, s); y += 0.024 * fin * bump(f, 0, 0.10 + 0.12 * smoothstep(0.65, 0.56, s)); b += 0.35 * fin * bump(f, 0, 0.2);
  y += 0.0016 * bump(f, 0, 0.2) * smoothstep(0.69, 0.72, s) * Math.max(0, Math.cos(s * 240)); // knuckled tail stock
  for (const [q, m] of [[0.0, 0.052], [0.52, 0.045], [1.02, 0.048]]) { const t = bump(a, q * (0.5 + 0.5 * smoothstep(0, 0.1, s)), 0.07) * smoothstep(0.012, 0.03, s) * smoothstep(0.185, 0.14, s), k = Math.pow(Math.max(0, Math.cos((s + q * 0.02) * TAU / m * 2)), 6); b += 0.95 * t * k; y += 0.0022 * t * k * Math.max(0, c); } // tubercles
  b += 0.30 * bump(s, 0.225, 0.012) * bump(a, 2.0, 0.5) + 0.20 * bump(a, 1.25 + 0.5 * smoothstep(0.3, 0.8, s), 0.12) * smoothstep(0.22, 0.35, s) * smoothstep(0.95, 0.7, s); // flank line
  const thin = clamp(Math.hypot(wW(s), hU(s)) / 0.055, 0.10, 1); return { p: [w * L * sg(n, 0.95), (yC(s) + y) * L, (s - 0.5) * L], b: Math.max(0.015, b) * thin * smoothstep(1.0, 0.95, s) };
}
/** flipper in its own frame: span +X, leading edge toward -Z, thickness Y. u root..tip, v round the section */
const chord = curve([0, 0.08, 0.22, 0.42, 0.62, 0.80, 0.92, 0.98, 1], [0.70, 0.80, 0.98, 1, 0.84, 0.64, 0.42, 0.20, 0.03]);
export const FLIPPER = 0.315 * L;
function flipper(u: number, v: number): Sm {
  const C = 0.071 * L * chord(u), th = v * TAU, c = Math.cos(th), t = Math.sin(th), kn = Math.pow(Math.abs(Math.cos(u * Math.PI * 9.5)), 1.6) * smoothstep(0.03, 0.12, u) * smoothstep(1.02, 0.9, u), lead = smoothstep(0.35, 1, c), x = u * FLIPPER, sweep = 0.055 * L * u * u + 0.02 * L * smoothstep(0.75, 1, u);
  const z = -c * C * 0.5 - lead * kn * C * 0.085 + sweep + (c < 0 ? 0.018 * C * Math.sin(u * 46) * -c : 0), y = t * C * 0.085 * Math.pow(0.5 + 0.5 * c, 0.4) * (1.3 - u * 0.6);
  let b = 0.045 + 0.95 * Math.pow(Math.max(0, c), 7) * (0.30 + 1.0 * kn) + 0.42 * Math.pow(Math.max(0, -c), 12) + 0.35 * smoothstep(0.90, 0.985, u); for (const q of [0.55, 0.12, -0.32]) b += 0.36 * bump(c, q * (1 - 0.15 * u), 0.055) * smoothstep(0.95, 0.75, u) * (0.6 + 0.4 * Math.cos(u * 60 + q * 7)); // finger bones
  return { p: [x, y, z], b: b * smoothstep(0, 0.07, u) };
}
/** right fluke: span +X, trailing edge toward +Z, notch at the middle */
export const FLUKE = 0.160 * L;
function fluke(u: number, v: number): Sm {
  const le = curve([0, 0.12, 0.35, 0.6, 0.85, 1], [-0.066, -0.045, -0.014, 0.012, 0.040, 0.066]), te = curve([0, 0.05, 0.16, 0.4, 0.65, 0.85, 1], [0.016, 0.030, 0.039, 0.044, 0.050, 0.060, 0.068]);
  const a = le(u) * L, z1 = te(u) * L + 0.0016 * L * Math.sin(u * 70) * smoothstep(0.05, 0.2, u), C = z1 - a, th = v * TAU, c = Math.cos(th), t = Math.sin(th), z = lerp(z1, a, 0.5 + 0.5 * c), y = t * C * 0.06 * Math.pow(0.52 + 0.48 * c, 0.5) * (1.1 - 0.7 * u) + 0.012 * L * u * u;
  let b = 0.05 + 0.70 * Math.pow(Math.max(0, c), 8) * (0.7 + 0.3 * Math.cos(u * 50)) + 0.85 * Math.pow(Math.max(0, -c), 9) * (0.75 + 0.25 * Math.cos(u * 70)) + 0.35 * smoothstep(0.9, 0.98, u); for (let k = 0; k < 4; k++) b += 0.24 * bump(c, -0.6 + 0.4 * k, 0.05) * (0.5 + 0.5 * Math.cos(u * 40 + k * 2)); return { p: [u * FLUKE, y, z], b: b * smoothstep(0, 0.05, u) };
}
const W = 512, ROWS = [256, 96, 96], H = 448;
let atlas: { A: THREE.DataTexture; B: THREE.DataTexture } | null = null;
function bake() {
  if (atlas) return atlas; const a = new Float32Array(W * H * 4), b = new Float32Array(W * H * 4); let row = 0;
  ROWS.forEach((n, r) => { const f = [body, flipper, fluke][r]; for (let j = 0; j < n; j++, row++) for (let i = 0; i < W; i++) { const u = i / (W - 1), v = r ? j / (n - 1) : (j / (n - 1) * 2 - 1) * Math.PI, m = f(u, v), i4 = (row * W + i) * 4; a.set([...m.p, m.b], i4); } });
  row = 0; ROWS.forEach((n, r) => { const G = (i: number, j: number) => { const q = ((row + j) * W + i) * 4; return [a[q], a[q + 1], a[q + 2]]; }; for (let j = 0; j < n; j++) for (let i = 0; i < W; i++) { const p = G(Math.max(0, i - 1), j), q = G(Math.min(W - 1, i + 1), j), s = G(i, j ? j - 1 : n - 2), t = G(i, j < n - 1 ? j + 1 : 1), U = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], V = [t[0] - s[0], t[1] - s[1], t[2] - s[2]], N = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], l = Math.hypot(...N) || 1, k = r === 0 ? 1 : 1; b.set([N[0] / l * k, N[1] / l * k, N[2] / l * k, i / (W - 1)], ((row + j) * W + i) * 4); } row += n; });
  // outward normals
  row = 0; ROWS.forEach((n, r) => { let s = 0; for (let j = 0; j < n; j += 7) for (let i = 40; i < 400; i += 13) { const q = ((row + j) * W + i) * 4, c = r === 0 ? [0, yC(i / (W - 1)) * L, a[q + 2]] : [a[q], r === 1 ? 0 : 0.012 * L * (i / (W - 1)) ** 2, a[q + 2]]; s += (a[q] - c[0]) * b[q] + (a[q + 1] - c[1]) * b[q + 1]; } if (s < 0) for (let j = 0; j < n; j++) for (let i = 0; i < W; i++) { const q = ((row + j) * W + i) * 4; b[q] = -b[q]; b[q + 1] = -b[q + 1]; b[q + 2] = -b[q + 2]; } row += n; });
  const T = (d: Float32Array) => { const t = new THREE.DataTexture(d as unknown as BufferSource & Float32Array<ArrayBuffer>, W, H, THREE.RGBAFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; }; return atlas = { A: T(a), B: T(b) };
}
/** roll of the tail blades against the body: near side down, so shot 5 looks onto them */
const TWIST = '-.46';
const VERT = /* glsl */`
in vec4 aP;   /* u0, v, region (0 body, 1 flipper, 2 fluke) + 4*mirror, class (0 skin, 1 halo, 2 shed) */
in vec4 aR;   /* random: threshold/brightness, size, phase, speed */
uniform highp sampler2D uA,uB;uniform float uT;uniform mat4 uM,uFL,uFR;uniform vec4 uBend;uniform vec3 uSpeed;uniform float uGain,uDust;
flat out vec4 vCol;flat out vec3 vW;out float vPx;
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 n3(vec3 p){return vec3(sin(p.y*1.7+p.z*.9)+sin(p.z*2.3-p.x),sin(p.z*1.5+p.x*1.1)+sin(p.x*2.1-p.y*1.3),sin(p.x*1.9+p.y*.8)+sin(p.y*2.5-p.z*1.2))*.5;}
float vn(float x){float i=floor(x),f=x-i;return mix(h1(i),h1(i+1.),f*f*(3.-2.*f));}
/* how strongly an edge is drawn along its length: full in places, gone in others, and the pattern creeps */
float patchy(float u,float rg,float t,float s){float x=u*(rg<.5?13.:6.5)+s+t*.16;return smoothstep(.36,.66,.50*vn(x)+.32*vn(x*2.7+5.)+.18*vn(x*7.1+9.));}
vec4 bil(sampler2D s,float u,float v,float r0,float n){vec2 q=vec2(clamp(u,0.,1.)*511.,r0+clamp(v,0.,1.)*(n-1.));vec2 f=fract(q);ivec2 i=ivec2(q),j=min(i+1,ivec2(511,int(r0+n-1.)));return mix(mix(texelFetch(s,i,0),texelFetch(s,ivec2(j.x,i.y),0),f.x),mix(texelFetch(s,ivec2(i.x,j.y),0),texelFetch(s,j,0),f.x),f.y);}
/* the bright rim of a blade fails lightly in a few places, a metre or two at a time. The points stay where they are, so the outline does not move */
float nick(float u,float t,float s){float x=u*17.+s*1.7+t*.12;return 1.-.80*smoothstep(.52,.70,.68*vn(x)+.32*vn(x*2.9+11.));}
/* spine: a travelling wave that grows toward the tail, same formula as layout/routes.ts whaleSpine */
float spineA(float z){return max(0.,.25+z/150.);}
vec2 spineY(float z,float t){float a=spineA(z),b=6.2831853*t/${WHALE_BEAT.toFixed(1)}-1.9*a;return vec2(26.*a*a*sin(b),26.*(2.*a*sin(b)-1.9*a*a*cos(b))/150.);}
void bend(inout vec3 p,inout vec3 n,float zs,float t){vec2 y=spineY(zs,t);float l=inversesqrt(1.+y.y*y.y),s=y.y*l;vec3 q=vec3(p.x,p.y*l-(p.z-zs)*-s,(p.z-zs)*l-p.y*s);p=vec3(q.x,q.y+y.x,q.z+zs);n=vec3(n.x,n.y*l+n.z*s,n.z*l-n.y*s);}
void main(){
  float mir=step(3.5,aP.z)*-2.+1.,rg=aP.z-(mir<0.?4.:0.),cls=aP.w,t=uT,age=0.;
  if(cls>1.5){float life=11.;age=fract(t/life+aR.z)*life;t-=age;}
  float sp=(cls>1.5?0.:rg<.5?.021:rg<1.5?.034:.055)*(.75+.5*aR.w),v=aP.y;
  /* edges: ed = (leading, trailing or back). Where the line is weak its points let go, stay in the air the whale has left, and thin out behind it */
  float k1=h1(aR.z*613.+aR.w*97.),k2=h1(aR.x*441.+aR.z*53.),sd=rg*17.3+(mir<0.?40.:0.),gone=0.,pt=1.;vec2 ed=vec2(0.);
  if(cls<.5){float c=cos(v*6.2831853),ba=abs(v*2.-1.)*3.14159;ed=rg<.5?vec2(0.,exp(-ba*ba/.04)):vec2(smoothstep(.72,.97,c),smoothstep(.60,.95,-c));
    float es=sd+(ed.x>ed.y?7.:0.),TL=46./max(uSpeed.z,1.),life=1.6*TL,a=fract(t/life+k1)*life-.6*TL,tq=a>0.?t-a:t,uq=fract(aP.x+tq*sp);
    /* the blades stay whole, they are what says humpback: only their outer sixth and the notch of the tail come apart */
    float pr=rg<.5?ed.y*.45*(1.-.85*patchy(uq,rg,tq,es))*smoothstep(.86,.70,uq):rg<1.5?.85*smoothstep(.80,.96,uq):max(.80*smoothstep(.82,.97,uq),.55*ed.y*smoothstep(.16,.06,uq));if(a>0.&&k2<pr){gone=a;t=tq;}
    pt=patchy(fract(aP.x+t*sp),rg,t,es);}
  float u=fract(aP.x+t*sp),ends=smoothstep(0.,.02,u)*smoothstep(1.,.96,u);
  v+=(rg<.5?.0035:.006)*sin(u*21.+aR.z*6.28+t*.23)*(.3+aR.w);if(rg<.5)v=fract(v);
  float E=max(ed.x,ed.y);
  float r0=rg<.5?0.:rg<1.5?256.:352.,n=rg<.5?256.:96.;vec4 A=bil(uA,u,v,r0,n),B=bil(uB,u,v,r0,n);vec3 p=A.xyz,N=normalize(B.xyz+1e-5),plate=vec3(0.);float bri=A.w*ends;
  if(cls<.5){if(rg<.5)bri*=mix(1.,mix(.16,1.,pt),E);else if(rg<1.5)bri*=mix(1.,mix(.60,.90,pt)*nick(u,t,sd+(ed.x>ed.y?7.:0.)),E)*mix(1.,.55,smoothstep(.84,1.,u));else bri*=mix(1.15,mix(.40,.72,pt),E)*mix(1.,nick(u,t,sd+(ed.x>ed.y?7.:0.)),max(E,.6))*mix(1.,.5,smoothstep(.86,1.,u));}
  if(cls>.5&&cls<1.5){float h=-log(max(aR.x,.002))*3.2;vec3 d=n3(p*.05+vec3(0,t*.11,aR.z*9.));p+=N*h+d*(1.2+h*.5);bri=rg<.5?.09+.10*A.w:0.;} /* no haze round the blades */
  if(rg<.5){bend(p,N,p.z,t);}
  else if(rg<1.5){float w=u*u;p.y+=(mir>0.?uBend.x:uBend.y)*w*${FLIPPER.toFixed(1)};vec4 q=(mir>0.?uFR:uFL)*vec4(p,1.);N=mat3(mir>0.?uFR:uFL)*N;if(mir<0.)N=N;p=q.xyz;}
  else{p.x*=mir;N.x*=mir;
    /* the blades are not a flat plate: tips trail behind the stroke, and the tail stock twists so one blade is always turned to the eye */
    float uu=u*u;p.y+=(uBend.w+.10*mir*sin(uBend.z*3.+.8))*uu*${FLUKE.toFixed(1)};p.z+=.10*uu*uBend.w*${FLUKE.toFixed(1)};N=normalize(vec3(N.x-2.*uBend.w*u*mir*N.y,N.y,N.z));
    float tw=${TWIST},ct=cos(tw),st=sin(tw);p.xy=vec2(p.x*ct-p.y*st,p.x*st+p.y*ct);N.xy=vec2(N.x*ct-N.y*st,N.x*st+N.y*ct);vec2 pl=normalize(vec2(-2.*uBend.w*u*mir,1.));plate=vec3(pl.x*ct-pl.y*st,pl.x*st+pl.y*ct,0.);
    float e=uBend.z,c=cos(e),s=sin(e);plate=vec3(plate.x,plate.y*c,plate.y*s);p=vec3(p.x,p.y*c-p.z*s,p.z*c+p.y*s);p.z+=${(0.452 * L).toFixed(1)};bend(p,N,${(0.452 * L).toFixed(1)},t+gone*.8);} /* what leaves the tail follows it, or the stroke would carry the blades through their own dust */
  float jit=(cls<.5?.5:1.4);p+=(vec3(h1(aR.z*917.),h1(aR.w*533.),h1(aR.x*771.+aR.z*37.))-.5)*jit;
  float fade=1.;
  if(cls>1.5){p.z+=uSpeed.z*age;vec3 d=n3(p*.028+vec3(aR.z*20.,uT*.05,aR.w*13.));p+=d*(.6+2.6*age)+vec3((aR.w-.5)*age*5.,-.5*age+(aR.x-.5)*age*5.5,(h1(aR.y*331.)-.5)*age*9.);fade=exp(-age*.42)*smoothstep(0.,.6,age);if(rg>1.5)fade*=1.4*smoothstep(160.,190.,p.z); /* the cloud begins clear of the tail */bri=(.25+.7*A.w)*(.5+aR.y);}
  if(gone>0.){float D=uSpeed.z*gone*gone/(gone+2.76/max(uSpeed.z,1.))*(.30+.70*aR.x)*(.35+1.1*vn(u*19.+sd+3.))*(rg>.5&&rg<1.5&&mir<0.?.14:1.);vec3 d=n3(p*.06+vec3(0,uT*.1,0));p+=vec3(d.x*.20+(k1-.5)*.09,d.y*.24+(h1(aR.y*331.)-.5)*.11,1.)*D;fade=exp(-D/15.)*smoothstep(60.,40.,D);bri=.30+.5*bri+.45*aR.y*aR.y;}
  vec4 w=uM*vec4(p,1.);vec3 Nw=normalize(mat3(uM)*N),V=uCam-w.xyz;float dist=length(V);V/=dist;
  /* rain interference: thin horizontal bands slip sideways and drop out, then heal */
  vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]);float tear=0.,drop=1.;
  for(int k=0;k<2;k++){float bh=k==0?2.2:7.,id=floor(w.y/bh+float(k)*.37),ph=uT*(k==0?1.35:.55)+h1(id+31.*float(k))*7.,ce=floor(ph),fr=fract(ph),on=step(k==0?.86:.91,h2(vec2(id,ce)));float en=on*exp(-fr*5.)*smoothstep(0.,.05,fr);tear+=en*(h2(vec2(id,ce+9.))-.5)*(k==0?9.:6.);drop*=1.-en*(k==0?.85:.6);}
  w.xyz+=R*tear;
  float nv=dot(Nw,V),face=mix(.10,1.,smoothstep(-.2,.4,nv)),rim=1.+.7*pow(1.-abs(nv),3.);if(cls>.5||gone>0.)face=.75,rim=1.;
  else if(rg<.5){float x=u*11.+(aP.y>.5?3.:60.)+t*.13,k=smoothstep(.36,.70,.6*vn(x)+.4*vn(x*3.3+4.));rim=1.+.7*k*pow(1.-abs(nv),3.);face*=mix(clamp(abs(nv)*2.6,.22,1.),1.,k*.75);} /* the round body piles its points up at the outline: let that line come and go */
  if(rg>.5&&cls<.5&&gone<=0.)face=mix(.5,1.,smoothstep(-.3,.3,nv));
  float spark=step(.985,aR.y)*3.2*(.55+.45*sin(uT*(1.2+aR.w*2.)+aR.z*40.)),tw=.8+.2*sin(uT*(.8+2.*aR.w)+aR.z*60.);
  float open=1.;if(rg>1.5&&cls<1.5){float fo=abs(dot(normalize(mat3(uM)*plate),V));open=clamp(fo*2.1,.16,1.);} /* a blade seen on edge piles its points up: they share the light of the area they cover */
  float I=open*bri*face*rim*(.35+1.3*aR.x*aR.x+spark)*tw*drop*fade*uGain;
  float d=uDust*(.7+.7*aR.y),px=d*uPxPerRad/dist,sz=clamp(px,1.,14.);
  vec3 deep=vec3(.13,.52,.47),mid=vec3(${lin(PALETTE.whale).map(x => x.toFixed(3)).join(',')}),hot=vec3(.80,1.,.95);float q=clamp(bri*.85*rim*(.6+.6*aR.x)+spark*.12,0.,1.6);vec3 c=mix(deep,mid,smoothstep(.02,.42,q));c=mix(c,hot,.18+.72*smoothstep(.55,1.3,q));
  vCol=vec4(c*I*min(1.,px*px/(sz*sz)),0.);vW=w.xyz;vPx=sz;gl_PointSize=sz;gl_Position=projectionMatrix*viewMatrix*w;if(I<.004||dist<1.)gl_Position=vec4(2,2,2,1);
}`;
const FRAG = /* glsl */`
flat in vec4 vCol;flat in vec3 vW;in float vPx;
void main(){float k=1.;if(vPx>1.6){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);k=max(0.,1.-r);k*=k*1.9;}oColor=vec4(vCol.rgb*k*fogTransmittance(vW),0.);}`;
export interface WhaleOpts { points?: number; gain?: number; dust?: number }
export function makeWhale(o: WhaleOpts = {}) {
  const N = o.points ?? 420000, r = new Rng('lantern whale'), P = new Float32Array(N * 4), R = new Float32Array(N * 4); bake();
  const D = atlas!.A.image.data as unknown as Float32Array;
  // marginal density across the current, per region, so points gather on pleats, jaw, edges and spine
  const cdf = ROWS.map((n, k) => { const r0 = ROWS.slice(0, k).reduce((a, b) => a + b, 0), c = new Float32Array(n + 1); for (let j = 0; j < n; j++) { let s = 0; for (let i = 8; i < W; i += 6) { const q = ((r0 + j) * W + i) * 4, q2 = ((r0 + Math.min(n - 1, j + 1)) * W + i) * 4, q1 = ((r0 + Math.max(0, j - 1)) * W + i) * 4; s += Math.pow(D[q + 3], 0.65) * (0.03 + Math.hypot(D[q2] - D[q1], D[q2 + 1] - D[q1 + 1], D[q2 + 2] - D[q1 + 2])); } c[j + 1] = c[j] + s; } for (let j = 0; j <= n; j++) c[j] /= c[n]; return c; });
  const pickV = (k: number, x: number) => { const c = cdf[k]; let a = 0, b = c.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (c[m] <= x) a = m; else b = m; } return (a + (x - c[a]) / (c[b] - c[a] || 1)) / (c.length - 1); };
  const fil = ROWS.map((_, k) => Array.from({ length: k ? 90 : 520 }, () => pickV(k, r.next())));
  for (let i = 0; i < N; i++) {
    const cls = i < N * 0.055 ? 2 : i < N * 0.125 ? 1 : 0, q = r.next(), rg = cls === 2 ? (q < 0.72 ? 2 : 1) : q < 0.70 ? 0 : q < 0.88 ? 1 : 2, mir = rg && r.chance(0.5) && (cls < 2 || rg === 2) ? 4 : 0; let u = r.next(), v = r.chance(0.62) ? r.pick(fil[rg]) + r.gauss(0, rg ? 0.006 : 0.0016) : pickV(rg, r.next());
    if (cls === 2) { if (rg === 2) { u = r.chance(0.72) ? 1 - 0.20 * r.next() : r.range(0.02, 0.12); v = 0.5 + r.gauss(0, 0.05); } else { u = 1 - 0.18 * r.next(); v = 0.5 + r.gauss(0, 0.06); } } // motes leave from the two tail tips, the notch and the near flipper's tip, so the cloud trails behind and never lies over the outline
    P.set([u, clamp(v, 0, 1), rg + mir, cls], i * 4); R.set([r.next(), r.next(), r.next(), r.next()], i * 4);
  }
  const g = new THREE.BufferGeometry(); const aP = new THREE.BufferAttribute(P, 4); g.setAttribute('aP', aP); g.setAttribute('aR', new THREE.BufferAttribute(R, 4)); g.setAttribute('position', aP); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
  const U = { uA: { value: atlas!.A }, uB: { value: atlas!.B }, uT: { value: 0 }, uM: { value: new THREE.Matrix4() }, uFL: { value: new THREE.Matrix4() }, uFR: { value: new THREE.Matrix4() }, uBend: { value: new THREE.Vector4() }, uSpeed: { value: new THREE.Vector3(0, 0, 40) }, uGain: { value: o.gain ?? 10 }, uDust: { value: o.dust ?? 0.17 } };
  const m = makeForwardMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: U }), pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.name = 'life/whale';
  const e = new THREE.Euler(), root = body(0.262, 2.0).p;
  /** pose at film time t. at: world matrix of the body, defaults to layout's path */
  const update = (t: number, at?: THREE.Matrix4) => {
    U.uT.value = t; const w = whaleAt(t); if (at) U.uM.value.copy(at); else { e.set(w.pitch, -w.heading, -w.roll, 'YXZ'); U.uM.value.makeRotationFromEuler(e).setPosition(...w.pos); } U.uSpeed.value.z = w.speed;
    const b = TAU * t / WHALE_BEAT; for (const s of [1, -1]) { // flippers: out, down and back, sculling half a beat apart from the tail, never quite together
      const f = b - 1.1 + (s > 0 ? 0 : 0.35), dn = 0.52 + 0.17 * Math.sin(f), sw = 0.60 + 0.10 * Math.sin(f + 1.2), tw = -0.18 + 0.20 * Math.cos(f); const M = new THREE.Matrix4().makeTranslation(root[0] * 0.90 * s, root[1] * 0.96, root[2]).multiply(new THREE.Matrix4().makeScale(s, 1, 1)).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0, -sw, -dn, 'YZX'))).multiply(new THREE.Matrix4().makeRotationX(tw)); (s > 0 ? U.uFR : U.uFL).value.copy(M); (s > 0 ? (U.uBend.value.x = 0.10 * Math.sin(f - 1.1)) : (U.uBend.value.y = 0.10 * Math.sin(f - 1.1))); }
    U.uBend.value.z = -0.34 * Math.cos(b - 1.9 * 1.15 - 0.5); U.uBend.value.w = 0.10 - 0.20 * Math.sin(b - 1.9 * 1.15 - 0.5);
  };
  return { points: pts, update, uniforms: U };
}
/** light thrown by the whale. 16 large soft emitters along the body */
export function whaleLights(ctx: CityContext, shots: ShotId[], power = 900): CityLight[] {
  const K = [0.94, 0.82, 0.70, 0.58, 0.46, 0.34, 0.22, 0.10, -0.03, -0.16, -0.30, -0.44, -0.58, -0.74, -0.90, -0.98], c = lin(PALETTE.whale), n = K.length; return K.map((k, i) => { const [w] = whaleRadius(k), off = (i % 2 ? 1 : -1) * w * 0.45, share = clamp(w / 22, 0.25, 1);
    return ctx.lights.add({ pos: whaleSpine(shots.includes(4) ? 20 : 27, k), color: c, power: power * share * 16 / n / 10, radius: 16, shots, key: true, fog: 0.8, name: 'whale', update(l, t) { const p = whaleSpine(t, k), h = whaleAt(t).heading; l.pos = [p[0] + Math.cos(h) * off, p[1] - w * 0.3, p[2] + Math.sin(h) * off]; } }); });
}
