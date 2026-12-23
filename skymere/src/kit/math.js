// Small deterministic maths kit. No DOM, no WebGL, so it also runs in Node for the light bake.
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const smin = (a, b, k) => { const h = clamp(.5 + .5 * (b - a) / k); return lerp(b, a, h) - k * h * (1 - h); };
export const smax = (a, b, k) => -smin(-a, -b, k);

/** Seeded random generator: r() in 0..1, r.range(a,b), r.int(a,b) inclusive, r.pick(array), r.sign(), r.chance(p). */
export function rng(seed = 1) {
  let s = (seed * 2654435761) >>> 0 || 1;
  const r = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  r.range = (a, b) => a + (b - a) * r();
  r.int = (a, b) => a + Math.floor(r() * (b - a + 1));
  r.pick = a => a[Math.floor(r() * a.length)];
  r.sign = () => r() < .5 ? -1 : 1;
  r.chance = p => r() < p;
  return r;
}

const h3 = (x, y, z, s) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 2147483647 ^ 0x5bd1e995) + Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Value noise in 3D, 0..1. */
export function noise3(x, y, z, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
  let fx = x - xi, fy = y - yi, fz = z - zi;
  fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10); fz = fz * fz * fz * (fz * (fz * 6 - 15) + 10);
  const a = lerp(lerp(h3(xi, yi, zi, s), h3(xi + 1, yi, zi, s), fx), lerp(h3(xi, yi + 1, zi, s), h3(xi + 1, yi + 1, zi, s), fx), fy);
  const b = lerp(lerp(h3(xi, yi, zi + 1, s), h3(xi + 1, yi, zi + 1, s), fx), lerp(h3(xi, yi + 1, zi + 1, s), h3(xi + 1, yi + 1, zi + 1, s), fx), fy);
  return lerp(a, b, fz);
}
export const noise2 = (x, y, s = 0) => noise3(x, y, 7.31, s);
/** Fractal noise, roughly -1..1. */
export function fbm3(x, y, z, oct = 4, s = 0) { let v = 0, a = .5, n = 0; for (let i = 0; i < oct; i++) { v += a * (noise3(x, y, z, s + i) * 2 - 1); n += a; a *= .5; x = x * 2.03 + 11.3; y = y * 2.03 + 5.7; z = z * 2.03 + 3.1; } return v / n; }
export const fbm2 = (x, y, oct = 4, s = 0) => fbm3(x, y, 3.7, oct, s);

export const v3 = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]),
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  lerp: (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)],
};

/** Catmull-Rom through points; returns n+1 samples. */
export function spline(pts, n = 32, closed = false) {
  const out = [], L = pts.length, seg = closed ? L : L - 1;
  const P = i => closed ? pts[(i + L) % L] : pts[clamp(i, 0, L - 1)];
  for (let k = 0; k <= n; k++) {
    const u = k / n * seg, i = Math.min(Math.floor(u), seg - 1), t = u - i, a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2);
    out.push(a.map((_, j) => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)));
  }
  return out;
}
