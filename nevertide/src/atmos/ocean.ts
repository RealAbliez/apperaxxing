/**
 * THE SEA ABOVE THE CITY (shot 5). Surface at y = 940 on a curved earth, from the crest of the Wall to a true horizon 60 km out.
 * Seen from five kilometres and more, waves are smaller than a pixel: so the shader works with wave SLOPE STATISTICS. Long swell that a pixel can resolve bends the surface;
 * everything finer goes into a slope variance that wind gusts and slicks modulate. Reflected sky and moon glitter are integrated over that distribution, so there is nothing to alias or sparkle.
 * Drawn as a forward object at full opacity because it needs the sky function; it is hidden correctly by the Wall and by ships.
 */
import * as THREE from 'three';
import { LEVEL, WALL } from '../core/canon';
import type { V3 } from '../core/types';
import { createLook } from '../lighting/index';
import { makeForwardMaterial } from '../renderer/forward';
import { noiseTextures } from './noise3d';
import { SHIPS, shipAt } from '../layout/plan';

const HULLS = SHIPS.filter(s => s.shots.includes(5)), NH = HULLS.length;

export function makeOcean(center: V3): { mesh: THREE.Mesh; haze: THREE.Mesh; set: (t: number) => void } {
  const az0 = -14, az1 = 82, NA = 96, D = [3600, 4200, 4800, 5400, 6200, 7200, 8600, 10500, 13000, 16500, 21000, 27000, 34000, 42000, 50000, 58500], pos: number[] = [], idx: number[] = [], Re = 6.371e6;
  D.forEach((d, j) => { for (let i = 0; i <= NA; i++) { const a = (az0 + (az1 - az0) * i / NA) * Math.PI / 180; pos.push(center[0] + d * Math.sin(a), LEVEL.ocean - d * d / (2 * Re), center[2] - d * Math.cos(a)); if (j && i) { const b = j * (NA + 1) + i, c = b - NA - 1; idx.push(c - 1, c, b, c - 1, b, b - 1); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); const N = noiseTextures(), moon = createLook().moon(5); /* the look owns the moon: its path on the water follows the tables of src/lighting */
  const hA = HULLS.map(() => new THREE.Vector4()), hB = HULLS.map(s => new THREE.Vector3(s.length / 2, s.deck, s.length * 0.066));
  const m = new THREE.Mesh(g, makeForwardMaterial({
    uniforms: { uHA: { value: hA }, uHB: { value: hB }, uN3: N.noise, uMoonL: { value: new THREE.Vector3(...moon.dir) }, uMoonI: { value: new THREE.Vector3(...moon.irradiance) }, uWallC: { value: new THREE.Vector3(WALL.cx, WALL.cz, WALL.radius + WALL.crestWidth * 0.5) } },
    vertexShader: /* glsl */`out vec3 vW;void main(){vW=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
    fragmentShader: /* glsl */`
precision highp float;precision highp sampler3D;in vec3 vW;uniform sampler3D uN3;uniform vec3 uMoonL,uMoonI,uWallC;uniform vec4 uHA[${NH}];uniform vec3 uHB[${NH}];
float f1(int i){return fract(float(i)*.37+.11);}
float fres(float c){float f=1.-clamp(c,0.,1.);f*=f*f*f*f;return .02+.98*f;}
void main(){
  vec2 rc=vW.xz-uWallC.xy;float back=length(rc)-uWallC.z;if(back<0.)discard;
  vec3 e=vW-uCam;float d=length(e);vec3 rd=e/d,v=-rd;float sg=max(v.y,.0012);vec2 vh=normalize(v.xz);                   /* vh: toward the eye, on the water */
  float fa=d/uPxPerRad,fl=fa/sg;vec2 x=vW.xz;float t=uTime;                                                             /* footprint of a pixel across and along the view */
  /* wind from the north-west, streaks along it; everything drifts with it */
  vec2 wd=normalize(vec2(.58,.81)),wc=vec2(-wd.y,wd.x),q=vec2(dot(x,wd)-9.*t,dot(x,wc));
  float n0=texture(uN3,vec3(q*vec2(1./21000.,1./8200.),.13)).r,n1=texture(uN3,vec3(q*vec2(1./6400.,1./2100.),.41+t*.002)).r,n2=texture(uN3,vec3(q*vec2(1./1900.,1./560.),.77+t*.004)).r;
  float k2=1./(1.+fl*fl/3.e5),gust=clamp(.5+(n0-.5)*1.5+(n1-.5)*1.25+(n2-.5)*.9*k2,0.,1.);
  float slick=smoothstep(.075,.0,abs(texture(uN3,vec3(q*vec2(1./9000.,1./3300.),.93)).r-.52))*.55;                      /* long smooth lanes, as currents and ship wakes leave them */
  float s2=mix(.0036,.027,gust*gust*(3.-2.*gust))*(1.-.72*slick);
  /* swell and wind sea, each train faded out before it can alias and handed to the variance instead */
  vec2 g=vec2(0.);float L=310.,lost=0.;
  for(int i=0;i<11;i++){float f=float(i),a=(.35+.07*f)*(fract(f*.618+.31)*2.-1.)*1.5,k=6.2832/L;vec2 dr=wd*cos(a)+wc*sin(a);float ku=abs(dot(dr,vh)),fw=length(vec2(fl*max(ku,.38),fa)),am=(.012+.0042*f)*(.55+.9*gust),w=exp(-pow(fw*k*.42,2.));
    float ph=k*dot(dr,x)-sqrt(9.81*k)*t+f*1.9+11.*texture(uN3,vec3(x/(L*11.),f*.11)).r+4.*texture(uN3,vec3(x/(L*8.)+f*.17,.63)).g;g+=dr*cos(ph)*am*w*2.2*smoothstep(.36,.68,texture(uN3,vec3(x/(L*10.)+f*.3,.2)).r);lost+=.5*am*am*(1.-w*w);L*=.72;}
  s2+=lost;
  /* ships. A: place, course | B: half length, deck height, half beam. Wake: a smooth lane astern and two faint arms; hull and lamps are mirrored below, smeared by the same slopes as the sky */
  float dark=0.,foam=0.,lane=0.;vec3 lamps=vec3(0.);
  for(int i=0;i<${NH};i++){vec2 o=x-uHA[i].xy,c=uHA[i].zw,n=vec2(-c.y,c.x);float al=dot(o,c),ac=dot(o,n),HL=uHB[i].x,as=-al-HL;if(dot(o,o)>2.5e7)continue;
    if(as>0.){float hw=uHB[i].z*1.7+as*.055,W=hw+fl*.5,k=hw/W*exp(-ac*ac/(W*W))*exp(-as/2400.),aw=16.+as*.02+fl*.4,ar=(16.+as*.02)/aw*exp(-pow((abs(ac)-uHB[i].z-as*.30)/aw,2.))*exp(-as/1100.);s2*=1.-.80*k;s2+=.010*ar;foam+=k*exp(-as/260.)*.8+ar*.4;lane=max(lane,k*(1.-exp(-as/200.)));}
    vec2 w=-vh;float wn=dot(w,n);wn=abs(wn)<.2?(wn<0.?-.2:.2):wn;float s=-ac/wn-uHB[i].z;if(s<-fl*.6||s>2600.)continue;s=max(s,0.);float u=al+(s+uHB[i].z)*dot(w,c),q0=sqrt(s2);
    float nz=texture(uN3,vec3(u/170.,s/95.,t*.05+f1(i))).r,nf=texture(uN3,vec3(u/60.,s/38.,t*.09+f1(i))).g,brk=smoothstep(.30,.62,nz*.6+nf*.4+.10*exp(-s/90.));
    dark=max(dark,smoothstep(HL+14.+s*.12,HL-10.-s*.10,abs(u))*clamp(uHB[i].y*6.5/(max(s,1.)*(sg+1.5*q0)),0.,1.)*mix(.35+.65*brk,1.,exp(-s/230.)));
    for(int j=0;j<5;j++){float uj=HL*(j==0?-.68:j==1?.84:j==2?.42:j==3?-.02:-.36),du=u-uj,wd2=8.+s*q0*.15+fa*.6;lamps+=(j<2?vec3(1.,.86,.66):vec3(1.,.50,.16)*.8)*exp(-du*du/(wd2*wd2))*sqrt(8./wd2)*exp(-s/520.)*(.25+1.5*brk);}
  }
  float sd=sqrt(s2),mu=dot(g,vh);                                                                              /* mean slope that leans toward the eye */
  /* sky, over the facets the eye can see: weight = projected area */
  vec3 R=vec3(0.);float W=0.;for(int i=0;i<4;i++){float s=-.4+float(i)*.95,sl=mu*-1.+s*sd,c=sg+sl;if(c<=0.)continue;float w=exp(-.5*s*s)*c;vec3 n=normalize(vec3(vh.x*sl,1.,vh.y*sl)),r=reflect(rd,n);r.y=abs(r.y)+.004;W+=w;R+=w*fres(dot(v,n))*skyRadiance(normalize(r));}
  R/=max(W,1e-5);
  /* moon glitter, Cox and Munk: probability of the one slope that mirrors the moon into the eye */
  vec3 h=normalize(v+uMoonL);vec2 z=-h.xz/h.y+g;float pj=.5*sg+.4*sd*exp(-.5*sg*sg/s2)+.004,pr=exp(-dot(z,z)/(2.*s2))/(6.2832*s2);R+=.42*uMoonI*(fres(dot(v,h))*pr/(4.*pj*h.y*h.y*h.y*h.y));
  R*=1.-.62*lane;R=mix(R,vec3(.0016,.0024,.0030),.90*min(dark,1.))+vec3(.0006,.0014,.0019)+foam*vec3(.62,.80,1.)*.060+lamps*.60;
  /* the foot of the sky: sea haze over tens of kilometres, then the film's own fog */
  float H=exp(-max(0.,d-5000.)/52000.);R=mix(skyRadiance(normalize(vec3(rd.x,.012,rd.z)))*.92,R,H);
  vec3 P=uCam+rd*min(d,2.e4);float T=fogTransmittance(P);R=R*T+(1.-T)*(.5*fogAmbient(uCam+rd*min(d,2.e4)*.2,rd)+.5*fogAmbient(uCam+rd*min(d,2.e4)*.7,rd));
  oColor=vec4(R,1.);
}` })); m.frustumCulled = false; m.renderOrder = -5; m.name = 'ocean';
  /* SEA HAZE: a ragged low bank on the horizon, thick in places and nearly gone in others, so sea and sky melt into each other unevenly */
  const hp: number[] = [], hi: number[] = [], HD = 55000; for (let i = 0; i <= NA; i++) { const a = (az0 + (az1 - az0) * i / NA) * Math.PI / 180; for (const y of [-900, 1700]) hp.push(center[0] + HD * Math.sin(a), LEVEL.ocean + y, center[2] - HD * Math.cos(a)); if (i) { const b = i * 2; hi.push(b - 2, b, b + 1, b - 2, b + 1, b - 1); } }
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(hp, 3)); hg.setIndex(hi);
  const haze = new THREE.Mesh(hg, makeForwardMaterial({ side: THREE.DoubleSide, uniforms: { uN3: N.noise, uMoonL: { value: new THREE.Vector3(...moon.dir) }, uMoonI: { value: new THREE.Vector3(...moon.irradiance) } }, vertexShader: /* glsl */`out vec3 vW;void main(){vW=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, fragmentShader: /* glsl */`
precision highp float;precision highp sampler3D;in vec3 vW;uniform sampler3D uN3;uniform vec3 uMoonL,uMoonI;
void main(){
  vec3 rd=normalize(vW-uCam);float az=atan(rd.x,-rd.z),dip=sqrt(2.*(uCam.y-${LEVEL.ocean.toFixed(1)})/6.371e6)+.0004,el=rd.y+dip;                 /* el: angle above the true horizon */
  vec4 A=texture(uN3,vec3(az*1.05,.3,uTime*.0012)),B=texture(uN3,vec3(az*3.7,el*9.,.6+uTime*.002));float n=smoothstep(.34,.64,A.r*.70+B.r*.30),up=.0024+.0125*n*(.4+1.2*B.g),dn=.0022+.0085*n*(.5+B.a);
  float a=(.68+.30*n)*exp(-pow(abs(el)/(el>0.?up:dn),1.6));if(a<.004)discard;float m=az-atan(uMoonL.x,-uMoonL.z);
  vec3 C=skyRadiance(normalize(vec3(rd.x,.028,rd.z)))*1.05+uMoonI*.46*exp(-m*m/.030);oColor=vec4(C*a,a);
}` })); haze.frustumCulled = false; haze.renderOrder = -4; haze.name = 'horizon';
  const set = (t: number) => HULLS.forEach((s, i) => { const { p, heading } = shipAt(s, t); hA[i].set(p[0], p[2], Math.sin(heading), -Math.cos(heading)); });
  return { mesh: m, haze, set };
}
