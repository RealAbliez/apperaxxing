"""Parts kit of the castles: towers, windows, arches, roofs, balconies, banners, lanterns. Shared with the bridge and the courtyard.

    import sys; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/castles']
    import kit, parts as P
    p = kit.Part('CAS_Test', seed=1)
    m = P.at((0, 0, 3), az=0)                                    # a place on a wall: origin on its surface, local -Y points out of it, +X right, +Z up
    hole = P.window(p, m, 1.3, 3.2, 'lancet')                    # returns the outline to leave open in the wall
    P.skin(p, P.flat((-4, 0, 0), (4, 0, 0)), (0, 8), (0, 7), holes=[P.shift(hole, (4, 3))])

Every function adds to a kit.Part. `m` places it (see `at`), `detail` is 2 near the visitor, 1 from 60 m on, 0 on the skyline, `seed` varies it.
az = compass direction a thing faces: 0 south (front), 90 east, 180 north, -90 west.

Surfaces   skin, patches, stones, plate, reveal, flat, ring
Openings   window, door, arch_order, wedges
Trim       string_course, frieze, corbels, merlons, balustrade, buttress, pinnacle, gable, crocket, keystone, emblem, sun_disc
Roofs      slates_round, slates_plane, dormer, finial
Things     balcony, banner, lantern_bracket, lantern, gargoyle
Towers     Tower (class with everything), tower (one call)
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import kit
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator

LAYOUT = json.load(open(os.path.join(kit.ROOT, 'src', 'world', 'layout.json')))
GOLD, TRIM, IVORY, SLATE = 'gold_aged', 'stone_trim', 'stone_ivory', 'slate_teal'
WARM = (1.0, 0.84, 0.56)       # light behind stained glass in the evening
LIT = (1.0, 0.70, 0.36)       # lamps already burn behind windows on the shaded side (the packer cuts tints at 1). window() puts a SKT_light_window in front of these
RELIEF = 0.55                  # factor on all raised stones: calm walls, and the triangles go to the openings
AOLOW = 0.42                   # beyond the gate occlusion never goes darker than this
FAR = False                    # skyline.py: bevels with fewer rings, nobody comes closer than 50 m
DARK = (0.20, 0.17, 0.26)      # tint for deep holes: violet, never black
SLATE_W, SLATE_H = 3.0 / 11, 0.3


_kit_sweep = kit.Part.sweep
def _sweep(s, profile, path, mat, *a, caps=False, closed_profile=False, closed_path=False, m=None, tint=(1, 1, 1), wear=0.0, **k):
    """kit.sweep turns its end caps inwards when the profile runs counter-clockwise (they vanish in the engine). Closed here instead, facing out."""
    _kit_sweep(s, profile, path, mat, *a, closed_profile=closed_profile, closed_path=closed_path, m=m, tint=tint, wear=wear, **k)
    if caps and closed_profile and not closed_path:
        V = np.asarray(s.V[-1]); n = len(path); q = len(V) // n; T = V.reshape(n, q, 3).mean(1)
        for i, d in ((0, T[0] - T[1]), (n - 1, T[-1] - T[-2])):
            W = V[i * q:(i + 1) * q]; N = sum(np.cross(W[j] - W[0], W[(j + 1) % q] - W[0]) for j in range(q)); x = W[1] - W[0]; x = x / max(np.linalg.norm(x), 1e-9); y = np.cross(N / max(np.linalg.norm(N), 1e-12), x); o = list(range(q)) if N @ d > 0 else list(range(q))[::-1]
            _raw_mesh(s, W, [o], mat, [((W[j] - W[0]) @ x, (W[j] - W[0]) @ y) for j in o], tint=tint, wear=0.0)
    return s
_raw_mesh = kit.Part.mesh; kit.Part.sweep = _sweep

_kit_build = kit.Part.build
def _build(s, *a, **k):
    """Drops faces without area (left over where a bevel met itself), then builds."""
    if s.F:
        V = np.vstack(s.V); ok = []
        for i, f in enumerate(s.F):
            q = V[list(f)]; kp = np.nonzero(np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-4)[0]
            if 3 <= len(kp) < len(f): s.F[i] = tuple(f[j] for j in kp); s.UV[i] = [s.UV[i][j] for j in kp]
        for f in s.F: q = V[list(f)]; ok.append(np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1))) > 2e-6)
        for n in ('F', 'UV', 'fm', 'fr', 'ft', 'fs'): setattr(s, n, [x for x, y in zip(getattr(s, n), ok) if y])
    return _kit_build(s, *a, **k)
kit.Part.build = _build


# ------------------------------------------------------------------ placing
def at(pos=(0, 0, 0), az=0.0, tilt=0.0, s=1.0, roll=0.0):
    """Matrix for a part mounted at pos, facing the compass direction az, leaning back by tilt degrees."""
    return kit.mat4(pos, kit.rot(z=az) @ kit.rot(x=-tilt) @ kit.rot(y=roll), s)

def mul(m, pos=(0, 0, 0), r=(0, 0, 0), s=1.0): return np.asarray(m) @ kit.mat4(pos, r, s)
def pt(m, q): return (np.asarray(m) @ np.r_[np.asarray(q, float), 1.0])[:3]
def heading(m): d = np.asarray(m)[:3, :3] @ [0, -1, 0]; return math.degrees(math.atan2(d[0], -d[1]))


# ------------------------------------------------------------------ outlines: (N, 2) in the local x, z plane, counter-clockwise seen from the front
def area(P): x, y = np.asarray(P)[:, 0], np.asarray(P)[:, 1]; return 0.5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))
def ccw(P): P = np.asarray(P, float); return P if area(P) > 0 else P[::-1]
def shift(P, d): return np.asarray(P, float) + np.asarray(d, float)
def rect(w, h, x=0.0, z=0.0): return np.array([(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)])
def circle(r, n=20, x=0.0, z=0.0, a0=0.0): a = np.linspace(0, 2 * np.pi, n, endpoint=False) + math.radians(a0); return np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1)

def arch(w, h, rise=None, n=7, fat=0.06, z=0.0):
    """Opening with a pointed head: w wide, h high in all, standing at z."""
    rise = min(w * 0.92, h * 0.6) if rise is None else rise
    c = kit.pointed_arch(w, rise, n, fat)[::-1] + [0, z + h - rise]
    return np.vstack([[(-w / 2, z), (w / 2, z)], c]) if h - rise > 1e-3 else c

def lobes(r, k=4, n=5, c=0.52, x=0.0, z=0.0, a0=0.0):
    """Quatrefoil (k = 4), trefoil (3)...: k circles around the middle, r = outer radius."""
    q = r * (1 - c); d = r * c; P = []; h = math.pi / k; lim = math.asin(min(1.0, q / d)) if q < d else math.pi
    for i in range(k):
        for t in np.linspace(-h, h, n, endpoint=False):
            t2 = np.clip(t, -lim, lim); rr = d * math.cos(t2) + math.sqrt(max(q * q - (d * math.sin(t2)) ** 2, 0)); a = i * 2 * h + t + math.radians(a0); P.append((x + rr * math.cos(a), z + rr * math.sin(a)))
    return np.array(P)

def petal(a, da, r0, r1, bar=0.14, n=6):
    """One light of a rose window: between two spokes, round at the rim. a, da in degrees."""
    h = math.radians(da / 2); w = lambda r: r * math.sin(h) - bar / 2; P = []; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); rs = r1 - w(r1) * 0.95; ws = w(rs)
    P += [(r0, -max(w(r0), 0.02)), (rs, -ws)] + [(rs + (r1 - rs) * math.sin(t), -ws * math.cos(t)) for t in np.linspace(0, math.pi, n + 2)[1:-1]] + [(rs, ws), (r0, max(w(r0), 0.02))]
    return np.array([(x * c - y * s, x * s + y * c) for x, y in P])

def offset(P, d, closed=True):
    """Move an outline outwards (+) or inwards (-) by d metres."""
    P = np.asarray(P, float); e = np.roll(P, -1, 0) - P; l = np.linalg.norm(e, axis=1); l[l < 1e-9] = 1e-9; n = np.stack([e[:, 1], -e[:, 0]], 1) / l[:, None]; a, b = np.roll(n, 1, 0), n
    if not closed: a[0] = b[0]; b = b.copy(); b[-1] = a[-1]
    k = 1.0 / np.clip((1 + np.sum(a * b, 1)) / 1, 0.35, 2.0); return P + (a + b) * k[:, None] * d

def dense(P, step, closed=True):
    """Extra points along long edges, corners kept."""
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if closed else P; out = []
    for a, b in zip(Q[:-1], Q[1:]): n = max(1, int(math.ceil(np.linalg.norm(b - a) / step - 1e-6))); out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out if closed else out + [Q[-1]])

def inside(Q, P):
    """Which points Q lie in the polygon P."""
    Q, P = np.asarray(Q, float), np.asarray(P, float); r = np.zeros(len(Q), bool); a = P; b = np.roll(P, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        c = (y0 > Q[:, 1]) != (y1 > Q[:, 1]); r ^= c & (Q[:, 0] < (x1 - x0) * (Q[:, 1] - y0) / ((y1 - y0) if y1 != y0 else 1e-12) + x0)
    return r

def edge_dist(Q, P):
    """Distance of points Q from the border of polygon P."""
    Q, P = np.asarray(Q, float), np.asarray(P, float); d = np.full(len(Q), 1e9)
    for a, b in zip(P, np.roll(P, -1, 0)): e = b - a; t = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(Q - a - t[:, None] * e, axis=1))
    return d

def _cdt(pts, loops):
    """Triangles over the points, respecting the loops (lists of point indices)."""
    E = [(a, b) for l in loops for a, b in zip(l, list(l[1:]) + [l[0]])]; r = delaunay_2d_cdt([Vector((float(x), float(y))) for x, y in pts], E, [], 0, 1e-5)
    return np.array([(v.x, v.y) for v in r[0]]), np.array([t for t in r[2] if len(t) == 3], int)


# ------------------------------------------------------------------ surfaces
def flat(a, b, up=(0, 0, 1), batter=None):
    """surf(u, v, d) for a straight wall from a to b (seen from outside, left to right). batter(v) = metres further out at height v."""
    a, b, up = np.asarray(a, float), np.asarray(b, float), np.asarray(up, float); x = (b - a) / np.linalg.norm(b - a); o = np.cross(x, up)
    return lambda u, v, d: a + np.outer(u, x) + np.outer(v, up) + np.outer(np.asarray(d) + (0 if batter is None else batter(np.asarray(v, float))), o)

def _breaks(a, b, step, extra=()):
    n = max(1, int(round((b - a) / step))); g = np.linspace(a, b, n + 1); ex = np.array([e for e in extra if a + 1e-3 < e < b - 1e-3])
    if len(ex): g = np.array([x for i, x in enumerate(g) if i in (0, n) or np.min(np.abs(ex - x)) > step * 0.3])
    return np.unique(np.r_[g, ex])

def skin(p, surf, u, v, holes=(), step=(1.25, 1.25), rows=(), cols=(), closed=False, mat=IVORY, uv0=(0.0, 0.0), wander=0.02, tint=None, wear=None, seed=None, hide=0.40):
    """The wall itself: a gently uneven surface with real openings. holes = outlines in (u, v). tint(u, v) -> (N, 3), wear(u, v) -> (N,).
    closed: the last column is the first one (towers). rows / cols add grid lines, for instance under a ledge, where the shade is tight."""
    (u0, u1), (v0, v1) = u, v; X, Y = np.meshgrid(_breaks(u0, u1, step[0], cols), _breaks(v0, v1, step[1], rows)); G = np.stack([X.ravel(), Y.ravel()], 1); H = [ccw(h) for h in holes]; loops, pts = [], [G]
    if H:
        lim = 0.32 * min(step); keep = np.ones(len(G), bool); rim = (G[:, 0] < u0 + 1e-6) | (G[:, 0] > u1 - 1e-6) | (G[:, 1] < v0 + 1e-6) | (G[:, 1] > v1 - 1e-6)
        for h in H: keep &= ~inside(G, h) & (rim | (edge_dist(G, h) > lim))
        pts = [G[keep]]; n = keep.sum()
        for h in H: d = dense(h, min(step) * 0.8); loops.append(list(range(n, n + len(d)))); pts.append(d); n += len(d)
    Q, T = _cdt(np.vstack(pts), loops); c = Q[T].mean(1); ok = (c[:, 0] > u0) & (c[:, 0] < u1) & (c[:, 1] > v0) & (c[:, 1] < v1)
    for h in H: ok &= ~inside(c, h)
    T = T[ok]; e = Q[T]; ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1]); T = T[np.abs(ar) > 1e-7]; ar = ar[np.abs(ar) > 1e-7]; T[ar < 0] = T[ar < 0][:, ::-1]
    d = kit.noise(np.asarray(surf(Q[:, 0], Q[:, 1], np.zeros(len(Q)))) * 0.45 + 7.3, int(p.r.integers(1e6)) if seed is None else seed) * wander
    for h in H: d *= np.clip(edge_dist(Q, h) / 0.6, 0, 1)
    V = np.asarray(surf(Q[:, 0], Q[:, 1], d)); uv = (Q + np.asarray(uv0))[T].reshape(-1, 2)
    if closed:
        right = np.nonzero(Q[:, 0] > u1 - 1e-6)[0]; left = np.nonzero(Q[:, 0] < u0 + 1e-6)[0]; m = np.arange(len(Q)); V = V.copy()
        for i in right: m[i] = left[np.argmin(np.abs(Q[left, 1] - Q[i, 1]))]
        T = m[T]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); uv = uv.reshape(-1, 3, 2)[ok].reshape(-1, 2); T = T[ok]
    p.mesh(V, T.tolist(), mat, uv, rnd=0.5, wear=0.0 if wear is None else wear(Q[:, 0], Q[:, 1]), vtint=None if tint is None else tint(Q[:, 0], Q[:, 1])); p._skin = (Q, p.E[-1])
    for h in H: p.E[-1][edge_dist(Q, h) < hide] = -1.0       # they lie under a frame: finish() takes the shade of the open wall next to them
    return p

def clump(seed, scale=3.0, lo=0.0, hi=0.45):
    """Mask 0..1 in groups, so that raised stones sit together and leave calm wall between."""
    return lambda u, v: np.clip((kit.noise(np.stack([np.asarray(u) / scale, np.asarray(v) / scale * 1.25, np.zeros(len(u)) + 0.5], 1), seed) - lo) / max(hi - lo, 1e-6), 0, 1)

def stones(p, surf, u, v, relief, depth=(0.03, 0.09), holes=(), margin=0.04, bevel=0.035, mat=IVORY, uv0=(0.0, 0.0), closed=False, chip=0.18, wear=None, tint=None, seed=None, avoid=None):
    """Painted stones that stand proud of the wall, exactly where the painting shows them. relief(u, v) = chance 0..1 for a stone centred there."""
    (u0, u1), (v0, v1) = u, v; pat = kit.PATTERNS[mat]; s = pat['size']; r = p.r if seed is None else kit.rng(seed); C = np.array(pat['cells']); A = []
    for iu in range(math.floor((u0 + uv0[0]) / s) - 1, math.ceil((u1 + uv0[0]) / s) + 1):
        for iv in range(math.floor((v0 + uv0[1]) / s) - 1, math.ceil((v1 + uv0[1]) / s) + 1): A.append(C + [iu * s - uv0[0], iv * s - uv0[1], 0, 0])
    A = np.vstack(A); a, b, w, h = A.T; ok = (b >= v0) & (b + h <= v1 + 1e-6) & ((a >= u0 - 1e-6) & (a < u1 - 1e-6) if closed else (a >= u0) & (a + w <= u1)); A = A[ok]; a, b, w, h = A.T; cu, cv = a + w / 2, b + h / 2
    ok = r.random(len(A)) < (relief(cu, cv) if callable(relief) else relief) * (RELIEF if mat == IVORY else 1.0)
    for q in holes:
        q = ccw(q); g = np.stack([np.clip(np.linspace(0, 1, 5)[None, :, None] * w[:, None, None] + a[:, None, None], None, None).repeat(4, 2), (np.linspace(0, 1, 4)[None, None, :] * h[:, None, None] + b[:, None, None]).repeat(5, 1)], -1).reshape(-1, 2)
        near = inside(g, q) | (edge_dist(g, q) < margin); ok &= ~near.reshape(len(A), -1).any(1); ok &= ~((q[:, 0].min() > a) & (q[:, 0].max() < a + w) & (q[:, 1].min() > b) & (q[:, 1].max() < b + h))
    if avoid is not None and len(avoid): ok &= ~_rects_hit(A, avoid)
    A = A[ok]; n = len(A)
    if not n: return p
    if getattr(p, '_skin', None) is not None:                       # points of the wall that end up under a stone: finish() must not take their darkness for shade
        Q, E = p._skin; k = np.zeros(len(Q), bool); e = 0.10
        for x, y, ww, hh in A: k |= (Q[:, 0] > x - e) & (Q[:, 0] < x + ww + e) & (Q[:, 1] > y - e) & (Q[:, 1] < y + hh + e)
        E[k] = -1.0
    a, b, w, h = A.T; g = 0.010; hh = r.uniform(*depth, n); be = np.minimum(bevel * r.uniform(0.8, 1.25, n), hh * 0.8); sx, sy = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); cx, cy = a + w / 2, b + h / 2
    jit = r.uniform(-0.012, 0.012, (n, 4, 2)); hit = r.random((n, 4)) < chip * 0.5; jit[..., 0] -= sx * hit * r.uniform(0.03, 0.10, (n, 4)); jit[..., 1] -= sy * hit * r.uniform(0.02, 0.07, (n, 4)); til = r.uniform(-0.22, 0.22, (n, 4)) * hh[:, None]
    rings = []; up = np.minimum(hh + 0.02, 0.10)
    for ins, dep, G, grow in ((0.0, -0.03, 0, 1), (0.0, None, 0, 0), (0.32, None, 1, 0), (1.0, 0.0, 0, 0)):
        U = cx[:, None] + sx * (w / 2 - g - ins * be)[:, None] + jit[..., 0]; W = cy[:, None] + sy * (h / 2 - g - ins * be)[:, None] + jit[..., 1]
        D = np.full((n, 4), -0.03) if grow else (hh[:, None] + til - ((1 - ins) ** 1.6 * be)[:, None] if G == 0 else hh[:, None] + til - (0.30 * be)[:, None]); rings.append((U, W, D, G, np.stack([U + sx * up[:, None] * 0.6 * grow, W + sy * up[:, None] * 0.6 * grow], -1)))
    Vs, Gs, Us = [], [], []
    for U, W, D, G, T in rings: Vs.append(np.asarray(surf(U.ravel(), W.ravel(), D.ravel())).reshape(n, 4, 3)); Gs.append(np.full((n, 4), float(G))); Us.append(T + np.asarray(uv0))
    V = np.stack(Vs, 1).reshape(-1, 3); G = np.stack(Gs, 1).ravel(); UV = np.stack(Us, 1).reshape(-1, 2); F = []
    for k in range(3): F += [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for i in range(4)]
    F.append((12, 13, 14, 15)); F = np.array(F); FF = (F[None] + (np.arange(n) * 16)[:, None, None]).reshape(-1, 4); rn = np.repeat(r.random(n), len(F)); cu2 = np.repeat(cx, 16); cv2 = np.repeat(cy, 16)
    p.mesh(V, FF.tolist(), mat, UV[FF].reshape(-1, 2), edge=G, rnd=rn, wear=0.0 if wear is None else wear(cu2, cv2), vtint=None if tint is None else tint(cu2, cv2)); return p

def _rects_hit(A, B, g=.02):
    """Which rectangles of A (x, y, w, h) touch one of B."""
    h = np.zeros(len(A), bool)
    for x, y, w, l in B: h |= (A[:, 0] < x + w - g) & (A[:, 0] + A[:, 2] > x + g) & (A[:, 1] < y + l - g) & (A[:, 1] + A[:, 3] > y + g)
    return h

def patches(p, surf, u, v, seed, holes=(), large=.24, plain=.40, scale=1.6, size=4.2, closed=False, margin=.5, uv0=(0., 0.), wear=None, tint=None, depth=(.060, .090), keep=None):
    """Breaks an even wall up: in irregular patches of 3 to 5 m whose edges follow the joints the blocks are `scale` times larger; other patches are calm dressed stone, joints only hinted.
    large / plain = shares of the wall. Returns the rectangles that are taken (hand them to stones(avoid=...)). keep(u, v) -> True where the wall may change."""
    (u0, u1), (v0, v1) = u, v; pat = kit.PATTERNS[IVORY]; T = pat['size']; k = scale if not closed else (u1 - u0) / (T * max(1, round((u1 - u0) / (T * scale)))); s = T * k; C = np.array(pat['cells']) * k; A = []; r = kit.rng(seed + 400); o = np.array([0. if closed else r.uniform(0, s), r.uniform(0, s)])
    for iu in range(math.floor((u0 + o[0]) / s) - 1, math.ceil((u1 + o[0]) / s) + 1):
        for iv in range(math.floor((v0 + o[1]) / s) - 1, math.ceil((v1 + o[1]) / s) + 1): A.append(C + [iu * s - o[0], iv * s - o[1], 0, 0])
    A = np.vstack(A); a, b, w, h = A.T; ok = (b >= v0) & (b + h <= v1) & ((a >= u0 - 1e-6) & (a < u1 - 1e-6) if closed else (a >= u0) & (a + w <= u1)); A = A[ok]; a, b, w, h = A.T; c = np.stack([a + w / 2, b + h / 2], 1)
    P_ = np.asarray(surf(c[:, 0], c[:, 1], np.zeros(len(c)))); f = kit.noise(P_ / size + 3.1, seed) + .35 * kit.noise(P_ / (size * .45) + 8.2, seed + 1); lo, hi = np.quantile(f, [large, 1 - plain]); kind = np.where(f < lo, 1, np.where(f > hi, 2, 0)); ok = kind > 0
    if keep is not None: ok &= np.asarray(keep(c[:, 0], c[:, 1]), bool)
    for q in holes:
        q = ccw(q); X = np.stack([np.linspace(0, 1, 5)[None, :, None] * w[:, None, None] + a[:, None, None] + np.zeros((1, 1, 4)), np.linspace(0, 1, 4)[None, None, :] * h[:, None, None] + b[:, None, None] + np.zeros((1, 5, 1))], -1).reshape(-1, 2)
        near = inside(X, q) | (edge_dist(X, q) < margin); ok &= ~near.reshape(len(A), -1).any(1); ok &= ~((q[:, 0].min() > a) & (q[:, 0].max() < a + w) & (q[:, 1].min() > b) & (q[:, 1].max() < b + h))
    A, kind = A[ok], kind[ok]
    if not len(A): return A
    if getattr(p, '_skin', None) is not None:
        Q, E = p._skin; z = np.zeros(len(Q), bool)
        for x, y, ww, hh in A: z |= (Q[:, 0] > x - .1) & (Q[:, 0] < x + ww + .1) & (Q[:, 1] > y - .1) & (Q[:, 1] < y + hh + .1)
        E[z] = -1.0
    round8 = lambda X: np.stack([X[:, 0], (X[:, 0] + X[:, 1]) / 2, X[:, 1], X[:, 2], (X[:, 2] + X[:, 3]) / 2, X[:, 3]], 1)      # corners and a point between them along the round
    for kd in (1, 2):
        a, b, w, h = A[kind == kd].T; n = len(a)
        if not n: continue
        sx, sy = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1]); cx, cy = a + w / 2, b + h / 2; d = r.uniform(*depth, n) if kd == 1 else np.full(n, depth[0] - .008) + r.uniform(0, .008, n); L = [(-.02, -.03, 0), (.012, -.012, 0), (.055, 0., 1)] if kd == 1 else [(-.004, -.03, 0), (.004, 0., 0)]; jit = r.uniform(-.014, .014, (n, 4, 2)) * (kd == 1); hit = (r.random((n, 4)) < .10) * (kd == 1); jit[..., 0] -= sx * hit * r.uniform(.05, .14, (n, 4)); jit[..., 1] -= sy * hit * r.uniform(.04, .10, (n, 4)); Vs, Gs, Us = [], [], []
        ins = .045 if kd == 1 else .085; uc = np.stack([(a + o[0]) / k, (b + o[1]) / k], 1)
        for i, (e, dd, g) in enumerate(L):
            U = cx[:, None] + sx * (w / 2 - e)[:, None] + jit[..., 0]; W = cy[:, None] + sy * (h / 2 - e)[:, None] + jit[..., 1]; D = np.full((n, 4), -.03) if i == 0 else np.repeat((d + dd)[:, None], 4, 1); U, W, D = [round8(x) for x in (U, W, D)] if closed else (U, W, D); Vs.append(np.asarray(surf(U.ravel(), W.ravel(), D.ravel())).reshape(n, -1, 3)); Gs.append(np.full(U.shape, float(g)))
            f_ = lambda t, l: ins + (1 - 2 * ins) * np.clip(t / l, -.05, 1.05); Us.append(np.stack([uc[:, :1] + (w / k)[:, None] * f_(U - a[:, None], w[:, None]), uc[:, 1:] + (h / k)[:, None] * f_(W - b[:, None], h[:, None])], -1))
        m = len(L); n8 = 6 if closed else 4
        V = np.stack(Vs, 1).reshape(-1, 3); G = np.stack(Gs, 1).ravel(); UV = np.stack(Us, 1).reshape(-1, 2); z8 = (m - 1) * n8; F = np.array([(q * n8 + i, q * n8 + (i + 1) % n8, q * n8 + n8 + (i + 1) % n8, q * n8 + n8 + i) for q in range(m - 1) for i in range(n8)] + ([(z8, z8 + 1, z8 + 2, z8 + 3)] if n8 == 4 else [(z8, z8 + 1, z8 + 4, z8 + 5), (z8 + 1, z8 + 2, z8 + 3, z8 + 4)])); FF = (F[None] + (np.arange(n) * m * n8)[:, None, None]).reshape(-1, 4); rn = np.repeat(r.uniform(.2, .8, n) if kd == 1 else .5 + r.uniform(-.12, .12, n), len(F)); u2, v2 = np.repeat(cx, m * n8), np.repeat(cy, m * n8)
        if kd == 2:      # calm stones side by side need no flanks
            M_ = np.stack([np.stack([cx, b - .06], 1), np.stack([a + w + .06, cy], 1), np.stack([cx, b + h + .06], 1), np.stack([a - .06, cy], 1)], 1); cov = np.array([[((q[0] > a) & (q[0] < a + w) & (q[1] > b) & (q[1] < b + h)).any() for q in t] for t in M_]); side = [0, 1, 2, 3] if n8 == 4 else [0, 0, 1, 2, 2, 3]
            use = np.ones((n, len(F)), bool); use[:, :n8] = ~cov[:, side]; use = use.ravel(); FF = FF[use]; rn = rn[use]
        p.mesh(V, FF.tolist(), IVORY, UV[FF].reshape(-1, 2), edge=G, rnd=rn, wear=0.0 if wear is None else np.asarray(wear(u2, v2)) * .7, vtint=None if tint is None else tint(u2, v2) * (.945 if kd == 1 else .955))
    return A

def plate(p, outer, holes=(), thick=0.3, mat=TRIM, bevel=0.04, m=None, y=0.0, back=False, sides=True, tint=(1, 1, 1), rnd=None, wear=0.0, uv=None, bow=None):
    """Slab in the local x, z plane with any outline and any openings; front at y facing -Y, `thick` deep. Every arris is worn and carries edge light.
    Good for tracery, arcades, gables, pierced balustrades, wedge stones. back=True finishes the other side too. bow(x, z) -> extra depth y (curved plates)."""
    P = ccw(outer); H = [ccw(h) for h in holes]; r = p.r; lo, hi = P.min(0), P.max(0); w, h = hi - lo; b = bevel
    if uv is None:
        s = kit.PATTERNS.get(mat, {'size': 1.0})['size']
        if max(w, h) < 2.4: x0, y0, uw, uh = kit.cell_rect(mat, w, h, r); uv = lambda q: (np.asarray(q) - lo) * [uw / w, uh / h] + [x0, y0]
        else: o = r.uniform(0, s, 2); uv = lambda q: np.asarray(q) + o
    L = [(P, 1)] + [(q, -1) for q in H]; V, E, F, U = [], [], [], []; nv = 0; front, rear = [], []
    lev = [(-b, 0.0, 0.0), (-0.30 * b, 0.30 * b, 1.0), (0.0, b, 0.0)] if b > 0 else [(0.0, 0.0, 0.0)]
    end = [(0.0, thick - b, 0.0), (-0.30 * b, thick - 0.30 * b, 1.0), (-b, thick, 0.0)] if back and b > 0 else [(0.0, thick, 0.0)]
    if FAR and b > 0: lev = [(-b, 0.0, 0.6), (0.0, b, 0.0)]; end = [(0.0, thick - b, 0.0), (-b, thick, 0.6)] if back else end
    for q, sg in L:
        n = len(q); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]; idx = []
        for k, (ins, dy, g) in enumerate((lev + end) if sides else lev): Q = offset(q, ins * sg) if ins else q; V.append(np.c_[Q[:, 0], np.full(n, y + dy), Q[:, 1]]); E += [g] * n; idx.append(np.arange(nv, nv + n)); nv += n
        front.append((idx[0], V[-len(idx)][:, [0, 2]])); rear.append((idx[-1], V[-1][:, [0, 2]])); side0 = len(lev) - 1
        for k in range(len(idx) - 1):
            A, B = idx[k], idx[k + 1]; QA, QB = V[len(V) - len(idx) + k][:, [0, 2]], V[len(V) - len(idx) + k + 1][:, [0, 2]]
            for i in range(n):
                j = (i + 1) % n; f = (A[j], A[i], B[i], B[j]) if sg > 0 else (A[i], A[j], B[j], B[i])
                if k == side0: c = uv(q[i]); t = q[j] - q[i]; l = per[i + 1] - per[i]; nrm = np.array([t[1], -t[0]]) / max(l, 1e-9) * sg; d = thick - 2 * b; g = [uv(q[j]), uv(q[i]), uv(q[i] + nrm * min(d, 3.0)), uv(q[j] + nrm * min(d, 3.0))]; g = g if sg > 0 else [g[1], g[0], g[3], g[2]]
                else: a0, a1, b0, b1 = uv(QA[i]), uv(QA[j]), uv(QB[i]), uv(QB[j]); g = [a1, a0, b0, b1] if sg > 0 else [a0, a1, b1, b0]
                F.append(f); U += list(g)
    def cap(rings, flip):
        pts = np.vstack([q for _, q in rings]); ids = np.concatenate([i for i, _ in rings]); loops, n = [], 0
        for i, q in rings: loops.append(list(range(n, n + len(q)))); n += len(q)
        if len(rings) == 1 and _convex(rings[0][1]): T = np.array([(0, k, k + 1) for k in range(1, len(pts) - 1)]); Q = pts
        else: Q, T = _cdt(pts, loops); c = Q[T].mean(1); ok = inside(c, rings[0][1]); [ok.__iand__(~inside(c, q)) for _, q in rings[1:]]; T = T[ok]; near = np.argmin(((Q[:, None] - pts[None]) ** 2).sum(-1), 1) if len(Q) != len(pts) or not np.allclose(Q, pts) else None; T = T if near is None else near[T]; Q = pts
        for t in T:
            a = (Q[t[1]] - Q[t[0]]); c = (Q[t[2]] - Q[t[0]]); cr = a[0] * c[1] - a[1] * c[0]
            if abs(cr) < 1e-9: continue
            t = t if (cr > 0) != flip else t[::-1]; F.append(tuple(int(ids[i]) for i in t)); U.extend([uv(Q[i]) for i in t])
    cap(front, False)
    if back: cap(rear, True)
    V = np.vstack(V)
    if bow is not None: V[:, 1] += bow(V[:, 0], V[:, 2])
    p.mesh(V, F, mat, np.array(U), edge=np.array(E), tint=tint, rnd=rnd, wear=wear, m=m); return p

def panel(p, outline, y, m=None, holes=(), mat=IVORY, step=0.9, tint=(1, 1, 1), wear=0.0, uv0=None):
    """Back of a recess: flat, but with points inside, so that shade from the edges stays at the edges."""
    q = dense(ccw(outline), step); H = [dense(ccw(h), step) for h in holes]; lo, hi = q.min(0), q.max(0); X, Y = np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)); G = np.stack([X.ravel(), Y.ravel()], 1)
    if len(G): k = inside(G, q) & (edge_dist(G, q) > step * 0.35); [k.__iand__(~inside(G, h) & (edge_dist(G, h) > step * 0.35)) for h in H]; G = G[k]
    pts, loops, n = [G], [], len(G)
    for l in [q] + H: loops.append(list(range(n, n + len(l)))); pts.append(l); n += len(l)
    Q, T = _cdt(np.vstack(pts), loops); c = Q[T].mean(1); ok = inside(c, q); [ok.__iand__(~inside(c, h)) for h in H]; T = T[ok]; e = Q[T]; ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1]); T = T[np.abs(ar) > 1e-8]; ar = ar[np.abs(ar) > 1e-8]; T[ar < 0] = T[ar < 0][:, ::-1]
    o = p.r.uniform(0, 4, 2) if uv0 is None else np.asarray(uv0); p.mesh(np.c_[Q[:, 0], np.full(len(Q), y), Q[:, 1]], T.tolist(), mat, (Q + o)[T].reshape(-1, 2), rnd=0.5, tint=tint, wear=wear, m=m); return p

LEAST = np.array([.88, .86, .84])
HALF, COOL = np.array([0.80, 0.715, 0.625]), np.array([0.80, 0.785, 0.86])      # half-tone and cool stroke of the ivory, as factors on the painted colour

def wash(surf, seed, ledges=(), amount=0.42, tone=(1, 1, 1), inner=None, foot=1.0, runs=None, size=9.0, zones=()):
    """Vertex colour of a wall: two or three broad washes per bay, a warmer and darker foot, rain runs under every ledge (heights in v). Use for skin and stones alike.
    tone = factor for the whole wall. inner(points) = 0..1 where the wall looks into the shaded courtyard: warm light from the paving at the foot, violet higher up.
    runs = (u0, u1, spacing): single clear streaks under the ledges; hand f.cols to skin(cols=...) so that they stay narrow."""
    # zones = (z0, z1, factor): value steps of a courtyard wall, each hidden behind a band. Faces that can see the sun never go below LEAST.
    g = kit.rng(seed + 991); R = []
    if FAR: ledges, runs, amount, foot = (), None, min(amount, .22), min(foot, .45)       # beyond the gate only large calm values count
    if runs:
        for l in ledges:
            for u in np.arange(runs[0] + runs[2] * .5, runs[1], runs[2]): R.append((u + g.uniform(-.42, .42) * runs[2], l, g.uniform(2.2, 6.5), g.uniform(.30, .62), g.uniform(.55, 1.0))) if g.random() < .8 else None
    ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def f(u, v):
        u, v = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(v, float)); q = np.asarray(surf(u, v, np.zeros(len(u)))); w = q * [1, 1, .62] + kit.noise(q / 2.2, seed + 7)[:, None] * .7; one = np.ones((len(u), 3))
        t = one * [1.0, 0.975, 0.93]; k1 = ss(kit.noise(w / size, seed), -.02, .20)[:, None]; k2 = ss(kit.noise(w / (size * .8) + 9.1, seed + 1), .06, .28)[:, None]; t = t * (1 - .72 * amount * k1) + HALF * .72 * amount * k1; t = t * (1 - .55 * amount * k2) + COOL * .55 * amount * k2
        n = kit.noise(q * [.55, .55, .10] + 3.3, seed + 2); b = foot * np.clip(1 - v / (6.5 + 4 * n), 0, 1) ** 1.1; fo = 1 - np.outer(b, [0.12, 0.165, 0.24]); s = np.clip(n + .15, 0, 1); run = np.zeros(len(v))
        for l in ledges: run = np.maximum(run, np.where(v < l, np.clip(1 - (l - v) / 3.6, 0, 1) ** 1.2, 0) * s * .8)
        for x, l, h, d, k in R: run = np.maximum(run, np.where(v < l, np.clip(1 - (l - v) / h, 0, 1) ** .7, 0) * np.clip(1.25 - np.abs(u - x) / d, 0, 1) * k)
        if inner is not None:
            i = np.clip(np.asarray(inner(q), float), 0, 1)[:, None]; h = np.exp(-np.maximum(v, 0) / 4.2)[:, None]; c = np.array([1.0, .925, .775]) * h + np.array([.925, .895, .945]) * (1 - h); t = t * (1 - .80 * i) + c * .80 * i; fo = fo * (1 - .85 * i) + .85 * i
            for z0, z1, k in zones: b_ = (ss(v, z0 - .15, z0 + .15) * (1 - ss(v, z1 - .15, z1 + .15)))[:, None] * i; t = t * (1 - b_ + b_ * np.asarray(k))
        else: i = np.zeros((len(u), 1))
        o = t * fo * (1 - np.outer(run, [0.26, 0.24, 0.15]) * min(1, amount * 1.6)) * np.asarray(tone); return np.where(i > .5, o, np.maximum(o, LEAST))
    f.cols = tuple(c for x, l, h, d, k in R for c in (x - d, x, x + d)); return f

SUN = np.array(LAYOUT['sun']['toSun'], float)[[0, 2, 1]] * [1, -1, 1]; SUN /= np.linalg.norm(SUN)
def sunside(p, shade=(.66, .645, .80), half=(.905, .868, .885), sun=(1.0, .955, .865), court=False):
    """Large values on all stone of a finished part, by the way each point faces the sun: light, half-tone, shade, so that a tower turns even where the light is flat.
    court = leave faces that look north alone (they have value zones of their own)."""
    V = np.vstack(p.V); N = np.zeros_like(V); st = np.zeros(len(V), bool)
    for f, m in zip(p.F, p.fm):
        q = V[list(f)]; N[list(f)] += np.cross(q[1] - q[0], q[2] - q[0]) if len(f) == 3 else np.cross(q[2] - q[0], q[3] - q[1])
        if m.startswith('stone'): st[list(f)] = True
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; d = N @ SUN; ss = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((d - a) / (b - a), 0, 1))[:, None]; k0, k1 = ss(-.25, .22), ss(.28, .70); c = np.asarray(shade) * (1 - k0) + np.asarray(half) * k0; c = c * (1 - k1) + np.asarray(sun) * k1
    if court: w = np.clip(1.2 - 2.4 * N[:, 1:2], 0, 1); c = 1 - w + c * w
    c = np.where(st[:, None], c, 1.0); n = np.cumsum([len(t) for t in p.T])[:-1]; p.T = [np.asarray(t) * a for t, a in zip(p.T, np.split(c, n))]

NEAR = dict(shade=(.74, .72, .85), half=(.93, .90, .905), sun=(1.0, .975, .92), court=True)      # sunside for the gate corner

def _convex(P): e = np.roll(P, -1, 0) - P; f = np.roll(e, -1, 0); return bool(np.all(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0] > -1e-9))

def reveal(p, outline, y0, y1, m=None, mat=TRIM, splay=0.0, tint=(1, 1, 1), closed=True, wear=0.0):
    """Inner sides of an opening from depth y0 to y1; splay narrows it by that many metres."""
    q = np.asarray(outline, float); n = len(q); q2 = offset(q, -splay) if splay else q; V = np.vstack([np.c_[q[:, 0], np.full(n, y0), q[:, 1]], np.c_[q2[:, 0], np.full(n, y1), q2[:, 1]]]); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]; F, U = [], []; u0, v0 = p.r.uniform(0, 4, 2); d = y1 - y0
    for i in range(n if closed else n - 1): j = (i + 1) % n; F.append((i, j, j + n, i + n)); U += [(u0 + per[i], v0), (u0 + per[i + 1], v0), (u0 + per[i + 1], v0 + d), (u0 + per[i], v0 + d)]
    p.mesh(V, F, mat, U, tint=tint, m=m, wear=wear); return p

def glass(p, outline, y, m=None, tint=WARM, mat='glass_stained', box=None):
    """One pane; the painting covers it exactly once (or `box` = (x0, z0, x1, z1))."""
    q = ccw(outline); lo, hi = (q.min(0), q.max(0)) if box is None else (np.array(box[:2]), np.array(box[2:])); p.mesh(np.c_[q[:, 0], np.full(len(q), y), q[:, 1]], [tuple(range(len(q)))], mat, (q - lo) / (hi - lo), tint=tint, rnd=p.r.random(), m=m); return p

PANES = [(0.40, 0.56, 0.60, 0.70), (0.70, 0.57, 0.90, 0.71), (0.70, 0.31, 0.90, 0.45), (0.10, 0.56, 0.28, 0.70), (0.40, 0.31, 0.58, 0.45)]    # clear glass inside the painting of glass_window: u0, v0, u1, v1
AMBER = [(0.80, 0.62, 0.37), (0.84, 0.68, 0.45), (0.80, 0.55, 0.29), (0.86, 0.72, 0.52)]

def lampglass(p, outline, y, m=None):
    """Light of a lamp in a stained window: the yellow panes of the painted sun and its band shine (glass_window glows, glass_stained hardly does). The painted lead stays visible between them."""
    q = ccw(outline); lo, hi = q.min(0), q.max(0); r = p.r; C = []; e = lambda a, k: (0.5 + k * 0.5 * math.cos(a), 0.24 + k * 0.196 * math.sin(a)); inn = offset(q, -0.015)
    for k0, k1, n in ((0.625, 0.965, 11), (0.365, 0.585, 7)):
        for i in range(n): a, b = math.pi * (i + 0.07) / n, math.pi * (i + 0.93) / n; C.append([e(a, k0), e(a, k1), e((a + b) / 2, k1), e(b, k1), e(b, k0), e((a + b) / 2, k0)])
    C.append([e(a, 0.31) for a in np.linspace(0.05, math.pi - 0.05, 7)]); t = lambda x: 0.712 - 0.14 * (x - 0.5) ** 2; b = lambda x: 0.578 - 0.17 * (x - 0.5) ** 2
    for x0, x1, x2, x3 in ((0.02, 0.17, 0.24, 0.05), (0.20, 0.485, 0.485, 0.275), (0.515, 0.80, 0.725, 0.515), (0.835, 0.98, 0.95, 0.76)): C.append([(x3, b(x3)), (x2, b(x2)), (x1, t(x1)), ((x0 + x1) / 2, t((x0 + x1) / 2)), (x0, t(x0))])
    for c in C:
        c = np.array(c); P_ = ccw(lo + c * (hi - lo))
        if not inside(P_, inn).all(): continue
        w = PANES[r.integers(len(PANES))]; a, z = P_.min(0), P_.max(0); uv = (P_ - a) / (z - a) * [w[2] - w[0], w[3] - w[1]] + [w[0], w[1]]; p.mesh(np.c_[P_[:, 0], np.full(len(P_), y), P_[:, 1]], [tuple(range(len(P_)))], 'glass_window', uv, tint=AMBER[r.integers(len(AMBER))], rnd=r.random(), m=m)

TEAL = [(0.022, 0.135, 0.135), (0.035, 0.19, 0.175), (0.018, 0.10, 0.12)]      # for 'glow': light behind blue-green glass
GL = dict(mid=(.79, .71, .47), rim=(.655, .455, .215), teal=(.19, .455, .52), pale=(.34, .60, .62), off=(.11, .25, .33), off2=(.14, .30, .37), glint=(.31, .47, .52)); CLEAR = [(.415, .585, .575, .705), (.415, .315, .575, .445)]      # tints for glass_window (its light is painting^2 * tint^2 * 3.4)

def _clip(q, C):
    """Polygon q cut to the convex outline C."""
    q = [np.asarray(x, float) for x in q]
    for a, b in zip(C, np.roll(C, -1, 0)):
        e = b - a; o = []; f = lambda x: e[0] * (x[1] - a[1]) - e[1] * (x[0] - a[0])
        for u, v in zip(q, q[1:] + q[:1]):
            fu, fv = f(u), f(v)
            if fu >= 0: o.append(u)
            if (fu >= 0) != (fv >= 0): o.append(u + (v - u) * fu / (fu - fv))
        q = o
        if len(q) < 3: return None
    return np.array(q)

def tallglass(p, outline, y, m=None, lit=True, lead=.05):
    """One large picture behind a whole tall window: a fan of amber light rises from the sill through two thirds of the height, bright in the middle and deeper at its rim,
    blue-green glass with two pale strokes fills the head. lit=False: nobody is in, deep teal with one pale slanting reflection. The dark sheet behind the panes is the lead."""
    q = ccw(outline); lo, hi = q.min(0), q.max(0); w, h = hi - lo; cx = (lo[0] + hi[0]) / 2; r = p.r; z0 = lo[1]; C = offset(q, -.02); kx, kz = .95 * w, .64 * h
    panel(p, q, y + .08, m, mat=TRIM, step=1.5, tint=(.36, .27, .27) if lit else (.17, .16, .25))
    big = h > 8; K = [0, .20, .46, .73, 1.0, 1.26, 2.4] if big else [0, .5, 1.0, 2.4]; X = (.26, .62) if big else (.30,); A = [0.0] + [math.acos(x * w / kx) for x in X[::-1]] + [math.pi / 2]; A = A + [math.pi - a for a in A[-2::-1]]; e = lambda a, k: (cx + kx * k * math.cos(a), z0 + kz * k * math.sin(a))
    def pane(P_, col, yy):
        P_ = np.asarray(P_, float); c = CLEAR[r.integers(2)]; c = c if r.random() < .5 else (c[2], c[1], c[0], c[3]); a, b = P_.min(0), P_.max(0); d_ = np.maximum(b - a, 1e-6); f_ = min(1., 1.5 * d_[0] / d_[1]); o_ = r.uniform(0, 1 - f_); c = (c[0] + (c[2] - c[0]) * o_, c[1], c[0] + (c[2] - c[0]) * (o_ + f_), c[3]); uv = (P_ - a) / d_ * [c[2] - c[0], c[3] - c[1]] + [c[0], c[1]]; vt = np.array([col(x, z) for x, z in P_]); p.mesh(np.c_[P_[:, 0], np.full(len(P_), yy), P_[:, 1]], [tuple(range(len(P_)))], 'glass_window', uv, vtint=vt, rnd=.5, m=m)
    mid, rim = np.array(GL['mid']), np.array(GL['rim'])
    for i, (k0, k1) in enumerate(zip(K[:-1], K[1:])):
        for j, (a0, a1) in enumerate(zip(A[:-1], A[1:])):
            t = np.linspace(a0, a1, 4 if big else 2 if k1 > 1 else 3); P_ = ([e(a0, 0)] if k0 == 0 else [e(a, k0) for a in t[::-1]]) + [e(a, k1) for a in t]; P_ = ccw(P_); P_ = _clip(offset(P_, -lead), C)
            if P_ is None or abs(area(P_)) < .03: continue
            v = r.uniform(.93, 1.06)
            if not lit: c = np.array(GL['off2' if (i + j) % 3 == 0 else 'off']) * v; col = lambda x, z: c
            elif k0 < .99: col = lambda x, z: (lambda t: (mid * (1 - t) + rim * t) * v)(min(1, math.hypot((x - cx) / (.62 * w), (z - z0 - .24 * h) / (.44 * h)) ** 1.3))
            else: c = np.array(GL['teal']) * v; col = lambda x, z: c
            pane(P_, col, y)
    S = [(-.30, .70, .10, .13), (.16, .73, .085, .12)] if lit else [(-.40, .30, .20, .34)]      # pale strokes: x, z (shares of w, h), width, height
    for x, z, sw, sh in S:
        a = np.array([cx + x * w, z0 + z * h]); d = np.array([.24 * w if lit else .95 * w, sh * h]); b = np.array([sw * w * 1.2, 0]); P_ = _clip([a, a + b, a + b * .9 + d, a + d], C)
        if P_ is not None: g = np.array(GL['pale' if lit else 'glint']); pane(P_, lambda x, z: g, y - .04)

def _half(q, z):
    """Half width of a symmetrical outline at the height z."""
    x = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        if min(a[1], b[1]) - 1e-9 <= z <= max(a[1], b[1]) + 1e-9: x += [a[0], b[0]] if abs(a[1] - b[1]) < 1e-9 else [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])]
    return (max(x) - min(x)) / 2 if x else 0.0

def ring(p, profile, mat=TRIM, seg=36, bevel=0.03, m=None, arc=None, uref=None, **k):
    """Moulding around a tower: (radius, height) profile from bottom to top. arc = (az from, az to) leaves the rest open."""
    if arc is None: return p.lathe(profile, mat=mat, seg=seg, bevel=bevel, m=m, uref=uref, **k)
    a0, a1 = arc; s = max(2, int(round(seg * abs(a1 - a0) / 360))); return p.lathe(profile, mat=mat, seg=s, bevel=bevel, m=m, arc=(a0 - 90, a1 - 90), uref=uref, **k)

def wedges(p, curve, thick, y, depth, m=None, size=0.7, mat=TRIM, key=1.0, keyout=0.0, bevel=0.045, jitter=0.012, out=0.02, wear=0.0, apex=True, gap=0.010):
    """Cut stones along a curve (left foot, over the top, right foot). The apex of a pointed arch always lies in the middle of the keystone.
    key = size of the keystone, keyout = how far it stands out."""
    C = np.asarray(curve, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; O = _outer(C, thick); r = p.r; top = d[int(np.argmax(C[:, 1]))]; tot = d[-1]; cuts = []
    if apex and 0.2 < top / tot < 0.8:
        k = size * 0.55 * max(key, 1.0); L, R = top - k, tot - top - k; nl, nr = max(1, int(round(L / size))), max(1, int(round(R / size)))
        a = np.linspace(0, L, nl + 1); b = np.linspace(top + k, tot, nr + 1); a[1:-1] += r.uniform(-0.12, 0.12, max(nl - 1, 0)) * size; b[1:-1] += r.uniform(-0.12, 0.12, max(nr - 1, 0)) * size; cuts = [(a[i], a[i + 1], 0) for i in range(nl)] + [(L, top + k, 1)] + [(b[i], b[i + 1], 0) for i in range(nr)]
    else: n = max(1, int(round(tot / size))); a = np.linspace(0, tot, n + 1); a[1:-1] += r.uniform(-0.12, 0.12, max(n - 1, 0)) * size; cuts = [(a[i], a[i + 1], 0) for i in range(n)]
    ev = lambda X, t: np.array([np.interp(t, d, X[:, 0]), np.interp(t, d, X[:, 1])])
    for a, b, isk in cuts:
        g = gap / 2; mid = [t for t in d if a + 0.12 * size < t < b - 0.12 * size]; ts = [a + g] + mid + [b - g]; I = [ev(C, t) for t in ts]; Q = [ev(O, t) for t in ts]
        if isk and key != 1: ap = np.array([C[int(np.argmax(C[:, 1]))][0], 0]); Q = [q + (q - i) * (key - 1) for q, i in zip(Q, I)]
        poly = np.array(I[::-1] + Q) if False else np.array(I + Q[::-1]); poly = ccw(poly); poly = poly + r.uniform(-jitter, jitter, poly.shape) * 0.7; y0 = y - (keyout if isk else r.uniform(0, out)); plate(p, poly, thick=y + depth - y0, y=y0, mat=mat, bevel=bevel, m=m, wear=wear)
    return p

def _outer(C, thick):
    """Parallel curve on the outside (left of the direction of travel)."""
    e = np.diff(C, axis=0); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-12; n = np.stack([-e[:, 1], e[:, 0]], 1); a = np.vstack([n[:1], n]); b = np.vstack([n, n[-1:]]); k = 1 / np.clip(1 + np.sum(a * b, 1), 0.5, 2); return C + (a + b) * k[:, None] * thick

def arch_curve(w, h, rise=None, n=9, fat=0.06, base=0.0, grow=0.0, jambs=True):
    """Path up the left jamb, over the pointed head and down the right jamb. grow = parallel outwards by that much."""
    rise = min(w * 0.92, h * 0.6) if rise is None else rise; c = kit.pointed_arch(w, rise, n, fat) + [0, h - rise]
    if jambs: c = np.vstack([[(-w / 2, base)], c, [(w / 2, base)]])
    return _outer(c, grow) if grow else c


# ------------------------------------------------------------------ finishing
_kit_finish = kit.finish
def finish(*a, **k):
    """kit.finish, then wall points hidden under raised stones take the shade of their open neighbours (they carry -1 in the edge channel)."""
    import bpy
    _kit_finish(*a, **k)
    if FAR:
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and 'Paint' in o.data.color_attributes: q = o.data.color_attributes['Paint'].data; c = np.empty(len(o.data.loops) * 4, np.float32); q.foreach_get('color', c); c = c.reshape(-1, 4); c[:, 0] = AOLOW + (1 - AOLOW) * c[:, 0]; q.foreach_set('color', c.ravel())
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or 'Paint' not in o.data.color_attributes: continue
        me = o.data; at_ = me.color_attributes['Paint'].data; c = np.empty(len(me.loops) * 4, np.float32); at_.foreach_get('color', c); c = c.reshape(-1, 4)
        if not (c[:, 1] < 0).any(): continue
        L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); n = len(me.vertices); R = np.zeros(n); R[L] = c[:, 0]; bad = np.zeros(n, bool); bad[L[c[:, 1] < 0]] = True; e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        for _ in range(12):
            if not bad.any(): break
            w = np.zeros(n); t = np.zeros(n)
            for i, j in ((0, 1), (1, 0)): g = ~bad[e[:, j]]; np.add.at(w, e[g, i], 1); np.add.at(t, e[g, i], R[e[g, j]])
            f = bad & (w > 0); R[f] = t[f] / w[f]; bad &= ~f
        R[bad] = 0.9; m = c[:, 1] < 0; c[m, 0] = R[L[m]]; c[m, 1] = 0; at_.foreach_set('color', c.ravel())
kit.finish = finish


# ------------------------------------------------------------------ trim
HOOD = [(0.10, -0.06), (0.10, 0.08), (0.03, 0.20), (-0.09, 0.22), (-0.13, 0.10), (-0.13, -0.06)]   # profile across a hood mould: x towards the opening, y out of the wall
ROLL = [(math.cos(a) * 1.0, math.sin(a) * 1.0) for a in np.linspace(-0.35 * math.pi, 1.35 * math.pi, 8)]

def moulding(p, path, profile=HOOD, mat=TRIM, m=None, s=1.0, bevel=0.03, out=(0, -1, 0), y=0.0, **k):
    """Profile dragged along a curve on a wall: (N, 2) x, z points in the wall plane, or (N, 3)."""
    q = np.asarray(path, float); q = np.c_[q[:, 0], np.full(len(q), y), q[:, 1]] if q.shape[1] == 2 else q; return p.sweep(np.asarray(profile) * s, q, mat, bevel=bevel * s, up=out, m=m, **k)

def crocket(p, pos, s=0.4, m=None, lean=0.0, mat=TRIM):
    """Curled bud on the edge of a gable or pinnacle: one thick hook. pos in local x, z; lean = direction it grows in degrees from straight up (x side)."""
    a = math.radians(lean); d = np.array([math.sin(a), 0, math.cos(a)]); f = np.array([math.cos(a), 0, -math.sin(a)]) * (1 if lean >= 0 else -1); o = np.array([pos[0], pos[2] if len(pos) > 2 else 0.0, pos[1]], float)
    fat = 1.45 if s > .7 else 1.0; pts = [o - d * .2 * s, o + d * .30 * s, o + d * .62 * s + f * .10 * s, o + d * .84 * s + f * .34 * s, o + d * .74 * s + f * .58 * s] if s > .7 else [o - d * 0.2 * s, o + d * 0.35 * s, o + d * 0.85 * s + f * 0.12 * s, o + d * 1.0 * s + f * 0.5 * s, o + d * 0.72 * s + f * 0.72 * s]; p.tube(np.array(pts), np.array([0.26, 0.22, 0.24, 0.30, 0.16]) * s * fat, mat, seg=4 if FAR else 5, m=m); return p

def string_course(p, a, b, out=0.24, h=0.42, mat=TRIM, gold=False, m=None, step=2.5, sag=0.02):
    """Level moulding on a straight wall from a to b (3D points on its surface, left to right seen from outside)."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(2, int(np.linalg.norm(b - a) / step) + 1); P = np.linspace(a, b, n); P[1:-1, 2] += p.r.uniform(-sag, sag, n - 2); o = np.cross((b - a) / np.linalg.norm(b - a), [0, 0, 1])
    pr = [(-0.05, 0.0), (out * 0.55, 0.05 * h), (out, 0.42 * h), (out, 0.78 * h), (out * 0.45, h), (-0.05, h)]; p.sweep(pr, P, mat, bevel=0.035, m=m)
    if gold: p.sweep([(x * 0.09 + out * 0.62, y * 0.09 - 0.05) for x, y in ROLL], P, GOLD, bevel=0, m=m)
    return p

def band_course(p, a, b, h=.86, out=.15, m=None, step=2.4):
    """Broad band of pale dressed stone with a drip lip above: the value step of a large wall. Bottom edge from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(2, int(np.linalg.norm(b - a) / step) + 1); P_ = np.linspace(a, b, n); q = [(-.06, 0), (out * .7, 0), (out, .06), (out, h - .26), (out + .02, h - .24), (out + .20, h - .16), (out + .20, h - .03), (out + .06, h + .06), (-.06, h + .12)]; p.sweep(q, P_, TRIM, bevel=.03, m=m); return p

def frieze(p, a, b, h=1.0, out=0.06, m=None, trim=True):
    """Carved band with a moulding above and below, bottom edge from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(1, int(round(L / 2.0))); x = (b - a) / L; o = np.cross(x, [0, 0, 1]); F, U, V = [], [], []; rep = max(1, round(L / h)); u0 = p.r.integers(4)
    R = [0.0, 0.22, 0.5, 0.78, 1.0]; k = len(R)
    for i in range(n + 1): q = a + (b - a) * i / n + o * out; V += [q + [0, 0, h * t] for t in R]
    for i in range(n):
        for j in range(k - 1): F.append((k * i + j, k * i + k + j, k * i + k + j + 1, k * i + j + 1)); U += [(u0 + rep * i / n, R[j]), (u0 + rep * (i + 1) / n, R[j]), (u0 + rep * (i + 1) / n, R[j + 1]), (u0 + rep * i / n, R[j + 1])]
    p.mesh(V, F, 'stone_frieze', U, m=m)
    if trim:
        P = np.linspace(a, b, n + 1); k = [(-0.05, 0), (out + 0.10, 0.02), (out + 0.14, 0.12), (out + 0.02, 0.2), (-0.05, 0.2)]; p.sweep(k, P - [0, 0, 0.18], TRIM, bevel=0.025, m=m); p.sweep([(x * 1.35, y * 1.15) for x, y in k], P + [0, 0, h - 0.03], TRIM, bevel=0.025, m=m)
    return p

def corbel(p, m, w=0.62, out=1.2, h=1.5, detail=2, mat=TRIM):
    """Bracket of swelling rolls, like stacked shells. Its top is at local z = 0 and reaches `out` metres from the wall."""
    if detail < 1: p.hexa([(-w / 2, -out * 0.15, -h), (w / 2, -out * 0.15, -h), (w / 2, 0.1, -h), (-w / 2, 0.1, -h), (-w / 2, -out, 0), (w / 2, -out, 0), (w / 2, 0.1, 0), (-w / 2, 0.1, 0)], mat, bevel=0.0, m=m); return p
    k = 3 if detail > 1 else 2; q = [(0.12, 0.0), (0.12, -h)]; f = np.linspace(0, 1, k + 1); w2 = w * p.r.uniform(0.94, 1.06)
    for i in range(k):
        z0, z1 = -h * (1 - f[i]) ** 0.92, -h * (1 - f[i + 1]) ** 0.92; o0, o1 = -out * f[i] ** 0.85, -out * f[i + 1] ** 0.85; n = 3 if detail > 1 else 2
        for t in np.linspace(0, 1, n + 1)[1:]: q.append((o0 + (o1 - o0) * math.sin(t * math.pi / 2) ** 0.8, z0 + (z1 - z0) * (1 - math.cos(t * math.pi / 2)) * 0.92))
        q.append((o1, z1))
    q = np.array(q); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 0.02]]; R = np.array([[0, 1, 0, -w2 / 2], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)   # outline drawn in (y, z), extruded along x
    pl = np.c_[q[:, 0], q[:, 1]]; n = len(pl); a = area(pl); pl = pl if a > 0 else pl[::-1]; V = np.vstack([np.c_[np.full(n, -w2 / 2), pl], np.c_[np.full(n, w2 / 2), pl]])
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]; p.solid(V, F, mat, bevel=min(0.05, w * 0.1), seg=1, sharp=38, m=m); return p

def corbels(p, a, b, n, out=0.9, h=1.1, w=0.5, m=None, detail=2, arches=True, top=0.3):
    """Row of n corbels on a straight wall with small pointed arches between them. a, b = left and right end, at the height the row carries."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; az = math.degrees(math.atan2(x[1], x[0])); s = L / n; B = np.eye(4) if m is None else np.asarray(m)
    for i in range(n): corbel(p, B @ at(a + x * s * (i + 0.5) + [0, 0, -top], az), w, out - 0.08, h, detail)
    if arches:
        P = [(-L / 2, 0.0)] + [(L / 2, 0.0)]; low = []; r = min(s - w, 1.4) ; rise = min((s - w) * 0.62, h * 0.7); z = -top - rise * 0.15
        for i in range(n + 1):
            c = -L / 2 + s * i; ww = (s - w * 0.92) / 2
            pts = kit.pointed_arch(2 * ww, rise, 4 if detail > 1 else 2, 0.05) + [c, z - rise * 0.72]
            low += [q for q in pts if -L / 2 - 1e-6 <= q[0] <= L / 2 + 1e-6] if i not in (0, n) else [q for q in ([(c, pts[len(pts) // 2][1])] + list(pts[len(pts) // 2 + 1:]) if i == 0 else list(pts[:len(pts) // 2]) + [(c, pts[len(pts) // 2][1])])]
        poly = np.array([(L / 2, 0.02), (-L / 2, 0.02)] + low); plate(p, poly, thick=0.34, y=-out, bevel=0.04, m=B @ at((a + b) / 2, az))
    return p

def merlon(p, m, w=1.3, d=0.7, h=1.7, broken=False, detail=2, cap=True, new=False, capseg=2):
    """Battlement tooth with its little gabled hat. Stands on local z = 0, centred on y = 0."""
    r = p.r; hc = w * 0.36 if cap else 0; hb = h - hc; w2 = w * r.uniform(0.96, 1.05); mat = IVORY
    if broken:
        k = r.uniform(0.35, 0.55) * hb; c = np.array([(-w2 / 2, -d / 2, 0), (w2 / 2, -d / 2, 0), (w2 / 2, d / 2, 0), (-w2 / 2, d / 2, 0), (-w2 / 2, -d / 2, hb * 0.78), (w2 / 2, -d / 2, k), (w2 / 2, d / 2, k * 0.8), (-w2 / 2, d / 2, hb * 0.62)]); p.hexa(c, mat, bevel=0.07, m=m)
        p.block((w * 0.34, d * 0.5, 0.26), at=(w * 0.2, 0.1, k * 0.98), r=(8, -14, 24), m=m, bevel=0.05); return p
    tint = (1.04, 1.03, 1.0) if new else (1, 1, 1); p.block((w2, d, hb + 0.03), m=m, bevel=0.07 if detail > 1 else 0.0, jitter=0.03, tint=tint, seg=1)
    if cap:
        o = 0.13; x, y = w2 / 2 + o * 0.7, d / 2 + o; z = hb; lift = r.uniform(-0.02, 0.02); poly = [(-x, 0), (x, 0), (x, 0.13), (0, hc + lift), (-x, 0.13)]
        p.prism(poly, 2 * y, TRIM, at=(0, -y, z), bevel=0.045 if detail > 1 else 0.0, m=m, seg=capseg if detail > 1 else 1)
    return p

def merlons(p, a, b, w=1.35, gap=1.15, h=1.7, d=0.7, missing=(), broken=(), m=None, detail=2, cap=True, wall=0.0, sill=True):
    """Battlements from a to b on top of a wall. missing / broken = indices. wall = height of the solid parapet below the gaps."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; az = math.degrees(math.atan2(x[1], x[0])); n = max(1, int(round((L + gap) / (w + gap)))); s = (L + gap) / n; ww = s - gap; B = np.eye(4) if m is None else np.asarray(m)
    if wall > 0: q = int(max(1, round(L / 2.6))); [p.block((L / q - 0.012, d, wall), at=a + x * L * (i + 0.5) / q, r=(0, 0, az), m=B, bevel=0.05 if detail > 1 else 0, seg=1) for i in range(q)]
    for i in range(n):
        c = a + x * (i * s + ww / 2) + [0, 0, wall]; q = B @ at(c, az, roll=p.r.uniform(-0.9, 0.9)); lk = ww * p.r.uniform(0.94, 1.03)
        if i not in missing: merlon(p, q, lk, d, h * p.r.uniform(0.96, 1.03), i in broken, detail, cap, capseg=1)
        if sill and i < n - 1 and detail > 0: p.block((gap + 0.06, d + 0.16, 0.16), at=a + x * (i * s + ww + gap / 2) + [0, 0, wall - 0.02], r=(0, 0, az), mat=TRIM, bevel=0.04 if detail > 1 else 0, seg=1, m=B)
    return p

def pinnacle(p, m, w=1.0, h=5.0, shaft=0.42, detail=2, gold=True, crockets=3):
    """Slender crowned pier: square shaft, four little gables, a tall spirelet with buds and a gold tip."""
    hs = h * shaft; w2 = w * 0.86; p.block((w, w, hs), m=m, mat=TRIM, taper=(0.94, 0.94), bevel=0.07)
    if detail > 1:
        for k in range(4):
            q = mul(m, (0, 0, 0), (0, 0, 90 * k)); plate(p, [(-w * 0.55, 0), (w * 0.55, 0), (w * 0.55, 0.12 * w), (0, w * 0.95), (-w * 0.55, 0.12 * w)], thick=w * 0.3, y=-w * 0.56, bevel=0.045, m=mul(q, (0, 0, hs - w * 0.18)))
            plate(p, arch(w * 0.42, hs * 0.62, n=3), thick=0.05, y=-w * 0.5, mat=TRIM, bevel=0.0, tint=(0.62, 0.56, 0.66), m=mul(q, (0, 0, hs * 0.14))) if False else None
    p.block((w2, w2, h - hs - w * 0.2), at=(0, 0, hs + w * 0.05), m=m, mat=TRIM, taper=(0.16, 0.16), bevel=0.045, seg=2 if detail > 1 else 1)
    if detail > 1 and crockets:
        L = h - hs
        for k in range(4):
            q = mul(m, (0, 0, 0), (0, 0, 90 * k + 45))
            for i in range(crockets): t = (i + 0.8) / (crockets + 0.6); crocket(p, (w2 * 0.5 * (1 - 0.86 * t) * 1.30, hs + L * t * 0.92), 0.26 * w * (1.2 - 0.5 * t), q, lean=38)
    if gold: finial(p, mul(m, (0, 0, h - 0.25 * w)), 0.42 * w, crown=False)
    else: p.blob(0.16 * w, (0, 0, h), TRIM, sub=1, m=m)
    return p

def buttress(p, m, w=1.4, out=1.4, h=9.0, stages=(0.45, 0.8), detail=2, top='slope', shrink=0.72, foot=1.0, wear=0.0):
    """Stepped pier against a wall; local y = 0 is the wall, z = -foot the ground. Each stage ends in a steep weathering."""
    z0, o = -foot, out; z = list(np.array(stages) * h) + [h]; r = p.r
    for i, z1 in enumerate(z):
        o1 = o * (shrink if i < len(z) - 1 else 0.12); wi = w * (1 - 0.07 * i); hs = z1 - z0; sl = min(0.9, (o - o1) * 1.35); bv = 0.07 if detail > 1 else 0.0
        c = [(-wi / 2 * 1.04, -o * 1.05, z0), (wi / 2 * 1.04, -o * 1.05, z0), (wi / 2 * 1.04, 0.3, z0), (-wi / 2 * 1.04, 0.3, z0), (-wi / 2, -o, z1 - sl), (wi / 2, -o, z1 - sl), (wi / 2, 0.3, z1 - sl), (-wi / 2, 0.3, z1 - sl)]; p.hexa(np.array(c) + r.uniform(-0.02, 0.02, (8, 3)), IVORY, bevel=bv, m=m, wear=wear * (1.0 if i == 0 else 0.3), seg=1)
        e = 0.10; c = [(-wi / 2 - e, -o - e, z1 - sl - 0.05), (wi / 2 + e, -o - e, z1 - sl - 0.05), (wi / 2 + e, 0.26, z1 - sl - 0.05), (-wi / 2 - e, 0.26, z1 - sl - 0.05), (-wi / 2 - e, -o - e, z1 - sl + 0.12), (wi / 2 + e, -o - e, z1 - sl + 0.12), (wi / 2 + e * 0.4, 0.26, z1 + (0.3 + o1) * 0.9), (-wi / 2 - e * 0.4, 0.26, z1 + (0.3 + o1) * 0.9)]
        p.hexa(np.array(c) + r.uniform(-0.012, 0.012, (8, 3)), TRIM, bevel=bv * 0.7, m=m, wear=wear * 0.5, seg=2 if detail > 1 else 1); z0, o = z1 - sl - 0.2, o1
    return p

def stepped_buttress(p, m, w=1.9, out=2.6, h=11.0, steps=((1.0, .40), (.62, .72), (.30, 1.0)), foot=3.0, wear=0.0, wide=.07):
    """Heavy pier in clear steps: every step carries a thick sloped cap with a lip, lighter than the wall. steps = (depth, top) as parts of out and h. Reads from 200 m."""
    r = p.r; z0 = -foot
    for i, (d, t) in enumerate(steps):
        o, z1 = d * out, t * h; o1 = steps[i + 1][0] * out if i + 1 < len(steps) else 0.0; wi = w * (1 - wide * i); rise = (o - o1) * 1.35 + .1; zs = z1 - rise; b = .38 - .07 * i; k = 1.05 if i == 0 else 1.0
        c = [(-wi / 2 * k, -o * k, z0), (wi / 2 * k, -o * k, z0), (wi / 2 * k, b, z0), (-wi / 2 * k, b, z0), (-wi / 2, -o, zs + .05), (wi / 2, -o, zs + .05), (wi / 2, b, zs + .05), (-wi / 2, b, zs + .05)]; p.hexa(np.array(c) + r.uniform(-.02, .02, (8, 3)), IVORY, bevel=.07, m=m, wear=wear if i == 0 else 0, seg=1)
        e = .15; a = np.array([(-o - e, zs - .06), (-o - e, zs + .30), (-o1 + .02, z1 + .34), (b - .035, z1 + .34), (b - .035, zs - .06)]); x = wi / 2 + e; n = len(a); V = np.vstack([np.c_[np.full(n, -x), a], np.c_[np.full(n, x), a]]) + np.r_[r.uniform(-.015, .015, (n, 3)), r.uniform(-.015, .015, (n, 3))] * [1, 1, 0]
        p.solid(V, [tuple(range(n))[::-1] if area(a) > 0 else tuple(range(n)), tuple(range(n, 2 * n)) if area(a) > 0 else tuple(range(n, 2 * n))[::-1]] + [((j, (j + 1) % n, (j + 1) % n + n, j + n) if area(a) > 0 else (j + n, (j + 1) % n + n, (j + 1) % n, j)) for j in range(n)], TRIM, bevel=.06, seg=1, m=m); z0 = zs - .1
    return p

def emblem(p, m, s=1.0, mat=GOLD, thick=0.16, sun=True, detail=2):
    """Open crown over a rising sun. s = width in metres, centred on local x = 0, z = 0 (bottom of the crown)."""
    b = 0.03 * min(1.0, s); R = [(-0.40, 0.0), (0.40, 0.0), (0.40, 0.10), (0.50, 0.40), (0.47, 0.42), (0.24, 0.20), (0.03, 0.50), (-0.03, 0.50), (-0.24, 0.20), (-0.47, 0.42), (-0.50, 0.40), (-0.40, 0.10)]
    plate(p, np.array(R) * s, thick=thick, mat=mat, bevel=b, m=m, back=detail > 1)
    for x, z, q in ((-0.5, 0.45, 0.065), (0.5, 0.45, 0.065), (0, 0.555, 0.075)): p.lathe([(0, -q * s), (q * s * 0.8, -q * s * 0.55), (q * s, 0), (q * s * 0.8, q * s * 0.55), (0, q * s)], at=(x * s, thick / 2, z * s), mat=mat, seg=7, bevel=0, m=m)
    if sun:
        a = np.linspace(math.radians(12), math.radians(168), 9); o = np.stack([np.cos(a) * 0.40, np.sin(a) * 0.40 - 0.42], 1); i = np.stack([np.cos(a) * 0.31, np.sin(a) * 0.31 - 0.42], 1); plate(p, np.vstack([o, i[::-1]]) * s, thick=thick * 0.8, mat=mat, bevel=b, m=m, back=detail > 1)
        a = np.linspace(math.radians(8), math.radians(172), 8); plate(p, np.stack([np.cos(a) * 0.23, np.sin(a) * 0.22 - 0.42], 1) * s, thick=thick, mat=mat, bevel=b, m=m, back=detail > 1)
        for t in (18, 162): u = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]); v = np.array([-u[1], u[0]]); c = np.array([0, -0.42]); plate(p, np.array([c + u * 0.46 - v * 0.035, c + u * 0.62, c + u * 0.46 + v * 0.035]) * s, thick=thick * 0.7, mat=mat, bevel=b * 0.6, m=m, back=detail > 1)
    return p

def sun_disc(p, m, r=1.6, rays=12, detail=2):
    """The gold sun over the inner gate: a boss, a carved ring and wavy rays, long and short in turn, on a round stone."""
    plate(p, circle(r * 1.10, 28), thick=0.5, y=-0.14, bevel=0.06, m=m); plate(p, circle(r * 1.32, 28), [circle(r * 1.10 - 0.02, 28)], thick=0.6, y=-0.34, bevel=0.07, m=m)
    for i in range(rays * 2):
        a = i / (rays * 2) * 2 * math.pi; L = r * (0.98 if i % 2 == 0 else 0.76); w = r * (0.105 if i % 2 == 0 else 0.075); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); k = 0.05 * r * (1 if i % 2 else 0)
        plate(p, [u * r * 0.42 - v * w, u * r * 0.66 - v * w * 0.95 + v * k, u * L + v * k * 0.4, u * r * 0.66 + v * w * 0.95 + v * k, u * r * 0.42 + v * w], thick=0.16, y=-0.27 - 0.03 * (i % 2), mat=GOLD, bevel=0.035, m=m)
    A = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])   # turns a lathe axis out of the wall
    p.lathe([(r * 0.46, 0.10), (r * 0.46, 0.34), (r * 0.40, 0.40), (r * 0.36, 0.36), (r * 0.30, 0.38), (r * 0.18, 0.47), (0.0, 0.50)], mat=GOLD, seg=20, bevel=0.03, m=np.asarray(m) @ A); return p

def finial(p, m, s=1.0, crown=True, pennant=False):
    """Gold tip of a roof: collar, ball, open crown with a sun disc standing in it, needle. About 3.2 s high."""
    p.lathe([(0.34 * s, -0.25 * s), (0.40 * s, 0.0), (0.24 * s, 0.10 * s), (0.17 * s, 0.32 * s), (0.30 * s, 0.50 * s), (0.30 * s, 0.62 * s), (0.13 * s, 0.80 * s), (0.10 * s, 1.15 * s)] + ([(0.07 * s, 1.5 * s), (0.0, 2.1 * s)] if not crown else [(0.10 * s, 1.35 * s), (0.0, 1.4 * s)]), mat=GOLD, seg=8, bevel=0, m=m)
    if crown:
        n = 6; R, h = 0.42 * s, 0.62 * s; z = 1.12 * s; p.lathe([(R * 0.72, z), (R * 0.92, z + 0.02 * s), (R * 0.95, z + 0.16 * s), (R * 0.72, z + 0.18 * s)], mat=GOLD, seg=12, bevel=0, m=m); p.lathe([(0, z - 0.1 * s), (R * 0.85, z + 0.03 * s)], mat=GOLD, seg=12, bevel=0, m=m)
        for i in range(n): a = i / n * 2 * math.pi; c, d = math.cos(a), math.sin(a); p.tube([(c * R * 0.82, d * R * 0.82, z + 0.08 * s), (c * R * 1.12, d * R * 1.12, z + 0.36 * s), (c * R * 1.34, d * R * 1.34, z + h)], [0.085 * s, 0.07 * s, 0.03 * s], GOLD, seg=5, caps=False, m=m); FAR or p.blob(0.075 * s, (c * R * 1.36, d * R * 1.36, z + h + 0.03 * s), GOLD, sub=1, noise_amp=0, m=m)
        q = mul(m, (0, -0.05 * s, z + 0.62 * s)); plate(p, circle(0.27 * s, 12), thick=0.10 * s, mat=GOLD, bevel=0.03 * s, m=q, back=True)
        for i in range(8): a = i / 8 * 2 * math.pi; u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); plate(p, [u * 0.25 * s - v * 0.06 * s, u * (0.50 if i % 2 == 0 else 0.40) * s, u * 0.25 * s + v * 0.06 * s], thick=0.07 * s, y=0.015 * s, mat=GOLD, bevel=0 if FAR else 0.015 * s, m=q, back=True)
        p.tube([(0, 0, z), (0, 0, z + 0.45 * s)], 0.06 * s, GOLD, seg=5, caps=False, m=m)
    return p


# ------------------------------------------------------------------ openings
def tracery(kind, w, h, rise=None, bar=0.16, n=7):
    """(outline, lights): the opening and the panes inside it."""
    O = arch(w, h, rise, n);
    if kind == 'double':
        wl = (w - 3 * bar) / 2 + bar * 0.35; rr = min(w * 0.92, h * 0.6) if rise is None else rise; sp = h - rr; rl = wl * 0.95; zl = sp + rl * 0.62; c = (wl + bar) / 2; q = min(w * 0.25, (h - zl) * 0.42); zq = zl + q * 0.80
        return O, [arch(wl, zl, rl, 5) + [-c, bar * 0.4], arch(wl, zl, rl, 5) + [c, bar * 0.4], lobes(q, 4, 5, x=0, z=min(zq, h - q * 1.75), a0=0)]
    return O, [offset(O, -0.05)]

def window(p, m, w=1.2, h=3.0, kind='lancet', detail=2, depth=0.5, tint=WARM, sill=True, hood=True, frame=0.34, rise=None, gold=False, wear=0.0, lit=None):
    """Opening with frame, sill, hood mould, tracery and glass. kind: slot | lancet | double. Local origin = middle of the sill on the wall surface.
    Returns the outline (local x, z) that the wall must leave open."""
    r = p.r; O, lights = tracery(kind, w, h, rise, n=6 if detail > 1 else 4); f = frame; lamp = tint is LIT and detail > 1 and kind != 'slot'
    if lamp: p.nlamp = getattr(p, 'nlamp', 0) + 1; p.socket(f'SKT_light_window_{p.nlamp:02d}', pt(m, (0, -0.55, h * 0.36)), (0, 0, heading(m)), radius=3.6 + w, intensity=0.24 + 0.06 * w)
    if kind == 'slot':
        if detail > 1:
            C = arch_curve(w, h, rise, 4); wedges(p, C, f, -0.05, 0.34, m, size=0.98, bevel=0.04); reveal(p, offset(O, 0.02), 0.10, depth + 0.25, m, splay=0.0, tint=(0.80, 0.77, 0.86)); p.block((w + 2 * f + 0.12, 0.42, 0.24), at=(0, 0.06, -0.22), m=m, mat=TRIM, bevel=0.05)
            p.mesh(np.c_[O[:, 0], np.full(len(O), depth + 0.2), O[:, 1]], [tuple(range(len(O)))], TRIM, O * 0.5, tint=DARK, rnd=0.2, m=m)
        else:
            plate(p, offset(O, f * 0.8), [O], thick=0.3, y=-0.09, bevel=0.0 if FAR else .05, m=m); reveal(p, offset(O, 0.02), 0.05, 0.4, m, tint=(0.7, 0.66, 0.78)); p.mesh(np.c_[O[:, 0], np.full(len(O), 0.38), O[:, 1]], [tuple(range(len(O)))], TRIM, O * 0.5, tint=DARK, rnd=0.2, m=m)
        return offset(O, 0.10)
    if detail > 1:
        C = arch_curve(w, h, rise, 6); sp = h - (min(w * 0.92, h * 0.6) if rise is None else rise)
        head = C[1:-1]; wedges(p, head, f, -0.06, 0.34, m, size=0.52, key=1.3, keyout=0.07, bevel=0.045)       # arch stones
        for sx in (-1, 1):                                                                                      # jambs, long and short in turn
            z = 0.0; k = r.integers(2)
            while z < sp - 0.05:
                hh = min(r.uniform(0.42, 0.62) if not lamp else r.uniform(.56, .74), sp - z); hh = sp - z if sp - z - hh < 0.22 else hh; ww = f * ((1.38, .94) if not lamp else (2.05, 1.08))[0 if k % 2 else 1]; k += 1; y0 = -0.05 - r.uniform(0, 0.03) - .05 * lamp; plate(p, rect(ww, hh - 0.012, sx * (w / 2 + ww / 2), z), y=y0, thick=0.36, bevel=0.042, m=m, wear=wear)
                z += hh
        plate(p, offset(O, 0.08), lights, thick=0.24, y=0.17, bevel=0.05, m=m); reveal(p, offset(O, 0.02), -0.0, 0.2, m, tint=(1.0, 0.86, 0.62) if lamp else (1, 1, 1))
        [glass(p, offset(q, 0.02), 0.36, m, tint) for q in lights]
        if lamp: [lampglass(p, q, 0.348, m) for q in lights if np.ptp(q[:, 1]) > np.ptp(q[:, 0]) * 1.2]
        if gold: moulding(p, offset(head, 0) if False else _outer(head, -0.02), [(x * 0.055, y * 0.055) for x, y in ROLL], GOLD, m, y=0.12, bevel=0)
        if sill: p.block((w + 2 * f + 0.30, 0.62, 0.30), at=(0, 0.02, -0.28), m=m, mat=TRIM, bevel=0.07, taper=(0.97, 0.86), wear=wear); p.block((w + 2 * f - 0.05, 0.40, 0.24), at=(0, 0.06, -0.48), m=m, mat=TRIM, bevel=0.06)
        if hood:
            c = _outer(arch_curve(w, h, rise, 6, jambs=False), f + 0.10); e = c[[0, -1]]; moulding(p, c, HOOD, m=m, y=-0.02)
            for x, z in e: p.block((0.36, 0.40, 0.34), at=(x, -0.08, z - 0.30), m=m, mat=TRIM, bevel=0.07)
    else:
        tall = FAR and h >= 4.4 and detail > 0
        if tall: f = .28; O, lights = tracery(kind, w, h, rise, bar=.25 if h > 8 else .17, n=5)
        plate(p, offset(O, f), lights, thick=0.5, y=-0.12, bevel=0.05 if detail else 0.0, m=m)
        if tall:
            tallglass(p, offset(O, .02), .16, m, lit=r.random() > .3 if lit is None else lit)
            for k in ((.345, .655) if h > 8 else ()): p.block((w + .06, .22, .36), at=(0, -.01, h * k - .18), m=m, mat=TRIM, bevel=.04, seg=1)      # two crossbars
        else: [glass(p, offset(q, 0.03), 0.16, m, tint) for q in lights]
        if sill and detail: p.block((w + 2 * f + 0.2, 0.5, 0.3), at=(0, 0.0, -0.3), m=m, mat=TRIM, bevel=0.05, seg=1)
    return offset(O, 0.12)

def rose(p, m, r=1.6, petals=10, detail=2, tint=WARM, frame=0.42, depth=0.5, rim=True):
    """Round window with a hub, long petals and small round lights between their heads. Centre at the local origin. Returns the outline to leave open."""
    n = 40 if detail > 1 and not FAR else 26; O = circle(r, n); da = 360.0 / petals; bar = max(0.12, 0.055 * r); hub = r * 0.17; H = [lobes(hub, 4 if r < 3 else 6, 4)] + [petal(i * da + 90, da, hub + bar * 1.1, r * 0.80, bar, 6 if detail > 1 and not FAR else 3) for i in range(petals)]; q = r * math.sin(math.radians(da / 2)) * 0.27; H += [circle(q, 6 if FAR else 8, *(np.array([math.cos(a), math.sin(a)]) * (r * 0.985 - q - bar * 0.35))) for a in np.radians(np.arange(petals) * da + 90 + da / 2)]
    th = 0.26 + 0.03 * r; plate(p, circle(r + 0.08, n), H, thick=th, y=0.15, bevel=min(0.06, bar * 0.33), m=m)
    for i, h in enumerate(H):
        g = offset(h, 0.03)
        if tint is LIT and i <= petals: w = PANES[i % 5]; k = ccw(g); a, z = k.min(0), k.max(0); p.mesh(np.c_[k[:, 0], np.full(len(k), 0.15 + th * 0.75), k[:, 1]], [tuple(range(len(k)))], 'glass_window', (k - a) / (z - a) * [w[2] - w[0], w[3] - w[1]] + [w[0], w[1]], tint=AMBER[i % 4], rnd=0.5, m=m)
        elif tint is LIT and FAR: k = ccw(g); p.mesh(np.c_[k[:, 0], np.full(len(k), 0.15 + th * 0.75), k[:, 1]], [tuple(range(len(k)))], 'glow', [(0, 0)] * len(k), tint=TEAL[i % 3], rnd=p.r.random(), m=m)
        else: glass(p, g, 0.15 + th * 0.75, m, tint, box=None)
    if rim:
        c = circle(r, n)[::-1]; c = np.vstack([c, c[:1]]); s = (0.62 if r < 3 else 1.1) * (1.5 if FAR else 1); k = int(round(2 * math.pi * r / s)); a = np.linspace(0, 2 * np.pi, k + 1) + 0.1
        for i in range(k): t = np.linspace(a[i] + 0.004, a[i + 1] - 0.004, 3); o = p.r.uniform(0, 0.05); plate(p, np.vstack([np.stack([np.cos(t), np.sin(t)], 1) * r, (np.stack([np.cos(t), np.sin(t)], 1) * (r + frame * (1 + o)))[::-1]]), y=-0.08 - o * 0.5, thick=0.42, bevel=0.05, m=m)
        A = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); R = r + frame; e = 1 + 0.15 * r / 1.6; p.lathe([(R + 0.16 * e, -0.05), (R + 0.17 * e, 0.12), (R + 0.06 * e, 0.24 * e), (R - 0.03, 0.22 * e), (R - 0.06, 0.05)], mat=TRIM, seg=n, bevel=0.03, m=np.asarray(m) @ A)
        p.lathe([(r + 0.015, -0.12), (r - 0.05, 0.0), (r - 0.03, 0.06), (r + 0.03, 0.06)][::-1] if False else [(r + 0.05, 0.02), (r + 0.06, 0.13), (r - 0.0, 0.15), (r - 0.045, 0.07), (r - 0.03, -0.06)], mat=GOLD, seg=n, bevel=0, m=np.asarray(m) @ A)
    return offset(O, 0.12)

def door(p, m, w=1.3, h=2.6, detail=2, frame=0.36, step=True, open_=0.0, lit=True, hood=True, rise=None):
    """Side door: pointed frame, studded teal planks with gold straps, a step and a small light above. Returns the outline to leave open. Stands on local z = 0."""
    O = arch(w, h, rise, 5); C = arch_curve(w, h, rise, 5); wedges(p, C, frame, -0.10, 0.44, m, size=0.56, key=1.35, keyout=0.08); reveal(p, offset(O, 0.02), 0.06, 0.5, m); top = O[2:] ; x = np.linspace(-w / 2, w / 2, 5); y = 0.26
    ev = lambda q: h - (min(w * 0.92, h * 0.6) if rise is None else rise) + _arch_y(w, min(w * 0.92, h * 0.6) if rise is None else rise, q)
    for i in range(4):
        a, b = x[i] + 0.006, x[i + 1] - 0.006; k = [a, b] if i in (0, 3) else [a, b]; poly = np.array([(a, 0.02), (b, 0.02)] + [(q, ev(q) - 0.01) for q in np.linspace(b, a, 3)]); s = b - a; row = p.r.integers(8)
        plate(p, poly, y=y + p.r.uniform(-0.012, 0.012), thick=0.10, mat='door_royal', bevel=0.02, m=m, uv=lambda q, a=a, s=s, row=row: np.stack([np.atleast_2d(q)[:, 1] + row * 0.37, 0.25 * row + (np.atleast_2d(q)[:, 0] - a) / s * 0.25], 1).squeeze())
    for z in (h * 0.16, h * 0.52): p.block((w * 0.92, 0.07, 0.13), at=(0, y - 0.02, z), m=m, mat=GOLD, bevel=0.02); p.blob(0.09, (w * 0.34, y - 0.07, z + 0.065), GOLD, sub=1, noise_amp=0, m=m)
    t = np.linspace(0, 2 * math.pi, 9); p.tube(np.stack([w * 0.28 + 0.10 * np.sin(t), np.full(9, y - 0.10), h * 0.40 + 0.10 * np.cos(t)], 1), 0.022, GOLD, seg=5, caps=False, m=m)
    if hood: c = _outer(arch_curve(w, h, rise, 5, jambs=False), frame + 0.08); moulding(p, c, HOOD, m=m, y=-0.06); [p.block((0.34, 0.36, 0.3), at=(q[0], -0.12, q[1] - 0.26), m=m, mat=TRIM, bevel=0.06) for q in c[[0, -1]]]
    if step: p.block((w + 1.1, 0.95, 0.20), at=(0, -0.24, -0.18), m=m, mat='paving_ivory', bevel=0.05)
    return offset(O, 0.12)

def _arch_y(w, rise, x): h = w / 2; R = (h * h + rise * rise) / (2 * h); return math.sqrt(max(R * R - (abs(x) + R - h) ** 2, 0.0))

def arch_order(p, m, w=7.6, h=11.5, orders=3, step=0.55, depth=0.6, base=0.0, rise=None, size=0.75, shafts=True, gold=(1,), key=1.5, keyout=0.3, detail=2, impost=True, thick_in=0.9):
    """Stepped portal. w, h = clear opening of the innermost order; every order outwards is `step` wider and stands `depth` further forward.
    Local y = 0 is the front of the outermost order. Returns the outline the wall must leave open."""
    rise = min(w * 0.86, h * 0.6) if rise is None else rise; sp = h - rise; n = 9 if detail > 1 else 5
    for i in range(orders):
        g = i * step; y = (orders - 1 - i) * depth; C = arch_curve(w, h, rise, n, 0.05, base=base, grow=g); d = depth + 0.12 if i else thick_in
        wedges(p, C, step + 0.05, y, d, m, size=size * (1.0 + 0.08 * i), key=key if i == orders - 1 else 1.12, keyout=keyout if i == orders - 1 else 0.03, bevel=0.055, out=0.03)
        if i < orders - 1 and shafts:                           # a slim column in every nook, running on over the arch as a roll
            r = 0.155; q = _outer(arch_curve(w, h, rise, n, 0.05, grow=g, jambs=False), step - r * 0.9); mat = GOLD if i in gold else TRIM; yy = y - r * 0.8
            moulding(p, q, [(x * r * 0.92, z * r * 0.92) for x, z in ROLL], mat, m, y=yy, bevel=0)
            for sx in (-1, 1):
                x = sx * (w / 2 + g + step - r * 0.9); p.lathe([(r * 1.9, base), (r * 1.9, base + 0.35), (r * 1.45, base + 0.42), (r * 1.7, base + 0.52), (r * 1.15, base + 0.64), (r, base + 0.8), (r * 0.94, sp - 0.95)], at=(x, yy, 0), mat=TRIM, seg=10, bevel=0.02, m=m)
                p.lathe([(r * 0.98, sp * 0.46), (r * 1.42, sp * 0.46 + 0.05), (r * 1.42, sp * 0.46 + 0.17), (r * 0.98, sp * 0.46 + 0.22)], at=(x, yy, 0), mat=GOLD, seg=10, bevel=0.02, m=m); p.lathe([(r * 1.2, sp - 0.98), (r * 1.25, sp - 0.86), (r * 0.98, sp - 0.82)], at=(x, yy, 0), mat=GOLD, seg=10, bevel=0, m=m)
                p.lathe([(r * 1.0, sp - 0.84), (r * 1.15, sp - 0.62), (r * 1.9, sp - 0.32)], at=(x, yy, 0), mat=TRIM, seg=10, bevel=0, m=m)
        if impost:
            for sx in (-1, 1):
                x0, x1 = w / 2 + g - 0.07, w / 2 + g + step + (0.16 if i == orders - 1 else 0.03); p.block((x1 - x0, d + 0.10 + (0 if i else -0.0), 0.36), at=(sx * (x0 + x1) / 2, y - 0.12 + (d + 0.10) / 2, sp - 0.32), m=m, mat=TRIM, bevel=0.06)
    return offset(arch(w, h, rise, n, 0.05, z=0.0), (orders - 1) * step + 0.2)

def keystone(p, m, w=1.7, h=2.4, out=0.6, wreath=True):
    """Giant keystone with the emblem in gold. Local origin = middle of its foot, on the wall surface."""
    c = np.array([(-w * 0.36, -out * 0.75, 0), (w * 0.36, -out * 0.75, 0), (w * 0.36, 0.3, 0), (-w * 0.36, 0.3, 0), (-w * 0.5, -out, h), (w * 0.5, -out, h), (w * 0.5, 0.3, h), (-w * 0.5, 0.3, h)]); p.hexa(c, TRIM, bevel=0.11, seg=3, m=m)
    p.block((w * 1.22, out + 0.62, 0.30), at=(0, -out / 2 + 0.13, h - 0.03), m=m, mat=TRIM, bevel=0.08); p.block((w * 0.8, out + 0.34, 0.26), at=(0, -out / 2 * 0.8 + 0.15, -0.16), m=m, mat=TRIM, bevel=0.08)
    a = math.degrees(math.atan2(out * 0.25, h)); emblem(p, mul(m, (0, -out * 0.90 - 0.10, h * 0.50), (a, 0, 0)), w * 0.80, thick=0.18); return p


# ------------------------------------------------------------------ roofs
def _slate_uv(n_slates, rows, r): return r.integers(11) * SLATE_W, r.integers(10) * SLATE_H

def slates_round(p, prof, z0=0.0, scale=1.2, rows=(2, 3), lift=(0.05, 0.10), seg=(12, 48), m=None, sides=None, ragged=0.03, missing=0.03, wear=None, cap=True, lip=True, tint=None):
    """Round roof in real steps. prof = (N, 2) radius, height from the eave to the tip. Every 2-3 painted rows the slates step out over the ones below."""
    P = np.asarray(prof, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; r = p.r; L = s[-1]; a = 0.0; h = SLATE_H * scale; ev = lambda t: (np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])); first = True
    while a < L - 0.15:
        k = int(r.integers(rows[0], rows[1] + 1)); b = min(a + k * h, L); R0, Z0 = ev(a); R1, Z1 = ev(min(b + 0.12, L)); lf = r.uniform(*lift) * (0.45 if R0 < 0.8 else 1.0); t = np.array([R1 - R0, Z1 - Z0]); t /= np.linalg.norm(t) + 1e-9; nr, nz = t[1], -t[0]
        n = sides or int(np.clip(round(2 * math.pi * R0 / (1.05 * scale)), *seg)); slate = max(3 if sides is None else sides, round(2 * math.pi * R0 * 0.93 / (SLATE_W * scale))); u0, v0 = _slate_uv(slate, k, r); A = np.linspace(0, 2 * math.pi, n, endpoint=False) + (r.uniform(0, 1) if sides is None else math.pi / n)
        dz = r.uniform(-ragged, ragged, n) if sides is None else np.zeros(n); gone = r.random(n) < missing * (sides is None); dz = np.where(gone, dz + 0.16 * scale, dz); lf2 = lf * (1 + r.uniform(-0.25, 0.25, n)); ln = (b - a) + 0.12 if b < L else b - a
        bot = np.stack([(R0 + nr * lf2 + t[0] * dz) * np.cos(A), (R0 + nr * lf2 + t[0] * dz) * np.sin(A), Z0 + nz * lf2 + t[1] * dz + z0], 1); top = np.stack([(R1 + nr * 0.005) * np.cos(A), (R1 + nr * 0.005) * np.sin(A), np.full(n, Z1 + nz * 0.005 + z0)], 1); inn = np.stack([(R0 - nr * 0.05) * np.cos(A), (R0 - nr * 0.05) * np.sin(A), np.full(n, Z0 - nz * 0.05 + z0)], 1)
        F, U = [], []; vb = v0 + k * SLATE_H
        for i in range(n):
            j = (i + 1) % n; ui, uj = u0 + slate * SLATE_W * i / n, u0 + slate * SLATE_W * (i + 1) / n; F.append((i, j, n + j, n + i)); U += [(ui, vb - dz[i] / scale), (uj, vb - dz[j] / scale), (uj, vb - ln / scale), (ui, vb - ln / scale)]
        if lip:
            for i in range(n): j = (i + 1) % n; ui, uj = u0 + slate * SLATE_W * i / n, u0 + slate * SLATE_W * (i + 1) / n; F.append((2 * n + i, 2 * n + j, j, i)); U += [(ui, vb - 0.02), (uj, vb - 0.02), (uj, vb - 0.10), (ui, vb - 0.10)]
        V = np.vstack([bot, top, inn]); W = 0.0 if wear is None else wear(V if m is None else V @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]); rn = r.random(n); p.mesh(V, F, SLATE, U, rnd=np.r_[rn, rn] if lip else rn, wear=W, m=m, tint=(1, 1, 1) if tint is None else tint); a = b
    return p

def slates_plane(p, a, b, c, d, scale=1.2, rows=(2, 3), lift=(0.05, 0.10), col=1.1, m=None, sag=0.05, ragged=0.03, missing=0.03, wear=None, lip=True):
    """Flat roof plane in steps: a, b = eave from left to right seen from outside, c, d = ridge above b and above a."""
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); H = (np.linalg.norm(d - a) + np.linalg.norm(c - b)) / 2; r = p.r; h = SLATE_H * scale; t = 0.0; n0 = np.cross(b - a, d - a); n0 /= np.linalg.norm(n0); f = lambda x, y: ((a + np.outer(x, b - a)) * (1 - y)[:, None] + (d + np.outer(x, c - d)) * y[:, None]) - np.outer(np.sin(np.pi * y) * np.sin(np.pi * np.clip(x, 0, 1)), [0, 0, sag])
    while t < H - 0.12:
        k = int(r.integers(rows[0], rows[1] + 1)); e = min(t + k * h, H); y0, y1 = t / H, min(e + 0.12, H) / H; W = np.linalg.norm(b - a) * (1 - y0) + np.linalg.norm(c - d) * y0; n = max(1, int(round(W / (col * scale)))); x = np.linspace(0, 1, n + 1); lf = r.uniform(*lift, n + 1); dz = r.uniform(-ragged, ragged, n + 1); dz[r.random(n + 1) < missing] += 0.16 * scale
        u0, v0 = _slate_uv(0, k, r); S = max(1, round(W / (SLATE_W * scale))) * SLATE_W; bot = f(x, np.full(n + 1, y0) + dz / H) + np.outer(lf, n0); top = f(x, np.full(n + 1, y1)) + n0 * 0.005; inn = f(x, np.full(n + 1, y0)) - n0 * 0.05; F, U = [], []; vb = v0 + k * SLATE_H; ln = (y1 - y0) * H; N = n + 1
        for i in range(n): F.append((i, i + 1, N + i + 1, N + i)); U += [(u0 + S * x[i], vb - dz[i] / scale), (u0 + S * x[i + 1], vb - dz[i + 1] / scale), (u0 + S * x[i + 1], vb - ln / scale), (u0 + S * x[i], vb - ln / scale)]
        if lip:
            for i in range(n): F.append((2 * N + i, 2 * N + i + 1, i + 1, i)); U += [(u0 + S * x[i], vb - 0.02), (u0 + S * x[i + 1], vb - 0.02), (u0 + S * x[i + 1], vb - 0.1), (u0 + S * x[i], vb - 0.1)]
            for i, q in ((0, 1), (n, -1)): F.append((i, N + i, 2 * N + i) if q > 0 else (N + i, i, 2 * N + i)); U += [(u0, vb), (u0, vb - ln / scale), (u0 + 0.05, vb)]
        V = np.vstack([bot, top, inn]); w = 0.0 if wear is None else wear(V); rn = r.random(n); p.mesh(V, F, SLATE, U, rnd=np.r_[rn, rn, 0.5, 0.5] if lip else rn, wear=w, m=m); t = e
    return p

def gable_roof(p, m, w, l, h, over=0.35, scale=1.2, detail=2, thick=0.22, ridge=True, sag=0.12, wear=None):
    """Small or large pitched roof: w wide (x), l long (y, starting at local y = 0 and going back), h high. Eaves at z = 0."""
    x = w / 2 + over; dz = h * over / (w / 2); y0, y1 = -over, l
    for s in (-1, 1): e0, e1 = np.array([s * x, y0, -dz]), np.array([s * x, y1, -dz]); r0, r1 = np.array([0, y0, h]), np.array([0, y1, h]); q = (e0, e1, r1, r0) if s > 0 else (e1, e0, r0, r1); slates_plane(p, *q, scale=scale, m=m, sag=sag, wear=wear, lip=detail > 0)
    if ridge:
        n = max(2, int(l / (3.5 if FAR else 1.2))); P = np.stack([np.zeros(n), np.linspace(y0, y1, n), h - sag * np.sin(np.linspace(0, math.pi, n)) + 0.06], 1); p.sweep([(0.20, -0.16), (0.12, 0.06), (0.0, 0.13), (-0.12, 0.06), (-0.20, -0.16)], P, GOLD, bevel=0.02, m=m)
    return p

def dormer(p, m, w=1.7, h=2.4, back=2.6, detail=2, tint=WARM, roof=None):
    """Little house in the roof: pointed window, own roof, gold tip. Local origin = middle of its foot at the front; `back` = how far it runs into the roof."""
    rh = w * 0.95 if roof is None else roof; O = arch(w * 0.52, h * 0.74, n=5 if detail > 1 else 3); g = np.array([(-w / 2, -0.8), (w / 2, -0.8), (w / 2, h * 0.62), (0, h * 0.62 + rh * 0.86), (-w / 2, h * 0.62)]); O = O + [0, h * 0.12]
    plate(p, g, [O], thick=0.3, bevel=0.05, m=m); glass(p, offset(O, 0.03), 0.2, m, tint); y = back
    for s in (-1, 1): a, b = (s * w / 2 * 0.96, 0.2), (s * w / 2 * 0.96, y); V = [(a[0], a[1], -0.8), (b[0], b[1], -0.8), (b[0], b[1], h * 0.62), (a[0], a[1], h * 0.62)]; f = (0, 1, 2, 3) if s > 0 else (3, 2, 1, 0); q = [(0, 0), (y, 0), (y, h * .62), (0, h * .62)]; o = p.r.uniform(0, 4, 2); p.mesh(V, [f], IVORY, [np.array(q[i]) + o for i in f], m=m)
    gable_roof(p, mul(m, (0, 0, h * 0.60)), w, y, rh, over=0.26, scale=1.0, detail=detail, sag=0.0)
    for s in (-1, 1): x = w / 2 + 0.30; z = h * 0.60; k = rh / (w / 2); p.sweep([(0.11, -0.10), (0.11, 0.10), (-0.11, 0.10), (-0.11, -0.10)], np.array([(s * x, -0.30, z - 0.30 * k), (0, -0.30, z + rh)])[::s], GOLD if detail > 1 else TRIM, bevel=0.03, up=(0, -1, 0), closed_profile=True, caps=True, m=m)
    p.block((w * 0.8, 0.42, 0.2), at=(0, -0.05, h * 0.12 - 0.2), m=m, mat=TRIM, bevel=0.05); finial(p, mul(m, (0, -0.22, h * 0.60 + rh)), 0.34, crown=False); return p


# ------------------------------------------------------------------ things
def balustrade(p, a, b, h=1.1, thick=0.34, m=None, detail=2, posts=True, bay=1.9, kind='arch', ends=(True, True), wear=0.0):
    """Pierced parapet from a to b: posts, panels with small pointed openings, a fat hand rail."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; az = math.degrees(math.atan2(x[1], x[0])); n = max(1, int(round(L / bay))); s = L / n; B = np.eye(4) if m is None else np.asarray(m); pw = thick * 1.35
    for i in range(n):
        q = B @ at(a + x * s * (i + 0.5), az); w = s - pw * 0.9; k = max(1, int(round(w / (0.62 if detail > 1 else 1.05 if not FAR else 1.7)))); e = w / k; H = [arch(e * 0.60, h * 0.50, n=4 if detail > 1 else 2) + [-w / 2 + e * (j + 0.5), h * 0.17] for j in range(k)] if detail > 0 else []
        plate(p, rect(w + 0.05, h - 0.16), H, thick=thick * 0.72, y=-thick * 0.36, bevel=0.035 if detail > 1 else 0.0, m=q, back=detail != 0, wear=wear)
        if not H: pass
    p.sweep([(thick * 0.62, 0.0), (thick * 0.70, 0.13), (thick * 0.42, 0.25), (-thick * 0.42, 0.25), (-thick * 0.70, 0.13), (-thick * 0.62, 0.0)], np.linspace(a, b, max(2, n + 1 if detail > 1 else n // 3 + 1)) + [0, 0, h - 0.2], TRIM, bevel=0.035 if detail > 1 else 0, m=B)
    if posts:
        for i in range(n + 1):
            if (i == 0 and not ends[0]) or (i == n and not ends[1]): continue
            q = B @ at(a + x * s * i, az); p.block((pw, pw, h + 0.12), m=q, mat=TRIM, bevel=0.05 if detail > 1 else 0, seg=1); p.block((pw * 1.3, pw * 1.3, 0.16), at=(0, 0, h + 0.09), m=q, mat=TRIM, bevel=0.045, seg=1); p.lathe([(pw * 0.42, h + 0.22), (pw * 0.5, h + 0.36), (pw * 0.34, h + 0.52), (0, h + 0.58)], mat=TRIM, seg=8, bevel=0, m=q) if detail > 1 else None
    return p

def balcony(p, m, w=4.0, out=1.7, h=1.1, detail=2, brackets=3, wear=0.3):
    """Three-sided balcony on heavy brackets. Local z = 0 is its floor, y = 0 the wall."""
    c = w * 0.24; O = np.array([(-w / 2, 0.35), (-w / 2, -out * 0.62), (-w / 2 + c, -out), (w / 2 - c, -out), (w / 2, -out * 0.62), (w / 2, 0.35)]); R = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
    for z, g, t, mt in ((-0.05, 0.0, 0.30, TRIM), (-0.34, -0.16, 0.24, TRIM), (-0.52, -0.30, 0.16, GOLD)):   # floor slab and two mouldings under it
        q = O.copy(); q[1:5] = offset(O, g)[1:5] if False else O[1:5] * [1 + g / (w / 2), 1 + g / out]; q[0, 0] = q[1, 0]; q[5, 0] = q[4, 0]; q = q[::-1]; n = len(q); V = np.vstack([np.c_[q, np.full(n, z - t)], np.c_[q, np.full(n, z)]]); V[:, 0] *= 1; q2 = area(q); order = range(n) if q2 > 0 else range(n)[::-1]; ii = list(order)
        F = [tuple(ii[::-1]), tuple(i + n for i in ii)] + [(ii[i], ii[(i + 1) % n], ii[(i + 1) % n] + n, ii[i] + n) for i in range(n)]; p.solid(V, F, mt, bevel=0.06 if mt == TRIM else 0.03, m=m, wear=wear if z > -0.1 else 0)
    k = O * [0.94, 0.90]; k[0, 1] = k[5, 1] = 0.05
    for i in range(1, 6 - 1 + 0):
        if i == 4: a, b = k[4], k[5]
        else: a, b = k[i], k[i + 1]
        balustrade(p, (*a, -0.05), (*b, -0.05), h, m=m, detail=detail, bay=1.6, ends=(True, i == 9), wear=wear * 0.5)
    a, b = k[0], k[1]; balustrade(p, (*a, -0.05), (*b, -0.05), h, m=m, detail=detail, bay=1.6, ends=(False, False), wear=wear * 0.5)
    for i in range(brackets): x = (i - (brackets - 1) / 2) * (w * 0.76 / max(brackets - 1, 1)); corbel(p, mul(m, (x, 0, -0.60)), 0.5, out * (0.86 if abs(x) < w * 0.3 else 0.66), out * 1.05, detail)
    return p

def banner(cloth, p, m, w=1.6, h=5.0, nx=6, nz=16, out=0.55, seed=0, rod=True, sway=1.0):
    """Royal cloth on a gold rod. `cloth` is its own Part (it moves), `p` gets the rod. Local origin = middle of the rod, on the wall surface."""
    r = kit.rng(seed + 77); a, b = r.uniform(0, 6.28, 2); V, W = [], []
    for j in range(nz + 1):
        t = j / nz
        for i in range(nx + 1): s = i / nx; x = w * (s - 0.5) * (1 - 0.05 * math.sin(t * math.pi * 0.9)); f = (0.10 * math.sin(s * 8.5 + a + t * 1.1) + 0.05 * math.sin(s * 15 + b)) * (0.25 + 0.75 * t) * w / 1.8; V.append((x, -out + f + 0.08 * t * math.sin(t * 5 + a), -0.12 - h * t - 0.10 * t * math.sin(s * math.pi) * (1 if t > 0.9 else 0.0))); W.append(sway * t ** 1.3)
    F, U = [], []; N = nx + 1
    for j in range(nz):
        for i in range(nx): q = j * N + i; f = (q, q + N, q + N + 1, q + 1); F.append(f); U += [((k % N) / nx, 1 - (k // N) / nz) for k in f]
    cloth.mesh(V, F, 'cloth_royal', U, wear=np.array(W), rnd=r.random(), m=m)
    if rod:
        x = w / 2 + 0.28; p.tube([(-x, -out, 0), (0, -out, 0.03), (x, -out, 0)], 0.075, GOLD, seg=8, m=m)
        for s in (-1, 1): p.lathe([(0.075, 0), (0.15, 0.05), (0.17, 0.16), (0.10, 0.27), (0.0, 0.36)], mat=GOLD, seg=8, bevel=0, m=np.asarray(m) @ kit.mat4((s * x, -out, 0), (0, 90 * s, 0))); p.tube([(s * w * 0.36, 0.15, 0.10), (s * w * 0.36, -out * 0.5, 0.16), (s * w * 0.36, -out, 0.02)], [0.09, 0.07, 0.06], GOLD, seg=6, m=m)
        for i in range(5): p.tube([(w * (i / 4 - 0.5) * 0.92, -out, 0.0), (w * (i / 4 - 0.5) * 0.92, -out, -0.16)], 0.10, GOLD, seg=8, m=m) if False else None
    return p

def lantern(p, m, s=0.7, light='amber', name=None, radius=8.0, intensity=1.0):
    """Hanging lantern, six-sided gold cage around a glowing core. Local origin = its top ring; s = height."""
    q = mul(m, (0, 0, 0), s=s); p.lathe([(0.0, -1.0), (0.13, -0.96), (0.24, -0.88), (0.27, -0.80), (0.24, -0.76)], mat=GOLD, seg=6, bevel=0, m=q); p.lathe([(0.27, -0.30), (0.36, -0.26), (0.34, -0.22), (0.16, -0.06), (0.10, 0.02), (0.0, 0.05)], mat=GOLD, seg=6, bevel=0, m=q); p.lathe([(0.0, -0.32), (0.27, -0.30)], mat=GOLD, seg=6, bevel=0, vflip=False, m=q) if False else None
    for i in range(6): a = math.radians(i * 60); c, d = math.cos(a), math.sin(a); p.tube([(c * 0.235, d * 0.235, -0.80), (c * 0.29, d * 0.29, -0.26)], 0.030, GOLD, seg=4, caps=False, m=q)
    p.lathe([(0.0, -0.78), (0.12, -0.72), (0.17, -0.56), (0.13, -0.40), (0.0, -0.30)], mat='glow', seg=8, bevel=0, tint=(1.0, 0.72, 0.36), m=q); t = np.linspace(0, 2 * math.pi, 8); p.tube(np.stack([0.08 * np.sin(t), np.zeros(8), 0.10 + 0.08 * np.cos(t)], 1), 0.022, GOLD, seg=4, caps=False, m=q)
    if name: p.socket(name, pt(q, (0, 0, -0.55)), radius=radius, intensity=intensity)
    return p

def lantern_bracket(p, m, out=0.95, s=0.75, name=None, radius=8.0, intensity=1.0, mat='metal_dark'):
    """Wrought scroll on a wall plate, a lantern hanging from its beak. Local origin on the wall, at the height of the arm."""
    plate(p, offset(arch(0.26, 0.9, 0.2, 3), 0.0) + [0, -0.55], thick=0.12, y=-0.07, mat=mat, bevel=0.025, m=m); a = np.array([(0, -0.04, -0.42), (0, -out * 0.35, -0.34), (0, -out * 0.72, -0.02), (0, -out * 0.98, 0.16), (0, -out * 1.12, 0.10), (0, -out * 1.10, -0.04)]); c = kit.smooth_path(a, 2); p.tube(c, np.linspace(0.055, 0.03, len(c)), mat, seg=5, m=m); p.tube([(0, -0.03, 0.18), (0, -out * 0.98, 0.17)], 0.045, mat, seg=6, m=m)
    p.blob(0.075, (0, -out * 1.0, 0.18), GOLD, sub=1, noise_amp=0, m=m); p.tube([(0, -out, 0.15), (0, -out, -0.10)], 0.022, mat, seg=4, m=m); lantern(p, mul(m, (0, -out, -0.18)), s, name=name, radius=radius, intensity=intensity); return p

def gargoyle(p, m, s=1.0, mat=TRIM):
    """Water spout: a crouching long-necked bird with folded wings. Local -Y = the way it looks out."""
    body = kit.smooth_path([(0, 0.5, -0.05), (0, 0.0, 0.0), (0, -0.55, 0.10), (0, -0.95, 0.30), (0, -1.30, 0.34), (0, -1.55, 0.22)], 3); f = np.linspace(0, 1, len(body)); p.tube(body * s, np.interp(f, [0, .2, .4, .58, .75, .88, 1], [.34, .38, .33, .20, .21, .15, .06]) * s, mat, seg=8, m=m)
    p.tube(np.array([(0, -1.44, 0.17), (0, -1.70, 0.12), (0, -1.86, 0.06)]) * s, np.array([.10, .07, .04]) * s, GOLD, seg=6, m=m)
    for k in (-1, 1):
        p.hexa(np.array([(k * .30, .5, -.28), (k * .44, .4, -.22), (k * .30, -.62, .08), (k * .20, -.55, .02), (k * .30, .55, .30), (k * .46, .45, .30), (k * .34, -.42, .42), (k * .22, -.40, .40)])[[0, 1, 2, 3, 4, 5, 6, 7] if k > 0 else [1, 0, 3, 2, 5, 4, 7, 6]] * s, mat, bevel=0.05 * s, m=m) if False else p.tube(np.array([(k * .26, -.45, .22), (k * .37, -.05, .20), (k * .38, .45, .02)]) * s, np.array([.10, .22, .12]) * s, mat, seg=6, m=m)
    return p

def gable(p, m, w=10.0, h=8.0, thick=0.8, crockets=5, detail=2, hole=None, coping=0.55, finial_s=1.0, mat=IVORY, base=0.0, tint=None, bud=.86):
    """Steep gable wall with a heavy raking coping, buds along its edges and a gold tip. Local z = 0 is its foot. hole = outlines to leave open (rose window)."""
    k = h / (w / 2); P = np.array([(-w / 2, base), (w / 2, base), (w / 2, 0.0), (0, h), (-w / 2, 0.0)]) if base < 0 else np.array([(-w / 2, 0), (w / 2, 0), (0, h)]); a = np.array([0, 0, 0.0]); sf = flat((-w / 2, 0, 0), (w / 2, 0, 0)); half = 0.3
    if detail > 0:                                                  # a dense surface, so that shade from the coping stays near the coping
        M = np.eye(4) if m is None else np.asarray(m); surf = lambda u, v, d: np.c_[np.asarray(u, float), -np.asarray(d, float), np.asarray(v, float), np.ones(len(np.atleast_1d(u)))] @ M.T[:, :3]; e = w / 2; g = 2.0
        cut = [np.array([(-e, 0), (0, h), (0, h + g), (-e - g, h + g), (-e - g, 0)]), np.array([(e, 0), (e + g, 0), (e + g, h + g), (0, h + g), (0, h)])]; H = [ccw(q) for q in (hole or [])]
        skin(p, surf, (-e, e), (min(base, 0.0), h - 0.05), H + cut, step=(2.2, 2.2) if FAR else (1.1, 1.1), mat=mat, tint=tint); stones(p, surf, (-e, e), (0, h), 0.12, holes=H + cut, margin=0.3, bevel=0.045, mat=mat, tint=tint)
    else: plate(p, P, hole or [], thick=thick, bevel=0.0, m=m, mat=mat)
    L = math.hypot(w / 2, h); n = np.array([h, w / 2]) / L; steps = max(3, int(L / (1.5 if detail > 1 and not FAR else 2.8))) if not FAR else max(1, int(L / 7)); r = p.r; o = coping
    for s in (-1, 1):
        t = np.linspace(0, 1, steps + 1)
        for i in range(steps):
            A = np.array([s * w / 2 * (1 - t[i]), h * t[i]]); B = np.array([s * w / 2 * (1 - t[i + 1]), h * t[i + 1]]); nn = n * [s, 1]; e = (B - A) / np.linalg.norm(B - A) * 0.006; poly = np.array([A + e - nn * o * 0.45, A + e + nn * o * 0.55, B - e + nn * o * 0.55, B - e - nn * o * 0.45]); plate(p, ccw(poly), y=-0.26 - r.uniform(0, 0.03), thick=thick + 0.40, bevel=0.06, m=m)
        for i in range(crockets): q = (i + 0.7) / (crockets + 0.35); c = np.array([s * w / 2 * (1 - q), h * q]) + n * [s, 1] * o * 0.5; crocket(p, (c[0], c[1], thick * 0.3), bud, m, lean=s * 34)
    p.block((0.9, thick + 0.55, 0.75), at=(0, thick / 2 - 0.08, h - 0.35), m=m, mat=TRIM, bevel=0.08); finial(p, mul(m, (0, thick / 2 - 0.08, h + 0.5)), finial_s) if finial_s else None; return p

def relief(p, m, w=2.7, h=4.3, s=1.0):
    """Heraldic stone on a wall: a pointed niche with a gold-rimmed shield, crown and sun, held by two curling fronds. Local origin = middle of its foot on the wall surface."""
    m = mul(m, s=s); O = arch(w, h, w * 0.92, 6); C = arch_curve(w, h, w * 0.92, 6); wedges(p, C[1:-1], 0.36, -0.20, 0.55, m, size=0.62, key=1.4, keyout=0.12); sp = h - w * 0.92
    for k in (-1, 1): p.lathe([(0.24, 0), (0.24, 0.22), (0.15, 0.34), (0.14, sp - 0.40), (0.25, sp - 0.10), (0.27, sp + 0.02)], at=(k * (w / 2 + 0.14), -0.14, 0), mat=TRIM, seg=10, bevel=0.02, m=m); p.lathe([(0.17, 0), (0.19, 0.06), (0.17, 0.12)], at=(k * (w / 2 + 0.14), -0.14, sp - 0.52), mat=GOLD, seg=10, bevel=0, m=m)
    panel(p, offset(O, 0.05), 0.06, m, tint=(0.50, 0.46, 0.60), step=0.7); reveal(p, offset(O, 0.02), -0.12, 0.08, m); moulding(p, _outer(arch_curve(w, h, w * 0.92, 6, jambs=False), 0.40), HOOD, m=m, y=-0.16)
    p.block((w + 1.0, 0.72, 0.30), at=(0, 0.02, -0.28), m=m, mat=TRIM, bevel=0.07); p.block((w + 0.5, 0.46, 0.26), at=(0, 0.06, -0.52), m=m, mat=TRIM, bevel=0.07); [corbel(p, mul(m, (k * w * 0.36, 0.1, -0.50)), 0.36, 0.42, 0.7) for k in (-1, 1)]
    a = w * 0.36; t = np.linspace(0, 1, 7); z0, z1 = 0.62, 0.62 + a * 2.35; q = np.stack([a * np.cos(t * math.pi / 2) ** 0.75, z1 - a * 0.75 - (z1 - a * 0.75 - z0) * np.sin(t * math.pi / 2)], 1); S = np.vstack([[(-a, z1), (-a * 0.5, z1 - 0.10), (0, z1 + 0.06), (a * 0.5, z1 - 0.10), (a, z1)], q[:-1], [(0, z0)], (q[:-1] * [-1, 1])[::-1]])
    plate(p, S, thick=0.30, y=-0.16, bevel=0.05, m=m, tint=(.20, .42, .47)); plate(p, offset(ccw(S), 0.09), [offset(ccw(S), -0.05)], thick=0.30, y=-0.26, mat=GOLD, bevel=0.035, m=m); emblem(p, mul(m, (0, -0.30, z0 + (z1 - z0) * 0.56)), a * 1.42, thick=0.14)
    for k in (-1, 1):
        x = k * a; P_ = np.array([(k * 0.12, -0.10, z0 - 0.28), (x * 0.8, -0.16, z0 - 0.10), (x * 1.30, -0.18, z0 + 0.42), (x * 1.34, -0.18, z0 + 1.0), (x * 1.16, -0.20, z0 + 1.42), (x * 1.32, -0.22, z0 + 1.66)]); c = kit.smooth_path(P_, 2); p.tube(c, np.interp(np.linspace(0, 1, len(c)), [0, .3, .8, 1], [.07, .13, .10, .14]), TRIM, seg=6, m=m)
        for i, z in enumerate((0.15, 0.62)): crocket(p, (x * (1.12 + 0.18 * i), z0 + z, -0.20), 0.34, m, lean=k * 60)
    return p
