/** ATMOS: rain, steam, mist, the canals, the sea above the city, waterfalls. One file per phenomenon (rain, steam, falls, ocean, canal), one per shot for what goes where (lowtide, street, rise, reveal). */
import type { CityModule, ShotId } from '../core/types';
import { buildCanal } from './canal';
import { buildLowtideAir } from './lowtide';
import { buildReveal } from './reveal';
import { buildRise } from './rise';
import { buildStreet } from './street';
export { wind, WIND_GLSL } from './wind';

const mod: CityModule = { name: 'atmos', async build(ctx) {
  const want = (...s: ShotId[]) => s.some(q => ctx.shots.includes(q));
  if (want(1, 4, 5)) buildCanal(ctx, ([1, 4, 5] as ShotId[]).filter(s => ctx.shots.includes(s)));
  if (want(1)) await buildLowtideAir(ctx);
  if (want(2)) await buildStreet(ctx);
  if (want(3)) await buildRise(ctx);
  if (want(4, 5)) await buildReveal(ctx);
} };
export default mod;
