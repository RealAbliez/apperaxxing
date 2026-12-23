/** Islands, rocks, roots, chains and falling water. Owned by the islands agent. */
import type { Mesh, Object3D } from 'three';
import type { Ctx, KingdomModule } from '../../core/types';
import { HANGING, Hanging } from './hanging';
import { Water } from './water';

/** GLBs authored in place, relative to the hero anchor (0, 300, 0). */
const HERO = ['islands/hero.glb', 'islands/hero_south.glb'];

export class Islands implements KingdomModule {
  readonly name = 'islands' as const;
  private readonly hanging = new Hanging();
  private readonly water = new Water();
  private small: string[] = [];

  async load(ctx: Ctx): Promise<void> {
    this.small = ctx.layout.islands.filter((i) => i.id !== 'hero').map((i) => i.id);
    this.water.load(ctx);
    await Promise.all([...HERO, ...HANGING, ...this.small.map((i) => `islands/${i}.glb`)].map((m) => ctx.assets.model(m)));
  }

  async init(ctx: Ctx): Promise<void> {
    for (const m of HERO) this.grass(ctx, (await ctx.place(m, 'hero')).root);
    for (const d of ctx.layout.islands) if (d.id !== 'hero') this.grass(ctx, (await ctx.place(`islands/${d.id}.glb`, d.pos)).root);
    await this.hanging.init(ctx);
    this.water.init(ctx);
  }

  /** Blades along the edges sway: same painting, drawn with the cloth program (weight in Paint.A). */
  private grass(ctx: Ctx, root: Object3D): void {
    root.traverse((o) => { if (o.name.includes('_Grass')) o.traverse((c) => { if ((c as Mesh).isMesh) (c as Mesh).material = ctx.materials.cloth; }); });
  }

  update(_ctx: Ctx, _dt: number, t: number): void { this.hanging.update(t); }
}
