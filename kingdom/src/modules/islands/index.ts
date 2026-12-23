/** Islands, rocks and waterfalls. Owned by the islands agent. */
import type { Ctx, KingdomModule } from '../../core/types';

/** GLBs authored in place, relative to the hero anchor (0, 300, 0). */
const MODELS: string[] = ['islands/hero.glb'];

export class Islands implements KingdomModule {
  readonly name = 'islands' as const;
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'hero'); }
}
