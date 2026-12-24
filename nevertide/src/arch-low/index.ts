import type { CityModule } from '../core/types';
import { buildDrop } from './drop';
import { buildTether } from './tether';
import { buildLowtide } from './lowtide';
import { assertLamps, flush } from './cull';
/** THE DROP, THE TETHER, LOWTIDE */
const mod: CityModule = { name: 'archLow', async build(ctx) {
  const others = new Set(ctx.lights.all); await buildDrop(ctx); await buildTether(ctx); await buildLowtide(ctx); await flush(ctx); assertLamps(ctx.lights.all.filter(l => !others.has(l)));
} };
export default mod;
