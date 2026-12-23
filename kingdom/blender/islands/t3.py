import sys, time; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/islands')
import numpy as np, rock, sculpt, preview, kit
from hero_shape import *
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
s = Rock((-100, -92, -184), (100, 96, 4), H, seed=seed); r = s.r; L = coast.length
dirv = lambda deg: np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])

def ring(where, length, d0, d1, sizes, weights, t, seed, seams=0.7, gap=0.12, jitter=0.25, kick=1.5, big_o={}, small_o={}, small=(3.5, 9)):
    """A ring of giants with clusters of smaller blades in their seams. where(u, depth) -> (point xy, outward degrees), u = 0..1 around."""
    g = kit.rng(seed); W = widths(g, length, sizes, weights); at = (np.cumsum(W) - W / 2) / length + g.uniform(); n = len(W)
    for i, (u, w) in enumerate(zip(at, W)):
        big = w / np.mean(W); dd = d0 + (d1 - d0) * g.uniform(1 - jitter, 1 + jitter) * (0.7 + 0.3 * min(big, 1.6)); th = t * (0.75 + 0.35 * big); a2, out = where(u, d0); b2, _ = where(u + g.uniform(-0.012, 0.012), dd); O = dirv(out)
        a = np.r_[a2 - O * (th / 2 - g.uniform(-1.5, 1.5)), -d0]; b = np.r_[b2 - O * (th * 0.28 - kick), -dd]; s.blade(a, b, out + g.uniform(-12, 12), w * (1.32 if g.random() > gap else 1.0), th, seed=int(g.integers(1e9)), **big_o)
        if g.random() < seams:   # the seam to the next giant
            v = u + W[i] / 2 / length
            for j in range(g.integers(1, 4)):
                w2 = g.uniform(*small) * (1 if j else 1.2); t2 = w2 * g.uniform(0.7, 1.1); s0 = d0 + (d1 - d0) * (g.uniform(-0.05, 0.12) if g.random() < 0.55 else g.uniform(0.2, 0.6)); s1 = s0 + (d1 - d0) * g.uniform(0.35, 0.95); q = v + g.uniform(-0.6, 0.6) * w2 * (1 + j * 0.8) / length; a2, out = where(q, s0); b2, _ = where(q + g.uniform(-0.01, 0.01), s1); O = dirv(out)
                s.blade(np.r_[a2 - O * g.uniform(0.0, 0.5) * t2, -s0], np.r_[b2 + O * g.uniform(-0.2, 0.35) * t2, -s1], out + g.uniform(-20, 20), w2 * 1.2, t2, seed=int(g.integers(1e9)), **small_o)

def core(rows):
    for (d0, c0, r0), (d1, c1, r1) in zip(rows[:-1], rows[1:]):
        P = [(np.array([0, 0, 1.0]), -d0 + 1), (np.array([0, 0, -1.0]), d1 + 1)]
        for a in np.arange(14) / 14 * 6.283:
            O = np.array([np.cos(a), np.sin(a)]); p0, p1 = np.array(c0) + O * r0, np.array(c1) + O * r1; o = np.array([np.cos(a) / r0[0], np.sin(a) / r0[1]]); o /= np.linalg.norm(o); k = ((p0 - p1) @ o) / (d1 - d0); n = np.r_[o, -k]; P.append((n, n @ np.r_[p0, -d0]))
        s.block(P, 1.0, 0.5)
C = C0 * np.array([1, 0.7])
def body(table, blur): X = np.array(table, float); return lambda u, d: coast.at(u * L, float(np.interp(d, X[:, 0], X[:, 1])), blur, C)
def cone(c0, r0, d0, tip, d1, table, bend=1.15):
    X = np.array(table, float); c0, tip, r0 = np.array(c0, float), np.array(tip, float), np.array(r0, float)
    def f(u, d): k = np.clip((d - d0) / (d1 - d0), 0, 1); a = u * 6.283; O = np.array([np.cos(a), np.sin(a)]); return c0 + (tip - c0) * k ** bend + O * r0 * np.interp(k, X[:, 0], X[:, 1]), np.degrees(np.arctan2(O[1] / r0[1], O[0] / r0[0]))
    return f
core([(1.5, (0, 10), (80, 68)), (24, (0, 10), (70, 58)), (54, (0, 6), (52, 40)), (60, (0, 6), (30, 26))])
core([(50, (4, 2), (22, 20)), (110, (7, -4), (11, 10)), (165, (9, -8), (3, 3))]); core([(45, (-46, 2), (15, 15)), (112, (-49, -4), (4, 4))]); core([(40, (48, 8), (14, 14)), (90, (54, 2), (4, 4))])
G = dict(breaks=0.35, chips=1.2, step=0.45, point=0.55, thin=0.6); S = dict(breaks=0.45, chips=0.8, point=0.4)
ring(body([(0, 1.0), (30, 0.93)], 0), L, 1, 25, [11, 22, 36], [0.25, 0.4, 0.35], 17, seed + 1, big_o=G, small_o=S)
ring(body([(12, 0.87), (62, 0.69)], 12), L * 0.86, 14, 57, [12, 24, 40], [0.2, 0.4, 0.4], 20, seed + 2, big_o=G, small_o=S)
ring(body([(40, 0.62), (80, 0.52)], 30), L * 0.6, 46, 78, [10, 18], [0.5, 0.5], 14, seed + 3, seams=0.3, big_o=G, small_o=S)
for c0, r0, d0, tip, d1, sd in (((4, 2), (30, 28), 44, (9, -8), 178, 10), ((-46, 2), (22, 22), 38, (-52, -6), 128, 11), ((48, 8), (20, 21), 34, (57, 1), 104, 12)):
    k = r0[0] / 30; w = cone(c0, r0, d0, tip, d1, [(0, 1.0), (0.42, 0.62), (0.43, 0.62), (1, 0.0)]); per = 6.283 * r0[0]; e = d1 - d0; P = dict(breaks=0.4, chips=1.2, step=0.4, point=0.4, thin=0.5)
    ring(w, per, d0, d0 + e * 0.52, [12 * k, 21 * k, 32 * k], [0.25, 0.4, 0.35], 17 * k, seed + sd, small=(3.5 * k, 8 * k), big_o=P, small_o=S); w2 = cone(c0, r0, d0, tip, d1, [(0, 0.8), (0.3, 0.54), (0.78, 0.24), (1, 0.0)]); ring(w2, per * 0.6, d0 + e * 0.3, d0 + e * 0.8, [9 * k, 16 * k, 23 * k], [0.25, 0.4, 0.35], 13 * k, seed + sd + 20, small=(3 * k, 6 * k), big_o=P, small_o=S)
    w3 = cone(c0, r0, d0, tip, d1, [(0, 0.5), (0.6, 0.26), (1, 0.03)]); ring(w3, per * 0.34, d0 + e * 0.6, d1, [8 * k, 14 * k], [0.4, 0.6], 10 * k, seed + sd + 40, seams=0.4, small=(2.5 * k, 5 * k), big_o=P, small_o=S)
print('blades', s.count, round(time.time() - t0, 1)); s.commit(); print('field', s.D.shape, round(time.time() - t0, 1))
V, T = s.surface(); print('raw', len(T), round(time.time() - t0, 1)); V, T = sculpt.decimate(V, T, 45000); print('dec', len(T), round(time.time() - t0, 1))
np.savez('/home/user/apperaxxing/kingdom/.build/islands/t3.npz', V=V, T=T)
preview.sheet('shots/tmp/islands/t3.jpg', [(V, T, 'rock')], [((40, 330, 330), (0, 225, 0), 42), ((-160, 260, 190), (0, 225, 0), 50), 's_up', 's_down']); print(round(time.time() - t0, 1))
preview.sheet('shots/tmp/islands/t3f.jpg', [(V, T, 'rock')], [((40, 330, 330), (0, 225, 0), 42), ((-160, 260, 190), (0, 225, 0), 50)], flat=True, size=(480, 270))
