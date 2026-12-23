/** Castles and bridges. The gate corner and the bridge are built by two people, each in their own file. */
import type { Ctx, KingdomModule } from '../../core/types';
import { Bridge } from './bridge';
import { Corner } from './corner';

export class Castles implements KingdomModule {
  readonly name = 'castles' as const;
  private readonly parts = [new Corner(), new Bridge()];
  async load(ctx: Ctx): Promise<void> { await Promise.all(this.parts.map((p) => p.load(ctx))); }
  async init(ctx: Ctx): Promise<void> { for (const p of this.parts) await p.init(ctx); }
  update(ctx: Ctx, dt: number, t: number): void { for (const p of this.parts) p.update?.(ctx, dt, t); }
}
