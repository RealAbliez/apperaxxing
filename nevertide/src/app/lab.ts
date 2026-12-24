/** Headless/bench page used by tools/render.mjs. window.lab.render(opts) draws one accumulated frame on the canvas. */
import * as THREE from 'three';
import { City } from '../core/city'; import { BaselineRenderer } from '../core/baseline'; import { MODULES } from '../core/registry';
import type { CameraState, FilmRendererAPI, RenderOpts, ShotId } from '../core/types';
export interface LabOpts extends RenderOpts { modules?: string[]; renderer?: 'baseline' | 'film'; scene?: string; /** build all five shots together, as the page and the export do */ whole?: boolean }
let gl: THREE.WebGLRenderer, city: City, film: FilmRendererAPI, key = '';
const shotsMod = () => import('../layout/shots');
async function render(o: LabOpts) {
  const canvas = document.querySelector('canvas')!; gl ??= new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  const mods = o.modules, k = JSON.stringify([mods, o.whole ? 0 : o.shot, o.scene]); let tb = performance.now();
  if (k !== key) { const { createMaterials } = await import('../materials/index'); city = new City(await createMaterials(gl)); if (o.scene) { const s = await (await import('./scenes')).findScene(o.scene); await city.build([{ name: o.scene, load: async () => s }], [o.shot]); } else await city.build(MODULES.filter(m => !mods || mods.includes(m.name)), o.whole ? undefined : [o.shot]); key = k; } tb = performance.now() - tb;
  const cam: CameraState = o.cam ?? (await shotsMod()).SHOTS[o.shot - 1].camera(o.t); const t0 = performance.now();
  if (o.renderer === 'baseline') await new BaselineRenderer(gl).render(city, o.shot, o.t, cam, o.w, o.h); else { film ??= await (await import('../renderer/index')).createRenderer(gl, (await import('../lighting/index')).createLook()); await film.renderFrame(city, { ...o, cam: o.cam }); }
  gl.getContext().finish(); return { png: canvas.toDataURL('image/png'), buildMs: Math.round(tb), renderMs: Math.round(performance.now() - t0), stats: city.stats(), errors: city.errors, glError: gl.getContext().getError() };
}
/** Flash finder: for every frame a..b of a shot, each moving or near light with its distance to the camera and to the middle of the view (tools/flashes.mjs). Draws nothing. */
async function lights(o: { shot: ShotId; from: number; to: number; near: number }) {
  if (key !== 'lights' + o.shot) { gl ??= new THREE.WebGLRenderer({ canvas: document.querySelector('canvas')! }); const { createMaterials } = await import('../materials/index'); city = new City(await createMaterials(gl)); await city.build(MODULES, [o.shot]); key = 'lights' + o.shot; city.shot = o.shot; }
  const S = (await shotsMod()).SHOTS[o.shot - 1], L = city.shotLights(o.shot), out: (string | number)[][] = [];
  for (let f = o.from; f <= o.to; f++) { const t = f / 24, c = S.camera(t); city.update(t); L.forEach((l, i) => { const d = Math.hypot(l.pos[0] - c.pos[0], l.pos[1] - c.pos[1], l.pos[2] - c.pos[2]); if (d < o.near) { const v = c.target.map((x, k) => x - c.pos[k]), n = Math.hypot(...v), cos = v.reduce((a, x, k) => a + x * (l.pos[k] - c.pos[k]), 0) / n / d; const w = v.map(x => x / n), r = [-w[2], 0, w[0]], rn = Math.hypot(...r), R = r.map(x => x / rn), U = [R[1] * w[2] - R[2] * w[1], R[2] * w[0] - R[0] * w[2], R[0] * w[1] - R[1] * w[0]], q = l.pos.map((x, k) => x - c.pos[k]), dot = (a: number[]) => a.reduce((s, x, k) => s + x * q[k], 0), z = dot(w), k = c.focal / 36 * 1280 / z; /* place on a 1280 x 536 frame, without roll and distortion */
      out.push([f, i, (l as any).name ?? '', z > 0 ? Math.round(640 + dot(R) * k) : -9999, z > 0 ? Math.round(268 - dot(U) * k) : -9999, +d.toFixed(2), Math.round(Math.acos(Math.min(1, Math.max(-1, cos))) * 57.3), ...l.pos.map(x => +x.toFixed(2)), JSON.stringify({ ...l, pos: undefined, shots: undefined, update: l.update ? 1 : 0 }).slice(0, 260)]); } }); }
  return { n: L.length, out };
}
(window as any).lab = { render, lights };
