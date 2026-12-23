/** sign and tube buckets */
export const SIGN_FRAG = /* glsl */`
uniform sampler2D uSigns,uFaces,uNoise;
vec4 row(int k){return texelFetch(uFaces,ivec2(k,int(vAux.w+.5)),0);}
float cov(float d,float px){return clamp(.5-d/px,0.,1.);}
void main(){
  vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;int kind=int(vAux.z+.5);vec3 T=toLin(vTint.rgb);float fk=flicker(vAux.y,uTime);
  vec4 r0=row(0),r1=row(1),r2=row(2),r3=row(3),r4=row(4);bool has=vAux.w>.5;float ppm=max(r2.w,1.);vec2 ts=vec2(textureSize(uSigns,0));
  vec2 p=has?(vUv-r0.xy)/ppm:vUv;vec2 wh=has?r1.xy:vec2(1.);float seed=has?r1.z:floor(vInst*97.);vec4 s=has?texture(uSigns,vUv/ts):vec4(0);vec3 sd=(.5-s.rgb)*2.*r1.w; /* metres, negative inside */
  float px=max(length(dFdx(p)),length(dFdy(p)))+1e-5;vec4 G=texture(uNoise,p*.9+seed*.37),G2=texture(uNoise,p*3.7+seed*.11);vec2 e2=min(p,wh-p);float edge=min(e2.x,e2.y);float V=clamp(dot(N,normalize(cameraPosition-vWorld)),0.,1.);
  float age=r4.x;vec3 e=vec3(0.),alb=T*.3;float ro=.25,metal=0.;
  float a=cov(sd.x,px),b=cov(sd.y,px),c=cov(sd.z,px);
  if(kind==0){float u=.72+.28*smoothstep(0.,.12,edge+(has?0.:1.));e=T*vAux.x*fk*u*(.85+.3*(G.r-.5));alb=T*.35;ro=.2+.2*G.g;}
  else if(kind==1){ /* acrylic face over fluorescent tubes */
    vec3 ink=r2.rgb;bool vert=r4.y>.5;float dep=max(r4.z,.1);vec2 q=vert?p.yx:p;vec2 qs=vert?wh.yx:wh;float n=max(1.,floor(qs.y/.34)),row_=q.y/qs.y*n,ti=floor(row_),tf=(fract(row_)-.5)*qs.y/n;float len=max(1.,floor(qs.x/1.25)),tx=q.x/qs.x*len,tj=floor(tx);float h=hash12(vec2(ti*7.+tj,seed));
    float dead=step(h,.10*age*2.),dim=mix(.62,1.,hash12(vec2(tj+3.,ti+seed)));float L=.0;for(int k=-1;k<2;k++){float d=tf-float(k)*qs.y/n;float hh=hash12(vec2((ti+float(k))*7.+tj,seed));float on=1.-step(hh,.10*age*2.);if(ti+float(k)<0.||ti+float(k)>=n)on=0.;L+=on*dep*dep/(d*d+dep*dep*.55);}
    float endf=smoothstep(.0,.10,min(fract(tx),1.-fract(tx)));L*=(.50+.50*endf)*.58*dim;L=L*.85+.10;L*=mix(.50,1.,smoothstep(0.,.10,edge));
    float dust=smoothstep(.30,.0,p.y/max(wh.y,.2)-.05+.25*(G.r-.5));float run=smoothstep(.55,.75,texture(uNoise,vec2(p.x*1.7+seed,p.y*.13)).r)*smoothstep(-.05,.5,1.-p.y/wh.y);L*=1.-.55*dust*age*1.5*(.4+G2.g)-.45*run*age;
    float bug=step(.90,hash12(floor(p*42.)+seed))*step(p.y/wh.y,.20)*smoothstep(.012,.004,length(fract(p*42.)-.5)/42.);L*=1.-.8*bug*age;
    vec3 face=mix(T,ink,a);face=mix(face,r3.rgb,b*(1.-a));float peel=a*smoothstep(.66,.70,G2.r*.6+G.g*.4+.12*(age-.5));face=mix(face,T*.9,peel);
    vec3 warm=mix(vec3(1.,.93,.80),vec3(1.,.80,.55),hash12(vec2(seed,4.)));if(h<.25)warm*=vec3(.96,1.,.92);e=face*warm*vAux.x*fk*L;alb=face*.45*(1.-.4*dust);ro=.14+.22*G.g+.3*dust;}
  else if(kind==2){ /* channel letter: LED or tube behind milky acrylic, brighter along the middle of each stroke */
    float in_=clamp(-sd.x/max(r1.w,.001),0.,1.);float L=mix(.48,1.,smoothstep(0.,.75,in_));float st=.5+.5*sin((p.x+p.y)*31.4);L*=.93+.07*st*in_;L*=.86+.28*(G.r-.35);float low=smoothstep(.45*wh.y,.18*wh.y,p.y);L*=1.-.35*low*age*G2.r*1.4;e=mix(T,T*T*1.2+T*.2,.25*(1.-in_))*vAux.x*fk*L;e+=vAux.x*fk*L*.05*in_;alb=T*.4+.03;ro=.16+.2*G.g;}
  else if(kind==3){ /* dot matrix */
    vec2 c0=(vUv-r0.xy),ci=floor(c0),cf=c0-ci-.5;float pitch=1./ppm;float on=texelFetch(uSigns,ivec2(r0.xy+ci),0).r;float h=hash12(ci+seed),bad=step(h,.035*age*2.),stuck=step(.9985,h);on=on*(1.-bad)+stuck*.35;float R=length(cf);on=min(on,1.);float pc=px/pitch;float led=cov((R-.30)*pitch,px),lens=smoothstep(.42,.0,R);float bloomy=exp(-R*R*14.);
    float col=hash12(vec2(floor(ci.x/16.),seed));float rowdim=mix(1.,.55,step(col,.08*age)); float near=smoothstep(.9,.35,pc);float I=mix(on*.30,on*(led*1.15+bloomy*.10),near);e=T*vAux.x*fk*I*rowdim*(.8+.4*hash12(ci*1.7+seed));alb=mix(vec3(.012),T*.10+.02,led*near);ro=mix(.55,.18,led*near);N=normalize(N+near*led*.0);}
  else if(kind<=6||kind==7){ /* opaque faces lit by others */
    vec3 ground=T,ink=r2.rgb,i3=r3.rgb;float wood=texture(uNoise,vec2(p.x*.4+seed,p.y*9.)).g;
    if(kind==4){alb=ground*(.80+.5*(G.r-.5));float f=G.r*.45+G2.r*.35+.2*wood;float brush=texture(uNoise,vec2(p.x*1.3,p.y*16.)+seed).r;alb=mix(alb,i3*(.8+.3*brush),c*.95);alb=mix(alb,ink*(.78+.45*brush),max(a,b*.9));float fl=smoothstep(.62,.64,f+.18*(age-.5)+.06*max(a,b)-.02);vec3 under=mix(vec3(.085,.065,.048),vec3(.15,.125,.095),wood);alb=mix(alb,under,fl);ro=mix(.42+.2*G.g,.82,fl);N=normalize(N+(G2.gar-.5)*.05);}
    else if(kind==5){alb=ground*(.92+.18*(G.r-.5));alb=mix(alb,ink,max(a,b));ro=.11+.10*G.g;float cor=min(length(e2-vec2(.03)),edge*1.3+.012);float f=G2.r*.5+G.r*.3+.2*G2.g+.10*smoothstep(.030,.0,edge)+.22*smoothstep(.045,.012,cor)*.6;float t=.80-.16*(age-.5);float chip=smoothstep(t,t+.008,f),halo=smoothstep(t-.10,t,f);vec3 rst=mix(vec3(.05,.024,.014),vec3(.17,.068,.026),G2.g);alb=mix(alb,alb*vec3(.72,.46,.28),halo*.6);alb=mix(alb,rst,chip);ro=mix(ro,.85,chip);float run=smoothstep(.58,.74,texture(uNoise,vec2(p.x*3.1+seed,p.y*.35)).r)*.65*age*1.4;alb=mix(alb,alb*vec3(.62,.40,.25),run);ro+=.25*run;}
    else{float w=smoothstep(.0,.02,edge);float torn=G.r*.5+G2.r*.35+.15*G2.g;bool under=r4.y>.5;float lim=kind==7?.72:.665;lim-=.10*(age-.5);float cut=smoothstep(.10,.0,edge)*.085+smoothstep(.25,.0,min(p.x,p.y))*.05;float d=torn+cut-lim;if(d>0.)discard;alb=ground*(.80+.35*(G.g-.5));if(kind==6&&!under){float band=smoothstep(-px,px,p.y-wh.y*.955)*step(hash12(vec2(seed,2.)),.5);alb=mix(alb,ink*.8,band*(1.-a));}alb=mix(alb,ink*(.9+.3*G2.a),max(a,b)*(under?0.:1.));alb=mix(alb,vec3(.50,.47,.41),smoothstep(-.022,-.004,d)*.8);float wr=texture(uNoise,p*vec2(1.3,.9)+seed).b;alb*=.82+.25*smoothstep(.2,.9,wr);float stn=smoothstep(.5,.72,texture(uNoise,vec2(p.x*1.9,p.y*.4)+seed).r);alb*=mix(vec3(1.),vec3(.62,.50,.36),stn*.8*age*1.3);if(kind==7){float bd=smoothstep(.006+px,.006,edge);alb=mix(alb,vec3(.6,.57,.5),bd);}ro=kind==7?.30+.2*G.g:.62+.2*(G2.g-.5);N=normalize(N+(texture(uNoise,p*vec2(1.3,.9)+seed).rgb-.5)*.18);}
  }
  else{ /* decal: paint straight on the wall, edges eaten away */
    float f=G2.r*.45+G2.g*.25+G.r*.30;float ed=max(max(a,b),0.);float k=max(-min(sd.x,sd.y),-1.);float wornT=.665-.16*(age-.5);float keep=ed*step(f-.35*smoothstep(.0,-.004,min(sd.x,sd.y)+.004)*0.,wornT);if(keep<.5)discard;float sp=G2.a;alb=T*(.72+.4*(G2.g-.5))*(.9+.2*sp);ro=.58+.25*(G.g-.5);}
  writeG(clamp(alb,0.,.9),ro,N,metal,e,0.);
}`;
/** neon and other bare tubes: a bright gas core inside clear or coated glass; the rim goes deep and saturated */
export const TUBE_FRAG = /* glsl */`
void main(){
  vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;vec3 T=toLin(vTint.rgb);float mu=clamp(dot(N,normalize(cameraPosition-vWorld)),0.,1.);float fk=flicker(vAux.y,uTime);
  float core=smoothstep(.35,.95,mu);float path=mix(.45,1.,mu);vec3 deep=T*T/max(max(T.r,max(T.g,T.b)),.05);
  vec3 e=mix(deep*.75,mix(T,vec3(max(T.r,max(T.g,T.b)))*vec3(1.,.90,.80),.17),core)*path*vAux.x*fk;
  float end=step(.5,vAux.z);e=mix(e,deep*vAux.x*fk*.9,end);
  /* faint unevenness of the gas along the tube, slow */
  e*=.94+.06*sin(vUv.y*23.+uTime*1.7+vAux.y*50.);
  writeG(mix(vec3(.05),T*.25,.6),.07,N,0.,e,0.);
}`;
