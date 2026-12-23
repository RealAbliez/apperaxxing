import type { CityModule } from '../core/types';
import * as THREE from 'three';
import { GeoBuilder } from '../core/kit'; import { MAT, PALETTE, lin } from '../core/canon';
const HELLO: Record<string, CityModule> = {
  hello: { name: 'hello', async build(ctx) { const b = new GeoBuilder(3); b.with({ cls: 'street' }, () => b.quad([-20, 0, 20], [20, 0, 20], [20, 0, -40], [-20, 0, -40])); b.set({ mat: MAT.concrete }); b.box([0, 1, 0], [2, 2, 2], { bevel: 0.08 }); b.cyl([3, 0, 0], [3, 3, 0], 0.6, 0.6, 24, { bevel: 0.1 }); b.facade([-12, 0, -12], [1, 0, 0], [0, 1, 0], 24, 18); b.pipe([[-3, 0, 0], [-3, 2.5, 0], [-6, 2.5, 0]], 0.15, { flangeEvery: 0.8 }); b.with({ cls: 'tube', tint: PALETTE.sodium, aux: [8, 0, 0, 0] }, () => b.tube([[-1, 3, 0], [1, 3, 0]], 0.05, 8)); ctx.lights.add({ pos: [0, 3, 0.2], color: lin(PALETTE.sodium), power: 12, radius: 0.3, shots: [1, 2, 3, 4, 5], key: true, shadow: true }); ctx.add(b.build(ctx.materials, 'hello')); } },
};
/** --scene <name>: looks in every folder's scenes.ts; one broken file does not break the others */
const files = import.meta.glob<{ SCENES: Record<string, CityModule> }>('../*/scenes.ts');
export async function findScene(name: string): Promise<CityModule> {
  if (HELLO[name]) return HELLO[name]; const seen = Object.keys(HELLO);
  for (const [f, load] of Object.entries(files)) { if (f.includes('/app/')) continue; try { const m = await load(); if (m.SCENES[name]) return m.SCENES[name]; seen.push(...Object.keys(m.SCENES)); } catch (e) { console.error('scene file failed', f, e); } }
  throw new Error(`no scene ${name}; have: ${seen.join(', ')}`);
}
