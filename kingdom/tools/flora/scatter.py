"""Everything that grows on the ground.   /opt/kingdom/venv/bin/python tools/flora/scatter.py [upper|lower|all]

A fine grid of rays finds the ground and, for every place, how far it is to the next wall foot, rock, root, rim and paving crack.
Each kind of plant has a reason to stand somewhere, written as a density made of these distances. Sizes fall with the distance
from the corner that shelters them: big fern, then tufts, short grass, moss last. Calm lawn stays calm. Writes flora/ground.bin (upper) and flora/lees.bin.
"""
import json, math, os, sys, time
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from cards import INDEX, Cards, Group, LAYOUT, by_zone, unit, write
from eye import rays
from canopy import crown
from skeleton import Mass
from world import World, thin, ROOT

UP = np.array([0, 1.0, 0]); HERO = np.array(LAYOUT['anchors']['hero'], float); SOFT = ('turf', 'moss', 'mud'); HARD = ('paving_ivory', 'cobble_wet')

def hash2(x, y, s): n = (x * 374761393 + y * 668265263 + s * 1274126177) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; return ((n ^ (n >> 16)) & 0xFFFF) / 65535.
def noise(P, scale, seed):
    """0..1, smooth, over x and z."""
    x, y = P[:, 0] / scale + 900.5, P[:, 2] / scale + 900.5; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); h = lambda a, b: hash2(a, b, seed); return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g
def fbm(P, scale, seed): return noise(P, scale, seed) * .6 + noise(P, scale * .43, seed + 1) * .3 + noise(P, scale * .19, seed + 2) * .1
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Ground:
    """Heights and distances on a grid. x0, z0 .. x1, z1; h = cell size; lo, hi = the range of heights that counts as ground."""
    def __init__(self, W, box, h, lo, hi, top=60.0, wall=.45, soft=SOFT + HARD):
        x = np.arange(box[0], box[2], h) + h / 2; z = np.arange(box[1], box[3], h) + h / 2; X, Z = np.meshgrid(x, z, indexing='ij'); O = np.stack([X.ravel(), np.full(X.size, top), Z.ravel()], 1); t, f = W.cast(O, np.broadcast_to(-UP, O.shape)); y = np.where(np.isfinite(t), top - t, -1e3); mat = np.where(f >= 0, W.mat[f], ''); N = np.where(f[:, None] >= 0, W.N[f], UP)
        S = X.shape; self.box, self.h, self.x, self.z, self.S = box, h, x, z, S; self.y, self.N, self.mat = y.reshape(S), N.reshape(*S, 3), mat.reshape(S); g = np.isin(self.mat, soft) & (self.y > lo) & (self.y < hi) & (self.N[..., 1] > .55); self.g = g; self.soft = g & np.isin(self.mat, SOFT); self.hard = g & np.isin(self.mat, HARD)
        base = ndi.median_filter(np.where(g, self.y, np.nan_to_num(ndi.generic_filter(self.y, np.max, 1), nan=0)), 5) if False else np.where(g, self.y, 0); tall = (self.y > lo) & ~g & (self.y > .5 * (lo + hi) * 0 + self._near(base, g) + wall); air = self.y <= lo; rock = tall & np.isin(self.mat, ('rock_cliff',)); bark = ~g & (self.mat == 'bark'); d = lambda m: ndi.distance_transform_edt(~m) * h if m.any() else np.full(S, 99.); self.air = air
        self.D = dict(wall=d(tall & ~rock & ~bark), rock=d(rock), bark=d(bark), rim=d(air), hard=d(self.hard), soft=d(self.soft)); k = max(int(1.3 / h), 1); n = 2 * k + 1; self.D['corner'] = ndi.uniform_filter((tall & ~bark).astype(float), n)          # 0.5 = straight wall, more = inner corner
        m = ndi.uniform_filter(np.where(g, self.y, 0.), 7) / np.maximum(ndi.uniform_filter(g.astype(float), 7), .05); self.D['deep'] = np.where(g, m - self.y, 0)                 # metres below the stones around: a joint
        q = max(int(.5 / h), 1); gx = ndi.gaussian_filter(self.D['rim'], q); self.out = -np.stack([np.gradient(gx, axis=0), np.zeros(S), np.gradient(gx, axis=1)], -1); wx = ndi.gaussian_filter(np.minimum(self.D['wall'], self.D['rock']), q); self.off = np.stack([np.gradient(wx, axis=0), np.zeros(S), np.gradient(wx, axis=1)], -1)
    def _near(self, y, g): i = ndi.distance_transform_edt(~g, return_distances=False, return_indices=True) if g.any() else np.indices(self.S); return y[i[0], i[1]]
    def points(self, gap, dens, r, where=None):
        """Places with a random part of `dens(D, P)` kept. Returns P, N and the distances there."""
        i = np.argwhere(self.g if where is None else self.g & where); 
        m = self.h ** 2 / gap ** 2 * 1.7; n = r.poisson(m, len(i)) if m < 4 else np.full(len(i), int(m)); i = np.repeat(i, n, 0); u = r.uniform(-.5, .5, (len(i), 2)) * self.h; a, b = i[:, 0], i[:, 1]; N = self.N[a, b]; P = np.stack([self.x[a] + u[:, 0], self.y[a, b], self.z[b] + u[:, 1]], 1); P[:, 1] -= (N[:, 0] * u[:, 0] + N[:, 2] * u[:, 1]) / np.maximum(N[:, 1], .3)
        D = {k: v[a, b] for k, v in self.D.items()}; D['soft_'] = self.soft[a, b]; D['i'] = i; p = np.clip(dens(D, P), 0, 1); k = r.random(len(P)) < p; P, N = P[k], N[k]; D = {q: v[k] for q, v in D.items()}; k = thin(P, gap, r); return P[k], N[k], {q: v[k] for q, v in D.items()}


# ------------------------------------------------------------------ the plants. Each adds cards at places P
class Garden:
    def __init__(self, W, r, green=(1, 1, 1), dist=4.0, moist=0.0): self.W, self.r, self.green, self.dist = W, r, np.asarray(green, float), dist; self.tufts, self.leaves, self.shrubs = Cards(), Cards(), Cards()
    def sky(self, P, N): return .30 + .70 * self.W.sky(P + UP * .12, unit(N + UP), self.dist, 20)

    bright = None
    def lift(self, P): return 1.0 if self.bright is None else (1 + .12 * self.bright(P))[:, None]

    def grass(self, P, N, size, cells, tone=1.0, lean=None, each=1, stiff=.7, wild=.22):
        r = self.r; n = len(P)
        if not n: return
        P, N = np.repeat(P, each, 0), np.repeat(N, each, 0); size = np.repeat(np.broadcast_to(size, n), each) * r.uniform(.74, 1.26, n * each); lean = np.zeros((n, 3)) if lean is None else lean; lean = np.repeat(lean, each, 0); m = len(P); P = P + r.normal(0, .06, (m, 3)) * [1, 0, 1] * (each > 1); a = r.uniform(0, 2 * math.pi, m); f = np.stack([np.cos(a), np.zeros(m), np.sin(a)], 1); g = unit(UP + lean + r.normal(0, wild, (m, 3)) * [1, .2, 1]); f = unit(f - g * (f * g).sum(1)[:, None])
        w = fbm(P, 9, 31); t = np.stack([.88 + .26 * w, .95 + .10 * w, 1.02 - .22 * w], 1) * (np.broadcast_to(tone, m) if np.ndim(tone) == 0 else np.repeat(tone, each))[:, None] * r.uniform(.90, 1.10, m)[:, None] * self.green; c = np.array(cells)[r.integers(0, len(cells), m)]
        self.tufts.add(P - g * .02 * size[:, None], g, f, size, list(c), unit(N * .8 + UP * .5 + f * .1), r.uniform(.85, 1.15, m), r.uniform(.0, .45, m), 0, self.sky(P, N), 1, 0, stiff, np.clip(t * self.lift(P), 0, 2))

    def fern(self, P, N, size, off=None, tone=1.0, cells=('fern0', 'fern1'), fronds=(6, 10)):
        r = self.r; n = len(P)
        if not n: return
        k = r.integers(*fronds, n); s = np.repeat(np.broadcast_to(size, n), k); i = np.repeat(np.arange(n), k); q = np.concatenate([np.arange(v) / v for v in k]); m = len(i); a = q * 2 * math.pi + r.uniform(0, 6.28, n)[i] + r.normal(0, .22, m); d = np.stack([np.cos(a), np.zeros(m), np.sin(a)], 1)
        if off is not None: d = unit(d + unit(off + 1e-6)[i] * .55)                                                        # away from the wall
        rise = r.uniform(.75, 1.5, m); g = unit(d + UP * rise[:, None]); f = unit(np.cross(np.cross(g, UP) + 1e-5, g)); f *= np.sign(f[:, 1:2] + 1e-9); sz = s * r.uniform(.80, 1.15, m); o = self.sky(P, N)[i]
        t = self.green * (r.uniform(.88, 1.12, n)[i] * r.uniform(.93, 1.07, m) * tone)[:, None]
        self.leaves.add(P[i] + d * .03, g, f, sz, list(np.array(cells)[r.integers(0, len(cells), m)]), unit(UP * 1.0 + d * .55 + f * .25), r.uniform(.92, 1.15, m), -r.uniform(.62, .98, m), .22, o * np.interp(rise, [.75, 1.5], [.82, 1]), 1, 0, .55, np.clip(t * self.lift(P[i]), 0, 2))

    def flower(self, P, N, size, cell, tone=1.0, each=1):
        r = self.r; n = len(P)
        if not n: return
        P, N = np.repeat(P, each, 0), np.repeat(N, each, 0); m = len(P); a = r.uniform(0, 6.28, m); f = np.stack([np.cos(a), np.zeros(m), np.sin(a)], 1); g = unit(UP + r.normal(0, .12, (m, 3))); f = unit(f - g * (f * g).sum(1)[:, None]); sz = np.repeat(np.broadcast_to(size, n), each) * r.uniform(.78, 1.2, m); cell = cell if isinstance(cell, (list, tuple, np.ndarray)) else [cell]
        self.tufts.add(P, g, f, sz, list(np.array(cell)[r.integers(0, len(cell), m)]), unit(N + UP + f * .2), 1, r.uniform(0, .25, m), 0, np.minimum(self.sky(P, N) * 1.1, 1), 1, 0, .8, np.clip(np.ones((m, 3)) * tone * self.lift(P), 0, 2))

    def cushion(self, P, N, size, cells=('moss0', 'moss1'), tone=1.0, sink=.10):
        """Low mounds: two or three crossed cards."""
        r = self.r; n = len(P)
        if not n: return
        i = np.repeat(np.arange(n), 3); m = len(i); a = r.uniform(0, 3.14, n)[i] + np.tile([0, 1.05, 2.1], n); f = np.stack([np.cos(a), np.full(m, .15), np.sin(a)], 1); g = unit(N[i] + r.normal(0, .07, (m, 3))); f = unit(f - g * (f * g).sum(1)[:, None]); sz = np.broadcast_to(size, n)[i] * r.uniform(.9, 1.1, m)
        self.tufts.add(P[i] - g * (sz * sink)[:, None] + f * (sz * .05)[:, None], g, f, sz, list(np.array(cells)[r.integers(0, len(cells), n)[i]]), unit(N[i] + UP * .4 + f * .3), 1, .1, 0, self.sky(P, N)[i], 1, 0, .1, np.clip(self.green * (r.uniform(.88, 1.14, n)[i] * tone)[:, None], 0, 2))

    def mat(self, P, N, size, tone=1.0, cell='cover'):
        """A flat rosette of small leaves on the ground or on a wall."""
        r = self.r; n = len(P)
        if not n: return
        a = r.uniform(0, 6.28, n); q = np.stack([np.cos(a), np.zeros(n), np.sin(a)], 1); g = unit(q - N * (q * N).sum(1)[:, None]); sz = np.broadcast_to(size, n) * r.uniform(.8, 1.2, n); self.tufts.add(P + N * .035 - g * (sz * .5)[:, None], g, N, sz, cell, N, 1, -.08, 0, self.sky(P, N), 1, 0, 0, np.clip(self.green * (r.uniform(.85, 1.15, n) * tone)[:, None], 0, 2))

    def shrub(self, P, size, tone=1.0, tall=1.0, seed=1):
        """Clipped evergreen: a round or pointed body of small leaves."""
        R = size / 2; M = [Mass(np.asarray(P) + UP * R * tall * .92, (R, R * tall, R), seed, 5, .42)] if tall < 1.3 else [Mass(np.asarray(P) + UP * R * (.7 + 1.05 * k), (R * (1 - .27 * k), R * .85, R * (1 - .27 * k)), seed + k, 4, .4) for k in range(3)]
        c = crown(M, size * .30, 1.0, seed, twigs=0, clip=True, tints=[self.green * tone * (1.12 if self.bright is not None and self.bright(np.asarray(P)[None])[0] else 1.05)]); q = c.all(); q['cell'] = np.where(self.r.random(c.n) < .5, INDEX['box0'], INDEX['box1']); q['sway'] = np.full(c.n, .06); c.d = {k: [v] for k, v in q.items()}; self.shrubs.extend(c)

    def trail(self, P, D, length, tone=1.0, width=1.0):
        """Shoots that spill over an edge along D and then hang."""
        r = self.r; n = len(P)
        if not n: return
        f = unit(D * 1 + UP * .25 + r.normal(0, .35, (n, 3)) * [1, .2, 1]); g = unit(-UP + D * .28 + r.normal(0, .08, (n, 3))); f = unit(f - g * (f * g).sum(1)[:, None]); sz = np.broadcast_to(length, n) * r.uniform(.75, 1.25, n)
        self.leaves.add(P + D * .12 + UP * .04, g, f, sz, list(np.where(r.random(n) < .5, 'strand0', 'strand1')), unit(D + UP * .4), width, .16, 0, .85, 1, 0, .6, np.clip(self.green * (r.uniform(.88, 1.12, n) * tone)[:, None], 0, 2))


def bare(c, x, z, rad):
    """Takes away every card that stands inside a disc."""
    a = c.all(); k = np.hypot(a['at'][:, 0] - x, a['at'][:, 2] - z) > rad; c.d = {n: [v[k]] for n, v in a.items()}; c.n = int(k.sum())

def upper():
    t0 = time.time(); r = np.random.default_rng(11); W = World(['castles/*.glb', 'islands/hero*.glb', 'islands/ledge*.glb', 'flora/tree_gate.glb']); A = Garden(W, r); G = Ground(W, (-96, -92, 96, 90), .25, -2.6, 2.2)
    # inside the walls: a triangle fan is not needed, the lawn between the four corner towers is enough
    inside = lambda P: (P[:, 2] < np.interp(P[:, 0], [-60, -36, -28, -6, 47, 62], [8, 57, 62, 65, 56, 0])) & (P[:, 0] > np.interp(P[:, 2], [-60, 8, 57], [-32, -60, -36])) & (P[:, 0] < 60) & (P[:, 2] > -60)
    A.bright = lambda P: inside(P).astype(float)
    show = lambda P: step(-30, 5, P[:, 2]) * .91 + .09                         # what the sample cameras see gets the detail
    print(f'[scatter] ground {G.g.mean():.0%}, {time.time() - t0:.1f}s'); rim = lambda D: np.minimum(D['rim'], 90)
    foot = lambda D: np.minimum(np.minimum(D['wall'], D['rock'] * 1.1), D['bark'] * 1.3)
    soft = G.soft

    # long grass: at wall feet, around rocks and roots, in drifts outside the walls, along the rim
    P, N, D = G.points(.27, lambda D, P: show(P) * (step(1.25, .35, foot(D) + (fbm(P, 3.1, 3) - .5) * 1.7) + (~inside(P)) * (step(.55, .64, fbm(P, 11, 5)) * .75 + step(2.6, .6, rim(D)) * .75)), r, soft); d = foot(D); big = np.interp(d, [0, .5, 1.6], [.86, .66, .52]) * np.interp(fbm(P, 5, 9), [.25, .75], [.75, 1.25]); out = G.out[D['i'][:, 0], D['i'][:, 1]]; near = step(2.2, .3, rim(D))[:, None]
    A.grass(P, N, big, ('grass_long0', 'grass_long0', 'grass_long1', 'grass_mid0'), .98, unit(out + 1e-6) * near * .75)
    # middle grass: the hem of the long grass, scattered patches
    P, N, D = G.points(.21, lambda D, P: show(P) * (step(1.9, .6, foot(D) + (fbm(P, 2.3, 4) - .5) * 2.4) * .85 + (~inside(P)) * step(.50, .60, fbm(P, 9, 5)) * .72 + inside(P) * step(.56, .64, fbm(P, 6, 15)) * .7), r, soft); A.grass(P, N, .38, ('grass_mid0', 'grass_mid1'), 1.04)
    # short grass: keeps the lawn from being a flat colour, thin in the calm middle
    P, N, D = G.points(.23, lambda D, P: show(P) * ((~inside(P)) * (.02 + .75 * step(.47, .56, fbm(P, 9, 5))) + inside(P) * (.02 + .70 * step(.53, .61, fbm(P, 6, 15)))), r, soft); A.grass(P, N, .21, ('grass_low0', 'grass_low1', 'grass_low1', 'grass_low0', 'grass_low1', 'grass_low0', 'grass_low1', 'grass_low0', 'grass_low1'), 1.08)
    # ferns: the big one in the corner, smaller ones beside it, always in the shade of a wall or rock
    shade = lambda P: step(.25, .7, 1 - W.sky(P + UP * .3, np.broadcast_to(UP, P.shape), 7, 20)) if len(P) else np.zeros(0)
    P, N, D = G.points(.95, lambda D, P: show(P) * step(1.3, .4, foot(D)) * step(.16, .42, D['corner'] + (fbm(P, 4, 41) - .5) * .5), r, soft); off = G.off[D['i'][:, 0], D['i'][:, 1]]; A.fern(P, N, np.interp(D['corner'], [.2, .6], [.55, 1.15]) * r.uniform(.8, 1.2, len(P)), off)
    P, N, D = G.points(.62, lambda D, P: show(P) * step(1.5, .4, foot(D)) * step(.55, .8, fbm(P, 5, 43)) * .8, r, soft); off = G.off[D['i'][:, 0], D['i'][:, 1]]; A.fern(P, N, r.uniform(.38, .62, len(P)), off, 1.05)
    P, N, D = G.points(.9, lambda D, P: show(P) * step(1.2, .4, foot(D)) * step(.58, .8, fbm(P, 6, 47)) * .7, r, soft); A.fern(P, N, r.uniform(.45, .75, len(P)), None, .92, ('broad',), (3, 5))
    P, N, D = G.points(2.0, lambda D, P: inside(P) * step(1.7, .9, D['wall']) * step(.35, .8, D['wall']) * step(2.0, 3.4, D['hard']) * step(.50, .62, fbm(P, 9, 111)) * (P[:, 2] > 25), r, soft)
    for i, q in enumerate(P[:44]): A.shrub(q - UP * .12, r.uniform(1.0, 1.9), r.uniform(.92, 1.12), .86, seed=i)
    P, N, D = G.points(2.6, lambda D, P: (~inside(P)) * show(P) * (step(2.2, .8, np.minimum(D['rock'], D['wall'])) * .34) * step(1.2, 2.5, rim(D)), r, soft)
    for i, q in enumerate(P[:60]): A.shrub(q - UP * .15, r.uniform(.9, 2.0), r.uniform(.95, 1.15), .80, seed=i + 60)
    # flowers in small drifts: one colour each, on the sunny side of things
    kinds = KINDS; fo = np.array(LAYOUT['heroCastle']['fountain']['pos'], float); seeds = [(fo + [math.cos(a) * q, 0, math.sin(a) * q], k) for a, q, k in ((.35, 9.0, 0), (.95, 9.6, 2), (1.75, 9.2, 1), (2.5, 9.6, 0), (3.1, 9.2, 3), (3.8, 10, 2), (5.6, 9.4, 1), (6.1, 10, 3))]
    P, N, D = G.points(6.2, lambda D, P: show(P) * (step(3.5, 1.0, foot(D)) * .8 + (~inside(P)) * .22), r, soft); seeds += [(p, int(r.choice(5, p=[.16, .20, .26, .16, .22]))) for p in P]; S = np.array([s for s, _ in seeds]); K = np.array([k for _, k in seeds]); far_ = np.min(np.hypot(S[:, :1] - np.array(BOUQUETS)[:, 0], S[:, 2:] - np.array(BOUQUETS)[:, 1]), 1) > 2.6; S, K = S[far_], K[far_]; T = cKDTree(S[:, [0, 2]]); rad = r.uniform(1.0, 2.1, len(S))
    def drift(D, P): d, i = T.query(P[:, [0, 2]]); D['k'] = K[i]; return step(1, .72, d / rad[i] + (fbm(P, 1.4, 51) - .5) * .7) * step(.18, .4, foot(D))          # clear groups with an edge, no single dots
    P, N, D = G.points(.30, drift, r, soft)
    for k, (c, s) in enumerate(kinds): q = D['k'] == k; A.flower(P[q], N[q], s, c)
    P, N, D = G.points(.55, lambda D, P: show(P) * (step(1.5, .3, rim(D)) * step(.5, .7, fbm(P, 5, 61)) * .9 + step(.8, .2, D['rock']) * .35), r, soft); A.cushion(P, N, .42, ('heather',), 1.05, .03)
    heroes(A, G, r, S)
    # moss and small leaves right at the foot of walls and between roots, mushrooms where it stays damp
    P, N, D = G.points(.36, lambda D, P: show(P) * step(.55, .15, foot(D)) * .55, r); A.cushion(P, N, r.uniform(.22, .42, len(P)), tone=.98)
    P, N, D = G.points(.5, lambda D, P: show(P) * step(1.4, .3, foot(D)) * .35 * step(.45, .6, fbm(P, 3, 77)), r, soft); A.mat(P, N, .55)
    P, N, D = G.points(1.0, lambda D, P: show(P) * (step(1.6, .4, D['bark']) * .5 + step(.8, .3, D['wall']) * step(.7, .8, fbm(P, 4, 71))), r, soft); A.flower(P, N, .30, ('mushroom0', 'mushroom0', 'mushroom1'))
    # over the rim: shoots that hang down in front of the rock
    P, N, D = G.points(.5, lambda D, P: show(P) * step(.45, .1, rim(D)) * step(.42, .62, fbm(P, 6, 81)), r, soft); o = unit(G.out[D['i'][:, 0], D['i'][:, 1]] * [1, 0, 1] + 1e-6); A.trail(P, o, r.uniform(.8, 2.3, len(P)))

    # a beard of long grass on the lip that s_bridge and s_hero look at: it bends over the edge and hides the cut of the turf
    lip = np.isin(W.mat, SOFT) & (W.N[:, 1] < .62) & (W.N[:, 1] > -.5) & (W.C[:, 2] > 50) & (W.C[:, 0] < 64) & (W.C[:, 1] > -5); P, N, _ = W.samples(gap=.34, seed=8, faces=lip, clear=.05); k = (P[:, 2] > np.interp(P[:, 0], [-60, -30, 47, 64], [66, 68, 62, 50])); P, N = P[k], N[k]; n = len(P); o = unit(N * [1, 0, 1] + 1e-6); g = unit(-UP + o * r.uniform(.25, .75, (n, 1)) + r.normal(0, .16, (n, 3))); w = fbm(P, 4.5, 85); print(f'[scatter] beard of the lip: {n}')
    A.tufts.add(P - g * .05 + N * .03, g, unit(o + UP * .35 + r.normal(0, .2, (n, 3))), np.interp(w, [.3, .7], [.40, .80]) * r.uniform(.8, 1.25, n), list(np.array(['grass_long0', 'grass_mid0', 'grass_mid1', 'grass_long0'])[r.integers(0, 4, n)]), unit(N + UP * .5), r.uniform(.9, 1.2, n), r.uniform(-.3, .1, n), 0, A.sky(P, N), 1, 0, .6, np.stack([.80 + .20 * w, .88 + .12 * w, .92 - .10 * w], 1) * r.uniform(.86, 1.1, n)[:, None])

    # bridge and paved places: only in joints, along the parapets and in broken corners
    B = Ground(W, (-26, 66, -10, 128), .06, -2.6, 2.6, wall=.3); q = B.hard; edge = lambda D: D['wall']; wild = lambda P: step(.40, .62, fbm(P, 5.5, 91))
    P, N, D = B.points(.11, lambda D, P: wild(P) * step(.012, .035, D['deep']) * (step(1.3, .1, edge(D)) * .5 + .05) + step(.12, .03, edge(D)) * wild(P) * .35, r, q); A.grass(P - UP * .02, N, np.interp(edge(D), [0, .8], [.30, .16]), ('grass_mid0', 'grass_low0', 'grass_low1', 'grass_mid1'), 1.02, wild=.3)
    P, N, D = B.points(.16, lambda D, P: (step(.012, .03, D['deep']) * step(1.6, .2, edge(D)) * .5 + step(.10, .03, edge(D)) * .45) * step(.36, .6, fbm(P, 4, 93)), r, q); A.cushion(P, N, r.uniform(.12, .26, len(P)), tone=1.0, sink=.2)
    P, N, D = B.points(.85, lambda D, P: step(.22, .06, edge(D)) * step(.5, .68, fbm(P, 5, 95)), r, q); A.fern(P, N, r.uniform(.30, .62, len(P)), B.off[D['i'][:, 0], D['i'][:, 1]])
    P, N, D = B.points(.7, lambda D, P: step(.3, .06, edge(D)) * step(.62, .72, fbm(P, 4, 97)), r, q); A.flower(P, N, .30, ('flower_butter1', 'flower_white0'))
    # the hem of the paving: tufts and clover root in the turf and lie 10 to 20 cm over the edge. The border comes from the models, so it is right again after every build
    E = Ground(W, (-56, 24, 46, 68), .07, -2.6, 2.2); gh = ndi.gaussian_filter(E.D['hard'], 2); to = -np.stack([np.gradient(gh, axis=0), np.zeros(E.S), np.gradient(gh, axis=1)], -1); toward = lambda D: unit(to[D['i'][:, 0], D['i'][:, 1]] + 1e-7)
    paved = ndi.uniform_filter(E.hard.astype(float), int(1.3 / E.h)); between = lambda D: step(.62, .74, paved[D['i'][:, 0], D['i'][:, 1]])             # 1 = in a joint in the middle of the paving: green only in a few patches there, so the slabs read as calm planes
    hem = lambda D, P: inside(P) * (D['hard'] < .11) * (.55 + .45 * step(.35, .55, fbm(P, 1.7, 131))) * (1 - between(D) * (.93 - .75 * step(.56, .66, fbm(P, 3.4, 139))))
    P, N, D = E.points(.11, hem, r, E.soft); q = toward(D); A.grass(P + q * .08, N, r.uniform(.30, .50, len(P)) * np.interp(fbm(P, 2.2, 133), [.3, .7], [.75, 1.2]), ('grass_low0', 'grass_low1', 'grass_mid0', 'grass_low1'), 1.06, q * .62, 1, wild=.18); print(f'[scatter] hem of the paving: {len(P)} tufts')
    P, N, D = E.points(.30, lambda D, P: hem(D, P) * step(.44, .58, fbm(P, 2.6, 135)), r, E.soft); q = toward(D); P2 = P + q * .07; t, _ = W.cast(P2 + q * .08 + UP * .5, np.broadcast_to(-UP, P2.shape)); P2[:, 1] = np.maximum(P[:, 1], P2[:, 1] + np.where(t > .3, .5 - t, 0)); A.mat(P2, np.broadcast_to(UP, P2.shape), r.uniform(.30, .46, len(P)), .96)
    P, N, D = E.points(.42, lambda D, P: hem(D, P) * step(.52, .64, fbm(P, 3.1, 137)), r, E.soft); A.cushion(P + toward(D) * .06, N, r.uniform(.16, .28, len(P)), tone=1.02, sink=.15)
    # what the air camera sees from far: the lawn east of the castle
    F = Garden(W, r); meadow(F, G, r, [('long', 73, 41, 7, 3.6, .3), ('long', 66, 50, 4.5, 2.6, .2), ('long', 80, 28, 7, 3.4, 1.2), ('long', 70, 22, 6, 2.6, .5), ('long', 86, 0, 6, 3.2, 1.3), ('long', 72, 4, 7, 3, .1), ('long', 58, 38, 3, 4.5, 0), ('long', 80, -14, 8, 4, .4), ('ivory', 69, 45, 3.6, 1.5, .25), ('teal', 77.5, 34, 3.4, 1.6, 1.0), ('gold', 74, 15, 3.0, 1.3, .3), ('ivory', 82, 23, 3.0, 1.3, 1.1), ('teal', 63, 46, 2.6, 1.3, .2), ('teal', 80, 5, 3.4, 1.5, .4), ('gold', 65, 31, 2.4, 1.2, .3)],
           [(62.5, 41, 2.6), (64.6, 39.4, 1.8), (60.8, 49, 1.9), (77.5, 21, 2.5), (75.2, 19.6, 1.7), (79.5, 31, 2.0), (70, 9.5, 2.3), (72.4, 8.4, 1.6), (86.5, 9, 1.9), (68.5, 36, 1.7), (79, -4, 2.6)], keep=lambda P: ~inside(P) & (P[:, 0] > 54)); hang(F, r); far = [Cards().extend(c, move=HERO) for c in (F.tufts, F.leaves, F.shrubs)]
    halfway(r, far)
    sockets(W, A, r)
    for c in (A.tufts, A.leaves, A.shrubs): bare(c, -19.5, 56.5, 3.4)                # the gold crown before the gate stays free
    at = lambda c: Cards().extend(c, move=HERO); print(f'[scatter] {A.tufts.n:,} tufts, {A.leaves.n:,} fronds, {time.time() - t0:.1f}s'); small, tall = split(A.tufts, .5); short, long_ = split(A.leaves, .62); tall.extend(short); fs, fl = split(far[1], 1.0); fs.extend(far[0]); write('flora/ground.bin', by_zone([Group('ground', 'quad', at(small), 72), Group('ground', 'card', at(tall), 100), Group('ground', 'long', at(long_), 160), Group('canopy', 'quad', at(A.shrubs), 160)]) + [Group('drift', 'card', fs, 90), Group('drift', 'long', fl, 200), Group('canopy', 'quad', far[2], 100)])

KINDS = [(('flower_coral0', 'flower_coral1'), .46), (('flower_butter0', 'flower_butter1'), .40), (('flower_white0',), .40), (('flower_lilac0',), .78), (('flower_teal0', 'flower_teal1'), .42)]; NAMES = dict(coral=0, gold=1, ivory=2, lilac=3, teal=4)

# clear groups at the focal points: x, z, kind, size of the group. Ferns: x, z, height. Each looks for the nearest soil, so it follows the models
BOUQUETS = [(-11.9, 45.6, 0, 1.45), (-9.4, 43.6, 3, .9), (-29.9, 48.0, 0, 1.3), (-31.0, 46.0, 3, 1.0), (-27.0, 54.4, 2, 1.2), (-9.4, 58.6, 0, 1.3), (-6.8, 59.8, 2, 1.1), (-11.5, 73.0, 0, 1.0), (-8.6, 73.6, 2, .9)]
FANS = [(-31.9, 53.2, 1.30), (-33.2, 52.2, .85), (-6.4, 62.0, 1.20), (-5.4, 61.4, .80), (-9.8, 72.0, 1.05), (-37.2, 45.0, 1.1)]

def soil(G, x, z, reach=1.6):
    a, b = np.nonzero(G.soft & (np.hypot(G.x[:, None] - x, G.z[None] - z) < reach) & (np.minimum(G.D['wall'], G.D['rock']) > .22))
    if not len(a): return None
    i = np.argmin(np.hypot(G.x[a] - x, G.z[b] - z)); return np.array([G.x[a[i]], G.y[a[i], b[i]], G.z[b[i]]])

def heroes(A, G, r, S):
    for x, z, k, s in BOUQUETS:
        c = soil(G, x, z)
        if c is None: print('[scatter] no soil for flowers at', x, z); continue
        cells, size = KINDS[k]; n = int(15 * s); f = np.sqrt((np.arange(n) + .5) / n); a = np.arange(n) * 2.39996 + r.uniform(0, 6); P = c + np.stack([np.cos(a) * f * .78, np.zeros(n), np.sin(a) * f * .56], 1) * s + r.normal(0, .035, (n, 3)) * [1, 0, 1]; q = np.array([soil(G, p[0], p[2], .3) is not None for p in P]); P, f = P[q], f[q]; N = np.broadcast_to(UP, P.shape)
        A.flower(P, N, size * (1.05 if k == 3 else 1.40) * np.interp(f, [0, 1], [1.16, .80]), cells, 1.10); m = 9; a = np.arange(m) / m * 6.283 + r.normal(0, .15, m); P = c + np.stack([np.cos(a) * .92, np.zeros(m), np.sin(a) * .68], 1) * s; q = np.array([soil(G, p[0], p[2], .3) is not None for p in P]); A.grass(P[q], np.broadcast_to(UP, P[q].shape), .34, ('grass_mid1', 'grass_low1'), .96, np.stack([np.cos(a), a * 0, np.sin(a)], 1)[q] * .5, wild=.12)
    for x, z, h in FANS:
        c = soil(G, x, z)
        if c is None: print('[scatter] no soil for a fern at', x, z); continue
        i, j = int((c[0] - G.box[0]) / G.h), int((c[2] - G.box[1]) / G.h); A.fern(c[None], UP[None], h, G.off[i, j][None], 1.08, ('fern0', 'fern1'), (9, 11)); A.fern(c[None], UP[None], h * .62, G.off[i, j][None], 1.2, ('fern0', 'fern1'), (5, 6))

def meadow(F, G, r, drifts, shrubs, keep=None):
    """Planned lawn for places that are mostly seen from the air: drifts of long grass and flowers as ellipses (kind, x, z, half length, half width, turn) with a frayed edge, round shrubs (x, z, size)."""
    keep = keep or (lambda P: np.ones(len(P), bool))
    for kind, x, z, a, b, turn in drifts:
        def dens(D, P): u, v = P[:, 0] - x, P[:, 2] - z; c, s_ = math.cos(turn), math.sin(turn); D['e'] = np.hypot((u * c + v * s_) / a, (v * c - u * s_) / b) + (fbm(P, 2.4, 141) - .5) * .8; return keep(P) * (D['e'] < 1) * step(.15, .5, np.minimum(D['wall'], D['rock']) + .2)
        P, N, D = G.points(.46 if kind == 'long' else .38, dens, r, G.soft & (np.abs(G.x[:, None] - x) < 1.6 * max(a, b)) & (np.abs(G.z[None] - z) < 1.6 * max(a, b))); e = np.clip(D['e'], 0, 1)
        if kind == 'long': F.grass(P, N, np.interp(e, [0, .6, 1], [1.25, 1.0, .5]), ('grass_long0', 'grass_long1', 'grass_long0'), 1.10, np.array([.22, 0, -.05]) * np.ones((len(P), 1)), wild=.16)
        else: cells, size = KINDS[NAMES[kind]]; F.flower(P, N, size * 1.45 * np.interp(e, [0, 1], [1.1, .8]), cells, 1.12); k = r.random(len(P)) < .5; F.grass(P[k], N[k], .42, ('grass_mid0', 'grass_mid1'), 1.0)
    for i, (x, z, size) in enumerate(shrubs):
        a, b = int((x - G.box[0]) / G.h), int((z - G.box[1]) / G.h)
        if not G.soft[a, b]: print('[scatter] shrub without turf', x, z); continue
        F.shrub(np.array([x, G.y[a, b] - .12 * size, z]), size, r.uniform(.94, 1.12), .84, seed=i + 200)

def halfway(r, far):
    """Halfway Rock: the middle from the landing to the shrine stays clear, everything grows at the rim, around the stones and in a few drifts."""
    I = next(i for i in LAYOUT['islands'] if i['id'] == 'halfway'); W = World(['islands/halfway.glb']); F, A = Garden(W, r), Garden(W, r); G = Ground(W, (-14, -13, 14, 13), .12, -3, 2.4); clear = lambda P: (np.abs(P[:, 0]) > 2.3 + .5 * np.sin(P[:, 2])) | (P[:, 2] > 5.5); foot = lambda D: np.minimum(D['wall'], D['rock'])
    meadow(F, G, r, [('long', 6.5, 4.6, 4.2, 2.0, -.5), ('long', 8.0, -4.4, 3.0, 2.0, .7), ('long', -7.5, -3.4, 2.4, 3.8, .2), ('long', -2.5, 8.8, 4.0, 1.4, .1), ('ivory', 4.6, 7.6, 2.0, 1.0, -.3), ('teal', 9.6, .6, 1.3, 2.0, .1), ('gold', 5.0, -1.8, 1.5, .9, .4), ('teal', -5.6, 1.6, 1.7, 1.0, .3), ('ivory', -6.4, -6.6, 1.8, 1.0, .5)], [(9.9, 3.6, 1.7), (8.6, 5.0, 1.15), (-9.2, .6, 1.6), (4.4, -7.8, 1.3), (-4.6, 7.2, 1.2)], clear)
    P, N, D = G.points(.24, lambda D, P: clear(P) * np.clip(step(.7, .1, foot(D)) + step(1.0, .15, D['rim']) * .7 + step(.52, .62, fbm(P, 3.2, 151)) * .6, 0, 1), r, G.soft); A.grass(P, N, np.interp(np.minimum(foot(D), D['rim']), [0, 1], [.46, .24]), ('grass_mid0', 'grass_mid1', 'grass_low1', 'grass_low0'), 1.05); F.tufts.extend(A.tufts)
    P, N, D = G.points(.7, lambda D, P: clear(P) * step(.6, .1, foot(D)) * .7, r, G.soft); F.fern(P, N, r.uniform(.4, .75, len(P)), G.off[D['i'][:, 0], D['i'][:, 1]])
    P, N, D = G.points(.55, lambda D, P: step(.4, .1, D['rim']) * step(.40, .6, fbm(P, 4, 153)), r, G.soft); F.trail(P, unit(G.out[D['i'][:, 0], D['i'][:, 1]] * [1, 0, 1] + 1e-6), r.uniform(.8, 2.0, len(P)))
    for c, q in zip(far, (F.tufts, F.leaves, F.shrubs)): c.extend(q, move=I['pos'])

def hang(F, r):
    """Roots and near cliff as s_down sees them: moss where rain runs down, ferns in the crooks, bunches of vines."""
    W = World(['islands/roots.glb', 'islands/hero*.glb', 'castles/bridge*.glb', 'flora/tree_gate.glb']); X, Y = np.meshgrid(np.arange(-60, 1100, 5.5), np.arange(-40, 1120, 5.5)); px = np.stack([X.ravel(), Y.ravel()], 1); eye, d = rays('s_down', px); eye = eye - HERO; t, f = W.cast(np.broadcast_to(eye, d.shape), d); k = (f >= 0) & (t < 78) & (t > 9) & np.isin(W.mat[f], ('bark', 'rock_cliff')); P, N, t = (eye + d * t[:, None])[k], W.N[f[k]], t[k]; N = np.where((N * d[k]).sum(1)[:, None] > 0, -N, N); bark = W.mat[f[k]] == 'bark'
    up = N[:, 1] + .35 * (-(N * d[k]).sum(1)); w = fbm(P + P[:, 1:2] * [.6, 0, .5], 4.2, 161); print(f'[scatter] s_down sees {len(P)} places on roots and cliff, {bark.mean():.0%} root')
    def held(p, n, size):                                                       # the plant sits on something at least as wide as itself
        x = unit(np.cross(n, [.31, .2, .93])); y = np.cross(n, x); k = np.zeros(len(p))
        for a_ in np.arange(6) * math.pi / 3: tt, _ = W.cast(p + n * .35 + (x * math.cos(a_) + y * math.sin(a_)) * (size * .36)[:, None], -n); k += tt < .75
        return k >= 6
    def backed(q, depth=2.2):                                                   # behind this place, as the camera sees it, there is rock or root close by
        e = q - eye; l = np.linalg.norm(e, axis=1); tt, _ = W.cast(np.broadcast_to(eye, q.shape), e / l[:, None]); return np.isfinite(tt) & (tt < l + depth)
    m = np.nonzero(r.random(len(P)) < step(.44, .60, w) * step(-.15, .35, up))[0]; m = m[thin(P[m], .42, r)]; sz = r.uniform(.6, 1.15, len(m)); k = held(P[m], N[m], sz); sz[~k] *= .5; k = k | held(P[m], N[m], sz); m, sz = m[k], sz[k]; F.green = np.array([1.06, .98, .62]); F.mat(P[m], N[m], sz, .92); q = r.random(len(m)) < .7; F.cushion(P[m[q]], unit(N[m[q]] + UP * .5), sz[q] * .72, tone=1.02, sink=.20); F.green = np.ones(3)
    m = np.nonzero((r.random(len(P)) < step(.46, .62, w)) & (up > -.05) & ~bark)[0]; m = m[thin(P[m], 3.4, r)]; sz = np.interp(t[m], [12, 60], [.55, 1.25]) * r.uniform(.8, 1.2, len(m)); k = held(P[m], N[m], sz) & backed(P[m] + unit(N[m] + UP) * (sz * .8)[:, None]); m, sz = m[k], sz[k]; F.fern(P[m], N[m], sz, N[m] * [1, 0, 1], 1.0, fronds=(6, 9))
    m = np.nonzero((np.abs(N[:, 1]) < .75) & (r.random(len(P)) < step(.40, .62, fbm(P, 5, 165))) & ~bark)[0]; m = m[thin(P[m], 4.2, r)]; b = np.repeat(m, 4); p = P[b] + r.normal(0, .22, (len(b), 3)); o = unit(N[b] * [1, 0, 1] + 1e-6); ln = np.minimum(r.gamma(4, .45, len(b)), 3.0) * np.interp(t[b], [12, 45], [.6, 1]); k = backed(p, .5) & backed(p - UP * (ln * .6)[:, None] + o * .2) & backed(p - UP * (ln * 1.1)[:, None] + o * .3); F.trail(p[k], o[k], ln[k], .80, .62); print(f'[scatter] roots: {len(m)} bunches of vines, {k.mean():.0%} of the shoots lie on rock')

def split(c, size):
    """Small plants get two triangles, big ones enough to bend."""
    a = c.all(); out = []
    small = (a['size'] < size) | (a['cell'] == INDEX['cover'])
    for m in (small, ~small):
        q = Cards(); q.n = int(m.sum()); q.d = {k: [v[m]] for k, v in a.items()}; out.append(q)
    return out

def sockets(W, A, r):
    """Cracks and ledges the builders marked."""
    for n, m, e in W.sockets:
        if not n.startswith('SKT_plant'): continue
        k = n.split('_')[2]; P = np.asarray(m)[:3, 3][None]; N = UP[None]; s = float(np.linalg.norm(np.asarray(m)[:3, 0])); t, _ = W.cast(P + UP * .3, -UP[None])
        if t[0] > .75: print('[scatter] no ground under', n, P[0].round(2)); continue
        if k == 'fern': A.fern(P, N, .55 * s)
        elif k == 'grass': A.grass(P, N, .40 * s, ('grass_mid0', 'grass_long0'), each=4)
        elif k == 'flower': A.flower(P, N, .40 * s, ('flower_butter1', 'flower_coral1', 'flower_white0'), each=3)
        elif k == 'moss': A.cushion(P, N, .30 * s)
        elif k == 'topiary': A.shrub(P[0] - UP * .05, 1.05 * s, tall=1.0 if s < 1 else 1.6, seed=int(abs(P[0, 0]) * 7))
        elif k == 'mushroom': A.flower(P, N, .30 * s, ('mushroom1', 'mushroom0'), each=1)

def spill(W, P, reach=.45, drop=1.0):
    """Direction in which the ground falls away next to P, and how far. No edge: length 0."""
    best, D = np.zeros(len(P)), np.zeros((len(P), 3))
    for a in np.arange(8) * math.pi / 4: d = np.array([math.cos(a), 0, math.sin(a)]); t, _ = W.cast(P + d * reach + UP * .15, np.broadcast_to(-UP, P.shape)); t = np.where(np.isfinite(t), t, 30); k = (t > drop) & (t > best); best[k] = t[k]; D[k] = d
    return D, best

def lower():
    """Tallow Row: few, tough plants. Dark teal green, only where water runs or light falls."""
    t0 = time.time(); r = np.random.default_rng(21); W = World(['undercity/alley*.glb']); A = Garden(W, r, green=(.70, .84, .88), dist=3.0); L = np.array(LAYOUT['undercity']['alley']['points'], float); t = np.linspace(0, len(L) - 1, 200); C = np.stack([np.interp(t, np.arange(len(L)), L[:, k]) for k in (0, 1)], 1); lane = cKDTree(C)
    G = Ground(W, (16, 114, 46, 194), .08, -.8, .45, top=1.7, wall=.25, soft=('cobble_wet', 'mud', 'moss')); on = lambda P: lane.query(P[:, [0, 2]])[0] < 3.6; foot = lambda D: D['wall']; off = lambda D: G.off[D['i'][:, 0], D['i'][:, 1]]
    damp = [np.asarray(m)[:3, 3] for n, m, e in W.sockets if n.startswith('SKT_drip')]; dt = cKDTree(np.array(damp)[:, [0, 2]]) if damp else None; wet = lambda P: step(2.6, .5, dt.query(P[:, [0, 2]])[0]) if dt else np.zeros(len(P))
    P, N, D = G.points(1.1, lambda D, P: on(P) * step(.45, .1, foot(D)) * np.clip(step(.58, .74, fbm(P, 5, 3)) * .8 + wet(P) * .7, 0, 1), r); A.fern(P, N, r.uniform(.32, .75, len(P)), off(D), .95)
    P, N, D = G.points(.24, lambda D, P: on(P) * step(.40, .06, foot(D)) * np.clip(step(.48, .66, fbm(P, 3.5, 5)) * .7 + wet(P) * .4, 0, 1), r); A.grass(P, N, np.interp(foot(D), [0, .4], [.32, .16]), ('grass_mid0', 'grass_mid1', 'grass_low0'), .92)
    P, N, D = G.points(.22, lambda D, P: on(P) * (step(.30, .06, foot(D)) * step(.48, .68, fbm(P, 3, 7)) * .5 + wet(P) * .15), r); A.cushion(P, N, r.uniform(.13, .30, len(P)), tone=.86, sink=.2)
    P, N, D = G.points(.8, lambda D, P: on(P) * step(.35, .08, foot(D)) * np.clip(wet(P) * .8 + step(.7, .8, fbm(P, 4, 9)) * .6, 0, 1), r); A.flower(P, N, .28, ('mushroom1', 'mushroom1', 'mushroom0'), (.86, .90, .95))
    # old stone: moss on its ledges, ferns in its joints, shoots that hang into the lane
    stone = np.isin(W.mat, ('stone_ruin', 'bone_plaster', 'stone_trim')) & (W.N[:, 1] > .45); q, n, f = W.samples(near=np.c_[C[:, 0], np.full(len(C), 5.0), C[:, 1]], radius=9.0, gap=.30, seed=4, faces=stone); stops = [(np.asarray(m)[:3, 3], float(e.get('radius', 1.5))) for n_, m, e in W.sockets if n_.startswith('SKT_ivy_stop')]; hi = q[:, 1] > .5
    for c_, R_ in stops: hi &= np.linalg.norm(q - c_, axis=1) > R_ * .95                                    # the stone face keeps its features free
    seat = sum((lambda t: (t > .02) & (t < .75))(W.cast(q + UP * .4 + np.array([a, 0, b]), np.broadcast_to(-UP, q.shape))[0]).astype(int) for a, b in ((.22, 0), (-.22, 0), (0, .22), (0, -.22))); hi &= seat >= 3          # not on the tip of a post
    q, n = q[hi], n[hi]; k = r.random(len(q)) < step(.42, .62, fbm(q, 2.2, 13)) * .7; A.cushion(q[k], n[k], r.uniform(.18, .40, k.sum()), tone=.88, sink=.2)
    d, h = spill(W, q); k = (h > 1.6) & (r.random(len(q)) < .55 * step(.40, .6, fbm(q, 2.0, 15))); A.trail(q[k], d[k], np.minimum(h[k] * .5, r.uniform(.5, 1.7, k.sum())), .92); k = (r.random(len(q)) < .035) & (n[:, 1] > .8) & (W.mat[f[hi]] == 'stone_ruin'); A.fern(q[k], n[k], r.uniform(.3, .6, k.sum()), None, .9)
    # brackets of fungus on damp walls and posts: few, big, in stacks beside pipes and drips. Blender models them (blender/flora/fungus.py)
    wood = np.isin(W.mat, ('wood_beam', 'wood_plank', 'brick_soot', 'plaster_grime', 'stone_ruin')) & (np.abs(W.N[:, 1]) < .3) & ((W.X.max(1) - W.X.min(1))[:, 1] > .25); at = [p for p in damp if p[1] < 7] + [np.asarray(m)[:3, 3] for n_, m, e in W.sockets if 'mushroom' in n_]; stacks = [(np.array([37.9, 1.62, 180.42]), np.array([1., 0, 0]), 1.0), (np.array([37.9, .75, 181.35]), np.array([1., 0, 0]), .8)]; out = []         # the first two frame the right side of s_alley
    if at:
        q, n, f = W.samples(near=np.array(at) * [1, .6, 1] + [0, .6, 0], radius=1.7, gap=.35, seed=6, faces=wood); ok = (q[:, 1] > .35) & (q[:, 1] < 3.2); q, n = q[ok], n[ok]; k = thin(q, 1.9, r); stacks += [(q[i] + n[i] * .6, -n[i], r.uniform(.6, .95)) for i in k[:16]]
    for g, (o, d, s) in enumerate(stacks):
        side = np.array([-d[2], 0, d[0]]); side = side / np.linalg.norm(side); hue = 'cyan' if g % 4 == 2 else 'violet'; y = 0
        for j, w in enumerate(np.array([.36, .46, .30, .38, .22][:5 if s > .7 else 4]) * s * r.uniform(.9, 1.1, 5)[:5 if s > .7 else 4]):
            O = o + side * ((-1) ** j * r.uniform(.03, .11) * s) + UP * y; y += w * r.uniform(.50, .72) + .03; t, i = W.cast(O[None], d[None])
            if not np.isfinite(t[0]) or t[0] > 1.6 or W.mat[i[0]] in ('glass_window', 'moss') or abs(W.N[i[0], 1]) > .5: continue
            nn = W.N[i[0]] * [1, 0, 1]; nn /= np.linalg.norm(nn); p0 = O + d * t[0]; tx = np.array([-nn[2], 0, nn[0]]); flat = [W.cast((p0 + nn * .25 + tx * a_ * w + UP * b_ * w)[None], -nn[None])[0][0] for a_, b_ in ((-.42, 0), (.42, 0), (0, -.25), (0, .2))]
            if nn @ -d < .8 or min(flat) < .20 or max(flat) > .30: continue               # it needs a flat piece of wall as wide as itself, never an edge or a window
            out.append(dict(group=g, at=(p0 - nn * .05).tolist(), n=nn.tolist(), size=float(w), hue=hue))
    json.dump(out, open(f'{ROOT}/.build/flora/fungus.json', 'w')); print(f'[scatter] {len(out)} fungus brackets')
    # the near eave at the left of s_up: one fern that hangs over the edge and a vine beside it. The place comes from the picture, so it stays on the roof when the house changes
    ys = np.arange(560, 1040, 3.); t, d = [], []
    for x in (262, 205, 318, 285):                                             # the outline of the roof: first thing below the sky
        eye, q = rays('s_up', np.c_[np.full(len(ys), x), ys]); u, _ = W.cast(np.broadcast_to(eye, q.shape), q); i = min(int(np.argmax(u < 7)) + 2, len(ys) - 1); t.append(u[i]); d.append(q[i])
    t, d = np.array(t), np.array(d)
    if (t < 7).all():
        P = eye + d * t[:, None]; o = unit((eye - P[0]) * [1, 0, 1]); P = P + UP * .05; A.fern(P[:1] - o * .05, UP[None], .30, o[None], .19, fronds=(7, 8)); A.cushion(P[[0, 1, 3]], np.broadcast_to(UP, (3, 3)), np.array([.20, .16, .18]), tone=.34)
        b = np.array([2, 2, 2, 3, 3, 1]); A.trail(P[b] + r.normal(0, .05, (6, 3)), np.broadcast_to(o, (6, 3)), np.array([.66, .50, .40, .36, .44, .32]), .24, .8)
    else: print('[scatter] s_up: no eave there', t)
    sockets(W, A, r); small, tall = split(A.tufts, .5); print(f'[scatter] lower: {A.tufts.n:,} tufts, {A.leaves.n:,} fronds, {time.time() - t0:.1f}s'); write('flora/lees.bin', [Group('ground', 'quad', small, 90), Group('ground', 'card', tall, 90), Group('ground', 'long', A.leaves, 120)])

if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if a in ('upper', 'all'): upper()
    if a in ('lower', 'all'): lower()
