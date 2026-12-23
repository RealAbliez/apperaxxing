/** Gate corner, south front and skyline of the hero castle. */
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the hero anchor (0, 300, 0). */
const MODELS: string[] = [];

export class Corner {
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'hero'); }
  update?(ctx: Ctx, dt: number, t: number): void;
}
