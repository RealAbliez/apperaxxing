"""Layered islands: shelves of hard rock that step inwards, then a few big masses that taper to points.

shelf() = one bed of a cliff around an outline: angular blocks of very different width, each with a slanted upper rim that catches the light,
two faces that turn away from each other and an undercut foot; the block is split into two or three strata that sit a little differently.
column() = one hanging slab of slate, broken across every few metres, with a ledge at every break and a blunt end.
spire() = a hanging point: three to six such slabs of different length that lean against each other. shards() = a row of them under a shelf.
tones() = the value plan: every facet one quiet tone, light where it looks up or to the sun, violet and dark where it looks down."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import kit, sculpt
from kit import noise
from rock import core, dirv, solid, unit, widths, smooth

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

def column(s, a, b, out, w, t, seed, tip=(2.2, 1.8), seg=(6.5, 12.0), step=(0.8, 2.0), flakes=0.7, power=2.0, k=1.0, round=0.22, melt=0.22, crumbs=0.4, blunt=(10, 30)):
    """One hanging slab of slate, from the middle of its top a to the middle of its broken end b. w, t = width and thickness at the top, tip = at the end.
    It is broken across every seg metres; every piece starts a little wider than the one above ended (a ledge that light and moss can lie on) and steps in again
    below, never on all sides at once. k = scale of seg, step and crumbs."""
    g = kit.rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); A = b - a; L = np.linalg.norm(A); A = A / L; o = math.radians(out); O = np.array([math.cos(o), math.sin(o), 0.0]); O = unit(O - A * (O @ A)); X = np.cross(O, A)
    rd = g.choice([-1, 1]) * g.uniform(0.06, 0.30); T = math.radians(g.uniform(-7, 7)); fl, fr = np.radians(g.uniform(20, 46, 2)); knock = g.random() < 0.45
    side = [(fr + T, (rd, 0.5)), (-fl + T, (rd, 0.5)), (math.radians(90 + g.uniform(-14, 10)), (0.5, 0)), (-math.radians(90 + g.uniform(-14, 10)), (-0.5, 0)), (math.radians(150), (0.12, -0.5)), (-math.radians(150), (-0.12, -0.5))]
    if knock: side.append((T, (rd, 0.5 - g.uniform(0.05, 0.12))))
    lv = [0.0]; long = lambda l: np.clip(0.085 * (w + (tip[0] - w) * (l / L) ** power), 0.95, 1.7)   # broad slabs break into taller pieces
    while L - lv[-1] > seg[0] * k * 1.35: lv.append(lv[-1] + g.uniform(*seg) * k * long(lv[-1]))
    if L - lv[-1] < seg[0] * k * 0.7 and len(lv) > 1: lv.pop()
    lv.append(L); lv = np.array(lv); W = lambda f: w + (min(tip[0], w) - w) * f ** power; H = lambda f: t + (min(tip[1], t) - t) * f ** power; dip = unit([0.13, -0.05, 1.0]); cut = [unit(-dip + g.normal(0, 0.10, 3) + (X * g.choice([-1, 1]) + O * g.uniform(-0.6, 0.6)) * (g.uniform(0.35, 0.85) if g.random() < 0.45 else 0.0)) for _ in lv]; now = [None] * len(side); mid = [a + A * l + (X * g.normal(0, 0.30) + O * g.normal(0, 0.30)) * k * (0 < i < len(lv) - 1) for i, l in enumerate(lv)]
    for i in range(len(lv) - 1):
        f0, f1 = lv[i] / L, lv[i + 1] / L; ln = lv[i + 1] - lv[i]; c0, c1 = mid[i], mid[i + 1]; ax = unit(c1 - c0); small = min(1.0, W(f1) / (7.0 * k)); P = []; yaw = math.radians(g.normal(0, 3.2)); rims = []
        for j, (q, e) in enumerate(side):
            q0 = q; q = q + yaw + math.radians(g.normal(0, 2.0)); n2 = X * math.sin(q) + O * math.cos(q); d = lambda f: math.sin(q0) * e[0] * W(f) + math.cos(q0) * e[1] * H(f); want = d(f1); have = now[j]; st = g.uniform(*step) * k * small
            big = have is None or have - want > st   # a side keeps its plane for one, two or three pieces, then a whole flake is missing
            if big: have = d(f0) if have is None else max(min(have - st, want + 0.35 * st), d(1.0) * 0.9)
            if i == len(lv) - 2 and i: have = max(have, 0.62 * (now[j] or have))
            now[j] = have; flare = g.uniform(-0.05, 0.40) * k * small; e0, e1 = have + flare * (i > 0) + g.normal(0, 0.10) * k * small, max(have - flare * 0.5, 0.3); n = unit(n2 + ax * ((e0 - e1) / ln)); p = c0 + n2 * e0; P.append((n, n @ p)); rims.append((n2, p, big or g.random() < 0.4))
        up = unit(-ax + np.array([0, 0, 1.0]))
        if i:
            P.append((-cut[i], -cut[i] @ c0 + 0.30 * k))
            for n2, p, big in rims:
                if big and g.random() < 0.7: q = unit(n2 * g.uniform(0.55, 1.0) + up * 0.75); P.append((q, q @ (p + up * 0.30 * k) - g.uniform(0.25, 0.75) * k * small))
        if i < len(lv) - 2: P.append((cut[i + 1], cut[i + 1] @ c1 + 0.30 * k))
        else:   # the end: broken off square or slanted, one corner gone
            for tilt, back in ((g.uniform(*blunt), 0.0), (g.uniform(35, 55), 0.35)): z = math.radians(tilt); y = g.uniform(0, 6.283); n = ax * math.cos(z) + (X * math.cos(y) + O * math.sin(y)) * math.sin(z); P.append((n, n @ c1 + back * W(f1) * 0.5 * math.sin(z)))
        S = solid(P, 0.15)
        if S is None: continue
        for _ in range(g.poisson(1.1)):   # corners broken off, mostly at the breaks
            N, dd, C, cc = S; f = C[(C - cc) @ O > 0]
            if not len(f): break
            v = f[g.integers(len(f))]; n = unit(unit(v - cc) + 0.35 * g.normal(size=3)); P.append((n, n @ v - min(W(f0), H(f0), 9 * k) * g.uniform(0.06, 0.20))); S = solid(P, 0.15) or S
        s.todo.append((S[0], S[1], S[2].min(0), S[2].max(0), round * min(1, W(f1) / 5 + 0.3), melt)); s.count += 1
        for _ in range(g.poisson(flakes * min(1.6, ln / (7 * k)))):   # plates that split off along the slab: they run past the breaks and end slanted
            n2, p, _ = rims[int(g.choice(len(rims), p=np.r_[[0.3, 0.3, 0.15, 0.15], np.full(len(rims) - 4, 0.1 / (len(rims) - 4))] if len(rims) > 4 else None))]; tq = unit(np.cross(ax, n2)); fw = W(f0) * g.uniform(0.30, 0.58); th = g.uniform(0.7, 1.7) * k * (0.5 + 0.5 * small); fl2 = ln * g.uniform(0.7, 1.7); q0 = p + tq * g.uniform(-0.28, 0.28) * W(f0) + ax * ln * g.uniform(-0.1, 0.45); nf = unit(n2 + tq * g.normal(0, 0.10) + ax * g.uniform(0.0, 0.06)); y = g.choice([-1, 1]); sl = g.uniform(0.3, 1.1)
            Q = [(nf, nf @ q0 + th), (-n2, -n2 @ q0 + 2.5 * k), (unit(tq + n2 * g.uniform(0.0, 0.5)), 0), (unit(-tq + n2 * g.uniform(0.0, 0.5)), 0)]; Q[2] = (Q[2][0], Q[2][0] @ q0 + fw / 2); Q[3] = (Q[3][0], Q[3][0] @ q0 + fw / 2); Q += [(unit(up * 0.8 + n2 * g.uniform(0.3, 0.9) + tq * g.normal(0, 0.25)), 0), (unit(ax + tq * y * sl + n2 * 0.25), 0)]; Q[4] = (Q[4][0], Q[4][0] @ (q0 + n2 * th)); Q[5] = (Q[5][0], Q[5][0] @ (q0 + ax * fl2)); F = solid(Q, 0.15)
            if F is not None: s.todo.append((F[0], F[1], F[2].min(0), F[2].max(0), round * 0.8, melt * 0.6)); s.count += 1
        if i and g.random() < crumbs:   # small broken pieces lie and stick only at the steps
            n2, p, _ = rims[int(g.integers(0, 4))]; tq = np.cross(ax, n2)
            for _ in range(int(g.integers(1, 4))): z = g.uniform(0.6, 1.7) * k * (0.6 + 0.4 * small); s.boulder(p - n2 * 0.30 * z + tq * g.normal(0, 0.16) * W(f0) + ax * g.uniform(-0.7, 0.5) * k, (z * g.uniform(0.9, 1.5), z, z * g.uniform(0.7, 1.2)), sides=8, round=0.10 * k, k=0.05)

def shards(s, where, length, z0, z1, sizes, weights, seed, thick=0.6, skip=None, gap=0.2, jitter=0.35, lean=2.5, k=1.0, **o):
    """Hanging slabs under the shelves, all of different length. z0, z1 = where they start and where the longest ones end."""
    g = kit.rng(seed); W = widths(g, length, sizes, weights); at = (np.cumsum(W) - W / 2) / length + g.uniform(); m = np.max(W)
    for u, w in zip(at, W):
        p, out = where(u); r = g.random(), g.uniform(1 - jitter, 1), g.uniform(-16, 16), int(g.integers(1e9)); y = g.uniform(-0.25, 0.25)
        if (skip is not None and skip(p)) or r[0] < gap: continue
        d = (z0 - z1) * r[1] * (0.45 + 0.55 * w / m); O = dirv(out); X = dirv(out + 90); t = w * thick; e = np.clip(w * 0.24, 1.6 * k, 4.0 * k); column(s, np.r_[p - O * t * 0.35, z0 + 2], np.r_[p - O * (t * 0.45 + lean * w / 12) + X * y * w, z0 - d], out + r[2], w * 1.15, t, r[3], tip=(e, e * 0.8), k=k, **o)

def spire(s, c0, r0, z0, tip, z1, seed, sides=5, levels=3, bend=1.2, spurs=4, k=1.0, end=2.2, ratio=(1.0, 0.86, 0.71, 0.60, 0.50, 0.42), **o):
    """A hanging mountain: three to six slabs of very different length that lean against each other around an axis from c0 (radii r0, height z0) to the longest end at tip, z1.
    Between them stay deep clefts; spurs = shorter, thinner slabs that stand on the outside."""
    g = kit.rng(seed); c0, tip, r0 = np.array(c0, float), np.array(tip, float), np.array(r0, float); n = int(np.clip(sides, 3, 6)); H = z0 - z1; ax = lambda f: c0 + (tip - c0) * f ** bend; an = g.uniform(0, 360) + (np.arange(n) + g.uniform(-0.18, 0.18, n)) / n * 360; rr = np.array(ratio[:n]) * np.r_[1.0, g.uniform(0.93, 1.05, n - 1)]
    order = [0]; rest = list(range(1, n))
    while rest: j = max(rest, key=lambda q: min(abs((an[q] - an[o] + 180) % 360 - 180) for o in order[-1:]) + g.uniform(0, 60)); order.append(j); rest.remove(j)   # the next longest slab stands far from the last one
    core(s, [(-z0 - 2, c0, r0 * 0.78), (-z0 + H * 0.30, ax(0.30), r0 * 0.58), (-z0 + H * 0.60, ax(0.60), r0 * 0.22)], round=0.4, k=0.3)
    for j, f in zip(order, rr):
        O = dirv(an[j]); R = np.linalg.norm(r0 * O); w = 2 * R * math.tan(math.pi / n) * 0.86 * g.uniform(0.9, 1.12); t = R * g.uniform(0.85, 1.0); e = end * k if f == rr[0] else max(w * g.uniform(0.22, 0.36), end * k); near = 0.02 if f == rr[0] else 0.62 * (1 - f) + 0.09; b = ax(f) + O * R * near
        column(s, np.r_[c0 + O * (R - t / 2), z0], np.r_[b, z0 - H * f], an[j] + g.uniform(-12, 12), w, t, int(g.integers(1e9)), tip=(e, e * 0.85), k=k, **o)
    for j in range(spurs):
        q = an[j % n] + 180 / n + g.uniform(-14, 14) + (j // n) * 25; O = dirv(q); R = np.linalg.norm(r0 * O); f = g.uniform(0.0, 0.30); w = R * g.uniform(0.28, 0.48); d = min(f + g.uniform(0.16, 0.38), 0.85); R1 = lambda f: R * (0.90 * (1 - f) ** 0.85); column(s, np.r_[ax(f) + O * R1(f), z0 - H * f], np.r_[ax(d) + O * R1(d) * 0.92, z0 - H * d], q + g.uniform(-15, 15), w, w * 0.8, int(g.integers(1e9)), tip=(max(w * 0.35, 1.5 * k), max(w * 0.3, 1.3 * k)), k=k, **o)


# ---------------------------------------------------------------- the value plan
LIGHT, MID, SHADE, DEEP = np.array([1.0, 0.985, 0.93]), np.array([0.93, 0.89, 0.90]), np.array([0.72, 0.665, 0.82]), np.array([0.47, 0.425, 0.62])     # close to 1: the paint itself is dark, and the light adds its own shade
FAR = [np.array([1.0, 0.95, 0.86]), np.array([0.90, 0.84, 0.77]), np.array([0.78, 0.71, 0.73]), np.array([0.66, 0.59, 0.68])]     # the underside: warmer, and with less difference, because the light from below is flat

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
