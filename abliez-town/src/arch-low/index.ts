import type { CityModule } from '../core/types';
import { buildDrop } from './drop';
import { buildTether } from './tether';
import { buildLowtide } from './lowtide';
/** THE DROP, THE TETHER, LOWTIDE */
const mod: CityModule = { name: 'archLow', async build(ctx) {
  await buildDrop(ctx); await buildTether(ctx); await buildLowtide(ctx);
} };
export default mod;
