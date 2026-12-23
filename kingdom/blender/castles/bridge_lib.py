"""Helpers shared by the gate bridge and the courtyard scripts (bridge*.py, court*.py).

Space: Blender metres relative to the hero anchor: (X, -Z, Y - 300). The bridge is modelled straight in its own frame
(s = metres from the gate, q = metres to the east of the centre line, h = height above the deck) and laid out by place().

Stones here are cheaper than kit solids: only the sides that can be seen, with a crest ring that carries the edge light.
"""
import json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'blender', 'lib'))
import kit  # noqa: E402  (brings bpy up first)
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.geometry import delaunay_2d_cdt  # noqa: E402

LAY = json.load(open(os.path.join(ROOT, 'src', 'world', 'layout.json')))
Y0 = LAY['anchors']['hero'][1]
HC = LAY['heroCastle']
BR = LAY['bridges'][0]


def world(x, y, z):
    """three.js world position -> Blender position relative to the hero anchor."""
    return np.array([x, -z, y - Y0], float)


# ------------------------------------------------------------------ the bridge line: written once, used by model, colliders and stones
_A, _B = np.array(BR['from'], float), np.array(BR['to'], float)
LEN = math.hypot(_B[0] - _A[0], _B[2] - _A[2])
DIR = np.array([_B[0] - _A[0], -(_B[2] - _A[2])]) / LEN     # along the bridge, away from the gate
EAST = np.array([-DIR[1], DIR[0]])                          # to the left when walking away from the gate


def deck(s):
    """Height of the walking surface above y = 300 at s metres from the gate."""
    f = np.clip(np.asarray(s, float) / LEN, 0, 1)
    return (_A[1] - Y0) + (_B[1] - _A[1]) * f + BR['arch'] * np.sin(np.pi * f)


def place(v):
    """(s, q, h) in the bridge frame -> Blender position."""
    v = np.asarray(v, float)
    s, q, h = v[:, 0], v[:, 1], v[:, 2]
    return np.stack([_A[0] + DIR[0] * s + EAST[0] * q, -_A[2] + DIR[1] * s + EAST[1] * q, h + deck(s)], 1)


GAP = (BR['gap']['at'] * LEN - BR['gap']['size'] / 2, BR['gap']['at'] * LEN + BR['gap']['size'] / 2)


# ------------------------------------------------------------------ 2D
def inset(P, d):
    """Move every edge of a counter-clockwise polygon inwards by d (one number or one per edge)."""
    P = np.asarray(P, float); n = len(P); d = np.broadcast_to(np.asarray(d, float), (n,))
    e = np.roll(P, -1, 0) - P; e = e / (np.linalg.norm(e, axis=1)[:, None] + 1e-12)
    N = np.stack([-e[:, 1], e[:, 0]], 1); c = np.sum(N * P, 1) + d; out = np.empty_like(P)
    for i in range(n):
        a, b = N[i - 1], N[i]; det = a[0] * b[1] - a[1] * b[0]
        out[i] = P[i] + b * d[i] if abs(det) < 0.05 else ((c[i - 1] * b[1] - a[1] * c[i]) / det, (a[0] * c[i] - c[i - 1] * b[0]) / det)
    return out


def rect(x, y, w, h): return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)


def cut_corners(P, r, lo=0.03, hi=0.09, p=1.0):
    """Hand-cut stones have no sharp corners: replace corners by a short edge of random length."""
    P = np.asarray(P, float); n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if r.random() > p or lu < 1e-6 or lv < 1e-6 or np.dot(u, v) / (lu * lv) < -0.8: out.append(b); continue
        out += [b + u / lu * min(r.uniform(lo, hi), lu * 0.35), b + v / lv * min(r.uniform(lo, hi), lv * 0.35)]
    return np.array(out)


def worn(P, r, lo=0.09, hi=0.19):
    """One corner of a stone has gone: chipped off in two short edges, or trodden round."""
    P = np.asarray(P, float); n = len(P); c = [i for i in range(n) if abs(np.dot(P[i - 1] - P[i], P[(i + 1) % n] - P[i])) < 0.6 * np.linalg.norm(P[i - 1] - P[i]) * np.linalg.norm(P[(i + 1) % n] - P[i])]
    if not c: return P
    i = int(r.choice(c)); a, b, d = P[i - 1], P[i], P[(i + 1) % n]; u, v = a - b, d - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); A = b + u / lu * min(r.uniform(lo, hi), lu * 0.42); D = b + v / lv * min(r.uniform(lo, hi), lv * 0.42)
    m = (A + D) / 2 + (b - (A + D) / 2) * r.uniform(0.10, 0.42) + (D - A) * r.uniform(-0.15, 0.15); return np.vstack([P[:i], [A, m, D], P[i + 1:]])


def inside(poly, P):
    """Which points lie in a polygon."""
    P = np.atleast_2d(P); q = np.asarray(poly, float); x, y = P[:, 0], P[:, 1]; res = np.zeros(len(P), bool)
    a = q; b = np.roll(q, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        hit = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0); res ^= hit
    return res


def edge_distance(poly, P):
    P = np.atleast_2d(P); a = np.asarray(poly, float); b = np.roll(a, -1, 0); best = np.full(len(P), 1e9)
    for p0, p1 in zip(a, b):
        d = p1 - p0; t = np.clip(((P - p0) @ d) / (d @ d + 1e-12), 0, 1); best = np.minimum(best, np.linalg.norm(P - p0 - t[:, None] * d, axis=1))
    return best


def densify(poly, step):
    P = np.asarray(poly, float); out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / step))); out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


# ------------------------------------------------------------------ one painted stone per modelled stone
SINGLE = ('stone_ivory', 'stone_trim', 'paving_ivory')
CRACKS = {'paving_ivory': [(2.94, 0.62), (1.02, 0.96), (3.62, 2.0), (1.2, 2.96), (3.0, 2.96), (3.74, 3.04), (3.7, 3.4), (3.88, 3.74), (0.24, 3.76), (0.08, 3.8)]}      # where the painting has a crack (u, v)
_CELLS = {}

def pick_cell(mat, w, h, r, cracked=1 / 6):
    """UV rectangle (x, y, w, h) inside one painted stone, enlarged if it must be. Stones with a painted crack are used for one stone in six, and no
    stone of the painting is used twice within the last few."""
    if mat not in _CELLS:
        C = np.array(kit.PATTERNS[mat]['cells']); s = kit.PATTERNS[mat]['size']; bad = np.zeros(len(C), bool)
        for u, v in CRACKS.get(mat, ()): bad |= ((u - C[:, 0]) % s < C[:, 2]) & ((v - C[:, 1]) % s < C[:, 3])
        _CELLS[mat] = (C, bad, [])
    C, bad, last = _CELLS[mat]; use = bad if r.random() < cracked and bad.any() else ~bad; sx, sy = w / C[:, 2], h / C[:, 3]; cost = 0.7 * np.abs(np.log(sx / sy)) + 0.5 * np.maximum(np.log(np.sqrt(sx * sy)), 0) + r.uniform(0, 0.30, len(C)) + 9 * ~use; cost[last[-3:]] += 0.6
    i = int(np.argmin(cost)); last.append(i); x, y, cw, ch = C[i]; e = 0.012; ww, hh = min(cw - 2 * e, w * 1.1), min(ch - 2 * e, h * 1.1); return (x + e + (cw - 2 * e - ww) * r.uniform(0.2, 0.8), y + e + (ch - 2 * e - hh) * r.uniform(0.2, 0.8), ww, hh)


def turned(P):
    """Angle (radians) of the smallest rectangle round a polygon: which way a stone lies."""
    e = np.roll(P, -1, 0) - P; best = (1e9, 0.0)
    for a in np.arctan2(e[:, 1], e[:, 0])[np.linalg.norm(e, axis=1) > 0.15]:
        c, s = math.cos(a), math.sin(a); q = P @ np.array([[c, -s], [s, c]]); k = np.prod(np.ptp(q, axis=0))
        if k < best[0] - 1e-4: best = (k, (a + math.pi / 4) % (math.pi / 2) - math.pi / 4)
    return best[1]


# ------------------------------------------------------------------ one stone lying in a surface
def stone(p, poly, surf, h=0.05, base=-0.03, mat='paving_ivory', b=0.03, tint=(1, 1, 1), wear=0.0, tilt=(0, 0), rnd=None, uv=None, swap=None, rings=2, dish=0.0, cell=None, soft=0.0, crest=1.0):
    """A stone whose face is the polygon `poly` (u, v; counter-clockwise from outside) on surf(U, V, D), standing out by h, its sides going down to `base`.
    tilt = rise per metre in u and v. uv = (du, dv): keep the painting's own metres; otherwise the stone gets one painted cell of its own.
    rings = 3 adds a proper round-over for stones close to the camera."""
    P = np.asarray(poly, float); n = len(P); r = p.r; lo, hi = P.min(0), P.max(0); size = np.maximum(hi - lo, 1e-3); mid = (lo + hi) / 2
    b = min(b, size.min() * 0.28); up = lambda q, d: d + (q - mid) @ np.asarray(tilt, float)
    R = [(inset(P, b), h, 0.0), (inset(P, b * 0.36), h - b * 0.30, crest)]; shade = [0.93, 0.80] if soft else [1.0, 1.0]
    if soft: s_ = min(soft, size.min() * 0.30); R[0] = (inset(P, s_), h, 0.0); shade[0] = 1.0      # the stone darkens softly over its last few centimetres: the joint is a band, not a line
    if rings == 3: R.append((P, h - b, 0.0)); shade.append(0.70 if soft else 1.0)
    R.append((P, base, 0.0)); shade.append(0.62 if soft else 1.0)
    if uv is None:
        A = turned(P) if swap is None else 0.0; A = np.array([[math.cos(A), -math.sin(A)], [math.sin(A), math.cos(A)]]); lq = (P @ A).min(0); sq = np.maximum((P @ A).max(0) - lq, 1e-3)      # the paint follows the stone, not the map
        turn = (sq[1] > sq[0] * 1.2) if swap is None else swap
        c = (pick_cell if mat in SINGLE else kit.cell_rect)(mat, *(sq[::-1] if turn else sq), r) if cell is None else cell
        fu = r.random() < 0.5 and not kit.PATTERNS.get(mat, {}).get('fit') == 'row'
        def tc(q, out):
            t = (q @ A - lq) / sq; t = t[:, ::-1] if turn else t
            if fu and turn: t = np.c_[1 - t[:, 0], t[:, 1]]
            g = (t - 0.5) * 2 * out / np.array([c[2], c[3]]); t = t + g
            return np.c_[c[0] + t[:, 0] * c[2], c[1] + t[:, 1] * c[3]]
    else:
        def tc(q, out): return q + np.asarray(uv) + np.sign(q - mid) * out
    V, U, G, F, FU = [], [], [], [], []
    for q, d, g in R:
        V.append(np.asarray(surf(q[:, 0], q[:, 1], up(q, np.full(n, float(d)) if d != base else np.full(n, base) - (q - mid) @ np.asarray(tilt, float))))); G.append(np.full(n, g))
        U.append(tc(q, 0.0 if d != base else min(h - base, 0.12) * 0.6))
    if dish > 0:  # worn hollow in the middle of the face
        V.append(np.asarray(surf(mid[None, 0], mid[None, 1], np.array([h - dish])))); G.append(np.zeros(1)); U.append(tc(mid[None], 0.0)); k = len(R) * n
        for i in range(n): j = (i + 1) % n; F.append((i, j, k)); FU += [U[0][i], U[0][j], U[-1][0]]
    else: F.append(tuple(range(n))); FU += list(U[0])
    for a in range(len(R) - 1):
        for i in range(n):
            j = (i + 1) % n; F.append((a * n + i, (a + 1) * n + i, (a + 1) * n + j, a * n + j)); FU += [U[a][i], U[a + 1][i], U[a + 1][j], U[a][j]]
    V = np.vstack(V); w = wear(V) if callable(wear) else wear; vt = None
    if soft: q = np.repeat(np.array(shade), n)[:, None]; q = np.vstack([q, np.ones((len(V) - len(q), 1))]); vt = 1 - (1 - q) * np.array([[1.0, 1.06, 0.88]])
    return p.mesh(V, F, mat, FU, np.concatenate(G), tint, rnd, w, vtint=vt)


def cells(mat, u, v, uv0=(0.0, 0.0)):
    """Painted stones of a wall pattern that lie completely inside a u, v range: (u, v, width, height)."""
    pat = kit.PATTERNS[mat]; s = pat['size']; out = []
    for cx, cy, cw, ch in pat['cells']:
        for iu in range(math.floor((u[0] + uv0[0] - cx) / s) - 1, math.ceil((u[1] + uv0[0] - cx) / s) + 1):
            for iv in range(math.floor((v[0] + uv0[1] - cy) / s) - 1, math.ceil((v[1] + uv0[1] - cy) / s) + 1):
                a, b = cx + iu * s - uv0[0], cy + iv * s - uv0[1]
                if a >= u[0] - 1e-6 and a + cw <= u[1] + 1e-6 and b >= v[0] - 1e-6 and b + ch <= v[1] + 1e-6: out.append((a, b, cw, ch))
    return out


def wall(p, surf, outline, holes=(), mat='stone_ivory', step=0.9, uv0=(0.0, 0.0), wander=0.015, relief=None, depth=(0.03, 0.08), b=0.03, tint=(1, 1, 1), wear=0.0, margin=0.02, vtint=None):
    """Wall panel of any outline with real openings. relief(u, v, w, h) -> chance that this painted stone stands out as a real one."""
    out = densify(outline, step); H = [densify(h, step * 0.7) for h in holes]; lo, hi = out.min(0), out.max(0); r = p.r
    gx, gy = np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)); g = np.stack([gx.ravel(), gy.ravel()], 1); g += r.uniform(-0.22, 0.22, g.shape) * step
    ok = inside(out, g) & (edge_distance(out, g) > step * 0.35)
    for h in H: ok &= ~inside(h, g) & (edge_distance(h, g) > step * 0.35)
    pts, E = [], []
    for ring in [out] + H: k = len(pts); pts += list(ring); E += [(k + i, k + (i + 1) % len(ring)) for i in range(len(ring))]
    pts += list(g[ok]); res = delaunay_2d_cdt([Vector((float(a), float(c))) for a, c in pts], E, [], 0, 1e-6); Q = np.array([(v.x, v.y) for v in res[0]]); T = np.array(res[2]); c = Q[T].mean(1); keep = inside(out, c)
    for h in H: keep &= ~inside(h, c)
    T = T[keep]; a = (Q[T[:, 1]] - Q[T[:, 0]]); d = (Q[T[:, 2]] - Q[T[:, 0]]); s = a[:, 0] * d[:, 1] - a[:, 1] * d[:, 0]; T = T[np.abs(s) > 1e-7]; s = s[np.abs(s) > 1e-7]; T[s < 0] = T[s < 0][:, ::-1]
    n = kit.noise(np.c_[Q * 0.6, np.full(len(Q), 3.3)], int(r.integers(1e6))) * wander; V = np.asarray(surf(Q[:, 0], Q[:, 1], n)); w = wear(V) if callable(wear) else wear
    p.mesh(V, T.tolist(), mat, (Q[T] + np.asarray(uv0)).reshape(-1, 2), None, tint, None, w, vtint=None if vtint is None else vtint(V))
    if relief is None: return p
    for a, c, cw, ch in cells(mat, (lo[0], hi[0]), (lo[1], hi[1]), uv0):
        k = relief(a, c, cw, ch)
        if k <= 0 or r.random() > k: continue
        q = rect(a + 0.012, c + 0.012, cw - 0.024, ch - 0.024); t = densify(q, 0.3)
        if not inside(out, t).all() or edge_distance(out, t).min() < margin or any(inside(h, t).any() or edge_distance(h, t).min() < margin for h in H): continue
        d = r.uniform(*depth); stone(p, cut_corners(q, r, 0.02, 0.06, 0.6), surf, d, -0.03, mat, min(b, d * 0.8), tint, wear, (r.uniform(-0.25, 0.25) * d / cw, r.uniform(-0.3, 0.3) * d / ch), uv=uv0)
    return p


# ------------------------------------------------------------------ long stones: copings, corbels, steps, mouldings
def _inset_open(P, d):
    """Inset of an open profile that is closed by a hidden line between its ends: the ends slide along that line."""
    n = len(P); dd = np.full(n, float(d)); dd[-1] = 0.0; return inset(P, dd)


def bar(p, prof, length, mat='stone_trim', b=0.03, r=0.04, m=None, tint=(1, 1, 1), wear=0.0, ends=(True, True), caps=True, mid=0, bow=0.0, jitter=0.0, rnd=None, uvscale=1.0, seg=2, cell=None, skip=()):
    """A stone with one cross-section `prof` = (y, z) points, counter-clockwise seen from +X (outside on the right hand), open at the hidden side.
    It runs `length` metres along X, centred, and has rounded corners and worn ends."""
    q, crest = kit.round_profile(np.asarray(prof, float), r, seg, skip=skip) if r else (np.asarray(prof, float), np.zeros(len(prof))); n = len(q); L = length / 2
    j = lambda: p.r.uniform(-jitter, jitter, 2) if jitter else np.zeros(2)
    S = [(-L, _inset_open(q, b), np.zeros(n)), (-L + b * 0.35, _inset_open(q, b * 0.35), np.ones(n)), (-L + b, q, crest)] if ends[0] else [(-L, q, crest)]
    quick = seg == 1 and b < 0.045
    if quick and ends[0]: S = [(-L, _inset_open(q, b * 0.7), np.ones(n)), S[-1]]                 # small stones: one worn edge face instead of two
    a, z = (-L + b if ends[0] else -L), (L - b if ends[1] else L)
    for k in range(mid): t = (k + 1) / (mid + 1); S.append((a + (z - a) * t, q + j() + [0, bow * (1 - (2 * t - 1) ** 2)], crest))
    S += [(L - b, q, crest), (L - b * 0.35, _inset_open(q, b * 0.35), np.ones(n)), (L, _inset_open(q, b), np.zeros(n))]if ends[1] and not quick else [(L - b, q, crest), (L, _inset_open(q, b * 0.7), np.ones(n))] if ends[1] else [(L, q, crest)]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; c = (pick_cell if mat in SINGLE and length < 2.4 else kit.cell_rect)(mat, length, d[-1], p.r) if cell is None else cell; su, sv = c[2] / length, c[3] / d[-1]
    V, G, F, U = [], [], [], []; k = len(S)
    for x, Q, g in S: V.append(np.c_[np.full(n, x), Q]); G.append(g)
    if caps:
        if ends[0]: F.append(tuple(range(n))[::-1]); U += [(c[0] + (Q0[0] - q[:, 0].min()) * 0.9, c[1] + (Q0[1] - q[:, 1].min()) * 0.9) for Q0 in S[0][1][::-1]]
        if ends[1]: F.append(tuple((k - 1) * n + i for i in range(n))); U += [(c[0] + (Q0[0] - q[:, 0].min()) * 0.9, c[1] + (Q0[1] - q[:, 1].min()) * 0.9) for Q0 in S[-1][1]]
    for i in range(k - 1):
        u0, u1 = c[0] + (S[i][0] + L) * su, c[0] + (S[i + 1][0] + L) * su
        for t in range(n - 1): F.append((i * n + t, i * n + t + 1, (i + 1) * n + t + 1, (i + 1) * n + t)); U += [(u0, c[1] + d[t] * sv), (u0, c[1] + d[t + 1] * sv), (u1, c[1] + d[t + 1] * sv), (u1, c[1] + d[t] * sv)]
    V = np.vstack(V); w = wear(V if m is None else V @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]) if callable(wear) else wear
    return p.mesh(V, F, mat, U, np.concatenate(G), tint, rnd, w, m)


# ------------------------------------------------------------------ broken stones: cut faces stay clean, broken faces are rough and show the core
def box_faces(size):
    x, y, z = np.asarray(size, float) / 2; c = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
    return [(c[list(f)], 0) for f in kit.Part.BOX]


def clip(F, n, d, label=1):
    """Cut a convex solid (list of (polygon, label)) with a plane: keeps n.x <= d and closes the cut with a face called `label`."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); out, cap = [], []
    for P, l in F:
        s = P @ n - d
        if (s <= 1e-7).all(): out.append((P, l)); continue
        if (s >= -1e-7).all(): continue
        new = []
        for i in range(len(P)):
            a, b, sa, sb = P[i], P[(i + 1) % len(P)], s[i], s[(i + 1) % len(P)]
            if sa <= 0: new.append(a)
            if sa * sb < 0: x = a + (b - a) * sa / (sa - sb); new.append(x); cap.append(x)
        if len(new) > 2: out.append((np.array(new), l))
    if len(cap) > 2:
        C = np.array(cap); m = C.mean(0); u = np.cross(n, [0.31, 0.77, 0.55]); u /= np.linalg.norm(u); v = np.cross(n, u); o = np.argsort(np.arctan2((C - m) @ v, (C - m) @ u)); C = C[o]
        k = np.linalg.norm(C - np.roll(C, 1, 0), axis=1) > 1e-5; C = C[k]
        if len(C) > 2: out.append((C, label))
    return out


def solid(p, F, mats=('stone_ivory', 'rock_cliff'), bevel=0.04, m=None, tints=((1, 1, 1), (1, 1, 1)), rnd=None, wear=0.0, weld=0.03, seg=2, sharp=16.0, grain=None, single=True):
    """Bevelled solid from convex faces with labels; label 0 -> mats[0] (cut), 1 -> mats[1] (broken)."""
    V, I = [], []
    for P, l in F:
        idx = []
        for x in P:
            for k, y in enumerate(V):
                if np.abs(x - y).max() < weld: break
            else: V.append(x); k = len(V) - 1
            if k not in idx: idx.append(k)
        if len(idx) > 2: I.append((idx, l))
    bm = bmesh.new(); vs = [bm.verts.new(x) for x in V]
    for idx, l in I:
        try: f = bm.faces.new([vs[i] for i in idx]); f.material_index = l
        except ValueError: pass
    bm.normal_update(); E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]; new = set()
    if bevel > 0 and E: new = set(bmesh.ops.bevel(bm, geom=E, offset=bevel, offset_type='OFFSET', segments=seg, profile=0.62, affect='EDGES', clamp_overlap=True, material=-1)['faces'])
    bm.normal_update(); bm.verts.index_update(); co = np.array([v.co for v in bm.verts]); crest = np.array([1.0 if v.link_faces and all(f in new for f in v.link_faces) else 0.0 for v in bm.verts])
    lo, hi = co.min(0), co.max(0); size = np.maximum(hi - lo, 1e-3); rects = {}; rnd = p.r.random() if rnd is None else rnd
    for l in (0, 1):
        fs, U = [], []; mat = mats[l]; courses = grain is None and kit.PATTERNS.get(mat, {}).get('fit') == 'block'; g = int(np.argmax(size)) if grain is None else 'xyz'.index(grain)
        for f in bm.faces:
            if f.material_index != l: continue
            idx = [v.index for v in f.verts]; fs.append(idx); ax = int(np.argmax(np.abs(np.array(f.normal)))); s = f.normal[ax] >= 0
            ua = (g if ax != g else (g + 1) % 3) if not courses else 1 - ax if ax < 2 else int(size[1] > size[0]); va = 3 - ax - ua
            if (ax, s) not in rects: rects[(ax, s)] = kit.cell_rect(mat, size[ua], size[va], p.r, single=single)
            x, y, w, h = rects[(ax, s)]; U += [(x + (co[i][ua] - lo[ua]) / size[ua] * w, y + (co[i][va] - lo[va]) / size[va] * h) for i in idx]
        if not fs: continue
        used = sorted({i for f in fs for i in f}); at = {k: i for i, k in enumerate(used)}; Q = co[used]; w = wear(Q if m is None else Q @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]) if callable(wear) else wear
        p.mesh(Q, [tuple(at[i] for i in f) for f in fs], mat, U, crest[used], tints[l], rnd, w, m)
    bm.free(); return p


def chunk(p, size, at=(0, 0, 0), r=(0, 0, 0), chips=3, broken=(), rough=0.3, bevel=0.04, mats=('stone_ivory', 'rock_cliff'), chip=(0.10, 0.28), shape=None, m=None, rng=None, **k):
    """A block that has seen better days. chips = number of corners or edges knocked off; broken = directions (x, y, z) in which it was torn off:
    there it ends in a few rough facets instead of a cut face."""
    g = p.r if rng is None else rng; F = shape or box_faces(size); s = np.asarray(size, float) / 2
    for n in broken:
        n = np.asarray(n, float); n /= np.linalg.norm(n); reach = np.abs(n) @ s
        for i in range(4):
            t = n + g.normal(size=3) * rough * (0.45 if i == 0 else 1.0); t /= np.linalg.norm(t); F = clip(F, t, (np.abs(t) @ s) * 0 + reach * g.uniform(0.60, 0.92) + (0.06 if i else 0.0) * reach, 1)
    for i in range(chips):
        n = g.choice([-1.0, 1.0], 3) * g.uniform(0.25, 1.0, 3)
        if g.random() < 0.5: n[g.integers(3)] = 0.0     # an edge instead of a corner
        n /= np.linalg.norm(n); F = clip(F, n, np.abs(n) @ s - g.uniform(*chip) * s.min(), 1 if g.random() < 0.75 else 0)
    q = kit.mat4(at, r); return solid(p, F, mats, bevel, q if m is None else np.asarray(m) @ q, **k)


def arch_curve(half, rise, sharp=0.8, n=12):
    """Half-elliptic arch with a gentle point: fat shoulders, vertical at the spring line. (2n+1, 2) points from left to right."""
    c = sharp * half; a = half + c; b = rise / math.sqrt(1 - (c / a) ** 2); t1 = math.asin(rise / b); t = np.linspace(0, t1, n + 1)
    L = np.stack([c - a * np.cos(t), b * np.sin(t)], 1); L[-1, 0] = 0; return np.vstack([L, (L[:-1] * [-1, 1])[::-1]])


def offset_curve(C, d):
    """Parallel curve, outwards (to the left of travel) by d."""
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return C + np.stack([-T[:, 1], T[:, 0]], 1) * d


def frame(o, x, y, z):
    """4x4 matrix from an origin and three axes."""
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o; return m


def spin(deg, at=(0, 0, 0)):
    return kit.mat4(at, (0, 0, deg))


# ------------------------------------------------------------------ upright stones with any plan: parapet blocks, copings, posts, pedestals
def round_poly(P, r=0.04, seg=2, jitter=None):
    """Rounded plan polygon and its crest mask (1 on the middle of every rounded corner)."""
    P = np.asarray(P, float)
    if jitter is not None: P = P + jitter[0].uniform(-1, 1, P.shape) * jitter[1]
    return kit.round_profile(P, r, seg, closed=True)


def prism(p, poly, z0, z1, mat='stone_ivory', r=0.04, b=0.035, top=True, bottom=False, tint=(1, 1, 1), wear=0.0, rnd=None, topmat=None, taper=1.0, m=None, seg=2, slope=(0, 0), jitter=0.0, drop=(), cell=None):
    """Upright stone over a plan polygon (counter-clockwise from above), z0..z1, worn top edge and corners. taper = plan scale at the top.
    slope = rise per metre of the top. drop = indices of plan edges (before rounding) that are hidden and need no face. One painted cell per side."""
    P = np.asarray(poly, float); g = p.r; P = P + (g.uniform(-1, 1, P.shape) * jitter if jitter else 0); n0 = len(P); Q, cr = kit.round_profile(P, r, seg, closed=True) if r else (P, np.zeros(n0)); n = len(Q)
    if n == n0: owner = np.arange(n0)
    else:  # which original side does each edge of the rounded outline belong to
        d = np.stack([edge_distance_line(P[i], P[(i + 1) % n0], (Q + np.roll(Q, -1, 0)) / 2) for i in range(n0)]); owner = np.argmin(d, 0)
    c = P.mean(0); T = lambda q: c + (q - c) * taper; zt = lambda q: z1 + (q - c) @ np.asarray(slope, float); b = min(b, (z1 - z0) * 0.4); V, G, rings = [], [], []
    lo = lambda q: np.full(len(q), z0)
    if bottom: rings += [(inset(Q, b), lambda q: lo(q), np.zeros(n)), (inset(Q, b * 0.36), lambda q: lo(q) + b * 0.3, np.ones(n)), (Q, lambda q: lo(q) + b, cr)]
    else: rings += [(Q, lo, cr)]
    nb = len(rings)
    rings += [(Q, lambda q: zt(q) - b, cr), (inset(Q, b * 0.36), lambda q: zt(q) - b * 0.3, np.ones(n)), (inset(Q, b), zt, np.zeros(n))] if top else [(Q, zt, cr)]
    for i, (q, z, e) in enumerate(rings): V.append(np.c_[T(q) if i >= nb else q, z(q)]); G.append(e)
    e = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1); F, U = [], []; H = z1 - z0; vs = np.r_[0, np.cumsum([max(1e-4, np.mean(np.linalg.norm(V[i + 1] - V[i], axis=1))) for i in range(len(V) - 1)])]
    for side in range(n0):
        idx = [i for i in range(n) if owner[i] == side]
        if not idx or side in drop: continue
        if 0 in idx and n - 1 in idx: k = next(i for i in range(len(idx)) if idx[i] != i); idx = idx[k:] + idx[:k]      # run that passes the start
        L = e[idx].sum(); q = kit.cell_rect(mat, L, max(vs[-1], 0.05), g) if cell is None else cell; x = 0.0
        for i in idx:
            j = (i + 1) % n; u0, u1 = q[0] + x / L * q[2], q[0] + (x + e[i]) / L * q[2]; x += e[i]
            for a in range(len(V) - 1): F.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i)); v0, v1 = q[1] + vs[a] / vs[-1] * q[3], q[1] + vs[a + 1] / vs[-1] * q[3]; U += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    A = np.vstack(V); w = wear if not callable(wear) else wear(A); p.mesh(A, F, mat, U, np.concatenate(G), tint, rnd, w, m)
    def cap(ring, flip, mt):
        q = ring[:, :2]; l, s = q.min(0), np.maximum(np.ptp(q, axis=0), 1e-3); turn = s[1] > s[0]; k = kit.cell_rect(mt, *(s[::-1] if turn else s), g); t = (q - l) / s; t = t[:, ::-1] if turn else t; u = np.c_[k[0] + t[:, 0] * k[2], k[1] + t[:, 1] * k[3]]; f = tuple(range(n))
        p.mesh(ring, [f[::-1] if flip else f], mt, u[::-1] if flip else u, None, tint, rnd, w if np.ndim(w) == 0 else 0.0, m)
    if top: cap(V[-1], False, topmat or mat)
    if bottom: cap(V[0], True, mat)
    return p


def edge_distance_line(a, b, P):
    d = b - a; t = np.clip(((P - a) @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def loft(p, rings, mat='stone_trim', G=None, closed=True, caps=(False, False), tint=(1, 1, 1), wear=0.0, rnd=None, m=None, flip=False, uv=None, uper=None):
    """Skin between rings of equal length, listed so that outside is on the right when going round counter-clockwise and upwards.
    G = edge light per ring (number) or per vertex. u = metres round the largest ring (made a multiple of 4 m when closed), v = metres up."""
    R = [np.asarray(x, float) for x in rings]; n = len(R[0]); k = len(R); V = np.vstack(R); s = kit.PATTERNS.get(mat, {'size': 1})['size']
    per = max((np.linalg.norm(np.roll(x, -1, 0) - x, axis=1) if closed else np.r_[np.linalg.norm(np.diff(x, axis=0), axis=1), 0] for x in R), key=lambda a: a.sum()); U0 = np.r_[0, np.cumsum(per)]
    if closed: U0 *= max(1, round(U0[-1] / (s / 2))) * (s / 2) / U0[-1]
    dv = np.r_[0, np.cumsum([np.mean(np.linalg.norm(R[i + 1] - R[i], axis=1)) for i in range(k - 1)])]; o = p.r.uniform(0, s, 2) if uv is None else uv; F, U = [], []
    if uv is None and kit.PATTERNS.get(mat, {}).get('fit') == 'row': C = kit.PATTERNS[mat]['cells']; c = C[p.r.integers(len(C))]; o[1] = c[1]; dv = dv * min(1.25, c[3] / max(dv[-1], 1e-3)) if dv[-1] < c[3] * 1.3 else dv
    for i in range(k - 1):
        for j in range(n if closed else n - 1):
            a, b = i * n + j, i * n + (j + 1) % n; f = (a, b, b + n, a + n); t = [(o[0] + U0[j], o[1] + dv[i]), (o[0] + U0[j + 1], o[1] + dv[i]), (o[0] + U0[j + 1], o[1] + dv[i + 1]), (o[0] + U0[j], o[1] + dv[i + 1])]
            F.append(f[::-1] if flip else f); U += t[::-1] if flip else t
    for on, i, rev in ((caps[0], 0, True), (caps[1], k - 1, False)):
        if on: f = tuple(range(i * n, i * n + n)); f = f[::-1] if rev != flip else f; F.append(f); a = int(np.argmax(np.abs(np.cross(R[i][1] - R[i][0], R[i][n // 2] - R[i][0])))); U += [tuple(np.delete(V[x], a) + o) for x in f]
    if G is None: E = np.zeros(len(V))
    else: E = np.concatenate([np.broadcast_to(np.asarray(g, float), (n,)) for g in G])
    return p.mesh(V, F, mat, U, E, tint, rnd, wear(V) if callable(wear) else wear, m)


# ------------------------------------------------------------------ passes over a finished part
def finish_paint(p, wear=None, tint=None):
    """wear(P, N, W) -> new overgrowth per vertex; tint(P, N) -> colour factor per vertex. N = vertex normals."""
    V = np.vstack(p.V); n = np.array([len(f) for f in p.F]); L = np.concatenate([np.asarray(f) for f in p.F]); st = np.r_[0, np.cumsum(n)[:-1]]
    nx = np.where(np.arange(len(L)) + 1 < np.repeat(st + n, n), np.arange(len(L)) + 1, np.repeat(st, n)); FN = np.add.reduceat(np.cross(V[L], V[L[nx]]), st, axis=0)
    N = np.zeros_like(V); np.add.at(N, L, np.repeat(FN, n, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; cut = np.cumsum([len(v) for v in p.V])[:-1]
    if wear is not None: p.W = np.split(np.clip(wear(V, N, np.concatenate(p.W)), 0, 1), cut)
    if tint is not None: p.T = np.split(np.clip(np.vstack(p.T) * tint(V, N), 0, 1), cut)
    return p


def ramp(x, a, b): return np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)


def sub(name, seed): return kit.Part(name, seed=seed)


# ------------------------------------------------------------------ faces nobody can ever see
def _glb_tris(path):
    """Triangles of a raw model of this anchor, in Blender axes (used as an occluder only)."""
    import trimesh
    if not os.path.exists(path): return np.zeros((0, 3, 3))
    s = trimesh.load(path, process=False, force='scene'); out = []
    for node in s.graph.nodes_geometry:
        M, g = s.graph[node]; q = s.geometry[g]
        if node.startswith('COL_') or not hasattr(q, 'faces') or getattr(getattr(q.visual, 'material', None), 'name', '') == 'water': continue
        v = trimesh.transform_points(q.vertices, M); out.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][q.faces])
    return np.concatenate(out)


def _hidden(V, F, tris, reach, rays):
    """Share of rays that get further than `reach` metres, at the most open spot of every face: 0 = buried or pressed against a neighbour."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    sc = EmbreeScene(); TriangleMesh(sc, np.asarray(tris, np.float32)); k = np.arange(rays) + 0.5; ph = k * 2.399963; ct = 1 - k / rays * 0.97; s = np.sqrt(1 - ct * ct); D0 = np.stack([s * np.cos(ph), s * np.sin(ph), ct], 1); seen = np.zeros(len(F))
    n = np.array([len(f) for f in F]); st = np.r_[0, np.cumsum(n)[:-1]]; L = np.concatenate([np.asarray(f) for f in F]); nx = np.where(np.arange(len(L)) + 1 < np.repeat(st + n, n), np.arange(len(L)) + 1, np.repeat(st, n)); N = np.add.reduceat(np.cross(V[L], V[L[nx]]), st, axis=0); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; C = np.add.reduceat(V[L], st, axis=0) / n[:, None]
    T = np.cross(N, np.where(np.abs(N[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; B = np.cross(N, T)
    P = np.vstack([C, C[np.repeat(np.arange(len(F)), n)] * 0.12 + V[L] * 0.88]); own = np.r_[np.arange(len(F)), np.repeat(np.arange(len(F)), n)]      # the middle and a point near every corner
    for a in range(0, len(P), 40000):
        o = own[a:a + 40000]; d = D0[:, 0][None, :, None] * T[o][:, None] + D0[:, 1][None, :, None] * B[o][:, None] + D0[:, 2][None, :, None] * N[o][:, None]; q = np.repeat(P[a:a + 40000] + N[o] * 0.003, rays, 0)
        h = sc.run(q.astype(np.float32), d.reshape(-1, 3).astype(np.float32), query='DISTANCE').reshape(len(o), rays); np.maximum.at(seen, o, ((h > reach) | (h < 0)).mean(1))
    return seen


def cull(parts, neighbours=(), reach=0.30, rays=24, extra=None, share=0.05):
    """Takes the hidden faces out of finished parts. Returns a Blender object with exactly those faces: hand it to kit.finish(occluders=...), so that
    joints stay as dark as before. extra(V, N) -> True where a face can go anyway (backs and undersides out of every visitor's sight)."""
    fan = lambda V, F: V[np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])]
    tris = [fan(np.vstack(p.V), p.F) for p in parts] + [_glb_tris(os.path.join(ROOT, '.build', 'castles', n + '.glb')) for n in neighbours]; world_ = np.concatenate(tris); gone = []; a = b = 0
    for p in parts:
        V = np.vstack(p.V); h = _hidden(V, p.F, world_, reach, rays) <= share * np.array([0.0 if m == 'paving_ivory' else 1.0 for m in p.fm]); n0 = p.tris
        if extra is not None: c = np.array([V[list(f)].mean(0) for f in p.F]); m = np.array([np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in p.F]); h |= extra(c, m / (np.linalg.norm(m, axis=1)[:, None] + 1e-12))
        gone.append(fan(V, [f for f, x in zip(p.F, h) if x])) if h.any() else None; k = np.nonzero(~h)[0]
        for name in ('F', 'UV', 'fm', 'fr', 'ft', 'fs'): q = getattr(p, name); setattr(p, name, [q[i] for i in k])
        used = np.zeros(len(V), bool); used[[i for f in p.F for i in f]] = True; new = np.cumsum(used) - 1; p.F = [tuple(int(new[i]) for i in f) for f in p.F]; cut = np.cumsum([len(v) for v in p.V])[:-1]
        for name in ('V', 'E', 'W', 'T'): q = getattr(p, name); setattr(p, name, [x[u] for x, u in zip(q, np.split(used, cut))])
        p.nv = int(used.sum()); a += n0; b += p.tris; print(f'  cull {p.name}: {n0:,} -> {p.tris:,}')
    print(f'[cull] {a:,} -> {b:,} triangles'); import bpy
    t = np.concatenate(gone) if gone else np.zeros((1, 3, 3)); me = bpy.data.meshes.new('_gone'); me.from_pydata(t.reshape(-1, 3).tolist(), [], np.arange(len(t) * 3).reshape(-1, 3).tolist()); return bpy.data.objects.new('_gone', me)
