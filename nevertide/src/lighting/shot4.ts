/** SHOT 4, THE WHALE. The roofs are nearly dark and cold; the whale is the key light, and it moves */
import { MOON, hex, tone, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 1.35, bloom: 0.065, halation: 0.025, distortion: 0.008, aberration: 0.0005, vignette: 0.26, grain: 0.014 },
  moon: { az: -30, el: 27, color: tone(MOON, 1), power: 0.24, size: 0.014 },
  dome: 1,
  sky: { zenith: hex('#0B1622', 0.006), horizon: hex('#22384a', 0.015), halo: 0.07, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.55, cloud: hex('#5d7080', 0.014), city: hex('#C8601A', 0.0016), bank: [-110, 16], bankColor: tone([0.62, 0.74, 0.86], 0.16), bankTight: 7 },
  fog: { sigma: 0.0011, fall: 110, ground: 8, layer: 0.004, top: 115, soft: 60, billow: 140, air: 0.00007, airFall: 1200, tile: [900, 320], lumpy: 0.8, wind: [4, 0.3, 1.5], steam: 0, steamY: 0, steamFall: 1, puffs: [], g1: 0.75, share: 0.5, g2: -0.12 },
  haze: { glow: [0.09, 0.08, 0.07], glowFall: 120, base: hex('#27424A', 0.003), sky: hex('#3a5a70', 0.012), skyFrom: 40, skyTo: 330, moon: 1.4, far: [0.82, 1.03, 1.0], farDist: 3800 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.04, shadow: [0.90, 1.0, 1.10], mid: [1.04, 1.0, 0.94], high: [1.0, 0.985, 0.95], bleed: 0.22 },
  map: [-1500, -3050, 2300, 300], blur: [40, 180], glowGamma: 0.7, adjust: [{ match: '^whale', gain: 5 }], lights: [],
};
export default L;
