/** CITY FABRIC, the placement: every lot of layout/plan.ts gets a building, the streets between them get a bed of light, the ground gets a surface. */
import { GeoBuilder } from '../core/kit';
import { MAT, SPINDLE, WALL } from '../core/canon';
import { clamp, fbm2, hash2, lerp, noise1, noise2, smoothstep } from '../core/rng';
import type { CityContext, ShotId, V3 } from '../core/types';
import { watchRoof } from './watchroof';
import { AVENUES, HULLS, WATCH_ROOF, fabric, groundY, type Lot, type StyleKey } from '../layout/plan';
import { Chunks, EMBER, LS, Rng, SODIUM, TUNG, beam, glowQuad, lamp, mulT, need, soft, type T3 } from './util';
import { ropes, ropewalk, type Rope } from './ropewalk';
import { House, type Kind, type Spec } from './grammar';

const KINDS: Record<StyleKey, [Kind, number][]> = {
  tenement: [['galleries', 3], ['stepped', 3], ['courtyard', 2.4], ['rebuilt', 2], ['infill', 1.4], ['frame', 0.8], ['shifted', 1]],
  slab: [['galleries', 2.6], ['ribbon', 2], ['twin', 2], ['ribs', 1.4], ['stepped', 1]],
  tower: [['ribs', 2.6], ['twin', 2], ['wedge', 1.5], ['shifted', 2], ['stepped', 1.6], ['ribbon', 1.2], ['silos', 0.6]],
  stack: [['modules', 3], ['shifted', 3], ['rebuilt', 1], ['frame', 1]],
  office: [['ribbon', 3], ['customs', 1.2], ['wedge', 1.6], ['ribs', 2], ['twin', 1]],
  plant: [['tanktop', 3], ['silos', 2.4], ['works', 2.4]],
  shed: [['sawtooth', 3], ['vaults', 3], ['works', 0.6]],
  shophouse: [['infill', 3], ['gables', 3], ['stepped', 1], ['rebuilt', 0.7]],
  crushed: [['crushed', 1]], dark: [['blind', 1]],
};
function kindOf(l: Lot, r: Rng): Kind {
  let k = r.weighted(KINDS[l.style]); const s = Math.min(l.w, l.d), L = Math.max(l.w, l.d);
  if (k === 'courtyard' && (s < 30 || l.h > 90)) k = 'galleries'; if (k === 'customs' && (s < 26 || l.h > 110 || l.h < 30)) k = 'ribbon'; if (k === 'twin' && (L < 26 || l.h < 38)) k = 'stepped'; if (k === 'gables' && l.h > 40) k = 'infill'; if (k === 'infill' && l.h > 95) k = 'shifted'; if (k === 'modules' && l.h > 130) k = 'shifted'; if (k === 'silos' && s < 14) k = 'tanktop'; if (k === 'frame' && l.h > 140) k = 'ribs'; if (k === 'wedge' && l.h < 24) k = 'infill'; if ((k === 'sawtooth' || k === 'vaults') && l.h > 45) k = 'tanktop'; if (k === 'galleries' && l.h < 16) k = 'gables'; return k;
}

/** main streets seen from the air: boulevards that aim at the Spindle, and ring streets that follow the Wall */
/** how busy a place is at street level, 0 dark .. 1 market */
export const bustle = (x: number, z: number) => clamp(1.15 * Math.exp(-((Math.hypot(x / 420, (z + 180) / 460)) ** 2)) + 0.75 * Math.exp(-((Math.hypot(x - 640, z + 1250) / 640) ** 2)) + 0.62 * Math.exp(-((Math.hypot(x + 520, z + 1700) / 520) ** 2)) + 0.75 * smoothstep(0.52, 0.74, fbm2(x / 380 + 5, z / 380, 3, 41)) + 0.1);

export async function buildFabric(ctx: CityContext) {
  const lots = fabric(), C = new Chunks('fabric', 520); let n = 0, skipped = 0; const occ = new Map<number, Lot[]>(), G = 90, key = (x: number, z: number) => (Math.floor(x / G) + 400) * 1000 + Math.floor(z / G) + 400; for (const l of lots) { const k = key(l.x, l.z); if (!occ.has(k)) occ.set(k, []); occ.get(k)!.push(l); }
  const inside = (x: number, z: number, m: number) => { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const l of occ.get(key(x + i * G, z + j * G)) ?? []) { const c = Math.cos(l.yaw), s = Math.sin(l.yaw), a = x - l.x, b = z - l.z; if (Math.abs(a * c + b * s) < l.w / 2 + m && Math.abs(a * s - b * c) < l.d / 2 + m) return l; } return null; };
  const sets = new Map<string, ShotId[]>(), glints: { p: V3; w: number; r: number; c: 'sodium' | 'tungsten' | 'ember'; s: ShotId[] }[] = [];
  const rope: Rope[] = [], put = (l: Lot, shots: ShotId[], lod: 0 | 1 | 2) => {
    const r = new Rng(l.seed * 17 + 3), kind = l.pier !== undefined ? 'cradle' : l.name === 'Blind Tower' ? 'blind' : l.name === 'Watch House' ? 'watch' : kindOf(l, r), tag = shots.join('') + (lod ? 'n' : ''); sets.set(tag, shots); const b = C.at(l.x, l.z, '#' + tag);
    // clumps of light: whole neighbourhoods asleep, others awake
    const k = noise2(l.x / 130 + 3, l.z / 130, 61), lit = l.name ? l.lit : clamp(l.lit * (0.2 + 2.6 * smoothstep(0.34, 0.7, k)) * (0.6 + 0.8 * r.next()), 0.006, 0.8), watch = kind === 'watch', s: Spec = { w: l.w, d: l.d, h: watch ? WATCH_ROOF.y - l.y0 : l.h, lit, seed: l.seed, lod: watch ? 1 : lod, kind, ppm: l.ppm, dens: lod ? 1 : clamp((l.ppm - 0.2) / 0.36, 0.3, 1) }; const H = new House(b, s), rw = l.name?.startsWith('Ropewalk') ? l.name.charCodeAt(9) - 65 : -1, wob = l.name ? 0 : 1;
    b.at([l.x, l.y0, l.z], () => { if (rw >= 0) { const g: typeof H.glints = []; rope.push(...ropewalk(b, l.w, l.d, l.h, rw, g)); for (const q of g) glints.push({ ...q, s: shots }); return; } H.build(); if (watch && shots.includes(4)) b.at([0, WATCH_ROOF.y - l.y0, 0], () => watchRoof(ctx, b, l.w, l.d, [4])); for (const g of H.glints) { const p = b.toWorld(g.p); glints.push({ ...g, p, s: shots }); } }, -l.yaw + wob * r.gauss(0, 0.006), wob * r.gauss(0, 0.0028), wob * r.gauss(0, 0.0028)); n++;
  };
  for (const l of lots) {
    const near = need(ctx, l.shots.filter(s => s !== 5)), far = need(ctx, l.shots.filter(s => s === 5)); if (!near.length && !far.length) { skipped++; continue; }
    const lod = l.tier === 'near' ? 2 : l.tier === 'mid' && (l.ppm > 3.4 || l.shots.includes(4)) ? 1 : 0; if (lod === 0 || !far.length || !near.length) put(l, [...near, ...far], near.length ? lod : 0); else { put(l, near, lod); put(l, far, 0); } if (n % 40 === 0) await ctx.yield('streets and roofs');
  }
  // the pump flats: beyond the planned lots, out to the foot of the Wall in the east. Low sheds, tank farms, lamps
  if (ctx.shots.includes(5)) { const r = new Rng('pumpflats'); for (let rad = WALL.radius - 230; rad > WALL.radius - 2300; rad -= r.range(95, 130)) for (let u = 0; u < 5200; u += r.range(70, 150)) { const a = u / rad, x = WALL.cx + rad * Math.sin(a) + r.range(-9, 9), z = WALL.cz - rad * Math.cos(a) + r.range(-9, 9); if (Math.hypot(x, z) < 3340 || z > -300 || x > 4500 || r.chance(0.2)) continue; const w = r.range(34, 84), d = r.range(26, 62), h = r.chance(0.12) ? r.range(30, 62) : r.range(7, 20); put({ id: -1, x, z, w, d, yaw: a + r.gauss(0, 0.03), y0: groundY(x, z) - 2, h, storeys: 3, district: 'flats', style: r.pick(['shed', 'shed', 'plant', 'tenement'] as const), tier: 'far', ppm: 0.22, lit: r.range(0.05, 0.25), seed: 90000 + n, shots: [5] }, [5], 0); } }
  if (rope.length) { sets.set('5', [5]); ropes((x, z) => C.at(x, z, '#5'), rope); }
  if (ctx.shots.includes(5)) streets(ctx, C, sets, inside, glints);
  let tris = 0; const by = new Map<string, number>(); for (const [k, b] of C.map) { const s = sets.get(k.split('#')[1])!; tris += b.triangles; by.set(s.join(''), (by.get(s.join('')) ?? 0) + b.triangles); ctx.add(b.build(ctx.materials, 'fabric:' + k), { shots: s }); await ctx.yield('streets and roofs'); }
  for (const g of glints) ctx.lights.add({ pos: g.p, color: LS[g.c], power: g.w, radius: soft(g.w, g.r), shots: g.s, name: 'street' });
  console.log(`[build] fabric ${n} houses, ${Math.round(tris / 1000)}k tris (${[...by].map(([k, v]) => k + ':' + Math.round(v / 1000) + 'k').join(' ')}), ${C.map.size} chunks, ${glints.length} street lights`);
}

function streets(ctx: CityContext, C: Chunks, sets: Map<string, ShotId[]>, inside: (x: number, z: number, m: number) => Lot | null, glints: { p: V3; w: number; r: number; c: 'sodium' | 'tungsten' | 'ember'; s: ShotId[] }[]) {
  const S: ShotId[] = [5]; sets.set('5', S); const r = new Rng('streets'), hull = (x: number, z: number) => HULLS.some(h => Math.hypot(h.x - x, h.z - z) < 60), okGround = (x: number, z: number) => groundY(x, z) > 2.2 && !(Math.abs(x) < 24 && z > -345) && !hull(x, z);
  // ground: asphalt and standing water, only where shot 5 can see it
  const seen = (x: number, z: number) => (x + 2000) * 0.539 - (z - 2000) * 0.842 > 2150 && Math.hypot(x - WALL.cx, z - WALL.cz) < WALL.radius - 40 && z < 900 && x < 4700, st = 64;
  for (let i = -46; i < 74; i++) for (let j = -50; j < 8; j++) { const x = i * st, z = j * st, mx = x + st / 2, mz = z + st / 2; if (!seen(mx, mz)) continue; const b = C.at(x, z, '#5');
    if (!okGround(mx, mz)) { if (groundY(mx, mz) <= 2.2 && !(Math.abs(mx) < 420 && mz > 0)) b.with({ mat: MAT.asphalt, tint: [0.2, 0.2, 0.19], grime: 1 }, () => b.quad([x, -0.7, z + st], [x + st, -0.7, z + st], [x + st, -0.7, z], [x, -0.7, z])); continue; } // drowned lots: black mud, under whatever water stands there
    b.set({ mat: MAT.asphalt, tint: mulT([0.5, 0.5, 0.49], 0.7 + 0.5 * hash2(i, j)), grime: 0.7 }); const y = (a: number, c: number) => groundY(a, c) - 0.1; b.quad([x, y(x, z + st), z + st], [x + st, y(x + st, z + st), z + st], [x + st, y(x + st, z), z], [x, y(x, z), z]); }
  /** a lit road: warm in the middle, falling off to the kerbs, uneven along its length */
  const road = (P: [number, number][], w: number, busy: number, seed: number) => {
    for (let i = 0; i + 1 < P.length; i++) { const [x0, z0] = P[i], [x1, z1] = P[i + 1], mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; if (!seen(mx, mz) || !okGround(mx, mz) || inside(mx, mz, 1)) continue; const l = Math.hypot(x1 - x0, z1 - z0) || 1, nx = -(z1 - z0) / l * w / 2, nz = (x1 - x0) / l * w / 2, b = C.at(mx, mz, '#5'), k = (x: number, z: number) => clamp((0.16 + bustle(x, z)) * busy) * (0.35 + 1.1 * noise1((x + z) / 31, seed)), A = mulT(SODIUM, clamp(k(x0, z0))), B = mulT(SODIUM, clamp(k(x1, z1))), Z0 = mulT(EMBER, 0.12 * k(x0, z0)), Z1 = mulT(EMBER, 0.12 * k(x1, z1)), g = (x: number, z: number) => groundY(x, z) + 0.25;
      b.set({ mat: MAT.asphalt }); glowQuad(b, [x0 - nx, g(x0, z0), z0 - nz], [x0, g(x0, z0), z0], [x1, g(x1, z1), z1], [x1 - nx, g(x1, z1), z1 - nz], 0.75, [Z0, A, B, Z1]); glowQuad(b, [x0, g(x0, z0), z0], [x0 + nx, g(x0, z0), z0 + nz], [x1 + nx, g(x1, z1), z1 + nz], [x1, g(x1, z1), z1], 0.75, [A, Z0, Z1, B]);
      const q = k(mx, mz); for (const e of [-1, 1]) if (r.next() < 0.45 + 0.5 * busy) { const u = r.range(0.2, 0.8), x = lerp(x0, x1, u) + nx * 0.86 * e, z = lerp(z0, z1, u) + nz * 0.86 * e; lamp(b, [x, g(x, z) + r.range(5, 7), z], 0.95, r.chance(0.78) ? SODIUM : TUNG, 15 + 10 * q, r.chance(0.04) ? r.next() : 0); }
      if (r.next() < q * 0.5) { const n = r.int(1, 4); for (let v = 0; v < n; v++) { const u = r.next(), o = r.range(-0.4, 0.4), x = lerp(x0, x1, u) + nx * o * 2, z = lerp(z0, z1, u) + nz * o * 2; lamp(b, [x, g(x, z) + 1, z], 0.7, r.chance(0.7) ? TUNG : [1, 0.16, 0.1], 9); } } // cars, carts, stalls
    }
  };
  /** the planned avenues, resampled to one step per lamp pair, bent a little so no row is ruled with a straightedge */
  const AV = AVENUES.map((a, i) => { const P: [number, number][] = []; for (let k = 0; k + 1 < a.pts.length; k++) { const [x0, z0] = a.pts[k], [x1, z1] = a.pts[k + 1], n = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / a.lamp)); for (let q = 0; q < n; q++) P.push([lerp(x0, x1, q / n), lerp(z0, z1, q / n)]); } P.push(a.pts[a.pts.length - 1]); return { ...a, P, i }; });
  for (const a of AV) road(a.P, a.half * 1.7, a.glow, 100 + a.i);
  // the light that leaks up out of the streets into the mist: big soft pools, strongest where the city is awake
  const pool = (x: number, z: number, k: number) => { if (!seen(x, z) || !okGround(x, z)) return; const y = groundY(x, z) + r.range(9, 20); glints.push({ p: [x, y, z], w: k, r: 13, c: r.chance(0.72) ? 'sodium' : 'ember', s: S }); };
  for (const a of AV) for (let k = r.int(1, 5); k < a.P.length; k += r.int(4, 8)) { const [x, z] = a.P[k]; if (inside(x, z, 2)) continue; const q = bustle(x, z) * (0.4 + 0.6 * a.glow); if (q > 0.16) pool(x, z, 1100 + 6000 * q); }
  for (let i = 0; i < 90; i++) { const x = r.range(-1500, 2600), z = r.range(-2700, 20), k = bustle(x, z); if (k < 0.42 || inside(x, z, 1)) continue; pool(x, z, 900 + 4200 * k); }
  
}
