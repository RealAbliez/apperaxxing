"""The sculpted hand of the Bearer: a right hand, palm to the street (-Y), thumb to +X, 42 m high. Local metres, wrist axis at the origin.

    python blender/undercity/land_hand.py [voxel] [stage]     clay pictures only, into shots/tmp/landmarks/hand/
land_bearer.py imports hand() and builds the final model from it.
"""
import math, sys, time
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib'); sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/undercity')
import numpy as np
import kit, sculpt
import land_sdf as ls

# joints of every finger: root, first joint, second joint, tip. Half sizes at the same places: side, pad, back. front = where the pad looks
FINGERS = {
    'little': dict(p=[(-4.75, 0.25, 19.6), (-7.05, -0.1, 28.0), (-8.15, -1.7, 32.3), (-7.75, -4.35, 35.9)], w=[1.75, 1.55, 1.38, 1.02], f=(0.30, -0.95, 0)),
    'ring':   dict(p=[(-1.75, 0.45, 20.8), (-2.75, 1.0, 30.6), (-3.05, -0.75, 36.6), (-2.35, -4.3, 40.7)], w=[1.90, 1.75, 1.55, 1.15], f=(0.12, -1, 0)),
    'middle': dict(p=[(1.65, 0.5, 21.2), (2.25, 1.35, 31.6), (2.85, 0.45, 38.0), (3.25, -2.2, 42.4)], w=[2.00, 1.84, 1.62, 1.20], f=(0.0, -1, 0)),
    'index':  dict(p=[(4.85, 0.3, 20.4), (6.75, 0.95, 29.6), (7.35, 0.2, 34.5), (7.4, -1.6, 38.0)], w=[1.92, 1.78, 1.6, 1.25], f=(-0.14, -1, 0)),
}
THUMB = dict(p=[(3.6, -1.0, 9.6), (7.7, -3.2, 16.6), (10.15, -4.35, 21.9), (11.05, -3.7, 26.5)], w=[2.5, 2.05, 1.85, 1.35], f=(-0.62, -0.78, 0.12))


def limb_path(p, n=30, soft=0.42):
    """Straight bones with a short bend at each joint, not one even arc: that is what makes it a finger and not a tentacle."""
    p = np.asarray(p, float); out = [p[0]]
    for i in range(1, len(p) - 1):
        a, b, c = p[i - 1], p[i], p[i + 1]; k = soft * min(np.linalg.norm(b - a), np.linalg.norm(c - b)) * 0.8; u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        for t in np.linspace(0, 1, 7): out.append((1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t * t * (b + v * k))
    out.append(p[-1]); return kit.resample(np.array(out), np.sum(np.linalg.norm(np.diff(out, axis=0), axis=1)) / n)


def finger(s, d, seed, k_root=1.4, rd=0.13):
    """Pads swell between the creases, knuckles swell on the back, everything tapers to a rounded tip. Each bone has its own planes; they turn into the next bone's at the joint."""
    r = kit.rng(seed); P = limb_path(d['p'], 60); J = [int(np.argmin(np.linalg.norm(P - np.array(q), axis=1))) for q in d['p']]; J[0], J[-1] = 0, len(P) - 1; n = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = np.interp(L, L[J], d['w']); I = np.arange(n)
    pad, back, side = np.ones(n), np.ones(n), np.ones(n)
    for q, (a, b) in enumerate(zip(J[:-1], J[1:])):
        t = np.clip((I - a) / max(b - a, 1), 0, 1); m = np.where((I >= a) & (I <= b), np.sin(np.pi * t ** (0.8 if q == len(J) - 2 else 1.0)), 0); pad += (0.13 if q == len(J) - 2 else 0.08) * m ** 0.8; back -= 0.06 * m; side -= 0.03 * m
    for j in J[1:-1]: g = np.exp(-((L - L[j]) / (w[j] * 0.6)) ** 2); pad -= 0.05 * g; back += 0.05 * g; side += 0.04 * g
    e = np.clip((L[-1] - L) / (w[-1] * 1.7), 0, 1); q = np.sqrt(np.clip(1 - (1 - e) ** 2.2, 0.015, 1)); pad *= q; back *= q ** 1.3; side *= q ** 0.85   # rounded end, the pad fuller than the nail side
    ring, cut = np.zeros((n, 8)), np.ones((n, 8)); sets = [(ls.RING + r.uniform(-9, 9, 8), 1 + r.uniform(-0.05, 0.02, 8) - np.array([0, 0.045, 0.0, 0.05, 0, 0.05, 0.0, 0.045])) for _ in J[1:]]
    for i in range(n):
        b = min(max(int(np.searchsorted(J, i, side='right')) - 1, 0), len(sets) - 1); f = 0.0; b2 = b
        if b < len(sets) - 1 and L[J[b + 1]] - L[i] < 0.5: b2, f = b + 1, 0.5 - (L[J[b + 1]] - L[i])
        elif b > 0 and L[i] - L[J[b]] < 0.5: b2, f = b - 1, 0.5 - (L[i] - L[J[b]])
        ring[i] = sets[b][0] * (1 - f) + sets[b2][0] * f; cut[i] = sets[b][1] * (1 - f) + sets[b2][1] * f
    ls.loft(s, P, w * side * 0.97, w * pad * 0.95, w * back * 0.88, front=d['f'], ring=ring, cut=cut, rd=rd, k=k_root); return dict(P=P, J=J, w=w, L=L, f=np.asarray(d['f'], float))


def crease(s, pts, r=0.2, k=0.3, ends=0.35):
    """A fold in the skin: a groove that follows the surface, deep in the middle, running out at both ends."""
    P = kit.resample(kit.smooth_path(pts, 8), 0.4)
    for _ in range(4): e = s.h; g = np.stack([s.value(P + d) - s.value(P - d) for d in np.eye(3) * e], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; P = P - g * s.value(P)[:, None] * 0.9
    t = np.linspace(0, 1, len(P)); f = np.clip(np.minimum(t, 1 - t) / 0.22, 0, 1); s.tube(P + g * (r * 0.35 + (1 - f)[:, None] * r * 0.9), r * (ends + (1 - ends) * f), op='cut', k=k)


def nail(s, f):
    """A flat plate, sunk at its root and sides, its free edge just proud of the fingertip."""
    P, w = f['P'], f['w'][-1]; T, S, N = ls.frames(P, f['f']); L = f['L']; i = int(np.searchsorted(L, L[-1] - 1.75 * w)); t = P[-3] - P[i]; t /= np.linalg.norm(t); sd = S[i]; nb = -np.cross(sd, t); nb /= np.linalg.norm(nb); M = np.stack([sd, nb, t], 1)   # local x = side, y = out of the back, z = to the tip
    o = P[i] + nb * 0; h = -s.value(o[None])[0]; e = 0.0
    while s.value((o + nb * e)[None])[0] < 0: e += 0.05
    at = o + nb * (e - 0.10) + t * 0.25 * w; q = lambda a, b, c: at + M @ np.array([a, b, c])
    ls.slab_m(s, q(0, 0.75, 0.25 * w), (2.6 * w, 1.5, 3.1 * w), M, op='cut', k=0.1)
    u = np.linspace(-1, 1, 15); s.tube([q(1.0 * w * 0.86 * math.sin(a * 1.75), 0.03, -0.75 * w * math.cos(a * 1.1) + 0.1 * w) for a in u], 0.13, op='cut', k=0.05)
    ls.slab_m(s, q(0, 0.0, 0.12 * w), (1.4 * w, 0.26, 1.62 * w), M, taper=(0.86, 0.9), round=0.12, k=0.03)


BREAK = 31.5
def break_index(s, f, keep_top=False):
    """The index finger is broken above its first joint. keep_top leaves the lost piece instead (for the fallen finger)."""
    P = f['P']; j = int(np.argmin(np.abs(P[:, 2] - BREAK))); T, S, N = ls.frames(P, f['f']); c, t = P[j], T[j]; r = kit.rng(5); G = np.zeros(s.D.shape, np.float32) + 1e3; b = sculpt.Sculpt.__new__(sculpt.Sculpt); b.lo, b.h, b.D = s.lo, s.h, G
    for a in range(4):   # overlapping wedges leave a splintered, stepped face
        n = [-t + 0.62 * (S[j] * r.uniform(-1, 1) + N[j] * r.uniform(-1, 1)) for _ in range(4)]; o = c + S[j] * r.uniform(-1.3, 1.3) + N[j] * r.uniform(-1.3, 1.3) + t * r.uniform(-0.3, 0.75); n = np.array(n + [S[j], -S[j], N[j], -N[j], t]); off = np.array([0.0] * 4 + [2.35] * 4 + [14.0]); off[:4] = r.uniform(0.0, 0.25, 4)
        l = np.linalg.norm(n, axis=1); b.convex(n / l[:, None], off + (n / l[:, None]) @ o, (c - 4.2, c + (4.2, 4.2, 12)))
    s.D = np.maximum(s.D, b.D if keep_top else -b.D)


def wear(s, seed=9, chips=64):
    """Two thousand years: long cracks that start where the stone is thin, chips along the ridges, a few lost flakes."""
    ls.crack(s, [(5.9, -1.9, 19.4), (4.6, -3.7, 15.8), (4.5, -4.7, 12.2), (3.2, -4.3, 9.0), (2.4, -3.0, 5.0), (2.9, -2.6, 0.5)], 0.24, 0.55, 1); ls.crack(s, [(-3.4, -1.9, 21.6), (-3.8, -2.4, 18.4), (-4.9, -2.9, 15.0), (-4.3, -3.7, 11.0), (-3.5, -3.0, 6.6)], 0.2, 0.5, 2)
    ls.crack(s, [(3.4, -1.2, 27.6), (2.2, -1.4, 26.2), (1.2, -1.2, 24.6), (0.9, -0.9, 22.6)], 0.17, 0.4, 3, wander=0.2); ls.crack(s, [(-4.2, -0.6, 34.4), (-3.3, -2.0, 33.2), (-2.0, -1.4, 32.2)], 0.16, 0.4, 4, wander=0.18)
    ls.crack(s, [(3.4, 3.3, 20.0), (2.0, 3.6, 16.2), (2.4, 3.6, 11.8), (0.6, 3.4, 7.2), (0.9, 3.2, 1.0)], 0.23, 0.5, 5); ls.crack(s, [(-5.9, 2.0, 18.4), (-4.6, 3.0, 14.8), (-3.2, 3.2, 12.4)], 0.13, 0.4, 6)
    r = kit.rng(seed); V, _ = s.surface(); cav = s.cavity(V, 0.55); ridge = np.nonzero((cav < -0.16) & (V[:, 2] > 0.5))[0]
    for i in r.choice(ridge, min(chips, len(ridge)), replace=False):
        a = r.uniform(0.28, 0.75) * (1.0 if V[i, 2] < 24 else 0.7); g = np.array([s.value((V[i] + d)[None])[0] - s.value((V[i] - d)[None])[0] for d in np.eye(3) * s.h]); g /= np.linalg.norm(g) + 1e-9
        ls.gem(s, V[i] + g * a * 0.55, (a * r.uniform(0.8, 1.6), a, a * r.uniform(0.8, 1.8)), r=r.uniform(-60, 60, 3), planes=9, seed=int(r.integers(1e6)), round=0.02, op='cut', k=0.02)
    for at, rad, rr in (((-6.6, -1.2, 14.6), (1.0, 1.6, 2.3), (0, 12, 0)), ((3.3, 2.9, 9.8), (1.7, 0.8, 2.4), (0, 20, 0)), ((10.9, -5.6, 18.9), (0.9, 0.6, 1.5), (0, -20, 0)), ((-2.6, 2.1, 27.2), (1.1, 0.55, 1.9), (0, 8, 0))): ls.gem(s, at, rad, r=rr, planes=10, seed=int(at[2] * 10), round=0.03, op='cut', k=0.03)
    s.displace(lambda P: 0.05 * sculpt.swell(P, 1.9, 3) + 0.03 * sculpt.swell(P, 0.8, 8), 0.08)


def hand(voxel=0.2, stage=9, log=print, whole=False):
    t0 = time.time(); s = sculpt.Sculpt((-11.5, -8.6, -1.5), (14.2, 6.4, 44.2), voxel=voxel)
    # ---- wrist and back of the hand
    W = kit.smooth_path([(0.6, 0.6, -3), (0.35, 0.5, 3.0), (0.1, 0.35, 8.0), (0.0, 0.3, 12.5), (0.05, 0.35, 17.5), (0.1, 0.4, 21.4)], 6); u = np.linspace(0, 1, len(W)); I = lambda *v: np.interp(u, np.linspace(0, 1, len(v)), v)
    ls.loft(s, W, I(4.6, 4.05, 4.5, 5.5, 6.05, 6.0), I(3.0, 2.75, 2.6, 2.3, 1.6, 1.4), I(3.1, 2.75, 2.75, 2.9, 2.7, 2.2), ring=[90, 60, 30, 2, -28, -60, -92, -120, -152, 178, 150, 120], rd=0.6)
    ls.gem(s, (-3.0, 1.45, 3.6), (1.7, 1.5, 2.6), seed=5, planes=14, k=1.2)                                                      # wrist bone
    s.limb([(-0.6, -1.95, -2), (-0.3, -1.85, 4), (0.2, -1.5, 9.5)], [0.85, 0.8, 0.5], k=1.3); s.limb([(1.9, -1.85, -2), (2.3, -1.75, 4), (3.0, -1.6, 9)], [0.8, 0.7, 0.5], k=1.3)   # two tendons
    # ---- the four rays of the hand, each ends in a knuckle
    for x0, d in zip((-1.7, -0.5, 0.8, 2.1), FINGERS.values()): q = np.array(d['p'][0]); ls.loft(s, kit.smooth_path([(x0, 0.7, 7), (q[0] * 0.72 + x0 * 0.1, 0.75, 14.5), q + (0, 0.15, 1.2)], 6), 1.8, 1.5, np.linspace(1.9, 2.35, 13), front=(0, -1, 0), rd=0.4, k=1.0)
    for i, d in enumerate(FINGERS.values()):
        q = np.array(d['p'][0]); x0 = (-2.1, -1.0, 0.6, 2.2)[i]; ls.gem(s, q + (0, 1.35, 0.7), (1.55, 1.35, 2.0), r=(-12, 0, 0), planes=13, seed=40 + i, k=0.7)
        s.limb([(x0 * 0.55, 2.55, 5.5), (x0 * 0.75 + q[0] * 0.2, 2.95, 12), q + (0, 2.35, -0.6)], [0.75, 0.6, 0.5], k=0.75)
    F = {n: finger(s, d, 11 + i) for i, (n, d) in enumerate(FINGERS.items())}
    # ---- thumb: root muscle, bone, two joints, and the web that ties it to the hand
    ls.gem(s, (3.75, -1.8, 11.2), (3.25, 2.85, 6.0), r=(10, 25, 0), planes=22, seed=8, k=1.3); F['thumb'] = finger(s, THUMB, 31, k_root=1.3)
    s.ellipsoid((5.9, -0.9, 17.0), (2.1, 0.95, 4.2), r=(0, 18, -14), k=1.7)
    # ---- heel on the little finger's side, soft cushions under the fingers
    ls.gem(s, (-3.35, -1.3, 11.9), (3.0, 2.55, 7.4), r=(5, -11, 0), planes=20, seed=3, k=1.5); ls.gem(s, (-4.75, -0.75, 17.2), (2.0, 1.75, 4.2), r=(3, -2, 0), planes=14, seed=12, k=1.3)
    for x, z in ((-1.9, 20.5), (1.6, 20.7), (4.5, 19.9)): ls.gem(s, (x, -0.62, z), (2.0, 1.3, 2.7), planes=11, seed=int(z * 10), k=1.1)
    # ---- the hollow, with a basin in it that holds the pool
    s.ellipsoid((0.3, -4.9, 16.6), (3.5, 3.75, 4.5), r=(0, 20, 0), op='cut', k=2.4)
    ls.gem(s, (0.35, -2.3, 11.9), (3.6, 2.3, 3.6), planes=26, seed=21, k=1.7)                                                   # the lip
    s.ellipsoid((0.35, -1.9, 16.3), (2.75, 1.75, 2.9), r=(0, 10, 0), op='cut', k=0.5)
    log(f'form {time.time() - t0:.1f}s {s.D.shape}')
    if stage < 1: return s, F
    # ---- folds: joints, palm lines
    for n, f in F.items():
        T, S, N = ls.frames(f['P'], f['f'])
        for q, j in enumerate(f['J'][1:-1]):
            w = f['w'][j]
            for dz, rr in (((-0.24, 0.26), (0.26, 0.21)) if q == 0 or n == 'thumb' else ((0.0, 0.26),)):
                a = np.radians(np.linspace(168, 12, 9)); c = f['P'][j] + T[j] * dz * w; crease(s, [c + (S[j] * math.cos(x) + N[j] * math.sin(x)) * w * 1.02 + T[j] * 0.16 * w * math.cos(2 * x) for x in a], rr, k=0.25)
    crease(s, [(-6.3, -2.0, 17.6), (-3.6, -2.4, 18.3), (-0.6, -2.2, 18.9), (1.6, -2.0, 20.6)], 0.40, 0.45); crease(s, [(5.6, -2.2, 18.5), (3.0, -2.0, 17.6), (-0.5, -1.4, 15.6), (-3.2, -2.6, 12.8)], 0.40, 0.45)
    crease(s, [(5.5, -2.8, 17.7), (3.9, -3.6, 15.4), (2.6, -4.2, 12.4), (1.6, -3.6, 8.2)], 0.46, 0.5)
    log(f'folds {time.time() - t0:.1f}s')
    if stage < 2: return s, F
    for n, f in F.items():
        if n != 'index': nail(s, f)
    if whole: return s, F
    break_index(s, F['index']); wear(s); log(f'nails, break, wear {time.time() - t0:.1f}s'); return s, F


if __name__ == '__main__':
    import land_preview as pv
    vox = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2; stage = int(sys.argv[2]) if len(sys.argv) > 2 else 9; t0 = time.time(); s, F = hand(vox, stage); V, T = s.surface(); print('surface', len(T), round(time.time() - t0, 1)); D = '/home/user/apperaxxing/kingdom/shots/tmp/landmarks/hand/'
    EYE = dict(street=(-14.3, -84.8, 1.75), s_up=(20.7, -70.3, 1.55), up=(-10.4, -67.2, 1.6), down=(4.7, -62.2, 295), s_down=(-13.9, -15.8, 303))
    if '--big' in sys.argv: pv.sheet(D + 'clay_big.jpg', V, T, [dict(eye=EYE['street'], look=(0.8, 0, 22), fov=27), dict(eye=EYE['s_up'], look=(1.5, 0, 22), fov=33)], size=(760, 1040))
    elif '--top' in sys.argv: pv.sheet(D + 'clay_top.jpg', V, T, [dict(eye=EYE['down'], look=(1, -2, 22), fov=6), dict(eye=EYE['s_down'], look=(1, -1, 22), fov=5.4), dict(az=180, el=20), dict(az=140, el=5)], size=(470, 700), look=(1, 0, 21.5))
    else: pv.sheet(D + 'clay.jpg', V, T, [dict(az=0), dict(az=50), dict(az=180), dict(az=-60), dict(az=0, flat=True)], size=(380, 660), look=(1, 0, 21.5), dist=0.98)
    print(round(time.time() - t0, 1), 's')
