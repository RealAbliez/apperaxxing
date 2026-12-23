"""Everything that hangs or drifts: roots, giant chains with their anchors, floating rocks.
python blender/islands/hanging.py [roots|chains|rocks ...] -> public/assets/islands/{roots,rootlets,chain,rocks}.glb and src/modules/islands/placement.json
Rays against the finished cliffs decide where a root leaves the rock and where a chain is anchored."""
import json, math, os, sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, numpy as np, trimesh
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import grass, kit, look, mesh, preview, strata
from kit import noise
from mesh import smooth
from rock import Rock, dirv
from hero_shape import coast, lawn_coast, top_height, lip_amount
R0 = kit.ROOT; LY = preview.LAYOUT; OUT = R0 + '/src/modules/islands/placement.json'; place = json.load(open(OUT)) if os.path.exists(OUT) else {}
what = sys.argv[1:] or ['roots', 'vines', 'chains', 'rocks']; g = kit.rng(21); unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)

def tris(path, at):  # raw GLB (y up) -> Blender axes relative to the hero anchor, rock only
    out = []; sc = trimesh.load(f'{R0}/.build/islands/{path}.glb')
    for n in sc.graph.nodes_geometry:
        if 'COL' in n or 'Turf' in n or 'urf' in n: continue
        M, k = sc.graph[n]; m = sc.geometry[k]; V = m.vertices @ M[:3, :3].T + M[:3, 3] + np.array(at) - [0, 300, 0]; out.append(np.c_[V[:, 0], -V[:, 2], V[:, 1]][m.faces])
    return np.concatenate(out).astype(np.float32)
pos = {i['id']: i['pos'] for i in LY['islands']}; rock = [tris('hero', (0, 300, 0)), tris('hero_south', (0, 300, 0))]; sc = EmbreeScene(); TriangleMesh(sc, np.concatenate(rock)); every = EmbreeScene(); TriangleMesh(every, np.concatenate(rock + [tris(i, pos[i]) for i in ('abbey', 'sundered')]))
def cast(P, D, s=sc): return s.run(np.atleast_2d(P).astype(np.float32), np.atleast_2d(D).astype(np.float32), query='DISTANCE')
AX = np.array([2.0, 6.0])

def surface(az, z):
    """Cliff surface in direction az (degrees, Blender) at height z: distance from the axis."""
    d = dirv(az); h = cast(np.r_[AX + d * 200, z], np.r_[-d, 0])[0]; return 200 - h if h < 200 else 0.0

def hug(P, R, off=0.75):
    """Moves a path outwards until it lies on the rock instead of in it."""
    P = P.copy()
    for _ in range(3):
        d = P[:, :2] - AX; r = np.linalg.norm(d, axis=1); d /= r[:, None]; h = cast(np.c_[AX + d * 200, P[:, 2]], np.c_[-d, 0 * r]); s = np.where(h < 200, 200 - h, 0) + R * off; push = np.maximum(s - r, 0); push *= smooth(1.5, 13, P[0, 2] - P[:, 2]); push = np.convolve(np.pad(np.maximum.reduce([push, np.r_[push[1:], 0] * 0.8, np.r_[0, push[:-1]] * 0.8]), 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'); P[:, :2] += d * push[:, None]
    return P

def comes_out(Q, rad):
    """Index of the first point of a root that lies outside the rock."""
    for k in range(len(Q) - 4):
        q = Q[k]; az = math.degrees(math.atan2(*(q[:2] - AX)[::-1]))
        if np.linalg.norm(q[:2] - AX) > surface(az, q[2]) - 0.1 * rad[k]: return k
    return 2

def claws(root, Q, rad, r0, k0):
    """Thin arms that leave a big root at the crack and creep down and sideways over the rock, always into the deepest crevice, until they sink into it."""
    for j, (up, length) in enumerate(((-58, 9.0), (-124, 11.0), (-18, 6.5), (196, 7.5))):
        if g.random() < 0.28: continue
        length *= (0.6 + 0.4 * r0) * g.uniform(0.6, 1.4); start = Q[k0]; r1 = r0 * g.uniform(0.20, 0.36) + 0.03; e = math.radians(up + g.uniform(-16, 16)); n = 16; az, z = math.degrees(math.atan2(*(start[:2] - AX)[::-1])), start[2]; R = np.linalg.norm(start[:2] - AX); st = length / (n - 1); low = Q[min(k0 + 1, len(Q) - 3)]; pts = [Q[k0], 0.5 * Q[k0] + 0.5 * low]; az += math.degrees(0.5 * r0 * math.cos(e) / max(R, 8)); R = surface(az, z) or R
        for i in range(1, n):
            f = i / (n - 1); best = None
            for turn in (-0.75, -0.35, 0.0, 0.35, 0.75):   # look around: the deepest way that does not turn back wins
                e2 = e + turn + g.normal(0, 0.1); az2 = az + math.degrees(st * math.cos(e2) / max(R, 8)); z2 = z + st * math.sin(e2); s2 = surface(az2, z2)
                if z2 > -1.5 or s2 < R - 1.6 * st or s2 > R + 1.6 * st: continue
                cost = (s2 - R) + 0.30 * abs(turn) * st + 0.5 * st * max(math.sin(e2), -0.1)
                if best is None or cost < best[0]: best = (cost, e2, az2, z2, s2)
            if best is None: break
            _, e, az, z, R = best; pts.append(np.r_[AX + dirv(az) * (R + (r1 * (1 - f) ** 0.7 + 0.03) * 0.35), z])
        if len(pts) < 6: continue
        d = pts[-1] - pts[-2]; pts += [pts[-1] + d * 0.7 - np.r_[dirv(az), 0] * 0.4, pts[-1] + d * 1.1 - np.r_[dirv(az), 0] * 1.0]; P = np.array(pts); P[1:-1] = P[1:-1] * 0.5 + (P[:-2] + P[2:]) * 0.25; f = np.linspace(0, 1, len(P)); root(P, r1 * np.interp(f, [0, 0.15, 1], [1.2, 1.0, 0.15]), 6, (0.94, 0.86, 0.80)); free.append((P, r1 * (1 - f) + 0.05, KEY[0]))

def crack_stones():
    """Split rock that holds a root: two slabs left and right, a third one above. x = along the cliff, y = out of it, for a root of 1 m."""
    out = []
    for v in range(2):
        o = Rock((-6, -4, -8), (6, 4, 8), 0.2, seed=140 + v, beds=(2, 5)); m = 1 if v else -1
        o.blade((-2.3 * m, -1.0, 3.4), (-1.75 * m, -1.1, -4.2), 90 + 24 * m, 3.0, 3.4, point=0.5, thin=0.5, breaks=0.7, chips=1.6); o.blade((2.5 * m, -1.1, 2.0), (1.9 * m, -1.0, -5.6), 90 - 28 * m, 3.2, 3.2, point=0.4, thin=0.5, breaks=0.7, chips=1.6); o.blade((0.6 * m, -1.2, 6.2), (0.1 * m, -1.0, 1.9), 90 + 8 * m, 3.4, 3.0, point=0.8, thin=0.8, breaks=0.6, chips=1.6, cut=[14 * m]); o.commit(); out.append(mesh.reduce(o, 260, 0.14, angle=42.0, islands=True))
    return out

if 'roots' in what:
    # (azimuth: -90 = south, -180 = west), start depth, length, thickness, partner
    LIST = [(-101, 5, 46, .78, 1), (-84.5, 13, 168, 1.2, 1), (-92, 7.5, 40, .36, 0), (-61.5, 8, 62, .50, 1), (-54, 15, 38, .34, 0), (-40, 7.5, 66, .48, 1), (-124, 14, 78, .85, 1), (-140, 8, 50, .5, 0), (-158, 10, 66, .6, 1), (178, 9, 44, .5, 0), (152, 12, 72, .6, 1), (-12, 9, 60, .55, 0), (28, 10, 70, .6, 1), (70, 9, 52, .5, 0), (112, 11, 62, .6, 0)]; KEY = ['South']
    kit.reset(); parts = {}; free = []; stones = crack_stones(); collar = []
    for i, (az, d0, ln, r0, pair) in enumerate(LIST):
        n = max(int(ln / 2.6), 14); s = np.linspace(0, 1, n); a = az + 5 * noise(np.c_[s * 1.7, s * 0 + i, s * 0], 3) + 3 * noise(np.c_[s * 5, s * 0 + i, s * 0], 4); r = min(surface(a[0], -d0 + q) for q in (0, 1.0, -1.5)); z = -d0 + 1.0 - ln * np.maximum(s - 0.03, 0) ** 1.04; out = r - (3.2 * r0 + 1.5) + (3.2 * r0 + 2.4) * smooth(0, 14 / ln, s); D = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a))], 1); P = np.c_[AX + D * out[:, None] * (1 - 0.10 * s)[:, None], z]
        rad0 = r0 * (1 - s) ** 0.62 + 0.07; rad = rad0; Q = hug(P, rad); Q[2:] += np.c_[noise(np.c_[z[2:] / 9, 0 * z[2:] + i, 0 * z[2:]], 8), noise(np.c_[z[2:] / 9, 0 * z[2:] + i, 0 * z[2:]], 9), 0 * z[2:]] * 0.8; Q = hug(kit.smooth_path(Q[:: 2] if n > 20 else Q, 3), np.interp(np.linspace(0, 1, len(kit.smooth_path(Q[:: 2] if n > 20 else Q, 3))), s, rad)); m = len(Q); t = np.linspace(0, 1, m); rad = np.interp(t, s, rad)
        key = 'South' if -125 < az < -30 else 'North' if az > 20 and az < 160 else 'West' if az < -100 or az > 100 else 'East'; KEY[0] = key; p = parts.setdefault(key, kit.Part('ISL_Roots_' + key, seed=30 + len(parts)))
        def root(Q, rad, seg, col): c = np.repeat((np.array(col)[None] * (1 - 0.28 * np.linspace(0, 1, len(Q))[:, None]) * (0.90 + 0.18 * g.random((len(Q), 1)))), seg, 0); p.tube(Q, rad, 'bark', seg=seg, vtint=np.clip(c, 0, 1), wear=np.repeat(0.30 * smooth(0.30, 0.0, np.linspace(0, 1, len(Q))) + 0.05, seg))
        k0 = max(comes_out(Q, rad), 1); q = Q[k0]; O = dirv(math.degrees(math.atan2(*(q[:2] - AX)[::-1]))); sr = surface(math.degrees(math.atan2(O[1], O[0])), q[2]); q = np.r_[AX + O * ((sr or np.linalg.norm(q[:2] - AX)) + 0.2 * r0), q[2]]   # above this point the root turns into the cliff like a knee
        Q = np.vstack([q + np.r_[-O * (3.2 * r0 + 0.8), 0.9 * r0], q + np.r_[-O * (1.7 * r0 + 0.3), 0.75 * r0], q + np.r_[-O * 0.5 * r0, 0.35 * r0], 0.5 * q + 0.5 * Q[k0 + 1] - [0, 0, 0.1], Q[k0 + 1:]]); rad = np.r_[rad[k0], rad[k0], rad[k0], rad[k0], rad[k0 + 1:]]; k0 = 2; m = len(Q); t = np.linspace(0, 1, m); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; rad = rad * (1 + 0.30 * np.exp(-((u - u[k0] - 1.5) / (2.6 + r0)) ** 2)); q0 = Q[k0]; az0 = math.degrees(math.atan2(*(q0[:2] - AX)[::-1])); V, T, G = stones[i % 2]; k = 0.75 * r0 + 0.25; O = dirv(az0); X = np.array([O[1], -O[0]]); sr = max(np.median([surface(az0 + x, q0[2] + y) for x in (-2, 0, 2) for y in (-2, 1)]), surface(az0, q0[2]) - 0.8) + 0.35
        W = V * k * g.uniform(0.9, 1.12); W = np.c_[AX + O * sr + W[:, :1] * X + W[:, 1:2] * O, W[:, 2] + q0[2]]; collar.append((W, T[:, ::-1] if np.cross(np.r_[X, 0], np.r_[O, 0])[2] < 0 else T, G))
        root(Q, rad, 9, (1.0, 0.94, 0.90)); free.append((Q, rad, key))
        claws(root, Q, rad, r0, k0)
        T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [1.0, 0.2, 0]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A)
        for j in range(1 + pair):  # partners wind around the first one and leave it near the end
            k = int(m * (0.93 if j == 0 else 0.7)); q = t[:k]; r2 = rad[:k] * (0.55 if j == 0 else 0.40); ph = j * 2.6 + 6.283 * q * ln / (17 + 6 * j); gap = (rad[:k] * 0.8 + r2 * 0.75) + 2.6 * smooth(0.62, 1.0, q / q[-1]) ** 2 * (1 + 0.5 * j); W = Q[:k] + A[:k] * (np.cos(ph) * gap)[:, None] + B[:k] * (np.sin(ph) * gap)[:, None]; root(W, r2 * (1 - 0.75 * smooth(0.5, 1, q / q[-1])), 7, (0.92, 0.90, 0.92) if j else (0.98, 0.86, 0.78)); free.append((W, r2, key))
    # roots that hold on to the ledges of the hanging points: each follows the rock downwards, bridges the clefts and ends in a crevice
    p = parts['South']; KEY[0] = 'South'; lone = EmbreeScene(); TriangleMesh(lone, rock[0])
    for ax0, ax1, a0, a1, z0, z1, r in (((7.0, 0.0), (9.0, -8.0), 150, 196, -66, -148, 0.62), ((7.0, 0.0), (9.0, -8.0), 236, 206, -58, -126, 0.50), ((7.0, 0.0), (9.0, -8.0), 118, 170, -82, -136, 0.34), ((7.0, 0.0), (9.0, -8.0), 262, 300, -70, -120, 0.42), ((7.0, 0.0), (9.0, -8.0), 185, 232, -96, -160, 0.30), ((-49.0, -3.0), (-53.0, -8.0), 250, 292, -52, -108, 0.46), ((-49.0, -3.0), (-53.0, -8.0), 320, 278, -58, -94, 0.34), ((54.0, 4.0), (58.0, 0.0), 232, 262, -46, -88, 0.44)):
        FAR0 = 24.0 if ax0[0] > 0 and ax0[0] < 20 else 18.0; n = int((z0 - z1) / 1.7); f = np.linspace(0, 1, n); a = a0 + (a1 - a0) * f + 13 * noise(np.c_[f * 3.1, f * 0 + a0, f * 0], 5) + 5 * noise(np.c_[f * 9, f * 0 + a0, f * 0], 6); z = z0 + (z1 - z0) * f; C = np.array(ax0) + (np.array(ax1) - ax0) * f[:, None]; D = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a))], 1); rad = r * (1 - f) ** 0.6 + 0.06
        h = lone.run(np.c_[C + D * FAR0, z].astype(np.float32), np.c_[-D, 0 * f].astype(np.float32), query='DISTANCE'); R = np.where(h < FAR0 - 1, FAR0 - h, np.nan); ok = np.isfinite(R)
        if ok.sum() < 8: continue
        R = np.interp(np.arange(n), np.nonzero(ok)[0], R[ok]); leap = np.nonzero((np.abs(np.diff(R)) > 4.5) | (R[1:] > FAR0 - 2.5) | ~ok[1:])[0]; leap = leap[leap > 2]; n2 = int(leap[0]) + 1 if len(leap) else n   # it never jumps over to the next point
        if n2 < 9: continue
        f, a, z, C, D, R = f[:n2], a[:n2], z[:n2], C[:n2], D[:n2], R[:n2]; n = n2; rad = r * (1 - np.linspace(0, 1, n)) ** 0.6 + 0.06; w = 3; up = np.array([R[max(0, i - w):i + w + 1].max() for i in range(n)]); R = np.maximum(R, up - 2.2); R = np.convolve(np.pad(R, 1, mode='edge'), [0.22, 0.56, 0.22], 'valid')   # falls behind a ledge by two metres at most: there the root hangs free for a moment
        Q = np.c_[C + D * (R + rad * 0.55)[:, None], z]; Q[0] -= np.r_[D[0] * (2.2 + r), -0.8]; Q[-1] -= np.r_[D[-1] * 0.9, 0]; Q = kit.smooth_path(Q, 2); rad = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, n), rad); root(Q, rad, 7, (1.0, 0.90, 0.82)); free.append((Q, rad * 0.8, 'South'))
        for _ in range(int(3 + r * 7)):   # side arms that run along the ledges
            i = int(g.uniform(0.08, 0.8) * n); m = int(g.integers(5, 10)); aa = a[i] + np.cumsum(np.full(m, g.choice([-1, 1]) * g.uniform(0.7, 1.5) * 57 / max(R[i], 5))); zz = z[i] - np.cumsum(g.uniform(0.2, 1.3, m)); D2 = np.stack([np.cos(np.radians(aa)), np.sin(np.radians(aa))], 1); h = lone.run(np.c_[C[i] + D2 * FAR0, zz].astype(np.float32), np.c_[-D2, 0 * aa].astype(np.float32), query='DISTANCE'); R2 = np.where(h < FAR0 - 1, FAR0 - h, R[i] - 9); jump = np.nonzero(np.abs(np.diff(np.r_[R[i], R2])) > 2.4)[0]; k = jump[0] if len(jump) else m
            if k < 3: continue
            r2 = np.interp(z[i], z[::-1], (r * (1 - f) ** 0.6 + 0.06)[::-1]) * 0.45; P2 = np.vstack([[np.r_[C[i] + D[i] * (R[i] + 0.2), z[i]]], np.c_[C[i] + D2[:k] * (R2[:k, None] + 0.10), zz[:k]]]); P2[-1] -= np.r_[D2[k - 1] * 0.6, 0]; root(kit.smooth_path(P2, 2), r2 * np.linspace(1, 0.25, len(kit.smooth_path(P2, 2))) + 0.03, 5, (0.94, 0.84, 0.78))
    c = kit.Part('ISL_Roots_Cracks', seed=29); [mesh.add(c, V, T, 'rock_cliff', G, None, look.moss(-60, -6, 0.6), facet=strata.tones(V, T, seed=3 + i, lift=0.08)) for i, (V, T, G) in enumerate(collar)]; c.build()
    for p in parts.values(): p.build()
    kit.finish(smooth=40, dist=2.5); kit.export('islands/roots.glb')
    # thin ones: side roots that leave the big ones, and a fringe under the grass lip. Paint.A = sway weight
    kit.reset(); fr = {}
    def thin(key, Q, r0, seg, stiff): p = fr.setdefault(key, kit.Part('ISL_Rootlets_' + key, seed=40 + len(fr))); n = len(Q); t = np.linspace(0, 1, n); L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); w = smooth(0.35, 1.0, t) * min(1, L / 14) * stiff; p.tube(Q, r0 * (1 - t) ** 0.7 + 0.06, 'bark', seg=seg, caps=False, vtint=np.repeat(np.ones((n, 3)) * g.uniform(0.7, 1.0) * [1.0, 0.92, 0.86], seg, 0), wear=np.repeat(w, seg), rnd=g.random())
    for Q, rad, key in free:
        for _ in range(int(4 + len(Q) / 7)):
            i = int(g.uniform(0.12, 0.9) * len(Q)); L = g.uniform(3, 14) * (0.5 + 0.8 * rad[i]); a = g.uniform(0, 6.283); t = np.linspace(0, 1, 8)[:, None]; d = np.array([math.cos(a), math.sin(a), 0]); thin(key, Q[i] + d * (rad[i] * 0.6 + 1.5 * L ** 0.4 * np.sin(np.minimum(t * 1.7, 1.57))) - [0, 0, 1] * t ** 1.5 * L + 0.3 * np.c_[np.sin(t * 7 + a), np.cos(t * 6 + a), 0 * t] * t, 0.09 + 0.10 * min(rad[i], 1), 3, 0.9)
    s = 0.0
    while s < lawn_coast.n:
        q, o = lawn_coast.at(s, 1.0); az = math.degrees(math.atan2(*(q - AX)[::-1])); s += g.exponential(1.9) if -178 < az < -10 else g.exponential(6)
        if lip_amount(np.array([[*q, 0]]))[0] < 0.7: continue
        for _ in range(g.integers(1, 4)):
            L = g.uniform(0.6, 1.7) if (h := g.random()) < 0.5 else g.uniform(1.7, 3.2) if h < 0.85 else g.uniform(3.5, 6.0); d = np.r_[dirv(o + g.uniform(-40, 40)), 0]; q2 = q + dirv(o + 90) * g.uniform(-0.8, 0.8); z0 = float(top_height(q2[:1], q2[1:2])[0]) - 0.95; t = np.linspace(0, 1, 6)[:, None]; a = g.uniform(0, 6)
            thin('West' if az < -115 or az > 135 else 'South' if az < -35 else 'East', np.r_[q2, z0] + d * (-0.9 + 1.25 * np.minimum(t * 3, 1) - 0.25 * t) - [0, 0, 1] * t ** 1.15 * L + 0.17 * np.c_[np.sin(t * 5 + a), np.cos(t * 7 + a), 0 * t] * t * L ** 0.6, g.uniform(0.06, 0.10) + 0.012 * L, 3, 0.8)
    for p in fr.values(): p.build()
    kit.finish(smooth=80, dist=1.5); kit.export('islands/rootlets.glb')

if 'vines' in what:   # five or six curtains of leaves: from the lip, longest in the middle of each group
    kit.reset(); leaf, stem = kit.Part('ISL_Vines_Grass', seed=70), kit.Part('ISL_Vines_Stem_Grass', seed=71); g = kit.rng(77)
    for gx, gz, width, n, long in ((35.5, 71.5, 6.0, 15, 12.0), (56, 65, 9.0, 20, 13.0), (72, 44, 7.0, 10, 11.0), (12.8, 76.5, 4.0, 9, 9.0), (-3.6, 80, 4.0, 9, 7.0), (-49, 65, 8.0, 14, 12.0), (-83, 26, 7.0, 8, 11.0), (83, 22, 6.0, 8, 10.0)):
        s0 = lawn_coast.find(gx, gz)
        for j in range(n):
            f = g.uniform(-1, 1); q, o = lawn_coast.at(s0 + f * width / 2, 1.0); O = np.r_[dirv(o), 0]; X = np.r_[dirv(o + 90), 0]; z0 = float(top_height(q[:1], q[1:2])[0]); L = max(2.6, long * (1 - 0.75 * abs(f)) * g.uniform(0.45, 1.05)); m = max(8, int(L * 1.1)); t = np.linspace(0, 1, m); a = g.uniform(0, 6)
            y = np.r_[np.array([-0.40, -0.12, -0.02]), -0.5 - (L - 0.5) * np.linspace(0, 1, m) ** 1.05]; r = np.r_[np.array([-0.5, 0.0, 0.45]), 0.95 + 0.10 * np.sin(t * 4 + a) - 0.35 * t]; x = np.r_[0, 0, 0, 0.22 * L ** 0.5 * np.sin(t * 3.3 + a) * t]; P = np.r_[q, z0] + O * r[:, None] + X * x[:, None] + [0, 0, 1] * y[:, None]
            for k in range(3, len(P)):   # it lies on the rock where that sticks out and hangs free below an overhang
                hit = cast(P[k] + O * 7, -O)[0]; front = 7 - hit + 0.22 if hit < 9 else -9; shift = max(front, (r[k - 1] - 0.22 * (y[k - 1] - y[k])) - r[k], 0.0); r[k] += shift; P[k] = P[k] + O * shift
            P[3:-1] = P[3:-1] * 0.6 + (P[2:-2] + P[4:]) * 0.2
            grass.vine(leaf, stem, P, size=g.uniform(0.50, 0.72), per=11, wide=0.62, seed=700 + j * 13 + int(gx + 100), out=O)
    st = stem.build(); kit.finish([st], smooth=80, dist=1.0); grass.build(leaf); kit.export('islands/vines.glb')

if 'chains' in what:
    kit.reset()
    # one link: long axis = Blender z. Bar 0.9 m, worn thin and flat where the neighbours pull
    a, b, r = 2.75 - 0.45, 1.7 - 0.45, 0.45; h = a - b; an = np.linspace(-math.pi / 2, math.pi / 2, 8); arc = np.stack([np.cos(an) * b, np.sin(an) * b], 1)
    c = np.vstack([[(b, -h), (b, -h * 0.33), (b, h * 0.33)], np.stack([np.cos(x := np.linspace(0, math.pi, 8)) * b, h + np.sin(x) * b], 1), [(-b, h * 0.33), (-b, -h * 0.33)], np.stack([-np.cos(x) * b, -h - np.sin(x) * b], 1)[:-1]]); c = np.vstack([c, c[:1]]); nseg = 8
    for name, seed, col in (('ISL_ChainLink_A', 1, (1.0, 0.80, 0.66)), ('ISL_ChainLink_B', 2, (0.80, 0.90, 0.88))):
        p = kit.Part(name, seed=seed); path = np.c_[c[:, 0], 0 * c[:, 0], c[:, 1]]; end = smooth(h * 0.9, a, np.abs(path[:, 2])); rad = r * (1.03 - 0.12 * end) * (1 + 0.035 * noise(path * 1.7, seed)); rad[-1] = rad[0]; q = np.repeat(path, nseg, 0); n1 = noise(q * 0.8, seed + 5); streak = smooth(0.0, 0.5, n1)[:, None]; tint = np.clip(np.array(col) * (1 - streak) + streak * (np.array([0.55, 0.55, 0.62]) if seed == 1 else np.array([0.62, 1.0, 0.92])), 0, 1)
        p.tube(path, rad, 'metal_rust' if seed == 1 else 'metal_dark', seg=nseg, caps=False, vtint=tint, edge=np.tile(np.where(np.arange(nseg) % 2 == 0, 0.55, 0.0), len(path)))
        def worn(v):  # flat inside the bends, a little hammered everywhere
            v = v.copy(); inner = (np.abs(v[:, 2]) < a - 0.05) & (np.abs(v[:, 2]) > h) & (np.abs(v[:, 0]) < 1.1); v[inner, 2] -= np.sign(v[inner, 2]) * 0.0; return v + 0.03 * np.stack([noise(v * 1.4, 7 + k) for k in range(3)], 1)
        p.deform(worn); p.build()
    # head: iron plate with a ring, pull direction = Blender -z
    p = kit.Part('ISL_ChainHead', seed=3); poly = [(math.cos(t) * 3.1 * (1.0 if k % 2 else 1.12), math.sin(t) * 3.1 * (1.0 if k % 2 else 1.12)) for k, t in enumerate(np.arange(8) / 8 * 6.283 + 0.2)]
    p.prism(poly, 0.7, 'metal_dark', r=(-90, 0, 0), bevel=0.09, tint=(1.0, 0.82, 0.7), wear=0.3); p.lathe([(0, -1.5), (1.25, -1.4), (1.5, -0.7), (1.7, -0.1), (1.7, 0.4), (0, 0.4)], mat='metal_dark', seg=12, bevel=0.08, tint=(1.0, 0.85, 0.75))
    for t in np.arange(8) / 8 * 6.283: p.lathe([(0, -0.62), (0.26, -0.55), (0.34, -0.3), (0.34, 0.2), (0, 0.2)], (math.cos(t) * 2.45, math.sin(t) * 2.45, -0.25), 'metal_dark', seg=8, bevel=0.05, tint=(1.0, 0.7, 0.55))
    t = np.linspace(0, 6.2832, 21); p.tube(np.c_[0 * t, np.cos(t) * 1.35, np.sin(t) * 1.35 - 2.3], 0.42, 'metal_dark', seg=8, caps=False, tint=(1.0, 0.8, 0.66)); p.build()
    # rock collar around the plate, so that it is driven in and not glued on
    o = Rock((-8, -8, -2.5), (8, 8, 24), 0.22, seed=77, beds=(2, 6)); [o.blade((math.cos(t) * 2.6, math.sin(t) * 2.6, 22), (math.cos(t) * 2.5, math.sin(t) * 2.5, z), math.degrees(t), w, 5.5, point=0.8, thin=0.8, breaks=0.6, chips=1.5, cut=[12, -8]) for t, z, w in ((0.2, 0.2, 7), (2.2, -0.9, 6), (3.9, 0.5, 8), (5.3, -0.3, 5))]; o.commit(); V, T, G = mesh.reduce(o, 1700, 0.16, islands=True); q = kit.Part('ISL_ChainCollar', seed=4); mesh.add(q, V, T, 'rock_cliff', G, lambda P, N: np.ones((len(P), 3)) * [0.84, 0.82, 0.9]); q.build()
    # foot: a carved old-kingdom block with an iron ring. Pull direction = Blender (0, -0.25, 1) roughly; stands at the origin
    p = kit.Part('ISL_ChainFoot', seed=5); p.block((10.5, 10.0, 2.6), (0, 0, -1.2), (0, 0, 3), 'stone_ruin', bevel=0.16, jitter=0.12, wear=0.5); p.block((8.3, 7.9, 2.3), (0.1, 0.1, 1.35), (0, 0, -4), 'stone_ruin', bevel=0.16, jitter=0.10, wear=0.25); p.block((6.2, 6.0, 2.0), (0, 0, 3.6), (1.5, -2, 5), 'stone_ruin', bevel=0.2, jitter=0.12, taper=(0.86, 0.86), wear=0.15)
    for x in (-1, 1):
        for y in (-1, 1): p.block((1.6, 1.6, 3.6), (x * 3.7, y * 3.5, 1.3), (g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(-8, 8)), 'stone_ruin', bevel=0.14, jitter=0.1, taper=(0.75, 0.75), wear=0.3)
    p.lathe([(0, -0.3), (2.1, -0.3), (2.1, 0.2), (1.5, 0.35), (1.2, 0.9), (0, 1.0)], (0, 0, 5.65), 'metal_dark', seg=12, bevel=0.08, tint=(1.0, 0.78, 0.62)); p.tube(np.c_[0 * t, np.cos(t) * 1.35, np.sin(t) * 1.35 + 7.3], 0.42, 'metal_dark', seg=8, caps=False, tint=(1.0, 0.8, 0.66)); p.build(); kit.finish(dist=4); kit.export('islands/chain.glb')
    place['chains'] = []; Y = np.array([0, 1.0, 0])
    for ch in LY['chains']:  # three.js metres
        A = np.array(ch['from'], float) + [0, 8.6, 0]; B = np.array(ch['to'], float); d = unit(B - A); q = A + d * (np.linalg.norm(B - A) - 25); bl = lambda v: np.array([v[0], -v[2], v[1]]); hit = cast(bl(q - [0, 300, 0]), bl(d), every)[0]
        moved = hit > 80
        if hit > 80:   # the rock is not where the layout expects it: aim at the nearest place where there is some
            for ox, oz in sorted(((x, z) for x in range(-24, 25, 3) for z in range(-24, 25, 3)), key=lambda o: math.hypot(*o)):
                B2 = B + [ox, 0, oz]; d2 = unit(B2 - A); q2 = A + d2 * (np.linalg.norm(B2 - A) - 25); h2 = cast(bl(q2 - [0, 300, 0]), bl(d2), every)[0]
                if h2 < 45 and 5 < cast(bl(q2 + d2 * (h2 + 0.3) - [0, 300, 0]), bl(d2), every)[0] < 80: B, d, q, hit = B2, d2, q2, h2; print('chain moved by', ox, oz); break
        for _ in range(8):  # thin blades do not carry a chain: go on until there is solid rock behind the plate
            if hit > 80: break
            deep = cast(bl(q + d * (hit + 0.3) - [0, 300, 0]), bl(d), every)[0]
            if deep > (3 if moved else 9): break
            more = cast(bl(q + d * (hit + 0.6 + deep) - [0, 300, 0]), bl(d), every)[0]
            if more > 60: break
            hit += 0.6 + deep + more
        print('chain hits rock after', round(float(hit), 1), 'm (25 = as planned)'); B = q + d * (hit - 0.4) if hit < 80 else B
        d = unit(B - A); L = np.linalg.norm(B - A); down = -Y - d * (-Y @ d); down = unit(down); f = np.linspace(0, 1, 400); C = A + np.outer(f, B - A) + np.outer(np.sin(np.pi * f) * ch['sag'], down); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; end = u[-1] - 3.3; n = int(round(end / 3.7)); W = np.stack([np.interp(np.linspace(0.6, end, n), u, C[:, k]) for k in range(3)], 1); tip = C[-1] - C[-8]
        place['chains'].append(dict(links=np.round(W, 2).tolist(), foot=ch['from'], head=np.round(B, 2).tolist(), pull=np.round(unit(-tip), 4).tolist()))

if 'rocks' in what:
    kit.reset(); caps, blades_of = {}, {}; SH = [(3.2, 2.4, 3.4, 850, 1), (4.2, 2.2, 2.2, 800, 1), (2.2, 2.0, 4.6, 700, 0), (2.6, 1.7, 1.8, 420, 0), (1.7, 1.5, 2.4, 320, 0), (1.9, 1.3, 1.0, 230, 0), (1.2, 1.0, 1.3, 170, 0)]
    for k, (x, y, z, n, cap) in enumerate(SH):  # size about 1..4 m, scaled when placed
        x, y, z = 4 * x, 4 * y, 4 * z; o = Rock((-x * 1.05, -y * 1.05, -z * 1.1), (x * 1.05, y * 1.05, z * 1.15), 0.3, seed=90 + k, beds=(3, 9)); top = 0.32 * z; o.boulder((0, 0, -0.05 * z), (x * 1.0, y * 1.0, z * 0.75), (8, -6, 20 * k), sides=12, round=0.5, k=0.3); m = 3 if k < 3 else 2 if k < 5 else 1
        for j in range(m): a = j * 360 / m + 40 * k; o.blade(np.r_[dirv(a) * 0.20 * x, top * 0.9], np.r_[dirv(a) * 0.10 * x, -z * (0.80 - 0.16 * j)], a, 0.72 * x, 0.56 * x, breaks=0.6, chips=1.5, point=0.6, thin=0.6, cut=[g.choice([-1, 1]) * g.uniform(15, 40)], round=0.45, k=0.3)
        if cap:   # an uneven head: broken teeth of different height instead of a flat lid
            for j, (h, wd) in enumerate(((0.72, 0.60), (0.40, 0.55), (0.18, 0.50), (0.52, 0.32))): a = j * 97 + 50 * k; o.blade(np.r_[dirv(a) * 0.36 * x, h * z], np.r_[dirv(a) * 0.24 * x, -0.5 * z], a + 20, wd * x * 1.1, 0.5 * x, breaks=0.3, chips=1.5, point=0.8, thin=0.8, cut=[g.choice([-1, 1]) * g.uniform(22, 42)], round=0.45, k=0.3)
        o.commit()
        if not cap: o.plane((0.25, 0.1, 1), top * 1.15)
        V, T, G = mesh.reduce(o, n, 0.40); V = V / 4; x, y, z = x / 4, y / 4, z / 4; p = kit.Part(f'ISL_Rock_{"ABCDEFG"[k]}', seed=50 + k); zt = V[:, 2].max()
        def drape(P): a = np.arctan2(P[:, 1], P[:, 0]); return zt - z * (0.28 + 0.42 * smooth(-0.35, 0.6, noise(np.c_[np.cos(a) * 1.3, np.sin(a) * 1.3, 0 * a + k], 6)) + 0.16 * noise(np.c_[np.cos(a) * 4, np.sin(a) * 4, 0 * a], 7))   # how far down the moss hangs on this side
        mesh.add(p, V, T, 'rock_cliff', G, None, (lambda P, N: 0.95 * smooth(-0.15, 0.35, P[:, 2] - drape(P)) * (N[:, 2] > -0.5)) if cap else (lambda P, N: 0.8 * smooth(0.5, 0.9, N[:, 2])), facet=strata.tones(V, T, seed=k, lift=0.05, small=0.3))
        if cap:   # moss and grass that hang from the rims in locks of different length
            FN = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ar = np.linalg.norm(FN, axis=1); FN /= ar[:, None] + 1e-12; c = V[T].mean(1); w = kit.Part(f'ISL_Rock_{"ABCDEFG"[k]}_Grass', seed=60 + k)
            for ok, cnt, hang in (((c[:, 2] > drape(c)) & (np.abs(FN[:, 2]) < 0.55), 150, True), ((c[:, 2] > drape(c)) & (FN[:, 2] > 0.6), 46, False)):
                pr = ar * ok; i = g.choice(len(T), cnt, p=pr / pr.sum()); bc = g.dirichlet((1, 1, 1), cnt); B = np.einsum('ij,ijk->ik', bc, V[T[i]]); N = FN[i]; m5 = 4; r = np.repeat(np.arange(cnt), m5); xx = g.uniform(-1, 1, len(r)); side = np.cross(N[r], [0, 0, 1.0]); side /= np.linalg.norm(side, axis=1)[:, None] + 1e-6; C = grass.GREEN[g.choice(4, cnt, p=[.35, .25, .2, .2])][r] * g.uniform(0.62, 0.95, (len(r), 1))
                if hang: grass.blades(w, B[r] + side * (xx * 0.12)[:, None] + N[r] * 0.02, side * (0.25 * xx)[:, None] - [0, 0, 1] + N[r] * 0.12, (g.uniform(0.25, 0.95, cnt)[r]) * (1 - 0.4 * np.abs(xx)), g.uniform(0.09, 0.16, len(r)), N[r], N[r] + [0, 0, 0.6], C * 0.75, C, 0.06, -side * (0.08 * xx)[:, None], 0.2, 'flat')
                else: d = np.c_[g.normal(size=(len(r), 2)), np.zeros(len(r))]; grass.blades(w, B[r] - [0, 0, 0.04], [0, 0, 1] + d * 0.45, g.uniform(0.22, 0.5, len(r)), g.uniform(0.06, 0.11, len(r)), d + 1e-3, d * 0.3 + [0, 0, 1.2], C * 0.7, C, 0.1, d * 0.05, 0.6, 'spike')
            blades_of[k] = w
        p.build(); bpy.context.view_layer.update()
    kit.finish(smooth=34, dist=2.0); [grass.build(w) for w in blades_of.values()]; kit.export('islands/rocks.glb')
    # drifts: arcs of tilted rings around an island, the big ones near the cliff, crumbs further out
    L = []; hx, hz = 0.0, -10.0
    def drift(cx, cy, cz, rx, rz, a0, a1, n, big, rise=0.0, spread=1.0):
        for i in range(n):
            f = (i + g.uniform(0.2, 0.8)) / n; a = math.radians(a0 + (a1 - a0) * f); k = 1 + 0.05 * spread * g.normal() + 0.13 * spread * f; s = big * (1 - f) ** 1.3 * g.uniform(0.75, 1.15) + 0.28 + 0.5 * g.random() ** 3; t = int(g.choice(3 if s > 1.6 else 4, p=None)) if s > 1.2 else int(g.integers(3, 7)); L.append([t, cx + math.cos(a) * rx * k, cy + rise * f + g.normal() * 2.2 * spread, cz + math.sin(a) * rz * k, s, g.uniform(0, 360), g.uniform(-13, 13), g.random()])
    # three.js angles: 90 = south, 180 = west
    drift(hx, 283, hz, 101, 90, 128, 96, 11, 2.1, -14); drift(hx, 262, hz, 86, 78, 72, 30, 10, 2.6, -20); drift(hx, 268, hz, 100, 86, 214, 158, 11, 2.7, 16); drift(hx, 236, hz, 60, 62, 128, 60, 11, 2.4, 26, 1.4); drift(hx, 286, hz, 112, 98, 330, 385, 8, 2.2, -10); drift(hx, 252, hz, 80, 74, 300, 245, 7, 2.6, 12)
    drift(-16, 283, 137, 19, 18, 150, 320, 9, 1.0, -8, 1.2); drift(-152, 272, 142, 56, 50, 20, 100, 8, 2.0, -12); drift(-196, 300, -46, 34, 31, 60, 200, 6, 1.4, 10); drift(186, 326, -38, 44, 40, 170, 60, 7, 1.8, -10); drift(128, 246, 176, 48, 44, 200, 290, 7, 1.9, 8)
    seg = [(np.array(b['from'], float), np.array(b['to'], float), b['width']) for b in LY['bridges']]
    ch = [(np.array(c['from'], float), np.array(c['to'], float)) for c in LY['chains']]
    def clear(p, s):
        for A, B in ch:
            u = np.clip((p - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1.1)
            if np.linalg.norm(A + u * (B - A) - p) < 9 + 3 * s: return False
        if abs(p[0] - 24) < 8 + 3 * s and 66 < p[2] < 96: return False  # the waterfall
        for A, B, w in seg:
            u = np.clip((p - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); q = A + u * (B - A) - p
            if math.hypot(q[0], q[2]) < w / 2 + 2 + 3 * s and -4 < -q[1] < 14: return False
        P = np.array([p[0], -p[2], p[1] - 300]); D = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.0]]); h = cast(np.repeat(P[None], 6, 0), D, every); return (h < 3.2 * s + 1).sum() == 0 and all(np.linalg.norm(p - np.array(c['pos'])) > 9 + 4 * s for c in LY['cameras'].values())
    c = LY['cameras']['s_down']; cp = np.array(c['pos'], float); cf = unit(np.array(c['look']) - cp); cr = unit(np.cross(cf, [0, 1, 0])); cu = np.cross(cr, cf); tt = math.tan(math.radians(c['fov'] / 2))
    def corner(q): d = np.array(q[1:4]) - cp; z = d @ cf; return z > 1 and -1.05 < d @ cr / z / tt * 9 / 16 < -0.72 and -1.1 < d @ cu / z / tt < -0.2 and q[4] > 0.6   # lower left of s_down: two are enough
    L = [q for q in L if clear(np.array(q[1:4]), q[4])]; many = sorted([q for q in L if corner(q)], key=lambda q: -q[4]); print('lower left of s_down:', [np.round(q[:5], 1).tolist() for q in many]); L = [q for q in L if not any(q is m for m in many[2:])]
    place['rocks'] = [np.round(q, 3).tolist() for q in L]; print('rocks', len(place['rocks']))
json.dump(place, open(OUT, 'w'), separators=(',', ':'))
