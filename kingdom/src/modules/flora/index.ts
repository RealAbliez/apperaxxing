/** Trees, ivy, grass, flowers and wind. Owned by the flora agent. */
import type { Ctx, KingdomModule } from '../../core/types';

export class Flora implements KingdomModule {
  readonly name = 'flora' as const;
  async load(_ctx: Ctx): Promise<void> {}
  async init(_ctx: Ctx): Promise<void> {}
}
