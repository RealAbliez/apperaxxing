/** Rooms behind glass. A box is traced for real depth; furniture is a few flat layers standing inside it. Shared by the facade and window buckets.
 *  Room space: x 0..w to the right, y 0..h up, z 0 at the glass, D at the back wall. */
export const ROOMS = ['living', 'kitchen', 'bedroom', 'workshop', 'bar', 'office', 'corridor', 'shop', 'stairwell', 'greenhouse', 'laundry', 'storage', 'canteen', 'empty', 'shrine', 'coats'] as const;
export const INTERIOR_GLSL = /* glsl */`
struct Room{vec3 s;float seed;int type;vec3 col;float lev;};
float bx(vec2 p,vec2 c,vec2 h){vec2 q=abs(p-c)-h;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float seg2(vec2 p,vec2 a,vec2 b){vec2 u=p-a,v=b-a;return length(u-v*clamp(dot(u,v)/dot(v,v),0.,1.));}
/* standing person seen from the front or back, feet at y=0; about 1.7 m */
float person(vec2 p,float s,float t){float k=.94+.12*hash11(s);p/=k;float sw=.012*sin(t*.55+s*40.)+.006*sin(t*1.3+s*11.);p.x-=sw*p.y;p.x*=hash11(s+.3)<.5?1.:-1.;
  float d=length((p-vec2(.015,1.57))*vec2(1.12,.92))-.105;d=min(d,seg2(p,vec2(0.,1.36),vec2(.01,1.50))-.055);d=min(d,bx(p,vec2(0.,1.12),vec2(.135-.05*(1.4-p.y)*.6,.24))-.055);
  d=min(d,seg2(p,vec2(-.19,1.33),vec2(-.235,1.06))-.048);d=min(d,seg2(p,vec2(-.235,1.06),vec2(hash11(s+1.)<.5?-.10:-.25,.84))-.04);d=min(d,seg2(p,vec2(.19,1.33),vec2(.25,1.04))-.048);d=min(d,seg2(p,vec2(.25,1.04),vec2(.22,.82))-.04);
  d=min(d,seg2(p,vec2(-.085,.86),vec2(-.10,.05))-.075);d=min(d,seg2(p,vec2(.085,.86),vec2(.11,.05))-.075);return d*k;}
/* pot plant: strap leaves that rise from the pot and bend out. p from the rim of the pot, up. <0 inside */
float plant(vec2 p,float s,float R){if(p.y<-.02||p.y>R*1.9||abs(p.x)>R*1.3)return 9.;float d=9.,y=p.y/R,x=p.x/R;for(int i=0;i<6;i++){vec3 h=hash32(vec2(float(i),s*7.3));float si=mod(float(i),2.)*2.-1.;float H=.75+1.05*h.x*(1.-.45*h.y);float t=clamp(y/H,0.,1.);float ax=si*h.y*(.18*t+.85*t*t)+(h.z-.5)*.12;float w=(.045+.075*h.z)*pow(sin(3.1416*min(.98,t*.86+.13)),.7);d=min(d,(abs(x-ax)-w)*R+step(H,y));}return d;}
/* rows of things on shelves. returns albedo, a = 1 where something stands, <0 the board itself */
vec4 shelves(vec2 p,float seed,float pitch,float fill,float vivid){
  float r=floor(p.y/pitch),y=p.y-r*pitch;if(y<.028)return vec4(.11,.075,.045,-1.);y-=.028;
  /* goods stand in groups of a kind: bottles, boxes, stacked tins, folded cloth */
  float gw=.45+.5*hash11(r*5.7+seed),gi=floor(p.x/gw);vec3 gk=hash32(vec2(gi*3.+r*17.,seed+2.));float kd=floor(gk.x*4.);float H=pitch-.05;float cw=kd<1.?.062+.05*gk.y:kd<2.?.09+.14*gk.y:kd<3.?.10:.26;float c=floor(p.x/cw),x=(p.x/cw-c-.5)*cw;vec3 h=hash32(vec2(c+r*31.,seed));if(h.z>fill*(.6+.5*gk.z)+.12)return vec4(0.);
  vec3 a=gk.z<.30?vec3(.34,.28,.19):gk.z<.48?vec3(.22,.115,.075):gk.z<.64?vec3(.13,.165,.12):gk.z<.80?vec3(.33,.225,.10):gk.z<.92?vec3(.42,.39,.32):vec3(.11,.12,.13);a=mix(a,vec3(.36,.12,.07),step(.88,h.y)*vivid);a*=.65+.6*h.x;float wd,ht,sh;
  if(kd<1.){wd=cw*.36;ht=H*(.62+.22*gk.y+.08*h.x);if(y>ht)return vec4(0.);float nk=smoothstep(ht*.56,ht*.70,y);if(abs(x)>wd*mix(1.,.34,nk))return vec4(0.);sh=1.-.55*pow(abs(x)/wd,2.);a=mix(a,vec3(.46,.42,.33),step(abs(y-ht*.30),ht*.13)*.75);}
  else if(kd<2.){wd=cw*.47;ht=H*(.55+.35*gk.y)*(h.x>.8?.6:1.);if(y>ht||abs(x)>wd)return vec4(0.);sh=.92;a=mix(a,vec3(.46,.42,.33),step(abs(y-ht*.62),ht*.12)*step(abs(x),wd*.7)*.7);}
  else if(kd<3.){float th=.115,rw=floor(y/th);ht=th*(1.+floor(h.x*3.));if(y>min(ht,H))return vec4(0.);wd=cw*.44;if(abs(x)>wd)return vec4(0.);sh=(1.-.6*pow(abs(x)/wd,2.))*mix(.5,1.,step(.06,fract(y/th)));a=mix(a,vec3(.44,.40,.31),step(.3,fract(y/th))*step(fract(y/th),.62)*.7);}
  else{float th=.045;ht=th*(2.+floor(h.x*5.));if(y>min(ht,H))return vec4(0.);wd=cw*(.46-.03*hash11(floor(y/th)+c));if(abs(x)>wd)return vec4(0.);sh=mix(.45,1.,smoothstep(0.,.35,fract(y/th)));a*=.6+.7*hash12(vec2(floor(y/th),c+seed));}
  return vec4(a*sh*mix(.55,1.,smoothstep(pitch,pitch*.55,y)),1.);}
vec3 wallCol(float s){float h=fract(s*7.31);return h<.24?vec3(.50,.42,.29):h<.42?vec3(.38,.245,.12):h<.56?vec3(.19,.235,.165):h<.62?vec3(.235,.125,.085):h<.84?vec3(.34,.325,.29):vec3(.15,.095,.055);}
vec3 lampPos(Room R,vec3 o,vec3 p){vec3 s=R.s,h=hash32(vec2(R.seed,3.7)),h2=hash32(vec2(R.seed,9.1));int ty=R.type;vec3 L=vec3(s.x*mix(.32,.68,h.y),s.y-mix(.35,.85,h2.x),min(s.z*.5,1.2+1.6*h2.y));if(ty==3)L.y=s.y-1.05;if(ty==4)L=vec3(o.x*.3+s.x*.35,s.y-.9,s.z*.55);if(ty==5||ty==7||ty==12)L=vec3(p.x*.8+s.x*.1,s.y-.06,clamp(p.z,.8,max(.9,s.z-.9)));if(ty==8||ty==6)L=vec3(s.x*.5,s.y-.18,ty==6?floor(clamp(p.z,0.,s.z-.1)/2.4)*2.4+1.2:s.z*.6);if(ty==14)L=vec3(s.x*.5,1.1,s.z-.5);if(ty==9)L=vec3(p.x*.7+s.x*.15,s.y-.25,p.z*.6+.4);return L;}
/** q = 0 cheap (no furniture detail) .. 1 full. returns radiance seen along the ray */
vec3 roomTrace(vec3 o,vec3 d,Room R,float q){
  vec3 s=R.s;float sd=R.seed;int ty=R.type;vec3 inv=1./max(abs(d),vec3(1e-4));vec3 t3=vec3((d.x>0.?s.x-o.x:o.x)*inv.x,(d.y>0.?s.y-o.y:o.y)*inv.y,(s.z-o.z)*inv.z);float t=min(t3.x,min(t3.y,t3.z));vec3 p=o+d*t;int ax=t3.x<=t?0:(t3.y<=t?1:2);
  vec3 h=hash32(vec2(sd,3.7)),h2=hash32(vec2(sd,9.1));vec3 wc=wallCol(h.x);bool tiled=ty==1||ty==10||ty==12;if(tiled)wc=mix(vec3(.46,.44,.36),vec3(.275,.300,.210),step(.55,h.y));if(ty==14)wc=vec3(.24,.07,.045);if(ty==7||ty==11)wc=mix(wc,vec3(.33,.31,.26),.6);if(ty==6||ty==8)wc=mix(wc,vec3(.30,.29,.25),.7);
  /* lamp */
  bool strip=ty==5||ty==7||ty==12;vec3 L=lampPos(R,o,p);
  vec3 n=ax==0?vec3(-sign(d.x),0,0):ax==1?vec3(0,-sign(d.y),0):vec3(0,0,-1);vec3 alb=wc;float gloss=0.;vec2 wp=ax==0?p.zy:ax==1?p.xz:p.xy;
  if(ax==1){alb=d.y<0.?mix(vec3(.115,.070,.042),vec3(.17,.155,.13),step(.55,h2.z)):vec3(.42,.39,.33);if(d.y<0.&&q>.3){vec2 c=floor(p.xz/vec2(1.4,.16));alb*=.78+.4*hash12(c+sd);}if(strip&&d.y>0.){}}
  else{
    if(h.z<.45&&p.y<1.0)alb*=mix(vec3(.55,.5,.45),vec3(.8,.62,.42),h2.x);alb*=.90+.2*hash12(floor(wp*vec2(1.2,.4)+sd));if(tiled&&q>.3){vec2 g=abs(fract(wp/.15)-.5);alb*=1.-.45*smoothstep(.46,.49,max(g.x,g.y));}
    alb*=.72+.28*smoothstep(0.,.12,min(p.y,s.y-p.y));
    if(ax==2&&q>.2){float dx=s.x*mix(.12,.70,h2.y);bool door=bx(p.xy,vec2(dx+.42,1.02),vec2(.42,1.02))<0.;
      if(ty==7||ty==3||ty==11||(ty==0&&h2.z>.45)||ty==1&&p.y>1.35||ty==12&&p.y>1.3){vec4 k=shelves(p.xy+vec2(0.,ty==1||ty==12?.1:0.),sd,ty==11?.62:.40,ty==0?.62:.86,ty==7?1.:.5);bool on=ty==7||ty==3||ty==11||ty==1||ty==12||(p.x>s.x*.45);if(on&&p.y<s.y-.25){if(k.a<-.5)alb=k.rgb;else alb=k.a>.5?k.rgb:alb*.42;}}
      else if(ty==4){vec4 k=shelves(p.xy,sd,.36,.94,1.);if(p.y>.95&&p.y<2.2){alb=k.a>.5?k.rgb*1.7:k.a<-.5?k.rgb:vec3(.30,.16,.07);gloss=k.a>.5?.5:.25;}}
      else if(door&&ty!=5){alb=vec3(.12,.075,.045)*(1.+.5*step(.0,-bx(p.xy,vec2(dx+.42,1.02),vec2(.38,.98))));if(h.y>.72){return R.col*R.lev*.55*(.55+.45*hash12(floor(p.xy*vec2(6.,3.))))*vec3(1.,.93,.82);}}
      else if(ty==0||ty==2){vec2 c=vec2(s.x*fract(h2.y+.45),1.55);float f=bx(p.xy,c,vec2(.16+.18*h.z,.14+.12*h2.x));if(f<0.)alb=f>-.022?vec3(.16,.10,.05):mix(vec3(.32,.26,.17),vec3(.10,.13,.11),smoothstep(-.1,.1,p.y-c.y+.05*sin(p.x*30.)));}
      else if(ty==5){if(abs(fract(p.x/1.3)-.5)>.47)alb*=.55;if(p.y<1.1)alb=vec3(.20,.18,.15);}
      else if(ty==14){float f=bx(p.xy,vec2(s.x*.5,1.45),vec2(.42,.55));if(f<0.)alb=f>-.05?vec3(.5,.3,.09):vec3(.05,.025,.02);}
      else if(ty==15){alb*=.7;}
    }
    if(ax==0&&ty==6&&q>.2){float c=fract(p.z/2.4)-.5;if(abs(c)<.19&&p.y<2.05)alb=mix(vec3(.10,.13,.11),vec3(.17,.06,.04),step(.5,hash12(vec2(floor(p.z/2.4),sd))));}
    if(ax==0&&(ty==7||ty==11)&&q>.2){vec4 k=shelves(p.zy,sd+5.,.45,.85,1.);if(p.y<s.y-.3)alb=k.a<-.5?k.rgb:k.a>.5?k.rgb:alb*.4;}
  }
  vec3 l=L-p;float r2=dot(l,l);float nl=max(dot(n,l)/sqrt(r2),0.);float amb=ty==5||ty==7||ty==12?.40:.20;float E=nl/(r2+.35)*5.6+amb*(.75+.25*n.y)+.14;if(ax==1&&d.y>0.&&!strip)E=.35+1.6/(1.+6.*length(p.xz-L.xz)*length(p.xz-L.xz));vec3 c=alb*E;
  if(strip&&ax==1&&d.y>0.){vec2 g=vec2(fract(p.x/1.6)-.5,fract(p.z/2.2)-.5)*vec2(1.6,2.2);float f=bx(g,vec2(0.),vec2(.09,.62));c=mix(c,vec3(3.2),smoothstep(.012,-.012,f));}
  /* layers of things standing in the room, back to front */
  float tEnd=t;
  if(q>.25){for(int i=0;i<3;i++){float fi=float(i);float z=i==0?s.z-.55:i==1?s.z*.52:.42+.25*h.x;if(z<.25)continue;float tk=(z-o.z)*inv.z;if(tk>=tEnd||tk<0.)continue;vec2 k=(o+d*tk).xy;if(k.x<0.||k.x>s.x||k.y<0.||k.y>s.y)continue;vec3 hh=hash32(vec2(sd*1.7+fi,21.));float m=1.;vec3 a=vec3(.10,.065,.04);float front=0.;
      if(i==0){ /* against the back wall: counters, cupboards, beds */
        float cw=.62,ci=floor(k.x/cw),r=hash12(vec2(ci,sd+2.));float ht=(ty==1||ty==12||ty==10)?.90:ty==4?1.02:ty==5?.74:ty==2?.48:ty==6||ty==8?0.:ty==13?.0:.35+1.35*r*step(.35,r);if(ty==14)ht=.85;if(ty==9)ht=.5;m=k.y-ht;a=mix(vec3(.13,.085,.05),vec3(.24,.22,.17),step(.6,r))*(.7+.6*hash12(vec2(ci,sd+7.)));if(ty==4)a=vec3(.16,.075,.035);float gx=abs(fract(k.x/cw)-.5)*cw;a*=1.-.5*smoothstep(cw*.5-.02,cw*.5-.008,gx);if(ty==2)a=mix(vec3(.38,.33,.25),vec3(.26,.10,.07),step(.5,hh.x));if((ty==1||ty==12)&&m>0.&&m<.30){float pt=abs(fract(k.x/.42+hh.x)-.5)*.42-.13*hash12(vec2(floor(k.x/.42+hh.x),sd));float pm=max(pt,m-.12-.14*hash12(vec2(floor(k.x/.42+hh.x),sd+1.)));if(pm<0.){m=pm;a=vec3(.30,.29,.27);}}
        if(ty==10){vec2 g=vec2(fract(k.x/.7)-.5,0.)*.7;float dr=length(vec2(g.x,k.y-.45));a=vec3(.42,.40,.35);if(dr<.20)a=vec3(.03);else if(dr<.24)a=vec3(.5);}
        if(ty==5){float dx=fract(k.x/1.5)-.5;float mon=bx(vec2(dx*1.5,k.y),vec2(.1,.98),vec2(.21,.14));if(mon<0.){m=mon;a=vec3(.03);front=step(.5,hash12(vec2(floor(k.x/1.5),sd)))*.7*step(mon,-.015);}}
      }else if(i==1){ /* middle of the room */
        if(ty==0||ty==1||ty==12||ty==3){float c0=s.x*mix(.3,.7,hh.x);m=min(bx(k,vec2(c0,.72),vec2(.55,.022)),min(bx(k,vec2(c0-.48,.36),vec2(.022,.36)),bx(k,vec2(c0+.48,.36),vec2(.022,.36))));float cx=c0-.75-.1*hh.y;m=min(m,min(bx(k,vec2(cx,.68),vec2(.02,.26)),bx(k,vec2(cx+.16,.44),vec2(.18,.02))));float b0=length((k-vec2(c0+.12,.80))*vec2(1.,1.3))-.07;m=min(m,b0);}
        else if(ty==2||ty==15){float ln=1.86;float cx=floor(k.x/.52),fx=(k.x/.52-cx-.5)*.52;vec3 r=hash32(vec2(cx,sd+4.));float len=ty==15?1.05+.2*r.x:.4+.6*r.x;float w0=.15+.07*r.y+.05*smoothstep(ln,ln-len,k.y);m=max(abs(fx)-w0,max(k.y-ln+.04+abs(fx)*.45,ln-len-k.y));if(r.z>(ty==15?.95:.72))m=1.;m=min(m,abs(k.y-ln)-.012);a=mix(vec3(.30,.27,.20),mix(vec3(.24,.075,.05),vec3(.10,.14,.12),step(.5,r.x)),step(.35,r.z));a*=.75+.25*cos(fx*38.+r.y*9.);}
        else if(ty==4){float bar=k.y-1.08;m=bar;a=vec3(.17,.085,.04)*(.6+.5*step(.02,abs(fract(k.x/.7)-.5)));float cx=fract(k.x/.62+hh.x)-.5,id=floor(k.x/.62+hh.x);if(hash12(vec2(id,sd))>.45){float pr=person(vec2(cx*.62,k.y+.18),id+sd,uTime);m=min(m,pr);if(pr<0.&&k.y>1.08)a=vec3(.035,.028,.024);}}
        else if(ty==5){float pw=1.25;m=max(k.y-1.25,abs(fract(k.x/2.6)-.5)-.40);a=vec3(.19,.175,.145);}
        else if(ty==9){m=k.y-.62;a=vec3(.14,.12,.09);for(int j=0;j<2;j++){float cw=.46+.17*float(j);float ci=floor(k.x/cw+.37*float(j)),fx=(k.x/cw+.37*float(j)-ci-.5)*cw;float pl=plant(vec2(fx,k.y-.60),ci+sd+float(j)*9.,.30+.26*hash12(vec2(ci,sd)));if(pl<0.){m=pl;a=mix(vec3(.045,.080,.020),vec3(.115,.140,.038),hash12(vec2(ci,sd+float(j))));}}}
        else if(ty==11){float cw=.55,ci=floor(k.x/cw);float n2=floor(hash12(vec2(ci,sd))*4.);m=k.y-n2*.42;a=vec3(.25,.17,.095)*(.7+.5*hash12(vec2(ci,floor(k.y/.42)+sd)));vec2 g=abs(vec2(fract(k.x/cw),fract(k.y/.42))-.5);a*=1.-.5*smoothstep(.46,.49,max(g.x,g.y));}
        else if(ty==8){float st=(d.x>0.?k.x:k.x)/s.x;float y1=st*s.y*.5+.02,stp=floor(st*9.)/9.*s.y*.5;m=abs(k.y-stp-.10)-.10;float y2=s.y-stp*1.;m=min(m,abs(k.y-y2+.1)-.10);m=min(m,max(abs(fract(st*9.)-.5)*s.x/9.-.012,abs(k.y-stp-.62)-.45));a=vec3(.17,.16,.14);}
        else if(ty==14){m=1.;}
      }else{ /* near the glass: plants, a figure, things on the sill */
        if(hh.x<.16||ty==4&&hh.x<.35||ty==12&&hh.x<.5){m=person(vec2(k.x-s.x*mix(.3,.7,hh.y),k.y),sd+hh.z,uTime);a=vec3(.05,.04,.035);}
        else if(hh.x<.42&&ty!=5&&ty!=8&&ty!=6&&ty!=7&&ty!=3&&ty!=11&&ty!=12){float cx=s.x*mix(.2,.8,hh.y);vec2 g=k-vec2(cx,.88);m=max(abs(g.x)-.075+.03*(.12-g.y),abs(g.y-.05)-.07);a=vec3(.20,.095,.055);float pl=plant(g-vec2(0.,.11),sd+hh.z,.17+.10*hh.z);if(pl<0.){m=pl;a=vec3(.040,.062,.020)*(.7+.6*hash12(floor(k*31.)));}}
      }
      if(m<0.){vec3 pp=vec3(k,z),ll=L-pp;float rr=dot(ll,ll);float fr=ll.z<0.?1.:.30;float e=fr*abs(ll.z)/sqrt(rr)/(rr+.35)*5.6+amb*.8+.12;vec3 cc=a*e+vec3(.9,.85,.7)*front*.9;cc+=R.col*0.;c=cc;tEnd=tk;}
    }}
  /* the lamp itself */
  if(ty!=5&&ty!=7&&ty!=12&&ty!=9){vec3 ol=L-o;float b=dot(ol,d);if(b>0.&&b<tEnd){float r=ty==14?.05:.085;vec3 cp=o+d*b-L;float dd=length(cp);float shade=ty==4||ty==3||h.y>.4?1.:0.;if(shade>.5){float w=.05+.17*clamp((.16-cp.y)/.20,0.,1.);if(cp.y>-.04&&cp.y<.16&&abs(cp.x)<w)c=wallCol(h2.x+.3)*(.6+1.2*smoothstep(.16,-.04,cp.y))*1.2;}float lit=smoothstep(r,r*.55,length(cp*vec3(1.,shade>.5?1.8:1.,1.)+vec3(0.,shade*.07,0.)));c=mix(c,vec3(9.),lit);if(abs(cp.x)<.006&&cp.y>.1)c*=.25;c+=.055/(dd*dd*6.+.10)*q*.6;}}
  if(ty==14){vec2 g=vec2(fract((o+d*((s.z-.62-o.z)*inv.z)).x/.13)-.5,(o+d*((s.z-.62-o.z)*inv.z)).y-.98);float f=length(g*vec2(.13,1.)-vec2(0.,.0));c+=vec3(1.6,.9,.35)*smoothstep(.03,.0,f)*4.*(.8+.2*sin(uTime*9.+sd));}
  return c*R.col*R.lev*(strip?1.6:1.3);
}
/* light sources of the city, warm to very warm; h picks one */
vec3 lampColour(float h){return h<.40?vec3(1.,.585,.270):h<.68?vec3(1.,.455,.150):h<.84?vec3(1.,.745,.480):h<.94?vec3(.95,.330,.095):vec3(.96,.90,.72);}
float roomLevel(float h){return .10+1.15*h*h*h+1.5*smoothstep(.95,1.,h);} /* mean about 0.43 */
`;
