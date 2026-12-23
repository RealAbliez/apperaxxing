"""Sculpting with distance fields, for everything carved or grown: cliffs, statues, trunks. Owned by the lead; import it, do not edit it.

    import kit, sculpt
    s = sculpt.Sculpt((-4, -4, -1), (4, 4, 9), voxel=0.10)              # working box and resolution in metres
    s.slab((0, 0, 3), (5, 4, 8), r=(0, 6, 20), taper=0.7)               # a block, 30 % narrower at the top
    s.capsule((0, 0, 0), (2, 0, 6), 1.2, 0.5, k=0.4)                    # added, melted in over 0.4 m
    s.plane((-1, 0, 0.3), 1.8)                                          # one clean chisel cut: removes all beyond 1.8 m along that direction
    s.tube([(0, -2, 1), (0.4, -2, 4)], 0.07, op='cut', k=0.05)          # a crack
    s.displace(lambda P: 0.12 * sculpt.strata(P, [0.8, 0.5, 1.4], seed=2), 0.12)   # rock layers as steps
    p = kit.Part('ROCK_A', seed=1)
    s.add_to(p, 'rock_cliff', tris=3000, edge=0.16, wear=lambda P, N, cav: 0.7 * (N[:, 2] > 0.6))
    p.build(); kit.finish(dist=8)

How it works: every shape is added to, cut from or intersected with one voxel field (op = 'add' | 'cut' | 'keep', k = blend width in metres).
add_to() turns the field into triangles, reduces them (flat planes get few, edges many) and lays a narrow band along every convex edge:
Paint.G is 1 on the edge and 0 beside it, so the shader paints a crisp edge light there. Every flat plane gets its own Paint.B value.
Choose voxel so that the thinnest part is at least 3 voxels thick. 20 million voxels take a few seconds.
UVs are box-projected metres; rock_cliff and bone_plaster are projected in the shader and ignore them.
"""
import math, time
import bpy
import numba as nb
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import kit

OPS = {'add': 0, 'cut': 1, 'keep': 2}


@nb.njit(fastmath=True, inline='always')
def _smin(a, b, k):
    m = a if a < b else b
    if k <= 1e-6: return m
    h = k - abs(a - b)
    return m if h <= 0 else m - h * h * 0.25 / k

@nb.njit(fastmath=True, inline='always')
def _mix(d, v, op, k):
    if op == 0: return _smin(d, v, k)
    if op == 1: return -_smin(-d, v, k)
    return -_smin(-d, -v, k)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _tube(D, lo, h, a0, a1, P, R, S, f, op, k):
    n = len(P)
    for i in nb.prange(a0[0], a1[0]):
        for j in range(a0[1], a1[1]):
            for q in range(a0[2], a1[2]):
                x, y, z = lo[0] + i * h, lo[1] + j * h, lo[2] + q * h; best = 1e9
                px = S[0, 0] * x + S[0, 1] * y + S[0, 2] * z; py = S[1, 0] * x + S[1, 1] * y + S[1, 2] * z; pz = S[2, 0] * x + S[2, 1] * y + S[2, 2] * z
                for t in range(n - 1):
                    bx, by, bz = P[t + 1, 0] - P[t, 0], P[t + 1, 1] - P[t, 1], P[t + 1, 2] - P[t, 2]; ax, ay, az = px - P[t, 0], py - P[t, 1], pz - P[t, 2]
                    l2 = bx * bx + by * by + bz * bz + 1e-12; r1, r2 = R[t], R[t + 1]; rr = r1 - r2; a2 = l2 - rr * rr
                    if a2 <= 1e-9: v = min(math.sqrt(ax * ax + ay * ay + az * az) - r1, math.sqrt((ax - bx) ** 2 + (ay - by) ** 2 + (az - bz) ** 2) - r2)
                    else:
                        yy = ax * bx + ay * by + az * bz; zz = yy - l2; cx, cy, cz = ax * l2 - bx * yy, ay * l2 - by * yy, az * l2 - bz * yy
                        x2 = cx * cx + cy * cy + cz * cz; y2 = yy * yy * l2; z2 = zz * zz * l2; kk = (1 if rr > 0 else -1) * rr * rr * x2
                        if (1 if zz > 0 else -1) * a2 * z2 > kk: v = math.sqrt(x2 + z2) / l2 - r2
                        elif (1 if yy > 0 else -1) * a2 * y2 < kk: v = math.sqrt(x2 + y2) / l2 - r1
                        else: v = (math.sqrt(x2 * a2 / l2) + yy * rr) / l2 - r1
                    if v < best: best = v
                D[i, j, q] = _mix(D[i, j, q], best * f, op, k)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _ellipsoid(D, lo, h, a0, a1, c, r, M, op, k):
    for i in nb.prange(a0[0], a1[0]):
        for j in range(a0[1], a1[1]):
            for q in range(a0[2], a1[2]):
                x, y, z = lo[0] + i * h - c[0], lo[1] + j * h - c[1], lo[2] + q * h - c[2]
                u = (M[0, 0] * x + M[1, 0] * y + M[2, 0] * z) / r[0]; v = (M[0, 1] * x + M[1, 1] * y + M[2, 1] * z) / r[1]; w = (M[0, 2] * x + M[1, 2] * y + M[2, 2] * z) / r[2]
                k0 = math.sqrt(u * u + v * v + w * w); k1 = math.sqrt((u / r[0]) ** 2 + (v / r[1]) ** 2 + (w / r[2]) ** 2) + 1e-9
                D[i, j, q] = _mix(D[i, j, q], k0 * (k0 - 1) / k1 if k0 > 1e-6 else -min(r[0], r[1], r[2]), op, k)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _convex(D, lo, h, a0, a1, N, off, rd, op, k):
    m = len(N)
    for i in nb.prange(a0[0], a1[0]):
        for j in range(a0[1], a1[1]):
            for q in range(a0[2], a1[2]):
                x, y, z = lo[0] + i * h, lo[1] + j * h, lo[2] + q * h; v = -1e9
                for t in range(m): v = -_smin(-v, -(N[t, 0] * x + N[t, 1] * y + N[t, 2] * z - off[t]), rd)
                D[i, j, q] = _mix(D[i, j, q], v, op, k)

@nb.njit(cache=True)
def _nets(D):
    """Naive surface nets: one vertex per crossed cell, one quad per crossed edge. D < 0 is inside."""
    nx, ny, nz = D.shape; nv = 0; nq = 0
    for i in range(nx - 1):
        for j in range(ny - 1):
            for k in range(nz - 1):
                s = D[i, j, k] < 0; mixed = False
                for a in range(1, 8):
                    if (D[i + (a & 1), j + (a >> 1 & 1), k + (a >> 2)] < 0) != s: mixed = True; break
                if mixed: nv += 1
                if j > 0 and k > 0 and (D[i + 1, j, k] < 0) != s: nq += 1
                if i > 0 and k > 0 and (D[i, j + 1, k] < 0) != s: nq += 1
                if i > 0 and j > 0 and (D[i, j, k + 1] < 0) != s: nq += 1
    V = np.empty((nv, 3), np.float32); Q = np.empty((nq, 4), np.int32); at = np.full((2, ny, nz), -1, np.int32); v = 0; q = 0
    for i in range(nx - 1):
        cur, old = i & 1, 1 - (i & 1)
        for j in range(ny - 1):
            for k in range(nz - 1):
                s = D[i, j, k] < 0; sx = sy = sz = 0.0; c = 0
                for a in range(8):
                    pa = (a & 1, a >> 1 & 1, a >> 2); da = D[i + pa[0], j + pa[1], k + pa[2]]
                    for e in range(3):
                        if pa[e]: continue
                        b = a | (1 << e); db = D[i + (b & 1), j + (b >> 1 & 1), k + (b >> 2)]
                        if (da < 0) != (db < 0):
                            t = da / (da - db); sx += pa[0] + (t if e == 0 else 0); sy += pa[1] + (t if e == 1 else 0); sz += pa[2] + (t if e == 2 else 0); c += 1
                if c: V[v, 0], V[v, 1], V[v, 2] = i + sx / c, j + sy / c, k + sz / c; at[cur, j, k] = v; v += 1
                else: at[cur, j, k] = -1
                if j > 0 and k > 0 and (D[i + 1, j, k] < 0) != s:
                    a, b, d, e2 = at[cur, j - 1, k - 1], at[cur, j, k - 1], at[cur, j, k], at[cur, j - 1, k]
                    if s: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = a, b, d, e2
                    else: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = e2, d, b, a
                    q += 1
                if i > 0 and k > 0 and (D[i, j + 1, k] < 0) != s:
                    a, b, d, e2 = at[old, j, k - 1], at[old, j, k], at[cur, j, k], at[cur, j, k - 1]
                    if s: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = a, b, d, e2
                    else: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = e2, d, b, a
                    q += 1
                if i > 0 and j > 0 and (D[i, j, k + 1] < 0) != s:
                    a, b, d, e2 = at[old, j - 1, k], at[cur, j - 1, k], at[cur, j, k], at[old, j, k]
                    if s: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = a, b, d, e2
                    else: Q[q, 0], Q[q, 1], Q[q, 2], Q[q, 3] = e2, d, b, a
                    q += 1
    return V[:v], Q[:q]


class Sculpt:
    def __init__(self, lo, hi, voxel=0.1):
        self.lo = np.asarray(lo, float); self.h = float(voxel); n = np.ceil((np.asarray(hi, float) - self.lo) / voxel).astype(int) + 1
        self.D = np.full(tuple(n), 1e3, np.float32)
        if self.D.size > 60e6: print(f'[sculpt] {self.D.size / 1e6:.0f} million voxels: slow, use a coarser voxel or split the shape')

    def _range(self, lo, hi, k, op):
        if op == 2: return np.zeros(3, np.int64), np.array(self.D.shape, np.int64)
        m = k + 4 * self.h; a = np.floor((np.asarray(lo) - m - self.lo) / self.h).astype(np.int64); b = np.ceil((np.asarray(hi) + m - self.lo) / self.h).astype(np.int64) + 1
        return np.clip(a, 0, self.D.shape), np.clip(b, 0, self.D.shape)

    # ---- shapes. at / a / b are positions, r = rotation in degrees (x, y, z), k = blend width, op = add | cut | keep
    def tube(self, path, radius, op='add', k=0.0, squash=None):
        """Round tube through points; radius is a number, a list per point or a function of 0..1. squash=((x, y, z), f) flattens it along that direction to the fraction f."""
        P = np.asarray(path, float); f = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f /= f[-1] + 1e-12
        R = np.array([radius(x) for x in f]) if callable(radius) else np.broadcast_to(np.asarray(radius, float), (len(P),)).copy(); S = np.eye(3); g = 1.0; m = R.max()
        if squash is not None: d = np.asarray(squash[0], float); d /= np.linalg.norm(d); S = np.eye(3) + np.outer(d, d) * (1 / squash[1] - 1); g = min(1.0, squash[1]); m *= max(1.0, squash[1])
        a, b = self._range(P.min(0) - m, P.max(0) + m, k, OPS[op]); _tube(self.D, self.lo, self.h, a, b, P @ S.T, R, S, g, OPS[op], k); return self

    def capsule(self, a, b, ra, rb=None, **o): return self.tube([a, b], [ra, ra if rb is None else rb], **o)

    def limb(self, points, radii, steps=6, **o):
        """Smooth tapering limb, finger, root or horn: a curve through the points, radii given per point."""
        P = kit.smooth_path(points, steps); f = np.linspace(0, 1, len(P)); return self.tube(P, np.interp(f, np.linspace(0, 1, len(radii)), radii), **o)

    def ellipsoid(self, at, radii, r=(0, 0, 0), op='add', k=0.0):
        c = np.asarray(at, float); q = np.asarray(radii, float); a, b = self._range(c - q.max(), c + q.max(), k, OPS[op]); _ellipsoid(self.D, self.lo, self.h, a, b, c, q, np.asarray(kit.rot(*r), float), OPS[op], k); return self

    def convex(self, normals, offsets, box, round=0.0, op='add', k=0.0):
        """Half-spaces n.p <= offset intersected: one chiselled rock. box = (lo, hi) that contains it."""
        N = np.asarray(normals, float); l = np.linalg.norm(N, axis=1); a, b = self._range(box[0], box[1], k, OPS[op]); _convex(self.D, self.lo, self.h, a, b, N / l[:, None], np.asarray(offsets, float) / l, round, OPS[op], k); return self

    def slab(self, at, size, r=(0, 0, 0), taper=1.0, round=0.0, **o):
        """Box centred at `at`. taper = width of the top (+Z) relative to the bottom."""
        M = np.asarray(kit.rot(*r), float); hx, hy, hz = np.asarray(size, float) / 2; tx, ty = (taper, taper) if np.ndim(taper) == 0 else taper; ax, ay = hx * (1 - tx) / (2 * hz), hy * (1 - ty) / (2 * hz); mx, my = hx * (1 + tx) / 2, hy * (1 + ty) / 2
        N = np.array([(1, 0, ax), (-1, 0, ax), (0, 1, ay), (0, -1, ay), (0, 0, 1), (0, 0, -1)], float); d = np.array([mx, mx, my, my, hz, hz]); W = N @ M.T; c = np.asarray(at, float); e = np.abs(M) @ np.array([max(hx, hx * tx), max(hy, hy * ty), hz])
        return self.convex(W, d + W @ c, (c - e, c + e), round, **o)

    def shard(self, at, size, axis=(0, 0, -1), sides=6, seed=0, point=0.35, rough=0.25, **o):
        """A blade of rock: size = (width, thickness, length), long axis along `axis`, irregular sides, tapering to `point` of its width at the far end."""
        r = kit.rng(seed); Z = np.asarray(axis, float); Z /= np.linalg.norm(Z); X = np.cross(Z, (0.3, 0.9, 0.31)); X /= np.linalg.norm(X); Y = np.cross(Z, X); w, t, L = size; N, d = [], []; sl = w * (1 - point) / 2 / L
        for i in range(sides):
            a = (i + r.uniform(-rough, rough)) / sides * 2 * math.pi; e = math.hypot(math.cos(a) * w / 2, math.sin(a) * t / 2) * r.uniform(1 - rough, 1.0); N.append(math.cos(a) * X + math.sin(a) * Y + Z * sl * r.uniform(0.5, 1.6)); d.append(e)
        N += [Z + r.uniform(-rough, rough) * X + r.uniform(-rough, rough) * Y, -Z + 0.6 * r.uniform(-rough, rough) * X + 0.6 * r.uniform(-rough, rough) * Y]; d += [L / 2, L / 2]; N = np.array(N); c = np.asarray(at, float); m = max(w, t) + np.abs(Z) * L * 0.55
        return self.convex(N, np.array(d) * np.linalg.norm(N, axis=1) + N @ c, (c - m, c + m), **o)

    def plane(self, normal, offset, k=0.0, at=(0, 0, 0)):
        """Chisel: keeps only n.(p - at) <= offset."""
        n = np.asarray(normal, float); n /= np.linalg.norm(n); a, b = self._range(None, None, k, 2); _convex(self.D, self.lo, self.h, a, b, n[None], np.array([offset + n @ np.asarray(at, float)]), 0.0, 2, k); return self

    def displace(self, fn, amp):
        """Moves the surface outwards by fn(points) metres, |fn| <= amp."""
        i = np.nonzero(np.abs(self.D) < amp + 3 * self.h); P = self.lo + np.stack(i, 1) * self.h; self.D[i] -= np.asarray(fn(P), np.float32); return self

    def soften(self, metres): """Rounds everything over this distance."""; lim = 3 * metres + 3 * self.h; self.D = ndi.gaussian_filter(np.clip(self.D, -lim, lim), metres / self.h * 0.6); return self

    def value(self, P): return ndi.map_coordinates(self.D, ((np.asarray(P) - self.lo) / self.h).T, order=1, mode='nearest')

    # ---- to triangles
    def surface(self, keep_islands=False):
        """High-resolution (V, T). Pads the field so shapes that touch the box are closed."""
        D = np.pad(self.D, 1, constant_values=1.0); V, Q = _nets(D); V = (V.astype(float) - 1) * self.h + self.lo; T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
        for _ in range(2):  # pull the vertices onto the true surface
            e = self.h * 0.5; g = np.stack([self.value(V + d) - self.value(V - d) for d in np.eye(3) * e], 1) / (2 * e); d = self.value(V); V -= g * np.clip(d / (np.sum(g * g, 1) + 0.05), -0.5 * self.h, 0.5 * self.h)[:, None]
        if not keep_islands:
            n, lab = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(V), len(V)))); big = np.argmax(np.bincount(lab)); T = T[lab[T[:, 0]] == big]; V, T = _compact(V, T)
        return V, T

    def cavity(self, P, scale):
        """-1 sharp ridge .. 0 flat .. 1 deep crevice, judged over a ball of this radius (m)."""
        if getattr(self, '_occ', (0,))[0] != scale: self._occ = (scale, ndi.gaussian_filter(np.clip(0.5 - self.D / self.h, 0, 1), scale / self.h * 0.6, mode='nearest'))
        return np.clip((ndi.map_coordinates(self._occ[1], ((P - self.lo) / self.h).T, order=1, mode='nearest') - 0.5) * 2.6, -1, 1)

    def add_to(self, part, mat, tris=5000, edge=0.1, angle=30.0, push=0.3, ridge=0.0, wear=0.0, tint=(1, 1, 1), focus=None, m=None, keep_islands=False, uv_scale=1.0):
        """Mesh the field into a kit.Part.
        tris    final budget, edge bands included (chiselled rock spends most of it on its edges)
        edge    width of the highlight band in metres (0 = none); angle = from which bend on an edge counts; push = how far the edge is worn back (fraction of edge)
        ridge   scale in metres: also light up soft convex ridges of that size (faces, knuckles, roots)
        wear    number or function(P, N, cavity) -> Paint.A (moss above, grime below)
        focus   function(P) -> 0..1: keep more triangles there"""
        t0 = time.time(); V0, T0 = self.surface(keep_islands); full = len(T0); base = tris if edge <= 0 else tris * 0.6
        for _ in range(4 if edge > 0 else 1):  # about 60 % of the budget is form, the rest goes to the longest, sharpest edges
            V, T = low = decimate(V0, T0, int(base), focus); G = np.zeros(len(V)); keep = (tris - len(T)) / 5
            if edge <= 0: break
            for _ in range(3):
                V, T, G, cut = bands(*low, edge, angle, push, int(keep)); extra = len(T) - len(low[1])
                if not cut or abs(len(T) / tris - 1) < 0.06: break
                keep *= (tris - len(low[1])) / max(extra, 1)
            if cut or len(T) > 0.9 * tris or len(low[1]) == full: break
            base *= tris / len(T)
        A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; FN = np.cross(B - A, C - A); ar = np.linalg.norm(FN, axis=1); FN /= ar[:, None] + 1e-12; N = np.zeros_like(V); np.add.at(N, T.ravel(), np.repeat(FN * ar[:, None], 3, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
        cav = self.cavity(V, max(ridge, 4 * self.h))
        if ridge > 0: G = np.maximum(G, np.clip((-cav - 0.12) / 0.35, 0, 1) * 0.9)
        w = wear(V, N, np.clip(cav, 0, 1)) if callable(wear) else wear; rnd = _planes(V, T, FN, part.r)
        ax = np.argmax(np.abs(FN), 1); P = V[T] * uv_scale; uv = np.where((ax == 0)[:, None, None], P[..., [1, 2]], np.where((ax == 1)[:, None, None], P[..., [0, 2]], P[..., [0, 1]]))
        part.mesh(V, T.tolist(), mat, uv.reshape(-1, 2), G, tint, rnd, np.clip(w, 0, 1), m); self.low = low
        print(f'[sculpt] {part.name}: {full:,} -> {len(low[1]):,} -> {len(T):,} tris with bands, {time.time() - t0:.1f}s'); return part

    def collider_to(self, part, name, tris=240):
        V, T = self.surface(); V, T = decimate(V, T, tris); part.collider_mesh(name, V, T.tolist()); return part


def _compact(V, T): u, inv = np.unique(T, return_inverse=True); return V[u], inv.reshape(T.shape)

def decimate(V, T, tris, focus=None):
    if len(T) <= tris: return V, T
    me = bpy.data.meshes.new('_sculpt'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(len(T), dtype=np.int32) * 3); me.update(calc_edges=True)
    o = bpy.data.objects.new('_sculpt', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / len(T); d.use_collapse_triangulate = True
    if focus is not None:
        g = o.vertex_groups.new(name='w'); w = np.round((1 - 0.9 * np.clip(focus(V), 0, 1)) * 12) / 12
        for x in np.unique(w): g.add(np.nonzero(w == x)[0].tolist(), max(float(x), 0.06), 'REPLACE')
        d.vertex_group = 'w'; d.vertex_group_factor = 1.0
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = ev.to_mesh(); q.calc_loop_triangles(); W = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', W); U = np.empty(len(q.loop_triangles) * 3, np.int32); q.loop_triangles.foreach_get('vertices', U); ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    V, T = W.reshape(-1, 3).astype(float), U.reshape(-1, 3); a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); T = T[a > 1e-10]; _, one = np.unique(np.sort(T, 1), axis=0, return_index=True); return _compact(V, T[np.sort(one)])

def _edges(T):
    E = np.sort(np.stack([T, np.roll(T, -1, 1)], 2).reshape(-1, 2), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); f = np.repeat(np.arange(len(T)), 3); o = np.argsort(inv, kind='stable'); first = np.searchsorted(inv[o], np.arange(len(u))); cnt = np.bincount(inv, minlength=len(u)); F = np.full((len(u), 2), -1); F[:, 0] = f[o[first]]; two = cnt == 2; F[two, 1] = f[o[first[two] + 1]]; return u, inv.reshape(-1, 3), F

def _planes(V, T, FN, r):
    """One random value per flat plane, so every facet reads as one brush area."""
    _, _, F = _edges(T); ok = F[:, 1] >= 0; a, b = F[ok, 0], F[ok, 1]; s = np.sum(FN[a] * FN[b], 1) > math.cos(math.radians(9)); n, lab = connected_components(coo_matrix((np.ones(s.sum()), (a[s], b[s])), (len(T), len(T)))); return r.random(n)[lab]

def bands(V, T, width, angle=30.0, push=0.3, keep=None):
    """Splits the faces beside every convex edge, so that a band of constant width carries the edge light.
    keep = at most this many edges, the most important first. Returns V, T, edge value per vertex, whether edges were left out."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; FN = np.cross(B - A, C - A); ar = np.linalg.norm(FN, axis=1) + 1e-15; FN = FN / ar[:, None]; E, side, F = _edges(T); two = F[:, 1] >= 0
    dot = np.ones(len(E)); dot[two] = np.sum(FN[F[two, 0]] * FN[F[two, 1]], 1); cen = V[T].mean(1); conv = np.zeros(len(E), bool); conv[two] = np.sum((cen[F[two, 1]] - V[E[two, 0]]) * FN[F[two, 0]], 1) < 0; bend = np.degrees(np.arccos(np.clip(dot, -1, 1))); sharp = conv & (bend > angle); L = np.linalg.norm(V[E[:, 1]] - V[E[:, 0]], axis=1); cut = keep is not None and sharp.sum() > keep
    if cut: score = np.where(sharp, L * np.clip((bend - angle) / 40, 0.2, 1), 0); sharp &= score >= np.sort(score)[-max(keep, 1)]
    G = np.zeros(len(V)); np.maximum.at(G, E[sharp].ravel(), np.repeat(np.clip(0.55 + 0.45 * (bend[sharp] - angle) / 35, 0, 1), 2)); sv = G > 0; w0 = width * (1 + 0.4 * kit.noise(V * 0.15 / max(width, 1e-3), 5))
    P = V[T]; u = np.roll(P, -1, 1) - P; l = np.linalg.norm(u, axis=2); u = u / (l[..., None] + 1e-15); back = -np.roll(u, 1, 1); sin = np.linalg.norm(np.cross(u, back), axis=2) + 1e-3; rin = ar / l.sum(1)  # inradius
    S = sharp[side]; Sp = np.roll(S, 1, 1)  # is the next / previous side of each corner sharp
    want = np.full((len(E), 2), np.inf); end = (E[side, 0] != T).astype(int)  # which end of its next side a corner is
    prev = np.roll(side, 1, 1); endp = (E[prev, 0] != T).astype(int); need = np.minimum(w0[T], rin[:, None] * 0.75) / np.maximum(sin, 0.35)
    q = Sp & ~S; np.minimum.at(want, (side[q], end[q]), need[q]); q = S & ~Sp; np.minimum.at(want, (prev[q], endp[q]), need[q])
    weak = np.isinf(want); want[weak] = np.broadcast_to(w0[E], want.shape)[weak]; want = np.minimum(want, 0.42 * L[:, None])
    pid = np.full((len(E), 2), -1); used = ~sharp[:, None] & sv[E]; pid[used] = len(V) + np.arange(used.sum()); d = (V[E[:, 1]] - V[E[:, 0]]) / (L[:, None] + 1e-15); pts = np.stack([V[E[:, 0]] + d * want[:, :1], V[E[:, 1]] - d * want[:, 1:]], 1)[used]
    both = S & Sp; iid = np.full(T.shape, -1); iid[both] = len(V) + len(pts) + np.arange(both.sum()); ins = (P + (u + back) * (np.minimum(w0[T], rin[:, None] * 0.6) / sin)[..., None])[both]
    out = []
    for t in range(len(T)):
        first, last, poly = [0] * 3, [0] * 3, []
        for c in range(3):
            v = T[t, c]
            if not sv[v]: a = b = int(v)
            elif S[t, c] and Sp[t, c]: a = b = iid[t, c]
            elif Sp[t, c]: a = b = pid[side[t, c], end[t, c]]
            elif S[t, c]: a = b = pid[prev[t, c], endp[t, c]]
            else: a, b = pid[prev[t, c], endp[t, c]], pid[side[t, c], end[t, c]]; out.append((a, v, b))
            first[c], last[c] = a, b; poly.append(a)
            if b != a: poly.append(b)
        for c in range(3):
            if S[t, c]: n = (c + 1) % 3; out.append((T[t, c], T[t, n], first[n])); out.append((T[t, c], first[n], last[c]))
        for i in range(1, len(poly) - 1): out.append((poly[0], poly[i], poly[i + 1]))
    N = np.zeros_like(V); np.add.at(N, T.ravel(), np.repeat(FN * ar[:, None], 3, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    W = V.copy(); W[sv] -= N[sv] * (push * np.minimum(w0[sv], width))[:, None]; W = np.vstack([W, pts, ins]); T2 = np.array(out, np.int64); a = np.linalg.norm(np.cross(W[T2[:, 1]] - W[T2[:, 0]], W[T2[:, 2]] - W[T2[:, 0]]), axis=1); T2 = T2[a > 1e-12]; _, one = np.unique(np.sort(T2, 1), axis=0, return_index=True); return W, T2[np.sort(one)], np.r_[G, np.zeros(len(pts) + len(ins))], cut


# ------------------------------------------------------------------ patterns for displace()
def strata(P, heights, seed=0, tilt=(0.08, -0.05), wander=0.6, fault=9.0, soft=0.12):
    """-1..1: rock layers as steps. heights = list of layer thicknesses (m), repeated; faults shift them every `fault` metres."""
    r = kit.rng(seed); H = np.array(heights, float); H = np.tile(H, int(np.ceil(4000 / H.sum())) + 1) * r.uniform(0.7, 1.35, len(H) * (int(np.ceil(4000 / H.sum())) + 1)); top = np.cumsum(H) - 2000; o = r.uniform(-1, 1, len(top) + 1)
    cell = np.floor(P[:, 0] / fault + 0.7 * kit.noise(P / fault, seed + 3)) * 7 + np.floor(P[:, 1] / fault + 0.7 * kit.noise(P / fault, seed + 4)) * 13; jump = np.modf(np.abs(np.sin(cell * 12.9898 + seed) * 43758.5453))[0] - 0.5
    z = P[:, 2] + P[:, 0] * tilt[0] + P[:, 1] * tilt[1] + wander * kit.noise(P * 0.12, seed + 1) + jump * H.mean() * 1.4; i = np.clip(np.searchsorted(top, z), 1, len(top) - 2); t = np.clip((z - top[i - 1]) / soft, 0, 1); t = t * t * (3 - 2 * t); return o[i - 1] * (1 - t) + o[i] * t

def swell(P, scale, seed=0): """-1..1: slow, smooth unevenness."""; return kit.noise(P / scale, seed)
