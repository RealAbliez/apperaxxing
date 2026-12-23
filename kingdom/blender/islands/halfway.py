"""What stands on Halfway Rock: a wayside shrine (three standing stones that hold a gold ring) and boulders."""
import math, numpy as np
import grass, kit, look, mesh, strata
from rock import Rock, dirv
from mesh import smooth

def stone(p, at, lean, h, w, seed, top=12):
    """One standing stone: a tall splinter with a slanted head, taller than a man."""
    K = 4.0; h4, w4 = h * K, w * K; a = np.array(lean, float); face = math.degrees(math.atan2(a[1], a[0])); d = np.r_[a * 0.10 * h4, 0]; o = Rock((-6.4, -6.4, -4.4), (6.4, 6.4, h4 + 3), 0.3, seed=seed, beds=(4, 10))  # carved four times as large, then shrunk
    o.blade(np.r_[0, 0, -4.0], np.r_[d[:2], h4], face + 180, w4 * 1.15, w4 * 0.62, breaks=0.25, step=0.3, chips=2.4, point=0.72, thin=0.75, cut=[top], round=0.4, k=0.3, flat=0.8); o.commit()
    V, T, G = mesh.reduce(o, 620, 0.36); mesh.add(p, V / K + at, T, 'bone_plaster', G, None, lambda P, N: 0.8 * smooth(at[2] + 0.8, at[2], P[:, 2]) + 0.5 * smooth(0.5, 0.9, N[:, 2]), facet=strata.tones(V / K, T, seed=seed, lift=0.24, small=0.2))

def dress(rock, height, coast):
    g = kit.rng(12); c = np.array([1.2, -5.6]); z = lambda q: float(height(np.array([q[0]]), np.array([q[1]]))[0]); p = kit.Part('ISL_Halfway_Shrine', seed=9); top = []
    for k, (a, h, w) in enumerate(((205, 6.2, 1.9), (330, 5.2, 1.7), (85, 3.4, 2.1))): q = c + dirv(a) * 2.5; stone(p, np.r_[q, z(q) - 0.05], -dirv(a), h, w, 60 + k, 20 if k < 2 else 38)
    # the ring hangs between the stones, tilted, with three blunt rays: the rising sun of the kingdom
    ct = np.r_[c, z(c) + 3.7]; M = np.asarray(kit.rot(74, 8, 24), float); an = np.linspace(0, 2 * math.pi, 41); ring = np.stack([np.cos(an) * 1.9, np.sin(an) * 1.9, 0 * an], 1) @ M.T + ct
    p.tube(ring, 0.19, 'gold_aged', seg=8, caps=False, edge=np.full(41 * 8, 0.35))
    for a in (62, 90, 118): d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); p.tube(np.array([d * 1.87, d * 2.2, d * (2.9 if a == 90 else 2.6)]) @ M.T + ct, [0.15, 0.13, 0.04], 'gold_aged', seg=6)
    q = c + dirv(40) * 4.0; o = Rock((-2, -2, -2), (2, 2, 2), 0.09, seed=70, beds=(1, 2)); o.boulder((0, 0, 0.1), (1.9, 1.0, 0.8), (12, -9, 30), sides=10, round=0.12); o.boulder((-1.1, 0.9, 0.0), (0.7, 0.6, 0.5), sides=9); o.commit(); V, T, G = mesh.reduce(o, 380, 0.09, islands=True); mesh.add(p, V + np.r_[q, z(q)], T, 'rock_cliff', G, None, lambda P, N: 0.5 * smooth(0.5, 0.9, N[:, 2]), facet=strata.tones(V, T, seed=3, lift=0.15, small=0.2))
    for x, y, s in ((-7.6, -4.6, 1.5), (7.4, 5.6, 1.15), (-5.2, 7.6, 0.7), (6.2, -7.0, 0.9)):
        o = Rock((-2.4, -2.4, -2), (2.4, 2.4, 2.4), 0.10, seed=int(80 + 10 * s), beds=(0.9, 2)); o.boulder((0, 0, 0.2), (2.0, 1.6, 1.7), sides=11, round=0.12); o.boulder((1.3, 0.6, -0.1), (1.1, 0.9, 0.9), sides=9, round=0.1); o.boulder((-0.7, 1.3, -0.2), (0.7, 0.7, 0.6), sides=9, round=0.1); o.commit(); V, T, G = mesh.reduce(o, 460, 0.11, islands=True)
        mesh.add(p, V * s + [x, y, z((x, y)) - 0.1], T, 'rock_cliff', G, None, lambda P, N: 0.75 * smooth(0.35, 0.9, N[:, 2]), facet=strata.tones(V, T, seed=4, lift=0.15, small=0.2)); p.collider(f'Boulder_{int(s * 10)}', (2.6 * s, 2.4 * s, 1.6 * s), (x, y, z((x, y)) - 0.2))
    path(p, height)
    p.collider('Shrine', (5.6, 5.4, 6), np.r_[c, z(c) - 0.2]); p.socket('SKT_sound_birds_01', (0, 0, 4)); p.socket('SKT_ivy_root_01', (-10.4, 3, z((-10.4, 3)))); p.socket('SKT_ivy_root_02', (2.8, 10.2, z((2.8, 10.2))))
    for k, (x, y, kind) in enumerate(((c[0] - 1.9, c[1] + 1.1, 'flower'), (c[0] + 2.1, c[1] - 0.5, 'fern'), (-6.4, -3.6, 'fern'), (6.3, 4.6, 'grass'), (c[0] + 0.4, c[1] + 2.2, 'flower'), (-5.6, 6.7, 'grass'))): p.socket(f'SKT_plant_{kind}_{k + 1:02d}', (x, y, z((x, y))))
    p.build()


WAY = np.array([(1.0, -3.4), (-1.0, -1.4), (-1.9, 1.4), (-0.6, 4.2), (0.3, 6.8), (0.0, 9.6)])   # from the ring of stones to the bridge

def track():
    Q = kit.smooth_path(np.c_[WAY, 0 * WAY[:, 0]], 9)[:, :2]; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = len(Q); t = np.linspace(0, 1, n); q = np.c_[t * 9, 0 * t, 0 * t]; half = 0.80 + 0.35 * smooth(0.75, 1.0, t) + 0.35 * smooth(0.12, 0.0, t); return Q, np.c_[-T[:, 1], T[:, 0]], half * (1 + 0.30 * kit.noise(q, 3)), half * (1 + 0.30 * kit.noise(q, 4))

def path(p, height):
    """Trodden earth with a few flat stones in it. The edge of the earth dips under the grass."""
    g = kit.rng(31); Q, X, a, b = track(); n = len(Q); rows = [(-1.0, -0.10), (-0.72, 0.055), (0.0, 0.03), (0.72, 0.055), (1.0, -0.10)]; V = []
    for k, dz in rows: c = Q + X * (k * (a if k < 0 else b))[:, None]; V.append(np.c_[c, height(c[:, 0], c[:, 1]) + dz + 0.012 * kit.noise(np.c_[c * 1.7, 0 * c[:, 0]], 9)])
    V = np.stack(V, 1).reshape(-1, 3); m = len(rows); T = np.array([t for i in range(n - 1) for j in range(m - 1) for t in ((i * m + j, i * m + j + 1, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j))])
    if np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]])[2] < 0: T = T[:, ::-1]
    col = np.tile([[0.62, 0.55, 0.42], [0.86, 0.74, 0.60], [1.0, 0.90, 0.76], [0.86, 0.74, 0.60], [0.62, 0.55, 0.42]], (n, 1)); mesh.add(p, V, T, 'rock_cliff', None, lambda P, N: col, 0.0)
    i = 2.0
    while i < n - 2:
        k = int(i); side = g.uniform(-0.42, 0.42); c = Q[k] + X[k] * side * (a[k] + b[k]) * 0.5; r = g.uniform(0.34, 0.62); an = np.arange(6) / 6 * 6.283 + g.uniform(0, 1) + g.uniform(-0.25, 0.25, 6); z = float(height(c[:1], c[1:2])[0])
        p.prism([(math.cos(u) * r * g.uniform(0.85, 1.15), math.sin(u) * r * 0.78 * g.uniform(0.85, 1.15)) for u in an], 0.22, 'paving_ivory', (*c, z + 0.02), (g.uniform(-2.5, 2.5), g.uniform(-2.5, 2.5), math.degrees(math.atan2(X[k][1], X[k][0]))), bevel=0.05, tint=tuple(np.array([0.80, 0.76, 0.74]) * g.uniform(0.9, 1.1)), wear=0.25); i += g.uniform(2.6, 5.0)

def meadow(w, height, coast):
    """Tufts beside the path, around the stones and in loose drifts over the lawn, so that it is no green plate."""
    g = kit.rng(32); Q, X, a, b = track(); B = []
    for sg, e in ((-1, a), (1, b)): k = g.integers(1, len(Q) - 3, 70); B.append(Q[k] + X[k] * sg * (e[k] * g.uniform(0.86, 1.25, 70))[:, None])
    P = np.c_[g.uniform(-11, 11, 900), g.uniform(-10, 10, 900)]; f = kit.noise(np.c_[P / 3.1, 0 * P[:, 0]], 21) + 0.35 * kit.noise(np.c_[P / 1.2, 0 * P[:, 0]], 22); far = np.min(np.linalg.norm(P[:, None] - Q[None], axis=2), 1); P = P[(f > 0.12) & (coast.inside(P[:, 0], P[:, 1]) < -0.8) & (far > 1.3)]; B.append(P)
    B = np.vstack(B); n = len(B); k = g.integers(4, 7, n); r = np.repeat(np.arange(n), k); an = g.uniform(0, 6.283, len(r)); d = np.c_[np.cos(an), np.sin(an), 0 * an]; big = np.clip(g.normal(1, 0.3, n), 0.5, 1.8)[r]; C = grass.GREEN[g.choice(4, n, p=[.4, .25, .25, .1])][r] * g.uniform(0.85, 1.05, (len(r), 1))
    grass.blades(w, np.c_[B, height(B[:, 0], B[:, 1]) - 0.04][r] + d * 0.10 * g.random((len(r), 1)), [0, 0, 1] + d * g.uniform(0.2, 0.75, (len(r), 1)), big * g.uniform(0.22, 0.44, len(r)), g.uniform(0.05, 0.095, len(r)), d, [0, 0, 1.3] + d * 0.3, C * 0.70, np.clip(C, 0, 1), 0.10, d * 0.05, g.uniform(0.2, 1.0, len(r)), 'spike')
