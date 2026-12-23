/**
 * THE CANALS. Black, slow water at y = 0, the mirror plane of shot 1. A G-buffer material: the renderer adds the mirror picture, lamps and fog; this file only decides which way each bit of surface leans.
 * Layers: slow swell, bands of wind texture, rain rings, and the real Kelvin wake of the lantern boat (hero.boatAt runs on a straight track, so the wake is a closed formula). Scum gathers in lines; a little rubbish floats.
 */
import * as THREE from 'three';
import type { CityContext, ShotId, V3 } from '../core/types';
import { GBUF_FRAG_HEAD, GBUF_VERT, GLSL_COMMON } from '../core/glsl';
import { GeoBuilder } from '../core/kit';
import { RIPPLE_GLSL } from '../materials/ripples';
import { SIDE_CANALS } from '../layout/lowtide';
import { boatAt } from '../layout/hero';
import { noiseTextures } from './noise3d';

/** boat wake: slope of the surface at x, from a hull moving along `dir` at speed V with its bow at `bow`. Two wave trains per point (transverse, diverging) from stationary phase */
const WAKE = /* glsl */`
vec2 kelvin(vec2 x,vec2 bow,vec2 dir,float V,float amp,out float churn){
  vec2 q=x-bow;float u=-dot(q,dir),s=q.x*dir.y-q.y*dir.x,as=max(abs(s),.02);churn=0.;if(u<-.6)return vec2(0.);vec2 lat=vec2(dir.y,-dir.x)*sign(s);float up=max(u,.05),k0=9.81/(V*V),ta=as/up,D=1.-8.*ta*ta;
  vec2 g=vec2(0.);float decay=exp(-up*.022);
  if(D>-.35){float r=sqrt(max(D,0.)),edge=smoothstep(-.35,.12,D),cusp=1.+1.6*exp(-D*D*26.);
    for(int i=0;i<2;i++){float tn=(1.+(i==0?-r:r))/(4.*ta),c2=1./(1.+tn*tn),c=sqrt(c2),k=k0/c2;if(k>26.)continue;vec2 w=-dir*c+lat*(tn*c);float ph=k*(up*c+as*tn*c)+(i==0?.8:-.8);g+=w*cos(ph)*k*amp*(i==0?.55:1.)*cusp*edge*exp(-k*.17)*inversesqrt(1.+up*.35);}}
  /* the bow pushes a steep little ridge ahead of itself */
  float d=length(q+dir*.25);g+=normalize(q+dir*.25+1e-4)*(-.20*exp(-pow((d-.55)*3.2,2.)))*smoothstep(1.6,-.2,u);
  churn=smoothstep(.95+.03*up,.25,as)*smoothstep(4.2,5.4,u)*exp(-(up-5.)*.10);return g*decay;
}
`;
const FRAG = /* glsl */`
precision highp sampler3D;uniform sampler3D uN3,uCurl;uniform vec4 uBoat;uniform vec3 uBoatV;
void main(){
  vec2 x=vWorld.xz;float t=uTime,fx=length(dFdx(x)),fy=length(dFdy(x)),px=max(fx,fy);vec2 g=vec2(0.);float lost=0.;
  /* swell: from the open side of town, broken by the quays, so it comes from two sides */
  for(int i=0;i<7;i++){float f=float(i),L=5.2*pow(.60,f),k=6.2832/L,a=1.35+1.05*sin(f*2.3+.7);vec2 d=vec2(cos(a),sin(a));float am=.0085*(1.+.14*f)*(.4+1.2*texture(uN3,vec3(x/(L*7.)+f*.21,t*.012)).r),w=exp(-pow(px*k*.30,2.));g+=d*cos(k*dot(d,x)+sqrt(9.81*k)*t*.8+f*2.1+3.*texture(uN3,vec3(x/(L*11.),f*.17+t*.01)).r)*am*w;lost+=am*am*(1.-w*w)*.5;}
  /* wind: patches of fine texture that wander; between them the water is glass */
  vec2 wx=x+vec2(.10,.42)*t;float gu=smoothstep(.44,.70,texture(uN3,vec3(wx*vec2(.030,.013),.31+t*.006)).r*.72+.28*texture(uN3,vec3(wx*.105,.7)).r);
  vec4 c1=texture(uCurl,vec3(wx*.62,t*.11)),c2=texture(uCurl,vec3(wx*1.9+c1.xy*.05,t*.23+.4));float n1=exp(-pow(px*7.,2.)),n2=exp(-pow(px*22.,2.));g+=gu*(c1.xy*.026*n1+c2.xy*.030*n2)+c1.xz*.006*n1;lost+=gu*gu*(.0007*(1.-n1)+.0009*(1.-n2));
  float churn=0.;if(uBoat.w>0.){g+=kelvin(x,uBoat.xy,uBoatV.xy,uBoatV.z,.040,churn);if(churn>.001){vec4 e=texture(uCurl,vec3(x*.55,t*.35)),e2=texture(uCurl,vec3(x*1.7+e.xz*.1,t*.6));g+=churn*(e.xy*.055+e2.xy*.075);}}
  vec3 n=normalize(vec3(-g.x,1.,-g.y));float rn=smoothstep(.10,.03,px);if(rn>0.){vec3 r=rippleNormal(x,t,.62*rn);n=normalize(n+vec3(r.x,0.,r.z));}lost+=.0010*(1.-rn);
  /* scum in thin drawn-out lines, bubbles in the churn, leaves and paper */
  vec2 fl=x*vec2(.21,.075)+texture(uCurl,vec3(x*.045,.2)).xy*.55;float s=texture(uN3,vec3(fl,.55)).b,sk=smoothstep(.50,.80,s+.30*(texture(uN3,vec3(x*.9,.1)).g-.5))*smoothstep(.46,.66,texture(uN3,vec3(x*.017,.83)).r);
  float fine=texture(uN3,vec3(x*2.7+g*2.,.4)).b,foam=clamp(churn*1.4*smoothstep(.35,.75,fine),0.,.8)*n1;vec3 alb=mix(vec3(.0030,.0050,.0050),vec3(.034,.031,.020),sk*.75);alb=mix(alb,vec3(.20,.20,.18),foam*.7);
  float ro=.028+.20*sk*(.4+.6*fine)+.25*foam,mask=1.-.30*sk-.5*foam;
  if(px<.035){vec2 q=x+vec2(.05,.12)*t,ci=floor(q/1.7);vec3 r=hash32(ci+5.),r2=hash32(ci*1.7+21.);if(r.z<.20+.35*sk){vec2 d=q-(ci+.2+.6*r.xy)*1.7;float a=r2.x*6.28;d=mat2(cos(a),-sin(a),sin(a),cos(a))*d;vec2 hs=vec2(.035+.055*r2.y,.018+.03*r2.z);float e=max(abs(d.x)/hs.x,abs(d.y)/hs.y+.5*d.x*d.x/hs.x/hs.x);float m=smoothstep(1.,1.-px/hs.y*.8,e);if(m>0.){alb=mix(alb,r2.z<.5?vec3(.16,.13,.085):vec3(.075,.045,.018),m);ro=mix(ro,.35,m);mask*=1.-m;n=normalize(n+vec3(d.x,0.,d.y)*2.*m);}}}
  writeG(alb*mix(vec3(1.),toLin(vTint.rgb),.3),sqrt(sqrt(pow(ro,4.)+2.*lost)),n,0.,vec3(0.),clamp(mask,0.,1.));
}`;
export function buildCanal(ctx: CityContext, shots: ShotId[]) {
  const N = noiseTextures(), U: Record<string, THREE.IUniform> = { ...ctx.materials.uniforms, uN3: N.noise, uCurl: N.curl, uBoat: { value: new THREE.Vector4() }, uBoatV: { value: new THREE.Vector3(0, -1, 3.5) } };
  const mat = new THREE.ShaderMaterial({ name: 'canal', glslVersion: THREE.GLSL3, uniforms: U, vertexShader: GBUF_VERT, fragmentShader: GBUF_FRAG_HEAD + GLSL_COMMON + RIPPLE_GLSL + WAKE + FRAG });
  const b = new GeoBuilder('canal'); b.with({ cls: 'water', tint: '#ffffff' }, () => {
    b.quad([-420, 0, 760], [420, 0, 760], [420, 0, 36], [-420, 0, 36]);
    for (const c of SIDE_CANALS) for (let i = 0; i + 1 < c.pts.length; i++) { const [x0, z0] = c.pts[i], [x1, z1] = c.pts[i + 1], l = Math.hypot(x1 - x0, z1 - z0), nx = -(z1 - z0) / l * c.half, nz = (x1 - x0) / l * c.half; b.quad([x0 + nx, 0.02, z0 + nz], [x1 + nx, 0.02, z1 + nz], [x1 - nx, 0.02, z1 - nz], [x0 - nx, 0.02, z0 - nz], { n: [0, 1, 0] }); }
  });
  const g = b.build(ctx.materials, 'atmos/canal'); g.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) m.material = mat; }); ctx.add(g, { shots, cast: false, reflect: false });
  ctx.onUpdate((t, s) => { const a = boatAt(t), p = boatAt(t - 0.4).pos, q = boatAt(t + 0.4).pos, d = [q[0] - p[0], q[2] - p[2]], l = Math.hypot(d[0], d[1]), D: V3 = [d[0] / l, d[1] / l, 0]; U.uBoat.value.set(a.pos[0] + D[0] * 2.6, a.pos[2] + D[1] * 2.6, 0, s === 1 ? 1 : 0); U.uBoatV.value.set(D[0], D[1], 3.5); }, shots);
}
