"""Lawn with a thick grass lip: a calm top, then tongues of turf that hang over the rock."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from scipy.spatial import Delaunay
import kit, mesh, sculpt
from mesh import smooth

def noise1(x, seed): x = np.asarray(x, float).ravel(); return kit.noise(np.c_[x, np.zeros_like(x), np.full_like(x, 0.5)], seed)
def noise2(x, y, seed): return kit.noise(np.c_[np.ravel(x), np.ravel(y), np.full(np.size(x), 0.5)], seed).reshape(np.shape(x))

def lawn(part, coast, height, seed=1, step=lambda P: 1.0, lip=lambda P: np.ones(len(P)), spacing=6.0, hang=(0.7, 2.6), over=(0.5, 1.7), fine=None, shade=None, inner=7.0, keep=None, snap=None, grass=None):
    """coast = rock.Outline, height(x, y) -> z of the top. step(points) = distance between the columns of the lip (m).
    lip(points) = 0..1 how much of a grass lip there is (0 at waterfalls, walls). hang = shortest and longest tongue, over = overhang in metres.
    grass = (part, tufts per metre at points, options of grass.along): blades along the edge. The underside is closed with a sheet of soil, so nobody looks through from below."""
    g = kit.rng(seed); P = coast.P; st = np.clip(step(P), 0.25, 4); s = [0.0]
    while s[-1] < coast.n - 0.3: s.append(s[-1] + float(np.interp(s[-1], np.arange(coast.n), st)))
    s = np.array(s[:-1]) * coast.n / s[-1]; n = len(s); i = s.astype(int) % coast.n; f = (s - np.floor(s))[:, None]; C = P[i] * (1 - f) + P[(i + 1) % coast.n] * f; w = np.minimum(1, lip(C))
    d = np.roll(P, -3, 0) - np.roll(P, 3, 0); N = np.c_[d[:, 1], -d[:, 0]]; N /= np.linalg.norm(N, axis=1)[:, None]; k = np.exp(-0.5 * (np.arange(-9, 10) / 4.0) ** 2); k /= k.sum(); N = sum(np.roll(N, q - 9, 0) * k[q] for q in range(19)); N /= np.linalg.norm(N, axis=1)[:, None]; N = N[i] * (1 - f) + N[(i + 1) % coast.n] * f; N /= np.linalg.norm(N, axis=1)[:, None]
    # torn sod: wedges of different width and length, each column a little longer or shorter than its neighbour
    T = np.zeros(n); c = 0.0; L = coast.n; wide = max(1.0, 1.3 * float(np.median(st)))
    while c < L:
        ww = g.uniform(0.25, 1.0) * wide * (1.6 if g.random() < 0.15 else 1); ln = g.uniform(0, 1) ** 1.7 * (hang[1] - hang[0]); x = np.abs((s - c + L / 2) % L - L / 2) / ww; T = np.maximum(T, ln * np.maximum(1 - x, 0) ** 0.85); c += ww * g.uniform(0.6, 1.6)
    T += g.uniform(-0.22, 0.26, n) * hang[0]; T = (hang[0] + T) * (0.25 + 0.75 * w); ov = (over[0] + (over[1] - over[0]) * (0.5 + 0.5 * noise1(s / 8, seed + 1)) + 0.22 * (over[1] - over[0]) * noise1(s / 1.3, seed + 9)) * w - 0.6 * (1 - w); D = (0.22 + 0.30 * (0.5 + 0.5 * noise1(s / 14, seed + 2))) * (0.3 + 0.7 * w); fold = noise1(s / 0.75, seed + 3) * 0.12 + noise1(s / 2.1, seed + 4) * 0.13
    rows = [(-inner, 0, 0, 0), (-3.6, 0.03, 0, 0.1), (-1.5, 0.12, 0, 0.35), (-0.3, 0.38, 0.0, 0.6), (0.55, 0.72, 0.0, 0.9), (0.93, 1.0, 0.10, 1.0), (1.0, 1.0, 0.36, 1.0), (0.95, 1.0, 0.72, 1.0), (0.80, 1.0, 1.0, 1.0), (0.35, 1.0, 0.72, 0.6), (-1.1, 1.0, 0.55, 0), (-inner, 1.0, 1.0, 0)]
    V, U, K = [], [], []; prev = uv = None
    for j, (o, dr, th, fo) in enumerate(rows):
        off = ov * o if 0 <= o else np.full(n, o); off = off + fold * fo * (0.4 + 0.6 * w); q = C + N * off[:, None]; z = height(q[:, 0], q[:, 1]) - D * dr - (T * th if j < 9 else np.minimum(T, hang[0] * 1.3) * th) - (0.9 + 0.35 * noise1(s / 3, seed + 8) if j == 11 else 0); p = np.c_[q, z]
        uv = q.copy() if j == 0 else uv + N * np.linalg.norm(p - prev, axis=1)[:, None]; prev = p; V.append(p); U.append(uv.copy()); K.append(np.full(n, j / 11.0))
    if grass is not None: import grass as gr; gr.along(grass[0], np.stack(V), smooth(0.55, 0.9, w) * (1 if snap is None else ~snap(V[6])[0] & ~snap(V[3])[0]), grass[1], seed=seed + 60, **grass[2])
    m = len(rows); ring = np.vstack(V); RU = np.vstack(U); F, FU = [], []
    a = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); b = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); R = np.vstack([np.c_[a, a + n, b], np.c_[b, a + n, b + n]]); earth = np.tile(np.repeat(np.arange(m - 1) >= 9, n), 2)
    # inner meadow
    lo, hi = P.min(0), P.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], spacing), np.arange(lo[1], hi[1], spacing)); I = np.c_[X.ravel(), Y.ravel()] + g.uniform(-0.33, 0.33, (X.size, 2)) * spacing; dist = coast.inside(I[:, 0], I[:, 1]); I = I[dist < -inner - spacing * 0.45]
    if fine is not None: X, Y = np.meshgrid(np.arange(lo[0], hi[0], spacing / 2), np.arange(lo[1], hi[1], spacing / 2)); J = np.c_[X.ravel(), Y.ravel()] + g.uniform(-0.3, 0.3, (X.size, 2)) * spacing / 2; J = J[(coast.inside(J[:, 0], J[:, 1]) < -inner - spacing * 0.3) & (fine(J) > 0.5)]; I = np.vstack([I[fine(I) <= 0.5], J])
    A = np.vstack([ring[:n, :2], I]); T2 = Delaunay(A).simplices; cen = A[T2].mean(1); from_ring = np.stack([ring[:n, 0], ring[:n, 1]], 1); import rock; T2 = T2[rock._poly_dist(from_ring, cen[:, 0].copy(), cen[:, 1].copy()) < -1e-3]
    e = A[T2]; flip = np.cross(np.c_[e[:, 1] - e[:, 0], np.zeros(len(e))], np.c_[e[:, 2] - e[:, 0], np.zeros(len(e))])[:, 2] < 0; T2[flip] = T2[flip][:, ::-1]
    base = len(ring); allV = np.vstack([ring, np.c_[I, height(I[:, 0], I[:, 1])]]); allU = np.vstack([RU, I]); depth = np.r_[np.concatenate(K), np.zeros(len(I))]; idx = np.where(T2 < n, T2, T2 - n + base)
    low = len(allV); allV = np.vstack([allV, allV[base:] - [0, 0, 1.5]]); allU = np.vstack([allU, I]); depth = np.r_[depth, np.ones(len(I))]; bed = np.where(T2 < n, T2 + (m - 1) * n, T2 - n + low)[:, ::-1]; F = np.vstack([R, idx, bed]); earth = np.r_[earth, np.zeros(len(idx), bool), np.ones(len(bed), bool)]
    # orientation of the lip follows the outline, which runs counter-clockwise
    if keep is not None: q = keep(allV[F].mean(1)); F, earth = F[q], earth[q]
    if snap is not None:  # a gorge: triangles inside go, corners that still reach into it move to its edge
        z0 = allV[:, 2].copy(); gone, allV = snap(allV); allV[low:, 2] = np.minimum(allV[low:, 2], z0[low:]); q = np.where(earth, ~gone[F].any(1), ~gone[F].all(1)); F, earth = F[q], earth[q]; allU = np.where(np.arange(len(allV))[:, None] < base, allU, allV[:, :2])
    x, y = allV[:, 0], allV[:, 1]; big = noise2(x / 21, y / 21, seed + 6); mid = noise2(x / 7, y / 7, seed + 7); t = np.ones((len(allV), 3)); t *= 1 - 0.10 * smooth(0.0, 0.8, big)[:, None] * [1.0, 0.45, 0.7]; t *= 1 - 0.10 * smooth(0.0, 0.8, -big)[:, None] * [0.2, 0.35, 1.6]; t *= 1 + 0.05 * mid[:, None] - 0.03
    j = depth * 11; lit = (smooth(3.0, 4.8, j) * smooth(6.4, 5.2, j))[:, None]; hangs = smooth(5.2, 8.0, j)[:, None]; t *= 1 + lit * [0.06, 0.03, -0.16]; t = t * (1 - hangs) + t * hangs * [0.56, 0.72, 0.74]; streak = np.r_[np.tile(noise1(s / 0.45, seed + 11), m), np.zeros(len(allV) - m * n)][:, None]; t *= 1 + 0.16 * streak * smooth(3.5, 5.5, j)[:, None]
    dirt = np.zeros(len(allV), bool); dirt[F[earth]] = True; soil = np.ones((len(allV), 3)) * [0.58, 0.47, 0.40] * (1 + 0.2 * noise2(x / 1.7, y / 1.7, seed + 12))[:, None]
    if shade is not None: t *= shade(allV)
    for q, mat, c in ((F[~earth], 'turf', np.clip(t, 0, 1)), (F[earth], 'rock_cliff', soil)): W, Q = sculpt._compact(allV, q); keep = np.unique(q); part.mesh(W, Q.tolist(), mat, allU[q].reshape(-1, 2), None, (1, 1, 1), 0.5, 0.0, None, c[keep])
    print(f'[turf] {part.name}: {len(F):,} tris, {earth.sum():,} of them soil'); return part
