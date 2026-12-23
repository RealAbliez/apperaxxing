/** The Lees. Tallow Row and the landmarks with the city around them are built by two people, each in their own file. */
import type { Ctx, KingdomModule } from '../../core/types';
import { Alley } from './alley';
import { Landmarks } from './landmarks';

export class Undercity implements KingdomModule {
  readonly name = 'undercity' as const;
  private readonly parts = [new Alley(), new Landmarks()];
  async load(ctx: Ctx): Promise<void> { await Promise.all(this.parts.map((p) => p.load(ctx))); }
  async init(ctx: Ctx): Promise<void> { for (const p of this.parts) await p.init(ctx); }
  update(ctx: Ctx, dt: number, t: number): void { for (const p of this.parts) p.update?.(ctx, dt, t); }
}
