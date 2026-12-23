"""Layered islands: shelves of hard rock that step inwards, then a few big masses that taper to points.

shelf() = one bed of a cliff around an outline: angular blocks of very different width, each with a slanted upper rim that catches the light,
two faces that turn away from each other and an undercut foot; the block is split into two or three strata that sit a little differently.
spire() = one large hanging mass with six to eight calm facets that run through all its breaks and end in a point.
tones() = the value plan: every facet one quiet tone, light where it looks up or to the sun, violet and dark where it looks down."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import kit, sculpt
from kit import noise
from rock import dirv, solid, unit, widths, smooth

SUN2 = np.array([-0.95, -0.31]); SUN2 /= np.linalg.norm(SUN2)     # where the light comes from, seen on the map (Blender x, y)


def _put(s, P, round, k):
    S = solid(P, 0.2)
    if S is not None: s.todo.append((S[0], S[1], S[2].min(0), S[2].max(0), round, k)); s.count += 1

def slab(s, at, out, w, t, z0, z1, g, rim=0.9, foot=1.6, layers=(1, 3), step=0.45, opening=(14, 40), round=0.22, k=0.22, lean=0.06, chips=1.0):
    """One block of a shelf. at = middle of its front (x, y), z0/z1 = top and bottom, t = how far it reaches back, rim/foot = size of the slanted top edge and of the undercut."""
    O2 = dirv(out); O = np.r_[O2, 0.0]; X = np.array([-O2[1], O2[0], 0.0]); Z = np.array([0, 0, 1.0]); A = np.r_[at, 0.0]; dip = unit([0.10 + g.normal(0, 0.03), -0.05 + g.normal(0, 0.03), 1.0])
    rd = g.choice([-1, 1]) * g.uniform(0.05, 0.36) * w; a1, a2 = np.radians(g.uniform(*opening, 2)); n = int(g.integers(layers[0], layers[1] + 1)); h = z0 - z1
    cuts = np.sort(g.uniform(0.18, 0.82, n - 1))[::-1] * h + z1 if n > 1 else np.zeros(0); lv = np.r_[z0, cuts, z1]; dz = lambda z: dip @ (A + Z * z)
    sideL, sideR = g.uniform(-0.18, 0.30, 2); nose = g.random() < 0.45; c = A + O * 0.0 + X * rd
    for i in range(n):
        top, bot = lv[i], lv[i + 1]; push = g.normal(0, step) * (1 if n > 1 else 0.4) - (0.35 * step * i); th = top - bot; P = [(dip, dz(top) + 0.06), (-dip, -dz(bot) + 0.06), (-O, -O @ A + t)]
        w2 = w * 0.5 * g.uniform(0.93, 1.05)
        P += [(X + O * sideR + Z * g.uniform(-0.05, 0.05), (X + O * sideR) @ (A + X * w2)), (-X + O * sideL + Z * g.uniform(-0.05, 0.05), (-X + O * sideL) @ (A - X * w2))]
        for sg, a in ((1, a1), (-1, a2)):
            q = O * math.cos(a + g.normal(0, 0.05)) + X * sg * math.sin(a + g.normal(0, 0.05)) - Z * (lean + g.normal(0, 0.035)); P.append((q, q @ (c + Z * (top + bot) / 2) + push))
        if nose: q = O * math.cos(0.1) + X * 0.1; P.append((q, q @ c + push - 0.05 * w * g.uniform(0.4, 1.0)))
        r1 = (rim if i == 0 else rim * 0.5) * g.uniform(0.6, 1.35); f1 = (foot if i == n - 1 else foot * 0.35) * g.uniform(0.6, 1.3); e = min(th * 0.42, r1); e2 = min(th * 0.5, f1); x = g.normal(0, 0.12)
        for sg in (1, -1):   # slanted upper rim and undercut follow both faces
            a = (a1 if sg > 0 else a2) * 0.75; d = O * math.cos(a) + X * sg * math.sin(a)
            q = unit(d * 0.80 + Z * (0.95 + x)); P.append((q, q @ (c + d * push + Z * (top - e))))
            q = unit(d * 0.86 - Z * (0.62 + x)); P.append((q, q @ (c + d * push + Z * (bot + e2))))
        S = solid(P, 0.2)
        if S is None: continue
        for _ in range(g.poisson(chips)):   # a broken corner
            N, dd, C, cc = S; f = C[(C - cc) @ O > 0.1 * t]
            if not len(f): break
            v = f[g.integers(len(f))]; q = unit(unit(v - cc) + 0.4 * g.normal(size=3) + 0.35 * O); P.append((q, q @ v - min(w, h) * g.uniform(0.05, 0.16))); S2 = solid(P, 0.2); S = S2 or S
        s.todo.append((S[0], S[1], S[2].min(0), S[2].max(0), round, k)); s.count += 1

def shelf(s, where, length, z0, z1, sizes, weights, seed, t=9.0, jitter=0.9, dz=1.0, gap=0.10, skip=None, over=1.10, **o):
    """A bed of blocks around an outline. where(u) -> (point xy on the front line, outward degrees); z0, z1 = top and bottom (up is plus)."""
    g = kit.rng(seed); W = widths(g, length, sizes, weights); at = (np.cumsum(W) - W / 2) / length + g.uniform(); zz = 0.0
    for u, w in zip(at, W):
        p, out = where(u); q = g.normal(0, 1), g.uniform(-11, 11), g.random(), g.uniform(-1, 1); zz = 0.45 * zz + 0.75 * q[3] * dz
        if (skip is not None and skip(p)) or q[2] < gap * (w < np.mean(W)): continue
        slab(s, p + dirv(out) * q[0] * jitter, out + q[1], w * over, t, z0 + min(0.35 * zz, 0.4), z1 + zz + g.normal(0, 0.35 * dz), g, **o)

def shards(s, where, length, z0, z1, sizes, weights, seed, thick=0.6, point=0.12, skip=None, gap=0.2, jitter=0.35, lean=2.5, **o):
    """Hanging blades under the shelves that really end in points. z0, z1 = where they start and where the longest ones end."""
    g = kit.rng(seed); W = widths(g, length, sizes, weights); at = (np.cumsum(W) - W / 2) / length + g.uniform(); m = np.max(W)
    for u, w in zip(at, W):
        p, out = where(u); r = g.random(), g.uniform(1 - jitter, 1), g.uniform(-16, 16), int(g.integers(1e9))
        if (skip is not None and skip(p)) or r[0] < gap: continue
        d = (z0 - z1) * r[1] * (0.45 + 0.55 * w / m); O = dirv(out); t = w * thick; s.blade(np.r_[p - O * t * 0.35, z0 + 2], np.r_[p - O * (t * 0.45 + lean * w / 12), z0 - d], out + r[2], w * 1.15, t, point=point, thin=point * 1.6, breaks=0.22, step=0.35, chips=0.9, cut=[g.choice([-1, 1]) * g.uniform(35, 60)], seed=r[3], **{**dict(round=0.3, k=0.3, flat=0.3), **o})

def spire(s, c0, r0, z0, tip, z1, seed, sides=7, levels=3, bend=1.2, bulge=0.12, spurs=6, round=0.45, twist=7.0, spur=(0.35, 0.65)):
    """A mass that hangs from c0 (radii r0) at height z0 and ends in a point at tip, height z1."""
    g = kit.rng(seed); c0, tip, r0 = np.array(c0, float), np.array(tip, float), np.array(r0, float); an = (np.arange(sides) + g.uniform(-0.28, 0.28, sides)) / sides * 360 + g.uniform(0, 360); H = z0 - z1
    fr = np.r_[0, np.sort(g.uniform(0.16, 0.80, levels - 1)) if levels > 1 else [], 1.0]; k = g.uniform(0.84, 1.12, sides); ax = lambda f: c0 + (tip - c0) * f ** bend; sz = lambda f: max(1 - f, 0) ** 0.92 + bulge * math.sin(math.pi * min(f, 1)); dip = unit([0.11, -0.05, 1.0])
    for i in range(levels):
        f0, f1 = fr[i], fr[i + 1]; za, zb = z0 - H * f0, z0 - H * f1; P = []; sh = g.normal(0, 0.06, 2) * r0 * sz(f0) if i else np.zeros(2); grow = 1.0 - 0.09 * i + g.normal(0, 0.03)
        for a, kk in zip(an, k):
            O = dirv(a + g.normal(0, twist * (i > 0))); e = lambda f: ax(f) + sh + O * np.linalg.norm(r0 * O) * sz(f) * kk * grow; p0, p1 = np.r_[e(f0), za], np.r_[e(f1), zb]; n = np.r_[O, 0.0]; n = unit(n - unit(p1 - p0) * (n @ unit(p1 - p0))); P.append((n, n @ p0))
        P += [(dip, dip @ np.r_[ax(f0), za] + (2.0 if i == 0 else 0.4)), (-dip, -(dip @ np.r_[ax(f1), zb]) + 0.4)]
        if i:  # slanted upper rim, so that the break is a ledge and not a line
            for a in an[:: 2]: O = dirv(a + 12); q = unit(np.r_[O * 0.75, 0.8]); P.append((q, q @ np.r_[ax(f0) + O * np.linalg.norm(r0 * O) * sz(f0) * 0.93, za - 0.05 * H * (f1 - f0)]))
        _put(s, P, round, 0.4)
    for j in range(spurs):   # smaller masses that lean on it, all of different length
        a = an[j % sides] + g.uniform(-20, 20) + j * 40; O = dirv(a); f = g.uniform(0.02, 0.22); w = np.linalg.norm(r0 * O) * g.uniform(*spur); L = H * g.uniform(0.22, 0.52) * (0.7 + 0.5 * w / np.max(r0)); b = ax(f) + O * np.linalg.norm(r0 * O) * sz(f) * 0.86; e = ax(min(f + L / H, 1)) + O * np.linalg.norm(r0 * O) * sz(min(f + L / H, 1)) * 0.9
        s.blade(np.r_[b, z0 - H * f + 0.05 * H], np.r_[e, z0 - H * f - L], a + g.uniform(-15, 15), w * 1.3, w * 0.95, point=0.10, thin=0.16, breaks=0.25, step=0.4, chips=0.8, cut=[g.choice([-1, 1]) * g.uniform(38, 60)], round=0.35, k=0.35, seed=int(g.integers(1e9)))


# ---------------------------------------------------------------- the value plan
LIGHT, MID, SHADE, DEEP = np.array([1.0, 0.985, 0.93]), np.array([0.93, 0.89, 0.90]), np.array([0.72, 0.665, 0.82]), np.array([0.47, 0.425, 0.62])     # close to 1: the paint itself is dark, and the light adds its own shade
FAR = [LIGHT, np.array([0.76, 0.72, 0.74]), np.array([0.46, 0.42, 0.56]), np.array([0.24, 0.215, 0.38])]     # for what is only seen through haze from far below

def planes(V, T, FN, angle=10.0):
    """Connected faces that lie in one plane."""
    _, _, F = sculpt._edges(T); ok = F[:, 1] >= 0; a, b = F[ok, 0], F[ok, 1]; q = np.sum(FN[a] * FN[b], 1) > math.cos(math.radians(angle)); return connected_components(coo_matrix((np.ones(q.sum()), (a[q], b[q])), (len(T), len(T))))[1]

def tones(V, T, seed=1, vary=0.12, soil=0.0, lift=0.0, contrast=1.0, small=1.2, far=False):
    """One tint per triangle. vary = difference between neighbours, soil = depth of the earth band below the lawn, small = facets below this area (m2) stay quiet."""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ar = np.linalg.norm(n, axis=1) / 2; n = n / (2 * ar[:, None] + 1e-12); lab = planes(V, T, n); m = lab.max() + 1; A = np.bincount(lab, ar, m); N = np.stack([np.bincount(lab, n[:, i] * ar, m) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    g = kit.rng(seed); r = g.uniform(-1, 1, m) * np.clip(A / small, 0.15, 1); xy = N[:, :2] / (np.linalg.norm(N[:, :2], axis=1)[:, None] + 1e-6); side = xy @ SUN2; hor = np.sqrt(np.clip(1 - N[:, 2] ** 2, 0, 1)); up = N[:, 2]
    v = 0.56 + 0.30 * side * hor + 0.42 * smooth(0.12, 0.7, up) - 0.40 * smooth(0.35, 0.95, -up) - 0.10 * smooth(0.0, 0.35, -up) + lift; v = 0.56 + (v - 0.56) * contrast + vary * 1.1 * r
    LIGHT, MID, SHADE, DEEP = FAR if far else (globals()[k] for k in ('LIGHT', 'MID', 'SHADE', 'DEEP')); v = v[:, None]; c = np.where(v > 0.56, MID + (LIGHT - MID) * smooth(0.56, 0.86, v), np.where(v > 0.30, SHADE + (MID - SHADE) * smooth(0.30, 0.56, v), DEEP + (SHADE - DEEP) * smooth(0.04, 0.30, v)))
    h = g.uniform(-1, 1, m)[:, None]; c = c * (1 + 0.045 * h * [1.0, 0.1, -1.2]); return np.clip(c[lab], 0.05, 1)
