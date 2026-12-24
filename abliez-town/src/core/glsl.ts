/** Shared GLSL. Vertex + fragment contract for every G-buffer material. GLSL ES 3.00 (ShaderMaterial, glslVersion: GLSL3). */
export const GLSL_COMMON = /* glsl */`
#define PI 3.14159265359
float hash11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float hash12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float hash13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec2 hash22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
vec3 hash32(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y);}
float vnoise3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hash13(i),hash13(i+vec3(1,0,0)),f.x),mix(hash13(i+vec3(0,1,0)),hash13(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash13(i+vec3(0,0,1)),hash13(i+vec3(1,0,1)),f.x),mix(hash13(i+vec3(0,1,1)),hash13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vnoise(p);p=p*2.03+17.3;a*=.5;}return s/.9375;}
vec3 toLin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
/* must match core/rng.ts flicker() */
float flicker(float seed,float t){if(seed<=0.)return 1.;float hum=.96+.04*sin(t*37.7+seed*91.7);if(fract(seed*7.13)<.8)return hum;float cell=floor(t*9.);return fract(sin(cell*12.9898+seed*78.233)*43758.5453)<.22?.25:hum;}
`;
/** default vertex shader. Define HAS_AUX for buckets with aAux. Materials that move vertices do it in `vec3 deform(vec3 p, vec3 n)` and MUST reuse it in their depth twin */
export const GBUF_VERT = /* glsl */`
in vec4 aTint;in vec4 aMat;
#ifdef HAS_AUX
in vec4 aAux;
#ifdef AUX_BLEND
out vec4 vAux; /* street: wetness must run on between grid points. Flat, every triangle was one tone of wet, and a low camera saw the grid as ruled lines */
#else
flat out vec4 vAux;
#endif
#endif
out vec3 vWorld;out vec3 vObj;out vec3 vNrm;out vec2 vUv;out vec4 vTint;flat out vec4 vMat;flat out float vInst;
uniform float uTime;
#ifndef DEFORM
#define DEFORM(p,n) (p)
#endif
void main(){
  vec3 p=DEFORM(position,normal);vec4 w=vec4(p,1.);vec3 n=normal;vInst=0.;
  #ifdef USE_INSTANCING
  w=instanceMatrix*w;n=mat3(instanceMatrix)*n;vInst=fract(dot(instanceMatrix[3].xyz,vec3(.1031,.2173,.3317)));
  #endif
  w=modelMatrix*w;vNrm=normalize(mat3(modelMatrix)*n);vWorld=w.xyz;vObj=position;vUv=uv;vTint=aTint;vMat=aMat;
  #ifdef USE_INSTANCING_COLOR
  vTint.rgb*=instanceColor;
  #endif
  #ifdef HAS_AUX
  vAux=aAux;
  #endif
  gl_Position=projectionMatrix*viewMatrix*w;
}`;
export const GBUF_FRAG_HEAD = /* glsl */`
precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;
in vec3 vWorld;in vec3 vObj;in vec3 vNrm;in vec2 vUv;in vec4 vTint;flat in vec4 vMat;flat in float vInst;
#ifdef HAS_AUX
#ifdef AUX_BLEND
in vec4 vAux;
#else
flat in vec4 vAux;
#endif
#endif
uniform float uTime;
layout(location=0) out vec4 gAlbedo;   /* linear albedo, perceptual roughness */
layout(location=1) out vec4 gNormal;   /* world normal, metalness 0..1; NEGATIVE = translucency amount (cloth, paper, leaves) */
layout(location=2) out vec4 gEmissive; /* linear HDR radiance, planar mirror mask 0..1 (only surfaces lying on the shot's reflectY plane) */
void writeG(vec3 albedo,float rough,vec3 n,float metal,vec3 emissive,float mirror){gAlbedo=vec4(albedo,clamp(rough,.02,1.));gNormal=vec4(normalize(n),metal);gEmissive=vec4(emissive,mirror);}
/* tangent frame from derivatives: no tangent attribute needed */
mat3 tbn(vec3 N,vec3 p,vec2 uv){vec3 a=dFdx(p),b=dFdy(p);vec2 c=dFdx(uv),d=dFdy(uv);vec3 A=cross(b,N),B=cross(N,a);vec3 T=A*c.x+B*d.x,U=A*c.y+B*d.y;float m=inversesqrt(max(max(dot(T,T),dot(U,U)),1e-20));return mat3(T*m,U*m,N);}
`;
