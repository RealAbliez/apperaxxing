/** The last desk, sample by sample: no DC, bass in the middle, one loudness for the whole film, a limiter that sees peaks coming (between the samples too), and silence at 30.0. */
import { clamp } from '../../core/rng';

/** RBJ biquad over a whole channel */
function biquad(x: Float32Array, b0: number, b1: number, b2: number, a1: number, a2: number) { const y = new Float32Array(x.length); let p = 0, q = 0, u = 0, v = 0; for (let i = 0; i < x.length; i++) { const s = x[i], o = b0 * s + b1 * p + b2 * q - a1 * u - a2 * v; q = p; p = s; v = u; u = o; y[i] = o; } return y; }
export function highpass(x: Float32Array, f: number, Q: number, sr: number) { const w = 2 * Math.PI * f / sr, c = Math.cos(w), a = Math.sin(w) / (2 * Q), n = 1 + a; return biquad(x, (1 + c) / 2 / n, -(1 + c) / n, (1 + c) / 2 / n, -2 * c / n, (1 - a) / n); }
function shelf(x: Float32Array, f: number, dB: number, Q: number, sr: number) { const A = 10 ** (dB / 40), w = 2 * Math.PI * f / sr, c = Math.cos(w), a = Math.sin(w) / (2 * Q), r = 2 * Math.sqrt(A) * a, n = A + 1 - (A - 1) * c + r; return biquad(x, A * (A + 1 + (A - 1) * c + r) / n, -2 * A * (A - 1 + (A + 1) * c) / n, A * (A + 1 + (A - 1) * c - r) / n, 2 * (A - 1 - (A + 1) * c) / n, (A + 1 - (A - 1) * c - r) / n); }
/** integrated loudness after ITU-R BS.1770: K-weighting, 400 ms blocks, two gates */
export function loudness(ch: Float32Array[], sr: number): number {
  const K = ch.map(c => highpass(shelf(c, 1681.97, 4, 0.7072, sr), 38.14, 0.5003, sr)), B = Math.round(0.4 * sr), H = Math.round(0.1 * sr), z: number[] = []; for (let i = 0; i + B <= ch[0].length; i += H) { let s = 0; for (const c of K) for (let j = i; j < i + B; j++) s += c[j] * c[j]; z.push(s / B); }
  const L = (v: number) => -0.691 + 10 * Math.log10(v + 1e-20), mean = (a: number[]) => a.reduce((p, q) => p + q, 0) / Math.max(1, a.length), g = z.filter(v => L(v) > -70), r = L(mean(g)) - 10; return L(mean(g.filter(v => L(v) > r)));
}
/** highest value the curve through the samples reaches near each sample: four points between neighbours, 16 taps */
const TAPS = [1, 2, 3].map(p => Array.from({ length: 16 }, (_, i) => { const x = i - 7 - p / 4, w = 0.5 + 0.5 * Math.cos(Math.PI * x / 8.5); return x === 0 ? 1 : Math.sin(Math.PI * x) / (Math.PI * x) * w; }));
function peaks(ch: Float32Array[], floor: number) { const n = ch[0].length, o = new Float32Array(n); for (const c of ch) for (let i = 0; i < n; i++) { let m = Math.abs(c[i]); if (m > floor && i > 8 && i < n - 9) for (const t of TAPS) { let s = 0; for (let j = 0; j < 16; j++) s += c[i - 7 + j] * t[j]; m = Math.max(m, Math.abs(s)); } if (m > o[i]) o[i] = m; } return o; }
export function master(b: AudioBuffer, lufs: number, ceiling: number): AudioBuffer {
  const sr = b.sampleRate, n = b.length, L = highpass(b.getChannelData(0), 24, 0.707, sr), R = highpass(b.getChannelData(1), 24, 0.707, sr), M = new Float32Array(n), S = new Float32Array(n); for (let i = 0; i < n; i++) { M[i] = (L[i] + R[i]) / 2; S[i] = (L[i] - R[i]) / 2; } const T = highpass(S, 130, 0.707, sr); for (let i = 0; i < n; i++) { const e = i / sr, f = clamp(e / 0.03) * (e < 29 ? 1 : 0.5 + 0.5 * Math.cos(Math.PI * clamp((e - 29) / 0.985))); L[i] = (M[i] + T[i]) * f; R[i] = (M[i] - T[i]) * f; }
  const ahead = Math.round(0.004 * sr), rel = Math.exp(-1 / (0.16 * sr)), top = 10 ** (ceiling / 20); let g = 1;
  for (let pass = 0; pass < 3; pass++) { const k = 10 ** ((lufs - loudness([L, R], sr)) / 20); for (let i = 0; i < n; i++) { L[i] *= k; R[i] *= k; }
    const p = peaks([L, R], top * 0.6), want = new Float32Array(n + ahead + 1).fill(1); for (let i = 0; i < n; i++) want[i] = p[i] > top ? top / p[i] : 1;
    // lowest gain needed within the next 4 ms, then a ramp of the same length: the gain is already down when the peak arrives
    const lo = new Float32Array(n), dq: number[] = []; let head = 0; for (let i = 0; i < n + ahead; i++) { while (dq.length > head && want[dq[dq.length - 1]] >= want[i]) dq.pop(); dq.push(i); const at = i - ahead; if (at >= 0) { while (dq[head] < at) head++; lo[at] = want[dq[head]]; if (head > 4096) { dq.splice(0, head); head = 0; } } }
    g = 1; const env = new Float32Array(n); for (let i = 0; i < n; i++) { g = Math.min(lo[i], 1 - (1 - g) * rel); env[i] = g; } let s = ahead + 1; const ring = new Float32Array(ahead + 1).fill(1); for (let i = 0; i < n; i++) { const j = i % (ahead + 1); s += env[i] - ring[j]; ring[j] = env[i]; const v = s / (ahead + 1); L[i] *= v; R[i] *= v; } }
  const o = new AudioBuffer({ length: n, numberOfChannels: 2, sampleRate: sr }); o.copyToChannel(L as Float32Array<ArrayBuffer>, 0); o.copyToChannel(R as Float32Array<ArrayBuffer>, 1); return o;
}
