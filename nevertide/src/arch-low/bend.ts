/**
 * SHOT 2 ONLY. A straight street has its vanishing point behind the noodle boat, so the lens could never see more than 60 m of it. North of BEND_Z the market
 * street turns 10 degrees east: its axis then runs down the open gap right of the stall and the eye travels 200 m. Pure functions, no three.js.
 * Everything planned on the straight street (plan coordinates) goes through bendPoint / bendYaw. South of BEND_Z nothing changes. Shots 1 and 3 keep the straight canyon.
 */
import { DROP_FRONTAGES, HALF, STREET, dropFace, type Frontage } from '../layout/drop';
import type { V3 } from '../core/types';
export const BEND_Z = -45.2, EYE: [number, number] = [-1.185, -15.26], PHI = Math.atan(0.175);
const C = Math.cos(PHI), S = Math.sin(PHI);
/** plan (straight street) to world, whatever z is */
export const toBent = (x: number, z: number): [number, number] => { const d = EYE[1] - z; return [EYE[0] + x * C + d * S, EYE[1] + x * S - d * C]; };
/** world to plan coordinates of the bent part */
export const fromBent = (X: number, Z: number): [number, number] => { const a = X - EYE[0], c = Z - EYE[1]; return [a * C + c * S, EYE[1] - (a * S - c * C)]; };
/** a point of the plan where it really stands in shot 2 */
export const bendPoint = (p: V3): V3 => { if (p[2] > BEND_Z) return p; const [x, z] = toBent(p[0], p[2]); return [x, p[1], z]; };
/** add to a rotation.y of anything standing at plan z (compass headings, clockwise from north: subtract it) */
export const bendYaw = (z: number) => (z > BEND_Z ? 0 : -PHI);
/** the houses of the bent part: the plan's own, pulled in to a 7-8 m slot, each stepping differently */
const T: Record<number, number> = { 6: 3.5, 7: 4.3, 8: 3.5, 9: 4.2, 20: 3.4, 21: 4.1, 22: 3.3, 23: 4.0, 24: 3.2, 25: 3.9, 26: 3.3, 16: 3.7, 17: 4.4, 18: 3.5, 19: 4.3, 35: 3.6, 36: 4.3, 37: 3.5, 38: 4.2, 39: 3.4, 40: 4.0 };
export const FAR: Frontage[] = DROP_FRONTAGES.filter(f => T[f.id] !== undefined).map(f => { const up = f.bands[1], d = HALF - T[f.id] - up.out; return { ...f, bands: f.bands.map((q, i) => ({ ...q, out: i ? q.out + d : HALF - T[f.id] - 1.2 })) }; });
export function farFace(side: -1 | 1, z: number, y: number): number { const f = FAR.find(q => q.side === side && z <= q.z0 && z > q.z1); if (!f) return z > BEND_Z ? dropFace(side, z, y) : side * 4.6; const b = f.bands.find(q => y >= q.y0 && y < q.y1) ?? f.bands[f.bands.length - 1]; return side * (HALF - b.out); }
/** frame of shot 2 at t = 9: highest visible y at distance d from the lens */
export const topAt = (z: number) => STREET + 2 + (EYE[1] - z) * 0.19;
