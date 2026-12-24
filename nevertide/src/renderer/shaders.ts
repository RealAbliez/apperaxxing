/**
 * Full-screen shaders of one pass. All radiance is scene-linear.
 *
 * Clamps, so no single sample can leave a firefly in the average (they only ever remove energy, never add):
 *   direct highlight of one light: luminance <= 80 before its pass weight;  one reflected sample: luminance <= clampRefl (24) on smooth surfaces,
 *   falling to 3 at roughness 0.25 and above off the mirror plane, where the light's own analytic highlight already carries the energy.
 */
import { assemble } from './glslutil';
export const QUAD_VERT = /* glsl */`in vec3 position;void main(){gl_Position=vec4(position.xy,0.,1.);}`;

/** the sky's radiance toward this pass's dome direction is the same for every pixel: work it out once per triangle */
export const LIT_VERT = (look: string) => assemble('precision highp float;precision highp int;', look, 'in vec3 position;uniform vec3 uDomeDir;uniform float uDomeK;flat out vec3 vDomeE;void main(){vDomeE=skyRadiance(uDomeDir)*uDomeK;gl_Position=vec4(position.xy,0.,1.);}');

const HEAD = /* glsl */`
precision highp float;precision highp int;precision highp sampler2D;precision highp samplerCube;
#define PI_ 3.14159265359
uniform vec3 uR0,uRX,uRY,uEye,uF;uniform vec2 uNF;uniform vec4 uM3;uniform vec2 uRXY0,uRXYs;uniform mat4 uVP;uniform vec2 uWin;
uniform sampler2D gA,gN,gE,gZ,uBN,uLobe;uniform vec4 uS0,uS1,uS2;uniform float uN,uMove;
float luma(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 clampL(vec3 c,float m){return c*min(1.,m/max(luma(c),1e-6));}
vec4 bn4(ivec2 o){return texelFetch(uBN,(ivec2(gl_FragCoord.xy)+ivec2(uWin)+o)&63,0);}
vec3 rayAt(vec2 fc){return uR0+fc.x*uRX+fc.y*uRY;}
/* distance along the view axis from a depth sample */
float viewZ(float z,vec2 fc){
#ifdef OBLIQUE
return uM3.w/((2.*z-1.)-dot(uM3.xyz,vec3(uRXY0+fc*uRXYs,-1.)));
#else
return uNF.x*uNF.y/((uNF.y-uNF.x)*(1.-z)+uNF.x);
#endif
}
float zAt(ivec2 p){return texelFetch(gZ,p,0).r;}
/* how much the normal turns from pixel to pixel (squared, both axes), on this surface only: across an outline it would light up the edge */
float bendOf(ivec2 p,vec3 n,float vz){ivec2 mx=textureSize(gZ,0)-1;float s=0.,c=0.;for(int i=0;i<4;i++){ivec2 q=clamp(p+(i==0?ivec2(1,0):i==1?ivec2(-1,0):i==2?ivec2(0,1):ivec2(0,-1)),ivec2(0),mx);vec3 m=texelFetch(gN,q,0).xyz,d=m-n;if(dot(m,n)>.6&&abs(viewZ(zAt(q),vec2(q)+.5)-vz)<.06*vz){s+=dot(d,d);c+=1.;}}return 2.*s/max(c,1.);}
mat3 frame(vec3 n){float s=n.z>=0.?1.:-1.,a=-1./(s+n.z),b=n.x*n.y*a;return mat3(vec3(1.+s*n.x*n.x*a,s*b,-s*n.x),vec3(b,s+n.y*n.y*a,-n.y),n);}
/* scale and bias on F0 of the specular lobe's total reflectance, integrated numerically at start-up */
vec2 dfg(float r,float nv){return textureLod(uLobe,vec2(r,nv),0.).rg;}
/* 1 = clear. Short march through the depth buffer toward L */
float ssClear(vec3 P,vec3 N,vec3 L,float vz,float len,int steps,float jit){
  float fl=dot(L,uF);if(fl<0.)len=min(len,.7*vz/-fl);vec3 a=P+N*(vz*.0012+.001),b=a+L*len;vec4 ca=uVP*vec4(a,1.),cb=uVP*vec4(b,1.);vec2 sz=vec2(textureSize(gZ,0));
  vec3 h0=vec3((ca.xy/ca.w*.5+.5)*sz,1./ca.w),h1=vec3((cb.xy/cb.w*.5+.5)*sz,1./cb.w);float n=float(steps),th=len*.45+vz*.002,px=length(h1.xy-h0.xy);if(px<1.2)steps=0;
  for(int i=0;i<steps;i++){float k=(float(i)+jit)/n;k*=k;vec3 h=mix(h0,h1,k);ivec2 p=ivec2(h.xy);if(p.x<0||p.y<0||p.x>=int(sz.x)||p.y>=int(sz.y))break;float rz=1./h.z,d=rz-viewZ(zAt(p),vec2(p)+.5);if(d>vz*.0009+k*len*.02&&d<th)return k*k*k*k;}
  return 1.;
}
`;

/* ---------- shadow maps ---------- */
const SHADOW = /* glsl */`
uniform sampler2D uDomeMap,uMoonMap,uAtlas,uLights,uSlots;uniform mat4 uDomeM,uMoonM;uniform vec4 uDomeI,uMoonI;uniform vec3 uDomeX,uDomeY,uDomeDir,uMoonX,uMoonY,uMoonDir,uMoonE;/* light rows: [0,uNK) keys and [uNK,uNS) guests with a shadow map, [uNS,uNFl) without (those before uNG also glow in this pass), [uNFl,uNL) diffuse fills */uniform int uNK,uNS,uNG,uNFl,uNL;
/* I = metres per texel, depth range in metres, residual penumbra slope, on/off. Taps ride on the receiver's own plane, so wide filters do not shadow themselves. */
float dirVis(sampler2D m,mat4 M,vec3 X,vec3 Y,vec4 I,vec3 L,vec3 P,vec3 N,vec2 r,int taps,float outside){
  if(I.w<.5)return outside<0.?-1.:1.;float nl=dot(N,L);vec3 n=nl<0.?-N:N;nl=abs(nl);float tw=I.x;vec3 q=P+n*tw*(1.5*sqrt(max(0.,1.-nl*nl))+.2)+L*tw*.6;vec3 c=(M*vec4(q,1.)).xyz;
  if(any(lessThan(c,vec3(.002)))||any(greaterThan(c,vec3(.998))))return outside;vec2 sz=vec2(textureSize(m,0)),uv=c.xy*sz,g=vec2(dot(n,X),dot(n,Y))/(max(nl,.18)*I.y);float zb=0.,nb=0.,an=r.x*6.2831853;
  for(int i=0;i<2;i++){float R=max(tw*.7,I.z*(i==0?1.2+1.5*r.y:6.+14.*r.y));vec2 o=R*vec2(cos(an),sin(an));an+=2.5;float s=texelFetch(m,ivec2(uv+o/tw),0).r;if(s<c.z+dot(o,g)){zb+=s;nb+=1.;}}
  if(nb<.5)taps=0;float w=clamp(I.z*(c.z-zb/max(nb,1.))*I.y,tw*1.1,tw*60.),v=0.,ft=float(taps);
  for(int i=0;i<taps;i++){float R=w*sqrt((float(i)+r.y)/ft);vec2 o=R*vec2(cos(an),sin(an));an+=2.39996;if(texelFetch(m,ivec2(uv+o/tw),0).r>=c.z+dot(o,g))v+=1.;}
  return taps==0?1.:v/ft;
}
float dirVis1(sampler2D m,mat4 M,vec4 I,vec3 P,float outside){if(I.w<.5)return outside;vec3 c=(M*vec4(P,1.)).xyz;if(any(lessThan(c,vec3(.002)))||any(greaterThan(c,vec3(.998))))return outside;return texelFetch(m,ivec2(c.xy*vec2(textureSize(m,0))),0).r>=c.z?1.:0.;}
/* v = light to point. Returns (blocked, blocker depth, receiver depth) */
vec3 atlasTap(vec4 a,vec4 b,vec3 R,vec3 U,vec3 v){
  vec2 uv;float d;ivec2 cell=ivec2(0);
  if(a.x>1.5){d=dot(v,cross(U,R));uv=vec2(dot(v,R),dot(v,U));if(d<=a.z||max(abs(uv.x),abs(uv.y))*a.y>d)return vec3(0.,1.,d);}
  else{vec3 q=abs(v);if(q.x>=q.y&&q.x>=q.z){float s=v.x<0.?-1.:1.;d=q.x;uv=vec2(s*v.z,v.y);cell=ivec2(s<0.?1:0,0);}else if(q.y>=q.z){float s=v.y<0.?-1.:1.;d=q.y;uv=vec2(s*v.x,v.z);cell=ivec2(s<0.?0:2,s<0.?1:0);}else{float s=v.z<0.?-1.:1.;d=q.z;uv=vec2(-s*v.x,v.y);cell=ivec2(s<0.?2:1,1);}if(d<=a.z)return vec3(0.,1.,d);}
  float f=a.w,n=a.z,zr=d<f?f/(f-n)*(1.-n/d):.9999998;/* past the map's reach, anything in it still blocks */vec2 t=clamp((uv*a.y/d*.5+.5)*b.z,.5,b.z-.5);float s=texelFetch(uAtlas,ivec2(b.xy+vec2(cell)*b.z+t),0).r;
  return vec3(s<zr?1.:0.,n/max(1.-s*(f-n)/f,1e-6),d);
}
float localVis(int slot,vec3 Lp,float subR,vec3 P,vec3 N,vec2 r,int taps){
  vec4 a=texelFetch(uSlots,ivec2(0,slot),0),b=texelFetch(uSlots,ivec2(1,slot),0);vec3 SR=texelFetch(uSlots,ivec2(2,slot),0).xyz,SU=texelFetch(uSlots,ivec2(3,slot),0).xyz;
  vec3 L=Lp-P;float d=length(L);L/=d;float nl=dot(N,L);vec3 n=nl<0.?-N:N;nl=abs(nl);float tw=2.*d/(a.y*b.z);vec3 q=P+n*tw*(1.6*sqrt(max(0.,1.-nl*nl))+.3)+L*min(tw*.8,d*.2)-Lp;mat3 B=frame(L);float an=r.x*6.2831853,zb=0.,nb=0.,dr=d,il=1./max(nl,.18);
  for(int i=0;i<2;i++){float R=max(tw*.7,subR*(i==0?.3+.3*r.y:.8+.8*r.y));vec3 o=B[0]*(R*cos(an))+B[1]*(R*sin(an));an+=2.5;o-=L*(dot(o,n)*il);vec3 h=atlasTap(a,b,SR,SU,q+o);dr=h.z;if(h.x>.5){zb+=h.y;nb+=1.;}}
  if(nb<.5)taps=0;zb/=max(nb,1.);zb=max(zb,1e-3);float w=clamp(subR*(dr-zb)/zb,tw*1.1,max(tw*1.1,min(subR*4.,d*.15))),v=0.,ft=float(taps);
  for(int i=0;i<taps;i++){float R=w*sqrt((float(i)+r.y)/ft);vec3 o=B[0]*(R*cos(an))+B[1]*(R*sin(an));an+=2.39996;o-=L*(dot(o,n)*il);v+=1.-atlasTap(a,b,SR,SU,q+o).x;}
  return taps==0?1.:v/ft;
}
float localVis1(int slot,vec3 v){return 1.-atlasTap(texelFetch(uSlots,ivec2(0,slot),0),texelFetch(uSlots,ivec2(1,slot),0),texelFetch(uSlots,ivec2(2,slot),0).xyz,texelFetch(uSlots,ivec2(3,slot),0).xyz,v).x;}
/* cone, or lambertian face when only a direction was given */
float lobeOf(vec4 dir,float ci,vec3 d){if(dir.w<-8.)return 1.;float c=dot(dir.xyz,d);if(dir.w>8.)return max(c,0.);return smoothstep(dir.w,max(ci,dir.w+1e-3),c);}
`;

/* ---------- lighting resolve: emission, dome, moon, all lights of this pass. Outputs radiance and eye distance ---------- */
export const LIT_FRAG = (look: string) => assemble(HEAD, SHADOW, look, /* glsl */`
layout(location=0) out vec4 oLit;layout(location=1) out vec4 oDist;
flat in vec3 vDomeE;uniform int uTaps,uContact,uKeyContact,uView;uniform float uDomeOut,uDomeSoft;
/* irradiance with a soft end at the light's range */
vec3 reach(vec4 l0,vec4 l1,float d2){float q=d2/(l0.w*l0.w);q=1.-q*q;return l1.rgb*(q*q/(d2+.25*l1.w*l1.w+1e-3));}
vec3 glint(vec3 I,vec3 L,vec3 V,vec3 N,float nl,float nv,float a,vec3 F0,vec3 comp,float k,float cap){vec3 H=normalize(V+L);float nh=max(dot(N,H),0.),vh=max(dot(V,H),0.),a2=a*a,D=(nh*a2-nh)*nh+1.,f5=1.-vh;f5*=f5*f5*f5*f5;return clampL(I*(F0+(1.-F0)*f5)*comp*(k*a2*.5*nl/(PI_*D*D*(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2)))),cap);}
#ifdef SECONDARY
uniform samplerCube uEnv;uniform float uEnvOn,uEmCap;
#endif
void main(){
  ivec2 px=ivec2(gl_FragCoord.xy);float z=zAt(px);vec3 rd=rayAt(gl_FragCoord.xy);float rl=length(rd);
  if(z>=1.){oLit=vec4(uView==0?skyRadiance(rd/rl):vec3(0.),1.);oDist=vec4(1e6,0,0,1);}
  vec4 M=texelFetch(gN,px,0);
  if(z<1.){
  float vz=viewZ(z,gl_FragCoord.xy);vec3 P=uEye+rd*vz,V=-rd/rl;oDist=vec4(vz*rl,0,0,1);vec4 A=texelFetch(gA,px,0),E=texelFetch(gE,px,0);
  vec3 N=normalize(M.xyz);float nv=dot(N,V);if(nv<.02){N=normalize(N+V*(.02-nv));nv=.02;}
  float rough=max(A.a,.03),al=rough*rough,metal=clamp(M.w,0.,1.),tr=clamp(-M.w,0.,1.),mask=E.a;vec3 F0=mix(vec3(mask>.5?.021:.04),A.rgb,metal);vec2 ab=dfg(rough,nv);float ess=ab.x+ab.y;vec3 comp=1.+F0*(1./ess-1.),kd=(1.-metal)*(1.-(F0*ab.x+ab.y));
  /* highlights from lights that visit only some passes see fewer pixel samples: widen the lobe where normals change fast */
  float al2=min(1.,sqrt(al*al+min(.5*bendOf(px,M.xyz,vz),.12)));
  vec4 b0=bn4(ivec2(0)),b1=bn4(ivec2(23,41));vec2 r0=fract(b0.xy+uS0.xy),r1=fract(b0.zw+uS0.zw),r2=fract(b1.xy+uS1.xy);float r3=fract(b1.z+uS1.z),r4=fract(b1.w+uS1.w);
  vec3 dif=vec3(0.),spc=vec3(0.),sky=vec3(0.);float contact=1.;
  { /* dome: one direction per pass, so its average is true ambient occlusion */
    float nl=dot(N,uDomeDir),w=nl>0.?nl*(1.-.5*tr):-nl*tr;
    #ifndef SECONDARY
    vec3 cd=nl>0.?uDomeDir:normalize(uDomeDir-1.8*nl*N);if(uContact>0)contact=ssClear(P,N,cd,vz,clamp(vz*.045,.12,uDomeI.x*10.+vz*.01),uContact,r3);
    #endif
    if(w>0.&&luma(vDomeE)>0.){float v=dirVis(uDomeMap,uDomeM,uDomeX,uDomeY,uDomeI,uDomeDir,P,N,r0,uTaps,uDomeOut);if(nl>0.)v*=contact;sky=vDomeE*(w*mix(v,.55,uDomeSoft));}
  }
  dif+=sky;
  if(luma(uMoonE)>0.){float nl=dot(N,uMoonDir),w=nl>0.?nl*(1.-.5*tr):-nl*tr;if(w>0.){float v=dirVis(uMoonMap,uMoonM,uMoonX,uMoonY,uMoonI,uMoonDir,P,N,r1,uTaps,1.);if(v>0.){dif+=uMoonE*(w*v);
    if(nl>0.)spc+=glint(uMoonE*v,uMoonDir,V,N,nl,nv,al+.004,F0,comp,1.,80.);}}}
  /* a software rasteriser runs both sides of every branch, so lights with shadow maps, without, and fills get loops of their own */
  for(int i=0;i<uNS;i++){
    vec4 l0=texelFetch(uLights,ivec2(0,i),0);vec3 L=l0.xyz-P;float d2=dot(L,L);if(d2>l0.w*l0.w)continue;vec4 l2=texelFetch(uLights,ivec2(2,i),0),l3=texelFetch(uLights,ivec2(3,i),0),l4=texelFetch(uLights,ivec2(4,i),0),l5=texelFetch(uLights,ivec2(5,i),0);float d=sqrt(d2);L/=d;float nl=dot(N,L),w=nl>0.?nl*(1.-.5*tr):-nl*tr;vec3 I=reach(l0,texelFetch(uLights,ivec2(1,i),0),d2)*lobeOf(l2,l3.x,-L);if(w<=0.||max(I.r,max(I.g,I.b))<=0.)continue;
    float v=localVis(int(l3.w),l0.xyz,l4.w,P,N,fract(r2+vec2(.618,.382)*float(i)),uTaps);
    #ifndef SECONDARY
    if(i==0&&v>0.&&nl>0.&&uKeyContact>0)v*=ssClear(P,N,L,vz,min(d*.5,clamp(vz*.03,.08,1.5)),uKeyContact,r4);
    #endif
    I*=v;dif+=I*w;if(nl>0.)spc+=glint(I,L,V,N,nl,nv,min(1.,(l5.y>1.01?al2:al)+.5*l4.w/d+.0015),F0,comp,(1.-l5.x*mask)*l5.z,80.*l5.y);
  }
  for(int i=uNS;i<uNFl;i++){
    vec4 l0=texelFetch(uLights,ivec2(0,i),0);vec3 L=l0.xyz-P;float d2=dot(L,L);if(d2>l0.w*l0.w)continue;vec4 l2=texelFetch(uLights,ivec2(2,i),0),l4=texelFetch(uLights,ivec2(4,i),0),l5=texelFetch(uLights,ivec2(5,i),0);float d=sqrt(d2);L/=d;float nl=dot(N,L),w=nl>0.?nl*(1.-.5*tr):-nl*tr;if(w<=0.)continue;
    vec3 I=reach(l0,texelFetch(uLights,ivec2(1,i),0),d2)*lobeOf(l2,texelFetch(uLights,ivec2(3,i),0).x,-L);dif+=I*w;if(nl>0.)spc+=glint(I,L,V,N,nl,nv,min(1.,(l5.y>1.01?al2:al)+.5*l4.w/d+.0015),F0,comp,(1.-l5.x*mask)*l5.z,80.*l5.y);
  }
  for(int i=uNFl;i<uNL;i++){vec4 l0=texelFetch(uLights,ivec2(0,i),0);vec3 L=l0.xyz-P;float d2=dot(L,L);if(d2>l0.w*l0.w)continue;dif+=reach(l0,texelFetch(uLights,ivec2(1,i),0),d2)*(max(0.,dot(N,L)/sqrt(d2)*.6+.4)*(.3+.7*contact));}
  vec3 em=E.rgb;
  #ifdef SECONDARY
  em=clampL(em,uEmCap);if(uEnvOn>.5){vec3 R=reflect(-V,N);spc+=textureLod(uEnv,R,rough*7.).rgb*(F0*ab.x+ab.y);}
  #endif
  oLit=vec4(uView==1?dif/PI_+spc:uView==2?sky/PI_:em+dif*A.rgb*kd/PI_+spc,contact);if(!(dot(oLit.rgb,vec3(1.))<1e9))oLit.rgb=vec3(0.);/* also true for NaN: a normal of length zero now and then. Stopped here, before blur spreads it */}
}`);

/* ---------- reflections: planar mirror, screen space, environment ---------- */
export const REFL_FRAG = /* glsl */`${HEAD}
out vec4 o;uniform sampler2D uLit,uMir,uMirZ;uniform samplerCube uEnv;uniform mat4 uMVP;uniform vec3 uMR0,uMRX,uMRY,uMEye;uniform vec4 uMM3;uniform vec2 uMRXY0,uMRXYs;uniform float uPlane,uMirPx,uPx,uClamp,uEnvSize;uniform int uMirOn,uSsr,uView;
/* visible-normal GGX (Heitz 2018), v in the tangent frame */
vec3 vndf(vec3 v,float a,vec2 u){vec3 h=normalize(vec3(a*v.xy,v.z));float l=dot(h.xy,h.xy);vec3 T=l>0.?vec3(-h.y,h.x,0.)*inversesqrt(l):vec3(1.,0.,0.),B=cross(h,T);float r=sqrt(u.x),p=6.2831853*u.y,t1=r*cos(p),t2=r*sin(p),s=.5*(1.+h.z);t2=(1.-s)*sqrt(max(0.,1.-t1*t1))+s*t2;vec3 n=t1*T+t2*B+sqrt(max(0.,1.-t1*t1-t2*t2))*h;return normalize(vec3(a*n.xy,max(1e-6,n.z)));}
/* mirrored real surface behind a mirror-image position */
vec4 mirSurf(vec2 uv){vec2 sz=vec2(textureSize(uMirZ,0));ivec2 p=ivec2(clamp(uv,0.,.99999)*sz);float z=texelFetch(uMirZ,p,0).r;vec2 fc=vec2(p)+.5;if(z>=1.)return vec4(0,0,0,-1.);float v=uMM3.w/((2.*z-1.)-dot(uMM3.xyz,vec3(uMRXY0+fc*uMRXYs,-1.)));return vec4(uMEye+(uMR0+fc.x*uMRX+fc.y*uMRY)*v,1.);}
vec4 mirUv(vec3 q){vec4 c=uMVP*vec4(q,1.);return vec4(c.xy/c.w*.5+.5,c.w,1.);}
/* spr = half-angle this sample stands for: the hit is read from a matching mip level */
vec4 ssr(vec3 P,vec3 N,vec3 R,float vz,float jit,int steps,float spr){
  float len=clamp(vz*1.5,3.,600.),fl=dot(R,uF);if(fl<0.)len=min(len,.85*vz/-fl);vec3 a=P+N*(.004*vz+.004),b=a+R*len;vec4 ca=uVP*vec4(a,1.),cb=uVP*vec4(b,1.);vec2 sz=vec2(textureSize(gZ,0));vec3 h0=vec3((ca.xy/ca.w*.5+.5)*sz,1./ca.w),h1=vec3((cb.xy/cb.w*.5+.5)*sz,1./cb.w);
  float n=float(uSsr),k0=0.;for(int i=0;i<steps;i++){float k=pow((float(i)+jit)/n,1.7);vec3 h=mix(h0,h1,k);if(h.x<0.||h.y<0.||h.x>=sz.x||h.y>=sz.y)break;ivec2 p=ivec2(h.xy);float rz=1./h.z,d=rz-viewZ(zAt(p),vec2(p)+.5),th=max(.12+.012*rz,1.5*abs(rz-1./mix(h0.z,h1.z,k0)));
    if(d>.0015*vz&&d<th){float lo=k0,hi=k;for(int j=0;j<4;j++){float m=.5*(lo+hi);vec3 g=mix(h0,h1,m);if(1./g.z-viewZ(zAt(ivec2(g.xy)),floor(g.xy)+.5)>0.)hi=m;else lo=m;}h=mix(h0,h1,hi);p=ivec2(h.xy);if(dot(texelFetch(gN,p,0).xyz,R)>.15)return vec4(0.);vec2 e=min(h.xy,sz-h.xy)/(sz.y*.06);float t=distance(P,uEye+rayAt(vec2(p)+.5)*viewZ(zAt(p),vec2(p)+.5));return vec4(textureLod(uLit,h.xy/sz,min(4.,log2(max(1.,1.4*t*spr/((vz+t)*uPx))))).rgb,min(1.,min(e.x,e.y)));}k0=k;}
  return vec4(0.);
}
void main(){
  ivec2 px=ivec2(gl_FragCoord.xy);vec4 lit=texelFetch(uLit,px,0);float z=zAt(px);o=vec4(uView==3?vec3(0.):lit.rgb,1.);vec4 M=texelFetch(gN,px,0);if(z<1.){vec4 A=texelFetch(gA,px,0);float mask=texelFetch(gE,px,0).a,rough=max(A.a,.02),metal=clamp(M.w,0.,1.);
  float vz=viewZ(z,gl_FragCoord.xy);vec3 rd=rayAt(gl_FragCoord.xy),P=uEye+rd*vz,V=-normalize(rd),N=normalize(M.xyz);float nv=dot(N,V);if(nv<.02){N=normalize(N+V*(.02-nv));nv=max(dot(N,V),.02);}
  vec4 b=bn4(ivec2(11,29)),b2=bn4(ivec2(37,7));vec2 u=fract(b.xy+uS2.xy);bool mir=uMirOn>0&&fract(b.z+uS2.z)<mask;float a=max(rough*rough,.0004),a2=a*a;vec3 F0=mix(vec3(mask>.5?.021:.04),A.rgb,metal);vec2 ab=dfg(rough,nv);vec3 comp=1.+F0*(1./(ab.x+ab.y)-1.);
  mat3 B=frame(N);vec3 v=vec3(dot(V,B[0]),dot(V,B[1]),nv),h=vndf(v,a,u);vec3 R=B*reflect(-v,h);float vh=max(dot(v,h),0.),nh=h.z,nl=dot(R,N);if(mir){R.y=abs(R.y)+1e-3;R=normalize(R);nl=max(nl,.02);}if(nl>0.){
  float lv=.5*(sqrt(1.+a2*(1./(nv*nv)-1.))-1.),ll=.5*(sqrt(1.+a2*(1./(nl*nl)-1.))-1.),dd=(nh*a2-nh)*nh+1.,pdf=a2/(PI_*dd*dd)/((1.+lv)*4.*nv);
  /* each sample is prefiltered over its share of the lobe. Small ripples that change from pixel to pixel are part of that lobe */
  float rip=min(.25*bendOf(px,M.xyz,vz),.05);pdf=min(pdf,1./(PI_*max(a2,2.*rip)*(1.+lv)*4.*nv));float sp=(1.5+6.*rip/(rip+.5*a2+1e-7))/(uN*max(pdf,1e-6)),spr=sqrt(sp/PI_);vec3 W=(F0+(1.-F0)*pow(1.-vh,5.))*comp*((1.+lv)/(1.+lv+ll)),rad=vec3(0.);
  if(mir){
    vec3 p0=vec3(P.x,uPlane,P.z);vec4 c=mirUv(p0),s=mirSurf(c.xy);float t=s.w>0.?distance(s.xyz,p0):4e4;for(int i=0;i<3;i++){c=mirUv(p0+R*t);if(c.z<=0.)break;s=mirSurf(c.xy);t=s.w>0.?max(.02,distance(s.xyz,p0)):4e4;}c=mirUv(p0+R*t);
    /* where an object stands on the plane, the texel across the contact line shows what is behind it. Within a texel of such a line, use the object itself */
    float D=distance(P,uEye),tc=2.5*D*uMirPx/max(V.y,.05);vec2 mt=1./vec2(textureSize(uMirZ,0)),cc=(floor(c.xy/mt)+.5)*mt;bool snap=false;for(int i=0;i<5;i++){vec2 q=cc+mt*(i==0?vec2(0.):i==1?vec2(0.,1.):i==2?vec2(0.,-1.):i==3?vec2(1.,0.):vec2(-1.,0.));vec4 e=mirSurf(q);float te=distance(e.xyz,p0);if(!snap&&e.w>0.&&te<tc){snap=true;c.xy=q;t=te;}}
    float lod=log2(max(1.,1.4*t*spr/((D+t)*uMirPx)));vec2 e=smoothstep(vec2(0.),vec2(.02),min(c.xy,1.-c.xy));float in_=c.z>0.?e.x*e.y:0.;rad=vec3(0.);if(in_>0.)rad=textureLod(uMir,c.xy,lod).rgb*in_;if(in_<1.)rad+=textureLod(uEnv,R,max(.5,.5*log2(sp*6.*uEnvSize*uEnvSize/(4.*PI_))+.5)).rgb*(1.-in_);rad=clampL(rad,uClamp);
  }if(!mir){
    float cap=mix(uClamp,3.,smoothstep(.1,.25,rough));vec4 s=vec4(0.);if(uSsr>0&&rough<.62&&max(W.r,max(W.g,W.b))>.012)s=ssr(P,N,R,vz,fract(b2.x+uS2.w),uSsr,spr);rad=clampL(s.rgb,cap)*s.a;
    if(s.a<1.)rad+=(1.-s.a)*(.35+.65*lit.a)*clampL(textureLod(uEnv,R,max(.5,.5*log2(sp*6.*uEnvSize*uEnvSize/(4.*PI_))+.5)).rgb,cap);
  }
  o.rgb+=rad*W;}}
}`;

/* ---------- fog: blended as in-scatter + picture * transmittance ---------- */
export const FOG_FRAG = (look: string) => assemble(HEAD, SHADOW, look, /* glsl */`
layout(location=0) out vec4 o;uniform sampler2D uDist;uniform int uKeyS;uniform float uFogFar,uT0;
#ifdef OBLIQUE
uniform float uPlane;
#endif
float tau[STEPS+1];
/* optical depth at t, linear inside the march's own cells (cell edges at len * (i/STEPS)^2) */
float tauAt(float x){x=clamp(x,0.,1.)*float(STEPS*STEPS);int i=min(int(sqrt(x)),STEPS-1);float a=float(i*i);return mix(tau[i],tau[i+1],min(1.,(x-a)/float(2*i+1)));}
vec3 glow(int i,vec3 rd,float t0,float t1,float il,int n,float jj,bool shadowed,vec3 so){
  vec4 l3=texelFetch(uLights,ivec2(3,i),0),l0=texelFetch(uLights,ivec2(0,i),0);vec3 C=l0.xyz,v=C-uEye;float tp=dot(v,rd),D2=max(dot(v,v)-tp*tp,0.),R2=l0.w*l0.w,half_=sqrt(max(0.,R2-D2)),ka=max(t0,tp-half_),kb=min(t1,tp+half_);if(D2>=R2||kb<=ka||l3.y<=0.)return vec3(0.);
  vec4 l1=texelFetch(uLights,ivec2(1,i),0),l2=texelFetch(uLights,ivec2(2,i),0);float D=sqrt(D2+.3*l1.w*l1.w+1e-3),h0=atan((ka-tp)/D),dh=atan((kb-tp)/D)-h0,g=0.;
  for(int k=0;k<n;k++){float t=tp+D*tan(h0+dh*(float(k)+jj)/float(n));vec3 p=uEye+rd*t,q=p-C;float d2=dot(q,q),f=d2/R2;vec3 u=q*inversesqrt(max(d2,1e-6));float w=lobeOf(l2,l3.x,u);if(shadowed&&w>0.)w*=localVis1(int(l3.w),q+so);f=1.-f*f;g+=w*f*f*fogSigma(p)*fogPhase(-dot(u,rd))*exp(-tauAt((t-t0)*il));}
  return l1.rgb*(l3.y*g*dh/(D*float(n)));
}
void main(){
  vec3 rd=rayAt(gl_FragCoord.xy);float rl=length(rd);rd/=rl;float t1=min(texelFetch(uDist,ivec2(gl_FragCoord.xy),0).r,uFogFar),t0=0.;
  #ifdef OBLIQUE
  t0=min(t1,max(0.,(uPlane-uEye.y)/max(rd.y,1e-4)));
  #endif
  float len=max(t1-t0,1e-3);vec4 b=bn4(ivec2(5,53)),b2=bn4(ivec2(47,19));float j=fract(uS1.w+(b.x-.5)*(uN<12.?1.:1.5/uN)/* the passes do the stratifying; a full-step dither never averages out and left worm-like stipple in lit haze. Few passes (preview) still need it */),T=1.,ph=fogPhase(dot(-uMoonDir,-rd));vec3 S=vec3(0.);tau[0]=0.;float ta=t0;
  for(int i=0;i<STEPS;i++){float x1=float((i+1)*(i+1))/float(STEPS*STEPS)*len+t0,dt=x1-ta,q=fract(j+float(i)*.618034),t=ta+dt*q,sg=0.;vec3 p=uEye+rd*t;int K=uN<12.?2:min(8,2+i);/* density averaged over the cell: far cells are longer than a wisp of mist, and with one sample a wisp was there in one pass and gone in the next; exp() of that never averages out, it left ragged borders and dither on lit haze */for(int k=0;k<K;k++)sg+=fogSigma(uEye+rd*(ta+dt*(float(k)+q)/float(K)));sg/=float(K);float e=exp(-sg*dt);vec3 in_=fogAmbient(p,rd);if(luma(uMoonE)>0.)in_+=uMoonE*(ph*dirVis1(uMoonMap,uMoonM,uMoonI,p,1.));S+=in_*(T*(1.-e));T*=e;tau[i+1]=tau[i]+sg*dt;ta=x1;}
  /* Glow of every light of this pass. In the angle seen from the light, 1/d^2 cancels and the integrand is smooth: a few points suffice, and shadowed lights show their shafts.
     Every light steps evenly through its integral from visit to visit. Shadowed ones are dithered by one step, and their light sample is spread over its own share of the lamp, so a shaft's edge is soft and not a row of copies. */
  float il=1./len;for(int i=0;i<uNS;i++){vec4 l5=texelFetch(uLights,ivec2(5,i),0);S+=glow(i,rd,t0,t1,il,i<uNK?uKeyS:int(texelFetch(uLights,ivec2(3,i),0).z),l5.w+(fract(b2.x+uMove+float(i)*.7548777)-.5)*l5.y/uN,true,(fract(b2.yzw+uS0.xyz)-.5)*2.*texelFetch(uLights,ivec2(4,i),0).w);}
  for(int i=uNS;i<uNG;i++)S+=glow(i,rd,t0,t1,il,int(texelFetch(uLights,ivec2(3,i),0).z),texelFetch(uLights,ivec2(5,i),0).w,false,vec3(0.));
  o=vec4(S,T);
}`);

/* ---------- copy / residual lens blur / add to the running sum ---------- */
export const COPY_FRAG = /* glsl */`precision highp float;uniform highp sampler2D uSrc;out vec4 o;void main(){o=vec4(texelFetch(uSrc,ivec2(gl_FragCoord.xy),0).rgb,1.);}`;
export const ACCUM_FRAG = /* glsl */`${HEAD}
out vec4 o;uniform sampler2D uSrc,uDist;uniform int uTaps,uMode;uniform vec4 uCoc;/* pixels per 1/m, 1/focus, largest radius, cat-eye */uniform vec4 uField;/* pixel to field position -1..1 */uniform vec2 uLensP;
#ifdef PINGPONG
uniform sampler2D uPrev;
#endif
float coc(float vz){return min(uCoc.z,uCoc.x*abs(1./vz-uCoc.y));}
void main(){
  ivec2 px=ivec2(gl_FragCoord.xy),sz=textureSize(uDist,0);vec3 c;float w=1.;
  if(uMode==0){
    c=texelFetch(uSrc,px,0).rgb;
    if(uTaps>0){ /* the N lens positions do the real work; this only spreads each one over its own small share of the aperture, so big bokeh is a disc and not N dots */
      float vz=texelFetch(uDist,px,0).r/length(rayAt(gl_FragCoord.xy)),own=coc(vz),R=own;vec4 b=bn4(ivec2(3,31));float an=6.2831853*fract(b.x+uS1.x),j=fract(b.y+uS1.y);
      for(int i=0;i<6;i++){float q=an+float(i)*2.39996,r=uCoc.z*.05*pow(1.75,float(i));ivec2 p=clamp(px+ivec2(round(r*vec2(cos(q),sin(q)))),ivec2(0),sz-1);float z=texelFetch(uDist,p,0).r/length(rayAt(vec2(p)+.5)),k=coc(z);if(z<vz&&k>=r)R=max(R,k);}
      if(R>.6){float W=1./max(own*own,.3);c*=W;float n=float(uTaps);for(int i=0;i<uTaps;i++){float r=R*sqrt((float(i)+j)/n);an+=2.39996;ivec2 p=clamp(ivec2(floor(gl_FragCoord.xy+r*vec2(cos(an),sin(an)))),ivec2(0),sz-1);float z=texelFetch(uDist,p,0).r/length(rayAt(vec2(p)+.5)),k=coc(z);if(z>vz)k=min(k,own);float g=smoothstep(r-.7,r+.7,k)/max(k*k,.3);c+=texelFetch(uSrc,p,0).rgb*g;W+=g;}c/=W;}
    }
    if(uCoc.w>0.){vec2 f=(gl_FragCoord.xy*uField.xy+uField.zw);w=1.-smoothstep(.94,1.06,length(uLensP+f*uCoc.w));w=max(w,.02);}
  }else{vec4 s=texelFetch(uSrc,px,0);
    if(uMode==1)c=s.rgb;else if(uMode==2)c=s.rgb*.5+.5;else if(uMode==3)c=s.aaa;else if(uMode==4)c=vec3(s.r>1e5?1.:log2(1.+s.r)/12.);else c=s.rgb;}
  if(!(c.r>=0.&&c.g>=0.&&c.b>=0.&&c.r<1e6))c=vec3(c.r>0.&&c.r<1e9?c.r:0.,c.g>0.&&c.g<1e9?c.g:0.,c.b>0.&&c.b<1e9?c.b:0.);/* choose, never mix(): NaN * 0 is still NaN, and one such pixel made a white flash */
  o=vec4(c*w,w);
  #ifdef PINGPONG
  o+=texelFetch(uPrev,px,0);
  #endif
}`;
