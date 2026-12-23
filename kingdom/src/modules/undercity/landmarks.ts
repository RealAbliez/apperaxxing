/** The Bearer, the old nave and the city that fills the basin. */
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the undercity anchor (0, 0, 0). */
const MODELS: string[] = [];

export class Landmarks {
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'lees'); }
  update?(ctx: Ctx, dt: number, t: number): void;
}
