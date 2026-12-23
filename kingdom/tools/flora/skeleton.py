"""Skeletons of the trees: strands, limbs, roots and canopy masses. The trunk sculptor (Blender) and the canopy generator read the same numbers.

Local space of a tree: three.js axes (X east, Y up, Z south), foot at the origin, metres.
The gate tree is designed in a turned frame, because both main cameras (bridge and air) see it from nearly the same side:
    s = to the right in the picture, d = towards the viewer (out over the abyss), y = up.
"""
import math
import numpy as np

RIGHT, NEAR = np.array([.77, 0, .64]), np.array([-.64, 0, .77]); RIGHT /= np.linalg.norm(RIGHT); NEAR /= np.linalg.norm(NEAR)
def sdy(s, d, y): return RIGHT * s + NEAR * d + np.array([0, y, 0.])

def smooth(pts, n=8):
    """Catmull-Rom, n points per span."""
    p = np.asarray(pts, float); m = len(p); out = []
    for i in range(m - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)]
        for k in range(n): t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-1]); return np.array(out)

class Mass:
    """One clear cloud of leaves: a few lobes over a flat underside."""
    def __init__(self, at, r, seed, lobes=6, puff=.52): self.at, self.r, self.seed, self.n, self.puff = np.asarray(at, float), np.asarray(r, float), seed, lobes, puff
    def lobes(self):
        """(K, 6): centre and radii. The first one is the body."""
        r = np.random.default_rng(self.seed); R = self.r; L = [np.r_[self.at + [0, -.05 * R[1], 0], R * [.80, .74, .80]]]; a0 = r.uniform(0, 6.28)
        for i in range(self.n):
            a = a0 + i * 2 * math.pi / self.n + r.normal(0, .22); up = r.uniform(.02, .55); k = self.puff * r.uniform(.82, 1.18); q = math.sqrt(1 - up * up) * (1 - k * .62); L.append(np.r_[self.at + [math.cos(a) * q * R[0], up * R[1] * .62, math.sin(a) * q * R[2]], np.array([R[0], R[1] * 1.12, R[2]]) * k])
        a = r.uniform(0, 6.28); L.append(np.r_[self.at + [math.cos(a) * .22 * R[0], .44 * R[1], math.sin(a) * .22 * R[2]], np.array([R[0], R[1] * 1.1, R[2]]) * self.puff * 1.05]); return np.array(L)

def gate():
    """The gate tree: 15.5 m high, 14.5 m wide, leaning out over the edge."""
    M = [Mass(sdy(.5, .3, 12.7), (3.15, 2.15, 2.9), 3, 6), Mass(sdy(-4.2, 1.5, 9.7), (3.0, 1.85, 2.7), 5, 6), Mass(sdy(4.5, -.4, 10.0), (2.75, 1.75, 2.5), 7, 5), Mass(sdy(1.5, 3.1, 7.6), (1.95, 1.2, 1.8), 9, 4), Mass(sdy(-6.4, -.4, 7.0), (1.55, .98, 1.45), 11, 4), Mass(sdy(-2.7, 2.7, 11.6), (1.25, .85, 1.2), 13, 3), Mass(sdy(6.7, -1.2, 8.7), (1.2, .75, 1.1), 15, 3)]
    axis = smooth([sdy(0, 0, -1.2), sdy(.05, 0, .2), sdy(.95, .05, 1.7), sdy(1.20, .30, 3.2), sdy(.45, .62, 4.7), sdy(-.25, .80, 5.8)], 8)
    limbs = [  # path in s, d, y; radii. Each carries on one strand of the trunk and bends like an elbow
        ([(-.25, .80, 5.0), (-1.7, 1.2, 6.3), (-2.2, 1.1, 7.7), (-3.9, 1.5, 8.2), (-4.6, 1.6, 9.6)], [.52, .42, .34, .24, .10]),
        ([(.15, .60, 5.0), (.65, .75, 7.1), (-.50, .55, 8.9), (.45, .35, 10.5), (.5, .3, 12.6)], [.50, .40, .33, .24, .09]),
        ([(.35, .45, 4.8), (1.7, .10, 6.5), (3.0, -.35, 6.9), (3.6, -.35, 8.5), (4.6, -.4, 9.8)], [.50, .40, .32, .23, .10]),
        ([(.55, .75, 4.4), (1.25, 1.7, 5.4), (1.15, 2.5, 6.3), (1.5, 3.1, 7.4)], [.36, .27, .21, .09]),
        ([(-2.0, 1.12, 7.1), (-3.3, .60, 6.75), (-4.7, .05, 6.85), (-5.7, -.2, 6.75), (-6.4, -.4, 7.4)], [.30, .23, .17, .12, .05])]
    twigs = [([(-3.6, 1.45, 8.4), (-2.9, 2.6, 9.3), (-3.0, 3.2, 10.0)], [.17, .11, .05]), ([(-3.4, 1.4, 8.3), (-4.6, .4, 9.2), (-5.7, .2, 10.1)], [.17, .11, .05]), ([(.0, .45, 9.8), (-1.3, .2, 11.2), (-1.7, -.2, 12.4)], [.19, .12, .05]), ([(.1, .4, 9.9), (1.4, .9, 11.0), (2.3, .7, 12.3)], [.19, .12, .05]), ([(3.0, -.35, 7.5), (3.4, .7, 8.6), (3.9, 1.0, 9.7)], [.16, .10, .05]), ([(3.5, -.35, 8.2), (5.0, -1.0, 8.9), (6.2, -1.0, 9.9)], [.16, .11, .05]), ([(.6, .65, 7.0), (1.5, -.6, 8.2), (1.9, -1.6, 9.6)], [.18, .12, .06])]
    P = lambda q: np.array([sdy(*v) for v in q])
    return dict(name='gate', masses=M, axis=axis, limbs=[(P(p), r) for p, r in limbs], twigs=[(P(p), r) for p, r in twigs], leaf=1.08, density=1.7)


# ------------------------------------------------------------------ wood
def woodwork(g, strands=4, turns=1.05, seed=1, wide=(1.10, .66, .52, .52, .62), thick=(.60, .50, .43, .42, .48), roots=9, reach=(2.4, 5.2), ground=None, spill=(), first=70, r0=.42):
    """Adds the list `wood` = (path, radii, blend, kind): rope strands that run on into limbs, and roots that grip the ground.
    ground(x, z) -> height, or None for flat. spill = directions (degrees in the s, d frame) of roots that hang over the rim."""
    r = np.random.default_rng(seed); A = g['axis']; n = len(A); f = np.linspace(0, 1, n); T = np.gradient(A, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; wood = []; feet = []; H = ground or (lambda x, z: 0.0)
    X = np.cross(T, NEAR); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(X, T); k = np.linspace(0, 1, len(wide)); L = g['limbs']; main = L[:strands]; top = A[-1]
    for i in range(strands):
        # where the strand has to arrive: at the side where its limb leaves
        P, R = main[i]; d = P[min(2, len(P) - 1)] - top; end = math.atan2(d @ Y[-1], d @ X[-1]); a = end - (1 - f) * turns * 2 * math.pi + .22 * np.sin(f * 7 + i * 2); o = np.interp(f, k, wide) * r.uniform(.92, 1.1); S = A + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * o[:, None]
        rad = np.interp(f, k, thick) * r.uniform(.86, 1.12); keep = S[:-3:3]; q = np.concatenate([keep, P[1:]]); rr = np.concatenate([rad[:-3:3], R[1:]]); wood.append((smooth(q, 5), np.interp(np.arange((len(q) - 1) * 5 + 1) / 5, np.arange(len(q)), rr), .11, 'strand')); feet.append((S[4], rad[4], a[4]))
    for P, R in L[strands:]: wood.append((smooth(P, 6), np.interp(np.linspace(0, len(P) - 1, (len(P) - 1) * 6 + 1), np.arange(len(P)), R), .22, 'limb'))
    for P, R in g['twigs']: wood.append((smooth(P, 5), np.interp(np.linspace(0, len(P) - 1, (len(P) - 1) * 5 + 1), np.arange(len(P)), R), .16, 'twig'))
    foot = A[np.argmin(np.abs(A[:, 1]))]; base = g.get('base', .8)
    for i in range(roots + len(spill)):
        over = i >= roots; ang = math.radians(spill[i - roots] if over else first + i * 360 / roots + r.normal(0, 9)); D = RIGHT * math.cos(ang) + NEAR * math.sin(ang); Z = np.array([-D[2], 0, D[0]]); ln = 9.5 if over else r.uniform(*reach); m = 14 if over else 8; w = r.uniform(-1, 1); q, rr = [], []; big = r0 * r.uniform(.8, 1.15) * (1.1 if over else 1); start = foot + D * base * .62; dry = 0; last = None
        for j in range(m + 1):
            t = j / m; p = start + D * ln * t + Z * (math.sin(t * 4.2 + w * 3) * .42 * ln / 4 * t + w * .5 * t * t * ln / 4); y = H(p[0], p[2])
            if not np.isfinite(y) or (last is not None and y < last - 1.2 and over): dry += 1; p = q[-1] + D * (.34 if dry == 1 else .02) - [0, .55 if dry > 1 else .28, 0] + Z * .10 * math.sin(dry * 1.3); y = None if not over else p[1]
            if y is None or dry > 6: break
            if not dry: last = y; p[1] = y + max(1.15 * base * (1 - t * ln / 1.5), 0) ** 1.6 + big * (.34 + .30 * math.sin(t * 9 + w * 5) * (t > .15)) - .22 * t
            q.append(p); rr.append(big * (1 - .80 * t ** .8) + .035)
        if len(q) < 3: continue
        if not over: q.append(q[-1] + D * .4 - [0, .35, 0]); rr.append(.05)
        wood.append((smooth(q, 4), np.interp(np.linspace(0, len(q) - 1, (len(q) - 1) * 4 + 1), np.arange(len(q)), rr), .30, 'root'))
    g['wood'] = wood; return g

def ground_of(files, move, near=30):
    """Height of the ground from raw models: rays down. Returns None if no model exists yet."""
    import os, trimesh
    M = []
    for f in files:
        if os.path.exists(f): s = trimesh.load(f, process=False); M += [s.graph[n][1] and None or g for n, g in s.geometry.items()] if False else [s.to_geometry() if hasattr(s, 'to_geometry') else s.dump(concatenate=True)]
    if not M: return None
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    m = trimesh.util.concatenate(M); R = RayMeshIntersector(m); move = np.asarray(move, float)
    def H(x, z):
        o = np.array([[x + move[0], 40.0, z + move[2]]]); i = R.intersects_first(o, np.array([[0, -1., 0]]))[0]
        if i < 0: return np.nan
        t = m.triangles[i]; nn = np.cross(t[1] - t[0], t[2] - t[0]); y = t[0][1] - ((o[0, 0] - t[0][0]) * nn[0] + (o[0, 2] - t[0][2]) * nn[2]) / nn[1]; y -= move[1]; return y if y > -2.2 else np.nan
    return H


# ------------------------------------------------------------------ relatives
def tree(seed, height, style='broad'):
    """A smaller tree. broad: low, wide, three or four clouds. slim: tall, clouds stacked along a wavering stem."""
    r = np.random.default_rng(seed); h = height; a0 = r.uniform(0, 6.28); d = lambda a: np.array([math.cos(a), 0, math.sin(a)])
    if style == 'slim':
        sway = d(a0) * h * .05; axis = smooth([(0, -.5, 0), sway * .2, sway + [0, h * .22, 0], sway * -.6 + [0, h * .44, 0], sway * .7 + [0, h * .66, 0], [0, h * .86, 0]], 6); M, L = [], []; n = 5
        for i in range(n): f = i / (n - 1); a = a0 + i * 2.4; w = h * np.interp(f, [0, .3, 1], [.125, .165, .085]) * r.uniform(.9, 1.1); p = np.array([0, h * (.34 + .54 * f), 0]) + d(a) * w * .42 * (1 - f * .8); M.append(Mass(p, (w, w * 1.32, w), seed * 7 + i, 5, .44)); s = axis[np.argmin(np.abs(axis[:, 1] - p[1] * .82))]; L.append((np.array([s, (s + p) / 2 + [0, .1 * h * .3, 0], p]), [.035 * h * (1 - f * .6), .02 * h, .006 * h]))
        strands, thick, wide, roots = 1, (.05 * h, .042 * h, .032 * h, .02 * h), (0, 0, 0, 0), 5
    elif style == 'twist':                                                     # small, bent by the wind: an S of a trunk, flat clouds on the lee side
        lean = d(.25 + .5 * (seed % 3 - 1)) * h; axis = smooth([(0, -.5, 0), (0, 0, 0), lean * .15 + [0, h * .13, 0], lean * .02 + [0, h * .29, 0], lean * .20 + [0, h * .42, 0], lean * .17 + [0, h * .56, 0]], 6); M, L = [], []; top = axis[-1]; side = np.array([-lean[2], 0, lean[0]])
        for i, (q, s_, y, w, flat) in enumerate(((.36, .02, .74, .25, .50), (-.10, .12, .66, .17, .58), (.13, -.08, .93, .185, .56), (.62, .10, .60, .15, .52), (.30, -.24, .62, .15, .55))):
            p = lean * q + side * s_ + [0, h * y, 0]; w = w * h * r.uniform(.94, 1.08); M.append(Mass(p, (w, w * flat, w * .88), seed * 7 + i, 6)); m = (top + p) / 2 + [0, -h * .05, 0] + side * s_ * .2; L.append((np.array([top - [0, h * .10, 0], top * .55 + m * .45, m, p]), [.052 * h, .042 * h, .028 * h, .008 * h]))
        strands, thick, wide, roots = 3, (.066 * h, .055 * h, .046 * h, .044 * h), (.095 * h, .055 * h, .044 * h, .044 * h), 7
    else:
        lean = d(a0) * h * .10; axis = smooth([(0, -.5, 0), (0, 0, 0), lean * .9 + [0, h * .15, 0], lean * .4 + [0, h * .30, 0], lean * 1.1 + [0, h * .40, 0]], 6); M, L = [], []; top = axis[-1]
        for i, (q, y, w) in enumerate(((.04, .80, .27), (.34, .64, .235), (.33, .58, .22), (.36, .66, .20), (.20, .90, .15), (.14, .60, .22))):
            a = a0 + 1.0 + (i - 1) * 2.09 + (i > 3) * .9 + r.normal(0, .25); p = lean * .8 + d(a) * h * q + [0, h * y, 0]; w = w * h * r.uniform(.86, 1.12); M.append(Mass(p, (w, w * r.uniform(.62, .82), w * r.uniform(.9, 1.1)), seed * 7 + i, 6)); m = (top + p) / 2 + d(a) * h * .05 - [0, h * .04, 0]; L.append((np.array([top - [0, h * .08, 0], top * .6 + m * .4, m, p]), [.050 * h, .040 * h, .028 * h, .008 * h]))
        strands, thick, wide, roots = 3, (.062 * h, .052 * h, .046 * h, .048 * h), (.085 * h, .052 * h, .042 * h, .045 * h), 6
    g = dict(name=f'{style}{seed}', masses=M, axis=axis, limbs=L if strands > 1 else [(np.array([axis[-2], axis[-1], axis[-1] + [0, .05 * h, 0]]), [.02 * h, .014 * h, .006 * h])] + L, twigs=[], leaf=np.clip(h * .085, .55, 1.0), density=1.25, base=.07 * h + .1, height=h); g['strands'], g['thick'], g['wide'], g['roots'] = strands, thick, wide, roots; return g

# (style, seed, height, x, z, turn, far) in hero space; the height of the ground comes from the raw island
PLACES = [('broad', 3, 8.4, -69, 33, 0, 0), ('slim', 5, 9.4, 3.8, 56.8, 0, 0), ('slim', 6, 7.4, 6.6, 58.0, 0, 0), ('broad', 4, 6.2, 31, 48, 0, 0), ('slim', 7, 9.5, -79, 14, 0, 0), ('broad', 8, 6.0, -78, 24, 0, 0), ('slim', 9, 8.0, 60, 57, 0, 0), ('twist', 16, 9.2, 81, 19.5, 0, 0)]
ISLE = dict(halfway=[('twist', 19, 6.6, 6.4, -5.4)])          # planned trees on other islands: style, seed, height, x, z on that island
FAR = dict(abbey=5, sundered=3, wick=3, orrery=4, twins=5, farA=6, farB=4, halfway=1)          # trees on the other islands
