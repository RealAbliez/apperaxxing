/** SHOT 1, LOWTIDE. Black water, paper lanterns, and far off the lit slot of the Drop burning in its own steam */
import type { V3 } from '../core/types';
import { BOAT, boatAt } from '../layout/hero';
import { MOON, SODIUM, hex, tone, type ShotLook } from './table';
const lantern = (t: number): V3 => { const b = boatAt(t), s = Math.sin(b.heading), c = Math.cos(b.heading), [r, u, f] = BOAT.lantern; return [b.pos[0] + r * c + f * s, b.pos[1] + u, b.pos[2] + r * s - f * c]; };
const L: ShotLook = {
  post: { exposure: 1.3, bloom: 0.06, halation: 0.03, distortion: 0.012, aberration: 0.0006, vignette: 0.28, grain: 0.014 },
  moon: { az: -38, el: 34, color: tone(MOON, 1), power: 0.26, size: 0.02 },
  dome: 1.4,
  sky: { zenith: hex('#0B1622', 0.012), horizon: hex('#22384a', 0.022), halo: 0.08, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.6, cloud: hex('#5d7080', 0.020), city: hex('#C8601A', 0.006), bank: [-110, 30], bankColor: [0, 0, 0], bankTight: 5 },
  fog: { sigma: 0.0026, fall: 45, ground: 0, layer: 0.006, top: 5, soft: 6, billow: 12, air: 0.00025, airFall: 600, tile: [90, 40], lumpy: 0.8, wind: [0.5, 0.08, 0.3], steam: 0, steamY: 0, steamFall: 4, puffs: [], g1: 0.75, share: 0.5, g2: -0.1 },
  haze: { glow: [0.018, 0.018, 0.018], glowFall: 60, base: hex('#27424A', 0.0015), sky: hex('#3a5a70', 0.007), skyFrom: 20, skyTo: 180, moon: 1.4, far: [0.85, 1.03, 1.0], farDist: 900,
    // cool mist between the hulls and the mouth of the Drop: it starts behind the boat, so the foreground stays black
    deep: { near: hex('#1c4a5e', 0.022), far: hex('#335f7a', 0.050), from: 45, to: 330, top: 40, fall: 70, thick: 0.5 } },
  // the lit slot: one smooth pool of light in the steam at the mouth of the Drop, instead of a strong lamp glittering on every wet wall
  airs: [{ name: 'slot', at: [0, 20, 20], r: 48, h: 26, color: tone([1, 0.62, 0.3], 0.5) }],
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.0, shadow: [0.74, 1.0, 1.20], mid: [1.0, 1.0, 0.98], high: [1.0, 0.985, 0.95], bleed: 0.26 },
  map: [-260, -360, 260, 520], blur: [9, 34], glowGamma: 0.7, adjust: [{ match: '^mouth', gain: 3.5, radius: 16 }, { match: '', gain: 2.4, radius: 0.7, test: l => l.pos[2] < 320 }, { match: '', gain: 1.2, radius: 0.7, test: l => l.pos[2] >= 320 }, { match: '^moored', gain: 2 }], 
  lights: [
    { name: 'boat-lamp', pos: [0, 0, 0], at: lantern, color: tone(SODIUM, 1), power: 4.5, radius: 0.35, range: 24, fog: 0.6, key: true },
  ],
};
export default L;
