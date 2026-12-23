"""The Bearer: sculpted hand, old plinth, the fallen finger, and everything the people of the Lees have hung on it.

    python blender/undercity/land_bearer.py [voxel] [hand tris]   ->  undercity/land_bearer.glb
Built in local metres (wrist axis at the origin, palm to -Y) and moved to its place at the end.
"""
import math, sys, time
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit, sculpt
import land_kit as lk, land_sdf as ls, land_hand as lh, parts as pt
from land_kit import bar, lantern, lamp_line, ribbons, socket, U
from parts import light, unit

T0 = time.time(); VOX = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12; TRIS = int(sys.argv[2]) if len(sys.argv) > 2 else 40000
B = U['bearer']; AT = (B['pos'][0], -B['pos'][2], 0.0); M = kit.mat4(AT, (0, 0, B['yaw'])); kit.reset()

def settle(s, P, off=0.0, n=5):
    """Points onto the stone's surface, `off` metres outside. Returns points and normals."""
    P = np.array(P, float)
    for _ in range(n): g = np.stack([s.value(P + d) - s.value(P - d) for d in np.eye(3) * s.h * 1.5], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; P = P - g * (s.value(P) - off)[:, None] * 0.9
    return P, g

def around(s, c, axis, n=28, r0=8.0, off=0.05):
    """Closed ring on the surface, in the plane through c: marches outwards until it leaves the stone. For iron bands."""
    X = np.cross(axis, (0.02, 1, 0.01)); X /= np.linalg.norm(X); Y = np.cross(axis, X); out = []
    for a in np.arange(n) / n * 2 * math.pi: d = X * math.cos(a) + Y * math.sin(a); t = np.arange(0.2, r0, s.h * 0.5); v = s.value(c + t[:, None] * d); k = np.argmax(v > 0) if (v > 0).any() else len(t) - 1; out.append(c + d * (t[k] + off))
    P = np.array(out); return (np.roll(P, 1, 0) + P * 2 + np.roll(P, -1, 0)) / 4 + (P - np.mean(P, 0)) * 0.012

def band(p, P, axis, h=0.5, t=0.14, mat='metal_rust', tint=(0.8, 0.78, 0.8)):
    """Iron band with a clamp and bolts, laid around a finger or the wrist."""
    axis = unit(axis); n = len(P); c = P.mean(0); O = P - c; O -= np.outer(O @ axis, axis); O /= np.linalg.norm(O, axis=1)[:, None]; prof = [(-0.05, -0.5), (t * 0.75, -0.5), (t, -0.38), (t, 0.38), (t * 0.75, 0.5), (-0.05, 0.5)]; V = np.concatenate([P + O * a + axis * (b * h) for a, b in prof]); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; F, UV = [], []; y = [0, 0.1, 0.18, h + 0.1, h + 0.18, h + 0.28]; k = len(prof)
    for j in range(k - 1):
        for i in range(n): q = (i + 1) % n; F.append((j * n + i, j * n + q, (j + 1) * n + q, (j + 1) * n + i)); UV += [(L[i], y[j]), (L[i + 1], y[j]), (L[i + 1], y[j + 1]), (L[i], y[j + 1])]
    p.mesh(V, F, mat, UV, np.repeat([0, 1, 0.3, 0.3, 1, 0], n), tint, p.r.random())
    for i in range(0, n, max(1, n // 9)): pt.box(p, (0.2, 0.16, 0.2), mat='metal_dark', c=0.04, m=np.vstack([np.c_[np.stack([np.cross(O[i], axis), -O[i], axis], 1), P[i] + O[i] * (t + 0.03)], [0, 0, 0, 1]]), centre=True)


# ================================================================== the hand
s, F = lh.hand(VOX); hand = kit.Part('UND_Bearer', seed=4); PAL = np.array([0.35, -1.9, 16.3])
def wear(P, N, cav):
    damp = np.clip(1.25 - np.linalg.norm((P - (0.3, -3.6, 12.5)) / (3.6, 2.6, 7.5), axis=1), 0, 1); return np.clip(cav * 0.7 - 0.12 + 0.35 * np.clip((7 - P[:, 2]) / 7, 0, 1) + 0.45 * damp * (0.5 + 0.5 * kit.noise(P * (0.9, 0.9, 0.22), 4)) + 0.25 * (N[:, 2] > 0.75) * (P[:, 2] < 30), 0, 0.85)
s.add_to(hand, 'bone_plaster', tris=TRIS, edge=0.13, angle=24, ridge=0.8, wear=wear)

# ---- the pool: rays from the middle until they meet stone, water as high as the lip allows
def shore(z, n=36):
    c = np.array([0.35, -1.9, z]); R = []
    for a in np.arange(n) / n * 2 * math.pi: d = np.array([math.cos(a), math.sin(a), 0]); t = np.arange(0.1, 7, 0.05); v = s.value(c + t[:, None] * d); R.append(t[np.argmax(v < 0)] if (v < 0).any() else 99)
    return c, np.array(R)
zs = np.arange(13.4, 17.5, 0.1); z = max([q for q in zs if s.value(np.array([[0.35, -1.9, q]]))[0] > 0.05 and shore(q)[1].max() < 5] or [14.4]); z -= 0.12; c, R = shore(z); n = len(R); A = np.arange(n) / n * 2 * math.pi; print('pool level', round(z, 2), 'size', R.min().round(1), R.max().round(1))
water = kit.Part('UND_BearerPool', seed=6); D = np.stack([np.cos(A), np.sin(A), 0 * A], 1); rings = [c[None] + D * 0.02, c + D * (R * 0.5)[:, None], c + D * (R * 0.85)[:, None], c + D * (R + 0.12)[:, None]]; Fw = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(3) for i in range(n)]
gc = [np.array(pt.lin(h)) * k for h, k in (('#C6FF8A', 0.55), ('#7CF08A', 0.50), ('#35D06A', 0.42), ('#1C8A58', 0.30))]; rnd = kit.rng(3).uniform(0.75, 1.25, (4, n)); rnd[0] = 1
water.mesh(np.vstack(rings), Fw, 'water', [tuple(np.vstack(rings)[i][:2]) for q in Fw for i in q], None, (1, 1, 1), 0.3, 0.0, vtint=np.vstack([np.outer(rnd[i], gc[i]) for i in range(4)]))
def seep(pts, w0=0.34, w1=0.10, bright=0.5):
    """A glowing trickle that clings to the stone."""
    P, g = settle(s, kit.resample(kit.smooth_path(pts, 6), 0.45), 0.025); m = len(P); T = np.gradient(P, axis=0); S = np.cross(T, g); S /= np.linalg.norm(S, axis=1)[:, None]; f = np.linspace(0, 1, m); w = (w0 + (w1 - w0) * f) * (1 + 0.4 * np.sin(np.arange(m) * 1.9)); V = np.vstack([P - S * w[:, None], P + g * 0.05, P + S * w[:, None]]); Fq = [(j * m + i + 1, j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1) for j in (0, 1) for i in range(m - 1)]
    col = np.outer(bright * (1 - 0.75 * f), pt.lin('#5CE07A')); v = np.vstack([col * 0.35, col, col * 0.35]); a, b, cc = V[Fq[0][0]], V[Fq[0][1]], V[Fq[0][2]]
    if np.dot(np.cross(b - a, cc - b), g[0]) < 0: Fq = [q[::-1] for q in Fq]
    uvs = np.stack([np.r_[-w, 0 * w, w] + 20, np.tile(np.arange(m) * 0.45, 3)], 1); water.mesh(V, Fq, 'water', [tuple(uvs[i]) for q in Fq for i in q], None, (1, 1, 1), 0.6, 0.0, vtint=v); socket(water, P[-1] + g[-1] * 0.1, 'palm', kind='drip')
lip = min(range(n), key=lambda i: abs(A[i] - 1.42 * math.pi)); e = c + D[lip] * R[lip]
seep([e + (0, 0.3, 0.1), e + (0.1, -0.6, 0.1), e + (0.3, -1.4, -1.6), (0.9, -4.6, 9.5), (0.7, -3.4, 6.0), (0.9, -3.2, 4.9)], 0.40, 0.14, 1.0); seep([e + (-1.2, 0.5, 0.05), e + (-1.5, -0.6, -0.4), (-1.9, -4.4, 11.0), (-1.6, -3.9, 8.2)], 0.22, 0.07, 0.6); seep([e + (1.5, 0.6, 0.05), (2.4, -4.3, 13.2), (2.7, -4.6, 10.4), (2.5, -3.6, 7.6)], 0.18, 0.07, 0.6)
socket(water, (0.3, -3.2, z + 1.6), 'green', 10, 1.5); socket(water, (0.6, -5.4, z - 2.5), 'green', 6, 0.6); socket(water, (0.3, -2.0, z), 'palm', kind='bubble')

# ================================================================== plinth: three rings of old-kingdom blocks, one side sunk
pl = kit.Part('UND_BearerPlinth', seed=9); g = pl.r
for i, (ro, ri, z0, z1, k, miss) in enumerate([(12.6, 8.6, -0.8, 1.35, 27, (18, 19)), (10.2, 6.6, 1.3, 2.75, 22, (15,)), (8.1, 4.4, 2.7, 4.05, 18, (12,)), (6.2, 3.4, 4.0, 5.0, 14, ())]): lk.ring_course(pl, ro, ri, z0, z1, k, start=i * 5.3 + g.uniform(0, 3), miss=miss, jit=0.06, bevel=0.11, wear=0.25 if i == 0 else 0.12)
for i, (a, d, sz) in enumerate([(252, 13.6, 1.7), (262, 15.2, 1.2), (238, 14.6, 1.0), (244, 12.9, 0.8), (30, 14.4, 1.3), (128, 14.0, 1.5), (118, 16, 0.9), (330, 14.6, 1.1)]): q = math.radians(a); pl.block((sz * 1.4, sz, sz * 0.9), (d * math.cos(q), d * math.sin(q), -0.25), (g.uniform(-14, 14), g.uniform(-14, 14), g.uniform(0, 360)), 'stone_ruin', bevel=0.1, jitter=0.08, wear=0.3, single=True)
pl.sweep([(0, -0.35), (0.42, -0.3), (0.5, 0.0), (0.42, 0.3), (0, 0.35)], np.c_[np.stack([np.cos(np.linspace(0, 2 * math.pi, 33)[:-1]), np.sin(np.linspace(0, 2 * math.pi, 33)[:-1])], 1) * 8.05, np.full(32, 3.55)], 'stone_ruin', bevel=0.06, closed_path=True)
pl.collider('BearerPlinthA', (22.5, 22.5, 2.2), (0, 0, -0.8), (0, 0, 22)); pl.collider('BearerPlinthB', (18, 18, 1.5), (0, 0, 1.3), (0, 0, 40)); pl.collider('BearerPlinthC', (14.2, 14.2, 1.4), (0, 0, 2.7)); pl.collider('BearerWrist', (9.5, 7, 40), (0, 0, 3))

# ================================================================== the lost finger on the plaza
fs = sculpt.Sculpt((3.2, -5.2, 27.5), (11.6, 4.6, 40.8), voxel=VOX * 1.1); f = lh.finger(fs, lh.FINGERS['index'], 13); T, S, N = ls.frames(f['P'], f['f'])
j = f['J'][2]; w = f['w'][j]; a = np.radians(np.linspace(168, 12, 9)); lh.crease(fs, [f['P'][j] + (S[j] * math.cos(x) + N[j] * math.sin(x)) * w * 1.02 for x in a], 0.2, k=0.25); lh.nail(fs, f); lh.break_index(fs, f, keep_top=True)
for i, u in enumerate((0.7, 0.85)): q = f['P'][int(u * len(f['P']))]; ls.gem(fs, q + (1.5, -0.6 + i, 0), (0.5, 0.6, 0.9), planes=9, seed=70 + i, round=0.02, op='cut', k=0.02)
fin = kit.Part('UND_BearerFinger', seed=12); P = f['P']; a0, a1 = P[int(np.argmin(np.abs(P[:, 2] - lh.BREAK)))], P[-1]; ax = unit(a1 - a0); up = unit(N[-1] - ax * (N[-1] @ ax)); L = np.stack([ax, np.cross(up, ax), up], 1); to = unit((8.5, -7.0, -0.35)); G = kit.look_along(to) @ kit.rot(38, 0, 0); Q = np.eye(4); Q[:3, :3] = G @ L.T; Q[:3, 3] = np.array([12.2, -15.4, 1.35]) - Q[:3, :3] @ a0
fs.add_to(fin, 'bone_plaster', tris=5200, edge=0.12, angle=24, ridge=0.7, wear=lambda P, N, cav: np.clip(0.35 * cav + 0.75 * np.clip(-(N @ Q[:3, :3].T)[:, 2] * 0.6 + 0.2, 0, 1), 0, 0.85), m=Q); fin.collider('BearerFinger', (10.5, 3.0, 2.8), (16.4, -18.9, 0), (0, 0, -39))

# ================================================================== what people have added: bands, scaffolds, huts, lamps
add = kit.Part('UND_BearerLife', seed=15); r = add.r; W = lambda z: np.array([0.3, 0.45, z])
for zb, h in ((6.0, 0.62), (7.3, 0.5)): band(add, around(s, W(zb), np.array([0.03, 0.02, 1.0]), 40), np.array([0.03, 0.02, 1.0]), h, 0.17)
for name, fr, hh in (('little', 0.42, 0.5), ('little', 0.50, 0.34), ('ring', 0.30, 0.55), ('middle', 0.62, 0.5), ('thumb', 0.50, 0.6), ('index', 0.44, 0.5)): q = F[name]; T, S, N = ls.frames(q['P'], q['f']); i = int(fr * len(q['P'])); band(add, around(s, q['P'][i], T[i], 26, 3.2), T[i], hh, 0.13, tint=(0.85, 0.75, 0.7) if name != 'middle' else (0.7, 0.75, 0.8))

def platform(c, w, d, yaw, z, legs=(), rail=(1, 1, 1, 1)):
    """Timber deck on struts with a crooked rail. c = centre in x, y."""
    m = kit.mat4((c[0], c[1], z), (r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), yaw)); at = lambda x, y, q=0.0: m[:3, :3] @ np.array([x, y, q]) + m[:3, 3]; k = int(round(w / 0.36))
    for i in range(k): x = (i + 0.5) / k * w - w / 2; e = r.uniform(-0.012, 0.012); bar(add, at(x, -d / 2 - r.uniform(0, 0.2), e), at(x, d / 2 + r.uniform(0, 0.2), e), w / k * 0.93, 0.10, 'wood_plank', c=0.018)
    for y in (-d / 2 + 0.25, d / 2 - 0.25): bar(add, at(-w / 2 - 0.3, y, -0.225), at(w / 2 + 0.3, y, -0.225), 0.24, 0.28)
    for a, b in legs: bar(add, at(*a), b, 0.26, 0.26, up=(0.3, 1, 0))
    C = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    for i in range(4):
        if not rail[i]: continue
        a, b = at(*C[i]), at(*C[(i + 1) % 4]); n = max(1, int(round(np.linalg.norm(b - a) / 1.5))); up = m[:3, 2]
        for q in range(n + 1): o = a + (b - a) * q / n; bar(add, o - up * 0.2, o + up * r.uniform(1.0, 1.15), 0.11, up=(1, 0, 0))
        bar(add, a + up * 1.02, b + up * 1.0, 0.10, 0.12); bar(add, a + up * 0.55, b + up * 0.52, 0.07, 0.09)
    return at, m
def hut(at_m, seed, w, d, floors=1, **k): h = kit.Part(f'hut{seed}', seed=seed); lk.build_house(h, lk.plan_house(seed, w, d, floors, h0=2.3, h=2.2, out=0.2, lit=1.0, green=0, magenta=0, **k)); add.merge(h, at_m)

# a hut on the wrist's west side, one on the stump of the broken finger, a deck between the fingers
at, m = platform((-6.6, -0.6), 4.6, 4.6, 4, 7.6, legs=[((-2, -1.9, -0.2), (-6.4, -2.6, 2.6)), ((-2, 1.9, -0.2), (-6.6, 2.4, 2.6)), ((1.6, -1.9, -0.2), (-5.4, -2.6, 4.0)), ((1.6, 1.9, -0.2), (-5.4, 2.2, 4.0))]); hut(m @ kit.mat4((-0.55, 0.6, 0.06)), 501, 2.9, 2.7, roof='gable', axis='x', rise=1.5, lean=3.0, wall=('wood_plank', '#7A5C44'), roofmat=('shingle_scrap', '#6A5650'))
lantern(add, at(1.9, -2.2, 1.9), size=0.55); bar(add, at(1.9, -2.2, 0), at(1.9, -2.2, 2.0), 0.1, up=(1, 0, 0)); socket(add, at(1.4, -2.6, 1.6), 'amber', 8, 1.3)
I = F['index']; j = int(np.argmin(np.abs(I['P'][:, 2] - (lh.BREAK - 0.3)))); top = I['P'][j]; at, m = platform((top[0] + 0.1, top[1] - 0.1), 3.9, 3.7, -8, top[2] + 0.35, legs=[((-1.4, -1.5, -0.2), top + (-0.8, -1.3, -2.6)), ((1.6, -1.5, -0.2), top + (1.2, -1.2, -2.6)), ((1.6, 1.5, -0.2), top + (1.2, 1.4, -2.6)), ((-1.4, 1.5, -0.2), top + (-0.8, 1.4, -2.6))]); hut(m @ kit.mat4((0.1, 0.35, 0.06)), 502, 2.3, 2.2, roof='gable', axis='y', rise=1.7, lean=4.0, wall=('metal_rust', '#8C5434'), roofmat=('metal_rust', '#5F7A72'))
lantern(add, at(-1.6, -1.7, 1.7), size=0.5); bar(add, at(-1.6, -1.7, 0), at(-1.6, -1.7, 1.8), 0.09, up=(1, 0, 0)); socket(add, at(-0.6, -2.0, 1.4), 'amber', 7, 1.3)
at, m = platform((-3.4, -1.7), 3.4, 2.4, 8, 22.6, legs=[((-1.2, -0.9, -0.2), (-3.9, -2.3, 20.6)), ((1.2, -0.9, -0.2), (-2.6, -2.3, 20.8))], rail=(1, 1, 0, 1)); lantern(add, at(0, -1.1, 1.75), size=0.5); bar(add, at(0, -1.1, 0), at(0, -1.1, 1.8), 0.09, up=(1, 0, 0)); socket(add, at(0, -1.4, 1.2), 'amber', 6, 1.0)
q = [at(x, y, zz) for x, y, zz in ((-1.7, -1.5, 1.95), (1.7, -1.5, 2.05), (1.7, 0.9, 2.7), (-1.7, 0.9, 2.6))]; u = np.linspace(0, 1, 5); V = [q[0] * (1 - x) * (1 - y) + q[1] * x * (1 - y) + q[2] * x * y + q[3] * (1 - x) * y - (0, 0, 0.22 * math.sin(math.pi * x)) for y in (0, 0.5, 1) for x in u]; Fq = [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in (0, 1) for i in range(4)]; add.mesh(V, Fq, 'cloth_patch', [(V[i][0] + 9, V[i][1] + 9) for t in Fq for i in t], None, pt.cloth('#A5667A'), 0.4, 0.0)
for sx in (-1.6, 1.6): bar(add, at(sx, -1.4, 0), at(sx, -1.4, 2.0), 0.09, up=(1, 0, 0))
# ladders: plinth to hut, along the little-finger side to the deck, up the broken finger
pt.ladder(add, (-8.3, -3.9, 1.4), (-7.6, -2.7, 8.4), 0.6, every=0.5, tint=lk.WOOD)
def climb(pts, off=0.35):
    P, g = settle(s, kit.resample(kit.smooth_path(pts, 6), 2.6), off)
    for a, b in zip(P[:-1], P[1:]): pt.ladder(add, a, b + (b - a) * 0.06, 0.55, every=0.55, tint=lk.WOOD)
climb([(-5.4, -2.9, 9.0), (-5.6, -3.2, 13.0), (-5.6, -2.8, 17.0), (-4.6, -2.0, 21.8)]); climb([(5.4, -2.4, 20.4), (6.2, -1.8, 25.0), (6.7, -1.2, 30.6)])
# lamp strings and prayer ribbons
tip = {k: v['P'][-1] for k, v in F.items()}; th, _ = settle(s, [tip['thumb'] + (-0.9, -0.5, -1.0), (-7.6, -1.5, 25.6), (2.1, -1.2, 33.2), (-3.0, -0.6, 32.4), (6.9, -1.4, 27.0), (-5.0, -3.2, 10.5), (10.2, -5.6, 20.5), (2.7, -2.8, 38.0)], 0.05)
lamp_line(add, th[0], th[1], 3.6, 1.7, light_every=3, intensity=0.9, n=18); lamp_line(add, th[6], (13.5, -13.0, 4.8), 2.6, 1.9, light_every=3, intensity=0.9, n=14); lamp_line(add, th[5], (-14.5, -12.5, 5.2), 2.2, 1.9, light_every=3, intensity=0.9, n=14); ribbons(add, th[2], th[3], 0.9, 0.62); ribbons(add, th[2], th[4], 1.6, 0.75); ribbons(add, th[7], (12.5, 9.0, 6.0), 4.0, 1.2)
for x, y, zz in ((13.5, -13.0, 4.9), (-14.5, -12.5, 5.3), (12.5, 9.0, 6.1)): bar(add, (x, y, -0.6), (x + 0.1, y, zz + 0.2), 0.26, up=(1, 0, 0)); bar(add, (x + 0.9, y + 0.5, -0.2), (x + 0.05, y, zz * 0.55), 0.18, up=(1, 0, 0))
# offerings: candles at the foot and around the fallen finger
for i in range(26):
    a = math.radians(r.uniform(215, 325)); d = r.choice([13.2, 11.1, 9.0]) + r.uniform(-0.4, 0.4); zf = {13: -0.02, 11: 1.36, 9: 2.76}[int(d + 0.5) if int(d + 0.5) in (13, 11, 9) else 13]; h = r.uniform(0.25, 0.6); x, y = d * math.cos(a), d * math.sin(a); lk.quadbox(add, lk.corners(0.09, 0.09, zf, zf + h, o=(x, y)), 'stone_trim', (0.75, 0.65, 0.5), 'b'); lk.quadbox(add, lk.corners(0.05, 0.05, zf + h, zf + h + 0.22, 0.01, 0.01, o=(x, y)), 'glow', light('#FFC878', 0.9), 'b')
for a in (238, 270, 302): q = math.radians(a); socket(add, (11.8 * math.cos(q), 11.8 * math.sin(q), 2.4), 'fire', 6, 0.8)

ob = [x for x in (hand, water, pl, fin, add)]
for p in ob: R3, t3 = M[:3, :3], M[:3, 3]; p.deform(lambda v: v @ R3.T + t3); p.build(); print(p.name, p.tris)
kit.finish(dist=10.0, rays=48, ground=-0.05); kit.export('undercity/land_bearer.glb'); print('total', round(time.time() - T0, 1), 's')
