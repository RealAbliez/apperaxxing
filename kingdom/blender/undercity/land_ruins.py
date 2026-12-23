"""What is left of the old city around the town: a broken ring wall with stumps of its towers, and out in the mist the ribs of a second, far bigger nave.
python blender/undercity/land_ruins.py  ->  undercity/land_ruins.glb

Paint.A (overgrowth) also tells the view from above how deep a stone stands in the mist: 1 at the foot, 0 at the top (see above.ts).
"""
import math, sys, time
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit
import land_kit as lk, land_plan as lp, parts as pt
kit.reset(); OLD = (0.94, 0.97, 1.0); H0, _ = [], 0
lp.refine()
def part(n, seed): return kit.Part(n, seed=seed)
def mist(p, base, reach):
    """Paint.A from the height above the ground under every vertex."""
    for i, V in enumerate(p.V):
        g = lp.ground(V[:, 0], -V[:, 1], False) if base is None else base; p.W[i] = np.clip(1 - (V[:, 2] - g) / reach, 0, 1) ** 1.3
    return p

def wall():
    """Quarter by quarter, so it can be culled. Blocks as long as a man, the crown broken off in steps, heaps of stone in the gaps."""
    X, Z, R = lp.RING; n = int(2 * math.pi * R / 3.3); tot = 0; ang = np.arange(n) / n * 2 * math.pi; stand = np.array([not lp.ring_open(a) for a in ang])
    P = {k: part(f'UND_Ruin_Wall_{k}', 5 + i) for i, k in enumerate(('E', 'S', 'W', 'N'))}; r = kit.rng(4); prof = np.array([kit.noise(np.array([[math.cos(a) * 5.5, math.sin(a) * 5.5, 0]]), 8)[0] for a in ang])
    for i, a in enumerate(ang):
        p = P['ESWN'[int(((math.degrees(a) + 45) % 360) // 90)]]; b = a + 2 * math.pi / n; edge = min([abs(((j + n // 2) % n) - n // 2) for j in np.where(~np.roll(stand, -i))[0]] + [9])
        if not stand[i]:
            near = min([abs(((j + n // 2) % n) - n // 2) for j in np.where(np.roll(stand, -i))[0]] + [9])
            for _ in range(3 if near < 3 else 1 if r.random() < 0.6 else 0):       # what fell
                q = R + r.normal(0, 3.4); w = a + r.uniform(-0.013, 0.013); x, z = X + q * math.cos(w), Z + q * math.sin(w)
                if min(lp.dist([(x, z)], l)[0] - v / 2 for l, v, _ in lp.LANES) < 1.4 or min(lp.dist([(x, z)], lp.CANAL)[0], lp.dist([(x, z)], lp.CANAL2)[0]) < 6: continue
                s = r.uniform(0.8, 2.0); p.block((s * 1.5, s, s * 0.8), (x, -z, lp.level(x, z) - s * 0.25), tuple(r.uniform(-24, 24, 2)) + (r.uniform(0, 360),), 'stone_ruin', bevel=0.12, jitter=0.12, single=True, tint=pt.shade(OLD, r))
            continue
        top = min(8.2 + 4.2 * prof[i] + r.uniform(-0.6, 0.6), 2.2 + 2.3 * edge); y = lp.level(X + R * math.cos(a), Z + R * math.sin(a)); z = y - 1.6; k = 0; c = lambda q, w, h: (X + q * math.cos(w), -(Z + q * math.sin(w)), h)
        while z < y + top:
            h = r.uniform(1.35, 1.8); o, u = R + 2.0 - 0.05 * k + (0.35 if k == 0 else 0), R - 2.0 + 0.05 * k; j = 0.5 * (k % 2) * (b - a); a_, b_ = a + j + 0.0005, b + j - 0.0005; last = z + h >= y + top; w = r.uniform(0.45, 1.0) if last else 1.0
            q = np.array([c(u, a_, z), c(o, a_, z), c(o, b_, z), c(u, b_, z), c(u, a_, z + h * w), c(o, a_, z + h * w), c(o, b_, z + h * (r.uniform(0.5, 1) if last else 1)), c(u, b_, z + h * w)]) + r.uniform(-0.06, 0.06, (8, 3)); v = np.dot(np.cross(q[1] - q[0], q[3] - q[0]), q[4] - q[0]); q = q if v > 0 else q[[0, 3, 2, 1, 4, 7, 6, 5]]
            pt.hexa(p, q, 'stone_ruin', 0.10, skip='' if last else 'b', tint=pt.shade(OLD, r, 0.14)); z += h - 0.01; k += 1
    for d, h, f in ((35, 15, 1.0), (84, 11, 0.8), (128.5, 9, 0.7), (176, 14, 1.0), (246, 12, 0.8), (331.5, 10, 0.7)):     # stumps of round towers astride the wall
        a = math.radians(d); x, z = X + R * math.cos(a), Z + R * math.sin(a); y = lp.level(x, z); p = P['ESWN'[int(((d + 45) % 360) // 90)]]; zz = y - 1.8; k = 0
        if min(lp.dist([(x, z)], l)[0] - v / 2 for l, v, _ in lp.LANES) < 5.6: print('no room for the tower at', d); continue
        while zz < y + h: miss = [i for i in range(12) if zz > y + h * (0.45 + 0.5 * (0.5 + 0.5 * math.cos(i / 12 * 6.283 + d)))]; lk.ring_course(p, 5.2 - 0.06 * k, 3.2, zz, zz + 1.5, 12, (x, -z), 15 * (k % 2) + d, miss, 0.08, 0.99, tint=OLD, bevel=0.11); zz += 1.49; k += 1
        p.lathe([(3.4, y - 1), (3.3, y + h * 0.36), (0.1, y + h * 0.42)], (x, -z, 0), 'mud', seg=12, bevel=0, tint=(0.8, 0.85, 0.9))
    for p in P.values(): mist(p, None, 9.0); p.build(); tot += p.tris
    print('ring wall', tot)

def rib(p, base, out, rise, span, reach, w0, w1, seed, step=3.4):
    """Half of a colossal pointed arch, broken off at `reach` (0..1) of its length: big voussoirs, a thinner order inside, torn wall in the armpit."""
    r = kit.rng(seed); t = np.linspace(0, 1, 60); e = np.array([out[0], -out[1], 0.0]); C = np.array([base[0], -base[1], lp.level(*base) - 4]) + np.outer(span * (1 - np.cos(t * math.pi / 2 * 0.94)) ** 1.05, e) + np.outer(rise * np.sin(t * math.pi / 2 * 0.94), (0, 0, 1)); C = kit.resample(C, 0.5); n = int(len(C) * reach); C = kit.resample(C[:n], step); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; D = np.array([-e[1], e[0], 0]); N = np.cross(T, D); m = len(C)
    for i in range(m - 1):
        for (a0, a1), dp in (((-0.5, 0.5), 0.60), ((0.42, 0.72), 0.26)):
            f0, f1 = w0 + (w1 - w0) * i / m, w0 + (w1 - w0) * (i + 1) / m; q = []
            for P_, k, f in ((C[i] - T[i] * 0.12, i, f0), (C[i + 1] + T[i + 1] * 0.10, i + 1, f1)): q += [P_ + N[k] * a0 * f - D * dp * f, P_ + N[k] * a1 * f - D * dp * f, P_ + N[k] * a1 * f + D * dp * f, P_ + N[k] * a0 * f + D * dp * f]
            q = np.array(q) + r.normal(0, 0.10, (8, 3))
            if i == m - 2: q[4:] = q[:4] + (q[4:] - q[:4]) * r.uniform(0.2, 1.0, (4, 1))
            v = np.dot(np.cross(q[1] - q[0], q[3] - q[0]), q[4] - q[0]); pt.hexa(p, q if v > 0 else q[[0, 3, 2, 1, 4, 7, 6, 5]], 'stone_ruin', 0.2, tint=pt.shade(OLD, r, 0.12))
    x, y = base[0], -base[1]; z = lp.level(*base) - 3          # stepped foot
    for k, (a, h) in enumerate(((1.9, 5.0), (1.6, 3.0), (1.32, 2.4))): pt.hexa(p, lk.corners(w0 * a / 2, w0 * a / 2, z, z + h, w0 * a / 2 - 0.3, w0 * a / 2 - 0.3) @ kit.rot(0, 0, math.degrees(math.atan2(e[1], e[0]))).T + (x, y, 0), 'stone_ruin', 0.25, tint=OLD); z += h - 0.05
    return C

def lying(p, x, z, yaw, L, w, bow, seed):
    """A piece of rib that came down in one, half sunk into the slope."""
    r = kit.rng(seed); t = np.linspace(-0.5, 0.5, int(L / 3.2) + 1); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); X = x + (t * L) * c - bow * (1 - 4 * t * t) * s; Z = z + (t * L) * s + bow * (1 - 4 * t * t) * c; Y = np.array([lp.level(a, b) for a, b in zip(X, Z)]); Y = np.convolve(np.pad(Y, 2, 'edge'), np.ones(5) / 5, 'valid') + w * 0.18 + np.linspace(1.5, -1.0, len(t)); C = np.stack([X, -Z, Y], 1)
    for i in range(len(C) - 1):
        a, b = C[i], C[i + 1]; g = r.uniform(0.04, 0.5) if i % 3 == 2 else 0.05; d = (b - a) / np.linalg.norm(b - a); M = np.eye(4); M[:3, :3] = kit.look_along(d); M[:3, 3] = (a + b) / 2 + r.normal(0, 0.15, 3); l = np.linalg.norm(b - a) - g; k = w * (1 - 0.02 * i); pt.hexa(p, lk.corners(l / 2, k / 2, -k * 0.55, k * 0.55) + r.normal(0, 0.10, (8, 3)), 'stone_ruin', 0.2, m=M, tint=pt.shade(OLD, r, 0.12))

def ribs():
    d = np.array([0.93, -0.37]); q = np.array([0.37, 0.93]); tot = 0; J = []
    for name, base, out, a in (('A', (18, 298), d, dict(rise=46, span=30, reach=0.97, w0=6.4, w1=4.6, seed=1)), ('B', (80, 276), -d, dict(rise=46, span=30, reach=0.90, w0=6.4, w1=4.6, seed=2)),
                               ('C', (32, 333), d, dict(rise=44, span=30, reach=0.55, w0=6.4, w1=5.2, seed=3)), ('D', (94, 310), -d, dict(rise=44, span=30, reach=0.86, w0=6.4, w1=4.8, seed=4)), ('E', (148, 176), np.array([-0.2, 0.98]), dict(rise=38, span=26, reach=0.7, w0=5.6, w1=4.4, seed=5))):
        p = part('r', 20 + ord(name)); rib(p, base, out, **a); mist(p, lp.level(*base), 30); tot += p.tris; J.append(p)
    p = part('UND_Ruin_Fallen', 30); lying(p, 64, 322, -38, 30, 5.0, 5, 6); lying(p, 150, 236, 62, 26, 4.6, 5, 7); lying(p, -46, 312, 14, 34, 5.0, 6, 8); r = kit.rng(12)
    for _ in range(46):
        c = [(58, 306), (76, 326), (36, 312), (150, 214), (-46, 312)][int(r.integers(5))]; x, z = np.array(c) + r.normal(0, 9, 2); s = r.uniform(1.2, 3.6); p.block((s * 1.4, s, s * 0.8), (x, -z, lp.level(x, z) - s * 0.2), tuple(r.uniform(-25, 25, 2)) + (r.uniform(0, 360),), 'stone_ruin', bevel=0.18, jitter=0.2, single=True, tint=pt.shade(OLD, r))
    mist(p, None, 12); [p.merge(q_, vary=False) for q_ in J]; p.build(); tot = 0; print('ribs', tot + p.tris)

T0 = time.time(); wall(); ribs(); kit.finish(dist=6.0, rays=32); kit.export('undercity/land_ruins.glb'); print(round(time.time() - T0, 1), 's')
