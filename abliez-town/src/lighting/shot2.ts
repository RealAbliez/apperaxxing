/** SHOT 2, THE DROP. Key: the noodle boat. Behind it steam and one hard backlight for the umbrella's rim. Cold moon down the slot. Everything else falls away into the dark */
import { CORAL, MOON, TUNGSTEN, SODIUM, hex, tone, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 0.74, bloom: 0.06, halation: 0.035, distortion: 0.012, aberration: 0.0006, vignette: 0.30, grain: 0.014 },
  moon: { az: -1, el: 52, color: tone(MOON, 1), power: 0.5, size: 0.05 },
  dome: 3,
  sky: { zenith: hex('#0B1622', 0.02), horizon: hex('#22384a', 0.03), halo: 0.12, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.6, cloud: hex('#5d7080', 0.03), city: hex('#C8601A', 0.004), bank: [-110, 30], bankColor: [0, 0, 0], bankTight: 5 },
  fog: { sigma: 0.0040, fall: 45, ground: 14, layer: 0, top: 10, soft: 6, billow: 6, air: 0.0006, airFall: 400, tile: [17, 11], lumpy: 0.85, wind: [0.12, 0.30, 0.22], steam: 0, steamY: 14.6, steamFall: 2.2, puffs: [], g1: 0.70, share: 0.5, g2: -0.1 },
  haze: { glow: [0.006, 0.006, 0.006], glowFall: 16, base: hex('#27424A', 0.0010), sky: hex('#3a5a70', 0.008), skyFrom: 12, skyTo: 70, moon: 1.0, far: [0.9, 1.02, 1.0], farDist: 400 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.0, shadow: [0.88, 1.0, 1.12], mid: [1.03, 1.0, 0.95], high: [1.0, 0.985, 0.95], bleed: 0.28 },
  map: [-24, -120, 24, 0], blur: [1.8, 7], glowGamma: 0.7,
  adjust: [
    { match: '', gain: 1.8, at: [5.2, 16, -30, 7.5] }, // the stalls on the right: a second, lower pool
  ],
  lights: [
    { name: 'k-rim', pos: [1.05, 18.0, -31.8], aim: [-1.05, 15.3, -24.6], cone: [16, 34], color: tone(TUNGSTEN, 1), power: 24, radius: 0.22, key: true, shadow: true, fog: 0.6 },
    { name: 'a-coral', pos: [4.7, 18.2, -40.5], aim: [2.4, 14, -31], color: tone(CORAL, 1), power: 9, radius: 0.9, range: 26, fog: 1.2 },
    { name: 'd-mid', pos: [0.9, 20.2, -54], color: tone(SODIUM, 1), power: 34, radius: 0.5, range: 34, fog: 3 },
    { name: 'd-far', pos: [0.2, 22.5, -77], color: tone(SODIUM, 1), power: 110, radius: 0.8, range: 50, fog: 3 },
    { name: 's-left', pos: [-8.6, 18.4, -36.5], aim: [-3, 14, -30], cone: [30, 62], color: tone(SODIUM, 1), power: 26, radius: 0.35, range: 26, fog: 1.5 },
  ],
};
export default L;
