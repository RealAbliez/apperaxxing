/** The look as GLSL: sky, fog, mist light and grade. Every number comes from the tables through the uniforms in look.ts */
const U = /* glsl */`
uniform highp sampler3D uLkVol;uniform highp sampler2D uLkSky,uLkMapA,uLkMapB;
uniform vec4 uLkRect;/* map origin, 1/size */uniform vec4 uLkF1;/* sigma, fall, ground, lumpy */uniform vec4 uLkF2;/* layer, top, 1/soft, billow */uniform vec4 uLkF3;/* air, 1/air fall, steam, 1/steam fall */uniform vec4 uLkF4;/* noise scale xz, noise scale y, steam foot, - */uniform vec3 uLkOff,uLkPh;
uniform vec3 uLkGlow,uLkBase,uLkASky,uLkFar,uLkMoonD,uLkMoonC,uLkEye;uniform vec4 uLkH;/* 1/glow fall, sky from, 1/(to-from), 1/far distance */
uniform vec4 uLkD0,uLkD1,uLkD2;/* deep haze: near colour + from, far colour + 1/(to-from), top, 1/fall, thickening */uniform vec4 uLkE0[4],uLkE1[4];uniform vec2 uLkE2[4];/* airs: middle + 1/r2, colour + 1/h2, hold and dim */uniform vec4 uLkP0,uLkP1,uLkP2;/* pool: middle + 1/r2, colour + 1/h2, share of amber it pushes aside */uniform vec3 uLkZen,uLkHor,uLkHalo,uLkHaloD,uLkCloud,uLkCity,uLkBankD,uLkBank;uniform vec4 uLkS;/* cover, bank tightness, cloud drift */
`;
/** also usable alone by our own forward shaders: they get the whole look */
export const LOOK_GLSL = U + /* glsl */`
/* night over the sea: ink-blue vault, a slate horizon, thin torn cloud that burns pale where the moon stands behind it, a little of the city's amber on its underside */
vec3 skyRadiance(vec3 d){
  float y=max(d.y,0.),k=1.-y,m=max(dot(d,uLkHaloD),0.),q=1.-m;vec3 c=mix(uLkZen,uLkHor,k*k*k*k*.75+.25*k);
  vec2 p=d.xz/(y+.14);vec2 w=textureLod(uLkSky,p*.021+uLkS.zw*.4,2.).rg-.5;vec2 a=textureLod(uLkSky,p*vec2(.050,.062)+w*.16+uLkS.zw,0.).rg,b=textureLod(uLkSky,p*.171+w*.30+uLkS.zw*1.7,0.).rg;
  float n=a.r*.62+b.r*.26+b.g*.12,thick=smoothstep(.98-uLkS.x,1.32-uLkS.x*.72,n+.10*k),veil=smoothstep(.72-uLkS.x,1.05-uLkS.x*.6,a.g*.6+b.r*.4);
  /* light through cloud: strongest where it is thin, close to the moon */
  float near=exp(-q*26.)+.30*exp(-q*7.)+.075*exp(-q*2.);float disc=exp(-q*900.);
  vec3 lit=uLkHalo*near*(.35+1.1*veil*(1.-.72*thick))+uLkHalo*disc*1.6*(1.-.8*thick);
  vec3 cl=uLkCloud*(.45+.9*(1.-thick)*veil+.7*b.g*thick);c=mix(c,cl+c*.35,.78*thick)+lit*(.30+.70*max(veil,thick));
  c+=uLkCity*k*k*k*k*k*k*(.25+.75*max(thick,.6*veil));
  float bk=max(dot(d,uLkBankD),0.);c+=uLkBank*pow(bk,uLkS.y)*(.55+.7*n);
  return c;
}
float fogSigma(vec3 p){
  float n=texture(uLkVol,p*uLkF4.xyx+uLkOff).r;vec4 b=textureLod(uLkMapB,(p.xz-uLkRect.xy)*uLkRect.zw,0.);
  float h=p.y-uLkF1.z,lump=mix(1.,.12+1.9*n*n*(1.1+n),uLkF1.w),tall=1.+5.*b.b;
  float s=uLkF1.x*exp(-max(h,0.)/(uLkF1.y*tall))*lump*(2.*b.r);
  s+=uLkF2.x*b.r*2.*clamp((uLkF2.y*(1.+1.2*b.b)+(n-.5)*uLkF2.w-h)*uLkF2.z,0.,1.)*(.35+1.3*n);
  s+=uLkF3.z*b.g*exp(-max(p.y-uLkF4.z,0.)*uLkF3.w)*(.08+2.2*n*n);
  if(uLkD2.z>0.)s*=1.+uLkD2.z*smoothstep(0.,1.,(distance(p,uLkEye)-uLkD0.w)*uLkD1.w);
  return s+uLkF3.x*exp(-max(p.y,0.)*uLkF3.y);
}
vec3 fogAmbient(vec3 p,vec3 v){
  float h=p.y-uLkF1.z;vec4 g=textureLod(uLkMapA,(p.xz-uLkRect.xy)*uLkRect.zw,0.);float s=clamp((h-uLkH.y)*uLkH.z,0.,1.);s=s*s*(3.-2.*s);
  float m=max(dot(v,uLkHaloD),0.);m*=m;m*=m;
  vec3 warm=g.rgb*uLkGlow*exp(-max(h,0.)*uLkH.x),sky=uLkASky*mix(.18,1.,s)*(1.+uLkMoonC.x*m);
  float far=1.-exp(-distance(p,uLkEye)*uLkH.w);
  vec3 deep=vec3(0.);if(uLkD1.w>0.){float u=clamp((distance(p,uLkEye)-uLkD0.w)*uLkD1.w,0.,1.);deep=mix(uLkD0.rgb,uLkD1.rgb,u)*u*exp(-max(h-uLkD2.x,0.)*uLkD2.y);}
  if(uLkP0.w>0.){vec3 q=p-uLkP0.xyz;float g=exp(-dot(q.xz,q.xz)*uLkP0.w-q.y*q.y*uLkP1.w);deep+=uLkP1.rgb*g;warm*=1.-uLkP2.x*g;}
  float dim=1.;for(int i=0;i<4;i++){if(uLkE0[i].w<=0.)break;vec3 q=p-uLkE0[i].xyz;float g=exp(-dot(q.xz,q.xz)*uLkE0[i].w-q.y*q.y*uLkE1[i].w);deep+=uLkE1[i].rgb*g;warm*=1.-uLkE2[i].x*g;dim*=1.-uLkE2[i].y*g;}
  return dim*(deep+warm*mix(vec3(1.),vec3(.80,.86,1.),far)+uLkBase*(1.-s)+mix(sky,sky*uLkFar,far));
}
/* fog droplets: a strong forward lobe and a weak backward one */
float lkHg(float c,float g){float d=1.+g*g-2.*g*c;return (1.-g*g)/(12.566371*d*sqrt(d));}
float fogPhase(float c){return mix(lkHg(c,uLkPh.z),lkHg(c,uLkPh.x),uLkPh.y);}
`;
/**
 * Print film in four steps: colour bleeds between the layers (so bright lamps burn pale instead of clipping to one hue), a toe / straight line / long shoulder curve,
 * saturation, then the split tone. Turquoise is found by hue before all this and kept out of the warm tone, so the whale stays the whale.
 */
export const GRADE_GLSL = /* glsl */`
uniform vec4 uLkG1;/* contrast, white, toe, saturation */uniform vec4 uLkG2;/* bleed, curve b, curve c, shadow saturation */uniform vec3 uLkGS,uLkGM,uLkGH;uniform highp sampler2D uLkSky;
uniform vec4 uLkW0,uLkW1,uLkW2;/* window: middle and on/off; picture -> window; gain, weak from, weak gain, stain */
uniform vec4 uLkV0,uLkV1,uLkV2;/* wet patch: middle and on/off; picture -> patch; gain, darkest */
vec3 lkWet(vec3 c,vec2 uv){
  if(uLkV0.z<.5)return c;vec2 d=uv-uLkV0.xy,w=vec2(dot(uLkV1.xy,d),dot(uLkV1.zw,d));float m=exp(-1.2*dot(w,w)),hi=max(c.r,max(c.g,c.b));
  return c*mix(vec3(1.),uLkV2.rgb,m*smoothstep(-.15,.2,(c.b-c.r)/max(hi,1e-5))*smoothstep(uLkV2.w,uLkV2.w*4.,hi));
}
vec3 lkWindow(vec3 c,vec2 uv){
  if(uLkW0.z<.5)return c;vec2 d=uv-uLkW0.xy,w=vec2(dot(uLkW1.xy,d),dot(uLkW1.zw,d)),a=abs(w);float m=smoothstep(1.03,.96,a.x)*smoothstep(1.08,.92,a.y);if(m<=0.)return c;
  float n=textureLod(uLkSky,w*vec2(.42,.10)+.37,1.).r,n2=textureLod(uLkSky,w*vec2(1.7,.16)+.11,0.).g,wk=smoothstep(uLkW2.y-.16,uLkW2.y+.16,w.x);
  float dirt=clamp(smoothstep(.15,-1.05,w.y+(n-.5)*1.3)*.75+smoothstep(.62,1.05,a.x+(n2-.5)*.5)*.55+.35*smoothstep(.55,.8,n2)*smoothstep(.5,-.9,w.y),0.,1.);
  return c*mix(vec3(1.),uLkW2.x*mix(vec3(1.),uLkW2.z*vec3(1.04,.98,.86),wk)*mix(vec3(1.),vec3(.98,.90,.74)*.9,uLkW2.w*dirt)*(1.-uLkW2.w*.45*dirt),m);
}
vec3 lkCurve(vec3 x){vec3 z=pow(x,vec3(uLkG1.x));return z/(z*uLkG2.y+uLkG2.z);}
vec3 grade(vec3 c,vec2 uv){
  c=max(lkWet(lkWindow(c,uv),uv),0.);float cool=min(c.g,c.b)-c.r,whale=clamp(cool/max(max(c.g,c.b),1e-5)*1.7-.25,0.,1.)*smoothstep(.015,.12,c.g);
  float mx=max(c.r,max(c.g,c.b)),l0=dot(c,vec3(.25,.60,.15));/* the hotter the light, the more it spills into the other layers */float bl=uLkG2.x*(.35+.65*smoothstep(.12,3.,mx));c=mix(c,vec3(l0),bl*(1.-.45*whale));
  vec3 y=lkCurve(c);float l=dot(y,vec3(.2126,.7152,.0722));y=max(mix(vec3(l),y,uLkG1.w*mix(1.,.90,smoothstep(.35,.95,l))),0.);
  float s=1.-smoothstep(0.,.21,l),h=smoothstep(.30,.85,l),m=1.-s-h;y=mix(vec3(l),y,mix(1.,uLkG2.w,max(s,0.)*(1.-whale)));vec3 t=uLkGS*max(s,0.)+uLkGM*max(m,0.)+uLkGH*h;t=mix(t,vec3(1.),whale*.85);y*=t;
  /* the base of the film is never quite black, and faintly blue */
  y+=vec3(.0009,.0014,.0019)*uLkG1.z*exp(-l*60.);
  return clamp(y,0.,1.);
}
`;
