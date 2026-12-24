/** Rain rings on standing water. GLSL, pure function of position (metres) and film time. Needs hash12/hash22/hash32 from GLSL_COMMON.
 *  vec3 rippleNormal(vec2 xz, float t, float amount): world-space normal of a level water surface (Y up) disturbed by falling drops.
 *  amount 0 = still, 1 = steady drizzle (about 30 live rings per square metre), 2 = heavy drips. */
export const RIPPLE_GLSL = /* glsl */`
#ifndef RIPPLE_GLSL
#define RIPPLE_GLSL
/* one layer: a jittered cell grid; each cell drops at its own time and place, then a short packet of rings runs outward and dies */
vec2 rippleLayer(vec2 p,float t,float cell,float life,float seed,float density){
  vec2 g=vec2(0.),q=p/cell,i0=floor(q);
  for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){
    vec2 c=i0+vec2(x,y);vec3 r=hash32(c+seed*17.13);float T=t/life+r.x,n=floor(T),a=T-n;vec3 k=hash32(c*1.37+n*3.71+seed);
    if(k.z>density)continue;
    vec2 d=q-(c+k.xy);float l=length(d)*cell,R=a*life*.21,w=.007+.016*a;                   /* rings run at about 0.2 m/s and spread */
    float s=(l-R)/w;if(abs(s)>3.2||l<1e-4)continue;
    float e=exp(-s*s*.55)*(1.-a)*(1.-a)*smoothstep(0.,.06,a)*smoothstep(1.,.75,l/cell);
    g+=d/max(l/cell,1e-4)*sin(s*3.4)*e*(.5+.8*hash12(c+n));
  }
  return g;
}
vec3 rippleNormal(vec2 xz,float t,float amount){
  if(amount<=.001)return vec3(0,1,0);
  vec2 g=rippleLayer(xz,t,.30,.95,1.,min(1.,.75*amount))+rippleLayer(xz+vec2(3.7,1.9),t+.37,.19,.62,2.,min(1.,.60*amount))*.75;
  g*=.20*min(amount,1.5);
  /* the skin between rings is never quite flat */
  g+=.006*amount*vec2(sin(xz.x*23.+t*2.1+2.*sin(xz.y*9.)),cos(xz.y*21.-t*1.7+2.*sin(xz.x*11.)));
  return normalize(vec3(-g.x,1.,-g.y));
}
#endif
`;
