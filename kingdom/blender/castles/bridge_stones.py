"""Stones that once belonged to the bridge and now drift around the gap.   python blender/castles/bridge_stones.py -> castles/bridge_stones.glb
Six broken pieces at the origin (FLT_Stone_A..F): each still shows one clean, painted face and is torn on the others. One socket
SKT_stone_<model>_<nn> per copy; bridge.ts draws them instanced and lets them bob. Few of them, and close to the break: the void stays open."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from broken import *  # noqa: F403
import bridge as B  # noqa: E402  (its curves; it only builds when run itself)

kit.reset(); g = kit.rng(41); ROCK = (1.0, 0.97, 0.97)
TINT = dict(A=(1.0, 0.98, 0.94), B=(1.0, 0.95, 0.90), C=(1.0, 0.97, 0.92), D=(0.98, 0.96, 0.96), E=(0.96, 0.94, 1.0), F=(1.0, 0.98, 0.95))
box = lambda x, y, z, m=0.16: Broken((-x / 2 - m, -y / 2 - m, -z / 2 - m), (x / 2 + m, y / 2 + m, z / 2 + m), 0.022)


def done(S, name, mats=('stone_ivory', 'rock_cliff'), tris=250, moss=0.0):
    p = kit.Part('FLT_Stone_' + name, 60 + ord(name)); up = lambda V, N: np.clip(N[:, 2] * 1.6 - 0.6, 0, 1) * np.clip(moss + 0.6 * kit.noise(V * 2.1, ord(name)), 0, 0.75) * (moss > 0)
    return S.carve(p, mats, tris, 0.055, tints=(TINT[name], ROCK), wear=up, angle=26)


def wedge():                                                                      # A: a rib stone of the arch, clean below and in front, torn behind
    S = box(0.84, 0.94, 0.86); S.slab((0, 0, 0), (0.78, 0.94, 0.84), taper=(1.18, 1.0), round=0.05); S.tear((0.15, 1, 0.25), 0.26, 0.12, 3); return S.tear((-0.7, 0.2, 0.8), 0.40, 0.07, 4, 0.3)

def block():                                                                      # B: half a wall block, broken across; old moss on its bed
    S = box(1.16, 0.80, 0.62); S.slab((0, 0, 0), (1.16, 0.80, 0.60), round=0.05); S.tear((1, 0.35, 0.10), 0.26, 0.14, 11, 0.5); S.tear((-0.5, -1, -0.7), 0.40, 0.09, 12, 0.36); return S.tear((-0.2, 0.7, -1), 0.36, 0.08, 13, 0.4)

def corbel():                                                                     # C: the end of a coping with its roll, snapped in the middle
    S = coping(1.25, 0.38, 0.30, 21, chips=0, ends=(0, 1), roll=0.06); return S.tear((-0.1, 0.45, -1), -0.03, 0.05, 22, 0.35)

def slab():                                                                       # D: a flagstone with one corner gone and a crack
    S = box(1.10, 0.92, 0.24); S.slab((0, 0, 0), (1.10, 0.92, 0.23), round=0.04); S.tear((1, 0.75, 0.15), 0.36, 0.10, 31, 0.4); S.tear((-1, 0.2, -0.3), 0.46, 0.05, 32, 0.3); S.tear((0, -0.2, -1), 0.09, 0.05, 33, 0.35); return S

def shard():                                                                      # E: the small stuff: one flat face, the rest torn to a point
    S = box(0.72, 0.52, 0.50); S.slab((0, 0, 0), (0.70, 0.50, 0.48), round=0.04); S.tear((1, 0.3, -0.45), 0.10, 0.08, 41, 0.3); S.tear((-0.8, 0.5, -0.8), 0.22, 0.07, 42, 0.3); return S.tear((0.1, 1, -0.35), 0.14, 0.05, 43, 0.3)

def pierced():                                                                    # F: a parapet stone that broke through its quatrefoil: a bitten crescent
    S = box(1.12, 0.60, 0.92); S.slab((0, 0, 0), (1.10, 0.58, 0.90), round=0.045)
    for x, z in ((0.40, 0.14), (0.40, -0.14), (0.26, 0.0), (0.56, 0.0)): S.tube([(x, -1, z), (x, 1, z)], 0.20, op='cut', k=0.012)
    S.tear((1, 0.1, 0.35), 0.38, 0.07, 51, 0.35); S.tear((0.5, -0.1, -1), 0.40, 0.10, 52, 0.42); return S.tear((-1, 0.4, 0.6), 0.52, 0.07, 53, 0.3)


A = done(wedge(), 'A', ('stone_trim', 'rock_cliff'), 260); B_ = done(block(), 'B', moss=0.42); C = done(corbel(), 'C', ('stone_trim', 'rock_cliff'), 340); D = done(slab(), 'D', ('paving_ivory', 'rock_cliff'), 230, 0.35); E = done(shard(), 'E', tris=170); F_ = done(pierced(), 'F', tris=380)
MODELS = dict(A=A, B=B_, C=C, D=D, E=E, F=F_); BASIS = np.array([[DIR[0], EAST[0], 0], [DIR[1], EAST[1], 0], [0, 0, 1.0]]); count = [0]


def put(letter, s, q, h, r=(0, 0, 0), scale=1.0, frame3=None, amp=0.12):
    count[0] += 1; rot = BASIS @ (np.eye(3) if frame3 is None else frame3) @ kit.rot(*r)
    MODELS[letter].socket(f'SKT_stone_{letter}_{count[0]:02d}', place([(s, q, h)])[0], rot, scale, amp=float(amp), period=float(g.uniform(6.5, 13.5)), phase=float(g.random()), turn=float(g.uniform(1.0, 5.0)))


G0, G1 = GAP; c = B.CENTRE[2]
# wedges that still remember the arch: along the curve between the broken ribs, a little further apart and a little lower towards the middle
for q, at_, drop in ((2.92, (32.40, 33.40, 34.25), 1.0), (0.0, (32.05, 33.15), 1.3), (-2.92, (33.10, 34.15), 0.8)):
    for s in at_:
        x = s - c; o = B.ARCH; h = np.interp(x, o[:, 0], o[:, 1]); d = np.array([0.1, np.interp(x + 0.1, o[:, 0], o[:, 1]) - h]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); f = max(0, 1 - abs(s - 33.2) / 1.6)
        F3 = np.array([[d[0], 0, n[0]], [0, 1, 0], [d[1], 0, n[1]]]); put('A', s + n[0] * 0.42, q + g.uniform(-0.12, 0.12), h + n[1] * 0.42 - 0.30 * f * drop, g.normal(0, 1, 3) * (3 + 6 * f * drop) + [0, 0, 180 * (q > 0)], g.uniform(0.92, 1.02), F3, 0.05 + 0.05 * f)
# paving and masonry that is sinking away: big pieces near the break, smaller and further apart below, all still under the bridge
for k, s, q, h, r, z in (('D', 32.55, 1.75, -0.70, (14, -10, 20), 1.0), ('D', 33.75, -1.35, -0.95, (-16, 12, 130), 0.92), ('F', 32.75, 3.15, -1.55, (10, 16, 8), 0.95), ('B', 33.95, -2.95, -1.75, (-14, 20, 170), 0.92), ('C', 33.3, 0.5, -2.1, (18, 24, 70), 0.85),
                         ('B', 32.5, 1.3, -4.9, (24, -18, 40), 0.80), ('F', 34.0, -1.9, -5.7, (-28, 22, 200), 0.72), ('C', 33.0, -0.4, -7.9, (30, 40, 110), 0.66), ('E', 32.2, 2.6, -3.4, (20, 30, 60), 0.95), ('E', 34.4, 1.2, -7.0, (-30, 12, 220), 0.85)):
    put(k, s, q, h, np.array(r) + g.uniform(-6, 6, 3), z, None, 0.09 + 0.012 * -h)
# the last crumbs under the piers
for i in (1, 2, 3):
    for j in range(2): put('E', B.PIER[i] + g.uniform(-0.8, 0.8), g.uniform(-0.9, 0.9), B.TIP - 0.5 - 1.3 * j + g.uniform(-0.15, 0.15), g.uniform(-1, 1, 3) * (40, 40, 180), 1.0 - 0.32 * j, None, 0.18)
if __name__ == '__main__':
    for p in MODELS.values(): print(p.name, p.tris); p.build()
    kit.finish(dist=1.2, strength=0.45); kit.save('blender/castles/bridge_stones.blend'); kit.export('castles/bridge_stones.glb')
    show = kit.reset() or [kit.Part('DEV', 1)]
    for i, p in enumerate(MODELS.values()): show[0].merge(p, kit.mat4((i % 3 * 1.7, -(i // 3) * 1.7, 0.5), (0, 0, 25 * i)), vary=False)
    show[0].sockets = []; show[0].build(); kit.finish(dist=1.2, strength=0.45); kit.export('castles/dev/stones.glb')
