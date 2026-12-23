"""Fine rock of the south side: tree ledge, buttress under the ivy tower, shelf of the waterfall, outcrops in the lawn.
python blender/islands/hero_south.py [voxel] [tris] -> public/assets/islands/hero_south.glb (anchor hero)"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, math, numpy as np
import kit, look, mesh, preview, rock
from hero_shape import *
from rock import Rock, core, peak, dirv
t0 = time.time(); H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3; tris = int(sys.argv[2]) if len(sys.argv) > 2 else 15000; g = kit.rng(8)
s = Rock((-50, -88, -58), (32, -52, 3), H, seed=6, beds=(1.6, 5.5))

# ---- tree ledge: a promontory of its own that leans back into the cliff
core(s, [(-1.5, (3.2, -74.5), (9.0, 8.2)), (8, (3.6, -73), (7.2, 7.4)), (22, (4, -69), (4.6, 5)), (34, (4.5, -65), (2, 2))]); s.block([(np.array(n, float), d) for n, d in (((0, 0, 1), 1.5), ((0, -0.62, -1), 57), ((1, 0, -0.35), 16), ((-1, 0, -0.35), 6), ((0, 1, 0), -62), ((0, -1, 0), 76))])
peak(s, (3.4, -74.2), (10.2, 9.4), -1.8, (4.6, -67.5), 40, 31, k=0.34, seams=0.9)

# ---- buttress: blades of very different height hold the foot of the tower like fingers
for a, w, t, top, dep, r0 in ((-168, 7, 6, -3.0, 27, 9.6), (-143, 9.5, 7, -7.5, 44, 9.8), (-117, 6.5, 5.5, -2.2, 33, 9.9), (-92, 11, 8, -10.5, 52, 9.2), (-66, 6, 5, -5.2, 30, 9.9), (-44, 7.5, 6, -8.5, 40, 9.4), (-127, 4, 3.4, -12, 26, 12.6), (-80, 4.4, 3.6, -14, 32, 12.4), (-104, 3.4, 3, -6.5, 21, 12.2), (-54, 3.6, 3, -13, 27, 12.2)):
    O = dirv(a); p0 = TOWER + O * r0; p1 = TOWER + O * r0 * 0.42 + [0, 3]; s.blade(np.r_[p0, top], np.r_[p1, -dep], a + g.uniform(-9, 9), w, t, breaks=0.6, chips=1.6, point=0.45, thin=0.5, seed=int(g.integers(1e9)))
core(s, [(12, (-33, -61), (8.5, 8.5)), (30, (-33, -59), (6, 6)), (50, (-33, -57), (2, 2))])

# ---- shelf of the gate waterfall, 9 m below the lip, with a few teeth that split the water
for x, w, t, top, out in ((22.6, 9.5, 8, -9.2, -92), (16.9, 5, 5, -7.6, -112), (28.4, 5.4, 5, -8.1, -70), (25.4, 1.9, 1.9, -8.3, -80), (20.1, 1.7, 1.7, -8.5, -100)): s.blade((x, -70.5 if w > 3.2 else -72.6, top), (x + 0.6, -66.5, top - w * 2.6), out, w, t, breaks=0.6, chips=1.6, seed=int(g.integers(1e9)))
s.blade((22.5, -64.4, -0.8), (22.5, -63, -18), -90, 19, 8, ridge=0.1, opening=(9, 6), breaks=1.0, chips=2, step=0.3, flat=0, cut=[10], seed=5)  # covers the foundation of the wall beside the fall
for x, z, q in ((19.0, 66.4, 1.3), (25.2, 66.7, 1.5), (18.6, 64.4, 0.9), (25.4, 64.6, 1.0), (21.2, 66.9, 0.75), (23.3, 65.4, 0.6)): s.boulder((x, -z, -0.25 - 0.1 * q), (1.5 * q, 1.2 * q, 1.0 * q), sides=9)
s.commit(); clip = s.D.copy(); clip_top(s, 0.55); X = np.hypot(s.lo[0] + np.arange(s.D.shape[0]) * H - 22, 0) < 5  # boulders in the stream stay above the bed
s.D[X] = clip[X]

V, T, G = mesh.reduce(s, tris, 0.22, long=5.0, islands=True); print('field', s.D.shape, round(time.time() - t0, 1))

# ---- outcrops: two or three tilted slabs that come out of the ground, with crumbs beside them
kit.reset(); p = kit.Part('ISL_HeroSouth', seed=4); deep = look.tint(120, soil=False)
def t_south(P, N): a = np.hypot(P[:, 0] + 33, P[:, 1] + 62) < 17; t = deep(P, N); soil = (smooth(-3.0, -1.0, P[:, 2]) * (N[:, 2] < 0.75) * ~a * (np.abs(P[:, 0] - 22) > 5.5))[:, None]; wet = (np.exp(-((P[:, 0] - 22.5) / 4.5) ** 2) * smooth(-40, -3, P[:, 2]) * (P[:, 1] > -76))[:, None]; t = t * (1 - soil) + soil * np.array([0.60, 0.50, 0.42]); return t * (1 - 0.34 * wet * [1.0, 0.75, 0.7])
mesh.add(p, V, T, 'rock_cliff', G, t_south, look.moss(-45, -6, 0.5)); p.build()
q = kit.Part('ISL_HeroOutcrops', seed=5)
for i, (x, z, k) in enumerate(OUTCROPS):
    o = Rock((-4.5, -4.5, -2.5), (4.5, 4.5, 4.5), 0.11, seed=40 + i, beds=(0.7, 2.2)); a = g.uniform(0, 360); lean = dirv(a) * 1.1; n = 2 + (i % 2) + (k > 1)
    for j in range(n): w = [3.3, 2.2, 1.6, 1.2][j]; b = np.r_[dirv(a + 90) * (j * 1.7 - 1.4) * (1 if j % 2 else -1) * 0.8 + lean * -0.4 * j, 0]; o.blade(b + np.r_[lean * (1 - 0.2 * j), 2.3 - 0.55 * j], b - np.r_[lean, 2.6], a + 180 + g.uniform(-25, 25), w, w * 0.62, breaks=0.7, chips=2.2, point=1.35, thin=1.3, flat=0.2, cut=[8], round=0.18, k=0.12)
    for _ in range(4): o.boulder(np.r_[dirv(g.uniform(0, 360)) * g.uniform(2.2, 3.4), 0.0], np.array([1.0, 0.8, 0.7]) * g.uniform(0.5, 1.1), round=0.1, k=0.05, sides=9)
    o.commit(); v, t, e = mesh.reduce(o, 420, 0.13, islands=True); v = v * k + [x, -z, float(top_height(np.array([x]), np.array([-z]))[0]) - 0.15]; mesh.add(q, v, t, 'rock_cliff', e, look.tint(120, soil=False), lambda P, N: 0.9 * smooth(0.9, -0.1, P[:, 2] - top_height(P[:, 0], P[:, 1])) + 0.55 * smooth(0.6, 0.95, N[:, 2]))
q.build(); kit.finish(smooth=34, dist=7, strength=1.0)
mesh.chunk(bpy.data.objects['ISL_HeroSouth'], lambda c: np.where(c[:, 0] < -14, 0, np.where(c[:, 0] < 14.5, 1, 2)), ['ISL_Hero_Buttress', 'ISL_Hero_Ledge', 'ISL_Hero_FallShelf']); kit.export('islands/hero_south.glb'); print('total', round(time.time() - t0, 1))
if '--look' in sys.argv: B = np.load(kit.ROOT + '/.build/islands/hero_body.npz'); preview.sheet('shots/tmp/islands/south.jpg', [(V, T, 'rock'), (B['V'], B['T'], 'rock')], [((-15, 300, 125), (-15, 285, 60), 60), ((-80, 300, 120), (-30, 280, 62), 40), ((25, 285, 120), (12, 280, 70), 50), 's_down'])
