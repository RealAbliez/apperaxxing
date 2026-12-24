/**
 * THE WOUNDS OF THE TETHER FOR SHOT 5, three to four and a half kilometres away. One pixel is about two metres there: windows, rails and lamps at their true size become glitter.
 * So everything here is drawn in pixels of the 1920 frame: level storeys (people do not live on a slope) behind curved ribs, a dark back wall, and light in a few pools with a shape:
 * a hall with columns, a row of doors, a stair, a tram stop. The light on walls and floors is painted into the glow material, so it has no noise and no small parts.
 */
import type { Tear } from '../layout/tether';
import { SHOTS } from '../layout/shots';
import { Rng, smoothstep } from '../core/rng';
import { D2R, LAY, PITCH, R, SHEAR, W, fr, outline, skinR } from './tether';
import { K, V3, bar, clamp, conc, glow, j, lerp, light, noise2, rubber, rust, sheet, skinMat, steel, v3 } from './util';

type Kind = 'hall' | 'doors' | 'door' | 'stair' | 'room' | 'stop';
/** u, w: place in the opening, -1..1 along the cable and across it (up). px: width in pixels */
interface Pool { kind: Kind; u: number; w: number; px: number; E: number }
const WARM = '#ffc078', HOT = '#ffce92', DEEP = '#ffb46c'; // the glow material squares these: they come out as amber, not cream
/** the three great wounds, each with its own life. All of it stays dimmer than the whale and the title */
const PLAN: Record<number, Pool[]> = {
  6: [{ kind: 'stop', u: 0.02, w: -0.22, px: 22, E: 1.95 }, { kind: 'doors', u: -0.16, w: 0.5, px: 15, E: 1.24 }, { kind: 'stair', u: 0.62, w: 0.12, px: 6, E: 0.72 }], // the tram stop
  8: [{ kind: 'door', u: 0.12, w: 0.02, px: 4, E: 1.63 }], // nearly everyone has left: one door
  17: [{ kind: 'hall', u: 0.16, w: -0.12, px: 27, E: 1.37 }, { kind: 'room', u: -0.62, w: 0.3, px: 5, E: 0.65 }], // long and low: an arcade
};
/** lv: how much every storey glows by itself, the light the floor edges stand against. h, th: storey and slab in pixels */
const STY: Record<number, { lv: number; h: number; th: number }> = { 6: { lv: 0.6, h: 6.2, th: 2.1 }, 8: { lv: 0.039, h: 6.6, th: 2.1 }, 17: { lv: 0.55, h: 5.4, th: 1.9 } }, SMALL = { lv: 0.085, h: 6.6, th: 2.1 };
/** the smaller ones that are awake */
const MINOR: Record<number, Pool[]> = { 2: [{ kind: 'doors', u: 0.1, w: 0.05, px: 11, E: 0.5 }], 4: [{ kind: 'room', u: -0.2, w: 0.1, px: 5, E: 0.5 }], 20: [{ kind: 'stair', u: 0.1, w: 0, px: 6, E: 0.55 }] };

export function wound(k: K, t: Tear, id: number) {
  const { b } = k, r = new Rng('wound' + id), cam = SHOTS[4].camera(29.5).pos as V3, L = t.s1 - t.s0, mid = (t.s0 + t.s1) / 2, am = (t.a0 + t.a1) / 2, main = id in PLAN, f0 = fr(mid), P = (s: number, d: number, rr: number): V3 => W(s, Math.cos(d * D2R) * rr, Math.sin(d * D2R) * rr);
  const o0 = P(mid, am, R), view = v3.norm(v3.sub(cam, o0)), px = v3.len(v3.sub(cam, o0)) / 2133.3, per = (d: V3) => px / Math.max(0.35, Math.sqrt(1 - v3.dot(d, view) ** 2)); // metres that make one pixel, along d
  // ---- the hole itself: a dark apron, the skin's thickness, and a few large folds of torn skin
  const N = 56, e = Array.from({ length: N + 1 }, (_, i) => outline(t, (i % N) / N)), a = Array.from({ length: N + 1 }, (_, i) => outline(t, (i % N) / N, 7));
  b.with(skinMat(0.75, '#26292b'), () => sheet(b, (u, v) => { const i = Math.round(u * N), s = lerp(a[i][0], e[i][0], v), d = lerp(a[i][1], e[i][1], v); return P(s, d, skinR(s, d) + 0.3); }, N, 2, { size: [L * 2, 7] }));
  b.with(rust(0.9, '#43352c', { ao: 0.7 }), () => sheet(b, (u, v) => { const q = e[Math.round(u * N)]; return P(q[0], q[1], lerp(skinR(q[0], q[1]) + 0.3, R - 5, v)); }, N, 1, { size: [L * 2, 5] }));
  b.with(skinMat(0.5, '#3b4043', { wear: 0.25 }), () => sheet(b, (u, v) => { const i = Math.round(u * N), q = e[i], l = 0.4 + 15 * Math.pow(noise2((i % N) / N * 9, 4, t.seed + 3), 2.6), c = v * 1.75, dx = q[0] - mid, dd = (q[1] - am) * D2R * R, n = Math.hypot(dx, dd) || 1, aw = (1 - Math.cos(c)) * l * 0.62; return P(q[0] + dx / n * aw, q[1] + dd / n * aw / R / D2R, skinR(q[0], q[1]) + 0.2 + Math.sin(c) * l * 0.62); }, N, 3, { both: true, size: [L * 2, 6] }));
  // the inside of the tube, near black
  b.with(skinMat(0.95, '#17171a', { ao: 0.4 }), () => sheet(b, (u, v) => { const d = lerp(t.a0 - 40 + 360, t.a1 + 40, v); return P(lerp(t.s0 - L * 0.35 - 8, t.s1 + L * 0.35 + 8, u), d, R - 6); }, 8, 16, { size: [L, 90] }));

  // ---- level storeys. phi: how steeply the cable falls; m metres along a floor, Y metres up, both from the middle of the opening
  const phi = Math.asin(clamp(-f0.t[1], -1, 1)), cp = Math.cos(phi), sp = Math.sin(phi), rho = R - 5, y0 = rho * Math.sin(Math.max(t.a0, -78) * D2R), y1 = rho * Math.sin(Math.min(t.a1, 82) * D2R), ym = (y0 + y1) / 2;
  const sy = (m: number, Y: number): [number, number] => [mid - sp * Y + cp * m, ym + cp * Y + sp * m], hdg = v3.norm([f0.t[0], 0, f0.t[2]]), pm = per(hdg), pv = per([0, 1, 0]), sty = STY[id] ?? SMALL, h = sty.h * pv, th = sty.th * pv, dep = 6;
  const at = (m: number, Y: number, inset: number): V3 => { const [s, y] = sy(m, Y); return W(s, Math.sqrt(Math.max(30, rho * rho - y * y)) - inset, y); };
  const span = (Y: number): [number, number] | null => { let lo = 1e9, hi = -1e9; for (let m = -160; m <= 160; m += 2) { const [s, y] = sy(m, Y); if (y > y0 - 5 && y < y1 + 5 && Math.abs(y) < rho - 0.8 && s > t.s0 - L * 0.22 && s < t.s1 + L * 0.22) { lo = Math.min(lo, m); hi = Math.max(hi, m); } } return hi - lo > 6 ? [lo, hi] : null; };
  const half = (Math.abs(sp) * L + cp * (y1 - y0)) / 2 + h, base = -Math.ceil(half / h) * h + (main ? 0.25 : 0.5) * h, floors = Array.from({ length: Math.ceil(half / h) * 2 + 1 }, (_, i) => base + i * h).map(Y => ({ Y, sp: span(Y + 0.4 * h) }));
  const pools = PLAN[id] ?? MINOR[id] ?? (t.kind === 'dark' || t.glow < 0.02 ? [] : [{ kind: r.pick(['room', 'doors'] as const), u: r.range(-0.4, 0.4), w: r.range(-0.3, 0.3), px: 9, E: 0.28 + 0.8 * t.glow }] as Pool[]);
  const lit = pools.map(p => { const y = lerp(y0, y1, p.w / 2 + 0.5), d = Math.asin(clamp(y / rho, -1, 1)) / D2R, s = mid - (d - am) * SHEAR + p.u * L / 2, Y = -sp * (s - mid) + cp * (y - ym), m = cp * (s - mid) + sp * (y - ym), i = clamp(Math.round((Y - base) / h - 0.5), 0, floors.length - 2), tall = p.kind === 'stair' ? 2 : 1; return { ...p, i, m, hw: p.px * pm / 2, tall }; });
  const open = (i: number, m: number) => lit.some(q => q.tall === 2 && i === q.i + 1 && Math.abs(m - q.m) < q.hw + pm * 0.4); // no floor through a two-storey room
  floors.forEach(({ Y, sp: S }, i) => { if (!S) return; const n = Math.max(2, Math.round((S[1] - S[0]) / 7)), M = (q: number) => lerp(S[0], S[1], q / n), dip = (m: number) => 0.8 * (noise2(m / 26, i * 3.1, id + 5) - 0.5) * pv;
    b.with(conc(0.95, '#2c2723', { ao: 0.8 }), () => { const skip = (q: number) => open(i, (M(q) + M(q + 1)) / 2); sheet(b, (u, v) => at(M(u * n), Y + dip(M(u * n)) - th * (1 - v), 0), n, 1, { skip, size: [n * 7, th] }); sheet(b, (u, v) => at(M(u * n), Y + dip(M(u * n)), v * (dep + 1)), n, 1, { skip, size: [n * 7, dep] }); sheet(b, (u, v) => at(M(u * n), Y + dip(M(u * n)) - th, (1 - v) * (dep + 1)), n, 1, { skip, size: [n * 7, dep] }); });
    b.with(conc(0.95, '#241e1a', { ao: 0.6 }), () => sheet(b, (u, v) => at(M(u * n), Y + v * h, dep), n, 1, { size: [n * 7, h] })); });
  // ---- light. pane: a lit shape on the back wall; wash: what it throws on the wall round it and on the floor before it
  const pane = (i: number, m0: number, m1: number, v0: number, v1: number, tint: string, E: (u: number, v: number) => number, off = 0.4, nu = 2, nv = 3) => b.with(glow(tint, 1), () => sheet(b, (u, v) => at(lerp(m0, m1, u), floors[i].Y + lerp(v0, v1, v), dep - off), nu, nv, { aux: (u, v) => [E(u, v), 0, 1, 0] }));
  const g = (x: number) => Math.exp(-x * x), H = h - th;
  // what a storey glows by itself, at metre m and height v
  const own = (i: number, m: number, v: number) => { const S = floors[i].sp; if (!S || !pools.length) return 0; const mc = (S[0] + S[1]) / 2, mh = (S[1] - S[0]) / 2; return sty.lv * (0.5 + 0.8 * smoothstep(0.3, 0.72, noise2(m / 24, i * 2.7, id + 11))) * (1 - 0.7 * smoothstep(0.5, 1, Math.abs(m - mc) / mh)) * (1.15 - 0.7 * v); };
  floors.forEach(({ sp: S }, i) => { if (S && pools.length) pane(i, S[0], S[1], 0, H, DEEP, (u, v) => own(i, lerp(S[0], S[1], u), v), 0.1, Math.max(3, Math.round((S[1] - S[0]) / 9)), 1); });
  for (const q of lit) { if (!floors[q.i]?.sp) continue; const { i, m, hw, E } = q, T = q.tall === 2 ? h + H : H, reach = hw + 4.5 * pm;
    pane(i, m - reach, m + reach, 0, T, DEEP, (u, v) => own(i, m + (u - 0.5) * 2 * reach, v) + E * 0.085 * g(Math.max(0, Math.abs(u - 0.5) * 2 * reach - hw * 0.7) / (2.4 * pm)) * (1.1 - 0.6 * v), 0.2, 10, 2);
    b.with(glow(WARM, 1), () => sheet(b, (u, v) => at(m + (u - 0.5) * 2 * reach, floors[i].Y + 0.45 * pv, v * (dep - 0.5)), 10, 2, { aux: (u, v) => [E * 0.34 * g(Math.max(0, Math.abs(u - 0.5) * 2 * reach - hw * 0.6) / (2 * pm)) * (0.35 + 0.65 * v), 0, 1, 0] }));
    if (q.kind === 'hall') { const c = Math.max(2, Math.round(q.px / 5.2)), cw = 1.3 * pm, w = (2 * hw - cw * (c - 1)) / c; for (let e = 0; e < c; e++) { const m0 = m - hw + e * (w + cw), k0 = 1 - 0.35 * Math.abs((e + 0.5) / c - 0.45) * 2; pane(i, m0, m0 + w, 0, T * 0.94, HOT, (_u, v) => E * k0 * lerp(0.3, 1, g((v - 0.18) / 0.4)), 0.4, 1, 5); } }
    else if (q.kind === 'doors') { const c = Math.max(2, Math.round((q.px + 2.4) / 5.8)), w = 3.3 * pm, st = (2 * hw - w) / Math.max(1, c - 1), lv = [1, 0.5, 0.8, 0.28, 0.9]; for (let e = 0; e < c; e++) { const m0 = m - hw + e * st; pane(i, m0, m0 + w, 0, H * 0.82, e % 2 ? DEEP : WARM, (_u, v) => E * lv[(e + id) % 5] * (1.1 - 0.4 * v), 0.4, 1, 2); } }
    else if (q.kind === 'stair') { pane(i, m - hw, m + hw, 0, T * 0.95, WARM, (_u, v) => E * lerp(0.9, 0.5, v), 0.4, 1, 4); b.with(conc(0.9, '#1f1a17'), () => { bar(b, at(m - hw * 1.05, floors[i].Y + 0.3, dep - 1.4), at(m + hw * 0.95, floors[i].Y + h * 0.95, dep - 1.4), 1.5 * pv, 1); bar(b, at(m + hw * 0.95, floors[i].Y + h * 0.95, dep - 1.4), at(m - hw * 0.9, floors[i].Y + T * 0.98, dep - 1.4), 1.4 * pv, 1); }); }
    else if (q.kind === 'door') { pane(i, m - 1.9 * pm, m + 1.9 * pm, 0, H * 0.95, HOT, (_u, v) => E * (1.1 - 0.45 * v), 0.4, 1, 2); b.with(glow(WARM, 1), () => sheet(b, (u, v) => at(m + (u - 0.5) * lerp(8, 4, v) * pm, floors[i].Y + 0.6 * pv, v * (dep - 0.5)), 4, 2, { aux: (u, v) => [E * 0.4 * Math.sin(Math.PI * clamp(u, 0.03, 0.97)) * (0.3 + 0.7 * v), 0, 1, 0] })); }
    else if (q.kind === 'room') pane(i, m - 2.2 * pm, m + 2.2 * pm, 0.1 * H, H * 0.85, WARM, (_u, v) => E * (1.1 - 0.4 * v), 0.4, 1, 2);
    else { // tram stop: a platform out over the edge, a canopy on posts, the lit screen behind the people who wait
      const Y = floors[i].Y, out = -6.5, slab = (y: number, hh: number, m0: number, m1: number) => b.with(conc(0.9, '#2b2826'), () => { sheet(b, (u, v) => at(lerp(m0, m1, u), y - hh * (1 - v), out), 3, 1); sheet(b, (u, v) => at(lerp(m0, m1, u), y, lerp(out, 1, v)), 3, 1); sheet(b, (u, v) => at(lerp(m0, m1, u), y - hh, lerp(1, out, v)), 3, 1); }); slab(Y, 1.5 * pv, m - hw * 1.2, m + hw * 1.2); slab(Y + 5 * pv, 1.2 * pv, m - hw, m + hw * 0.95);
      b.with(glow(HOT, 1), () => { for (const [u0, u1, q0] of [[-0.95, -0.36, 0.7], [-0.24, 0.3, 1], [0.42, 0.92, 0.55]]) sheet(b, (u, v) => at(m + lerp(u0, u1, u) * hw, Y + v * 3.7 * pv, -1.5), 1, 3, { aux: (_u, v) => [E * q0 * lerp(1, 0.6, v), 0, 1, 0] }); sheet(b, (u, v) => at(m + (u - 0.5) * 1.9 * hw, Y + 0.3, lerp(out + 0.5, -1.7, v)), 4, 1, { aux: (_u, v) => [E * lerp(0.12, 0.42, v), 0, 1, 0] }); }); }
    if (q.kind === 'hall' || q.kind === 'stop') light(k, at(m, floors[i].Y + H * 0.6, q.kind === 'hall' ? -3 : -9), { color: '#ffb060', power: 700 * E, range: 70, radius: 4, fog: 2.2, name: 'wound' }); }

  // their spill on the thickness of the torn skin: painted, so the lamps can stay weak and the columns dark
  if (lit.length) { const src = lit.map(q => ({ p: at(q.m, floors[q.i].Y + H * 0.5, 0), E: q.E * (q.kind === 'hall' ? 1 : 0.5) })); b.with(glow(DEEP, 1), () => sheet(b, (u, v) => { const q = e[Math.round(u * N)]; return P(q[0] - Math.sign(q[0] - mid) * 0.25, q[1], lerp(skinR(q[0], q[1]) - 0.6, R - 4.6, v)); }, N, 1, { size: [L * 2, 4], aux: (u, v) => { const q = e[Math.round(u * N)], c = P(q[0], q[1], R - 2.5); return [clamp(src.reduce((a, o) => a + o.E * 0.17 * g(v3.len(v3.sub(c, o.p)) / 30), 0), 0, 0.5) * lerp(0.6, 1, v), 0, 1, 0]; } })); }
  // ---- ribs: broad bands round the tube, dark against the rooms. In a large wound one has snapped and stands out
  { const ps = per(f0.t), w = 2.7 * ps, step = 13.5 * ps, n = Math.max(1, Math.round((L * 1.1) / step)), snapped = n > 2 ? 1 + r.int(0, n - 2) : -1, a0 = t.a0 - 12, a1 = t.a1 + 12, M = 14; b.with(rust(0.95, '#33271f'), () => { for (let i = 0; i <= n; i++) { const s = mid + (i - n / 2) * step + j(r, 1.6), gap = lerp(t.a0, t.a1, 0.52), B = (d: number) => i === snapped ? 9 * Math.pow(clamp(1 - (Math.abs(d - gap) - 11) / 20), 2) : 0, rr = (d: number) => R - 1.2 + B(d), cut = (q: number) => i === snapped && Math.abs(lerp(a0, a1, (q + 0.5) / M) - gap) < 11;
    for (const [x0, x1, i0, i1] of [[-w / 2, w / 2, 0, 0], [w / 2, w / 2, 0, -2.6], [-w / 2, -w / 2, -2.6, 0]]) sheet(b, (u, v) => { const d = lerp(a0, a1, v); return P(s - (d - am) * SHEAR * 0.35 + lerp(x0, x1, u), d, rr(d) + lerp(i0, i1, u)); }, 1, M, { skip: (_i, q) => cut(q) }); } }); }
  // ---- the cable's own strands: one still crosses, others have parted and droop over the edge; loose ends hang from the upper lip
  const strand = (d0: number) => { const l = Math.round((d0 / 360 + mid / PITCH) * LAY - 0.5); return (s: number) => ((l + 0.5) / LAY - s / PITCH) * 360; }, big = L > 44;
  b.with(skinMat(0.55, '#454b4f', { wear: 0.12 }), () => { if (big) { const d = strand(lerp(am, t.a1, 0.8)); b.tube(Array.from({ length: 11 }, (_, i) => { const s = lerp(t.s0 - 14, t.s1 + 14, i / 10); return P(s, d(s), R - 2.4 - 1.6 * Math.sin(i / 10 * Math.PI)); }), 1.1 * px, 7); }
    for (const [d0, end, len] of [[lerp(t.a0, am, 0.16), -1, 0.3], [lerp(am, t.a1, 0.5), 1, 0.16], [t.a0 - 2, 1, 0.38]] as const) { if (!big && end < 0) continue; const d = strand(d0), s0 = end < 0 ? t.s0 - 12 : t.s1 + 12, Q: V3[] = []; for (let i = 0; i <= 4; i++) { const s = s0 - end * (12 + L * len) * i / 4; Q.push(P(s, d(s), R - 2.2 + 0.9 * i * i / 4)); } const s4 = s0 - end * (12 + L * len), dn = r.range(10, 17); for (const [ds, dr, dy] of [[4, 3, -dn * 0.25], [6.5, 4.2, -dn * 0.62], [7.2, 4.4, -dn]]) { const p = P(s4 - end * ds, d(s4), R + dr); Q.push([p[0], p[1] + dy, p[2]]); } b.tube(Q, q => px * lerp(1.15, 0.7, smoothstep(0.55, 1, q)), 7, { caps: true }); } });
  for (const [u, l] of (big ? [[-0.55, 0.62], [-0.02, 0.36], [0.42, 0.7]] : [[0.15, 0.5]]) as [number, number][]) { const s = mid - (t.a1 - am) * SHEAR * 0.8 + u * L / 2, d = t.a1 - 2, p = P(s, d, R - 1), o = P(s, d, R + 2.6), len = l * (y1 - y0), sw = j(r, 5); b.with(r.chance(0.5) ? rubber(0.7, '#141516') : steel(0.8, '#4c4b47'), () => b.tube([p, o, [o[0] + f0.t[0] * sw * 0.4, o[1] - len * 0.4, o[2] + f0.t[2] * sw * 0.4], [o[0] + f0.t[0] * sw, o[1] - len * 0.8, o[2] + f0.t[2] * sw], [o[0] + f0.t[0] * sw * 0.5, o[1] - len, o[2] + f0.t[2] * sw * 0.5]], q => px * lerp(0.72, 0.5, q), 6, { caps: true })); }
  // ---- a gangway bolted to the outside leads away from the long wound to a hut with its door open
  if (id === 17) { const d = lerp(t.a0, am, 0.75), s0 = t.s1 - L * 0.12, s1 = t.s1 + 40, A = (u: number, rr: number, dy: number): V3 => { const p = P(lerp(s0, s1, u), d, rr); return [p[0], p[1] + dy, p[2]]; }; b.with(rust(0.9, '#3a2e27'), () => { sheet(b, (u, v) => A(u, R + 5.5, -1.4 * pv * (1 - v)), 6, 1); sheet(b, (u, v) => A(u, lerp(R + 5.5, R, v), 0), 6, 1); });
    b.with(glow(WARM, 1), () => { for (const c of [0.42, 0.72]) sheet(b, (u, v) => A(c + (u - 0.5) * 0.16, lerp(R + 5.3, R + 0.8, v), 0.4), 4, 1, { aux: u => [0.42 * Math.sin(Math.PI * clamp(u, 0.02, 0.98)), 0, 1, 0] }); });
    const q = A(1, R + 2.5, 0); b.at(q, () => { const w = 4.6 * pm, hh = 4.6 * pv; b.with(rust(0.9, '#40352d'), () => { b.box([0, hh / 2, 0], [w * 1.5, hh, 7]); b.box([0, hh + 0.6, 0.6], [w * 1.7, 1.3, 9]); }); b.with(glow(DEEP, 1), () => sheet(b, (u, v) => [(u - 0.75) * 3 * pm, 0.3 + v * 3.4 * pv, 3.7], 1, 3, { aux: (_u, v) => [0.95 * (1 - 0.72 * v), 0, 1, 0] })); }, Math.atan2(f0.side[0], f0.side[2])); }
}
