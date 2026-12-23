import sys, time; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import numpy as np, kit, sculpt
t = time.time(); kit.reset(); r = kit.rng(4)
s = sculpt.Sculpt((-14, -12, -30), (14, 12, 3), voxel=0.22)
s.slab((0, 0, -2), (20, 16, 5), r=(0, 0, 12), taper=1.05, round=0.4)
for i in range(34):
    f = r.uniform(0, 1); a = r.uniform(0, 6.283); R = 8.2 * (1 - f) ** 0.8; L = r.uniform(7, 13)
    s.shard((np.cos(a) * R, np.sin(a) * R * 0.8, -4 - f * 15), (r.uniform(4, 7) * (1 - f * 0.5), r.uniform(3, 5) * (1 - f * 0.5), L), axis=(np.cos(a) * 0.18 + 0.05, np.sin(a) * 0.18, -1), seed=i, k=0.25, round=0.15)
s.displace(lambda P: 0.32 * sculpt.strata(P, [1.6, 0.7, 2.4, 1.1], seed=2) + 0.1 * sculpt.swell(P, 3.0), 0.45)
print('field', round(time.time() - t, 1), 's', s.D.shape)
p = kit.Part('ROCK_TEST', seed=1)
s.add_to(p, 'rock_cliff', tris=5000, edge=0.22, wear=lambda P, N, cav: np.where((N[:, 2] > 0.55) & (P[:, 2] > -8), 0.8, 0.0))
p.build(); kit.finish(dist=9); kit.export('test/example_rock.glb'); print('total', round(time.time() - t, 1), 's')
