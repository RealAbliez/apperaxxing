"""Lawn with a thick grass lip: a calm top, then tongues of turf that hang over the rock."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from scipy.spatial import Delaunay
import kit, mesh
from mesh import smooth

def noise1(x, seed): x = np.asarray(x, float).ravel(); return kit.noise(np.c_[x, np.zeros_like(x), np.full_like(x, 0.5)], seed)
def noise2(x, y, seed): return kit.noise(np.c_[np.ravel(x), np.ravel(y), np.full(np.size(x), 0.5)], seed).reshape(np.shape(x))

def lawn(part, coast, height, seed=1, step=lambda P: 1.0, lip=lambda P: np.ones(len(P)), spacing=6.0, hang=(0.7, 2.6), over=(0.5, 1.7), fine=None, shade=None, inner=7.0, keep=None, snap=None):
    """coast = rock.Outline, height(x, y) -> z of the top. step(points) = distance between the columns of the lip (m).
    lip(points) = 0..1 how much of a grass lip there is (0 at waterfalls, walls). hang = shortest and longest tongue, over = overhang in metres."""
    g = kit.rng(seed); P = coast.P; st = np.clip(step(P), 0.25, 4); s = [0.0]
    while s[-1] < coast.n - 0.3: s.append(s[-1] + float(np.interp(s[-1], np.arange(coast.n), st)))
    s = np.array(s[:-1]) * coast.n / s[-1]; n = len(s); i = s.astype(int) % coast.n; f = (s - np.floor(s))[:, None]; C = P[i] * (1 - f) + P[(i + 1) % coast.n] * f; w = np.minimum(1, lip(C))
    d = np.roll(P, -3, 0) - np.roll(P, 3, 0); N = np.c_[d[:, 1], -d[:, 0]]; N /= np.linalg.norm(N, axis=1)[:, None]; k = np.exp(-0.5 * (np.arange(-9, 10) / 4.0) ** 2); k /= k.sum(); N = sum(np.roll(N, q - 9, 0) * k[q] for q in range(19)); N /= np.linalg.norm(N, axis=1)[:, None]; N = N[i] * (1 - f) + N[(i + 1) % coast.n] * f; N /= np.linalg.norm(N, axis=1)[:, None]
    # tongues of different width and length, a few of them long
    T = np.zeros(n); c = 0.0; L = coast.n
    while c < L:
        ww = g.uniform(0.9, 3.0); ln = g.uniform(0, 1) ** 1.8 * (hang[1] - hang[0]); x = np.abs((s - c + L / 2) % L - L / 2) / ww; T = np.maximum(T, ln * np.maximum(1 - x * x, 0) ** 0.6); c += ww * g.uniform(0.7, 1.7)
    T = (hang[0] + T) * (0.25 + 0.75 * w); ov = (over[0] + (over[1] - over[0]) * (0.5 + 0.5 * noise1(s / 8, seed + 1)) + 0.12 * (T - hang[0])) * w - 0.6 * (1 - w); D = (0.35 + 0.45 * (0.5 + 0.5 * noise1(s / 14, seed + 2))) * (0.3 + 0.7 * w); fold = noise1(s / 0.75, seed + 3) * 0.11 + noise1(s / 2.1, seed + 4) * 0.13
    rows = [(-inner, 0, 0, 0), (-3.6, 0.03, 0, 0.1), (-1.7, 0.16, 0, 0.35), (-0.45, 0.45, 0.0, 0.6), (0.45, 0.8, 0.05, 0.8), (0.88, 1.0, 0.24, 1.0), (1.0, 1.0, 0.5, 1.0), (0.9, 1.0, 0.8, 1.0), (0.66, 1.0, 1.0, 0.9), (0.2, 1.0, 0.86, 0.5), (-1.3, 1.0, 0.62, 0)]
    V, U, K = [], [], []; prev = uv = None
    for j, (o, dr, th, fo) in enumerate(rows):
        off = np.full(n, o) if o < 0 and j < 4 else ov * o if o >= 0 else np.full(n, o); off = off + fold * fo * (0.4 + 0.6 * w); q = C + N * off[:, None]; z = height(q[:, 0], q[:, 1]) - D * dr - T * th + (0.10 * noise1(s / 0.9 + 50, seed + 5) * w if j in (7, 8) else 0); p = np.c_[q, z]
        uv = q.copy() if j == 0 else uv + N * np.linalg.norm(p - prev, axis=1)[:, None]; prev = p; V.append(p); U.append(uv.copy()); K.append(np.full(n, j / (len(rows) - 1)))
    m = len(rows); ring = np.vstack(V); RU = np.vstack(U); F, FU = [], []
    a = (np.arange(m - 1)[:, None] * n + np.arange(n)).ravel(); b = (np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel(); R = np.vstack([np.c_[a, a + n, b], np.c_[b, a + n, b + n]])
    # inner meadow
    lo, hi = P.min(0), P.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], spacing), np.arange(lo[1], hi[1], spacing)); I = np.c_[X.ravel(), Y.ravel()] + g.uniform(-0.33, 0.33, (X.size, 2)) * spacing; dist = coast.inside(I[:, 0], I[:, 1]); I = I[dist < -inner - spacing * 0.45]
    if fine is not None: X, Y = np.meshgrid(np.arange(lo[0], hi[0], spacing / 2), np.arange(lo[1], hi[1], spacing / 2)); J = np.c_[X.ravel(), Y.ravel()] + g.uniform(-0.3, 0.3, (X.size, 2)) * spacing / 2; J = J[(coast.inside(J[:, 0], J[:, 1]) < -inner - spacing * 0.3) & (fine(J) > 0.5)]; I = np.vstack([I[fine(I) <= 0.5], J])
    A = np.vstack([ring[:n, :2], I]); T2 = Delaunay(A).simplices; cen = A[T2].mean(1); from_ring = np.stack([ring[:n, 0], ring[:n, 1]], 1); import rock; T2 = T2[rock._poly_dist(from_ring, cen[:, 0].copy(), cen[:, 1].copy()) < -1e-3]
    e = A[T2]; flip = np.cross(np.c_[e[:, 1] - e[:, 0], np.zeros(len(e))], np.c_[e[:, 2] - e[:, 0], np.zeros(len(e))])[:, 2] < 0; T2[flip] = T2[flip][:, ::-1]
    base = len(ring); allV = np.vstack([ring, np.c_[I, height(I[:, 0], I[:, 1])]]); allU = np.vstack([RU, I]); depth = np.r_[np.concatenate(K), np.zeros(len(I))]; idx = np.where(T2 < n, T2, T2 - n + base); F = np.vstack([R, idx])
    # orientation of the lip follows the outline, which runs counter-clockwise
    if keep is not None: F = F[keep(allV[F].mean(1))]
    if snap is not None:  # a gorge: triangles inside go, corners that still reach into it move to its edge
        gone, allV = snap(allV); F = F[~gone[F].all(1)]; allU = np.where(np.arange(len(allV))[:, None] < base, allU, allV[:, :2])
    x, y = allV[:, 0], allV[:, 1]; big = noise2(x / 21, y / 21, seed + 6); mid = noise2(x / 7, y / 7, seed + 7); t = np.ones((len(allV), 3)); t *= 1 - 0.10 * smooth(0.0, 0.8, big)[:, None] * [1.0, 0.45, 0.7]; t *= 1 - 0.10 * smooth(0.0, 0.8, -big)[:, None] * [0.2, 0.35, 1.6]; t *= 1 + 0.05 * mid[:, None] - 0.03
    hangs = smooth(0.42, 0.80, depth)[:, None]; t = t * (1 - hangs) + t * hangs * [0.66, 0.80, 0.78]; under = smooth(0.82, 0.95, depth)[:, None]; t = t * (1 - under) + under * np.array([0.42, 0.36, 0.30])
    if shade is not None: t *= shade(allV)
    part.mesh(allV, F.tolist(), 'turf', allU[F].reshape(-1, 2), None, (1, 1, 1), 0.5, 0.0, None, np.clip(t, 0, 1)); print(f'[turf] {part.name}: {len(R):,} lip + {len(idx):,} meadow tris'); return part
