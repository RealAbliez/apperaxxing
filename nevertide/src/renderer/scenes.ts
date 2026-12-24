/** Renderer proving ground. `proof`: every effect in one street corner. `spheres`: roughness and energy chart. Uses its own plain materials so faults show. */
import * as THREE from 'three';
import type { CityLight, CityModule, MaterialLib, RGB, ShotDef, ShotId, V3 } from '../core/types';
import { GBUF_FRAG_HEAD, GBUF_VERT, GLSL_COMMON } from '../core/glsl';
import { GeoBuilder } from '../core/kit';
import { PALETTE, lin } from '../core/canon';
import { lerp } from '../core/rng';
import { makeForwardMaterial } from './forward';
const ALL: ShotId[] = [1, 2, 3, 4, 5];
/** plain materials: style.grime = roughness, 1 - style.ao = metalness, tint = albedo */
function lib(base: MaterialLib): MaterialLib {
  const mk = (aux: boolean, body: string, side: THREE.Side = THREE.FrontSide) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: base.uniforms, defines: aux ? { HAS_AUX: 1 } : {}, vertexShader: GBUF_VERT, fragmentShader: GBUF_FRAG_HEAD + GLSL_COMMON + `void main(){vec3 N=normalize(vNrm);if(!gl_FrontFacing)N=-N;vec3 T=toLin(vTint.rgb);${body}}`, side });
  return { ...base, surface: mk(false, `writeG(T,vMat.z/255.,N,1.-vMat.w/255.,vec3(0),0.);`), cloth: mk(true, `writeG(T,.8,N,-.7,vec3(0),0.);`, THREE.DoubleSide), tube: mk(true, `writeG(T*.2,.3,N,0.,T*vAux.x*flicker(vAux.y,uTime),0.);`), sign: mk(true, `vec2 f=abs(vUv-vec2(vAux.z,vAux.w)*.5)/vec2(vAux.z,vAux.w);float w=step(.36,f.y)+step(.44,f.x),l=step(.5,fract(vUv.x*3.1+.2))*step(f.y,.24)*step(f.x,.4);writeG(T*.1,.3,N,0.,T*vAux.x*(w>0.?.06:l>0.?1.6:.55),0.);`),
    street: mk(true, `float a=fbm(vUv*.42+3.),pud=smoothstep(.50,.60,a),g=vnoise(vUv*90.),big=fbm(vUv*3.);vec3 n=normalize(vec3((vnoise(vUv*170.)-.5)*.5*(1.-pud)+(vnoise(vUv*9.+uTime*.6)-.5)*.018*pud,1.,(vnoise(vUv*170.+37.)-.5)*.5*(1.-pud)+(vnoise(vUv*7.-uTime*.5)-.5)*.018*pud));float dry=smoothstep(.42,.30,a)*.9;
      writeG(mix(vec3(.045),vec3(.02),pud)*(.6+.8*g),mix(mix(.22,.40,big),.03,pud)+dry*.35,normalize(mix(vec3(0,1,0),n,mix(.35,1.,pud))),0.,vec3(0),1.-dry);`) } as MaterialLib;
}
const proof: CityModule = {
  name: 'proof', async build(ctx) {
    const L = lib(ctx.materials), b = new GeoBuilder(7), st = (tint: string, rough: number, metal = 0) => ({ tint, grime: rough, ao: 1 - metal });
    const light = (l: Omit<CityLight, 'shots'>) => ctx.lights.add({ shots: ALL, ...l });
    b.with({ cls: 'street' }, () => b.quad([-30, 0, 14], [30, 0, 14], [30, 0, -80], [-30, 0, -80]));
    // stage: pale stone wall on the left, dark one on the right, a far gate
    b.set(st('#B9B2A3', 0.7)); b.box([-5.6, 3.2, -4], [1, 6.4, 14], { bevel: 0.05 }); b.set(st('#6E716C', 0.55)); b.box([6.4, 4, -6], [1, 8, 20], { bevel: 0.05 }); for (let i = 0; i < 6; i++) b.box([5.75, 1.2 + i * 1.1, -9 + i * 1.3], [0.5, 0.18, 2.4], { bevel: 0.03 });
    // objects
    b.set(st('#B9B2A3', 0.6)); b.box([-1.9, 0.5, -2.2], [1, 1, 1], { bevel: 0.05 }); b.box([-2.1, 1.25, -2.3], [0.5, 0.5, 0.5], { bevel: 0.03 }); b.set(st('#8E2F22', 0.35)); b.cyl([1.7, 0, -3.4], [1.7, 1.3, -3.4], 0.34, 0.34, 40, { bevel: 0.04 }); b.set(st('#C9C4B8', 0.3)); b.ellipsoid([0.35, 0.42, -1.4], [0.42, 0.42, 0.42], 48, 32); b.set(st('#D6A25A', 0.22, 1)); b.ellipsoid([-0.75, 0.28, -0.9], [0.28, 0.28, 0.28], 40, 28);
    b.set(st('#6E716C', 0.4)); b.pipe([[-5.0, 0, -1.2], [-5.0, 3.4, -1.2], [-5.0, 3.4, -7]], 0.09, { flangeEvery: 0.9 }); b.pipe([[-4.95, 0, -2.0], [-4.95, 2.5, -2.0], [-4.95, 2.5, -7.4]], 0.05); b.set(st('#1F4A45', 0.4)); b.railing([-4.6, 0, -4.2], [-1.2, 0, -5.4]); b.railing([2.6, 0, -5.4], [5.6, 0, -4.2]);
    for (let i = 0; i < 7; i++) { b.set(st('#9A9A98', 0.05 + i * 0.15, i % 2)); b.ellipsoid([-3.2 + i * 1.02, 0.2, -4.7 - 0.12 * i], [0.2, 0.2, 0.2], 28, 20); }
    b.with({ cls: 'cloth', tint: '#8E2F22' }, () => b.quad([3.0, 1.2, -6.6], [4.9, 1.25, -6.4], [4.8, 2.9, -6.5], [3.1, 2.95, -6.65]));
    // lamp: amber area light, the key
    b.set(st('#3b3b3b', 0.5)); b.pipe([[-3.6, 0, -3.1], [-3.6, 3.7, -3.1], [-2.6, 3.7, -3.0]], 0.05); b.cyl([-2.6, 3.62, -3], [-2.6, 3.8, -3], 0.42, 0.2, 24); b.with({ cls: 'tube', tint: PALETTE.sodium, aux: [14, 0, 0, 0] }, () => b.ellipsoid([-2.6, 3.42, -3], [0.24, 0.14, 0.24], 24, 14)); light({ name: 'lamp', pos: [-2.6, 3.36, -3], color: lin(PALETTE.sodium), power: 34, radius: 0.28, key: true, shadow: true });
    // light shaft: a hard white-gold beam from above through slats
    b.set(st('#444444', 0.6)); for (let i = 0; i < 7; i++) b.box([1.4 + i * 0.32, 5.2, -9.5], [0.13, 0.06, 2.4], { bevel: 0.01 }); light({ name: 'shaft', pos: [2.9, 8.4, -10.6], color: lin(PALETTE.gold), power: 170, radius: 0.09, dir: norm([-0.1, -1, 0.3]), cosInner: 0.985, cosOuter: 0.95, key: true, shadow: true, fog: 90, range: 30 });
    // signs
    const sign = (p: V3, w: number, h: number, c: string, rad: number, ry: number, pw: number) => { b.at(p, () => { b.set(st('#2a2a2a', 0.5)); b.box([0, 0, -0.08], [w + 0.12, h + 0.12, 0.14], { bevel: 0.02 }); b.with({ cls: 'sign', tint: c, aux: [rad, 0, w, h] }, () => b.quad([-w / 2, -h / 2, 0.01], [w / 2, -h / 2, 0.01], [w / 2, h / 2, 0.01], [-w / 2, h / 2, 0.01], { uv: [0, 0] })); }, ry); const d: V3 = [Math.sin(ry), 0, Math.cos(ry)]; light({ name: 'sign', pos: [p[0] + d[0] * 0.15, p[1], p[2] + d[2] * 0.15], color: lin(c), power: pw, radius: Math.min(w, h) * 0.5, dir: d }); };
    sign([-3.6, 3.3, -24], 1.1, 4.2, PALETTE.coral, 6, 0.12, 26); sign([0.2, 3.4, -30], 3.6, 1.1, PALETTE.bone, 5, -0.05, 9); sign([5.4, 4.2, -26], 0.9, 3.4, PALETTE.magenta, 5, -0.2, 14); sign([-0.6, 5.2, -22], 1.6, 0.6, PALETTE.kelp, 7, 0, 5);
    // far lights for bokeh
    for (let i = 0; i < 46; i++) { const r = b.rng, p: V3 = [r.range(-14, 14), r.range(1.2, 11), r.range(-70, -34)], c = r.pick([PALETTE.sodium, PALETTE.tungsten, PALETTE.gold, PALETTE.coral, PALETTE.bone]); b.with({ cls: 'tube', tint: c, aux: [r.range(8, 30), 0, 0, 0] }, () => b.ellipsoid(p, [0.07, 0.07, 0.07], 8, 6)); light({ name: 'far', pos: p, color: lin(c), power: r.range(0.6, 3), radius: 0.07 }); }
    // foreground, far out of focus
    b.set(st('#5a5148', 0.35)); b.tube([[-0.13, 0, 5.75], [-0.12, 3, 5.8]], 0.022, 16); b.cable([-0.12, 1.75, 5.8], [1.6, 1.95, 5.5], 0.2, 0.009, 24, 8); ctx.add(b.build(L, 'proof'));
    // motion: one across, one spinning
    const m = new GeoBuilder(2); m.set(st('#D8CFBC', 0.4)); m.box([0, 0, 0], [0.9, 0.35, 0.4], { bevel: 0.06 }); m.with({ cls: 'tube', tint: PALETTE.gold, aux: [12, 0, 0, 0] }, () => m.ellipsoid([0.47, 0, 0.1], [0.04, 0.04, 0.04], 10, 8)); const car = m.build(L, 'mover'); ctx.add(car);
    const f = new GeoBuilder(3); f.set(st('#A9A59A', 0.35)); f.cyl([0, 0, -0.05], [0, 0, 0.08], 0.09, 0.09, 20); for (let i = 0; i < 5; i++) f.at([0, 0, 0], () => f.at([0, 0.36, 0], () => f.box([0, 0, 0], [0.17, 0.56, 0.02], { bevel: 0.006 }), 0.5), 0, 0, i * 1.2566); const fan = f.build(L, 'fan'); fan.position.set(5.6, 2.2, -2.6); fan.rotation.y = -1.1; ctx.add(fan);
    ctx.onUpdate(t => { car.position.set(-1.2 + (t - 1) * 9, 2.05, -5.8); (fan.children as THREE.Object3D[]).forEach(o => { o.rotation.z = t * 13; o.updateMatrix(); }); });
    // forward: a little rain
    const n = 2600, q = new Float32Array(n * 4), rr = b.rng; for (let i = 0; i < n; i++) q.set([rr.range(-6, 6), rr.next(), rr.range(-16, 5), rr.range(7.5, 9)], i * 4); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aD', new THREE.InstancedBufferAttribute(q, 4)); g.instanceCount = n;
    const rain = new THREE.Mesh(g, makeForwardMaterial({ vertexShader: `in vec4 aD;out vec3 vW;out vec2 vQ;void main(){float y=8.*fract(aD.y-uTime*aD.w/8.);float L=aD.w*uPassDt*1.4;vec3 p=vec3(aD.x,y+position.y*L,aD.z),r=normalize(cross(vec3(0,1,0),p-uCam));float d=length(p-uCam),w=max(.0011,.45*d/uPxPerRad);vQ=vec2(position.x,.0011/w);p+=r*position.x*w;vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`, fragmentShader: `in vec3 vW;in vec2 vQ;void main(){vec3 l=vec3(-2.6,3.36,-3.)-vW;float s=clamp((sceneDistance(gl_FragCoord.xy)-length(vW-uCam))*8.,0.,1.);oColor=vec4((vec3(1.,.38,.06)*22./(1.+dot(l,l))+vec3(.02,.03,.04))*.10*(1.-vQ.x*vQ.x)*vQ.y*s*fogTransmittance(vW),0.);}` })); rain.frustumCulled = false; ctx.addForward(rain);
    ctx.root.userData.shot = { reflectY: 0, shadowCenter: [0, 2, -6], shadowRadius: 26, camera: t => ({ pos: [0.25, 1.5, lerp(7.2, 6.9, t / 2)], target: [-0.1, 1.55, -10], focal: 38, fstop: 1.1, focus: 9.4, near: 0.1, far: 3000 }) } satisfies Partial<ShotDef>;
  },
};
/** white metal and grey plastic spheres in an even glow: with the lights off, white metal should nearly vanish at every roughness */
const spheres: CityModule = {
  name: 'spheres', async build(ctx) {
    const L = lib(ctx.materials), b = new GeoBuilder(7); for (let i = 0; i < 8; i++) for (let k = 0; k < 2; k++) { b.set({ tint: k ? '#FFFFFF' : '#808080', grime: 0.03 + i * 0.135, ao: 1 - k }); b.ellipsoid([-4.2 + i * 1.2, 0.8 + k * 1.3, 0], [0.5, 0.5, 0.5], 48, 32); }
    b.set({ tint: '#808080', grime: 0.8, ao: 1 }); b.quad([-9, 0, 5], [9, 0, 5], [9, 0, -9], [-9, 0, -9]); ctx.add(b.build(L, 'spheres')); ctx.lights.add({ pos: [3, 6, 5], color: [1, 0.85, 0.7] as RGB, power: 45, radius: 0.5, key: true, shadow: true, shots: ALL });
    ctx.root.userData.shot = { reflectY: null, shadowCenter: [0, 1, 0], shadowRadius: 9, camera: () => ({ pos: [0, 1.7, 10], target: [0, 1.35, 0], focal: 36, fstop: 16, focus: 10, near: 0.1, far: 1000 }) } satisfies Partial<ShotDef>;
  },
};
function norm(a: V3): V3 { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; }
export const SCENES: Record<string, CityModule> = { proof, spheres };
