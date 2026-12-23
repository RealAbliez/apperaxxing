/** Islands, rocks and waterfalls. Owned by the islands agent. */
import type { Ctx, KingdomModule } from '../../core/types';

const MODELS: string[] = [];

export class Islands implements KingdomModule {
  readonly name = 'islands' as const;
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'hero'); }
}
