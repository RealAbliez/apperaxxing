/**
 * THE FIVE LOCKED CAMERAS. Pure functions of film time. Yaw is degrees clockwise from north, pitch is degrees up.
 * Moves that start or stop inside a shot use smootherstep (zero velocity and acceleration at the ends); moves that run through a cut have constant speed.
 * f-numbers are "large format" values: they give the blur of a 65 mm-class camera on our 36 mm gate.
 */
import type { CameraState, ShotDef, V3 } from '../core/types';
import { lerp, smootherstep, smoothstep } from '../core/rng';
import { DEG, boatAt, drift, figureAt, forward, mix3, whaleAt } from './hero';

interface Move { pos: V3; yaw: number; pitch: number; roll?: number }
/** centimetre drift of the rig + hundredths of a degree of the head */
const rig = (m: Move, t: number, seed: number, cm: number, hz = 0.22, deg = cm * 0.012): { pos: V3; target: V3; roll: number } => {
  const a = cm / 100, pos: V3 = [m.pos[0] + drift(t, a, hz, seed), m.pos[1] + drift(t, a * 0.7, hz * 0.8, seed + 1), m.pos[2] + drift(t, a * 0.6, hz * 0.7, seed + 2)];
  const f = forward((m.yaw + drift(t, deg, hz * 0.9, seed + 3)) * DEG, (m.pitch + drift(t, deg * 0.7, hz * 1.1, seed + 4)) * DEG);
  return { pos, target: [pos[0] + f[0] * 100, pos[1] + f[1] * 100, pos[2] + f[2] * 100], roll: ((m.roll ?? 0) + drift(t, deg * 0.8, hz * 0.6, seed + 5)) * DEG };
};
/** distance of p along the view axis: what a focus puller measures */
const along = (c: { pos: V3; target: V3 }, p: V3) => ((c.target[0] - c.pos[0]) * (p[0] - c.pos[0]) + (c.target[1] - c.pos[1]) * (p[1] - c.pos[1]) + (c.target[2] - c.pos[2]) * (p[2] - c.pos[2])) / 100;

export const SHOTS: ShotDef[] = [
  { // 32 mm on a floating pontoon in the canal, 1.15 m above the water. Locked low, then one heavy tilt of 18 degrees
    id: 1, name: 'LOWTIDE', start: 0, end: 6, reflectY: 0, shadowCenter: [0, 30, 290], shadowRadius: 260,
    camera(t): CameraState {
      const k = smootherstep(1.1, 5.7, t), c = rig({ pos: mix3([-3.4, 1.15, 401], [-3.0, 1.18, 399], t / 6), yaw: lerp(-10.5, -9, k), pitch: lerp(-7.5, 9.3, k), roll: 0.1 * Math.sin(t * 0.9) }, t, 11, 1.6, 0.25);
      const near = along(c, boatAt(t).pos); return { ...c, focal: 32, fstop: 1.6, focus: lerp(near, 62, smootherstep(2.4, 5.2, t)), near: 0.8, far: 9000 };
    },
  },
  { // 40 mm on a dolly at eye height: 0.42 m/s
    id: 2, name: 'THE DROP', start: 6, end: 12, reflectY: 14, shadowCenter: [0, 34, -50], shadowRadius: 95,
    camera(t): CameraState {
      const s = t - 6, c = rig({ pos: [-1.35 + 0.055 * s, 15.6, -14 - 0.42 * s], yaw: 2.4 - 0.1 * s, pitch: -0.7 }, t, 23, 1.2, 0.3);
      const fig = along(c, figureAt(t).pos), stall = along(c, [-2.3, 15.5, -28.4]); return { ...c, focal: 40, fstop: 1.2, focus: lerp(fig, stall, 0.35), near: 0.3, far: 2500 };
    },
  },
  { // 27 mm on a cable-cam climbing the canyon at 11-13 m/s while the head tilts up to the Tether
    id: 3, name: 'THE RISE', start: 12, end: 17, reflectY: 14, shadowCenter: [0, 110, -110], shadowRadius: 210,
    camera(t): CameraState {
      const s = t - 12, k = smoothstep(-2.2, 6.2, s), c = rig({ pos: [2.6, lerp(50, 124, k), -26 - 1.2 * s], yaw: lerp(-2, -9, smootherstep(0.4, 5.6, s)), pitch: lerp(3, 31, smootherstep(0.2, 5.4, s)) }, t, 37, 3, 0.35, 0.05);
      return { ...c, focal: 27, fstop: 2, focus: lerp(48, 165, smootherstep(1, 3.8, s)), near: 0.8, far: 6000 };
    },
  },
  { // 35 mm on a rooftop crane becoming a heavy drone: 3 m/s to the right, 3 m/s up
    id: 4, name: 'THE WHALE', start: 17, end: 23, reflectY: null, shadowCenter: [70, 180, -160], shadowRadius: 520,
    camera(t): CameraState {
      const s = (t - 17) / 6, c = rig({ pos: mix3([138, 279.9, 203.5], [156, 299, 186], s), yaw: lerp(-1, 1, s), pitch: lerp(3, 3.7, s) }, t, 41, 7, 0.2, 0.05);
      return { ...c, focal: 35, fstop: 1.4, focus: along(c, whaleAt(t).pos), near: 3, far: 15000 };
    },
  },
  { // 40 mm on an aircraft, 5 km south-west of the Spindle: the longer lens stacks the city against the Wall. Backs away and rises from just above the crest to 400 m over it, so the sea comes up behind the Wall, and settles for the title
    id: 5, name: 'THE REVEAL', start: 23, end: 30, reflectY: null, shadowCenter: [-300, 250, -500], shadowRadius: 3000,
    camera(t): CameraState {
      const k = (smootherstep(20, 30, t) - smootherstep(20, 30, 23)) / (1 - smootherstep(20, 30, 23)), c = rig({ pos: mix3([-1945, 1140, 2650], [-2049, 1390, 2883], k), yaw: lerp(20.6, 25, k), pitch: lerp(-3.6, -8.56, k) }, t, 53, 25, 0.16, 0.035);
      return { ...c, focal: 40, fstop: 2.8, focus: along(c, whaleAt(t).pos), near: 60, far: 60000 };
    },
  },
];
export const shotAt = (t: number): ShotDef => SHOTS.find(s => t >= s.start && t < s.end) ?? SHOTS[4];
