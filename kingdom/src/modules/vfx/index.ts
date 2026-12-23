/** Particles, mist, birds, steam, sparks, flicker and glow sprites. Owned by the vfx agent. */
import { Group, Vector3, type InstancedBufferGeometry, type Mesh, type Texture } from 'three';
import type { QualitySettings } from '../../core/quality';
import type { Ctx, KingdomModule, Socket } from '../../core/types';
import { Bits } from './bits';
import { makeBirds } from './birds';
import { makeGlow } from './glow';
import { Ground } from './ground';
import { makeLeaves } from './leaves';
import { makePuffs, type Plume } from './puffs';

/** Veils between island and town: x, y, z, radius, strength. */
const VEILS: [number, number, number, number, number][] = [[62, 148, 214, 19, 1.0], [44, 160, 58, 13, 0.8], [84, 138, 160, 15, 0.9], [8, 152, 228, 20, 1.0], [-38, 124, 40, 17, 1.0], [-40, 104, 206, 14, 0.8]];

const V = (x: number, y: number, z: number): Vector3 => new Vector3(x, y, z);

export class Vfx implements KingdomModule {
  readonly name = 'vfx' as const;
  private atlas!: Texture;
  private readonly group = new Group();
  /** The parts that may be thinned out on lower quality. */
  private readonly loose: Mesh[] = [];

  async load(ctx: Ctx): Promise<void> { this.atlas = await ctx.assets.texture('vfx/atlas.ktx2'); }

  ready(ctx: Ctx): void {
    const of = (kind: string): Socket[] => ctx.sockets.filter((s) => s.kind === kind), ground = new Ground(ctx.scene, ctx.materials.surface);
    this.group.name = 'vfx';
    const puffs = makePuffs(ctx, this.plumes(ctx, of), this.atlas), bits = this.bits(ctx, of, ground).mesh(ctx, this.atlas), leaves = makeLeaves(ctx, ground);
    this.loose.push(puffs, bits, leaves);
    this.group.add(makeGlow(ctx, of('light'), [...of('bubble'), ...of('steam').filter((s) => s.detail === 'column')], this.atlas), puffs, bits, leaves, makeBirds(ctx));
    ctx.scene.add(this.group);
  }

  private plumes(ctx: Ctx, of: (kind: string) => Socket[]): Plume[] {
    const list: Plume[] = [], wind = ctx.U.uWind.value;
    for (const s of of('smoke')) {
      if (s.source.includes('land_')) {      // the chimneys of the town: thin torn plumes, long enough to be seen from the bridges
        const i = list.length, far = 0.75 + 0.5 * ((i * 0.618) % 1);
        list.push({ at: s.position, way: V(wind.x * 27 * far + Math.sin(i * 2.4) * 9, 13, wind.y * 27 * far + Math.cos(i * 2.4) * 9), life: 21 + (i % 5) * 1.5, from: 0.8, to: 11 * far, power: 0.105, albedo: 0.42, count: 22, wind: 12 * far, warm: 0, glow: [0.05, 0.022, 0.01], torn: 1.35 });
        continue;
      }
      const near = s.source.includes('alley'), hood = s.detail === 'hood' || s.detail === 'stove';
      const high = near ? (hood ? 4.5 : 8) : 13;
      list.push({ at: s.position, way: V(wind.x * high * 0.32, high, wind.y * high * 0.32), life: near ? 9 : 16, from: near ? 0.22 : 0.4, to: near ? 1.5 : 3.4, power: near ? 0.36 : 0.26, albedo: 0.34, count: near ? 14 : 15, wind: high * 0.25, warm: hood ? 0.4 : 0.15, burst: near && !hood ? 13 : 0 });
    }
    for (const s of of('steam')) {
      if (s.detail === 'column') list.push({ at: s.position, way: V(0.6, 6.5, 0.4), life: 6.5, from: 0.22, to: 1.9, power: 0.24, albedo: 0.60, count: 19, wind: 1.6, burst: 7.3, warm: 0.2 });
      else if (s.detail === 'vent') list.push({ at: s.position, way: V(0.7, 4.6, 0.9), life: 7, from: 0.35, to: 2.1, power: 0.20, albedo: 0.60, count: 19, burst: 9.1, warm: 0.2, glow: [0.03, 0.17, 0.06] });
      else list.push({ at: s.position, way: s.forward.clone().multiplyScalar(1.5).add(V(0, 1.7, 0)), life: 4.2, from: 0.05, to: 0.95, power: 0.36, albedo: 0.62, count: 15, burst: s.detail === 'valve' ? 5.3 : 6.7 });
    }
    for (const s of of('mist')) if (s.detail === 'fountain') list.push({ at: s.position, way: V(0.5, 0.5, 0.3), life: 6, from: 0.8, to: 1.9, power: 0.10, albedo: 0.7, count: 6 });
    const pool = ctx.layout.undercity.pool;     // where the great fall lands as drizzle
    for (let i = 0; i < 9; i++) { const a = i * 2.4, q = 2 + (i % 3) * 3.5; list.push({ at: V(pool.pos[0] + Math.cos(a) * q, 1, pool.pos[2] + Math.sin(a) * q), way: V(Math.cos(a) * 9 + 3, 3.5, Math.sin(a) * 9 + 2), life: 17 + (i % 4) * 2, from: 4.5, to: 11, power: 0.075, albedo: 0.8, count: 7, warm: 0.2, glow: [0.05, 0.07, 0.07] }); }
    // veils that drift between the island and the town
    for (const [x, y, z, r, k] of VEILS) list.push({ at: V(x - wind.x * 14, y, z - wind.y * 14), way: V(wind.x * 28, 2, wind.y * 28), life: 46, from: r * 0.7, to: r, power: 0.17 * k, albedo: 0.9, count: 5, torn: 1.9, warm: 0.3, glow: [0.085, 0.10, 0.125] });
    // what the wind takes from the rock below the gate fall
    const f = ctx.layout.waterfalls.find((w) => w.id === 'gateFall')!.top;
    for (const [dx, dy, dz, k] of [[0, -9, 5, 1], [2.5, -15, 4, 1.1], [-2, -20, 5, 0.9], [4, -26, 4, 1.2], [1, -33, 5, 1]]) list.push({ at: V(f[0] + dx, f[1] + dy, f[2] + dz), way: V(wind.x * 15 * k, 2.5 * k, wind.y * 9), life: 13 * k, from: 1.4, to: 5.6 * k, power: 0.085, albedo: 0.95, count: 15, wind: 3, warm: 0.5, torn: 1.2 });
    for (let i = 0; i < 4; i++) { const a = i * 1.7; list.push({ at: V(pool.pos[0] + Math.cos(a) * 4, 0.4, pool.pos[2] + Math.sin(a) * 4), way: V(Math.cos(a) * 5, 3.5, Math.sin(a) * 5), life: 14, from: 1.6, to: 4.4, power: 0.16, albedo: 0.55, count: 5 }); }
    // the gutter of the alley breathes: a low haze that takes the colour of the lamps and sets the houses apart
    const line = ctx.layout.undercity.alley.points;
    for (let i = 0; i < 4; i++) { const k = 1 + (i >> 1), f = (i % 2) * 0.5 + 0.2, [x0, z0] = line[k], [x1, z1] = line[k + 1]; list.push({ at: V(x0 + (x1 - x0) * f, 0.35, z0 + (z1 - z0) * f), way: V(i % 2 ? 1.1 : -1.1, 0.7, -1.6), life: 13 + i, from: 0.7, to: 2.1, power: 0.10, albedo: 0.5, count: 5 }); }
    return list;
  }

  private bits(ctx: Ctx, of: (kind: string) => Socket[], ground: Ground): Bits {
    const b = new Bits(), L = ctx.layout;
    of('drip').forEach((s, i) => {
      if (s.detail === 'fountain') return;      // see fountain()
      if (s.detail === 'spout') { b.curtain(s.position, s.forward.clone().setY(0).normalize(), Number(s.extras.fall ?? 1), 0.07, 0.05, 0.22, 4); return; }
      if (s.source.includes('alley_life_s')) { b.ripple(V(s.position.x, s.position.y, s.position.z), Math.max(ground.below(s.position, 2) ?? 0.12, 0.05), 3.9, 19.55, 0.42, true, 0.022); return; }
      const h = ground.below(V(s.position.x, s.position.y - 0.06, s.position.z), s.position.y > 150 ? 6 : 22);
      b.drip(s.position, h ?? 16, 2.4 + (i * 1.37) % 3.4, h !== null);
      if (h !== null && s.source.includes('alley')) b.drip(V(s.position.x + 0.09, s.position.y, s.position.z - 0.06), ground.below(V(s.position.x + 0.09, s.position.y - 0.06, s.position.z - 0.06), 22) ?? h, 3.7 + (i * 0.83) % 2.3);
    });
    for (const s of of('mist')) if (s.detail === 'fountain') this.fountain(b, V(s.position.x, L.levels.upper, s.position.z));
    for (const s of of('light')) if (s.source.includes('alley_face') && s.detail === 'amber') b.moths(s.position, 9, 0.42);
    for (const s of of('light')) if (s.source.includes('alley_stall') && s.detail === 'amber') b.moths(s.position, 3, 0.34);
    for (const s of of('bubble')) {
      if (s.detail !== 'vat') continue;
      const x = V(s.forward.z, 0, -s.forward.x), at = (dx: number, dy: number, dz: number): Vector3 => s.position.clone().addScaledVector(x, dx).addScaledVector(s.forward, dy).setY(s.position.y + dz);
      b.bubbles(at(-0.82, 0, -1.1), 1.5, 0.30, 8); b.bubbles(at(0, 0, -1.2), 2.0, 0.37, 11); b.bubbles(at(0.78, 0, -1.05), 1.3, 0.27, 7);
    }
    for (const s of of('steam')) if (s.detail === 'column') { const x = V(-s.forward.z, 0, s.forward.x); b.bubbles(V(s.position.x, 5.0, s.position.z), 4.4, 0.41, 20); b.bubbles(s.position.clone().addScaledVector(x, -0.88).setY(5.0), 2.4, 0.25, 9); }
    // the great fall rains on the whole quarter: now and then a drop finds a puddle
    b.ripple(V(33.3, 7.02, 180.4), 7, 5.3, 19.45, 0.34, false); b.ripple(V(33.6, 7.02, 177.1), 7, 4.1, 17.9, 0.30, false); b.ripple(V(35.7, 7.02, 181.75), 7, 6.7, 19.7, 0.26, false);
    for (const s of of('spark')) b.sparks(s.position, s.forward, s.detail === 'box' ? 6.3 : 4.1, s.detail === 'box' ? 16 : 22, s.detail === 'box' ? 19.72 : 21.1);

    b.loose();
    const gold: [number, number, number] = [1.0, 0.86, 0.55], g = L.heroCastle.gate.pos, tree = L.tree.pos;
    b.motes(V(28.5, 5, 139), V(5, 5, 6), 90, [1.1, 0.9, 0.6]);
    b.motes(V(-7, 50, 91), V(13, 18, 14), 210, [1.7, 1.35, 0.85], 0.10);      // the sunbeam at the Bearer's fingertips
    b.motes(V(33.6, 2.6, 168), V(2.2, 2.6, 20), 70, [0.9, 0.9, 0.8]);
    b.motes(V(g[0], 304, g[2] + 2), V(4, 4, 9), 60, gold); b.motes(V(g[0], 304, 45), V(12, 4, 13), 60, gold);
    b.motes(V(-18, 303, 100), V(5, 3.5, 24), 90, gold); b.motes(V(tree[0], tree[1] + 6, tree[2]), V(9, 6, 7), 60, gold);
    const ferns = of('plant').filter((s) => s.detail === 'fern' && s.source.includes('alley') && Math.abs(s.position.z - 178) > 7);   // beside the stall a firefly looks like a stray lamp
    ferns.forEach((s, i) => b.fireflies(V(s.position.x, s.position.y + 0.35, s.position.z).addScaledVector(s.forward, 0.3), 1 + (i % 2)));
    return b;
  }

  /** Three scalloped bowls, one above the other (sizes: fountain() in blender/castles/court_ground.py). Water leaves through the dips between the scallops, never through all of them. */
  private fountain(b: Bits, foot: Vector3): void {
    // radius of the lip, its height, number of scallops, which dips run and how wide (half, metres), how far it is thrown, level of the water below, radius of the rings
    const bowls: [number, number, number, [number, number][], number, number, number][] = [
      [2.12, 2.42, 14, [[0, 0.17], [1, 0.05], [3, 0.27], [4, 0.09], [6, 0.13], [7, 0.24], [9, 0.06], [10, 0.20], [12, 0.10], [13, 0.30]], 0.15, 0.945, 0.50],
      [1.30, 3.72, 12, [[0, 0.07], [2, 0.16], [3, 0.05], [5, 0.12], [7, 0.18], [9, 0.06], [10, 0.13]], 0.12, 2.40, 0.26],
      [0.73, 4.68, 10, [[1, 0.09], [3, 0.05], [5, 0.11], [6, 0.04], [8, 0.08]], 0.09, 3.70, 0.17]];
    for (const [R, top, n, runs, thrown, level, reach] of bowls) for (const [k, half] of runs) {
      const a = (k / n) * Math.PI * 2, out = V(Math.cos(a), 0, -Math.sin(a));
      b.curtain(V(foot.x + out.x * R, foot.y + top + 0.02, foot.z + out.z * R), out, top + 0.02 - level, half, thrown, reach, R > 2 ? 5 : R > 1 ? 2 : 0);
    }
  }

  setQuality(_ctx: Ctx, q: QualitySettings): void {
    for (const m of this.loose) {
      const { count, keep } = m.userData as { count: number; keep: number };
      (m.geometry as InstancedBufferGeometry).instanceCount = keep + Math.ceil((count - keep) * Math.max(q.foliageDensity, 0.5));
    }
  }
}
