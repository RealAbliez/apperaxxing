"""Parts for the Lees: crooked beams, wall skins, openings, roofs, stairs, pipes. Everything is added to a kit.Part `p`.

Local space of every part: metres, z up, the FRONT faces -y, x runs to the right when you look at the front.
A wall or roof slope is a Patch: four corners, addressed in metres (u right, v up, d out of the wall), so skins follow crooked walls.
Tints multiply the painted texture (linear). Use wood(), metal(), plaster(), cloth(), light() to get them from palette colours.
Triangles: beam 24 per span, board 18, shingle 10, box 10 per visible face. Small things live in props.py.
"""
import json, math, os, sys
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import bpy, cv2  # bpy first: it brings mathutils
import numpy as np
from mathutils import geometry
import kit
from kit import mat4, rot, rng, noise, smooth_path

LAY = json.load(open(os.path.join(kit.ROOT, 'src', 'world', 'layout.json')))
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ colour
def lin(h):
    """sRGB hex -> linear rgb."""
    c = np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]) / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

BASE = {'wood_plank': '#64493A', 'wood_beam': '#4E382F', 'cloth_patch': '#D6CAB2', 'plaster_grime': '#85786A', 'stone_trim': '#E8D8B6', 'metal_rust': '#8C4A2A', 'metal_dark': '#3B454C', 'shingle_scrap': '#54443F', 'copper_green': '#4F8F7C', 'moss': '#6F8438', 'mud': '#3B3A3C', 'rope': '#8A7250'}

def tone(hexcol, base, keep=0.0):
    """Tint that turns the average colour of a texture into `hexcol`. keep = share of the texture's own colour that stays."""
    t = np.clip(lin(hexcol) / lin(BASE[base]), 0.02, 1.0); return tuple(t * (1 - keep) + keep)

def cloth(h): return tone(h, 'cloth_patch')
def fine(h): """Smooth, bright base for wax, glaze, fruit (stone_trim)."""; return tone(h, 'stone_trim')
def light(h, k=1.0): """Tint for glow."""; return tuple(lin(h) * k)
def pane(h, k=1.0): """Tint for glass_window; the shader squares it."""; return tuple(np.sqrt(lin(h)) * k)

AMBER, AMBER_DEEP, GREEN, GREEN_DEEP, MAGENTA, VIOLET = '#FFD08A', '#FF8E32', '#C6FF8A', '#35D06A', '#FF9AD0', '#C9A6FF'
COOL = (0.60, 0.68, 0.76)      # shaded, damp timber: keeps walls dark and cool, warmth comes from the lamps
OLD = (0.74, 0.76, 0.80)
DARK = (0.34, 0.38, 0.44)
CALM = (1.25, 1.42, 0.55, 0.50)  # a place on cloth_patch without painted patches (u, v, w, h)

def shade(t, r, amount=0.12): return tuple(np.clip(np.asarray(t) * (1 + r.uniform(-amount, amount)) * (1 + r.uniform(-0.05, 0.05, 3)), 0, 1))


# ------------------------------------------------------------------ patches
class Patch:
    """Wall, roof slope or floor. Corners as seen from outside: bottom left, bottom right, top right, top left."""
    def __init__(s, bl, br, tr, tl, bulge=0.0, warp=None):
        s.q = np.array([bl, br, tr, tl], float); s.bulge, s.warp = bulge, warp
        a, b, c, d = s.q; s.W = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2; s.H = (np.linalg.norm(d - a) + np.linalg.norm(c - b)) / 2; s.n = unit(np.cross(b - a + c - d, d - a + c - b))

    def __call__(s, u, v, d=0.0):
        a, b = np.asarray(u, float)[..., None] / s.W, np.asarray(v, float)[..., None] / s.H; q = s.q
        P = (1 - b) * ((1 - a) * q[0] + a * q[1]) + b * ((1 - a) * q[3] + a * q[2])
        o = np.asarray(d, float)[..., None] + (s.bulge * np.sin(np.pi * np.clip(a, 0, 1)) * np.sin(np.pi * np.clip(b, 0, 1)) if s.bulge else 0.0)
        P = P + s.n * o; return P if s.warp is None else s.warp(P.reshape(-1, 3)).reshape(P.shape)

    def frame(s, u, v, d=0.0, turn=0.0):
        """4x4 matrix at a point of the wall: x right, z up the wall, -y out of it. turn = degrees in the plane of the wall."""
        e = 0.05; o = s(u, v, d); x = unit(s(u + e, v, d) - s(u - e, v, d)); z = s(u, v + e, d) - s(u, v - e, d); z = unit(z - x * (z @ x)); y = np.cross(z, x); m = np.eye(4); m[:3, :3] = np.stack([x, y, z], 1); m[:3, 3] = o
        return m @ mat4(r=(0, turn, 0)) if turn else m


def quad(p, V, uv, mat, **k): p.mesh(V, [(0, 1, 2, 3)], mat, uv, **k); return p

def _rect(p, mat, w, h, along='u'):
    """Texture rectangle for a w x h face as a function (a, b in 0..1) -> uv. along = which side the grain follows."""
    if along == 'u': x, y, W, H = kit.cell_rect(mat, w, h, p.r); return lambda a, b: np.stack([x + a * W, y + b * H], -1)
    x, y, W, H = kit.cell_rect(mat, h, w, p.r); return lambda a, b: np.stack([x + b * W, y + a * H], -1)


# ------------------------------------------------------------------ box and beam
_BOX = {'b': ((0, 3, 2, 1), (1, 0)), 't': ((4, 5, 6, 7), (0, 1)), 'f': ((0, 1, 5, 4), (0, 2)), 'r': ((1, 2, 6, 5), (1, 2)), 'k': ((2, 3, 7, 6), (0, 2)), 'l': ((3, 0, 4, 7), (1, 2))}
_NEXT = [(1, 3, 4), (0, 2, 5), (1, 3, 6), (0, 2, 7), (5, 7, 0), (4, 6, 1), (5, 7, 2), (4, 6, 3)]
_SQ = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); _IN = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)

def hexa(p, c8, mat='wood_beam', c=0.015, grain=None, skip='', m=None, **k):
    """Bevelled solid from 8 corners (bottom ring counter-clockwise from above, then the top ring). skip = hidden faces: b t f r k l."""
    C = np.asarray(c8, float); K = C.copy(); size = np.ptp(C, axis=0); g = int(np.argmax(size)) if grain is None else 'xyz'.index(grain); stones = kit.PATTERNS.get(mat, {}).get('fit') == 'block'
    for i, nb in enumerate(_NEXT):
        for j in nb: d = C[j] - C[i]; l = np.linalg.norm(d) + 1e-9; K[i] += d / l * min(0.3 * c, 0.2 * l)
    V, F, U, E = [K], [], [], [np.ones(8)]; n = 8
    for name, (q, ax) in _BOX.items():
        if name in skip: continue
        P = C[list(q)]; a = np.roll(P, -1, 0) - P; b = np.roll(P, 1, 0) - P; la, lb = np.linalg.norm(a, axis=1) + 1e-9, np.linalg.norm(b, axis=1) + 1e-9; sin = np.clip(np.linalg.norm(np.cross(a, b), axis=1) / (la * lb), 0.45, 1); e = np.minimum(c, 0.3 * np.minimum(la, lb)) / sin
        V.append(P + (a / la[:, None] + b / lb[:, None]) * e[:, None]); E.append(np.zeros(4)); w, h = (la[0] + la[2]) / 2, (la[1] + la[3]) / 2
        uv = _rect(p, mat, w, h, 'u' if stones or ax[1] != g else 'v'); s_in = _SQ + _IN * np.minimum(np.array([c / w, c / h]), 0.3); uo, ui = uv(_SQ[:, 0], _SQ[:, 1]), uv(s_in[:, 0], s_in[:, 1])
        F.append(tuple(range(n, n + 4))); U += list(ui)
        for i in range(4): j = (i + 1) % 4; F.append((q[i], q[j], n + j, n + i)); U += [uo[i], uo[j], ui[j], ui[i]]
        n += 4
    p.mesh(np.vstack(V), F, mat, U, np.concatenate(E), m=m, **k); return p

def box(p, size, at=(0, 0, 0), r=(0, 0, 0), mat='wood_beam', c=0.015, jitter=0.008, taper=(1.0, 1.0), centre=False, m=None, **k):
    """Like kit.block, but 10 triangles per face. at = centre of the base (or of the box)."""
    x, y, z = np.asarray(size, float) / 2; z0, z1 = (-z, z) if centre else (0, 2 * z); tx, ty = taper
    C = np.array([(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0), (-x * tx, -y * ty, z1), (x * tx, -y * ty, z1), (x * tx, y * ty, z1), (-x * tx, y * ty, z1)]); C += p.r.uniform(-1, 1, C.shape) * np.minimum(jitter, np.array([x, y, z]) * 0.3)
    q = mat4(at, r); return hexa(p, C, mat, min(c, 0.5 * min(x, y, z)), m=q if m is None else np.asarray(m) @ q, **k)

def beam(p, path, w, h=None, mat='wood_beam', up=(0, 0, 1), sag=0.0, side=0.0, c=0.02, rough=0.010, taper=1.0, twist=0.0, ends=(2, 2), step=2.3, m=None, **k):
    """Hewn timber along a path. w = width, h = height along `up`. sag bends it down, side bends it sideways, twist in degrees over its length.
    ends: 0 open (hidden), 1 bevelled, 2 plain cut."""
    P = np.asarray(path, float); h = w if h is None else h
    if len(P) == 2:
        L = np.linalg.norm(P[1] - P[0]); n = max(1, int(round(L / step))); t = np.linspace(0, 1, n + 1)[:, None]; M = kit.look_along(P[1] - P[0], up); b = 4 * t * (1 - t); P = P[0] + (P[1] - P[0]) * t - M[:, 2] * sag * b - M[:, 1] * side * b
    n = len(P); T = np.gradient(P, axis=0); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; c = min(c, 0.3 * w, 0.3 * h)
    S = np.array([(1, -1), (1, 1), (-1, 1), (-1, -1)], float) * (w / 2, h / 2)          # corners, counter-clockwise when you look along the beam
    pre = np.array([(-1, 0), (0, -1), (1, 0), (0, 1)], float); post = np.array([(0, 1), (-1, 0), (0, -1), (1, 0)], float)
    def ring(i, at, inset=0.0, crest=None):
        f = at / L if L else 0; s = 1 + (taper - 1) * f; q = S * s + jit[i]; q = q + (pre + post) * inset; prof = np.stack([q + pre * c, q + (pre + post) * 0.3 * c, q + post * c], 1).reshape(-1, 2)
        M = kit.look_along(T[i], up); a = math.radians(twist) * (f - 0.5); R, Up = -M[:, 1], M[:, 2]; R, Up = R * math.cos(a) + Up * math.sin(a), Up * math.cos(a) - R * math.sin(a)
        o = P[0] + (P[-1] - P[0]) * f if n == 2 else np.array([np.interp(at, d, P[:, x]) for x in range(3)])
        V.append(o + np.outer(prof[:, 0], R) + np.outer(prof[:, 1], Up)); E.append(np.tile([0, 1.0, 0], 4) if crest is None else np.full(12, crest)); D.append(at)
    jit = p.r.uniform(-1, 1, (n, 4, 2)) * min(rough, 0.12 * w, 0.12 * h); V, E, D = [], [], []
    if ends[0] == 1: ring(0, 0.0, c, 0.0); ring(0, 0.3 * c, 0.3 * c, 1.0); ring(0, c)
    else: ring(0, 0.0)
    for i in range(1, n - 1): ring(i, d[i])
    if ends[1] == 1: ring(n - 1, L - c); ring(n - 1, L - 0.3 * c, 0.3 * c, 1.0); ring(n - 1, L, c, 0.0)
    else: ring(n - 1, L)
    m_ = len(V); wd = [w, h, w, h]; F, U = [], []; side_uv = [_rect(p, mat, L, x) for x in (h, w, h, w)]
    for s in range(4):  # one side of the beam: from the crest of corner s to the crest of corner s + 1
        j = [s * 3 + 1, s * 3 + 2, (s * 3 + 3) % 12, (s * 3 + 4) % 12]; x = (h, w, h, w)[s]; b = np.array([0, min(0.3, c / x), 1 - min(0.3, c / x), 1.0])
        for i in range(m_ - 1):
            for e in range(3):
                F.append((i * 12 + j[e], (i + 1) * 12 + j[e], (i + 1) * 12 + j[e + 1], i * 12 + j[e + 1])); U += list(side_uv[s](np.array([D[i], D[i + 1], D[i + 1], D[i]]) / L, np.array([b[e], b[e], b[e + 1], b[e + 1]])))
    for e, o in ((ends[0], 0), (ends[1], (m_ - 1) * 12)):
        if not e: continue
        idx = list(range(o, o + 12)); idx = idx if o == 0 else idx[::-1]; uv = _rect(p, mat, w, h); a = np.repeat(S, 3, 0) / (w, h) + 0.5; F.append(tuple(idx)); U += [uv(a[i - o, 0], a[i - o, 1]) for i in idx]
    p.mesh(np.vstack(V), F, mat, U, np.concatenate(E), m=m, **k); return p

def on(p, P, a, b, w, t, d=0.0, sink=0.02, **k):
    """Beam lying on a wall from (u, v) to (u, v): w wide, standing t proud of it."""
    A, B = P(a[0], a[1], d + t / 2 - sink), P(b[0], b[1], d + t / 2 - sink); return beam(p, [A, B], w, t, up=P.n, **k)


# ------------------------------------------------------------------ boards on a patch
def boards(p, P, Q, D=0.0, t=0.045, mat='wood_plank', c=0.012, along='v', back=0.03, tint=(1, 1, 1), wear=0.0, rnd=None, m=None, vtint=None, rects=None):
    """Many thin bevelled pieces at once. Q (N, 4, 2): corners in (u, v): bottom left, bottom right, top right, top left. D: distance from the wall, per piece or per corner."""
    Q = np.asarray(Q, float).reshape(-1, 4, 2); N = len(Q)
    if not N: return p
    D = np.broadcast_to(np.asarray(D, float).reshape((-1, 1) if np.ndim(D) == 1 else np.shape(D)), (N, 4)); a = np.roll(Q, -1, 1) - Q; b = np.roll(Q, 1, 1) - Q; la, lb = np.linalg.norm(a, axis=2, keepdims=True) + 1e-9, np.linalg.norm(b, axis=2, keepdims=True) + 1e-9
    e = np.minimum(c, 0.3 * np.minimum(la, lb)); din = a / la + b / lb; q1, q2 = Q + din * e * 0.2, Q + din * e; t = np.broadcast_to(np.asarray(t, float).reshape(-1, 1), (N, 1))
    V = np.concatenate([P(Q[..., 0], Q[..., 1], D - back), P(q1[..., 0], q1[..., 1], D + t - 0.35 * e[..., 0]), P(q2[..., 0], q2[..., 1], D + t)], 1).reshape(-1, 3); G = np.tile(np.r_[np.zeros(4), np.ones(4), np.zeros(4)], N)
    f0 = np.array([(8, 9, 10, 11)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); F = (np.arange(N)[:, None, None] * 12 + f0).reshape(-1, 4)
    w, h = (la[:, 0, 0] + la[:, 2, 0]) / 2, (la[:, 1, 0] + la[:, 3, 0]) / 2; U = np.empty((N, 9, 4, 2)); ko = _SQ[None]; ki = _SQ[None] + _IN[None] * np.minimum(np.stack([e[:, 0, 0] / w, e[:, 0, 0] / h], 1), 0.3)[:, None]
    for i in range(N):
        uv = _rect(p, mat, w[i], h[i], along) if rects is None else (lambda a, b, R=rects[i]: np.stack([R[0] + a * R[2], R[1] + b * R[3]], -1)); o, q = uv(ko[0, :, 0], ko[0, :, 1]), uv(ki[i, :, 0], ki[i, :, 1]); U[i, 0] = q; side = (o - q) * 1.6
        for s in range(4): j = (s + 1) % 4; U[i, 1 + s] = (o[s], o[j], q[j], q[s]); U[i, 5 + s] = (o[s] + side[s], o[j] + side[j], o[j], o[s])
    R = np.repeat(p.r.random(N) if rnd is None else np.broadcast_to(rnd, (N,)), 9); T = np.repeat(np.broadcast_to(np.asarray(tint, float), (N, 3)), 9, 0); wear = np.repeat(np.broadcast_to(wear, (N,)), 12) if np.ndim(wear) <= 1 else wear
    p.mesh(V, F.tolist(), mat, U.reshape(-1, 2), G, T, R, wear, m, vtint); return p

def _minus(rects, holes, eps=0.03):
    """Rectangles (u0, v0, u1, v1) minus holes, as rectangles: whole height left and right of a hole, then above and below."""
    for h in holes:
        out = []
        for a in rects:
            if h[0] >= a[2] - eps or h[2] <= a[0] + eps or h[1] >= a[3] - eps or h[3] <= a[1] + eps: out.append(a); continue
            u0, u1 = max(a[0], h[0]), min(a[2], h[2])
            for b in ((a[0], a[1], u0, a[3]), (u1, a[1], a[2], a[3]), (u0, a[1], u1, h[1]), (u0, h[3], u1, a[3])):
                if b[2] - b[0] > eps and b[3] - b[1] > eps: out.append(b)
        rects = out
    return rects

def _cuts(r, lo, hi, width, marks=()):
    """Joints between lo and hi with random spacing, and one at every mark (sides of windows and doors)."""
    M = sorted({lo, hi, *[x for x in marks if lo + 0.06 < x < hi - 0.06]}); out = [lo]
    for a, b in zip(M[:-1], M[1:]): n = max(1, int(round((b - a) / (0.5 * (width[0] + width[1]))))); w = r.uniform(width[0], width[1], n); out += list(a + np.cumsum(w * (b - a) / w.sum()))
    return out

def backing(p, P, holes=(), d=-0.05, mat='wood_plank', tint=(0.22, 0.24, 0.30), area=None):
    """Dark skin behind boards, so gaps show darkness and never the sky."""
    for a in _minus([area or (0, 0, P.W, P.H)], holes, 0.005):
        n, k = max(1, int((a[2] - a[0]) / 1.5)) if P.bulge or P.warp else 1, max(1, int((a[3] - a[1]) / 1.5)) if P.bulge or P.warp else 1; X, Y = np.meshgrid(np.linspace(a[0], a[2], n + 1), np.linspace(a[1], a[3], k + 1)); x, y = X.ravel(), Y.ravel(); F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
        p.mesh(P(x, y, np.full(len(x), d)), F, mat, [(x[i], y[i]) for f in F for i in f], tint=tint)
    return p

def planks(p, P, along='v', width=(0.20, 0.31), t=0.045, holes=(), tint=COOL, odd=(), miss=0.0, ends=0.03, lap=0.0, area=None, top=None, d=0.0, longest=2.9, mat='wood_plank', gap=0.004, vary=0.13, back=0.03, foot=None):
    """Wall of single boards. along 'v' = upright, 'u' = lying. lap > 0: lying boards overlap like scales. odd = [(tint, share)]: replaced boards.
    miss = share of missing boards. top(u) = upper edge for gables. foot(u) = ragged lower edge."""
    r = p.r; A = area or (0, 0, P.W, P.H); V = along == 'v'; i0, i1 = (0, 2) if V else (1, 3); marks = [h[i] for h in holes for i in ((0, 2) if V else (1, 3))]; C = _cuts(r, A[i0], A[i1], width, marks); Q, D, T = [], [], []
    for a, b in zip(C[:-1], C[1:]):
        for x in _minus([(a, A[1], b, A[3]) if V else (A[0], a, A[2], b)], holes):
            lo, hi = (x[1], x[3]) if V else (x[0], x[2]); L = hi - lo; joints = [lo, hi]
            if L > longest: k = int(L // longest) + 1; joints = [lo] + sorted(lo + L * (i + r.uniform(-0.28, 0.28)) / k for i in range(1, k)) + [hi]
            for y0, y1 in zip(joints[:-1], joints[1:]):
                if r.random() < miss: continue
                g = gap * r.uniform(0.3, 1.6); e = r.uniform(-ends, ends, 2) * (np.array([y0 == lo and lo <= A[1 if V else 0] + 0.01, y1 == hi and hi >= A[3 if V else 2] - 0.01])) ; s = r.uniform(-0.006, 0.006, 4)
                q = [(x[0] + g + s[0], y0 + e[0]), (x[2] - g + s[1], y0 + e[0] + s[2]), (x[2] - g + s[2], y1 + e[1]), (x[0] + g + s[3], y1 + e[1] + s[0])] if V else [(y0 + e[0], x[1] + g), (y1 + e[1], x[1] + g + s[1]), (y1 + e[1] + s[2], x[3] - g + lap), (y0 + e[0] + s[3], x[3] - g + lap)]
                if V and top is not None and hi >= A[3] - 0.01 and y1 == hi: q[2] = (q[2][0], min(q[2][1], float(top(q[2][0])))); q[3] = (q[3][0], min(q[3][1], float(top(q[3][0]))))
                if V and foot is not None and y0 == lo and lo <= A[1] + 0.01: q[0] = (q[0][0], float(foot(q[0][0])) + e[0]); q[1] = (q[1][0], float(foot(q[1][0])) + e[0])
                if min(q[2][1] - q[1][1], q[3][1] - q[0][1]) < 0.02: continue
                w = d + r.uniform(0, 0.012); D.append([w + lap * 0.45 * (t / 0.045)] * 2 + [w] * 2 if lap else [w + r.uniform(0, 0.006) for _ in range(4)]); Q.append(q); c = tint; z = r.random()
                for col, share in odd:
                    if z < share: c = col; break
                    z -= share
                T.append(shade(c, r, vary))
    return boards(p, P, Q, np.array(D), t, mat, along=along, tint=np.array(T), back=back) if Q else p

def sheets(p, P, size=(0.95, 1.05), t=0.022, holes=(), tint=COOL, odd=(), lap=0.07, area=None, mat='metal_rust', miss=0.0, slip=0.02, vary=0.10, d=0.0, clean=None):
    """Overlapping metal sheets, each a little out of line. Upper sheets hang over the lower ones.
    clean = number of sheets with a verdigris streak; all others use the parts of the painting that are plain rust."""
    r = p.r; A = area or (0, 0, P.W, P.H); rows = _cuts(r, A[1], A[3], (size[1] * 0.8, size[1] * 1.15), [h[i] for h in holes for i in (1, 3)] if len(holes) == 1 else ()); Q, D, T = [], [], []
    for j, (a, b) in enumerate(zip(rows[:-1], rows[1:])):
        for i, (u0, u1) in enumerate(zip(*(lambda C: (C[:-1], C[1:]))(_cuts(r, A[0], A[2], (size[0] * 0.75, size[0] * 1.2))))):
            for x in _minus([(u0, a, u1, b)], holes):
                if r.random() < miss: continue
                s = r.uniform(-slip, slip, 8); l = lap * 0.5; q = [(x[0] - l + s[0], x[1] - l + s[1]), (x[2] + l + s[2], x[1] - l + s[3]), (x[2] + l + s[4], x[3] + l * 0.4 + s[5]), (x[0] - l + s[6], x[3] + l * 0.4 + s[7])]
                w = d + (i % 2) * t * 0.9; D.append([w + t * 1.6 + r.uniform(0, 0.01), w + t * 1.6 + r.uniform(0, 0.01), w, w]); Q.append(q); c = tint; z = r.random()
                for col, share in odd:
                    if z < share: c = col; break
                    z -= share
                T.append(shade(c, r, vary))
    return boards(p, P, Q, np.array(D), t, mat, c=0.010, along='u', tint=np.array(T), back=0.02, rects=None if clean is None else plain_rust(r, len(Q), clean)) if Q else p

def plain_rust(r, n, streaks):
    """Places on metal_rust (x, y, w, h in metres) without verdigris, and `streaks` pieces, well apart, with one streak."""
    A = ((1.69, 0.95, 0.55, 0.72), (1.45, 1.74, 0.56, 0.70), (0.57, 1.75, 0.49, 0.69), (0.02, 1.30, 0.72, 0.37))[:3]; R = [A[int(r.integers(3))] for _ in range(n)]
    for i in range(streaks): R[int((i + 0.5) * n / streaks + r.uniform(-0.8, 0.8)) % n] = (0.43, 0.04, 0.63, 0.64)
    return R

def corrugated(p, P, area=None, wave=0.17, amp=0.028, length=1.5, tint=COOL, both=False, holes=(), mat='metal_rust', width=1.05, d=0.0, ragged=0.03):
    """Wavy sheets, about one metre wide. For roofs, fences and patches."""
    r = p.r; A = area or (0, 0, P.W, P.H); U = _cuts(r, A[0], A[2], (width * 0.9, width * 1.1)); V = _cuts(r, A[1], A[3], (length * 0.85, length * 1.15))
    for j, (v0, v1) in enumerate(zip(V[:-1], V[1:])):
        for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
            for x in _minus([(a, v0, b, v1)], holes):
                k = max(2, int(round((x[2] - x[0]) / wave))) * 4; u = np.linspace(x[0] - 0.03, x[2] + 0.03, k + 1); z = amp * np.sin(np.linspace(0, k / 4 * 2 * math.pi, k + 1)); lift = r.uniform(0, 0.02, 2); e = r.uniform(-ragged, ragged, 4); tc = shade(tint, r, 0.14)
                lo = x[1] - 0.05 + np.linspace(e[0], e[1], k + 1); hi = x[3] + 0.03 + np.linspace(e[2], e[3], k + 1); rows_ = [(lo, 0.030 + lift[0]), (lo + 0.02, 0.032 + lift[0])] + ([((lo + hi) / 2, 0.016)] if P.bulge or P.warp or x[3] - x[1] > 1.8 else []) + [(hi, 0.0)]; n = k + 1
                Vv = np.vstack([P(u, y, d + z + o + i % 2 * 0.012 + amp) for y, o in rows_]); G = np.zeros(len(Vv)); G[:n] = 1.0; F = [(q * n + s, q * n + s + 1, (q + 1) * n + s + 1, (q + 1) * n + s) for q in range(len(rows_) - 1) for s in range(k)]
                ox, oy = r.uniform(0, 2.5, 2); yy = np.concatenate([y for y, _ in rows_]); uu = np.tile(u, len(rows_)); p.mesh(Vv, F, mat, [(uu[s] + ox, yy[s] + oy) for f in F for s in f], G, tc)
                if both: p.mesh(Vv - P.n * 0.012, [f[::-1] for f in F], mat, [(uu[s] + ox, yy[s] + oy) for f in F for s in f[::-1]], tint=tuple(np.array(tc) * 0.7))
    return p

def shingles(p, P, tint=COOL, area=None, t=0.032, lift=0.045, miss=0.02, slide=0.03, mat='shingle_scrap', hem=0.05, odd=(), vary=0.14, holes=()):
    """Rows of scrap shingles, each exactly on one painted shingle. v = 0 is the eave."""
    r = p.r; A = area or (0, 0, P.W, P.H); pat = kit.PATTERNS[mat]; R = kit._rows(mat, np.array(pat['cells'])); s = pat['size']; k = int(r.integers(len(R))); v = A[1]; Q, UV, T = [], [], []
    while v < A[3] - 0.06:
        y, h, cells = R[k % len(R)]; k += 1; h1 = min(h, A[3] - v); off = r.uniform(0, s); start = (A[0] + off) // s * s - s
        for i in range(int((A[2] - A[0]) / s) + 3):
            for cx, cw in cells:
                a = start + i * s + cx - off; b = a + cw
                if b < A[0] + 0.05 or a > A[2] - 0.05 or r.random() < miss: continue
                fa, fb = max(a, A[0] - 0.02), min(b, A[2] + 0.02); g = 0.006; o = -r.uniform(0, slide) * (1 if r.random() < 0.9 else 3); w = r.uniform(-0.008, 0.008, 2)
                if any(z[0] < (fa + fb) / 2 < z[2] and z[1] < v + h1 / 2 < z[3] for z in holes): continue
                Q.append((fa + g, fb - g, v - hem + o + w[0], v - hem + o + w[1], v + h1 + 0.02, lift + r.uniform(-0.012, 0.02))); UV.append((cx + (fa - a), cx + (fb - a), y, y + h1)); c = tint; z = r.random()
                for col, share in odd:
                    if z < share: c = col; break
                    z -= share
                T.append(shade(c, r, vary))
        v += h1
    Q, UV = np.array(Q), np.array(UV); N = len(Q); a, b, v0, v1, v2, l = Q.T; z = np.zeros(N); e = 0.016
    V = np.stack([P(a, v0, l - t), P(b, v1, l - t), P(a, v0, l), P(b, v1, l), P(a, v0 + e, l + 0.002), P(b, v1 + e, l + 0.002), P(a, v2, z + 0.004), P(b, v2, z + 0.004), P(a, v2, z - t), P(b, v2, z - t)], 1).reshape(-1, 3); G = np.tile([0, 0, 1, 1, 0, 0, 0, 0, 0, 0], N).astype(float)
    f0 = np.array([(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (1, 9, 7, 3), (8, 0, 2, 6)]); F = (np.arange(N)[:, None, None] * 10 + f0).reshape(-1, 4); ua, ub, y0, y1 = UV.T; mid = y0 + (y1 - y0) * 0.06
    uv = {0: (ua, y0 - 0.03), 1: (ub, y0 - 0.03), 2: (ua, y0), 3: (ub, y0), 4: (ua, mid), 5: (ub, mid), 6: (ua, y1), 7: (ub, y1), 8: (ua - 0.03, y1), 9: (ub + 0.03, y1)}; U = np.stack([np.stack(uv[i], -1) for f in f0 for i in f], 1).reshape(N, 5, 4, 2)
    U[:, 3, 0] = np.stack([ub + 0.03, y0], -1); U[:, 4, 1] = np.stack([ua - 0.03, y0], -1)
    p.mesh(V, F.tolist(), mat, U.reshape(-1, 2), G, np.repeat(np.array(T), 5, 0), np.repeat(r.random(N), 5)); return p

def stones(p, P, mat='brick_soot', relief=0.2, depth=(0.02, 0.05), holes=(), tint=(1, 1, 1), c=0.018, area=None, step=0.9, only=None, uv0=None, quoin=False, wear=0.0):
    """Masonry: a calm painted face, and a share of the stones raised exactly on their painting. only(u, v) limits the raised ones; quoin raises all at the sides."""
    r = p.r; A = area or (0, 0, P.W, P.H); pat = kit.PATTERNS[mat]; s = pat['size']; o = r.uniform(0, s, 2) if uv0 is None else np.asarray(uv0, float); o[1] = np.round(o[1] / 0.25) * 0.25 if mat == 'brick_soot' else o[1]
    for a in _minus([A], holes, 0.005):
        n, k = max(1, int(round((a[2] - a[0]) / step))), max(1, int(round((a[3] - a[1]) / step))); X, Y = np.meshgrid(np.linspace(a[0], a[2], n + 1), np.linspace(a[1], a[3], k + 1)); x, y = X.ravel(), Y.ravel(); F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]
        p.mesh(P(x, y, np.zeros(len(x))), F, mat, [(x[i] + o[0], y[i] + o[1]) for f in F for i in f], tint=tint, wear=wear)
    Q, U, D = [], [], []
    for cx, cy, cw, ch in pat['cells']:
        for iu in range(int((A[0] + o[0] - cx) // s) - 1, int((A[2] + o[0] - cx) // s) + 2):
            for iv in range(int((A[1] + o[1] - cy) // s) - 1, int((A[3] + o[1] - cy) // s) + 2):
                a, b = cx + iu * s - o[0], cy + iv * s - o[1]; x0, x1, y0, y1 = max(a, A[0]), min(a + cw, A[2]), max(b, A[1]), min(b + ch, A[3])
                if x1 - x0 < 0.08 or y1 - y0 < 0.08: continue
                edge = quoin and (x0 <= A[0] + 0.01 or x1 >= A[2] - 0.01)
                if not edge and (r.random() > relief or (only and not only((x0 + x1) / 2, (y0 + y1) / 2))): continue
                if any(h[0] < x1 and h[2] > x0 and h[1] < y1 and h[3] > y0 for h in holes): continue
                g = 0.008; Q.append([(x0 + g, y0 + g), (x1 - g, y0 + g), (x1 - g, y1 - g), (x0 + g, y1 - g)]); U.append((cx + iu * s, cy + iv * s, x0 + o[0], x1 + o[0], y0 + o[1], y1 + o[1])); D.append(r.uniform(*depth))
    if not Q: return p
    Q = np.array(Q); N = len(Q); D = np.array(D)[:, None] * np.ones((1, 4)); din = _IN[None] * c; q1, q2 = Q + din * 0.2, Q + din
    V = np.concatenate([P(Q[..., 0], Q[..., 1], np.full((N, 4), -0.02)), P(q1[..., 0], q1[..., 1], D - 0.35 * c), P(q2[..., 0], q2[..., 1], D)], 1).reshape(-1, 3); f0 = np.array([(8, 9, 10, 11)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    F = (np.arange(N)[:, None, None] * 12 + f0).reshape(-1, 4); co = np.concatenate([Q - din * 1.5, q1, q2], 1) + o; p.mesh(V, F.tolist(), mat, co[:, f0].reshape(-1, 2), np.tile(np.r_[np.zeros(4), np.ones(4), np.zeros(4)], N), tint, np.repeat(r.random(N), 9), wear); return p


# ------------------------------------------------------------------ plates with free outlines (plaster, cut metal, sails)
def _inset(R, c):
    """Moves a closed ring to its left (into the material) by c."""
    a = np.roll(R, -1, 0) - R; b = R - np.roll(R, 1, 0); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b /= np.linalg.norm(b, axis=1)[:, None] + 1e-9; n = np.stack([-(a + b)[:, 1], (a + b)[:, 0]], 1); l = np.linalg.norm(n, axis=1)[:, None]; return R + n / np.maximum(l * l / 2, 0.5) * c

def _area(R): x, y = R.T; return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)

def plate(p, P, rings, t=0.05, mat='plaster_grime', c=0.018, d=0.0, back=0.03, grid=0.9, tint=(1, 1, 1), uv0=None, wear=0.0, both=False, uvf=None, **k):
    """Flat piece with any outline and any holes. rings = [outer, hole, hole ...] in (u, v). Bevelled on every edge."""
    R = [np.asarray(q, float) for q in rings]; R = [q if (_area(q) > 0) == (i == 0) else q[::-1] for i, q in enumerate(R)]; o = p.r.uniform(0, 4, 2) if uv0 is None else np.asarray(uv0); uvf = uvf or (lambda q: q + o)
    inn = [_inset(q, c) for q in R]; pts = np.vstack(inn); seg = []; n = 0
    for q in inn: seg += [(n + i, n + (i + 1) % len(q)) for i in range(len(q))]; n += len(q)
    lo, hi = pts.min(0), pts.max(0); mask_poly = [q.astype(np.float32) for q in inn]
    inside = lambda X: np.array([cv2.pointPolygonTest(mask_poly[0], (float(x), float(y)), True) > grid * 0.25 and all(cv2.pointPolygonTest(h, (float(x), float(y)), True) < -grid * 0.25 for h in mask_poly[1:]) for x, y in X], bool)
    if grid and max(hi - lo) > grid: X, Y = np.meshgrid(np.linspace(lo[0], hi[0], max(2, int((hi[0] - lo[0]) / grid) + 1)), np.linspace(lo[1], hi[1], max(2, int((hi[1] - lo[1]) / grid) + 1))); G = np.stack([X.ravel(), Y.ravel()], 1); G = G[inside(G)]; pts = np.vstack([pts, G])
    res = geometry.delaunay_2d_cdt([tuple(x) for x in pts], seg, [], 0, 1e-6); v = np.array([tuple(x) for x in res[0]]); T = [f for f in res[2]]; cen = np.array([v[list(f)].mean(0) for f in T]); ok = [cv2.pointPolygonTest(mask_poly[0], (float(x), float(y)), False) > 0 and all(cv2.pointPolygonTest(h, (float(x), float(y)), False) < 0 for h in mask_poly[1:]) for x, y in cen]; T = [f if _area(v[list(f)]) > 0 else f[::-1] for f, q in zip(T, ok) if q]
    V, F, U, E = [P(v[:, 0], v[:, 1], np.full(len(v), d + t))], [tuple(f) for f in T], [tuple(uvf(v[i])) for f in T for i in f], [np.zeros(len(v))]; n = len(v)
    for q, ii in zip(R, inn):
        m_ = len(q); c1 = _inset(q, 0.2 * c); rings3 = [(q, d - back, 0.0), (c1, d + t - 0.35 * c, 1.0), (ii, d + t, 0.0)]; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]
        for x, h, e in rings3: V.append(P(x[:, 0], x[:, 1], np.full(m_, h))); E.append(np.full(m_, e))
        for a in range(2):
            for i in range(m_):
                j = (i + 1) % m_; F.append((n + a * m_ + i, n + a * m_ + j, n + (a + 1) * m_ + j, n + (a + 1) * m_ + i)); X = rings3[a][0], rings3[a + 1][0]; ex = (rings3[0][0] - rings3[2][0]) * (1.5 if a == 0 else 0); U += [tuple(uvf(X[0][i] + ex[i])), tuple(uvf(X[0][j] + ex[j])), tuple(uvf(X[1][j])), tuple(uvf(X[1][i]))]
        n += 3 * m_
    if both: b = len(np.vstack(V)); V.append(P(v[:, 0], v[:, 1], np.full(len(v), d - back))); E.append(np.zeros(len(v))); F += [tuple(b + i for i in f[::-1]) for f in T]; U += [tuple(uvf(v[i])) for f in T for i in f[::-1]]
    p.mesh(np.vstack(V), F, mat, U, np.concatenate(E), tint, wear=wear, **k); return p

def rag(r, cu, cv, a, b, n=11, rough=0.22):
    """Ragged hole outline around (cu, cv) with half sizes a, b."""
    f = np.arange(n) / n * 2 * math.pi + r.uniform(-0.15, 0.15, n); k = 1 + r.uniform(-rough, rough, n); return np.stack([cu + np.cos(f) * a * k, cv + np.sin(f) * b * k], 1)

def plastered(p, P, holes=(), wounds=(), tint=(0.80, 0.84, 0.90), t=0.05, uv0=None, laths=True, grid=0.9, foot=None, poly=None, wear=0.0):
    """Plaster wall. holes = window and door rectangles, wounds = outlines where it fell off and shows laths."""
    r = p.r; out = np.array([(0, 0), (P.W, 0), (P.W, P.H), (0, P.H)], float) if poly is None else np.asarray(poly, float); doors = [h for h in holes if h[1] <= 0.02]
    if poly is None and doors:  # doors cut the lower edge
        q = [(0, 0)]
        for h in sorted(doors): q += [(h[0], 0), (h[0], h[3]), (h[2], h[3]), (h[2], 0)]
        out = np.array(q + [(P.W, 0), (P.W, P.H), (0, P.H)], float)
    R = [out] + [np.array([(h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3])], float) for h in holes if h[1] > 0.02] + [np.asarray(w, float) for w in wounds]
    plate(p, P, R, t, 'plaster_grime', tint=tint, uv0=uv0, grid=grid, wear=wear)
    for w in wounds if laths else ():
        lo, hi = np.min(w, 0) - 0.05, np.max(w, 0) + 0.05; v = lo[1]; Q = []
        while v < hi[1]: h = r.uniform(0.045, 0.065); e = r.uniform(-0.02, 0.02, 2); Q.append([(lo[0], v + e[0] * 0.5), (hi[0], v + e[1] * 0.5), (hi[0], v + h + e[1] * 0.5), (lo[0], v + h + e[0] * 0.5)]); v += h + r.uniform(0.018, 0.035)
        boards(p, P, [q for q in Q if r.random() > 0.08], -0.03, 0.022, c=0.006, along='u', tint=np.array([shade((0.85, 0.80, 0.74), r) for _ in Q])[:1])
    return p


# ------------------------------------------------------------------ turned and bent things
def turn(p, prof, mat='metal_dark', seg=10, at=(0, 0, 0), r=(0, 0, 0), m=None, arc=(0, 360), uv='u', scale=(1, 1, 1), calm=None, cap=True, **k):
    """Turned shape. prof = [(radius, height[, crest])] from bottom to top. calm=(u, v, w, h) maps the whole surface into one place of the texture."""
    P = np.array([(*q[:2], q[2] if len(q) > 2 else 0.0) for q in prof], float); full = abs(arc[1] - arc[0]) > 359; n = seg if full else seg + 1; A = np.radians(np.linspace(arc[0], arc[1], seg + 1))[:n]; ns = len(P)
    V = np.stack([np.outer(P[:, 0], np.cos(A)), np.outer(P[:, 0], np.sin(A)), np.repeat(P[:, 1:2], n, 1)], -1).reshape(-1, 3) * scale; d = np.r_[0, np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))]; R = P[:, 0].max(); per = 2 * math.pi * R * (1 if full else seg / 12)
    ox, oy = p.r.uniform(0, 2, 2); f = (lambda a, b: (calm[0] + a * calm[2], calm[1] + b / max(d[-1], 1e-6) * calm[3])) if calm is not None else (lambda a, b: (ox + a * per, oy + b)) if uv == 'u' else (lambda a, b: (ox + b, oy + a * per)); F, U = [], []
    for i in range(ns - 1):
        for j in range(seg):
            a, b = i * n + j, i * n + (j + 1) % n; q = [(a, (j / seg, d[i])), (b, ((j + 1) / seg, d[i])), (b + n, ((j + 1) / seg, d[i + 1])), (a + n, (j / seg, d[i + 1]))]
            if P[i, 0] < 1e-5: q = [q[0], q[2], q[3]]
            elif P[i + 1, 0] < 1e-5: q = [q[0], q[1], q[2]]
            F.append(tuple(x[0] for x in q)); U += [f(*x[1]) for x in q]
    if cap and full:
        for i, rev in ((0, True), (ns - 1, False)):
            if P[i, 0] > 1e-5: idx = [i * n + j for j in range(n)]; idx = idx[::-1] if rev else idx; F.append(tuple(idx)); U += [f(0.5 + 0.2 * math.cos(A[x % n]), d[i] * 0.8 + 0.05 * math.sin(A[x % n])) for x in idx]
    q = mat4(at, r); p.mesh(V, F, mat, U, np.repeat(P[:, 2], n), m=q if m is None else np.asarray(m) @ q, **k); return p

def ring(p, at, axis, radius, length=0.08, fat=0.05, mat='metal_dark', seg=10, **k):
    """Collar around a pipe or pole, along `axis`."""
    M = np.eye(4); M[:3, :3] = kit.look_along(axis) @ rot(0, 90, 0); M[:3, 3] = at; h = length / 2; e = min(0.35 * length, 0.02)
    return turn(p, [(radius * 0.95, -h), (radius + fat - e, -h), (radius + fat, -h + e, 1), (radius + fat, h - e, 1), (radius + fat - e, h), (radius * 0.95, h)], mat, seg, m=M, cap=False, **k)

def pipe(p, pts, r=0.09, mat='metal_dark', seg=9, collars=2.4, bend=0.3, tint=(1, 1, 1), collar_tint=None, caps=True, straps=None):
    """Pipe through corner points with round elbows and a flange at every joint. straps = Patch or None (brackets are set by hand)."""
    P = [np.asarray(q, float) for q in pts]; path = [P[0]]; joints = []
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = unit(a - b), unit(c - b); k = min(bend, 0.45 * np.linalg.norm(a - b), 0.45 * np.linalg.norm(c - b)); s, e = b + u * k, b + v * k
        for t in (0, 0.33, 0.67, 1): path.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
        joints += [(s, u), (e, v)]
    path.append(P[-1]); p.tube(np.array(path), r, mat, seg=seg, caps=caps, tint=tint); ct = tint if collar_tint is None else collar_tint
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a)
        for i in range(1, int(L / collars) + 1): joints.append((a + (b - a) * (i - 0.5 + p.r.uniform(-0.1, 0.1)) * collars / L, b - a)) if (i - 0.5) * collars < L - 0.3 else None
    for q, d in joints: ring(p, q, d, r, 0.07 + r * 0.25, 0.022 + r * 0.22, mat, seg, tint=ct)
    return p

def rope(p, a, b, sag=0.3, r=0.022, n=9, mat='rope', seg=5, tint=(0.75, 0.74, 0.72), path=None):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n)[:, None]; P = a + (b - a) * t - np.array([0, 0, 1.0]) * sag * 4 * t * (1 - t) if path is None else np.asarray(path, float); p.tube(P, r, mat, seg=seg, caps=False, tint=tint); return P

def chain(p, a, b, sag=0.0, link=0.09, thick=0.012, mat='metal_dark', tint=(1, 1, 1)):
    """Small chain: flat loops, every second one turned."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a) + sag; n = max(2, int(L / (link * 0.72))); t = np.linspace(0, 1, n + 1); P = a + (b - a) * t[:, None] - np.array([0, 0, 1.0]) * (sag * 4 * t * (1 - t))[:, None]
    for i in range(n):
        o = (P[i] + P[i + 1]) / 2; M = kit.look_along(P[i + 1] - P[i]); M = M @ rot(90 * (i % 2), 0, 0); f = np.arange(6) / 6 * 2 * math.pi; q = np.stack([np.cos(f) * link * 0.5, np.sin(f) * link * 0.3, 0 * f], 1) @ M.T + o; p.tube(np.vstack([q, q[:1]]), thick, mat, seg=4, caps=False, tint=tint)
    return p


# ------------------------------------------------------------------ openings
def window(p, m, w=0.9, h=1.1, lit=None, grid=(3, 4), frame=0.11, deep=0.10, sill=True, shutters=(), tint=OLD, paint=None, bars=True, lintel=True, part=None, skew=0.012):
    """Window with a fat frame, real glazing bars on the painted ones, sill and shutters. Origin: middle of the lower edge, on the wall.
    lit = colour of the light behind it (hex or tint) or None. shutters = [(side -1 / 1, opening angle in degrees)]. part = (u0, v0, u1, v1) of the painted window."""
    r = p.r; x = w / 2; m = np.asarray(m); u0, v0, u1, v1 = part or (0, 0, 1, 1); g = (0.10, 0.13, 0.15) if lit is None else pane(lit) if isinstance(lit, str) else lit; ft = tint if paint is None else paint
    quad(p, [(-x - 0.03, deep, -0.03), (x + 0.03, deep, -0.03), (x + 0.03, deep, h + 0.03), (-x - 0.03, deep, h + 0.03)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 'glass_window', tint=g, m=m)
    if bars:
        nx, ny = grid; fx = [(0.335 if i == 1 else 0.655) if nx == 3 else i / nx for i in range(1, nx)]; fz = [{1: 0.27, 2: 0.51, 3: 0.765}[i] if ny == 4 else i / ny for i in range(1, ny)]
        for f in fx: X = -x + w * f; box(p, (0.045, 0.05, h), (X, deep - 0.03, 0), mat='wood_plank', c=0.010, tint=ft, skip='bkt', m=m, jitter=0.006)
        for f in fz: box(p, (w, 0.035, 0.040), (0, deep - 0.02, h * f - 0.02), mat='wood_plank', c=0.008, tint=ft, skip='klr', m=m, jitter=0.006)
    s = r.uniform(-skew, skew, 4)
    for sd in (-1, 1): X = sd * (x + frame * 0.42); beam(p, [(X + s[0], 0.0, -0.04), (X + s[1], 0.0, h + 0.05)], frame, 0.20, up=(0, 1, 0), ends=(0, 0), tint=shade(ft, r), m=m, c=0.018)
    if lintel: beam(p, [(-x - frame - 0.09, -0.02, h + frame * 0.5 + s[2]), (x + frame + 0.09, -0.02, h + frame * 0.5 + s[3])], 0.24, frame * 1.25, ends=(1, 1), tint=shade(ft, r), m=m, sag=0.012, step=9)
    if sill: box(p, (w + 2 * frame + 0.14, 0.36, 0.075), (0, -0.05, -0.085), (r.uniform(-1, 1), r.uniform(-1.2, 1.2), 0), mat='wood_plank', c=0.016, tint=shade(ft, r), skip='k', m=m)
    for sd, ang in shutters: shutter(p, m @ mat4((sd * (x + frame * 0.9), -0.11, 0), (0, 0, sd * ang)), w * 0.52, h + 0.04, sd, ft)
    return p

def shutter(p, m, w, h, side, tint, slats=False):
    """Shutter hinged at its own x = 0. It extends to +x for side -1 (left) before it is turned."""
    r = p.r; P = Patch(*((0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h))) if side < 0 else Patch(*((-w, 0, 0), (0, 0, 0), (0, 0, h), (-w, 0, h))); q = kit.Part('s', int(r.integers(1e6)))
    planks(q, P, width=(0.13, 0.2), t=0.02, tint=tint, back=0.02, ends=0.012, gap=0.003); B = Patch(P.q[1], P.q[0], P.q[3], P.q[2]); planks(q, B, width=(0.13, 0.2), t=0.02, tint=tint, back=0.0, ends=0.012, gap=0.003)
    for f in (0.17, 0.80): on(q, P, (0.03, h * f), (w - 0.03, h * f + r.uniform(-0.02, 0.02)), 0.09, 0.03, d=0.02, ends=(2, 2), tint=tint, c=0.01, step=9); on(q, B, (0.03, h * f), (w - 0.03, h * f), 0.09, 0.03, d=0.02, ends=(2, 2), tint=tint, c=0.01, step=9)
    p.merge(q, m); return p

def door(p, m, w=0.95, h=2.05, tint=OLD, frame_tint=OLD, frame=0.17, ajar=0.0, hatch=None, step=True, side=1, planks_n=4, straps=True, dark=True, gap=0.0, mat='wood_plank'):
    """Crooked plank door. ajar = opening angle. hatch = light colour of the small window in it. side = hinge side. gap = light shows this wide at the lock side, half of it above and below."""
    r = p.r; x = w / 2; m = np.asarray(m); q = kit.Part('d', int(r.integers(1e6))); b_, t_ = 0.6 * gap, h - 0.4 * gap; P = Patch((-w + gap, 0, 0.02 + b_), (0, 0, b_), (0, 0, t_), (-w + gap, 0, t_ - (0 if gap else 0.03))) if side > 0 else Patch((0, 0, b_), (w - gap, 0, 0.02 + b_), (w - gap, 0, t_ - (0 if gap else 0.03)), (0, 0, t_)); W = P.W; hh = [(W * 0.33, h * 0.66, W * 0.67, h * 0.82)] if hatch else []
    planks(q, P, width=(w / planks_n * 0.8, w / planks_n * 1.2), t=0.05, holes=hh, tint=tint, mat=mat, ends=0.02, back=0.03, vary=0.10); backing(q, P, d=-0.01, tint=(0.2, 0.2, 0.24)) if not hatch else quad(q, P(np.array([hh[0][0] - .03, hh[0][2] + .03, hh[0][2] + .03, hh[0][0] - .03]), np.array([hh[0][1] - .03, hh[0][1] - .03, hh[0][3] + .03, hh[0][3] + .03]), 0.0), [(0.36, 0.28), (0.64, 0.28), (0.64, 0.50), (0.36, 0.50)], 'glass_window', tint=pane(hatch))
    if hatch and gap: a, b, c_, d_ = hh[0]; on(q, P, ((a + c_) / 2, b), ((a + c_) / 2, d_), 0.028, 0.03, d=0.0, ends=(0, 0), step=9, c=0.006, tint=tint); on(q, P, (a, (b + d_) / 2), (c_, (b + d_) / 2), 0.028, 0.03, d=0.0, ends=(0, 0), step=9, c=0.006, tint=tint); [on(q, P, (a - 0.05, v), (c_ + 0.05, v), 0.055, 0.035, d=0.045, ends=(1, 1), step=9, c=0.01, tint=frame_tint) for v in (b - 0.02, d_ + 0.02)]
    for f in (0.14, 0.86): on(q, P, (0.02, h * f), (W - 0.02, h * f + r.uniform(-0.02, 0.02)), 0.13, 0.045, d=0.04, tint=tint, c=0.012, step=9)
    on(q, P, (0.06, h * 0.18), (W - 0.06, h * 0.82), 0.12, 0.035, d=0.04, tint=tint, c=0.012, step=9)
    if straps:
        for f in (0.14, 0.86): a, b = (W - 0.0, 0.25 * W) if side > 0 else (0.0, 0.75 * W); on(q, P, (a, h * f), (b, h * f), 0.055, 0.02, d=0.085, sink=0.005, mat='metal_dark', c=0.006, step=9)
    kx = W * 0.14 if side > 0 else W * 0.86; o = P(kx, h * 0.47, 0.10); q.tube([o + (0.055 * math.cos(a), -0.01, 0.055 * math.sin(a) - 0.05) for a in np.linspace(0, 2 * math.pi, 9)], 0.011, 'metal_dark', seg=5, caps=False); turn(q, [(0.035, 0), (0.035, 0.015, 1), (0.0, 0.03)], 'metal_dark', 7, at=tuple(P(kx, h * 0.47, 0.05)), r=(90, 0, 0))
    p.merge(q, m @ mat4((x * side, 0.09, 0), (0, 0, -ajar * side))); s = r.uniform(-0.03, 0.03, 4)
    if dark: quad(p, [(-x - .05, 0.30, -0.02), (x + .05, 0.30, -0.02), (x + .05, 0.30, h + .05), (-x - .05, 0.30, h + .05)], [(0, 0), (1, 0), (1, 2), (0, 2)], 'wood_plank', tint=(0.12, 0.13, 0.17), m=m)
    for sd in (-1, 1): X = sd * (x + frame * 0.45); beam(p, [(X + s[0], 0.03, -0.08), (X + s[1], 0.03, h + 0.04)], frame, 0.26, up=(0, 1, 0), ends=(0, 0), tint=shade(frame_tint, r), m=m)
    beam(p, [(-x - frame - 0.12, 0.0, h + frame * 0.55 + s[2]), (x + frame + 0.12, 0.0, h + frame * 0.55 + s[3])], 0.32, frame * 1.3, ends=(1, 1), tint=shade(frame_tint, r), m=m, sag=0.02, step=9)
    if step: box(p, (w + 0.35, 0.46, 0.16), (0, -0.16, -0.12), (0, r.uniform(-1, 1), r.uniform(-2, 2)), mat='stone_ruin', c=0.03, m=m, skip='b')
    return p


# ------------------------------------------------------------------ storeys and roofs
class Storey:
    """One floor as a crooked box. x0..x1 along the front, y0 (front) .. y1 (back) at height z. The top is larger by `grow` = (left, right, front, back)."""
    def __init__(s, x0, x1, y0, y1, z, h, grow=(0.0, 0.0, 0.0, 0.0), skew=0.04, seed=0, bulge=0.03):
        r = rng(seed); s.x0, s.x1, s.y0, s.y1, s.z, s.h = x0, x1, y0, y1, z, h; l, q, f, b = grow
        s.lo = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], float); s.hi = np.array([(x0 - l, y0 - f, z + h), (x1 + q, y0 - f, z + h), (x1 + q, y1 + b, z + h), (x0 - l, y1 + b, z + h)], float); s.hi += np.c_[r.uniform(-skew, skew, (4, 2)), r.uniform(-skew, skew, 4) * 0.8]
        L, H = s.lo, s.hi; w = lambda i, j: Patch(L[i], L[j], H[j], H[i], bulge * r.uniform(-0.6, 1.0)); s.front, s.right, s.back, s.left = w(0, 1), w(1, 2), w(2, 3), w(3, 0); s.walls = {'f': s.front, 'r': s.right, 'k': s.back, 'l': s.left}

    def above(s, h, over=0.4, sides=(0.1, 0.1), back=0.0, grow=(0.0, 0.0, 0.0, 0.0), gap=0.0, **k):
        """The next floor: hangs over the front by `over`, over the sides by `sides`."""
        H = s.hi; return Storey(H[[0, 3], 0].mean() - sides[0], H[[1, 2], 0].mean() + sides[1], H[:2, 1].mean() - over, H[2:, 1].mean() + back, H[:, 2].mean() + gap, h, grow, **k)

def frame(p, S, post=0.24, plate=0.22, sill=0.20, walls='frlk', tint=OLD, mids={}, rails={}, braces={}, proud=0.07, corners=(1, 1, 1, 1)):
    """Timber frame on a storey. mids / rails / braces: per wall letter lists of u, of v and of ((u, v), (u, v))."""
    r = p.r; c0 = S.lo.mean(0); c1 = S.hi.mean(0)
    for i in range(4):
        if not corners[i]: continue
        o = unit(((S.lo[i] - c0) * (1, 1, 0))) * 0.0; q = 0.035; sx, sy = np.sign(S.lo[i][0] - c0[0]), np.sign(S.lo[i][1] - c0[1]); off = np.array([-sx * (post / 2 - proud), -sy * (post / 2 - proud), 0]); beam(p, [S.lo[i] + off - (0, 0, 0.03), S.hi[i] + off + (0, 0, 0.03)], post * r.uniform(0.92, 1.1), post * r.uniform(0.92, 1.1), up=(0, -1, 0), ends=(0, 0), tint=shade(tint, r), side=r.uniform(-0.02, 0.02))
    for k in walls:
        P = S.walls[k]; W, H = P.W, P.H
        if plate: on(p, P, (-0.05, H - plate / 2), (W + 0.05, H - plate / 2), plate, proud + 0.03, tint=shade(tint, r), ends=(2, 2), side=r.uniform(-0.02, 0.05))
        if sill: on(p, P, (-0.05, sill / 2), (W + 0.05, sill / 2), sill, proud + 0.02, tint=shade(tint, r), ends=(2, 2))
        for u in mids.get(k, ()): on(p, P, (u, sill), (u + r.uniform(-0.05, 0.05), H - plate), post * 0.8, proud, tint=shade(tint, r), ends=(0, 0))
        for v in rails.get(k, ()): on(p, P, (0.1, v), (W - 0.1, v + r.uniform(-0.04, 0.04)), post * 0.7, proud - 0.015, tint=shade(tint, r), ends=(0, 0))
        for a, b in braces.get(k, ()): on(p, P, a, b, post * 0.72, proud - 0.02, tint=shade(tint, r), ends=(0, 0))
    return p

def joists(p, a, b, out, reach=0.5, n=7, size=(0.15, 0.17), drop=0.0, poke=0.14, tint=OLD, skip=()):
    """Beam ends that carry an overhanging floor. a, b = the lower front edge of that floor, out = horizontal direction to the street."""
    a, b, o = np.asarray(a, float), np.asarray(b, float), unit(out)
    for i in range(n):
        if i in skip: continue
        q = a + (b - a) * ((i + 0.5 + p.r.uniform(-0.12, 0.12)) / n); w, h = size[0] * p.r.uniform(0.9, 1.15), size[1] * p.r.uniform(0.9, 1.15); e = poke * p.r.uniform(0.6, 1.4); M = np.eye(4); M[:3, :3] = np.stack([np.cross((0, 0, 1), o) * -1, -o, (0, 0, 1)], 1); M[:3, 3] = q + o * (e - (reach + e) / 2) - (0, 0, h + drop); box(p, (w, reach + e, h), mat='wood_beam', c=0.02, skip='kt', grain='y', tint=shade(tint, p.r), m=M)
    return p

def knee(p, foot, head, w=0.17, bend=0.18, tint=OLD, mat='wood_beam', out=None):
    """Curved bracket from a post up to an overhanging floor."""
    a, b = np.asarray(foot, float), np.asarray(head, float); d = b - a; o = unit(np.array([d[0], d[1], 0])); mid = (a + b) / 2 - o * bend * 0.7 + np.array([0, 0, bend * 0.7]) * 0.0 + np.array([0, 0, -bend * 0.0]); q = smooth_path([a, mid, b], 3); side = np.cross(o, (0, 0, 1)); beam(p, q, w, w * 1.1, mat, up=np.cross(side, unit(d)), tint=shade(tint, p.r), ends=(2, 2)); return p

def gable(p, S, rise=2.0, axis='x', over=(0.45, 0.4), sag=0.14, skin='shingles', tint=COOL, tip=0.0, wall='planks', wall_tint=COOL, rafters=0.7, ridge=True, boards_tint=OLD, skin2=None, eave=0.0, flat=0.0, seed=None, odd=(), under=True, holes=((), ()), infill=(1, 1), hip=0.0):
    """Saggy gable roof on a storey. axis = ridge direction ('x' along the front, 'y' front to back). over = overhang (eaves, gables). tip moves the ridge sideways."""
    r = p.r; H = S.hi; z = H[:, 2].mean(); x0, x1, y0, y1 = H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max(); sd = int(r.integers(1e6)) if seed is None else seed; eo, go = over
    X = axis == 'x'; L0, L1, W0, W1 = (x0 - go, x1 + go, y0, y1) if X else (y0 - go, y1 + go, x0, x1); mid = (W0 + W1) / 2 + tip; pt = lambda l, w, h: np.array((l, w, z + h) if X else (w, l, z + h)); Lm = (L0 + L1) / 2; Lh = (L1 - L0) / 2
    def warp(V):
        V = V.copy(); l = V[:, 0] if X else V[:, 1]; hgt = np.clip((V[:, 2] - z) / max(rise, 0.1), -0.3, 1); V[:, 2] -= sag * (1 - ((l - Lm) / Lh) ** 2) * (0.35 + 0.65 * hgt); V[:, 2] += 0.05 * noise(V * 0.7 + 3.3, sd); return V
    out = []
    for s in (-1, 1):
        w = W0 if s < 0 else W1; slope = rise / abs(mid - w); e = w + s * eo; a, b = pt(L0, e, -slope * eo * (1 - eave) + 0.05), pt(L1, e, -slope * eo * (1 - eave) + 0.05); c, d = pt(L1, mid, rise + 0.05), pt(L0, mid, rise + 0.05); P = Patch(a, b, c, d, -0.06, warp); P = Patch(b, a, d, c, -0.06, warp) if P.n[2] < 0 else P; out.append(P); kind = (skin2 or skin) if s > 0 else skin; h = holes[0 if s < 0 else 1]
        backing(p, P, h, d=-0.01, tint=(0.25, 0.26, 0.30))
        if kind == 'shingles': shingles(p, P, tint, odd=odd, holes=h)
        elif kind == 'sheets': sheets(p, P, tint=tint, odd=odd, holes=h, lap=0.1, t=0.025)
        elif kind == 'corrugated': corrugated(p, P, tint=tint, holes=h)
        else: planks(p, P, tint=tint, odd=odd, holes=h, ends=0.06, t=0.04)
        if under:  # what you see from the street: boards under the eaves and rafter ends
            n = max(3, int(P.W / 1.2)); u = np.linspace(0, P.W, n + 1); lo = P(u, np.zeros(n + 1), -0.05); hi = P(u, np.full(n + 1, min(P.H, eo * 1.5 + 0.5)), -0.05); p.mesh(np.vstack([lo, hi]), [(i + 1, i, i + n + 1, i + n + 2) for i in range(n)], 'wood_plank', [q for i in range(n) for q in ((u[i + 1], 0), (u[i], 0), (u[i], 0.9), (u[i + 1], 0.9))], tint=tuple(np.array(boards_tint) * 0.55)); beam(p, [P(0.0, 0.03, -0.035), P(P.W, 0.03, -0.035)], 0.06, 0.16, up=P.n, tint=shade(boards_tint, r), step=1.6, c=0.012)
            if rafters and not (X and s > 0):      # nobody sees the eaves behind the houses
                for i in range(int(P.W / rafters)): q = (i + 0.5 + r.uniform(-0.1, 0.1)) * rafters; A, B = P(q, 0.02 + r.uniform(0, 0.05), -0.12), P(q, eo * 1.25 + 0.4, -0.12); beam(p, [A, B], 0.10, 0.13, up=P.n, tint=shade(boards_tint, r), ends=(2, 0), step=9, c=0.014)
    for g, l in ((0, L0), (1, L1)):  # barge boards along the gable edges, wall inside the triangle
        for P in out:
            left = np.linalg.norm(P.q[0] - pt(l, P.q[0][1 if X else 0], P.q[0][2] - z)) < 0.05; u = 0.02 if left else P.W - 0.02; n = 4; V = P(np.full(n, u), np.linspace(-0.04, P.H + 0.02, n), np.full(n, -0.02)); beam(p, V, 0.055, 0.22, up=P.n, tint=shade(boards_tint, r), ends=(1, 0), c=0.014)
        if infill[g] and wall:
            lw = l + go * (1 if g == 0 else -1); A, B = pt(lw, W0, -0.02), pt(lw, W1, -0.02); A, B = (A, B) if (X and g == 1) or (not X and g == 0) else (B, A); G = Patch(A, B, B + (0, 0, rise), A + (0, 0, rise)); um = abs((mid - (W0 if np.allclose(A[1 if X else 0], W0) else W1))); W = G.W; top = lambda u, um=um, W=W: rise * np.minimum(np.asarray(u) / um, (W - np.asarray(u)) / (W - um)) - 0.02
            p.mesh(np.array([G(0, 0, -0.05), G(W, 0, -0.05), G(um, rise, -0.05)]), [(0, 1, 2)], 'wood_plank', [(0, 0), (W, 0), (um, rise)], tint=(0.2, 0.22, 0.27))
            if wall == 'planks': planks(p, G, tint=wall_tint, top=top, ends=0.0)
            else: plate(p, G, [np.array([(0.02, 0), (W - 0.02, 0), (um, rise - 0.05)])], 0.05, 'plaster_grime' if wall == 'plaster' else 'metal_rust', tint=wall_tint)
            for a, b in (((0.0, 0.0), (um, rise - 0.03)), ((W, 0.0), (um, rise - 0.03))): on(p, G, a, b, 0.17, 0.09, tint=shade(boards_tint, r), ends=(0, 0))
    if ridge:
        n = max(3, int((L1 - L0) / 1.1)); l = np.linspace(L0 - 0.05, L1 + 0.05, n + 1); V = warp(np.array([pt(q, mid, rise + 0.07) for q in l])); hw = 0.17; a = math.atan2(rise, abs(mid - W0))
        for s in (-1, 1):
            sl = rise / abs(mid - (W0 if s < 0 else W1)); d = unit(np.array((0, s, -sl) if X else (s, 0, -sl))); side = np.array((1.0, 0, 0) if X else (0, 1.0, 0)); nn = unit(np.cross(side, d)); nn = nn if nn[2] > 0 else -nn
            beam(p, V + d * hw * 0.9 + nn * 0.03, hw * 2, 0.035, up=nn, mat='metal_rust' if skin != 'planks' else 'wood_plank', tint=shade(tint, r), c=0.01, ends=(2, 2), rough=0.02)
    return out

def leanto(p, a, b, depth, drop, skin='sheets', tint=COOL, out=None, thick=0.05, both=True, posts=0, beams=True, boards_tint=OLD, sag=0.04):
    """Single slope from the wall line a -> b (left to right seen from outside) down to the street: canopies, sheds. Returns the patch."""
    a, b = np.asarray(a, float), np.asarray(b, float); o = unit(np.cross(b - a, (0, 0, 1))) if out is None else unit(out); q = [a + o * depth - (0, 0, drop), b + o * depth - (0, 0, drop), b, a]; P = Patch(*q, -sag); r = p.r
    if skin == 'shingles': shingles(p, P, tint)
    elif skin == 'sheets': sheets(p, P, tint=tint, t=0.02)
    elif skin == 'corrugated': corrugated(p, P, tint=tint)
    else: planks(p, P, tint=tint, ends=0.05, t=0.04)
    B = Patch(P.q[1], P.q[0], P.q[3], P.q[2]);
    if both: backing(p, B, d=0.02, tint=tuple(np.array(boards_tint) * 0.5))
    if beams:
        n = max(2, int(P.W / 0.8)); beam(p, [P(-0.05, 0.12, -0.10), P(P.W + 0.05, 0.12, -0.10)], 0.13, 0.13, up=P.n, tint=shade(boards_tint, r), ends=(1, 1))
        for i in range(n): u = P.W * (i + 0.5) / n; beam(p, [P(u, -0.05, -0.055), P(u, P.H, -0.055)], 0.09, 0.09, up=P.n, tint=shade(boards_tint, r), ends=(2, 0), step=9, c=0.012)
    return P

def gutter(p, a, b, r=0.09, mat='metal_dark', tint=(1, 1, 1), sag=0.03, brackets=1.4):
    """Half round gutter from a to b with brackets."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(2, int(np.linalg.norm(b - a) / 1.3)); t = np.linspace(0, 1, n + 1)[:, None]; P = a + (b - a) * t - (0, 0, 1) * (sag * 4 * t * (1 - t)); A = np.radians(np.linspace(180, 360, 6)); o = np.stack([np.cos(A) * r, np.sin(A) * r], 1); i = o[::-1] * 0.82 + (0, 0.004); p.sweep(np.vstack([o, i]), P, mat, bevel=0, closed_profile=True, caps=True, tint=tint)
    for k in range(1, int(np.linalg.norm(b - a) / brackets) + 1): q = a + (b - a) * ((k - 0.5) * brackets / np.linalg.norm(b - a)); ring(p, q - (0, 0, sag * 0.8), b - a, r * 0.98, 0.04, 0.012, mat, 8, tint=tint)
    return p


# ------------------------------------------------------------------ stairs, ladders, decks
def deck(p, P, t=0.06, tint=OLD, along='v', width=(0.2, 0.3), under=True, miss=0.0, ends=0.08):
    """Planked floor on a patch that lies flat (front edge = v 0)."""
    planks(p, P, along, width, t, tint=tint, ends=ends, miss=miss, back=0.0);
    if under: B = Patch(P.q[1], P.q[0], P.q[3], P.q[2]); planks(p, B, along, width, 0.012, tint=tuple(np.array(tint) * 0.7), ends=0.02, back=0.0)
    return p

def rail(p, pts, h=0.95, post=0.09, every=0.9, tint=OLD, bars=True, top=0.10, lean=0.03):
    """Crooked handrail along a path at floor height."""
    r = p.r; P = np.asarray(pts, float); q = kit.resample(P, every); tops = []
    for a in q: b = a + (r.uniform(-lean, lean), r.uniform(-lean, lean), h * r.uniform(0.96, 1.05)); beam(p, [a, b], post * r.uniform(0.85, 1.15), up=(1, 0, 0), tint=shade(tint, r), ends=(0, 2), step=9, c=0.012); tops.append(b)
    for a, b in zip(tops[:-1], tops[1:]):
        beam(p, [a, b], top, 0.06, tint=shade(tint, r), ends=(2, 2), step=9, c=0.014)
        if bars: k = (0, 0, h * r.uniform(0.42, 0.55)); beam(p, [a - k, b - (0, 0, h * r.uniform(0.42, 0.55))], 0.05, 0.07, tint=shade(tint, r), ends=(2, 2), step=9, c=0.010)
    return tops

def stairs(p, foot, head, width=0.9, n=None, tint=OLD, tread=0.055, side=None, stringer=(0.09, 0.26), closed=False):
    """Open wooden stair from foot to head (middle of the flight). Returns the direction to its right."""
    a, b = np.asarray(foot, float), np.asarray(head, float); d = b - a; f = unit((d[0], d[1], 0)); s = np.cross(f, (0, 0, 1)); n = n or int(round(d[2] / 0.2)); run = np.hypot(d[0], d[1]) / n; r = p.r
    for k in (-1, 1): o = s * k * (width / 2 - 0.02); beam(p, [a + o - f * 0.05 + (0, 0, 0.02), b + o - (0, 0, 0.08)], stringer[0], stringer[1], up=np.cross(s, unit(d)), tint=shade(tint, r), ends=(2, 2))
    for i in range(1, n + 1):
        q = a + f * (run * (i - 0.5)) + (0, 0, d[2] * i / n - tread); M = np.eye(4); M[:3, :3] = np.stack([s, f, (0, 0, 1)], 1) @ rot(r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)); M[:3, 3] = q; box(p, (width + r.uniform(-0.02, 0.05), run + 0.07, tread), mat='wood_plank', c=0.014, grain='x', tint=shade(tint, r, 0.18), m=M)
        if closed: M2 = M.copy(); M2[:3, 3] = q + f * run / 2 - (0, 0, 0.18); box(p, (width - 0.06, 0.03, 0.2), mat='wood_plank', c=0.008, tint=shade(np.array(tint) * 0.7, r), skip='kbt', m=M2)
    return s

def ladder(p, foot, head, width=0.42, tint=OLD, every=0.30, r0=0.035):
    a, b = np.asarray(foot, float), np.asarray(head, float); d = b - a; L = np.linalg.norm(d); h = unit((d[0], d[1], 0)) if np.hypot(d[0], d[1]) > 0.05 else np.array((0, 1.0, 0)); s = np.cross(h, (0, 0, 1)); r = p.r
    for k in (-1, 1): beam(p, [a + s * k * width / 2, b + s * k * width * 0.44], 0.07, 0.055, up=np.cross(s, unit(d)), tint=shade(tint, r), c=0.012, ends=(2, 2), side=r.uniform(-0.03, 0.03))
    for i in range(1, int(L / every)): q = a + d * (i * every / L); w = width * (0.5 - 0.06 * i * every / L) + 0.05; p.tube([q - s * w + (0, 0, r.uniform(-0.015, 0.015)), q + s * w + (0, 0, r.uniform(-0.015, 0.015))], r0 * 0.6, 'wood_beam', seg=5, tint=shade(tint, r))
    return p


# ------------------------------------------------------------------ finishing touches
def grime(p, foot=0.0, height=1.1, top=0.75, streak=0.0, seed=3, base=0.0):
    """Paint.A: damp and soot climbing up from the ground, in tongues. Not on cloth, where the channel means sway."""
    mat = {}
    for f, s in zip(p.fm, p.fs): mat.setdefault(s, f)
    for i, V in enumerate(p.V):
        k = mat.get(i, '')
        if k.startswith('cloth') or k in ('glow', 'puddle', 'glass_window'): continue
        n = noise(np.c_[V[:, 0] * 0.9, V[:, 1] * 0.9, V[:, 2] * 0.35], seed); a = np.clip(1 - (V[:, 2] - foot) / (height * (1 + 0.6 * n)), 0, 1) * top; p.W[i] = np.clip(np.maximum(p.W[i], np.maximum(a, base * np.clip(0.5 + n, 0, 1))), 0, 1)
    return p

def place(p, part, side, z, out, turn=0.0, dz=0.0, slide=0.0, **k): p.merge(part, plot(side, z, out, turn, dz, slide), **k); return p

_PATH = smooth_path([(x, 0, z) for x, z in LAY['undercity']['alley']['points']], 40)

def spot(side, z, out):
    """Point beside the alley: side 1 west, -1 east, out = metres from the centre line. three.js x, z and the yaw that faces the alley."""
    i = int(np.argmin(np.abs(_PATH[:, 2] - z))); a, b = _PATH[max(i - 1, 0)], _PATH[min(i + 1, len(_PATH) - 1)]; t = unit(b - a); q = _PATH[i]; return q[0] + t[2] * out * side, z - t[0] * out * side, math.atan2(-t[2] * side, t[0] * side)

def plot(side, z, out, turn=0.0, dz=0.0, slide=0.0):
    """Matrix that stands a house on its plot, front towards the alley. slide moves it to its own right."""
    x, zz, yaw = spot(side, z, out); return mat4((x, -zz, dz), (0, 0, math.degrees(yaw) + turn)) @ mat4((slide, 0, 0))
