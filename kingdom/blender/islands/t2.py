import sys, time; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/islands')
import numpy as np, rock, sculpt, preview, kit
from hero_shape import *
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
s = Rock((-100, -92, -184), (100, 96, 4), H, seed=seed); r = s.r; L = coast.length
dirv = lambda deg: np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
def tier(d0, d1, n0, n1, sizes, weights, t, blur, jitter=0.3, kick=2.0, seed=0, **o):
    g = kit.rng(seed); W = widths(g, L * n0, sizes, weights); at = np.cumsum(W) - W / 2; at = at / (L * n0) * L + g.uniform(0, L); C = C0 * np.array([1, 0.7])
    for u, w in zip(at, W):
        big = w / np.mean(W); dl = (d1 - d0) * g.uniform(1 - jitter, 1 + jitter) * (0.6 + 0.4 * min(big, 1.7)); dd = d0 + dl; f1 = n0 + (n1 - n0) * min(dl / (d1 - d0), 1.2)
        a2, out = coast.at(u, n0, blur, C); b2, _ = coast.at(u + g.uniform(-6, 6), f1, blur, C); th = t * (0.7 + 0.45 * big); O = dirv(out)
        a = np.r_[a2 - O * (th / 2 - (big - 1) * 1.5 - g.uniform(-1, 1)), -d0]; b = np.r_[b2 - O * (th * 0.25 - kick), -dd]; s.blade(a, b, out + g.uniform(-16, 16), w * 1.22, th, seed=int(g.integers(1e9)), **o)
def peak(c0, r0, d0, tip, d1, rings, seed=0, **o):
    """An inverted mountain: rings of long blades that lean towards one tip."""
    g = kit.rng(seed); c0, tip = np.array(c0, float), np.array(tip, float); rx, ry = r0
    c = lambda f: c0 + (tip - c0) * f ** 1.15
    for f0, f1, n0, n1, sizes, weights, t in rings:
        per = 6.283 * np.hypot(rx, ry) / 1.414 * n0; W = widths(g, per, sizes, weights); at = (np.cumsum(W) - W / 2) / per * 6.283 + g.uniform(0, 6.283)
        for a, w in zip(at, W):
            big = w / np.mean(W); f2 = f0 + (f1 - f0) * g.uniform(0.7, 1.12) * (0.65 + 0.35 * min(big, 1.6)); O = np.array([np.cos(a), np.sin(a)]); th = t * (0.75 + 0.4 * big); out = np.degrees(np.arctan2(O[1] / ry, O[0] / rx))
            p0 = c(f0) + O * [rx, ry] * n0 - dirv(out) * th * 0.5; n2 = n0 + (n1 - n0) * min((f2 - f0) / (f1 - f0), 1.1); p1 = c(min(f2, 1)) + O * [rx, ry] * n2 - dirv(out) * th * 0.2
            s.blade(np.r_[p0, -(d0 + (d1 - d0) * f0)], np.r_[p1, -(d0 + (d1 - d0) * f2)], out + g.uniform(-15, 15), w * 1.25, th, seed=int(g.integers(1e9)), **o)
def core(rows):
    for (d0, c0, r0), (d1, c1, r1) in zip(rows[:-1], rows[1:]):
        P = [(np.array([0, 0, 1.0]), -d0 + 1), (np.array([0, 0, -1.0]), d1 + 1)]
        for a in np.arange(14) / 14 * 6.283:
            O = np.array([np.cos(a), np.sin(a)]); p0, p1 = np.array(c0) + O * r0, np.array(c1) + O * r1; o = np.array([np.cos(a) / r0[0], np.sin(a) / r0[1]]); o /= np.linalg.norm(o); k = ((p0 - p1) @ o) / (d1 - d0); n = np.r_[o, -k]; P.append((n, n @ np.r_[p0, -d0]))
        s.block(P, 1.0, 0.5)
core([(1.5, (0, 10), (80, 68)), (24, (0, 10), (70, 58)), (56, (0, 6), (50, 40)), (64, (0, 6), (30, 26))])
core([(50, (4, 2), (24, 22)), (110, (7, -4), (12, 11)), (165, (9, -8), (3, 3))]); core([(45, (-44, 2), (17, 17)), (112, (-45, -4), (4, 4))]); core([(40, (46, 8), (15, 16)), (90, (50, 4), (4, 4))])
tier(1.0, 24, 1.0, 0.94, [6, 13, 22, 32], [0.22, 0.34, 0.28, 0.16], 11, 0, seed=seed + 1, breaks=0.4)
tier(14, 58, 0.88, 0.70, [7, 15, 25, 36], [0.18, 0.32, 0.3, 0.2], 15, 12, seed=seed + 2, breaks=0.45)
tier(44, 80, 0.60, 0.50, [6, 12, 20], [0.3, 0.4, 0.3], 13, 30, seed=seed + 3, breaks=0.4)
peak((4, 2), (31, 29), 44, (9, -8), 178, [(0.0, 0.48, 1.0, 0.62, [9, 17, 28], [0.25, 0.4, 0.35], 14), (0.26, 0.78, 0.66, 0.26, [7, 13, 21], [0.25, 0.4, 0.35], 12), (0.55, 1.0, 0.36, 0.04, [6, 10, 15], [0.3, 0.4, 0.3], 9)], seed=seed + 10, breaks=0.4, point=0.35)
peak((-44, 2), (23, 23), 38, (-47, -5), 128, [(0.0, 0.6, 1.0, 0.55, [8, 15, 24], [0.25, 0.4, 0.35], 12), (0.4, 1.0, 0.55, 0.05, [6, 11, 16], [0.3, 0.4, 0.3], 9)], seed=seed + 11, breaks=0.4, point=0.35)
peak((46, 8), (21, 22), 34, (52, 3), 104, [(0.0, 0.6, 1.0, 0.55, [8, 14, 22], [0.25, 0.4, 0.35], 12), (0.4, 1.0, 0.55, 0.05, [6, 10, 15], [0.3, 0.4, 0.3], 9)], seed=seed + 12, breaks=0.4, point=0.35)
print('blades', s.count, round(time.time() - t0, 1)); s.commit(); print('field', s.D.shape, round(time.time() - t0, 1))
V, T = s.surface(); print('raw', len(T), round(time.time() - t0, 1)); V, T = sculpt.decimate(V, T, 45000); print('dec', len(T), round(time.time() - t0, 1))
np.savez('/home/user/apperaxxing/kingdom/.build/islands/t2.npz', V=V, T=T)
preview.sheet('shots/tmp/islands/t2.jpg', [(V, T, 'rock')], [((40, 330, 330), (0, 225, 0), 42), ((-160, 260, 190), (0, 225, 0), 50), 's_up', 's_down']); print(round(time.time() - t0, 1))
