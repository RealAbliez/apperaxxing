/** Deterministic randomness. Nothing in the film may use Math.random(), Date or performance.now() for content. */
export function hashStr(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return h >>> 0;
}
export class Rng {
  private a: number;
  /** { state } takes the generator's start value as it is, to keep a look whose seed text has changed */
  constructor(seed: number | string | { state: number }) { this.a = (typeof seed === 'object' ? seed.state : typeof seed === 'string' ? hashStr(seed) : (seed * 2654435761) >>> 0) || 1; for (let i = 0; i < 4; i++) this.next(); }
  /** mulberry32 */
  next(): number {
    let t = (this.a = (this.a + 0x6d2b79f5) | 0);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  range(a: number, b: number) { return a + (b - a) * this.next(); }
  /** inclusive integer */
  int(a: number, b: number) { return Math.floor(a + (b - a + 1) * this.next()); }
  chance(p: number) { return this.next() < p; }
  sign() { return this.next() < 0.5 ? -1 : 1; }
  pick<T>(arr: readonly T[]): T { return arr[Math.min(arr.length - 1, Math.floor(this.next() * arr.length))]; }
  /** weighted pick: [[item, weight], ...] */
  weighted<T>(arr: readonly (readonly [T, number])[]): T {
    let s = 0; for (const a of arr) s += a[1];
    let r = this.next() * s; for (const a of arr) { r -= a[1]; if (r <= 0) return a[0]; }
    return arr[arr.length - 1][0];
  }
  gauss(mean = 0, sd = 1) { const u = Math.max(1e-9, this.next()), v = this.next(); return mean + sd * Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185307 * v); }
  shuffle<T>(a: T[]): T[] { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.next() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  /** independent child stream: adding calls in one place never shifts another */
  fork(label: string | number) { return new Rng(hashStr(this.a + ':' + label)); }
}
export const fract = (x: number) => x - Math.floor(x);
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smoothstep = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** zero velocity AND zero acceleration at both ends: heavy camera moves */
export const smootherstep = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a)); return t * t * t * (t * (6 * t - 15) + 10); };
export function hash1(n: number): number { let x = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16; return (x >>> 0) / 4294967296; }
export const hash2 = (x: number, y: number) => hash1((Math.imul(x | 0, 73856093) ^ Math.imul(y | 0, 19349663)) | 0);
export const hash3 = (x: number, y: number, z: number) => hash1((Math.imul(x | 0, 73856093) ^ Math.imul(y | 0, 19349663) ^ Math.imul(z | 0, 83492791)) | 0);
const s5 = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
/** smooth value noise in [0,1] */
export function noise1(x: number, seed = 0) { const i = Math.floor(x), f = s5(x - i); return lerp(hash2(i, seed), hash2(i + 1, seed), f); }
export function noise2(x: number, y: number, seed = 0) {
  const i = Math.floor(x), j = Math.floor(y), u = s5(x - i), v = s5(y - j);
  return lerp(lerp(hash3(i, j, seed), hash3(i + 1, j, seed), u), lerp(hash3(i, j + 1, seed), hash3(i + 1, j + 1, seed), u), v);
}
export function noise3(x: number, y: number, z: number, seed = 0) {
  const k = Math.floor(z), w = s5(z - k);
  return lerp(noise2(x, y, seed + k * 7919), noise2(x, y, seed + (k + 1) * 7919), w);
}
export function fbm2(x: number, y: number, oct = 4, seed = 0) { let a = 0.5, s = 0, n = 0; for (let i = 0; i < oct; i++) { s += a * noise2(x, y, seed + i * 101); n += a; a *= 0.5; x *= 2.03; y *= 2.03; } return s / n; }
/** Sign/lamp flicker in [0,1]. Must match GLSL_COMMON flicker(). seed 0 = never flickers. */
export function flicker(seed: number, t: number): number {
  if (seed <= 0) return 1;
  const hum = 0.96 + 0.04 * Math.sin(t * 37.7 + seed * 91.7);
  if (fract(seed * 7.13) < 0.8) return hum;                // most only hum
  const cell = Math.floor(t * 9);                            // a few are failing
  return fract(Math.sin(cell * 12.9898 + seed * 78.233) * 43758.5453) < 0.22 ? 0.25 : hum;
}
