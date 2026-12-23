/** Model viewer: ?view=castles/tower.glb,castles/wall.glb&world=upper shows GLBs alone in the real light and shader. Owned by the lead. */
import { Box3, CircleGeometry, CylinderGeometry, Group, Mesh, SphereGeometry, Vector3, type BufferGeometry } from 'three';
import { bakedLight } from '../../core/lights';
import { setLayer } from '../../core/assets';
import { SURFACE_LAYERS } from '../../core/materials';
import type { Ctx, KingdomModule } from '../../core/types';

export class Viewer implements KingdomModule {
  readonly name = 'viewer' as const;
  private readonly params = new URLSearchParams(location.search);
  private readonly paths = (this.params.get('view') ?? '').split(',').filter(Boolean);
  private readonly lower = this.params.get('world') === 'lower';

  async load(ctx: Ctx): Promise<void> { await Promise.all(this.paths.map((p) => ctx.assets.model(p))); }

  async init(ctx: Ctx): Promise<void> {
    const stage = new Group(), origin = this.lower ? new Vector3(0, 0, 156) : new Vector3(0, 300, 0), box = new Box3();
    let x = 0;
    for (const path of this.paths) {
      const m = await ctx.assets.model(path), b = new Box3().setFromObject(m.root);
      if (this.params.has('row') && this.paths.length > 1) { m.root.position.x = x - b.min.x; x += b.max.x - b.min.x + 1.5; }
      stage.add(m.root); m.root.position.add(origin); m.root.updateMatrixWorld(true);
      box.union(new Box3().setFromObject(m.root));
      const shift = m.root.position.clone();
      for (const s of m.sockets) {
        const w = { ...s, position: s.position.clone().add(shift) };
        ctx.sockets.push(w); const l = bakedLight(w); if (l) ctx.lights.add(l);
      }
    }
    if (!this.params.has('noground')) {
      const add = (g: BufferGeometry, layer: number, y: number, dx = 0) => {
        setLayer(g, layer); const mesh = new Mesh(g, ctx.materials.surface);
        mesh.position.set(origin.x + dx, origin.y + y, origin.z + (dx ? box.max.z - origin.z + 1 : 0)); stage.add(mesh); return mesh;
      };
      const disc = new CircleGeometry(90, 48); disc.rotateX(-Math.PI / 2);
      const uv = disc.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 180, uv.getY(i) * 180);
      add(disc, this.lower ? SURFACE_LAYERS.cobble_wet : SURFACE_LAYERS.paving_ivory, -0.02);
      const side = Math.min(box.max.x - origin.x, 6) + 0.8;
      add(new CylinderGeometry(0.2, 0.26, 1.42, 10), SURFACE_LAYERS.cloth_royal, 0.71, side); add(new SphereGeometry(0.16, 12, 8), SURFACE_LAYERS.stone_trim, 1.58, side);
    }
    ctx.scene.add(stage); ctx.shadows.add(stage);
    const c = box.getCenter(new Vector3()), s = box.getSize(new Vector3());
    (ctx as Ctx & { viewBounds?: unknown }).viewBounds = { center: c.toArray(), size: s.toArray(), origin: origin.toArray() };
  }
}
