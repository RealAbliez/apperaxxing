"""Hero island, main rock: three shelves that step inwards, a ring of pointed blades, six hanging masses.
python blender/islands/hero_body.py [shelves|under] [--look] -> .build/islands/hero_{shelves,under}.npz and a preview"""
import os, sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import numpy as np
import mesh, preview, strata
from hero_shape import *
from rock import Rock, core, dirv
from strata import shards, shelf, spire
t0 = time.time(); what = [a for a in sys.argv[1:] if a[0] != '-'] or ['shelves', 'under']; L = body_coast.length; C = C0 * np.array([1, 0.7]); OUT = '/home/user/apperaxxing/kingdom/.build/islands/hero_{}.npz'
def line(off, blur=6):
    """The coast, off metres further in."""
    def f(u): p, o = body_coast.at(u * L, 1.0, blur, C); return p - dirv(o) * off, o
    return f
near_tower = lambda p: np.hypot(p[0] - TOWER[0], p[1] - TOWER[1]) < 11      # the buttress stands there (hero_south.py)
near_fall = lambda p: abs(p[0] - 22.5) < 6.5 and p[1] < -55
near_ledge = lambda p: abs(p[0] - 3.5) < 8 and p[1] < -60

if 'shelves' in what:   # what people see from the side: fine
    s = Rock((-97, -78, -40), (97, 94, 3), 0.42, seed=3)
    core(s, [(-1.0, (0, 10), (81, 68)), (12, (0, 10), (80, 67)), (22, (0, 9), (71, 58)), (27, (0, 9), (65, 53)), (38, (0, 8), (52, 42))]); core(s, [(5, (20, -50), (13, 13)), (28, (20, -47), (12, 10))])   # closes the back of the fall
    shelf(s, line(0.2, 0), L, -0.2, -7.2, [9, 17, 28], [0.30, 0.40, 0.30], 11, t=12, dz=1.3, foot=1.9, rim=0.9, layers=(1, 2), step=0.35, gap=0.0, skip=near_tower)
    shelf(s, line(2.6, 6), L, -6.6, -15.2, [10, 18, 30], [0.30, 0.40, 0.30], 12, t=14, dz=1.8, foot=2.6, rim=1.7, layers=(1, 3), step=0.4, gap=0.0, skip=lambda p: near_tower(p) or near_fall(p))
    shelf(s, line(5.4, 12), L, -14.4, -25.5, [9, 17, 28], [0.30, 0.40, 0.30], 13, t=16, dz=3.0, foot=4.2, rim=2.0, layers=(1, 3), step=0.5, gap=0.0, skip=near_tower)
    s.commit(); clip_top(s); recess(s); V, T, G = mesh.reduce(s, 41000, 0.42, long=9.0); np.savez(OUT.format('shelves'), V=V, T=T, G=G); print('shelves', s.count, round(time.time() - t0, 1))
if 'under' in what:   # large and calm
    s = Rock((-96, -76, -184), (96, 94, -14), 0.58, seed=4)
    core(s, [(16, (0, 9), (70, 57)), (30, (0, 8), (56, 45)), (46, (2, 6), (38, 30)), (60, (4, 2), (20, 16))])
    shards(s, line(9.0, 18), L * 0.92, -20, -60, [10, 22, 34], [0.22, 0.38, 0.40], 21, thick=0.62, gap=0.10, jitter=0.5, lean=6, k=1.3, flakes=0.45, crumbs=0.1)
    shards(s, line(24.0, 30), L * 0.70, -28, -76, [18, 32], [0.4, 0.6], 22, thick=0.7, gap=0.25, jitter=0.5, lean=8, k=1.3, flakes=0.45, crumbs=0.1)
    for c0, r0, z0, tip, z1, sides, lv, sd in (((6, 0), (29, 27), -34, (9, -8), -178, 6, 4, 31), ((-45, 0), (22, 24), -28, (-53, -8), -128, 5, 3, 32), ((49, 8), (20, 22), -26, (58, 0), -104, 5, 3, 37), ((-14, 40), (24, 20), -28, (-20, 46), -92, 5, 3, 34), ((28, -27), (15, 15), -26, (31, -34), -84, 5, 3, 35), ((-17, -28), (14, 14), -26, (-20, -35), -70, 4, 2, 36), ((30, 48), (18, 17), -26, (35, 54), -76, 4, 2, 38), ((18, -54), (12, 10), -24, (17, -60), -74, 5, 3, 39)):
        spire(s, c0, r0, z0, tip, z1, sd, sides, end=5.0 if z1 < -170 else 3.4, k=1.15, flakes=0.5, spurs=3, crumbs=0.25)
    s.commit(); V, T, G = mesh.reduce(s, 37000, 0.42, long=11.0); np.savez(OUT.format('under'), V=V, T=T, G=G); print('under', s.count, round(time.time() - t0, 1))
if '--look' in sys.argv:
    M = []
    for k in ('shelves', 'under'):
        if os.path.exists(OUT.format(k)): B = np.load(OUT.format(k)); M.append((B['V'], B['T'], 'rock', strata.tones(B['V'], B['T'], seed=7)))
    preview.sheet('shots/tmp/islands/body.jpg', M, [((54, 317, 206), (18, 296, 70), 30), ((31, 1.55, 145), (8, 160, 40), 42), ((40, 300, 330), (0, 225, 0), 42), ((-190, 250, 190), (0, 225, 0), 50)], size=(800, 450), ao=4)
