"""What stands on Halfway Rock: a wayside shrine (three standing stones that hold a gold ring) and boulders."""
import math, numpy as np
import kit, look, mesh
from rock import Rock, dirv
from mesh import smooth

def stone(p, at, lean, h, w, seed, top=12):
    """One standing stone: a tall splinter with a slanted head, taller than a man."""
    K = 4.0; h4, w4 = h * K, w * K; a = np.array(lean, float); face = math.degrees(math.atan2(a[1], a[0])); d = np.r_[a * 0.10 * h4, 0]; o = Rock((-6.4, -6.4, -4.4), (6.4, 6.4, h4 + 3), 0.3, seed=seed, beds=(4, 10))  # carved four times as large, then shrunk
    o.blade(np.r_[0, 0, -4.0], np.r_[d[:2], h4], face + 180, w4 * 1.15, w4 * 0.62, breaks=0.25, step=0.3, chips=2.0, point=0.72, thin=0.75, cut=[top], round=0.4, k=0.3, flat=0.8); o.commit()
    V, T, G = mesh.reduce(o, 620, 0.36); mesh.add(p, V / K + at, T, 'rock_cliff', G, lambda P, N: np.ones((len(P), 3)) * [1.0, 1.0, 1.0], lambda P, N: 0.8 * smooth(at[2] + 0.8, at[2], P[:, 2]) + 0.5 * smooth(0.5, 0.9, N[:, 2]))

def dress(rock, height, coast):
    g = kit.rng(12); c = np.array([1.2, -5.6]); z = lambda q: float(height(np.array([q[0]]), np.array([q[1]]))[0]); p = kit.Part('ISL_Halfway_Shrine', seed=9); top = []
    for k, (a, h, w) in enumerate(((205, 6.2, 1.9), (330, 5.2, 1.7), (85, 3.4, 2.1))): q = c + dirv(a) * 2.5; stone(p, np.r_[q, z(q) - 0.05], -dirv(a), h, w, 60 + k, 20 if k < 2 else 38)
    # the ring hangs between the stones, tilted, with three blunt rays: the rising sun of the kingdom
    ct = np.r_[c, z(c) + 3.7]; M = np.asarray(kit.rot(74, 8, 24), float); an = np.linspace(0, 2 * math.pi, 41); ring = np.stack([np.cos(an) * 1.9, np.sin(an) * 1.9, 0 * an], 1) @ M.T + ct
    p.tube(ring, 0.19, 'gold_aged', seg=8, caps=False, edge=np.full(41 * 8, 0.35))
    for a in (62, 90, 118): d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); p.tube(np.array([d * 1.87, d * 2.2, d * (2.9 if a == 90 else 2.6)]) @ M.T + ct, [0.15, 0.13, 0.04], 'gold_aged', seg=6)
    q = c + dirv(40) * 4.0; o = Rock((-2, -2, -2), (2, 2, 2), 0.09, seed=70, beds=(1, 2)); o.boulder((0, 0, 0.1), (1.9, 1.0, 0.8), (12, -9, 30), sides=10, round=0.12); o.boulder((-1.1, 0.9, 0.0), (0.7, 0.6, 0.5), sides=9); o.commit(); V, T, G = mesh.reduce(o, 380, 0.09, islands=True); mesh.add(p, V + np.r_[q, z(q)], T, 'rock_cliff', G, None, lambda P, N: 0.5 * smooth(0.5, 0.9, N[:, 2]))
    for x, y, s in ((-7.6, -4.6, 1.5), (7.4, 5.6, 1.15), (-5.2, 7.6, 0.7), (6.2, -7.0, 0.9)):
        o = Rock((-2.4, -2.4, -2), (2.4, 2.4, 2.4), 0.10, seed=int(80 + 10 * s), beds=(0.9, 2)); o.boulder((0, 0, 0.2), (2.0, 1.6, 1.7), sides=11, round=0.12); o.boulder((1.3, 0.6, -0.1), (1.1, 0.9, 0.9), sides=9, round=0.1); o.boulder((-0.7, 1.3, -0.2), (0.7, 0.7, 0.6), sides=9, round=0.1); o.commit(); V, T, G = mesh.reduce(o, 460, 0.11, islands=True)
        mesh.add(p, V * s + [x, y, z((x, y)) - 0.1], T, 'rock_cliff', G, None, lambda P, N: 0.75 * smooth(0.35, 0.9, N[:, 2])); p.collider(f'Boulder_{int(s * 10)}', (2.6 * s, 2.4 * s, 1.6 * s), (x, y, z((x, y)) - 0.2))
    p.collider('Shrine', (5.6, 5.4, 6), np.r_[c, z(c) - 0.2]); p.socket('SKT_sound_birds_01', (0, 0, 4)); p.socket('SKT_ivy_root_01', (-10.4, 3, z((-10.4, 3)))); p.socket('SKT_ivy_root_02', (2.8, 10.2, z((2.8, 10.2))))
    for k, (x, y, kind) in enumerate(((c[0] - 1.9, c[1] + 1.1, 'flower'), (c[0] + 2.1, c[1] - 0.5, 'fern'), (-6.4, -3.6, 'fern'), (6.3, 4.6, 'grass'), (c[0] + 0.4, c[1] + 2.2, 'flower'), (-5.6, 6.7, 'grass'))): p.socket(f'SKT_plant_{kind}_{k + 1:02d}', (x, y, z((x, y))))
    p.build()
