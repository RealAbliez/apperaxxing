/** 23-30 THE REVEAL. From above, everything is far: wind, falls that never stop, ships passing over the city, and the city itself as one chord of hum. */
import { level, line, wander, type Kit } from './kit';

export function reveal(k: Kit) {
  const w = wander('wide', 0.8), w2 = wander('falls', 2.1), out = (a: number, d: number): [number, number][] => [[a, -80], [23.25, d], [27.2, d - 1], [29, d - 10], [29.95, -80]];
  k.chain(k.noise('pink', 21.8, 30), k.filter('bandpass', t => 300 + 120 * w(t), 0.55, 21.8, 30), k.bus({ gain: t => level(...out(21.9, -10.5))(t) * (1 + 0.32 * w(t + 6)) }));
  k.chain(k.noise('pink', 22.4, 30), k.filter('highpass', 380), k.filter('lowpass', 2100, 0.4), k.bus({ gain: t => level(...out(22.5, -16))(t) * (1 + 0.12 * w2(t)), pan: 0.12, canyon: 0.12 })); k.chain(k.noise('brown', 22, 30), k.filter('lowpass', 120), k.bus({ gain: level(...out(22.1, -18)) }));
  // ships in the lane behind the Wall, the city's roof: three hulls, three sizes, in the key of the score
  for (const [t, f, d, p, g] of [[23.7, 116.5, 1.5, 0.42, 0.20], [24.75, 87.3, 1.7, -0.5, 0.17], [25.15, 174.6, 0.9, 0.7, 0.075]]) { const o = k.filter('lowpass', line([t, 200], [t + 0.3, 620], [t + d, 260]), 0.8), b = k.bus({ gain: u => g * level([t, -80], [t + 0.28, -2], [t + d - 0.3, 0], [t + d, -80])(u), pan: p, dry: 0.28, wall: 1 }); o.connect(b); for (const [m, a, c] of [[1, 0.5, -5], [1.002, 0.4, 4], [1.5, 0.22, 0], [2, 0.12, 3]]) k.chain(k.osc('sawtooth', line([t, f * m * 0.985], [t + 0.25, f * m], [t + d, f * m * 0.99]), t, t + d + 0.05, c), k.gain(a), o); }
  const h = wander('town', 0.9); for (const [f, a, p] of [[73.4, 0.10, 0], [110, 0.05, -0.5], [146.8, 0.03, 0.5], [220, 0.012, -0.7], [293.7, 0.007, 0.7]]) k.chain(k.osc('triangle', f, 22.2, 30), k.bus({ gain: t => a * level(...out(22.3, 0))(t) * (1 + 0.3 * h(t + f * 0.03)), pan: p }));
}
