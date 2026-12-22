"""Shared geometry helpers: mesh builder, terrain sampling, projections."""
import numpy as np, shapely, mapbox_earcut as earcut
from scipy.ndimage import map_coordinates

OX, OY = 358600, 172900            # scene origin in British National Grid (EPSG:27700)
HX, HY = 1100, 1000                # half extents of the detailed area (m)
MATS = ['brick', 'brick_buff', 'ashlar', 'rubble', 'render', 'concrete', 'cladding', 'pantile', 'slate', 'membrane', 'seam', 'asphalt',
        'paving', 'setts', 'gravel', 'grass', 'quay', 'timber', 'mud', 'bark', 'glass', 'frame', 'metal_dark', 'metal', 'gold', 'white_paint',
        'yellow_paint', 'lamp', 'water', 'leaf', 'mirror', 'sign', 'curtain', 'rubber', 'paint', 'red_glow', 'solar', 'bronze', 'roofglass', 'interior', 'shopglass', 'upaint', 'carpaint', 'person', 'farwall', 'farland', 'rustic', 'stucco', 'tactile']
MI = {m: i for i, m in enumerate(MATS)}


class MB:
    """Mesh accumulator. Faces are any-gons with per-face material + tint and per-corner UV in metres."""
    def __init__(s):
        s.v = []; s.n = 0; s.loops = []; s.sizes = []; s.mat = []; s.uv = []; s.tint = []; s.smooth = []

    def face(s, pts, mat, tint=(1, 1, 1), uv=None, smooth=False):
        k = len(pts); s.v.extend(pts); s.loops.extend(range(s.n, s.n + k)); s.n += k
        s.sizes.append(k); s.mat.append(MI[mat]); s.tint.append(tint); s.smooth.append(smooth)
        if uv is None:
            p = np.asarray(pts, float); nr = np.zeros(3)
            for i in range(k):
                a, b = p[i], p[(i + 1) % k]
                nr += ((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1]))
            nr /= np.linalg.norm(nr) + 1e-12
            if abs(nr[2]) > .85: uv = p[:, :2]
            else:
                t = np.array((-nr[1], nr[0])); t /= np.linalg.norm(t) + 1e-12
                w = np.sqrt(max(1e-6, 1 - nr[2] ** 2)); uv = np.stack([p[:, :2] @ t, p[:, 2] / w], 1)
        s.uv.extend([tuple(q) for q in uv])

    def box(s, c, d, z0, z1, L, W, mat, tint=(1, 1, 1), bottom=False):
        """box centred at c(xy), length L along unit d, width W, z0..z1"""
        c = np.asarray(c, float); d = np.asarray(d, float); q = np.array((d[1], -d[0]))
        P = [c - d * L / 2 + q * W / 2, c + d * L / 2 + q * W / 2, c + d * L / 2 - q * W / 2, c - d * L / 2 - q * W / 2]
        s.prism(P, z0, z1, mat, tint, bottom)

    def prism(s, P, z0, z1, mat, tint=(1, 1, 1), bottom=False, top=True, topmat=None, smooth=False):
        k = len(P)
        for i in range(k):
            a, b = P[i], P[(i + 1) % k]
            s.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat, tint, smooth=smooth)
        if top: s.face([(p[0], p[1], z1) for p in P], topmat or mat, tint)
        if bottom: s.face([(p[0], p[1], z0) for p in P[::-1]], mat, tint)

    def lathe(s, c, prof, mat, tint=(1, 1, 1), seg=16, smooth=True, phase=0., cap=True):
        """surface of revolution; prof = [(radius, z)...] bottom->top"""
        a = np.arange(seg) * 2 * np.pi / seg + phase; C, S = np.cos(a), np.sin(a)
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                q = [(c[0] + r0 * C[i], c[1] + r0 * S[i], z0), (c[0] + r0 * C[j], c[1] + r0 * S[j], z0), (c[0] + r1 * C[j], c[1] + r1 * S[j], z1), (c[0] + r1 * C[i], c[1] + r1 * S[i], z1)]
                if r0 < 1e-4: q = [q[0], q[2], q[3]]
                elif r1 < 1e-4: q = q[:3]
                s.face(q, mat, tint, smooth=smooth)
        if cap and prof[-1][0] > 1e-4: s.face([(c[0] + prof[-1][0] * C[i], c[1] + prof[-1][0] * S[i], prof[-1][1]) for i in range(seg)], mat, tint)

    def tube(s, pts, r, mat, tint=(1, 1, 1), seg=6, cap=True):
        """swept polyline; r scalar or per point"""
        P = np.asarray(pts, float); n = len(P); r = np.broadcast_to(r, n); rings = []
        T = np.gradient(P, axis=0) if n > 2 else np.repeat((P[1] - P[0])[None], n, 0)
        ref = None
        for i in range(n):
            t = T[i] / (np.linalg.norm(T[i]) + 1e-12)
            if ref is None or abs(ref @ t) > .95: ref = np.array((0, 0, 1.)) if abs(t[2]) < .9 else np.array((1., 0, 0))
            a = np.cross(t, ref); a /= np.linalg.norm(a); b = np.cross(t, a); ref = np.cross(a, t)
            w = np.arange(seg) * 2 * np.pi / seg; rings.append(P[i] + r[i] * (np.cos(w)[:, None] * a + np.sin(w)[:, None] * b))
        for i in range(n - 1):
            for j in range(seg):
                k = (j + 1) % seg; s.face([rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], mat, tint, smooth=seg > 5)
        if cap: s.face(list(rings[0]), mat, tint); s.face(list(rings[-1][::-1]), mat, tint)

    def poly(s, g, zf, mat, tint=(1, 1, 1), uvrot=0., flip=False):
        """horizontal shapely polygon draped with zf(xy array)->z"""
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'Polygon' or p.area < 1e-3: continue
            rings = [np.asarray(p.exterior.coords)[:-1, :2]] + [np.asarray(r.coords)[:-1, :2] for r in p.interiors]
            V = np.concatenate(rings); T = earcut.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
            Z = zf(V) if callable(zf) else np.full(len(V), zf)
            c_, s_ = np.cos(uvrot), np.sin(uvrot); U = V @ np.array([[c_, -s_], [s_, c_]])
            ar = (V[T[:, 1], 0] - V[T[:, 0], 0]) * (V[T[:, 2], 1] - V[T[:, 0], 1]) - (V[T[:, 1], 1] - V[T[:, 0], 1]) * (V[T[:, 2], 0] - V[T[:, 0], 0])
            T = np.where(((ar < 0) != flip)[:, None], T[:, ::-1], T)
            b = s.n; s.v.extend(np.column_stack([V, Z]).tolist()); s.n += len(V)
            s.loops.extend((T.ravel() + b).tolist()); k = len(T); s.sizes.extend([3] * k); s.mat.extend([MI[mat]] * k); s.tint.extend([tint] * k); s.smooth.extend([False] * k); s.uv.extend(U[T.ravel()].tolist())

    def data(s):
        return dict(v=np.asarray(s.v, np.float32).reshape(-1, 3), loops=np.asarray(s.loops, np.int32), sizes=np.asarray(s.sizes, np.int32), mat=np.asarray(s.mat, np.int16),
                    uv=np.asarray(s.uv, np.float32).reshape(-1, 2), tint=np.asarray(s.tint, np.float32).reshape(-1, 3), smooth=np.asarray(s.smooth, bool))


class Field:
    """regular-grid height field"""
    def __init__(s, xs, ys, z): s.x0, s.y0, s.d = xs[0], ys[0], xs[1] - xs[0]; s.z = z
    def __call__(s, P):
        P = np.atleast_2d(np.asarray(P, float)); return map_coordinates(s.z, [(P[:, 1] - s.y0) / s.d, (P[:, 0] - s.x0) / s.d], order=1, mode='nearest')
    def at(s, x, y): return float(s([[x, y]])[0])


def polys(g):
    if g is None or g.is_empty: return []
    return [p for q in getattr(g, 'geoms', [g]) for p in getattr(q, 'geoms', [q]) if p.geom_type == 'Polygon' and p.area > 1e-3]


def lines(g):
    if g is None or g.is_empty: return []
    return [p for q in getattr(g, 'geoms', [g]) for p in getattr(q, 'geoms', [q]) if p.geom_type in ('LineString', 'LinearRing') and p.length > 1e-3]
