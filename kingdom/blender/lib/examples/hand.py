import sys, time; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import numpy as np, kit, sculpt
t = time.time(); kit.reset(); s = sculpt.Sculpt((-12, -8, -1), (15, 8, 44), voxel=0.2)
# right hand, palm towards -Y (the street); +X is the thumb side
s.limb([(0.6, 0.6, -2), (0.3, 0.4, 5), (0, 0.2, 11)], [4.0, 3.6, 4.4], squash=((0, 1, 0), 0.74), k=0)
s.slab((0.1, 0.3, 16.5), (13.0, 5.0, 13.5), r=(0, 0, 0), taper=(0.98, 0.86), round=2.0, k=2.5)
s.ellipsoid((4.1, -1.3, 13.2), (3.0, 2.3, 5.6), r=(0, 26, 0), k=1.6); s.ellipsoid((-4.2, -1.1, 13.2), (2.4, 2.0, 5.8), r=(0, -6, 0), k=1.6)
s.ellipsoid((0.4, -3.6, 17.2), (3.3, 2.0, 4.6), op='cut', k=1.6)
F = [([(-5.0, 0.3, 21), (-6.4, 0.3, 26.5), (-7.4, -0.8, 31.6), (-7.2, -3.2, 35.6)], [1.75, 1.6, 1.4, 1.05]),
     ([(-1.7, 0.5, 22.5), (-2.4, 1.2, 30.2), (-2.8, 0.2, 36.8), (-2.4, -2.8, 41.2)], [1.95, 1.8, 1.55, 1.15]),
     ([(1.7, 0.5, 22.5), (2.1, 1.5, 30.8), (2.6, 0.7, 37.6), (2.9, -1.9, 41.8)], [2.0, 1.85, 1.6, 1.2]),
     ([(5.0, 0.3, 21.5), (6.4, 0.9, 27.8), (7.2, 0.8, 31.5)], [1.9, 1.75, 1.65]),
     ([(3.8, -1.6, 11.5), (7.4, -3.2, 16.6), (9.9, -4.2, 21.8), (10.8, -3.9, 26.0)], [2.6, 2.2, 1.85, 1.3])]
for pts, rad in F: s.limb(pts, rad, squash=((0, 1, 0), 0.9), k=0.9)
s.plane((0.45, -0.1, 1), 0, at=(7.1, 0.8, 31.2)) if False else s.slab((7.6, 0.8, 34), (6, 6, 5.4), r=(8, 24, 0), op='cut')   # the broken finger
for (pts, rad) in F:                                                         # creases on the palm side at the joints
    P = np.array(pts, float)
    for i in range(1, len(P) - 1): q = P[i]; w = rad[i]; s.tube([q + (-w, -w * 0.72, 0.1), q + (0, -w * 1.02, -0.12), q + (w, -w * 0.72, 0.1)], 0.22, op='cut', k=0.35)
s.tube([(5.8, -2.6, 19.6), (2.6, -3.0, 17.8), (0.6, -2.8, 13.6), (0.8, -2.6, 9.6)], 0.26, op='cut', k=0.5); s.tube([(6.0, -2.0, 20.6), (1.6, -2.7, 19.6), (-3.6, -2.4, 20.6)], 0.24, op='cut', k=0.5)
for i, (pts, rad) in enumerate(F):                                            # flat, chiselled planes
    if i == 3: continue
    a, b = np.array(pts[-2], float), np.array(pts[-1], float); d = b - a; d /= np.linalg.norm(d); n = np.cross(d, (1, 0, 0)); n *= -np.sign(n[1]) * -1; s.slab(b + d * 0.1 + n * rad[-1] * 1.35, (1.5, 1.6, 2.4), r=(np.degrees(np.arctan2(-d[1], d[2])), 0, 0), op='cut', k=0.05)
s.displace(lambda P: 0.09 * sculpt.swell(P, 2.4, 3), 0.1)
print('field', round(time.time() - t, 1), 's', s.D.shape)
p = kit.Part('HAND_TEST', seed=1); s.add_to(p, 'bone_plaster', tris=14000, edge=0.14, angle=26, ridge=0.9, wear=lambda P, N, cav: np.clip(cav * 0.8 - 0.1, 0, 0.6))
p.build(); kit.finish(dist=10); kit.export('test/example_hand.glb'); print('total', round(time.time() - t, 1), 's')
