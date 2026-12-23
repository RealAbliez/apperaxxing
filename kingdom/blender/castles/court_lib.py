"""Shared by the courtyard scripts: hand-laid paving of any shape, stone tints, outlines. Plan points are (x, y) with y = -Z (Blender)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from broken import *  # noqa: F403
import parts as P  # noqa: E402

IVORY, TRIM, PAVE, GOLD = 'stone_ivory', 'stone_trim', 'paving_ivory', 'gold_aged'
GATE = np.array([HC['gate']['pos'][0], -(HC['gate']['pos'][2] - HC['gate']['depth'] / 2)], float)      # middle of the inner threshold
FOUNT = np.array([HC['fountain']['pos'][0], -HC['fountain']['pos'][2]], float); STAIR = HC['stairs'][0]; FLIGHT = HC['stairs'][1]
DISC, DISC_R = GATE + [0.5, 6.0], 5.0; PLACE_R = 8.5


def tint(g, a=0.10, base=(1, 1, 1)):
    h = [(1.0, 0.97, 0.90), (1.0, 0.94, 0.92), (0.94, 0.93, 1.0), (1.0, 1.0, 0.98)][g.integers(4)]; v = 1 - g.uniform(0, a); return tuple(np.clip((1 - (1 - v * np.array(h)) * 0.9) * base, 0, 1))


def ccw(P_): P_ = np.asarray(P_, float); x, y = P_[:, 0], P_[:, 1]; return P_ if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) > 0 else P_[::-1]


def cut(P_, n, d):
    """Keep the part of a convex polygon with n.x <= d."""
    P_ = np.asarray(P_, float); n = np.asarray(n, float); out = []; s = P_ @ n - d
    for i in range(len(P_)):
        a, b, sa, sb = P_[i], P_[(i + 1) % len(P_)], s[i], s[(i + 1) % len(P_)]
        if sa <= 0: out.append(a)
        if sa * sb < 0: out.append(a + (b - a) * sa / (sa - sb))
    return np.array(out) if len(out) > 2 else None


def outside_circle(P_, c, r):
    """Trim a stone so that it stays outside a circle."""
    d = P_.mean(0) - c; l = np.linalg.norm(d); return cut(P_, -d / l, -(c @ d / l) - r) if l > 1e-6 else None


def area(P_): x, y = P_[:, 0], P_[:, 1]; return abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))) / 2


def flag(p, o, z=0.0, col=(1, 1, 1), wear=0.0, tilt=None, h=0.0, base=-0.13, gap=None, cutp=0.75, mat=PAVE, b=0.03, var=0.005, soft=0.055, chip=0.26):
    """One flagstone lying flat with its top at z."""
    g = p.r; o = ccw(o); 
    if area(o) < 0.10: return
    o = cut_corners(inset(o, g.uniform(0.013, 0.021) if gap is None else gap), g, 0.03, 0.09, cutp * 0.55); o = worn(o, g) if cutp > 0.5 and g.random() < chip else o; surf = lambda U, V, D: np.c_[U, V, D + z]
    stone(p, o, surf, h + g.uniform(-var, var), base, mat, b, col, wear, tuple(g.normal(0, 0.003, 2)) if tilt is None else tilt, rings=2, soft=soft, crest=0.7)


_LAWN = []
def lawn(P_):
    """Height of the lawn (agent 2's turf inside the walls) at plan points."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    if not _LAWN:
        import trimesh
        s = trimesh.load(os.path.join(ROOT, '.build', 'islands', 'hero.glb'), process=False, force='scene'); V = []
        for n in s.graph.nodes_geometry:
            if 'Turf' not in n: continue
            M, q = s.graph[n]; v = trimesh.transform_points(s.geometry[q].vertices, M); V.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]])
        V = np.vstack(V); V = V[(np.abs(V[:, 2] + 0.12) < 0.12) & (np.abs(V[:, 0] + 10) < 60) & (np.abs(V[:, 1] + 35) < 50)]; V = V[np.unique(np.round(V[:, :2], 2), axis=0, return_index=True)[1]]; _LAWN.extend([LinearNDInterpolator(V[:, :2], V[:, 2]), NearestNDInterpolator(V[:, :2], V[:, 2])])
    q = np.atleast_2d(P_); z = _LAWN[0](q); return np.where(np.isnan(z), _LAWN[1](q), z)


SLAB = np.array([(1.0, 0.97, 0.90), (0.82, 0.74, 0.62), (0.68, 0.61, 0.54), (0.60, 0.55, 0.68)])      # four tones of the garden slabs; neighbours belong together
def slabtone(g, c): k = kit.noise(np.array([[c[0] * 0.42, c[1] * 0.42, 1.7]]), 77)[0] * 2.6 + 1.25 + g.normal(0, 0.55); return SLAB[int(np.clip(round(k), 0, 3))] * tint(g, 0.05)


def earth(p, outline, dz=0.010, step=0.8, mat=TRIM, col=(0.47, 0.40, 0.37), wear=0.26):
    """Earth and moss under slabs that are let into the lawn: a skin that follows the turf."""
    surf = lambda U, V, D: np.c_[U, V, lawn(np.c_[U, V]) + dz + D * 0.2]; wall(p, surf, ccw(outline), (), mat, step, wander=0.012, tint=col, wear=(lambda V: np.clip(wear + 0.5 * kit.noise(V * 0.8, 9), 0, 1)) if mat != 'turf' else 0.0)


def path(p, line, width, course=(0.65, 1.1), across=(0.8, 1.4), ragged=0.18, avoid=(), col=(1, 1, 1), drop=0.04, z=0.0, wear=None, sunk=False, gone=0.0):
    """Flagstones in courses across a curved path. width = metres (number or function of the fraction along it). avoid = [(centre, radius)]."""
    g = p.r; C = kit.resample(np.asarray(line, float), 0.25); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L = d[-1]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = width if callable(width) else (lambda f: width)
    def at(s, q): s = min(max(s, 0), L); c = np.array([np.interp(s, d, C[:, 0]), np.interp(s, d, C[:, 1])]); t = np.array([np.interp(s, d, T[:, 0]), np.interp(s, d, T[:, 1])]); return c + np.array([t[1], -t[0]]) * q
    cuts = [0.0]
    while cuts[-1] < L - 0.5: cuts.append(cuts[-1] + g.uniform(*course))
    cuts[-1] = L; bow = lambda k, q: cuts[k] + (0.024 if sunk else 0.09) * math.sin(q * 0.9 + k * 1.7) + (0.014 if sunk else 0.05) * math.sin(q * 2.1 + k * 3.7); prev = []
    for k in range(len(cuts) - 1):
        w = W((cuts[k] + cuts[k + 1]) / 2 / L) / 2
        for _ in range(12):
            a, b = -w + g.uniform(-1, 0.5) * ragged * 2, w - g.uniform(-1, 0.5) * ragged * 2; n = max(1, int(round((b - a) / g.uniform(*across)))); e = np.linspace(a, b, n + 1) + np.r_[0, g.uniform(-0.16, 0.16, max(n - 1, 0)), 0]
            if not len(prev) or min((abs(x - y) for x in e[1:-1] for y in prev[1:-1]), default=1) > 0.1: break
        prev = e
        for a, b in zip(e[:-1], e[1:]):
            m = (a + b) / 2; edge = abs(m) / w
            if edge > 0.7 and g.random() < drop * 4: continue
            o = np.array([at(bow(k, a), a), at(bow(k + 1, a), a), at(bow(k + 1, m), m), at(bow(k + 1, b), b), at(bow(k, b), b), at(bow(k, m), m)])
            for c, r in avoid: o = None if o is None or np.linalg.norm(o.mean(0) - c) < r else outside_circle(o, np.asarray(c, float), r)
            if o is None: continue
            if sunk:                                                       # let into the lawn: hardly higher than the turf; here and there one is missing and grass has moved in
                if edge < 0.95 and area(o) > 0.6 and g.random() < gone: earth(p, inset(ccw(o), 0.02), 0.019, 0.6, 'turf', (0.90, 0.92, 0.86)); p.socket(f'SKT_plant_grass_slab{int(g.integers(1e5))}', (*o.mean(0), float(lawn(o.mean(0))[0]) + 0.01), scale=0.6); continue
                flag(p, o, float(lawn(o.mean(0))[0]) + 0.021, slabtone(g, o.mean(0)), 0.0, var=0.003, tilt=tuple(g.normal(0, 0.002, 2)), gap=g.uniform(0.015, 0.024)); continue
            pale = 1.0 if edge < 0.45 else 0.90; flag(p, o, z, tint(g, 0.12, np.array(col) * pale), 0.0)


def ring(p, c, r0, r1, n, a0=0.0, col=(1, 1, 1), var=0.10, z=0.0, skip=None, arc=(0, 2 * math.pi), jit=0.12, flat=False, **k):
    """One ring of n stones."""
    g = p.r; A = np.linspace(arc[0], arc[1], n + 1) + a0; A[1:-1] += g.uniform(-jit, jit, n - 1) * (arc[1] - arc[0]) / n; full = arc[1] - arc[0] > 6.28
    if full: A[-1] = A[0] + 2 * math.pi
    for i in range(n):
        a, b = A[i], A[i + 1]; m = max(1, int(math.ceil((b - a) * r1 / 0.9))); t = np.linspace(a, b, m + 1); q = lambda r, t: np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1); o = np.vstack([q(r1, t), q(r0, t[::-1])]) if r0 > 0.05 else np.vstack([q(r1, t), [c]])
        if skip is not None and skip(o.mean(0)): continue
        flag(p, o, z, tint(g, var, col), var=0.0 if flat else 0.005, **k)


def ground(p, outline, z, col=(0.50, 0.42, 0.40), wear=0.26, step=1.0, mat=TRIM):
    """Earth and mortar under the stones: a flat sheet, mossy."""
    surf = lambda U, V, D: np.c_[U, V, D + z]; wall(p, surf, ccw(outline), (), mat, step, wander=0.012, tint=col, wear=lambda V: np.clip(wear + 0.35 * kit.noise(V * 0.6, 9), 0, 1))


def circle(c, r, n=28): a = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def octagon(r, a0=22.5): a = np.radians(np.arange(8) * 45 + a0); return np.stack([np.cos(a), np.sin(a)], 1) * r / math.cos(math.pi / 8)     # r = distance of the sides


def moss_up(amount=0.4, base=0.0, seed=5, low=None):
    """Green on upward faces in patches; low = (height, strength): damp feet."""
    def f(V, N, W):
        n = kit.noise(V * 0.55, seed) * 0.6 + kit.noise(V * 1.7, seed + 1) * 0.3; up = np.clip(N[:, 2], 0, 1) ** 2; w = np.clip(amount * up + base + n * 0.55 - 0.12, 0, 0.9) * (up * amount + base > 0.02)
        if low is not None: w = np.maximum(w, np.clip((1 - (V[:, 2] - low[2] if len(low) > 2 else V[:, 2]) / low[0]), 0, 1) * low[1] * np.clip(0.7 + n, 0, 1))
        return np.maximum(W, w)
    return f
