import { BufferGeometry, Euler, Float32BufferAttribute, Vector3 } from 'three';
import type { BridgeDef, IslandDef, Layout, TowerDef, TowerTop } from '../core/layout';
import { Builder, rng } from './builder';

export function towerShape(b: Builder, t: Pick<TowerDef, 'r' | 'h' | 'roof' | 'lean'> & { top?: TowerTop }, at: [number, number, number], gold = true): void {
  const { r, h, roof } = t, lean = (t.lean * Math.PI) / 180, kind = t.top ?? 'witch';
  const rot: [number, number, number] = [lean * 0.4, 0, -lean];
  b.lathe([[r * 1.36, -6], [r * 1.32, 0], [r * 1.12, h * 0.1], [r, h * 0.3], [r * 0.92, h * 0.62], [r * 0.94, h * 0.84], [r * 1.02, h * 0.87], [r * 1.26, h * 0.92], [r * 1.28, h], [r * 1.1, h], [r * 1.1, h - 0.5], [0, h - 0.5]], 20, 'stone_ivory', { at, rot });
  const E = new Euler(rot[0], 0, rot[2], 'YXZ'), at0 = new Vector3(...at);
  if (r > 2.6) for (let y = 6, i = 0; y < h * 0.84; y += 5.5, i++) { // stair windows every 5.5 m give the eye a ruler
    const a = 0.9 + (i % 3) * 0.75 + (i % 2) * 2.2, k = y / h, R = r * (k < 0.3 ? 1.12 - (k - 0.1) * 0.6 : 1 - (k - 0.3) * 0.25);
    const q = new Vector3(Math.cos(a) * R, y, Math.sin(a) * R).applyEuler(E).add(at0); b.box(0.9, 2.1, 0.5, 'metal_dark', { at: [q.x, q.y, q.z], rot: [0, Math.PI / 2 - a, 0] }, '#8f86a8');
  }
  const up = new Vector3(0, h - 0.6, 0).applyEuler(new Euler(rot[0], 0, rot[2], 'YXZ'));
  const top: [number, number, number] = [at[0] + up.x, at[1] + up.y, at[2] + up.z], R: [number, number, number] = [rot[0] * 2.2, 0, rot[2] * 2.2];
  const P = (x: number, y: number, z: number) => new Vector3(x, y, z).applyEuler(new Euler(R[0], 0, R[2], 'YXZ')).add(new Vector3(...top));
  let tip = roof;
  if (kind === 'garden') { // open parapet with a little orchard on top
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, q = P(Math.cos(a) * r * 1.2, 0.4, Math.sin(a) * r * 1.2); b.box(0.7, 3.2, 0.7, 'stone_trim', { at: [q.x, q.y, q.z] }); }
    const o = P(0, 3.6, 0); b.lathe([[r * 1.34, 0], [r * 1.34, 0.8], [r * 1.12, 0.8], [r * 1.12, 0]], 20, 'gold_aged', { at: [o.x, o.y, o.z] });
    ([[-0.45, 5.6, 0.1, 0.62], [0.42, 6.6, -0.2, 0.7], [0.05, 8.6, 0.35, 0.55]] as const).forEach(([x, y, z, q]) => { const c = P(x * r, y, z * r); b.blob(q * r, 'turf', { at: [c.x, c.y, c.z], scale: [1.1, 0.85, 1] }, undefined, 0.14, y); });
    gold = false;
  } else if (kind === 'broken') { // a storm took the roof: jagged rim, one standing slab, a tree growing inside
    for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2, k = 1.5 + 5.5 * Math.pow(Math.max(0, Math.sin(a * 0.5 + 0.4)), 3) + (i % 3); const q = P(Math.cos(a) * r * 1.12, -0.5, Math.sin(a) * r * 1.12); b.box(r * 0.72, k, 1.3, 'stone_ivory', { at: [q.x, q.y, q.z], rot: [0, -a + Math.PI / 2, 0] }, undefined, 0.8); }
    const c = P(-r * 0.2, 5.5, 0); b.blob(r * 0.85, 'turf', { at: [c.x, c.y, c.z], scale: [1.2, 0.8, 1.1] }, undefined, 0.16, 3); gold = false;
  } else if (kind === 'crown') { // open stone crown: eight flying ribs meeting under a tall pinnacle, a gold sun hanging inside
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = roof * 0.62;
      b.tube([P(c * r * 1.2, 0, s * r * 1.2), P(c * r * 1.42, k * 0.3, s * r * 1.42), P(c * r * 1.12, k * 0.66, s * r * 1.12), P(c * r * 0.55, k * 0.92, s * r * 0.55), P(0, k, 0)], r * 0.12, 6, 'stone_trim');
      const q = P(c * r * 1.36, k * 0.12, s * r * 1.36); b.cone(r * 0.17, r * 1.5, 5, 'gold_aged', { at: [q.x, q.y, q.z] });
    }
    const q = P(0, roof * 0.58, 0); b.lathe([[r * 0.42, 0], [r * 0.3, roof * 0.08], [r * 0.18, roof * 0.2], [0, roof * 0.46]], 10, 'slate_teal', { at: [q.x, q.y, q.z] });
    const o = P(0, roof * 0.27, 0); b.blob(r * 0.42, 'gold_aged', { at: [o.x, o.y, o.z] }, '#fff2c0', 0); tip = roof * 1.02;
  } else {
    const prof: Record<Exclude<TowerTop, 'crown' | 'garden' | 'broken'>, [number, number][]> = {
      witch: [[r * 1.42, -0.5], [r * 1.05, roof * 0.12], [r * 0.68, roof * 0.34], [r * 0.34, roof * 0.64], [r * 0.09, roof * 0.93], [0, roof]],
      needle: [[r * 1.3, -0.4], [r * 0.8, roof * 0.1], [r * 0.5, roof * 0.3], [r * 0.22, roof * 0.65], [0, roof]],
      helm: [[r * 1.4, -0.4], [r * 1.18, roof * 0.2], [r * 0.95, roof * 0.36], [r * 0.6, roof * 0.42], [r * 0.56, roof * 0.52], [r * 0.7, roof * 0.55], [r * 0.3, roof * 0.76], [0, roof]],
      ogee: [[r * 1.36, -0.4], [r * 1.36, roof * 0.08], [r * 1.2, roof * 0.26], [r * 0.72, roof * 0.42], [r * 0.28, roof * 0.56], [r * 0.1, roof * 0.78], [0, roof]],
    };
    b.lathe(prof[kind], kind === 'helm' ? 8 : 16, 'slate_teal', { at: top, rot: R });
  }
  if (gold) {
    b.lathe([[r * 1.3, h * 0.915], [r * 1.37, h * 0.925], [r * 1.37, h * 0.945], [r * 1.3, h * 0.955]], 20, 'gold_aged', { at, rot });
    const q = P(0, tip * 0.97, 0); b.cone(0.28 + r * 0.03, 2 + r * 0.35, 6, 'gold_aged', { at: [q.x, q.y, q.z] });
  }
}

export function island(b: Builder, d: IslandDef): void {
  const seg = 72, rnd = rng(d.seed), rows: Vector3[][] = [];
  const lobes = Array.from({ length: 5 }, (_, i) => ({ k: i + 2, a: rnd() * 6.28, w: (0.11 / (i + 1)) * (0.6 + rnd()) * (d.rough ?? 1) }));
  const outline = (a: number) => 1 + lobes.reduce((s, l) => s + Math.sin(a * l.k + l.a) * l.w, 0);
  const tips = Array.from({ length: d.tips }, (_, i) => ({ x: (rnd() - 0.5) * 0.7 * (i ? 1 : 0.3), z: (rnd() - 0.5) * 0.7 * (i ? 1 : 0.3), depth: i ? 0.55 + rnd() * 0.25 : 1 }));
  // shelf profile: [fraction of depth, radius fraction]
  const prof: [number, number][] = [[0.0004, 0.0], [0.0004, 0.55], [0.0012, 0.93], [0.012, 1.0], [0.05, 0.98], [0.075, 0.86], [0.2, 0.8], [0.235, 0.63], [0.38, 0.53], [0.42, 0.4], [0.62, 0.27], [0.66, 0.19], [0.86, 0.08], [1.0, 0.0]];
  prof.forEach(([f, k], i) => {
    const row: Vector3[] = [];
    for (let j = 0; j <= seg; j++) {
      const a = ((j % seg) / seg) * Math.PI * 2, o = outline(a + f * 0.6);
      const facet = 1 + (i > 3 ? 0.10 * Math.sign(Math.sin(a * 7 + i * 1.3 + d.seed)) * Math.pow(Math.abs(Math.sin(a * 7 + i * 1.3 + d.seed)), 0.4) : 0);
      const tip = tips[0], drift = Math.pow(Math.max(f, 0), 1.4);
      row.push(new Vector3(
        d.pos[0] + Math.cos(a) * d.radius[0] * k * o * facet + tip.x * d.radius[0] * drift,
        d.pos[1] - f * d.depth * (i > 3 && i < prof.length - 1 ? 1 + 0.14 * Math.sin(a * 5 + d.seed + i) : 1),
        d.pos[2] + Math.sin(a) * d.radius[1] * k * o * facet + tip.z * d.radius[1] * drift));
    }
    rows.push(row);
  });
  const make = (from: number, to: number, layer: 'turf' | 'rock_cliff') => {
    const pos: number[] = [], idx: number[] = [];
    for (let i = from; i <= to; i++) rows[i].forEach((v) => pos.push(v.x, v.y, v.z));
    const w = seg + 1;
    for (let i = 0; i < to - from; i++) for (let j = 0; j < seg; j++) { const k = i * w + j; idx.push(k, k + 1, k + w, k + 1, k + w + 1, k + w); }
    const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(pos, 3)); g.setIndex(idx);
    const f = g.toNonIndexed(); f.computeVertexNormals();
    b.add(f, layer);
  };
  make(0, 4, 'turf'); make(4, rows.length - 1, 'rock_cliff');
  for (const t of tips.slice(1)) {
    const a = rnd() * 6.28, r = 0.42;
    b.lathe([[0, 0], [d.radius[0] * 0.24, d.depth * 0.3], [d.radius[0] * 0.3, d.depth * 0.5]].map(([x, y]) => [x, y] as [number, number]).reverse(), 9, 'rock_cliff',
      { at: [d.pos[0] + Math.cos(a) * d.radius[0] * r, d.pos[1] - d.depth * t.depth, d.pos[2] + Math.sin(a) * d.radius[1] * r], rot: [0.1, a, 0.12] });
  }
}

export function bridge(b: Builder, d: BridgeDef, seed: number): void {
  const A = new Vector3(...d.from), B = new Vector3(...d.to), dir = B.clone().sub(A), len = Math.hypot(dir.x, dir.z), yaw = Math.atan2(dir.x, dir.z), rnd = rng(seed);
  const step = 1.6, n = Math.round(len / step);
  const y = (f: number) => A.y + dir.y * f + d.arch * Math.sin(Math.PI * f);
  const gap = d.gap ? [d.gap.at - d.gap.size / len / 2, d.gap.at + d.gap.size / len / 2] : [2, 2];
  for (let i = 0; i < n; i++) {
    const f = (i + 0.5) / n;
    if (f > gap[0] && f < gap[1]) continue;
    const at = A.clone().lerp(B, f), pitch = -Math.atan2(y(f + 0.5 / n) - y(f - 0.5 / n), step);
    const s = (f * d.spans) % 1, open = 1 - Math.pow(Math.abs(s * 2 - 1), 2.2), thick = 1.1 + (1 - open) * (3.4 + d.width * 0.35);
    b.box(d.width + 1.2, thick, step * 1.03, 'stone_ivory', { at: [at.x, y(f) - thick, at.z], rot: [pitch, yaw, 0] });
    b.box(d.width, 0.12, step * 1.02, 'paving_ivory', { at: [at.x, y(f) - 0.05, at.z], rot: [pitch, yaw, 0] });
    for (const side of [-1, 1]) {
      const o = side * (d.width / 2 + 0.3);
      if (rnd() > 0.06) b.box(0.6, 1.1, step * 1.02, 'stone_trim', { at: [at.x + Math.cos(yaw) * o, y(f), at.z - Math.sin(yaw) * o], rot: [pitch, yaw, 0] });
    }
  }
  if (d.gap) {
    const stones = d.gap.stones ?? 5;
    for (let i = 0; i < stones; i++) {
      const f = gap[0] + ((i + 0.5) / stones) * (gap[1] - gap[0]), at = A.clone().lerp(B, f), big = !!d.gap.stones;
      const off = (rnd() - 0.5) * (big ? 3 : 7), s = big ? 1.1 + rnd() * 0.5 : 0.35 + rnd() * 0.5;
      b.blob(s, 'stone_ivory', { at: [at.x + Math.cos(yaw) * off, y(f) - (big ? 0.6 : 1 + rnd() * 4), at.z - Math.sin(yaw) * off], scale: [1.2, 0.5, 1], rot: [rnd() * 0.3, rnd() * 6, rnd() * 0.3] }, undefined, 0.12, i);
    }
  }
}

function wall(b: Builder, x0: number, z0: number, x1: number, z1: number, y: number, h: number, thick = 3.2): void {
  const len = Math.hypot(x1 - x0, z1 - z0), yaw = Math.atan2(x1 - x0, z1 - z0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  b.box(thick, h, len, 'stone_ivory', { at: [cx, y, cz], rot: [0, yaw, 0] });
  b.box(thick + 0.7, 0.9, len, 'stone_trim', { at: [cx, y + h - 1.6, cz], rot: [0, yaw, 0] });
  for (let i = 0, n = Math.floor(len / 2.6); i < n; i++) {
    const f = (i + 0.5) / n;
    b.box(0.7, 1.5, 1.5, 'stone_ivory', { at: [x0 + (x1 - x0) * f + Math.cos(yaw) * (thick / 2), y + h, z0 + (z1 - z0) * f - Math.sin(yaw) * (thick / 2)], rot: [0, yaw, 0] });
  }
  for (let i = 1, n = Math.floor(len / 9); i < n; i++) {
    const f = i / n;
    b.box(1.6, h * 0.8, 1.8, 'stone_trim', { at: [x0 + (x1 - x0) * f + Math.cos(yaw) * (thick / 2 + 0.6), y, z0 + (z1 - z0) * f - Math.sin(yaw) * (thick / 2 + 0.6)], rot: [0, yaw, 0] }, undefined, 0.6);
  }
}

export function heroCastle(b: Builder, L: Layout): void {
  const c = L.heroCastle, Y = L.anchors.hero[1];
  c.terraces.forEach((t, i) => {
    if (!i) return;
    const cx = t.poly.reduce((s, p) => s + p[0], 0) / t.poly.length, cz = t.poly.reduce((s, p) => s + p[1], 0) / t.poly.length;
    const pos: number[] = [];
    t.poly.forEach((p, k) => {
      const q = t.poly[(k + 1) % t.poly.length], base = Y + c.terraces[i - 1].y - 1, top = Y + t.y;
      pos.push(p[0] * 1.03, base, p[1] * 1.03, q[0] * 1.03, base, q[1] * 1.03, p[0], top, p[1], q[0] * 1.03, base, q[1] * 1.03, q[0], top, q[1], p[0], top, p[1]);
      pos.push(cx, top, cz, p[0], top, p[1], q[0], top, q[1]);
    });
    const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
    b.add(g, 'stone_ivory');
  });
  c.towers.forEach((t) => towerShape(b, t, [t.pos[0], Y + t.pos[1], t.pos[2]]));
  c.walls.forEach((w) => wall(b, w.from[0], w.from[1], w.to[0], w.to[1], Y - 1, w.h + 1));
  // gate
  const g = c.gate;
  b.arch(g.width + 7, g.top, g.depth, g.width, g.height * 0.55, 'stone_ivory', { at: [g.pos[0], Y, g.pos[2]] });
  b.box(g.width + 8, 1, g.depth + 1, 'stone_trim', { at: [g.pos[0], Y + g.top - 0.4, g.pos[2]] });
  b.add(gable(g.width + 6, 7, g.depth), 'slate_teal', { at: [g.pos[0], Y + g.top + 0.5, g.pos[2]] });
  // great hall with a stepped west side and buttresses
  const h = c.hall, [w, ht, d] = h.size;
  b.box(w, ht, d, 'stone_ivory', { at: [h.pos[0], Y + h.pos[1], h.pos[2]] });
  b.add(gable(w * 1.02, h.roof, d * 1.1, true), 'slate_teal', { at: [h.pos[0], Y + h.pos[1] + ht, h.pos[2]] });
  b.box(w * 0.4, ht * 1.2, 5, 'stone_ivory', { at: [h.pos[0] - 2, Y + h.pos[1], h.pos[2] + d / 2 + 1.5] });
  b.add(gable(w * 0.42, 10, 5.4), 'slate_teal', { at: [h.pos[0] - 2, Y + h.pos[1] + ht * 1.2, h.pos[2] + d / 2 + 1.5] });
  b.cyl(5.6, 5.6, 0.5, 28, 'gold_aged', { at: [h.pos[0] - 2, Y + h.pos[1] + ht * 0.72, h.pos[2] + d / 2 + 4.0], rot: [Math.PI / 2, 0, 0] });
  for (let i = -3; i <= 3; i++) b.box(1.8, ht * 0.86, 3.4, 'stone_trim', { at: [h.pos[0] + i * 6 - 2, Y + h.pos[1], h.pos[2] + d / 2 + 1.2] }, undefined, 0.55);
  for (const f of c.stairs) { const n = 18; for (let i = 0; i < n; i++) b.box(f.width, f.rise * (i + 1) / n + 0.3, Math.abs(f.z1 - f.z0) / n + 0.02, 'paving_ivory', { at: [f.x, Y + f.y - 0.3, f.z0 + (f.z1 - f.z0) * (i + 0.5) / n] });
    for (const q of [-1, 1]) { for (let k = 0; k < 4; k++) b.box(1.5, f.rise * (k + 1) / 4 + 0.9, Math.abs(f.z1 - f.z0) / 4 + 0.05, 'stone_trim', { at: [f.x + q * (f.width / 2 + 0.75), Y + f.y - 0.4, f.z0 + (f.z1 - f.z0) * (k + 0.5) / 4] }); b.box(2.2, 1.9, 2.2, 'stone_trim', { at: [f.x + q * (f.width / 2 + 0.75), Y + f.y, f.z0 + 1] }); b.blob(1.0, 'turf', { at: [f.x + q * (f.width / 2 + 0.75), Y + f.y + 2.6, f.z0 + 1] }); } }
  // landing between the upper flight and the hall, and the portal it leads to
  const up = c.stairs[1], P = c.portal; b.box(up.width + 5, 9, 4.2, 'stone_ivory', { at: [up.x, Y + 7, 9.1] }); b.box(up.width + 5, 0.14, 4.2, 'paving_ivory', { at: [up.x, Y + 15.98, 9.1] });
  b.arch(P.width + 3.4, P.height + 2.2, 1.6, P.width, P.height * 0.55, 'stone_trim', { at: [P.pos[0], Y + P.pos[1], P.pos[2] + 0.8] }); b.box(P.width, P.height * 0.92, 0.5, 'door_royal', { at: [P.pos[0], Y + P.pos[1], P.pos[2] + 0.2] }, '#5d7f86');
  const F = c.fountain; b.lathe([[F.radius, 0], [F.radius, 0.9], [F.radius - 0.6, 0.9], [F.radius - 0.7, 0.4], [0.8, 0.4], [0.6, 2.4], [1.9, 2.9], [1.9, 3.1], [0.4, 2.9], [0.3, 4.6], [0, 5.2]], 24, 'stone_trim', { at: [F.pos[0], Y, F.pos[2]] });
  for (let i = 0; i < 9; i++) { const x = -37 + i * 5.2; if (Math.abs(x - c.stairs[0].x) < 9) continue; b.arch(5.2, 5.4, 1.2, 3.2, 2.0, 'stone_trim', { at: [x, Y, 32.6] }); }
  for (let i = 0; i < 9; i++) { const f = i / 8; b.box(7.5, 0.14, 4.4, 'paving_ivory', { at: [-20 + 21 * f * f * (3 - 2 * f), Y - 0.02 + i * 0.001, 62 - 21 * f], rot: [0, 0.5 * Math.sin(f * Math.PI), 0] }); }
  b.cyl(8.5, 8.5, 0.1, 28, 'paving_ivory', { at: [F.pos[0], Y - 0.01, F.pos[2]] });
  // courtyard houses against the walls
  const rnd = rng(9);
  ([[-44, 36, 12, 9, 9, 0.4], [36, 40, 14, 10, 9, -0.2], [48, 18, 10, 12, 9, -1.3], [-50, -6, 9, 13, 9, 1.4]] as const).forEach(([x, z, sx, sy, sz, ry]) => {
    b.box(sx, sy, sz, 'stone_ivory', { at: [x, Y, z], rot: [0, ry, 0] }); b.add(gable(sx * 1.1, 6 + rnd() * 2, sz * 1.15), 'slate_teal', { at: [x, Y + sy, z], rot: [0, ry, 0] });
  });
}

export function gable(w: number, h: number, d: number, alongX = false): BufferGeometry {
  const x = w / 2, z = d / 2;
  const v = alongX ? [[-x, 0, z], [x, 0, z], [x, 0, -z], [-x, 0, -z], [-x * 0.92, h, 0], [x * 0.92, h, 0]] : [[-x, 0, z], [x, 0, z], [x, 0, -z], [-x, 0, -z], [0, h, z * 0.96], [0, h, -z * 0.96]];
  const f = alongX ? [[0, 1, 5], [0, 5, 4], [2, 3, 4], [2, 4, 5], [1, 2, 5], [3, 0, 4]] : [[0, 1, 4], [2, 3, 5], [1, 2, 5], [1, 5, 4], [3, 0, 4], [3, 4, 5]];
  const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(f.flat().flatMap((i) => v[i]), 3)); g.computeVertexNormals();
  g.setAttribute('uv', new Float32BufferAttribute(new Float32Array(f.length * 6), 2));
  return g;
}

/** Six different silhouettes for the smaller castles. */
export function smallCastle(b: Builder, id: string, p: [number, number, number]): void {
  const [x, y, z] = p, T = (dx: number, dz: number, r: number, h: number, roof: number, lean = 1, dy = 0) => towerShape(b, { r, h, roof, lean }, [x + dx, y + dy, z + dz]);
  switch (id) {
    case 'abbey': // long and low: nave with buttresses, one square bell tower
      b.box(17, 17, 46, 'stone_ivory', { at: [x, y, z - 2], rot: [0, 0.5, 0] }); b.add(gable(19, 15, 50), 'slate_teal', { at: [x, y + 17, z - 2], rot: [0, 0.5, 0] });
      for (let i = -3; i <= 3; i++) for (const s of [-1, 1]) b.box(2, 15, 3.6, 'stone_trim', { at: [x + Math.cos(0.5) * s * 10 + Math.sin(0.5) * i * 6.6, y, z - 2 - Math.sin(0.5) * s * 10 + Math.cos(0.5) * i * 6.6], rot: [0, 0.5 + Math.PI / 2, 0] }, undefined, 0.45);
      b.box(11, 38, 11, 'stone_ivory', { at: [x + 13, y, z + 19], rot: [0, 0.5, 0.02] }, undefined, 0.82); b.cone(8.4, 17, 4, 'slate_teal', { at: [x + 12.4, y + 38, z + 19], rot: [0, 0.5 + Math.PI / 4, 0.03] });
      towerShape(b, { r: 3, h: 17, roof: 12, lean: 1, top: 'ogee' }, [x - 20, y, z - 20]); break;
    case 'sundered': // broken crown: one torn open tower, one survivor, ragged walls
      b.lathe([[12, -4], [11.6, 0], [10, 8], [9.4, 26], [9.2, 27], [7.6, 27], [7.8, 6], [0, 6]], 20, 'stone_ivory', { at: [x - 4, y, z - 4], rot: [0.03, 0, 0.07] });
      ([[6, 11, 0.3], [2, 19, 1.0], [-6, 9, 2.2]] as const).forEach(([dx, h, a]) => b.box(4.4, h, 2, 'stone_ivory', { at: [x - 4 + Math.sin(a) * 8.6, y + 26, z - 4 + Math.cos(a) * 8.6], rot: [0, a, dx * 0.01] }, undefined, 0.45));
      T(17, 8, 4.4, 27, 17, -3); wall(b, x + 14, z + 8, x + 2, z + 24, y, 8); wall(b, x - 14, z + 2, x - 20, z + 18, y, 5); break;
    case 'wick': // a single needle with a lantern head
      b.lathe([[8.6, -4], [8, 0], [5.4, 9], [3.7, 28], [3.2, 58], [3.6, 66], [6.4, 70], [6.4, 72], [3, 72], [3, 80], [5.6, 81], [3.2, 85], [1.2, 97], [0, 106]], 18, 'stone_ivory', { at: [x, y, z], rot: [0.012, 0, 0.02] });
      b.lathe([[5.8, 0], [3.3, 4], [1.3, 16], [0, 25]], 14, 'slate_teal', { at: [x - 1.6, y + 81, z + 1] }); T(8, 6, 2.6, 16, 11, 3); break;
    case 'orrery': // dome with a tilted ring
      b.cyl(17, 15.6, 15, 28, 'stone_ivory', { at: [x, y, z] }); b.lathe([[16.6, 0], [16.4, 2], [15.4, 8], [12, 14.5], [6.6, 19], [2.4, 21], [2.6, 25], [0.6, 28], [0, 34]], 28, 'slate_teal', { at: [x, y + 15, z] });
      b.add(new (ring())(23, 0.8), 'gold_aged', { at: [x, y + 26, z], rot: [1.15, 0.3, 0] }); b.add(new (ring())(26, 0.6), 'gold_aged', { at: [x, y + 26, z], rot: [1.9, -0.5, 0] }); T(-19, 10, 3.4, 20, 13, -1); T(17, 14, 2.6, 14, 10, 2); break;
    case 'twins': // two leaning towers joined by a high arch
      T(-13, 0, 7, 52, 25, 3.4); T(14, -3, 6.2, 44, 22, -3.8); b.arch(26, 12, 5, 15, 2, 'stone_ivory', { at: [x, y + 28, z - 1] }); b.box(28, 9, 14, 'stone_ivory', { at: [x, y, z + 2] }); b.add(gable(30, 7, 16, true), 'slate_teal', { at: [x, y + 9, z + 2] }); break;
    default: // far silhouettes
      T(0, 0, 8, 62, 34); T(-19, 5, 5, 40, 22, -1); T(17, -4, 5.4, 48, 24, 2); T(30, 9, 4, 26, 16); T(-34, -4, 4, 24, 15, -2); b.box(52, 18, 22, 'stone_ivory', { at: [x, y, z] });
  }
}

function ring() {
  return class extends BufferGeometry {
    constructor(R: number, r: number) {
      super();
      const pos: number[] = [], n = 64, m = 6;
      const p = (i: number, j: number) => { const a = (i / n) * 6.28319, c = (j / m) * 6.28319; return [Math.cos(a) * (R + Math.cos(c) * r), Math.sin(a) * (R + Math.cos(c) * r), Math.sin(c) * r]; };
      for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) pos.push(...p(i, j), ...p(i + 1, j), ...p(i + 1, j + 1), ...p(i, j), ...p(i + 1, j + 1), ...p(i, j + 1));
      this.setAttribute('position', new Float32BufferAttribute(pos, 3)); this.computeVertexNormals();
    }
  };
}

export function tree(b: Builder, L: Layout): void {
  const t = L.tree, [x, y, z] = t.pos, k = t.height / 22, V = (a: number, c: number, d: number) => new Vector3(x + a * k, y + c * k, z + d * k);
  b.tube([V(0.6, -2, 0.4), V(0, 1, 0), V(-1.6, 4.5, 0.8), V(-0.6, 8, 2.2), V(-2.4, 11.5, 2.8)], 1.9 * k, 9, 'bark', undefined, 0.42);
  b.tube([V(-1.2, 6, 1.6), V(1.8, 9, 0.4), V(4.4, 11.4, -1)], 0.9 * k, 7, 'bark', undefined, 0.4); b.tube([V(-1.4, 8.4, 2.4), V(-5, 11, 4.4), V(-7, 13.4, 5)], 0.9 * k, 7, 'bark', undefined, 0.4);
  for (const [dx, dz] of [[3.4, 1.6], [-3.6, 0.6], [1, 3.8], [-1.6, -3.2]]) b.tube([V(0, 1.4, 0), V(dx * 0.5, 0.5, dz * 0.5), V(dx, -0.8, dz)], 0.8 * k, 6, 'bark', undefined, 0.3);
  ([[-2.6, 14.5, 3, 5.2, '#ffffff'], [4.6, 13.4, -1.2, 4.2, '#d8f0c0'], [-7.6, 14.6, 5.4, 4.2, '#e6f6cc'], [0.6, 17.8, 1.4, 4.4, '#fff8d8'], [-4.6, 11.8, 8, 3, '#cfe6b8']] as const).forEach(([dx, dy, dz, r, c], i) => b.blob(r * k, 'turf', { at: [x + dx * k, y + dy * k, z + dz * k], scale: [1.12, 0.74, 1.08] }, c, 0.14, i * 3.1));
}
