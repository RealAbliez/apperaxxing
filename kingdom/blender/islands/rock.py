"""Rock generator: cliffs made of blades, the way a mountain breaks.

A blade is a tall convex splinter with a ridge, so one face looks into the light and one away from it. It is broken across along shared,
slightly dipping beds, and every piece sits a little differently: that gives real ledges without any noise. Blades stand in tiers around a
guide outline; each tier hangs lower and further in than the one above. Everything goes into one distance field (blender/lib/sculpt.py).

Space: Blender metres relative to the island's anchor, z = 0 is the top."""
import math, os, sys, time
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import numba as nb
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import HalfspaceIntersection
import kit, sculpt

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _union(D, lo, h, first, N, off, rd, k, A0, A1):
    """Adds many rounded convex solids to the field at once."""
    for i in nb.prange(D.shape[0]):
        x = lo[0] + i * h
        for s in range(len(rd)):
            if i < A0[s, 0] or i >= A1[s, 0]: continue
            r, kk = rd[s], k[s]
            for j in range(A0[s, 1], A1[s, 1]):
                y = lo[1] + j * h
                for q in range(A0[s, 2], A1[s, 2]):
                    z = lo[2] + q * h; d = D[i, j, q]; v = -1e9; lim = d + kk
                    for t in range(first[s], first[s + 1]):
                        p = N[t, 0] * x + N[t, 1] * y + N[t, 2] * z - off[t]
                        if p > v: g = r - (p - v); v = p + (g * g * 0.25 / r if g > 0 else 0.0)
                        else: g = r - (v - p); v = v + (g * g * 0.25 / r if g > 0 else 0.0)
                        if v > lim: break
                    if v <= lim:
                        g = kk - abs(d - v); D[i, j, q] = min(d, v) - (g * g * 0.25 / kk if g > 0 else 0.0)


def solid(planes, least=0.35):
    """Corner points and inner centre of a set of half-spaces (n, d), or None when nothing is left."""
    N = np.array([p[0] for p in planes]); d = np.array([p[1] for p in planes]); l = np.linalg.norm(N, axis=1); N /= l[:, None]; d = d / l
    q = linprog([0, 0, 0, -1], A_ub=np.c_[N, np.ones(len(N))], b_ub=d, bounds=[(None, None)] * 3 + [(0, 60)], method='highs')
    if q.status != 0 or q.x[3] < least: return None
    return N, d, HalfspaceIntersection(np.c_[N, -d], q.x[:3]).intersections, q.x[:3]


class Rock(sculpt.Sculpt):
    def __init__(self, lo, hi, voxel, seed=1, dip=(0.13, -0.05), beds=(3.0, 11.0), deep=220):
        super().__init__(lo, hi, voxel); self.r = kit.rng(seed); self.dip = unit((*dip, 1.0)); self.todo = []; self.count = 0
        z, L = 6.0, []  # beds: mostly thick ones, now and then two or three thin ones together
        while z > -deep:
            if self.r.random() < 0.3: L += [(z := z - self.r.uniform(beds[0] * 0.55, beds[0])) for _ in range(self.r.integers(1, 4))]
            else: L.append(z := z - self.r.uniform(beds[0] * 1.6, beds[1]))
        self.beds = np.array(L); self.hard = self.r.uniform(-1, 1, len(L) + 1)

    # ---- one blade
    def blade(self, a, b, out, w, t, ridge=None, turn=0.0, opening=None, point=0.4, thin=0.6, breaks=0.55, step=0.5, hard=0.5, chips=1.0, cut=None, flat=0.35, round=0.45, k=0.45, seed=None):
        """a, b = middle of the top and of the tip. out = direction it faces (degrees, 0 = east, -90 = south). w, t = width and thickness at the top.
        ridge = where the edge between the two front faces runs (-0.5 left .. 0.5 right). turn swings both faces. point, thin = width and thickness at the tip.
        breaks = chance to be broken at each bed, step = how far the pieces are shifted, cut = slant of the tip in degrees (list for several cuts)."""
        r = self.r if seed is None else kit.rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); A = b - a; L = np.linalg.norm(A); A /= L; o = math.radians(out)
        O = np.array([math.cos(o), math.sin(o), 0.0]); O = unit(O - A * (O @ A)); X = np.cross(O, A); rd = (ridge if ridge is not None else r.choice([-1, 1]) * r.uniform(0.08, 0.36)) * w
        fl, fr = opening if opening is not None else (r.uniform(24, 52), r.uniform(24, 52)); T = math.radians(turn); side = []  # (angle from O towards X, point on it at the top)
        front = (rd, t / 2)
        side += [(math.radians(fr) + T, front), (-math.radians(fl) + T, front), (math.radians(90 + r.uniform(-16, 10)), (w / 2, 0.0)), (-math.radians(90 + r.uniform(-16, 10)), (-w / 2, 0.0)), (math.pi, (0.0, -t / 2))]
        if r.random() < flat: side.append((math.radians(r.uniform(-9, 9)) + T, (rd, t / 2 - t * r.uniform(0.05, 0.16))))  # the ridge is knocked off
        cuts = cut if cut is not None else [r.choice([-1, 1]) * r.uniform(28, 58), r.uniform(-40, 40)]; ends = []
        for i, c in enumerate(np.atleast_1d(cuts)): c = math.radians(c); d = X * math.cos(i * 1.9) + O * math.sin(i * 1.9); n = A * math.cos(c) + d * math.sin(c); ends.append((n, n @ (a + A * L * (1.0 if i == 0 else 0.985))))
        ha, hb = self.dip @ a, self.dip @ b; lv = [(h, i) for i, h in enumerate(self.beds) if hb + 0.12 * L < h < ha - min(4.0, 0.2 * L)]; lv = [q for q in lv if r.random() < breaks]; keep = []
        for h, i in lv:
            if not keep or keep[-1][0] - h > max(2.2, 0.16 * w): keep.append((h + r.uniform(-0.8, 0.8) * min(1, w / 12), i))
        lev = [(ha + 50, 0)] + keep + [(hb - 200, len(self.beds))]; f = min(1.0, w / 11)
        for i in range(len(lev) - 1):
            P = [(-A, -A @ a)] + list(ends); push = (r.normal(0, step) + self.hard[lev[i][1]] * hard) * f
            for g, q in side:
                g = g + math.radians(r.uniform(-4, 4)); n2 = X * math.sin(g) + O * math.cos(g); e0 = math.sin(g) * q[0] + math.cos(g) * q[1]; e1 = math.sin(g) * q[0] * point + math.cos(g) * q[1] * thin
                e = e0 + (push + r.normal(0, step * 0.45) * f if abs(g) < 2.8 else 0.0); tilt = math.tan(math.radians(r.uniform(-2.2, 2.2))); n = n2 + A * ((e0 - e1) / L + tilt); P.append((n, e + n2 @ a + (n - n2) @ a + tilt * L * (i + 0.5) / (len(lev) - 1)))
            if i > 0: P.append((self.dip, lev[i][0] + 0.12))
            if i < len(lev) - 2: P.append((-self.dip, -(lev[i + 1][0] - 0.12)))
            S = solid(P)
            if S is None: continue
            for _ in range(r.poisson(chips * 0.8)):  # a corner broken off
                N, d, C, c = S; f2 = C[(C - c) @ O > 0]
                if not len(f2): break
                v = f2[r.integers(len(f2))]; n = unit(unit(v - c) + 0.55 * r.normal(size=3) + 0.3 * O); s = min(w, t) * r.uniform(0.06, 0.2); P.append((n, n @ v - s)); S = solid(P) or S
            self.todo.append((S[0], S[1], S[2].min(0), S[2].max(0), round * min(1, w / 6 + 0.3), k)); self.count += 1
        return self

    def block(self, planes, round=0.4, k=0.4):
        S = solid(planes, 0.05)
        if S is not None: self.todo.append((S[0], S[1], S[2].min(0), S[2].max(0), round, k)); self.count += 1
        return self

    def boulder(self, at, size, r=None, sides=11, round=0.25, k=0.2, up=None):
        """A chunky loose stone: random planes around an ellipsoid. up = flatten the top in this direction."""
        g = self.r; M = np.asarray(kit.rot(*((g.uniform(-25, 25), g.uniform(-25, 25), g.uniform(0, 360)) if r is None else r)), float); q = np.asarray(size, float) / 2; at = np.asarray(at, float); ph = (np.arange(sides) + g.uniform(-0.3, 0.3, sides)) * 2.399963; ct = 1 - 2 * (np.arange(sides) + 0.5) / sides; st = np.sqrt(1 - ct * ct); D = np.stack([st * np.cos(ph), st * np.sin(ph), ct], 1); D += g.normal(0, 0.16, D.shape); D /= np.linalg.norm(D, axis=1)[:, None]; P = []
        for d in D: n = M @ (d / q); n = unit(n); P.append((n, n @ at + np.linalg.norm(q * (M.T @ n)) * g.uniform(0.74, 0.95)))
        return self.block(P, round, k)

    def commit(self):
        """Evaluate everything that was collected."""
        if not self.todo: return self
        first = np.r_[0, np.cumsum([len(q[1]) for q in self.todo])].astype(np.int64); N = np.vstack([q[0] for q in self.todo]); d = np.concatenate([q[1] for q in self.todo]); rd = np.array([max(q[4], 1e-3) for q in self.todo]); k = np.array([max(q[5], 1e-3) for q in self.todo]); lo = np.array([q[2] for q in self.todo]); hi = np.array([q[3] for q in self.todo]); m = 4 * self.h
        A0 = np.clip(np.floor((lo - m - self.lo) / self.h), 0, self.D.shape).astype(np.int64); A1 = np.clip(np.ceil((hi + m - self.lo) / self.h) + 1, 0, self.D.shape).astype(np.int64); _union(self.D, self.lo, self.h, first, N, d, rd, k, A0, A1); self.todo = []; return self

    def crack(self, path, width=0.8, depth=4.0, out=None, taper=True):
        """A deep split along a path on the surface, widest in the middle, pinching out at both ends."""
        self.commit(); P = np.asarray(path, float); n = len(P)
        for i in range(n - 1):
            a, b = P[i], P[i + 1]; f = (i + 0.5) / (n - 1); w = width * (math.sin(math.pi * min(max(f, 0.12), 0.88)) if taper else 1.0); Z = unit(b - a); O = unit(np.asarray(out, float) - Z * (np.asarray(out, float) @ Z)); X = np.cross(O, Z); L = np.linalg.norm(b - a); c = (a + b) / 2
            N = np.array([X + O * (-w / 2 / depth), -X + O * (-w / 2 / depth), O, -O, Z, -Z]); d = np.array([w / 2 * 0.5 + N[0] @ c, w / 2 * 0.5 + N[1] @ c, 6 + O @ c, depth + (-O) @ c, L / 2 + 0.25 + Z @ c, L / 2 + 0.25 - Z @ c]); r = depth + L + 7; self.convex(N, d, (c - r, c + r), 0.02, op='cut', k=0.12)
        return self


# ------------------------------------------------------------------ outlines and tiers
class Outline:
    """A closed coast line, given in three.js (x, z), walked by its length. inward() shrinks it towards a moving centre while small bays fade out."""
    def __init__(self, pts, centre, origin=(0, 0)):
        p = np.array([(x - origin[0], -(z - origin[1])) for x, z in pts], float); q = kit.smooth_path(np.c_[p, np.zeros(len(p))], 10, closed=True)[:, :2]
        if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0: q = q[::-1]
        self.P = kit.resample(q, 1.0, closed=True); self.n = len(self.P); self.length = float(self.n); self.c = np.array([centre[0] - origin[0], -(centre[1] - origin[1])], float); self.soft = {}

    def shape(self, blur):
        blur = int(round(blur / 6) * 6)
        if blur not in self.soft:
            Q = self.P
            if blur > 0: x = np.arange(self.n); g = np.exp(-0.5 * (np.minimum(x, self.n - x) / blur) ** 2); g /= g.sum(); F = np.fft.fft(g); Q = np.stack([np.fft.ifft(np.fft.fft(self.P[:, i]) * F).real for i in (0, 1)], 1)
            self.soft[blur] = Q
        return self.soft[blur]

    def at(self, s, f=1.0, blur=0.0, centre=None):
        """Point and outward direction (degrees) at length s; f = size, 1 = the coast itself."""
        Q = self.shape(blur); i = s % self.n; j = int(i); t = i - j; p = Q[j] * (1 - t) + Q[(j + 1) % self.n] * t; d = Q[(j + 4) % self.n] - Q[(j - 4) % self.n]; c = self.c if centre is None else np.asarray(centre, float); return c + (p - self.c) * f, math.degrees(math.atan2(-d[0], d[1]))

    def find(self, x, z, origin=(0, 0)):
        """Length s of the coast point nearest to a three.js position."""
        return float(np.argmin(np.sum((self.P - [x - origin[0], -(z - origin[1])]) ** 2, 1)))

    def inside(self, X, Y):
        """Signed distance to the coast (negative inside) for arrays of points."""
        return _poly_dist(self.P, np.ravel(X).astype(float), np.ravel(Y).astype(float)).reshape(np.shape(X))


@nb.njit(parallel=True, fastmath=True, cache=True)
def _poly_dist(P, X, Y):
    out = np.empty(len(X)); n = len(P)
    for i in nb.prange(len(X)):
        x, y = X[i], Y[i]; best = 1e18; ins = False
        for a in range(n):
            b = a + 1 if a + 1 < n else 0; ax, ay, bx, by = P[a, 0], P[a, 1], P[b, 0], P[b, 1]; ex, ey = bx - ax, by - ay; t = ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey + 1e-12); t = 0.0 if t < 0 else 1.0 if t > 1 else t; d = (x - ax - ex * t) ** 2 + (y - ay - ey * t) ** 2
            if d < best: best = d
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: ins = not ins
        out[i] = -math.sqrt(best) if ins else math.sqrt(best)
    return out


def widths(r, total, sizes, weights):
    """Fills a length with blades of clearly different sizes; two giants never stand side by side."""
    out, last = [], -1
    while sum(out) < total: p = np.array(weights, float); p[last] *= 0.25 if last >= 0 else 1; i = r.choice(len(sizes), p=p / p.sum()); last = i; out.append(sizes[i] * r.uniform(0.8, 1.25))
    return np.array(out) * total / sum(out)


# ------------------------------------------------------------------ building a mountain
dirv = lambda deg: np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
GIANT = dict(breaks=0.35, chips=1.2, step=0.45, point=0.55, thin=0.6)
SMALL = dict(breaks=0.45, chips=0.8, point=0.4)

def ring(s, where, length, d0, d1, sizes, weights, t, seed, seams=0.7, gap=0.12, jitter=0.25, kick=1.5, big=GIANT, small=SMALL, small_size=(3.5, 9), skip=None):
    """A ring of giants with clusters of smaller blades in their seams: calm faces, busy joints.
    where(u, depth) -> (point xy, outward degrees), u = 0..1 around. skip(point xy) -> True leaves a place empty."""
    g = kit.rng(seed); W = widths(g, length, sizes, weights); at = (np.cumsum(W) - W / 2) / length + g.uniform()
    for i, (u, w) in enumerate(zip(at, W)):
        b = w / np.mean(W); dd = d0 + (d1 - d0) * g.uniform(1 - jitter, 1 + jitter) * (0.7 + 0.3 * min(b, 1.6)); th = t * (0.75 + 0.35 * b); a2, out = where(u, d0); b2, _ = where(u + g.uniform(-0.012, 0.012), dd); O = dirv(out); q = g.uniform(-1.5, 1.5), g.uniform(-12, 12), g.random(), int(g.integers(1e9))
        if skip is None or not skip(a2): s.blade(np.r_[a2 - O * (th / 2 - q[0]), -d0], np.r_[b2 - O * (th * 0.28 - kick), -dd], out + q[1], w * (1.32 if q[2] > gap else 1.0), th, seed=q[3], **big)
        if g.random() >= seams: continue
        v = u + W[i] / 2 / length
        for j in range(g.integers(1, 4)):
            w2 = g.uniform(*small_size) * (1 if j else 1.2); t2 = w2 * g.uniform(0.7, 1.1); s0 = d0 + (d1 - d0) * (g.uniform(-0.05, 0.12) if g.random() < 0.55 else g.uniform(0.2, 0.6)); s1 = s0 + (d1 - d0) * g.uniform(0.35, 0.95); q = v + g.uniform(-0.6, 0.6) * w2 * (1 + j * 0.8) / length; a2, out = where(q, s0); b2, _ = where(q + g.uniform(-0.01, 0.01), s1); O = dirv(out); e = g.uniform(0.0, 0.5), g.uniform(-0.2, 0.35), g.uniform(-20, 20), int(g.integers(1e9))
            if skip is None or not skip(a2): s.blade(np.r_[a2 - O * e[0] * t2, -s0], np.r_[b2 + O * e[1] * t2, -s1], out + e[2], w2 * 1.2, t2, seed=e[3], **small)

def core(s, rows, round=1.0, k=0.5):
    """Plain inner mass, so that no gap opens into nothing. rows = [(depth, centre xy, radii xy), ...]"""
    for (d0, c0, r0), (d1, c1, r1) in zip(rows[:-1], rows[1:]):
        P = [(np.array([0, 0, 1.0]), -d0 + 1), (np.array([0, 0, -1.0]), d1 + 1)]
        for a in np.arange(14) / 14 * 6.283:
            O = np.array([math.cos(a), math.sin(a)]); p0, p1 = np.array(c0) + O * r0, np.array(c1) + O * r1; o = unit([math.cos(a) / r0[0], math.sin(a) / r0[1]]); n = np.r_[o, -((p0 - p1) @ o) / (d1 - d0)]; P.append((n, n @ np.r_[p0, -d0]))
        s.block(P, round, k)

def cone(c0, r0, d0, tip, d1, table, bend=1.15):
    """Guide for a peak: from the middle c0 with radii r0 at depth d0 to a tip. table = [(way down 0..1, size), ...]"""
    X = np.array(table, float); c0, tip, r0 = np.array(c0, float), np.array(tip, float), np.array(r0, float)
    def f(u, d): k = np.clip((d - d0) / (d1 - d0), 0, 1); O = dirv(u * 360); return c0 + (tip - c0) * k ** bend + O * r0 * np.interp(k, X[:, 0], X[:, 1]), math.degrees(math.atan2(O[1] / r0[1], O[0] / r0[0]))
    return f

def peak(s, c0, r0, d0, tip, d1, seed, k=None, seams=0.7):
    """An inverted mountain: three rings of long blades, each hanging lower and closer to the axis."""
    k = (r0[0] + r0[1]) / 60 if k is None else k; per = 6.283 * (r0[0] + r0[1]) / 2; e = d1 - d0; P = dict(breaks=0.4, chips=1.2, step=0.4, point=0.4, thin=0.5)
    ring(s, cone(c0, r0, d0, tip, d1, [(0, 1.0), (0.42, 0.62), (1, 0.0)]), per, d0, d0 + e * 0.52, [12 * k, 21 * k, 32 * k], [0.25, 0.4, 0.35], 17 * k, seed, seams, small_size=(3.5 * k, 8 * k), big=P)
    ring(s, cone(c0, r0, d0, tip, d1, [(0, 0.8), (0.3, 0.54), (0.78, 0.24), (1, 0.0)]), per * 0.6, d0 + e * 0.3, d0 + e * 0.8, [9 * k, 16 * k, 23 * k], [0.25, 0.4, 0.35], 13 * k, seed + 20, seams, small_size=(3 * k, 6 * k), big=P)
    ring(s, cone(c0, r0, d0, tip, d1, [(0, 0.5), (0.6, 0.26), (1, 0.03)]), per * 0.34, d0 + e * 0.6, d1, [8 * k, 14 * k], [0.4, 0.6], 10 * k, seed + 40, seams * 0.6, small_size=(2.5 * k, 5 * k), big=P)
