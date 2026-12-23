"""W1, the Face: head of an old-kingdom statue, sunk to the chin. Its open mouth is a front door, a shack sits on its brow like a hat."""
from parts import *
import sculpt, props as pr, houses as H

TILT = mat4((0, 0, 0), (-11, 0, 0))
def T(q): q = np.asarray(q, float); return TILT[:3, :3] @ q + TILT[:3, 3]

# ---- the head is built from big blocks: courses (height above the chin) and the upright joints of each course (degrees around the head, 0 = nose, minus = street side)
COURSES = (1.70, 3.42, 5.74)
UPRIGHT = ((-57, 60, 118, -118), (-36, 33, 84, -88), (-53, 55, 112, -112), (-15, 41, 88, -78))
CRACKS = (((-58, 3.42), (-62, 3.26), (-60, 3.12), (-67, 2.80), (-65, 2.62), (-73, 2.16), (-71, 1.98), (-75, 1.72)), ((-34, 1.72), (-37.5, 1.46), (-36, 1.34), (-42, 1.00), (-41, 0.86), (-48, 0.40), (-49, 0.05)), ((-42, 1.00), (-36.5, 0.74), (-35.5, 0.52)), ((-67, 2.80), (-60, 2.52), (-57, 2.22)))      # two long cracks in the cheek, each with one branch
CRACK_W = ((0.070, 0.058, 0.066, 0.052, 0.058, 0.040, 0.034, 0.020), (0.075, 0.056, 0.064, 0.050, 0.048, 0.032, 0.012), (0.036, 0.024, 0.008), (0.036, 0.024, 0.008))
R_HEAD = 2.95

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

def head(p, tris=34000, voxel=0.036):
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
    # stone, not clay: chisel facets, blocks that have settled a little, open joints between them
    eye = lambda P: np.clip(1.6 - np.linalg.norm((np.abs(P[:, [0]]) - 1.22, P[:, [1]] + 2.4, P[:, [2]] - 4.62), axis=0)[:, 0] / 0.85, 0, 1)
    jr = rng(77); off = jr.uniform(-1, 1, 64)
    def relief(P):
        d, hw, dep, b, _ = joints(P); face = np.clip((1.6 - P[:, 1]) / 0.8, 0, 1); calm = 1 - 0.85 * eye(P); q = np.clip(1.25 * (1 - d / hw), 0, 1)
        return (0.045 * sculpt.swell(P, 1.5, 3) + 0.016 * sculpt.swell(P, 0.55, 5)) * calm + 0.020 * off[b % 64] * calm - dep * q * face
    s.displace(relief, 0.26)
    damp = lambda P, N, cav: np.clip(0.45 * cav + 0.75 * np.clip(1 - (P[:, 2] + 0.2) / 1.5, 0, 1) + 0.35 * np.clip(N[:, 2] - 0.55, 0, 1), 0, 0.85) * (1 - 0.8 * eye(P))
    from scipy.spatial import cKDTree
    RL = cKDTree(np.concatenate([kit.resample(q, 0.03) for q in lines])); near = lambda P: RL.query(P)[0]
    foc = lambda P: np.clip(1.6 - near(P) / 0.25, 0, 1) + np.clip(1.3 - np.linalg.norm((P - (0, -3, 3.2)) / (2.6, 1.6, 3.4), axis=1), 0, 1)
    s.add_to(p, 'bone_plaster', tris=tris, edge=0, ridge=0.30, wear=damp, focus=foc, m=TILT, tint=(0.66, 0.74, 0.80))
    # paint: every block its own stone, dark open joints, a lighter lid, rain streaks under the eyes and the band
    P = (p.V[-1] - TILT[:3, 3]) @ TILT[:3, :3]; d, hw, dep, b, core = joints(P); hue = np.stack([1 + 0.16 * jr.uniform(-1, 1, 64), 1 + 0.12 * jr.uniform(-1, 1, 64), 1 + 0.12 * jr.uniform(-1, 1, 64)], 1) * (1 + 0.13 * jr.uniform(-1, 1, 64))[:, None]
    T = hue[b % 64]; inside = np.clip((1.02 - d / core) / 0.25, 0, 1) * (P[:, 1] < 1.6); fresh = np.clip((1.1 - d / hw) / 0.2, 0, 1) * (1 - inside) * np.clip((hw - core) / 0.02, 0, 1) * (P[:, 1] < 1.6); T = T * (1 + 0.32 * fresh[:, None] * np.array((1.1, 1.0, 0.86))); T = T * (1 - inside[:, None]) + np.array((0.30, 0.34, 0.44)) * inside[:, None]; ax = np.abs(P[:, 0]); lid = np.clip(1.35 - np.hypot((ax - 1.26) / 1.0, (P[:, 2] - 4.70) / 0.62), 0, 0.3) / 0.3 * (P[:, 2] > np.interp(ax, X, Z) - 0.10) * (P[:, 1] < -1.2)
    T = T * (1 - lid[:, None]) + np.array((1.50, 1.44, 1.36)) * lid[:, None]; line = np.clip(1.5 - near(P) / 0.075, 0, 1) * (P[:, 2] < np.interp(ax, X, Z) - 0.05); T = T * (1 - line[:, None]) + np.array((0.24, 0.28, 0.38)) * line[:, None]
    p.E[-1] = np.maximum(p.E[-1] * 0.8, np.clip(1 - np.abs(d / hw - 1.25) / 0.4, 0, 1) * (P[:, 1] < 1.6) * np.clip(0.75 + 0.8 * sculpt.swell(P, 0.5, 12), 0, 1))      # worn, light edges along the joints
    p.T[-1] = np.clip(T, 0, 1.6); return p

def worn(p, size, at, r=(0, 0, 0), tint=(0.6, 0.66, 0.72), m=None, dish=0.018, c=0.032):
    """Thick threshold stone in one calm tone, the inside of a single painted stone (stone_ruin: the shader keeps its level faces free of blotches, bone_plaster it does not): hollow in the middle, soft bevel with painted light, two chipped corners."""
    w, d, h = size; jr = p.r; n = 5; X = np.linspace(-w / 2, w / 2, n + 1); Y = np.linspace(-d / 2, d / 2, 4); q = kit.Part('w', int(jr.integers(1e6)))
    ring_ = [(x, Y[0]) for x in X] + [(X[-1], y) for y in Y[1:]] + [(x, Y[-1]) for x in X[-2::-1]] + [(X[0], y) for y in Y[-2:0:-1]]; R = np.array(ring_) + jr.uniform(-0.012, 0.012, (len(ring_), 2)); corner = [0, n]; k = np.zeros(len(R)); k[corner] = 1
    for i in corner: R[i] *= (0.95, 0.92)
    inn = lambda e: R - np.sign(R) * np.minimum(e, np.abs(R)) * np.stack([np.abs(R[:, 0]) > w * 0.46, np.abs(R[:, 1]) > d * 0.40], 1); zt = lambda Q: h - dish * np.clip(1 - (Q[:, 0] / (w * 0.42)) ** 2, 0, 1) - 0.012 * k
    rows = [np.c_[R, np.zeros(len(R))], np.c_[R, zt(R) - c], np.c_[inn(c * 0.35), zt(R) - c * 0.35], np.c_[inn(c), zt(R)]]; V = np.vstack(rows + [[(0, 0, h - dish)]]); m_ = len(R); F = [(a * m_ + i, a * m_ + (i + 1) % m_, (a + 1) * m_ + (i + 1) % m_, (a + 1) * m_ + i) for a in range(3) for i in range(m_)] + [(3 * m_ + i, 3 * m_ + (i + 1) % m_, 4 * m_) for i in range(m_)]
    E = np.r_[np.zeros(m_), 0.35 * np.ones(m_), np.ones(m_), np.zeros(m_ + 1)]; U = ((2.87, 1.98, 1.20, 0.99), (4.25, 1.98, 1.25, 0.99), (1.58, 1.98, 1.14, 0.99))[int(jr.integers(3))];      # the three calmest stones of the painting
    q.mesh(V, F, 'stone_ruin', [(U[0] + U[2] * (0.5 + V[i][0] / (w + 0.12)), U[1] + U[3] * (0.5 + V[i][1] / (d + 0.12))) if f[-1] >= 3 * m_ or V[i][2] > h - 1.2 * c else (U[0] + U[2] * (0.5 + V[i][0] / (w + 0.12)), U[1] + U[3] * (0.5 + V[i][1] / (d + 0.12)) - 0.6 * (h - V[i][2]) * np.sign(V[i][1] + 1e-6) * -1) for f in F for i in f], E, tint=tint, wear=np.r_[0.7 * np.ones(m_), np.zeros(3 * m_ + 1)]); M_ = mat4(at, r); p.merge(q, M_ if m is None else np.asarray(m) @ M_, vary=False); return p

def W1():
    p = kit.Part('UND_Face_W1', 171); r = p.r; head(p)
    # the front door fills the mouth: the gaps between frame and stone are boarded up, light shows only round the leaf and through its small window
    M = mat4((0.0, -2.16, 0.20), (-6, 0, 2)); w, hgt = 0.94, 1.60; P = Patch((-1.02, 0.14, -0.30), (1.02, 0.14, -0.30), (1.02, 0.14, 2.35), (-1.02, 0.14, 2.35)); hole = [(1.02 - w / 2 - 0.05, 0.0, 1.02 + w / 2 + 0.05, 0.30 + hgt + 0.04)]
    q = kit.Part('dw', 5); planks(q, P, 'v', width=(0.15, 0.24), holes=hole, tint=(0.50, 0.48, 0.48), ends=0.0, vary=0.16); [on(q, P, (u, 0.2), (u + 0.02, 2.3), 0.07, 0.03, d=0.045, tint=OLD, ends=(0, 0), step=9, c=0.01) for u in (0.36, 1.70)]
    quad(q, [(-w / 2 - 0.02, 0.30, -0.02), (w / 2 + 0.02, 0.30, -0.02), (w / 2 + 0.02, 0.30, hgt + 0.03), (-w / 2 - 0.02, 0.30, hgt + 0.03)], [(0.38, 0.30), (0.62, 0.30), (0.62, 0.46), (0.38, 0.46)], 'glass_window', tint=pane('#FFA646', 0.95))
    door(q, np.eye(4), w, hgt, tint=(0.30, 0.60, 0.66), mat='bone_plaster', frame_tint=(0.92, 0.88, 0.84), frame=0.17, ajar=1.5, hatch=AMBER, step=False, side=-1, dark=False, gap=0.05)
    quad(q, [(w / 2 - 0.016, 0.165, 0.03), (w / 2 - 0.016, 0.070, 0.03), (w / 2 - 0.022, 0.070, hgt - 0.02), (w / 2 - 0.022, 0.165, hgt - 0.02)], [(0.40, 0.31), (0.44, 0.31), (0.44, 0.46), (0.40, 0.46)], 'glass_window', tint=pane('#FFB860', 1.0))      # light of the room on the jamb, seen through the gap at the lock
    p.merge(q, M, vary=False)
    for i in range(6): x = -0.55 + i * 0.22; box(p, (0.20, 0.22, 0.30 + r.uniform(-0.05, 0.05)), T((x, -2.62 + 0.16 * abs(x) ** 2, 1.90 - 0.12 * abs(x))), (-11 + r.uniform(-4, 4), r.uniform(-5, 5), 0), mat='bone_plaster', c=0.035, taper=(1.05, 1.0), tint=(0.9, 0.88, 0.8)) if i != 3 else None
    # worn threshold in the mouth, one step before it, both hollowed by feet
    for y, top, wd, dp, th in ((-2.66, 0.20, 1.30, 1.10, 0.34), (-3.52, 0.10, 1.62, 0.74, 0.40)): worn(p, (wd, dp, th), (0.03, y, top - th), (0, r.uniform(-0.6, 0.6), r.uniform(-3, 3)), (1.0, 1.0, 0.98))
    pr.lantern(p, (1.18, -3.28, 2.02), 'amber', 'cage', light=(8.5, 1.5), hang=0.22, s=1.05); p.tube([T((1.16, -2.20, 2.72)), (1.18, -3.32, 2.70)], 0.032, 'metal_dark', seg=6); a_, b_ = np.array(T((1.16, -2.20, 2.72))), np.array((1.18, -3.32, 2.70)); p.tube([T((1.16, -2.25, 2.20)), a_ + (b_ - a_) * 0.72], 0.022, 'metal_dark', seg=6)
    pr.sock(p, 'light_window', (-0.1, -2.5, 1.1), radius=5.5, intensity=1.1)
    pr.tin_plant(p, (-1.04, -3.30, 0.0), 1, 1.0); pr.tin(p, (-1.30, -3.12, 0.0), 0.13, 0.22, tint=(0.6, 0.8, 0.85))      # they stand on the street beside the step
    # the hat: a shack on the brow, tilted a little the other way
    q = H.house(4.7, 3.7, [dict(h=2.35, f=('v', dict(opens=[H.win(0.9, 0.7, 0.95, 0.95, AMBER, [(-1, 165), (1, 150)], paint=H.TEAL)], tint=(0.52, 0.58, 0.62), odd=[(WARM_, 0.2), (H.BLUE, 0.1)])), r=('v', dict(tint=(0.46, 0.52, 0.6))), l=('v', dict(tint=(0.50, 0.56, 0.62), opens=[H.win(0.2, 0.75, 0.7, 0.8, AMBER, [(1, 160)], grid=(2, 3))])), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), grow=(0.12, 0.10, 0.14, 0.05), braces={'f': [((0.3, 0.25), (1.6, 2.0))]})], 'hat', 18, lambda p, S: gable(p, S, 1.75, 'x', (0.6, 0.5), 0.16, skin='shingles', tint=H.ROOF, wall_tint=(0.5, 0.56, 0.62), tip=0.2), plinth=0, collide=False)
    q.wobble(0.05, 3.0); M = mat4((0.15, -1.55, 6.35), (0, 3.5, 8)); p.merge(q, M, vary=False)
    for x in (-2.1, -0.7, 0.9, 2.1): beam(p, [(x, -2.55, 6.35 - 0.02 * x), (x, 2.3, 6.30)], 0.22, 0.24, tint=OLD, ends=(1, 1))
    beam(p, [(-2.6, -2.25, 6.16), (2.6, -2.2, 6.05)], 0.22, 0.22, tint=OLD, ends=(1, 1))
    for x, a in ((-2.0, -2.62), (2.0, -2.35)): knee(p, (x * 1.12, -1.75, 5.05), (x, -2.35, 6.1), w=0.16)
    pipe(p, [(-2.55, 1.6, 3.2), (-3.05, 1.2, 4.6), (-3.05, 0.9, 7.0), (-2.75, 0.8, 9.6)], 0.15, 'metal_rust', 10, tint=(0.62, 0.62, 0.66)); pr.cowl(p, (-2.75, 0.8, 9.6), 0.34)
    pr.sock(p, 'smoke_stove', (-2.75, 0.8, 10.05)); pr.sock(p, 'sound_creak', (0, -2, 7)); pr.sock(p, 'ivy_stop', T((0.2, -3.0, 3.9)), radius=3.4); pr.sock(p, 'ivy_stop', (0, -3.2, 1.2), radius=2.4); pr.sock(p, 'drip_brow', T((0.6, -3.3, 5.0))); pr.sock(p, 'plant_fern', T((-2.3, -1.9, 0.5)), r=(0, 0, -40)); pr.sock(p, 'plant_moss', T((-2.0, -2.2, 2.9)))
    p.collider('Face', (5.4, 5.2, 7.5), (0, 0.45, -0.5)); p.collider('Hat', (5.0, 4.2, 4.0), (0.15, 0.3, 6.4)); return p
WARM_ = (0.80, 0.74, 0.68)
