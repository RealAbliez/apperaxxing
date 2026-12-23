"""Shared Blender modelling kit for Caelhold. Owned by the lead; every model agent imports it, nobody else edits it.

    import sys; sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
    import kit
    kit.reset()
    p = kit.Part('CAS_WallBay_A', seed=3)
    p.block((1.2, 0.5, 0.6), at=(0, 0, 0), mat='stone_ivory')
    p.build(); kit.finish(); kit.save('blender/castles/wall.blend'); kit.export('castles/wall_bay_a.glb')

Space: Blender, metres, Z up. The FRONT of a part faces -Y. World (x, y, z) in three.js = Blender (x, -z, y).
Run scripts with /opt/kingdom/venv/bin/python (background Blender 5.3, no window).

What every solid gets automatically:
  * a real bevel whose crest is marked in Paint.G, so the shader paints a broken edge light exactly there
  * UVs in METRES, snapped to one painted stone / plank / tile of the texture (patterns.json)
  * a random value per piece in Paint.B (slight value change per stone) and optional tint
finish() adds weighted normals and ray-traced ambient occlusion in Paint.R.
"""
import json, math, os, subprocess, sys, time
import bpy
import bmesh  # must follow bpy
import numba as nb
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PATTERNS = json.load(open(os.path.join(ROOT, 'blender', 'lib', 'patterns.json')))
MATERIALS = list(PATTERNS) + ['glow', 'leaf_canopy', 'leaf_ivy', 'leaf_fern', 'leaf_flower', 'grass', 'water', 'puddle']


# ------------------------------------------------------------------ small maths
def rng(seed): return np.random.default_rng(seed)

def rot(x=0.0, y=0.0, z=0.0):
    """3x3 rotation from degrees, applied x, then y, then z."""
    a, b, c = np.radians([x, y, z]); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    X = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); Y = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]); Z = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    return Z @ Y @ X

def mat4(at=(0, 0, 0), r=(0, 0, 0), s=1.0):
    m = np.eye(4); m[:3, :3] = (rot(*r) if np.ndim(r) == 1 else np.asarray(r)) @ np.diag(np.ones(3) * s); m[:3, 3] = at; return m

def look_along(d, up=(0, 0, 1)):
    """3x3 rotation whose local +X points along d and local +Z is as close to `up` as possible."""
    x = np.asarray(d, float); x = x / np.linalg.norm(x); u = np.asarray(up, float)
    y = np.cross(u, x); n = np.linalg.norm(y)
    if n < 1e-6: y = np.cross([0, 1, 0], x); n = np.linalg.norm(y)
    y /= n; return np.stack([x, y, np.cross(x, y)], 1)

@nb.njit(cache=True)
def _h(x, y, z, s):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.0

@nb.njit(cache=True)
def noise(P, seed=0):
    """Smooth value noise in -1..1 for an (N,3) array."""
    out = np.empty(len(P))
    for i in range(len(P)):
        x, y, z = P[i]; X, Y, Z = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); u, v, w = x - X, y - Y, z - Z
        u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); s = 0.0
        for a in range(2):
            for b in range(2):
                for c in range(2): s += _h(X + a, Y + b, Z + c, seed) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
        out[i] = s * 2 - 1
    return out

def smooth_path(pts, n=8, closed=False):
    """Catmull-Rom through points -> (M,3) array, n samples per span."""
    p = np.asarray(pts, float); m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for k in range(n):
            t = k / n; out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1])
    return np.array(out)

def resample(pts, step, closed=False):
    """Evenly spaced points along a polyline."""
    p = np.asarray(pts, float); q = np.vstack([p, p[:1]]) if closed else p
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(1, int(round(d[-1] / step))); t = np.linspace(0, d[-1], n + 1)
    r = np.stack([np.interp(t, d, q[:, k]) for k in range(q.shape[1])], 1); return r[:-1] if closed else r

def pointed_arch(width, rise, n=10, fat=0.12):
    """Half-width/height curve of a slightly fat pointed arch: (2n+1, 2) points from the left spring to the right spring, spring line at 0."""
    h = width / 2; R = (h * h + rise * rise) / (2 * h); a1 = math.atan2(rise, R - h); L = []
    for i in range(n + 1):
        a = a1 * i / n; x = -h + R - R * math.cos(a); y = R * math.sin(a); k = 1 + fat * math.sin(math.pi * i / n); L.append((x * k if x < 0 else x, y))
    L = np.array(L); L[-1, 0] = 0; return np.vstack([L, (L[:-1] * [-1, 1])[::-1]])

def round_profile(pts, r=0.03, seg=2, closed=False, skip=()):
    """Bevel the corners of a 2D profile. Returns (points, crest mask 0..1). skip = corner indices to leave sharp."""
    p = np.asarray(pts, float); n = len(p); out, crest = [], []
    for i in range(n):
        if not closed and i in (0, n - 1): out.append(p[i]); crest.append(0.0); continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if i in skip or lu < 1e-6 or lv < 1e-6: out.append(b); crest.append(0.0); continue
        u /= lu; v /= lv; k = min(r, lu * 0.45, lv * 0.45); turn = u[0] * v[1] - u[1] * v[0]
        if abs(turn) < 0.12: out.append(b); crest.append(0.0); continue
        for s in range(seg + 1):
            t = s / seg; q = (1 - t) ** 2 * (b + u * k) + 2 * t * (1 - t) * b + t * t * (b + v * k); out.append(q); crest.append(math.sin(math.pi * t) if turn < 0 else 0.0)
    return np.array(out), np.array(crest)


# ------------------------------------------------------------------ texture cells
_ROWS = {}

def _rows(mat, C):
    """Courses of a painted pattern: [(y, height, [(x, width), ...])] from bottom to top."""
    if mat not in _ROWS:
        ys = sorted({round(c[1], 4) for c in C.tolist()}); _ROWS[mat] = [(y, max(c[3] for c in C.tolist() if round(c[1], 4) == y), sorted((c[0], c[2]) for c in C.tolist() if round(c[1], 4) == y)) for y in ys]
    return _ROWS[mat]

def _fit(sizes, want, r, near=1.3):
    """Start index and scale-friendly total of consecutive cells that cover `want` metres. A face smaller than a cell gets a piece from its inside."""
    n = len(sizes); best = (9e9, 0, 0.0, 0.0)
    for i in range(n):
        total = 0.0
        for k in range(1, 40):
            total += sizes[(i + k - 1) % n]; e = abs(math.log(total / want)) + 0.05 * (k - 1) + r.uniform(0, 0.14)
            if e < best[0]: best = (e, i, 0.0, total)
            if total > want * 1.5: break
    _, i, off, total = best
    if total > want * near: cut = min(total, want * 1.15); off = (total - cut) * r.uniform(0.25, 0.75); total = cut
    return i, off, total

def cell_rect(mat, w, h, r, single=False):
    """UV rectangle in metres (x, y, w, h) for a w x h face: one painted cell where one fits, several whole cells on a big face, the inside of a cell on a
    small one. So paint is never stretched much, and painted joints still meet the edges.
    single: always one painted stone, enlarged if it must be (for loose stones, which have no joints)."""
    pat = PATTERNS.get(mat); w, h = max(w, 1e-3), max(h, 1e-3)
    if not pat or not pat['cells'] or pat['fit'] == 'free': s = pat['size'] if pat else 1.0; return (r.uniform(0, s), r.uniform(0, s), w, h)
    if single and pat['fit'] == 'block':
        C = np.array(pat['cells']); sx, sy = w / C[:, 2], h / C[:, 3]; cost = np.abs(np.log(sx / sy)) + 0.5 * np.maximum(np.log(np.sqrt(sx * sy)), 0) + r.uniform(0, 0.12, len(C))
        x, y, cw, ch = C[int(np.argmin(cost))]; ww, hh = min(cw, w * 1.1), min(ch, h * 1.1); return (x + (cw - ww) * r.uniform(0.3, 0.7), y + (ch - hh) * r.uniform(0.3, 0.7), ww, hh)
    R = _rows(mat, np.array(pat['cells'])); i, oy, hh = _fit([q[1] for q in R], h, r); y, _, cells = R[i]
    if pat['fit'] == 'row': c = cells[r.integers(len(cells))]; return (c[0] + r.uniform(0, c[1]), y + oy, w, hh)
    j, ox, ww = _fit([c[1] for c in cells], w, r); return (cells[j][0] + ox, y + oy, ww, hh)


# ------------------------------------------------------------------ Part
class Part:
    """Collects solids and becomes one Blender object. Build kits from Parts, then merge() them into assemblies."""

    def __init__(self, name, seed=0):
        self.name, self.r = name, rng(seed + 1000 * (sum(map(ord, name)) % 997)); self.V, self.F, self.UV, self.E, self.W, self.T = [], [], [], [], [], []
        self.fm, self.fr, self.ft, self.fs = [], [], [], []; self.nv = 0; self.ns = 0; self.sockets, self.colliders = [], []

    # ---- low level: everything ends up here
    def mesh(self, verts, faces, mat, uv, edge=None, tint=(1, 1, 1), rnd=None, wear=0.0, m=None, vtint=None):
        """verts (N,3); faces: list of index tuples (counter-clockwise seen from outside); uv: one (u,v) per face corner, in metres.
        rnd and tint may also be one value per face; vtint is an extra colour factor per vertex (rust runs, moss, soot)."""
        assert mat in MATERIALS, f'unknown material {mat}'
        v = np.asarray(verts, float)
        if m is not None: v = v @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
        flip = m is not None and np.linalg.det(np.asarray(m)[:3, :3]) < 0
        k = 0; uv = np.asarray(uv, float); rnd = np.broadcast_to(self.r.random() if rnd is None else rnd, (len(faces),)); tint = [tuple(t) for t in tint] if np.ndim(tint) == 2 else [tint] * len(faces)
        for f, rn, ti in zip(faces, rnd, tint):
            c = uv[k:k + len(f)]; k += len(f); f = tuple(int(i) + self.nv for i in f)
            self.F.append(f[::-1] if flip else f); self.UV.append(c[::-1] if flip else c); self.fm.append(mat); self.fr.append(rn); self.ft.append(ti); self.fs.append(self.ns)
        assert k == len(uv), 'need one uv per face corner'
        self.V.append(v); self.E.append(np.zeros(len(v)) if edge is None else np.asarray(edge, float)); self.W.append(np.full(len(v), wear) if np.ndim(wear) == 0 else np.asarray(wear, float))
        self.T.append(np.ones((len(v), 3)) if vtint is None else np.asarray(vtint, float)); self.nv += len(v); self.ns += 1; return self

    def solid(self, corners, faces, mat, bevel=0.05, seg=2, grain=None, m=None, tint=(1, 1, 1), rnd=None, wear=0.0, sharp=25.0, uv=None, skip_faces=(), single=False):
        """Any convex or concave solid with bevelled edges. `corners` are local coordinates; UVs come from that local space, `m` places it.
        single=True for a loose stone: every side shows one painted stone without joints."""
        bm = bmesh.new(); vs = [bm.verts.new(c) for c in np.asarray(corners, float)]
        for f in faces: bm.faces.new([vs[i] for i in f])
        bm.normal_update()
        lay = bm.faces.layers.int.new('orig')
        for i, f in enumerate(bm.faces): f[lay] = i + 1
        if skip_faces: bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] - 1 in skip_faces], context='FACES_ONLY')
        E = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp)]
        new = set()
        if bevel > 0 and E:
            res = bmesh.ops.bevel(bm, geom=E, offset=bevel, offset_type='OFFSET', segments=seg, profile=0.62, affect='EDGES', clamp_overlap=True, material=-1)
            new = set(res['faces'])
        bm.normal_update(); bm.verts.index_update()
        co = np.array([v.co for v in bm.verts]); crest = np.array([1.0 if v.link_faces and all(f in new for f in v.link_faces) else 0.0 for v in bm.verts])
        F, U = [], []; lo, hi = np.asarray(corners).min(0), np.asarray(corners).max(0); size = np.maximum(hi - lo, 1e-4)
        g = int(np.argmax(size)) if grain is None else 'xyz'.index(grain); rects = {}; courses = grain is None and PATTERNS.get(mat, {}).get('fit') == 'block'  # masonry courses stay level
        for f in bm.faces:
            idx = [v.index for v in f.verts]; F.append(idx); n = np.abs(np.array(f.normal) / np.array([1, 1, 1])); ax = int(np.argmax(n))
            if uv is not None: U += [uv(co[i], f.normal) for i in idx]; continue
            ua = (g if ax != g else (g + 1) % 3) if not courses else 1 - ax if ax < 2 else int(size[1] > size[0]); va = 3 - ax - ua; s = 1 if f.normal[ax] >= 0 else 0
            if (ax, s) not in rects: rects[(ax, s)] = cell_rect(mat, size[ua], size[va], self.r, single)
            x, y, w, h = rects[(ax, s)]; U += [(x + (co[i][ua] - lo[ua]) / size[ua] * w, y + (co[i][va] - lo[va]) / size[va] * h) for i in idx]
        bm.free(); return self.mesh(co, F, mat, U, crest, tint, rnd, wear, m)

    # ---- everyday solids
    BOX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def hexa(self, c8, mat, **k):
        """Solid from 8 corners: bottom ring counter-clockwise seen from above, then the top ring in the same order."""
        c8 = np.asarray(c8, float); return self.solid(c8, self.BOX, mat, **k)

    def block(self, size, at=(0, 0, 0), r=(0, 0, 0), mat='stone_ivory', bevel=0.05, jitter=0.015, taper=(1.0, 1.0), anchor='base', m=None, **k):
        """Box with bevelled, slightly uneven corners. at = centre of the base (or anchor='center'). taper = top size / bottom size in x and y."""
        x, y, z = np.asarray(size, float) / 2; z0, z1 = (0, 2 * z) if anchor == 'base' else (-z, z); tx, ty = taper
        c = np.array([(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0), (-x * tx, -y * ty, z1), (x * tx, -y * ty, z1), (x * tx, y * ty, z1), (-x * tx, y * ty, z1)])
        c += self.r.uniform(-1, 1, c.shape) * np.minimum(jitter, np.array([x, y, z]) * 0.25); q = mat4(at, r); return self.hexa(c, mat, bevel=min(bevel, x * 0.6, y * 0.6, z * 0.6), m=q if m is None else np.asarray(m) @ q, **k)

    def plank(self, a, b, width, thick, mat='wood_plank', up=(0, 0, 1), bevel=0.015, bow=0.0, **k):
        """Board or beam from point a to point b. width is measured sideways, thick along `up`. The paint's grain runs along it."""
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); m = np.eye(4); m[:3, :3] = look_along(b - a, up); m[:3, 3] = (a + b) / 2
        if not bow: return self.block((L, width, thick), mat=mat, bevel=bevel, anchor='center', grain='x', m=m, **k)
        n = max(3, int(L / 0.8) + 1); X = np.linspace(-L / 2, L / 2, n); P = np.stack([X, np.zeros(n), bow * (1 - (2 * X / L) ** 2)], 1)
        w, t = width / 2, thick / 2; return self.sweep([(-w, -t), (w, -t), (w, t), (-w, t)], P @ m[:3, :3].T + m[:3, 3], mat, bevel=bevel, closed_profile=True, caps=True, up=up, **k)

    def prism(self, poly, depth, mat, at=(0, 0, 0), r=(0, 0, 0), bevel=0.04, m=None, **k):
        """2D outline in the local XZ plane (counter-clockwise seen from the front, -Y), extruded back along +Y by depth."""
        p = np.asarray(poly, float); n = len(p); c = np.vstack([np.c_[p[:, 0], np.zeros(n), p[:, 1]], np.c_[p[:, 0], np.full(n, depth), p[:, 1]]])
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n)]; q = mat4(at, r)
        return self.solid(c, F, mat, bevel=bevel, m=q if m is None else np.asarray(m) @ q, **k)

    def lathe(self, profile, at=(0, 0, 0), mat='stone_ivory', seg=24, bevel=0.04, arc=(0, 360), r=(0, 0, 0), wobble=0.0, uref=None, m=None, vflip=False, **k):
        """Turn a (radius, height) profile, listed from bottom to top, around Z. U runs around in metres (at radius uref), V up along the profile."""
        P, crest = round_profile(profile, bevel) if bevel else (np.asarray(profile, float), np.zeros(len(profile))); full = abs(arc[1] - arc[0]) >= 359.9; n = seg if full else seg + 1; ns = len(P)
        A = np.radians(np.linspace(arc[0], arc[1], seg + 1))[:n]; rr = np.repeat(P[:, :1], n, 1)
        if wobble: rr = rr * (1 + wobble * noise(np.stack([np.cos(A) * 1.3 * np.ones((ns, 1)), np.sin(A) * 1.3 * np.ones((ns, 1)), np.repeat(P[:, 1:] * 0.35, n, 1)], -1).reshape(-1, 3), int(self.r.integers(1e6))).reshape(ns, n))
        V = np.stack([rr * np.cos(A), rr * np.sin(A), np.repeat(P[:, 1:], n, 1)], -1).reshape(-1, 3); s = PATTERNS.get(mat, {'size': 1})['size']
        ref = np.max(np.abs(P[:, 0])) * 0.85 if uref is None else uref; tot = max(s, round(abs(math.radians(arc[1] - arc[0])) * ref / s) * s) if full else abs(math.radians(arc[1] - arc[0])) * ref
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = d[-1] - d if vflip else d; u0, v0 = self.r.uniform(0, s), 0.0; F, U = [], []
        for i in range(ns - 1):
            for j in range(seg):
                a, b = i * n + j, i * n + (j + 1) % n; c, e = a + n, b + n; ua, ub = u0 + tot * j / seg, u0 + tot * (j + 1) / seg; q = [(a, (ua, d[i])), (b, (ub, d[i])), (e, (ub, d[i + 1])), (c, (ua, d[i + 1]))]
                if abs(P[i, 0]) < 1e-5: q = [q[0], q[2], q[3]]
                elif abs(P[i + 1, 0]) < 1e-5: q = [q[0], q[1], q[2]]
                F.append(tuple(x[0] for x in q)); U += [x[1] for x in q]
        w = mat4(at, r); return self.mesh(V, F, mat, U, np.repeat(crest, n), m=w if m is None else np.asarray(m) @ w, **k)

    def sweep(self, profile, path, mat, bevel=0.03, up=(0, 0, 1), closed_profile=False, closed_path=False, caps=False, scale=None, twist=None, uv_rand=True, vfit=None, **k):
        """Drag a 2D profile (x = right of travel, y = up) along a 3D path: mouldings, rails, gutters, beams. U = metres along the path, V = metres across.
        vfit=(v0, v1) squeezes V into that range, e.g. (0, 1) for stone_frieze."""
        P = np.asarray(path, float); n = len(P); pr, crest = round_profile(profile, bevel, closed=closed_profile) if bevel else (np.asarray(profile, float), np.zeros(len(profile))); k2 = len(pr)
        T = np.zeros_like(P); T[1:-1] = P[2:] - P[:-2]; T[0], T[-1] = (P[1] - P[-1], P[0] - P[-2]) if closed_path else (P[1] - P[0], P[-1] - P[-2]); T /= np.linalg.norm(T, axis=1)[:, None]; V = []
        for i in range(n):
            M = look_along(T[i], up); right, upv = -M[:, 1], M[:, 2]
            if twist is not None: a = twist[i]; right, upv = right * math.cos(a) + upv * math.sin(a), upv * math.cos(a) - right * math.sin(a)
            mit = 1.0
            if 0 < i < n - 1 or closed_path: q = P[i] - P[i - 1]; q = q / np.linalg.norm(q); mit = 1 / max(0.45, abs(q @ T[i]))
            sc = 1.0 if scale is None else scale[i]; V.append(P[i] + np.outer(pr[:, 0] * sc * mit, right) + np.outer(pr[:, 1] * sc, upv))
        V = np.vstack(V); s = PATTERNS.get(mat, {'size': 1})['size']; du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed_path else P, axis=0), axis=1))]
        q = np.vstack([pr, pr[:1]]) if closed_profile else pr; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        if vfit: dv = vfit[0] + dv / dv[-1] * (vfit[1] - vfit[0]); u0, v0 = (self.r.uniform(0, s) if uv_rand else 0), 0
        elif PATTERNS.get(mat, {}).get('fit') == 'row': C = PATTERNS[mat]['cells']; c = C[self.r.integers(len(C))]; per = dv[-1] / max(1, round(dv[-1] / c[3])) ; dv = dv / per * c[3]; u0, v0 = self.r.uniform(0, s), c[1]
        else: u0, v0 = (self.r.uniform(0, s), self.r.uniform(0, s)) if uv_rand else (0, 0)
        F, U = [], []; m2 = k2 if closed_profile else k2 - 1
        for i in range(n if closed_path else n - 1):
            for j in range(m2):
                a, b = i * k2 + j, i * k2 + (j + 1) % k2; i2 = (i + 1) % n; c, e = i2 * k2 + j, i2 * k2 + (j + 1) % k2
                F.append((a, c, e, b)); U += [(u0 + du[i], v0 + dv[j]), (u0 + du[i + 1], v0 + dv[j]), (u0 + du[i + 1], v0 + dv[j + 1]), (u0 + du[i], v0 + dv[j + 1])]
        E = np.tile(crest, n)
        if caps and closed_profile and not closed_path:
            for base, rev in ((0, False), ((n - 1) * k2, True)):
                idx = list(range(base, base + k2)); idx = idx if rev else idx[::-1]; F.append(tuple(idx)); U += [(u0 + pr[i - base, 0], v0 + pr[i - base, 1]) for i in idx]
            F = F
        return self.mesh(V, F, mat, U, E, **k)

    def tube(self, path, radius, mat, seg=10, caps=True, uv_scale=1.0, **k):
        """Round bar, pipe, rope, root or branch. radius: number or one per path point. V runs along it for bark, U for everything else."""
        P = np.asarray(path, float); n = len(P); R = np.full(n, radius) if np.ndim(radius) == 0 else np.asarray(radius, float)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = look_along(T[0])[:, 1]; V = []; A = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        for i in range(n):
            N = N - T[i] * (N @ T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N); V.append(P[i] + R[i] * (np.outer(np.cos(A), N) + np.outer(np.sin(A), B)))
        V = np.vstack(V); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] * uv_scale; s = PATTERNS.get(mat, {'size': 1})['size']; circ = 2 * math.pi * float(np.mean(R)); circ = max(1, round(circ / (s / 2))) * s / 2 if circ > s / 4 else circ; u0, v0 = self.r.uniform(0, s, 2); F, U = [], []
        def tc(a, l): return (u0 + a, v0 + l) if mat == 'bark' else (u0 + l, v0 + a)
        for i in range(n - 1):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg; F.append((a, b, b + seg, a + seg)); U += [tc(circ * j / seg, d[i]), tc(circ * (j + 1) / seg, d[i]), tc(circ * (j + 1) / seg, d[i + 1]), tc(circ * j / seg, d[i + 1])]
        if caps:
            for base, rev in ((0, True), ((n - 1) * seg, False)):
                idx = list(range(base, base + seg)); F.append(tuple(idx[::-1] if rev else idx)); U += [(u0 + 0.1 * math.cos(A[i - base]), v0 + 0.1 * math.sin(A[i - base])) for i in F[-1]]
        return self.mesh(V, F, mat, U, **k)

    def blob(self, radius, at=(0, 0, 0), mat='rock_cliff', scale=(1, 1, 1), noise_amp=0.12, freq=1.2, sub=2, flat=0, r=(0, 0, 0), bevel=0.0, m=None, **k):
        """Lumpy ball: bushes, sacks, boulders. flat > 0 cuts that many random planes into it for chunky facets."""
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); v = np.array([x.co for x in bm.verts]); F = [tuple(x.index for x in f.verts) for f in bm.faces]; bm.free()
        v *= (1 + noise_amp * noise(v * freq + self.r.uniform(0, 99, 3), int(self.r.integers(1e6))))[:, None]
        for _ in range(flat): d = self.r.normal(size=3); d /= np.linalg.norm(d); h = self.r.uniform(0.62, 0.88); o = v @ d - h; v -= np.outer(np.maximum(o, 0) * 0.92, d)
        v = v * radius * np.asarray(scale); U = []
        for f in F: n = np.abs(np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])); a = int(np.argmax(n)); U += [tuple(np.delete(v[i], a)) for i in f]
        q = mat4(at, r); return self.mesh(v, F, mat, U, m=q if m is None else np.asarray(m) @ q, **k)

    def field(self, surf, u, v, mat='stone_ivory', step=(1.0, 1.0), relief=0.10, depth=(0.03, 0.08), bevel=0.035, skip=None, wander=0.012, uv0=(0.0, 0.0), **k):
        """A wall. surf(U, V, D) maps metres along, metres up and metres OUT to (N,3) points, so it can be flat, curved or tapered.
        The base is a gently uneven grid; `relief` (0..1) of the painted stones stand proud of it as real bevelled blocks, exactly on their painting.
        skip(u, v, w, h) -> True keeps a cell clear (windows, doors). uv0 shifts the painting. Seen from outside, u runs to the right."""
        (u0, u1), (v0, v1) = u, v; nu, nv = max(1, int(round((u1 - u0) / step[0]))), max(1, int(round((v1 - v0) / step[1]))); X, Y = np.meshgrid(np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1)); x, y = X.ravel(), Y.ravel()
        d = noise(np.asarray(surf(x, y, np.zeros_like(x))) * 0.55 + 7.3, int(self.r.integers(1e6))) * wander; V = np.asarray(surf(x, y, d)); w = nu + 1; F, U = [], []
        for j in range(nv):
            for i in range(nu):
                a = j * w + i; q = (a, a + 1, a + w + 1, a + w); F.append(q); U += [(x[t] + uv0[0], y[t] + uv0[1]) for t in q]
        self.mesh(V, F, mat, U, **k); pat = PATTERNS.get(mat)
        if relief <= 0 or not pat or pat['fit'] != 'block': return self
        s = pat['size']; g = 0.012
        for cx, cy, cw, ch in pat['cells']:
            for iu in range(math.floor((u0 + uv0[0] - cx) / s) - 1, math.ceil((u1 + uv0[0] - cx) / s) + 1):
                for iv in range(math.floor((v0 + uv0[1] - cy) / s) - 1, math.ceil((v1 + uv0[1] - cy) / s) + 1):
                    a, b = cx + iu * s - uv0[0], cy + iv * s - uv0[1]
                    if a < u0 or a + cw > u1 or b < v0 or b + ch > v1 or self.r.random() > relief or (skip and skip(a, b, cw, ch)): continue
                    h = self.r.uniform(*depth); nx = max(1, int(cw / 0.6)); c = []; e = min(bevel, h * 0.8); xs = np.linspace(a + g, a + cw - g, nx + 1)
                    lo, hi = b + g, b + ch - g; tilt = self.r.uniform(-0.3, 0.3) * h
                    top = [surf(np.array([p]), np.array([q]), np.array([h + (tilt if q == hi else -tilt)]))[0] for q in (lo, hi) for p in xs]; bot = [surf(np.array([p]), np.array([q]), np.array([-0.05]))[0] for q in (lo, hi) for p in xs]
                    c = np.array(top + bot); n = nx + 1; Fb = [tuple(range(n)) + tuple(range(2 * n - 1, n - 1, -1))]; N = 2 * n
                    Fb += [(i + 1, i, i + N, i + 1 + N) for i in range(nx)] + [(n + i, n + i + 1, n + i + 1 + N, n + i + N) for i in range(nx)] + [(0, n, n + N, N), (2 * n - 1, n - 1, n - 1 + N, 2 * n - 1 + N)]
                    P = c.copy(); puv = np.array([(p + uv0[0], q + uv0[1]) for q in (lo, hi) for p in xs] * 2)
                    def uvf(co, nrm, P=P, puv=puv): d2 = np.sum((P - np.array(co)) ** 2, 1); o = np.argsort(d2)[:3]; ww = 1 / (d2[o] + 1e-6); return tuple((puv[o] * ww[:, None]).sum(0) / ww.sum())
                    self.solid(c, Fb, mat, bevel=e, uv=uvf if nx > 1 else self._quad_uv(c, n, puv), **k)
        return self

    @staticmethod
    def _quad_uv(c, n, puv):
        o, ex, ey = c[0], c[n - 1] - c[0], c[n] - c[0]; lx, ly = ex @ ex, ey @ ey; a, bx, by = puv[0], puv[n - 1] - puv[0], puv[n] - puv[0]
        return lambda co, nrm: tuple(a + bx * float(np.clip((np.array(co) - o) @ ex / lx, 0, 1)) + by * float(np.clip((np.array(co) - o) @ ey / ly, 0, 1)))

    def voussoirs(self, curve, thick, depth, mat='stone_trim', y=0.0, bevel=0.04, gap=0.012, size=0.6, key=1.35, m=None, **k):
        """Wedge stones along a 2D curve in the XZ plane (e.g. pointed_arch). thick = radial size, depth along +Y starting at y. The keystone is `key` times bigger."""
        C = resample(np.asarray(curve, float), size); n = len(C) - 1; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); mid = n // 2 if n % 2 else -1
        for i in range(n):
            f = key if i == mid else 1 + self.r.uniform(-0.04, 0.08); a, b = C[i] + T[i] * gap / 2, C[i + 1] - T[i + 1] * gap / 2; t = thick * f; y0 = y - (0.06 if i == mid else self.r.uniform(0, 0.025))
            q = [a, b, b + N[i + 1] * t, a + N[i] * t]; c = [(p[0], y0, p[1]) for p in q] + [(p[0], y + depth, p[1]) for p in q]
            self.solid(c, [(0, 1, 2, 3), (7, 6, 5, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)], mat, bevel=bevel, m=m, **k)
        return self

    # ---- assembling
    def merge(self, other, m=None, tint=None, vary=True):
        """Copy another Part into this one. `vary` gives each copy new per-stone values so repeats are not obvious. Sockets and colliders come along."""
        M = np.eye(4) if m is None else np.asarray(m, float); flip = np.linalg.det(M[:3, :3]) < 0; shift = self.r.random() if vary else 0.0
        self.V += [v @ M[:3, :3].T + M[:3, 3] for v in other.V]; self.E += other.E; self.W += other.W; self.T += other.T
        self.F += [tuple(i + self.nv for i in (f[::-1] if flip else f)) for f in other.F]; self.UV += [c[::-1] if flip else c for c in other.UV]; self.fm += other.fm
        self.fr += [(x + shift) % 1.0 for x in other.fr]; self.ft += other.ft if tint is None else [tuple(np.array(t) * tint) for t in other.ft]; self.fs += [s + self.ns for s in other.fs]
        self.nv += other.nv; self.ns += other.ns; self.sockets += [(n, M @ s, e) for n, s, e in other.sockets]; self.colliders += [(n, v @ M[:3, :3].T + M[:3, 3], f) for n, v, f in other.colliders]; return self

    def deform(self, fn):
        """fn((N,3)) -> (N,3), applied to everything so far, including sockets and colliders. Neighbours move together, so no gaps open."""
        self.V = [np.asarray(fn(v)) for v in self.V]
        self.sockets = [(n, np.vstack([np.c_[s[:3, :3], fn(s[None, :3, 3])[0]], [0, 0, 0, 1]]), e) for n, s, e in self.sockets]; self.colliders = [(n, np.asarray(fn(v)), f) for n, v, f in self.colliders]; return self

    def wobble(self, amp=0.04, scale=5.0, seed=None):
        """Gentle, coherent unevenness: nothing stays perfectly straight, nothing comes apart."""
        s = int(self.r.integers(1e6)) if seed is None else seed; return self.deform(lambda v: v + amp * np.stack([noise(v / scale, s), noise(v / scale + 31.7, s + 1), noise(v / scale + 77.1, s + 2)], 1))

    def lean(self, degrees, toward=(1, 0), base=0.0, curve=1.0):
        """Lean the whole part towards an (x, y) direction, starting at height `base`. curve > 1 bends more near the top."""
        d = np.asarray(toward, float); d /= np.linalg.norm(d); t = math.tan(math.radians(degrees)); H = max(1e-3, max(v[:, 2].max() for v in self.V) - base)
        def f(v): h = np.maximum(v[:, 2] - base, 0) / H; q = v.copy(); q[:, :2] += np.outer(h ** curve * H * t, d); return q
        return self.deform(f)

    def socket(self, name, at, r=(0, 0, 0), scale=1.0, **extras):
        """name = SKT_<kind>_<detail>_<nn>. Local -Y is 'forward', local +Z is 'up'."""
        self.sockets.append((name, mat4(at, r, scale), extras)); return self

    def collider(self, name, size, at=(0, 0, 0), r=(0, 0, 0)):
        """Invisible box the player bumps into. at = centre of the base."""
        x, y, z = np.asarray(size, float) / 2; v = np.array([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, 2 * z), (x, -y, 2 * z), (x, y, 2 * z), (-x, y, 2 * z)]); M = mat4(at, r)
        self.colliders.append((name if name.startswith('COL_') else 'COL_' + name, v @ M[:3, :3].T + M[:3, 3], self.BOX)); return self

    def collider_mesh(self, name, verts, faces): self.colliders.append((name if name.startswith('COL_') else 'COL_' + name, np.asarray(verts, float), [tuple(f) for f in faces])); return self

    @property
    def tris(self): return sum(len(f) - 2 for f in self.F)

    def build(self, collection=None):
        """Create the Blender object (plus sockets and colliders). Call kit.finish() once after building everything."""
        if not self.F and not self.sockets and not self.colliders: return None
        col = collection or bpy.context.scene.collection; obj = None
        if self.F:
            V = np.vstack(self.V); me = bpy.data.meshes.new(self.name); L = np.concatenate([np.asarray(f, np.int32) for f in self.F]); n = np.array([len(f) for f in self.F], np.int32); st = np.r_[0, np.cumsum(n)[:-1]].astype(np.int32)
            me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start', st)
            names = sorted(set(self.fm)); [me.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)) for x in names]; look = {x: i for i, x in enumerate(names)}
            me.polygons.foreach_set('material_index', np.array([look[x] for x in self.fm], np.int32)); me.update(calc_edges=True)
            uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.vstack(self.UV).astype(np.float32).ravel())
            fi = np.repeat(np.arange(len(n)), n); E, W = np.concatenate(self.E), np.concatenate(self.W); fr = np.array(self.fr); ft = np.array(self.ft, float)
            paint = np.c_[np.ones(len(L)), E[L], fr[fi], W[L]]; tint = np.c_[ft[fi] * np.vstack(self.T)[L], np.ones(len(L))]
            for nm, a in (('Paint', paint), ('Tint', tint)): me.color_attributes.new(nm, 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', a.astype(np.float32).ravel())
            me.color_attributes.active_color_index = 0; at = me.attributes.new('solid', 'INT', 'FACE'); at.data.foreach_set('value', np.array(self.fs, np.int32))
            obj = bpy.data.objects.new(self.name, me); col.objects.link(obj)
        for nm, M, ex in self.sockets:
            e = bpy.data.objects.new(nm, None); e.empty_display_size = 0.3; e.matrix_world = Matrix(M.tolist()); col.objects.link(e)
            for a, b in ex.items(): e[a] = b
        for nm, v, f in self.colliders: me = bpy.data.meshes.new(nm); me.from_pydata(v.tolist(), [], f); o = bpy.data.objects.new(nm, me); o.display_type = 'WIRE'; col.objects.link(o)
        return obj


# ------------------------------------------------------------------ finishing
@nb.njit(cache=True)
def _corner_normals(L, st, n, FN, A, nv, cosang):
    cnt = np.zeros(nv + 1, np.int64)
    for l in L: cnt[l + 1] += 1
    off = np.cumsum(cnt); fill = off.copy(); by = np.empty(len(L), np.int64)
    for f in range(len(n)):
        for k in range(st[f], st[f] + n[f]): v = L[k]; by[fill[v]] = f; fill[v] += 1
    out = np.empty((len(L), 3))
    for f in range(len(n)):
        for k in range(st[f], st[f] + n[f]):
            v = L[k]; x = y = z = 0.0
            for q in range(off[v], off[v + 1]):
                g = by[q]
                if FN[f, 0] * FN[g, 0] + FN[f, 1] * FN[g, 1] + FN[f, 2] * FN[g, 2] >= cosang: x += FN[g, 0] * A[g]; y += FN[g, 1] * A[g]; z += FN[g, 2] * A[g]
            s = math.sqrt(x * x + y * y + z * z) + 1e-12; out[k, 0], out[k, 1], out[k, 2] = x / s, y / s, z / s
    return out

def _arrays(o):
    me = o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); M = np.array(o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]
    L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', st); n = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', n); return V, L, st, n

def _tris(L, st, n):
    m = int(n.max()) if len(n) else 3; T = []
    for k in range(1, m - 1): s = n > k + 1; T.append(np.stack([L[st[s]], L[st[s] + k], L[st[s] + k + 1]], 1))
    return np.vstack(T)

def finish(objects=None, smooth=48.0, ao=True, rays=56, dist=5.0, ground=None, strength=1.0, occluders=()):
    """Weighted normals, then ray-traced ambient occlusion between ALL given objects. ground = height of an occluding floor plane (or None)."""
    t0 = time.time(); objs = [o for o in (objects or bpy.context.scene.objects) if o.type == 'MESH' and not o.name.startswith('COL_')]; data = []
    for o in objs:
        me = o.data; V, L, st, n = _arrays(o); P = V[L]; nx = np.where(np.arange(len(L)) + 1 < np.repeat(st + n, n), np.arange(len(L)) + 1, np.repeat(st, n)); cr = np.cross(P, P[nx]); FN = np.add.reduceat(cr, st, axis=0); A = np.linalg.norm(FN, axis=1); FN = FN / (A[:, None] + 1e-12)
        CN = _corner_normals(L, st, n, FN, A, len(V), math.cos(math.radians(smooth))); R = np.array(o.matrix_world)[:3, :3]; loc = CN @ np.linalg.inv(R).T if not np.allclose(R, np.eye(3)) else CN; loc = (R.T @ CN.T).T; loc /= np.linalg.norm(loc, axis=1)[:, None] + 1e-12
        me.polygons.foreach_set('use_smooth', np.ones(len(n), bool)); me.normals_split_custom_set(loc.astype(np.float32).tolist()); data.append((o, V, L, st, n, CN))
    if ao and data:
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        sc = EmbreeScene(); tri = [V[_tris(L, st, n)] for _, V, L, st, n, _ in data]
        for o in occluders: V, L, st, n = _arrays(o); tri.append(V[_tris(L, st, n)])
        if ground is not None: g = 2000.0; tri.append(np.array([[(-g, -g, ground), (g, -g, ground), (g, g, ground)], [(-g, -g, ground), (g, g, ground), (-g, g, ground)]], float))
        TriangleMesh(sc, np.concatenate(tri).astype(np.float32)); k = np.arange(rays) + 0.5; ph = k * 2.399963; ct = np.sqrt(1 - k / rays); s = np.sqrt(k / rays); D0 = np.stack([s * np.cos(ph), s * np.sin(ph), ct], 1)
        for o, V, L, st, n, CN in data:
            VN = np.zeros_like(V); np.add.at(VN, L, CN); VN /= np.linalg.norm(VN, axis=1)[:, None] + 1e-12; T = np.cross(VN, np.where(np.abs(VN[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; B = np.cross(VN, T); occ = np.zeros(len(V)); spin = rng(1).uniform(0, 6.283, len(V))
            for a in range(0, len(V), 20000):
                q = slice(a, a + 20000); m = len(V[q]); c, s_ = np.cos(spin[q])[:, None], np.sin(spin[q])[:, None]; dx, dy = D0[:, 0] * c - D0[:, 1] * s_, D0[:, 0] * s_ + D0[:, 1] * c
                d = dx[..., None] * T[q][:, None] + dy[..., None] * B[q][:, None] + D0[:, 2][None, :, None] * VN[q][:, None]; org = np.repeat(V[q] + VN[q] * 0.025, rays, 0)
                h = sc.run(org.astype(np.float32), d.reshape(-1, 3).astype(np.float32), query='DISTANCE').reshape(m, rays); occ[q] = np.mean(np.clip(1 - h / dist, 0, 1) ** 0.7, 1)
            val = np.clip(1 - occ * 1.25 * strength, 0.06, 1); at = o.data.color_attributes['Paint'].data; c = np.empty(len(L) * 4, np.float32); at.foreach_get('color', c); c = c.reshape(-1, 4); c[:, 0] = val[L]; at.foreach_set('color', c.ravel())
    print(f'[kit] finish: {len(data)} objects, {sum(len(_tris(d[2], d[3], d[4])) for d in data):,} tris, {time.time() - t0:.1f}s')


def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)

def save(path):
    """Keep the .blend source next to the script: blender/<agent>/<name>.blend"""
    path = path if os.path.isabs(path) else os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)

def export(path, pack=True):
    """Everything in the scene -> .build/<path> -> tools/pack.mjs -> public/assets/<path>"""
    raw = os.path.join(ROOT, '.build', path); out = os.path.join(ROOT, 'public', 'assets', path); os.makedirs(os.path.dirname(raw), exist_ok=True); os.makedirs(os.path.dirname(out), exist_ok=True)
    import logging; logging.disable(logging.INFO)
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_extras=True, export_normals=True, export_apply=False)
    if pack: subprocess.run(['node', os.path.join(ROOT, 'tools', 'pack.mjs'), raw, out], check=True)
    return out
