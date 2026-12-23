/** Particles, mist, birds, steam, sparks, flicker and glow sprites. Owned by the vfx agent. */
import type { Ctx, KingdomModule } from '../../core/types';

export class Vfx implements KingdomModule {
  readonly name = 'vfx' as const;
  async init(_ctx: Ctx): Promise<void> {}
}
