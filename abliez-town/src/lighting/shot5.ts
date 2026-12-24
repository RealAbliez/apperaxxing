/** SHOT 5, THE REVEAL. Moon low over the sea behind the city, left of frame: rims, glitter. A pale cloud bank behind our left shoulder rakes the Wall. Amber city glow under the mist. The whale is the one bright thing */
import type { V3 } from '../core/types';
import { whaleAt } from '../layout/hero';
import { SHOTS } from '../layout/shots';
import { MOON, WHALE, hex, tone, type ShotLook } from './table';
/** The whale swims close to us, a kilometre above the roofs, but the eye puts it over the city. So its pool of light lies where it SEEMS to hover: on the line from the lens through the whale, `k` times as far, `along` metres ahead of its middle */
const pool = (along: number, k = 2.9, y = 330) => (t: number): V3 => { const w = whaleAt(t), c = SHOTS[4].camera(t).pos, x = w.pos[0] - c[0], z = w.pos[2] - c[2]; return [c[0] + x * k + Math.sin(w.heading) * along, y, c[2] + z * k - Math.cos(w.heading) * along]; };
const L: ShotLook = {
  post: { exposure: 1.32, bloom: 0.055, halation: 0.03, distortion: 0.006, aberration: 0.0005, vignette: 0.28, grain: 0.014 },
  moon: { /* the glitter path on the sea stands at this azimuth: between the Spindle (22) and the Crown (32-46). Keep it stable, atmos/ocean.ts follows it */ az: 27.5, el: 19, color: tone(MOON, 1), power: 0.32, size: 0.014 },
  dome: 1,
  sky: { zenith: hex('#0B1622', 0.006), horizon: hex('#22384a', 0.016), halo: 0.10, haloColor: tone([0.60, 0.72, 0.86], 1), cover: 0.55, cloud: hex('#5d7080', 0.016), city: hex('#C8601A', 0.0008), bank: [-104, 14], bankColor: tone([0.58, 0.73, 0.92], 0.20), bankTight: 7 },
  fog: { sigma: 0.0009, fall: 95, ground: 8, layer: 0.0052, top: 88, soft: 72, billow: 145, air: 0.00003, airFall: 1400, tile: [1500, 420], lumpy: 0.8, wind: [4, 0.3, 1.5], steam: 0, steamY: 0, steamFall: 1, puffs: [], g1: 0.78, share: 0.55, g2: -0.12 },
  haze: { glow: [0.19, 0.17, 0.13], glowFall: 105, base: hex('#27424A', 0.0010), sky: hex('#3c5563', 0.0085), skyFrom: 25, skyTo: 240, moon: 1.6, far: [0.74, 1.0, 1.06], farDist: 4200 },
  grade: { contrast: 1.18, white: 11, toe: 1, sat: 1.04, shadowSat: 0.85, shadow: [0.84, 1.0, 1.16], mid: [1.04, 1.0, 0.95], high: [1.0, 0.985, 0.95], bleed: 0.22 },
  map: [-3400, -3050, 4600, 2300], blur: [45, 210], glowGamma: 0.7, 
  adjust: [{ match: '^wall$', gain: 2.6, fog: 2 }, { match: '^wall-bounce', gain: 0.6 } /* flat fill: more of it and the ribs vanish */, { match: '^crown', gain: 2 },
    { match: '^wall$', key: true, gain: 0.5, test: l => (l.radius === 6 || l.radius === 7) && l.pos[1] < 150 }, // ember lamps at the outfalls of the gates, deep in the mist
    { match: '^wall$', key: true, gain: 0.54, cone: [24, 112], at: [412, 544, -2840, 280] }, // floods of HOLD THE SEA: soft lower edge, held under the whale
    // the amber depth of the city: lamps glowing through the mist, strongest right of the title
    { match: '^street$', fog: 2 }, { match: '^street$', fog: 2.2, at: [-720, 25, -1650, 130] }, { match: '^spindle', fog: 1.15 },
    { match: '^spindle', gain: 0.35, at: [-691, 62, -1727, 8] }, // beside the last letter of the title
    { match: '^wall$', gain: 0.25, at: [3482, 82, -1816, 8] }, // cut by the right edge of the frame
    { match: '^whale', gain: 8, fog: 0.4 }],
  pool: { at: pool(0, 2.9, 90), r: 760, h: 210, color: tone(WHALE, 0.108), hold: 0.65 },
  airs: [
    { name: 'quarter', at: [-690, 40, -1640], r: 330, h: 95, color: hex('#FFA04A', 0.1) }, // many small lamps merged in the mist between the title and the foot of the Spindle
    { name: 'gate6', at: [3230, 60, -1900], r: 380, h: 300, hold: 0.6 }, // the spray bank under gate 6 is lit by this glow, not by single lamps
    { name: 'title', at: [-1292, 40, -2353], r: 620, h: 220, dim: 0.48 }, // a darker ground behind the letters
    { name: 'southeast', at: [2380, 40, -1600], r: 560, h: 110, color: hex('#FF9A3C', 0.03) }, // sodium haze low on the right
  ],
  lights: [
    // moonlit gaps in the cloud far in the west, almost in the plane of the Wall: they graze it, so ribs and gates catch and the flat face stays dark.
    // Three separate pools make large light and dark shapes on it. The dark gap between a and b belongs to HOLD THE SEA. None of them reaches the near city (z > -500)
    { name: 'm-rake-a', pos: [-7000, 2200, -1800], aim: [-669, 560, -2965], cone: [3, 9], color: tone([0.62, 0.73, 0.88], 1), power: 6.5e7, radius: 300, range: 4e4, key: true, fog: 0 },
    { name: 'm-rake-b', pos: [-7000, 2200, -1800], aim: [2500, 620, -2490], cone: [2, 5.5], color: tone([0.62, 0.73, 0.88], 1), power: 8.5e7, radius: 300, range: 4e4, key: true, fog: 0 },
    // left edges of Crown and Spindle, and what passes them falls on the far right of the Wall
    { name: 'm-edge', pos: [-7000, 2200, -1800], aim: [3400, 500, -1345], cone: [3.5, 6.5], color: tone([0.64, 0.74, 0.86], 1), power: 6.5e7, radius: 300, range: 4e4, key: true, fog: 0 },
    // the whale's turquoise on the roofs. In the mist it is `pool` above: as lamps in the lumpy mist these three drew ragged patches under the title
    ...([['w-pool-a', 260, 0.8], ['w-pool-b', 0, 1], ['w-pool-c', -260, 0.6]] as const).map(([name, along, k]) => ({ name, pos: [0, 0, 0] as V3, at: pool(along), color: tone(WHALE, 1), power: 95000 * k, radius: 90, range: 1000, key: true, fill: true, fog: 0 })),
  ],
};
export default L;
