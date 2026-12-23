"""Extra carving tools for the colossal hand, on top of blender/lib/sculpt.py.

loft()    a limb with a chiselled cross-section: flat pad, flat back, sides and bevels, each with its own distance along the length
chisel()  walks over a finished smooth form and cuts it into flat planes, like a mason with a wide chisel
"""
import math, sys
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import numba as nb
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import kit, sculpt
from sculpt import OPS, _mix, _smin

# directions of the planes around a limb, degrees: 90 = pad (palm side), -90 = back, 0 and 180 = the two sides
RING = np.array([90.0, 47.0, 6.0, -40.0, -90.0, -140.0, 174.0, 133.0])


@nb.njit(parallel=True, fastmath=True, cache=True)
def _loft(D, lo, h, a0, a1, C, S, N, R, A, rd, op, k):
    m, K = R.shape
    for i in nb.prange(a0[0], a1[0]):
        for j in range(a0[1], a1[1]):
            for q in range(a0[2], a1[2]):
                x, y, z = lo[0] + i * h, lo[1] + j * h, lo[2] + q * h; best = 1e18; bt = 0; bf = 0.0; over = 0.0
                for t in range(m - 1):
                    dx, dy, dz = C[t + 1, 0] - C[t, 0], C[t + 1, 1] - C[t, 1], C[t + 1, 2] - C[t, 2]; px, py, pz = x - C[t, 0], y - C[t, 1], z - C[t, 2]
                    l2 = dx * dx + dy * dy + dz * dz + 1e-12; f = (px * dx + py * dy + pz * dz) / l2; g = min(1.0, max(0.0, f)); ex, ey, ez = px - dx * g, py - dy * g, pz - dz * g; e = ex * ex + ey * ey + ez * ez
                    if e < best: best = e; bt = t; bf = g; over = ((f - 1.0) if t == m - 2 and f > 1 else (-f if t == 0 and f < 0 else 0.0)) * math.sqrt(l2)
                t, g = bt, bf; cx = x - (C[t, 0] * (1 - g) + C[t + 1, 0] * g); cy = y - (C[t, 1] * (1 - g) + C[t + 1, 1] * g); cz = z - (C[t, 2] * (1 - g) + C[t + 1, 2] * g)
                u = 0.0; v = 0.0
                u = cx * (S[t, 0] * (1 - g) + S[t + 1, 0] * g) + cy * (S[t, 1] * (1 - g) + S[t + 1, 1] * g) + cz * (S[t, 2] * (1 - g) + S[t + 1, 2] * g)
                v = cx * (N[t, 0] * (1 - g) + N[t + 1, 0] * g) + cy * (N[t, 1] * (1 - g) + N[t + 1, 1] * g) + cz * (N[t, 2] * (1 - g) + N[t + 1, 2] * g)
                r = rd[t] * (1 - g) + rd[t + 1] * g; d = -1e9
                for c in range(K): a = A[t, c] * (1 - g) + A[t + 1, c] * g; d = -_smin(-d, -(math.cos(a) * u + math.sin(a) * v - (R[t, c] * (1 - g) + R[t + 1, c] * g)), r)
                if over > 0: d = -_smin(-d, -over, r)
                D[i, j, q] = _mix(D[i, j, q], d, op, k)


def frames(P, front):
    """Tangent, side and pad normal along a path. front = where the pad looks."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; f = np.broadcast_to(np.asarray(front, float), T.shape); S = np.cross(T, f); S /= np.linalg.norm(S, axis=1)[:, None]; return T, S, np.cross(S, T)


def loft(s, path, side, pad, back, front=(0, -1, 0), ring=RING, cut=None, rd=0.25, op='add', k=0.0, steps=None):
    """Limb through `path` (M,3). side / pad / back = half sizes per path point (metres). ring = plane directions in degrees, (K,) or (M, K) to turn them along the way.
    cut = factor per plane, (K,) or (M, K): below 1 the plane bites deeper and becomes wider. rd = how rounded the edges between planes are."""
    P = np.asarray(path, float); m = len(P); one = lambda x: np.broadcast_to(np.asarray(x, float), (m,)); w, p, b, r = one(side), one(pad), one(back), one(rd).copy(); A = np.radians(np.asarray(ring, float)); A = np.broadcast_to(A, (m, A.shape[-1])).copy()
    h = np.where(np.sin(A) > 0, p[:, None], b[:, None]); R = np.sqrt((w[:, None] * np.cos(A)) ** 2 + (h * np.sin(A)) ** 2)
    if cut is not None: R = R * np.broadcast_to(np.asarray(cut, float), R.shape)
    _, S, N = frames(P, front); mx = R.max() * 1.25; a, e = s._range(P.min(0) - mx, P.max(0) + mx, k, OPS[op]); _loft(s.D, s.lo, s.h, a, e, P, S, N, R, A, r, OPS[op], k); return s


@nb.njit(parallel=True, fastmath=True, cache=True)
def _cuts(D, lo, h, P, N, off, R, soft):
    n = len(P); out = D.copy(); nx, ny, nz = D.shape
    # each plane only touches its own neighbourhood; run plane by plane, voxels in parallel
    for t in range(n):
        r = R[t]; i0, i1 = max(0, int((P[t, 0] - r - lo[0]) / h)), min(nx, int((P[t, 0] + r - lo[0]) / h) + 2); j0, j1 = max(0, int((P[t, 1] - r - lo[1]) / h)), min(ny, int((P[t, 1] + r - lo[1]) / h) + 2); q0, q1 = max(0, int((P[t, 2] - r - lo[2]) / h)), min(nz, int((P[t, 2] + r - lo[2]) / h) + 2)
        for i in nb.prange(i0, i1):
            for j in range(j0, j1):
                for q in range(q0, q1):
                    x, y, z = lo[0] + i * h - P[t, 0], lo[1] + j * h - P[t, 1], lo[2] + q * h - P[t, 2]; e2 = x * x + y * y + z * z
                    if e2 > r * r: continue
                    fall = math.sqrt(e2) / r; v = x * N[t, 0] + y * N[t, 1] + z * N[t, 2] + off[t] - max(fall - 0.72, 0.0) * r * 1.2   # the plane dives away near its rim, so no cliff is left
                    if v > out[i, j, q]: out[i, j, q] = -_smin(-out[i, j, q], -v, soft)
    return out


def chisel(s, spacing, depth, scale=1.0, seed=0, keep=None, soft=0.05, reach=1.9, limit=None):
    """Cuts flat planes into every convex place. spacing = metres between planes (number or f(P)), depth = how deep they bite (number or f(P)),
    scale = over how many metres the direction is averaged, keep(P) -> True leaves a place alone. Returns the planes used."""
    r = kit.rng(seed); V, T = s.surface(); L = max(3.0 * s.h, 0.8 * scale); sm = ndi.gaussian_filter(np.clip(s.D, -L * 2, L * 2), scale / s.h * 0.5); g = np.stack(np.gradient(sm, s.h), -1)
    at = ((V - s.lo) / s.h).T; N = np.stack([ndi.map_coordinates(g[..., c], at, order=1, mode='nearest') for c in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    f = lambda x, P: np.broadcast_to(np.asarray(x(P) if callable(x) else x, float), (len(P),)); order = r.permutation(len(V))[:60000]; sp = f(spacing, V); dp = f(depth, V); tree = cKDTree(V); used, taken = [], np.zeros(len(V), bool)
    if keep is not None: taken |= np.asarray(keep(V), bool)
    for i in order:
        if taken[i]: continue
        near = tree.query_ball_point(V[i], sp[i]); taken[np.array(near)] = True; used.append(i)
    used = np.array(used); P, n, d, q = V[used], N[used], dp[used].copy(), sp[used] * reach
    # do not bite where the ground around rises above the plane: hollows stay soft
    for a in range(len(P)):
        z = np.array(tree.query_ball_point(P[a], q[a] * 0.75)); up = np.percentile((V[z] - P[a]) @ n[a], 92)
        d[a] = d[a] - max(up, 0) * 1.0
    ok = d > 0.01
    if limit: ok &= np.cumsum(ok) <= limit
    s.D = _cuts(s.D, s.lo, s.h, P[ok], n[ok], d[ok], q[ok], soft); print(f'[chisel] {ok.sum()} planes of {len(P)}'); return P[ok], n[ok]


def gem(s, at, radii, r=(0, 0, 0), planes=18, seed=0, bite=0.05, round=0.12, up=None, **o):
    """An egg cut into flat planes: muscles, cushions, boulders. bite = how far some planes cut into the egg (fraction)."""
    g = kit.rng(seed); i = np.arange(planes) + 0.5; a = i * 2.399963 + g.uniform(0, 6.28); z = 1 - 2 * i / planes; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(a), q * np.sin(a), z], 1) + g.normal(0, 0.13, (planes, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    M = np.asarray(kit.rot(*r), float); A = np.asarray(radii, float); N = (D / A) @ M.T; N /= np.linalg.norm(N, axis=1)[:, None]; h = np.linalg.norm((N @ M) * A, axis=1) * (1 - g.uniform(0, bite, planes)); c = np.asarray(at, float); e = np.max(A) * 1.15
    return s.convex(N, h + N @ c, (c - e, c + e), round, **o)


def crack(s, pts, width=0.16, depth=0.5, seed=0, wander=0.35, step=0.7, taper=True, into=None, op='cut'):
    """A long crack over the surface: a jagged thin blade that follows pts. into = direction into the stone (or None: from the field)."""
    r = kit.rng(seed); P = kit.resample(kit.smooth_path(pts, 6), step); n = len(P); g = np.zeros((n, 3))
    for _ in range(3):   # settle on the surface
        e = s.h; gr = np.stack([s.value(P + d) - s.value(P - d) for d in np.eye(3) * e], 1); gr /= np.linalg.norm(gr, axis=1)[:, None] + 1e-9; P = P - gr * s.value(P)[:, None] * 0.9
    j = r.normal(0, wander, (n, 3)); j -= gr * np.sum(j * gr, 1)[:, None]; j[::2] *= 0.35; Q = P + j; w = np.array([width * (0.35 + 0.65 * math.sin(math.pi * min(1, (i + 0.6) / n * (1.0 if taper else 0.5)))) * r.uniform(0.75, 1.25) for i in range(n)])
    for a in range(n - 1):
        m = [Q[a] + gr[a] * 0.25, Q[a + 1] + gr[a + 1] * 0.25, Q[a] - gr[a] * depth, Q[a + 1] - gr[a + 1] * depth]; s.capsule(m[0], m[1], w[a], w[a + 1], op=op, k=0.02); s.capsule(Q[a] - gr[a] * depth * 0.3, Q[a + 1] - gr[a + 1] * depth * 0.3, w[a] * 0.7, w[a + 1] * 0.7, op=op, k=0.02); s.capsule((m[0] + m[2]) / 2, (m[1] + m[3]) / 2, w[a] * 0.5, w[a + 1] * 0.5, op=op, k=0.02)
    return Q


def slab_m(s, at, size, M, taper=(1.0, 1.0), round=0.0, **o):
    """Like Sculpt.slab, but turned by a 3x3 matrix instead of angles."""
    M = np.asarray(M, float); hx, hy, hz = np.asarray(size, float) / 2; tx, ty = taper; ax, ay = hx * (1 - tx) / (2 * hz), hy * (1 - ty) / (2 * hz); mx, my = hx * (1 + tx) / 2, hy * (1 + ty) / 2
    N = np.array([(1, 0, ax), (-1, 0, ax), (0, 1, ay), (0, -1, ay), (0, 0, 1), (0, 0, -1)], float); l = np.linalg.norm(N, axis=1); d = np.array([mx, mx, my, my, hz, hz]) / l; W = (N / l[:, None]) @ M.T; c = np.asarray(at, float); e = np.abs(M) @ np.array([hx, hy, hz]) * 1.3
    return s.convex(W, d + W @ c, (c - e, c + e), round, **o)
