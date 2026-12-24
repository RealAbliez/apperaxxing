/** SHOT 1, LOWTIDE. Black water, paper lanterns, and far off the lit slot of the Drop burning in its own steam */
import { MOON, hex, tone, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 1.5, bloom: 0.06, halation: 0.03, distortion: 0.012, aberration: 0.0006, vignette: 0.28, grain: 0.014 },
  moon: { az: -38, el: 34, color: tone(MOON, 1), power: 0.26, size: 0.02 },
  dome: 1.4,
  sky: { zenith: hex('#0B1622', 0.012), horizon: hex('#22384a', 0.022), halo: 0.08, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.6, cloud: hex('#5d7080', 0.020), city: hex('#C8601A', 0.006), bank: [-110, 30], bankColor: [0, 0, 0], bankTight: 5 },
  fog: { sigma: 0.0026, fall: 45, ground: 0, layer: 0.006, top: 5, soft: 6, billow: 12, air: 0.00025, airFall: 600, tile: [90, 40], lumpy: 0.8, wind: [0.5, 0.08, 0.3], steam: 0, steamY: 0, steamFall: 4, puffs: [], g1: 0.75, share: 0.5, g2: -0.1 },
  haze: { glow: [0.05, 0.05, 0.05], glowFall: 60, base: hex('#27424A', 0.0015), sky: hex('#3a5a70', 0.007), skyFrom: 20, skyTo: 180, moon: 1.4, far: [0.85, 1.03, 1.0], farDist: 900 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.0, shadow: [0.90, 1.0, 1.10], mid: [1.04, 1.0, 0.94], high: [1.0, 0.985, 0.95], bleed: 0.26 },
  map: [-260, -360, 260, 520], blur: [9, 34], glowGamma: 0.7, adjust: [{ match: '^mouth', gain: 7 }, { match: '', gain: 2 }, { match: '^moored', gain: 2 }], lights: [],
};
export default L;
