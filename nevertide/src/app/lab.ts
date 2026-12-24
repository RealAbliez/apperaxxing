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
(window as any).lab = { render };
