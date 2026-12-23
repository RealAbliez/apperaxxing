"""The smaller islands, all from the hero's rock generator. Each one is broken in its own way.
python blender/islands/small.py <id> [--look] -> public/assets/islands/<id>.glb, relative to the island's position in layout.json.
They are grown at the hero's scale and then shrunk, so every island shows the same confident planes."""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, math, numpy as np
import grass, kit, look, mesh, preview, strata, turf
from kit import noise
from mesh import smooth
from rock import GIANT, Outline, Rock, core, dirv, peak, ring
I = {i['id']: i for i in preview.LAYOUT['islands']}; BR = preview.LAYOUT['bridges']

# grow = size factor while sculpting, tips = [(x, z, depth), ...] in real metres (three.js), tris = rock budget. k = coast radius multiplier per angle (lobes)
SPEC = {
    'halfway':  dict(grow=3.0, tris=11200, tips=[(1.5, 1.5, 34), (-5, -2.0, 25)], extra=[(6.5, 1.5, 3.6, 20), (2.0, 6.8, 3.6, 17), (-6.5, 5.0, 3.0, 14), (-1, -7, 3.4, 16)], lobes=[(2, .05, .5), (3, .07, 2.1), (5, .045, 1.0)], vox=0.42, slab=0.40, turf=0.45, roll=0.5),
    'abbey':    dict(grow=1.4, tris=20000, tips=[(-14, 4, 88), (19, -5, 70)], lobes=[(2, .08, 1.2), (3, .07, .3), (5, .05, 2.0)], waist=0.4),                       # a double tooth
    'sundered': dict(grow=1.5, tris=17000, tips=[(-17, 2, 78), (18, -3, 58)], lobes=[(2, .06, .2), (3, .09, 1.7), (4, .05, .6)], waist=0.42, split=True),            # broken in two, held by one bridge of rock
    'wick':     dict(grow=2.0, tris=17000, tips=[(13, 6, 84)], extra=[(-12, 5, 8.5, 44), (3, 13, 7.0, 31), (6, -8, 6.0, 34)], lobes=[(2, .13, 2.4), (3, .12, .9), (5, .06, .2)], bend=1.5),                                                     # one leaning blade
    'orrery':   dict(grow=1.6, tris=17000, tips=[(-15, 3, 50), (17, -2, 76)], lobes=[(2, .06, 1.9), (3, .06, .4), (5, .04, 1.3)], waist=0.3, hole=True),              # a table with a window through it
    'twins':    dict(grow=1.5, tris=17000, tips=[(-19, 0, 80), (20, 2, 64)], lobes=[(2, .20, 0.05), (3, .05, 1.0)], waist=0.55),                                  # two islands that grew together
    'farA':     dict(grow=1.0, tris=17000, tips=[(4, 4, 130), (-34, -6, 92), (33, 2, 76)], lobes=[(3, .12, .5), (2, .06, 2.2), (5, .05, .9)], vox=0.8, slab=1.15, waist=0.5),    # a cluster of three
    'farB':     dict(grow=1.3, tris=12000, tips=[(-9, 3, 96), (18, 0, 44)], lobes=[(2, .12, .1), (3, .07, 1.4)], vox=0.8, slab=1.0, waist=0.35),                              # thin table on one long needle
}

def lands(i):
    """Bridge ends on this island: position relative to it (Blender x, y, z) and direction."""
    for b in BR:
        for e, o in (('from', 'to'), ('to', 'from')):
            p = np.array(b[e], float) - I[i]['pos']
            if np.hypot(p[0] / I[i]['radius'][0], p[2] / I[i]['radius'][1]) < 1.35 and abs(p[1]) < 12 and (i != 'hero'): yield np.array([p[0], -p[2], p[1]]), b['width']

def roots(p, coast, height, n, k, seed):
    """A few roots that hang from under the grass, in twos and threes, each group with one long one."""
    g = kit.rng(seed + 5); s = g.uniform(0, coast.n)
    while n > 0:
        for j in range(min(n, int(g.integers(1, 4)))):
            q, o = coast.at(s + g.uniform(-2.2, 2.2), 1.0); L = k * (g.uniform(7, 15) if j == 0 else g.uniform(2.5, 6)); t = np.linspace(0, 1, 7)[:, None]; a = g.uniform(0, 6.283); d = np.r_[dirv(o), 0]; e = np.r_[dirv(o + 90), 0]; z = float(height(q[:1], q[1:2])[0]) - 0.5
            P = np.r_[q, z] - d * 1.4 + d * 1.9 * k * np.sin(np.minimum(t * 2.4, 1.57)) - [0, 0, 1] * t ** 1.25 * L + (e * np.sin(t * 5 + a) + d * np.cos(t * 4 + a)) * t * 0.09 * L; p.tube(P, k * (0.10 + 0.024 * L / k) * (1 - t[:, 0]) ** 0.75 + 0.03, 'bark', seg=5, caps=False, vtint=np.repeat(np.array([[0.86, 0.76, 0.70]]) * g.uniform(0.75, 1.0), 35, 0)); n -= 1
        s += coast.n * g.uniform(0.08, 0.22)
    p.build()

def build(i):
    t0 = time.time(); d, q = I[i], SPEC[i]; S = q['grow']; rx, rz = d['radius']; seed = d['seed']; LD = list(lands(i)); g = kit.rng(seed)
    pts = []
    for a in np.arange(26) / 26 * 6.2832:
        r = 1 + sum(w * math.cos(k * (a - o)) for k, w, o in q['lobes']) + g.uniform(-0.035, 0.035); p = np.array([math.cos(a) * rx * r, math.sin(a) * rz * r])  # three.js x, z
        for L, w in LD:  # the coast reaches under every bridge end
            u = np.array([L[0], -L[1]]); dist = np.linalg.norm(u) + 0.5; ca = (p @ u) / np.linalg.norm(p) / np.linalg.norm(u)
            if ca > 0.8: f = smooth(0.8, 0.985, ca); p = p * (1 - f) + f * p / np.linalg.norm(p) * dist
        pts.append(tuple(p))
    coast = Outline([(x * S, z * S) for x, z in pts], (0, 0)); real = Outline(pts, (0, 0)); R = (rx + rz) / 2 * S; D = d['depth'] * S
    roll = q.get('roll', 1.0)
    def height(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); h = roll * (noise(np.c_[x / 15, y / 15, 0 * x], seed) * 0.9 + noise(np.c_[x / 6, y / 6, 0 * x], seed + 1) * 0.25)
        if q.get('split'): h = h + np.where(x > -1, -2.6, 0.8)
        if i == 'halfway': h = h + 1.15 * np.exp(-((x - 3.0) ** 2 + (y + 2.5) ** 2) / 46) + 0.55 * np.exp(-((x + 5.0) ** 2 + (y + 4.0) ** 2) / 14) - 0.25   # a soft swell with the shrine on it
        for L, w in LD: r = np.hypot(x - L[0] * 0.86, y - L[1] * 0.86); f = 1 - smooth(w * (0.50 if i == 'halfway' else 0.62), w * (1.0 if i == 'halfway' else 1.5), r); h = h * (1 - f) + (L[2] - 0.12) * f
        return h
    tri = lambda v: 2 * np.abs(2 * (v - np.floor(v + 0.5))) - 1; split = lambda y: -2.5 + 2.6 * tri(y / 31 + 0.1) + 1.3 * tri(y / 11 + 0.3)  # a crack with straight stretches and kinks
    s = Rock((-1.25 * rx * S, -1.3 * rz * S, -D * 1.14), (1.25 * rx * S, 1.3 * rz * S, 5 * S ** 0.5), q.get('vox', 0.85), seed=seed); s.lo, L = s.lo, coast.length; tips = [((x * S, -z * S), t * S) for x, z, t in q['tips']]; w = R / 92
    shelf = min(0.24 * D, 34 * w ** 0.5); body = lambda T, blur: (lambda u, dd: coast.at(u * L, float(np.interp(dd, *np.array(T, float).T)), blur, coast.c))
    top = 5.0; near = i == 'halfway'; far = d.get('far'); core(s, [(-top, (0, 0), (0.80 * rx * S, 0.80 * rz * S)), (shelf * 0.6, (0, 0), (0.66 * rx * S, 0.66 * rz * S)), (shelf * 1.35, (0, 0), (0.35 * rx * S, 0.35 * rz * S))])
    # shelves that step inwards: a and b = top and bottom, in = how far they stand behind the coast, all at sculpting scale
    line = lambda off, blur: (lambda u: (lambda q, o: (q - dirv(o) * off, o))(*coast.at(u * L, 1.0, blur, coast.c))); sz = np.array([9, 17, 28]) * (1.0 if i == 'halfway' else 1.25) * max(w, 0.42) ** 0.75; cut = shelf * (1.05 if near else 1.15); step = 0.062 * R; g2 = dict(gap=0.0, jitter=0.02 * R, t=min(12, 0.42 * R))
    strata.shelf(s, line(0.012 * R, 0), L, 0.5, -0.30 * cut, sz, [0.3, 0.4, 0.3], seed + 1, dz=0.05 * cut, rim=0.055 * cut, foot=0.10 * cut, layers=(1, 2), step=0.012 * R, **g2)
    strata.shelf(s, line(step, 6), L, -0.27 * cut, -0.62 * cut, sz * 1.1, [0.3, 0.4, 0.3], seed + 2, dz=0.08 * cut, rim=0.08 * cut, foot=0.13 * cut, layers=(1, 3), step=0.014 * R, **g2)
    strata.shelf(s, line(step * 2.4, 12), L * 0.94, -0.56 * cut, -1.02 * cut, sz, [0.3, 0.4, 0.3], seed + 3, dz=0.12 * cut, rim=0.09 * cut, foot=0.18 * cut, layers=(1, 3), step=0.018 * R, **g2)
    kk = S * q.get('slab', 0.72); strata.shards(s, line(step * 4.4, 18), L * 0.8, -0.85 * cut, -min(2.5 * cut, 0.62 * D), sz * 0.95, [0.35, 0.35, 0.3], seed + 4, gap=0.12, jitter=0.5, lean=0.05 * R, k=kk)
    n = len(tips)
    for j, (tip, dep) in enumerate(tips):
        c0 = np.array(tip) * (0.75 if n > 1 else 0.05); r0 = np.array([rx, rz]) * S * (0.60 if n == 1 else [0.46, 0.38, 0.36][j]); d0 = cut * 0.8; core(s, [(d0 * 0.6, c0, r0 * 0.8), ((d0 + dep) / 2, (c0 + tip) / 2, r0 * 0.3)]); strata.spire(s, c0, r0, -d0, tip, -dep, seed + 10 + j, sides=5 if j == 0 else 4, bend=q.get('bend', 1.2), spurs=5, k=kk, end=4.4, power=1.7)
    for (x, z, r, dd) in q.get('extra', []): strata.spire(s, (x * S * 0.9, -z * S * 0.9), (r * S, r * S), -cut * 0.75, (x * S, -z * S), -dd * S, seed + 30 + int(abs(x)), sides=3, spurs=2, k=kk, end=2.6)
    s.commit(); X, Y = [s.lo[a] + np.arange(s.D.shape[a]) * s.h for a in (0, 1)]; gx, gy = np.meshgrid(X, Y, indexing='ij'); Z = s.lo[2] + np.arange(s.D.shape[2]) * s.h
    H = height(gx.ravel() / S, gy.ravel() / S).reshape(gx.shape) * S - 0.55 * S ** 0.6
    if q.get('split'):  # a gorge with leaning walls that stops at a last neck of rock
        for zz in range(len(Z)): c = split(gy / S) * S + 0.16 * Z[zz]; wd = (3.4 * S) * (1 + 0.25 * np.sin(Z[zz] * 0.21)); s.D[:, :, zz] = np.maximum(s.D[:, :, zz], np.where(Z[zz] > -shelf * 0.95, wd - np.abs(gx - c), -1e3))
    if q.get('hole'):  # a window through the thin table, chiselled with straight cuts
        c = np.array([0.0, 0.0, -shelf * 1.12]); 
        N = [np.array([math.cos(a), 0.12 * math.sin(3 * a), math.sin(a)]) for a in np.radians([8, 62, 118, 171, 236, 301])]; s.convex(np.array([n / np.linalg.norm(n) for n in N]), np.array([n / np.linalg.norm(n) @ c + o * S for n, o in zip(N, (9.5, 8.2, 7.4, 10.4, 11.5, 11))]), ([-20 * S, -60 * S, -30 * S], [20 * S, 60 * S, 10 * S]), 0.4, op='cut', k=0.6)
    s.D = np.maximum(s.D, (Z[None, None] - H[:, :, None])).astype(s.D.dtype)
    far = d.get('far'); buried = lambda P, N: ~((N[:, 2] > 0.6) & (coast.inside(P[:, 0], P[:, 1]) < -4 * S) & (P[:, 2] > height(P[:, 0] / S, P[:, 1] / S) * S - 1.1 * S))   # the flat top between lawn and soil: nobody ever sees it
    V, T, G = mesh.reduce(s, q['tris'] if near else int(q['tris'] * (0.95 if i == 'abbey' else 0.70 if far else 0.80)), 0.45 if S < 2.5 else 0.6, long=9.0 if near else 13.0 if not d.get('far') else 26.0, keep=buried); V = V / S; kit.reset(); name = 'ISL_' + i[0].upper() + i[1:]
    p = kit.Part(name + '_Rock', seed=2); mesh.add(p, V, T, 'rock_cliff', G, lambda P, N: look.tint(d['depth'] * 1.6, seed=seed)(P * [1, 1, 1], N), look.moss(-0.3 * d['depth'], -0.04 * d['depth'], 0.75 if i == 'halfway' else 1.0), facet=strata.tones(V, T, seed=seed, lift=0.10, small=0.4 if near else 2.0))
    if i == 'halfway': import halfway; halfway.dress(p, height, coast)
    p.build(); t = kit.Part(name + '_Turf', seed=3); sc = min(1, (rx / 40) ** 0.7); gorge = None; w2 = kit.Part(name + '_Grass', seed=4)
    def snap(V):
        o = V[:, 0] - split(V[:, 1]); inside = np.abs(o) < 3.5; W = V.copy(); W[inside, 0] = split(V[inside, 1]) + np.where(o[inside] < 0, -3.5, 3.5); W[inside, 2] = height(W[inside, 0], W[inside, 1]) - 0.35; return inside, W
    fine = (lambda P: (np.abs(P[:, 0] + 2.5) < 11).astype(float)) if q.get('split') else None
    turf.lawn(t, real, height, seed=seed, step=lambda P: np.full(len(P), q.get('turf', 1.9 if not far else 3.4)), spacing=(14.0 if far else 8.5 if not q.get('split') else 3.4) if rx > 20 else 1.6, inner=7.0 if rx > 20 else 2.6 + 1.2, hang=(0.7 * sc, 2.6 * sc) if not far else (1.2, 4), over=(0.4 * sc, 1.5 * sc), lip=lambda P: np.prod([1 - 0.9 * np.exp(-((P[:, 0] - l[0]) ** 2 + (P[:, 1] - l[1]) ** 2) / (w * 0.62) ** 2) for l, w in LD] or [np.ones(len(P))], 0), keep=gorge, fine=fine, snap=snap if q.get('split') else None,
              grass=None if far else (w2, lambda P: np.full(len(P), 1.7 if i == 'halfway' else 0.32 if not far else 0.16), dict(size=1.0, near=lambda P: P[:, 1] > -2) if i == 'halfway' else dict(size=2.2 if not far else 4.0, hang=0.6)))
    if i != 'halfway': roots(kit.Part(name + '_Roots', seed=5), real, height, 18 if not far else 9, 1.0 if not far else 1.9, seed)
    # simple walkable top
    a = np.linspace(0, real.n, 40, endpoint=False).astype(int); C = real.P[a]; cz = height(C[:, 0], C[:, 1]); V2 = np.vstack([np.c_[C, cz], np.c_[C * 0.6, height(C[:, 0] * 0.6, C[:, 1] * 0.6)], [[0, 0, float(height(np.zeros(1), np.zeros(1))[0])]]]); n = 40; F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
    if not far: t.collider_mesh('Top_' + i, V2, F)
    lv = halfway.vines(height, real, V, T) if i == 'halfway' else None
    t.build(); kit.finish(smooth=34, dist=12 * min(1, rx / 40), strength=1.0); far or (halfway.meadow(w2, height, real) if i == 'halfway' else None, lv and grass.build(lv), grass.build(w2)); kit.export(f'islands/{i}.glb'); print(i, 'total', round(time.time() - t0, 1))
    if '--look' in sys.argv: x, y, z = d['pos']; e = max(rx * 2.6, d['depth'] * 1.5); return preview.render([(V, T, 'rock', strata.tones(V, T, seed=seed, lift=0.10))], ((e * 0.5, -d['depth'] * 0.25, e * 1.5), (0, -d['depth'] * 0.42, 0), 42), (640, 480), (0, 0, 0))

ids = [a for a in sys.argv[1:] if a in SPEC] or [a for a in SPEC if a != 'halfway']; A = [build(i) for i in ids]
if '--look' in sys.argv: import cv2; cv2.imwrite(kit.ROOT + '/shots/tmp/islands/small.jpg', np.vstack([np.hstack(A[k:k + 4] + [A[0] * 0] * (4 - len(A[k:k + 4]))) for k in range(0, len(A), 4)]))
