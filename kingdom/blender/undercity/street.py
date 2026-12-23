"""Ground of Tallow Row: wavy cobbles, gutter, old paving slabs, planks, puddle sheets."""
from parts import *

def frame_at():
    P = K_PATH; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return P, T
from parts import _PATH as K_PATH
kit.MATERIALS = [*kit.MATERIALS, 'puddle']      # own shader, provided by src/modules/undercity/alley.ts

def height(x, z, t):
    """three.js x, z and distance from the centre line (west positive)."""
    q = np.stack([np.asarray(x, float), np.asarray(z, float), 0 * np.asarray(x, float)], 1); a = np.abs(t)
    return -0.05 * (1 - np.clip(a / 2.2, 0, 1) ** 2) - 0.075 * np.exp(-(t + 0.15) ** 2 / 0.05) + 0.045 * noise(q * 0.45, 7) + 0.02 * noise(q * 1.3, 9)

def curve():
    """Centre line of the ground sheet: metres along it, points (three.js x, z), direction, normal to the west."""
    P, T = frame_at(); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P0 = P[0] - T[0] * 6; P1 = P[-1] + T[-1] * 6
    s = np.linspace(-6, d[-1] + 6, 190); X = np.stack([np.interp(s, np.r_[-6, d, d[-1] + 6], np.r_[P0[i], P[:, i], P1[i]]) for i in (0, 2)], 1); Tn = np.gradient(X, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; return s, X, np.stack([Tn[:, 1], -Tn[:, 0]], 1)
CURVE = curve()

def on_street(s, t):
    """(metres along, metres west) on the ground sheet -> Blender x, y, z of the cobbles. The same two numbers are the UV of the cobbles."""
    S, X, Nn = CURVE; s, t = np.asarray(s, float), np.asarray(t, float); x, z = [np.interp(s, S, X[:, i]) + np.interp(s, S, Nn[:, i]) * t for i in (0, 1)]; return np.stack([x, -z, height(x, z, t)], 1)

def along(z): S, X, _ = CURVE; o = np.argsort(X[:, 1]); return float(np.interp(z, X[o, 1], S[o]))

def ground():
    p = kit.Part('UND_Ground', 7); s, X, Nn = CURVE
    t = np.r_[-9, -7, -5.5, np.linspace(-4.4, -0.8, 11), np.linspace(-0.6, 0.35, 9), np.linspace(0.6, 4.4, 12), 5.5, 7, 9]; V = X[:, None] + Nn[:, None] * t[None, :, None]; tt = np.broadcast_to(t, V.shape[:2]).ravel(); V = V.reshape(-1, 2); h = height(V[:, 0], V[:, 1], tt); W = np.stack([V[:, 0], -V[:, 1], h], 1); n = len(t)
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(s) - 1) for j in range(n - 1)]; A = W[list(F[0])]; F = F if np.cross(A[1] - A[0], A[2] - A[0])[2] > 0 else [f[::-1] for f in F]
    UV = np.stack([np.repeat(s, n), tt], 1); p.mesh(W, F, 'cobble_wet', [tuple(UV[i]) for f in F for i in f], tint=(0.9, 0.94, 1.0), rnd=0.5, wear=np.clip(0.45 * np.exp(-((np.abs(tt) - 2.6) / 0.9) ** 2) + 0.35 * np.exp(-(tt + 0.15) ** 2 / 0.08), 0, 1))
    p.collider('Ground', (26, 82, 1.0), (32, -154, -1.03)); return p

def _at(z, t):
    """Point of the alley at depth z (three.js), t metres west of the centre line."""
    x, zz, _ = spot(1, z, t); return x, zz

# z, metres west of the centre, half width across, half length along
PUDDLES = [(182.6, -0.9, 1.05, 1.15), (180.2, 1.15, 0.75, 1.0), (176.6, 0.75, 0.8, 1.9), (171.0, -0.55, 0.85, 1.3), (166.3, 0.5, 0.6, 1.5), (160.2, -0.4, 0.75, 1.7), (155.0, 0.35, 0.9, 1.4), (150.6, -0.35, 1.3, 1.3), (147.4, 0.9, 1.0, 1.1), (142.6, -1.1, 0.9, 1.2), (137.4, 0.7, 1.0, 1.6), (130.5, -0.5, 1.1, 1.7)]

def puddles():
    """Sheets that lie 14 mm above the cobbles and share their UV. Paint.A: 0 in the middle, 1 at the outer border; the shader decides where the water ends."""
    p = kit.Part('UND_Puddles', 9); lift = np.array((0, 0, 0.014))
    def sheet(st, F, W, rnd):
        V = on_street(st[:, 0], st[:, 1]) + lift; A = V[list(F[0])]; F = F if np.cross(A[1] - A[0], A[2] - A[0])[2] > 0 else [f[::-1] for f in F]; p.mesh(V, F, 'puddle', [tuple(st[q]) for f in F for q in f], wear=np.clip(W, 0, 1), rnd=rnd)
    for i, (z, t, a, b) in enumerate(PUDDLES):
        n, m = 5, 24; S = [(along(z), t)]; W = [0.0]; f = np.arange(m) / m * 2 * math.pi; k = 1.32 * (1 + 0.17 * np.sin(2 * f + i * 1.7) + 0.12 * np.sin(3 * f + i) + 0.07 * np.sin(5 * f + 2.1 * i))
        for j in range(1, n + 1): r = j / n; S += list(np.stack([along(z) + np.sin(f) * r * k * b, t + np.cos(f) * r * k * a], 1)); W += [r] * m
        F = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + (q - 1) * m + j, 1 + q * m + j, 1 + q * m + (j + 1) % m, 1 + (q - 1) * m + (j + 1) % m) for q in range(1, n) for j in range(m)]; sheet(np.array(S), F, np.array(W), 0.2)
    sv = np.arange(along(191), along(121), 0.33 if along(121) > along(191) else -0.33); c = -0.15 + 0.05 * np.sin(sv * 0.9); w = 0.24 + 0.07 * np.sin(sv * 0.53 + 1.0) + 0.05 * np.sin(sv * 1.7); S, W = [], []   # the trickle in the gutter
    for x, y, g in zip(sv, c, w): S += [(x, y + q * g) for q in (-1, -0.55, 0, 0.55, 1)]; W += [1.0] * 5 if any(((x - along(z)) / b) ** 2 + ((y + 0.0 - t) / a) ** 2 < 0.85 for z, t, a, b in PUDDLES) else [1.0, 0.66, 0.25, 0.66, 1.0]      # where it runs into a puddle, the puddle takes over
    sheet(np.array(S), [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(len(sv) - 1) for j in range(4)], np.array(W), 0.8); return p

def slabs():
    """Old-kingdom paving between the cobbles, planks over the gutter, straw, a drain."""
    p = kit.Part('UND_Slabs', 10); r = p.r; H_ = lambda x, z, t: height(np.array([x]), np.array([z]), np.array([t]))[0]
    for z, t, w, d, a in ((184.2, 1.35, 1.9, 1.7, 8), (183.0, -2.3, 1.7, 1.9, -12), (172.6, 1.2, 1.8, 1.5, -6), (169.4, -1.15, 1.6, 1.8, 10), (163.0, 1.0, 1.7, 1.9, 4), (157.6, 0.9, 1.6, 1.5, -14), (152.8, -1.3, 1.9, 1.7, 6), (149.2, 1.5, 1.8, 1.8, 24), (145.2, -1.2, 1.7, 1.5, -18), (140.0, -0.9, 1.8, 1.7, 30), (134.0, 1.3, 1.6, 1.8, 12), (127.5, -1.2, 1.8, 1.6, -5)):
        x, zz = _at(z, t); p.block((w, d, 0.34), at=(x, -zz, H_(x, zz, t) - 0.275 + r.uniform(-0.012, 0.012)), r=(r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6), a), mat='stone_ruin', bevel=0.06, jitter=0.05, tint=shade((0.50, 0.55, 0.60), r, 0.12), wear=0.45, single=True)
    from face import worn
    x, zz = _at(178.95, 0.50); worn(p, (1.62, 1.34, 0.42), (x, -zz, H_(x, zz, 0.5) + 0.125 - 0.42), (0.8, -0.6, 19), (0.86, 0.90, 0.94), dish=0.014, c=0.045, chips=((0, 0.24, 0.16), (1, 0.16, 0.27)))      # doorstep-high stone everybody steps over, 12 cm proud
    for z, n, a in ((179.6, 3, 4), (167.6, 2, -8), (159.0, 3, 6), (146.2, 3, -20), (138.6, 2, 12)):
        for i in range(n): x, zz = _at(z + (i - n / 2) * 0.27, -0.15); box(p, (1.25 * r.uniform(0.9, 1.15), 0.24, 0.05), (x, -zz, H_(x, zz, 0.6) + 0.02), (0, r.uniform(-2, 2), a + r.uniform(-4, 4)), mat='wood_plank', c=0.012, tint=shade((0.70, 0.72, 0.76), r, 0.2))
    V, F, U = [], [], []   # straw: single fat stalks where goods are unloaded
    for cz, ct, sp, n in ((179.0, -2.0, 1.1, 60), (186.0, 2.2, 0.9, 36), (168.5, 1.6, 0.7, 34), (143.5, 1.7, 0.7, 30), (137.0, -1.8, 0.8, 30)):
        for i in range(n): x, zz = _at(cz + r.normal() * sp * 0.6, ct + r.normal() * sp * 0.45); a = r.uniform(0, 6.28); l = r.uniform(0.10, 0.24); d = np.array((math.cos(a), math.sin(a), 0)) * l; s = np.array((-math.sin(a), math.cos(a), 0)) * 0.009; o = np.array((x, -zz, H_(x, zz, ct) + 0.012 + 0.012 * r.random())); k = len(V); V += [o - d - s, o + d - s, o + d + s + (0, 0, 0.012), o - d + s + (0, 0, 0.004)]; F.append((k, k + 1, k + 2, k + 3)); U += [(0, 0), (l * 2, 0), (l * 2, 0.02), (0, 0.02)]
    p.mesh(np.array(V), F, 'rope', U, tint=(1.0, 0.92, 0.62), edge=np.full(len(V), 0.3)); return p
