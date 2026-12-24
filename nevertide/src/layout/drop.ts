/**
 * THE DROP. A canyon on x = 0 from z = 36 (mouth, over Lowtide) to z = -330. Street deck at y = 14. Nominal walls at x = -9.5 and +9.5.
 * side: -1 = west wall, +1 = east wall. `out` = metres a band leans over the street from the nominal wall (negative = set back).
 * Composed for shot 2 (camera about [-1.2, 15.6, -14..-17], looking north) and shot 3 (camera [2.6, 50..124, -26..-32], looking north and up).
 */
import type { ShotId, V3 } from '../core/types';
import { DROP, LEVEL } from '../core/canon';
import { Rng, clamp } from '../core/rng';

const lerp2 = (a: number, b: number, k: number) => a + (b - a) * k;
export const STREET = LEVEL.street, HALF = DROP.halfWidth, F = LEVEL.storey;
export type Character = 'tenement' | 'stack' | 'shophouse' | 'motel' | 'workshop' | 'plant' | 'bathhouse' | 'bridgehouse';
export interface Band { y0: number; y1: number; out: number; /** facade window style, see ARCHITECTURE.md */ style: number }
export interface Frontage { id: number; side: -1 | 1; /** south end */ z0: number; /** north end (z1 < z0) */ z1: number; bands: Band[]; top: number; /** building depth behind the street */ depth: number; character: Character; name?: string; seed: number; shots: ShotId[] }

const spec: [side: -1 | 1, z0: number, z1: number, top: number, groundOut: number, lowOut: number, ch: Character, name?: string][] = [ // the mouth flares and steps down toward the water, so in shot 1 the lit slot opens and the Tether has clear sky above it
  [-1, 36, 23, 44, -4, -3, 'stack'], [-1, 23, 9, 58, -2.4, -1.4, 'tenement'], [-1, 9, -5, 74, -0.4, 1.0, 'shophouse'], [-1, -5, -19, 88, 1.2, 2.2, 'workshop', 'Bilge & Sons Plumbing'], [-1, -19, -33, 102, 1.4, 2.6, 'tenement', 'Umbrella Hospital'],
  [-1, -33, -46, 118, 2.4, 3.4, 'shophouse', 'Second Skin'], [-1, -46, -59, 112, 2.8, 4.4, 'stack', 'Dead Signal Bar'], [-1, -59, -76, 143, 2.6, 6.0, 'motel', 'Low Rent High Water'], [-1, -76, -86, 137, 3.0, 4.6, 'tenement'], [-1, -86, -103, 151, 1.5, 2.4, 'bathhouse', 'Keel Street Baths'],
  [1, 36, 21, 50, -3.4, -2.6, 'tenement'], [1, 21, 6, 65, -1.6, -0.4, 'workshop'], [1, 6, -8, 80, 0.4, 1.2, 'stack'], [1, -8, -22, 96, 1.2, 2.0, 'shophouse', 'Nine Valves Tea'], [1, -22, -36, 100, 2.0, 2.6, 'workshop', 'Saint Voltage'],
  [1, -36, -50, 121, 2.8, 3.6, 'motel', 'Motherboard Motel'], [1, -50, -63, 127, 2.2, 5.2, 'tenement', 'Oxide Barbers'], [1, -63, -80, 141, 3.0, 4.2, 'stack', 'Undertow Records'], [1, -80, -92, 146, 2.4, 3.4, 'plant', 'Pump Union 9'], [1, -92, -107, 153, 1.0, 2.6, 'tenement'],
];
export const DROP_FRONTAGES: Frontage[] = (() => {
  const all = [...spec], g = new Rng('drop-far'); // beyond the Knuckle the walls reach their full 40 storeys
  for (const side of [-1, 1] as const) for (let z = side < 0 ? -103 : -107; z > DROP.zEnd + 4;) { const w = Math.min(g.range(12, 19), z - DROP.zEnd), under = z < -128 && z > -206; all.push([side, z, z - w, z > -132 ? g.range(144, 151) : under ? g.range(156, 168) : g.range(148, 168), g.range(0, 2), g.range(1, 3.5), g.pick(['tenement', 'stack', 'motel', 'plant', 'workshop'] as const)]); z -= w; }
  return all.map(([side, z0, z1, top, ground, low, character, name], id) => {
    const r = new Rng('front' + id), bands: Band[] = [{ y0: STREET, y1: STREET + 4.7, out: ground, style: 5 }], camSide = side > 0 && z0 > -37 && z1 < -20; let y = STREET + 4.7, out = low, k = 0;
    while (y < top - 1) {
      const n = r.int(3, 8), y1 = top - (y + n * F) < 2.5 * F ? top : y + n * F, style = character === 'plant' ? (k % 2 ? 9 : 5) : character === 'motel' ? 6 : r.weighted([[0, 3], [4, 3], [6, 3], [5, 1], [9, 1]] as const);
      bands.push({ y0: y, y1, out: +clamp(out, -4, camSide ? 2.6 : 6.4).toFixed(2), style }); y = y1; k++;
      out = y > top * 0.72 ? r.range(-3.6, 0.4) : y > 60 ? r.range(-1.6, 2.6) : r.range(0.2, 4.2); // lean in below, step back near the rim: the sky opens as the camera climbs
    }
    return { id, side, z0, z1, bands, top, depth: r.range(13, 17), character, name, seed: 2000 + id, shots: (z1 > -8 ? [1] : z0 < -110 ? [1, 3] : [1, 2, 3]) as ShotId[] };
  });
})();
/** x of the wall surface on one side at (z, y). Above a building's roof it returns the back of the lot */
export function dropFace(side: -1 | 1, z: number, y: number): number {
  const f = DROP_FRONTAGES.find(q => q.side === side && z <= q.z0 && z > q.z1); if (!f || y > f.top) return side * (HALF + (f?.depth ?? 0));
  const b = f.bands.find(q => y >= q.y0 && y < q.y1) ?? f.bands[f.bands.length - 1]; return side * (HALF - b.out);
}
/** THE KNUCKLE: a house built across the street. It closes the view in shot 2 (no empty street end) and fills the lower slot in shot 1; people walk under it */
export const KNUCKLE = { z0: -84, z1: -97, y0: STREET + 5.6, y1: 47, name: 'Low Rent High Water', arch: { x0: -4.6, x1: 5.2, height: 5.2 }, clock: [1.4, 33, -83.8] as V3, seed: 2500, shots: [1, 2, 3] as ShotId[] };
/** what closes the canyon at its north end: pump hall and stairs up to the Crown road. Low, so the slot of sky stays open in shots 1 and 3 */
export const DROP_END = { z: DROP.zEnd, top: 78, w: 60, d: 26, seed: 2501 };

/** walkways from wall to wall. ya/yb: heights at the west and east ends (they slope and sag) */
export interface Bridge { id: number; z: number; ya: number; yb: number; skew: number; /** width along z */ w: number; kind: 'plank' | 'steel' | 'covered' | 'pipes' | 'market' | 'cable'; lit: number; seed: number; shots: ShotId[] }
export const DROP_BRIDGES: Bridge[] = ([
  // over shot 2
  [-43, 20.7, 21.1, 1.2, 1.5, 'plank', 0.5], [-49, 26.6, 26.0, -0.8, 2.2, 'steel', 0.6], [-56, 22.3, 22.9, 2.0, 2.6, 'covered', 1], [-65, 29.5, 29.9, -1.5, 3.2, 'market', 1], [-74, 24.6, 24.0, 1, 1.4, 'pipes', 0],
  // the climb of shot 3
  [-46, 38.5, 39, 1.5, 1.8, 'steel', 0.5], [-58, 47, 46.2, -2, 2.8, 'covered', 0.9], [-43, 58.4, 59, 0.8, 1.6, 'steel', 0.6], [-69, 60.5, 61, 2, 3, 'covered', 0.8], [-52, 71, 70.2, -1.4, 2.0, 'plank', 0.4], [-82, 73, 74, 2, 2.4, 'steel', 0.6],
  [-44.5, 83.6, 84.4, 1, 2.4, 'covered', 1], [-64, 88, 87, -2, 1.4, 'pipes', 0], [-96, 83, 84, 2, 3, 'market', 0.9], [-50, 99.5, 98.8, 1, 1.5, 'cable', 0.3], [-76, 104, 105, -1.5, 2.6, 'steel', 0.7], [-112, 116, 115, 2, 3, 'covered', 0.8], [-131, 132, 131, -2, 2.6, 'steel', 0.6], [-152, 118, 120, 2, 3, 'market', 0.8], [-186, 140, 139, -2, 3, 'covered', 0.7], [-224, 128, 130, 2, 2.6, 'steel', 0.6], [-262, 146, 144, 1, 3, 'covered', 0.7],
  // seen from the canal in shot 1
  [31, 22.6, 23, 0.6, 2.6, 'market', 1], [25, 31.4, 30.8, -1, 1.8, 'steel', 0.6], [15, 26.5, 27, 1, 2.0, 'plank', 0.4], [12, 43, 42.2, 1.2, 2.6, 'covered', 0.9], [2, 35.5, 36, -1, 1.6, 'steel', 0.5], [-3, 55, 54, 1, 2.2, 'covered', 0.8], [-12, 66, 67, -1, 1.6, 'cable', 0.3],
] as [number, number, number, number, number, Bridge['kind'], number][]).map(([z, ya, yb, skew, w, kind, lit], id) => ({ id, z, ya, yb, skew, w, kind, lit, seed: 2600 + id, shots: (z > -13 ? [1] : ya < 30 ? [1, 2, 3] : [1, 3]) as ShotId[] }));

/** open lift cages on the walls: y0..y1 travel, period seconds for up and down */
export interface Lift { side: -1 | 1; z: number; y0: number; y1: number; period: number; phase: number; name?: string; shots: ShotId[] }
export const DROP_LIFTS: Lift[] = [
  { side: 1, z: -51.5, y0: STREET, y1: 108, period: 46, phase: 0.30, name: 'Spindle Lifts', shots: [2, 3] }, { side: -1, z: -60, y0: STREET, y1: 118, period: 52, phase: 0.16, shots: [3] },
  { side: 1, z: -79, y0: 46, y1: 128, period: 40, phase: 0.62, shots: [3] }, { side: -1, z: 22, y0: 2, y1: 52, period: 44, phase: 0.1, shots: [1] },
];
/** cage floor height: ease in and out, 12 % of the period waiting at each end */
export function liftY(l: Lift, t: number): number { let k = (t / l.period + l.phase) % 1; k = k < 0.5 ? k * 2 : 2 - k * 2; k = clamp((k - 0.12) / 0.76); return l.y0 + (l.y1 - l.y0) * k * k * (3 - 2 * k); }
export interface Stair { a: V3; b: V3; width: number; shots: ShotId[] }
export const DROP_STAIRS: Stair[] = [
  { a: [-7.2, 1.6, 48], b: [-7.2, STREET, 36.5], width: 3.4, shots: [1] }, { a: [8.2, 1.6, 45], b: [8.2, STREET, 36.5], width: 2.2, shots: [1] }, // mouth: water steps up to the market deck
  { a: [6.0, STREET, -37], b: [6.0, 19.9, -44.4], width: 1.3, shots: [2, 3] }, { a: [-5.4, STREET, -48], b: [-5.4, 21.6, -56], width: 1.4, shots: [2, 3] }, { a: [-6.5, 47, -61], b: [-6.5, 60.5, -73], width: 1.3, shots: [3] }, { a: [6.4, 71, -54], b: [6.4, 84, -46], width: 1.2, shots: [3] },
];

// ---------- the street ----------
export type StallKind = 'noodles' | 'grill' | 'fish' | 'veg' | 'tea' | 'repair' | 'cloth' | 'tools' | 'shrine' | 'cart' | 'kelp';
/** centre x,z; w = along x, d = along z, h = counter roof; open = side it serves to; yaw = extra rotation.y (counter-clockwise seen from above, so + turns a south-facing front toward the east); light = 0..1 */
export interface Stall { id: number; kind: StallKind; name?: string; x: number; z: number; w: number; d: number; h: number; yaw: number; open: 'S' | 'E' | 'W' | 'N'; light: number; awning: number; hero?: boolean; /** kept dark: frames the shot */ dark?: boolean; seed: number; shots: ShotId[] }
export const STALLS: Stall[] = (() => {
  const S: Omit<Stall, 'id' | 'seed' | 'shots'>[] = [
    // foreground frame, unlit, close to the lens
    { kind: 'tools', x: -5.5, z: -18.2, w: 3.4, d: 3.0, h: 2.5, yaw: 0.03, open: 'E', light: 0.06, awning: 1.0, dark: true },
    { kind: 'cloth', x: 5.6, z: -20.6, w: 3.0, d: 3.2, h: 2.6, yaw: -0.04, open: 'W', light: 0.12, awning: 1.3, dark: true },
    { kind: 'cart', x: -6.0, z: -22.6, w: 1.9, d: 2.2, h: 2.2, yaw: 0.12, open: 'E', light: 0.25, awning: 0.5 },
    // the focal point: an island stall, serving toward the camera and the street
    { kind: 'noodles', name: 'Lowtide Noodles', x: -2.35, z: -30.2, w: 3.3, d: 4.0, h: 2.65, yaw: 0.13, open: 'S', light: 1, awning: 1.35, hero: true },
    { kind: 'grill', name: 'Kelp Kitchen', x: 5.3, z: -26.2, w: 2.8, d: 3.4, h: 2.5, yaw: -0.06, open: 'W', light: 0.45, awning: 1.1 },
    { kind: 'fish', name: 'Brine & Daughters', x: 4.9, z: -32.2, w: 2.9, d: 4.0, h: 2.7, yaw: 0.03, open: 'W', light: 0.65, awning: 1.4 },
    { kind: 'shrine', x: 4.6, z: -36.4, w: 0.9, d: 0.8, h: 2.1, yaw: -0.2, open: 'S', light: 0.4, awning: 0.2 },
    { kind: 'veg', x: -4.6, z: -36.2, w: 2.7, d: 3.6, h: 2.5, yaw: -0.05, open: 'E', light: 0.5, awning: 1.2 },
    { kind: 'tea', x: 3.4, z: -41.6, w: 3.0, d: 3.8, h: 2.6, yaw: 0.07, open: 'S', light: 0.8, awning: 1.5 },
    { kind: 'repair', x: -4.3, z: -42.2, w: 2.6, d: 4.2, h: 2.6, yaw: 0.04, open: 'E', light: 0.55, awning: 1.0 },
    { kind: 'kelp', x: -2.0, z: -49.0, w: 3.0, d: 3.6, h: 2.5, yaw: -0.06, open: 'S', light: 0.85, awning: 1.3 }, // these two close the gap: the path bends right, then left
    { kind: 'cloth', x: 3.9, z: -48.6, w: 2.8, d: 4.4, h: 2.7, yaw: 0.02, open: 'W', light: 0.5, awning: 1.4 },
    { kind: 'grill', x: 2.2, z: -57.0, w: 3.2, d: 3.6, h: 2.6, yaw: 0.05, open: 'S', light: 0.9, awning: 1.4 },
  ]; const r = new Rng('stalls');
  for (let z = -56; z > -82; z -= r.range(4.6, 6.2)) S.push({ kind: r.pick(['fish', 'veg', 'cloth', 'tea', 'grill'] as const), x: -4.1 + r.range(-0.6, 0.6), z, w: 2.8, d: r.range(3.2, 4.4), h: r.range(2.4, 2.8), yaw: r.range(-0.07, 0.07), open: 'E', light: r.range(0.3, 0.9), awning: r.range(0.9, 1.5) });
  for (let z = -63.5; z > -82; z -= r.range(4.6, 6.2)) S.push({ kind: r.pick(['repair', 'veg', 'tea', 'fish'] as const), x: 4.6 + r.range(-0.6, 0.6), z, w: 2.8, d: r.range(3.2, 4.4), h: r.range(2.4, 2.8), yaw: r.range(-0.07, 0.07), open: 'W', light: r.range(0.3, 0.9), awning: r.range(0.9, 1.5) });
  for (let z = 30; z > -10; z -= r.range(5, 7.5)) for (const sd of [-1, 1]) S.push({ kind: r.pick(['fish', 'veg', 'tea', 'grill', 'cloth'] as const), x: sd * (6.2 + r.range(-0.5, 0.4)), z: z + r.range(-1, 1), w: 2.6, d: r.range(3, 4.4), h: r.range(2.4, 2.8), yaw: r.range(-0.06, 0.06), open: sd < 0 ? 'E' : 'W', light: r.range(0.4, 1), awning: r.range(0.9, 1.4) });
  return S.map((s, id) => ({ ...s, id, seed: 2700 + id, shots: (s.z > -10 ? [1] : [2, 3]) as ShotId[] }));
})();
/** low spots in the deck where water stands: ellipse radii, yaw, depth in metres. These carry the reflections in shot 2 */
export const PUDDLES: { x: number; z: number; rx: number; rz: number; yaw: number; depth: number }[] = [
  { x: -0.7, z: -19.4, rx: 1.5, rz: 2.3, yaw: 0.15, depth: 0.018 }, { x: 1.7, z: -22.8, rx: 1.0, rz: 2.0, yaw: -0.2, depth: 0.012 }, { x: -1.0, z: -25.2, rx: 1.7, rz: 1.5, yaw: 0.3, depth: 0.02 }, { x: 0.9, z: -29.5, rx: 1.2, rz: 2.8, yaw: 0.05, depth: 0.016 },
  { x: 0.2, z: -35.5, rx: 1.6, rz: 2.4, yaw: -0.1, depth: 0.014 }, { x: 0.8, z: -44, rx: 1.0, rz: 3.0, yaw: 0.1, depth: 0.014 }, { x: 3.0, z: -17.6, rx: 0.8, rz: 1.2, yaw: 0.6, depth: 0.01 }, { x: -2.6, z: -16.2, rx: 0.9, rz: 0.8, yaw: 0, depth: 0.01 }, { x: 0.5, z: -53, rx: 1.4, rz: 3.0, yaw: 0, depth: 0.012 },
];
/** the drain channel down the middle of the deck: water film is thickest along it. x as a function of z */
export const gutterX = (z: number) => 0.35 + 0.5 * Math.sin(z * 0.11) + 0.2 * Math.sin(z * 0.37 + 1);

/** main sign positions. p = centre of the lettering; normal = direction it faces; h = height of the whole lettering block */
export interface KeySign { id: string; text: string; p: V3; normal: 'S' | 'E' | 'W' | 'N'; h: number; vertical?: boolean; tidemark?: boolean; /** extra rotation.y */ yaw?: number; style: 'neon' | 'channel' | 'lightbox' | 'blade' | 'painted' | 'enamel'; color: string; key?: boolean; shots: ShotId[] }
export const SIGNS: KeySign[] = [
  { id: 'coral', text: 'MOTHERBOARD MOTEL', p: [4.9, 18.4, -41.2], normal: 'S', h: 3.7, vertical: true, tidemark: true, style: 'blade', color: 'coral', key: true, shots: [2, 3] }, // the second read of shot 2
  { id: 'noodles', text: 'LOWTIDE NOODLES', p: [-2.08, 16.98, -28.05], normal: 'S', yaw: 0.13, h: 0.34, tidemark: true, style: 'lightbox', color: 'tungsten', key: true, shots: [2] },
  { id: 'voltage', text: 'SAINT VOLTAGE', p: [7.3, 18.9, -24.4], normal: 'W', h: 0.7, style: 'neon', color: 'sodium', shots: [2] },
  { id: 'skin', text: 'SECOND SKIN', p: [-5.7, 19.4, -36.5], normal: 'S', h: 2.6, vertical: true, style: 'blade', color: 'bone', shots: [2] },
  { id: 'signal', text: 'DEAD SIGNAL BAR', p: [-4.7, 23.2, -47], normal: 'S', h: 0.9, style: 'neon', color: 'sodium', shots: [2, 3] },
  { id: 'lifts', text: 'SPINDLE LIFTS', p: [3.6, 26.8, -51.2], normal: 'S', h: 3.2, vertical: true, style: 'enamel', color: 'bone', shots: [2, 3] },
  { id: 'rent', text: 'LOW RENT HIGH WATER', p: [-0.6, 24.4, -83.7], normal: 'S', h: 1.5, tidemark: true, style: 'channel', color: 'sodium', shots: [1, 2, 3] },
  { id: 'records', text: 'UNDERTOW RECORDS', p: [4.9, 30, -63.2], normal: 'S', h: 4.6, vertical: true, style: 'blade', color: 'seaGreen', shots: [2, 3] },
  { id: 'ninth', text: 'NINTH FATHOM', p: [-5.4, 74, -59.2], normal: 'S', h: 6.2, vertical: true, tidemark: true, style: 'neon', color: 'sodium', shots: [3] },
  { id: 'pump', text: 'PUMP UNION 9', p: [5.9, 92, -80.2], normal: 'S', h: 1.6, style: 'channel', color: 'bone', shots: [3] },
  { id: 'umbrella', text: 'UMBRELLA HOSPITAL', p: [-13.6, 31, 36.4], normal: 'S', h: 9, vertical: true, tidemark: true, style: 'blade', color: 'coral', key: true, shots: [1] }, // the one coral accent of shot 1
  { id: 'lantern', text: 'ROPE & LANTERN', p: [15.6, 24.6, 36.4], normal: 'S', h: 1.1, style: 'neon', color: 'sodium', shots: [1] },
];
/** wall lamps up the canyon: bracket lamps over doors, landings and lift stops. p = lamp head, power = radiant intensity for its CityLight */
export interface WallLamp { p: V3; side: -1 | 1; kind: 'sodium' | 'ember' | 'tungsten'; power: number; seed: number; shots: ShotId[] }
export const DROP_LAMPS: WallLamp[] = DROP_FRONTAGES.flatMap(f => { const r = new Rng(f.seed + 9), o: WallLamp[] = []; for (const b of f.bands.slice(1)) for (let k = 0; k < 2; k++) if (r.chance(f.z0 > -110 ? 0.62 : 0.4)) { const y = lerp2(b.y0 + 2, b.y1 - 1, r.next()), z = r.range(f.z1 + 1.5, f.z0 - 1.5); o.push({ p: [f.side * (HALF - b.out - 0.75), y, z], side: f.side, kind: r.weighted([['sodium', 6], ['ember', 2], ['tungsten', 2]] as const), power: r.range(14, 42), seed: f.seed + y, shots: y < 26 ? [1, 2, 3] : [1, 3] }); } return o; });
/** lines across the canyon: washing, cables, bunting. sag in metres */
export interface Line { a: V3; b: V3; sag: number; kind: 'laundry' | 'cable' | 'lamps'; seed: number; shots: ShotId[] }
export const DROP_LINES: Line[] = (() => {
  const r = new Rng('lines'), L: Line[] = []; const add = (z: number, y: number, kind: Line['kind'], shots: ShotId[]) => { const za = z + r.range(-1.5, 1.5), zb = z + r.range(-1.5, 1.5), yb = y + r.range(-0.8, 0.8); L.push({ a: [dropFace(-1, za, y), y, za], b: [dropFace(1, zb, yb), yb, zb], sag: r.range(0.35, 1.1), kind, seed: 2800 + L.length, shots }); };
  for (let z = -23; z > -80; z -= r.range(2.2, 4.4)) add(z, STREET + r.range(4.4, 11), r.weighted([['cable', 6], ['laundry', 2], ['lamps', 2]] as const), [2, 3]);
  for (let y = 40; y < 118; y += r.range(2.4, 5)) add(r.range(-44, -92), y, r.weighted([['cable', 3], ['laundry', 4], ['lamps', 1]] as const), [3]);
  for (let y = 20; y < 62; y += r.range(2.5, 5)) add(r.range(0, 34), y, r.weighted([['cable', 3], ['laundry', 3], ['lamps', 2]] as const), [1]);
  return L;
})();

// ---------- people ----------
/** at t = shot start the walker is at p; walks along heading (rad from north) at speed; 0 = standing/sitting */
export interface Walker { p: V3; heading: number; speed: number; pose: 'walk' | 'stand' | 'sit' | 'lean'; umbrella?: boolean; t0: number; seed: number; shots: ShotId[] }
export const WALKERS: Walker[] = (() => {
  const W: Walker[] = [ // shot 2. The lone umbrella figure is hero.figureAt(t), not in this list
    { p: [-3.45, STREET, -27.75], heading: 0.05, speed: 0, pose: 'sit', t0: 6, seed: 1, shots: [2] }, { p: [-2.55, STREET, -27.8], heading: -0.08, speed: 0, pose: 'sit', t0: 6, seed: 2, shots: [2] },
    { p: [-2.6, STREET, -30.3], heading: Math.PI, speed: 0, pose: 'stand', t0: 6, seed: 3, shots: [2] }, { p: [2.5, STREET, -31.4], heading: 1.3, speed: 0, pose: 'stand', t0: 6, seed: 4, shots: [2] },
    { p: [1.7, STREET, -46.5], heading: Math.PI + 0.06, speed: 0.95, pose: 'walk', umbrella: true, t0: 6, seed: 5, shots: [2] }, { p: [0.4, STREET, -38.0], heading: -0.1, speed: 0.8, pose: 'walk', t0: 6, seed: 6, shots: [2] },
    { p: [0.78, STREET, -18.8], heading: Math.PI - 0.06, speed: 1.0, pose: 'walk', umbrella: false, t0: 6, seed: 7, shots: [2] }, // comes toward us and leaves on the right within the first second, dark and out of focus
  ]; const r = new Rng('walkers');
  for (let i = 0; i < 26; i++) { const north = r.chance(0.5); W.push({ p: [r.range(-1.8, 2.6), STREET, r.range(-40, -80)], heading: north ? r.range(-0.1, 0.1) : Math.PI + r.range(-0.1, 0.1), speed: r.chance(0.2) ? 0 : r.range(0.6, 1.2), pose: 'walk', umbrella: r.chance(0.4), t0: 6, seed: 20 + i, shots: [2] }); }
  for (const b of DROP_BRIDGES) { const n = b.kind === 'pipes' ? 0 : r.int(0, 3); for (let i = 0; i < n; i++) W.push({ p: [r.range(-6, 6), b.ya, b.z], heading: r.sign() * Math.PI / 2, speed: r.chance(0.35) ? 0 : r.range(0.5, 1.1), pose: 'walk', umbrella: r.chance(0.3), t0: b.z > -13 ? 0 : 12, seed: 60 + W.length, shots: b.shots }); }
  return W.map(w => w.speed === 0 && w.pose === 'walk' ? { ...w, pose: 'stand' } : w);
})();
export const walkerAt = (w: Walker, t: number): V3 => [w.p[0] + Math.sin(w.heading) * w.speed * (t - w.t0), w.p[1], w.p[2] - Math.cos(w.heading) * w.speed * (t - w.t0)];
/** where the canyon has no roof over it: [z south, z north, y above which you see sky]. The rest is under the Tether or the Knuckle */
export const DROP_SKY: [number, number, number][] = [[36, 0, 80], [0, -60, 112], [-60, -128, 138], [-206, -330, 166]];
