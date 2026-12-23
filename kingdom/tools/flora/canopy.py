"""Leaves of a tree or shrub: cards on the skins of its masses, with light that is worked out for whole masses, so they shade like clouds and not like noise."""
import math
import numba as nb
import numpy as np
from scipy.spatial import cKDTree
from cards import Cards, SUN, unit

UP = np.array([0, 1.0, 0])

def sphere(n):
    """n even directions."""
    k = np.arange(n) + .5; y = 1 - 2 * k / n; a = k * 2.399963; q = np.sqrt(1 - y * y); return np.stack([np.cos(a) * q, y, np.sin(a) * q], 1)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _through(P, D, L, step, far):
    """Metres of leaves along every ray, and where the last leaf is. P (n,3), D (m,3), L lobes (k,6)."""
    n, m, k = len(P), len(D), len(L); T = np.zeros((n, m)); E = np.zeros((n, m)); s = int(far / step)
    for i in nb.prange(n):
        for j in range(m):
            for q in range(1, s + 1):
                d = q * step; x, y, z = P[i, 0] + D[j, 0] * d, P[i, 1] + D[j, 1] * d, P[i, 2] + D[j, 2] * d
                for l in range(k):
                    if ((x - L[l, 0]) / L[l, 3]) ** 2 + ((y - L[l, 1]) / L[l, 4]) ** 2 + ((z - L[l, 2]) / L[l, 5]) ** 2 < 1: T[i, j] += step; E[i, j] = d; break
    return T, E

def light(P, N, lobes, thick=.55, sun_thick=.62):
    """(open sky 0..1, sun 0..1, metres to leave the crown towards the sun) for points P with outward normals N."""
    D = sphere(40); D = D[D[:, 1] > -.35]; T, _ = _through(P, D, lobes, .3, 9.0); w = np.maximum(D @ UP + .35, .05) * np.clip(N @ D.T + .55, 0, 1.2); occ = (np.exp(-T * thick) * w).sum(1) / (w.sum(1) + 1e-9)
    side = unit(np.cross(SUN, UP)); up = np.cross(side, SUN); S = unit(np.array([SUN + side * a * .16 + up * b * .16 for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])); T, E = _through(P, S, lobes, .25, 16.0); return occ, np.exp(-T * sun_thick).mean(1), E.max(1)

def even(P, gap, r, weight=None):
    """Drop points until neighbours are at least `gap` apart. gap may differ per point."""
    o = r.permutation(len(P)); P = P[o]; g = np.broadcast_to(gap, (len(P),))[o] if np.ndim(gap) else np.full(len(P), gap); t = cKDTree(P); keep = np.ones(len(P), bool)
    for i in range(len(P)):
        if keep[i]:
            for j in t.query_ball_point(P[i], g[i]):
                if j > i: keep[j] = False
    return o[keep]

def crown(masses, leaf=1.15, density=1.0, seed=1, warm_at=None, flat=.30, twigs=.10, tints=None, hang=.5, fill=True, clip=False):
    """Cards for a list of skeleton.Mass."""
    r = np.random.default_rng(seed); C = Cards(); all_lobes = np.concatenate([m.lobes() for m in masses])
    for mi, m in enumerate(masses):
        L = m.lobes(); body = L[0]; gap = leaf * .30 / math.sqrt(density); tint = np.array((1, 1, 1.) if tints is None else tints[mi % len(tints)])
        P, N, W = [], [], []
        for k, l in enumerate(L):
            R = l[3:]; area = 4 * math.pi * (R[0] * R[1] * R[2]) ** (2 / 3); D = sphere(int(area / gap ** 2 * 3.2)) @ np.linalg.qr(r.normal(size=(3, 3)))[0]; p = l[:3] + D * R; n = unit(D / R)
            out = np.ones(len(p), bool)
            for j, q in enumerate(L):
                if j != k: out &= (((p - q[:3]) / (q[3:] * .93)) ** 2).sum(1) > 1
            P.append(p[out]); N.append(n[out])
        P, N = np.concatenate(P), np.concatenate(N); g = gap * np.interp(N[:, 1], [-1, -.45, .1, 1], [1 / math.sqrt(flat), 1 / math.sqrt(flat), 1.05, .94]); i = even(P, g, r); P, N = P[i], N[i]; n = len(P)
        mn = unit((P - (m.at - [0, m.r[1] * .30, 0])) / m.r ** 2 * m.r.mean()); shade = unit(mn * .62 + N * .55 + r.normal(0, .10, (n, 3)))          # round like the mass first, like its lobe second
        occ, sun, ex = light(P + N * .10, shade, all_lobes)
        low = N[:, 1] < -.25; top = N[:, 1] > .25; roll = r.random(n); cell = np.array(['leaf0', 'leaf1', 'leaf2'])[r.integers(0, 3, n)].astype(object)
        fan = (roll < .42) & ~low & (not clip); cell[fan] = np.array(['leaf3', 'leaf4'])[r.integers(0, 2, fan.sum())]; tw = (roll > 1 - twigs) & ~low; cell[tw] = 'leaf6'; hg = low & (roll < .75) & (not clip); cell[hg] = 'leaf5'
        if warm_at is not None: far = np.linalg.norm(P - np.asarray(warm_at[0]), axis=1); cell[(far < warm_at[1]) & (r.random(n) < warm_at[2]) & ~low] = 'leaf7'
        size = leaf * r.uniform(.78, 1.22, n) * np.where(tw, .82, 1) * np.where(top, 1.02, .96); face = unit(N * .9 + UP * .15 + r.normal(0, .38 if not clip else .18, (n, 3)))
        grow = unit(UP - face * (face @ UP)[:, None] + r.normal(0, .34, (n, 3))); side = N * [1, .35, 1]; grow[fan] = unit(side[fan] * .75 + UP * .75 + r.normal(0, .28, (fan.sum(), 3))); grow[tw] = unit(side[tw] * 1.0 + UP * .65 + r.normal(0, .3, (tw.sum(), 3))); grow[hg] = unit(side[hg] * .8 - UP * .8 + r.normal(0, .25, (hg.sum(), 3)))
        flatN = np.abs((face * grow).sum(1)) > .8; face[flatN] = unit(np.cross(grow[flatN], r.normal(size=(flatN.sum(), 3))))
        centre = np.where(np.isin(cell, ['leaf0', 'leaf1', 'leaf2', 'leaf7']), .5, .22); at = P + N * (r.uniform(-.26, .10, n) if not clip else r.uniform(-.30, -.12, n))[:, None] * leaf - grow * (size * centre)[:, None]
        h = np.clip((P[:, 1] - m.at[1]) / m.r[1] * .5 + .5, 0, 1); v = (1 + r.normal(0, .06, n)); T = tint * (v * np.interp(h, [0, .5, 1], [.80, .98, 1.10]))[:, None] * np.stack([np.interp(h, [0, 1], [.92, 1.06]), np.ones(n), np.interp(h, [0, 1], [1.12, .90])], 1)
        C.add(at, grow, face, size, list(cell), shade, 1.0, r.uniform(.05, .45, n), 0, occ, sun, ex, np.interp(h, [0, 1], [.75, 1]), T.clip(0, 2))
        if fill:                                                               # dark leaves inside: nothing shines through the middle
            D = sphere(int(26 * (m.r[0] * m.r[2]) ** .5 / leaf)); q = body[:3] + D * body[3:] * r.uniform(.50, .74, (len(D), 1)); f = unit(D + r.normal(0, .4, D.shape)); u = unit(UP - f * (f @ UP)[:, None] + r.normal(0, .5, D.shape)); s = leaf * r.uniform(1.25, 1.6, len(D)); o, sn, ex = light(q, D, all_lobes)
            C.add(q - u * s[:, None] * .5, u, f, s, ['leaf2' if x < .5 else 'leaf0' for x in r.random(len(D))], D, 1, .1, 0, o * .8, sn * .5, ex, .5, tint * np.array([.62, .78, .92]))
    return C
