/* Bristol city centre: browser preview. Streams the tiles written by pipeline/web_export.py. */
{
const $ = id => document.getElementById(id), T = THREE, touch = matchMedia('(pointer:coarse)').matches, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let city;
const cv = $('view'), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mixn = (a, b, t) => a + (b - a) * t;

// ---------------------------------------------------------------- files
let got = 0, want = 1;
const bar = () => { const p = clamp(got / want, 0, 1); $('fill').style.width = (p * 100).toFixed(1) + '%'; $('pct').textContent = `${(got / 1e6).toFixed(0)} of ${(want / 1e6).toFixed(0)} MB`; };
async function bytes(url, count) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!count || !r.body) { const b = await r.arrayBuffer(); if (count) { got += b.byteLength; bar(); } return b; }
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; got += value.length; bar(); }
  const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o.buffer;
}
async function inflate(u8) { return new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); }
const packs = {};
async function piece(name, count) {       // most files sit inside larger packs, see "packs" in city.json
  const at = city && city.packs[name]; if (!at) return bytes(name, count);
  const [f, o, n] = at; packs[f] ??= bytes(f, count).catch(e => { delete packs[f]; throw e; }); return (await packs[f]).slice(o, o + n);
}
async function bin(url, count) {     // header + raw-deflated sections stored as byte planes
  const b = await piece(url, count), hl = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, hl))), out = { h };
  await Promise.all(Object.entries(h.s).map(async ([k, [at, len, n, st]]) => {
    if (!n) { out[k] = new Uint8Array(0); return; }
    const p = await inflate(new Uint8Array(b, 4 + hl + at, len)), q = new Uint8Array(n * st);
    for (let j = 0; j < st; j++) for (let i = 0, a = j * n, c = j; i < n; i++, a++, c += st) q[c] = p[a];
    out[k] = q;
  }));
  return out;
}

// ---------------------------------------------------------------- shaders
const COMMON = `
precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2D;
uniform vec3 uSun, uSunCol, uSkyTop, uSkyLow, uFog, uEye; uniform float uFogD, uNight, uTime, uExp, uAmb; uniform sampler2D uGround; uniform vec4 uGrid;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*ns(p); p=p*2.03+17.; a*=.5; } return s; }
vec3 sky(vec3 d){ float z=max(d.z,0.); vec3 c=mix(uSkyLow,uSkyTop,pow(z,.48)); float s=max(dot(d,uSun),0.); return c+uSunCol*(pow(s,900.)*4.+pow(s,24.)*.10+pow(s,5.)*.05)*(1.-uNight); }
vec3 fogc(vec3 d){ return uFog+uSunCol*pow(max(dot(d,uSun),0.),6.)*.05*(1.-uNight); }
vec3 tone(vec3 c){ c*=uExp; c=max(c,0.); c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=mix(vec3(dot(c,vec3(.21,.72,.07))),c,1.14); return pow(clamp(c,0.,1.),vec3(1./2.2)); }
`;
const VERT = (o) => `
${o.inst ? 'in vec3 position; in vec3 normal; in float aM; in vec3 aT; in vec3 iP; in vec4 iS; in vec3 iC;' : 'in vec3 position; in vec2 aN; in float aM; in vec3 aT; uniform vec3 uO,uQ;'}
out vec3 vP; out vec3 vN; flat out vec3 vT; flat out float vM; out vec3 vL; flat out float vR; out float vD; uniform mat4 uVP;
vec3 dec(vec2 e){ vec3 n=vec3(e,1.-abs(e.x)-abs(e.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); return normalize(n); }
void main(){
  ${o.inst ? `float c=cos(iS.x),s=sin(iS.x); vec3 q=position*vec3(iS.y,iS.w,iS.z); vec3 p=vec3(q.x*c-q.y*s,q.x*s+q.y*c,q.z)+iP; vec3 n=normalize(normal/vec3(iS.y,iS.w,iS.z)); vN=vec3(n.x*c-n.y*s,n.x*s+n.y*c,n.z); vL=position;
  float im=floor(aM+.5); vT=(im==41.||im==25.)?iC*iC*4.:aT*aT*4.; vR=fract(sin(dot(iP.xy,vec2(12.9898,78.233))+iP.z)*43758.5453); if(im==42.) vT=iC*iC*4.;`
  : `vec3 p=position*uQ+uO; vN=dec(max(aN/127.,-1.)); vT=aT*aT*4.; vL=vec3(0.); vR=0.;`}
  vM=floor(aM+.5); vP=p; vec3 e=p-uEye; float k=(vM==25.&&${o.inst ? 'false' : 'true'}||vM==26.)?.0011:(vM==22.&&abs(vN.z)>.9?.0008:0.); vD=length(e); gl_Position=uVP*vec4(uEye+e*(1.-k),1.);
}`;
const FRAG = `
in vec3 vP; in vec3 vN; flat in vec3 vT; flat in float vM; in vec3 vL; flat in float vR; in float vD; out vec4 O;
uniform sampler2DArray uTex; uniform vec4 uMat[49]; uniform vec3 uCol[49]; uniform sampler2D uS0,uS1; uniform mat4 uM0,uM1; uniform float uTx0, uGl; uniform vec3 uShC;
float sh1(sampler2D t, mat4 m, vec3 p, float bias, float tx){ vec4 q=m*vec4(p,1.); vec3 s=q.xyz*.5+.5; if(any(lessThan(s.xy,vec2(.002)))||any(greaterThan(s.xy,vec2(.998)))||s.z>1.) return -1.;
  float a=0.; vec2 r=vec2(h21(gl_FragCoord.xy),h21(gl_FragCoord.yx+9.))-.5; float r0=(r.x+.5)*6.283; for(int i=0;i<8;i++){ float k=float(i)+.5,g=k*2.39996+r0; a+=step(s.z-bias,texture(t,s.xy+vec2(cos(g),sin(g))*sqrt(k*.125)*tx*1.9).r); } return a*.125; }
float shadow(vec3 p, vec3 n){ if(dot(n,uSun)<=0.) return 0.; float a=sh1(uS0,uM0,p+n*.12,.0004,uTx0); if(a<0.||length(p.xy-uShC.xy)>uShC.z) { float b=sh1(uS1,uM1,p+n*.9,.0006,1./4096.); a=b<0.?1.:b; } return a; }
void main(){
  int m=int(vM+.5); vec3 V=normalize(uEye-vP), n=normalize(vN); if(dot(n,V)<0.) n=-n; vec3 T=abs(n.z)>.98?vec3(1.,0.,0.):normalize(vec3(-n.y,n.x,0.)), B=cross(n,T);
  vec4 g=texture(uGround,(vP.xy-uGrid.xy)*uGrid.zw); bool in_=all(lessThan(abs(vP.xy),vec2(1100.,1000.))); float hg=vP.z-g.r, occ=in_?clamp((g.g-vP.z)/13.,0.,1.):0.; float ao=(1.-.62*occ)*(in_?mix(.72,1.,smoothstep(0.,2.2,hg+abs(n.z)*3.)):1.);
  vec3 alb; float lit=0., gloss=0., rough=.0; vec4 mt=uMat[m]; vec3 em=vec3(0.);
  if(mt.x>=0.){ vec2 uv=vec2(dot(vP,T),dot(vP,B)); alb=pow(texture(uTex,vec3(uv/mt.yz,mt.x)).rgb,vec3(2.2))*vT; float d=.62+.76*fbm(vP.xy*.11+vP.z*.07); if(abs(n.z)<.5) d*=.80+.42*ns(vec2(dot(vP,T)*1.3,vP.z*.12)); alb*=mix(1.,d,.75); gloss=mt.w; }
  else { alb=uCol[m]*(m==20||m==33&&false?vec3(1.):vT); gloss=mt.w; }
  if(m==25&&vL==vec3(0.)||m==26){ float w=fbm(vP.xy*4.)+.45*(ns(vP.xy*.35)-.5); alb=mix(uCol[m],vec3(.085),clamp((w-.50)*5.,0.,.8)); }
  vec3 R=reflect(-V,n); float F=.04+.96*pow(1.-max(dot(n,V),0.),5.);
  if(m==20){          // windows
    float r2=fract(vR*57.31), r3=fract(vR*131.7); float bl=(vR<.5&&vL.z>.6+r2*1.4)?1.:0.; vec3 room=mix(vec3(.012,.015,.018),vec3(.06,.055,.047),r3); alb=mix(room,vec3(.33,.31,.28),bl*.7); lit=(r3<.34?1.:0.)*(.35+r2); em=mix(vec3(1.,.60,.27),vec3(.95,.86,.70),fract(vR*311.9))*lit*uNight*.42; vec3 rn=normalize(n+vec3(ns(vP.xy*.9+vP.z)-.5,ns(vP.yx*.9-vP.z)-.5,ns(vP.xz*.9)-.5)*.045); R=reflect(-V,rn); gloss=1.; F=max(F,.09); }
  if(m==39||m==40||m==38){ gloss=1.; F=max(F,.10); if(m!=39) alb=vec3(.10,.11,.12); if(uGl>.5&&m==40){ vec3 rs=sky(normalize(vec3(R.xy,max(R.z,.02)))); float hb=texture(uGround,(vP.xy+R.xy*22.-uGrid.xy)*uGrid.zw).g; rs=mix(rs,vec3(.20,.17,.14)*(uSunCol*.18+uSkyLow*.5),max(smoothstep(-3.,4.,hb-vP.z-R.z*22.),smoothstep(.05,-.15,R.z))); float a=clamp(F*1.3+.10,0.,1.); O=vec4(tone(rs)*a*.9,a); return; } }
  if(m==39){ vec2 c=floor(vec2(vL.x+vL.y,vL.z)*vec2(2.2,2.1)+vR*50.); float sf=step(fract(vL.z*2.1),.12); vec3 gd=.16+.20*vec3(h21(c),h21(c+7.),h21(c+13.)); vec3 wl=mix(vec3(.34,.31,.27),vec3(.13,.14,.16),fract(vR*91.7)); alb=wl; if(vL.z>.45&&vL.z<2.1&&fract(vR*37.3)>.35) alb=mix(gd,vec3(.09),sf); em=alb*vec3(1.,.86,.66)*(.22+.5*uNight); alb*=.25; }
  if(m==44){          // distant buildings
    float u=dot(vP,T)/2.7, v=(vP.z-g.r*0.)/2.9; vec2 f=fract(vec2(u,v)); float w=step(abs(f.x-.5),.21)*step(abs(f.y-.5),.27)*step(abs(n.z),.5); float r=h21(floor(vec2(u,v))+floor(vT.xy*40.)); float fade=1.-smoothstep(500.,1800.,vD); alb=mix(alb,mix(vec3(.03,.035,.04),vec3(.16),r),mix(.22,w,fade)); em=vec3(1.,.66,.34)*w*step(.8,r)*uNight*.34*max(fade,.35); gloss=w*.6*fade; }
  if(m==45){ float a=fbm(vP.xy*.0042),b=fbm(vP.xy*.05); vec3 fld=mix(vec3(.070,.105,.030),vec3(.14,.155,.06),step(.5,h21(floor(vP.xy/190.+a*3.)))); alb=mix(fld,mix(vec3(.02,.034,.013),vec3(.05,.07,.024),b),smoothstep(.46,.56,a)); if(vT.x>.5) alb=mix(vec3(.10,.12,.06),vec3(.17,.165,.15),b); }
  if(m==15) alb*=vec3(.74,.62,.80); if(m==29){ alb=mix(alb,alb*vec3(1.25,1.2,.8),vR); }
  if(m==28){          // water
    vec2 p=vP.xy; float t=uTime, a=1./(1.+vD*.012); float e=.35; vec2 q1=p*.32+vec2(t*.10,t*.05),q2=p*1.35-vec2(t*.16,-t*.12),q3=p*4.7+vec2(-t*.3,t*.35);
    #define W(o) (ns(q1+(o)*.32)*.62+ns(q2+(o)*1.35)*.22+ns(q3+(o)*4.7)*.06)
    float h0=W(vec2(0.)); vec2 gr=vec2(W(vec2(e,0.))-h0,W(vec2(0.,e))-h0)/e; n=normalize(vec3(-gr*(.24*a+.035),1.)); R=reflect(-V,n); R.z=abs(R.z); F=.02+.98*pow(1.-max(dot(n,V),0.),5.); alb=vec3(.020,.032,.026)*vT; gloss=1.; ao=1.;
    vec3 rp=vP+R*(9./max(R.z,.12)); float hb=texture(uGround,(rp.xy-uGrid.xy)*uGrid.zw).g; float bk=smoothstep(rp.z-4.,rp.z+6.,hb)*step(abs(rp.x),1100.)*step(abs(rp.y),1000.); em=mix(sky(R),mix(vec3(.17,.145,.12),vec3(.02,.017,.013),uNight)*(.5+.5*(1.-uNight)),bk*.8)*F*.82; F=0.; }
  if(m==27){ em=vT*(.25+uNight*7.); } if(m==31) em=vT*uNight*1.2; if(m==35) em=vec3(.5,.01,.01)*(1.+uNight*5.);
  float sh=shadow(vP,n), nl=max(dot(n,uSun),0.); if(m==29) nl=nl*.65+.35*max(dot(-n,uSun)*.6+.4,0.)*.8;
  vec3 am=mix(uSkyLow*.62+vec3(.10,.09,.075)*uSunCol*.25,uSkyTop*.75+uSkyLow*.62,n.z*.5+.5)*ao*uAmb; am=mix(am,dot(am,vec3(.3,.6,.1))*vec3(1.08,1.,.93),.42*(1.-uNight)); vec3 c=alb*(uSunCol*nl*sh+am*1.25);
  vec3 H=normalize(uSun+V); float sp=pow(max(dot(n,H),0.),mix(18.,420.,gloss));
  if(gloss>.02&&m!=28){ vec3 rs=sky(normalize(vec3(R.xy,max(R.z,.0)+.02))); if(R.z<.12||in_&&m==20){ float rz=vP.z+R.z*22.; vec2 rq=vP.xy+R.xy*22.; float hb=texture(uGround,(rq-uGrid.xy)*uGrid.zw).g; float bk=in_?smoothstep(-3.,4.,hb-rz):0.; rs=mix(rs,vec3(.20,.17,.14)*(uSunCol*.18+uSkyLow*.5),max(bk,smoothstep(.05,-.15,R.z))); } c+=rs*F*gloss*mix(1.,ao,.5); }
  bool metal=m==23||m==24||m==30||m==37; if(metal){ vec3 rs=sky(normalize(vec3(R.xy,abs(R.z)*.7+.1))); c=alb*(rs*.85*ao+uSunCol*(nl*.25+sp*1.5)*sh+am*.25); } else c+=uSunCol*sp*sh*gloss*(m==28?2.2:.9)*step(0.,nl-.001);
  if(uNight>.01&&in_){ c+=alb*vec3(1.,.66,.36)*g.b*uNight*2.1*exp(-max(hg-1.,0.)/4.5)*(.55+.45*abs(n.z)); if(m==28) c+=vec3(1.,.66,.36)*g.b*uNight*.10; }
  c+=em; float f=1.-exp(-vD*uFogD); c=mix(c,fogc(-V),f*.92); O=vec4(tone(c),1.);
}`;

// ---------------------------------------------------------------- renderer
const gl = cv.getContext('webgl2', { antialias: true, powerPreference: 'high-performance' });
if (!gl || typeof DecompressionStream === 'undefined') { $('load').classList.add('dead'); $('msg').textContent = 'This browser can’t run the 3D view. The finished renders still work.'; $('stills').hidden = false; return_(); }
function return_() { bindStills(); throw new Error('3D view not supported'); }
const ren = new T.WebGLRenderer({ canvas: cv, context: gl }); ren.setClearColor(0x9fb4c8); ren.autoClear = false;
const cam = new T.PerspectiveCamera(55, 1, .3, 30000); cam.up.set(0, 0, 1);
const U = { uSun: { value: new T.Vector3() }, uSunCol: { value: new T.Vector3() }, uSkyTop: { value: new T.Vector3() }, uSkyLow: { value: new T.Vector3() }, uFog: { value: new T.Vector3() }, uEye: { value: new T.Vector3() }, uFogD: { value: 1e-4 }, uNight: { value: 0 }, uTime: { value: 0 }, uExp: { value: 1 }, uAmb: { value: 1 }, uGround: { value: null }, uGrid: { value: new T.Vector4() }, uVP: { value: new T.Matrix4() }, uTex: { value: null }, uMat: { value: [] }, uCol: { value: [] }, uS0: { value: null }, uS1: { value: null }, uM0: { value: new T.Matrix4() }, uM1: { value: new T.Matrix4() }, uTx0: { value: 1 / 4096 }, uShC: { value: new T.Vector3() }, uGl: { value: 0 }, uCut: { value: new T.Vector4() } };
const mk = (v, f, extra = {}, o = {}) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { ...U, ...extra }, vertexShader: COMMON + v, fragmentShader: COMMON + f, side: T.DoubleSide, ...o });
const mInst = mk(VERT({ inst: true }), FRAG), mGlass = mk(VERT({ inst: true }), FRAG, { uGl: { value: 1 } }, { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }), mTile = (o, q) => { const m = mk(VERT({ inst: false }), FRAG, { uO: { value: new T.Vector3(...o) }, uQ: { value: new T.Vector3(...q) } }); return m; };
// depth-only versions for the shadow maps
const DF = 'out vec4 O; void main(){ O=vec4(1.); }', DV = i => i ? 'in vec3 position; in vec3 iP; in vec4 iS; uniform mat4 uL; void main(){ float c=cos(iS.x),s=sin(iS.x); vec3 q=position*vec3(iS.y,iS.w,iS.z); gl_Position=uL*vec4(vec3(q.x*c-q.y*s,q.x*s+q.y*c,q.z)+iP,1.); }' : 'in vec3 position; uniform vec3 uO,uQ; uniform mat4 uL; void main(){ gl_Position=uL*vec4(position*uQ+uO,1.); }';
const uL = { value: new T.Matrix4() }, mInstD = mk(DV(1), DF, { uL }), mTileD = u => mk(DV(0), DF, { uL, uO: u.uO, uQ: u.uQ });
// simple panes that stand in for the modelled windows further away
const WINV = `in vec2 position; in vec3 iP; in float iR; in vec2 iS; in float iK; in vec3 iC; uniform vec3 uO,uQ; uniform vec4 uCut; uniform vec4 uW[15]; uniform mat4 uVP; out vec2 vU; out vec2 vZ; out vec3 vP; out vec3 vN; flat out vec3 vC; flat out float vR; flat out float vK; out float vD;
void main(){ vec3 b=iP*uQ+uO; int k=int(iK+.5); vec4 w=uW[k]; float a=iR/65535.*6.2831853,c=cos(a),s=sin(a); vec2 z=vec2(w.x*iS.x/1024.,w.y*iS.y/1024.); vec3 q=vec3((position.x-.5)*z.x,-.03,position.y*z.y); vec3 p=vec3(q.x*c-q.y*s,q.x*s+q.y*c,q.z)+b; vN=vec3(s,-c,0.); vU=position; vZ=z; vP=p; vC=iC*iC*4.; vK=w.z; vR=fract(sin(dot(b.xy,vec2(12.9898,78.233))+b.z)*43758.5453); vD=distance(p,uEye); gl_Position=uVP*vec4(uEye+(p-uEye)*.9996,1.); if(distance(b,uCut.xyz)<uCut.w) gl_Position=vec4(2.,2.,2.,1.); }`;
const WINF = `in vec2 vU; in vec2 vZ; in vec3 vP; in vec3 vN; flat in vec3 vC; flat in float vR; flat in float vK; in float vD; out vec4 O;
void main(){ vec3 V=normalize(uEye-vP),n=normalize(vN); if(dot(n,V)<0.) n=-n; vec2 p=vU*vZ; float px=fwidth(p.x)+fwidth(p.y); float b=.075; float fr=max(step(min(p.x,vZ.x-p.x),b),step(min(p.y,vZ.y-p.y),b)); float nx=vK<.5?2.:(vK<1.5?1.:(vK<2.5?3.:0.)), ny=vK<.5?4.:(vK<1.5?2.:0.);
  if(nx>0.){ vec2 g=vec2(abs(fract(vU.x*nx+.5)-.5)*vZ.x/nx, ny>0.?abs(fract(vU.y*ny+.5)-.5)*vZ.y/ny:9.); fr=max(fr,(1.-smoothstep(.018,.018+px,min(g.x,g.y)))*clamp(.05/px,0.,1.)); }
  float r2=fract(vR*57.31),r3=fract(vR*131.7); vec3 room=mix(vec3(.014,.018,.021),vec3(.06,.055,.047),r3); float bl=(vR<.5&&vU.y>.35+r2*.6)?1.:0.; vec3 a=mix(room,vec3(.33,.31,.28),bl*.7), em=mix(vec3(1.,.60,.27),vec3(.95,.86,.70),fract(vR*311.9))*(r3<.34?1.:0.)*(.35+r2)*uNight*.42;
  if(vK>2.5&&vK<3.5){ vec2 c=floor(p*vec2(2.2,2.1)+vR*50.); a=.10+.16*vec3(h21(c),h21(c+7.),h21(c+13.)); em=(vec3(.34,.31,.27)*.5+a)*vec3(1.,.86,.66)*(.22+.5*uNight); if(p.y<.55||p.y>vZ.y-.2) {a=vC*.8; em*=0.; } nx=0.; }
  if(vK>3.5&&vK<4.5){ a=vC*.8; fr=0.; em*=0.; if(vU.y>.55&&abs(vU.x-.5)<.3&&vR>.5) a*=.4; } if(vK>4.5){ a=vC*(.55+.45*step(.4,fract(p.y*5.))); fr=0.; em*=0.; }
  vec4 g=texture(uGround,(vP.xy-uGrid.xy)*uGrid.zw); float ao=1.-.55*clamp((g.g-vP.z)/13.,0.,1.); vec3 am=(uSkyTop*.35+uSkyLow*.65)*ao*uAmb; vec3 R=reflect(-V,n); float F=.09+.91*pow(1.-max(dot(n,V),0.),5.); vec3 rs=sky(normalize(vec3(R.xy,max(R.z,.02)))); float rz=vP.z+R.z*22.; float hb=texture(uGround,(vP.xy+R.xy*22.-uGrid.xy)*uGrid.zw).g; rs=mix(rs,vec3(.20,.17,.14)*(uSunCol*.18+uSkyLow*.5),max(smoothstep(-3.,4.,hb-rz),smoothstep(.05,-.15,R.z)));
  vec3 c=a*(am*1.2+uSunCol*max(dot(n,uSun),0.)*.35)+rs*F*step(vK,4.5)+em; c=mix(c,(vK>2.5?vC:vec3(.80)*vC)*(am*1.2+uSunCol*max(dot(n,uSun),0.)*.6),fr*step(vK,3.5)); float f=1.-exp(-vD*uFogD); O=vec4(tone(mix(c,fogc(-V),f*.92)),1.); }`;
const uW = { value: [] };
const dome = new T.Mesh(new T.PlaneGeometry(2, 2), mk('in vec3 position; out vec2 q; void main(){ q=position.xy; gl_Position=vec4(position.xy,.99999,1.); }', `in vec2 q; out vec4 O; uniform mat4 uInv; void main(){ vec4 a=uInv*vec4(q,1.,1.); vec3 d=normalize(a.xyz/a.w-uEye); vec3 c=sky(d); if(d.z>0.){ vec2 p=d.xy/(d.z+.12)*1.15+vec2(uTime*.0012,0.); float k=fbm(p*1.3+fbm(p*2.1)*.7); float a=smoothstep(.50,.80,k)*smoothstep(.015,.16,d.z); vec3 cl=mix(uSkyLow*1.25,vec3(1.)*uSunCol*.34+uSkyLow*.55,smoothstep(.5,.85,k)); c=mix(c,cl,a*mix(.85,.35,uNight)); if(uNight>.5){ vec2 g=d.xy/(d.z+.3)*150.,s=floor(g),o=vec2(h21(s+3.),h21(s+5.))*.7+.15; float m=h21(s); c+=vec3(.42,.45,.5)*step(.985,m)*smoothstep(.10,.0,length(g-s-o))*(.3+.7*h21(s+9.))*uNight*(1.-a); } } c=mix(fogc(d),c,smoothstep(-.005,.07,d.z)); O=vec4(tone(c),1.); }`, { uInv: { value: new T.Matrix4() } }, { depthTest: false, depthWrite: false })); dome.frustumCulled = false;
const signsMat = mk('in vec2 position; in vec3 iP; in float iA; in vec2 iS; in vec4 iU; in float iD; uniform mat4 uVP; out vec2 vU; flat out float vK; out float vD; out vec3 vP; void main(){ float c=cos(iA),s=sin(iA); vec3 p=iP+vec3(c,s,0.)*(position.x-.5)*iS.x+vec3(0.,0.,(position.y-.5)*iS.y)+vec3(s,-c,0.)*.03; vU=iU.xy+iU.zw*vec2(position.x,1.-position.y); vK=iD; vP=p; vD=distance(p,uEye); gl_Position=uVP*vec4(uEye+(p-uEye)*.999,1.); }', 'in vec2 vU; flat in float vK; in float vD; in vec3 vP; out vec4 O; uniform sampler2D uA; void main(){ float a=texture(uA,vU).r; if(a<.35) discard; vec3 c=(vK>.5?vec3(.9,.88,.82):vec3(.03))*(uSkyTop*.5+uSkyLow*.6+uSunCol*.18); c+=vK*vec3(1.,.95,.85)*uNight*.7; O=vec4(tone(mix(c,uFog,1.-exp(-vD*uFogD))),1.); }', { uA: { value: null } });

// ---------------------------------------------------------------- scene state
const scene = new T.Scene(), shScene = new T.Scene(), tiles = []; scene.matrixWorldAutoUpdate = shScene.matrixWorldAutoUpdate = false; scene.add(dome); dome.renderOrder = -10;
let lib, ground, Q = touch ? 1 : 2, needSh0 = true, needSh1 = true, ready = false;
const RANGE = [70, 105, 165], TR = [80, 110, 150], SHN = [1024, 2048, 4096]; let R = RANGE[Q];
const far = n => { const t = new T.WebGLRenderTarget(n, n, { minFilter: T.NearestFilter, magFilter: T.NearestFilter, generateMipmaps: false }); t.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); return t; };
let s0, s1;
function shadowTargets() { s0?.dispose(); s1?.dispose(); s0 = far(SHN[Q]); s1 = far(Q ? 4096 : 2048); U.uS0.value = s0.depthTexture; U.uS1.value = s1.depthTexture; U.uTx0.value = 1 / SHN[Q]; needSh0 = needSh1 = true; }

function tileMesh(b, box) {
  const ib = new T.InterleavedBuffer(new Uint16Array(b.v.buffer), 6), ib8 = new T.InterleavedBuffer(b.v, 12), ibn = new T.InterleavedBuffer(new Int8Array(b.v.buffer), 12), d = new Int32Array(b.i.buffer), ix = new Uint32Array(d.length); let a = 0; for (let i = 0; i < d.length; i++) { a += d[i]; ix[i] = a; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('aM', new T.InterleavedBufferAttribute(ib8, 1, 6)); g.setAttribute('aT', new T.InterleavedBufferAttribute(ib8, 3, 7, true)); g.setAttribute('aN', new T.InterleavedBufferAttribute(ibn, 2, 10)); g.setIndex(new T.BufferAttribute(ix, 1));
  g.boundingSphere = new T.Sphere(new T.Vector3((box[0] + box[3]) / 2, (box[1] + box[4]) / 2, (box[2] + box[5]) / 2), Math.hypot(box[3] - box[0], box[4] - box[1], box[5] - box[2]) / 2);
  const m = new T.Mesh(g, mTile(b.h.o, b.h.q)), s = new T.Mesh(g, mTileD(m.material.uniforms)); s.frustumCulled = false; m.matrixAutoUpdate = s.matrixAutoUpdate = false; return [m, s];
}
const quad = new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]);
function paneMesh(b, box) {
  const n = b.w.length / 16; if (!n) return null; const a = new T.InstancedInterleavedBuffer(new Uint16Array(b.w.buffer), 8), c = new T.InstancedInterleavedBuffer(b.w, 16), g = new T.InstancedBufferGeometry(); g.instanceCount = n;
  g.setAttribute('position', new T.BufferAttribute(quad, 2)); g.setAttribute('iP', new T.InterleavedBufferAttribute(a, 3, 0)); g.setAttribute('iR', new T.InterleavedBufferAttribute(a, 1, 3)); g.setAttribute('iS', new T.InterleavedBufferAttribute(a, 2, 4)); g.setAttribute('iK', new T.InterleavedBufferAttribute(c, 1, 12)); g.setAttribute('iC', new T.InterleavedBufferAttribute(c, 3, 13, true));
  g.boundingSphere = new T.Sphere(new T.Vector3((box[0] + box[3]) / 2, (box[1] + box[4]) / 2, (box[2] + box[5]) / 2), Math.hypot(box[3] - box[0], box[4] - box[1], box[5] - box[2]) / 2 + 5);
  const m = new T.Mesh(g, mk(WINV, WINF, { uW, uO: { value: new T.Vector3(...b.h.o) }, uQ: { value: new T.Vector3(...b.h.q) } })); m.matrixAutoUpdate = false; return m;
}
// unpack facade parts of one tile: x y z rot sx sz | kind | tint
function parts(b, u8) { const n = u8.length / 16, a = new Uint16Array(u8.buffer), f = new Float32Array(n * 6), k = new Uint8Array(n), c = new Uint8Array(n * 3), [ox, oy, oz] = b.h.o, [qx, qy, qz] = b.h.q; for (let i = 0; i < n; i++) { const j = i * 8; f[i * 6] = a[j] * qx + ox; f[i * 6 + 1] = a[j + 1] * qy + oy; f[i * 6 + 2] = a[j + 2] * qz + oz; f[i * 6 + 3] = a[j + 3] / 65535 * 6.2831853; f[i * 6 + 4] = a[j + 4] / 1024; f[i * 6 + 5] = a[j + 5] / 1024; k[i] = u8[i * 16 + 12]; c.set(u8.subarray(i * 16 + 13, i * 16 + 16), i * 3); } return { n, f, k, c }; }

// pools of instanced parts, refilled around the viewer
const pools = {};
function pool(name) {
  if (pools[name]) return pools[name]; const p = lib.h.parts[name], g = new T.InstancedBufferGeometry(); g.setIndex(lib.ix); g.setDrawRange(p.i0, p.n); g.setAttribute('position', lib.P); g.setAttribute('normal', lib.N); g.setAttribute('aM', lib.M); g.setAttribute('aT', lib.T);
  const m = new T.Mesh(g, p.glass ? mGlass : mInst), s = new T.Mesh(g, mInstD); m.frustumCulled = s.frustumCulled = false; m.matrixAutoUpdate = s.matrixAutoUpdate = false; m.visible = s.visible = false; scene.add(m); shScene.add(s); return pools[name] = { g, m, s, cap: 0, n: 0, tall: name.startsWith('prop:') || ['balcony', 'bay', 'canopy', 'awning', 'cornice', 'stack', 'dormer', 'urn', 'doorcase', 'pot'].some(k => name.startsWith(k)) };
}
function grow(p, n) { if (n <= p.cap) return; p.cap = Math.ceil(n * 1.4) + 16; const d = new T.InstancedInterleavedBuffer(new Float32Array(p.cap * 7), 7), c = new T.InstancedBufferAttribute(new Uint8Array(p.cap * 3), 3, true); d.setUsage(T.DynamicDrawUsage); c.setUsage(T.DynamicDrawUsage); p.g._maxInstanceCount = undefined;     // three.js otherwise keeps the first buffer's size as the limit
  p.d = d; p.c = c; p.g.setAttribute('iP', new T.InterleavedBufferAttribute(d, 3, 0)); p.g.setAttribute('iS', new T.InterleavedBufferAttribute(d, 4, 3)); p.g.setAttribute('iC', c); }
const props = {};      // name -> Float32Array x y z rot scale r g b
const eye0 = new T.Vector3(1e9, 0, 0); let stale = true;
function gather() {
  const e = cam.position, bag = {}, r2 = R * R, near = [];
  for (const t of tiles) { const b = t.c, dx = Math.max(b[0] - e.x, 0, e.x - b[3]), dy = Math.max(b[1] - e.y, 0, e.y - b[4]), dz = Math.max(0, e.z - b[5]); t.dist = Math.hypot(dx, dy, dz); if (t.dist < R) for (const q of [t.wu, t.du]) if (q) near.push(q); }
  const names = lib.h.units, cnt = new Uint32Array(names.length);
  for (const q of near) { const f = q.f; q.hit ??= new Uint8Array(q.n); for (let i = 0, j = 0; i < q.n; i++, j += 6) { const x = f[j] - e.x, y = f[j + 1] - e.y, z = f[j + 2] - e.z, h = x * x + y * y + z * z < r2 ? 1 : 0; q.hit[i] = h; cnt[q.k[i]] += h; } }
  const at = names.map((n, i) => { if (!cnt[i] && !pools[n]) return null; const p = pool(n); grow(p, cnt[i]); p.n = 0; return p; });
  for (const q of near) for (let i = 0, j = 0; i < q.n; i++, j += 6) if (q.hit[i]) { const p = at[q.k[i]], d = p.d.array, k = p.n * 7, f = q.f; d[k] = f[j]; d[k + 1] = f[j + 1]; d[k + 2] = f[j + 2]; d[k + 3] = f[j + 3]; d[k + 4] = f[j + 4]; d[k + 5] = f[j + 5]; d[k + 6] = 1; const c = p.c.array, m = p.n * 3, w = i * 3; c[m] = q.c[w]; c[m + 1] = q.c[w + 1]; c[m + 2] = q.c[w + 2]; p.n++; }
  for (const p of at) if (p) done(p);
  for (const [k, a] of Object.entries(props)) {
    const tree = k.startsWith('prop:tree'), boat = /narrowboat|yacht|cruiser|ferry/.test(k), lim = tree ? TR[Q] : boat ? 1600 : /lamp|shrub/.test(k) ? 420 : R * 1.3, l2 = lim * lim, p = pool(k); let n = 0; for (let i = 0; i < a.length; i += 8) if ((a[i] - e.x) ** 2 + (a[i + 1] - e.y) ** 2 + (a[i + 2] - e.z) ** 2 < l2) n++;
    grow(p, n); p.n = 0; for (let i = 0; i < a.length; i += 8) if ((a[i] - e.x) ** 2 + (a[i + 1] - e.y) ** 2 + (a[i + 2] - e.z) ** 2 < l2) { const d = p.d.array, j = p.n * 7, s = a[i + 4]; d[j] = a[i]; d[j + 1] = a[i + 1]; d[j + 2] = a[i + 2]; d[j + 3] = a[i + 3]; d[j + 4] = d[j + 5] = d[j + 6] = s; p.c.array.set([a[i + 5], a[i + 6], a[i + 7]], p.n * 3); p.n++; } done(p);
  }
  U.uCut.value.set(e.x, e.y, e.z, R); blob.material.uniforms.uTC.value = TR[Q]; eye0.copy(e); stale = false; needSh0 = true;
}
function done(p) { p.g.instanceCount = p.n; p.m.visible = p.n > 0; p.s.visible = p.n > 0 && p.tall; if (p.n) { p.d.needsUpdate = p.c.needsUpdate = true; p.d.updateRange.count = p.n * 7; p.c.updateRange.count = p.n * 3; } }
// distant trees: soft round crowns
let blob, blobMat;
function makeBlobs(list, detail) {
  const s = new T.IcosahedronGeometry(1, detail), g = new T.InstancedBufferGeometry(); g.setAttribute('position', s.getAttribute('position')); g.setAttribute('iP', new T.InstancedBufferAttribute(list, 4)); g.instanceCount = list.length / 4;
  blob = new T.Mesh(g, blobMat ??= mk('in vec3 position; in vec4 iP; uniform mat4 uVP; uniform float uTC; out vec3 vN; out vec3 vP; out float vD; flat out float vR; void main(){ vR=fract(sin(dot(iP.xy,vec2(12.9,78.2)))*43758.5); float w=1.+.34*(ns(position.xy*2.6+iP.xy)+ns(position.yz*3.3-iP.xy)-1.); vec3 c=iP.xyz+vec3(0.,0.,6.6*iP.w); vec3 p=c+position*w*vec3(3.9,3.9,3.6)*iP.w; vN=position; vP=p; vD=distance(p,uEye); gl_Position=uVP*vec4(p,1.); if(distance(iP.xyz,uEye)<uTC) gl_Position=vec4(2.,2.,2.,1.); }', 'in vec3 vN; in vec3 vP; in float vD; flat in float vR; out vec4 O; void main(){ vec3 n=normalize(vN+ .9*vec3(ns(vP.xy*1.9)-.5,ns(vP.yz*1.9)-.5,ns(vP.zx*1.9)-.5)); vec3 a=mix(vec3(.034,.062,.014),vec3(.075,.095,.024),vR)*(.65+.7*ns(vP.xz*2.6+vP.y)); vec3 c=a*(uSunCol*max(dot(n,uSun)*.8+.2,0.)+(uSkyTop*.7+uSkyLow*.6)*(n.z*.35+.65)); O=vec4(tone(mix(c,uFog,(1.-exp(-vD*uFogD))*.92)),1.); }', { uTC: { value: 200 } })); blob.frustumCulled = false; blob.matrixAutoUpdate = false; scene.add(blob);
  const bs = new T.Mesh(g, mk('in vec3 position; in vec4 iP; uniform mat4 uL; void main(){ gl_Position=uL*vec4(iP.xyz+vec3(0.,0.,6.6*iP.w)+position*vec3(3.6,3.6,3.3)*iP.w,1.); }', DF, { uL })); bs.frustumCulled = false; bs.userData.far = 1; shScene.add(bs);
}
function makeSigns(list) {
  const W = 2048, rowH = 30, cols = 8, rows = Math.ceil(list.length / cols), c = document.createElement('canvas'); c.width = W; c.height = rows * rowH; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, W, c.height); x.fillStyle = '#fff'; x.textBaseline = 'middle'; const F = ['700 23px Arial,sans-serif', '700 23px Georgia,serif', '600 23px Verdana,sans-serif', '700 23px "Trebuchet MS",sans-serif'], n = list.length, P = new Float32Array(n * 3), A = new Float32Array(n), S = new Float32Array(n * 2), V = new Float32Array(n * 4), D = new Float32Array(n);
  list.forEach((s, i) => { const [px, py, pz, r, w, h, t, dk] = s; let k = 0; for (const ch of t) k += ch.codePointAt(0); x.font = F[k % 4]; const tx = k % 3 ? t : t.toUpperCase(), tw = Math.min(x.measureText(tx).width, 250), cx = (i % cols) * 256 + 2, cy = Math.floor(i / cols) * rowH; x.fillText(tx, cx, cy + rowH / 2, 250); const hh = h * 1.35, ww = Math.min(w, hh * tw / rowH); P.set([px, py, pz], i * 3); A[i] = r; S.set([ww, ww * rowH / Math.max(tw, 1)], i * 2); V.set([cx / W, cy / c.height, tw / W, rowH / c.height], i * 4); D[i] = dk; });
  const t = new T.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 4; signsMat.uniforms.uA = { value: t }; const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(quad, 2)); [['iP', P, 3], ['iA', A, 1], ['iS', S, 2], ['iU', V, 4], ['iD', D, 1]].forEach(([k, a, z]) => g.setAttribute(k, new T.InstancedBufferAttribute(a, z))); g.instanceCount = n; const m = new T.Mesh(g, signsMat); m.frustumCulled = false; m.matrixAutoUpdate = false; scene.add(m);
}

// ---------------------------------------------------------------- light
const LOOK = { day: { el: 38, az: 222, sun: [3.2, 2.68, 2.16], top: [.13, .30, .62], low: [.46, .60, .76], fog: [.50, .61, .74], fd: 6.0e-5, night: 0, ex: .60, amb: .74 }, golden: { el: 11, az: 258, sun: [3.5, 2.05, 1.05], top: [.15, .27, .52], low: [.92, .66, .44], fog: [.84, .62, .44], fd: 1.1e-4, night: .22, ex: .68, amb: .62 }, night: { el: 42, az: 150, sun: [.055, .070, .115], top: [.008, .014, .036], low: [.030, .036, .062], fog: [.022, .026, .044], fd: 1.2e-4, night: 1, ex: 1.5, amb: .9 } };
let look = 'day';
function setLook(k) { look = k; const L = LOOK[k], e = L.el * Math.PI / 180, a = L.az * Math.PI / 180; U.uSun.value.set(Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e)); U.uSunCol.value.set(...L.sun); U.uSkyTop.value.set(...L.top); U.uSkyLow.value.set(...L.low); U.uFog.value.set(...L.fog); U.uFogD.value = L.fd; U.uNight.value = L.night; U.uExp.value = L.ex; U.uAmb.value = L.amb; needSh0 = needSh1 = true; for (const b of document.querySelectorAll('[data-look]')) b.setAttribute('aria-pressed', b.dataset.look === k); }
const lc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
function lightView(c, half, n, M) { const s = U.uSun.value; lc.left = lc.bottom = -half; lc.right = lc.top = half; lc.near = 1; lc.far = half * 2 + 900; lc.updateProjectionMatrix(); lc.up.set(0, 0, 1); lc.position.copy(c).addScaledVector(s, half + 450); lc.lookAt(c); lc.updateMatrixWorld(); lc.matrixWorldInverse.copy(lc.matrixWorld).invert(); M.multiplyMatrices(lc.projectionMatrix, lc.matrixWorldInverse); const o = new T.Vector4(0, 0, 0, 1).applyMatrix4(M), px = 2 / n, fx = Math.round(o.x / px) * px - o.x, fy = Math.round(o.y / px) * px - o.y; M.premultiply(new T.Matrix4().makeTranslation(fx, fy, 0)); }
function shadowPass(t, M, near, c, half) {
  uL.value.copy(M); for (const q of tiles) { const b = q.c, d = Math.hypot((b[0] + b[3]) / 2 - c.x, (b[1] + b[4]) / 2 - c.y); if (q.s) q.s.visible = !near || d < half + 420; if (q.ds) q.ds.visible = near && d < half + 200; }
  for (const p of Object.values(pools)) p.s.visible = near && p.n > 0 && p.tall; for (const o of shScene.children) if (o.userData.far) o.visible = !near;
  ren.setRenderTarget(t); ren.clear(); ren.render(shScene, lc); ren.setRenderTarget(null);
}
const fwd = new T.Vector3(), shc = new T.Vector3();
function shadows() {
  if (needSh1 && ready) { needSh1 = false; lightView(new T.Vector3(0, 0, 20), 1500, s1.width, U.uM1.value); shadowPass(s1, U.uM1.value, false, new T.Vector3(), 0); }
  cam.getWorldDirection(fwd); const h = Q === 0 ? 70 : 115, f = shc.copy(cam.position).addScaledVector(new T.Vector3(fwd.x, fwd.y, 0).normalize(), h * .55); f.z = land(f.x, f.y) + 6; const o = U.uShC.value;
  if (needSh0 || Math.hypot(o.x - f.x, o.y - f.y) > h * .28) { needSh0 = false; lightView(f, h, s0.width, U.uM0.value); shadowPass(s0, U.uM0.value, true, f, h); o.set(f.x, f.y, h * .93); }
}

// ---------------------------------------------------------------- terrain look-ups
const cell = (x, y) => { const g = ground; return [clamp((x - g.x0) / g.d, 0, g.w - 1.001), clamp((y - g.y0) / g.d, 0, g.h - 1.001)]; };
function land(x, y) { if (!ground) return 10; const [a, b] = cell(x, y), i = a | 0, j = b | 0, u = a - i, v = b - j, L = ground.land, w = ground.w; return mixn(mixn(L[j * w + i], L[j * w + i + 1], u), mixn(L[(j + 1) * w + i], L[(j + 1) * w + i + 1], u), v); }
const solid = (x, y) => { const [a, b] = cell(x, y); return ground.mask[Math.round(b) * ground.w + Math.round(a)]; };

// ---------------------------------------------------------------- camera
const st = { mode: 'orbit', tx: 0, ty: 0, tz: 10, yaw: 0, pitch: .5, dist: 800, x: 0, y: 0, z: 0, anim: null, tour: null, lens: 24 }, keys = {}; let fov = 55;
const lens2fov = l => 2 * Math.atan(18 / l) * 180 / Math.PI;     // horizontal
function applyFov(h) { fov = h; const a = innerWidth / innerHeight, hh = h * Math.PI / 180, v = 2 * Math.atan(Math.tan(hh / 2) / Math.max(a, 1.1)); cam.fov = v * 180 / Math.PI; }
function dir() { return new T.Vector3(Math.sin(st.yaw) * Math.cos(st.pitch), Math.cos(st.yaw) * Math.cos(st.pitch), Math.sin(st.pitch)); }
function lookFrom(p, q) { const d = new T.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]), l = d.length(); st.x = p[0]; st.y = p[1]; st.z = p[2]; st.yaw = Math.atan2(d.x, d.y); st.pitch = Math.asin(d.z / l); st.dist = l; st.tx = q[0]; st.ty = q[1]; st.tz = q[2]; }
function setMode(m, quiet) { if (m === st.mode && !quiet) return; if (m === 'walk') { const c = nearest(st.mode === 'orbit' ? st.tx : st.x, st.mode === 'orbit' ? st.ty : st.y); st.x = c[0]; st.y = c[1]; st.pitch = 0; st.z = land(st.x, st.y) + 1.7; applyFov(74); } if (m === 'orbit') { const d = dir(); if (st.mode === 'walk' || d.z > -.05) { st.pitch = -.45; st.dist = 160; st.tx = st.x; st.ty = st.y; st.tz = land(st.x, st.y) + 5; } } st.mode = m; for (const b of document.querySelectorAll('[data-mode]')) b.setAttribute('aria-pressed', b.dataset.mode === m); $('pad').hidden = !(m === 'walk' && touch); $('help').textContent = m === 'walk' ? (touch ? 'Drag to look. Use the arrows to walk.' : 'Drag to look. Walk with W A S D or the arrow keys, Shift to run.') : (touch ? 'One finger turns, two fingers move and zoom.' : 'Drag to turn, right-drag to move, scroll to zoom. Double-click a street to stand there.'); }
function nearest(x, y) { x = clamp(x, -1060, 1060); y = clamp(y, -960, 960); for (let r = 0; r < 160; r += 2) for (let a = 0; a < 6.28; a += r ? 2.4 / r : 7) { const X = x + r * Math.cos(a), Y = y + r * Math.sin(a); if (!solid(X, Y) && !solid(X + 1.5, Y) && !solid(X - 1.5, Y) && !solid(X, Y + 1.5) && !solid(X, Y - 1.5)) return [X, Y]; } return [x, y]; }
function stopTour() { st.anim = null; if (st.tour) { st.tour = null; $('tour').textContent = 'Play tour'; $('tour').setAttribute('aria-pressed', 'false'); fromPose(); } }
function fromPose() { const p = cam.position, d = new T.Vector3(); cam.getWorldDirection(d); const g = land(p.x, p.y); st.x = p.x; st.y = p.y; st.z = p.z; st.yaw = Math.atan2(d.x, d.y); st.pitch = Math.asin(clamp(d.z, -1, 1)); let l = d.z < -.03 ? clamp((p.z - g - 3) / -d.z, 15, 900) : 60; st.dist = l; st.tx = p.x + d.x * l; st.ty = p.y + d.y * l; st.tz = p.z + d.z * l; setMode(p.z - g < 5 && !solid(p.x, p.y) ? 'free' : 'free', true); }
function go(i) { stopTour(); const [n, p, q, l] = city.cams[i]; for (const [k, b] of [...$('places').children].entries()) { b.setAttribute('aria-pressed', k === i); if (k === i) b.parentNode.scrollTo({ left: b.offsetLeft - b.parentNode.offsetLeft - 60, behavior: calm ? 'auto' : 'smooth' }); } $('where').textContent = n; const a = { p: cam.position.clone(), q: cam.quaternion.clone(), f: fov, t: 0 }; lookFrom(p, q); st.mode = 'free'; setMode('free', true); const pp = new T.Vector3(...p), m = new T.Matrix4().lookAt(pp, new T.Vector3(...q), cam.up), qq = new T.Quaternion().setFromRotationMatrix(m); st.anim = calm || a.p.lengthSq() === 0 ? null : { ...a, p1: pp, q1: qq, f1: lens2fov(l), d: clamp(a.p.distanceTo(pp) / 420, 1.1, 3.2) }; if (!st.anim) { cam.position.copy(pp); cam.quaternion.copy(qq); applyFov(lens2fov(l)); } }
const herm = (K, f, j) => { let i = 0; while (i < K.length - 2 && f > K[i + 1][0]) i++; const [a, b] = [K[i], K[i + 1]], u = clamp((f - a[0]) / (b[0] - a[0]), 0, 1), pr = K[i - 1] || a, nx = K[i + 2] || b; return [0, 1, 2].map(c => { const m0 = i ? (b[j][c] - pr[j][c]) / (b[0] - pr[0]) * (b[0] - a[0]) : b[j][c] - a[j][c], m1 = K[i + 2] ? (nx[j][c] - a[j][c]) / (nx[0] - a[0]) * (b[0] - a[0]) : b[j][c] - a[j][c], u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a[j][c] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * b[j][c] + (u3 - u2) * m1; }); };
function tour() { if (st.tour) return stopTour(); st.anim = null; st.tour = { i: 0, t: 0 }; $('tour').textContent = 'Stop tour'; $('tour').setAttribute('aria-pressed', 'true'); }
const TOUR = [2, 3, 0, 1];
function move(dt) {
  if (st.tour) { const [n, l, K] = city.fly[TOUR[st.tour.i]]; st.tour.t += dt * 24; if (st.tour.t > 719) { st.tour.i = (st.tour.i + 1) % 4; st.tour.t = 0; return; } const p = herm(K, 1 + st.tour.t, 1), q = herm(K, 1 + st.tour.t, 2); cam.position.set(...p); cam.lookAt(...q); if (fov !== lens2fov(l)) applyFov(lens2fov(l)); $('where').textContent = n; return; }
  if (st.anim) { const a = st.anim; a.t += dt / a.d; const u = clamp(a.t, 0, 1), e = u * u * (3 - 2 * u); cam.position.lerpVectors(a.p, a.p1, e); cam.position.z += Math.sin(Math.PI * u) * clamp(a.p.distanceTo(a.p1) * .18, 0, 90); cam.quaternion.slerpQuaternions(a.q, a.q1, e); applyFov(mixn(a.f, a.f1, e)); if (u >= 1) st.anim = null; return; }
  const f = (keys.w || keys.arrowup || keys.pf ? 1 : 0) - (keys.s || keys.arrowdown || keys.pb ? 1 : 0), r = (keys.d || keys.pr ? 1 : 0) - (keys.a || keys.pl ? 1 : 0), tn = (keys.arrowright ? 1 : 0) - (keys.arrowleft ? 1 : 0), up = (keys.e ? 1 : 0) - (keys.q ? 1 : 0); st.yaw += tn * dt * 1.5; const sy = Math.sin(st.yaw), cy = Math.cos(st.yaw);
  if (st.mode === 'walk') {
    const v = (keys.shift ? 11 : 4.2) * dt, nx = clamp(st.x + (sy * f + cy * r) * v, -1080, 1080), ny = clamp(st.y + (cy * f - sy * r) * v, -980, 980); if (!solid(nx, st.y)) st.x = nx; if (!solid(st.x, ny)) st.y = ny; st.z = mixn(st.z, land(st.x, st.y) + 1.7, 1 - Math.exp(-dt * 9)); cam.position.set(st.x, st.y, st.z);
  } else if (st.mode === 'free') {
    const d = dir(), v = (keys.shift ? 60 : 18) * dt; st.x += (d.x * f + cy * r) * v; st.y += (d.y * f - sy * r) * v; st.z = Math.max(land(st.x, st.y) + 1.2, st.z + (d.z * f + up) * v); cam.position.set(st.x, st.y, st.z);
  } else {
    const v = st.dist * .9 * dt; st.tx = clamp(st.tx + (sy * f + cy * r) * v, -1500, 1500); st.ty = clamp(st.ty + (cy * f - sy * r) * v, -1400, 1400); const d = dir(); cam.position.set(st.tx - d.x * st.dist, st.ty - d.y * st.dist, st.tz - d.z * st.dist); const g = land(cam.position.x, cam.position.y) + 2; if (cam.position.z < g) cam.position.z = g;
  }
  const d = dir(); cam.lookAt(cam.position.x + d.x, cam.position.y + d.y, cam.position.z + d.z);
}
const ptr = new Map(); let pinch = 0, mid = null;
const toOrbit = () => { if (st.mode === 'free' && !st.anim) { const p = cam.position, d = dir(); st.dist = d.z < -.03 ? clamp((p.z - land(p.x, p.y) - 3) / -d.z, 20, 900) : 60; st.tx = p.x + d.x * st.dist; st.ty = p.y + d.y * st.dist; st.tz = p.z + d.z * st.dist; setMode('orbit'); } };
const grab = () => { $('help').classList.add('seen'); for (const b of $('places').children) b.setAttribute('aria-pressed', 'false'); if (st.tour) stopTour(); if (st.anim) { st.anim = null; fromPose(); } };
const pan = (dx, dy) => { const k = st.dist * 2 * Math.tan(cam.fov * Math.PI / 360) / cv.clientHeight, s = Math.sin(st.yaw), c = Math.cos(st.yaw); st.tx = clamp(st.tx - (c * dx - s * dy) * k, -1500, 1500); st.ty = clamp(st.ty - (-s * dx - c * dy) * k, -1400, 1400); };
const zoom = k => { if (st.mode === 'walk') return; toOrbit(); if (st.mode === 'orbit') st.dist = clamp(st.dist * k, 6, 2600); };
cv.addEventListener('pointerdown', e => { if (!ready) return; cv.setPointerCapture(e.pointerId); ptr.set(e.pointerId, [e.clientX, e.clientY]); grab(); pinch = 0; mid = null; cv.focus({ preventScroll: true }); });
cv.addEventListener('pointermove', e => {
  const o = ptr.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; ptr.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptr.size > 1) { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (pinch) { zoom(pinch / d); if (st.mode === 'orbit') pan(m[0] - mid[0], m[1] - mid[1]); } pinch = d; mid = m; return; }
  if (e.buttons & 6 || e.shiftKey && st.mode !== 'walk') { toOrbit(); if (st.mode === 'orbit') pan(dx, dy); return; }
  const k = st.mode === 'orbit' ? .005 : .0032; st.yaw += (st.mode === 'orbit' ? 1 : -1) * dx * k; st.pitch = clamp(st.pitch + (st.mode === 'orbit' ? -1 : 1) * dy * k, st.mode === 'orbit' ? -1.5 : -1.35, st.mode === 'orbit' ? .12 : 1.35);
});
const drop = e => { ptr.delete(e.pointerId); pinch = 0; mid = null; }; cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', drop); cv.addEventListener('contextmenu', e => e.preventDefault());
cv.addEventListener('wheel', e => { e.preventDefault(); if (!ready) return; grab(); zoom(Math.exp(clamp(e.deltaY, -120, 120) * .0016)); }, { passive: false });
cv.addEventListener('dblclick', e => { if (!ready) return; const r = cv.getBoundingClientRect(), v = new T.Vector3((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2, .5).unproject(cam).sub(cam.position).normalize(), p = cam.position.clone(); for (let i = 0; i < 4000; i++) { p.addScaledVector(v, clamp(p.z - land(p.x, p.y), .4, 6) * .7); if (p.z <= land(p.x, p.y) + .3) { const y = st.yaw; st.tx = st.x = p.x; st.ty = st.y = p.y; st.mode = 'free'; setMode('walk'); st.yaw = y; return; } if (Math.abs(p.x) > 1100 || Math.abs(p.y) > 1000) return; } });
addEventListener('keydown', e => { if (e.target.closest?.('dialog') || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.toLowerCase(); if (!/^(w|a|s|d|q|e|shift|arrow.*)$/.test(k)) return; if (e.target.closest?.('button') && k.startsWith('arrow')) return; if (k !== 'shift') { grab(); if (k.startsWith('arrow')) e.preventDefault(); } keys[k] = true; }); addEventListener('keyup', e => { keys[e.key.toLowerCase()] = false; }); addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
for (const b of $('pad').children) { const on = v => e => { e.preventDefault(); grab(); keys[b.dataset.k] = v; }; b.addEventListener('pointerdown', on(true)); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, on(false)); }

// ---------------------------------------------------------------- streaming
let busy = 0;
async function detail() {
  if (busy > 3 || !ready) return; const e = cam.position, lim = [150, 210, 300][Q]; let best = null;
  for (const t of tiles) { const b = t.c, dx = Math.max(b[0] - e.x, 0, e.x - b[3]), dy = Math.max(b[1] - e.y, 0, e.y - b[4]), dz = Math.max(0, e.z - b[5] * .5 - 20), d = Math.hypot(dx, dy, dz); if (t.dm && d > lim * 2.2) { scene.remove(t.dm); shScene.remove(t.ds); t.dm.geometry.dispose(); t.dm.material.dispose(); t.dm = t.ds = t.du = null; t.want = 0; stale = true; } if (!t.want && d < lim && (!best || d < best.d)) best = { t, d }; }
  if (!best) return; const t = best.t; t.want = 1; busy++; $('busy').hidden = false;
  try { const b = await bin(`d${t.k}.bin`); [t.dm, t.ds] = tileMesh(b, t.c); scene.add(t.dm); shScene.add(t.ds); t.du = parts(b, b.w); stale = true; } catch (x) { t.want = 0; console.warn(x); } busy--; if (!busy) $('busy').hidden = true;
}

// ---------------------------------------------------------------- frame
let last = performance.now(), slow = 0, fast = 0, px = Math.min(devicePixelRatio || 1, touch ? 1.6 : 2), pr = px, tick = 0;
function size() { ren.setPixelRatio(pr); ren.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; applyFov(fov); cam.updateProjectionMatrix(); }
addEventListener('resize', size);
function draw() {
  const e = cam.position, h = Math.max(1, e.z - land(e.x, e.y)); cam.near = clamp(h * .05, .12, 14); cam.far = 45000; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); U.uEye.value.copy(e); U.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); dome.material.uniforms.uInv.value.copy(U.uVP.value).invert();
  if (stale || eye0.distanceTo(e) > R * .16) gather(); shadows(); ren.clear(); ren.render(scene, cam);
}
function frame(t) {
  requestAnimationFrame(frame); const dt = Math.min((t - last) / 1000, .1); const raw = t - last; last = t; if (document.hidden || $('stillsBox').open) return; if (!calm || st.tour) U.uTime.value += dt; move(dt); draw(); if (++tick % 6 === 0) detail(); if (tick % 40 === 0) label();
  if (auto && raw < 500) { if (raw > 36) slow++; else if (raw < 20) fast++; if (slow > 45) { slow = fast = 0; if (Q === 2) setQ(1, true); else if (pr > .8) { pr = Math.max(.75, pr * .8); size(); } else if (Q > 0) setQ(Q - 1, true); } if (tick % 240 === 0) slow = 0; }
}
function label() { if (st.tour || st.anim || !$('places').querySelector('[aria-pressed=false]')) return; if ($('places').querySelector('[aria-pressed=true]')) return; const x = st.mode === 'orbit' ? st.tx : st.x, y = st.mode === 'orbit' ? st.ty : st.y; let b = 1e9, n = ''; for (const c of city.cams) { if (c[0] === 'City overview' || c[0] === 'Harbour aerial') continue; const d = Math.hypot((c[1][0] + c[2][0]) / 2 - x, (c[1][1] + c[2][1]) / 2 - y); if (d < b) { b = d; n = c[0]; } } $('where').textContent = 'Near ' + n; }
let auto = true;
function setQ(q, a) { Q = q; R = RANGE[q]; auto = !!a; shadowTargets(); stale = true; if (!a) { pr = q === 0 ? Math.min(px, 1) : px; size(); } $('quality').value = String(q); }

// ---------------------------------------------------------------- finished renders
const STILLS = [['cam05_afternoon', 'Park Street, afternoon'], ['fly03_golden', 'Walking up Park Street, golden hour'], ['cam01_afternoon', 'Harbour from the air'], ['cam07_golden', 'M Shed cranes, golden hour'], ['cam08_afternoon', 'St Mary Redcliffe'], ['fly04_golden', 'Along the harbour by boat'], ['cam10_afternoon', 'Corn Street'], ['cam06_morning', 'Queen Square, morning'], ['cam13_afternoon', 'SS Great Britain'], ['cam02_dusk', 'Pero’s Bridge, dusk'], ['cam05_night', 'Park Street after dark']];
function bindStills() { const s = $('strip'); s.innerHTML = STILLS.map(([f, c]) => `<figure><img src="stills/${f}.jpg" alt="${c}" loading="lazy" width="1920" height="1080"><figcaption>${c}</figcaption></figure>`).join(''); const step = d => { const w = s.clientWidth, i = clamp(Math.round(s.scrollLeft / w) + d, 0, STILLS.length - 1); s.scrollTo({ left: i * w, behavior: calm ? 'auto' : 'smooth' }); }; $('prev').onclick = () => step(-1); $('next').onclick = () => step(1); const box = $('stillsBox'); for (const b of document.querySelectorAll('[data-stills]')) b.onclick = () => box.showModal(); $('shut').onclick = () => box.close(); box.addEventListener('keydown', e => { if (e.key === 'ArrowRight') { e.preventDefault(); step(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); } }); }
bindStills();

// ---------------------------------------------------------------- start
async function start() {
  city = await (await fetch('city.json')).json(); for (const c of city.cams) c[0] = c[0].replace("'", '’'); const M = city.mats; want = city.tiles.reduce((a, t) => a + t.t, 0) + 3.6e6; bar();
  const texOf = Object.fromEntries(city.tex.map((t, i) => [t[0], [i, t[1], t[2]]])), G = { ashlar: .03, brick: .02, slate: .10, pantile: .04, seam: .35, cladding: .16, asphalt: .03, paving: .06, setts: .06 };
  const C = { glass: [.02, .02, .02, 1], frame: [.86, .86, .84, .12], upaint: [1, 1, 1, .2], metal_dark: [.035, .037, .04, .25], metal: [.62, .63, .64, .6], gold: [1, .72, .22, .8], white_paint: [.62, .62, .59, 0], yellow_paint: [.60, .40, .04, 0], lamp: [1, 1, 1, .1], water: [.03, .04, .03, 1], leaf: [.062, .092, .022, .04], mirror: [.8, .81, .83, 1], sign: [1, 1, 1, .1], curtain: [.8, .78, .7, 0], rubber: [.018, .018, .02, .05], paint: [1, 1, 1, .2], red_glow: [.5, .01, .008, .2], solar: [.012, .018, .05, 1], bronze: [.16, .19, .14, .5], roofglass: [.1, .11, .12, 1], interior: [.3, .28, .25, 0], shopglass: [.1, .11, .12, 1], carpaint: [1, 1, 1, .5], person: [.3, .3, .3, 0], farwall: [1, 1, 1, 0], farland: [.1, .12, .05, 0] };
  U.uMat.value = M.map(m => texOf[m] ? new T.Vector4(...texOf[m], G[m] || 0) : new T.Vector4(-1, 1, 1, C[m]?.[3] || 0)); U.uCol.value = M.map(m => new T.Vector3(...(C[m] || [1, 1, 1]).slice(0, 3)));
  const imgs = Promise.all(city.tex.map(async ([k]) => { const b = new Blob([await piece(`tex/${k}.jpg`, true)], { type: 'image/jpeg' }); return createImageBitmap(b); }));
  const [L, gr, im] = await Promise.all([bin('lib.bin', true), bin('ground.bin', true), imgs]);
  { const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d', { willReadFrequently: true }), d = new Uint8Array(n * n * 4 * im.length); im.forEach((b, i) => { x.setTransform(1, 0, 0, -1, 0, n); x.drawImage(b, 0, 0, n, n); d.set(x.getImageData(0, 0, n, n).data, i * n * n * 4); b.close?.(); }); const t = new T.DataArrayTexture(d, n, n, im.length); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(8, ren.capabilities.getMaxAnisotropy()); t.needsUpdate = true; U.uTex.value = t; }
  lib = L; { const f = (u, n) => new T.BufferAttribute(new Float32Array(u.buffer), n); L.P = f(L.p, 3); L.N = f(L.n, 3); L.M = new T.BufferAttribute(L.m, 1); L.T = new T.BufferAttribute(L.t, 3, true); L.ix = new T.BufferAttribute(new Uint32Array(L.i.buffer), 1); }
  const kind = { sash66: 0, sash22: 1, case: 1, tall: 2, panel: 5.9, arch: 0, lancet: 2, shop: 3, door: 4, gdoor: 3, dormer: 1, bay: 0, roller: 5, ribbon: 2, louvre: 5 }; uW.value = Array.from({ length: 15 }, () => new T.Vector4()); city.windows.forEach((k, i) => { const p = L.h.parts[k]; uW.value[i].set(p.hi[0] - p.lo[0], p.hi[2], k === 'panel' ? 2.2 : kind[k], 0); }); const remap = L.h.units.map(u => Math.max(0, city.windows.indexOf(u)));
  { const h = gr.h, n = h.w * h.h, un = a => { const s = new Uint16Array(a.buffer), o = new Float32Array(n); for (let j = 0, k = 0; j < h.h; j++) { let v = 0; for (let i = 0; i < h.w; i++, k++) { v = (v + s[k]) & 65535; o[k] = v / 65535 * 200 - 10; } } return o; }; ground = { ...h, land: un(gr.land), blur: un(gr.blur), mask: gr.mask };
    const lamp = new Float32Array(n), add = (x, y, r, p) => { const cx = (x - h.x0) / h.d, cy = (y - h.y0) / h.d, q = r / h.d; for (let j = Math.max(0, Math.ceil(cy - q)); j <= Math.min(h.h - 1, cy + q); j++) for (let i = Math.max(0, Math.ceil(cx - q)); i <= Math.min(h.w - 1, cx + q); i++) { const d = Math.hypot(i - cx, j - cy) / q; if (d < 1) lamp[j * h.w + i] += p * (1 - d * d) ** 2; } };
    for (const [x, y, z, r] of city.inst.lamp) add(x + 1.4 * Math.cos(r), y + 1.4 * Math.sin(r), 17, .62); for (const s of city.signs) add(s[0] + Math.sin(s[3]) * 2, s[1] - Math.cos(s[3]) * 2, 7, .3);
    const d = new Uint16Array(n * 4), H = T.DataUtils.toHalfFloat; for (let i = 0; i < n; i++) { d[i * 4] = H(ground.land[i]); d[i * 4 + 1] = H(ground.blur[i]); d[i * 4 + 2] = H(Math.min(lamp[i], 1.6)); } const t = new T.DataTexture(d, h.w, h.h, T.RGBAFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; U.uGround.value = t; U.uGrid.value.set(h.x0 - h.d / 2, h.y0 - h.d / 2, 1 / (h.w * h.d), 1 / (h.h * h.d)); }
  const BC = [[.02, .08, .05], [.16, .02, .02], [.02, .05, .16], [.03, .03, .03], [.10, .14, .12], [.35, .20, .04]], enc = c => c.map(v => Math.round(Math.sqrt(v / 4) * 255)); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (const [k, I] of Object.entries(city.inst)) if (L.h.parts['prop:' + k]) props['prop:' + k] = Float32Array.from(I.flatMap(([x, y, z, r, q]) => [x, y, z, r, q, ...enc(k === 'ferry' ? [.8, .5, .03] : BC[Math.floor(rnd() * 6)])]));
  { const a = []; for (const k of ['tree0', 'tree1', 'tree2', 'tree3']) for (const [x, y, z, r, q] of city.inst[k] || []) a.push(x, y, z, q); const c = new Float32Array(gr.ctree.buffer), f = []; for (let i = 0; i < c.length; i += 5) f.push(c[i], c[i + 1], c[i + 2], c[i + 4]); makeBlobs(new Float32Array(f), 1); makeBlobs(new Float32Array(a), 3); }
  makeSigns(city.signs); shadowTargets(); setLook('day');
  $('places').innerHTML = city.cams.map((c, i) => `<button type="button" data-i="${i}" aria-pressed="false">${c[0].replace("'", '’')}</button>`).join(''); $('places').onclick = e => { const b = e.target.closest('button'); if (b) { go(+b.dataset.i); $('where').textContent = b.textContent; } };
  const first = 4, [, p0, q0, l0] = city.cams[first]; cam.position.set(...p0); lookFrom(p0, q0); st.mode = 'free'; applyFov(lens2fov(l0)); size();
  const add = async t => { const b = await bin(`t${t.k}.bin`, true); [t.m, t.s] = tileMesh(b, t.c); scene.add(t.m); shScene.add(t.s); if (b.w.length) { t.wu = parts(b, b.w); for (let i = 12; i < b.w.length; i += 16) b.w[i] = remap[b.w[i]]; t.pm = paneMesh(b, t.c); if (t.pm) scene.add(t.pm); } tiles.push(t); stale = true; };
  const near = t => Math.hypot((t.c[0] + t.c[3]) / 2 - p0[0] + 100, (t.c[1] + t.c[4]) / 2 - p0[1] - 150), list = [...city.tiles].sort((a, b) => near(a) - near(b)), run = async (l, f, n) => { let i = 0; await Promise.all(Array.from({ length: n }, async () => { while (i < l.length) await f(l[i++]); })); };
  await run(list, add, 8); ready = true; needSh1 = true; $('load').classList.add('gone'); setTimeout(() => $('load').remove(), 900); $('ui').hidden = false; $('where').textContent = city.cams[first][0]; $('places').children[first].setAttribute('aria-pressed', 'true'); setMode('free', true); last = performance.now(); requestAnimationFrame(frame); window.__ready = true;
  await run([...city.ctx].sort((a, b) => Math.hypot(a.c[0] + a.c[3], a.c[1] + a.c[4]) - Math.hypot(b.c[0] + b.c[3], b.c[1] + b.c[4])), async t => { const [m, s] = tileMesh(await bin(t.f + '.bin'), t.c); scene.add(m); }, 3); window.__full = true;
}
$('tour').onclick = tour; const hide = v => { $('ui').classList.toggle('bare', v); $('hide').textContent = v ? 'Show' : 'Hide controls'; $('hide').setAttribute('aria-expanded', String(!v)); }; $('hide').onclick = () => hide(!$('ui').classList.contains('bare')); addEventListener('keydown', e => { if (e.key.toLowerCase() === 'h' && !e.ctrlKey && !e.metaKey && !$('stillsBox').open) hide(!$('ui').classList.contains('bare')); }); for (const b of document.querySelectorAll('[data-look]')) b.onclick = () => setLook(b.dataset.look); for (const b of document.querySelectorAll('[data-mode]')) b.onclick = () => { grab(); if (b.dataset.mode === 'orbit' && st.mode === 'free') toOrbit(); else setMode(b.dataset.mode); }; $('quality').onchange = e => setQ(+e.target.value); $('quality').value = String(Q);
window.__c = { st, cam, go: i => go(i), setLook, setMode, draw, move, tiles, ren, busy: () => busy, detail, stats: () => ren.info.render, set(p, q, h) { st.anim = st.tour = null; lookFrom(p, q); st.mode = 'free'; applyFov(h || 74); } };
start().catch(e => { console.error(e); $('msg').textContent = 'The 3D view didn’t load. Reload the page to try again, or look at the finished renders.'; $('stills').hidden = false; });
}
