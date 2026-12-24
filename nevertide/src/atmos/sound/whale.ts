/** THE LANTERN WHALE. Its call is one long throat of thirty harmonics with two resonances that open and close, drawn here from nothing: no recording, no quoted melody. Then the Wall answers. */
import { Rng } from '../../core/rng';
import { TAU, level, line, wander, type Fn, type Kit } from './kit';

interface Call { dur: number; /** Hz */ pitch: Fn; loud: Fn; /** two resonances, Hz */ f1: Fn; f2: Fn; /** how rough the voice is */ growl: Fn; seed: string }
function sing(k: Kit, c: Call): Float32Array {
  const sr = k.sr, n = Math.ceil(c.dur * sr), o = new Float32Array(n), H = 30, a = new Float32Array(H + 1), b = new Float32Array(H + 1), r = new Rng(c.seed), sway = wander(c.seed + 's', 2.3), B = 64; let ph = 0, x = 0, y = 0;
  const shape = (t: number, v: Float32Array) => { const f = c.pitch(t), p1 = c.f1(t), p2 = c.f2(t); for (let h = 1; h <= H; h++) { const q = f * h, u = (q - p1) / (70 + p1 * 0.16), w = (q - p2) / (90 + p2 * 0.13); v[h] = q > 4200 ? 0 : (h === 1 ? 0.7 : 0) + 1.0 / (1 + u * u) + 0.42 / (1 + w * w) + 0.10 / h; } };
  shape(0, a); for (let i = 0; i < n; i += B) { const t = i / sr, t1 = (i + B) / sr; shape(t1, b); const f = c.pitch(t) * (1 + 0.006 * Math.sin(TAU * 4.1 * t) * Math.min(1, t) + 0.006 * sway(t)), g0 = c.loud(t), g1 = c.loud(t1), w = c.growl(t);
    for (let j = 0; j < B && i + j < n; j++) { ph += f / sr; const m = j / B, q = TAU * ph, cc = 2 * Math.cos(q); let s0 = 0, s1 = Math.sin(q), v = 0; for (let h = 1; h <= H; h++) { v += s1 * (a[h] + (b[h] - a[h]) * m); const s2 = cc * s1 - s0; s0 = s1; s1 = s2; } x += ((r.next() * 2 - 1) - x) * 0.09; y += (x - y) * 0.03;
      o[i + j] = Math.tanh(0.62 * v * (1 + w * 0.55 * Math.sin(q / 2)) + (x - y) * 0.32) * (g0 + (g1 - g0) * m); } a.set(b); }
  return o;
}
/** long: from under hearing up a fifth and a half, held, then down past where it began */
const first: Call = { dur: 3.5, seed: 'whale-1', pitch: line([0, 55], [0.55, 73.4], [1.15, 112], [1.75, 107], [2.35, 77], [2.9, 62], [3.5, 47]), loud: level([0, -80], [0.12, -30], [0.55, -9], [1.05, 0], [1.7, -2], [2.2, -11], [2.8, -20], [3.5, -80]), f1: line([0, 180], [1.1, 430], [1.8, 390], [2.6, 230], [3.5, 150]), f2: line([0, 520], [1.2, 1080], [1.9, 900], [2.7, 560], [3.5, 380]), growl: line([0, 0.9], [0.7, 0.25], [1.2, 0.05], [2.0, 0.15], [2.8, 0.8], [3.5, 1]) };
/** a thinner voice that leaves the first one and bends the other way */
const over: Call = { dur: 2.9, seed: 'whale-1b', pitch: line([0, 165], [0.6, 233], [1.3, 220], [1.9, 294], [2.4, 330], [2.9, 311]), loud: level([0, -80], [0.5, -10], [1.2, -4], [1.9, -2], [2.4, -10], [2.9, -80]), f1: line([0, 330], [2.4, 640]), f2: line([0, 900], [2.4, 1500]), growl: line([0, 0]) };
/** softer, later, and it goes up: an answer, not a question */
const second: Call = { dur: 2.7, seed: 'whale-2', pitch: line([0, 62], [0.6, 73.4], [1.1, 98], [1.7, 110], [2.2, 146.8], [2.7, 148]), loud: level([0, -80], [0.2, -26], [0.7, -6], [1.3, 0], [2.0, -4], [2.7, -80]), f1: line([0, 180], [1.2, 330], [2.2, 480]), f2: line([0, 560], [1.4, 900], [2.4, 1250]), growl: line([0, 0.6], [0.8, 0.1], [2.7, 0]) };

export function whale(k: Kit) {
  const A = sing(k, first), O = sing(k, over), S = sing(k, second);
  const near = k.bus({ gain: 0.62, pan: line([18.5, -0.25], [21.5, 0.15]), canyon: 0.16, wall: 0.22 }); k.play([A], 18.5, near); const thin = k.bus({ gain: 0.085, pan: 0.12, canyon: 0.3, wall: 0.35 }); k.play([O], 19.25, thin);
  // off the Wall: three faces at three distances, each darker, lower and further out to the side than the call
  for (const [t, p, g, f, rate] of [[20.2, -0.75, 0.115, 700, 0.992], [20.6, 0.80, 0.10, 560, 0.987], [21.0, -0.2, 0.06, 400, 0.982]]) { const lp = k.filter('lowpass', f, 0.5); k.play([A], t, lp, rate); lp.connect(k.bus({ gain: g, pan: p, dry: 0.55, wall: 0.9 })); }
  const s = k.bus({ gain: 0.23, pan: line([25.9, -0.45], [28.5, -0.25]), dry: 0.7, canyon: 0.2, wall: 0.55 }); k.play([S], 25.75, s); const lp = k.filter('lowpass', 460, 0.5); k.play([S], 27.5, lp, 0.99); lp.connect(k.bus({ gain: 0.07, pan: 0.6, dry: 0.4, wall: 0.8 }));
}
/** 17-23: what is left when everything stops. High air, the city as a memory, the slow pulse of the hologram and its points of light */
export function hush(k: Kit) {
  const w = wander('high', 0.7); k.chain(k.noise('pink', 16.4, 24), k.filter('bandpass', t => 420 + 130 * w(t), 0.7, 16.4, 24), k.bus({ gain: t => level([16.5, -80], [17.3, -31], [18.4, -35], [21, -33], [22.7, -27], [23.5, -80])(t) * (1 + 0.35 * w(t + 4)) })); k.chain(k.noise('white', 16.6, 23.6), k.filter('highpass', 3400), k.filter('lowpass', 8000), k.bus({ gain: level([16.7, -80], [17.5, -55], [22.6, -54], [23.3, -80]) }));
  const beat = (t: number) => { let v = 0; for (let i = 0; i < 4; i++) { const u = t - (17.55 + 1.5 * i); if (u > 0) v += Math.min(1, u / 0.09) ** 2 * Math.exp(-u / 0.42); } return v; };
  k.chain(k.osc('sine', 55, 17.4, 23.6), k.bus({ gain: t => 0.17 * beat(t) })); k.chain(k.osc('triangle', 110, 17.4, 23.6), k.filter('lowpass', 420), k.bus({ gain: t => 0.085 * beat(t - 0.02), wall: 0.2 })); k.chain(k.osc('sine', 440, 17.4, 23.6), k.bus({ gain: t => 0.007 * beat(t - 0.05), pan: -0.3, wall: 0.5 })); k.chain(k.osc('sine', 659.3, 17.4, 23.6), k.bus({ gain: t => 0.005 * beat(t - 0.09), pan: 0.35, wall: 0.5 }));
  const T = k.tape(17.2, 23.4, 'points'), g = line([17.2, 0], [18, 0.6], [20, 1], [22.4, 0.9], [23.3, 0]); T.scatter(t => 34 * g(t) * (0.35 + beat(t)), (t, r) => T.ping(t, 440 * 2 ** (r.pick([0, 2, 7, 9, 12, 14, 19]) / 12 + r.int(2, 3)), r.range(0.02, 0.09), 0.010 * r.next() ** 2 + 0.0012, r.range(-1, 1), 0, 0.004)); T.to(k.bus({ gain: 0.8, wall: 0.35 }));
}
