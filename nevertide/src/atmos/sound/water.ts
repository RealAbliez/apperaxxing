/** 0-6 LOWTIDE. Low on the canal: water under a wooden boat, one push of the pole every 2.6 s (boatAt in layout/hero.ts), the fog signal on the Wall, a city too far off to have parts. */
import { level, line, wander, type Kit } from './kit';

export function lowtide(k: Kit) {
  const T = k.tape(0, 7, 'canal'), wood = k.bus({ gain: 1.4, pan: -0.12, street: 0.10, canyon: 0.10 }), lap = k.bus({ gain: level([0, 0.5], [4.6, 0], [6.0, -9], [6.7, -80]), street: 0.08, canyon: 0.14 });
  // small waves: a soft wash and a handful of bubbles each
  T.scatter(3.1, (t, r) => { const p = r.range(-0.8, 0.8), a = 0.35 + 0.65 * r.next() ** 2; T.puff(t, r.range(0.05, 0.16), r.range(0.07, 0.17), r.range(160, 420), r.range(700, 1700), 0.62 * a, p); const n = r.int(1, 5); for (let i = 0; i < n; i++) T.ping(t + r.range(0.02, 0.32), r.range(330, 1150), r.range(0.012, 0.035), 0.12 * a * r.range(0.3, 1), p + r.range(-0.15, 0.15), r.range(0.2, 0.9), 0.003); });
  // drizzle on water: tiny, high, many
  T.scatter(60, (t, r) => T.ping(t, r.range(1900, 6200), r.range(0.002, 0.006), 0.018 * r.next() ** 2 + 0.003, r.range(-1, 1), 0.3));
  for (const t of [0.12, 0.9]) { T.puff(t, 0.1, 0.15, 240, 1400, 0.5, t < 0.5 ? 0.3 : -0.4); for (let i = 0; i < 4; i++) T.ping(t + 0.05 + 0.06 * i, 420 + 130 * i, 0.025, 0.06, 0.2, 0.5, 0.003); } T.to(lap);
  // the pole goes in, the boat surges, the hull knocks and gives
  const B = k.tape(0, 7, 'boat'); for (const t of [1.62, 4.22]) {
    B.puff(t, 0.05, 0.12, 280, 2300, 0.55, -0.25); for (let i = 0; i < 9; i++) B.ping(t + B.r.range(0.05, 0.55), B.r.range(210, 760), B.r.range(0.02, 0.05), 0.10 * B.r.range(0.3, 1), -0.2 + B.r.range(-0.2, 0.2), 0.7, 0.004); B.puff(t + 0.28, 0.5, 0.36, 140, 900, 0.62, 0.05);
    for (const [d, f, a] of [[-0.10, 172, 0.30], [0.02, 246, 0.16], [0.86, 158, 0.13], [0.99, 301, 0.06]]) { B.ping(t + d, f, 0.050, a, -0.2, 0, 0.002); B.ping(t + d, f * 2.31, 0.024, a * 0.4, -0.2, 0, 0.001); }
  }
  for (const t of [0.5, 2.7, 3.5, 5.3]) { B.ping(t, B.r.range(120, 170), 0.06, 0.10, -0.1, 0, 0.004); } B.to(wood);
  // a creak: stick and slip, a row of tiny knocks that slows down
  const C = k.tape(0, 7, 'creak'); for (const t0 of [2.05, 4.68]) { let t = t0, g = 0.011; for (let i = 0; i < 26; i++) { const a = Math.sin(Math.PI * (i + 1) / 27); C.ping(t, 560 + 7 * i, 0.007, 0.045 * a, -0.25, 0, 0.0008); C.ping(t, 1240 - 6 * i, 0.004, 0.018 * a, -0.25); g *= 1.035; t += g; } } C.to(wood);
  // rain and air
  k.chain(k.noise('white', 0, 7), k.filter('highpass', 2400, 0.5), k.filter('lowpass', 8200, 0.5), k.bus({ gain: level([0, -38], [5.2, -37], [6.1, -41], [6.8, -80]) }));
  k.chain(k.noise('pink', 0, 8), k.filter('bandpass', line([0, 210], [6, 330]), 0.6), k.bus({ gain: level([0, -30], [0.5, -25], [5, -24], [6.3, -33], [7.6, -80]), canyon: 0.2 }));
  // the fog signal: two reeds and a grunt as the air runs out
  const horn = k.bus({ gain: level([2.55, -80], [2.95, -14.5], [4.1, -13.5], [4.32, -17], [4.62, -80]), pan: 0.34, dry: 0.30, wall: 1.1, canyon: 0.25 }), f = (h: number) => line([2.5, h * 0.972], [2.95, h], [4.12, h], [4.55, h * 0.80]), w = k.filter('lowpass', line([2.5, 220], [3.1, 520], [4.6, 200]), 0.9); w.connect(horn);
  for (const [h, a, c] of [[73.4, 0.5, 3], [110.1, 0.42, -4], [146.8, 0.16, 5]]) k.chain(k.osc('sawtooth', f(h), 2.5, 4.8, c), k.gain(a), w);
  const d = wander('hum', 0.6); for (const [h, a] of [[73.4, 0.5], [110, 0.35], [146.8, 0.12], [220.4, 0.05]]) k.chain(k.osc('triangle', h, 0, 8), k.bus({ gain: t => a * level([0, -36], [2, -27], [5.5, -27], [7.8, -80])(t) * (1 + 0.3 * d(t + h * 0.07)), pan: h > 100 ? (h > 140 ? 0.4 : -0.4) : 0 }));
}
