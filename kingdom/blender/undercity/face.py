"""W1, the Face: head of an old-kingdom statue, sunk to the chin. Its open mouth is a front door, a shack sits on its brow like a hat."""
from parts import *
import sculpt, props as pr, houses as H

TILT = mat4((0, 0, 0), (-11, 0, 0))
def T(q): q = np.asarray(q, float); return TILT[:3, :3] @ q + TILT[:3, 3]

# ---- the head is built from big blocks: courses (height above the chin) and the upright joints of each course (degrees around the head, 0 = nose, minus = street side)
COURSES = (1.70, 3.42, 5.74)
UPRIGHT = ((-57, 60, 118, -118), (-36, 33, 84, -88), (-53, 55, 112, -112), (-15, 41, 88, -78))
CRACKS = (((-58, 3.42), (-62, 3.26), (-60, 3.12), (-67, 2.80), (-65, 2.62), (-73, 2.16), (-71, 1.98), (-75, 1.72)), ((-34, 1.72), (-37.5, 1.46), (-36, 1.34), (-42, 1.00), (-41, 0.86), (-48, 0.40), (-49, 0.05)), ((-67, 2.80), (-60, 2.52), (-57, 2.22)))      # two long cracks in the cheek, one with a branch
CRACK_W = ((0.070, 0.058, 0.066, 0.052, 0.058, 0.040, 0.034, 0.020), (0.075, 0.056, 0.064, 0.050, 0.048, 0.032, 0.012), (0.036, 0.024, 0.008))
R_HEAD = 2.95
SUN = (-27.5, 0.66)                                                     # small carved sun beside the door: degrees around, height
CRAMPS = ((-35.2, 2.86, 4, 0.56), (-23.5, 1.71, 86, 0.50))              # iron cramps: where, turn in the plane, length
RUST = ((-41, 2.80, 0.55), (-30, 2.80, 0.42), (-23.5, 1.46, 0.50))      # what they bled
# groups of strokes: degrees around, height, slope of the strokes, how many, half length, half width, +1 light / -1 dark
MARKS = ((-47, 5.10, 62, 4, 0.34, 0.046, 1), (-38, 5.45, 12, 3, 0.42, 0.048, 1), (-22, 5.50, 8, 3, 0.46, 0.048, 1), (-9, 5.36, -10, 3, 0.30, 0.044, 1), (-42, 3.86, 40, 3, 0.36, 0.046, 1), (-27, 3.74, -14, 3, 0.46, 0.048, 1),
         (-29, 3.16, -18, 4, 0.46, 0.050, 1), (-22, 2.20, 14, 3, 0.36, 0.046, -1), (-45, 2.85, 72, 4, 0.40, 0.048, 1), (-46, 2.10, 66, 3, 0.34, 0.046, -1), (-18, 1.05, 82, 4, 0.42, 0.046, 1), (-38, 0.62, 68, 3, 0.36, 0.048, -1), (-49, 1.10, 78, 4, 0.42, 0.048, 1),
         (-62, 4.60, 80, 4, 0.44, 0.050, 1), (-64, 3.75, 76, 4, 0.40, 0.048, 1), (-70, 2.70, 78, 4, 0.40, 0.048, -1), (-56, 2.40, 74, 3, 0.40, 0.046, 1), (-4, 4.60, 82, 3, 0.36, 0.036, 1), (18, 1.10, 82, 4, 0.40, 0.044, 1), (-60, 0.70, 80, 4, 0.40, 0.048, 1))

def _around(P): return np.degrees(np.arctan2(P[:, 0], 0.55 - P[:, 1]))

def _joint(along, off, seed):
    """An open joint that lives: 3 cm where the blocks still touch, up to 15 cm where they have parted. along, off: metres along and across it.
    Returns the half width of the gap itself and the half width with the corners that broke off beside it."""
    z = 0 * along; n = np.clip(0.5 + 0.95 * kit.noise(np.stack([along / 1.05, z + 7.7 * seed, z], 1), seed) + 0.30 * kit.noise(np.stack([along / 0.30, z, z + 3.1 * seed], 1), seed + 5), 0, 1); hw = 0.015 + 0.058 * n ** 1.25
    cell = 0.46; i = np.floor(along / cell); h = lambda k: np.modf(np.abs(np.sin(i * 12.9898 + seed * 4.13 + k * 78.233) * 437.585))[0]
    c = (i + 0.35 + 0.3 * h(1)) * cell; l = 0.07 + 0.09 * h(2); t = (along - c) / l; bite = np.clip(np.where(t < 0, 1 + t, 1 - t * 0.8), 0, 1) * (0.030 + 0.075 * h(3)) * (h(4) > 0.38) * (np.sign(off) == np.where(h(5) > 0.5, 1, -1)); return hw, hw + bite      # flat triangular chips, on one side only

def joints(P):
    """Distance to the next joint or crack (m), half width with its chips, depth, number of the block, half width of the gap alone."""
    a = _around(P); z = P[:, 2] + 0.05 * sculpt.swell(P, 1.6, 21) + 0.035 * P[:, 0] * np.array([0.5]); s = np.radians(a) * R_HEAD; e = sculpt.swell(P, 0.33, 8); d = np.full(len(P), 9.0); hw = np.full(len(P), 0.03); core = hw.copy(); dep = np.full(len(P), 0.13)
    def take(off, along, seed, where=None):
        nonlocal d, hw, core, dep
        g, w = _joint(along, off, seed); q = np.abs(off); near = q / w < d / hw
        if where is not None: near &= where
        d, hw, core, dep = np.where(near, q, d), np.where(near, w, hw), np.where(near, g, core), np.where(near, 0.13 * np.clip(g / 0.042, 0.25, 1.1), dep)
    for i, c in enumerate(COURSES): take(z - c + 0.018 * e, s, 11 + i)
    k = np.searchsorted(COURSES, z); block = k * 10
    for i, up in enumerate(UPRIGHT):
        m = k == i
        for j, u in enumerate(up): take(s - np.radians(u) * R_HEAD + 0.03 * e, P[:, 2], 31 + 7 * i + j, m)
        block = np.where(m, block + np.searchsorted(np.sort(up), a), block)
    for line, w in zip(CRACKS, CRACK_W):
        L = np.array([(math.radians(q) * R_HEAD, h) for q, h in line]); W = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(w)), w); X = np.stack([s + 0.012 * e, P[:, 2]], 1)
        for i in range(len(L) - 1):
            v = L[i + 1] - L[i]; t = np.clip(((X - L[i]) @ v) / (v @ v), 0, 1); q = np.linalg.norm(X - L[i] - t[:, None] * v, axis=1); g = W[i] + (W[i + 1] - W[i]) * t; near = (q / g < d / hw) & (P[:, 1] < 1.0); d = np.where(near, q, d); hw = np.where(near, g, hw); core = np.where(near, g, core); dep = np.where(near, 0.19, dep)
    return d, hw, dep, block, core

class Planes:
    """The chisel: flat cuts laid over everything convex, 0.7 m wide on brow, cheek and jaw, half of that on nose, lips and lid. Every cut is one tone of paint, its border one edge."""
    def __init__(s, V, N, eye, seed=5, pick=26000):
        r = rng(seed); from scipy.spatial import cKDTree
        k = r.permutation(np.nonzero((V[:, 1] < 1.7) & (V[:, 2] > -0.4))[0])[:pick]; P, N = V[k], N[k]; e = eye(P); fine_ = np.clip((np.abs(P[:, 0]) < 1.15) * (P[:, 1] < -2.45) * (P[:, 2] < 5.6), 0, 1); sp = np.where(e > 0.25, 0.46, np.where(fine_ > 0, 0.40, 0.78)) * r.uniform(0.85, 1.2, len(P)); dl = np.where(e > 0.25, 0.022, np.where(fine_ > 0, 0.026, 0.052)); T = cKDTree(P); free = np.ones(len(P), bool); C = []
        for i in range(len(P)):
            if not free[i]: continue
            q = np.array(T.query_ball_point(P[i], 0.5 * sp[i])); h = (P[q] - P[i]) @ N[i]
            if len(q) < 6 or h.mean() > 0.004 or h.max() > 0.9 * dl[i]: continue                      # hollows keep their curve
            C.append(i); free[np.array(T.query_ball_point(P[i], 0.72 * sp[i]))] = False
        s.c, s.n, s.d, s.sp = P[C], N[C], dl[C], sp[C]; s.t = cKDTree(s.c); s.tone = 1 + 0.085 * r.uniform(-1, 1, len(C)); s.hue = r.uniform(-1, 1, len(C))
    def at(s, P):
        """Depth of the cut, number of the plane, 0..1 how close its border is."""
        # at its rim a cut runs out softly, without a step
        D, i = s.t.query(P, k=min(9, len(s.c))); h = np.einsum('ijk,ijk->ij', P[:, None] - s.c[i], s.n[i]) + s.d[i]; h = np.where(D < 1.1 * s.sp[i], h - 0.30 * np.clip(D / s.sp[i] - 0.52, 0, 1), -9.0); o = np.argsort(-h, 1)[:, :2]; a = np.arange(len(P)); h1, h2 = h[a, o[:, 0]], h[a, o[:, 1]]; on = h1 > -0.05
        return np.clip(h1, 0, 0.07), np.where(on, i[a, o[:, 0]], -1), np.where(on & (h2 > -8), np.clip(1 - (h1 - h2) / 0.011, 0, 1), 0)

class Strokes:
    """Painted marks: centre, direction along the surface, half length, half width, colour factor. Laid in groups of parallel strokes like a brush or a claw chisel leaves them."""
    def __init__(s): s.a = []
    def group(s, c, n, along, count, L, w, col, r, step=1.5, spread=0.25):
        along = np.asarray(along, float); t = unit(along - n * (along @ n)); b = np.cross(n, t)
        for i in range(count): o = (i - (count - 1) / 2) * 2 * w * step; s.a.append((*(np.asarray(c) + b * o + t * r.uniform(-spread, spread) * L), *t, *b, L * r.uniform(0.6, 1.1), w * r.uniform(0.7, 1.2), *(1 + (np.asarray(col) - 1) * r.uniform(0.6, 1.1)), r.uniform(0, 6)))
    def mask(s, P):
        out = np.ones((len(P), 3))
        for x in np.array(s.a):
            d = P - x[:3]; k = np.nonzero(np.einsum('ij,ij->i', d, d) < (x[9] + 0.05) ** 2)[0]
            if not len(k): continue
            u, v = d[k] @ x[3:6] / x[9], d[k] @ x[6:9]; w = x[10] * (1 - np.clip(np.abs(u), 0, 1) ** 3) * (1 + 0.25 * np.sin(u * 5 + x[14])); m = np.clip((w - np.abs(v)) / 0.020, 0, 1) * (np.abs(u) < 1); out[k] *= 1 + (x[11:14] - 1) * m[:, None]
        return out

WGT = np.array((1, 1, 1, 0.45))
def refine(V, F, X, paint, rounds=4):
    """Splits the edges across which the paint changes, so that a brush mark of 5 cm keeps its border on a mesh of 30 cm. X = further values per vertex."""
    F = np.asarray(F); K = paint(V)
    for _ in range(rounds):
        E = np.sort(np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel().reshape(-1, 3); A, B = V[U[:, 0]], V[U[:, 1]]; M = (A + B) / 2; l = np.linalg.norm(A - B, axis=1); lim = np.where((M[:, 1] > 0.9) | (M[:, 2] < -0.05) | (M[:, 2] > 5.75), 9.0, np.where((M[:, 0] > 1.35) | (M[:, 1] > 0.1), 0.14, 0.042)); c = np.nonzero(l > lim)[0]; KM = np.zeros((len(U), K.shape[1])); KM[c] = paint(M[c]); a, b = K[U[c, 0]] * WGT, K[U[c, 1]] * WGT
        go = np.zeros(len(U), bool); e = np.maximum(np.abs(a - b).max(1), 1.6 * np.abs(KM[c] * WGT - (a + b) / 2).max(1)); go[c] = (e > 0.19) | (e > 0.13) & (l[c] > 0.13); new = np.full(len(U), -1); new[go] = len(V) + np.arange(go.sum()); V = np.vstack([V, M[go]]); K = np.vstack([K, KM[go]]); X = np.vstack([X, (X[U[go, 0]] + X[U[go, 1]]) / 2]); m = new[inv]; n = (m >= 0).sum(1); out = [F[n == 0]]
        i = np.nonzero(n == 1)[0]; k = np.argmax(m[i] >= 0, 1); a, b, c_, q = F[i, k], F[i, (k + 1) % 3], F[i, (k + 2) % 3], m[i, k]; out += [np.stack([a, q, c_], 1), np.stack([q, b, c_], 1)]
        i = np.nonzero(n == 2)[0]; k = np.argmax(m[i] < 0, 1); a, b, c_ = F[i, k], F[i, (k + 1) % 3], F[i, (k + 2) % 3]; q, w = m[i, (k + 1) % 3], m[i, (k + 2) % 3]; out += [np.stack([a, b, q], 1), np.stack([a, q, w], 1), np.stack([w, q, c_], 1)]
        i = np.nonzero(n == 3)[0]; a, b, c_ = F[i].T; x, y, z = m[i].T; out += [np.stack(t, 1) for t in ((a, x, z), (x, b, y), (z, y, c_), (x, y, z))]; F = np.concatenate(out)
        if not go.any(): break
    return V, F, X, K

def head(p, tris=26000, voxel=0.036):
    s = sculpt.Sculpt((-3.9, -4.4, -1.6), (3.9, 4.2, 8.4), voxel); S = lambda *pts: [[(x * k, y, z) for x, y, z in pts] for k in (-1, 1)]
    def front(x, z, push=0.0):
        """Point of the present surface straight behind (x, z), seen from the front."""
        y = np.linspace(-4.3, 0.5, 481); v = s.value(np.stack([np.full(481, x), y, np.full(481, z)], 1)); i = int(np.argmax(v <= 0)); return (x, y[i] - push, z)
    def snap(P):
        """Onto the present surface by the shortest way."""
        P = np.array(P, float); e = 0.05
        for _ in range(6): g = np.stack([s.value(P + d) - s.value(P - d) for d in np.eye(3) * e], 1) / (2 * e); P -= g * (s.value(P) / (np.sum(g * g, 1) + 0.05))[:, None]
        return P
    s.ellipsoid((0, 0.55, 4.6), (2.72, 3.15, 3.55)); s.ellipsoid((0, -0.75, 1.5), (2.16, 1.95, 2.9), k=0.9); s.slab((0, -1.35, -0.2), (3.0, 2.6, 2.4), taper=1.15, round=0.8, k=0.7)
    s.ellipsoid((0, -1.45, 5.9), (2.0, 1.45, 1.3), k=0.8)                                                   # forehead
    for k in (-1, 1): s.ellipsoid((k * 1.42, -1.72, 3.18), (0.92, 0.86, 0.82), r=(0, k * 20, 0), k=0.55); s.ellipsoid((k * 1.25, -2.0, 1.55), (0.7, 0.8, 1.15), r=(0, -k * 12, 0), k=0.6)
    for k in (-1, 1): s.ellipsoid((k * 1.22, -3.08, 4.50), (0.96, 0.40, 0.44), r=(0, k * 6, 0), op='cut', k=0.42)   # shallow sockets, melted into brow and cheek
    for a in S((0.26, -2.96, 4.95), (0.62, -2.98, 5.30), (1.30, -2.76, 5.46), (2.05, -2.06, 5.18)): s.limb(a, [0.20, 0.23, 0.22, 0.12], k=0.30)   # brows, one line with the bridge of the nose
    lines = []
    # closed lids: one large calm shell each, with a single unbroken lower rim that rests on the cheek
    for k in (-1, 1): s.ellipsoid((k * 1.32, -1.86, 3.96), (0.98, 0.72, 0.50), r=(0, k * 5, 0), k=0.34); s.ellipsoid((k * 1.24, -2.14, 4.74), (1.02, 0.56, 0.76), r=(-30, k * 5, k * 10), k=0.10)
    t = np.linspace(0, 1, 27); X = 0.36 + 1.86 * t; Z = 4.42 - 0.31 * np.sin(np.pi * t) ** 0.8 - 0.03 * t; fat = 0.045 + 0.055 * np.sin(np.pi * t) ** 0.7
    for k in (-1, 1):
        y0 = np.array([front(k * x, z + 0.06)[1] for x, z in zip(X, Z)]); y0 = np.convolve(np.r_[[y0[0]] * 3, y0, [y0[-1]] * 3], np.ones(7) / 7, 'valid'); rim = np.stack([k * X, y0, Z], 1)
        s.tube(rim + (0, 0.05, -0.02), fat * 1.15, k=0.07); lines.append(rim - np.stack([0 * t, 0 * t, fat * 1.15 + 0.07], 1)); s.tube(snap(rim + np.stack([0 * t, 0 * t, -(fat * 1.15 + 0.070)], 1)), 0.042 + 0.034 * np.sin(np.pi * t) ** 0.6, op='cut', k=0.02)       # the rim, and the shadow line under it
    for a in S((0.46, 0, 5.00), (0.85, 0, 5.16), (1.35, 0, 5.20), (1.92, 0, 4.98)):
        q = np.array([front(x, z) for x, _, z in kit.smooth_path(a, 5)]); s.tube(q, 0.045 * np.sin(np.pi * np.linspace(0.12, 0.95, len(q))) + 0.01, op='cut', k=0.06)                        # fold above the lid
    s.limb([(0, -2.80, 5.20), (0.02, -3.12, 4.45), (0.03, -3.46, 3.65), (0.0, -3.52, 3.26)], [0.29, 0.27, 0.33, 0.30], k=0.28, squash=((1, 0, 0), 0.86))   # nose
    for k in (-1, 1): s.ellipsoid((k * 0.31, -3.06, 3.17), (0.22, 0.38, 0.20), k=0.24); s.ellipsoid((k * 0.21, -3.34, 2.90), (0.10, 0.20, 0.13), op='cut', k=0.05); s.limb([(k * 0.50, -2.86, 3.22), (k * 0.86, -2.72, 2.74), (k * 1.08, -2.50, 2.30)], [0.03, 0.08, 0.04], op='cut', k=0.22)
    s.slab((0.26, -4.06, 3.42), (1.6, 0.9, 1.5), r=(24, 10, 18), op='cut', k=0.03)                            # tip knocked off
    s.limb([(0, -2.98, 2.88), (0, -2.92, 2.62)], [0.14, 0.10], op='cut', k=0.1)
    # mouth: lips first, then the doorway through them
    ring_ = [(-1.02, -2.42, 1.42), (-0.86, -2.70, 2.02), (-0.36, -2.98, 2.46), (0.0, -3.00, 2.38), (0.36, -2.98, 2.46), (0.86, -2.70, 2.02), (1.02, -2.42, 1.42), (0.92, -2.55, 0.55), (0.5, -2.86, 0.06), (0, -2.96, -0.02), (-0.5, -2.86, 0.06), (-0.92, -2.55, 0.55), (-1.02, -2.42, 1.42)]
    s.limb(ring_, [0.12, 0.15, 0.22, 0.18, 0.22, 0.15, 0.12, 0.18, 0.27, 0.30, 0.27, 0.18, 0.12], steps=5, k=0.20)
    s.slab((0, -1.6, 1.2), (1.50, 4.6, 2.05), round=0.55, taper=0.82, op='cut', k=0.06); s.ellipsoid((0, -0.7, 1.1), (1.5, 1.5, 1.55), op='cut', k=0.1); s.slab((0, -2.0, 0.42), (1.35, 3.0, 0.9), op='cut', k=0.04)
    # ears, band and hair
    for k in (-1, 1): s.ellipsoid((k * 2.70, 0.35, 4.15), (0.30, 0.62, 0.98), r=(-10, 0, k * 14), k=0.12); s.ellipsoid((k * 2.98, 0.22, 4.25), (0.17, 0.34, 0.62), r=(-10, 0, k * 14), op='cut', k=0.06); s.ellipsoid((k * 2.86, 0.0, 3.05), (0.24, 0.24, 0.42), k=0.05)
    hx = lambda a, z, f=1.0: (math.sin(a) * 2.72 * f, 0.45 - math.cos(a) * 3.12 * f, z)
    s.tube([hx(a, 6.42 - 0.35 * abs(math.sin(a)), 0.94) for a in np.radians(np.linspace(-125, 125, 25))], 0.30, k=0.05, squash=((0, 0, 1), 0.95)); s.tube([hx(a, 6.78 - 0.35 * abs(math.sin(a)), 0.92) for a in np.radians(np.linspace(-125, 125, 25))], 0.12, op='cut', k=0.05); s.tube([hx(a, 6.12 - 0.35 * abs(math.sin(a)), 0.99) for a in np.radians(np.linspace(-125, 125, 25))], 0.10, op='cut', k=0.05)
    for k in (-1, 1):
        for i in range(1, 5): y = -0.9 + i * 0.75; s.limb([(k * (2.05 + 0.10 * i), y - 0.25, 6.2), (k * (2.70 + 0.02 * i), y + 0.15, 5.3), (k * (2.62), y + 0.75, 4.2 - 0.25 * i), (k * 2.3, y + 1.1, 2.6)], [0.26, 0.36, 0.38, 0.3], k=0.06)
        s.limb([(k * 2.55, 1.10, 3.9), (k * 2.78, 0.98, 2.4), (k * 2.92, 0.72, 0.8), (k * 3.0, 0.42, -1.0)], [0.26, 0.34, 0.36, 0.33], k=0.1)
        for i in range(13): z = 3.7 - i * 0.375; g = i / 12; s.limb([(k * (2.62 + 0.36 * g) + 0.33 * (-1) ** i, 0.86 - 0.62 * g ** 1.4, z + 0.17), (k * (2.66 + 0.36 * g) + 0.10 * (-1) ** i, 0.72 - 0.62 * g ** 1.4, z), (k * (2.66 + 0.36 * g) - 0.22 * (-1) ** i, 0.80 - 0.62 * g ** 1.4, z - 0.26)], [0.20, 0.29, 0.16], k=0.025)         # braid behind the ear, down to the ground
    s.slab((2.25, -2.3, 0.35), (1.1, 1.2, 1.3), r=(20, -30, -35), op='cut', k=0.02)                          # chipped jaw
    from scipy.spatial import cKDTree
    # stone, not clay: chisel facets, blocks that have settled a little, open joints between them
    eye = lambda P: np.clip(1.6 - np.linalg.norm((np.abs(P[:, [0]]) - 1.22, P[:, [1]] + 2.4, P[:, [2]] - 4.62), axis=0)[:, 0] / 0.85, 0, 1)
    jr = rng(77); off = jr.uniform(-1, 1, 64)
    VS, TS = s.surface(); NS = np.zeros_like(VS); cr = np.cross(VS[TS[:, 1]] - VS[TS[:, 0]], VS[TS[:, 2]] - VS[TS[:, 0]]); np.add.at(NS, TS.ravel(), np.repeat(cr, 3, 0)); NS /= np.linalg.norm(NS, axis=1)[:, None] + 1e-12
    cuts = Planes(VS, NS, eye); tree = cKDTree(VS); near_ = lambda q: (lambda i: (VS[i], NS[i]))(tree.query(np.asarray(q, float))[1]); br = rng(31)
    def ray(a, z):
        """Point and normal of the head at `a` degrees around it, z above the chin."""
        k = np.nonzero(np.abs(VS[:, 2] - z) < 0.06)[0]; k = k[np.abs(_around(VS[k]) - a) < 3]; k = k[np.argmax(np.hypot(VS[k, 0], VS[k, 1] - 0.55))]; return VS[k], NS[k]
    def relief(P):
        d, hw, dep, b, _ = joints(P); face = np.clip((1.6 - P[:, 1]) / 0.8, 0, 1); calm = 1 - 0.85 * eye(P); q = np.clip(1.25 * (1 - d / hw), 0, 1)
        return (0.030 * sculpt.swell(P, 1.5, 3) + 0.004 * sculpt.swell(P, 0.55, 5)) * calm - cuts.at(P)[0] + 0.020 * off[b % 64] * calm - dep * q * face
    s.displace(relief, 0.26)
    # old carved lines: the rising sun of the kingdom, small, beside the door
    carved = []; VS, TS = s.surface(); tree = cKDTree(VS); NS = np.zeros_like(VS); cr = np.cross(VS[TS[:, 1]] - VS[TS[:, 0]], VS[TS[:, 2]] - VS[TS[:, 0]]); np.add.at(NS, TS.ravel(), np.repeat(cr, 3, 0)); NS /= np.linalg.norm(NS, axis=1)[:, None] + 1e-12
    def carve(q, fat=0.04): q = np.array([near_(x)[0] for x in kit.smooth_path(np.array(q), 5)]); carved.append(q); s.tube(q, fat, op='cut', k=0.012)
    c0, n0 = ray(SUN[0], SUN[1]); e1 = unit(np.cross((0, 0, 1.0), n0)); e2 = np.cross(n0, e1); pt = lambda t, R: c0 + e1 * R * math.cos(math.radians(t)) + e2 * R * math.sin(math.radians(t))
    carve([pt(t, 0.20) for t in np.linspace(0, 180, 9)], 0.038); [carve([pt(t, 0.29), pt(t, 0.35 + 0.05 * (i % 2)), pt(t, 0.40 + 0.09 * (i % 2))], 0.036) for i, t in enumerate(np.linspace(14, 166, 7))]; carve([pt(180, 0.46), pt(180, 0.2), pt(0, 0.2), pt(0, 0.46)], 0.038)
    CT = cKDTree(np.concatenate([kit.resample(q, 0.02) for q in carved]))
    damp = lambda P, N, cav: np.clip(0.45 * cav + 0.75 * np.clip(1 - (P[:, 2] + 0.2) / 1.5, 0, 1) + 0.35 * np.clip(N[:, 2] - 0.55, 0, 1), 0, 0.85) * (1 - 0.8 * eye(P))
    RL = cKDTree(np.concatenate([kit.resample(q, 0.03) for q in lines])); near = lambda P: RL.query(P)[0]
    foc = lambda P: np.clip(1.6 - near(P) / 0.25, 0, 1) + np.clip(1.3 - np.linalg.norm((P - (0, -3, 3.2)) / (2.6, 1.6, 3.4), axis=1), 0, 1) + np.clip(1.6 - CT.query(P)[0] / 0.06, 0, 1)
    q_ = kit.Part('hd', 3); s.add_to(q_, 'bone_plaster', tris=tris, edge=0, ridge=0.30, wear=damp, focus=foc)
    # brush and chisel: groups of parallel strokes where a plane turns, long ones down the jaw, short ones round the temple
    st = Strokes(); light_, dark_ = (1.50, 1.38, 1.16), (0.70, 0.77, 0.90)
    for a, z, tilt, cnt, L, w, col in MARKS: c, n = ray(a, z); st.group(c, n, unit(np.cross((0, 0, 1.0), n)) * math.cos(math.radians(tilt)) + np.array((0, 0, 1.0)) * math.sin(math.radians(tilt)), cnt, L, w, light_ if col > 0 else dark_, br)
    rust = [(ray(a, z)[0], L) for a, z, L in RUST]
    hue = np.stack([1 + 0.16 * jr.uniform(-1, 1, 64), 1 + 0.12 * jr.uniform(-1, 1, 64), 1 + 0.12 * jr.uniform(-1, 1, 64)], 1) * (1 + 0.13 * jr.uniform(-1, 1, 64))[:, None]
    def paint(P):
        """Colour factor (3) and edge light (1) of the finished head."""
        d, hw, dep, b, core = joints(P); front_ = P[:, 1] < 1.6; T = hue[b % 64].copy(); _, f, rim = cuts.at(P); up = np.where(f >= 0, cuts.n[f, 2], 0.0); side = np.where(f >= 0, cuts.n[f, 0], 0.0); k = np.where(f >= 0, cuts.tone[f], 1.0) * (1 + 0.20 * up + 0.05 * side); T *= k[:, None] * (1 + np.where(f >= 0, cuts.hue[f], 0.0)[:, None] * np.array((0.045, 0.0, -0.055)) + up[:, None] * np.array((0.04, 0.0, -0.05)))
        T *= st.mask(P); ax = np.abs(P[:, 0]); rx = np.interp(ax, X, Z)
        # eye: a light lid with a darker upper third, deep shade in the fold, under the brow and under the rim
        lid = np.clip(1.35 - np.hypot((ax - 1.26) / 1.0, (P[:, 2] - 4.70) / 0.62), 0, 0.3) / 0.3 * (P[:, 2] > rx - 0.10) * (P[:, 1] < -1.2); lt = np.clip((P[:, 2] - rx) / 0.75, 0, 1)[:, None]; T = T * (1 - lid[:, None]) + (np.array((1.56, 1.48, 1.34)) * (1 - lt) + np.array((0.92, 0.98, 1.08)) * lt) * k[:, None] * st.mask(P) * lid[:, None]
        sock = np.clip(1.25 - np.hypot((ax - 1.15) / 1.15, (P[:, 2] - 5.13) / 0.20), 0, 0.5) / 0.5 * (P[:, 1] < -1.0); T *= 1 - 0.52 * sock[:, None] * np.array((1.0, 0.92, 0.78))
        inner = np.clip(1.2 - np.linalg.norm((P - np.array((0.0, -2.75, 4.55))) / np.array((0.62, 0.55, 0.62)), axis=1), 0, 0.6) / 0.6 * (ax > 0.20); T *= 1 - 0.34 * inner[:, None] * np.array((1.0, 0.92, 0.80))
        dl = near(P); T *= 1 + 0.55 * (np.clip(1 - np.abs(dl - 0.105) / 0.045, 0, 1) * (P[:, 2] > rx - 0.06) * np.clip(0.8 + 0.7 * sculpt.swell(P, 0.4, 3), 0, 1))[:, None]; line = np.clip(1.5 - dl / 0.075, 0, 1) * (P[:, 2] < rx - 0.05) * (P[:, 2] > rx - 0.17); T = T * (1 - line[:, None]) + np.array((0.22, 0.26, 0.36)) * line[:, None]
        nos = np.clip(1.2 - np.linalg.norm((P - np.array((0.0, -3.30, 2.86))) / np.array((0.40, 0.42, 0.13)), axis=1), 0, 0.4) / 0.4; T *= 1 - 0.55 * nos[:, None]
        fresh = np.clip((1.1 - d / hw) / 0.2, 0, 1) * front_ * np.clip((hw - core) / 0.02, 0, 1); inside = np.clip((1.02 - d / core) / 0.25, 0, 1) * front_; T = T * (1 + 0.36 * (fresh * (1 - inside))[:, None] * np.array((1.1, 1.0, 0.86))); T = T * (1 - inside[:, None]) + np.array((0.26, 0.30, 0.40)) * inside[:, None]
        cv = CT.query(P)[0]; cut = np.clip((0.043 - cv) / 0.014, 0, 1); T = T * (1 - cut[:, None]) + np.array((0.34, 0.40, 0.46)) * cut[:, None]
        for c, L in rust: v = P - c; r_ = np.clip(1.25 - np.hypot(v[:, 0], v[:, 1] * 0.7) / (0.055 + 0.05 * np.clip(-v[:, 2] / L, 0, 1)), 0, 0.5) * 2 * np.clip(-v[:, 2] / 0.05 + 1, 0, 1) * np.clip(1 + v[:, 2] / L, 0, 1); T *= 1 - 0.62 * r_[:, None] * np.array((0.10, 0.52, 0.86))
        br_ = np.clip(0.70 + 0.9 * sculpt.swell(P, 0.5, 12), 0, 1); G = np.clip(1 - np.abs(d / hw - 1.28) / 0.42, 0, 1) * front_ * br_ * (1 - inside); G = np.maximum(G, 0.92 * rim * np.clip(0.35 + 1.5 * sculpt.swell(P, 0.7, 14), 0, 1) * front_ * (1 - eye(P)[:]))
        G = np.maximum(G, np.clip(1 - np.abs(dl - 0.105) / 0.045, 0, 1) * (P[:, 2] > rx - 0.06) * np.clip(0.8 + 0.6 * sculpt.swell(P, 0.4, 3), 0, 1)); G = np.maximum(G, np.clip(1 - np.abs(cv - 0.078) / 0.026, 0, 1) * (cv < 0.11) * np.clip(0.5 + sculpt.swell(P, 0.3, 4), 0, 1)); nr = np.linalg.norm((P - np.array((0.0, -3.30, 2.98))) / np.array((0.46, 0.46, 0.20)), axis=1); G = np.maximum(G, np.clip(1 - np.abs(nr - 1.05) / 0.22, 0, 1) * (P[:, 1] < -3.0) * (P[:, 2] > 2.92) * 0.9)
        return np.c_[np.clip(T, 0, 1.75), G]
    V0, F0 = q_.V[0], q_.F; n0 = len(F0); V1, F1, X1, K = refine(V0, F0, np.c_[q_.E[0], q_.W[0]], paint); print(f'   head: {n0:,} -> {len(F1):,} triangles with paint borders, {len(cuts.c)} planes, {len(st.a)} strokes')
    p.mesh(V1, F1.tolist(), 'bone_plaster', np.zeros((len(F1) * 3, 2)), np.maximum(X1[:, 0] * 0.55, K[:, 3]), (0.66, 0.74, 0.80), 0.5, np.clip(X1[:, 1], 0, 1), TILT, np.clip(K[:, :3], 0, 1.6))
    # mended by the people who live here: iron cramps across the open joints
    for a, z, turn_, L in CRAMPS:
        n = ray(a, z)[1]; h_ = math.radians(turn_); ends = [ray(a + k * 0.5 * L * math.cos(h_) / 0.052, z - k * 0.5 * L * math.sin(h_)) for k in (-1, 1)]; n = unit(ends[0][1] + ends[1][1]); c = (ends[0][0] + ends[1][0]) / 2; t = unit(np.cross((0, 0, 1.0), n)); M = np.eye(4); M[:3, :3] = np.stack([t, -n, np.cross(t, -n)], 1); M[:3, 3] = c + n * 0.022; M = TILT @ M @ mat4((0, 0, 0), (0, turn_, 0))
        box(p, (L, 0.05, 0.115), (0, -0.012, 0), mat='metal_rust', c=0.012, m=M, tint=(0.62, 0.56, 0.54), centre=True)
        for k in (-1, 1): box(p, (0.15, 0.055, 0.19), (k * (L / 2 - 0.02), -0.004, 0), (0, k * 4, 0), mat='metal_rust', c=0.014, m=M, tint=(0.70, 0.60, 0.56), centre=True); turn(p, [(0.044, 0), (0.040, 0.026, 1), (0.0, 0.040)], 'metal_dark', 7, m=M @ mat4((k * (L / 2 - 0.02), -0.028, 0), (90, 0, 0)), tint=(0.9, 0.9, 0.95), cap=False)
    return p
def worn(p, size, at, r=(0, 0, 0), tint=(0.6, 0.66, 0.72), m=None, dish=0.018, c=0.032, chips=((0, 0.20, 0.13), (1, 0.15, 0.24)), wet=0.10):
    """Thick threshold stone in one calm tone, the inside of a single painted stone (stone_ruin: the shader keeps its level faces free of blotches, bone_plaster it does not): hollow in the middle, soft bevel with painted light.
    chips: corners that broke off (0 front left, 1 front right, 2 back right, 3 back left; metres along the width and the depth). wet: the border that never dries, a ragged dark band."""
    w, d, h = size; jr = p.r; q = kit.Part('w', int(jr.integers(1e6))); S = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * (w / 2, d / 2); cut = {a: (x, y) for a, x, y in chips}; R, fresh, IN = [], [], []
    for a in range(4):      # outline, counter-clockwise from the front left corner; a broken corner is a step in two bites
        p0, nx, pv = S[a], unit(S[(a + 1) % 4] - S[a]), unit(S[a - 1] - S[a]); ln = np.linalg.norm(S[(a + 1) % 4] - S[a])
        lx, lv = (cut[a] if a % 2 == 0 else cut[a][::-1]) if a in cut else (0.035, 0.035); st = [p0 + pv * lv, p0 + pv * lv * 0.50 + nx * lx * 0.30, p0 + pv * lv * 0.34 + nx * lx * 0.72, p0 + nx * lx] if a in cut else [p0 + pv * lv, p0 + nx * lx]
        IN += [-(nx + pv) * -0.7071] * len(st); R += st; fresh += [0.6, 1, 1, 0.6] if a in cut else [0, 0]; e = cut.get((a + 1) % 4); end = ((e[0] if a % 2 == 0 else e[1]) if e else 0.035)
        for t in np.linspace(0, 1, max(3, int(ln / 0.28)) + 1)[1:-1]: R.append(p0 + nx * (lx + (ln - lx - end) * t) + pv * jr.uniform(-0.004, 0.016)); fresh.append(0); IN.append(pv)
    R, fresh = np.array(R), np.array(fresh); m_ = len(R); inn = np.array(IN); zt = lambda Q: h - 0.45 * dish * np.exp(-(Q[:, 0] / (w * 0.30)) ** 2 - (Q[:, 1] / (d * 0.30)) ** 2)
    b = wet * (1 + 0.55 * np.sin(np.arange(m_) * 2.1 + jr.uniform(0, 6)) * jr.uniform(0.6, 1, m_)); low = 1 + 1.3 * fresh; W = np.array((0.50, 0.56, 0.62)); D1 = np.ones(3)
    rows = [np.c_[R, np.zeros(m_)], np.c_[R, zt(R) - c * low]]; Q = R + inn * (c * 0.35 * low)[:, None]; rows.append(np.c_[Q, zt(Q) - c * 0.35 * low]); Q = R + inn * (c * low)[:, None]; rows.append(np.c_[Q, zt(Q)]); Q = R + inn * (c * low + b)[:, None]; rows.append(np.c_[Q, zt(Q)]); Q = R + inn * (c * low + b + 0.022)[:, None]; rows.append(np.c_[Q, zt(Q)]); Q = Q * 0.66; rows.append(np.c_[Q, zt(Q)]); Q = Q * 0.5; rows.append(np.c_[Q, zt(Q)])
    V = np.vstack(rows + [[(0, 0, h - 0.45 * dish)]]); k = len(rows); F = [(a * m_ + i, a * m_ + (i + 1) % m_, (a + 1) * m_ + (i + 1) % m_, (a + 1) * m_ + i) for a in range(k - 1) for i in range(m_)] + [((k - 1) * m_ + i, (k - 1) * m_ + (i + 1) % m_, k * m_) for i in range(m_)]
    E = np.r_[np.zeros(m_), 0.35 * np.ones(m_), np.ones(m_), np.zeros((k - 3) * m_ + 1)]; f_ = fresh[:, None] * np.array((0.42, 0.36, 0.26)); C = np.vstack([np.tile(W * 0.9, (m_, 1)) + f_, np.tile(W, (m_, 1)) + f_, np.tile(W * 1.25, (m_, 1)) + f_, np.tile(W, (m_, 1)), np.tile(W, (m_, 1)), np.tile(D1, ((k - 5) * m_ + 1, 1))])
    U = ((2.87, 1.98, 1.20, 0.99), (4.25, 1.98, 1.25, 0.99), (1.58, 1.98, 1.14, 0.99))[int(jr.integers(3))]; uv = lambda i, top: (U[0] + U[2] * (0.5 + V[i][0] / (w + 0.12)), U[1] + U[3] * (0.5 + V[i][1] / (d + 0.12)) + (0 if top else 0.6 * (h - V[i][2]) * np.sign(V[i][1] + 1e-6)))      # the three calmest stones of the painting
    q.mesh(V, F, 'stone_ruin', [uv(i, f[-1] >= 2 * m_) for f in F for i in f], E, tint=tint, wear=np.r_[0.55 * np.ones(m_), np.zeros((k - 1) * m_ + 1)], vtint=C); M_ = mat4(at, r); p.merge(q, M_ if m is None else np.asarray(m) @ M_, vary=False); return p

def W1():
    p = kit.Part('UND_Face_W1', 171); r = p.r; head(p)
    # the front door fills the mouth: the gaps between frame and stone are boarded up, light shows only round the leaf and through its small window
    M = mat4((0.0, -2.16, 0.20), (-6, 0, 2)); w, hgt = 0.94, 1.60; P = Patch((-1.02, 0.14, -0.30), (1.02, 0.14, -0.30), (1.02, 0.14, 2.35), (-1.02, 0.14, 2.35)); hole = [(1.02 - w / 2 - 0.05, 0.0, 1.02 + w / 2 + 0.05, 0.30 + hgt + 0.04)]
    q = kit.Part('dw', 5); planks(q, P, 'v', width=(0.15, 0.24), holes=hole, tint=(0.50, 0.48, 0.48), ends=0.0, vary=0.16); [on(q, P, (u, 0.2), (u + 0.02, 2.3), 0.07, 0.03, d=0.045, tint=OLD, ends=(0, 0), step=9, c=0.01) for u in (0.36, 1.70)]
    quad(q, [(-w / 2 - 0.02, 0.30, -0.02), (w / 2 + 0.02, 0.30, -0.02), (w / 2 + 0.02, 0.30, hgt + 0.03), (-w / 2 - 0.02, 0.30, hgt + 0.03)], [(0.38, 0.30), (0.62, 0.30), (0.62, 0.46), (0.38, 0.46)], 'glass_window', tint=pane('#FFA646', 0.52))
    door(q, np.eye(4), w, hgt, tint=(0.30, 0.60, 0.66), mat='bone_plaster', frame_tint=(0.92, 0.88, 0.84), frame=0.17, ajar=1.5, hatch=AMBER, step=False, side=-1, dark=False, gap=0.022)
    p.merge(q, M, vary=False)
    for i in range(6): x = -0.55 + i * 0.22; box(p, (0.20, 0.22, 0.30 + r.uniform(-0.05, 0.05)), T((x, -2.62 + 0.16 * abs(x) ** 2, 1.90 - 0.12 * abs(x))), (-11 + r.uniform(-4, 4), r.uniform(-5, 5), 0), mat='bone_plaster', c=0.035, taper=(1.05, 1.0), tint=(0.9, 0.88, 0.8)) if i != 3 else None
    # worn threshold in the mouth, one step before it, both hollowed by feet
    for y, top, wd, dp, th, ch in ((-2.66, 0.20, 1.30, 1.10, 0.34, ((0, 0.14, 0.16), (1, 0.20, 0.12))), (-3.52, 0.10, 1.62, 0.74, 0.40, ((0, 0.22, 0.13), (1, 0.13, 0.20)))): worn(p, (wd, dp, th), (0.03, y, top - th), (0, r.uniform(-0.6, 0.6), r.uniform(-3, 3)), (1.0, 1.0, 0.98), chips=ch)
    pr.lantern(p, (1.18, -3.28, 2.02), 'amber', 'cage', light=(8.5, 1.5), hang=0.22, s=1.05); p.tube([T((1.16, -2.20, 2.72)), (1.18, -3.32, 2.70)], 0.032, 'metal_dark', seg=6); a_, b_ = np.array(T((1.16, -2.20, 2.72))), np.array((1.18, -3.32, 2.70)); p.tube([T((1.16, -2.25, 2.20)), a_ + (b_ - a_) * 0.72], 0.022, 'metal_dark', seg=6)
    pr.sock(p, 'light_window', (-0.1, -2.5, 1.1), radius=5.5, intensity=1.1)
    pr.tin_plant(p, (-1.04, -3.30, 0.0), 1, 1.0); turn(p, [(0.10, 0), (0.115, 0.012, 1), (0.165, 0.10), (0.170, 0.17), (0.130, 0.245), (0.118, 0.27, 1), (0.142, 0.295, 1), (0.120, 0.300, 1), (0.10, 0.26), (0, 0.255)], 'stone_trim', 14, at=(-1.32, -3.12, -0.01), tint=fine('#3F7F80'), calm=pr.SMOOTH, cap=False)      # a glazed pot and a plant beside the step
    # who lives here: a bell with a red pull beside the mouth, a scraper for boots, a glazed pot
    B = np.array(T((1.30, -2.76, 2.02))); o = np.array((0.25, -0.97, 0)); e_ = B + o * 0.30; p.tube([B - o * 0.10, B + o * 0.16 + (0, 0, 0.05), e_ + (0, 0, 0.03)], 0.020, 'metal_dark', seg=6); BE = e_ - (0, 0, 0.20); turn(p, [(0.0, 0.05), (0.095, 0.0, 1), (0.115, 0.0, 1), (0.082, 0.04), (0.070, 0.12), (0.045, 0.165), (0.0, 0.17)], 'gold_aged', 12, at=tuple(BE), cap=False, tint=(0.95, 0.88, 0.80)); turn(p, [(0, -0.06), (0.022, -0.05), (0.026, -0.02), (0, 0)], 'metal_dark', 7, at=tuple(BE), cap=False)
    pr.rope(p, tuple(BE - (0, 0, 0.05)), tuple(BE - (0.0, 0.01, 0.62)), 0.0, 0.017, 4, 'cloth_patch', 6, cloth('#B5484B')); turn(p, [(0, -0.16), (0.034, -0.15), (0.050, -0.09), (0.042, -0.02), (0.0, 0.0)], 'wood_plank', 9, at=tuple(BE - (0.0, 0.01, 0.60)), tint=(1, 0.95, 0.88), cap=False)
    S_ = np.array((1.10, -3.40, 0.0)); [beam(p, [S_ + (x, 0, -0.10), S_ + (x * 0.94, 0, 0.24)], 0.045, 0.045, 'metal_dark', up=(0, 1, 0), c=0.010, ends=(0, 1), step=9, tint=(0.9, 0.9, 0.95)) for x in (-0.19, 0.19)]; box(p, (0.40, 0.022, 0.085), tuple(S_ + (0, 0, 0.11)), mat='metal_dark', c=0.006, tint=(1, 1, 1)); [ring(p, tuple(S_ + (x * 0.94, 0, 0.255)), (0, 1, 0), 0.030, 0.03, 0.016, 'metal_dark', 9, tint=(0.95, 0.95, 1.0)) for x in (-0.19, 0.19)]
    # the hat: a shack on the brow, tilted a little the other way
    q = H.house(4.7, 3.7, [dict(h=2.35, f=('v', dict(opens=[H.win(0.9, 0.7, 0.95, 0.95, AMBER, [(-1, 165), (1, 150)], paint=H.TEAL)], tint=(0.52, 0.58, 0.62), odd=[(WARM_, 0.2), (H.BLUE, 0.1)])), r=('v', dict(tint=(0.46, 0.52, 0.6))), l=('v', dict(tint=(0.50, 0.56, 0.62), opens=[H.win(0.2, 0.75, 0.7, 0.8, AMBER, [(1, 160)], grid=(2, 3))])), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), grow=(0.12, 0.10, 0.14, 0.05), braces={'f': [((0.3, 0.25), (1.6, 2.0))]})], 'hat', 18, lambda p, S: gable(p, S, 1.75, 'x', (0.6, 0.5), 0.16, skin='shingles', tint=H.ROOF, wall_tint=(0.5, 0.56, 0.62), tip=0.2), plinth=0, collide=False)
    q.wobble(0.05, 3.0); M = mat4((0.15, -1.55, 6.35), (0, 3.5, 8)); p.merge(q, M, vary=False)
    for x in (-2.1, -0.7, 0.9, 2.1): beam(p, [(x, -2.55, 6.35 - 0.02 * x), (x, 2.3, 6.30)], 0.22, 0.24, tint=OLD, ends=(1, 1))
    beam(p, [(-2.6, -2.25, 6.16), (2.6, -2.2, 6.05)], 0.22, 0.22, tint=OLD, ends=(1, 1))
    for x, a in ((-2.0, -2.62), (2.0, -2.35)): knee(p, (x * 1.12, -1.75, 5.05), (x, -2.35, 6.1), w=0.16)
    pipe(p, [(-2.55, 1.6, 3.2), (-3.05, 1.2, 4.6), (-3.05, 0.9, 7.0), (-2.75, 0.8, 9.6)], 0.15, 'metal_rust', 10, tint=(0.62, 0.62, 0.66)); pr.cowl(p, (-2.75, 0.8, 9.6), 0.34)
    pr.sock(p, 'smoke_stove', (-2.75, 0.8, 10.05)); pr.sock(p, 'sound_creak', (0, -2, 7)); pr.sock(p, 'ivy_stop', T((0.2, -3.0, 3.9)), radius=3.4); pr.sock(p, 'ivy_stop', (0, -3.2, 1.2), radius=2.4); pr.sock(p, 'plant_fern', T((-2.3, -1.9, 0.5)), r=(0, 0, -40)); pr.sock(p, 'plant_moss', T((-2.0, -2.2, 2.9)))
    p.collider('Face', (5.4, 5.2, 7.5), (0, 0.45, -0.5)); p.collider('Hat', (5.0, 4.2, 4.0), (0.15, 0.3, 6.4)); return p
WARM_ = (0.80, 0.74, 0.68)
