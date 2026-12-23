import type { CameraState, ShotDef, V3 } from '../core/types';
import { smootherstep, lerp } from '../core/rng';
const L = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
/** first blocking by the director; agent 2 refines */
export const SHOTS: ShotDef[] = [
  { id: 1, name: 'LOWTIDE', start: 0, end: 6, reflectY: 0, shadowCenter: [0, 40, 200], shadowRadius: 260, camera: t => { const k = smootherstep(1.4, 6.6, t); return { pos: L([-3.2, 1.15, 318], [-3, 1.5, 314], t / 6), target: L([1, 0.6, 290], [-1, 16, 292], k), focal: 32, fstop: 2, focus: lerp(14, 90, k), near: 0.15, far: 6000 }; } },
  { id: 2, name: 'THE DROP', start: 6, end: 12, reflectY: 14, shadowCenter: [0, 40, -80], shadowRadius: 130, camera: t => { const s = t - 6; return { pos: [-1.6 + s * 0.05, 15.62, -14 - s * 0.62], target: [0.6, 16.5, -60], focal: 40, fstop: 1.8, focus: 11, near: 0.1, far: 3000 }; } },
  { id: 3, name: 'THE RISE', start: 12, end: 17, reflectY: 14, shadowCenter: [0, 90, -110], shadowRadius: 190, camera: t => { const k = smootherstep(-1, 6, t - 12); return { pos: [2.5, lerp(24, 128, k), -30], target: [-3, lerp(48, 196, k), -150], focal: 27, fstop: 2.8, focus: 60, near: 0.2, far: 5000 }; } },
  { id: 4, name: 'THE WHALE', start: 17, end: 23, reflectY: null, shadowCenter: [0, 200, -200], shadowRadius: 700, camera: t => { const s = t - 17; return { pos: [190 - s * 2, 318 + s, 420 - s * 5], target: [40, 330, -300], focal: 35, fstop: 2.8, focus: 420, near: 1, far: 9000 }; } },
  { id: 5, name: 'THE REVEAL', start: 23, end: 30, reflectY: null, shadowCenter: [0, 300, -900], shadowRadius: 2600, camera: t => { const k = smootherstep(-2, 8, t - 23); return { pos: L([250, 820, 700], [430, 1330, 1900], k), target: L([-60, 520, -900], [-40, 560, -1500], k), focal: 30, fstop: 4, focus: 2000, near: 4, far: 40000 }; } },
];
export const shotAt = (t: number): ShotDef => SHOTS.find(s => t >= s.start && t < s.end) ?? SHOTS[4];
