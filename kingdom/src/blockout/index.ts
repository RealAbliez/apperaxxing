/** Grey-box version of both worlds. Exists only to judge scale, silhouettes and sightlines; final models replace it. */
import { Color, Vector3 } from 'three';
import type { Ctx, KingdomModule } from '../core/types';
import { Builder } from './builder';
import { bearer, clutter, debris, distPath, falls, ground, links, nave, people, streets, tallowRow } from './lower';
import { bridge, heroCastle, island, smallCastle, tree } from './upper';

export class Blockout implements KingdomModule {
  readonly name = 'blockout' as const;

  init(ctx: Ctx): void {
    const L = ctx.layout, up = new Builder(), low = new Builder(), glow = new Builder(), water = new Builder();
    L.islands.forEach((d) => island(up, d));
    island(up, { id: 'ledge', name: 'Tree ledge', pos: L.ledge.pos, radius: L.ledge.radius, depth: L.ledge.depth, tips: 1, seed: 17 });
    L.bridges.forEach((d, i) => bridge(up, d, 40 + i));
    heroCastle(up, L);
    L.castles.filter((c) => c.id !== 'hero').forEach((c) => smallCastle(up, c.id, L.islands.find((i) => i.id === c.island)!.pos));
    tree(up, L);
    ground(low, L); streets(low, glow, L); tallowRow(low, glow, L); nave(low, L); bearer(low, glow, L); links(low, L); debris(low, L); clutter(low, glow, L);
    falls(water, L);
    for (const g of glow.spots) {
      const vat = g.at[1] > 20 && g.tint === '#4CF07A', row = distPath(g.at[0], g.at[2], L.undercity.alley.points) < 6;
      ctx.lights.add({ position: new Vector3(...g.at), color: new Color(g.tint), radius: vat ? 22 : row ? 7 : 5.5, intensity: vat ? 3.2 : row ? 0.3 : 0.11 });
    }
    people(up, [[-18.4, 300.4, 112], [-20.6, 301.2, 92], [-19, 300, 74], [4, 300, 42], [-9, 300, 36], [1.5, 307, 27]]);
    people(low, [[3.5, 0, 202], [-3.6, 0, 186], [-1.4, 0, 168], [2.4, 0, 150], [33.2, 0, 170], [31.4, 0, 150], [-6, 0, 101], [9.4, 28.2, 81.4]]); // the last one stands on the thumb of the Bearer
    const group = [up.build(ctx.materials.surface, 'blockout-upper'), low.build(ctx.materials.surface, 'blockout-lower'), glow.build(ctx.materials.get('glow'), 'blockout-glow'), water.build(ctx.materials.cloth, 'blockout-water')];
    const part = new URLSearchParams(location.search).get('blockout') ?? 'all';
    group.forEach((m, i) => {
      if ((part === 'upper' && (i === 1 || i === 2)) || (part === 'lower' && (i === 0 || i === 3))) return; ctx.scene.add(m); if (m.name !== 'blockout-water') ctx.shadows.add(m); });
    group.slice(0, 2).forEach((m) => ctx.collision.addStatic(m));
  }
}
