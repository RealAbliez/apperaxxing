/** Tallow Row, the sample alley, with everything in it. */
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the undercity anchor (0, 0, 0). */
const MODELS: string[] = ['ground', 'south', 'stall', 'life_s', 'life_n', 'arch', 'shop', 'face', 'mid', 'upper', 'north'].map((n) => `undercity/alley_${n}.glb`);

export class Alley {
  async load(ctx: Ctx): Promise<void> { await Promise.all(MODELS.map((m) => ctx.assets.model(m))); }
  async init(ctx: Ctx): Promise<void> { for (const m of MODELS) await ctx.place(m, 'lees'); }
  update?(ctx: Ctx, dt: number, t: number): void;
}
