/** Shared GLSL: sampling the texture library without visible repeats, weathering, wetness. */
import { LAYER_M } from './textures';
const f = (x: number) => { const s = String(+x.toFixed(5)); return /[.e]/.test(s) ? s : s + '.'; };
/** [tint mode (0 = natural colour, tint multiplies gently; 1 = painted: tint IS the paint), metal, porosity (how much it darkens when wet), rust runs] , [structure period x, y: random offsets keep courses and ribs in step] */
const P: [number, number, number, number, number, number][] = [
  [0, 0, 0.85, 0.25, 3, 2], [0, 0, 0.8, 0.5, 4, 1], [1, 0, 0.15, 0.8, 64, 64], [0, 0, 0.6, 0.5, 64, 64], [1, 0.0, 0.15, 0.9, 16, 3], [0, 1, 0.1, 0.7, 64, 64], [0, 0, 0.5, 0.05, 2, 2], [0, 0, 0, 0.05, 32, 1],
  [1, 0, 0.1, 0.25, 8, 8], [0, 0, 0.8, 0.15, 8, 12], [1, 0, 0.7, 0.3, 12, 18], [0, 0, 0.8, 0.2, 64, 8], [1, 0, 0.05, 0.1, 64, 64], [0, 0, 0.3, 0, 64, 64], [1, 0, 0.7, 0, 50, 50], [1, 0, 0.2, 1, 10, 4],
  [0, 0, 0.25, 0.25, 6, 6], [0, 0, 0.75, 0, 64, 64], [0, 0, 0.7, 0, 64, 64], [0, 0, 0.6, 0.1, 64, 64], [0, 1, 0.05, 0.05, 64, 64], [1, 0, 0.05, 0.1, 64, 64], [0, 0, 0.1, 0, 64, 64], [1, 0, 0.2, 0.05, 4, 4]];
export const MATLIB_GLSL = /* glsl */`
uniform sampler2DArray uTexA,uTexB;uniform sampler2D uNoise;
const float MPT[24]=float[24](${LAYER_M.map(f).join(',')});
const vec4 MPR[24]=vec4[24](${P.map(p => `vec4(${p.slice(0, 4).map(f).join(',')})`).join(',')});
const vec2 MSN[24]=vec2[24](${P.map(p => `vec2(${p.slice(4).map(f).join(',')})`).join(',')});
struct Smp{vec3 alb;float h;vec2 n;float ro;float ao;};
/* uv in metres. Large soft regions each use a different offset into the tile; regions meet along height contours. 2 fetches in most pixels, 4 on borders */
Smp matSample(int id,vec2 uv,vec2 dx,vec2 dy){
  float s=1./MPT[id];vec2 p=uv*s;dx*=s;dy*=s;vec2 sn=MSN[id];
  float k=textureLod(uNoise,uv*s*.21+float(id)*.137,0.).r*9.,i=floor(k),w=k-i;
  vec2 o0=floor(hash22(vec2(i,float(id)))*sn)/sn,o1=floor(hash22(vec2(i+1.,float(id)))*sn)/sn;
  w=smoothstep(.30,.70,w);vec4 a,b;
  if(w<.03){a=textureGrad(uTexA,vec3(p+o0,id),dx,dy);b=textureGrad(uTexB,vec3(p+o0,id),dx,dy);}
  else if(w>.97){a=textureGrad(uTexA,vec3(p+o1,id),dx,dy);b=textureGrad(uTexB,vec3(p+o1,id),dx,dy);}
  else{vec4 a0=textureGrad(uTexA,vec3(p+o0,id),dx,dy),a1=textureGrad(uTexA,vec3(p+o1,id),dx,dy);w=smoothstep(.35,.65,w+(a1.a-a0.a)*.9);a=mix(a0,a1,w);b=mix(textureGrad(uTexB,vec3(p+o0,id),dx,dy),textureGrad(uTexB,vec3(p+o1,id),dx,dy),w);}
  Smp m;m.alb=a.rgb*a.rgb;m.h=a.a;m.n=(b.rg-.5)*2.;m.ro=b.b;m.ao=b.a;return m;
}
/* paint takes the tint, rust and grout do not: painted layers keep their paint neutral grey, so saturation tells them apart */
vec3 applyTint(int id,vec3 alb,vec3 tint){
  if(MPR[id].x<.5)return alb*mix(tint,vec3(1.),0.);
  float mx=max(alb.r,max(alb.g,alb.b)),mn=min(alb.r,min(alb.g,alb.b));float s=(mx-mn)/max(mx,.001);return mix(toLin(tint)*alb/.70,alb,smoothstep(.22,.55,s));
}
/* running water on a vertical face: x across, y up, metres. returns xy = normal tilt and thickness */
vec3 rivulets(vec2 p,float t,float amount){
  vec3 o=vec3(0.);
  for(int l=0;l<2;l++){float w=l==0?.17:.062;vec2 q=vec2(p.x/w,p.y);float i=floor(q.x);float hh=hash11(i*1.7+float(l)*5.);float seg=q.y*(.31+.4*hh)+hh*9.,sf=fract(seg);vec3 r=hash32(vec2(i,float(l)*7.+floor(seg)));
    if(r.x>amount*(l==0?.50:.62))continue;float cx=.5+.26*sin(q.y*(1.7+3.*r.y)+r.z*40.)*(.35+.65*sin(q.y*5.3+r.y*20.))+.10*sin(q.y*23.+r.z*11.);float d=(q.x-i-cx)*w;float bead=.5+.5*sin(q.y*(9.+12.*r.z)+t*(2.5+5.*r.y)+r.x*90.);bead*=bead;float fade=smoothstep(0.,.12,sf)*smoothstep(1.,.75,sf);float rad=(l==0?.0060:.0036)*(.45+.75*bead)*fade+1e-5;float s=d/rad;float e=exp(-s*s)*fade;
    o.x+=s*e*.8;o.y+=e*(bead-.4)*.10;o.z=max(o.z,e);}
  /* hanging drops between the runs */
  vec2 q=p/.026,i=floor(q);vec3 r=hash32(i+7.);float on=step(r.z,amount*.42);vec2 d=fract(q)-.3-.4*r.xy;d.y*=.8;float R=.10+.16*r.z*2.;float L=length(d)/R;if(on>.5&&L<1.){o.xy+=d/R*(.4+.9*L)*smoothstep(1.,.8,L);o.z=max(o.z,.9);}
  return o;
}
struct Surf{vec3 alb;float ro;vec3 N;float metal;float wet;};
/* flags for the surface bucket (aMat.y), see README */
#define F_SHELTER 1
#define F_SOAKED 2
#define F_CLEAN 4
#define F_ALGAE 8
#define F_ROT90 16
#define F_WORLDUV 32
#define F_SALT 64
/** the whole weathering stack. N geometric normal, uv metres, wear = chamfers, gr = grime 0-1, vao = vertex AO */
/* derivatives come in from outside, so it may be called inside a branch */
Surf weather(int id,vec2 uv,vec2 dx,vec2 dy,float px,mat3 F,vec3 wp,vec3 N,vec3 tint,float wear,float gr,float vao,int fl){
  Surf S;Smp m=matSample(id,uv,dx,dy);vec4 pr=MPR[id];
  float up=N.y,side=1.-abs(up);vec2 hp=abs(N.x)>abs(N.z)?vec2(wp.z,wp.y):vec2(wp.x,wp.y);vec2 mp=abs(up)>.7?wp.xz:hp;
  vec4 M=texture(uNoise,mp*.037+.13),D=texture(uNoise,uv*2.3);          /* macro: 27 m tile. detail: grain finer than the library */
  float near=smoothstep(.012,.002,px),mid=smoothstep(.25,.03,px);
  vec3 alb=applyTint(id,m.alb,tint);float ro=m.ro,ao=m.ao;vec2 n=m.n;
  alb*=1.+(D.g-.5)*.22*near+(M.r-.5)*.55;ro+=(D.r-.5)*.16*near+(M.g-.5)*.18;n+=(D.ga-.5)*.20*near*(id==7||id==21||id==8?.12:1.);
  /* damage comes in clusters: sheltered regions keep their paint and render */
  if(id==2||id==10||id==15){float mx=max(m.alb.r,max(m.alb.g,m.alb.b)),mn=min(m.alb.r,min(m.alb.g,m.alb.b));float sa=smoothstep(.16,.38,(mx-mn)/max(mx,.001));if(id==10)sa=max(sa,smoothstep(.68,.50,m.h));
    float hl=sa*smoothstep(.10,-.06,M.r*.55+M.g*.45-.56+.14*(gr-.5)+.12*wear+.16*(1.-vao));alb=mix(alb,toLin(tint)*(.80+.30*(D.r-.5)),hl);ro=mix(ro,.50+.25*D.g,hl);n*=1.-hl;ao=mix(ao,1.,hl);}
  float metal=pr.y*(1.-smoothstep(.55,.72,ro));bool clean=(fl&F_CLEAN)!=0;
  /* streaks: water leaves the ledge above and carries dirt, then rust, down the face */
  vec4 K=texture(uNoise,vec2(hp.x*.62+M.r*.05,hp.y*.043)),K2=texture(uNoise,vec2(hp.x*2.1,hp.y*.11)+.37);
  float under=smoothstep(.12,.95,1.-vao);vao=1.-pow(1.-vao,1.7); /* builders ramp AO across a whole part; the dark belongs in the last of it */float streak=smoothstep(.50,.74,K.r*.62+K2.r*.38+.22*under)*side;
  float g=gr*(clean?.35:1.);
  float dirt=clamp(g*(.30+1.0*(1.-ao)*1.3+.75*smoothstep(.42,.70,M.g*.6+D.r*.4)*.8+.8*under)-.10,0.,1.);
  alb*=mix(vec3(1.),vec3(.40,.37,.32),dirt*.85);ro=mix(ro,.82,dirt*.6*(1.-pr.y*.3));metal*=1.-dirt*.6;
  alb*=mix(vec3(1.),vec3(.42,.40,.35),streak*g*.85);ro=mix(ro,ro*.8+.18,streak*g);
  float rr=pr.w*g*side*smoothstep(.60,.80,K2.g*.55+K.g*.45+.10*under)*(clean?0.:1.);
  vec3 rustC=mix(vec3(.085,.041,.022),vec3(.180,.082,.035),D.r);alb=mix(alb,rustC*(.55+.8*K2.r),rr*.80);ro=mix(ro,.80,rr*.7);metal*=1.-rr;
  /* worn edges */
  if(wear>.02){float e=wear*(.35+.65*gr),wn=texture(uNoise,uv*.83+.21).r*.55+D.g*.45,ed=e-(.18+1.02*wn),c=mix(smoothstep(.0,.05,ed),.30*e,smoothstep(.008,.04,px)); /* knocks and rubs, never a line drawn along the edge */
    if(id==2||id==4||id==15||id==5||id==3){float inner=smoothstep(.10,.20,ed);vec3 st=mix(mix(alb*.6,vec3(.17,.085,.055),.7),mix(rustC,vec3(.30,.285,.27),.25+.5*D.a),inner);alb=mix(alb,st,c);metal=mix(metal,inner*.75,c);ro=mix(ro,mix(.75,.42,inner),c);}
    else if(id==20){alb=mix(alb,vec3(.68,.48,.21),c);ro=mix(ro,.2,c);metal=mix(metal,1.,c);}
    else{alb=mix(alb,alb*1.55+.018,c*.7);ro=mix(ro,.88,c*.6);}}
  /* life and dust on what faces the sky */
  float sky=smoothstep(.45,.9,up);
  if(!clean&&(sky>.01||(fl&F_ALGAE)!=0)){float al=(fl&F_ALGAE)!=0?1.:.0;float mo=smoothstep(.50,.66,M.r*.45+D.g*.30+.35*(1.-m.h)*.6+.12*g+.10*al)*max(sky*g,al*.9*(.35+.65*streak+.4*under));alb=mix(alb,mix(vec3(.016,.022,.010),vec3(.052,.062,.024),D.g),mo*.85);ro=mix(ro,.92,mo);metal*=1.-mo;n=mix(n,n*.6+(D.ga-.5)*.5,mo);}
  if((fl&F_SALT)!=0){float s=smoothstep(.55,.72,M.g*.5+D.g*.3+.2*K2.r);alb=mix(alb,vec3(.42,.41,.38),s*.55);ro=mix(ro,.9,s*.6);metal*=1.-s;}
  /* wetness */
  float w=(fl&F_SOAKED)!=0?1.:(fl&F_SHELTER)!=0?.10:mix(.62,1.,sky)*(up<-.5?.35:1.);w*=mix(.55,1.,vao);w=clamp(w+(M.b-.4)*.25*side+.18*streak*side,0.,1.);if((fl&F_SHELTER)!=0)w=min(w,.18);
  alb*=mix(1.,mix(1.,.50,pr.z),w);alb=mix(alb,alb*alb/max(lum(alb),.004),w*pr.z*.25);
  float film=clamp(w*1.25-.25,0.,1.);
  /* thin film: pores drink it, so rough spots stay rough; it gathers in runs on walls and in hollows on floors */
  float soak=mix(ro,mix(.34,.16,1.-pr.z)+.22*(m.h-.4)+.18*(D.r-.5),film*mix(.62,.85,1.-pr.z));
  if(side>.5){vec3 rv=vec3(0.);if(near>.01)rv=rivulets(hp+vec2(0.,0.),uTime,film)*near;float runs=max(rv.z,smoothstep(.52,.70,K.r*.5+K2.r*.5)*film*(1.-near*.6));ro=mix(soak,.10+.05*D.r,runs*.85);n=mix(n,n*.35,runs)+rv.xy*vec2(1.,1.)*.8;alb*=1.-.18*runs*pr.z;}
  else{float pool=sky*film*smoothstep(.02,-.10,m.h-.42-.22*(M.r-.3)-.10*(D.r-.5));ro=mix(soak,.05+.05*M.g,pool);n*=1.-.94*pool;alb*=1.-.25*pool*pr.z;}
  /* unresolved relief becomes roughness */
  ro=mix(max(ro,.0),clamp(ro+.12,0.,1.),1.-mid);
  S.alb=clamp(alb*mix(1.,ao,.65)*mix(1.,vao,.8),0.,.9);S.ro=clamp(ro,.045,1.);S.N=normalize(F*vec3(n*mix(1.,.55,film*.5),sqrt(max(.05,1.-dot(n,n)))));S.metal=clamp(metal*(1.-w*.12),0.,1.);S.wet=w;return S;
}
`;
export const SURFACE_FRAG = /* glsl */`
void main(){
  vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;int id=int(vMat.x+.5),fl=int(vMat.y+.5);vec2 uv=vUv+vInst*vec2(17.3,11.9);
  if((fl&F_WORLDUV)!=0){vec3 a=abs(N);uv=a.y>max(a.x,a.z)?vWorld.xz:a.x>a.z?vWorld.zy*vec2(-sign(N.x),1.):vWorld.xy*vec2(sign(N.z),1.);}if((fl&F_ROT90)!=0)uv=uv.yx*vec2(1.,-1.);
  vec2 dx=dFdx(uv),dy=dFdy(uv);float px=max(length(dFdx(vWorld)),length(dFdy(vWorld)));
  Surf s=weather(id,uv,dx,dy,px,tbn(N,vWorld,uv),vWorld,N,vTint.rgb,vTint.a,vMat.z/255.,vMat.w/255.,fl);
  writeG(s.alb,s.ro,s.N,s.metal,vec3(0.),0.);
}`;
