/**
 * HERO MOTION: everything the cameras are timed against, as pure functions of film time (seconds). No three.js.
 * Headings are radians clockwise from north seen from above: 0 = -Z (north), PI/2 = +X (east). forward = [sin h, 0, -cos h].
 * To place a model that faces -Z: rotation order YXZ, rotation.set(pitch, -heading, -roll).
 */
import type { V3 } from '../core/types';
import { lerp, noise1, smootherstep } from '../core/rng';

export const DEG = Math.PI / 180;
export interface Pose { pos: V3; heading: number; /** nose up + */ pitch: number; /** leans right + */ roll: number; /** m/s */ speed: number }
export const forward = (heading: number, pitch = 0): V3 => [Math.sin(heading) * Math.cos(pitch), Math.sin(pitch), -Math.cos(heading) * Math.cos(pitch)];

/** motion on a circle: at time t1 it is at p1 with heading h1 (deg), speed v, turning w deg/s, climbing vy m/s */
const arc = (t: number, t1: number, p1: V3, h1: number, v: number, w: number, vy: number): Pose => {
  const s = t - t1, a = h1 * DEG, k = w * DEG, h = a + k * s, R = v / k;
  return { pos: [p1[0] - R * (Math.cos(h) - Math.cos(a)), p1[1] + vy * s, p1[2] - R * (Math.sin(h) - Math.sin(a))], heading: h, pitch: Math.atan2(vy, v), roll: Math.atan2(v * v, 9.81 * R), speed: v };
};

// ---------- THE LANTERN WHALE ----------
/** 9 s per tail beat. It glides: heave and pitch follow the beat with small amplitude */
export const WHALE_BEAT = 9;
/**
 * Body centre, heading, pitch and roll of the whale. Defined for shot 4 (t < 23) and shot 5 (t >= 23); the cut between them hides a jump in time.
 * Shot 4: starts behind the Blind Tower and crosses toward us, left to right, over the Drop and the Tether. Shot 5: glides out from in front of the Spindle into the gap before the Crown.
 */
export function whaleAt(t: number): Pose {
  const p = t < 23 ? arc(t, 23, [128, 334, -246], 118, 48, 2.4, -4) : arc(t, 30, [-1822, 1172, 1430], 120, 10, 1.0, 1.5);
  const b = 2 * Math.PI * t / WHALE_BEAT;
  p.pos[1] += 1.6 * Math.sin(b); p.pitch += 1.1 * DEG * Math.cos(b); p.roll = p.roll * 0.8 + 0.8 * DEG * Math.sin(b * 0.5 + 1); return p;
}

// ---------- SHOT 1: the passing lantern boat ----------
/** 5.5 m boat (origin at the waterline, amidships). Poled up-canal toward the lit slot; one push every 2.6 s */
export function boatAt(t: number): Pose {
  const k = 3.5 * t + 0.14 * Math.sin(2 * Math.PI * t / 2.6), a: V3 = [-9.0, 0, 393.6], h = 17.5 * DEG - 5 * DEG * smootherstep(0, 6, t);
  const x = a[0] + k * Math.sin(14 * DEG), z = a[2] - k * Math.cos(14 * DEG);
  return { pos: [x, 0.025 * Math.sin(t * 1.9), z], heading: h, pitch: 0.6 * DEG * Math.sin(t * 2.4 + 1), roll: 1.4 * DEG * Math.sin(t * 1.45), speed: 3.5 };
}
export const BOAT = { length: 5.5, beam: 1.45, /** paper lantern on a bow pole, local [right, up, forward] */ lantern: [0.12, 2.25, 2.1] as V3, man: [0, 0.3, -1.9] as V3 };

// ---------- SHOT 2: the umbrella figure ----------
/** feet position, a slow 0.45 m/s (tired, carrying shopping), stopping 0.4 m short of the awning of Lowtide Noodles so the umbrella never touches it; step phase 0..1 = one full stride of 0.9 m. The shot 2 focus pull follows this function */
export function figureAt(t: number): { pos: V3; heading: number; stride: number; umbrella: V3 } {
  const s = t - 6, z = -23.2 - 0.45 * s, x = -0.98 + 0.04 * Math.sin(s * 0.7) - 0.075 * s, st = (0.45 * s / 0.9) % 1;
  return { pos: [x, 14, z], heading: -7 * DEG, stride: st < 0 ? st + 1 : st, umbrella: [x + 0.1, 14 + 2.08 + 0.015 * Math.sin(st * 4 * Math.PI), z - 0.04] };
}

/** camera drift: smooth, zero-mean, amplitude `amp`, about `hz` cycles a second */
export const drift = (t: number, amp: number, hz: number, seed: number) => amp * 2 * ((noise1(t * hz * 2, seed) + 0.45 * noise1(t * hz * 4.3 + 7.7, seed + 31)) / 1.45 - 0.5);
export const mix3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
