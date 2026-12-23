"""Stones that once belonged to the bridge and now drift around the gap.   python blender/castles/bridge_stones.py -> castles/bridge_stones.glb
Five models at the origin (FLT_Stone_A..E) and one socket SKT_stone_<model>_<nn> per copy; bridge.ts draws them instanced and lets them bob."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_lib import *  # noqa: F403
import bridge as B  # noqa: E402  (its curves; it only builds when run itself)

kit.reset(); g = kit.rng(41)
RUBBLE = (0.95, 0.89, 0.88)
WARMS = [(1.0, 0.98, 0.94), (0.97, 0.95, 0.98), (1.0, 0.97, 0.92), (0.96, 0.95, 0.94), (0.98, 0.95, 0.94)]


def model(name, seed, size, chips, broken=(), rough=0.35, mats=('stone_ivory', 'rock_cliff'), taper=0.0, bevel=0.05):
    p = kit.Part('FLT_Stone_' + name, seed); F = box_faces(size)
    if taper: F = [(np.c_[P[:, 0] * (1 + taper * P[:, 2] / size[2]), P[:, 1:]], l) for P, l in F]
    chunk(p, size, (0, 0, 0), (0, 0, 0), chips, broken, rough, bevel, mats, (0.12, 0.32), F, seg=2, tints=(WARMS['ABCDE'.index(name)], RUBBLE))
    finish_paint(p, lambda V, N, W: np.clip(N[:, 2], 0, 1) ** 2 * (0.42 + 0.3 * kit.noise(V * 1.6, seed))); return p


wedge = model('A', 1, (0.84, 0.94, 0.84), 2, taper=0.16, mats=('stone_trim', 'rock_cliff'))
block = model('B', 2, (1.35, 0.95, 0.62), 2)
torn = model('C', 3, (1.5, 1.15, 0.9), 2, [(1, 0.2, 0.1)])
slab = model('D', 4, (1.15, 0.95, 0.24), 3, [(0.2, 1, 0)], mats=('paving_ivory', 'rock_cliff'), bevel=0.035)
bit = model('E', 5, (0.62, 0.5, 0.42), 3, [(-1, 0.4, 0.3)])
BASIS = np.array([[DIR[0], EAST[0], 0], [DIR[1], EAST[1], 0], [0, 0, 1.0]]); count = [0]


def put(part, letter, s, q, h, r=(0, 0, 0), scale=1.0, frame3=None, amp=0.12):
    count[0] += 1; rot = BASIS @ (np.eye(3) if frame3 is None else frame3) @ kit.rot(*r)
    part.socket(f'SKT_stone_{letter}_{count[0]:02d}', place([(s, q, h)])[0], rot, scale, amp=float(amp), period=float(g.uniform(6.5, 13.5)), phase=float(g.random()), turn=float(g.uniform(1.0, 5.0)))


G0, G1 = GAP; c = B.CENTRE[2]
# wedges that still remember the arch: along the curve between the broken ribs, a little further apart and a little lower towards the middle
for q, at_, drop in ((2.92, (32.35, 33.30, 34.10), 1.0), (0.0, (31.95, 33.0, 33.85), 1.5), (-2.92, (33.05, 34.0, 34.75), 0.8)):
    for s in at_:
        x = s - c; o = B.ARCH; h = np.interp(x, o[:, 0], o[:, 1]); d = np.array([0.1, np.interp(x + 0.1, o[:, 0], o[:, 1]) - h]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); f = max(0, 1 - abs(s - 33.2) / 1.6)
        F3 = np.array([[d[0], 0, n[0]], [0, 1, 0], [d[1], 0, n[1]]]); put(wedge, 'A', s + n[0] * 0.42, q + g.uniform(-0.12, 0.12), h + n[1] * 0.42 - 0.30 * f * drop, g.normal(0, 1, 3) * (3 + 6 * f * drop), g.uniform(0.92, 1.02), F3, 0.05 + 0.05 * f)
# paving and masonry that is sinking away
for s, q, h, k, z in ((32.6, 1.7, -0.75, slab, 1.0), (33.6, -1.4, -0.95, slab, 0.95), (33.25, 0.4, -1.7, slab, 0.8), (33.2, 3.1, -1.35, block, 0.85), (32.9, -3.2, -1.15, block, 0.9), (33.6, 1.9, -4.6, torn, 0.95), (32.7, -1.5, -5.6, block, 0.9), (34.1, -2.6, -6.6, torn, 0.75),
                      (33.1, 3.6, -7.6, block, 0.8), (33.9, 0.6, -8.6, bit, 1.25), (33.0, 2.3, -10.2, torn, 0.62), (34.3, 4.4, -5.4, bit, 1.1), (32.4, -3.9, -8.2, bit, 1.2), (33.7, -0.8, -11.6, bit, 1.0), (32.2, 4.6, -3.2, bit, 0.9), (34.6, 3.2, -12.4, bit, 0.8)):
    put(k, k.name[-1], s, q, h, g.uniform(-1, 1, 3) * (24, 24, 60), z, None, 0.10 + 0.012 * -h)
# the last crumbs under the piers
for i in (1, 2, 3):
    for j in range(4): put(bit, 'E', B.PIER[i] + g.uniform(-1.6, 1.6), g.uniform(-2.6, 2.6), -16.5 - 1.6 * j + g.uniform(-0.6, 0.6), g.uniform(-1, 1, 3) * (40, 40, 180), g.uniform(0.55, 1.05), None, 0.22)
if __name__ == '__main__':
    for p in (wedge, block, torn, slab, bit): print(p.name, p.tris); p.build()
    kit.finish(dist=1.5); kit.export('castles/bridge_stones.glb')
