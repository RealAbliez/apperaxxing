/** 12-17 THE RISE. Air, traffic with true Doppler shift, a lift that comes along for the first storeys, and the train inside the Tether overhead (its middle crosses the Drop at 15.6 s, layout/tether.ts). */
import { clamp } from '../../core/rng';
import { level, line, wander, type Kit } from './kit';

/** one craft on a straight lane: closest at tc, d metres away, v metres a second; side +1 = left to right */
function flyby(k: Kit, tc: number, d: number, v: number, side: number, f0: number, g: number, body: OscillatorType) {
  const C = 343, r = (t: number) => Math.hypot(v * (t - tc), d), w = 7 * d / v, t0 = Math.max(0, tc - w), t1 = Math.min(29, tc + w), dop = (t: number) => C / (C + v * v * (t - tc) / r(t)), near = (t: number) => (d / r(t)) ** 1.5 * clamp((t - t0) / (w * 0.3)) * clamp((t1 - t) / (w * 0.3));
  const out = k.bus({ gain: t => g * near(t), pan: t => clamp(side * v * (t - tc) / r(t) * 0.92, -0.92, 0.92), canyon: 0.28 }), lp = k.filter('lowpass', t => 380 + 2700 * near(t), 0.6, t0, t1); lp.connect(out);
  for (const [m, a, c] of [[1, 0.42, 0], [1.007, 0.34, 5], [1.498, 0.20, 0], [3.01, 0.07, 8]]) k.chain(k.osc(body, t => f0 * m * dop(t), t0, t1, c), k.gain(a), lp);
  k.chain(k.noise('white', t0, t1), k.filter('bandpass', t => f0 * 7.5 * dop(t), 1.1, t0, t1), k.gain(0.55), out);
}
export function rise(k: Kit) {
  const gust = wander('gust', 1.7);
  // air: starts under the cut, climbs with the camera, is gone in half a second at 17
  k.chain(k.noise('pink', 11.4, 18.2), k.filter('bandpass', t => line([11.5, 260], [13, 520], [16.6, 980], [17.4, 300])(t) * (1 + 0.16 * gust(t)), 0.8, 11.4, 18.2), k.bus({ gain: t => level([11.45, -80], [12.1, -9], [14, -10], [16.7, -6], [17.05, -24], [17.9, -80])(t) * (1 + 0.28 * gust(t + 3)), canyon: 0.15 }));
  k.chain(k.noise('brown', 11.4, 18), k.filter('lowpass', 210, 0.6), k.bus({ gain: level([11.6, -80], [12.2, -13], [16.8, -12], [17.3, -80]) }));
  flyby(k, 12.75, 16, 46, 1, 118, 0.17, 'sawtooth'); flyby(k, 13.62, 11, 40, -1, 164, 0.15, 'sawtooth'); flyby(k, 14.45, 24, 52, 1, 92, 0.18, 'triangle'); flyby(k, 15.05, 9, 38, 1, 205, 0.10, 'sawtooth'); flyby(k, 16.2, 14, 50, -1, 139, 0.15, 'sawtooth');
  flyby(k, 21.2, 120, 38, -1, 104, 0.020, 'triangle'); // one lonely craft far under the whale
  // the lift: relay, motor, gear, relay
  const M = k.bus({ gain: level([12.15, -80], [12.5, -23], [14.4, -25], [15.1, -80]), pan: 0.45, street: 0.3 }), f = line([12.1, 40], [12.65, 98], [14.6, 98], [15.1, 60]); k.chain(k.osc('sawtooth', f, 12.1, 15.2), k.filter('lowpass', 620, 1), M); k.chain(k.osc('triangle', t => f(t) * 6.52, 12.1, 15.2), k.gain(t => 0.16 * (1 + 0.5 * Math.sin(t * 88)), 12.1, 15.2), M);
  const R = k.tape(11.8, 18.2, 'steel'); for (const [t, a] of [[12.12, 1], [14.95, 0.7]]) for (const [h, tau, g] of [[190, 0.03, 0.22], [640, 0.05, 0.08], [1570, 0.03, 0.05]]) R.ping(t, h, tau, g * a, 0.45, 0, 0.0008);
  // the train: roar in the skin of the cable, wheels over a joint, two bogies to a car
  const over = level([13.9, -80], [14.7, -17], [15.4, -7.5], [16.9, -7], [17.06, -20], [17.7, -80]), shake = wander('rail', 7), wob = (t: number) => over(t) * (1 + 0.22 * shake(t)), roar = k.bus({ gain: wob, pan: t => 0.25 * Math.sin((t - 15.6) * 0.7), canyon: 0.2 });
  k.chain(k.noise('brown', 13.8, 17.8), k.filter('lowpass', 150, 0.9), k.gain(1.9), roar); k.chain(k.noise('pink', 13.8, 17.8), k.filter('bandpass', 340, 1.4), k.gain(0.75), roar); for (const h of [46.3, 61.5]) k.chain(k.osc('sawtooth', t => h * (1 + 0.012 * shake(t)), 13.8, 17.8), k.filter('lowpass', 210), k.gain(0.20), roar);
  for (let c = 0; c < 7; c++) for (const x of [1.4, 3.3, 11.4, 13.3]) { const t = 13.43 + (c * 14.9 + x) / 24, a = over(t) * 1.5; if (t > 17) continue; R.ping(t, 74, 0.045, 0.75 * a, 0, -0.2, 0.003); for (const [h, tau, g] of [[388, 0.03, 0.26], [905, 0.022, 0.16], [2210, 0.012, 0.05]]) R.ping(t, h * R.r.range(0.985, 1.015), tau, g * a, R.r.range(-0.3, 0.3), 0, 0.001); } R.to(k.bus({ gain: 1, canyon: 0.35 }));
  k.chain(k.osc('triangle', t => 1720 + 60 * shake(t * 0.6), 15.1, 17.1), k.bus({ gain: t => level([15.1, -80], [15.9, -40], [16.4, -36], [17.0, -80])(t) * (1 + 0.6 * shake(t)), pan: -0.3, canyon: 0.8 }));
}
