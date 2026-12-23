/**
 * Texture library: 24 tiling PBR layers (one per MAT id) drawn on the GPU at load with fixed seeds.
 * uTexA: rgb = sqrt(linear albedo), a = height 0..1.   uTexB: rg = tangent normal xy, b = roughness, a = cavity/AO.   uNoise: tiling utility noise.
 * Each layer is two small programs: HEIGHT (height + three masks) and COLOUR (reads the height map, its blurred mips and its slope).
 */
import * as THREE from 'three';
export const LAYERS = 24;
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp sampler2D;in vec2 q;
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 r=fract(vec3(p.xyx)*.1031);r+=dot(r,r.yzx+33.33);return fract((r.x+r.y)*r.z);}
vec2 h22(vec2 p){vec3 r=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));r+=dot(r,r.yzx+33.33);return fract((r.xx+r.yz)*r.zy);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float sat(float x){return clamp(x,0.,1.);}
/* tiling gradient noise, period per (integers), -1..1 */
float gn(vec2 p,vec2 per){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
 vec2 a=mod(i,per),b=mod(i+vec2(1,0),per),c=mod(i+vec2(0,1),per),d=mod(i+1.,per);
 #define G(k,o) dot(sin(6.28318*(h2(k+7.3)+vec2(0.,.25))),f-o)
 return 1.5*mix(mix(G(a,vec2(0)),G(b,vec2(1,0)),u.x),mix(G(c,vec2(0,1)),G(d,vec2(1,1)),u.x),u.y);}
float fb(vec2 p,vec2 per,int n){float a=.5,s=0.,w=0.;for(int i=0;i<n;i++){s+=a*gn(p+float(i)*3.,per);w+=a;p*=2.;per*=2.;a*=.5;}return s/w;}
`;
const NOISE = [`void main(){vec2 p=q;float r=.5+.62*fb(p*4.,vec2(4),6),g=.5+.62*fb(p*16.+5.,vec2(16),5);float b=0.,a=.5,w=0.;vec2 P=p*8.,per=vec2(8);for(int i=0;i<4;i++){float n=1.-abs(gn(P+9.*float(i),per))*1.9;b+=a*n*n*sign(n);w+=a;P*=2.;per*=2.;a*=.5;}
 float f=.5+.4*(gn(p*128.,vec2(128))+.7*gn(p*256.+3.,vec2(256)));o=vec4(r,g,b/w,f);}`,
`vec3 wor(vec2 p,float per,float s){vec2 i=floor(p),f=fract(p);float a=9.,b=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 c=vec2(x,y),k=mod(i+c,per),r=h22(k+s);float d=length(c+.12+.76*r-f);if(d<a){b=a;a=d;id=h2(k+s+3.7);}else b=min(b,d);}return vec3(a,b-a,id);}
 void main(){vec3 a=wor(q*16.,16.,1.),b=wor(q*48.,48.,20.);o=vec4(a,b.x+floor(b.z*15.99)*2.);}`];
/** m = tile size in metres, amp = metres of relief for height 0..1. H writes h and the masks a,b,c; C writes alb, ro, ao */
interface Layer { m: number; amp: number; H: string; C: string }
const L: Layer[] = [
/* 0 concrete: board-marked, tie holes, a ragged pour line once per tile */ { m: 3, amp: 0.007, H: `
 float y=q.y*20.+.12*(T(q*vec2(1,2)).r-.5),bi=mod(floor(y),20.),bf=fract(y),r=h1(bi+3.),e=min(bf,1.-bf);vec4 n=T(q),n2=T(q*3.+.3);
 float jx=abs(fract(q.x*2.+r*7.)-.5);float j=ss(.004,.0,abs(jx-.498));
 h=.5+(r-.5)*.22+.16*(n.r-.5);h+=.10*(T(vec2(q.x*2.+r*3.,q.y*20.)).g-.5)+.05*(T(vec2(q.x*4.,q.y*64.+r)).r-.5);
 h+=(ss(.05,.0,e)*.30)*ss(.42,.62,T(q*vec2(6,20)).r)-ss(.035,.0,e)*.10;h-=j*.15;
 float wd=mod(W(q*2.).a,2.),pit=ss(.15,.06,wd)+ss(.11,.05,mod(W(q+.37).a,2.))*.9;pit=sat(pit)*ss(.50,.66,n2.r);h-=pit*.42;
 vec2 t=vec2(fract(q.x*3.)-.5,fract(q.y*2.)-.5)*vec2(1.,1.5);float d=length(t);float hole=ss(.0165,.0135,d);h=mix(h,.02+.1*n2.r,hole);h+=.05*ss(.03,.018,d)*(1.-hole);
 float pl=(q.y>.5?q.y-1.:q.y)*3.+.035*(T(vec2(q.x*2.,.2)).r-.5)*3.;float seam=ss(.012,.0,abs(pl));h+=ss(.0,.02,pl)*.05*ss(.4,.0,pl);h-=seam*.35*ss(.3,.55,n2.g);float hc=ss(.09,.0,abs(pl-.05))*ss(.52,.66,n.g);h-=hc*.30*sat(1.5-3.*mod(W(q*4.).a,2.));h+=.035*(n2.a-.5);
 a=max(pit,hole);b=r;c=max(seam,hc);`, C: `
 vec4 n=T(q),n2=T(q*3.+.3),n3=T(q*vec2(5,1)+.6);float t=.80+.22*(m.z-.5)+.62*(n.r-.5)+.18*(n2.g-.5);alb=vec3(.168,.171,.158)*t;
 alb=mix(alb,alb*vec3(.55,.54,.5),ss(.55,.8,T(q*vec2(8,1)+.1).r)*.55);alb=mix(alb,vec3(.33,.32,.29),.38*ss(.58,.75,n3.g)*ss(.35,.65,n.g));
 vec2 k=vec2(fract(q.x*3.)-.5,fract(q.y*2.));float dn=k.y<.5?.5-k.y:9.;float st=ss(.016,.0,abs(k.x+.02*(T(vec2(.3,q.y*2.)).r-.5)))*exp(-dn*5.)*step(.012,dn);alb=mix(alb,vec3(.15,.075,.035),.62*st*ss(.35,.6,h1(floor(q.x*3.)+3.*floor(q.y*2.))+.2));
 alb*=1.-.62*m.y;alb*=1.+cav*1.2;alb=mix(alb,vec3(.09,.085,.075),m.w*.5);ro=.86+.12*(n2.r-.5)-.16*ss(.6,.75,n.g)+.08*m.y;ao=1.-.75*m.y-.25*m.w;`},
/* 1 stained concrete: large panels, lime curtains, algae and rust runs */ { m: 5, amp: 0.012, H: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*vec2(2,4);vec2 e=abs(fract(p+.002*n2.rg)-.5);float jy=ss(.4965,.4995,e.y),jx=ss(.4982,.4998,e.x);float r=h2(mod(floor(p),vec2(2,4))+2.);
 h=.5+(r-.5)*.10+.28*(n.r-.5)+.09*(n2.r-.5)+.03*(n2.a-.5);h-=max(jx,jy)*.16;h+=ss(.46,.497,e.y)*.05*ss(.45,.7,n2.g);
 float pl=(q.y>.5?q.y-1.:q.y)*5.+.10*(T(vec2(q.x*2.,.4)).r-.5)*2.;h+=.10*ss(.06,.0,abs(pl))*ss(.35,.6,n2.r)-.25*ss(.018,.0,abs(pl));
 vec2 t=abs(vec2(fract(q.x*4.)-.5,fract(q.y*4.)-.5))*1.25;float hole=ss(.024,.018,length(t));h=mix(h,.05,hole);
 float below=pl<0.?-pl:5.-pl;float s=T(vec2(q.x*7.,q.y)).r*.6+T(vec2(q.x*23.,q.y)).r*.4;float lime=ss(.50,.68,s+.10*exp(-below*1.3))*exp(-below*.75)*ss(-.02,.05,below);
 float cr=ss(.93,.99,T(q*2.+.05*(n2.rg-.5)).b)*ss(.5,.62,n.g);h-=cr*.35;h+=lime*.13*(.6+.8*(n2.g-.3));
 float sp=ss(.68,.74,T(q+.55).r+.12*(n2.r-.5));h-=sp*.28*(1.-.4*n2.g);
 a=lime;b=max(max(hole,cr),sp*.6);c=ss(.5,.72,T(vec2(q.x*5.+.31,q.y*1.)).r*.7+T(vec2(q.x*17.,q.y)).g*.35);`, C: `
 vec4 n=T(q),n2=T(q*4.+.2);alb=vec3(.150,.153,.140)*(.82+.7*(n.r-.5)+.25*(n2.g-.5));alb=mix(alb,vec3(.042,.050,.036),.72*m.w*(.5+.7*n2.r));alb=mix(alb,vec3(.030,.041,.020),.75*ss(.55,.75,T(q*vec2(3,1)+.2).g+.25*m.w-.1)*ss(.4,.6,n.g));
 float rs=ss(.62,.76,T(vec2(q.x*11.+.5,q.y*1.)).r)*ss(.45,.65,T(q+.7).r);alb=mix(alb,vec3(.135,.066,.030),.62*rs);alb=mix(alb,vec3(.40,.385,.345)*(.75+.5*n2.g),sat(m.y*1.05)*.82);
 alb*=1.-.55*m.z;alb*=1.+cav*1.4;ro=.84-.22*m.w*n2.r+.10*(n2.r-.5)-.12*m.y;ao=1.-.6*m.z;`},
/* 2 painted metal: orange peel, chips to primer and rust, an older coat showing */ { m: 1.5, amp: 0.0009, H: `
 vec4 n=T(q),n2=T(q*3.+.4),n3=T(q*7.+.1);float f=n.r*.52+n2.r*.30+n3.g*.18;float chip=ss(.665,.675,f),old=ss(.60,.607,T(q+.43).r*.62+n2.g*.23+n3.r*.15)*(1.-chip);
 float sp=ss(.17,.10,mod(W(q*2.).a,2.))*step(.80,h2(floor(q*96.)+3.))*ss(.45,.6,n.g);chip=max(chip,sp);
 h=.62+.10*(n2.a-.5)+.16*(T(q*vec2(2,1)).a-.5)+.30*(n.r-.5)+.05*(T(vec2(q.x*40.,q.y*2.)).g-.5);h-=old*.16+chip*(.36-.30*n3.r);h+=ss(.645,.668,f)*(1.-chip)*.12;a=chip;b=old;c=ss(.56,.675,f)*(1.-chip);`, C: `
 vec4 n=T(q),n2=T(q*3.+.4),n3=T(q*7.+.1);alb=vec3(.78)*(.92+.24*(n.g-.5)+.10*(n2.r-.5));alb=mix(alb,vec3(.55,.55,.54)*(.9+.4*(n2.r-.5)),m.z*.8);
 alb=mix(alb,alb*vec3(.80,.62,.46),m.w*.75);vec3 rst=mix(vec3(.070,.034,.019),vec3(.185,.084,.035),ss(.35,.65,n3.r));rst=mix(rst,vec3(.145,.070,.044),ss(.55,.6,n2.g)*.6);alb=mix(alb,rst,m.y);
 alb*=1.-.30*ss(.55,.75,T(vec2(q.x*9.,q.y*1.)).r);ro=.36+.26*(n.g-.5)+.20*ss(.5,.7,T(q*2.+.6).r)+.08*(n2.a-.5);ro=mix(ro,.86,m.y);ro=mix(ro,.6,m.w*.5);ao=1.-.25*m.y;`},
/* 3 rust: scale plates, flakes and pits */ { m: 1.5, amp: 0.003, H: `
 vec4 n=T(q),n2=T(q*3.+.4),n3=T(q*8.);vec4 w=W(q+.02*(n2.rg-.5));float pl=n.r*.6+n2.r*.4;float s1=ss(.50,.515,pl),s2=ss(.585,.60,pl+.05*(n3.r-.5));
 h=.30+.24*s1+.20*s2+.14*(n2.g-.5)+.10*(n3.g-.5)+.06*(n3.a-.5);float bl=ss(.42,.1,w.x)*step(.72,w.z);h+=bl*.18*(1.-.5*n3.r);float pit=ss(.28,.10,mod(W(q*2.).a,2.))*ss(.4,.6,n2.g);h-=pit*.18;a=s2;b=s1;c=max(pit,ss(.03,.0,abs(pl-.508))*.7+ss(.02,.0,abs(pl-.592)));`, C: `
 vec4 n=T(q),n2=T(q*3.+.4),n3=T(q*8.);vec3 A=vec3(.170,.074,.030),B=vec3(.082,.038,.022),D=vec3(.034,.024,.022);alb=mix(B,A,ss(.38,.62,n2.g*.6+n3.r*.4));alb=mix(alb,D,m.z*.62*ss(.3,.6,n2.r));alb=mix(alb,mix(D,vec3(.06,.045,.045),n3.g),m.y*.7);
 alb=mix(alb,vec3(.260,.124,.050),.5*ss(.60,.76,T(q*5.+.7).r));alb*=1.-.55*m.w;alb*=1.+cav*1.6;alb*=1.-.35*ss(.5,.72,T(vec2(q.x*8.,q.y)).r);ro=.90-.26*m.y*n3.r+.10*(n3.g-.5);ao=1.-.45*m.w;`},
/* 4 corrugated sheet: 75 mm ribs, three sheets with laps, screws */ { m: 2.4, amp: 0.02, H: `
 vec4 n=T(q),n2=T(q*4.+.4);float x=q.x*32.,s=q.x*3.;float w=.5+.5*cos(6.28318*(x-.5));w=ss(.06,.94,w);h=.12+.72*w;h+=.10*(T(q*vec2(2,1)).r-.5)+.06*(n.g-.5)*ss(.4,.7,n.r)+.006*(n2.a-.5);
 float lap=fract(s);h+=ss(.0,.004,lap)*ss(.07,.0,lap)*.05-ss(.004,.0,min(lap,1.-lap))*.10;float vy=fract(q.y*1.);float hl=ss(.0025,.0,abs(vy-.5));h-=hl*.12;h+=ss(.0,.02,vy-.5)*ss(.05,.03,vy-.5)*.03;
 vec2 g=vec2(fract(x/2.)-.5,(fract(q.y*3.+.1)-.5)*32./3./2.);g.x*=1.;float d=length(g*2.)*.0375;float scr=ss(.0085,.0070,d),wash=ss(.0145,.0130,d);h=mix(h,.92,wash*.7);h=mix(h,1.,scr);float k=h2(floor(vec2(x/2.,q.y*3.+.1)));
 float dn=fract(q.y*3.+.1)<.5?.5-fract(q.y*3.+.1):9.;float run=ss(.018,.004,abs(g.x)*.075+.004*(n2.r-.5))*exp(-dn*6.)*step(.45,k);
 float r=ss(.60,.66,T(q+.21).r*.55+T(q*5.).g*.3+.15*n2.r+.05*(1.-w))+ss(.03,.0,min(lap,1.-lap))*ss(.45,.6,n2.r)+run*.9+ss(.03,.0,abs(vy-.49))*ss(.5,.62,n2.g)*.8;a=sat(r);b=w;c=max(scr,wash);`, C: `
 vec4 n=T(q),n2=T(q*4.+.4),n3=T(q*9.);alb=vec3(.60)*(.90+.40*(n.r-.5)+.14*(n2.g-.5));alb*=.70+.30*m.z;float sh=floor(q.x*3.);alb*=.86+.24*h1(sh+4.);vec3 rst=mix(vec3(.068,.033,.019),vec3(.172,.078,.033),ss(.35,.65,n3.r));alb=mix(alb,rst,ss(.25,.62,m.y+.30*(n3.g-.5)));alb=mix(alb,alb*vec3(.8,.62,.45),ss(.02,.3,m.y)*.5);
 alb=mix(alb,vec3(.35)*(.6+.6*n3.r),m.w*.8);alb*=1.-.35*ss(.5,.7,T(vec2(q.x*12.,q.y)).r);ro=.40+.25*(n.g-.5)+.18*ss(.5,.7,n2.r);ro=mix(ro,.88,ss(.3,.7,m.y));ao=mix(.52,1.,m.z);`},
/* 5 bare steel: rolling scratches, mill scale, spots of rust */ { m: 1.2, amp: 0.0005, H: `
 vec4 n=T(q),n2=T(q*3.+.4);float s=T(vec2(q.x*2.,q.y*48.)).g*.5+T(vec2(q.x*3.+.4,q.y*96.)).r*.5;h=.6+.34*(s-.5)+.25*(n.r-.5)+.06*(n2.a-.5);float sc=ss(.485,.5,T(vec2(q.x+q.y,q.y-q.x)*2.+.02*n2.r).b-.42);h-=.18*sc*step(.5,n.g);
 float r=ss(.63,.70,n2.r*.45+n.g*.35+T(q*9.).r*.2);h+=r*.30*(T(q*9.).g-.3);a=r;b=ss(.52,.58,T(q+.6).r*.7+n2.g*.3);c=s;`, C: `
 vec4 n=T(q),n3=T(q*9.);alb=vec3(.46,.45,.43)*(.88+.28*(m.w-.5)+.3*(n.r-.5));alb=mix(alb,vec3(.20,.205,.215),m.z*.62);alb=mix(alb,mix(vec3(.09,.040,.02),vec3(.22,.088,.03),n3.r),m.y);ro=.30+.22*(m.w-.5)+.22*(n.g-.5)+.10*m.z;ro=mix(ro,.88,m.y);ao=1.;`},
/* 6 pale stone: honed slabs with fine joints */ { m: 2.4, amp: 0.004, H: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*vec2(2,4);p.x+=.5*mod(floor(p.y),2.);vec2 id=mod(floor(p),vec2(2,4)),f=fract(p),e=min(f,1.-f)*vec2(1.2,.6);float d=min(e.x,e.y);float jt=ss(.0045,.0025,d);float r=h2(id+1.);
 h=.62+(r-.5)*.10+dot(f-.5,(h22(id)-.5))*.16+.10*(n2.r-.5)+.04*(n2.a-.5);float pit=ss(.16,.06,mod(W(q*3.).a,2.))*ss(.52,.64,n2.g);h-=pit*.22;h-=ss(.010,.004,d)*.06;h=mix(h,.12,jt);a=jt;b=r;c=pit;`, C: `
 vec4 n=T(q),n2=T(q*4.+.2);float t=.90+.16*(m.z-.5)+.22*(n.r-.5)+.10*(n2.g-.5);alb=vec3(.470,.430,.355)*t;alb=mix(alb,vec3(.52,.49,.43),.4*ss(.80,.95,T(q+.03*n2.rg).b));alb=mix(alb,vec3(.27,.24,.19),.42*ss(.55,.8,T(vec2(q.x*7.+.3*m.z,q.y)).r));alb=mix(alb,vec3(.16,.15,.13),m.y*.85);alb*=1.-.35*m.w;ro=.50+.18*(n2.r-.5)+.14*(n.g-.5)+.10*(m.z-.5);ro=mix(ro,.9,m.y);ao=1.-.6*m.y-.3*m.w;`},
/* 7 black glass: roller wave, dried rain marks */ { m: 3, amp: 0.0012, H: `
 h=.5+.45*fb(q*vec2(3,2),vec2(3,2),2)+.004*(T(q).a-.5);a=ss(.52,.72,T(vec2(q.x*9.,q.y)).r);float w=mod(W(q*2.).a,2.);b=ss(.32,.26,w)*ss(.20,.25,w)*ss(.5,.65,T(q).g);c=T(q*2.).r;`, C: `
 alb=vec3(.0105,.0120,.0135)+vec3(.030,.029,.026)*(m.y*.35+m.z*.6)*T(q*3.).g+.012*ss(.6,.8,m.w);ro=.045+.10*ss(.45,.75,m.w)+.16*m.y*T(q*5.).r+.20*m.z;ao=1.;`},
/* 8 tile: 150 mm glazed, grout, cracks, missing pieces */ { m: 1.2, amp: 0.006, H: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*8.,id=mod(floor(p),8.),f=fract(p),e=min(f,1.-f)*.15;float d=min(e.x,e.y);vec2 c2=max(vec2(.012)-e,0.);float ed=.012-length(c2);ed=min(ed,d);float r=h2(id+11.),r2=h2(id+31.);float gr=ss(.0030,.0018,ed);float miss=step(.955,r);
 h=.80+(r2-.5)*.10+dot(f-.5,h22(id+5.)-.5)*.26+.04*(n.g-.5)+.05*gn(p*2.,vec2(16));h-=.35*pow(sat(1.-ed/.009),2.5);
 float ck=0.;if(r>.80&&miss<.5){vec2 k=f-.5;float an=r2*6.28;float l=dot(k,vec2(cos(an),sin(an)))+.10*(n2.r-.5)+.05*(n2.g-.5);ck=ss(.013,.005,abs(l));h-=ck*.30;h+=step(0.,l)*.06;if(r>.9){float l2=dot(k,vec2(-sin(an*1.7),cos(an*1.7)))+.12*(n2.g-.5);ck=max(ck,ss(.012,.004,abs(l2))*step(0.,l));}}
 float bed=.18+.10*step(.5,fract(p.x*4.+.2*n2.r))+.12*(n2.g-.5)+.05*(n2.a-.5);h=mix(h,bed,miss);h=mix(h,.36+.10*(n2.g-.5)+.05*(n2.a-.5),gr*(1.-miss));a=miss;b=gr*(1.-miss);c=ck;`, C: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*8.,id=mod(floor(p),8.),f=fract(p),e=min(f,1.-f);float d=min(e.x,e.y),r=h2(id+41.);alb=vec3(.70,.70,.69)*(.86+.24*(r-.5)+.12*(n2.r-.5));alb*=1.-.16*ss(.16,.0,d);float cz=ss(.90,.985,T(q*5.+.2*r).b)*step(.55,h2(id+3.));alb*=1.-.30*cz;
 vec3 gt=vec3(.115,.100,.078)*(.7+.7*n2.g);alb=mix(alb,gt*.75,m.z);alb=mix(alb,vec3(.20,.185,.150)*(.7+.6*n2.r),m.y);alb=mix(alb,vec3(.05,.042,.032),m.w*.9);alb=mix(alb,alb*vec3(.62,.50,.36),.5*ss(.58,.75,n.r)*(1.-m.y));
 ro=.10+.14*sat(n.g-.35)+.10*r*r+.14*cz;ro=mix(ro,.88,max(m.y,m.z));ro=mix(ro,.7,m.w);ao=1.-.35*m.z-.45*m.w-.2*m.y;`},
/* 9 brick: stretcher bond, 240 x 80 mm */ { m: 1.92, amp: 0.012, H: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*9.);vec2 p=q*vec2(8,24)+vec2(.03,.05)*(n2.rg-.5);p.x+=.5*mod(floor(p.y),2.);vec2 id=mod(floor(p),vec2(8,24)),f=fract(p),e=min(f,1.-f)*vec2(.24,.08);float r=h2(id+2.),r2=h2(id+17.);vec2 c2=max(vec2(.012)-e,0.);float d=min(min(e.x,e.y),.012-length(c2))+.0035*(n3.r-.5)+.002*(n2.g-.5);float mt=ss(.0062,.0042,d);
 h=.72+(r-.5)*.16+dot(f-.5,h22(id)-.5)*.14+.12*(n3.r-.5)+.10*(n2.g-.5)+.04*(n3.a-.5);h-=.18*ss(.013,.005,d);float sp=step(.90,r2)*ss(.42,.5,n2.r+.1*(f.x-.5));h-=sp*(.22+.18*n3.g);h=mix(h,.26+.10*(n3.g-.5)+.10*(n2.r-.5)-.12*step(.62,n.g),mt);a=mt;b=r;c=sp;`, C: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*9.);float r=m.z;vec3 A=vec3(.168,.078,.050),B=vec3(.092,.049,.039),D=vec3(.048,.037,.036),E=vec3(.215,.124,.078);alb=mix(A,B,ss(.2,.6,r));alb=mix(alb,D,step(.84,r));alb=mix(alb,E,step(r,.13));alb*=.80+.55*(n3.r-.3)+.25*(n2.g-.5);alb=mix(alb,vec3(.245,.125,.080)*(.7+.6*n3.g),m.w*.75);
 alb=mix(alb,vec3(.155,.140,.118)*(.6+.8*n3.g),m.y);alb=mix(alb,vec3(.40,.38,.34),.42*ss(.60,.75,n.r+.12*(n3.g-.5)));alb*=1.-.4*ss(.55,.75,T(vec2(q.x*6.,q.y)).g);alb*=1.+cav*1.1;ro=.84+.10*(n3.r-.5)-.16*step(.84,r)+.05*m.y;ao=1.-.45*m.y;`},
/* 10 plaster: painted render, hairline cracks, blown patches, trowel repairs */ { m: 3, amp: 0.010, H: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*9.);float f=T(q+.17).r*.62+n2.r*.26+n3.g*.12;float hole=ss(.645,.655,f),peel=ss(.60,.606,f+.03*(n3.r-.5))*(1.-hole);float rp=ss(.63,.64,T(q*vec2(1,1)+.63).r*.8+n2.g*.2)*(1.-hole);
 h=.72+.14*(n.r-.5)+.07*(T(vec2(q.x*3.+q.y,q.y*3.-q.x)).g-.5)+.03*(n3.r-.5)+.015*(n3.a-.5);h+=rp*(.05+.08*(T(vec2(q.x*2.+q.y*6.,q.y*3.-q.x*5.)).r-.5));float cr=ss(.945,.99,T(q+.05*(n2.rg-.5)).b)*ss(.44,.58,n.g);h-=cr*.22;h-=peel*.05;
 vec2 p=q*vec2(12,36);p.x+=.5*mod(floor(p.y),2.);vec2 e=min(fract(p),1.-fract(p))*vec2(.25,.083);float mt=ss(.008,.005,min(e.x,e.y));h=mix(h,.30-.14*mt+.10*(n3.r-.5),hole);a=hole;b=max(peel,rp*.55);c=max(cr,hole*mt);`, C: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*9.);alb=vec3(.66)*(.86+.44*(n.r-.5)+.16*(n2.g-.5));float pe=step(.8,m.z);alb=mix(alb,vec3(.45,.43,.39)*(.8+.4*n2.r),m.z*.75);vec2 p=q*vec2(12,36);p.x+=.5*mod(floor(p.y),2.);float r=h2(mod(floor(p),vec2(12,36)));vec3 br=mix(vec3(.135,.066,.046),vec3(.080,.046,.040),r)*(.7+.7*n3.r);alb=mix(alb,mix(br,vec3(.15,.13,.105),m.w),m.y);
 alb*=1.-.55*m.w*(1.-m.y);float s=ss(.52,.74,T(vec2(q.x*9.,q.y)).r);alb=mix(alb,alb*vec3(.55,.50,.40),.65*s);alb=mix(alb,alb*vec3(.58,.60,.46),.5*ss(.55,.75,T(q+.8).g));ro=.72+.16*(n2.r-.5)-.10*(1.-pe)*ss(.5,.7,n.g)+.12*m.y;ao=1.-.35*m.y-.4*m.w;`},
/* 11 wood: eight weathered planks running along u */ { m: 1.2, amp: 0.006, H: `
 float y=q.y*8.,i=mod(floor(y),8.),f=fract(y),r=h1(i+5.);vec2 o1=vec2(r*3.7,r*9.1);vec4 n=T(q+o1),n2=T(vec2(q.x*2.,q.y*4.)+o1);float e=min(f,1.-f)*.15;
 float jx=abs(fract(q.x+r)-.5);float jn=ss(.0022,.0012,jx*1.2);vec2 kc=vec2(fract(q.x*2.+r*5.)-.5,(f-.35-.3*h1(i+9.))*.25);float kd=length(kc*vec2(1.,1.));float kn=step(.45,h1(i+20.));
 float warp=(f*2.2+.55*(T(vec2(q.x*1.,i/8.+.1*f)).r-.5)*4.+kn*.55*exp(-kd*kd*180.)*sign(kc.y));float ring=fract(warp*5.);float gr=ss(.0,.75,ring)*ss(1.,.82,ring);float fi=T(vec2(q.x*3.,q.y*56.)+o1).r;
 h=.66+(r-.5)*.24+(f-.5)*(h1(i+2.)-.5)*.22+.17*(gr-.5)+.18*(fi-.5);float ck=ss(.70,.80,T(vec2(q.x*2.,q.y*24.)+o1*.7).r)*ss(.45,.6,n.r);h-=ck*.40;h-=.32*ss(.007,.002,e);h=mix(h,.0,max(ss(.0028,.0018,e),jn));
 vec2 nl=vec2(jx-.018,(abs(f-.5)-.28)*.125);float nd=ss(.0036,.0026,length(nl*vec2(1.2,1.2)));h=mix(h,.55,nd);a=max(ss(.0032,.0018,e),jn);b=gr;c=max(ck,nd);`, C: `
 float y=q.y*8.,i=mod(floor(y),8.),f=fract(y),r=h1(i+5.),r2=h1(i+15.);vec2 o1=vec2(r*3.7,r*9.1);vec4 n=T(q+o1),n2=T(vec2(q.x*2.,q.y*40.)+o1);vec3 A=mix(vec3(.150,.098,.058),vec3(.118,.105,.088),ss(.3,.7,r2));alb=A*(.70+.62*m.z*.6+.42*(n2.r-.5)+.45*(n.r-.5))*(.78+.44*r);
 alb*=1.-.80*m.y;alb*=1.-.6*m.w;float jx=abs(fract(q.x+r)-.5);float st=ss(.05,.0,abs(jx-.018))*ss(.45,.65,T(vec2(q.x*4.,q.y*16.)).r);alb=mix(alb,vec3(.045,.030,.022),.6*st);alb*=1.-.3*ss(.05,.0,min(f,1.-f));ro=.74+.18*(n2.r-.5)-.14*m.z+.10*m.y;ao=1.-.8*m.y-.3*m.w;`},
/* 12 plastic: moulded, scuffed, sun-bleached */ { m: 1, amp: 0.0005, H: `
 vec4 n=T(q),n2=T(q*4.);h=.5+.5*(n.r-.5)+.10*(n2.a-.5)+.06*(T(q*2.).a-.5);float s=ss(.90,.97,T(vec2(q.x*2.+q.y,q.y*7.-q.x)).b)*ss(.5,.6,n.g);h-=s*.25;a=s;b=ss(.5,.7,T(q+.4).r);c=n2.r;`, C: `
 alb=vec3(.72)*(.94+.14*(T(q).g-.5));alb=mix(alb,vec3(.80),.35*m.z);alb=mix(alb,vec3(.86),.25*m.y);alb*=1.-.30*ss(.52,.76,T(vec2(q.x*7.,q.y)).r);ro=.34+.24*m.z+.16*m.y+.14*(m.w-.5);ao=1.;`},
/* 13 rubber */ { m: 0.8, amp: 0.0006, H: `vec4 n=T(q),n2=T(q*3.);h=.5+.4*(n.r-.5)+.28*(n2.a-.5)+.16*(T(q*vec2(1,20)).g-.5);a=ss(.55,.7,n2.g);b=0.;c=0.;`, C: `vec4 n=T(q);alb=vec3(.030,.030,.031)*(.8+.6*(n.g-.4));alb=mix(alb,vec3(.095,.09,.08),.42*m.y);ro=.52+.24*(n.r-.5)+.24*m.y;ao=1.;`},
/* 14 fabric: heavy weave with soft wrinkles */ { m: 0.5, amp: 0.004, H: `
 vec2 p=q*100.;vec2 f=fract(p)-.5;float ch=mod(floor(p.x)+floor(p.y),2.);float wv=mix(cos(f.y*3.14)*(1.-.5*f.x*f.x*4.*.5),cos(f.x*3.14)*(1.-.25*f.y*f.y*4.),ch);vec4 n=T(q);h=.18*wv+.35*n.r+.45*(.5+.5*fb(q*vec2(2,3),vec2(2,3),3))+.05*(T(q*4.).a-.5);a=wv;b=ch;c=n.g;`, C: `alb=vec3(.62)*(.68+.32*m.y)*(.95+.10*m.z)*(.92+.3*(T(q*vec2(20,1)).g-.5)*(1.-m.z)+.3*(T(q*vec2(1,20)).g-.5)*m.z+.2*(m.w-.5));ro=.90+.08*(m.w-.5);ao=.70+.30*m.y;`},
/* 15 hull plate: 3 x 1.5 m plates, weld beads, rivets, dents, three coats of paint and the sea */ { m: 6, amp: 0.016, H: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*11.);vec2 p=q*vec2(2,4);float row=mod(floor(p.y),4.);p.x+=.37*row;vec2 id=vec2(mod(floor(p.x),2.),row),f=fract(p),e=min(f,1.-f)*vec2(3.,1.5);float r=h2(id+4.);
 float fr=q.x*10.;h=.46+(r-.5)*.10-.20*pow(abs(cos(3.14159*fr)),1.5)*(.35+.9*T(q*vec2(1,1)+.3).r)*.8+.22*(n.r-.5)+.03*(n2.g-.5);float dent=ss(.62,.8,T(q+.77).r);h-=dent*.28;
 float bw=.012;float wy=ss(bw,bw*.35,e.y),wx=ss(bw,bw*.35,e.x);float rp=.6+.4*cos(q.x*6.28318*300.+2.*n3.r),rq=.6+.4*cos(q.y*6.28318*300.+2.*n3.r);h=max(h,h+wy*.20*rp);h+=wx*.20*rq*(1.-wy);
 float rv=step(1.5,row);vec2 g=vec2(fract(q.x*60.)-.5,0.)*.1;float ry=min(abs(e.y-.055),abs(e.y-.105));float riv=ss(.019,.012,length(vec2(g.x,ry)))*rv;h+=riv*.34;
 float f1=T(q+.31).r*.45+n2.r*.33+n3.g*.22;float ns=max(ss(.16,.0,e.y),ss(.12,.0,e.x)*.8);float down=ss(.55,.0,f.y>.5?9.:f.y)*0.;float rust=ss(.60,.625,f1+.085*ns+.05*riv+down);float coat=ss(.555,.562,T(q+.52).r*.6+n2.g*.25+n3.r*.15)*(1.-rust);h-=rust*(.05-.07*n3.r)+coat*.012;a=rust;b=coat;c=max(max(wx,wy),riv);`, C: `
 vec4 n=T(q),n2=T(q*4.+.2),n3=T(q*11.);alb=vec3(.64)*(.86+.36*(n.r-.5)+.14*(n2.g-.5));alb=mix(alb,vec3(.30,.30,.29)*(.8+.5*n2.r),m.z*.9);float s=ss(.50,.70,T(vec2(q.x*13.,q.y)).r*.7+.3*T(vec2(q.x*31.,q.y*2.)).g);alb=mix(alb,alb*vec3(.72,.47,.30),.72*s);alb=mix(alb,alb*vec3(.5,.52,.44),.45*ss(.52,.7,T(vec2(q.x*4.+.3,q.y)).g));
 vec3 rst=mix(vec3(.055,.030,.020),vec3(.150,.070,.031),ss(.32,.66,n3.r*.6+n2.r*.4));rst=mix(rst,vec3(.225,.112,.050),.35*ss(.58,.72,n3.g));alb=mix(alb,rst,m.y);float sc=ss(.72,.80,T(vec2(q.x*2.,q.y*30.)).r)*ss(.5,.6,n.g);alb=mix(alb,vec3(.42,.41,.40),.35*sc*(1.-m.y));alb*=1.-.25*m.w;alb*=1.+cav*.8;ro=.46+.22*(n2.r-.5)+.16*s+.10*m.z;ro=mix(ro,.88-.14*n3.g,m.y);ao=1.-.15*m.w;`},
/* 16 cable skin: woven black composite, tows as wide as a hand, resin worn off the crowns */ { m: 3, amp: 0.012, H: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*24.+.10*(n2.rg-.5),i=mod(floor(p),24.),f=fract(p)-.5;float tw=mod(i.x+i.y,4.);float over=step(tw,1.5);float u=over>.5?f.x:f.y,v=over>.5?f.y:f.x;float len=over>.5?(f.y+tw-.0):(f.x+(3.-tw));
 float pr=sqrt(max(0.,1.-pow(abs(u)*2.06,2.4)));float k=mod(over>.5?i.y+f.y+.5-(i.x):i.x+f.x+.5-(i.y+2.)+1.,4.);float arch=.55+.45*cos((mod(tw,2.)+(over>.5?-v:v)-.0)*0.)*1.;arch=1.-.35*pow(abs((over>.5?(tw>.5?-1.:1.)*(-f.y):(tw>2.5?1.:-1.)*f.x)-.5)*1.,2.);
 h=.18+.50*pr*arch;h+=.07*(T(over>.5?vec2(p.x*2.,p.y*.0417):vec2(p.y*2.,p.x*.0417)).r-.5);h+=.16*(n.r-.5);float br=ss(.655,.67,T(q+.4).r*.6+n2.r*.4);h-=br*.16*(.5+n2.g);a=pr;b=over;c=br;`, C: `
 vec4 n=T(q),n2=T(q*4.+.2);vec2 p=q*24.;float fb1=T(m.z>.5?vec2(p.x*3.,p.y*.0417):vec2(p.y*3.,p.x*.0417)).r;alb=vec3(.020,.0205,.0215)*(.75+.8*fb1*.6+.15*m.z);alb=mix(alb,vec3(.060,.056,.050)*(.6+.8*n2.g),.60*(1.-m.y)*ss(.35,.6,n.g));alb=mix(alb,vec3(.075,.062,.048)*(.5+fb1),m.w*.8);alb=mix(alb,vec3(.10,.10,.095),.35*ss(.6,.76,T(vec2(q.x*9.,q.y)).r));
 ro=.30+.30*(fb1-.35)+.22*ss(.45,.7,n.r)+.12*(1.-m.y);ro=mix(ro,.85,m.w);ao=.45+.55*m.y;`},
/* 17 asphalt: aggregate, patch, sealed crack */ { m: 2, amp: 0.006, H: `
 vec4 n=T(q),n2=T(q*4.+.2);vec4 w=W(q*4.+.01*n2.rg);float d=mod(w.a,2.),id=floor(w.a/2.)/15.;float st=ss(.62,.18,d);float d2=mod(W(q*2.+.5).a,2.);float big=ss(.55,.25,d2)*step(.55,h2(floor(q*96.+48.)));float pt=ss(.575,.582,T(q+.15).r*.8+.2*n2.r);
 h=.42+.26*st*(.4+.9*id)+.16*big+.34*(n.r-.5)+.06*(n2.a-.5);h=mix(h,.50+.10*st+.2*(n.r-.5)+.05*(n2.a-.5),pt);float cr=ss(.955,.985,T(q+.03*(n2.rg-.5)+.3).b);h-=cr*.35*(1.-pt);float seal=ss(.03,.012,abs(T(q+.15).r*.8+.2*n2.r-.578));h=mix(h,.56,seal*.8);a=st*(.3+.7*id);b=pt;c=max(cr*(1.-pt),seal*.99);`, C: `
 vec4 n=T(q),n2=T(q*4.+.2);float id=floor(W(q*4.+.01*n2.rg).a/2.)/15.;alb=mix(vec3(.030,.030,.030),mix(vec3(.060,.058,.055),vec3(.125,.118,.108),id*id),m.y);alb=mix(alb,vec3(.024,.024,.025)*(.7+.8*m.y),m.z*.75);alb*=.8+.6*(n.r-.4);alb=mix(alb,vec3(.013),m.w*.75);ro=.88-.12*m.y-.10*m.z+.08*(n2.r-.5);ro=mix(ro,.45,step(.985,m.w)*.0+m.w*.5);ao=.70+.35*m.y-.2*m.w;`},
/* 18 rock with moss */ { m: 2.5, amp: 0.05, H: `
 vec4 n=T(q),n2=T(q*3.+.2),n3=T(q*9.);float r=n.r*.55+.28*n2.r+.10*n3.r+.22*sat(n.b);float ms=ss(.50,.60,T(q+.6).r*.5+n2.g*.35+(1.-r)*.3);h=r*.75;float cl=1.-mod(W(q*3.).a,2.);h+=ms*(.06+.10*cl+.05*n3.g);a=ms;b=r;c=cl;`, C: `vec4 n2=T(q*3.+.2),n3=T(q*9.);alb=mix(vec3(.060,.058,.052),vec3(.155,.150,.135),ss(.35,.75,m.z+.25*(n3.r-.5)));alb*=1.+cav*1.2;vec3 mo=mix(vec3(.014,.022,.009),vec3(.062,.080,.022),sat(m.w*.8+.5*(n3.g-.5)));alb=mix(alb,mo,m.y);ro=mix(.78+.2*(n3.r-.5),.96,m.y);ao=.55+.5*m.z;`},
/* 19 paper: printed bills pasted over one another, torn at the edges */ { m: 1.6, amp: 0.0025, H: `
 vec4 n2=T(q*3.+.2),n3=T(q*9.);float lay=0.,id=0.,tear=0.,ink=0.;for(int k=0;k<5;k++){float s=float(k);vec2 N=vec2(3.+mod(s,2.),2.+mod(s+1.,2.));vec2 p=q*N+vec2(h1(s+3.),h1(s+9.));vec2 c0=mod(floor(p),N),f=fract(p);float r=h2(c0+s*7.),r2=h2(c0+s*13.+2.);float an=(r2-.5)*.10;f=(f-.5)*mat2(cos(an),-sin(an),sin(an),cos(an))/vec2(.86+.1*r,.88)+.5;vec2 e=min(f,1.-f)/N*1.6;float d=min(e.x,e.y);
 float t=T(q*2.+s*.27).r*.55+n2.r*.30+n3.r*.15;float tl=mix(.40,.73+.10*r,ss(.0,.07,d));float on=step(0.,d)*step(.22,r);float cover=on*step(t,tl);float ed=on*ss(.014,.0,abs(t-tl));
 float bar=floor(f.x*(5.+5.*r2)),pr=step(.70,f.y)*step(f.y,.90)*step(.12,fract(f.x*(5.+5.*r2)))*step(.10,f.x)*step(f.x,.90)*step(.2,h2(vec2(bar,r*50.)));float ln=floor(f.y*26.);pr=max(pr,step(f.y,.62)*step(.08,f.y)*step(.42,fract(f.y*26.))*step(.10,f.x)*step(f.x,.55+.36*h2(vec2(ln,r*90.)))*.8*step(.18,h2(vec2(floor(f.x*30.),ln+r*9.))));if(r2>.60)pr=max(pr*step(.55,f.y),step(.10,f.x)*step(f.x,.90)*step(.10,f.y)*step(f.y,.50)*(.55+.45*step(.5,fract((f.x+f.y*(r-.5)*3.)*4.))));
 if(cover>.5){lay=s+1.;id=r+s;ink=pr;tear=0.;}tear=max(tear,ed*(1.-cover)*step(lay,s));}
 h=.15+.11*lay+.16*(T(q*vec2(2,3)).g-.5)+.10*ss(.8,.98,T(q*2.).b)+.05*tear;a=fract(id*3.7)*step(.5,lay);b=tear;c=lay<.5?0.:.2+.8*ink;`, C: `vec4 n=T(q),n2=T(q*3.+.2),n3=T(q*9.);float r=m.y;vec3 P=vec3(.42,.39,.31);P=mix(P,vec3(.36,.345,.30),step(r,.4));P=mix(P,vec3(.31,.265,.185),step(.66,r));P=mix(P,vec3(.185,.095,.070),step(.86,r));P=mix(P,vec3(.125,.150,.140),step(.93,r));vec3 I=r>.86?vec3(.36,.33,.26):mix(vec3(.030,.032,.036),vec3(.16,.045,.032),step(.5,fract(r*7.)));alb=mix(P,I,sat((m.w-.2)*1.25)*(.55+.45*n3.r)*step(.01,m.w));alb*=.74+.5*(n2.r-.30);alb=mix(alb,vec3(.46,.44,.39),m.z*.8);alb=mix(alb,vec3(.13,.115,.09)*(.6+.7*n2.g),step(m.w,.01)*(1.-m.z));alb*=1.-.45*ss(.5,.75,T(vec2(q.x*8.,q.y)).r);alb=mix(alb,alb*vec3(.7,.55,.36),.6*ss(.5,.7,n.g));ro=.80+.12*(n2.g-.5);ao=1.-.15*m.z;`},
/* 20 brass: handled bright, tarnished elsewhere */ { m: 0.8, amp: 0.0004, H: `vec4 n=T(q),n2=T(q*3.);h=.5+.35*(n.r-.5)+.12*(T(vec2(q.x*2.,q.y*40.)).g-.5)+.08*(n2.a-.5);a=ss(.44,.66,n.r*.6+n2.g*.4);b=ss(.64,.74,n2.r);c=n.g;`, C: `vec4 n3=T(q*8.);alb=vec3(.60,.405,.165)*(.9+.2*(m.w-.5));alb=mix(alb,vec3(.165,.098,.042),m.y*.82);alb=mix(alb,vec3(.055,.050,.030),m.z*.7);ro=.20+.12*(n3.r-.4)+.30*m.y+.18*m.z;ao=1.;`},
/* 21 ceramic: thick glaze, crazing */ { m: 0.8, amp: 0.0012, H: `vec4 n=T(q);h=.5+.6*(n.r-.5);float cz=ss(.91,.985,T(q*4.).b);h-=cz*.05;a=cz;b=ss(.18,.08,mod(W(q*2.).a,2.))*step(.8,h2(floor(q*96.)+3.));c=n.g;`, C: `alb=vec3(.74,.73,.70)*(.93+.18*(m.w-.5));alb*=1.-.22*m.y;alb=mix(alb,vec3(.10,.06,.035),m.z*.7);alb*=1.-.18*ss(.55,.8,T(vec2(q.x*6.,q.y)).r);ro=.09+.10*sat(m.w-.35)+.12*m.y+.3*m.z;ao=1.;`},
/* 22 skin */ { m: 0.3, amp: 0.0008, H: `vec4 n=T(q),n2=T(q*3.);h=.5+.3*(n.r-.5)+.2*(n2.a-.5)-.2*ss(.8,.95,n2.b);a=n.g;b=0.;c=0.;`, C: `alb=vec3(.34,.185,.125)*(.88+.35*(m.y-.5));ro=.48+.16*(T(q*2.).r-.5);ao=1.;`},
/* 23 tarp: taped weave, packing folds, hem with eyelets, wrinkles */ { m: 2, amp: 0.02, H: `
 vec4 n=T(q),n2=T(q*3.+.2);vec2 p=q*128.;vec2 f=abs(fract(p)-.5);float wv=max(f.x,f.y);vec2 fo=abs(fract(q*vec2(4,4)+.012*(n2.rg-.5))-.5);float fx=ss(.022,.0,.5-fo.x),fy=ss(.022,.0,.5-fo.y);vec2 ci=floor(q*4.);float sg=h2(mod(ci,4.))-.5;
 float wr=.5+.5*fb(vec2(q.x*3.+q.y,q.y*2.-q.x*2.),vec2(1000.),1)*0.;float c1=T(vec2(q.x*1.+q.y,q.y-q.x)).b,c2=T(vec2(q.x*2.-q.y,q.y*2.+q.x)*1.).b;h=.42+.40*(n.r-.5)+.08*sat(c1)*ss(.45,.7,n.g)+.025*sat(c2);h+=fx*.10+fy*.09*sign(sg)+.05*(fo.x-.25)*sg*4.;h+=.012*(wv-.4);
 float hy=(q.y>.5?1.-q.y:q.y)*2.;float hem=ss(.052,.046,hy);h+=hem*.035;vec2 g=vec2((fract(q.x*4.)-.5)*.5,hy-.024);float d=length(g);float ey=ss(.017,.014,d);h+=ey*.07;h=mix(h,.0,ss(.008,.006,d));a=ey;b=max(fx,fy);c=ss(.008,.006,d);`, C: `
 vec4 n=T(q),n2=T(q*3.+.2);vec2 f=abs(fract(q*128.)-.5);alb=vec3(.64)*(.90+.14*(max(f.x,f.y)-.35)+.26*(n.r-.5));alb=mix(alb,vec3(.82),.28*m.z*n2.g);alb=mix(alb,alb*vec3(.50,.46,.38),.62*ss(.50,.72,T(q*vec2(3,1)+.4).g*.6+.4*n2.r));alb=mix(alb,vec3(.30,.26,.20)*(.6+.8*n2.g),m.y);alb*=1.-.9*m.w;ro=.38+.22*(n2.r-.5)+.14*m.z+.14*ss(.5,.7,n.g);ao=1.-.6*m.w+cav*1.5;`},
];
export const LAYER_M = L.map(l => l.m);
export interface TextureLib { A: THREE.Texture; B: THREE.Texture; noise: THREE.Texture; ms: number; mean: number[][] }
/** low = smaller textures for quick previews on weak machines */
export async function buildTextures(renderer: THREE.WebGLRenderer, res = 1024): Promise<TextureLib> {
  const gl = renderer.getContext() as WebGL2RenderingContext, t0 = performance.now(); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear'); const an = gl.getExtension('EXT_texture_filter_anisotropic'); gl.getExtension('KHR_parallel_shader_compile'); renderer.resetState();
  const VS = `#version 300 es\nout vec2 q;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.;q=p*.5+.5;gl_Position=vec4(p,0,1);}`, sh = (t: number, s: string) => { const o = gl.createShader(t)!; gl.shaderSource(o, s); gl.compileShader(o); return o; }, vs = sh(gl.VERTEX_SHADER, VS);
  const start = (fs: string) => { const p = gl.createProgram()!, f = sh(gl.FRAGMENT_SHADER, fs); gl.attachShader(p, vs); gl.attachShader(p, f); gl.linkProgram(p); return { p, f, fs }; }, ready = (o: { p: WebGLProgram; f: WebGLShader; fs: string }) => { if (!gl.getProgramParameter(o.p, gl.LINK_STATUS)) { const log = gl.getShaderInfoLog(o.f) ?? '', ln = +(/0:(\d+)/.exec(log)?.[1] ?? 0); throw new Error('texture shader: ' + log + '\n' + o.fs.split('\n').slice(Math.max(0, ln - 2), ln + 1).join('\n')); } gl.useProgram(o.p); return o.p; };
  const tex = (tgt: number, fmt: number, s: number, layers: number, aniso: number) => { const t = gl.createTexture()!, lv = Math.floor(Math.log2(s)) + 1; gl.bindTexture(tgt, t); tgt === gl.TEXTURE_2D ? gl.texStorage2D(tgt, lv, fmt, s, s) : gl.texStorage3D(tgt, lv, fmt, s, s, layers); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(tgt, k, gl.REPEAT); gl.texParameteri(tgt, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(tgt, gl.TEXTURE_MAG_FILTER, gl.LINEAR); if (an && aniso > 1) gl.texParameterf(tgt, an.TEXTURE_MAX_ANISOTROPY_EXT, aniso); return t; };
  const vao = gl.createVertexArray(), fb = gl.createFramebuffer(); gl.bindVertexArray(vao); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.colorMask(true, true, true, true); const T2 = gl.TEXTURE_2D, TA = gl.TEXTURE_2D_ARRAY, NS = 512;
  const noise = tex(T2, gl.RGBA16F, NS, 1, 1), worley = tex(T2, gl.RGBA16F, NS, 1, 1), H = tex(T2, gl.RGBA16F, res, 1, 1), A = tex(TA, gl.RGBA8, res, LAYERS, 4), B = tex(TA, gl.RGBA8, res, LAYERS, 4);
  const COM = HEAD + `uniform sampler2D uN,uW,uH;\n#define T(u) texture(uN,u)\n#define W(u) textureLod(uW,u,0.)\n`, PH = (l: Layer) => COM + `out vec4 o;void main(){float h=0.,a=0.,b=0.,c=0.;{${l.H}\n}o=vec4(clamp(h,0.,1.),a,b,c);}`;
  const PC = (l: Layer) => COM + `layout(location=0) out vec4 oA;layout(location=1) out vec4 oB;void main(){ivec2 i=ivec2(gl_FragCoord.xy);int S=${res};vec4 m=texelFetch(uH,i,0);\n#define X(dx,dy) texelFetch(uH,ivec2((i.x+dx+S)%S,(i.y+dy+S)%S),0).r\nvec2 gg_=vec2(X(1,0)-X(-1,0),X(0,1)-X(0,-1))*${(l.amp * res / l.m / 2).toFixed(5)};float cav=clamp((m.x-textureLod(uH,q,3.).r)*1.6+(m.x-textureLod(uH,q,5.).r)*.8,-.5,.5);vec3 alb=vec3(.5);float ro=.5,ao=1.;{${l.C}
}vec3 N=normalize(vec3(-gg_,1.));ao*=clamp(1.+min(cav,0.)*1.3,.2,1.);oA=vec4(sqrt(clamp(alb,0.,1.)),m.x);oB=vec4(N.xy*.5+.5,clamp(ro,.02,1.),clamp(ao,0.,1.));}`;
  const progs = [...NOISE.map(n => start(HEAD + 'out vec4 o;' + n)), ...L.flatMap(l => [start(PH(l)), start(PC(l))])]; let last = performance.now(); const pause = async (force = false) => { if (force || performance.now() - last > 80) { gl.flush(); renderer.resetState(); await new Promise(r => setTimeout(r)); last = performance.now(); gl.bindVertexArray(vao); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); } }; await pause(true);
  const draw = (o: { p: WebGLProgram; f: WebGLShader; fs: string }, s: number, targets: (() => void)[]) => { const p = ready(o); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); targets.forEach(t => t()); for (let k = targets.length; k < 2; k++) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + k, T2, null, 0); gl.drawBuffers(targets.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); gl.viewport(0, 0, s, s); ([['uN', noise], ['uW', worley], ['uH', H]] as [string, WebGLTexture][]).forEach(([n, t], i) => { const l = gl.getUniformLocation(p, n); if (l) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(T2, t); gl.uniform1i(l, i); } }); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.deleteProgram(o.p); gl.deleteShader(o.f); }, to = (t: WebGLTexture, k = 0) => () => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + k, T2, t, 0), toL = (t: WebGLTexture, k: number, z: number) => () => gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + k, t, 0, z), mips = (tg: number, t: WebGLTexture) => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(tg, t); gl.generateMipmap(tg); };
  draw(progs[0], NS, [to(noise)]); draw(progs[1], NS, [to(worley)]); mips(T2, noise); await pause();
  for (let i = 0; i < LAYERS; i++) { draw(progs[2 + i * 2], res, [to(H)]); mips(T2, H); draw(progs[3 + i * 2], res, [toL(A, 0, i), toL(B, 1, i)]); await pause(); }
  mips(TA, A); await pause(); mips(TA, B);
  // mean colour of each layer from the 1x1 mip: used for far pixels and for calibrating tints
  const mean: number[][] = [], px = new Uint8Array(4); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, T2, null, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0]); for (let i = 0; i < LAYERS; i++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, A, Math.floor(Math.log2(res)), i); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); mean.push([0, 1, 2].map(k => (px[k] / 255) ** 2)); }
  gl.deleteFramebuffer(fb); gl.deleteVertexArray(vao); gl.deleteTexture(H); gl.deleteTexture(worley); renderer.resetState(); const wrap = (t: WebGLTexture) => new THREE.ExternalTexture(t); return { A: wrap(A), B: wrap(B), noise: wrap(noise), ms: Math.round(performance.now() - t0), mean };
}
