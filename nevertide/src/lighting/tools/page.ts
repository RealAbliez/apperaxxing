/** In-page half of tools/bench.mjs: like app/lab.ts, plus live table overrides, re-grading without re-rendering, luminance statistics and a false-colour view */
import * as THREE from 'three';
import { v3 } from '../../core/kit'; import { SHOTS } from '../../layout/shots'; import { City } from '../../core/city'; import { MODULES } from '../../core/registry'; import type { CameraState, RenderOpts, ShotId } from '../../core/types';
import { createMaterials } from '../../materials/index'; import { createRenderer } from '../../renderer/index'; import type { FilmRenderer } from '../../renderer/pipeline'; import { createLook } from '../index'; import { BLOCKOUT } from '../../layout/index';
/** blockout parts whose real module exists: off, so that lamps and shapes are not there twice */
const DONE = ['wall', 'ocean', 'crown', 'spindle', 'fabric', 'tether', 'drop', 'stalls', 'lowtide', 'whale', 'people', 'signs', 'lights', 'title'];
interface Job extends RenderOpts { look?: object; modules?: string[]; config?: object; zones?: boolean; variants?: { tag: string; look: object }[]; off?: string; /** list the lamps that stand within r pixels (full frame, 1920 wide) of these points of the picture: [x, y, r] */ who?: [number, number, number][]; /** blockout parts to keep */ keep?: string[] }
/** lamps near a point of the picture, strongest first */
function who(o: Job, L: City['lights']['all']): string {
  const c = SHOTS[o.shot - 1].camera(o.t), f = v3.norm(v3.sub(c.target, c.pos)), r = v3.norm(v3.cross(f, [0, 1, 0])), u = v3.cross(r, f), k = 1920 * c.focal / 36;
  return (o.who ?? []).map(([X, Y, R]) => `\n   lamps near ${X},${Y}: ` + L.filter(l => l.shots.includes(o.shot as ShotId) && l.power > 0).map(l => { const d = v3.sub(l.pos, c.pos), z = v3.dot(d, f), x = 960 + v3.dot(d, r) / z * k, y = 402 - v3.dot(d, u) / z * k; return { l, z, x, y, q: Math.hypot(x - X, y - Y) }; }).filter(q => q.z > 0 && q.q < R).sort((a, b) => b.l.power / (b.q + 9) - a.l.power / (a.q + 9)).slice(0, 7).map(q => `${q.l.name ?? '-'} @${q.x | 0},${q.y | 0} P${q.l.power | 0} r${q.l.radius.toFixed(1)} range ${q.l.range?.toFixed(0) ?? '-'} fog ${q.l.fog ?? 1} pos ${q.l.pos.map(v => v | 0)} z${q.z | 0}`).join(' | ')).join('');
}
interface Pic { tag: string; png: string; stats: string }
let gl: THREE.WebGLRenderer, city: City, film: FilmRenderer, key = '', id = 0; const G = globalThis as unknown as { NEVERTIDE_LOOK?: object; NEVERTIDE_LOOK_ID?: number };
/** share of the picture in each luminance zone (display-linear), its mean, and where the brightest 1 % sits */
function stats(): { s: string; zones: string } {
  const c = gl.domElement, w = c.width, h = c.height, q = document.createElement('canvas'); q.width = w; q.height = h; const x = q.getContext('2d')!; x.drawImage(c, 0, 0); const im = x.getImageData(0, 0, w, h), d = im.data, L = new Float32Array(256); for (let i = 0; i < 256; i++) { const v = i / 255; L[i] = v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }
  const E = [0.002, 0.005, 0.01, 0.02, 0.04, 0.1, 0.2, 0.4, 0.8], n = new Array(E.length + 1).fill(0), C = [[0, 0, 0], [40, 0, 60], [20, 20, 120], [0, 60, 170], [0, 120, 120], [40, 130, 50], [130, 130, 40], [210, 140, 30], [240, 70, 40], [255, 255, 255]]; let mean = 0, clip = 0, sat = 0; const Y = new Float32Array(w * h), rgb = [0, 0, 0];
  for (let i = 0; i < w * h; i++) { const r = L[d[i * 4]], g = L[d[i * 4 + 1]], b = L[d[i * 4 + 2]], y = 0.2126 * r + 0.7152 * g + 0.0722 * b; Y[i] = y; mean += y; rgb[0] += r; rgb[1] += g; rgb[2] += b; if (Math.max(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]) >= 253) clip++; sat += (Math.max(r, g, b) - Math.min(r, g, b)) / (Math.max(r, g, b) + 1e-4); let k = 0; while (k < E.length && y >= E[k]) k++; n[k]++; const z = C[k]; d[i * 4] = z[0]; d[i * 4 + 1] = z[1]; d[i * 4 + 2] = z[2]; d[i * 4 + 3] = 255; }
  const S = Y.slice().sort(), p = (k: number) => (100 * S[Math.min(S.length - 1, Math.floor(S.length * k))]).toFixed(2), T = w * h, u = (k: number) => { let a = 0; for (let i = 0; i <= k; i++) a += n[i]; return (100 * a / T).toFixed(0); }; x.putImageData(im, 0, 0);
  return { s: `mean ${(100 * mean / T).toFixed(2)}%  p5 ${p(0.05)} p25 ${p(0.25)} p50 ${p(0.5)} p75 ${p(0.75)} p95 ${p(0.95)} p99 ${p(0.99)} | below 0.5% ${u(1)}  1% ${u(2)}  2% ${u(3)}  4% ${u(4)}  10% ${u(5)}  | above 40% ${(100 * (n[8] + n[9]) / T).toFixed(2)} 80% ${(100 * n[9] / T).toFixed(2)} clipped ${(100 * clip / T).toFixed(2)} | sat ${(sat / T).toFixed(2)} avg rgb ${rgb.map(v => (100 * v / T).toFixed(1)).join('/')}`, zones: q.toDataURL('image/png') };
}
async function run(o: Job): Promise<{ pics: Pic[]; info: string; errors: string[] }> {
  gl ??= new THREE.WebGLRenderer({ canvas: document.querySelector('canvas')!, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); G.NEVERTIDE_LOOK = o.look ? { [o.shot]: o.look } : undefined; G.NEVERTIDE_LOOK_ID = ++id; let tb = performance.now();
  const k = JSON.stringify([o.modules, o.shot, (o.look as { lights?: { add?: unknown } })?.lights?.add]); if (k !== key) { for (const q of DONE) BLOCKOUT[q] = !!o.keep?.includes(q); city = new City(await createMaterials(gl)); await city.build(MODULES.filter(m => !o.modules || o.modules.includes(m.name)), [o.shot as ShotId]); key = k; } tb = performance.now() - tb;
  film ??= await createRenderer(gl, createLook()) as FilmRenderer; const c = (film as unknown as { cache: { probes: Map<string, unknown>; plans: Map<string, unknown>; env: string } }).cache; c.plans.clear(); c.env = '';
  const gone = o.off ? city.lights.all.filter(l => new RegExp(o.off!).test(l.name ?? '')) : []; const keep = city.lights.all; if (gone.length) city.lights.all = keep.filter(l => !gone.includes(l));
  const t0 = performance.now(), pics: Pic[] = []; await film.renderFrame(city, { ...o, cam: o.cam as CameraState }); gl.getContext().finish(); const ms = performance.now() - t0; city.lights.all = keep;
  const shoot = (tag: string) => { const s = stats(); pics.push({ tag, png: gl.domElement.toDataURL('image/png'), stats: s.s }); if (o.zones) pics.push({ tag: tag + '_zones', png: s.zones, stats: '' }); }; shoot('');
  for (const v of o.variants ?? []) { G.NEVERTIDE_LOOK = { [o.shot]: v.look }; film.present(); shoot('_' + v.tag); }
  const st = city.stats(); return { pics, info: `build ${tb | 0} ms, render ${ms | 0} ms, tris ${st.tris}, draws ${st.draws}, lights ${st.lights}${who(o, city.lights.all)}`, errors: city.errors };
}
(window as unknown as { bench: unknown }).bench = { run };
