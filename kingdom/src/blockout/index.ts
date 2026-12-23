/** Grey-box version of both worlds. Exists only to judge scale, silhouettes and sightlines; final models replace it. */
import { Color, Vector3 } from 'three';
import type { Ctx, KingdomModule } from '../core/types';
import { Builder } from './builder';
import { bearer, clutter, debris, distPath, falls, ground, links, nave, people, streets, tallowRow } from './lower';
import { bridge, heroCastle, island, smallCastle, tree } from './upper';

const UPPER = ['islands', 'castle', 'bridge', 'far', 'tree', 'falls', 'people'], LOWER = ['ground', 'city', 'alley', 'nave', 'bearer', 'links', 'people2'];
/** ?blockout=upper,-castle draws all grey boxes of the upper world except the hero castle. */
function wanted(query: string): Set<string> {
  const on = new Set<string>();
  for (const word of query.split(',')) {
    const key = word.replace(/^-/, '');
    for (const g of key === 'upper' ? UPPER : key === 'lower' ? LOWER : key === 'all' || !key ? [...UPPER, ...LOWER] : [key]) if (word[0] === '-') on.delete(g); else on.add(g);
  }
  return on;
}

export class Blockout implements KingdomModule {
  readonly name = 'blockout' as const;

  init(ctx: Ctx): void {
    const L = ctx.layout, up = new Builder(), low = new Builder(), glow = new Builder(), water = new Builder(), on = wanted(new URLSearchParams(location.search).get('blockout') ?? 'all');
    if (on.has('islands')) { L.islands.forEach((d) => island(up, d)); island(up, { id: 'ledge', name: 'Tree ledge', pos: L.ledge.pos, radius: L.ledge.radius, depth: L.ledge.depth, tips: 1, seed: 17 }); }
    L.bridges.forEach((d, i) => { if (on.has(i ? 'far' : 'bridge')) bridge(up, d, 40 + i); });
    if (on.has('castle')) heroCastle(up, L);
    if (on.has('far')) L.castles.filter((c) => c.id !== 'hero').forEach((c) => smallCastle(up, c.id, L.islands.find((i) => i.id === c.island)!.pos));
    if (on.has('tree')) tree(up, L);
    if (on.has('falls')) falls(water, L);
    if (on.has('ground')) ground(low, L);
    if (on.has('city')) { streets(low, glow, L); debris(low, L); clutter(low, glow, L); }
    if (on.has('alley')) tallowRow(low, glow, L);
    if (on.has('nave')) nave(low, L);
    if (on.has('bearer')) bearer(low, glow, L);
    if (on.has('links')) links(low, L);
    for (const g of glow.spots) {
      const vat = g.at[1] > 20 && g.tint === '#4CF07A', row = distPath(g.at[0], g.at[2], L.undercity.alley.points) < 6;
      ctx.lights.add({ position: new Vector3(...g.at), color: new Color(g.tint), radius: vat ? 22 : row ? 7 : 5.5, intensity: vat ? 3.2 : row ? 0.3 : 0.11 });
    }
    if (on.has('people')) people(up, [[-18.4, 300.4, 112], [-20.6, 301.2, 92], [-19, 300, 74], [4, 300, 42], [-9, 300, 36], [1.5, 307, 27]]);
    if (on.has('people2')) people(low, [[3.5, 0, 202], [-3.6, 0, 186], [-1.4, 0, 168], [2.4, 0, 150], [33.2, 0, 170], [31.4, 0, 150], [-6, 0, 101], [9.4, 28.2, 81.4]]); // the last one stands on the thumb of the Bearer
    const group = [up.build(ctx.materials.surface, 'blockout-upper'), low.build(ctx.materials.surface, 'blockout-lower'), glow.build(ctx.materials.get('glow'), 'blockout-glow'), water.build(ctx.materials.cloth, 'blockout-water')];
    group.forEach((m) => { if (!m.geometry.getAttribute('position')?.count) return; ctx.scene.add(m); if (m.name !== 'blockout-water') ctx.shadows.add(m); });
    group.slice(0, 2).forEach((m) => { if (m.parent) ctx.collision.addStatic(m); });
  }
}
