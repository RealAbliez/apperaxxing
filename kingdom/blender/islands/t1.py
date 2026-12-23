import sys, time; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/islands')
import numpy as np, rock, sculpt, preview, kit
from hero_shape import *
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
s = Rock((-100, -92, -184), (100, 96, 4), H, seed=seed); r = s.r; L = coast.length; print('coast', L)
def tier(d0, d1, n0, n1, sizes, weights, t, blur, jitter=0.3, kick=2.0, seed=0, over=0.0, **o):
    """Blades from depth d0 to d1; n0, n1 = size of the outline there."""
    g = kit.rng(seed); W = widths(g, L * n0, sizes, weights); at = np.cumsum(W) - W / 2; at = at / (L * n0) * L + g.uniform(0, L)
    for u, w in zip(at, W):
        big = w / np.mean(W); dl = (d1 - d0) * g.uniform(1 - jitter, 1 + jitter) * (0.72 + 0.28 * min(big, 1.6)); dd = d0 + dl; f1 = n1 + (n0 - n1) * (1 - min(dl / (d1 - d0), 1.15))
        a2, out = coast.at(u, n0, blur, centre(d0)); b2, _ = coast.at(u + g.uniform(-5, 5), f1, blur, centre(min(dd, 170))); th = t * (0.75 + 0.4 * big); O = np.array([np.cos(np.radians(out)), np.sin(np.radians(out))])
        a = np.r_[a2 - O * (th / 2 - (big - 1) * 1.5 - g.uniform(-1, 1)), -d0]; b = np.r_[b2 - O * (th * 0.25 - kick), -dd]; s.blade(a, b, out + g.uniform(-14, 14), w * 1.22, th, seed=int(g.integers(1e9)), **o)
# core, so there is never a hole
for d0, d1 in ((1, 30), (20, 62), (50, 95), (85, 135), (120, 160)):
    A = np.linspace(0, L, 17)[:-1]; P = [(np.array([0, 0, 1.0]), -d0), (np.array([0, 0, -1.0]), d1)]
    for u in A:
        p0, o = coast.at(u, prof(d0 + 1) * 0.80, 40, centre(d0)); p1, _ = coast.at(u, prof(d1) * 0.80, 40, centre(d1)); O = np.array([np.cos(np.radians(o)), np.sin(np.radians(o))]); k = ((p0 - p1) @ O) / (d1 - d0); n = np.r_[O, -k]; P.append((n, n @ np.r_[p0, -d0]))
    s.block(P, 1.0, 0.5)
tier(1.0, 24, 1.0, 0.93, [5, 10, 17, 27], [0.25, 0.35, 0.28, 0.12], 11, 0, seed=seed + 1)
tier(12, 56, 0.90, 0.72, [6, 12, 20, 30], [0.2, 0.35, 0.3, 0.15], 14, 12, seed=seed + 2)
tier(40, 90, 0.68, 0.45, [6, 12, 20], [0.25, 0.4, 0.35], 13, 24, seed=seed + 3)
tier(72, 132, 0.44, 0.20, [5, 10, 18], [0.3, 0.4, 0.3], 12, 36, seed=seed + 4)
tier(110, 172, 0.22, 0.03, [5, 9, 14], [0.3, 0.4, 0.3], 10, 48, seed=seed + 5)
for (tx, ty), dep in TIPS[1:]:
    c0 = np.array([tx * 1.12, ty + 4]); 
    for i in range(11):
        th = i / 11 * 360 + r.uniform(-10, 10); O = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); R = r.uniform(11, 17); w = r.uniform(8, 17); dd = dep * r.uniform(0.72, 1.0)
        s.blade(np.r_[c0 + O * R, -28], np.r_[np.array([tx, ty]) + O * 2.0, -dd], th, w, 12, point=0.2, thin=0.4)
print('blades', s.count, round(time.time() - t0, 1)); s.commit(); print('field', s.D.shape, round(time.time() - t0, 1))
V, T = s.surface(); print('raw', len(T), round(time.time() - t0, 1)); V, T = sculpt.decimate(V, T, 45000); print('dec', len(T), round(time.time() - t0, 1))
np.savez('/home/user/apperaxxing/kingdom/.build/islands/t1.npz', V=V, T=T)
preview.sheet('shots/tmp/islands/t1.jpg', [(V, T, 'rock')], ['hero', 's_down', 's_up', ((-160, 260, 190), (0, 235, 0), 50)]); print(round(time.time() - t0, 1))
