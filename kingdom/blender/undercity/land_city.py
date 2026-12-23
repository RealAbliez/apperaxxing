"""The town that fills the basin.   python blender/undercity/land_city.py [houses] [ground] [street] [data]   (no argument = all)

houses -> land_houses.glb   every variant at the origin, near version H00 and far version H00_FAR, plus lamp posts
ground -> land_ground.glb   basin, lanes, plaza, canal, small bridges
street -> land_street.glb   stalls, lamp strings, washing and boxes to bump into along the main street
data   -> land_city.json    where everything stands, lamps, glow sprites
"""
import json, math, os, sys, time
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit
import land_kit as lk, land_plan as lp, parts as pt
from land_kit import bar, lantern, lamp_line, ribbons, socket, U
from parts import light, unit
OUT = '/home/user/apperaxxing/kingdom/public/assets/undercity/'; T0 = time.time(); what = set(a for a in sys.argv[1:]) or {'houses', 'ground', 'street', 'data'}
from land_city_plan import VAR, PLAN
COL = {'amber': '#FFC070', 'green': '#7CF08A', 'magenta': '#F060B0', 'violet': '#A880F0'}


def houses():
    kit.reset(); near, far = [], []
    for i, H in enumerate(PLAN):
        for lod in (0, 1): p = kit.Part(f'H{i:02d}' + ('_FAR' if lod else ''), seed=60 + i); lk.build_any(p, H, lod); o = p.build(); o.location = (i * 40, lod * 60, 0); (far if lod else near).append(o); print(p.name, p.tris, end='  ')
    import bpy; bpy.context.view_layer.update()
    for i, c in enumerate(('amber', 'green', 'magenta')):
        p = kit.Part(f'LAMP_{c}', seed=3 + i); lantern(p, (0, -0.55, 3.05), COL[c], 0.62, 1.0, cap=False); near.append(p.build())
    p = kit.Part('LAMP_POST', seed=8); bar(p, (0, 0, -0.6), (0.06, 0.03, 3.5), 0.17, 0.17, 'wood_beam', up=(1, 0, 0)); bar(p, (0.05, 0.25, 3.25), (0.04, -0.75, 3.38), 0.11, 0.12); bar(p, (0.05, 0, 2.6), (0.04, -0.45, 3.28), 0.08, 0.08); lk.quadbox(p, lk.corners(0.36, 0.36, 2.98, 3.2, 0.06, 0.06, (0, -0.55)), 'metal_dark', (0.8, 0.8, 0.8), '', 0.5); lk.cage(p, (0, -0.55, 3.05), 0.62); pt.hexa(p, lk.corners(0.3, 0.3, -0.4, 0.35, 0.22, 0.22), 'stone_ruin', 0.05, skip='b'); near.append(p.build())
    print(); kit.finish(dist=4.0, rays=40, ground=0.0); [setattr(o, 'location', (0, 0, 0)) for o in near + far]; bpy.context.view_layer.update(); kit.export('undercity/land_houses.glb')


def ribbon(p, L, w, mat, y=0.07, ragged=0.35, across=4, crown=0.05, step=2.0, tint=(1, 1, 1), flat=None):
    """A path that lies on the ground, with a wandering edge that dives under the mud."""
    Q = kit.resample(L, step); n = len(Q); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(-1, 1, across + 1); V, UV, G = [], [], []
    for i in range(n):
        for k, a in enumerate(u):
            e = w / 2 * a * (1 + ragged * p.r.uniform(-0.12, 0.16) * (abs(a) == 1)) ; q = Q[i] + N[i] * e; h = lp.ground(q[:1], q[1:])[0] if flat is None else flat; V.append((q[0], -q[1], h + y + crown * (1 - a * a) - (0.16 if abs(a) == 1 else 0))); UV.append((d[i], e))
    F = [(i * (across + 1) + k, i * (across + 1) + k + 1, (i + 1) * (across + 1) + k + 1, (i + 1) * (across + 1) + k) for i in range(n - 1) for k in range(across)]; V = np.array(V); a, b, c = V[list(F[0][:3])]
    if np.cross(b - a, c - b)[2] < 0: F = [f[::-1] for f in F]
    p.mesh(V, F, mat, [UV[i] for f in F for i in f], None, tint, 0.5, 0.0); return p

def ground():
    kit.reset(); R, n = 330, 190; s = np.linspace(-1, 1, n + 1); w = np.sign(s) * (0.55 * np.abs(s) + 0.45 * np.abs(s) ** 3.2) * R; X, Z = np.meshgrid(lp.BX + w, lp.BZ + w); Y = lp.ground(X, Z, True, True); rr = np.hypot(X - lp.BX, Z - lp.BZ)
    # beyond the town the slope rolls in soft heaps, always wider than four cells of the grid
    k = np.clip((rr - 104) / 40, 0, 1); q = np.stack([X.ravel(), Z.ravel(), 0 * X.ravel()], 1); Y = Y + k * (2.6 * kit.noise(q / 34, 3) + 1.1 * kit.noise(q / 17, 9)).reshape(X.shape)
    p = kit.Part('UND_Basin', seed=1); V = np.stack([X.ravel(), -Z.ravel(), Y.ravel()], 1); parts_ = {}
    F = []; mats = []
    slope = np.hypot(*np.gradient(Y, axis=(0, 1))) / np.maximum(np.gradient(X, axis=1), 0.1)
    for j in range(n):
        for i in range(n):
            if rr[j, i] > R * 1.02: continue
            a = j * (n + 1) + i; F.append((a + n + 1, a + n + 2, a + 1, a)); mats.append('rock_cliff' if slope[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2].max() > 0.7 and rr[j, i] > 108 else 'mud')
    for m in ('mud', 'rock_cliff'):
        g = [f for f, q_ in zip(F, mats) if q_ == m]; ids = np.unique(np.array(g)); inv = {v: i for i, v in enumerate(ids)}; 
        uv = [(V[i][0], V[i][1]) for f in g for i in f] if m == 'mud' else [(math.atan2(V[i][1] + lp.BZ, V[i][0]) * 150, V[i][2] * 1.3) for f in g for i in f]; p.mesh(V[ids], [tuple(inv[i] for i in f) for f in g], m, uv, None, (0.95, 0.95, 1.0) if m == 'mud' else (0.30, 0.36, 0.42), 0.5, 0.25 if m == 'rock_cliff' else 0.0)
    p.build(); print('basin', p.tris); q = kit.Part('UND_Lanes', seed=2)
    ribbon(q, lp.STREET, 8.6, 'cobble_wet', 0.14, across=6, crown=0.06)
    for i, (l, w_, b) in enumerate(lp.LANES): ribbon(q, l, w_ + 0.5, 'cobble_wet', 0.05 + 0.0055 * i, across=4, step=2.4)
    for i, (x, z, r_, c) in enumerate(lp.SQUARES + [(lp.HAND[0], lp.HAND[1], 21.5, ''), (*lp.DIAL, '')]):
        A = np.arange(28) / 28 * 2 * math.pi; C = [(x, -z, lp.level(x, z) + 0.175)]; UV = [(0, 0)]
        for f in (0.5, 0.9, 1.0):
            for a in A: rr_ = r_ * f * (1 + 0.05 * q.r.uniform(-1, 1) * (f == 1)); X_, Z_ = x + math.cos(a) * rr_, z + math.sin(a) * rr_; C.append((X_, -Z_, lp.level(X_, Z_) + (0.165 if f < 1 else -0.12))); UV.append((math.cos(a) * rr_, math.sin(a) * rr_))
        F = [(0, 1 + (i + 1) % 28, 1 + i) for i in range(28)] + [(1 + 28 * k + i, 1 + 28 * k + (i + 1) % 28, 29 + 28 * k + (i + 1) % 28, 29 + 28 * k + i) for k in (0, 1) for i in range(28)]; q.mesh(C, F, 'cobble_wet', [UV[i] for f in F for i in f], None, (1.0, 1, 1), 0.5, 0.0)
    # the square behind the hand is a sundial: old-kingdom hour stones stand in a half ring where its shadow passes
    for i, a in enumerate(np.radians(np.linspace(-205, 25, 11))):
        x, z = lp.DIAL[0] + 16.2 * 1.05 * math.cos(a), lp.DIAL[1] + 16.2 * math.sin(a); hh = (3.4 if i % 5 == 0 else 2.1) * q.r.uniform(0.9, 1.1); y0 = lp.level(x, z)
        if lp.dist([(x, z)], np.vstack([l for l, _, _ in lp.LANES]))[0] < 2.4 or lp.dist([(x, z)], lp.CANAL2)[0] < 3.8: continue
        pt.hexa(q, lk.corners(0.62, 0.40, -0.6, hh, 0.50, 0.30), 'stone_ruin', 0.09, None, '', kit.mat4((x, -z, y0), (q.r.uniform(-5, 5), q.r.uniform(-4, 4), -math.degrees(a) + 90)), tint=(1.1, 1.15, 1.15), wear=0.3)
    # quays: a stone face down into the water, a cobbled towpath behind the kerb and a skirt of mud that meets the ground
    def quay(P, N, closed, inside):
        n = len(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; off = [-0.02, 0.9, 2.1, 4.0]; rag = [q.r.normal(0, a, n) for a in (0, 0, 0.12, 0.35)]
        if closed: rag = [np.r_[a[:-1], a[:1]] for a in rag]
        X = [P + N * (o + a)[:, None] for o, a in zip(off, rag)]; H_ = [lp.ground(x[:, 0], x[:, 1], False) + h for x, h in zip(X, (0.036, 0.034, 0.03, -0.22))]; hide = [inside((P[i] + P[i + 1]) / 2 + N[i] * 0.3) for i in range(n - 1)]
        for k, mat in ((0, 'cobble_wet'), (1, 'cobble_wet'), (2, 'mud'), (-1, 'stone_ruin')):
            a, b = (X[k], X[k + 1]) if k >= 0 else (X[0], X[0]); ha, hb = (H_[k], H_[k + 1]) if k >= 0 else (H_[0] - 3.1, H_[0]); V = np.concatenate([np.c_[a[:, 0], -a[:, 1], ha], np.c_[b[:, 0], -b[:, 1], hb]]); F, UV = [], []; v0, v1 = (off[k], off[k + 1]) if k >= 0 else (0, 3.1)
            for i in range(n - 1):
                if hide[i]: continue
                f, u = (i, i + 1, n + i + 1, n + i), [(d[i], v0), (d[i + 1], v0), (d[i + 1], v1), (d[i], v1)]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[1]])
                if (nn[2] < 0) if k >= 0 else (nn @ np.array([N[i][0], -N[i][1], 0]) > 0): f, u = f[::-1], u[::-1]
                F.append(f); UV += u
            q.mesh(V, F, mat, UV, None, (0.85, 0.9, 1.0) if k < 0 else (0.95, 0.95, 1.0), 0.5, 0.55 if k < 0 else 0.25)
    for L, other in ((lp.CANAL, lp.CANAL2), (lp.CANAL2, lp.CANAL)):
        Q = kit.resample(L, 1.5); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
        for sd in (-1, 1): quay(Q + N * sd * lp.CW / 2, N * sd, False, lambda c: np.hypot(*(c - lp.POOL)) < U['pool']['radius'] + 0.1 or lp.dist([c], other)[0] < lp.CW / 2)
    a = np.radians(np.linspace(0, 360, 61)); N = np.stack([np.cos(a), np.sin(a)], 1); quay(lp.POOL + N * (U['pool']['radius'] - 0.05), N, True, lambda c: min(lp.dist([c], lp.CANAL)[0], lp.dist([c], lp.CANAL2)[0]) < lp.CW / 2)
    BR = lp.bridges()
    for L in (lp.CANAL, lp.CANAL2):   # kerbs
        Q = kit.resample(L, 3.0); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
        for sd in (-1, 1):
            K = Q + N * sd * (lp.CW / 2 + 0.25)
            for a, b in zip(K[:-1], K[1:]):
                other = lp.CANAL2 if L is lp.CANAL else lp.CANAL; mid = (a + b) / 2
                if q.r.random() < 0.12 or np.hypot(*(a - lp.POOL)) < 10.5 or np.hypot(*(b - lp.POOL)) < 10.5 or lp.dist([a, mid, b], other).min() < lp.CW / 2 + 0.2: continue
                if any(abs((mid - o) @ np.array([-t[1], t[0]])) < w_ / 2 + 0.9 and abs((mid - o) @ t) < 6 for o, t, w_ in BR): continue   # the bridge has its own footing
                ha, hb = lp.level(*a), lp.level(*b); bar(q, (a[0], -a[1], ha - 0.12), (b[0], -b[1], hb - 0.12), 0.62, 0.75, 'stone_ruin', (0.9, 0.95, 1), c=0.05)
    A = np.radians(np.arange(0, 360, 12))
    for a, b in zip(A, A + math.radians(11.4)):
        if q.r.random() < 0.1: continue
        r_ = U['pool']['radius'] + 0.3; e_ = [lp.POOL + r_ * np.array([math.cos(x), -math.sin(x)]) for x in (a, (a + b) / 2, b)]
        if min(lp.dist(e_, lp.CANAL).min(), lp.dist(e_, lp.CANAL2).min()) < lp.CW / 2 + 0.15: continue   # the canals leave here
        bar(q, (lp.POOL[0] + r_ * math.cos(a), -lp.POOL[1] + r_ * math.sin(a), 0.15 + q.r.uniform(-0.1, 0.1)), (lp.POOL[0] + r_ * math.cos(b), -lp.POOL[1] + r_ * math.sin(b), 0.15), 1.0, 0.9, 'stone_ruin', (0.9, 0.95, 1), c=0.06)
    nb = 0
    for o, t, w_ in lp.bridges():   # plank bridges where a lane meets the canal
            h = max(lp.level(*(o + t * 4.5)), lp.level(*(o - t * 4.5))) + 0.25; m = np.array([-t[1], t[0]]); nb += 1
            for e in np.arange(-5.0, 5.01, 0.42): a, b = o + t * e - m * (w_ / 2 + 0.2), o + t * e + m * (w_ / 2 + 0.2); up = 0.7 * (1 - (e / 5) ** 2); bar(q, (a[0], -a[1], h + up), (b[0], -b[1], h + up), 0.38, 0.12, 'wood_plank', c=0.02)
            for e in (-5.0, 5.0):   # masonry under both ends, down to the bank, with a step in front
                c = o + t * e; bar(q, (*((c - m * (w_ / 2 + 0.3)) * (1, -1)), h - 1.75), (*((c + m * (w_ / 2 + 0.3)) * (1, -1)), h - 1.75), 1.0, 3.4, 'stone_ruin', (0.8, 0.85, 0.95), c=0.08)
                c = o + t * e * 1.16; bar(q, (*((c - m * w_ * 0.4) * (1, -1)), h - 1.95), (*((c + m * w_ * 0.4) * (1, -1)), h - 1.95), 0.7, 3.4, 'stone_ruin', (0.8, 0.85, 0.95), c=0.08)
            for sd in (-1, 1):
                for e in (-4.8, -1.6, 1.6): a, b = o + t * e + m * sd * w_ / 2, o + t * (e + 3.2) + m * sd * w_ / 2; ua, ub = [0.7 * (1 - (x / 5) ** 2) for x in (e, e + 3.2)]; bar(q, (a[0], -a[1], h + ua + 1), (b[0], -b[1], h + ub + 1), 0.12); bar(q, (a[0], -a[1], h + ua - 0.6), (a[0], -a[1], h + ua + 1.1), 0.14, up=(1, 0, 0)); bar(q, (a[0], -a[1], h + ua - 0.2), (b[0], -b[1], h + ub - 0.2), 0.2, 0.26)
    q.build(); print('lanes', q.tris, 'bridges', nb); wtr = kit.Part('UND_Canal', seed=4)
    for L in (lp.CANAL, lp.CANAL2):
        Q = kit.resample(L, 4.0); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); h = [min(lp.level(*c), *(lp.level(*(c + s_ * m * 2)) for s_ in (-1, 1))) - 0.75 for c, m in zip(Q, N)]; V = np.array([(c[0] + s_ * m[0] * 3.2, -(c[1] + s_ * m[1] * 3.2), y) for c, m, y in zip(Q, N, h) for s_ in (-1, 1)]); F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)]; a, b, c = V[list(F[0][:3])]; F = [f[::-1] for f in F] if np.cross(b - a, c - b)[2] < 0 else F; wtr.mesh(V, F, 'water', [(V[i][0], V[i][1]) for f in F for i in f], None, (1, 1, 1), 0.5, 0.0)
    r_ = U['pool']['radius'] + 0.2; V = [(lp.POOL[0], -lp.POOL[1], -0.6)] + [(lp.POOL[0] + r_ * math.cos(a), -lp.POOL[1] + r_ * math.sin(a), -0.6) for a in np.radians(np.arange(0, 360, 12))]; F = [(0, 1 + i, 1 + (i + 1) % 30) for i in range(30)]; wtr.mesh(V, F, 'water', [(V[i][0], V[i][1]) for f in F for i in f], None, (1, 1, 1), 0.5, 0.0); wtr.build()
    # something to stand on: a coarse copy of the middle
    c = kit.Part('UND_GroundCol', seed=5); m = 44; g = np.linspace(-132, 132, m + 1); Xc, Zc = np.meshgrid(lp.BX + g, lp.BZ + g); Yc = lp.ground(Xc, Zc) + 0.1; c.collider_mesh('Basin', np.stack([Xc.ravel(), -Zc.ravel(), Yc.ravel()], 1), [(j * (m + 1) + i + m + 1, j * (m + 1) + i + m + 2, j * (m + 1) + i + 1, j * (m + 1) + i) for j in range(m) for i in range(m)]); c.build()
    kit.finish(ao=False); kit.export('undercity/land_ground.glb')


def stall(p, M, base, yaw, number, r, lit=True):
    """Counter, awning, goods, lamp."""
    w = r.uniform(2.4, 3.2); col = ('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C')[int(r.integers(4))]; s = kit.Part('s', seed=number); pt.box(s, (w, 0.9, 0.85), (0, 0, 0), mat='wood_plank', c=0.03, tint=(0.8, 0.8, 0.85)); pt.box(s, (w + 0.25, 1.1, 0.09), (0, 0, 0.85), mat='wood_plank', c=0.025)
    for x in (-w / 2, w / 2): bar(s, (x, -0.55, -0.2), (x, -0.6, 2.25), 0.10, up=(1, 0, 0)); bar(s, (x, 0.55, -0.2), (x, 0.55, 2.75), 0.10, up=(1, 0, 0))
    u = np.linspace(0, 1, 7); V = [((x - 0.5) * (w + 0.6), -0.95 + 1.75 * y, 2.22 + 0.6 * y - 0.14 * math.sin(x * math.pi * 3) ** 2 * (1 - y * 0.5)) for y in (0, 0.5, 1) for x in u]; V += [(v[0], v[1] - 0.02, v[2] - 0.24 - 0.06 * (j % 2)) for j, v in enumerate(V[:7])]; F = [(j * 7 + e, j * 7 + e + 1, j * 7 + e + 8, j * 7 + e + 7) for j in (0, 1) for e in range(6)] + [(21 + e, 22 + e, e + 1, e) for e in range(6)]; s.mesh(V, F, 'cloth_patch', [(V[e][0] + 4, V[e][1] + V[e][2] + 2) for f in F for e in f], None, pt.cloth(col), 0.5, 0.0)
    for e in range(9): x, z = r.uniform(-w / 2 + 0.2, w / 2 - 0.2), r.uniform(-0.35, 0.3); s.blob(r.uniform(0.10, 0.17), (x, z, 1.02), 'cloth_patch' if False else 'plaster_grime', sub=1, tint=pt.tone(('#C98A5A', '#7FA05A', '#D08748', '#B5484B', '#C9B27C')[int(r.integers(5))], 'plaster_grime'))
    lantern(s, (w * 0.25, -0.5, 2.15), '#FFC070', 0.5)
    if lit: socket(s, (w * 0.25, -0.9, 1.6), 'amber', 5, 0.6)
    p.merge(s, M); p.collider('Stall', (w, 1.0, 1.6), base, (0, 0, yaw))


def squares(at_part):
    """Stalls and a lantern tree on a stump of the old kingdom: from the island they give every pool of light a middle and a rim."""
    r = kit.rng(77)
    for x, z, yaw, n in lp.market(): base = np.array([x, -z, lp.level(x, z) + 0.17]); stall(at_part(x, z), kit.mat4(base, (0, 0, math.degrees(yaw))), base, math.degrees(yaw), n, r, False)
    for k, (x, z, R, c) in enumerate(lp.SQUARES):
        p = at_part(x, z); y = lp.level(x, z) + 0.1; col = COL[c]; at = (x, -z); lk.ring_course(p, 2.1, 0.14, y - 0.3, y + 0.32, 9, at, k * 13); lk.ring_course(p, 1.45, 0.14, y + 0.30, y + 0.74, 7, at, k * 29); h = r.uniform(3.4, 4.6)
        p.lathe([(0.86, y + 0.7), (0.80, y + 1.0), (0.66, y + 1.15), (0.60, y + h * 0.75), (0.63, y + h), (0.35, y + h + 0.12), (0.0, y + h + 0.10)], (*at, 0), 'stone_ruin', seg=10, bevel=0.0, tint=(1, 1.05, 1.05)); p.collider('Stump', (3.2, 3.2, h), (*at, y))
        for a in np.radians(np.arange(4) * 90 + k * 23): d = np.array([math.cos(a), math.sin(a), 0]); o = np.array([*at, y + h * 0.86]); bar(p, o, o + d * 1.75 + (0, 0, 0.25), 0.15); bar(p, o - (0, 0, 0.9), o + d * 1.1 + (0, 0, 0.12), 0.11); lantern(p, o + d * 1.6 - (0, 0, 0.02), col, 0.5)


def tree(p, x, z, R, r):
    """A crooked yard tree: bent trunk, two or three limbs, clear clumps of leaves with sky between them."""
    y = lp.level(x, z); h = r.uniform(3.2, 5.0); a = r.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a), 0]); o = np.array([x, -z, y]); top = o + d * r.uniform(0.4, 1.1) + (0, 0, h); mid = o + d * -0.35 + (0, 0, h * 0.5)
    p.tube([o - (0, 0, 0.5), o + (0, 0, 0.3), mid, top], [0.42, 0.30, 0.22, 0.16], 'bark', seg=6); n = int(r.integers(3, 6)); w = min(R, 4.2) * 0.8
    for i in range(n):
        b = a + i * 6.283 / n + r.uniform(-0.4, 0.4); q = top + np.array([math.cos(b), math.sin(b), 0]) * w * r.uniform(0.35, 0.62) + (0, 0, r.uniform(-0.7, 0.9)); p.tube([top - (0, 0, 0.6), (top + q) / 2 - (0, 0, 0.1), q], [0.13, 0.10, 0.05], 'bark', seg=5); k = r.uniform(0.75, 1.2)
        p.blob(w * r.uniform(0.36, 0.52), tuple(q + (0, 0, 0.2)), 'moss', scale=(1, 1, 0.66), noise_amp=0.3, freq=1.5, sub=2, tint=(0.62 * k, 0.80 * k, 0.66 * k))

def life(H, at_part):
    """What people do with the open places between the houses: washing, awnings from wall to wall, a tree, firewood."""
    r = kit.rng(55); C_ = ('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95')
    for n, (x, z, R, a) in enumerate(lp.yards(H, VAR)):
        p = at_part(x, z); y = lp.level(x, z); o = np.array([x, -z, y]); e = np.array([math.cos(a), math.sin(a), 0]); f = np.array([-e[1], e[0], 0]); g = lambda q: np.array([q[0], q[1], lp.level(q[0], -q[1]) + q[2] - y]); k = n % 5; w = min(R, 3.6) * 0.86
        if k in (0, 3) and R > 2.3 or k == 1 and R > 3.4: tree(p, x, z, R, r)
        elif k in (1, 2):   # two or three lines of washing between posts
            for j in (-0.5, 0.5) if R < 3 else (-0.7, 0, 0.7):
                A, B = g(o + e * w + f * j * w * 0.9), g(o - e * w + f * j * w * 0.9); [bar(p, q - (0, 0, 0.4), q + (0, 0, 2.7), 0.13, up=(1, 0, 0)) for q in (A, B)]
                ribbons(p, A + (0, 0, 2.55), B + (0, 0, 2.55), 0.25, r.uniform(1.0, 1.35), (1.05, 1.35), C_ if r.random() < 0.6 else ('#C9B27C', '#7E9C93', '#C9B27C'), 0.03)
        elif k == 4:        # an awning on four poles
            c = [g(o + e * w * i + f * w * 0.8 * j) + (0, 0, 2.5 + 0.5 * (i * j > 0) + r.uniform(-0.2, 0.2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [bar(p, q - (0, 0, 3.2), q + (0, 0, 0.1), 0.13, up=(1, 0, 0)) for q in c]; u, v = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 5)); u, v = u.ravel(), v.ravel(); V = np.outer((1 - u) * (1 - v), c[0]) + np.outer(u * (1 - v), c[1]) + np.outer(u * v, c[2]) + np.outer((1 - u) * v, c[3]); V[:, 2] -= 0.55 * np.sin(u * math.pi) * np.sin(v * math.pi)
            F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(4) for j in range(4)]; p.mesh(V, F, 'cloth_patch', [(u[i] * 2 * w, v[i] * 1.6 * w) for q in F for i in q], None, pt.cloth(C_[int(r.integers(5))]), 0.5, 0.0)
        for i in range(int(r.integers(2, 6))):
            q = g(o + e * r.uniform(-1, 1) * R * 0.8 + f * r.choice([-1, 1]) * R * r.uniform(0.6, 0.9)); s_ = r.uniform(0.5, 0.95); (pt.box(p, (s_, s_, s_ * 0.9), q - (0, 0, 0.06), (0, 0, r.uniform(0, 90)), 'wood_plank', c=0.03, tint=pt.shade((0.9, 0.85, 0.85), r)) if r.random() < 0.6 else (p.lathe([(s_ * 0.40, -0.06), (s_ * 0.5, s_ * 0.55), (s_ * 0.40, s_ * 1.1), (s_ * 0.36, s_ * 1.02), (0.02, s_ * 1.02)], tuple(q), 'wood_plank', seg=9, bevel=0.0, tint=(0.85, 0.8, 0.8))))


def street(H):
    """Along the main street: lamp strings, washing, stalls, crates, steps, and boxes to bump into."""
    kit.reset(); r = kit.rng(9 + 1000 * (sum(map(ord, 'UND_StreetLife')) % 997)); P_ = {n: kit.Part('UND_StreetLife_' + n, seed=9) for n in ('North', 'Middle', 'South', 'NW', 'NE', 'SW', 'SE')}
    def at_part(x, z): return P_[('North' if z < 138 else 'Middle' if z < 176 else 'South') if abs(x) < 17 and 98 < z < 228 else ('N' if z < 142 else 'S') + ('W' if x < 0 else 'E')]
    S = lp.STREET; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
    at = lambda q: (np.array([np.interp(q, d, S[:, 0]), np.interp(q, d, S[:, 1])]), unit([np.interp(q + 1, d, S[:, 0]) - np.interp(q - 1, d, S[:, 0]), np.interp(q + 1, d, S[:, 1]) - np.interp(q - 1, d, S[:, 1])]))
    B3 = lambda c, h: np.array([c[0], -c[1], h])
    for i, q in enumerate(np.arange(5, d[-1] - 6, 6.5)):
        c, t = at(q); p = at_part(*c); m = np.array([t[1], -t[0]]); hot = 126 < c[1] < 170
        if not hot and i % 2 == 0: lamp_line(p, B3(c - m * 4.6, r.uniform(5.2, 6.6)), B3(c + m * 4.6 + t * r.uniform(-3, 3), r.uniform(5.2, 6.6)), r.uniform(0.7, 1.3), 1.5, cols=('#FFC070', '#FFB050', '#FFD08A', '#FFC070', '#F060B0'), light_every=5, intensity=0.6, radius=6)
        elif not hot: ribbons(p, B3(c - m * 4.6, r.uniform(4.6, 8)), B3(c + m * 4.6 + t * r.uniform(-3, 3), r.uniform(4.6, 8)), 0.7, 1.15, (0.8, 1.2))
    for i, q in enumerate(np.arange(4, d[-1] - 4, 4.6)):
        c, t = at(q); p = at_part(*c); sd = 1 if i % 2 else -1; m = np.array([t[1], -t[0]]) * sd; yaw = math.degrees(math.atan2(t[1] * sd, 0) if False else math.atan2(-(-m[1]), -m[0])) + 90; o = c + m * 3.2; k = i % 4; base = B3(o, 0.08); M = kit.mat4(base, (0, 0, yaw))
        if k in (0, 1):   # stall: counter, awning, goods, lamp
            stall(p, M, base, yaw, 100 + i, r)
        else:   # crates, barrels, sacks against the wall
            for e in range(int(r.integers(2, 5))):
                a = r.uniform(-1.6, 1.6); b = r.uniform(-0.2, 0.7); g = (M @ np.array([a, b, 0, 1]))[:3]; z = r.uniform(0.5, 0.85)
                if r.random() < 0.55: pt.box(p, (z, z, z * 0.9), g, (0, 0, yaw + r.uniform(-25, 25)), 'wood_plank', c=0.03, tint=pt.shade((0.9, 0.85, 0.85), r)); (pt.box(p, (z * 0.7, z * 0.7, z * 0.6), g + (0.05, 0.05, z * 0.9), (0, 0, yaw + r.uniform(-25, 25)), 'wood_plank', c=0.03) if r.random() < 0.4 else None)
                else: p.lathe([(z * 0.36, 0), (z * 0.46, z * 0.5), (z * 0.36, z)], g, 'wood_plank', seg=9, bevel=0.0, tint=(0.85, 0.8, 0.8)); p.lathe([(z * 0.36, z * 0.98), (0.01, z * 0.98)], g, 'wood_plank', seg=9, bevel=0)
    squares(at_part); life(H, at_part)
    smoke = []; V_near = lambda x, z, L: any((x - a) ** 2 + (z - b) ** 2 < 900 for a, b in L)
    for v, x, y, z, yaw, s in H:
        if abs(x) < 14 and 98 < z < 226: V = VAR[v]; at_part(x, z).collider('House', (V['w'] * s, V['d'] * s, 3 + 2.7 * V['floors'] - 2.7), (x, -z, y), (0, 0, math.degrees(yaw)))
    k = 0
    for i in r.permutation(len(H)):   # a dozen smoking chimneys, spread over the town
        v, x, y, z, yaw, s = H[i]; P = PLAN[v]
        if k >= 12 or 'chim' not in P or 'wings' in P or 'make' in P or VAR[v].get('tag') == 'shed' or math.hypot(x - lp.BX, z - lp.BZ) > 95 or V_near(x, z, smoke): continue
        smoke.append((x, z)); k += 1; cx, cy = P['o'] + np.array([P['chim'][0] * P['W'], P['chim'][1] * P['D']]); cs, sn = math.cos(yaw), math.sin(yaw); socket(at_part(x, z), (x + cx * cs - cy * sn, -(z - cx * sn - cy * cs), y + P['z'] + P['rise'] * 0.55 + P['chim'][2] + 0.8), 'chimney', kind='smoke')
    [(q.build(), print(q.name, q.tris, end='  ')) for q in P_.values()]; kit.finish(dist=3.0, rays=40); kit.export('undercity/land_street.glb')


def data(H):
    L = lp.lamps(); r = kit.rng(8); spr, wins = [], []; ci = {'amber': 0, 'green': 1, 'magenta': 2}
    main = lambda x, z: lp.dist([(x, z)], lp.STREET)[0] < 5.5
    # seen from the island the street itself is one warm vein: wide soft spots that only exist from far away
    for i, (x, z) in enumerate(kit.resample(lp.STREET, 3.6)): spr.append((x + r.uniform(-1.5, 1.5), 1.5, z, r.uniform(3.5, 6), 0, 0.09 + 0.30 * r.random() ** 2, 2))
    for l, w, b in lp.LANES:
        for x, z in kit.resample(l, 7.5):
            if math.hypot(x - lp.BX, z - lp.BZ) < 125 and r.random() < 0.35 + 0.5 * b: spr.append((x, lp.level(x, z) + 1.5, z, 3.4, 0, r.uniform(0.10, 0.24), 2))
    for x, y, z, c, k, rad, yaw in L: spr.append((x + 0.55 * math.sin(yaw), y + 2.8, z + 0.55 * math.cos(yaw), 1.5 if main(x, z) else 1.1, ci[c], 2.6 if main(x, z) else 1.5, 0))
    for v, x, y, z, yaw, s in H:
        for P, wx, wy, wa in lk.wings(PLAN[v]):
          cs, sn = math.cos(yaw), math.sin(yaw); R_ = kit.rot(0, 0, wa)
          for i, f in enumerate(P['F']):
            W_ = lk._walls(f)
            for side, u, vv, w, h, c in f['win']:
                if not c: continue
                q = (R_ @ np.ravel(W_[side](u, vv + (1 if i == 0 else 0) + h / 2, 1.0)) + (wx, wy, 0)) * s; X, Z = x + q[0] * cs - q[1] * sn, z - q[0] * sn - q[1] * cs; col = 1 if c == lk.OTHER['green'] else 2 if c == lk.OTHER['magenta'] else 0; spr.append((X, y + q[2], Z, r.uniform(0.55, 0.9), col, 0.35 + 2.2 * r.random() ** 3, 1)); wins.append((X, y + q[2], Z, col, side == 'f' and wa == 0))
    # the hand is the heart of the picture, also from far above: its palm glows, candles ring the plinth
    hx, hz = lp.HAND; spr.append((hx + 0.6, 19, hz + 4.5, 4.6, 1, 0.26, 2)); [spr.append((hx + 13.5 * math.cos(a), 2.2, hz + 13.5 * math.sin(a), 1.2, 0, r.uniform(0.5, 1.3), 2)) for a in np.arange(0, 6.28, 0.42)]
    # a few window lights, spread evenly over the town
    pick, used = [], []
    for i in r.permutation(len(wins)):
        X, Y, Z, c, fr = wins[i]
        if not fr or math.hypot(X - lp.BX, Z - lp.BZ) > 120 or any((X - a) ** 2 + (Z - b) ** 2 < 130 for a, b in used): continue
        used.append((X, Z)); pick.append((round(X, 2), round(Y, 2), round(Z, 2), ('amber', 'green', 'magenta')[c]))
        if len(pick) >= 90: break
    f2 = lambda t, n=2: [round(float(q), n) if isinstance(q, (float, np.floating)) else q for q in t]
    json.dump(dict(houses=[f2(h, 3) for h in H], floors=[v['floors'] for v in VAR], lamps=[f2(l) for l in L], windows=pick, sprites=[f2(s) for s in spr]), open(OUT + 'land_city.json', 'w'), separators=(',', ':')); print('lamps', len(L), 'window lights', len(pick), 'sprites', len(spr), 'json', os.path.getsize(OUT + 'land_city.json') // 1024, 'KB')

if __name__ == '__main__':
    H, _ = lp.plots(VAR); lp.refine(); H = lp.tidy(H, VAR)
    if 'houses' in what: houses()
    if 'ground' in what: ground()
    if what & {'street', 'data'}:
        if 'data' in what: data(H)
        if 'street' in what: street(H)
    print('total', round(time.time() - T0, 1), 's')
