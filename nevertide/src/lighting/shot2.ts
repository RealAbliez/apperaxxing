/** SHOT 2, THE DROP. Key: the noodle boat. Behind it steam and one hard backlight for the umbrella's rim. Cold moon down the slot. Everything else falls away into the dark */
import { CORAL, MOON, TUNGSTEN, SODIUM, hex, tone, type ShotLook } from './table';
const L: ShotLook = {
  post: { exposure: 0.86, bloom: 0.06, halation: 0.035, distortion: 0.012, aberration: 0.0006, vignette: 0.30, grain: 0.014 },
  moon: { az: -1, el: 52, color: tone(MOON, 1), power: 1.5, size: 0.05 },
  dome: 9,
  sky: { zenith: hex('#12304a', 0.024), horizon: hex('#1f4256', 0.034), halo: 0.12, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.6, cloud: hex('#456a86', 0.036), city: hex('#C8601A', 0.004), bank: [-110, 30], bankColor: [0, 0, 0], bankTight: 5 },
  fog: { sigma: 0.0040, fall: 17, ground: 14, layer: 0, top: 10, soft: 6, billow: 6, air: 0.0006, airFall: 400, tile: [19, 10], lumpy: 1, wind: [0.12, 0.30, 0.22], steam: 0.24, steamY: 14, steamFall: 1.5, puffs: [[5.5, -55, 5.5, 1], [2.2, -57, 5, 0.8], [9.2, -58, 5, 0.7]] /* a low sheet of mist behind the crowd, in front of the houses. It ends below the eaves, so the tower stays clear */, g1: 0.70, share: 0.5, g2: -0.1 },
  haze: { glow: [0.006, 0.006, 0.006], glowFall: 16, base: hex('#1f5563', 0.0022), sky: hex('#22525c', 0.008), skyFrom: 12, skyTo: 70, moon: 1.0, far: [0.72, 1.04, 1.08], farDist: 160,
    // the depth of the canyon: ink near, slate far, dark again toward the top of the frame
    deep: { near: hex('#234f66', 0.95), far: hex('#4a7a96', 1.10), from: 40, to: 125, top: 11, fall: 13, thick: 0.6 } },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.0, shadowSat: 0.62, shadow: [0.72, 1.0, 1.26], mid: [1.02, 1.0, 0.97], high: [1.0, 0.985, 0.95], bleed: 0.28 },
  map: [-24, -120, 24, 0], blur: [1.8, 7], glowGamma: 0.7,
  adjust: [
    { match: '', gain: 0.35, at: [-0.44, 16.3, -27.2, 0.7] }, // the paper lantern inside the steam: it burned a white hole
    { match: '^street-end|^far-warm', gain: 0.35, fog: 0.35 }, { match: '', gain: 0.4, fog: 0.35, at: [7, 20, -64, 27] }, // far lamps stay points: their light on the mist turned the cold distance grey and lilac
    { match: '^noodles-key', gain: 1.5 }, { match: '', gain: 1.5, at: [-2.1, 16.6, -29.6, 2.6] }, // the stall is the key of the shot
    { match: '', gain: 2.2, fog: 0.4, at: [5.6, 16, -31, 6.5] }, // the stalls on the right: a second, lower pool
  ],
  // LOWTIDE NOODLES, held under the hero: a quarter down, its right-hand tube tired, rust-water along the lower edge
  // the sky in the wet deck between the menu board and the crates
  wet: { at: [1.14, 14, -28], right: [0.44, 0, 0], up: [0.59, 0, -3.2], gain: [1.1, 1.4, 1.66], from: 0.02 },
  window: { at: [-2.67, 17.1, -28.7], right: [1.32, 0, 0.17], up: [0, 0.40, 0], gain: 0.74, weak: [0.42, 0.72], stain: 0.7 },
  lights: [
    { name: 'k-rim', pos: [1.05, 18.0, -31.8], aim: [-1.05, 15.3, -24.6], cone: [16, 34], color: tone(TUNGSTEN, 1), power: 26, radius: 0.22, key: true, shadow: true, fog: 0.3 },
    // a thin cold edge on her right shoulder, sleeve and umbrella: level, from her right and a little behind, clear of the steam. Its range ends just past her and it stays above the deck. (Never `fill`: fills ignore the cone and it would flood the fish stall)
    { name: 'c-rim', pos: [2.7, 16.5, -26.4], aim: [-1.15, 15.9, -24.6], cone: [5, 10], color: hex('#b9c6d0', 1), power: 330, radius: 0.12, range: 5.6, key: true, fog: 0 },
    { name: 'a-coral', pos: [4.7, 18.2, -40.5], aim: [2.4, 14, -31], color: tone(CORAL, 1), power: 9, radius: 0.9, range: 26, fog: 0.25 },
    // the cold half of the picture: sea-green and ink-blue air behind the stall, and a cold slot of sky on the left-hand walls. spec: 0 = no highlight: they tint the air (slate and sea green, never turquoise: that is the whale's) and must never be seen mirrored in the wet deck. key = in every pass and without shadow: otherwise the renderer makes them shadowed guests from 16 passes up and their glow in the fog, the cold depth, is lost
    { name: 'c-mid', pos: [5.5, 19.5, -52], color: hex('#28505f', 1), power: 18, radius: 1.2, range: 40, fog: 3, key: true, spec: 0 },
    { name: 'c-far', pos: [10.5, 21, -80], color: hex('#264d62', 1), power: 34, radius: 2, range: 75, fog: 3, key: true, spec: 0 },
    { name: 'c-left', pos: [-6.2, 24, -30], aim: [-7.5, 15, -24], cone: [40, 80], color: hex('#356a94', 1), power: 120, radius: 1.5, range: 30, fog: 1, key: true, spec: 0 },
    { name: 'c-fore', pos: [2.5, 25, -15], aim: [0, 14, -20], cone: [35, 75], color: hex('#33688c', 1), power: 22, radius: 2, range: 30, fog: 0.5, key: true, spec: 0 },
    { name: 'd-far', pos: [8.6, 21, -70], color: tone(SODIUM, 1), power: 16, radius: 0.6, range: 26, fog: 0.5 },
  ],
};
export default L;
