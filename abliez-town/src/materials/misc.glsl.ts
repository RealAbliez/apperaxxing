/** window, street, water, foliage and cloth buckets */
export const WINDOW_FRAG = /* glsl */`
/* beads of rain. returns xy = slope, z = coverage */
vec3 beads(vec2 p,float cell,float dens,float sd){vec2 q=p/cell,i=floor(q);vec3 r=vec3(hash22(i+sd),hash12(i*1.7+sd));vec2 c=.25+.5*r.xy,d=(fract(q)-c);float R=.10+.20*r.z*r.z;d.y*=.82;float l=length(d)/R;float on=step(hash12(i*2.3+sd+4.),dens);if(l>1.)return vec3(0.);float z=sqrt(max(0.,1.-l*l));return vec3(d/R*(.5+.9*l),1.)*on*smoothstep(1.,.86,l);}
/* drops that creep, stop and run, leaving a clean track */
vec4 runs(vec2 p,float t,float sd){float w=.055;float i=floor(p.x/w);vec3 r=hash32(vec2(i,sd));float x=(p.x/w-i-.5)*w;float per=5.+7.*r.x;float tt=t/per+r.y;float n=floor(tt),a=tt-n;float s=hash12(vec2(i+n*7.,sd));float y=1.9*(1.-(a+.06*sin(a*31.+r.z*9.)))+.1-0.;y=mix(p.y+9.,y*1.15,step(s,.45));float cx=.30*w*sin(p.y*(9.+9.*r.z)+s*30.)+.10*w*sin(p.y*41.);float d=x-cx;float R=.0052*(.7+.6*r.z);vec2 q=vec2(d,(p.y-y)*.72);float l=length(q)/R;vec4 o=vec4(0.);if(l<1.)o=vec4(q/R*1.2,1.,0.);float tr=smoothstep(R*.8,R*.45,abs(d))*step(y,p.y)*smoothstep(1.3,.1,p.y-y);o.w=tr;float br=fract(p.y*28.+s*7.);if(l>1.&&tr>.3&&br<.32){vec2 q2=vec2(d,(br-.16)/28.);float l2=length(q2)/(R*.45);if(l2<1.)o=vec4(q2/(R*.45),1.,tr);}return o;}
void main(){
  vec3 N=normalize(vNrm);vec2 uv=vUv,sz=max(vAux.xy,vec2(.1));float px=max(length(dFdx(vWorld)),length(dFdy(vWorld)));mat3 F=tbn(N,vWorld,uv);float sd=floor(vAux.z*16.)+vInst*193.,bri=vAux.w;vec3 h=hash32(vec2(sd,1.)),h2=hash32(vec2(sd,2.)),h3=hash32(vec2(sd,3.));
  vec3 rd=normalize(vWorld-cameraPosition),r=vec3(dot(rd,F[0]),dot(rd,F[1]),max(-dot(rd,N),.05));int ty=int(vMat.y+.5);if(ty>15)ty=int(hash11(sd+5.)*15.99);
  Room R;R.seed=sd*1.7+3.;R.type=ty;R.col=lampColour(ty==9?.1:ty==5?.9:h.x)*toLin(vTint.rgb);R.lev=bri*(1.1+1.6*h.y);R.lev*=ty==14?.55:ty==4?.8:ty==5||ty==7||ty==12?1.25:1.;
  float D=max(1.2,vMat.x*.1);bool tall=sz.y>1.9;float w=max(sz.x+.7,2.7+1.4*h.z),H=max(sz.y+(tall?.35:1.15),2.55);if(ty==6){w=max(sz.x+.2,1.7);D=max(D,9.);}if(ty==8)D=2.4;R.s=vec3(w,H,D);vec2 off=vec2((w-sz.x)*mix(.15,.85,h2.x),tall?.06:min(.92,H-sz.y-.25));
  float near=smoothstep(.010,.0025,px),e4=min(min(uv.x,sz.x-uv.x),min(uv.y,sz.y-uv.y));vec4 G=texture(uNoise,uv*.71+sd*.137),G2=texture(uNoise,uv*2.9+sd*.31);
  /* water on the outside, breath on the inside */
  vec3 b=vec3(0.);float track=0.;if(near>.01){b=beads(uv,.021,.42,sd);vec3 b2=beads(uv+3.1,.011,.55,sd+7.);b=b2.z>.0?b2:b;b=b.z>0.?b:vec3(0.);vec4 rn=runs(uv,uTime+h3.x*50.,sd);track=rn.w;b*=1.-track;if(rn.z>0.)b=rn.xyz;b*=near;}
  float steam=ty==1||ty==12||ty==10||ty==9?1.:ty==4||ty==2?.6:.3;float fog=smoothstep(.62,.25,e4/(.05+.30*steam*(.35+.65*smoothstep(sz.y,.0,uv.y)))*.5+.55*(G.r-.42)+.18*(G2.g-.5));fog=max(fog,steam*.55*smoothstep(.45,.62,G.r+.25*smoothstep(sz.y*.8,0.,uv.y)-.1))*(steam<.4?.55:.88);fog*=1.-.8*track;fog=clamp(fog*(1.-.6*b.z),0.,.92);
  vec3 dir=r;dir.xy+=-b.xy*1.15*b.z+(G.rg-.5)*.018;dir=normalize(dir);vec3 o=vec3(uv+off,0.);
  vec3 room=vec3(0.);if(R.lev>.001)room=roomTrace(o,dir,R,1.);vec3 avg=R.col*R.lev*(.30+.30*uv.y/sz.y);
  /* curtains, nets, blinds, a hung sheet */
  float ct=h2.z;vec2 a=uv+r.xy/r.z*.09;float cm=0.;vec3 cc=vec3(.6),cE=vec3(0.);bool openly=ty==4||ty==7||ty==12||ty==5&&ct>.4||ty==9||ty==3||ty==8||ty==6;
  if(!openly&&R.lev>.0){float x=a.x/sz.x;float lam=.085+.05*h3.x;float ph=a.x/lam+.35*sin(a.x*7.+h3.y*20.)+.10*sin(a.y*2.3+a.x*3.);float gather=1.;
    if(ct<.52){float op=mix(.13,.44,h3.y),lx=x+.010*sin(a.y*4.+h3.z*9.)+.018*(1.-a.y/sz.y)*(h3.z-.5);float L_=op*(h3.x<.7?1.:.25),Rr=1.-op*(h3.x>.3?1.:.25);cm=max(1.-smoothstep(L_-.004,L_+.004,lx),smoothstep(Rr-.004,Rr+.004,lx));gather=1.6;ph*=1.5;}
    else if(ct<.64){cm=1.;}
    else if(ct<.76){float dn=mix(.25,.9,h3.y);float in2=step(sz.y*(1.-dn),a.y);float s=fract(a.y/.034);float gap=smoothstep(.62,.70,s)*mix(1.,.5,smoothstep(.004,.012,px));cm=in2*(1.-gap);ph=0.;cc=vec3(.62,.55,.43)*(.55+.6*s);}
    else if(ct<.84){cm=.62;gather=.8;cc=vec3(.80,.74,.62);}
    vec3 cb=h3.z<.30?vec3(.62,.44,.24):h3.z<.5?vec3(.52,.17,.09):h3.z<.68?vec3(.34,.36,.22):h3.z<.84?vec3(.62,.54,.40):vec3(.40,.27,.18);if(ct<.64)cc=cb*(1.+.35*step(.5,fract(a.x*0.+a.y*2.6+h3.x))*step(.8,h3.x));
    float f=.5+.5*sin(ph*6.2832),f2=.5+.5*sin(ph*6.2832+1.1);float hem=smoothstep(.0,.05,a.y);float lampd=length((a-sz*vec2(.35+.4*h.y,.85))*vec2(1.,.8));cE=cc*R.col*R.lev*(.20+.62*f*f)*(1.15/(.75+lampd*lampd*.9)+.12)*mix(.75,1.,hem)*(ct>.76?.9:.62)*(.92+.16*G2.a);cE=mix(cE,cE*vec3(1.,.82,.62),.35*(1.-f2));}
  room=mix(room,cE,cm);
  float grime=smoothstep(.10,.0,e4-.06*G.g)*.75+.35*smoothstep(.55,.75,G.g)*smoothstep(.0,.6,1.-uv.y/sz.y)+.12*G2.r;grime=clamp(grime*.8,0.,.85);
  vec3 LP=lampPos(R,o,vec3(1.5));vec2 lq=LP.xy-r.xy/r.z*LP.z-off-uv;float glow=exp(-dot(lq,lq)*7.)*.9+exp(-dot(lq,lq)*60.)*1.6;vec3 col=mix(room,avg*.58+room*.12+R.col*R.lev*glow*(1.-cm*.8),fog);float cosv=clamp(r.z,0.,1.),fres=.04+.96*pow(1.-cosv,5.);
  /* each bead is a tiny wide lens: it holds an upside-down view, dark at the rim, with a spark of the lamp */
  float bz=b.z*near;col=mix(col,col*.75+avg*.38*clamp(.55-b.y*.8,0.,1.),bz);col*=1.-.55*bz*smoothstep(.55,1.05,length(b.xy));
  col*=(1.-.72*grime)*(1.-fres)*.92;vec3 alb=mix(vec3(.008,.009,.010),vec3(.07,.062,.050),grime);alb=mix(alb,vec3(.055),fog*.35);float ro=mix(.04+.05*G2.g,.34,grime*grime);ro=mix(ro,.05,bz);
  vec3 n=normalize(vec3((G.rg-.5)*.035+(h.xy-.5)*.02+b.xy*.55*bz,1.));writeG(alb,ro,F*n,0.,col,0.);
}`;
export const STREET_FRAG = /* glsl */`
float iv2(float d,float w){return clamp(.5-d/w,0.,1.);}
void main(){
  vec3 N=normalize(vNrm);int id=int(vMat.x+.5);vec2 uv=vUv,x=vWorld.xz;vec2 dx=dFdx(uv),dy=dFdy(uv);float px=max(length(dFdx(vWorld)),length(dFdy(vWorld)));mat3 F=tbn(N,vWorld,uv);float near=smoothstep(.012,.003,px);
  vec4 A=texture(uNoise,x*.031+.4),B=texture(uNoise,x*.127+.17),C=texture(uNoise,x*.71),E=texture(uNoise,x*3.1);
  Smp m=matSample(id,uv,dx,dy);vec3 alb=applyTint(id,m.alb,vTint.rgb);float ro=m.ro,h=m.h;vec2 n=m.n;float metal=0.;float gr=vMat.z/255.,vao=vMat.w/255.;
  /* repairs: rectangular concrete and setts let into the deck, with sunk or proud edges */
  vec2 pc=floor(x/vec2(4.3,5.9)+.3*A.rg);vec3 pr=hash32(pc+11.);vec2 pf=(fract(x/vec2(4.3,5.9)+.3*A.rg)-.5)*vec2(4.3,5.9);float pa=(pr.y-.5)*.44;pf=mat2(cos(pa),-sin(pa),sin(pa),cos(pa))*pf;float pe=max(abs(pf.x)-(.5+1.1*pr.x),abs(pf.y)-(.4+1.5*pr.y))+.20*(C.g-.5)+.16*(B.b-.5)+.035*(E.g-.5);/* set in crooked and broken at the rim: seen from a low camera a straight edge ruled a line across the wet street */float hDeck=h,hPatch=h;float patchM=step(pr.z,.30)*iv2(pe,max(px,.004));float lip=step(pr.z,.30)*iv2(abs(pe)-.014,max(px,.006));
  if(patchM>.01){Smp k=matSample(pr.z<.17?0:17,uv+pr.xy*9.,dx,dy);vec3 ka=k.alb*(pr.z<.17?.72:.62);alb=mix(alb,ka,patchM);hPatch=k.h*.45+.30;h=mix(h,hPatch,patchM);n=mix(n,k.n*.6,patchM);ro=mix(ro,k.ro,patchM);}
  alb*=1.-.65*lip;h-=.22*lip;
  /* iron covers and grated gullies */
  vec2 mc=floor(x/6.7);vec3 mr=hash32(mc+3.);vec2 mp=(fract(x/6.7)-.25-.5*mr.xy)*6.7;float iron=0.,hole=0.;if(mr.z<.34){float l=length(mp);iron=iv2(l-.34,max(px,.004));float ring=iv2(abs(l-.352)-.010,max(px,.004));vec2 q=fract(mp/.052)-.5;float stud=smoothstep(.40,.30,max(abs(q.x),abs(q.y)))*step(l,.29);n=mix(n,(q*step(.26,max(abs(q.x),abs(q.y)))*step(l,.30))*1.3*near,iron);h=mix(h,.40+.30*stud,iron)-ring*.4;alb*=1.-.8*ring;}
  else if(mr.z<.52){vec2 gsz=vec2(.24,.40);float d=bx(mp,vec2(0.),gsz);iron=iv2(d,max(px,.004));float s=abs(fract(mp.y/.05)-.5)*.05-.014;float sl=iv2(s,max(px,.004))*iv2(abs(mp.x)-.20,max(px,.004))*step(abs(mp.y),.36);hole=sl*iron*mix(1.,.55,smoothstep(.01,.03,px));h=mix(h,.55,iron);}
  if(iron>.01){vec3 ic=mix(vec3(.105,.082,.064),vec3(.15,.066,.032),smoothstep(.42,.62,C.r*.5+E.r*.5));alb=mix(alb,ic,iron);ro=mix(ro,.42+.3*E.g,iron);metal=iron*.35;}
  /* grit in the low places, tyre and foot wear down the middle of things */
  float grit=smoothstep(.52,.68,B.g*.5+C.g*.3+.25*(1.-h));alb=mix(alb,vec3(.050,.041,.031)*(.5+E.a),grit*.55*(.4+gr));
  /* standing water: large dips, small dips, and the texture's own relief decide the shoreline */
  float bed=(A.r-.5)*1.35+(B.r-.5)*.85+(C.r-.5)*.30+(mix(mix(hDeck,hPatch,step(pr.z,.30)*smoothstep(.16,-.16,pe)),h,iron)-.45)*.34+(E.r-.5)*.05;/* water does not stop at the rim of a repair: the step is spread over a hand or two */float film=clamp(vAux.x,0.,1.);float level=mix(-.52,.40,film);float depth=level-bed-iron*.02*0.;float pud=smoothstep(.0,.018+px*.6,depth);float isle=smoothstep(-.34,-.62,depth+.16*(C.r-.5)-.10*(h-.45))*(1.-.75*film);float damp=1.-.8*isle;  /* it never stops raining: dry-ish islands are rare and small */
  float skin=(1.-isle)*mix(1.,smoothstep(1.06,.60,h+.22*(E.g-.5)+.22*smoothstep(-.05,-.45,depth)),near*.8+.2);  /* film sits between the stones; crowns stand proud */
  /* rubbish */
  vec3 lc=vec3(0.);float lit=0.;vec2 ln=vec2(0.);if(px<.05){for(int i=0;i<2;i++){float cs=i==0?.62:.23;vec2 q=x/cs+float(i)*13.7,ci=floor(q);vec3 r=hash32(ci+float(i)*31.),r2=hash32(ci*1.3+7.);float clump=smoothstep(.45,.70,B.g+.25*(A.g-.5));if(r.z>(i==0?.012+.055*clump:.06+.22*clump))continue;vec2 d=(fract(q)-.25-.5*r.xy)*cs;float an=r2.x*6.283;d=mat2(cos(an),-sin(an),sin(an),cos(an))*d;float s;vec3 c;
      if(i==0){vec2 hs=vec2(.045+.05*r2.y,.03+.035*r2.z);d+=(C.ga-.5)*.035+(B.gr-.5)*.05;/* soaked and trodden: no clean corners */s=bx(d,vec2(0.),hs*vec2(.8,.7))+.012*(E.g-.5);c=mix(vec3(.155,.135,.10),r2.y<.4?vec3(.13,.042,.028):vec3(.11,.105,.09),step(.5,r2.z))*(.45+.9*E.r);c*=.45+.55*smoothstep(.0,.02,abs(d.x-.01+.4*(C.r-.5)*.1));}
      else if(r2.y<.6){float L=.030+.022*r2.z;float wv=L*.42*sqrt(max(0.,1.-pow(d.x/L,2.)))*(1.-.35*d.x/L);s=max(abs(d.y)-wv,abs(d.x)-L);c=mix(vec3(.085,.060,.022),vec3(.13,.052,.020),r2.x);c*=1.-.5*smoothstep(.003,.0,abs(d.y));}
      else if(r2.y<.8){s=length(d)-.013;c=vec3(.35,.33,.30)*step(.009,length(d))+vec3(.20,.05,.035)*step(length(d),.009);}
      else{s=bx(d,vec2(0.),vec2(.034,.0035));c=vec3(.36,.32,.25);}
      float v=iv2(s,max(px,.0015));if(v>lit){lit=v;lc=c;ln=d*6.;}}}
  /* put together */
  float por=MPR[id].z;alb*=mix(1.,mix(1.,.36,por),damp);alb=mix(alb,alb*vec3(.55,.56,.52),pud*smoothstep(0.,.25,depth));alb*=1.-.94*hole;
  float rf=clamp(mix(.150,.330,smoothstep(.0,-.38,depth))+.13*(C.g-.5)+.12*(E.r-.5)*near+.13*(B.r-.5),.08,.44);float r2=mix(clamp(ro*.68,.36,.66),rf,skin);float rp=.030+.020*smoothstep(.12,.0,depth);r2=mix(r2,rp,pud);
  float amt=pud*smoothstep(.0,.05,depth)*mix(.35,1.,smoothstep(.40,.62,B.a*.0+A.g));vec3 rn=vec3(0,1,0);if(pud>.01&&px<.07)rn=rippleNormal(x,uTime,amt*1.05*(1.-.6*smoothstep(.02,.07,px)));
  /* the film follows the hand-width unevenness of the deck: that is what breaks a lamp's streak into pieces */
  vec2 wob=((C.gb-.5)*.095+(texture(uNoise,x*1.55+.6).rg-.5)*.070)*mix(1.,.35,smoothstep(.01,.06,px));vec2 nn=(n*mix(1.,.20,skin)+wob)*(1.-pud);if(lit>0.){float fl=mix(1.,.75,pud);alb=mix(alb,lc*mix(1.,.6,damp),lit*fl);r2=mix(r2,.34+.3*E.g,lit*fl);nn=mix(nn,ln*.25,lit);pud*=1.-lit*.8;skin*=1.-lit;}
  vec3 nw=normalize(F*normalize(vec3(nn,1.)));nw=normalize(nw+vec3(rn.x,0.,rn.z)*pud);
  float mir=clamp(max(pud,.25+.75*skin),0.,1.)*(1.-.9*hole);
  /* the faintest oil: only at low angles, only near the gullies, never a rainbow */
  float oil=pud*smoothstep(.62,.74,B.r*.5+C.r*.5)*.012;alb+=oil*vec3(1.,.8,.55)*(.5+.5*sin(C.r*40.+B.g*20.));
  r2=mix(r2,clamp(r2+.10,0.,1.),smoothstep(.03,.25,px)*(1.-pud));writeG(alb*mix(1.,m.ao,.5)*vao,r2,nw,metal*(1.-pud),vec3(0.),mir);
}`;
export const WATER_FRAG = /* glsl */`
void main(){vec2 x=vWorld.xz;float px=max(length(dFdx(vWorld)),length(dFdy(vWorld)));float t=uTime;vec2 g=vec2(0.);
  for(int i=0;i<5;i++){float f=float(i),a=1.9+f*1.17,l=3.1*pow(.52,f),k=6.2832/l;vec2 d=vec2(cos(a),sin(a));float s=k*dot(d,x)+t*sqrt(9.81*k)*.55+f*2.1;g+=d*cos(s)*.011*pow(1.12,f)*smoothstep(l*.6,l*.12,px);}
  g+=(texture(uNoise,x*.11+t*.006).rg-.5)*.030+(texture(uNoise,x*.47-t*.011).rg-.5)*.020*smoothstep(.2,.04,px);vec3 n=normalize(vec3(-g.x,1.,-g.y));if(px<.09){vec3 r=rippleNormal(x,t,.85*(1.-smoothstep(.03,.09,px)));n=normalize(n+vec3(r.x,0.,r.z));}
  float scum=smoothstep(.63,.74,texture(uNoise,x*.05+.3).r*.6+texture(uNoise,x*.9+n.xz*.5).g*.4);vec3 alb=mix(vec3(.0035,.0060,.0058),vec3(.030,.030,.020),scum*.6);
  writeG(alb*mix(vec3(1.),toLin(vTint.rgb),.5),.045+.25*scum,n,0.,vec3(0.),1.-.35*scum);}`;
/** aMat.y picks the leaf: 0 broad, 1 blade, 2 fern, 3 round, 4 heart/ivy. uv.y runs from stalk to tip */
const LEAF = /* glsl */`
float leaf(vec2 u,int s,float sd){float x=abs(u.x-.5)*2.,y=u.y;float w;if(s==1)w=.55*pow(max(0.,1.-y),.7)*smoothstep(0.,.06,y)+.1*(1.-y);else if(s==2){float n=9.;float k=fract(y*n-x*1.6);w=(.95*sin(3.1416*pow(y,.75)))*(.35+.65*smoothstep(.0,.25,k)*smoothstep(1.,.55,k));w=max(w,.05*(1.-y));}else if(s==3)w=sqrt(max(0.,1.-pow(y*2.-1.,2.)));else if(s==4)w=min(1.,1.25*pow(max(0.,1.-y),.62)*smoothstep(-.02,.22,y)+.0)*(.88+.12*sin(y*16.));else w=.98*pow(sin(3.1416*pow(clamp(y,0.,1.),.78)),.85);return w-x;}
`;
export const FOLIAGE_VERT = /* glsl */`
vec3 bend(vec3 p,vec3 n){float s=aAux.y,ph=aAux.x*6.2832+dot(p.xz,vec2(.35,.27));float k=(1.-s)*uv.y*uv.y;float g=.5+.5*sin(uTime*.55+ph*.7);p+=n*k*.09*(sin(uTime*2.1+ph)*.6+sin(uTime*5.3+ph*2.3)*.25+g*.35);p.y-=k*.035*(1.+.6*sin(uTime*1.3+ph*1.7));/* a raindrop knocks a leaf now and then */float c=uTime*.45+aAux.z*7.3;float a=fract(c);if(fract(sin(floor(c)*12.99+aAux.z*78.2)*43758.5)<.35)p.y-=k*.05*exp(-a*7.)*cos(a*38.);return p;}
`;
export const FOLIAGE_FRAG = LEAF + /* glsl */`
void main(){int s=int(vMat.y+.5);float sd=vAux.z,m=leaf(vUv,s,sd);if(m<0.)discard;vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;float x=vUv.x-.5,h=hash11(floor(sd*97.)+3.),h2=hash11(floor(sd*57.)+9.);bool nat=lum(vTint.rgb)>.98;
  vec3 a=nat?mix(mix(vec3(.030,.052,.016),vec3(.062,.085,.022),h),vec3(.095,.080,.022),step(.88,h2)):toLin(vTint.rgb)*mix(.6,1.25,h);float vein=smoothstep(.030,.008,abs(x));float sv=abs(fract(vUv.y*7.-abs(x)*4.)-.5);vein=max(vein,smoothstep(.10,.02,sv)*.45);a*=1.+.55*vein;a=mix(a,vec3(.11,.070,.026),smoothstep(.10,.0,m)*step(.55,h2)*.8);a=mix(a,a*.45,smoothstep(.6,.8,texture(uNoise,vUv*.7+sd).r)*.6);
  if(!gl_FrontFacing)a=a*.8+.012;N=normalize(N+(texture(uNoise,vUv*.9+sd).gar-.5)*.16);float wet=smoothstep(.35,.65,texture(uNoise,vUv*1.3+sd*3.).g);writeG(a*(vMat.w/255.),mix(.46,.17,wet*(gl_FrontFacing?1.:.3)),N,-.45,vec3(0.),0.);}`;
export const FOLIAGE_DEPTH = LEAF + /* glsl */`void main(){if(leaf(vUv,int(vMat.y+.5),vAux.z)<0.)discard;}`;
/** aAux: phase, amplitude (m), seed, pinned edge: 0 top, 1 left, 2 top corners, 3 all round (awning, tarp roof), 4 top and bottom. aMat.y pattern: 0 plain, 1 stripes, 2 broad band, 3 check, 4 printed Tidemark-like bars, +8 = stiff folds */
const DRAPE = /* glsl */`
float clothD(vec2 u,vec4 a,float t){int pin=int(a.w+.5);float w=pin==0?pow(1.-u.y,1.25):pin==1?pow(u.x,1.3):pin==2?(1.-u.y)*.7+.55*sin(3.1416*u.x)*u.y+.0:pin==4?sin(3.1416*u.y):sin(3.1416*clamp(u.x,0.,1.))*sin(3.1416*clamp(u.y,0.,1.));float ph=a.x*6.2832+a.z*11.;
  float gust=.55+.45*sin(t*.43+ph)*sin(t*.29+ph*1.7+1.);float d=sin(u.x*5.2+u.y*3.1-t*2.6+ph)*.55+sin(u.x*11.-u.y*4.+t*3.9+ph*2.)*.22+sin(u.x*2.1+t*1.25+ph*.6)*.6;return d*w*a.y*gust;}
float foldD(vec2 u,vec4 a){int pin=int(a.w+.5);float s=a.z*17.;float top=pin==3?0.:1.;float f=sin(u.x*31.+2.2*sin(u.x*7.+s)+u.y*1.3*sin(s*3.))*(.35+.65*smoothstep(1.,.3,u.y));float g=pin==3?sin((u.x+u.y*.35)*17.+s)*.25*exp(-3.*min(u.y,1.-u.y)):0.;return (f*top*.35+g)*.028;}
`;
export const CLOTH_VERT = DRAPE + /* glsl */`
/* a sheet is never a rectangle: it sags between the pegs, the free sides draw in, the hem hangs uneven */
vec3 bend(vec3 p,vec3 n){vec3 q=p+n*(clothD(uv,aAux,uTime)+foldD(uv,aAux));float k=1.-smoothstep(.5,.8,abs(n.y));
  if(k>0.&&aAux.w<2.5&&(aAux.w<.5||aAux.w>1.5)){vec3 r=normalize(cross(vec3(0.,1.,0.),n)+vec3(1e-5,0.,0.));float a=.018+.9*aAux.y,s=aAux.z*17.3;float dn=1.-uv.y;float pegs=aAux.w>1.5?1.:3.;float sag=abs(sin(3.14159*uv.x*pegs))*(aAux.w>1.5?1.6:.55);
    q.y-=k*a*(sag*(.35+.65*uv.y)+dn*(1.1*sin(uv.x*5.1+s)+.5*sin(uv.x*11.3+s*2.)));q-=r*k*(uv.x-.5)*2.*a*(1.1*sin(2.4*dn)+.35*sin(dn*7.+s));}
  return q;}
`;
export const CLOTH_FRAG = DRAPE + /* glsl */`
void main(){
  vec3 N=normalize(vNrm);float ff=gl_FrontFacing?1.:-1.;vec3 sx=dFdx(vWorld),sy=dFdy(vWorld);float px=max(length(sx),length(sy));vec2 ux=dFdx(vUv),uy=dFdy(vUv);float e=.004;float d0=clothD(vUv,vAux,uTime)+foldD(vUv,vAux);vec2 dg=vec2(clothD(vUv+vec2(e,0.),vAux,uTime)+foldD(vUv+vec2(e,0.),vAux)-d0,clothD(vUv+vec2(0.,e),vAux,uTime)+foldD(vUv+vec2(0.,e),vAux)-d0)/e;
  vec3 r1=cross(sy,N),r2=cross(N,sx);float det=dot(sx,r1);vec3 grad=sign(det)*(dot(dg,ux)*r1+dot(dg,uy)*r2);vec3 n=normalize(abs(det)*N-grad);
  int id=int(vMat.x+.5),pt=int(vMat.y+.5);float detuv=abs(ux.x*uy.y-ux.y*uy.x);float area=abs(det);float sc=sqrt(area/max(detuv,1e-12));float lo=log2(max(sc,.01)),fl=floor(lo),fw=smoothstep(.3,.7,lo-fl);float s0=exp2(fl+step(1.,fw));vec2 uv=vUv*s0+vAux.z*vec2(3.1,1.7);vec2 dx=ux*s0,dy=uy*s0;Smp m=matSample(id,uv,dx,dy);if(fw>0.&&fw<1.){Smp m2=matSample(id,uv+vUv*s0,dx*2.,dy*2.);m.alb=mix(m.alb,m2.alb,fw);m.n=mix(m.n,m2.n,fw);m.ro=mix(m.ro,m2.ro,fw);m.ao=mix(m.ao,m2.ao,fw);}vec3 T=vTint.rgb;vec3 alb=applyTint(id,m.alb,T);int p=pt&7;vec4 G=texture(uNoise,uv*.37),G2=texture(uNoise,uv*1.9);
  vec3 bone=vec3(.56,.51,.41);if(p==1){float s=step(.5,fract(vUv.x*(3.+floor(3.*hash11(vAux.z+4.)))));alb=mix(alb,bone*m.alb/.62,s);}else if(p==2){float s=step(abs(vUv.y-.22),.10);alb=mix(alb,bone*m.alb/.62,s);}else if(p==3){vec2 c=step(.5,fract(vUv*vec2(9.,12.)));alb*=mix(1.,.45,(c.x+c.y)*.5);}else if(p==4){vec2 c=vUv*vec2(3.,9.);float s=step(.25,fract(c.y))*step(hash12(floor(c)+vAux.z),.7)*step(.12,vUv.x)*step(vUv.x,.88);alb=mix(alb,bone*.9*m.alb/.62,s*.85);}
  float gr=vMat.z/255.;alb*=mix(1.,.55,smoothstep(.45,.72,G.r*.6+G2.g*.4)*gr);alb=mix(alb,alb*vec3(.75,.58,.42),smoothstep(.55,.75,G.g)*gr);float wet=mix(.45,1.,smoothstep(.35,.65,G.b+.4*(1.-vUv.y)));alb*=mix(1.,.62,wet*MPR[id].z);float hem=smoothstep(.018,.008,min(min(vUv.x,1.-vUv.x),min(vUv.y,1.-vUv.y)));alb*=1.-.25*hem;
  mat3 F=tbn(n,vWorld,vUv);n=normalize(F*vec3(m.n*.7,1.))*ff;float ro=mix(m.ro,id==23?.22+.2*G2.r:.62,wet*.7);writeG(alb*mix(1.,m.ao,.5)*(vMat.w/255.),ro,n,id==23?-.42:-.34,vec3(0.),0.);
}`;
