/** ARCHITECTURE HIGH: the Wall, the Crown, the Spindle and the ordinary city between them.
 *  LEAKS (wallplan.ts) says where water leaves the Wall. wallTone() gives the painted colour of the concrete at an arc length and height. */
import type { CityModule } from '../core/types';
import { buildWall } from './wall';
import { buildSpindle } from './spindle';
import { buildCrown } from './crown';
import { buildFabric } from './fabric';
export { LEAKS, GATES, type Leak } from './wallplan';
export { spindleR } from './spindle';
const mod: CityModule = { name: 'archHigh', async build(ctx) { await buildWall(ctx); await buildSpindle(ctx); await buildCrown(ctx); await buildFabric(ctx); } };
export default mod;
