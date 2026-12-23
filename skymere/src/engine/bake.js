// Light volume baker: sky visibility plus all lantern light with soft occlusion, on a voxel grid.
// Runs in Node (whole city) and in the browser (single-building preview).
import { rng } from '../kit/math.js';
import { mul, xform } from '../kit/builder.js';

/** items: [{asset, matrix}] ; solid: optional (x,y,z)=>bool for terrain. */
export function bakeVolume({ items, min, max, cell, solid, dirs = 40, log }) {
  const n = [0, 1, 2].map(k => Math.max(4, Math.round((max[k] - min[k]) / cell))), [nx, ny, nz] = n, W = nx * ny, size = W * nz, occ = new Uint8Array(size), lights = [];
  const cellOf = (x, y, z) => { const i = Math.floor((x - min[0]) / cell), j = Math.floor((y - min[1]) / cell), k = Math.floor((z - min[2]) / cell); return i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || k >= nz ? -1 : i + j * nx + k * W; };
  const walk = (asset, m) => {
    for (const l of asset.lights) lights.push({ ...l, pos: xform(m, l.pos) });
    for (const [name, c] of Object.entries(asset.chunks)) {
      if (name === 'detail') continue; const P = c.position, I = c.index, leaf = name === 'leaf', st = cell * .45;
      for (let q = 0; q < I.length; q += 3) {
        const T = [0, 1, 2].map(k => { const o = I[q + k] * 3; return xform(m, [P[o], P[o + 1], P[o + 2]]); }), [a, b, d] = T, e1 = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), e2 = Math.hypot(d[0] - a[0], d[1] - a[1], d[2] - a[2]), e3 = Math.hypot(d[0] - b[0], d[1] - b[1], d[2] - b[2]), N = Math.max(1, Math.ceil(Math.max(e1, e2, e3) / st));
        for (let i = 0; i <= N; i++) for (let j = 0; j <= N - i; j++) { const u = i / N, v = j / N, w = 1 - u - v, o = cellOf(a[0] * w + b[0] * u + d[0] * v, a[1] * w + b[1] * u + d[1] * v, a[2] * w + b[2] * u + d[2] * v); if (o >= 0) occ[o] = Math.max(occ[o], leaf ? 90 : 255); }
      }
    }
    asset.parts.forEach(p => walk(p.asset, mul(m, p.matrix)));
  };
  items.forEach(i => walk(i.asset, i.matrix)); log?.('voxelised', n, lights.length + ' lights');
  if (solid) for (let k = 0, o = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++, o++) if (solid(min[0] + (i + .5) * cell, min[1] + (j + .5) * cell, min[2] + (k + .5) * cell)) occ[o] = 255;
  // --- sky visibility by sweeping each direction through the grid
  const vis = new Float32Array(size), V = new Float32Array(size); let wsum = 0; const str = [1, nx, W];
  for (let q = 0; q < dirs; q++) {
    const y = .06 + .94 * (q + .5) / dirs, a = q * 2.399963, r = Math.sqrt(1 - y * y), d = [Math.cos(a) * r, y, Math.sin(a) * r], w = .45 + .55 * y; wsum += w;
    let A = 0; if (Math.abs(d[1]) > Math.abs(d[A])) A = 1; if (Math.abs(d[2]) > Math.abs(d[A])) A = 2; const B = (A + 1) % 3, C = (A + 2) % 3, s = Math.sign(d[A]), db = d[B] / Math.abs(d[A]), dc = d[C] / Math.abs(d[A]);
    const fb = Math.floor(db), fc = Math.floor(dc), tb = db - fb, tc = dc - fc, w00 = (1 - tb) * (1 - tc), w10 = tb * (1 - tc), w01 = (1 - tb) * tc, w11 = tb * tc;
    for (let h = 0; h < n[A]; h++) { const L = s > 0 ? n[A] - 1 - h : h, U = L + s, edge = U < 0 || U >= n[A];
      for (let c = 0; c < n[C]; c++) for (let b = 0; b < n[B]; b++) { const o = L * str[A] + b * str[B] + c * str[C]; let v = 1; if (!edge) { const g = (bb, cc) => bb < 0 || cc < 0 || bb >= n[B] || cc >= n[C] ? 1 : V[U * str[A] + bb * str[B] + cc * str[C]]; v = w00 * g(b + fb, c + fc) + w10 * g(b + fb + 1, c + fc) + w01 * g(b + fb, c + fc + 1) + w11 * g(b + fb + 1, c + fc + 1); } vis[o] += v * w; V[o] = v * (1 - occ[o] / 255 * .97); } }
  }
  for (let o = 0; o < size; o++) vis[o] /= wsum; log?.('sky visibility');
  // --- lanterns
  const R = new Float32Array(size), Gc = new Float32Array(size), Bc = new Float32Array(size), D = new Float32Array(size * 3);
  for (const l of lights) {
    const p = l.pos, rad = l.radius, lo = [0, 1, 2].map(k => Math.max(0, Math.floor((p[k] - rad - min[k]) / cell))), hi = [0, 1, 2].map(k => Math.min(n[k] - 1, Math.ceil((p[k] + rad - min[k]) / cell)));
    for (let k = lo[2]; k <= hi[2]; k++) for (let j = lo[1]; j <= hi[1]; j++) for (let i = lo[0]; i <= hi[0]; i++) {
      const x = min[0] + (i + .5) * cell - p[0], y = min[1] + (j + .5) * cell - p[1], z = min[2] + (k + .5) * cell - p[2], d2 = x * x + y * y + z * z, d = Math.sqrt(d2); if (d >= rad) continue;
      let t = 1; const m = Math.floor(d / (cell * .8)); for (let q = 2; q < m && t > .03; q++) { const f = q / m, o = cellOf(p[0] + x * f, p[1] + y * f, p[2] + z * f); if (o >= 0 && occ[o]) t *= 1 - occ[o] / 255 * .62; }
      const w = 1 - d2 / (rad * rad), e = l.intensity * w * w / (1 + d2 / (2.2 + cell * cell * .5)) * t, o = i + j * nx + k * W; R[o] += e * l.color[0] ** 2.2; Gc[o] += e * l.color[1] ** 2.2; Bc[o] += e * l.color[2] ** 2.2; D[o * 3] -= x / (d + .3) * e; D[o * 3 + 1] -= y / (d + .3) * e; D[o * 3 + 2] -= z / (d + .3) * e;
    }
  }
  log?.('lanterns');
  // --- solid cells borrow from open neighbours, so walls read the air in front of them
  const nb = [1, -1, nx, -nx, W, -W];
  for (let pass = 0; pass < 2; pass++) { const src = occ.slice(); for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const o = i + j * nx + k * W; if (src[o] < 200) continue; let c = 0, v = 0, r = 0, g = 0, b = 0, x = 0, y = 0, z = 0; for (const q of nb) if (src[o + q] < 200) { const e = o + q; c++; v += vis[e]; r += R[e]; g += Gc[e]; b += Bc[e]; x += D[e * 3]; y += D[e * 3 + 1]; z += D[e * 3 + 2]; } if (c) { vis[o] = Math.max(vis[o] * .5, v / c); R[o] = r / c; Gc[o] = g / c; Bc[o] = b / c; D[o * 3] = x / c; D[o * 3 + 1] = y / c; D[o * 3 + 2] = z / c; occ[o] = 199; } } }
  const L8 = new Uint8Array(size * 4), D8 = new Uint8Array(size * 4), enc = x => Math.min(255, Math.sqrt(x / 9) * 255 + .5);
  for (let o = 0; o < size; o++) { L8[o * 4] = enc(R[o]); L8[o * 4 + 1] = enc(Gc[o]); L8[o * 4 + 2] = enc(Bc[o]); L8[o * 4 + 3] = 255; const x = D[o * 3], y = D[o * 3 + 1], z = D[o * 3 + 2], l = Math.hypot(x, y, z) || 1; D8[o * 4] = (x / l * .5 + .5) * 255; D8[o * 4 + 1] = (l === 1 && !x ? 1 : y / l * .5 + .5) * 255; D8[o * 4 + 2] = (z / l * .5 + .5) * 255; D8[o * 4 + 3] = Math.min(255, vis[o] * 1.06 * 255); }
  return { n, min, size: n.map(k => k * cell), cell, L: L8, D: D8, lights };
}

/** 64³ tileable noise: r = smooth fractal, g = billowy cells, b = fine, a = white. */
export function noiseVolume(S = 64) {
  const out = new Uint8Array(S * S * S * 4), lat = (N, seed) => { const r = rng(seed), g = new Float32Array(N * N * N); for (let i = 0; i < g.length; i++) g[i] = r(); return (x, y, z) => { x *= N; y *= N; z *= N; const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); let u = x - i, v = y - j, w = z - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); const G = (a, b, c) => g[(a % N) + (b % N) * N + (c % N) * N * N], L = (a, b, t) => a + (b - a) * t; return L(L(L(G(i, j, k), G(i + 1, j, k), u), L(G(i, j + 1, k), G(i + 1, j + 1, k), u), v), L(L(G(i, j, k + 1), G(i + 1, j, k + 1), u), L(G(i, j + 1, k + 1), G(i + 1, j + 1, k + 1), u), v), w); }; };
  const cells = (N, seed) => { const r = rng(seed), p = Array.from({ length: N * N * N }, () => [r(), r(), r()]); return (x, y, z) => { x *= N; y *= N; z *= N; const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); let m = 9; for (let c = -1; c <= 1; c++) for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const q = p[((i + a + N) % N) + ((j + b + N) % N) * N + ((k + c + N) % N) * N * N], dx = i + a + q[0] - x, dy = j + b + q[1] - y, dz = k + c + q[2] - z, d = dx * dx + dy * dy + dz * dz; if (d < m) m = d; } return 1 - Math.sqrt(m); }; };
  const a = [4, 8, 16, 32].map((N, i) => lat(N, 11 + i)), b = [4, 8, 16].map((N, i) => cells(N, 31 + i)), f = [16, 32].map((N, i) => lat(N, 51 + i)), rr = rng(77);
  const F = [new Float32Array(S ** 3), new Float32Array(S ** 3), new Float32Array(S ** 3)]; let o = 0;
  for (let z = 0; z < S; z++) for (let y = 0; y < S; y++) for (let x = 0; x < S; x++, o++) { const u = x / S, v = y / S, w = z / S; F[0][o] = a[0](u, v, w) * .5 + a[1](u, v, w) * .27 + a[2](u, v, w) * .15 + a[3](u, v, w) * .08; F[1][o] = b[0](u, v, w) * .58 + b[1](u, v, w) * .28 + b[2](u, v, w) * .14; F[2][o] = f[0](u, v, w) * .6 + f[1](u, v, w) * .4; }
  F.forEach((c, k) => { let lo = 1e9, hi = -1e9; for (const v of c) { if (v < lo) lo = v; if (v > hi) hi = v; } for (let i = 0; i < c.length; i++) out[i * 4 + k] = (c[i] - lo) / (hi - lo) * 255; }); for (let i = 0; i < S ** 3; i++) out[i * 4 + 3] = rr() * 255; return out;
}
