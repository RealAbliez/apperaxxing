/**
 * The shot's lamps, for things that hang in the air. One small texture holds every lamp of a shot (position, colour, cone, flicker of this moment);
 * drops and plumes then name the few that matter to them. Unshadowed: pick lamps by nearness, and the room they sit in does the rest.
 */
import * as THREE from 'three';
import type { CityContext, CityLight, ShotId, V3 } from '../core/types';
import { flicker } from '../core/rng';
import { SHOTS } from '../layout/shots';

const W = 4, MAX = 512, lum = (c: V3) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
const reach = (l: CityLight) => l.range ?? Math.sqrt(Math.max(0, l.power) * Math.max(...l.color) / 0.002);
export class LightBank {
  data = new Float32Array(W * 4 * MAX); tex = new THREE.DataTexture(this.data, W, MAX, THREE.RGBAFormat, THREE.FloatType); list: CityLight[] = []; private at = -1;
  /** up to two lamps that travel during the shot (a boat's lantern): no grid cell can own them, so every drop asks them */
  uniforms: Record<string, THREE.IUniform> = { uBank: { value: this.tex }, uMovers: { value: new THREE.Vector2(-1, -1) } }; private movers: number[] = [];
  constructor(ctx: CityContext, public shot: ShotId, keep: (l: CityLight) => boolean = () => true) { this.list = ctx.lights.all.filter(l => l.shots.includes(shot) && !l.fill && l.power > 0 && keep(l)).slice(0, MAX);
    const s = SHOTS[shot - 1], at = (t: number) => { this.at = -1; this.refresh(t); return this.list.map(l => [...l.pos] as V3); }, a = at(s.start), b = at(s.end - 0.01), far = this.list.map((l, i) => [Math.hypot(a[i][0] - b[i][0], a[i][1] - b[i][1], a[i][2] - b[i][2]) > 0.6 ? l.power * lum(l.color) : 0, i]).filter(q => q[0] > 0).sort((p, q) => q[0] - p[0]);
    this.movers = far.map(q => q[1]); this.uniforms.uMovers.value.set(this.movers[0] ?? -1, this.movers[1] ?? -1); at((s.start + s.end) / 2); // choices below are made at mid-shot, whatever frame comes first
  }
  /** pure function of t. Moving lamps are placed here too, because module updates run before light updates */
  refresh(t: number) {
    if (t === this.at) return; this.at = t; this.list.forEach((l, i) => { l.update?.(l, t); const f = l.power * flicker(l.flicker ?? 0, t), c = l.color; this.data.set([...l.pos, l.radius, c[0] * f, c[1] * f, c[2] * f, reach(l), ...(l.dir ?? [0, 0, 0]), l.dir ? l.cosOuter ?? 9 : -9, Math.max(l.cosInner ?? 0, (l.cosOuter ?? -1) + 1e-3), 0, 0, 0], i * W * 4); }); this.tex.needsUpdate = true;
  }
  /** what lamp i sends to p */
  private power(l: CityLight, p: V3): number { const q: V3 = [p[0] - l.pos[0], p[1] - l.pos[1], p[2] - l.pos[2]], d2 = q[0] * q[0] + q[1] * q[1] + q[2] * q[2], R = reach(l); if (d2 > R * R) return 0; let k = 1; if (l.dir) { const d = Math.sqrt(d2) || 1, c = (q[0] * l.dir[0] + q[1] * l.dir[1] + q[2] * l.dir[2]) / d; if (l.cosOuter === undefined) k = Math.max(0, c); else { const a = l.cosOuter, b = Math.max(l.cosInner ?? a, a + 1e-3), s = Math.min(1, Math.max(0, (c - a) / (b - a))); k = s * s * (3 - 2 * s); } } return k * lum(l.color) * l.power * (1 - (d2 / R / R) ** 2) ** 2 / (d2 + 0.3 * l.radius * l.radius + 0.05); }
  /** indices of the n lamps that matter most at these points; missing ones are -1 */
  strongest(pts: V3[], n: number, accept: (l: CityLight) => boolean = () => true): number[] { const s = this.list.map((l, i) => [accept(l) ? pts.reduce((a, p) => a + this.power(l, p), 0) : 0, i]).filter(a => a[0] > 1e-5).sort((a, b) => b[0] - a[0]).slice(0, n).map(a => a[1]); while (s.length < n) s.push(-1); return s; }
  /** 3D grid of the four strongest lamps per cell (index + 1, 0 = none), nearest filtering */
  grid(min: V3, max: V3, cell: number): Record<string, THREE.IUniform> {
    const n = [0, 1, 2].map(i => Math.max(1, Math.round((max[i] - min[i]) / cell))), d = new Float32Array(n[0] * n[1] * n[2] * 4); let o = 0;
    for (let k = 0; k < n[2]; k++) for (let j = 0; j < n[1]; j++) for (let i = 0; i < n[0]; i++, o += 4) { const c = [i, j, k].map((v, a) => min[a] + (v + 0.5) / n[a] * (max[a] - min[a])) as V3; this.strongest([c], 4, l => !this.movers.includes(this.list.indexOf(l))).forEach((v, q) => { d[o + q] = v + 1; }); }
    const t = new THREE.Data3DTexture(d, n[0], n[1], n[2]); t.format = THREE.RGBAFormat; t.type = THREE.FloatType; t.minFilter = t.magFilter = THREE.NearestFilter; t.unpackAlignment = 1; t.needsUpdate = true;
    return { uLGrid: { value: t }, uLMin: { value: new THREE.Vector3(...min) }, uLMax: { value: new THREE.Vector3(...max) } };
  }
}
/** radiant intensity over distance squared arriving at p from lamp i; u = unit direction lamp -> p. No occlusion */
export const BANK_GLSL = /* glsl */`
uniform highp sampler2D uBank;uniform vec2 uMovers;
vec3 lampAt(int i,vec3 p,out vec3 u,out float dist){
  vec4 a=texelFetch(uBank,ivec2(0,i),0),b=texelFetch(uBank,ivec2(1,i),0),c=texelFetch(uBank,ivec2(2,i),0);vec3 q=p-a.xyz;float d2=dot(q,q),f=d2/(b.w*b.w);dist=sqrt(d2);u=q/max(dist,1e-3);if(f>=1.)return vec3(0.);
  f=1.-f*f;float k=1.;if(c.w>-8.){float m=dot(c.xyz,u);k=c.w>8.?max(m,0.):smoothstep(c.w,texelFetch(uBank,ivec2(3,i),0).x,m);}
  return b.rgb*(k*f*f/(d2+.3*a.w*a.w+.05));
}
`;
/** water in the air throws light forward: strong toward the lamp, weak elsewhere. c = cos of the angle between light travel and the way to the eye */
export const PHASE_GLSL = /* glsl */`
float hg(float c,float g){float a=1.+g*g-2.*g*c;return (1.-g*g)/(12.566*a*sqrt(a));}
float mistPhase(float c){return .62*hg(c,.78)+.25*hg(c,.25)+.13*.0796;}
`;
