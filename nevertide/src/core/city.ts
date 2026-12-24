import * as THREE from 'three';
import type { AddOpts, CityContext, CityLight, CityModule, MaterialLib, ShotId } from './types';
import { ALL_SHOTS } from './types';
/** three.js layers used as render-pass masks */
export const LAYER = { main: 0, cast: 1, reflect: 2 } as const;
type Rec = { obj: THREE.Object3D; shots: Set<ShotId> };
/** Holds the built world. Shot switching = visibility; animation = pure functions of time. */
export class City implements CityContext {
  scene = new THREE.Scene(); forward = new THREE.Scene(); root = new THREE.Group();
  shots: ShotId[] = [...ALL_SHOTS]; shot: ShotId = 1; errors: string[] = [];
  private recs: Rec[] = []; private ups: { fn: (t: number, s: ShotId) => void; shots: Set<ShotId> }[] = []; private last = 0;
  lights = { all: [] as CityLight[], add: (l: CityLight) => { this.lights.all.push(l); return l; } };
  progress: (msg: string, k: number) => void = () => {};
  constructor(public materials: MaterialLib) { this.scene.add(this.root); this.scene.matrixWorldAutoUpdate = this.forward.matrixWorldAutoUpdate = true; }
  add(obj: THREE.Object3D, o: AddOpts = {}) {
    if (o.name) obj.name = o.name;
    obj.traverse(m => { m.layers.set(LAYER.main); if (o.cast ?? true) m.layers.enable(LAYER.cast); if (o.reflect ?? true) m.layers.enable(LAYER.reflect); });
    this.recs.push({ obj, shots: new Set(o.shots ?? ALL_SHOTS) }); this.root.add(obj);
  }
  addForward(obj: THREE.Object3D, o: AddOpts = {}) { if (o.name) obj.name = o.name; obj.traverse(m => { m.layers.set(LAYER.main); if (o.reflect ?? true) m.layers.enable(LAYER.reflect); }); this.recs.push({ obj, shots: new Set(o.shots ?? ALL_SHOTS) }); this.forward.add(obj); }
  onUpdate(fn: (t: number, shot: ShotId) => void, shots: ShotId[] = ALL_SHOTS) { this.ups.push({ fn, shots: new Set(shots) }); }
  async yield(label = '') { const n = performance.now(); if (n - this.last > 60) { this.progress(label, -1); await new Promise(r => setTimeout(r)); this.last = performance.now(); } }
  /** build modules one after another; a module that throws is reported and skipped so the others still render */
  async build(mods: { name: string; load: () => Promise<CityModule> }[], shots: ShotId[] = [...ALL_SHOTS]) {
    this.shots = shots; let k = 0;
    for (const m of mods) { this.progress(m.name, k++ / mods.length); const t0 = performance.now(); try { await (await m.load()).build(this); } catch (e) { this.errors.push(`${m.name}: ${(e as Error)?.stack ?? e}`); console.error('MODULE FAILED', m.name, e); } console.log(`[build] ${m.name} ${(performance.now() - t0 | 0)} ms`); }
    this.progress('ready', 1);
  }
  setShot(s: ShotId) { this.shot = s; for (const r of this.recs) r.obj.visible = r.shots.has(s); }
  /** the ONLY way time enters the scene */
  update(t: number) { this.materials.uniforms.uTime.value = t; for (const u of this.ups) if (u.shots.has(this.shot)) u.fn(t, this.shot); for (const l of this.lights.all) if (l.update && l.shots.includes(this.shot)) l.update(l, t); }
  shotLights(s: ShotId) { return this.lights.all.filter(l => l.shots.includes(s)); }
  stats() { let tris = 0, draws = 0, objs: Record<string, number> = {}; for (const r of this.recs) if (r.shots.has(this.shot)) r.obj.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh && !(o as THREE.Points).isPoints) return; const g = m.geometry, n = ((g.index ? g.index.count : g.attributes.position.count) / 3) * ((m as unknown as THREE.InstancedMesh).isInstancedMesh ? (m as unknown as THREE.InstancedMesh).count : 1); tris += n; draws++; const key = (r.obj.name || m.name || '?').split(':')[0].split('/')[0]; objs[key] = (objs[key] ?? 0) + n; }); return { shot: this.shot, tris: Math.round(tris), draws, lights: this.shotLights(this.shot).length, top: Object.entries(objs).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => `${k}=${Math.round(v / 1000)}k`).join(' ') }; }
}
