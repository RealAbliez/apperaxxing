"""Fine rock of the south side: tree ledge, buttress under the ivy tower, shelf of the waterfall, outcrops in the lawn.
python blender/islands/hero_south.py [voxel] [tris] -> public/assets/islands/hero_south.glb (anchor hero)"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, math, numpy as np
import kit, look, mesh, preview, rock, strata
from hero_shape import *
from rock import Rock, core, peak, dirv
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3; tris = int(sys.argv[2]) if len(sys.argv) > 2 else 15000; g = kit.rng(8)
s = Rock((-50, -88, -58), (32, -52, 3), H, seed=6, beds=(1.6, 5.5))

# ---- tree ledge: a promontory of its own, two shelves and a leaning point, tied to the cliff
def oval(c, r, a0=0, a1=360): c = np.array(c, float); return lambda u: (c + dirv(a0 + (a1 - a0) * (u % 1)) * [r[0], r[1]], math.degrees(math.atan2(math.sin(math.radians(a0 + (a1 - a0) * (u % 1))) / r[1], math.cos(math.radians(a0 + (a1 - a0) * (u % 1))) / r[0])))
core(s, [(-1.0, (3.2, -73.5), (7.6, 6.6)), (8, (3.6, -72.5), (6.2, 6.0)), (22, (4, -69), (4.6, 5)), (34, (4.5, -65), (2, 2))])
strata.shelf(s, oval((3.2, -74.4), (9.6, 8.6)), 57, -0.5, -4.8, [6, 9, 13], [0.35, 0.4, 0.25], 31, t=6, dz=0.7, rim=0.7, foot=1.3, layers=(1, 2), step=0.25, jitter=0.4, gap=0.0)
strata.shelf(s, oval((3.4, -73.4), (7.9, 7.4)), 48, -4.4, -10.6, [6, 10, 14], [0.35, 0.4, 0.25], 32, t=6, dz=1.2, rim=0.9, foot=2.2, layers=(1, 2), step=0.3, jitter=0.4, gap=0.0)
strata.spire(s, (3.6, -72.4), (6.4, 6.6), -8, (4.8, -67.5), -39, 33, 5, spurs=5, k=0.55, end=4.4)

# ---- buttress: two broken courses and pointed blades hold the foot of the tower
strata.shelf(s, oval(TOWER, (9.6, 9.6), -214, -22), 32, -2.6, -9.0, [5, 8, 11], [0.35, 0.4, 0.25], 41, t=6, dz=1.8, rim=0.8, foot=1.6, layers=(1, 2), step=0.3, jitter=0.5, gap=0.0)
strata.shelf(s, oval(TOWER, (8.6, 8.6), -216, -18), 30, -8.4, -17.5, [6, 9, 12], [0.35, 0.4, 0.25], 42, t=6, dz=2.4, rim=1.1, foot=2.6, layers=(1, 3), step=0.35, jitter=0.6, gap=0.0)
for a, w, t, top, dep, r0 in ((-160, 7.5, 6, -13.0, 36, 8.2), (-126, 8.5, 7, -14.5, 49, 7.6), (-94, 10, 8, -12.5, 58, 7.0), (-62, 7, 6, -14.2, 41, 8.0), (-38, 6.5, 6, -12.5, 33, 8.4), (-110, 4, 3.6, -15, 31, 10.2), (-78, 4.4, 3.8, -16, 36, 9.8)):
    O = dirv(a); p0 = TOWER + O * r0; p1 = TOWER + O * r0 * 0.42 + [0, 3]; g.choice([-1, 1]); strata.column(s, np.r_[p0, top], np.r_[p1, -dep], a + g.uniform(-9, 9), w, t, int(g.integers(1e9)), tip=(w * 0.32, w * 0.26), k=0.62)
core(s, [(12, (-33, -61), (8.0, 8.0)), (30, (-33, -59), (6, 6)), (50, (-33, -57), (2, 2))])

# ---- shelf of the gate waterfall, 9 m below the lip, with a few teeth that split the water
for x, w, t, top, out in ((22.6, 9.5, 8, -9.2, -92), (16.9, 5, 5, -7.6, -112), (28.4, 5.4, 5, -8.1, -70), (25.4, 1.9, 1.9, -8.3, -80), (20.1, 1.7, 1.7, -8.5, -100)): s.blade((x, -70.5 if w > 3.2 else -72.6, top), (x + 0.6, -66.5, top - w * 2.6), out, w, t, breaks=0.4, chips=1.4, point=0.15, thin=0.2, seed=int(g.integers(1e9)))
s.blade((22.5, -64.4, -0.8), (22.5, -63, -18), -90, 19, 8, ridge=0.1, opening=(9, 6), breaks=1.0, chips=2, step=0.3, flat=0, cut=[10], seed=5)  # covers the foundation of the wall beside the fall
s.commit(); clip = s.D.copy(); clip_top(s, 0.55); X = np.hypot(s.lo[0] + np.arange(s.D.shape[0]) * H - 22, 0) < 5  # the shelf of the fall is not cut
s.D[X] = clip[X]

V, T, G = mesh.reduce(s, tris, 0.22, long=5.0, islands=True); strata.planes; print('field', s.D.shape, round(time.time() - t0, 1))

# ---- outcrops: two or three tilted slabs that come out of the ground, with crumbs beside them
kit.reset(); p = kit.Part('ISL_HeroSouth', seed=4); deep = lambda P, N: 1 - np.clip(-P[:, 2:] / 120, 0, 1) * [0.20, 0.22, 0.08]
def t_south(P, N): a = np.hypot(P[:, 0] + 33, P[:, 1] + 62) < 17; t = deep(P, N); soil = (smooth(-3.0, -1.0, P[:, 2]) * (N[:, 2] < 0.75) * ~a * (np.abs(P[:, 0] - 22) > 5.5))[:, None]; wet = (np.exp(-((P[:, 0] - 22.5) / 4.5) ** 2) * smooth(-40, -3, P[:, 2]) * (P[:, 1] > -76))[:, None]; t = t * (1 - soil) + soil * np.array([0.60, 0.50, 0.42]); return t * (1 - 0.34 * wet * [1.0, 0.75, 0.7])
mesh.add(p, V, T, 'rock_cliff', G, t_south, look.moss(-26, -4, 0.55), facet=strata.tones(V, T, seed=9, lift=0.05, vary=0.21, contrast=1.5)); p.build()
q = kit.Part('ISL_HeroOutcrops', seed=5)
def settle(v, t, e):
    """Every loose piece sinks into the lawn by a quarter of a metre or more; splinters go."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(v), len(v)))); v = v.copy(); keep = np.ones(len(v), bool)
    for k in range(n):
        i = np.nonzero(lab == k)[0]; h = v[i, 2] - top_height(v[i, 0], v[i, 1]); size = np.ptp(v[i], 0).max(); keep[i] = size > 0.4; v[i, 2] -= max(0.0, h.min() + min(0.28, 0.35 * size))
    t = t[keep[t].all(1)]; u, inv = np.unique(t, return_inverse=True); return v[u], inv.reshape(-1, 3), e[u]
for i, (x, z, k) in enumerate(OUTCROPS):
    o = Rock((-4.5, -4.5, -2.5), (4.5, 4.5, 4.5), 0.11, seed=40 + i, beds=(0.7, 2.2)); a = g.uniform(0, 360); lean = dirv(a) * 1.1; n = 2 + (i % 2) + (k > 1)
    for j in range(n): w = [3.3, 2.2, 1.6, 1.2][j]; b = np.r_[dirv(a + 90) * (j * 1.7 - 1.4) * (1 if j % 2 else -1) * 0.8 + lean * -0.4 * j, 0]; o.blade(b + np.r_[lean * (1 - 0.2 * j), 2.3 - 0.55 * j], b - np.r_[lean, 2.6], a + 180 + g.uniform(-25, 25), w, w * 0.62, breaks=0.7, chips=2.2, point=1.35, thin=1.3, flat=0.2, cut=[8], round=0.18, k=0.12)
    for _ in range(4): o.boulder(np.r_[dirv(g.uniform(0, 360)) * g.uniform(2.2, 3.4), 0.0], np.array([1.0, 0.8, 0.7]) * g.uniform(0.5, 1.1), round=0.1, k=0.05, sides=9)
    o.commit(); v, t, e = mesh.reduce(o, 420, 0.13, islands=True); v = v * k + [x, -z, float(top_height(np.array([x]), np.array([-z]))[0]) - 0.15]; v, t, e = settle(v, t, e); mesh.add(q, v, t, 'rock_cliff', e, None, lambda P, N: 0.9 * smooth(0.9, -0.1, P[:, 2] - top_height(P[:, 0], P[:, 1])) + 0.55 * smooth(0.6, 0.95, N[:, 2]), facet=strata.tones(v, t, seed=20 + i, small=0.3))

# ---- the bed of the stream: a stone channel in the lawn, with a broad sill at its end over which the water bends (water.ts lays the water into it)
o = Rock((15.5, -71.5, -3.4), (28.5, -61.5, 1.6), 0.10, seed=91); r = kit.rng(92)
def block(at, size, yaw=0.0, dip=(0, 0), chip=2):
    at = np.array(at, float); h = np.array(size, float) / 2; M = np.asarray(kit.rot(dip[0], dip[1], yaw), float); P = []
    for ax in range(3):
        for sg in (-1, 1): n = np.zeros(3); n[ax] = sg; n = M @ (n + r.normal(0, 0.07, 3)); P.append((n, n @ at + h[ax]))
    for _ in range(chip): c = r.choice([-1, 1], 3) * [1, 1, abs(1)]; c[2] = 1; n = M @ (c / h); n /= np.linalg.norm(n); P.append((n, n @ (at + M @ (c * h)) - r.uniform(0.14, 0.34) * h.min() * 2))
    o.block(P, 0.10, 0.03)
for sg in (-1, 1):   # kerbs left and right, every stone of another length and height, some sunk
    y = -63.0
    while y > -69.0: ln = r.uniform(1.0, 1.9); block((22 + sg * (2.42 + r.uniform(-0.12, 0.20)), y - ln / 2, -0.62 + r.uniform(-0.12, 0.14)), (r.uniform(0.85, 1.25), ln * 0.97, 1.6), sg * r.uniform(-7, 7), (r.uniform(-4, 4), r.uniform(-4, 4) + sg * 5)); y -= ln
block((20.6, -67.6, -1.62), (3.0, 3.2, 1.15), 3, (-2, 0)); block((23.5, -67.4, -1.68), (3.1, 3.0, 1.2), -4, (-3, 2)); block((22.2, -65.0, -1.75), (3.8, 3.6, 1.0), 1)   # sill and floor
block((18.6, -69.0, -1.0), (1.9, 1.7, 1.7), 14, (6, -5)); block((25.6, -69.1, -1.2), (1.7, 1.9, 1.6), -12, (5, 6))   # corner stones that hold the sill
o.commit(); v, t, e = mesh.reduce(o, 1900, 0.09, islands=True); mesh.add(q, v, t, 'rock_cliff', e, None, lambda P, N: 0.75 * smooth(-0.35, 0.15, P[:, 2]) * smooth(2.6, 3.0, np.abs(P[:, 0] - 22)) + 0.4 * smooth(0.6, 0.95, N[:, 2]) * (np.abs(P[:, 0] - 22) > 2), facet=strata.tones(v, t, seed=33, small=0.3, lift=0.10))
q.build(); kit.finish(smooth=34, dist=7, strength=1.0)
mesh.chunk(bpy.data.objects['ISL_HeroSouth'], lambda c: np.where(c[:, 0] < -14, 0, np.where(c[:, 0] < 14.5, 1, 2)), ['ISL_Hero_Buttress', 'ISL_Hero_Ledge', 'ISL_Hero_FallShelf']); kit.export('islands/hero_south.glb'); print('total', round(time.time() - t0, 1))
if '--look' in sys.argv: B = [np.load(kit.ROOT + f'/.build/islands/hero_{k}.npz') for k in ('shelves', 'under')]; preview.sheet('shots/tmp/islands/south.jpg', [(V, T, 'rock', strata.tones(V, T, seed=9))] + [(b['V'], b['T'], 'rock', strata.tones(b['V'], b['T'], seed=7)) for b in B], [((-15, 300, 125), (-15, 285, 60), 60), ((-80, 300, 120), (-30, 280, 62), 40), ((25, 285, 120), (12, 280, 70), 50), 's_down'])
