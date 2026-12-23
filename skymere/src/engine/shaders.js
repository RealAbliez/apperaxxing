import { LAYERS, LAYER } from '../kit/layers.js';
const f = x => { const s = String(x); return /[.e]/.test(s) ? s : s + '.0'; };
const N = LAYERS.length;

// Shared by every program: light state, sky model, noise helpers.
export const COMMON = /* glsl */`
uniform vec3 uSunDir, uSunCol, uZenith, uMid, uHorizon, uSunGlow, uAmbTop, uAmbHor, uAmbGnd, uAmbSun, uAo, uTerm, uRim, uFogCol, uFogSun, uSeaLit, uSeaShade;
uniform float uTime, uLamp, uWin, uCrystal, uStars, uAurora, uFogD, uFogH, uFogY, uSeaTop, uCloudSh, uPlanet;
uniform highp sampler3D tNoise;
float sat(float x){return clamp(x,0.,1.);} vec3 sat(vec3 x){return clamp(x,0.,1.);}
float hash1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float hash3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 skyBase(vec3 d){
  float y=max(d.y,0.), s=dot(d,uSunDir), sx=s*.5+.5;
  vec3 c=mix(uHorizon,uMid,smoothstep(0.,.22,y)); c=mix(c,uZenith,smoothstep(.12,.78,y));
  float low=exp(-y*5.);
  c+=uSunGlow*(pow(sx,5.)*.38*low+pow(sx,24.)*.55*exp(-y*2.)+pow(sx,180.)*.9);
  return c;
}`;

export const SKY = /* glsl */`
float cloudField(vec3 p){return texture(tNoise,p).r*.62+texture(tNoise,p*2.7+.3).g*.38;}
vec3 skyFull(vec3 d){
  vec3 c=skyBase(d); float s=dot(d,uSunDir);
  // stars and milky way
  if(uStars>.01&&d.y>-.05){
    vec3 q=d*170.; vec3 id=floor(q); float h=hash3(id); vec3 o=fract(q)-.5; float tw=.65+.35*sin(uTime*(1.+h*3.)+h*90.);
    float st=smoothstep(.22,.0,length(o))*step(.972,h)*tw*(.4+3.*fract(h*517.));
    vec3 mwN=normalize(vec3(.55,.35,-.76)); float band=exp(-pow(dot(d,mwN)*3.2,2.)); float neb=texture(tNoise,d*.9+.2).r*.6+texture(tNoise,d*2.6).r*.4;
    c+=uStars*smoothstep(-.02,.25,d.y)*(st*mix(vec3(.75,.85,1.3),vec3(1.3,1.05,.8),fract(h*91.))+band*smoothstep(.38,.8,neb)*mix(vec3(.16,.13,.34),vec3(.34,.16,.30),neb)*.55);
  }
  // aurora: folded curtains
  if(uAurora>.01&&d.y>.05){
    float a=0.; vec3 ac=vec3(0.);
    for(int i=0;i<10;i++){float h=.55+float(i)*.055; vec2 p=d.xz/(d.y+.12)*h; float w=texture(tNoise,vec3(p*.11,uTime*.006)).r; float r=abs(texture(tNoise,vec3(p*.055+w*.12,.5+uTime*.004)).r-.5); float v=smoothstep(.055,.0,r)*exp(-float(i)*.16)*(.4+.9*texture(tNoise,vec3(p*.9,.2)).b); a+=v; ac+=v*mix(vec3(.12,1.,.62),vec3(.62,.22,1.),float(i)/9.);}
    c+=ac*uAurora*.16*smoothstep(.05,.3,d.y)*smoothstep(1.,.55,d.y);
  }
  // ringed planet and a small moon
  if(uPlanet>.01){
    vec3 pd=normalize(vec3(-.62,.40,-.68)); float R=.150; vec3 X=normalize(cross(vec3(0,1,0),pd)),Y=cross(pd,X);
    vec2 u=vec2(dot(d,X),dot(d,Y))/R; float inF=step(0.,dot(d,pd)); float r=length(u);
    float ang=.42; vec2 v=vec2(u.x*cos(ang)+u.y*sin(ang),-u.x*sin(ang)+u.y*cos(ang)); vec2 e=vec2(v.x,v.y*4.6); float er=length(e);
    float ring=smoothstep(1.36,1.44,er)*smoothstep(2.35,2.2,er)*(.35+.65*texture(tNoise,vec3(er*.9,.1,.7)).r)*(1.-.75*smoothstep(.03,.0,abs(er-1.82)));
    vec3 n=vec3(u,sqrt(max(0.,1.-r*r))); vec3 L=vec3(dot(uSunDir,X),dot(uSunDir,Y),-dot(uSunDir,pd)*.35+.35); float lit=smoothstep(-.15,.75,dot(n,normalize(L)));
    float bandp=texture(tNoise,vec3(v.y*.42,v.x*.05,.3)).r+.25*texture(tNoise,vec3(v*.5,.6)).r; vec3 pc=mix(vec3(.62,.44,.50),vec3(1.05,.80,.62),smoothstep(.4,.85,bandp))*(.10+lit*1.05)+vec3(.3,.4,.8)*pow(sat(r),6.)*.25*(.3+lit);
    float disc=smoothstep(1.0,.985,r)*inF; float behind=(v.y<0.?1.:1.-disc); vec3 tint=mix(uMid*1.2,vec3(1.),.55);
    float vis=uPlanet*smoothstep(.02,.35,d.y); c=mix(c,c*.35+pc*tint*.62,disc*vis*.92); c+=ring*inF*behind*vis*vec3(.95,.82,.72)*tint*.36*(.35+.65*lit+.3);
    c+=vec3(.9,.7,.8)*exp(-max(r-1.,0.)*3.2)*.045*vis*inF;
    vec3 md=normalize(vec3(.30,.58,-.75)); float mr=length(d-md)/.030; if(mr<1.6){float ml=smoothstep(-.3,.7,dot(normalize(d-md+1e-5),uSunDir)*mr+.35); c=mix(c,vec3(.95,.93,1.05)*(.25+.8*ml)*(.8+.3*texture(tNoise,d*6.).r),smoothstep(1.,.93,mr)*vis*.9);}
  }
  // high cirrus brushed by wind
  if(d.y>.02){vec2 p=d.xz/(d.y+.16); float a=texture(tNoise,vec3(p.x*.10+uTime*.0012,p.y*.34,.13)).r,b=texture(tNoise,vec3(p.x*.42,p.y*.95,.51)).r; float ci=smoothstep(.50,.86,a*.7+b*.38)*smoothstep(.02,.26,d.y); vec3 cc=mix(uMid*1.12+.03,uSunCol*.16+uSunGlow*.55+uHorizon*.7,pow(s*.5+.5,2.)); c=mix(c,cc,ci*.62);}
  // painted cumulus walls on the horizon
  float az=length(d.xz); vec3 cyl=vec3(d.xz/max(az,.001),d.y);
  for(int i=0;i<3;i++){
    float fi=float(i), sc=1.35-.30*fi; vec3 p=vec3(cyl.x*sc,cyl.y*sc*2.3,cyl.z*sc)*.55+vec3(fi*.37,-uTime*.0007*(1.+fi),fi*.21);
    float big=texture(tNoise,vec3(cyl.x*.33+fi*.31,.2+fi*.17,cyl.z*.33)).r, h=(.30-.085*fi)*smoothstep(.30,.80,big)*1.5+.012; float n=cloudField(p);
    float den=smoothstep(.0,.055,h*(.55+.75*n)-d.y); if(den>.001){
      vec3 q=p+vec3(uSunDir.x,uSunDir.y*1.6+.35,uSunDir.z)*.045; float l=sat((n-cloudField(q))*3.2+.42+(d.y/h)*.35); float edge=smoothstep(.10,.0,h*(.55+.75*n)-d.y);
      vec3 lit=mix(uMid*1.05+uHorizon*.35,uSunCol*.30+uHorizon*.55,.35+.65*(s*.5+.5)), sh=mix(uAmbHor*.62+uMid*.30,uHorizon*.8,.35+.2*fi);
      vec3 cc=mix(sh,lit,l*l*(3.-2.*l)); cc+=uSunGlow*edge*pow(sat(s),6.)*1.6; cc=mix(cc,uHorizon,.22+.16*fi*0.+.5*exp(-max(d.y,0.)*16.)); c=mix(c,cc,den*smoothstep(-.06,.0,d.y));}
  }
  return c;
}`;

export const SHADOW = /* glsl */`
uniform highp sampler2DShadow tShFar, tShNear; uniform mat4 uShFar, uShNear; uniform vec4 uShPx; // far texel uv, near texel uv, far texel m, near texel m
float shPcf(sampler2DShadow t,vec3 c,float px){float s=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)s+=texture(t,vec3(c.xy+vec2(i,j)*px*1.25,c.z));return s/9.;}
float cloudShade(vec3 P){if(uCloudSh<.01)return 1.;vec2 q=(P.xz-uSunDir.xz/max(uSunDir.y,.12)*P.y)*.0011+uTime*vec2(.0011,.0006);return 1.-uCloudSh*smoothstep(.50,.72,texture(tNoise,vec3(q,.37)).r);}
float sunShadow(vec3 P,vec3 N){
  vec3 n=(uShNear*vec4(P+N*uShPx.w*1.6,1.)).xyz; vec3 a=abs(n*2.-1.); float w=smoothstep(.96,.84,max(a.x,max(a.y,a.z))); float s=1.;
  if(w>0.)s=shPcf(tShNear,n-vec3(0,0,.0006),uShPx.y);
  if(w<1.){vec3 f=(uShFar*vec4(P+N*uShPx.z*1.6,1.)).xyz; float g=all(lessThan(abs(f*2.-1.),vec3(1.)))?shPcf(tShFar,f-vec3(0,0,.0007),uShPx.x*.8):1.; s=mix(g,s,w);}
  return s;
}
float sunShadow1(vec3 P){vec3 f=(uShFar*vec4(P,1.)).xyz; return all(lessThan(abs(f*2.-1.),vec3(1.)))?texture(tShFar,f-vec3(0,0,.0010)):1.;}`;

export const GI = /* glsl */`
uniform highp sampler3D tGiL, tGiD; uniform vec3 uGiMin, uGiSize; uniform float uGiCell, uGiOn;
void giSample(vec3 P,out vec3 lamp,out vec3 dir,out float vis){lamp=vec3(0.);dir=vec3(0,1,0);vis=1.; if(uGiOn<.5)return; vec3 q=(P-uGiMin)/uGiSize; vec3 e=abs(q*2.-1.); float k=smoothstep(1.,.93,max(e.x,max(e.y,e.z))); if(k<=0.)return; vec4 a=texture(tGiL,q),b=texture(tGiD,q); lamp=a.rgb*a.rgb*k*9.; dir=b.rgb*2.-1.; vis=mix(1.,b.a,k);}`;

export const FOG = /* glsl */`
float fogPhase(float c){float g=.72;return .28+.72*(1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.24;}
vec4 fogInline(vec3 ro,vec3 rd,float t){float h=uFogH,a=uFogD*exp(-(ro.y-uFogY)/h),k=rd.y/h; float od=a*(abs(k*t)<1e-3?t:(1.-exp(-clamp(k*t,-30.,30.)))/k)+uFogD*.10*t; float T=exp(-od); float s=max(dot(rd,uSunDir),0.); return vec4((uFogCol+uFogSun*fogPhase(s)*.75)*(1.-T),T);}`;

export const WIND = /* glsl */`
vec3 windAt(vec3 p,float amp){float t=uTime; return vec3(sin(t*1.35+p.x*.31+p.z*.17)+.5*sin(t*2.9+p.z*.9+p.y*.6),.35*sin(t*2.1+p.x*.7+p.z*.4),cos(t*1.1+p.z*.29+p.y*.2)+.5*sin(t*3.3+p.x*.8+p.y*.7))*amp;}`;

const VERT_HEAD = /* glsl */`
in vec4 aCol, aMat;
#ifdef INST_TINT
in vec3 iTintA, iTintB;
#endif
${WIND}
mat4 modelM(){
#ifdef USE_INSTANCING
  return modelMatrix*instanceMatrix;
#else
  return modelMatrix;
#endif
}
vec3 worldPos(mat4 M){vec4 w=M*vec4(position,1.); float s=aMat.z/255.; if(s>.003){float cl=abs(aMat.x-${f(LAYER.cloth.index)})<.5?.62:.16; w.xyz+=windAt(w.xyz,cl*s);} return w.xyz;}`;

export const SURF_VERT = /* glsl */`${COMMON}${VERT_HEAD}
uniform vec4 uClip;
out vec3 vW, vObj, vN, vNo; out vec2 vUv; out vec4 vCol; flat out float vLayer; out float vMoss;
void main(){
  mat4 M=modelM(); vec3 w=worldPos(M); vW=w; vObj=position; vNo=normal; vN=mat3(M)*normal; vUv=uv; vLayer=aMat.x; vMoss=aMat.w/255.;
  vec3 c=pow(aCol.rgb,vec3(2.2));
#ifdef INST_TINT
  if(aMat.y>1.5)c*=iTintB; else if(aMat.y>.5)c*=iTintA;
#endif
  vCol=vec4(c,aCol.a); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
}`;

export const SURF_FRAG = /* glsl */`${COMMON}${SHADOW}${GI}${FOG}
uniform highp sampler2DArray tAlb, tNrm; uniform vec4 uClip; uniform float uInlineFog, uRefl; uniform vec3 uEye;
in vec3 vW, vObj, vN, vNo; in vec2 vUv; in vec4 vCol; flat in float vLayer; in float vMoss;
layout(location=0) out vec4 oCol;
const float MEAN[${N}]=float[${N}](${LAYERS.map(l => f(l.mean)).join(',')});
const float SIZE[${N}]=float[${N}](${LAYERS.map(l => f(l.size)).join(',')});
const float METAL[${N}]=float[${N}](${LAYERS.map(l => f(l.metal)).join(',')});
#define L_ROCK ${LAYER.rock.index}
#define L_GRASS ${LAYER.grass.index}
#define L_DIRT ${LAYER.dirt.index}
#define L_COBBLE ${LAYER.cobble.index}
#define L_GLASS ${LAYER.glass.index}
#define L_STAIN ${LAYER.stained.index}
#define L_CRYS ${LAYER.crystal.index}
#define L_LAVA ${LAYER.lava.index}
#define L_LEAF ${LAYER.leaf.index}
#define L_CLOTH ${LAYER.cloth.index}
vec3 triAlb(vec3 p,vec3 w,int l){float s=1./SIZE[l];return texture(tAlb,vec3(p.zy*s,l)).rgb*w.x+texture(tAlb,vec3(p.xz*s,l)).rgb*w.y+texture(tAlb,vec3(p.xy*s,l)).rgb*w.z;}
vec4 triNrm(vec3 p,vec3 w,vec3 n,int l){float s=1./SIZE[l];vec3 a=texture(tNrm,vec3(p.zy*s,l)).xyz,b=texture(tNrm,vec3(p.xz*s,l)).xyz,c=texture(tNrm,vec3(p.xy*s,l)).xyz;
  vec3 r=vec3(0.,a.y*2.-1.,a.x*2.-1.)*w.x+vec3(b.x*2.-1.,0.,b.y*2.-1.)*w.y+vec3(c.x*2.-1.,c.y*2.-1.,0.)*w.z; return vec4(r,a.z*w.x+b.z*w.y+c.z*w.z);}
vec3 bump(vec3 N,vec2 t,float k){vec3 p=dFdx(vW),q=dFdy(vW);vec2 a=dFdx(vUv),b=dFdy(vUv);vec3 A=cross(q,N),B=cross(N,p);vec3 T=A*a.x+B*b.x,U=A*a.y+B*b.y;float m=max(dot(T,T),dot(U,U));if(m<1e-20)return N;float i=inversesqrt(m);return normalize(N*sqrt(max(.05,1.-dot(t,t)))+(T*t.x+U*t.y)*i*k);}
void main(){
  if(dot(vec4(vW,1.),uClip)<0.)discard;
  int L=int(vLayer+.5); vec3 V=uEye-vW; float dist=length(V); V/=dist; vec3 Ng=normalize(vN); bool two=L==L_CLOTH;
#ifdef LEAF
  vec4 lf=texture(tAlb,vec3(vUv,L)); float cut=mix(.42,.22,smoothstep(20.,160.,dist)); if(lf.a<cut)discard; vec3 tex=lf.rgb/MEAN[L_LEAF]; vec3 N=Ng; float rough=.72; float glow=0.; vec3 alb=tex*vCol.rgb;
#else
  if(two&&!gl_FrontFacing)Ng=-Ng;
  vec3 tex; vec3 N; float rough; vec3 alb; float glow=vCol.a;
  if(L==L_ROCK||L==L_GRASS||L==L_DIRT){
    vec3 no=normalize(vNo),w=pow(abs(no),vec3(5.));w/=w.x+w.y+w.z; vec4 tn; float moss=0.;
    float mac=texture(tNoise,vObj*.011).r, mic=texture(tNoise,vObj*.09).g;
    if(L==L_ROCK)moss=smoothstep(.40,.56,no.y+(mic-.5)*.34+(vMoss-1.)*.55)*step(.01,vMoss);
    vec3 rk=vec3(1.),gs=vec3(1.);
    if(L==L_ROCK&&moss<.995){rk=triAlb(vObj,w,L_ROCK)/MEAN[L_ROCK];tn=triNrm(vObj,w,no,L_ROCK);rk*=vCol.rgb*(.72+.55*mac); rk*=mix(vec3(1.),vec3(1.12,.98,.86),smoothstep(.4,.7,mac)); N=normalize(Ng+tn.xyz*1.1); rough=tn.w;}
    if(L!=L_ROCK||moss>.005){
      vec3 g=texture(tAlb,vec3(vObj.xz/SIZE[L_GRASS],L_GRASS)).rgb/MEAN[L_GRASS], gb=texture(tAlb,vec3(vObj.xz/SIZE[L_GRASS]*.23+.3,L_GRASS)).rgb/MEAN[L_GRASS]; vec4 gn=texture(tNrm,vec3(vObj.xz/SIZE[L_GRASS],L_GRASS));
      vec3 gc=L==L_ROCK?vec3(.138,.188,.066):vCol.rgb; if(L==L_DIRT)gc=vec3(.138,.188,.066); gc=mix(gc,gc*vec3(1.55,1.16,.70),smoothstep(.45,.75,mac)*.75); gc=mix(gc,gc*vec3(.55,.82,1.05),smoothstep(.55,.25,mac)*.6); gs=g*mix(vec3(1.),gb,.7)*gc;
      vec3 gN=normalize(Ng+vec3(gn.x*2.-1.,0.,gn.y*2.-1.)*.55); float gr=gn.z;
      float pd=L==L_DIRT?1.:(L==L_ROCK?0.:glow), pc=L==L_DIRT?glow:0.;   // paths: dirt layer; colour alpha blends to cobble
      if(L==L_DIRT){vec2 du=vObj.xz/SIZE[L_DIRT],cu=vObj.xz/SIZE[L_COBBLE]; vec3 dt=texture(tAlb,vec3(du,L_DIRT)).rgb/MEAN[L_DIRT]*vec3(.36,.24,.135),cb=texture(tAlb,vec3(cu,L_COBBLE)).rgb/MEAN[L_COBBLE]*vec3(.36,.32,.30); vec4 dn=texture(tNrm,vec3(du,L_DIRT)),cn=texture(tNrm,vec3(cu,L_COBBLE));
        float k=smoothstep(.35,.65,pc+(mic-.5)*.5); vec3 pcol=mix(dt,cb,k); vec3 pn=mix(dn.xyz,cn.xyz,k); float e=smoothstep(.32,.62,vMoss+(mic-.5)*.55+(gb.g-1.)*.12); gs=mix(gs,pcol,e); gN=normalize(mix(gN,normalize(Ng+vec3(pn.x*2.-1.,0.,pn.y*2.-1.)*.9),e)); gr=mix(gr,pn.z,e); glow=0.;}
      if(L==L_ROCK){N=normalize(mix(N,gN,moss));rough=mix(rough,gr,moss);} else {N=gN;rough=gr;}
    }
    alb=L==L_ROCK?mix(rk,gs,moss):gs; tex=vec3(1.); glow=0.;
  } else {
    tex=texture(tAlb,vec3(vUv,L)).rgb/MEAN[L]; vec3 tn=texture(tNrm,vec3(vUv,L)).xyz; rough=tn.z; N=bump(Ng,tn.xy*2.-1.,1.); alb=tex*vCol.rgb;
    float mac=texture(tNoise,vW*.021).r; alb*=.86+.30*mac;                       // broad hand-painted value drift
  }
#endif
  alb=min(alb,vec3(.93)); float metal=METAL[L];
#ifndef LEAF
  vec3 dn=fwidth(N); rough=sqrt(sat(rough*rough+min(dot(dn,dn)*.35,.35)));
#endif
  vec3 lamp,ld; float vis; giSample(vW+Ng*uGiCell*.85,lamp,ld,vis);
#ifdef LEAF
  vis=mix(vis,1.,.40);
#endif
  float NoV=sat(dot(N,V)), ndl=dot(N,uSunDir), lum=dot(tex,vec3(.33));
  float sh=sunShadow(vW,Ng)*cloudShade(vW); float wr=smoothstep(-.16,.66,ndl+(lum-1.)*.13); if(dot(Ng,uSunDir)<-.02&&!two)wr*=smoothstep(-.35,-.02,dot(Ng,uSunDir));
#ifdef LEAF
  wr=smoothstep(-.55,.85,ndl);
#endif
  float s=wr*sh; vec3 term=mix(uTerm,vec3(1.),smoothstep(.04,.70,s)); vec3 direct=uSunCol*s*term;
  float up=N.y*.5+.5; vec3 amb=mix(uAmbGnd,mix(uAmbHor,uAmbTop,smoothstep(.45,1.,up)),smoothstep(0.,.62,up));
  vec2 hz=normalize(N.xz+1e-4); float ts=dot(hz,normalize(uSunDir.xz+1e-4))*.5+.5; amb+=uAmbSun*ts*ts*(1.-abs(N.y)*.7);
  amb+=uSunCol*vec3(.085,.060,.042)*(1.-up)*(.4+.6*sh); amb*=pow(vec3(max(vis,.02)),uAo);
  float lw=.30+.95*smoothstep(-.35,.95,dot(N,normalize(ld+1e-4))); vec3 lampL=lamp*lw*uLamp;
  vec3 diff=alb*(1.-metal)*(direct+amb+lampL);
#ifdef LEAF
  float tr=smoothstep(.1,.95,dot(-V,uSunDir)*.5+.5); diff+=alb*vec3(1.25,1.1,.45)*uSunCol*sh*tr*.55*smoothstep(.9,-.4,ndl);
#else
  if(two)diff+=alb*alb*uSunCol*sh*smoothstep(.1,-.8,ndl)*.7;
#endif
  // specular: sun, lamps, painted sky
  vec3 H=normalize(V+uSunDir); float a=max(rough*rough,.012), nh=sat(dot(N,H)), d=nh*nh*(a*a-1.)+1.; float D=a*a/(3.1416*d*d), k=a*.5+.08, vs=.25/((NoV*(1.-k)+k)*(sat(ndl)*(1.-k)+k)); vec3 F0=mix(vec3(.045),alb,metal), F=F0+(1.-F0)*pow(1.-sat(dot(V,H)),5.);
  vec3 spec=uSunCol*min(D*vs,24.)*F*sat(ndl)*sh; vec3 R=reflect(-V,N); vec3 Rr=normalize(mix(R,N,rough*rough*.7)); vec3 env=skyBase(vec3(Rr.x,abs(Rr.y)*.92+.04,Rr.z)); env=mix(env,uAmbGnd*1.6+uAmbHor*.4,smoothstep(.12,-.35,Rr.y)*.85); vec3 Fe=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-NoV,5.);
  spec+=env*Fe*mix(.55,1.25,metal)*pow(vis,1.2)*(1.-rough*.45); vec3 Hl=normalize(V+normalize(ld+1e-4)); spec+=lampL*F*pow(sat(dot(N,Hl)),mix(90.,8.,rough))*mix(2.2,.5,rough); spec+=lampL*metal*alb*.55;
  // rim: sky wraps the silhouettes, strongest against the light
  float back=sat(dot(-V,uSunDir)); float rim=pow(1.-NoV,3.2)*smoothstep(-.35,.55,N.y+.25)*(.30+1.7*back*back*back)*vis; diff+=uRim*rim*(.25+.75*mix(sh,1.,.45))*(.35+alb);
  vec3 em=vec3(0.);
#ifndef LEAF
  if(L==L_GLASS||L==L_STAIN){
    vec3 rv=refract(-V,N,.75); float room=texture(tNoise,vW*.055+rv*.11).r, lead=smoothstep(.10,.32,dot(tex,vec3(.33))); float day=1.-sat(uWin);
    em=pow(max(tex,0.),vec3(1.3))*vCol.rgb*glow*uWin*(L==L_STAIN?3.0:3.6)*(.45+1.0*smoothstep(.25,.75,room))*lead; em*=.65+.5*NoV; diff*=mix(.35,.18,uWin); spec*=1.+day*2.5; spec+=env*pow(1.-NoV,3.)*.35*vis;
  } else if(L==L_CRYS){
    float fr=pow(1.-NoV,2.); vec3 rv=refract(-V,N,.7); float in1=texture(tNoise,vObj*.16+rv*.3).r, in2=texture(tNoise,vObj*.42+rv*.55+uTime*.01).g; float core=smoothstep(.35,.8,in1)*.9+smoothstep(.55,.9,in2)*1.1; float pulse=.86+.14*sin(uTime*1.3+vW.x*.2+vW.y*.3);
    em=vCol.rgb*glow*uCrystal*pulse*(.35+core+fr*1.5)*(.6+.5*tex)+vec3(1.)*pow(core,3.)*glow*uCrystal*.10; diff*=.45; spec*=1.6; spec+=env*fr*.5;
  } else if(L==L_LAVA){float p=texture(tNoise,vec3(vUv*.35,uTime*.02)).r; em=pow(max(tex*MEAN[L_LAVA],0.),vec3(1.7))*vCol.rgb*glow*(4.+7.*smoothstep(.35,.7,p)); diff*=.5;}
  else if(glow>.003)em=vCol.rgb*tex*glow*glow*mix(2.4,5.5,uLamp);
#endif
  vec3 c=diff+spec+em;
  if(uInlineFog>.5){vec4 fg=fogInline(uEye,-V,dist);c=c*fg.a+fg.rgb;}
  oCol=vec4(min(c,vec3(60.)),1.);
}`;

export const DEPTH_VERT = /* glsl */`uniform float uTime;${VERT_HEAD}
out vec2 vUv; flat out float vL;
void main(){mat4 M=modelM(); vUv=uv; vL=aMat.x; gl_Position=projectionMatrix*viewMatrix*vec4(worldPos(M),1.);}`;
export const DEPTH_FRAG = /* glsl */`
#ifdef LEAF
uniform highp sampler2DArray tAlb;
#endif
in vec2 vUv; flat in float vL; layout(location=0) out vec4 o;
void main(){
#ifdef LEAF
  if(texture(tAlb,vec3(vUv,vL)).a<.4)discard;
#endif
  o=vec4(1.);}`;

export const SKY_VERT = /* glsl */`out vec3 vD; void main(){vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww;}`;
export const SKY_FRAG = /* glsl */`${COMMON}${SKY} in vec3 vD; layout(location=0) out vec4 o; void main(){o=vec4(min(skyFull(normalize(vD)),vec3(30.)),1.);}`;

// ------------------------------------------------------------------ post
export const FS_VERT = /* glsl */`out vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}`;
const RECON = /* glsl */`uniform highp sampler2D tDepth; uniform mat4 uInvVP; uniform vec3 uEye; uniform vec2 uPx; uniform float uNear,uFar;
vec3 wpos(vec2 uv,float d){vec4 q=uInvVP*vec4(vec3(uv,d)*2.-1.,1.);return q.xyz/q.w;} float lin(float d){return uNear*uFar/(uFar-d*(uFar-uNear));}`;

export const VOL_FRAG = /* glsl */`${COMMON}${SHADOW}${GI}${FOG}${RECON}
in vec2 vUv; layout(location=0) out vec4 o; uniform float uSteps, uRange;
float seaD(vec3 p,float lod){ // billowing cloud sea density
  vec2 w=uTime*vec2(.55,.22); float a=texture(tNoise,vec3((p.xz+w)*.00115,.21)).r, b=texture(tNoise,vec3((p.xz+w*1.6)*.0046,p.y*.0030+.4)).g; float top=uSeaTop-46.+a*58.+b*26.; float h=top-p.y; if(h<-10.)return 0.;
  float e=texture(tNoise,(p+vec3(w.x,0.,w.y)*1.8)*vec3(.0135,.017,.0135)).g; return sat((h+(e-.52)*30.)/16.)*.085;}
void main(){
  float dz=texture(tDepth,vUv).r; vec3 wp=wpos(vUv,dz), rd=wp-uEye; float dist=length(rd); rd/=dist; bool sky=dz>=1.; if(sky)dist=9000.;
  ivec2 ip=ivec2(gl_FragCoord.xy)&3; float bay=float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.)[ip.x+ip.y*4]/16.+.03;
  float cs=dot(rd,uSunDir), ph=fogPhase(max(cs,0.));
  // --- cloud sea
  vec3 cc=vec3(0.); float cT=1., cD=dist; float ty=uSeaTop+34.;
  float t0=uEye.y>ty?(rd.y<-1e-4?(ty-uEye.y)/rd.y:1e9):0., t1=uEye.y>ty?1e9:(rd.y>1e-4?(ty-uEye.y)/rd.y:1e9); float bt=rd.y<-1e-4?(uSeaTop-70.-uEye.y)/rd.y:1e9; t1=min(min(t1,bt),min(dist,t0+max(260.,t0*1.4))); 
  if(t0<min(dist,4200.)&&t1>t0){
    float n=uSteps, sum=0., wt=0.; float pt=t0; 
    for(float i=0.;i<n;i++){ float f1=(i+1.)/n; float t=t0+(t1-t0)*f1*f1, dt=t-pt; float tm=pt+dt*bay; pt=t; vec3 p=uEye+rd*tm; float d=seaD(p,0.); if(d>.0005){
        float l1=seaD(p+uSunDir*16.,0.),l2=seaD(p+uSunDir*44.,0.); float sh=sunShadow1(p); float lt=exp(-(l1*14.+l2*22.))*(.25+.75*sh), pw=1.-exp(-d*42.); float hgt=sat((p.y-uSeaTop+46.)/64.);
        vec3 lc=uSeaShade*(.55+.75*hgt)+uSeaLit*lt*(.42+.58*pw)*(.72+1.1*ph); vec3 lp,ld; float v; giSample(p,lp,ld,v); lc+=lp*uLamp*.35; float a=1.-exp(-d*dt); cc+=cT*a*lc; sum+=cT*a*tm; wt+=cT*a; cT*=1.-a; if(cT<.01)break; }
    }
    if(wt>1e-3){cD=sum/wt; float far=smoothstep(700.,3800.,cD); cc=mix(cc,(uHorizon*.92+uSunGlow*pow(max(cs,0.),6.)*.5)*(1.-cT),far);}
  }
  if(sky&&rd.y<0.){float hz=smoothstep(0.,-.028,rd.y); vec3 fl=mix(uHorizon,uHorizon*.75+uSeaShade*.3,.4); cc+=cT*fl*hz; cT*=1.-hz;}
  float fd=mix(min(dist,cD+60.*0.),min(cD,dist),1.-cT); if(sky)fd=min(fd,uRange);
  // --- haze with light shafts and lantern glow
  vec3 S=vec3(0.); float T=1., R=min(fd,uRange), pt=0., n=uSteps+4.;
  for(float i=0.;i<n;i++){ float f1=(i+1.)/n, t=R*f1*f1*(.35+.65*f1), dt=t-pt, tm=pt+dt*bay; pt=t; vec3 p=uEye+rd*tm; float nz=texture(tNoise,p*vec3(.0062,.011,.0062)+uTime*vec3(.0022,.0,.0013)).r; float d=uFogD*(exp(-max(p.y-uFogY,-40.)/uFogH)*(.35+1.35*smoothstep(.28,.78,nz))+.10);
    float sh=sunShadow1(p); vec3 lp,ld; float v; giSample(p,lp,ld,v); vec3 L=uFogCol*(.45+.55*v)+uFogSun*ph*sh; float a=1.-exp(-d*dt); S+=T*a*L+T*lp*uLamp*dt*.0011*(1.+90.*d); T*=1.-a; }
  if(fd>uRange&&!sky){vec4 g=fogInline(uEye+rd*uRange,rd,fd-uRange);S+=T*g.rgb;T*=g.a;}
  o=vec4(min(S+T*cc,vec3(40.)),T*cT);
}`;

export const AO_FRAG = /* glsl */`${RECON}
float sat(float x){return clamp(x,0.,1.);} in vec2 vUv; layout(location=0) out vec4 o; uniform float uProjY;
void main(){ float d=texture(tDepth,vUv).r; if(d>=1.){o=vec4(1.);return;} float z=lin(d); vec3 P=wpos(vUv,d);
  vec2 px=uPx; float r1=texture(tDepth,vUv+vec2(px.x,0)).r,l1=texture(tDepth,vUv-vec2(px.x,0)).r,u1=texture(tDepth,vUv+vec2(0,px.y)).r,d1=texture(tDepth,vUv-vec2(0,px.y)).r;
  vec3 X=abs(r1-d)<abs(l1-d)?wpos(vUv+vec2(px.x,0),r1)-P:P-wpos(vUv-vec2(px.x,0),l1), Y=abs(u1-d)<abs(d1-d)?wpos(vUv+vec2(0,px.y),u1)-P:P-wpos(vUv-vec2(0,px.y),d1); vec3 N=normalize(cross(X,Y)); if(dot(N,uEye-P)<0.)N=-N;
  float R=mix(1.3,3.2,sat(z/90.)); float sr=min(R*uProjY/z,.22); ivec2 ip=ivec2(gl_FragCoord.xy)&3; float ph=float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.)[ip.x+ip.y*4]/16.; float ao=0.; const float n=12.;
  for(float i=0.;i<n;i++){float k=(i+.5+ph*.5)/n, a=(i*2.39996+ph*6.2831853); vec2 q=vUv+vec2(cos(a)*uPx.x/uPx.y,sin(a))*sr*k; float e=texture(tDepth,q).r; if(e>=1.)continue; vec3 v=wpos(q,e)-P; float vv=dot(v,v); ao+=max(0.,dot(v,N)-.012*z*.12-.02)/(vv+.05)*smoothstep(R*R*1.6,R*R*.3,vv);}
  ao=pow(sat(1.-ao*R*.85/n),1.35); o=vec4(mix(ao,1.,smoothstep(250.,500.,z)));}`;

export const BLUR_FRAG = /* glsl */`${RECON} in vec2 vUv; layout(location=0) out vec4 o; uniform sampler2D tSrc; uniform vec2 uSp;
void main(){float z=lin(texture(tDepth,vUv).r); vec4 s=vec4(0.); float w=0.; for(int i=-2;i<2;i++)for(int j=-2;j<2;j++){vec2 q=vUv+(vec2(i,j)+.5)*uSp; float e=lin(texture(tDepth,q).r); float k=1./(.0005+abs(e-z)/z); k=min(k,400.); s+=texture(tSrc,q)*k; w+=k;} o=s/w;}`;

export const DOWN_FRAG = /* glsl */`in vec2 vUv; layout(location=0) out vec4 o; uniform sampler2D tSrc; uniform vec2 uSp; uniform float uFirst,uExp;
vec3 g(vec2 d){vec3 c=texture(tSrc,vUv+d*uSp).rgb; if(uFirst>.5){c=min(c,vec3(40.)); float l=max(c.r,max(c.g,c.b))*uExp; c*=mix(.10,1.,smoothstep(.75,2.4,l)); c/=1.+l*.10;} return c;}
void main(){vec3 c=g(vec2(0))*.125+(g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)))*.125; c+=(g(vec2(-2,0))+g(vec2(2,0))+g(vec2(0,-2))+g(vec2(0,2)))*.0625+(g(vec2(-2,-2))+g(vec2(2,-2))+g(vec2(-2,2))+g(vec2(2,2)))*.03125; o=vec4(c,1.);}`;
export const UP_FRAG = /* glsl */`in vec2 vUv; layout(location=0) out vec4 o; uniform sampler2D tSrc; uniform vec2 uSp; uniform float uK;
void main(){vec3 c=texture(tSrc,vUv).rgb*4.; for(int i=0;i<4;i++){vec2 a=vec2(i<2?-1:1,(i&1)*2-1); c+=texture(tSrc,vUv+a*uSp).rgb; vec2 b=i<2?vec2(i*2-1,0):vec2(0,i*2-5); c+=texture(tSrc,vUv+b*uSp).rgb*2.;} o=vec4(c/16.*uK,1.);}`;

export const FINAL_FRAG = /* glsl */`${RECON} in vec2 vUv; layout(location=0) out vec4 o; uniform sampler2D tCol,tVol,tAo,tBloom; uniform vec2 uVp; uniform vec3 uLift,uGain,uShTint; uniform float uExp,uSat,uVig,uBloomK,uTime2,uHasVol,uHasAo,uRays; uniform vec2 uSunScr;
float sat(float x){return clamp(x,0.,1.);}
vec4 up(sampler2D t,float z){vec2 p=vUv/uVp-.5,f=fract(p),b=(floor(p)+.5)*uVp; vec4 s=vec4(0.);float w=0.; for(int i=0;i<4;i++){vec2 q=vec2(i&1,i>>1),u=b+q*uVp; float e=lin(texture(tDepth,u).r),k=(q.x>0.?f.x:1.-f.x)*(q.y>0.?f.y:1.-f.y)+.002; k/=.002+abs(e-z)/z; s+=texture(t,u)*k;w+=k;} return s/w;}
vec3 film(vec3 x){return (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);}
void main(){
  float d=texture(tDepth,vUv).r,z=lin(d); vec3 c=texture(tCol,vUv).rgb;
  vec2 px=1./vec2(textureSize(tCol,0)); vec3 nb=(texture(tCol,vUv+vec2(px.x,0)).rgb+texture(tCol,vUv-vec2(px.x,0)).rgb+texture(tCol,vUv+vec2(0,px.y)).rgb+texture(tCol,vUv-vec2(0,px.y)).rgb)*.25; c=max(c+clamp(c-nb,-.25,.25)*.22,0.);
  if(uHasAo>.5&&d<1.){float ao=up(tAo,z).r; float em=smoothstep(1.2,3.5,max(c.r,max(c.g,c.b))); c*=mix(mix(vec3(ao),pow(vec3(ao),vec3(1.0,1.08,.80)),1.),vec3(1.),em);}
  if(uHasVol>.5){vec4 v=up(tVol,z);c=c*v.a+v.rgb;}
  c+=texture(tBloom,vUv).rgb*uBloomK;
  c*=uExp; vec2 q=vUv-.5; c*=1.-uVig*smoothstep(.18,.85,dot(q,q)*2.);
  float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(c,c*uShTint,exp(-l*5.)); c=max(mix(vec3(l),c,uSat),0.);
  vec3 a=film(c); float m=max(c.r,max(c.g,c.b))+1e-5; vec3 h=c/m*film(vec3(m)); c=mix(a,h,.30);   // keep some hue in the highlights
  c=c*uGain+uLift*(1.-c); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.16);
  c+=(hash(gl_FragCoord.xy+fract(uTime2)*61.)-.5)/255.*1.6; o=vec4(c,1.);
}`.replace('float sat(', 'float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}\nfloat sat(');

// ------------------------------------------------------------------ water, falls, particles
export const WATER_VERT = /* glsl */`in float aDepth; out vec3 vW; out vec4 vP; out float vD; uniform mat4 uReflVP; void main(){vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vD=aDepth; vP=uReflVP*w; gl_Position=projectionMatrix*viewMatrix*w;}`;
export const WATER_FRAG = /* glsl */`${COMMON}${SHADOW}${GI}${FOG} in vec3 vW; in vec4 vP; in float vD; layout(location=0) out vec4 o; uniform sampler2D tRefl; uniform float uHasRefl,uInlineFog; uniform vec3 uEye,uDeep,uShallow;
vec2 slope(vec2 p,float t){vec2 e=vec2(.004,0.); vec2 g=vec2(0.); for(int i=0;i<3;i++){float s=i==0?.018:i==1?.052:.14, a=i==0?.55:i==1?.30:.20; vec3 q=vec3(p*s+t*(i==1?vec2(-.010,.014):vec2(.012,.007))*(1.+float(i)*.5),.13*float(i)+t*.010); float n=texture(tNoise,q).r; g+=vec2(texture(tNoise,q+e.xyy).r-n,texture(tNoise,q+e.yxy).r-n)*a;} return g/.004*.030;}
void main(){ vec3 V=uEye-vW; float dist=length(V); V/=dist; float fl=smoothstep(520.,40.,dist); vec2 g=slope(vW.xz,uTime)*mix(.35,1.,fl); vec3 N=normalize(vec3(-g.x,1.,-g.y)); float NoV=sat(dot(N,V)), F=.03+.97*pow(1.-NoV,5.); F=mix(F,F*.8+.12,.6);
  vec3 lp,ld; float vis; giSample(vW+vec3(0,1.6,0),lp,ld,vis); float sh=sunShadow(vW,vec3(0,1,0));
  vec3 R=reflect(-V,N); R.y=abs(R.y)+.01; vec3 rf=skyBase(normalize(R)); if(uHasRefl>.5){vec2 uv=vP.xy/vP.w*.5+.5; vec2 of=g*vec2(.42,.95)*mix(.7,.28,sat(dist/260.)); vec3 a=texture(tRefl,clamp(uv+of,.002,.998)).rgb; a+=texture(tRefl,clamp(uv+of*1.7+vec2(0,.004),.002,.998)).rgb; rf=a*.5;}
  float dp=max(vD,0.); vec3 body=mix(uShallow,uDeep,1.-exp(-dp*.30)); vec3 li=uSunCol*sh*.30+uAmbTop*vis*.8+lp*uLamp*.5; vec3 c=body*li*2.;
  vec3 H=normalize(V+uSunDir); float sp=pow(sat(dot(N,H)),420.)*30.+pow(sat(dot(N,H)),60.)*.7; c=mix(c,rf,F); c+=uSunCol*sp*sh*F*2.2;
  float n1=texture(tNoise,vec3(vW.xz*.11,uTime*.03)).g, n2=texture(tNoise,vec3(vW.xz*.031+3.,uTime*.012)).r; float wv=sin(dp*3.2-uTime*1.25+n2*7.)*.5+.5; float foam=smoothstep(1.7,.0,dp)*smoothstep(.42,.62,n1*.62+wv*.42*smoothstep(1.7,.4,dp))+smoothstep(.35,.0,dp)*.7; foam=sat(foam); c=mix(c,(uSunCol*sh*.5+uAmbTop*1.1*vis+lp*uLamp)*vec3(.86,.94,1.)*.92,foam*.82);
  float al=mix(sat(.42+dp*.42),1.,max(F,foam)); if(uInlineFog>.5){vec4 fg=fogInline(uEye,-V,dist);c=c*fg.a+fg.rgb;} o=vec4(c,al);}`;

export const FALL_VERT = /* glsl */`in vec4 aFall; in vec3 aCol3; out vec2 vUv; out vec4 vF; out vec3 vW,vC; uniform float uTime; void main(){vUv=uv; vF=aFall; vC=aCol3; vec4 w=modelMatrix*vec4(position,1.); w.xyz+=normal*sin(uTime*2.+uv.y*.35+uv.x*3.)*.10*min(1.,uv.y*.1); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w;}`;
export const FALL_FRAG = /* glsl */`${COMMON}${SHADOW}${GI} in vec2 vUv; in vec4 vF; in vec3 vW,vC; layout(location=0) out vec4 o;
void main(){ float t=uTime*vF.z, w=vF.x, y=vUv.y, L=vF.y; float sp=1.+y*.012; float a=texture(tNoise,vec3(vUv.x*w*.10,(y*.018/sp-t*.16),.2)).r, b=texture(tNoise,vec3(vUv.x*w*.33+.4,(y*.055/sp-t*.42),.6)).r, c=texture(tNoise,vec3(vUv.x*w*.9,(y*.12-t*.9),.9)).g; float edge=smoothstep(0.,.16,vUv.x)*smoothstep(1.,.84,vUv.x); float k=y/L; float s=a*.5+b*.45+c*.18; float dens=smoothstep(.30+.18*k,.72,s*(.55+.55*edge)+.12); float al=dens*edge*mix(.96,.42,smoothstep(.2,1.,k))*smoothstep(0.,.012,k+.002)*smoothstep(1.,.86,k);
  float sh=sunShadow1(vW); vec3 lp,ld; float v; giSample(vW,lp,ld,v); vec3 V=normalize(cameraPosition-vW); float bk=pow(sat(dot(-V,uSunDir)*.5+.5),3.); vec3 li=uSunCol*sh*(.32+.55*bk)+uAmbTop*(.5+.5*v)*1.1+lp*uLamp*.7; vec3 col=mix(vC*.62,vec3(1.),smoothstep(.35,.8,s))*li; col+=vC*uCrystal*.05; o=vec4(col*al,al);}`;

export const GLOW_VERT = /* glsl */`uniform float uTime,uLamp,uAspect; uniform vec3 uEye; in vec4 iPos,iCol,iPar; out vec2 vUv; out vec3 vC; flat out float vK; ${''}
// iPos xyz + size, iCol rgb + strength, iPar: kind(0 halo,1 mote,2 ember/fire,3 sky lantern), seed, radius, rise
void main(){ vUv=uv*2.-1.; vK=iPar.x; float s=iPar.y, t=uTime; vec3 p=iPos.xyz; float sz=iPos.w, k=iCol.a; 
  if(iPar.x<.5){float d=distance(uEye,p); k*=uLamp*(.90+.10*sin(t*(5.+s*4.)+s*60.)*step(.05,iPar.w)); sz*=1.+d*.0045; k*=smoothstep(1.2,7.,d)*mix(1.,.55,smoothstep(80.,500.,d));}
  else if(iPar.x<1.5){float life=fract(t*.045*(.6+s)+s*7.); vec3 o=vec3(sin(t*.31*(1.+s)+s*40.),0.,cos(t*.27*(1.+s)+s*71.)); vec3 b=vec3(fract(s*91.7)-.5,fract(s*37.3)-.5,fract(s*57.1)-.5)*2.; p+=b*iPar.z+o*iPar.z*.28+vec3(0.,life*iPar.w*6.-iPar.w*3.,0.); k*=smoothstep(0.,.2,life)*smoothstep(1.,.7,life)*(.45+.55*sin(t*2.3*(1.+s)+s*50.)); k*=mix(.55,1.,uLamp);}
  else if(iPar.x<2.5){float life=fract(t*(.7+.5*fract(s*13.))+s); vec3 b=vec3(sin(s*71.+t*3.),0.,cos(s*53.+t*2.6)); p+=b*iPar.z*.30*(1.-life*.6)+vec3(0.,life*iPar.w,0.); sz*=(1.-life*.75)*(.7+.6*fract(s*31.)); k*=smoothstep(0.,.12,life)*(1.-life);}
  else {float c=fract(t*.0038*(.7+.6*s)+s); p.y+=c*iPar.w; p.x+=sin(t*.06+s*31.)*26.+c*40.; p.z+=cos(t*.05+s*17.)*20.; k*=smoothstep(0.,.04,c)*smoothstep(1.,.8,c)*uLamp*(.85+.15*sin(t*3.+s*80.));}
  vC=iCol.rgb*k; vec4 v=viewMatrix*vec4(p,1.); v.xy+=vUv*sz; if(iPar.x<.5)v.xyz+=normalize(-v.xyz)*min(1.2,sz*.5); gl_Position=projectionMatrix*v; if(k<.002)gl_Position=vec4(2.,2.,2.,1.);}`;
export const GLOW_FRAG = /* glsl */`in vec2 vUv; in vec3 vC; flat in float vK; layout(location=0) out vec4 o; void main(){float r=length(vUv); float a; if(vK<.5)a=pow(max(0.,1.-r),3.)*.5+exp(-r*r*26.)*.9; else if(vK<1.5)a=exp(-r*r*14.)*2.4+pow(max(0.,1.-r),3.)*.5; else if(vK<2.5)a=pow(max(0.,1.-r),1.6)*1.1; else {vec2 q=vUv*vec2(1.25,1.); float b=smoothstep(.36,.26,length(q*vec2(1.,.8))); a=b*(1.4-vUv.y*1.6)*1.5+pow(max(0.,1.-r),3.)*.55;} o=vec4(vC*a,0.);}`;

export const PUFF_VERT = /* glsl */`uniform float uTime; in vec4 iPos,iCol,iPar; out vec2 vUv; out vec4 vC; out vec3 vW; flat out float vS; // iPar: kind(0 smoke,1 mist), seed, rate, spread
void main(){ vUv=uv*2.-1.; float s=iPar.y,t=uTime; vec3 p=iPos.xyz; float sz=iPos.w,k=iCol.a; float life=fract(t*(iPar.x<.5?.07:.16)*iPar.z+s); if(iPar.x<.5){p+=vec3(life*life*9.+sin(s*40.+t*.3)*life*1.2,life*11.,life*life*3.+cos(s*33.+t*.2)*life)*sz*.55; sz*=.45+life*2.3; k*=smoothstep(0.,.1,life)*pow(1.-life,1.4);} else {float a=s*43.; p+=vec3(cos(a),0.,sin(a))*iPar.w*(.3+life*.9)+vec3(0.,life*sz*.55,0.); sz*=.6+life*1.1; k*=smoothstep(0.,.2,life)*(1.-life);}
  vS=s; vC=vec4(iCol.rgb,k); vW=p; vec4 v=viewMatrix*vec4(p,1.); float r=s*20.+t*.05; vec2 q=vUv; q=vec2(q.x*cos(r)-q.y*sin(r),q.x*sin(r)+q.y*cos(r)); v.xy+=q*sz; gl_Position=projectionMatrix*v;}`;
export const PUFF_FRAG = /* glsl */`${COMMON}${GI}${SHADOW} in vec2 vUv; in vec4 vC; in vec3 vW; flat in float vS; layout(location=0) out vec4 o; void main(){float r=length(vUv); if(r>1.)discard; float n=texture(tNoise,vec3(vUv*.16+vS*7.,vS+uTime*.012)).g; float a=smoothstep(1.,.2,r+(.5-n)*1.0)*vC.a; vec3 lp,ld; float v; giSample(vW,lp,ld,v); float sh=sunShadow1(vW); vec3 c=vC.rgb*(uSunCol*sh*.30*(.7+.3*vUv.y)+uAmbTop*.75+uAmbHor*.35+lp*uLamp*.8); o=vec4(c*a,a);}`;
export const BEAM_FRAG = /* glsl */`${COMMON} in vec2 vUv; in vec3 vW; uniform vec3 uCol; uniform float uK; layout(location=0) out vec4 o; void main(){float n=texture(tNoise,vec3(vUv.x*.6+uTime*.01,vUv.y*.22-uTime*.02,.4)).r; float a=pow(1.-vUv.y,1.4)*(.35+n)*uK*uCrystal; vec3 V=normalize(cameraPosition-vW); o=vec4(uCol*a,0.);}`;
