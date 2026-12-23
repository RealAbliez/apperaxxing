// Ground, cliffs, rock pillars and the lake surface, all shaped from the plan in layout.js.
import { SITES, ROADS, LAKE, STACKS, nearRoad, lakeSd, rimIn } from './layout.js';
import { clamp, smooth, lerp, fbm2, fbm3, rng } from '../kit/math.js';
import * as G from '../kit/geo.js';

const S = 2.5, HALF = 320, N = HALF * 2 / S + 1, H = new Float32Array(N * N); let ready = false;
function raw(x, z, ctl) {
  let w = 0, s = 0; for (const c of ctl) { const dx = x - c[0], dz = z - c[1], q = 1 / (dx * dx + dz * dz + 60) ** 1.6 * c[3]; w += q; s += q * c[2]; } let h = s / w;
  const L = lakeSd(x, z), rd = nearRoad(x, z, 40), free = smooth(5, 26, rd.d) * smooth(6, 30, L); let site = 1e9; for (const k in SITES) { const q = SITES[k]; site = Math.min(site, Math.hypot(x - q.x, z - q.z) - q.r); }
  h += free * smooth(0, 26, site) * (fbm2(x * .017, z * .017, 4, 3) * 9 + 1.5);
  if (rd.road) h = lerp(rd.y, h, smooth(rd.road.w * .5 + .8, rd.road.w * .5 + 7, rd.d));
  for (const k in SITES) { const q = SITES[k], d = Math.hypot(x - q.x, z - q.z); h = lerp(q.y, h, smooth(q.r - 1, q.r + (k === 'citadel' ? 7 : 11), d)); }
  if (rd.road && rd.d < rd.road.w * .5 + 3) h = lerp(rd.y, h, smooth(rd.road.w * .5 + .3, rd.road.w * .5 + 3, rd.d));
  if (L < 14) { const bed = L > 0 ? .35 + L * .16 : L > -7 ? .35 + L * .42 : -2.6 + (L + 7) * .16; h = lerp(Math.max(bed, -10), h, smooth(1.5, 14, L)); if (L < 1.5) h = Math.max(bed, -10); }
  return h;
}
export function buildHeights() {
  if (ready) return; const ctl = []; for (const k in SITES) ctl.push([SITES[k].x, SITES[k].z, SITES[k].y, 14]); for (const r of ROADS) for (let i = 0; i < r.p.length - 1; i++) { const a = r.p[i], b = r.p[i + 1], n = Math.ceil(Math.hypot(a[0] - b[0], a[1] - b[1]) / 14); for (let k = 0; k <= n; k++) ctl.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n), lerp(a[2], b[2], k / n), 1]); }
  for (let k = 0; k < 26; k++) { const a = k / 26 * 6.283; ctl.push([LAKE.x + Math.cos(a) * LAKE.a * 1.08, LAKE.z + Math.sin(a) * LAKE.b * 1.08, 2.4, 1.4]); }
  for (let j = 0, o = 0; j < N; j++) for (let i = 0; i < N; i++, o++) H[o] = raw(-HALF + i * S, -HALF + j * S, ctl);
  const src = H.slice(); for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const o = i + j * N, g = Math.hypot(src[o + 1] - src[o - 1], src[o + N] - src[o - N]) / (2 * S), k = smooth(.7, 1.5, g); if (k > 0) { const x = -HALF + i * S, z = -HALF + j * S; H[o] += k * (fbm3(x * .09, src[o] * .1, z * .09, 3, 6) * 2.6); } }   // ragged crags on steep ground
  ready = true;
}
/** Ground height, bilinear. */
export function heightAt(x, z) { const u = clamp((x + HALF) / S, 0, N - 1.001), v = clamp((z + HALF) / S, 0, N - 1.001), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, o = i + j * N; return lerp(lerp(H[o], H[o + 1], a), lerp(H[o + N], H[o + N + 1], a), b); }
export function slopeAt(x, z) { return Math.hypot(heightAt(x + 2, z) - heightAt(x - 2, z), heightAt(x, z + 2) - heightAt(x, z - 2)) / 4; }

export function buildTerrain(b) {
  buildHeights(); const g = G.geo(); g.moss = []; g.glow = []; const id = new Int32Array(N * N).fill(-1), rock = G.geo(); rock.moss = []; const rid = new Int32Array(N * N).fill(-1);
  const P = o => { const i = o % N, j = (o - i) / N, x = -HALF + i * S, z = -HALF + j * S, e = rimIn(x, z), dip = e < 7 ? (1 - e / 7) ** 2 * 3 : 0; return [x, H[o] - dip, z]; }, Nn = o => { const i = o % N, j = (o - i) / N, a = H[Math.max(o - 1, j * N)], c = H[Math.min(o + 1, j * N + N - 1)], d = H[j ? o - N : o], e = H[j < N - 1 ? o + N : o], l = Math.hypot(a - c, 2 * S, d - e); return [(a - c) / l, 2 * S / l, (d - e) / l]; };
  const put = (o, st) => { const [gg, ids] = st ? [rock, rid] : [g, id]; if (ids[o] < 0) { const p = P(o); ids[o] = G.vert(gg, p, Nn(o), p[0], p[2]); gg.moss.push(st ? 1 : 0); if (!st) gg.glow.push(0); } return ids[o]; };
  for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) { const o = i + j * N, x = -HALF + (i + .5) * S, z = -HALF + (j + .5) * S; if (rimIn(x, z) < -1.5 || lakeSd(x, z) < -16) continue; const hs = [H[o], H[o + 1], H[o + N], H[o + N + 1]], st = (Math.max(...hs) - Math.min(...hs)) / S > .92, q = [o, o + 1, o + N + 1, o + N].map(k => put(k, st)), gg = st ? rock : g; if (Math.abs(hs[0] - hs[3]) < Math.abs(hs[1] - hs[2])) gg.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); else gg.i.push(q[0], q[1], q[3], q[1], q[2], q[3]); }
  G.orient(g); G.orient(rock); b.add('dirt', g, {}); if (rock.i.length) b.add('rock', rock, { moss: 1 });
}
export function buildCliffs(b, cell = 5) {
  buildHeights(); const top = 78, bot = -92;
  const f = (x, y, z) => {
    let e = -rimIn(x, z); if (e > 34) return e * .6; const h = heightAt(clamp(x, -HALF, HALF), clamp(z, -HALF, HALF)) - 1.0, dp = clamp((h - y) / 60, 0, 1), k = smooth(0, .12, dp);
    if (e < -34) return Math.max(y - h, e * .5);
    const w = fbm3(x * .022, y * .012, z * .022, 4, 21), col = Math.abs(fbm3(x * .055, y * .008, z * .055, 3, 23)) * 2 - .5, st = Math.sin(y * .42 + w * 7) * .9 + Math.sin(y * .17 + w * 4) * 1.6; const fall = smooth(74, 50, Math.abs(x)) * smooth(150, 200, z);
    e += k * (-w * 15 * (1 - fall * .75) + col * 7 * (1 - fall * .6) - st * (1 - fall * .5) + 3 * fall) + smooth(-20, -80, y) * (7 - 16 * Math.max(0, w)); return Math.max(y - h, e * .72);
  };
  const g = G.surfaceNets(f, [-330, bot, -330], [330, top, 330], cell); g.moss = new Array(g.p.length / 3).fill(1); b.add('rock', g, { moss: 1 });
  STACKS.forEach(([x, z, r, t], i) => { const s = i * 3.7, q = (px, py, pz) => { const d = Math.hypot(px, pz), a = fbm3(px * .06 + s, py * .03, pz * .06, 3, i), dn = t - py; const R = r * (.62 + .5 * smooth(0, 14, dn) * .3 + .55 * smooth(8, 90, dn)) * (1 + a * .5) + Math.sin(py * .5 + a * 6) * .6 - r * .3 * Math.exp(-(((dn - 9) / 6) ** 2)); return Math.max((d - R) * .7, py - t - fbm2(px * .1, pz * .1, 2, i) * 1.2); }; b.at([x, 0, z], () => { const gg = G.surfaceNets(q, [-r * 2, -92, -r * 2], [r * 2, t + 5, r * 2], 2.6); b.add('rock', gg, { moss: 1 }); }); });
}
/** Lake surface with depth per vertex; ends in a smooth lip over the falls. */
export function lakeGeometry() {
  const s = 3, pos = [], dep = [], idx = [], X0 = -108, X1 = 108, Z0 = 6, Z1 = LAKE.lip + 3, nx = Math.round((X1 - X0) / s), nz = Math.round((Z1 - Z0) / s), id = {};
  const v = (i, j) => { const k = i + j * 1000; if (id[k] === undefined) { const x = X0 + i * s, z = Z0 + j * s; id[k] = pos.length / 3; pos.push(x, 0, z); dep.push(clamp(-heightAt(x, z), -2, 9)); } return id[k]; };
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = X0 + (i + .5) * s, z = Z0 + (j + .5) * s; if (lakeSd(x, z) > 6 || (z > 160 && Math.abs(x) > LAKE.channel + 9)) continue; const a = v(i, j), c = v(i + 1, j), d = v(i + 1, j + 1), e = v(i, j + 1); idx.push(a, e, d, a, d, c); }
  return { pos, dep, idx };
}
