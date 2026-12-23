/** Giant chains, roots and drifting rocks. Shapes come from Blender, places from placement.json (blender/islands/hanging.py). */
import { Euler, Group, InstancedMesh, Matrix4, Quaternion, Vector3, type Mesh, type Object3D } from 'three';
import type { Ctx } from '../../core/types';
import raw from './placement.json';

interface Chain { links: number[][]; foot: number[]; head: number[]; pull: number[] }
/** kind, x, y, z, size, yaw, tilt x, tilt z, phase */
type Drifter = number[];
const PLACE = raw as unknown as { chains: Chain[]; rocks: Drifter[] };
export const HANGING = ['islands/roots.glb', 'islands/rootlets.glb', 'islands/vines.glb', 'islands/chain.glb', 'islands/rocks.glb'];
const UP = new Vector3(0, 1, 0), ONE = new Vector3(1, 1, 1);

/** The meshes below a named node. glTF splits a mesh with several materials into children. */
function meshes(root: Object3D, name: string): Mesh[] {
  const out: Mesh[] = [];
  root.traverse((o) => { if (o.name.startsWith(name)) o.traverse((c) => { if ((c as Mesh).isMesh && !out.includes(c as Mesh)) out.push(c as Mesh); }); });
  if (!out.length) throw new Error(`islands: ${name} not found`);
  return out;
}

interface Drift { mesh: InstancedMesh; index: number; base: Vector3; q: Quaternion; size: number; phase: number; axis: Vector3 }

export class Hanging {
  private readonly group = new Group();
  private readonly drifters: Drift[] = [];
  private readonly touched = new Set<InstancedMesh>();

  async init(ctx: Ctx): Promise<void> {
    this.group.name = 'islands-hanging';
    await ctx.place('islands/roots.glb', 'hero');
    for (const file of ['islands/rootlets.glb', 'islands/vines.glb']) (await ctx.place(file, 'hero', { shadow: false })).root.traverse((o) => { if ((o as Mesh).isMesh) (o as Mesh).material = ctx.materials.cloth; });   // sways, weight in Paint.A
    await this.chains(ctx);
    await this.rocks(ctx);
    ctx.scene.add(this.group);
  }

  private instanced(source: Mesh, matrices: Matrix4[], name: string): InstancedMesh {
    const m = new InstancedMesh(source.geometry, source.material, matrices.length);
    source.updateWorldMatrix(true, false);
    const own = source.matrixWorld;
    matrices.forEach((x, i) => m.setMatrixAt(i, new Matrix4().multiplyMatrices(x, own)));
    m.name = name; m.computeBoundingSphere(); this.group.add(m);
    return m;
  }

  private async chains(ctx: Ctx): Promise<void> {
    const { root } = await ctx.assets.model('islands/chain.glb');
    const feet: Matrix4[] = [], heads: Matrix4[] = [];
    PLACE.chains.forEach((c, k) => {
      const P = c.links.map((p) => new Vector3(...(p as [number, number, number]))), lists: Matrix4[][] = [[], []];
      P.forEach((p, i) => {
        const d = P[Math.min(i + 1, P.length - 1)].clone().sub(P[Math.max(i - 1, 0)]).normalize();
        const wear = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453, r = wear - Math.floor(wear);
        const q = new Quaternion().setFromUnitVectors(UP, d).multiply(new Quaternion().setFromAxisAngle(UP, (i % 2) * Math.PI / 2 + (r - 0.5) * 0.22 + k));
        lists[r < 0.68 ? 0 : 1].push(new Matrix4().compose(p, q, ONE));
      });
      (['ISL_ChainLink_A', 'ISL_ChainLink_B'] as const).forEach((n, v) => meshes(root, n).forEach((m) => ctx.shadows.add(this.instanced(m, lists[v], `${n}_${k}`))));
      const pull = new Vector3(...(c.pull as [number, number, number]));
      feet.push(new Matrix4().compose(new Vector3(...(c.foot as [number, number, number])), new Quaternion().setFromAxisAngle(UP, 0.4 + k * 1.9), ONE));
      heads.push(new Matrix4().compose(new Vector3(...(c.head as [number, number, number])), new Quaternion().setFromUnitVectors(UP, pull.negate()), ONE));
    });
    for (const m of meshes(root, 'ISL_ChainFoot')) ctx.shadows.add(this.instanced(m, feet, 'ISL_ChainFoot'));
    for (const n of ['ISL_ChainHead', 'ISL_ChainCollar']) for (const m of meshes(root, n)) ctx.shadows.add(this.instanced(m, heads, n));
  }

  private async rocks(ctx: Ctx): Promise<void> {
    const { root } = await ctx.assets.model('islands/rocks.glb');
    for (let kind = 0; kind < 7; kind++) {
      const mine = PLACE.rocks.filter((r) => r[0] === kind);
      if (!mine.length) continue;
      const list = mine.map((r) => new Matrix4().compose(new Vector3(r[1], r[2], r[3]), new Quaternion().setFromEuler(new Euler(r[6] * Math.PI / 180, r[5] * Math.PI / 180, r[7] * 0.2)), ONE.clone().multiplyScalar(r[4])));
      for (const m of meshes(root, `ISL_Rock_${'ABCDEFG'[kind]}`)) {
        const mesh = this.instanced(m, list, `ISL_Rock_${kind}`);
        if (m.name.includes('_Grass') || m.parent?.name.includes('_Grass')) mesh.material = ctx.materials.cloth;
        mesh.frustumCulled = false;
        mine.forEach((r, i) => {
          const base = new Vector3(), q = new Quaternion(), s = new Vector3(), a = r[7] * 43.1;
          list[i].decompose(base, q, s);
          this.drifters.push({ mesh, index: i, base, q, size: r[4], phase: r[7] * Math.PI * 2, axis: new Vector3(Math.sin(a), 0, Math.cos(a)) });
        });
      }
    }
  }

  private readonly m = new Matrix4();
  private readonly p = new Vector3();
  private readonly r = new Quaternion();
  private readonly turn = new Quaternion();
  private readonly s = new Vector3();

  /** Slow bob and turn. Small stones move a little more than big ones. */
  update(t: number): void {
    for (const d of this.drifters) {
      const light = 1 / (0.6 + d.size * 0.5), a = t * (0.16 + 0.12 * light) + d.phase;
      this.p.copy(d.base); this.p.y += Math.sin(a) * 0.55 * light + Math.sin(a * 0.43 + 1.7) * 0.35;
      this.p.x += Math.sin(a * 0.31 + d.phase * 3) * 0.4 * light;
      this.r.setFromAxisAngle(d.axis, Math.sin(a * 0.7) * 0.05 * light);
      this.turn.setFromAxisAngle(UP, Math.sin(a * 0.23 + d.phase) * 0.35 * light);
      this.r.multiply(this.turn).multiply(d.q);
      d.mesh.setMatrixAt(d.index, this.m.compose(this.p, this.r, this.s.setScalar(d.size)));
      this.touched.add(d.mesh);
    }
    for (const mesh of this.touched) mesh.instanceMatrix.needsUpdate = true;
  }
}
