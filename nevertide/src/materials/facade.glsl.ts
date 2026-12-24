/** facade bucket: a wall whose windows, reveals, ledges, sills, pipes, grilles and rooms are all worked out in the shader. */
export const FACADE_FRAG = /* glsl */`
float iv(float a,float b,float x,float w){return clamp((min(x+w*.5,b)-max(x-w*.5,a))/w,0.,1.);} /* box-filtered interval */
float cv(float d,float w){return clamp(.5-d/w,0.,1.);}
struct Win{vec4 r;float d;float fr;vec2 pn;int kind;float pres;int room;float band;float sill;float cur;float grp;float glass;};
/* kind: 0 rectangle, 1 porthole, 2 rounded, 3 loggia (deep balcony with its own back wall), 4 shutter front, 5 blank */
Win winStyle(int st,vec2 c,vec2 cs,float seed,vec3 h,vec3 k){
  Win w;float m=cs.x,H=cs.y;w.r=vec4(m*.5-.6,.92,m*.5+.6,2.42);w.d=.16;w.fr=.055;w.pn=vec2(2,1);w.kind=0;w.pres=1.;w.room=0;w.band=.20;w.sill=1.;w.cur=1.;w.grp=1.;w.glass=1.;
  float t=k.x;
  if(st==0){float hw=min(m*.5-.35,h.x<.7?.62:.95);float cx=m*.5+(hash12(vec2(c.x,seed))-.5)*.25;w.r=vec4(cx-hw,.90,cx+hw,2.36+.12*step(.5,hash11(c.x+seed)));w.pn=vec2(h.x<.7?2.:3.,1.);w.room=t<.40?0:t<.62?2:t<.86?1:t<.95?13:11;}
  else if(st==1){w.r=vec4(-.01,.95,m+.01,2.85);w.d=.10;w.pn=vec2(max(1.,floor(m/1.2+.5)),1);w.fr=.045;w.band=.0;w.sill=0.;w.cur=.45;w.grp=4.;w.room=t<.86?5:11;}
  else if(st==2){w.r=vec4(-.01,.42,m+.01,H+.01);w.d=.035;w.pn=vec2(max(1.,floor(m/1.5+.5)),1);w.fr=.030;w.band=0.;w.sill=0.;w.cur=.35;w.grp=5.;w.room=t<.55?5:t<.85?0:6;}
  else if(st==3){float hw=m*.27;w.r=vec4(m*.5-hw,.16,m*.5+hw,H-.22);w.d=.55;w.pn=vec2(1,1);w.fr=.028;w.band=0.;w.sill=0.;w.cur=.4;w.grp=3.;w.room=t<.7?0:5;}
  else if(st==4){float hw=.36+.42*h.x*min(1.,m/3.2);float cx=m*.5+(h.y-.5)*(m-2.*hw-.5);w.r=vec4(cx-hw,.75+.45*h.z,cx+hw,2.05+.55*k.y);w.d=.12;w.pn=vec2(1.+floor(k.z*2.99),1.+step(.6,h.z));w.pres=step(k.x,.80);w.cur=1.3;w.room=h.x<.35?1:h.x<.6?2:h.x<.85?0:3;w.band=.0;}
  else if(st==5){float big=step(.28,h.x);w.r=vec4(.32,.80,m-.32,H-.45);w.d=.18;w.pn=vec2(floor((m-.64)/.46),floor((H-1.25)/.42));w.fr=.022;w.pres=big;w.cur=0.;w.grp=3.;w.room=t<.55?3:t<.9?11:13;w.band=.28;w.glass=.45;}
  else if(st==6){w.r=vec4(.14,.12,m-.14,H-.42);w.d=1.25;w.kind=3;w.pn=vec2(2,1);w.room=t<.5?0:t<.75?2:1;w.band=.0;w.sill=0.;}
  else if(st==7){float R=.20+.10*step(.75,h.x);w.r=vec4(m*.5-R,1.55-R,m*.5+R,1.55+R);w.d=.10;w.kind=1;w.fr=.045;w.pn=vec2(1);w.room=t<.45?2:t<.8?0:3;w.band=0.;w.sill=0.;w.cur=.7;w.pres=step(k.y,.88);}
  else if(st==8){float hw=.24+.16*h.x;float cx=m*.5+(h.y-.5)*(m-1.3);w.r=vec4(cx-hw,.95+.3*h.z,cx+hw,1.65+.45*k.y);w.d=.07;w.pn=vec2(1.+step(.5,k.z),1);w.pres=step(k.x,.72);w.room=t<.5?0:t<.8?2:1;w.band=.0;w.cur=1.3;}
  else if(st==9){w.kind=5;w.pres=0.;w.band=step(.75,hash11(c.y+seed))*.18;w.sill=0.;w.room=13;w.r=vec4(m*.5-.35,1.3,m*.5+.35,1.8);}
  else if(st==10){w.r=vec4(.16,.10,m-.16,2.85);w.d=.28;w.kind=4;w.pn=vec2(2,1);w.fr=.05;w.room=t<.55?7:t<.72?12:t<.86?15:10;w.band=.0;w.sill=0.;w.cur=0.;}
  else if(st==11){w.r=vec4(m*.5-min(.75,m*.32),-.01,m*.5+min(.75,m*.32),H+.01);w.d=.12;w.pn=vec2(2,3);w.fr=.035;w.room=8;w.band=0.;w.sill=0.;w.cur=0.;}
  else if(st==12){float hw=min(m*.5-.42,.85);w.r=vec4(m*.5-hw,.85,m*.5+hw,2.15);w.d=.14;w.kind=2;w.fr=.05;w.pn=vec2(1);w.room=t<.7?2:0;w.band=0.;w.sill=0.;}
  else if(st==13){w.r=vec4(.05,.18,m-.05,H-.10);w.d=.30;w.kind=6;w.pn=vec2(1);w.room=11;w.band=.18;w.sill=0.;w.cur=0.;w.grp=6.;}
  else if(st==14){w.r=vec4(-.01,.30,m+.01,H-.10);w.d=.05;w.pn=vec2(max(1.,floor(m/.95+.5)),2);w.fr=.028;w.room=9;w.band=.22;w.sill=0.;w.cur=0.;w.grp=4.;}
  else{float hw=.35+.55*h.x;float cx=m*.5+(h.y-.5)*max(0.,m-2.*hw-.3);w.r=vec4(cx-hw,.45+.6*h.z,cx+hw,1.75+.85*k.y);w.d=.14;w.pn=vec2(1.+floor(k.z*2.9),1);w.pres=step(k.x,.86);w.room=h.x<.35?0:h.x<.55?1:h.x<.75?4:3;w.band=.0;w.cur=1.2;w.sill=step(.5,k.z);}
  return w;}
/* measured: mean light of each style averaged over the near view, so the cheap views further off match it */
const float KMID[16]=float[16](.60,.80,.80,.86,1.,.55,.76,1.,.92,1.,.50,.98,.95,1.,.96,.90);
const float KFAR[16]=float[16](.50,.78,.78,.95,.82,.52,.33,1.,.86,1.,.47,1.25,1.2,1.,.97,.96);
void main(){
  vec3 N=normalize(vNrm);int st=int(vMat.y+.5),id=int(vMat.x+.5);vec2 uv=vUv,dx=dFdx(uv),dy=dFdy(uv);float px=max(length(dFdx(vWorld)),length(dFdy(vWorld)));mat3 F=tbn(N,vWorld,uv);vec2 w2=max(abs(dx)+abs(dy),vec2(.0015));
  float seed=floor(vAux.z*8.)+vInst*91.,share=vAux.w;vec2 cs=vAux.xy;if(st==3)cs.x/=max(1.,floor(cs.x/1.5+.5));if(st==13||st==1||st==2)cs.x=max(cs.x,.5);
  vec3 rd=normalize(vWorld-cameraPosition),r=vec3(dot(rd,F[0]),dot(rd,F[1]),max(-dot(rd,N),.05));vec2 k=r.xy/r.z;
  vec2 c=floor(uv/cs),g=uv-c*cs;vec3 h=hash32(c+seed),h2=hash32(c.yx*1.31+seed+71.);Win W=winStyle(st,c,cs,seed,h,h2);
  /* who is home: groups of bays share a room, lit windows gather in clumps */
  float gx=floor(c.x/W.grp);vec2 gk=vec2(gx,c.y)+seed*1.7;vec3 hg=hash32(gk),hg2=hash32(gk*1.7+13.);float clump=vnoise(vec2(gx*W.grp,c.y)*vec2(.23,.31)+seed);float p=share*mix(.35,1.65,smoothstep(.25,.75,clump));if(st==1||st==2)p=share*(hash12(vec2(c.y,seed))<.35?2.3:.45);if(st==11)p=max(share,.55)*1.4;
  float on=step(hg.x,p);vec3 col=st==2||st==3?mix(vec3(1.,.66,.33),vec3(1.,.78,.50),hg.y):lampColour(st==15?hg.y*.68:st==1||st==5||st==13?.4+.6*hg.y:hg.y);float lev=roomLevel(hg.z)*(st==2||st==3?1.25:st==10?2.4:st==11?.75:st==9?.8:1.);
  float tv=step(.985,hg2.x)*on;if(tv>.5){float f=vnoise(vec2(uTime*5.,hg2.y*90.));lev*=.35+.9*f;col=vec3(.80,.76,.70);}
  float idle=(1.-on)*step(.72,hg2.y)*.020;Room R;R.seed=hg2.z*977.+gx;R.type=W.room;R.col=col;R.lev=lev*on+idle;
  vec4 q=W.r;vec2 wc=(q.xy+q.zw)*.5,wh=(q.zw-q.xy)*.5;bool blank=W.pres<.5||W.kind==5;
  /* far away: filtered coverage, one colour per room, then the average of the whole wall. same mean as the near view */
  float far=smoothstep(.16,.30,px);
  float glassFrac=W.kind==1?.785:1.;float mf=1.-min(.6,W.fr*(W.pn.x+1.)/max(.1,2.*wh.x)+W.fr*(W.pn.y+1.)/max(.1,2.*wh.y));float dd=W.kind==3?.62:W.d*.5;vec2 hid=clamp(abs(k)*dd/(2.*wh),0.,.85);float vis=(1.-hid.x)*(1.-hid.y)*mf*glassFrac*W.glass*(W.kind==6?.30:1.)*(W.cur>0.?.88:1.);if(W.kind==4)vis*=.8;
  vec3 eFar=vec3(0.);float covF=0.;
  if(far>.001){covF=blank?0.:iv(q.x,q.z,g.x,w2.x)*iv(q.y,q.w,g.y,w2.y);vec3 cell=R.col*R.lev*vec3(1.,.90,.76)*.54*KFAR[st]*vis;float a=4.*wh.x*wh.y/(cs.x*cs.y);vec3 mean=vec3(1.,.55,.23)*.46*share*.54*KFAR[st]*vis*a*(st==2||st==3?1.25:1.);/* windows smaller than a pixel still come in clumps: blocks of rooms, then whole parts of the tower, mean kept at 1 */
    vec2 fw=max(w2/cs,vec2(1e-3));vec2 g1=vec2(4.,2.),g2=vec2(13.,7.);float b1=hash12(floor((c+floor(hash12(vec2(floor(c.y/g1.y),seed))*4.))/g1)+seed*1.7),b2=hash12(floor(c/g2+seed*.31)+seed*.9+40.);float k1=1.-smoothstep(.6,1.5,max(fw.x/g1.x,fw.y/g1.y)),k2=1.-smoothstep(.6,1.5,max(fw.x/g2.x,fw.y/g2.y));mean*=mix(1.,.08+3.68*b1*b1*b1,k1)*mix(1.,.10+2.70*b2*b2,k2);
    eFar=mix(cell*covF,mean,smoothstep(.9,2.2,max(fw.x,fw.y)));covF=mix(covF,a,smoothstep(.9,2.2,max(w2.x/cs.x,w2.y/cs.y)));}
  float gr=vMat.z/255.,vao=vMat.w/255.;
  if(far>.999){Smp m=matSample(id,uv,dx,dy);vec4 M=texture(uNoise,vec2(abs(N.x)>abs(N.z)?vWorld.z:vWorld.x,vWorld.y)*.021);vec3 a=applyTint(id,m.alb,vTint.rgb);a*=(.75+.5*M.r)*mix(1.,.62,gr*(.4+M.g))*mix(.8,.62,MPR[id].z)*vao;float led=W.band>0.?iv(0.,W.band,g.y,w2.y):0.;a*=1.+.25*led;writeG(mix(a,vec3(.012,.013,.014),covF),mix(clamp(m.ro*.7,.2,.9),.10,covF),N,0.,eFar,0.);return;}
  /* ---------- near ---------- */
  bool inside=false;float dEdge;
  if(W.kind==1){dEdge=length(g-wc)-wh.x;}else if(W.kind==2){dEdge=bx(g,wc,wh-.28)-.28;}else dEdge=bx(g,wc,wh);
  inside=!blank&&dEdge<0.;vec3 e=vec3(0.),alb;float ro,metal=0.;vec3 n=N;bool wall=true;vec3 tn=vec3(0,0,1);float ao=1.;vec3 spill=vec3(0.);
  int wm=id;vec3 tint=vTint.rgb;vec2 suv=uv;float wear=0.;float extra=gr;int fl=0;
  /* the frame colour repeats down a stair of flats, with exceptions */
  float fh=hash12(vec2(c.x,seed+5.));vec3 frC=(st==2||st==3)?vec3(.045,.036,.026):st==7?vec3(.20,.13,.055):h2.x<.72?(fh<.35?vec3(.21,.20,.17):fh<.6?vec3(.045,.075,.065):fh<.8?vec3(.12,.045,.030):vec3(.05,.05,.05)):vec3(.27,.25,.21);
  if(inside){
    float d=W.d;vec2 gg=g+k*d;vec2 lo=q.xy,hi=q.zw;float tHit=d;vec3 rn=vec3(0,0,1);
    /* side walls of the recess */
    vec2 tt=vec2(k.x>0.?hi.x-g.x:lo.x-g.x,k.y>0.?hi.y-g.y:lo.y-g.y)/vec2(k.x>0.?max(k.x,1e-4):min(k.x,-1e-4),k.y>0.?max(k.y,1e-4):min(k.y,-1e-4));
    if(W.kind==1||W.kind==2){float rr=W.kind==1?length(gg-wc)-wh.x:bx(gg,wc,wh-.28)-.28;if(rr>0.){float a=0.,b=d;for(int i=0;i<5;i++){float m=(a+b)*.5;vec2 y=g+k*m;float v=W.kind==1?length(y-wc)-wh.x:bx(y,wc,wh-.28)-.28;if(v>0.)b=m;else a=m;}tHit=a;vec2 y=normalize(g+k*a-wc);rn=vec3(-y,0.);}}
    else{float ts=min(tt.x,tt.y);if(ts<d){tHit=ts;rn=tt.x<tt.y?vec3(-sign(k.x),0,0):vec3(0,-sign(k.y),0);}}
    bool side=tHit<d-1e-4;vec2 gp=g+k*tHit;float fw=max(W.fr,px*.6);
    if(W.kind==4){ /* shop: roller shutter down when nobody is trading */
      float dn=on<.5?1.:step(.86,h.y)*.55;float top=mix(q.w,q.y,dn);if(!side&&gp.y>top){wall=false;float s=gp.y/.075,f2=fract(s);float sh=cv(abs(gp.y-top-.03)-.03,px);tn=normalize(vec3(0.,(f2-.5)*1.1*smoothstep(.03,.01,px),1.));vec4 G=texture(uNoise,uv*.21+seed*.13),G2=texture(uNoise,uv*1.3);vec3 pc=fh<.3?vec3(.11,.115,.11):fh<.55?vec3(.035,.075,.066):fh<.8?vec3(.115,.055,.040):vec3(.20,.18,.14);alb=pc*(.75+.5*G.r)*(.82+.3*smoothstep(.0,.25,f2));float rs=smoothstep(.56,.68,G2.r*.5+G.g*.5+.2*smoothstep(.5,.0,gp.y-q.y));alb=mix(alb,vec3(.13,.055,.025)*(.6+G2.g),rs);ro=mix(.38+.2*G2.g,.85,rs);alb*=mix(.55,1.,smoothstep(q.w,q.w-.5,gp.y));alb*=1.-.5*sh;}
    }
    if(wall&&W.kind==6){ /* perforated screen with lamps somewhere behind it */
      vec2 pg=g+k*0.;vec2 hx=pg/vec2(.09,.078);hx.x+=.5*mod(floor(hx.y),2.);vec2 hf=fract(hx)-.5;float hole=mix(.34,cv(length(hf*vec2(.09,.078))-.028,px),smoothstep(.06,.02,px));float seam=min(abs(fract(pg.x/1.2+.5)-.5)*1.2,abs(fract(pg.y/1.2+.5)-.5)*1.2);hole*=1.-cv(seam-.03,px*1.5);
      vec2 bp=pg+k*1.1;vec2 lc=vec2((floor(bp.x/(cs.x*.5))+.5)*cs.x*.5,H_LAMP);float dl=length((bp-lc)*vec2(.8,1.));vec3 b=R.col*R.lev*(1.3/(1.+dl*dl*2.6)+.10);b*=.5+.5*step(.22,abs(fract(bp.x/2.1+.3)-.5));e=b*hole;wall=false;vec4 G=texture(uNoise,uv*.31);alb=vec3(.16,.155,.14)*(.6+.7*G.r)*(1.-hole);alb=mix(alb,vec3(.10,.045,.022),smoothstep(.58,.7,G.g*.6+.4*texture(uNoise,uv*2.1).r)*(1.-hole));ro=.5;metal=.0;tn=normalize(vec3(hf*.5*smoothstep(.02,.008,px),1.));}
    if(wall&&W.kind==3){ /* loggia: rail in the front plane, then things on the balcony, then a back wall with a door and window */
      wall=true;float solid=step(.55,fh),ry=q.y+1.02;float rail=0.;if(g.y<ry){float bar=abs(fract(g.x/.115)-.5)*.115-.009;float top=abs(g.y-ry+.025)-.025;float m=min(top,abs(g.y-q.y-.09)-.012);rail=max(cv(m,px),solid>.5?1.:mix(cv(bar,px),.16,smoothstep(.02,.06,px)));}
      if(rail>.5){wall=false;vec4 G=texture(uNoise,uv*.4+seed*.1);if(solid>.5){float f2=fract(g.x/.076);tn=normalize(vec3((f2-.5)*1.3*smoothstep(.03,.012,px),0.,1.));alb=(fh<.7?vec3(.12,.115,.10):fh<.85?vec3(.04,.085,.075):vec3(.20,.085,.045))*(.7+.6*G.r);}else{tn=normalize(vec3((fract(g.x/.115)-.5)*2.,0.,1.));alb=vec3(.045,.045,.042)*(.7+.6*G.r);}alb=mix(alb,vec3(.13,.055,.025),smoothstep(.58,.68,G.g*.7+.3*texture(uNoise,uv*2.7).r));ro=.42+.3*G.g;}
      else{float t1=W.d;bool s1=side;float bulb=step(.84,h.z);vec3 bl=lampColour(h2.z)*bulb*.9;
        /* washing and pots */
        float z1=.30;vec2 a1=g+k*z1;float tk=9.;vec3 ac=vec3(.1);if(z1<tHit){float ln=q.w-.42;float ci=floor(a1.x/.46);vec3 rr=hash32(vec2(ci+c.x*9.,c.y+seed));float fx=(a1.x/.46-ci-.5)*.46;float len=.45+.6*rr.x;float m=max(abs(fx)-.16-.05*rr.y,max(a1.y-ln,ln-len-a1.y));if(h2.y>.42||rr.z>.66)m=1.;m=min(m,h2.y>.42?1.:abs(a1.y-ln)-.006);if(m<0.){tk=z1;ac=mix(vec3(.28,.25,.19),mix(vec3(.20,.065,.045),vec3(.08,.11,.10),step(.5,rr.x)),step(.4,rr.z*1.5))*(.8+.2*cos(fx*40.));}
          vec2 a2=g+k*.16;float pi2=floor(a2.x/.34);vec3 r3=hash32(vec2(pi2+c.x*5.,c.y+seed+3.));float px2=(a2.x/.34-pi2-.5)*.34;float ph=.16+.10*r3.x;float pm=max(abs(px2)-.085,a2.y-q.y-ph);float lf=r3.y;float cr=plant(vec2(px2,a2.y-q.y-ph),pi2+c.x*3.+seed,.17+.10*r3.y);if(r3.z<.42){if(pm<0.){tk=.16;ac=vec3(.19,.085,.05);}else if(cr<0.){tk=.16;ac=vec3(.035,.055,.018)*(.6+lf);}}}
        if(tk<tHit){wall=false;alb=ac;ro=.8;tn=vec3(0,0,1);e=ac*bl*.35+ac*R.col*R.lev*.10;ao=.75;}
        else if(s1){tn=rn;ao=mix(.62,.30,tHit/W.d);suv=uv+k*tHit;spill=bl*.16/(.3+dot(vec3(gp-vec2(wc.x,q.w-.15),tHit-.6),vec3(gp-vec2(wc.x,q.w-.15),tHit-.6)))+R.col*R.lev*.05*tHit;}
        else{ /* back wall of the balcony */
          float mw=q.z-q.x;vec4 dr=vec4(q.x+mw*mix(.10,.52,step(.5,h.x)),q.y,0.,q.y+2.12);dr.z=dr.x+.86;vec4 wn=vec4(h.x>.5?q.x+.18:dr.z+.22,q.y+.95,h.x>.5?dr.x-.22:q.z-.18,q.y+2.12);float dDoor=bx(gg,(dr.xy+dr.zw)*.5,(dr.zw-dr.xy)*.5),dWin=wn.z-wn.x>.4?bx(gg,(wn.xy+wn.zw)*.5,(wn.zw-wn.xy)*.5):9.;float dm=min(dDoor,dWin);
          if(dm<0.){wall=false;q=dDoor<dWin?dr:wn;W.pn=dDoor<dWin?vec2(1,1):vec2(2,1);inside=true;side=false;tHit=W.d;gp=gg;wh=(q.zw-q.xy)*.5;wc=(q.zw+q.xy)*.5;ro=-1.;}
          else{ao=.36;suv=uv+k*W.d;tn=vec3(0,0,1);vec3 l3=vec3(gp-vec2(wc.x,q.w-.15),W.d-.6);spill=bl*.22/(.3+dot(l3,l3));}}
      }}
    else if(wall){if(side){tn=rn;ao=mix(.75,.42,tHit/W.d);if(rn.y>.5)ao=.9;if(rn.y<-.5)ao*=.6;suv=uv+k*tHit;spill=R.col*R.lev*.085*pow(tHit/W.d,2.)*(W.cur>.9?.6:1.);if(st==2||st==3)extra*=.4;}else{wall=false;ro=-1.;}}
    if(ro<0.&&!wall){ /* ---- glass plane: frame, bars, then the room ---- */
      vec2 a=gp-q.xy,sz=q.zw-q.xy;float de=W.kind==1?wh.x-length(gp-wc):W.kind==2?-(bx(gp,wc,wh-.28)-.28):min(min(a.x,sz.x-a.x),min(a.y,sz.y-a.y));if(st==1||st==2||st==14)de=min(a.y,sz.y-a.y);if(st==11)de=min(a.x,sz.x-a.x);
      vec2 pf=a/sz*W.pn,pc=floor(pf);vec2 bar=abs(pf-floor(pf+.5))*sz/W.pn;if((st!=1&&st!=2&&st!=14)&&(pf.x<.5||pf.x>W.pn.x-.5))bar.x=9.;if(pf.y<.5||pf.y>W.pn.y-.5)bar.y=9.;if(st==0&&pc.x>0.5)bar.y=min(bar.y,abs(a.y-sz.y*.70));float bd=min(bar.x,bar.y)-W.fr*(st==5?.5:.42);float fm=max(cv(de-W.fr,px),cv(bd,px));fm=mix(fm,1.-mf,smoothstep(.05,.14,px));
      vec3 gn2=vec3((hash22(c+pc*3.+seed)-.5)*(st==2?.020:.035),1.);gn2.xy+=(texture(uNoise,uv*.17+seed).rg-.5)*(st==2?.020:.05);
      /* the room */
      float gw=cs.x*W.grp;Room Q=R;Q.s=vec3(gw,cs.y-.22,st==6?4.2:mix(3.,5.5,hg2.x));if(st==1||st==2||st==13)Q.s.z=8.;if(st==11)Q.s=vec3(max(2.4,sz.x+.9),cs.y,2.2);if(st==10)Q.s.z=5.;if(st==8||st==7)Q.s=vec3(max(2.6,cs.x),2.6,2.8);vec3 ro3=vec3(gp.x+(c.x-gx*W.grp)*cs.x,clamp(gp.y-.12,.02,Q.s.y-.02),0.);if(st==11)ro3.x=clamp(gp.x-q.x+.45,.02,Q.s.x-.02);if(st==8||st==7||st==15)ro3.y=clamp(gp.y-.2,.02,Q.s.y-.02);ro3.x=clamp(ro3.x,.02,Q.s.x-.02);
      vec3 room;float nq=smoothstep(.10,.035,px);if(R.lev<.0005)room=vec3(0.);else if(nq<.01)room=R.col*R.lev*vec3(1.,.90,.76)*(.36+.42*a.y/sz.y)*KMID[st];else{room=roomTrace(ro3,normalize(r),Q,nq);}
      /* curtains, blinds, paper, plastic: hung just inside */
      float ct=h.z*1.03;vec3 cc=mix(vec3(.74,.60,.42),h2.y<.35?vec3(.62,.26,.15):h2.y<.6?vec3(.50,.47,.34):vec3(.70,.62,.50),.8);float cm=0.,cl=.34;vec2 ac=a+k*.07;
      if(W.cur>0.){float cz=ct/W.cur;if((st==2||st==3)&&cz>.5)cz=cz<.60?.55:1.;if(cz<.34){float op=mix(.12,.42,h2.z);float lx=ac.x/sz.x+.02*sin(ac.y*3.+h.x*9.);cm=max(step(lx,op*mix(1.,.3,h.x)),step(1.-op*mix(.3,1.,h.x),lx));}else if(cz<.50)cm=1.;else if(cz<.64){float dn=mix(.35,1.,h2.z);cm=step(sz.y*(1.-dn),ac.y)*(.55+.45*mix(step(.42,fract(ac.y/.05+k.y*.3)),.6,smoothstep(.008,.02,px)));cl=.42;cc=vec3(.80,.72,.58);}else if(cz<.70){cm=1.;cl=.24;cc=vec3(.72,.55,.32)*(.6+.6*step(.5,fract(ac.x*1.9+h.x))*step(.3,fract(ac.y*1.4+h.y)));}
        float fo=.5+.5*sin(ac.x*mix(34.,58.,h.y)+3.*sin(ac.x*9.+h.x*30.)+.8*sin(ac.y*1.7));if(cz<.50)cl*=mix(.62+.62*fo,1.,smoothstep(.02,.05,px));}
      vec3 curt=cc*R.col*R.lev*cl*(.75+.5*smoothstep(0.,sz.y,a.y))*(1.6-.9*smoothstep(.0,1.8,length((a-sz*vec2(h2.x,.8)))));room=mix(room,curt,cm);
      vec4 G=texture(uNoise,uv*.63+seed*.07),Gb=texture(uNoise,uv.yx*vec2(.171,.213)+seed*.13);float dirt=smoothstep(.42,.95,.26*G.r+.42*Gb.r+.12*G.g+.36*exp(-de*13.)+.16*smoothstep(.45,0.,a.y/sz.y))*mix(.35,1.15,hash12(c+seed*.7))*(st==2||st==3?.25:st==5||st==13?1.:.7);if(st==5){float br=hash12(c*3.+pc+seed);if(br<.10)room*=.15;else if(br<.22){room=room*.25+R.col*R.lev*.10;dirt=1.;}}
      if(st==14){float fogg=smoothstep(.75,.15,a.y/sz.y+.35*(G.g-.5));room=mix(room,R.col*R.lev*.30*vec3(.85,1.,.62),.30+.45*fogg);}
      float cosv=clamp(r.z,0.,1.);float fres=.04+.96*pow(1.-cosv,5.);e=room*(1.-fres)*mix(.86,.45,dirt)*(1.-.4*dirt*G.g);alb=mix(vec3(.010,.011,.012),vec3(.060,.055,.046),dirt*.7);ro=.045+.05*G.g+.38*dirt;tn=normalize(gn2);
      if(fm>.001){vec4 G3=texture(uNoise,uv*1.7+3.);vec3 fa=frC*(.75+.5*G3.r);fa=mix(fa,vec3(.10,.045,.022),smoothstep(.60,.72,G3.r*.5+G3.g*.5)*(st==2||st==3?.1:.7));alb=mix(alb,fa,fm);ro=mix(ro,.38+.25*G3.g,fm);e*=1.-fm;e+=fm*fa*R.col*R.lev*.05;metal=st==2||st==3||st==7?fm*.6:0.;}
      if(st==2){float fin=abs(fract(uv.x/cs.x*W.pn.x+.5)-.5)*cs.x/W.pn.x-.022;float ff=cv(fin,px);alb=mix(alb,vec3(.14,.105,.06),ff);ro=mix(ro,.3,ff);e*=1.-ff;metal=mix(metal,.8,ff);tn=normalize(mix(tn,vec3(fract(uv.x/cs.x*W.pn.x+.5)-.5>0.?.6:-.6,0.,1.),ff));}
      ao=.8;}
  }
  if(!inside||wall){
    if(!inside){ /* ---- front of the wall: ledges, sills, patches, pipes, boxes ---- */
      vec4 G=texture(uNoise,uv*.17+seed*.03);float nf=smoothstep(.10,.03,px);
      if(st==2){ /* dark glass spandrel */ vec4 G4=texture(uNoise,uv*.4);alb=vec3(.012,.013,.015);ro=.07+.07*G4.r;tn=normalize(vec3((hash22(c+3.)-.5)*.03+(G4.rg-.5)*.02,1.));float fin=abs(fract(uv.x/cs.x*W.pn.x+.5)-.5)*cs.x/W.pn.x-.022,ff=max(cv(fin,px),cv(abs(g.y-.42)-.018,px));alb=mix(alb,vec3(.14,.105,.06),ff);ro=mix(ro,.3,ff);metal=ff*.8;writeG(alb*vao,ro,F*tn,metal,vec3(0.),0.);return;}
      if(W.band>0.){float b=cv(g.y-W.band,px);tn.y+=b*(cv(abs(g.y-W.band)-.018,max(px,.02))*1.0-cv(g.y-.02,max(px,.02))*.8);ao*=mix(1.,mix(.58,1.,smoothstep(.0,.42,cs.y-g.y)),1.-b);tint*=mix(1.,1.10,b);extra=max(extra,extra*(1.+.8*smoothstep(.6,.0,cs.y-g.y)));}
      if(W.sill>.5&&!blank){float s=bx(g,vec2(wc.x,q.y-.045),vec2(wh.x+.07,.045));float sc=cv(s,px);tn.y+=sc*.55*cv(abs(g.y-q.y+.01)-.02,max(px,.015));tint*=1.+.12*sc;float below=q.y-.09-g.y;float inx=smoothstep(.05,-.05,abs(g.x-wc.x)-wh.x-.05);if(below>0.){ao*=mix(1.,.62+.38*smoothstep(0.,.14,below),inx);extra=min(1.,extra+inx*.55*exp(-below*1.6)*(.4+texture(uNoise,vec2(uv.x*1.3,uv.y*.07)).r));}
        float lt=bx(g,vec2(wc.x,q.w+.07),vec2(wh.x+.12,.07));if(lt<0.&&st!=4&&st!=8){tint*=.92;ao*=.95;}}
      if(blank&&st!=9&&W.kind!=5){ /* an opening filled in with brick or a panel */ float s=bx(g,(W.r.xy+W.r.zw)*.5,(W.r.zw-W.r.xy)*.5);if(s<0.){wm=h.y<.5?9:h.y<.75?4:10;tint=wm==9?vec3(1.):wm==4?vec3(.42,.45,.42):vec3(.66,.60,.50);ao*=mix(.55,1.,smoothstep(0.,.06,-s));if(abs(tn.y)<.01)ao*=.92;}}
      if((st==4||st==8||st==15||st==12)&&nf>.0){ /* patchwork */ vec2 pq=floor(uv/vec2(1.7,1.25)+vec2(.5*h.x*0.,0.));vec3 r3=hash32(pq+seed*3.);vec2 pf=(fract(uv/vec2(1.7,1.25))-.5)*vec2(1.7,1.25);float lim=st==12?.0:.62;if(r3.x>lim&&st!=12){float s=bx(pf,vec2(0.),vec2(.80,.58)*(.65+.35*r3.y));if(s<0.){wm=r3.y<.4?2:r3.y<.7?4:st==4?10:2;tint=r3.z<.25?vec3(.20,.29,.27):r3.z<.5?vec3(.42,.38,.31):r3.z<.72?vec3(.34,.20,.155):vec3(.30,.31,.30);tn.xy+=smoothstep(-.02,.0,s)*normalize(pf)*.5;suv=uv+r3.xy*7.;}else ao*=mix(.6,1.,smoothstep(0.,.05,s));}
        if(st==12){vec2 e3=vec2(min(g.x,cs.x-g.x),min(g.y,cs.y-g.y));float s=min(e3.x,e3.y);ao*=mix(.25,1.,smoothstep(.012,.03,s));tn.xy+=smoothstep(.05,.02,s)*(e3.x<e3.y?vec2(g.x<cs.x*.5?-.6:.6,0.):vec2(0.,g.y<cs.y*.5?-.6:.6));}}
      if(st==1){float s=min(abs(g.x),cs.x-g.x);float jt=cv(s-.012,px);ao*=1.-.7*jt;if(abs(g.y-.1)<.012)ao*=.5;}
      if(st==3){float s=min(g.y,cs.y-g.y);ao*=1.-.55*cv(s-.006,px);}
      /* downpipes on some bay lines */
      float bl=hash12(vec2(floor(uv.x/cs.x+.5),seed+2.));if(bl<.30&&st!=2&&st!=3&&st!=1&&st!=7&&st!=14&&st!=8){float x=uv.x-floor(uv.x/cs.x+.5)*cs.x-.06;float R0=.045+.03*step(.15,bl);float u1=x/R0;if(abs(u1)<1.){wm=bl<.1?3:2;tint=bl<.2?vec3(.33,.34,.32):vec3(.20,.29,.27);tn=vec3(u1*.95,0.,sqrt(max(.1,1.-u1*u1)));float br=fract(uv.y/2.3+bl*7.);if(br<.035){tint=vec3(.25);}suv=uv.yx*vec2(1.,1.)+bl*9.;ao=1.;extra=max(extra,.7);}else{float sh=smoothstep(R0*2.6,R0,abs(x-.02));ao*=1.-.45*sh;extra=min(1.,extra+.25*smoothstep(.5,.0,abs(x)));}}
      /* air conditioner, grille or flue */
      if((st==0||st==4||st==8||st==15||st==5||st==9)&&nf>0.){float kk=hash12(c+seed*2.3+7.);vec2 bc=vec2(mix(wc.x,cs.x*.5,step(.5,W.pres*0.+float(blank))),q.y-.42);vec2 bs=vec2(.40,.27);if(st==9){bc=vec2(cs.x*(.3+.4*h.x),1.1+1.2*h.y);bs=vec2(.3+.35*h.z,.2+.25*h2.x);}if(kk<(st==9?.20:.24)&&bc.y-bs.y>.02){float s=bx(g,bc,bs);vec2 lp=g-bc;float shd=bx(g,bc+vec2(.05,-.12),bs);if(s<0.){wm=2;tint=st==9||kk<.05?vec3(.30,.32,.30):vec3(.62,.60,.53);suv=uv+kk*20.;extra=min(1.,gr+.35);tn=vec3(lp.x/bs.x*.10,.05,1.);if(kk<.17&&st!=9){float fd=length(lp-vec2(-.11,0.));float fan=cv(fd-.19,px);float bl2=.5+.5*cos(atan(lp.y,lp.x+.11)*5.);ao*=mix(1.,.10+.18*bl2+.35*step(.5,fract(fd/.030)),fan);}else{float lv=fract(lp.y/.055);float in2=cv(bx(lp,vec2(0.),bs-.04),px);tn.y+=in2*(lv-.5)*1.4*nf;ao*=mix(1.,mix(.35,1.,lv),in2*nf);}tn.xy+=smoothstep(-.018,0.,s)*sign(lp)*vec2(step(abs(lp.y)/bs.y,abs(lp.x)/bs.x),step(abs(lp.x)/bs.x,abs(lp.y)/bs.y))*.7;}else{ao*=1.-.50*smoothstep(.10,-.05,shd);float dn=bc.y-bs.y-g.y;if(dn>0.&&abs(lp.x)<bs.x)extra=min(1.,extra+.5*exp(-dn*1.2));}}}
      /* loose cable runs */
      if(nf>0.&&st!=2&&st!=3&&st!=1){float cy=cs.y-.28-.05*hash11(c.y+seed)-.10*4.*(g.x/cs.x)*(1.-g.x/cs.x)*hash12(c+4.);float s=abs(g.y-cy)-.009;float cb=cv(s,px)*step(hash12(vec2(floor(c.x/5.),c.y+seed)),.45);tint=mix(tint,vec3(.05),cb);if(cb>.5)wm=13;ao*=1.-.3*smoothstep(.05,.0,abs(g.y-cy+.02))*step(hash12(vec2(floor(c.x/5.),c.y+seed)),.45);}
      if(st==9&&!inside){float s=bx(g,vec2(cs.x*.5,2.5),vec2(.07,.045));float lm=step(hash12(c+seed*5.),share*.6);if(lm>.5){e=lampColour(hg.y)*cv(s,px)*2.2;vec2 l2=g-vec2(cs.x*.5,2.42);spill=lampColour(hg.y)*.10*smoothstep(.0,-.25,l2.y)/(.06+dot(l2,l2))*.12;}}
    }
    int wfl=st==2||st==3?4:0;mat3 F2=F;Surf s=weather(wm,suv,dx,dy,px,F,vWorld,N,tint,wear,clamp(extra,0.,1.),clamp(vao*mix(1.,ao,.75),0.,1.),wfl);
    alb=s.alb*mix(1.,ao,.55);ro=s.ro;metal=s.metal;vec3 b=transpose(F)*s.N;vec3 t3=normalize(tn);vec3 up=abs(t3.y)<.99?vec3(0,1,0):vec3(1,0,0);vec3 tx=normalize(cross(up,t3)),ty=cross(t3,tx);n=F*normalize(tx*b.x+ty*b.y+t3*max(b.z,.2));e+=spill*s.alb*2.6;
  }else{n=F*tn;alb*=ao*vao;}
  if(far>0.){alb=mix(alb,mix(alb,vec3(.012),covF*.5),far);e=mix(e,eFar,far);ro=mix(ro,mix(ro,.12,covF),far);n=mix(n,N,far);}
  writeG(alb,ro,n,metal,e,0.);
}`.replace(/H_LAMP/g, 'q.w-.35');
