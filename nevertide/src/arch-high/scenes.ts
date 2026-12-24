import type { CityModule } from '../core/types';
import { GeoBuilder } from '../core/kit';
import { MAT } from '../core/canon';
import { buildWall } from './wall';
import { buildSpindle } from './spindle';
import { buildCrown } from './crown';
import { buildFabric } from './fabric';
/** stand-in sea and ground, lab only */
const stage = (ctx: Parameters<CityModule['build']>[0]) => { ctx.lights.add({ pos: [2500, 5200, 7000], color: [0.62, 0.8, 1], power: 7.5e7, radius: 100, shots: [1, 2, 3, 4, 5], fill: true, fog: 0, range: 1e5 }); ctx.lights.add({ pos: [0, 60, -1200], color: [1, 0.5, 0.18], power: 3.2e5, radius: 300, shots: [1, 2, 3, 4, 5], fill: true, fog: 0, range: 1e5 }); const b = new GeoBuilder(1); b.with({ cls: 'water' }, () => b.quad([-30000, 940, -3090], [30000, 940, -3090], [30000, 940, -40000], [-30000, 940, -40000])); b.set({ mat: MAT.asphalt, tint: '#555' }); b.quad([-6000, -2, 3000], [6000, -2, 3000], [6000, -2, -3600], [-6000, -2, -3600]); ctx.add(b.build(ctx.materials, 'stage'), { cast: false }); };
export const SCENES: Record<string, CityModule> = {
  high: { name: 'high', async build(ctx) { stage(ctx); await buildWall(ctx); await buildSpindle(ctx); await buildCrown(ctx); await buildFabric(ctx); } },
  crown: { name: 'crown', async build(ctx) { stage(ctx); await buildCrown(ctx); } },
  fabric: { name: 'fabric', async build(ctx) { stage(ctx); await buildFabric(ctx); } },
  spindle: { name: 'spindle', async build(ctx) { stage(ctx); await buildSpindle(ctx); } },
  wall: { name: 'wall', async build(ctx) { stage(ctx); await buildWall(ctx); } },
};
