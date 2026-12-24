/** Once per finished frame, after averaging: bloom, halation, lens distortion and aberration, vignette, tone map and grade, grain, sRGB. */
import * as THREE from 'three';
import type { Look, PostParams } from '../core/types';
import { F16, fsMaterial, Gpu, target, Uni } from './fsq';
import { assemble } from './glslutil';
const H = 'precision highp float;precision highp int;precision highp sampler2D;\nout vec4 o;\n';
const RESOLVE = `${H}uniform sampler2D uSum;void main(){vec4 s=texelFetch(uSum,ivec2(gl_FragCoord.xy),0);vec3 c=s.rgb/max(s.a,1e-6);if(!(dot(c,vec3(1.))<1e9))c=vec3(0.);o=vec4(min(c,vec3(6e4)),1.);}`;
/* 13-tap partial-average downsample: no pulsing, no blocks */
const DOWN = `${H}uniform sampler2D uSrc;uniform vec2 uT;vec3 s(vec2 q){return texture(uSrc,(gl_FragCoord.xy*2.+q)*uT).rgb;}
void main(){vec3 c=.125*s(vec2(0))+.03125*(s(vec2(-2,-2))+s(vec2(2,-2))+s(vec2(-2,2))+s(vec2(2,2)))+.0625*(s(vec2(0,-2))+s(vec2(0,2))+s(vec2(-2,0))+s(vec2(2,0)))+.125*(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)));o=vec4(c,1.);}`;
const UP = `${H}uniform sampler2D uSrc,uLow;uniform vec2 uT;uniform float uK;vec3 s(vec2 q){return texture(uLow,(gl_FragCoord.xy*.5+q)*uT).rgb;}
void main(){vec3 c=.25*s(vec2(0))+.125*(s(vec2(-1,0))+s(vec2(1,0))+s(vec2(0,-1))+s(vec2(0,1)))+.0625*(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)));o=vec4(mix(texelFetch(uSrc,ivec2(gl_FragCoord.xy),0).rgb,c,uK),1.);}`;
const FINAL = (grade: string) => assemble(H, /* glsl */`
uniform sampler2D uAvg,uBloom,uHal;uniform vec4 uMap;/* output pixel to full-frame pixel offset, full-frame size */uniform vec4 uBuf;/* full-frame pixel to buffer pixel offset, 1/buffer size */
uniform float uExposure,uBloomK,uHalK,uDist,uAb,uVig,uGrain,uFrame;uniform int uRaw;
float gh(vec3 p){p=fract(p*vec3(.1031,.11369,.13787));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
vec3 srgb(vec3 c){c=clamp(c,0.,1.);return mix(c*12.92,1.055*pow(max(c,1e-8),vec3(1./2.4))-.055,step(.0031308,c));}
/* Catmull-Rom in 9 bilinear taps, kept inside the local range so bright points do not ring */
vec3 sharp(vec2 p){vec2 c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,q=c+w2/w;vec2 T=uBuf.zw;
vec3 m=texture(uAvg,q*T).rgb,r=m*w.x*w.y+texture(uAvg,vec2(q.x,c.y-1.)*T).rgb*w.x*w0.y+texture(uAvg,vec2(c.x-1.,q.y)*T).rgb*w0.x*w.y+texture(uAvg,vec2(c.x+2.,q.y)*T).rgb*w3.x*w.y+texture(uAvg,vec2(q.x,c.y+2.)*T).rgb*w.x*w3.y,a=texture(uAvg,c*T).rgb,b=texture(uAvg,(c+vec2(1,0))*T).rgb,d=texture(uAvg,(c+vec2(0,1))*T).rgb,e=texture(uAvg,(c+1.)*T).rgb;
r/=w.x*w.y+w.x*(w0.y+w3.y)+w.y*(w0.x+w3.x);return clamp(r,min(min(a,b),min(d,e)),max(max(a,b),max(d,e)));}
`, grade, /* glsl */`
float grainAt(vec2 p,float s){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(vec3(i,s)),gh(vec3(i+vec2(1,0),s)),f.x),mix(gh(vec3(i+vec2(0,1),s)),gh(vec3(i+vec2(1,1),s)),f.x),f.y)*2.-1.;}
void main(){
  vec2 F=gl_FragCoord.xy+uMap.xy;vec3 c;float r2=0.;
  if(uRaw>0)c=texelFetch(uAvg,ivec2(F+uBuf.xy),0).rgb;
  else{vec2 q=F/uMap.zw*2.-1.,a=q*vec2(1.,uMap.w/uMap.z);r2=dot(a,a)/(1.+uMap.w*uMap.w/(uMap.z*uMap.z));q*=1.+uDist*(r2-1.);vec3 k=1.+uAb*r2*vec3(1.,0.,-1.);
    vec2 pr=(q*k.r*.5+.5)*uMap.zw+uBuf.xy,pg=(q*.5+.5)*uMap.zw+uBuf.xy,pb=(q*k.b*.5+.5)*uMap.zw+uBuf.xy;c=vec3(sharp(pr).r,sharp(pg).g,sharp(pb).b);
    c=mix(c,texture(uBloom,pg*uBuf.zw).rgb,uBloomK);vec3 h=texture(uHal,pg*uBuf.zw).rgb;c=(c+uHalK*max(h-.02,0.)*vec3(1.,.24,.06))/(1.+.35*uHalK);
    c*=uExposure*mix(1.,1.-smoothstep(0.,1.15,r2),uVig);c=max(grade(c,F/uMap.zw),0.);}
  c=srgb(c);
  if(uRaw==0){float l=dot(c,vec3(.3,.6,.1)),s=uMap.z/1920.,g=.62*grainAt(F/(1.35*s)+7.3,uFrame)+.38*grainAt(F/(.72*s)+91.7,uFrame+.5);c+=uGrain*g*(.45+1.7*l*(1.-l));}
  c+=(gh(vec3(F,uFrame*.37+3.))+gh(vec3(F+51.7,uFrame*.37+9.))-1.)/255.;o=vec4(c,1.);
}`);
export class Post {
  private avg!: THREE.WebGLRenderTarget; private down: THREE.WebGLRenderTarget[] = []; private up: THREE.WebGLRenderTarget[] = []; private w = 0; private h = 0; private u: Uni; private mRes; private mDown; private mUp; private mFin;
  constructor(private gpu: Gpu, look: Look) {
    const v = (value: unknown) => ({ value }); this.u = { uSum: v(null), uSrc: v(null), uLow: v(null), uT: v(new THREE.Vector2()), uK: v(0.6), uAvg: v(null), uBloom: v(null), uHal: v(null), uMap: v(new THREE.Vector4()), uBuf: v(new THREE.Vector4()), uExposure: v(1), uBloomK: v(0), uHalK: v(0), uDist: v(0), uAb: v(0), uVig: v(0), uGrain: v(0), uFrame: v(0), uRaw: v(0) };
    this.mRes = fsMaterial(RESOLVE, this.u); this.mDown = fsMaterial(DOWN, this.u); this.mUp = fsMaterial(UP, this.u); this.mFin = fsMaterial(FINAL(look.gradeGlsl), { ...this.u, ...look.uniforms });
  }
  private size(w: number, h: number) {
    if (w === this.w && h === this.h) return; this.free(); this.w = w; this.h = h; const L = [{ type: F16, linear: true }]; this.avg = target(w, h, L); let a = w, b = h; for (let i = 0; i < 8 && Math.min(a, b) > 6; i++) { a = Math.ceil(a / 2); b = Math.ceil(b / 2); this.down.push(target(a, b, L)); this.up.push(target(a, b, L)); }
  }
  /** sum: the accumulator. ox, oy: buffer pixel = full-frame pixel + offset. cx, cy: output pixel (0,0) in full-frame pixels, y up */
  run(sum: THREE.Texture, w: number, h: number, full: [number, number], ox: number, oy: number, cx: number, cy: number, p: PostParams, frame: number, raw: boolean) {
    this.size(w, h); const u = this.u, g = this.gpu; u.uSum.value = sum; g.now(this.mRes, this.avg);
    if (!raw) {
      let src = this.avg; for (const d of this.down) { u.uSrc.value = src.texture; u.uT.value.set(1 / (src.width), 1 / (src.height)); g.now(this.mDown, d); src = d; }
      for (let i = this.down.length - 2, low = this.down[this.down.length - 1]; i >= 0; i--) { u.uSrc.value = this.down[i].texture; u.uLow.value = low.texture; u.uT.value.set(1 / low.width, 1 / low.height); u.uK.value = 0.62; g.now(this.mUp, this.up[i]); low = this.up[i]; }
      const n = this.down.length, hi = Math.max(0, Math.min(n - 2, Math.round(Math.log2(full[0] / 240)) - 1)); u.uBloom.value = n > 1 ? this.up[0].texture : this.avg.texture; u.uHal.value = n > 1 ? this.up[hi].texture : this.avg.texture;
    }
    u.uAvg.value = this.avg.texture; u.uMap.value.set(cx, cy, full[0], full[1]); u.uBuf.value.set(ox, oy, 1 / w, 1 / h); u.uExposure.value = p.exposure; u.uBloomK.value = p.bloom; u.uHalK.value = p.halation; u.uDist.value = p.distortion; u.uAb.value = p.aberration; u.uVig.value = p.vignette; u.uGrain.value = p.grain; u.uFrame.value = frame; u.uRaw.value = raw ? 1 : 0;
    g.now(this.mFin, null);
  }
  private free() { this.avg?.dispose(); for (const t of [...this.down, ...this.up]) t.dispose(); this.down = []; this.up = []; this.w = this.h = 0; }
  dispose() { this.free(); for (const m of [this.mRes, this.mDown, this.mUp, this.mFin]) m.dispose(); }
}
