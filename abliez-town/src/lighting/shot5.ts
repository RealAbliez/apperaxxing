/** SHOT 5, THE REVEAL. Moon low over the sea behind the city, left of frame: rims, glitter. A pale cloud bank behind our left shoulder rakes the Wall. Amber city glow under the mist. The whale is the one bright thing */
import { MOON, hex, tone, SODIUM, TUNGSTEN, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 1.5, bloom: 0.055, halation: 0.03, distortion: 0.006, aberration: 0.0005, vignette: 0.28, grain: 0.014 },
  moon: { /* the glitter path on the sea stands at this azimuth: between the Spindle (22) and the Crown (32-46). Keep it stable, atmos/ocean.ts follows it */ az: 27.5, el: 19, color: tone(MOON, 1), power: 0.32, size: 0.014 },
  dome: 1,
  sky: { zenith: hex('#0B1622', 0.006), horizon: hex('#22384a', 0.016), halo: 0.10, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.55, cloud: hex('#5d7080', 0.016), city: hex('#C8601A', 0.0008), bank: [-104, 14], bankColor: tone([0.62, 0.74, 0.86], 0.42), bankTight: 7 },
  fog: { sigma: 0.0009, fall: 95, ground: 8, layer: 0.0058, top: 88, soft: 55, billow: 150, air: 0.000032, airFall: 1400, tile: [1500, 420], lumpy: 0.8, wind: [4, 0.3, 1.5], steam: 0, steamY: 0, steamFall: 1, puffs: [], g1: 0.78, share: 0.55, g2: -0.12 },
  haze: { glow: [0.12, 0.105, 0.09], glowFall: 95, base: hex('#27424A', 0.0010), sky: hex('#3a5a70', 0.0055), skyFrom: 40, skyTo: 330, moon: 1.6, far: [0.82, 1.03, 1.0], farDist: 5200 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.04, shadow: [0.90, 1.0, 1.10], mid: [1.04, 1.0, 0.94], high: [1.0, 0.985, 0.95], bleed: 0.22 },
  map: [-3000, -3050, 4600, 900], blur: [45, 210], glowGamma: 0.7, adjust: [{ match: '^wall', gain: 2 }], lights: [],
};
export default L; void SODIUM; void TUNGSTEN;
