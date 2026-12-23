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
    M = [Mass(sdy(.5, .3, 12.7), (3.15, 2.15, 2.9), 3, 6), Mass(sdy(-4.2, 1.5, 9.7), (3.0, 1.85, 2.7), 5, 6), Mass(sdy(4.5, -.4, 10.0), (2.75, 1.75, 2.5), 7, 5), Mass(sdy(1.5, 3.1, 7.6), (1.95, 1.2, 1.8), 9, 4), Mass(sdy(-6.4, -.4, 7.0), (1.55, .98, 1.45), 11, 4)]
    axis = smooth([sdy(0, 0, -1.2), sdy(.05, 0, .2), sdy(.62, .05, 1.8), sdy(.78, .30, 3.3), sdy(.25, .62, 4.8), sdy(-.25, .80, 5.9)], 8)
    limbs = [  # path in s, d, y; radii. Each carries on one strand of the trunk and bends like an elbow
        ([(-.25, .80, 5.0), (-1.5, 1.2, 6.5), (-2.3, 1.1, 7.6), (-3.8, 1.5, 8.5), (-4.6, 1.6, 9.6)], [.52, .42, .34, .24, .10]),
        ([(.15, .60, 5.0), (.35, .75, 7.2), (-.35, .55, 9.0), (.35, .35, 10.6), (.5, .3, 12.6)], [.50, .40, .33, .24, .09]),
        ([(.35, .45, 4.8), (1.6, .10, 6.4), (2.6, -.35, 7.0), (3.7, -.35, 8.5), (4.6, -.4, 9.8)], [.50, .40, .32, .23, .10]),
        ([(.55, .75, 4.4), (1.25, 1.7, 5.4), (1.15, 2.5, 6.3), (1.5, 3.1, 7.4)], [.36, .27, .21, .09]),
        ([(-2.0, 1.12, 7.1), (-3.5, .55, 6.7), (-4.9, .0, 6.2), (-6.3, -.4, 6.9)], [.30, .22, .16, .07])]
    twigs = [([(-3.6, 1.45, 8.4), (-2.9, 2.6, 9.3), (-3.0, 3.2, 10.0)], [.17, .11, .05]), ([(-3.4, 1.4, 8.3), (-4.6, .4, 9.2), (-5.7, .2, 10.1)], [.17, .11, .05]), ([(.0, .45, 9.8), (-1.3, .2, 11.2), (-1.7, -.2, 12.4)], [.19, .12, .05]), ([(.1, .4, 9.9), (1.4, .9, 11.0), (2.3, .7, 12.3)], [.19, .12, .05]), ([(3.0, -.35, 7.5), (3.4, .7, 8.6), (3.9, 1.0, 9.7)], [.16, .10, .05]), ([(3.5, -.35, 8.2), (5.0, -1.0, 8.9), (6.2, -1.0, 9.9)], [.16, .11, .05]), ([(.6, .65, 7.0), (1.5, -.6, 8.2), (1.9, -1.6, 9.6)], [.18, .12, .06])]
    P = lambda q: np.array([sdy(*v) for v in q])
    return dict(name='gate', masses=M, axis=axis, limbs=[(P(p), r) for p, r in limbs], twigs=[(P(p), r) for p, r in twigs], leaf=1.18, density=1.0)
