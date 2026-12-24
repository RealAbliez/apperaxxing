/**
 * SHOT 2, THE CLIMB. What closes the market street and carries the eye out through the top of the frame. Many small lit houses, one behind another, only made confetti in the fog:
 * lamps without walls. So it is one idea now. A single dark house stands end-on across the end of the street, in three set-backs, every storey the same slab and the same columns,
 * most rooms dark, its stair lit on each floor. Behind it one pale blue house and the bright haze it stands against. In front, left and right, the near-black edges of two pairs of
 * houses with balconies, and two thin footbridges from wall to wall. There is no lamp without a wall behind it.
 * The mist lies so thick that at 255 m a wall is as pale as the air behind it, so the two houses at the end are built like a stage set: smaller and nearer, each part drawn at the size
 * it has in the frame at its real distance (255 and 560 m). The lens moves 2.5 m in six seconds, which is far too little to give that away.
 * Plan coordinates: draw inside bent(). D is metres from the lens. Places are given as columns and rows of the 1920 frame at t = 9. Small things at the lens's feet are at the end.
 */
import { EYE } from './bend';
import { Rng } from '../core/rng';
import { strokeText } from '../materials/font';
import { K, MAT, V3, bar, brass, clamp, glow, j, lerp, noise2, paint, plaster, rubber, rust, sheet, v3, wood } from './util';

const F = 2133.3, H0 = 15.6, HOR = 376; // pixels per unit slope at 1920, height of the lens, row of the horizon
/** plan x that lands on a column of the frame at distance D, and the height that lands on a row */
const col = (px: number, D: number) => 0.008 * D + (px - 1270) / F * D, row = (py: number, D: number) => H0 + (HOR - py) / F * D;
/* deep amber: the cold air in front of them adds blue, and anything paler ends up pink */ const ROOM = [['#ff7d20', 6], ['#ff9232', 5], ['#ff6a18', 3], ['#ffb060', 1.5]] as const;
const quad = (k: K, x0: number, x1: number, y0: number, y1: number, z: number) => k.b.quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]);

interface Step { /** right edge in columns, row of its foot and of its roof, storey in pixels, metres it stands back */ n: number; foot: number; roof: number; fh: number; back: number }
interface Front { D: number; left: number; bay: number; steps: Step[]; wall: string; /** what the haze puts on wall, floor edge and dark glass: colour and radiance */ air: string; wallE: number; slabE: number; glassE: number; /** a lit room, and how many of a storey's columns are lit */ room: number; runs: number; seed: string }
/** the pale house in the haze behind: only its floors and columns, storeys lower and dimmer as they climb */
function front(k: K, q: Front) {
  const { b } = k, r = new Rng(q.seed), H = q.steps[0].foot - q.steps[q.steps.length - 1].roof; for (const s of q.steps) { const D = q.D + s.back, z = EYE[1] - D, m = D / F, X = (c: number) => col(q.left + c * q.bay, D), Y = (py: number) => row(py, D), x0 = X(-6), x1 = X(s.n);
    const low = s === q.steps[0] ? 14 : Y(s.foot); b.with(plaster(q.wall, 0.95), () => b.box([(x0 + x1) / 2, (low + Y(s.roof)) / 2, z - 1.5], [x1 - x0, Y(s.roof) - low, 3], { omit: 'zy' })); if (q.wallE) b.with(glow(q.air, 1), () => sheet(b, (u, v) => [lerp(x0, x1, u), lerp(Y(s.foot), Y(s.roof), v), z + 0.02], 1, 6, { aux: (_u, v) => [q.wallE * lerp(1, 0.75, v), 0, 1, 0] }));
    // the roof of a step: a parapet, nothing tidy
    b.with(plaster(q.wall, 0.95), () => b.box([(x0 + x1) / 2, Y(s.roof) + 2 * m, z - 0.1], [x1 - x0 + 2 * m, 5 * m, 0.24]));
    for (let py = s.foot; py > s.roof + 2; py -= s.fh) { const up = clamp((s.foot - py + (q.steps[0].foot - s.foot)) / H), y = Y(py), dim = lerp(1, 0.55, up);
      b.with(plaster(q.wall, 0.95), () => b.box([(x0 + x1) / 2, y, z + 0.08], [x1 - x0 + m, 2.6 * m, 0.2], { omit: 'z' })); for (let c = -6; c < s.n; c++) b.with(glow(q.air, q.slabE * (0.7 + 0.6 * noise2(c * 0.35, py * 0.05, 3)) * lerp(1, 0.75, up)), () => quad(k, X(c), X(c + 1) + 0.01, y - 1.1 * m, y + 1.3 * m, z + 0.19));
      // which columns are lit: one short run on most floors, sometimes two, sometimes none
      const lit = new Map<number, [string, number]>(), n = r.weighted([[0, 2.2], [1, 5], [2, 2]] as const); for (let e = 0; e < Math.round(n * q.runs); e++) { const a = r.int(0, s.n - 1), len = r.int(1, 4), tint: string = r.weighted(ROOM), E = q.room * Math.pow(10, r.range(-0.42, 0.16)) * dim; for (let c = a; c < Math.min(a + len, s.n); c++) lit.set(c, [tint, E * r.range(0.72, 1.1)]); }
      for (let c = -6; c < s.n; c++) { const cx = X(c + 0.5), ww = (X(1) - X(0)) * 0.29, y0 = y + 0.27 * s.fh * m, y1 = y + 0.84 * s.fh * m;
        const L = lit.get(c); if (!L) { b.with(glow(q.air, q.glassE * r.range(0.6, 1.3)), () => quad(k, cx - ww, cx + ww, y0, y1, z + 0.05)); continue; }
        const f = r.next() < 0.45 ? r.range(0.35, 0.65) : 1; b.with(glow(L[0], L[1]), () => quad(k, cx - ww, cx + ww, y0, lerp(y0, y1, f), z + 0.05)); if (f < 1) b.with(glow(L[0], L[1] * 0.28), () => quad(k, cx - ww, cx + ww, lerp(y0, y1, f), y1, z + 0.05));
        b.with(glow(L[0], L[1] * 0.12), () => quad(k, X(c), X(c + 1), y - 1.1 * m, y + 1.3 * m, z + 0.2)); } } } // its light on the floor edge below
}
interface Tier { /** right edge as a column, row of its foot and of its roof, metres it stands back, width of a room in columns */ right: number; foot: number; roof: number; back: number; bay: number }
type Bay = { x0: number; x1: number; kind: 'room' | 'wide' | 'slit' | 'pier' | 'stair' | 'slot' };
/**
 * The house that closes the street: about forty storeys, and it has to look it. So storeys and rooms shrink all the way up, and no two floors are alike: rooms of several widths in stacks,
 * a dark slot from top to bottom, two service floors without windows, dark flats, three wide windows, washing. All sizes are pixels of the 1920 frame.
 */
function tower(k: K, D0: number, left: number, tiers: Tier[], sign: [number, number, number, number]) {
  const { b } = k, r = new Rng('tower'), foot = tiers[0].foot, H = foot - tiers[tiers.length - 1].roof, wall = '#14171a', air = '#6484a0', STAIR = 1240, WIDE: [number, number, string, number][] = [[1172, 262, '#ff8a2c', 2.5], [1276, 226, '#ff8420', 2], [1186, 74, '#ff7d20', 2.6]];
  const warm = [['#ff7d20', 6], ['#ff9232', 3], ['#ff6a18', 3], ['#ff8a2a', 3], ['#e2521a', 1.4]] as const;
  for (const T of tiers) { const D = D0 + T.back, z = EYE[1] - D, m = D / F, X = (px: number) => col(px, D), Y = (py: number) => row(py, D), low = T === tiers[0] ? 14 : Y(T.foot), x0 = X(left - 40), x1 = X(T.right);
    const pane = (px0: number, px1: number, py0: number, py1: number, tint: string, E: number, dz = 0.05) => b.with(glow(tint, E), () => quad(k, X(px0), X(px1), Y(py0), Y(py1), z + dz)); // py0 is the lower row
    b.with(plaster(wall, 0.95), () => { b.box([(x0 + x1) / 2, (low + Y(T.roof)) / 2, z - 1.5], [x1 - x0, Y(T.roof) - low, 3], { omit: 'zy' }); b.box([(x0 + x1) / 2, Y(T.roof) + 2 * m, z - 0.1], [x1 - x0 + 2 * m, 4 * m, 0.24]); });
    // the stacks: what is behind each column of windows stays the same all the way up a tier
    const bays: Bay[] = []; for (let x = left - 40; x < T.right - 3;) { const q = r.next(), near = Math.abs(x + T.bay * 0.4 - STAIR) < T.bay * 0.75 && T.right > STAIR + 20, slot = Math.abs(x - 1204) < T.bay * 0.5, kind: Bay['kind'] = near && !bays.some(a => a.kind === 'stair') ? 'stair' : slot && !bays.some(a => a.kind === 'slot') ? 'slot' : q < 0.55 ? 'room' : q < 0.72 ? 'wide' : q < 0.87 ? 'slit' : 'pier', w = T.bay * { room: 1, wide: 1.75, slit: 0.6, pier: 0.5, stair: 0.85, slot: 0.5 }[kind]; bays.push({ x0: x, x1: Math.min(x + w, T.right), kind }); x += w; }
    for (let py = T.foot, f = 0; py > T.roof + 5; f++) { const up = clamp((foot - py) / H), fh = lerp(14.5, 7.8, Math.pow(up, 0.75)), top = py - fh, dim = lerp(1, 0.6, up), mid = py - fh / 2, hid = (a: number, c: number) => c > sign[0] - 4 && a < sign[2] + 4 && mid > sign[1] - 5 && mid < sign[3] + 5, service = Math.abs(mid - 212) < fh * 0.6 || Math.abs(mid - 22) < fh * 0.6;
      // the edge of the floor: caught by the haze in places, stained or hidden in others, and gone where the slot runs
      const floor = r.chance(0.16) ? 0.35 : r.range(0.75, 1.15); for (const a of bays) if (a.kind !== 'slot' && !hid(a.x0, a.x1)) pane(a.x0, a.x1 + 0.1, py + 0.9, py - (a.kind === 'wide' ? 1.3 : 0.7), air, 1.9 * floor * (0.35 + 1.1 * noise2(a.x0 * 0.06, py * 0.045, 3)), a.kind === 'wide' ? 0.3 : 0.16);
      if (service) { for (const a of bays) if (!hid(a.x0, a.x1)) pane(a.x0, a.x1, py - fh * 0.35, py - fh * 0.5, air, 0.16); py = top; continue; }
      const dark = r.chance(0.5) ? r.range(left, T.right) : -999, dw = r.range(1.5, 4) * T.bay; let run = 0, tint = '', E = 0;
      for (const a of bays) { const w = a.x1 - a.x0; if (a.kind === 'pier' || a.kind === 'slot' || hid(a.x0, a.x1) || WIDE.some(q => a.x1 > q[0] - 2 && a.x0 < q[0] + T.bay * 2.3 && mid < q[1] + fh / 2 && mid > q[1] - fh / 2)) continue;
        if (a.kind === 'stair') { if (T === tiers[tiers.length - 1]) continue; const s = r.next(); if (s < 0.34) continue; // no bulb on this landing
          const e = r.range(0.35, 1) * dim, t = r.pick(['#ff8a34', '#ff9a48', '#ff7a28']), sh = f % 2 ? 1.3 : -1.1, half = s > 0.82; pane(a.x0 + 1, a.x1 - 1, py - 1.5, top + 1.5, t, 0.85 * e, 0.04); pane(a.x0 + w * 0.22 + sh + (half ? 1.6 : 0), a.x1 - w * 0.22 + sh, mid + fh * r.range(0.12, 0.3), mid - fh * r.range(0.02, 0.2), t, 2.3 * e, 0.06); continue; }
        const slit = a.kind === 'slit', g = slit ? 0.27 : a.kind === 'wide' ? 0.13 : 0.2, wy0 = py - fh * (slit ? 0.48 : 0.26), wy1 = py - fh * 0.82;
        if (run <= 0 && r.chance(0.115)) { run = r.int(1, 3); tint = r.weighted(warm); E = 2.4 * Math.pow(10, r.range(-0.6, 0.08)) * dim; }
        if (run-- > 0 && !(slit && r.chance(0.6))) { const e = E * r.range(0.7, 1.1), c = r.next(), xm = lerp(a.x0 + w * g, a.x1 - w * g, r.range(0.35, 0.7)); if (c < 0.3) { pane(a.x0 + w * g, xm, wy0, wy1, tint, e); pane(xm, a.x1 - w * g, wy0, wy1, tint, e * 0.25); } else if (c < 0.55) { pane(a.x0 + w * g, a.x1 - w * g, wy0, lerp(wy0, wy1, 0.55), tint, e); pane(a.x0 + w * g, a.x1 - w * g, lerp(wy0, wy1, 0.55), wy1, tint, e * 0.3); } else pane(a.x0 + w * g, a.x1 - w * g, wy0, wy1, tint, e); pane(a.x0, a.x1, py + 0.9, py - 0.7, tint, e * 0.1, 0.31); continue; }
        if (Math.abs((a.x0 + a.x1) / 2 - dark) < dw || r.chance(0.12)) continue; // an empty flat: not even the sky in its glass
        pane(a.x0 + w * g, a.x1 - w * g, wy0, wy1, air, 0.6 * r.range(0.4, 1.4)); }
      py = top; }
    for (const [wx, wy, t, E] of WIDE) if (wy < T.foot && wy > T.roof) { const w = T.bay * 2.2, h = 7.5; for (let i = 0; i < 3; i++) pane(wx + i * w / 3 + 0.4, wx + (i + 1) * w / 3 - 0.4, wy + h / 2, wy - h / 2, t, E * [1, 0.72, 0.9][i], 0.07); pane(wx - 2, wx + w + 2, wy + h / 2 + 3, wy + h / 2 + 1, t, E * 0.14, 0.32); }
  }
  // washing on the balconies, a rain pipe in front of the stair, and boxes people have hung outside
  const at = (px: number, py: number, w: number, h: number, tint: string, E: number) => { const T = tiers.find(t => py < t.foot && py > t.roof); if (!T || px + w > T.right) return; const D = D0 + T.back, z = EYE[1] - D + 0.4; b.with(glow(tint, E), () => quad(k, col(px, D), col(px + w, D), row(py + h, D), row(py, D), z)); };
  for (const [px, py] of [[1158, 226], [1214, 246], [1262, 274], [1176, 108], [1254, 96], [1218, 58], [1170, 36], [1284, 206]]) { let x = px; for (let i = r.int(2, 5); i > 0; i--) { const w = r.range(2.2, 4.6); at(x, py + r.range(-0.5, 0.8), w, r.range(4, 7.5), r.pick(['#a9b2b4', '#8f6a58', '#a08a62', '#6f8296', '#b7b1a2']), r.range(0.5, 1.05)); x += w + r.range(0.6, 2); } }
  for (let i = 0; i < 15; i++) at(r.range(1150, 1300), r.range(5, 300), r.range(3, 6), r.range(3, 5), '#0c0e10', 0.02);
  { const m = D0 / F, z = EYE[1] - D0 + 0.45; b.with(paint('#0e1113', 0.95, { flags: 1 }), () => b.box([col(1246.5, D0), (row(foot, D0) + row(110, D0)) / 2, z], [2.2 * m, row(110, D0) - row(foot, D0), 0.1])); }
}
/** LOW RENT / HIGH WATER, on a black board bolted across the front of that house. a = left, top, right, bottom in the frame */
function board(k: K, D: number, a: [number, number, number, number]) {
  const { b } = k, z = EYE[1] - D + 0.42, m = D / F, [x0, x1] = [col(a[0], D), col(a[2], D)], [y0, y1] = [row(a[3], D), row(a[1], D)], cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  b.with(paint('#08090a', 0.6, { flags: 1 }), () => b.box([cx, cy, z - 0.13], [x1 - x0, y1 - y0, 0.26])); b.with(paint('#23272a', 0.9), () => { for (const [x, y, w, h] of [[cx, y0, x1 - x0, 1.8 * m], [cx, y1, x1 - x0, 1.8 * m], [x0, cy, 1.8 * m, y1 - y0], [x1, cy, 1.8 * m, y1 - y0]]) b.box([x, y, z + 0.04], [w + m, h, 0.14]); for (const x of [0.15, 0.5, 0.85]) bar(b, [lerp(x0, x1, x), y1, z - 0.2], [lerp(x0, x1, x), y1 + 17 * m, z - 0.4], 0.08, 0.08); });
  const rows: [string, number][] = [['LOW RENT', 0.73], ['HIGH WATER', 0.27]], W = x1 - x0 - 21 * m, one = strokeText('HIGH WATER', { font: 'condensed', height: 1, outlines: false }).width, h = Math.min(W / one, (y1 - y0) * 0.37);
  for (const [t, v] of rows) { const S = strokeText(t, { font: 'condensed', height: h, align: 'left', outlines: false }), X0 = x0 + 15 * m, Y0 = lerp(y0, y1, v) - h / 2, g = h * 0.075; b.with(glow('#ff9a30', t[0] === 'L' ? 1.7 : 2), () => { for (const l of S.polylines) { const P2 = l.closed ? [...l.pts, l.pts[0]] : l.pts; for (let i = 0; i + 1 < P2.length; i++) { const [ax, ay] = P2[i], [bx, by] = P2[i + 1], L = Math.hypot(bx - ax, by - ay); if (L < 1e-5) continue; const ux = (bx - ax) / L * g, uy = (by - ay) / L * g; b.quad([X0 + ax - ux * 0.6 + uy, Y0 + ay - uy * 0.6 - ux, z + 0.06], [X0 + bx + ux * 0.6 + uy, Y0 + by + uy * 0.6 - ux, z + 0.06], [X0 + bx + ux * 0.6 - uy, Y0 + by + uy * 0.6 + ux, z + 0.06], [X0 + ax - ux * 0.6 - uy, Y0 + ay - uy * 0.6 + ux, z + 0.06]); } } }); }
}

interface Lean { D: number; /** x of the house wall and of the inner edge */ wall: number; xi: number; y0: number; fh: number; /** how far its balconies reach over the street */ out: number; /** the few floors with a light on */ lit: number[] }
/** a house at the mouth of the gap: a near-black upright, known by the ladder of its balconies */
function edge(k: K, t: Lean) {
  const { b } = k, r = new Rng('edge' + t.D), sd = Math.sign(t.wall), z0 = EYE[1] - t.D, px = F / t.D, top = H0 + 0.2 * t.D + 4, far = t.wall + sd * 1.6, w = Math.abs(far - t.xi), cx = (far + t.xi) / 2, g = Math.max(0.045, 1.7 / px), iron = paint('#121517', 0.9, { flags: 1 }), X = (u: number) => t.xi - sd * u; // u metres out over the street
  b.with(iron, () => { for (const z of [z0 - 0.4, z0 - 4]) bar(b, [t.wall + sd * 0.2, t.y0 - 2.4, z], [lerp(t.wall, t.xi, 0.8), t.y0 + 0.1, z], 0.18, 0.18); }); b.with(plaster('#1b1e20', 0.95), () => b.box([cx, (t.y0 + top) / 2, z0 - 3.5], [w, top - t.y0, 7], { omit: 'z' }));
  for (let y = t.y0, f = 0; y < top; y += t.fh, f++) { b.with(plaster('#2a2d2f', 0.95), () => b.box([cx, y + 0.07, z0 + 0.08], [w + 0.04, 0.17, 0.3], { omit: 'z' }));
    const nb = Math.max(1, Math.round(w / 1.25)); for (let i = 0; i < nb; i++) { const c = X(-(i + 0.5) * w / nb), on = i === 0 && t.lit.includes(f), wy = y + 0.85, wh = 1.25, ww = 0.36; b.with(iron, () => { quad(k, c - ww - 0.08, c + ww + 0.08, wy - 0.08, wy + wh + 0.08, z0 + 0.012); }); if (on) { b.with(glow('#ff9a40', 1.5), () => quad(k, c - ww, c + ww, wy, wy + wh * 0.6, z0 + 0.02)); b.with(glow('#ff9a40', 0.4), () => quad(k, c - ww, c + ww, wy + wh * 0.6, wy + wh, z0 + 0.02)); } else b.with(paint('#1a2126', 0.3, { mat: MAT.blackGlass }), () => quad(k, c - ww, c + ww, wy, wy + wh, z0 + 0.02)); b.with(iron, () => { b.box([c, wy + wh / 2, z0 + 0.04], [g, wh, 0.03], { omit: 'z' }); b.box([c, wy - 0.06, z0 + 0.08], [ww * 2 + 0.2, 0.06, 0.16], { omit: 'z' }); }); }
    if (r.chance(0.2)) continue; const o = t.out * r.range(0.82, 1.12), dp = r.range(1.9, 2.8), za = z0 - 0.1, kind = r.next(); b.with(plaster('#232628', 0.95), () => b.box([X(o / 2 - 0.05), y + 0.07, za - dp / 2], [o + 0.1, 0.15, dp])); b.with(iron, () => bar(b, [X(0.02), y - 0.75, za - 0.1], [X(o * 0.85), y, za - 0.1], 0.07, 0.07));
    if (kind < 0.18) { b.with(paint(r.pick(['#1d2a2a', '#2a201d', '#24282b']), 0.95, { mat: MAT.corrugated }), () => b.box([X(o / 2), y + t.fh * 0.48, za - dp / 2], [o, t.fh * 0.86, dp - 0.1], { omit: 'z' })); continue; } // boxed in
    b.with(iron, () => { b.box([X(o / 2), y + 1.08, za], [o, 0.07, 0.07]); b.box([X(o), y + 1.08, za - dp / 2], [0.07, 0.07, dp]); b.box([X(o - 0.03), y + 0.6, za], [0.08, 1.05, 0.08]); if (kind < 0.62) { const n = Math.max(3, Math.round(o / 0.17)); for (let i = 1; i < n; i++) b.box([X(i * o / n), y + 0.6, za], [g * 0.8, 1, 0.03], { omit: 'z' }); } });
    if (kind >= 0.62) b.with(kind < 0.82 ? paint(r.pick(['#26343a', '#3a2620', '#2c2f2c']), 0.95, { mat: MAT.corrugated }) : { cls: 'surface', mat: MAT.tarp, tint: r.pick(['#4a4236', '#2f3f42', '#4a2c26']), grime: 0.95 }, () => { const q = r.range(0.7, 0.92); quad(k, Math.min(X(0.03), X(o)), Math.max(X(0.03), X(o)), y + 0.15, y + 0.15 + q, za + 0.05); });
    if (r.chance(0.4)) b.with({ cls: 'surface', mat: MAT.fabric, tint: r.pick(['#5a5548', '#39474c', '#54302a', '#44443e']), grime: 0.9 }, () => { const u = r.range(0.2, 0.45) * o, ww = r.range(0.35, 0.6), l = r.range(0.6, 1.0); sheet(b, (a, v) => [X(u) + (a - 0.5) * ww, y + 2.15 - l * (1 - v) + 0.03 * Math.sin(a * 6), za + 0.1 + 0.05 * noise2(a * 4, v * 3, f)], 4, 4, { both: true }); });
  }
}
/** a footbridge one person wide: a sagging deck on two stringers, a rail, and at each end two raking struts and a doorway in the wall it comes from */
function walk(k: K, A: V3, B: V3, lit: -1 | 1) {
  const { b } = k, r = new Rng('walk' + A[2].toFixed(1)), n = 12, D = EYE[1] - A[2], g = Math.max(0.05, 1.9 * D / F), at = (t: number, y = 0, z = 0): V3 => { const p = v3.lerp(A, B, t); return [p[0], p[1] + y - 0.75 * t * (1 - t), p[2] + z]; }, line = (y: number, z: number) => Array.from({ length: n + 1 }, (_, i) => at(i / n, y, z)), ink = paint('#101315', 0.9, { flags: 1 });
  b.with(ink, () => { for (const z of [0.6, -0.6]) { b.tube(line(-0.08, z), Math.max(0.06, g), 5); b.tube(line(1.02, z), g * 0.62, 5); for (let i = 0; i <= n; i++) { const p = at(i / n, 0.46, z); b.box(p, [g, 1.12, g]); } } }); b.with(wood('#3a3128', 0.95), () => { for (let i = 0; i < 24; i++) if (!r.chance(0.05)) { const p = at((i + 0.5) / 24, 0.02, 0); b.box(p, [Math.abs(B[0] - A[0]) / 24 - 0.03, 0.05, 1.4 + j(r, 0.08)]); } });
  b.with({ cls: 'surface', mat: MAT.tarp, tint: '#3a3f3c', grime: 0.95 }, () => { const i0 = r.int(3, 6); for (const i of [i0, i0 + 1]) { const p = at(i / n, 0.12, 0.66), q = at((i + 1) / n, 0.12, 0.66); b.quad(p, q, [q[0], q[1] + 0.8, q[2]], [p[0], p[1] + 0.84, p[2]]); } });
  for (const [p, s] of [[A, -1], [B, 1]] as [V3, -1 | 1][]) { const x = p[0]; b.with(ink, () => { for (const z of [0.55, -0.5]) bar(b, [x, p[1] - 1.7, p[2] + z], [x - s * 1.5, p[1] - 0.22, p[2] + z], g * 1.3, g * 1.3); b.box([x + s * 0.2, p[1] - 0.1, p[2]], [1.5, 0.22, 1.7]); b.box([x + s * 0.55, p[1] + 1.0, p[2] - 0.72], [1.05, 2.25, 0.08]); }); b.with(s === lit ? glow('#ff9a40', 1.7) : paint('#1c2226', 0.9), () => quad(k, x + s * 0.55 - 0.36, x + s * 0.55 + 0.36, p[1] + 0.05, p[1] + 1.85, p[2] - 0.66)); }
}
export function climb(k: K) {
  const { b } = k, SIGN: [number, number, number, number] = [1184, 124, 1319, 198];
  // the haze everything stands against: brightest low down, where the market's light hangs in it, ink again at the top of the frame
  b.with(glow('#7f9db4', 1), () => sheet(b, (u, v) => [col(lerp(960, 1560, u), 900), row(lerp(420, -110, v), 900), EYE[1] - 900], 8, 10, { aux: (u, v) => [lerp(1.7, 0.42, clamp(v * 1.15)) * (0.55 + 0.45 * Math.sin(Math.PI * clamp(u))), 0, 1, 0] }));
  front(k, { D: 200, left: 1232, bay: 10, seed: 'pale', wall: '#4c5a66', air: '#6f90aa', wallE: 0.44, slabE: 1.9, glassE: 0.1, room: 3, runs: 0.55, steps: [{ n: 12, foot: 392, roof: 26, fh: 10.4, back: 0 }, { n: 9, foot: 26, roof: -90, fh: 9, back: 8 }] });
  tower(k, 88, 1128, [{ right: 1308, foot: 392, roof: 104, back: 0, bay: 11.5 }, { right: 1278, foot: 104, roof: 46, back: 2.2, bay: 9.8 }, { right: 1248, foot: 46, roof: -80, back: 4.4, bay: 8.6 }], SIGN);
  board(k, 88, SIGN);
  b.with(paint('#0f1214', 0.95), () => { const m = 88 / F, z = EYE[1] - 89; for (const [px, py, w, h] of [[1295, 104, 15, 15], [1264, 46, 11, 12]]) { const x = col(px, 89), y = row(py, 89); b.cyl([x, y + 6 * m, z], [x, y + (6 + h) * m, z], w / 2 * m, w / 2 * m, 14, { caps: true }); b.lathe([x, y + (6 + h) * m, z], [0, 1, 0], [[w * 0.56 * m, 0], [0.01, 4 * m]], 14); for (const s of [-1, 1]) b.box([x + s * w * 0.38 * m, y + 3 * m, z], [1.6 * m, 8 * m, 0.15]); } for (const [px, py, h] of [[1281, 104, 34], [1254, 46, 30]]) b.box([col(px, 89), row(py - h / 2, 89), z], [2.2 * m, h * m, 0.12]); });
  edge(k, { D: 80, wall: -4.3, xi: col(1168, 80), y0: 20.8, fh: 2.65, out: 0.95, lit: [2, 5] }); edge(k, { D: 82, wall: 4.4, xi: col(1360, 82), y0: 21.4, fh: 2.7, out: 0.95, lit: [1, 6] });
  edge(k, { D: 62, wall: -4.4, xi: col(1152, 62), y0: 21.4, fh: 2.65, out: 1.15, lit: [1] }); edge(k, { D: 66, wall: 4.5, xi: col(1388, 66), y0: 20.6, fh: 2.7, out: 1.0, lit: [2] });
  walk(k, [col(1166, 79), row(88, 79), EYE[1] - 79], [col(1362, 79), row(76, 79), EYE[1] - 79], -1); walk(k, [col(1146, 61), row(246, 61), EYE[1] - 61], [col(1392, 61), row(254, 61), EYE[1] - 61], 1);
}

/** one stroke of chalk: a ribbon that thickens, skips over the grain and thins where the rain has been */
function chalk(k: K, text: string, x: number, y: number, h: number, wash: (x: number, y: number) => number, o: { slope?: number; font?: 'gothic' | 'neon' } = {}) {
  const { b } = k, r = new Rng('chalk' + text + x), S = strokeText(text, { font: o.font ?? 'neon', height: h, align: 'left', outlines: false }), gl = S.glyphs.map(() => [j(r, h * 0.07), j(r, 0.08), r.range(0.9, 1.08)]);
  for (const l of S.polylines) { const g = gl[l.glyph], G = S.glyphs[l.glyph], P2 = l.pts.map(([a, c]): [number, number] => { const u = a - G.x, v = c * g[2]; return [x + G.x + u + v * (0.12 + g[1]), y + v + g[0] + (G.x + u) * (o.slope ?? 0)]; }); if (l.closed) P2.push(P2[0]);
    for (let i = 0; i + 1 < P2.length; i++) { const [ax, ay] = P2[i], [cx, cy] = P2[i + 1], L = Math.hypot(cx - ax, cy - ay), n = L < 1e-5 ? 0 : Math.max(1, Math.round(L / 0.009)); for (let q = 0; q < n; q++) { const p0 = q / n, p1 = (q + 1.15) / n, mx = lerp(ax, cx, (q + 0.5) / n), my = lerp(ay, cy, (q + 0.5) / n), W = wash(mx, my), g2 = noise2(mx * 170, my * 170, 7); if (g2 * 0.75 + 0.3 < W) continue; const e = h * lerp(0.076, 0.04, W) * (0.75 + 0.5 * noise2(mx * 60, my * 60, 3)), nx = -(cy - ay) / (L || 1) * e, ny = (cx - ax) / (L || 1) * e, a: V3 = [lerp(ax, cx, p0), lerp(ay, cy, p0), 0], c: V3 = [lerp(ax, cx, p1), lerp(ay, cy, p1), 0], t = clamp(1 - W * 0.85); b.with({ cls: 'surface', mat: MAT.paper, tint: `#${[0x5c + t * 0x98, 0x5e + t * 0x92, 0x58 + t * 0x86].map(v => Math.round(v).toString(16).padStart(2, '0')).join('')}`, grime: 0.1, flags: 1 }, () => b.quad([a[0] - nx, a[1] - ny, 0], [c[0] - nx, c[1] - ny, 0], [c[0] + nx, c[1] + ny, 0], [a[0] + nx, a[1] + ny, 0])); } } }
}
/** the noodle boat's menu: a leaf hung over the front of the old A-board, chalked this afternoon and rained on since. p = the A-board's place, yaw its heading */
export function menuLeaf(k: K, p: V3, yaw: number) {
  const { b } = k, W = 0.58, H = 0.93; b.at(p, () => b.at([0, 0, 0.2], () => {
    b.with(wood('#4a3728', 0.9), () => { for (const s of [-1, 1]) b.at([s * (W / 2 - 0.02), H / 2 + 0.03, 0], () => b.box([0, 0, 0], [0.045, H, 0.03], { bevel: 0.006 }), 0, 0, s * 0.006); b.at([0, H, 0.002], () => b.box([0, 0, 0], [W + 0.03, 0.05, 0.034], { bevel: 0.007 }), 0, 0, 0.012); b.box([0, 0.13, 0.002], [W, 0.045, 0.032], { bevel: 0.006 }); });
    b.with(paint('#171c1a', 0.55, { flags: 1 }), () => b.box([0, H * 0.555, 0], [W - 0.05, H * 0.82, 0.012]));
    b.at([-W / 2 + 0.05, 0, 0.0085], () => { // rain comes in from the right and from below: the last lines are going
      const wash = (x: number, y: number) => clamp(0.8 * clamp((0.40 - y) / 0.42) + 0.42 * clamp((x - 0.27) / 0.3) * (0.3 + noise2(x * 9, y * 2.2, 21)) + 0.7 * clamp((noise2(x * 24, y * 1.3, 5) - 0.6) * 4) - 0.12);
      chalk(k, 'LOWTIDE', 0.012, 0.79, 0.083, wash, { slope: 0.03 }); chalk(k, 'BROTH', 0.04, 0.665, 0.088, wash, { slope: 0.015 }); chalk(k, '9', 0.405, 0.672, 0.09, wash);
      chalk(k, 'EEL', 0.02, 0.535, 0.078, wash, { slope: -0.02 }); chalk(k, '14', 0.36, 0.525, 0.08, wash); chalk(k, 'KELP', 0.028, 0.41, 0.074, wash, { slope: 0.025 }); chalk(k, '6', 0.40, 0.418, 0.076, wash); chalk(k, 'EGG', 0.018, 0.285, 0.076, wash); chalk(k, '3', 0.385, 0.28, 0.074, wash);
      for (let i = 0; i < 5; i++) chalk(k, '-', 0.03 + i * 0.085, 0.615, 0.07, wash, { slope: 0.04 }); // underlined, by hand
      const r = new Rng('chalk-runs'); for (let i = 0; i < 26; i++) { const x = r.range(0.02, 0.47), y = r.range(0.25, 0.74), l = r.range(0.05, 0.26), w = r.range(0.004, 0.017); b.with({ cls: 'surface', mat: MAT.paper, tint: r.pick(['#262c29', '#2c322e', '#343a35']), grime: 0.1, flags: 1 }, () => b.quad([x + j(r, 0.004), y - l, -0.001], [x + w * 0.5, y - l, -0.001], [x + w, y, -0.001], [x, y, -0.001])); } });
    b.with(steel2, () => { for (const s of [-1, 1]) b.box([s * 0.16, H + 0.01, -0.03], [0.03, 0.02, 0.1], { bevel: 0.004 }); });
  }, 0, -0.19), yaw);
}
const steel2 = rust(0.8, '#5a4a40');
/** loops thrown over the tidy coil: kinked, slack, muddy, an end with a brass nozzle, and a wet sack across it */
export function wornHose(k: K, p: V3) {
  const { b } = k, r = new Rng('hose'); b.at(p, () => {
    for (let l = 0; l < 4; l++) { const R = 0.235 + l * 0.034 + j(r, 0.02), ph = r.next() * 6.28, ex = r.range(1.0, 1.28), ox = j(r, 0.05), oz = j(r, 0.05), kink = r.range(0.5, 5.5), y0 = 0.05 + (3 - l) * 0.022, Q: V3[] = []; const n = 40, turn = l === 3 ? 5.2 : 6.7; for (let i = 0; i <= n; i++) { const a = ph + i / n * turn, dk = Math.exp(-(((i / n * turn - kink) / 0.22) ** 2)), q = R * (1 + 0.09 * Math.sin(a * 2 + l) + 0.05 * Math.sin(a * 3.7 + l * 2)) * (1 - 0.16 * dk); Q.push([ox + Math.cos(a) * q * ex, Math.max(0.018, y0 + 0.02 * Math.sin(a * 2.3 + l * 1.7) + 0.035 * dk - (l === 3 ? 0.05 * i / n : 0)), oz + Math.sin(a) * q]); }
      if (l === 3) { const e = Q[n], t = v3.norm(v3.sub(e, Q[n - 1])); for (let i = 1; i <= 7; i++) Q.push([e[0] + t[0] * i * 0.1 + 0.05 * Math.sin(i * 1.1), 0.017, e[2] + t[2] * i * 0.1 + 0.06 * Math.sin(i * 0.8 + 1)]); const a = Q[Q.length - 1], c = v3.norm(v3.sub(a, Q[Q.length - 2])); b.with(brass(0.8), () => b.tube([a, v3.add(a, v3.mul(c, 0.05)), v3.add(a, v3.mul(c, 0.13))], q => lerp(0.022, 0.011, q), 8, { caps: true })); }
      b.with(rubber(0.9, r.pick(['#2c352c', '#333226', '#262c28'])), () => b.tube(Q, 0.0165, 7, { caps: true })); }
    b.with({ cls: 'surface', mat: MAT.fabric, tint: '#4a4234', grime: 0.95, flags: 2 }, () => b.at([-0.13, 0, 0.06], () => sheet(b, (u, v) => { const x = (u - 0.5) * 0.44, z = (0.5 - v) * 0.36, e = Math.min(u, 1 - u, v, 1 - v), over = Math.exp(-(((Math.hypot(x + 0.02, z - 0.02) - 0.16) / 0.13) ** 2)); return [x + 0.03 * noise2(v * 5, u * 2, 3), 0.008 + 0.125 * over * clamp(e * 7 + 0.15) + 0.022 * noise2(u * 7, v * 6, 9), z + 0.03 * noise2(u * 4, v * 3, 8)]; }, 18, 14, { both: true }), 0.5));
  });
}
