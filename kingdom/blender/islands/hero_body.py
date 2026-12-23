"""Hero island, main rock body.   python blender/islands/hero_body.py [voxel] [seed] -> .build/islands/hero_body.npz (field result) and a preview"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import numpy as np
import mesh, preview, rock, sculpt
from hero_shape import *
from rock import Rock, core, peak, ring
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.7; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3; tris = int(sys.argv[3]) if len(sys.argv) > 3 else 42000
s = Rock((-98, -80, -182), (98, 96, 3), H, seed=seed); L = body_coast.length; C = C0 * np.array([1, 0.7])
def body(table, blur): X = np.array(table, float); return lambda u, d: body_coast.at(u * L, float(np.interp(d, X[:, 0], X[:, 1])), blur, C)
core(s, [(-1.0, (0, 10), (80, 68)), (24, (0, 10), (70, 58)), (54, (0, 6), (52, 40)), (60, (0, 6), (30, 26))])
core(s, [(50, (4, 2), (22, 20)), (110, (7, -4), (11, 10)), (165, (9, -8), (3, 3))]); core(s, [(45, (-46, 2), (15, 15)), (112, (-49, -4), (4, 4))]); core(s, [(40, (48, 8), (14, 14)), (90, (54, 2), (4, 4))])
ring(s, body([(-1.8, 1.0), (30, 0.93)], 0), L, -1.8, 25, [11, 22, 36], [0.25, 0.4, 0.35], 17, seed + 1)
ring(s, body([(12, 0.87), (62, 0.69)], 12), L * 0.86, 14, 57, [12, 24, 40], [0.2, 0.4, 0.4], 20, seed + 2)
ring(s, body([(40, 0.62), (80, 0.52)], 30), L * 0.6, 46, 78, [10, 18], [0.5, 0.5], 14, seed + 3, seams=0.3)
for c0, r0, d0, (tip, d1), sd in zip([(4, 2), (-46, 2), (48, 8)], [(30, 28), (22, 22), (20, 21)], (44, 38, 34), TIPS, (10, 11, 12)): peak(s, c0, r0, d0, tip, d1, seed + sd)

core(s, [(62, (-19, -21), (7, 6)), (84, (-17, -17), (5, 5))])  # closes a slit that let the sky through (s_down)
print('blades', s.count, round(time.time() - t0, 1)); s.commit(); clip_top(s); recess(s); print('field', s.D.shape, round(time.time() - t0, 1))
V, T, G = mesh.reduce(s, tris, 0.45, long=8.0); np.savez('/home/user/apperaxxing/kingdom/.build/islands/hero_body.npz', V=V, T=T, G=G); print(round(time.time() - t0, 1))
if '--look' in sys.argv: preview.sheet('shots/tmp/islands/body.jpg', [(V, T, 'rock')], [((40, 330, 330), (0, 225, 0), 42), ((-160, 260, 190), (0, 225, 0), 50), 's_up', 's_down'])
