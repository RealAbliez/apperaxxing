/** The sound workshop: noise, rooms, automation, and a tape on which thousands of small events (drops, bubbles, knocks) are written sample by sample. Same seeds, same film, every time. */
import { Rng, clamp } from '../../core/rng';

export const LEN = 30, TAU = Math.PI * 2;
export type Fn = (t: number) => number;
/** smooth line through [time, value] points, flat outside them */
export const line = (...p: [number, number][]): Fn => t => { if (t <= p[0][0]) return p[0][1]; for (let i = 1; i < p.length; i++) if (t < p[i][0]) { const [a, u] = p[i - 1], [b, v] = p[i], k = (t - a) / (b - a); return u + (v - u) * k * k * (3 - 2 * k); } return p[p.length - 1][1]; };
export const amp = (d: number) => d <= -80 ? 0 : 10 ** (d / 20);
/** the same line, but the values are decibels; -80 is silence */
export const level = (...p: [number, number][]): Fn => { const f = line(...p); return t => amp(f(t)); };
/** slow random wander, about -1..1, `hz` turns a second */
export const wander = (seed: number | string, hz: number): Fn => { const r = new Rng(seed), v = Array.from({ length: Math.ceil(LEN * hz) + 4 }, () => r.range(-1, 1)); return t => { const x = Math.max(0, t) * hz, i = Math.floor(x), k = x - i, s = k * k * (3 - 2 * k); return (v[i] ?? 0) * (1 - s) + (v[i + 1] ?? 0) * s; }; };
export const midi = (n: number) => 440 * 2 ** ((n - 69) / 12);

type Room = 'street' | 'canyon' | 'wall';
export interface BusOpt { gain?: number | Fn; pan?: number | Fn; street?: number; canyon?: number; wall?: number; /** 0 = only the rooms hear it */ dry?: number }

export class Kit {
  readonly sr: number; readonly mix: GainNode; private rooms: Record<Room, AudioNode>; private noises = new Map<string, AudioBuffer>(); private n = 0;
  constructor(readonly ctx: OfflineAudioContext) {
    this.sr = ctx.sampleRate; this.mix = ctx.createGain(); this.mix.connect(ctx.destination);
    const room = (sec: number, low: number, high: number, rise: number, seed: string, g: number) => { const c = ctx.createConvolver(), v = ctx.createGain(); c.buffer = this.impulse(sec, low, high, rise, seed); v.gain.value = g; c.connect(v).connect(this.mix); return c; };
    this.rooms = { street: room(0.9, 0.16, 0.09, 0.004, 'street', 1), canyon: room(3, 0.62, 0.24, 0.02, 'canyon', 1), wall: room(6, 1.35, 0.42, 0.16, 'wall', 1) };
  }
  /** a room: two decorrelated tails whose treble dies first */
  private impulse(sec: number, low: number, high: number, rise: number, seed: string) {
    const n = Math.floor(sec * this.sr), b = this.ctx.createBuffer(2, n, this.sr), k = 1 - Math.exp(-TAU * 900 / this.sr);
    for (let c = 0; c < 2; c++) { const r = new Rng('room-' + seed + c), d = b.getChannelData(c); let lo = 0; for (let i = 0; i < n; i++) { const t = i / this.sr, w = r.next() * 2 - 1; lo += (w - lo) * k; d[i] = (1 - Math.exp(-t / rise)) * (lo * 2.6 * Math.exp(-t / low) + (w - lo) * 0.5 * Math.exp(-t / high)) * clamp((sec - t) / (sec * 0.2)); } }
    return b;
  }
  /** follow a function of film time */
  follow(p: AudioParam, f: number | Fn, t0 = 0, t1 = LEN, hz = 120) { if (typeof f === 'number') { p.value = f; return; } t0 = Math.max(0, t0); const n = Math.max(2, Math.ceil((t1 - t0) * hz)), v = new Float32Array(n); for (let i = 0; i < n; i++) v[i] = f(t0 + (t1 - t0) * i / (n - 1)); p.value = v[0]; p.setValueCurveAtTime(v, t0, t1 - t0); }
  gain(v: number | Fn = 1, t0 = 0, t1 = LEN) { const g = this.ctx.createGain(); this.follow(g.gain, v, t0, t1); return g; }
  filter(type: BiquadFilterType, f: number | Fn, q = 0.7, t0 = 0, t1 = LEN) { const b = this.ctx.createBiquadFilter(); b.type = type; b.Q.value = q; this.follow(b.frequency, f, t0, t1); return b; }
  /** a channel strip: level, place, and how much of it each room hears */
  bus(o: BusOpt = {}): GainNode {
    const g = this.gain(o.gain ?? 1); let end: AudioNode = g; if (o.pan !== undefined) { const p = this.ctx.createStereoPanner(); this.follow(p.pan, o.pan); g.connect(p); end = p; }
    if (o.dry !== 0) { if (o.dry === undefined) end.connect(this.mix); else end.connect(this.gain(o.dry)).connect(this.mix); }
    for (const r of ['street', 'canyon', 'wall'] as Room[]) if (o[r]) end.connect(this.gain(o[r])).connect(this.rooms[r]); return g;
  }
  /** a wide bed of noise, both sides independent. pink falls 3 dB an octave, brown 6 */
  noise(kind: 'white' | 'pink' | 'brown', t0 = 0, t1 = LEN): AudioBufferSourceNode {
    let b = this.noises.get(kind); if (!b) { const n = Math.floor(11.3 * this.sr), f = Math.floor(0.25 * this.sr); b = this.ctx.createBuffer(2, n, this.sr);
      for (let c = 0; c < 2; c++) { const r = new Rng('noise-' + kind + c), d = new Float32Array(n + f); let a = 0, e = 0, h = 0, l = 0; const k = 48000 / this.sr; for (let i = 0; i < n + f; i++) { const w = r.next() * 2 - 1; if (kind === 'white') d[i] = w * 0.5; else if (kind === 'pink') { a = 0.99765 ** k * a + w * 0.0990460 * k; e = 0.96300 ** k * e + w * 0.2965164 * k; h = 0.57 ** k * h + w * 1.0526913 * k; d[i] = (a + e + h + w * 0.1848) * 0.13; } else { l = l * 0.9975 ** k + w * 0.05 * k; d[i] = l * 0.75; } }
        const o = b.getChannelData(c); for (let i = 0; i < n; i++) o[i] = i < f ? d[i] * Math.sqrt(i / f) + d[n + i] * Math.sqrt(1 - i / f) : d[i]; /* the loop has no seam */ } this.noises.set(kind, b); }
    const s = this.ctx.createBufferSource(); s.buffer = b; s.loop = true; s.start(Math.max(0, t0), (this.n++ * 2.37 + 0.4) % 10); s.stop(Math.min(LEN, t1)); return s;
  }
  osc(type: OscillatorType, f: number | Fn, t0 = 0, t1 = LEN, cents = 0) { const o = this.ctx.createOscillator(); o.type = type; o.detune.value = cents; this.follow(o.frequency, f, t0, t1); o.start(Math.max(0, t0)); o.stop(Math.min(LEN, t1)); return o; }
  /** source -> a -> b -> ... */
  chain(...n: AudioNode[]) { for (let i = 1; i < n.length; i++) n[i - 1].connect(n[i]); return n[n.length - 1]; }
  tape(t0: number, t1: number, seed: string) { return new Tape(this, t0, t1, seed); }
  play(data: Float32Array[], t0: number, to: AudioNode, rate = 1) { const b = this.ctx.createBuffer(data.length, data[0].length, this.sr); data.forEach((d, c) => b.copyToChannel(d as Float32Array<ArrayBuffer>, c)); const s = this.ctx.createBufferSource(); s.buffer = b; s.playbackRate.value = rate; s.connect(to); s.start(t0); return s; }
}
export class Tape {
  readonly L: Float32Array; readonly R: Float32Array; readonly r: Rng;
  constructor(private k: Kit, readonly t0: number, readonly t1: number, seed: string) { const n = Math.ceil((t1 - t0) * k.sr); this.L = new Float32Array(n); this.R = new Float32Array(n); this.r = new Rng('tape-' + seed); }
  private put(i: number, v: number, l: number, r: number) { this.L[i] += v * l; this.R[i] += v * r; }
  /** something small that rings: a drop, a bubble, a knock. `bend` > 0 slides up as a closing bubble does */
  ping(t: number, f: number, tau: number, a: number, pan = 0, bend = 0, soft = 0.0006) {
    const sr = this.k.sr, i0 = Math.round((t - this.t0) * sr), n = Math.ceil(tau * 7 * sr), gl = Math.cos((pan + 1) * Math.PI / 4) * a, gr = Math.sin((pan + 1) * Math.PI / 4) * a, d = Math.exp(-1 / (tau * sr)), s = Math.exp(-1 / (soft * sr)); let e = 1, q = 1, ph = 0;
    for (let i = 0; i < n; i++) { const j = i0 + i; e *= d; q *= s; ph += TAU * f * (1 + bend * (1 - e)) / sr; if (j >= 0 && j < this.L.length) this.put(j, Math.sin(ph) * e * (1 - q), gl, gr); }
  }
  /** a breath of noise between two corner frequencies */
  puff(t: number, rise: number, fall: number, lo: number, hi: number, a: number, pan = 0) {
    const sr = this.k.sr, i0 = Math.round((t - this.t0) * sr), n = Math.ceil((rise + fall * 6) * sr), gl = Math.cos((pan + 1) * Math.PI / 4) * a, gr = Math.sin((pan + 1) * Math.PI / 4) * a, kl = 1 - Math.exp(-TAU * lo / sr), kh = 1 - Math.exp(-TAU * hi / sr), q = new Rng(1 + Math.floor(this.r.next() * 1e9)) /* its own noise: the next event falls where it does at any sample rate */; let x = 0, y = 0, z = 0;
    for (let i = 0; i < n; i++) { const w = q.next() * 2 - 1, u = i / sr, j = i0 + i; x += (w - x) * kh; y += (x - y) * kh; z += (y - z) * kl; const e = u < rise ? Math.sin(u / rise * Math.PI / 2) ** 2 : Math.exp(-(u - rise) / fall); if (j >= 0 && j < this.L.length) this.put(j, (y - z) * e, gl, gr); }
  }
  /** events at random moments, `rate` a second */
  scatter(rate: number | Fn, f: (t: number, r: Rng) => void) { const top = typeof rate === 'number' ? rate : Math.max(...Array.from({ length: 60 }, (_, i) => rate(this.t0 + (this.t1 - this.t0) * i / 59))) * 1.1; let t = this.t0; for (;;) { t -= Math.log(1 - this.r.next()) / top; if (t >= this.t1) return; const keep = this.r.next(); if (typeof rate === 'number' || keep < rate(t) / top) f(t, this.r); } }
  to(n: AudioNode) { return this.k.play([this.L, this.R], this.t0, n); }
}
