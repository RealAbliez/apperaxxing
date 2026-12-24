/**
 * THE SCORE. One idea: a tide. A low note swells, a second one rises out of it, both sink back; every tide the upper note stands one step higher.
 * D to E flat, F, G, A under the first two scenes; B flat, C, D, E while the camera climbs; nothing but the whale while it passes; then the water is over the Wall and the chord it was climbing toward is heard whole.
 * B flat, G minor, and under the title D with its third raised. One low bell. Slow bowed synth, no brass, no quoted theme.
 */
import { amp, level, line, midi, type Fn, type Kit } from './kit';

interface Note { n: number; t0: number; t1: number; atk: number; rel: number; db: number; /** brightness, Hz, at the top of the swell */ cut: number; pan?: number; wide?: number; saw?: number }
function bow(k: Kit, to: AudioNode, o: Note) {
  const f = midi(o.n), top = o.t0 + o.atk, e: Fn = t => t <= o.t0 || t >= o.t1 ? 0 : amp(o.db) * (t < top ? Math.sin((t - o.t0) / o.atk * Math.PI / 2) ** 2 : t > o.t1 - o.rel ? Math.cos((t - o.t1 + o.rel) / o.rel * Math.PI / 2) ** 2 : 1), g = k.gain(e, o.t0, o.t1), lp = k.filter('lowpass', t => o.cut * (0.35 + 0.65 * Math.sqrt(e(t) / amp(o.db))), 0.6, o.t0, o.t1);
  k.chain(lp, g, to); const saw = o.saw ?? 0.5, W = o.wide ?? 0.5, P = o.pan ?? 0;
  for (const [c, p, ty, a] of [[-6, -W, 'sawtooth', saw * 0.42], [5, W, 'sawtooth', saw * 0.42], [0, 0, 'triangle', 0.8], [1200.8, -W * 0.6, 'triangle', 0.10]] as const) { const q = k.ctx.createStereoPanner(); q.pan.value = Math.max(-1, Math.min(1, P + p)); k.chain(k.osc(ty, f, o.t0, o.t1, c), k.gain(a), q, lp); }
}
export function score(k: Kit) {
  const S = k.bus({ gain: 1, canyon: 0.10, wall: 0.24 }), low = k.bus({ gain: 1 }), D3 = 50;
  // the ground: D, B flat, G, A. Then nothing. Then B flat, G, D
  const ground = (n: number, t0: number, t1: number, d: number, atk = 1.2, rel = 1, cut = 260) => { bow(k, low, { n, t0, t1, atk, rel, db: d - (n < 30 ? 6 : 1), cut, wide: 0, saw: 0.8 }); bow(k, S, { n: n + 12, t0, t1, atk, rel, db: d - 5, cut: cut * 1.7, wide: 0.5 }); };
  ground(26, 0, 6.6, -17, 1.6, 1.2); ground(34, 5.7, 12.4, -16, 0.9, 1); ground(31, 11.8, 14.6, -15, 0.5, 0.7, 320); ground(33, 14.1, 17.12, -13, 0.7, 0.14, 480);
  // the tides
  const tide = (t: number, d: number, lo: number, hi: number, dB: number, cut: number, p: number) => { bow(k, S, { n: lo, t0: t, t1: t + d * 0.86, atk: d * 0.42, rel: d * 0.4, db: dB, cut, pan: -p, wide: 0.35 }); bow(k, S, { n: hi, t0: t + d * 0.26, t1: t + d * 1.12, atk: d * 0.36, rel: d * 0.46, db: dB + 1, cut: cut * 1.25, pan: p, wide: 0.35 }); };
  tide(0.3, 3.1, D3, 51, -23, 700, 0.25); tide(3.0, 3.2, D3, 53, -21, 800, 0.3); tide(6.1, 3.0, D3, 55, -20.5, 900, 0.3); tide(8.9, 3.0, D3, 57, -19, 1050, 0.35);
  tide(11.7, 1.9, D3, 58, -18.5, 1200, 0.35); tide(13.0, 1.7, D3, 60, -17.5, 1400, 0.4); tide(14.2, 1.6, 52, 62, -16.5, 1700, 0.4); bow(k, S, { n: 52, t0: 15.2, t1: 17.08, atk: 1.5, rel: 0.1, db: -16, cut: 1900, pan: -0.4 }); bow(k, S, { n: 64, t0: 15.5, t1: 17.08, atk: 1.4, rel: 0.1, db: -15.5, cut: 2400, pan: 0.4 }); bow(k, S, { n: 57, t0: 15.0, t1: 17.08, atk: 1.7, rel: 0.1, db: -17, cut: 1700 });
  // the pulse: her steps, then the climb, twice as fast each two bars
  const P = k.tape(0, 18, 'pulse'), hit = (t: number, a: number) => { P.ping(t, 61, 0.11, a, 0, -0.22, 0.006); P.ping(t, 122, 0.045, a * 0.3, 0, -0.2, 0.004); }; for (let i = 0; i < 6; i++) hit(6.84 + i, 0.16 + 0.015 * i); for (let t = 12, i = 0; t < 14.4; t += 0.5, i++) hit(t, 0.24 + 0.012 * i); for (let t = 14.5, i = 0; t < 16.95; t += 0.25, i++) hit(t, (i % 2 ? 0.17 : 0.27) + 0.012 * i); P.to(low);
  // the rising tone: three octaves of one slow glide, D up to A, cut dead with the picture
  const up: Fn = t => 73.42 * 2 ** (1.585 * line([12, 0], [17, 1])(t) * 0.4 + 1.585 * 0.6 * Math.max(0, Math.min(1, (t - 12) / 5))), gl = k.filter('lowpass', line([12, 260], [15, 900], [17, 3400]), 0.8, 12, 17.3); gl.connect(k.bus({ gain: level([12.0, -80], [13.2, -29], [15.5, -20.5], [16.97, -14.5], [17.06, -80]), canyon: 0.2, wall: 0.35 }));
  for (const [m, a, c, p] of [[1, 0.5, -7, -0.6], [1, 0.5, 7, 0.6], [2, 0.32, 5, 0.5], [2, 0.32, -5, -0.5], [4, 0.12, 9, -0.7], [4, 0.12, -9, 0.7]]) { const q = k.ctx.createStereoPanner(); q.pan.value = p; k.chain(k.osc('sawtooth', t => up(t) * m, 12, 17.2, c), k.gain(a), q, gl); }
  // under the whale: one glass note, hardly there
  bow(k, S, { n: 81, t0: 17.2, t1: 22.9, atk: 2.2, rel: 2.4, db: -43, cut: 2600, wide: 0.9, saw: 0.05 }); bow(k, S, { n: 38, t0: 20.8, t1: 23.2, atk: 1.9, rel: 0.4, db: -27, cut: 260, saw: 0.2 });
  // the intake before the last cut
  for (const [n, p] of [[58, -0.5], [65, 0.5], [70, 0]]) bow(k, S, { n, t0: 21.9, t1: 23.12, atk: 1.08, rel: 0.1, db: -25, cut: 1900, pan: p });
  // it opens
  ground(34, 22.9, 25.15, -12, 0.16, 0.6, 300); ground(31, 24.7, 27.15, -13, 0.4, 0.6, 340); ground(26, 26.75, 30, -11.5, 0.35, 2.6, 300);
  const chord = (t0: number, t1: number, atk: number, rel: number, d: number, cut: number, ns: number[]) => ns.forEach((n, i) => bow(k, S, { n, t0: t0 + 0.05 * i, t1, atk, rel, db: d - 0.9 * i, cut: cut * (1 + 0.12 * i), pan: (i % 2 ? 1 : -1) * (0.2 + 0.11 * i), wide: 0.4 }));
  chord(22.88, 25.3, 0.35, 0.8, -18, 2100, [41, 46, 50, 57, 60, 65]); chord(24.6, 27.3, 0.6, 0.8, -18, 2100, [38, 46, 50, 57, 58, 65]); chord(26.6, 29.97, 0.7, 2.6, -17.5, 2200, [38, 45, 50, 54, 57, 64]);
  // the tide's upper voice at last out in the open: A, B flat, home to A, and the high D that was never reached
  for (const [n, t0, t1, a, r, d] of [[69, 23.3, 25.0, 0.7, 0.8, -19], [70, 24.6, 27.0, 0.7, 0.9, -18.5], [69, 26.5, 29.9, 0.7, 2.4, -19], [74, 27.3, 29.95, 1.0, 1.6, -22]]) bow(k, S, { n, t0, t1, atk: a, rel: r, db: d, cut: 3000, wide: 0.6, saw: 0.35 });
  // the bell under the title: cast for this film, its partials tuned to D and A with no minor third in it
  const B = k.tape(26.9, 30, 'bell'); for (const [m, tau, a, p] of [[0.5, 0.95, 0.15, 0], [1, 0.80, 0.26, -0.1], [1.498, 0.55, 0.11, 0.2], [2.003, 0.5, 0.10, -0.25], [3.01, 0.28, 0.05, 0.3], [4.12, 0.18, 0.028, -0.35], [5.43, 0.10, 0.016, 0.35]]) { B.ping(27.05, 146.83 * m, tau, a, p, 0, 0.004); B.ping(27.05, 146.83 * m * 1.0021, tau * 0.9, a * 0.5, -p, 0, 0.004); } B.puff(27.05, 0.002, 0.012, 200, 1400, 0.06); B.to(k.bus({ gain: 0.46, wall: 0.3 }));
}
