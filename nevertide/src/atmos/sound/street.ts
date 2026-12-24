/** 6-12 THE DROP. Forty storeys of rain land on canvas; under it a crowd without words, a wok, a sign that hums, and her steps. */
import { Rng, clamp } from '../../core/rng';
import { level, line, wander, type Kit } from './kit';

/** heel strikes of the umbrella figure: one step a second (stride 0.9 m at 0.45 m/s, phase 0.08 in life/heroFigure.ts) */
export const STEPS = [6.84, 7.84, 8.84, 9.84, 10.84, 11.84];
export function drop(k: Kit) {
  // rain, far to near: the roar of the canyon, the hiss of the street, then single drops on canvas, umbrella and steel
  const on = (d: number) => level([5.35, -80], [5.98, d - 7], [6.05, d], [11.5, d], [12.05, d - 9], [13.2, -80]);
  k.chain(k.noise('pink', 5.2, 13.4), k.filter('bandpass', 620, 0.35), k.bus({ gain: on(-13.5), canyon: 0.12 })); k.chain(k.noise('white', 5.2, 13.4), k.filter('highpass', 1500, 0.5), k.filter('lowpass', 6800, 0.4), k.bus({ gain: on(-24) }));
  const T = k.tape(5.5, 13, 'canvas'), g = line([5.5, 0], [6.05, 1], [11.6, 1], [12.3, 0.15], [13, 0]);
  T.scatter(t => 150 * g(t), (t, r) => { const p = r.sign() * r.range(0.25, 1), a = 0.05 + 0.20 * r.next() ** 3; T.ping(t, r.range(170, 520), r.range(0.006, 0.016), a, p, -0.25, 0.0012); T.puff(t, 0.001, 0.006, 900, 5200, a * 0.5, p); });
  T.scatter(t => 46 * g(t), (t, r) => { const p = r.range(-0.22, 0.16), a = 0.06 + 0.22 * r.next() ** 2; T.ping(t, r.range(620, 1500), r.range(0.003, 0.008), a, p, -0.2, 0.0007); T.puff(t, 0.0008, 0.004, 1400, 7000, a * 0.6, p); });
  T.scatter(t => 9 * g(t), (t, r) => { const f = r.range(1300, 3100), p = r.range(-0.9, 0.9), a = 0.03 * r.range(0.3, 1); T.ping(t, f, 0.035, a, p); T.ping(t, f * 2.71, 0.018, a * 0.5, p); }); T.to(k.bus({ gain: 0.95, street: 0.25 }));
  // gutters: fat drops into standing water
  const D = k.tape(5.8, 13, 'drip'); let q = 6.1; while (q < 12.6) { const p = D.r.pick([-0.55, 0.42, 0.7, -0.2]), f = D.r.range(620, 1500), a = D.r.range(0.05, 0.12); D.ping(q, f, 0.028, a, p, 0.75, 0.002); D.ping(q + D.r.range(0.05, 0.09), f * 1.42, 0.016, a * 0.45, p, 0.6, 0.002); q += D.r.range(0.17, 0.62); } D.to(k.bus({ gain: 0.7, street: 0.5, canyon: 0.18 }));
  // her steps: heel, sole, a little water pressed out from under it
  const S = k.tape(6, 13, 'steps'); STEPS.forEach((t, i) => { const p = i % 2 ? 0.05 : -0.12, a = i % 2 ? 0.9 : 1; S.ping(t, 82, 0.030, 0.34 * a, p, -0.3, 0.003); S.ping(t, 196, 0.014, 0.14 * a, p, -0.2, 0.001); S.puff(t, 0.004, 0.018, 500, 2600, 0.34 * a, p); S.puff(t + 0.13, 0.03, 0.05, 900, 5200, 0.17 * a, p); for (let j = 0; j < 3; j++) S.ping(t + S.r.range(0.1, 0.3), S.r.range(900, 2100), 0.01, 0.03, p, 0.6, 0.002); }); S.to(k.bus({ gain: 0.9, street: 0.35 }));
}
/** voices, not words: each has a throat and a mouth that wanders between vowels at the pace of speech */
export function crowd(k: Kit) {
  const room = k.filter('lowpass', 2300, 0.4); room.connect(k.bus({ gain: level([5.6, -80], [6.2, -2.5], [11.4, -1], [12.2, -13], [13.0, -80]), dry: 0.55, street: 0.75, canyon: 0.22 }));
  for (let v = 0; v < 18; v++) {
    const r = new Rng('voice' + v), f0 = r.chance(0.55) ? r.range(92, 138) : r.range(165, 235), pace = r.range(3.3, 5.2), mel = wander('mel' + v, 1.3), jit = wander('jit' + v, 17), a = r.range(0.25, 1) ** 1.6 * 0.42, t0 = 5.5, t1 = 13.1;
    const syl: [number, number, number][] = []; let t = t0 + r.range(0, 0.7); while (t < t1) { const n = r.int(3, 9); for (let i = 0; i < n; i++) { const d = r.range(0.65, 1.35) / pace; syl.push([t, d, r.range(0.35, 1) * (1 - 0.35 * i / n)]); t += d; } t += r.range(0.25, 1.1); }
    const env = (u: number) => { for (const [s, d, g] of syl) if (u >= s && u < s + d) { const x = (u - s) / d; return g * Math.sin(Math.PI * Math.min(1, x * 1.12)) ** 0.8 || 0; } return 0; }, n1 = wander('f1' + v, pace), n2 = wander('f2' + v, pace), sz = f0 > 150 ? 1.14 : 1;
    const src = k.osc('sawtooth', u => f0 * (1 + 0.13 * mel(u) + 0.012 * jit(u)), t0, t1), out = k.gain(u => a * env(u), t0, t1), pan = k.ctx.createStereoPanner(); pan.pan.value = r.range(-0.85, 0.85); k.chain(out, pan, room);
    k.chain(src, k.filter('bandpass', u => sz * (480 + 210 * n1(u)), 5, t0, t1), k.gain(1.6), out); k.chain(src, k.filter('bandpass', u => sz * (1420 + 520 * n2(u)), 8, t0, t1), k.gain(0.9), out); k.chain(src, k.filter('bandpass', 2650 * sz, 8), k.gain(0.3), out);
  }
}
/** the kitchen, left of the middle: oil, two tosses, the ladle, and the lid coming off the pot */
export function wok(k: Kit) {
  const w = wander('oil', 9), toss = line([7.2, 0], [7.36, 1], [8.5, 0.15], [9.65, 0.1], [9.8, 1.2], [11.2, 0.2]), pan = -0.42;
  k.chain(k.noise('white', 5.8, 12.6), k.filter('highpass', 2900, 0.6), k.filter('lowpass', 9000, 0.5), k.bus({ gain: t => level([5.9, -80], [6.3, -32], [11.6, -32], [12.3, -80])(t) * (1 + 0.35 * w(t) + 3.2 * toss(t)), pan, street: 0.2 }));
  const T = k.tape(6, 12.4, 'fat'); T.scatter(t => 90 + 260 * toss(t), (t, r) => T.ping(t, r.range(2400, 7600), r.range(0.0006, 0.002), 0.09 * r.next() ** 3 + 0.004, pan + r.range(-0.12, 0.12), 0, 0.0002));
  for (const [t, f, a] of [[7.30, 1130, 1], [7.47, 1190, 0.6], [9.74, 1130, 0.9], [9.9, 1070, 0.5], [10.05, 1160, 0.7]]) for (const [m, tau, g] of [[1, 0.075, 1], [2.43, 0.05, 0.55], [3.91, 0.03, 0.4], [5.6, 0.018, 0.2]]) T.ping(t, f * m, tau, 0.045 * a * g, pan, 0, 0.0008);
  T.puff(8.55, 0.12, 0.42, 1500, 6000, 0.30, -0.3); T.to(k.bus({ gain: 1.25, street: 0.4 }));
}
/** the sign: mains hum torn by a bad contact, on the right where the motel is */
export function sign(k: Kit) {
  const z = wander('neon', 13), z2 = wander('neon2', 1.6), fl: (t: number) => number = t => 0.75 + 0.25 * z2(t) + (Math.abs(t - 9.35) < 0.09 || Math.abs(t - 9.62) < 0.05 ? 0.8 : 0) * z(t * 1), neon = k.bus({ gain: t => level([5.9, -80], [6.2, -26], [11.7, -26], [12.2, -80])(t) * clamp(fl(t), 0, 1.6), pan: 0.62, street: 0.3 });
  k.chain(k.osc('sawtooth', 120, 5.9, 12.3), k.filter('highpass', 700, 0.7), k.filter('peaking', 2350, 2), k.filter('lowpass', 5200), neon); k.chain(k.osc('triangle', 120.2, 5.9, 12.3), k.gain(0.8), neon);
}
