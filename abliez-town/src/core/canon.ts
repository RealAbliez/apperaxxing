import type { V3 } from './types';
/**
 * CANON: the numbers everything else is built from. Metres. Y up. -Z is north, toward the Wall. Director edits only.
 */
export const FPS = 24, DURATION = 30, FRAMES = 720, WIDTH = 1920, HEIGHT = 804, SHUTTER = 0.5 / 24;
export const GATE_W = 36, GATE_H = 36 * 804 / 1920;
export const SEED = 71077345; // ABLIEZ on a phone keypad would be too cute; this is just a number that never changes

export const LEVEL = {
  water: 0,          // Lowtide canals
  street: 14,        // top of the Drop's market deck
  ocean: 940,        // sea level behind the Wall
  wallTop: 1000,
  storey: 3.6,
};
/** The Wall: inner face is an arc, concave toward the city, leaning back with height. */
export const WALL = {
  cx: 0, cz: 3400, radius: 6400, // crest inner edge: z = -3000 at x = 0
  height: 1000, batter: 120,     // foot stands 120 m further into the city than the crest
  crestWidth: 90, ribSpacing: 160, halfAngle: 0.86,
};
/** inner face of the Wall at arc angle a (0 = due north, + = east) and height y */
export function wallPoint(a: number, y: number, inset = 0): V3 {
  const r = WALL.radius - WALL.batter * Math.max(0, 1 - y / WALL.height) ** 1.35 - inset;
  return [WALL.cx + r * Math.sin(a), y, WALL.cz - r * Math.cos(a)];
}
export const SPINDLE = { x: -520, z: -1700, height: 1480, rBase: 150, rTop: 62 };
export const TETHER = {
  radius: 35,
  /** centreline, from the socket high on the Spindle to where the end lies drowned in Lowtide */
  path: [
    [-505, 905, -1655], [-452, 610, -1420], [-392, 415, -1160], [-318, 322, -900], [-232, 282, -640], [-138, 268, -390],
    [-42, 247, -218], [62, 229, -92], [186, 236, 62], [318, 214, 236], [452, 132, 432], [600, 58, 640], [742, 14, 836],
  ] as V3[],
};
/** The Drop: canyon along x = 0, from the mouth over Lowtide northward */
export const DROP = { x: 0, halfWidth: 9.5, zMouth: 36, zEnd: -330, rimHeight: 158 };
/** Lowtide's main canal, same axis, running south from the mouth of the Drop */
export const CANAL = { x: 0, halfWidth: 15, zNorth: 36, zSouth: 520 };
export const CROWN = { x: 640, z: -1250, radius: 520, minH: 420, maxH: 930 };
export const CITY = { radius: 2700, mistTop: 150 };
/** Direction TO the moon: over the ocean, behind-left of the city, so towers are rim-lit and the sea glitters */
export const MOON_DIR: V3 = (() => { const v = [-0.52, 0.46, -0.84], l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l] as V3; })(); // direction TO the moon
export const WHALE = { length: 300 };

/** sRGB hex. Never pure cyan, never hot pink. The whale owns turquoise. */
export const PALETTE = {
  inkBlue: '#0B1622', wetBlack: '#05080B', deepNavy: '#101F30', seaGreen: '#1F4A45', kelp: '#2E6B62', fogBlue: '#27424A',
  sodium: '#FF9A3C', ember: '#C8601A', gold: '#FFD08A', tungsten: '#FFB46B', coral: '#FF4B3A', rustRed: '#8E2F22', magenta: '#B0307A',
  paleStone: '#B9B2A3', bone: '#D8CFBC', concrete: '#6E716C', rust: '#6B3A22', moss: '#3C4A32', moon: '#A9BDD0',
  whale: '#9FF5E6',
};
/** sRGB hex -> linear rgb */
export function lin(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [n >> 16 & 255, n >> 8 & 255, n & 255].map(v => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }) as [number, number, number];
}
/** surface material ids: layer index in the material library. aMat.x */
export const MAT = {
  concrete: 0, stainedConcrete: 1, paintedMetal: 2, rustMetal: 3, corrugated: 4, bareSteel: 5, paleStone: 6, blackGlass: 7,
  tile: 8, brick: 9, plaster: 10, wood: 11, plastic: 12, rubber: 13, fabric: 14, hullPlate: 15, cableSkin: 16, asphalt: 17,
  mossRock: 18, paper: 19, brass: 20, ceramic: 21, skin: 22, tarp: 23,
} as const;
export type MatId = typeof MAT[keyof typeof MAT];
