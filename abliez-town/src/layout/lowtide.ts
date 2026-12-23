/**
 * LOWTIDE: the flooded bottom of the city. Water at y = 0. The main canal runs on x = 0 from the mouth of the Drop (z = 36) south.
 * Shot 1 camera floats at about [-3.2, 1.2, 400] looking north, 9 degrees west of the canal axis: the west bank is the near one.
 */
import type { ShotId, V3 } from '../core/types';
import { CANAL } from '../core/canon';
import { Rng } from '../core/rng';

/** everything along the canal is measured from the shot 1 camera, 82 m south of the first survey */
const Q = 82;
/** a beached ship turned into housing. origin = amidships on the keel line at the waterline; bow points along yaw (rad from north, clockwise) */
export interface Hull { id: number; x: number; z: number; yaw: number; length: number; beam: number; /** deck height above water amidships */ free: number; /** depth of keel below water */ draft: number; /** roll and pitch as it settled, rad */ list: number; trim: number; /** storeys built on deck */ stack: number; kind: 'trawler' | 'coaster' | 'barge' | 'tug' | 'ferry'; lit: number; seed: number; shots: ShotId[] }
export const HULLS: Hull[] = ([
  // west bank, near to far: a tall bow frames the left edge, then the line steps down so the Tether stays clear
  [-24.5, 286, 0.10, 34, 9.0, 6.4, 0.055, -0.02, 2, 'coaster', 0.5], [-22.0, 252, -0.07, 23, 6.6, 3.8, -0.09, 0.015, 1, 'trawler', 0.45], [-27.5, 219, 0.05, 40, 10, 5.2, 0.04, 0.01, 2, 'barge', 0.55], [-21.5, 183, -0.12, 19, 5.8, 3.4, -0.13, 0.03, 1, 'tug', 0.5], [-27, 150, 0.07, 44, 10.5, 6.6, 0.03, -0.012, 3, 'ferry', 0.6], [-23, 109, -0.05, 27, 7.4, 4.4, 0.08, 0.02, 2, 'trawler', 0.5], [-28, 70, 0.10, 38, 10, 6.0, -0.03, 0.01, 3, 'coaster', 0.6],
  // east bank
  [25.0, 276, -0.06, 38, 9.6, 6.0, -0.05, 0.02, 3, 'coaster', 0.55], [22.4, 238, 0.10, 21, 6.2, 3.6, 0.10, -0.02, 1, 'tug', 0.45], [27.5, 204, -0.04, 46, 10.8, 6.8, -0.03, 0.012, 3, 'ferry', 0.6], [22.8, 164, 0.08, 24, 6.8, 4.2, 0.07, 0.02, 2, 'trawler', 0.5], [28, 126, -0.09, 40, 10.4, 5.4, -0.04, -0.01, 3, 'barge', 0.6], [23, 86, 0.05, 22, 6.4, 3.8, 0.11, 0.02, 2, 'tug', 0.5], [27, 56, -0.05, 28, 8, 5.0, -0.03, 0, 3, 'trawler', 0.6],
  // far end, under the mouth of the Drop
  [-23, 32, -0.08, 24, 7.0, 4.2, 0.09, 0.02, 2, 'tug', 0.6], [-28, -4, 0.06, 36, 10, 5.6, -0.04, 0, 3, 'barge', 0.65], [24, 18, 0.07, 30, 8, 5.2, 0.05, 0, 3, 'coaster', 0.6], [28, -16, -0.05, 28, 8.4, 5, 0.03, 0, 3, 'ferry', 0.65],
] as [number, number, number, number, number, number, number, number, number, Hull['kind'], number][]).map(([x, z, yaw, length, beam, free, list, trim, stack, kind, lit], id) => ({ id, x, z: z + Q, yaw: yaw + (id % 3 === 1 ? Math.PI : 0), length, beam, free, draft: 1.4 + beam * 0.16, list, trim, stack, kind, lit, seed: 3000 + id, shots: [1] }));

/** plank walkways on stilts: deck line at y above the water, poles every ~2.6 m, railing on the water side */
export interface Walkway { pts: V3[]; width: number; lamps: number; seed: number; shots: ShotId[] }
export const STILTS: Walkway[] = ([
  { pts: [[-16.6, 2.3, 306], [-16.9, 2.4, 284], [-16.0, 2.2, 262], [-16.8, 2.6, 238], [-17.4, 2.4, 206], [-16.2, 2.5, 176], [-17.0, 2.7, 138], [-16.4, 2.6, 96], [-15.8, 2.7, 30], [-15.4, 2.8, -28], [-7.2, 1.7, -33.5]], width: 1.7, lamps: 14, seed: 1, shots: [1] },
  { pts: [[17.2, 2.4, 300], [16.6, 2.2, 262], [17.0, 2.6, 226], [16.2, 2.4, 188], [17.2, 2.6, 148], [16.4, 2.5, 108], [16.2, 2.7, 40], [15.6, 2.7, -26], [8.2, 1.7, -36.4]], width: 1.7, lamps: 13, seed: 2, shots: [1] },
  { pts: [[-15.8, 4.9, 214], [-8, 5.6, 213], [0, 5.9, 212.4], [8, 5.6, 213], [15.8, 4.9, 214]], width: 1.6, lamps: 3, seed: 3, shots: [1] }, // the hump-backed footbridge: a thin line across the middle distance, lamps along it
  { pts: [[-15.6, 5.4, 121], [0, 6.2, 119], [15.6, 5.3, 122]], width: 2.0, lamps: 3, seed: 4, shots: [1] },
  { pts: [[-16.8, 2.5, 238], [-12.2, 1.6, 236], [-11.6, 1.6, 226]], width: 1.4, lamps: 1, seed: 5, shots: [1] }, { pts: [[16.8, 2.4, 268], [12.4, 1.6, 267], [12.0, 1.6, 255]], width: 1.4, lamps: 1, seed: 6, shots: [1] },
] as Walkway[]).map(w => ({ ...w, pts: w.pts.map(p => [p[0], p[1], p[2] + Q] as V3) }));
/** mooring piles standing in the canal: x, z, top height, lean */
export const PILES: { x: number; z: number; top: number; lean: number; seed: number }[] = (() => { const r = new Rng('piles'), P: { x: number; z: number; top: number; lean: number; seed: number }[] = []; for (let z = 385; z > 46; z -= r.range(9, 19)) for (const s of [-1, 1]) if (r.chance(0.72)) P.push({ x: s * r.range(11.4, 14.6), z: z + r.range(-4, 4), top: r.range(1.1, 2.9), lean: r.range(-0.12, 0.12), seed: P.length }); return P; })();
/** lantern boats at rest. The moving one is hero.boatAt(t) */
export const MOORED: { x: number; z: number; yaw: number; length: number; lit: boolean; lanternY: number; seed: number }[] = [
  [-13.6, 297, 0.1, 5.5, 0], [-13.0, 271, -0.12, 5.5, 1], [-10.4, 231, 0.16, 6.4, 1], [-13.4, 214, 0.05, 5.0, 0], [-12.6, 187, -0.2, 5.5, 1], [-13.2, 160, 0.1, 5.5, 1], [-12.0, 132, -0.06, 6.4, 1], [-13.0, 88, 0.12, 5.5, 1], [-12.5, 52, 0.1, 5.5, 1], [-12.8, 10, -0.1, 6.0, 1], [-10.5, -20, 0.4, 5.5, 1],
  [13.0, 283, -0.08, 5.5, 1], [10.6, 259, 0.14, 6.0, 1], [13.6, 232, 0.02, 5.0, 0], [12.4, 201, -0.16, 5.5, 1], [13.2, 172, 0.1, 5.5, 1], [11.8, 140, 0.05, 6.4, 1], [13.0, 104, -0.1, 5.5, 1], [12.6, 58, 0.1, 5.5, 1], [12.0, 20, 0.05, 6.0, 1], [10.0, -16, -0.3, 5.5, 1],
].map(([x, z, yaw, length, lit], i) => ({ x, z: z + Q, yaw, length, lit: !!lit, lanternY: 1.7 + (i % 4) * 0.22, seed: 3100 + i }));
/** the mouth of the Drop as seen from the water: retaining wall under the market deck, three outfalls, tide marks */
export const MOUTH = { z: 36, y0: -2, y1: 13.2, x0: -26, x1: 26, outfalls: [[-3.2, 7.4, 1.1], [4.6, 5.8, 1.6], [12.4, 8.8, 0.8]] as [x: number, y: number, r: number][], tideMark: 4.2, /** centre of the lit steam that fills the slot in shot 1 */ glow: [0, 30, 8] as V3 };
/** side canals: centreline and half width. The fabric keeps clear of them */
export const SIDE_CANALS: { pts: [number, number][]; half: number }[] = [
  { pts: [[-15, 196], [-74, 186], [-150, 206], [-270, 176], [-420, 196], [-640, 120], [-900, 60], [-1200, -160]], half: 9 },
  { pts: [[15, 146], [90, 150], [180, 128], [330, 150], [560, 96], [860, 130], [1180, 60]], half: 10 },
  { pts: [[-1200, -160], [-1060, -520], [-860, -900], [-900, -1300], [-1160, -1720]], half: 13 }, // the old ship channel, west of the Spindle
  { pts: [[1180, 60], [1300, -420], [1260, -900], [1420, -1400]], half: 13 },
];
export const CANAL_Z: [number, number] = [CANAL.zNorth, CANAL.zSouth];
