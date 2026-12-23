/** Gate corner, south front and skyline of the hero castle. */
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the hero anchor (0, 300, 0). */
const MODELS: string[] = ['corner_tower', 'gatehouse', 'turret', 'wall_east', 'wall_west', 'sky_hall', 'sky_keep', 'sky_east', 'sky_west'].map((n) => `castles/${n}.glb`);

export class Corner {
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'hero'); }
  update?(ctx: Ctx, dt: number, t: number): void;
}
