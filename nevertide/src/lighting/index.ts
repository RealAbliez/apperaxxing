/**
 * LIGHTING, FOG, SKY AND GRADING.
 *   shot1.ts .. shot5.ts   all numbers, one table per shot: START HERE        table.ts   what the numbers mean
 *   glsl.ts   sky, fog, mist light, grade        look.ts   tables -> uniforms        maps.ts   ground maps of glow and mist
 *   tools/    bench.mjs: renders with live overrides, luminance statistics, false colour
 */
import type { CityLight, CityModule, ShotId } from '../core/types';
import { v3 } from '../core/kit';
import { bake, createLook, table } from './look';
import type { Adjust } from './table';
export { createLook };

const mod: CityModule = {
  name: 'lighting', async build(ctx) {
    // our own keys, rims and bounces
    for (const s of ctx.shots) for (const { at, aim, cone, dim, ...n } of table(s).lights) {
      const l: CityLight = { ...n, pos: at ? at(0) : n.pos, shots: [s] }; if (aim) l.dir = v3.norm(v3.sub(aim, l.pos)); if (cone) { l.cosInner = Math.cos(cone[0] * Math.PI / 180); l.cosOuter = Math.cos(cone[1] * Math.PI / 180); }
      l.update = (q, t) => { const T = table(s).lights.find(x => x.name === n.name) ?? n; q.power = T.power * (dim ? dim(t) : 1); if (at) { q.pos = at(t); if (aim) q.dir = v3.norm(v3.sub(aim, q.pos)); } }; ctx.lights.add(l);
    }
    // rebalance the lamps other modules registered. The city is built once for several shots, so this follows the shot being drawn
    const mine = new Set(ctx.shots.flatMap(s => table(s).lights.map(l => l.name))), others = ctx.lights.all.filter(l => !mine.has(l.name ?? '')), orig = new Map(others.map(l => [l, { p: l.power, f: l.fog, r: l.radius }])), gain = new Map<CityLight, number>(); let now = '';
    const hits = (l: CityLight, a: Adjust) => (!a.at || Math.hypot(l.pos[0] - a.at[0], l.pos[1] - a.at[1], l.pos[2] - a.at[2]) <= a.at[3]) && (a.match === '' ? !l.name : new RegExp(a.match).test(l.name ?? '')) && (!a.test || a.test(l));
    // the fixed rules of every shot, whichever shots this city is built for: the same lamp must be the same lamp in the page and in the offline render
    for (const s of [1, 2, 3, 4, 5] as ShotId[]) for (const a of table(s).adjust) if (a.key || a.cone) for (const l of others) if (hits(l, a)) { if (a.key) l.key = true; if (a.cone && l.dir) { l.cosInner = Math.cos(a.cone[0] * Math.PI / 180); l.cosOuter = Math.cos(a.cone[1] * Math.PI / 180); } }
    const pick = (s: ShotId) => { gain.clear(); const rules = table(s).adjust; for (const l of others) { const o = orig.get(l)!; let g = 1, f = 1; l.radius = o.r; if (l.shots.includes(s)) for (const a of rules) if (hits(l, a)) { g *= a.gain ?? 1; f *= a.fog ?? 1; if (a.radius) l.radius = a.radius; } gain.set(l, g); if (!l.update) l.power = o.p * g; l.fog = f !== 1 ? (o.f ?? 1) * f : o.f; } };
    for (const l of others) if (l.update) { const u = l.update, p = l.power; l.update = (q, t) => { q.power = p; u(q, t); q.power *= gain.get(q) ?? 1; }; }
    ctx.onUpdate((_t, s) => { const k = s + ':' + ((globalThis as { NEVERTIDE_LOOK_ID?: number }).NEVERTIDE_LOOK_ID ?? 0); if (k !== now) { now = k; pick(s); } }); pick(ctx.shots[0]); now = '';
    let leaks: { pos: readonly number[]; strength: number; fall: number }[] = []; try { leaks = (await import('../arch-high/wallplan')).LEAKS; } catch (e) { console.warn('no leaks', e); }
    bake(ctx, ctx.lights.all, leaks);
    if ((globalThis as { NEVERTIDE_LIGHTS?: boolean }).NEVERTIDE_LIGHTS) for (const s of ctx.shots) { const by = new Map<string, [number, number, number]>(); for (const l of ctx.lights.all) if (l.shots.includes(s)) { const k = `${l.name ?? '-'}${l.key ? '*' : ''}${l.shadow ? '!' : ''}${l.fill ? '~' : ''}`, e = by.get(k) ?? by.set(k, [0, 0, 0]).get(k)!; e[0]++; e[1] += l.power; e[2] = Math.max(e[2], l.power); } console.log(`[build] lights of shot ${s} (* key ! shadow ~ fill): ` + [...by].map(([k, v]) => `${k} x${v[0]} sum ${v[1].toFixed(0)} max ${v[2].toFixed(1)}`).join(' | ')); }
  },
};
export default mod;
