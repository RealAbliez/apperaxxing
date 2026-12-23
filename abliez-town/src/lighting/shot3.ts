/** SHOT 3, THE RISE. Amber canyon below, moonlight on the top of the east wall, cold sky behind the black Tether and its train of lights */
import { MOON, SODIUM, hex, tone, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 2.2, bloom: 0.06, halation: 0.03, distortion: 0.012, aberration: 0.0006, vignette: 0.28, grain: 0.014 },
  moon: { az: -52, el: 48, color: tone(MOON, 1), power: 0.38, size: 0.02 },
  dome: 2.4,
  sky: { zenith: hex('#0B1622', 0.012), horizon: hex('#22384a', 0.022), halo: 0.10, haloColor: tone([0.60, 0.72, 0.86], 1), haloAt: [-20, 34], cover: 0.6, cloud: hex('#5d7080', 0.022), city: hex('#C8601A', 0.004), bank: [-110, 30], bankColor: [0, 0, 0], bankTight: 5 },
  fog: { sigma: 0.0042, fall: 60, ground: 14, layer: 0.002, top: 60, soft: 40, billow: 60, air: 0.00018, airFall: 700, tile: [120, 70], lumpy: 0.8, wind: [0.5, 0.35, 0.8], steam: 0, steamY: 14, steamFall: 8, puffs: [], g1: 0.72, share: 0.5, g2: -0.1 },
  haze: { glow: [0.030, 0.030, 0.030], glowFall: 45, base: hex('#27424A', 0.003), sky: hex('#3a5a70', 0.014), skyFrom: 60, skyTo: 190, moon: 1.4, far: [0.85, 1.03, 1.0], farDist: 1200 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.0, shadowSat: 0.7, shadow: [0.76, 1.0, 1.22], mid: [1.02, 1.0, 0.96], high: [1.0, 0.985, 0.95], bleed: 0.26 },
  map: [-60, -360, 60, 60], blur: [4, 16], glowGamma: 0.7, adjust: [{ match: '', gain: 2.4 }, { match: '^tether', gain: 1.5 }],
  lights: [
    // air: cold planes between the houses, amber breathing up from the floor of the canyon. Never seen reflected (spec 0), in every pass and unshadowed (key)
    { name: 'c-mid', pos: [0, 60, -112], color: hex('#35585f', 1), power: 140, radius: 2, range: 75, fog: 3, key: true, spec: 0 },
    { name: 'c-far', pos: [0, 74, -205], color: hex('#2d4c60', 1), power: 440, radius: 4, range: 150, fog: 3, key: true, spec: 0 },
    { name: 'e-floor', pos: [0, 23, -165], color: tone(SODIUM, 1), power: 1500, radius: 3, range: 80, fog: 3, key: true, spec: 0 },
    // cold spill down the near wall on the right, so that it is a wall and not a black border
    { name: 'c-near', pos: [2.5, 80, -52], aim: [9, 50, -40], cone: [35, 75], color: hex('#33688c', 1), power: 150, radius: 2, range: 60, fog: 0.5, key: true, spec: 0 },
  ],
};
export default L;
