// The plan of Skymere. x = east, z = south (towards the default camera), y = up, metres. The lake surface is y = 0.
import { clamp, smooth, fbm2 } from '../kit/math.js';
export const LAKE = { x: 0, z: 90, a: 95, b: 75, channel: 57, lip: 205 };

// Landmarks. y = ground level, r = levelled radius, rot = yaw (0 faces south).
export const SITES = {
  citadel: { x: 0, z: -120, y: 46, r: 76, rot: 0 },
  plaza: { x: 0, z: -4, y: 8, r: 30, rot: 0 },
  clocktower: { x: 60, z: 0, y: 8, r: 21, rot: 0 },
  cathedral: { x: -122, z: -30, y: 24, r: 50, rot: .58 },
  library: { x: -186, z: -138, y: 38, r: 38, rot: .75 },
  spire: { x: 170, z: -66, y: 44, r: 28, rot: -.35 },
  forge: { x: 162, z: 62, y: 7, r: 31, rot: -Math.PI / 2 },
  worldtree: { x: -182, z: 92, y: 12, r: 36, rot: 1.35 },
  tavern: { x: 85, z: 139, y: 3, r: 20, rot: 1.25 },
  airdock: { x: 262, z: -6, y: 26, r: 38, rot: Math.PI / 2 },
};
// Landmarks that do not shape the ground.
export const FREE = {
  greatbridge: { x: 0, z: 182, y: 0, rot: 0 },
  moonshrine: { x: -20, z: 86, y: 0, rot: 0 },
  skycastle: { x: 212, z: -182, y: 158, rot: -.35 },
};
// Drifting islands: [variant, x, y, z, yaw, scale]
export const ISLETS = [
  [0, -262, 62, 236, .5, 1.25], [1, -330, 96, -30, 1.2, 1.1], [2, 118, 210, -300, -.3, 1.3], [3, -120, 172, -262, .2, 1.45], [4, 330, 74, 168, -.7, 1.3], [5, -70, 128, -36, .4, .95],
  [3, 352, 132, -110, -1.2, 1.2], [5, 236, 108, 60, -.9, 1.05], [2, -300, 150, -210, .9, 1.2], [1, 96, 58, 318, 2.6, 1.0], [0, 40, 250, -420, 0, 1.6], [4, -420, 70, -160, .8, 1.3], [1, 420, 190, -260, -.8, 1.3],
];
// Streets: [x, z, y?]. w = width, c = 1 cobbled, 0 earth.
export const ROADS = [
  { w: 6.5, c: 1, houses: 1, p: [[-68, 182, 6], [-84, 164, 5], [-100, 138, 5], [-113, 100, 6], [-110, 62, 7], [-90, 30, 8.5], [-62, 8, 9], [-30, -3, 8], [0, -4, 8]] },
  { w: 6.5, c: 1, houses: 1, p: [[0, -4, 8], [30, 8, 8], [60, 24, 7], [92, 34, 6.5], [108, 58, 6], [112, 92, 5], [109, 124, 4], [104, 150, 4], [84, 170, 5.5], [68, 182, 6]] },
  { w: 5.5, c: 1, houses: 0, p: [[0, -30, 8.5], [-20, -36, 13], [-44, -37, 19], [-57, -45, 23.5], [-46, -52, 26.5], [-14, -47, 33], [16, -46, 39], [27, -50, 42.5], [15, -54, 45], [0, -52, 46], [0, -46, 46]] },
  { w: 5.5, c: 1, houses: 0, p: [[0, -34, 8.6], [0, -20, 8], [0, -4, 8]] },
  { w: 5.5, c: 1, houses: 1, p: [[-62, 8, 9], [-80, 14, 15], [-96, 18, 21], [-120, 26, 24], [-152, 22, 25], [-180, -10, 28], [-196, -50, 32], [-186, -88, 37], [-172, -104, 38]] },
  { w: 5.5, c: 1, houses: 1, p: [[60, 24, 7], [92, 14, 13], [112, -4, 20], [128, -20, 28], [142, -34, 38], [154, -44, 43.5]] },
  { w: 5.5, c: 1, houses: 1, p: [[112, -4, 20], [142, 4, 22], [180, 4, 24], [214, 0, 26], [244, -6, 26]] },
  { w: 5, c: 1, houses: 1, p: [[112, 92, 5], [130, 78, 6], [142, 66, 7]] },
  { w: 5, c: 0, houses: 1, p: [[142, 4, 22], [168, 18, 17], [196, 34, 14], [204, 66, 12], [198, 100, 11], [186, 132, 10], [158, 152, 8], [128, 152, 5.5], [104, 150, 4]] },
  { w: 5, c: 0, houses: 1, p: [[204, 66, 12], [232, 52, 20], [246, 26, 25.5], [244, -6, 26]] },
  { w: 5, c: 1, houses: 1, p: [[-113, 100, 6], [-134, 100, 10], [-148, 98, 12]] },
  { w: 5, c: 0, houses: 1, p: [[-100, 138, 5], [-130, 150, 8], [-164, 150, 10], [-204, 146, 12], [-232, 116, 15], [-240, 70, 19], [-226, 30, 23], [-196, 8, 27], [-180, -10, 28]] },
  { w: 5, c: 0, houses: 1, p: [[-130, 150, 8], [-140, 178, 9], [-172, 196, 10], [-206, 176, 12], [-204, 146, 12]] },
  { w: 5, c: 0, houses: 1, p: [[128, 152, 5.5], [136, 178, 7], [166, 188, 9], [190, 164, 10], [186, 132, 10]] },
  { w: 5, c: 0, houses: 1, p: [[128, -20, 28], [122, -58, 36], [118, -108, 42], [112, -156, 46], [84, -196, 47], [36, -218, 47], [-22, -222, 46], [-78, -206, 45], [-118, -180, 42], [-146, -160, 39], [-172, -104, 38]] },
  { w: 5, c: 0, houses: 1, p: [[-78, -206, 45], [-104, -226, 44], [-146, -214, 42], [-158, -184, 40], [-146, -160, 39]] },
  { w: 5, c: 0, houses: 1, p: [[112, -156, 46], [146, -160, 47], [170, -134, 47], [168, -100, 45], [122, -86, 40]] },
];
// City wall with watchtowers, following the rim.
export const WALLS = [[[-70, 192], [-104, 206], [-150, 222], [-198, 212], [-236, 180], [-262, 134], [-272, 84]], [[70, 192], [104, 206], [146, 220], [190, 208], [224, 176], [246, 134], [256, 92]]];
// Pillars of rock standing in the clouds around the plateau: [x, z, r, top]
export const STACKS = [[-86, 262, 13, 6], [92, 252, 11, -4], [172, 268, 16, 10], [-196, 266, 18, 14], [-322, 110, 17, 16], [318, 64, 15, 6], [306, -96, 19, 30], [-318, -90, 21, 34], [-214, -262, 20, 44], [150, -292, 23, 48], [0, 300, 8, -14], [262, 226, 12, -6], [-38, 268, 7, -12]];
// Places in the travel menu: [id, name, blurb, look-at xyz, camera xyz]
export const PLACES = [];

const seg = (px, pz, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = clamp(((px - a[0]) * dx + (pz - a[1]) * dz) / (dx * dx + dz * dz)); return [Math.hypot(px - a[0] - dx * t, pz - a[1] - dz * t), t]; };
/** Nearest street: {d, y, road, i, t} within max. */
export function nearRoad(x, z, max = 60) { let o = { d: max }; for (const r of ROADS) for (let i = 0; i < r.p.length - 1; i++) { const a = r.p[i], b = r.p[i + 1]; if (Math.min(a[0], b[0]) - max > x || Math.max(a[0], b[0]) + max < x || Math.min(a[1], b[1]) - max > z || Math.max(a[1], b[1]) + max < z) continue; const [d, t] = seg(x, z, a, b); if (d < o.d) o = { d, y: a[2] + (b[2] - a[2]) * t, road: r, i, t }; } return o; }
/** Signed distance to the lake shore, negative in the water. */
export function lakeSd(x, z) { const n = fbm2(x * .018, z * .018, 3, 4) * 9, q = Math.hypot((x - LAKE.x) / LAKE.a, (z - LAKE.z) / LAKE.b), e = (q - 1) * Math.min(LAKE.a, LAKE.b) * (1 + .1 * q) + n * smooth(200, 150, z), c = Math.max(Math.abs(x) - LAKE.channel, 118 - z); const k = 18, h = clamp(.5 + .5 * (c - e) / k); return c * (1 - h) + e * h - k * h * (1 - h); }
/** Distance inside the plateau rim, negative beyond it. */
export function rimIn(x, z) { const a = Math.atan2(z, x), r = Math.hypot(x, z), R = 284 + 20 * fbm2(Math.cos(a) * 2.2 + 5, Math.sin(a) * 2.2, 4, 8) + 7 * fbm2(Math.cos(a) * 9, Math.sin(a) * 9, 2, 9) - 26 * smooth(.2, .9, Math.sin(a)); let d = R - r; d = Math.min(d, LAKE.lip + 1.5 - z + smooth(56, 104, Math.abs(x)) * 60); d = Math.min(d, 268.5 - x + smooth(36, 70, Math.abs(z + 6)) * 45); return d; }
