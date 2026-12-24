/** LIFE: people, props, vehicles, the Lantern Whale, the title. See stage*.ts for what goes where. */
import type { CityModule, ShotId } from '../core/types';
import { makeWhale, whaleLights } from './whale';
import { addTitle } from './title';
import { stageStreet } from './stage2';
import { stageBridges, stageCanal, stageRoof } from './stages';
import { buildBirds, buildDrones, buildShips, buildTraffic } from './vehicles';
const mod: CityModule = { name: 'life', async build(ctx) {
  const want = (...s: ShotId[]) => s.some(q => ctx.shots.includes(q));
  if (want(4, 5)) { const w = makeWhale(); ctx.addForward(w.points, { shots: [4, 5] }); ctx.onUpdate(t => w.update(t), [4, 5]); whaleLights(ctx, [4], 5200); whaleLights(ctx, [5], 5200); await ctx.yield('whale'); }
  if (want(5)) addTitle(ctx);
  if (want(2)) await stageStreet(ctx);
  if (want(1)) await stageCanal(ctx);
  if (want(1, 3)) await stageBridges(ctx);
  if (want(4)) await stageRoof(ctx);
  await buildTraffic(ctx); await buildDrones(ctx); await buildShips(ctx); await buildBirds(ctx);
} };
export default mod;
