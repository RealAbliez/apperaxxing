/**
 * SHOT 2, THE CLIMB. Seen down the slot every wall is edge-on and shows no windows, so the canyon read as two storeys and fog. Here the upper floors do what upper floors in a
 * market street do: they lean out over it, house after house, each turning a narrow south face with its lit rooms to the lens. One behind the other, their storeys shrink from a
 * hundred pixels to eight, dimmer and closer with every step, and all of them leave through the top of the frame. Beyond the last house stand towers, with a sliver of night between.
 * Plan coordinates: draw inside bent(). D is metres from the lens. Small things at the lens's feet are at the end of the file.
 */
import { EYE } from './bend';
import { STREET } from '../layout/drop';
import { Rng } from '../core/rng';
import { strokeText } from '../materials/font';
import * as P from './parts';
import { K, MAT, PAINTS, PALETTE, PLASTERS, V3, bar, brass, clamp, conc, glow, j, lerp, light, noise2, paint, plaster, rubber, rust, sheet, v3, wood } from './util';

const F = 2133.3, H0 = 15.6; // pixels per unit slope at 1920, height of the lens
/* deep amber: the cold air in front of them adds blue, and anything paler ends up pink */ const ROOM = [['#ff7d20', 6], ['#ff9232', 5], ['#ff6a18', 3], ['#ffb060', 1.5]] as const;
/** the patch of the 1920 frame behind the HIGH WATER sign: rooms stay dark there so its letters can be read */
const behindSign = (x: number, y: number, D: number) => { const px = 1270 + (x / D - 0.008) * F, v = (y - EYE[1]) / D; return px > 1168 && px < 1356 && v > 0.112 && v < 0.147; };
/** radiance of a room: most are dim, a few burn. `up` 0..1 = how high in the frame */
const room = (r: Rng, up: number, D: number) => (D < 255 ? 2.6 * Math.pow(D / 60, 0.78) : 8 * Math.pow(D / 255, 1.5)) * 2.6 * Math.pow(10, r.range(-0.8, 0.22)) * lerp(1, 0.38, clamp(up));

interface Lean { D: number; /** x of the house wall and of the inner edge */ wall: number; xi: number; y0: number; fh: number }
/** one house's upper floors, stacked by several hands: every few storeys another width, another skin */
function lean(k: K, t: Lean) {
  const { b, r } = k, sd = Math.sign(t.wall), z0 = EYE[1] - t.D, px = F / t.D, top = H0 + 0.27 * t.D + 5, sd0 = r.int(1, 9999); let y = t.y0, seg = 0;
  // what holds it up: two raking struts and a beam
  b.with(rust(0.9, '#4a3a32'), () => { for (const z of [z0 - 0.4, z0 - 4]) bar(b, [t.wall + sd * 0.2, t.y0 - 2.4, z], [lerp(t.wall, t.xi, 0.72), t.y0 + 0.1, z], 0.16, 0.16); bar(b, [t.wall, t.y0 - 0.08, z0 + 0.05], [t.xi, t.y0 - 0.08, z0 + 0.05], 0.16, 0.22); });
  while (y < top) {
    const n = r.int(2, 4), h = n * t.fh, x = t.xi + (seg ? j(r, Math.min(0.4, 5 / px)) : 0), zz = z0 + (seg ? j(r, 0.6) : 0), out = t.wall + sd * 0.8, w = Math.abs(out - x), cx = (x + out) / 2, X = (u: number) => x + sd * u;
    b.with(r.pick([conc(0.95, '#3f403c'), plaster(r.pick(PLASTERS), 0.95), paint(r.pick(PAINTS), 0.95, { mat: MAT.corrugated }), { cls: 'surface', mat: MAT.brick, tint: '#6d5648', grime: 0.9 }]), () => b.box([cx, y + h / 2, zz - 3.5], [w, h - 0.02, 7], { omit: 'z' }));
    for (let f = 0; f < n; f++) {
      const yf = y + f * t.fh, up = (yf - H0) / (0.176 * t.D), nb = Math.max(1, Math.round((w - 0.2) / 1.05)), bw = (w - 0.2) / nb;
      b.with(conc(0.95, '#4a4a45'), () => b.box([cx, yf + 0.06, zz + 0.09], [w + r.range(0.02, 0.22), 0.13, 0.24], { omit: 'z' }));
      for (let i = 0; i < nb; i++) {
        const c = X(0.1 + (i + 0.5) * bw), ww = bw * r.range(0.52, 0.76), wh = r.range(0.95, 1.4), wy = yf + 0.8, on = noise2(yf * 0.21 + sd0, i * 0.8 + t.D, 5) > 0.27 && r.chance(lerp(0.88, 0.62, clamp(up))) && !behindSign(c, wy + 0.6, t.D), E = room(r, up, t.D), col = r.weighted(ROOM as never) as string;
        const q = (a: number, e: number, y0: number, y1: number, z: number) => b.quad([c + a * ww / 2, y0, zz + z], [c + e * ww / 2, y0, zz + z], [c + e * ww / 2, y1, zz + z], [c + a * ww / 2, y1, zz + z]);
        b.with(paint('#101214', 0.9, { ao: 0.4 }), () => q(-1.18, 1.18, wy - 0.07, wy + wh + 0.07, 0.012));
        if (on) b.with(glow('#ff8a40', E * 0.17), () => { for (const y0 of [yf + 0.02, yf + t.fh - 0.16]) b.quad([c - bw * 0.56, y0, zz + 0.225], [c + bw * 0.56, y0, zz + 0.225], [c + bw * 0.56, y0 + 0.13, zz + 0.225], [c - bw * 0.56, y0 + 0.13, zz + 0.225]); }); // its light on the slabs above and below: the storeys count themselves
        if (on) { const cur = r.next(), split = r.range(0.3, 0.7); // a blind half down, a curtain to one side, or the bare room
          if (cur < 0.4) { b.with(glow(col, E), () => q(-1, 1, wy, wy + wh * split, 0.02)); b.with(glow(col, E * 0.3), () => q(-1, 1, wy + wh * split, wy + wh, 0.02)); }
          else if (cur < 0.7) { const e = lerp(-1, 1, split); b.with(glow(col, E), () => q(-1, e, wy, wy + wh, 0.02)); b.with(glow(col, E * 0.26), () => q(e, 1, wy, wy + wh, 0.02)); }
          else b.with(glow(col, E), () => q(-1, 1, wy, wy + wh, 0.02)); }
        if (px > 11) b.with(paint('#1c1f20', 0.8), () => { const g = Math.max(0.045, 1.1 / px); b.box([c + j(r, 0.03), wy + wh / 2, zz + 0.04], [g, wh, 0.03], { omit: 'z' }); if (r.chance(0.6)) b.box([c, wy + wh * 0.66, zz + 0.04], [ww, g, 0.03], { omit: 'z' }); });
        if (r.chance(0.3)) { const bd = r.range(0.7, 1.15), bh = r.range(0.75, 1.0); b.with(r.chance(0.5) ? paint(r.pick(PAINTS), 0.95, { mat: MAT.corrugated }) : conc(0.95, '#4d4c46'), () => { b.box([c, yf + 0.12 + bh / 2, zz + bd / 2], [bw * 1.02, bh, bd], { omit: 'z' }); }); if (r.chance(0.5) && t.D < 130) P.laundry(k, [c - bw * 0.5, yf + 2.1, zz + bd], [c + bw * 0.5, yf + 2.05, zz + bd], { fill: 0.95 }); }
        else if (r.chance(0.24)) b.with(paint('#6f6f66', 0.9), () => b.box([c + bw * 0.2, yf + 0.42, zz + 0.22], [0.72, 0.5, 0.36], { omit: 'z' }));
      }
    }
    b.with(r.pick([rust(0.9), paint('#5b625f', 0.9), paint('#2f4744', 0.9)]), () => { const g = Math.max(0.06, 1.0 / px); for (const u of [0.05, w * r.range(0.4, 0.7)]) b.tube([[X(u), y, zz + 0.16], [X(u), y + h, zz + 0.16]], g, 5); });
    y += h; seg++;
  }
}
/** beyond the end of the street: whole towers, only their windows and edges, storey over storey until the frame ends */
function tower(k: K, D: number, xa: number, xb: number, fh: number, dens: number) {
  const { b, r } = k, z = EYE[1] - D, top = H0 + 0.3 * D + 20, w = xb - xa, bay = Math.max(2.1, 5.2 * D / F), nb = Math.max(1, Math.floor(w / bay)), sd = r.int(1, 9999); b.with(conc(0.95, '#34383a'), () => b.box([(xa + xb) / 2, (STREET + top) / 2, z - 8], [w, top - STREET, 16], { omit: 'zyY' }));
  for (let y = STREET + 9, f = 0; y < top - fh; y += fh, f++) { const up = (y - H0) / (0.176 * D); if (f % 7 === 3) { b.with(conc(0.95, '#4a4e50'), () => b.box([(xa + xb) / 2, y, z + 0.3], [w + 0.8, 0.5, 0.8], { omit: 'z' })); }
    for (let i = 0; i < nb; i++) { const x = xa + (i + 0.5) * w / nb, X0 = x / D * F; if (Math.abs(X0) > 90 || behindSign(x, y + 1.5, D)) continue; if (noise2(f * 0.23 + sd, i * 0.7, 3) < 0.3 || !r.chance(dens * lerp(1, 0.55, clamp(up)))) continue; const ww = Math.max(1.1, 2.2 * D / F), wh = Math.min(fh * 0.55, Math.max(1.2, 2.6 * D / F)); b.with(glow(r.weighted(ROOM as never) as string, room(r, up, D)), () => b.quad([x - ww / 2, y + 0.9, z + 0.05], [x + ww / 2, y + 0.9, z + 0.05], [x + ww / 2, y + 0.9 + wh, z + 0.05], [x - ww / 2, y + 0.9 + wh, z + 0.05])); } }
}
/** plan x that lands on a column of the 1920 frame at distance D */
const col = (px: number, D: number) => 0.008 * D + (px - 1270) / F * D;
export function climb(k: K) {
  // left and right by turns. px = the column (1920 wide) where the inner edge stands: they fan in towards the middle, so every face shows one string of rooms past the one before it
  for (const t of [[61, -4.4, 1164, 21.2, 2.65], [64, 4.5, 1370, 20.6, 2.7], [88, -4.3, 1190, 20.4, 2.6], [92, 4.5, 1337, 21.0, 2.6], [119, -4.2, 1213, 21.0, 2.7], [110, 4.4, 1317, 20.2, 2.6], [158, -4.0, 1232, 21.5, 2.65], [142, 4.3, 1299, 21.0, 2.7], [203, -3.9, 1246, 20.5, 2.7], [182, 4.2, 1284, 21.0, 2.7]]) lean(k, { D: t[0], wall: t[1], xi: col(t[2], t[0]), y0: t[3], fh: t[4] });
  for (const [x, y, D] of [[-2.9, 20.7, 59.6], [3.0, 20.1, 46.8], [3.0, 20.4, 69.8], [-2.9, 19.9, 86.8]]) { const z = EYE[1] - D; k.b.with(glow(PALETTE.sodium, 16), () => k.b.ellipsoid([x, y, z], [0.1, 0.12, 0.1], 6, 4)); light(k, [x, y - 0.15, z + 0.3], { color: PALETTE.sodium, power: 5, range: 9, radius: 0.12, fog: 0.15 }); }
  tower(k, 255, -16, col(1257, 255), 2.9, 0.85); tower(k, 335, col(1269, 335), 24, 3, 0.8); tower(k, 520, -13, col(1260, 520), 3, 0.85); tower(k, 780, col(1264, 780), 30, 3.1, 0.85);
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
