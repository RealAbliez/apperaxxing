"""From a distance field to finished game meshes: reduce, lay the edge light, colour, bake occlusion, cut into chunks."""
import math, os, sys, time
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'), os.path.dirname(os.path.abspath(__file__))]
import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import kit, sculpt
from kit import noise

unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def split_long(V, T, limit):
    """Halves edges longer than limit(point) metres, so that occlusion and colour have enough points on big flat faces. Neighbours stay joined."""
    for _ in range(6):
        E, side, F = sculpt._edges(T); mid = (V[E[:, 0]] + V[E[:, 1]]) / 2; L = np.linalg.norm(V[E[:, 1]] - V[E[:, 0]], axis=1); lim = limit(mid) if callable(limit) else np.full(len(E), limit)
        Lf = L[side]; big = np.argmax(Lf, 1); want = np.zeros(len(E), bool); q = Lf[np.arange(len(T)), big] > lim[side[np.arange(len(T)), big]]; want[side[np.nonzero(q)[0], big[q]]] = True
        if not want.any(): break
        for _ in range(8):  # a cut edge forces the longest edge of the neighbour to be cut as well, which keeps triangles fat
            hit = want[side].any(1); m = side[np.nonzero(hit)[0], big[hit]]
            if want[m].all(): break
            want[m] = True
        new = np.full(len(E), -1); new[want] = len(V) + np.arange(want.sum()); V = np.vstack([V, mid[want]]); out = []
        c = new[side]; n = (c >= 0).sum(1); out.append(T[n == 0])
        for r in range(3):
            i = np.nonzero((big == r) & (n > 0))[0]
            if not len(i): continue
            a, b, d = T[i, r], T[i, (r + 1) % 3], T[i, (r + 2) % 3]; m, x, y = c[i, r], c[i, (r + 1) % 3], c[i, (r + 2) % 3]  # m on a-b, x on b-d, y on d-a
            for p, q0, q1, s in ((a, m, d, y), (m, b, d, x)):  # the half with corner p..q0 and the far corner d
                has = s >= 0
                if has.any():
                    if p is a: out.append(np.stack([p[has], q0[has], s[has]], 1)); out.append(np.stack([q0[has], q1[has], s[has]], 1))
                    else: out.append(np.stack([p[has], q0[has], s[has]], 1)); out.append(np.stack([p[has], s[has], q1[has]], 1))
                if (~has).any(): out.append(np.stack([p[~has], q0[~has], q1[~has]], 1))
        T = np.vstack(out)
    return V, T


def reduce(field, tris, edge, angle=30.0, push=0.3, focus=None, keep=None, long=None, islands=False, weight=None):
    """Field -> (V, T, edge value). keep(P, N) -> False drops faces nobody can see. weight(P) scales the edge light."""
    t0 = time.time(); V0, T0 = field.surface(islands); full = len(T0)
    if keep is not None: P = V0[T0].mean(1); N = np.cross(V0[T0[:, 1]] - V0[T0[:, 0]], V0[T0[:, 2]] - V0[T0[:, 0]]); T0 = T0[keep(P, unit(N))]; V0, T0 = sculpt._compact(V0, T0)
    base = tris * 0.62
    for _ in range(4):
        V, T = low = sculpt.decimate(V0, T0, int(base), focus)
        if long is not None: V, T = low = split_long(V, T, long)
        G = np.zeros(len(V)); room = max(int((tris - len(T)) / 5), 50)
        if edge <= 0: break
        for _ in range(3):
            V, T, G, cut = sculpt.bands(*low, edge, angle, push, room); extra = len(T) - len(low[1])
            if not cut or abs(len(T) / tris - 1) < 0.06: break
            room = max(int(room * (tris - len(low[1])) / max(extra, 1)), 50)
        if cut or len(T) > 0.9 * tris: break
        base *= tris / len(T)
    if weight is not None: G = G * weight(V)
    print(f'[mesh] {full:,} -> {len(low[1]):,} -> {len(T):,} tris, {time.time() - t0:.1f}s'); return V, T, G


def vertex_normals(V, T): n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); np.add.at(N, T.ravel(), np.repeat(n, 3, 0)); return unit(N), unit(n)

def box_uv(V, T, FN): ax = np.argmax(np.abs(FN), 1); P = V[T]; return np.where((ax == 0)[:, None, None], P[..., [1, 2]], np.where((ax == 1)[:, None, None], P[..., [0, 2]], P[..., [0, 1]])).reshape(-1, 2)

def add(part, V, T, mat, G=None, tint=None, wear=0.0, rnd=None, uv=None, facet=(1, 1, 1)):
    """Triangles into a kit.Part. facet = one colour per triangle (strata.tones), tint(P, N) -> colour per vertex, wear(P, N) -> overgrowth per vertex."""
    N, FN = vertex_normals(V, T); c = tint(V, N) if callable(tint) else tint; w = np.clip(wear(V, N), 0, 1) if callable(wear) else wear
    part.mesh(V, T.tolist(), mat, box_uv(V, T, FN) if uv is None else uv, G, facet, sculpt._planes(V, T, FN, part.r) if rnd is None else rnd, w, None, None if c is None else np.clip(c, 0, 1)); return part


def chunk(obj, label, names):
    """Cuts one finished object into several. label(face centres) -> index into names. Normals, colours and occlusion stay exactly as they are."""
    me = obj.data; V, L, st, n = kit._arrays(obj); assert (n == 3).all(); T = L.reshape(-1, 3); lab = label(V[T].mean(1)); nl = np.empty(len(L) * 3, np.float32); me.corner_normals.foreach_get('vector', nl); nl = nl.reshape(-1, 3); uv = np.empty(len(L) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    col = {a: np.empty(len(L) * 4, np.float32) for a in ('Paint', 'Tint')}; [me.color_attributes[a].data.foreach_get('color', c) for a, c in col.items()]; mi = np.empty(len(T), np.int32); me.polygons.foreach_get('material_index', mi); out = []
    for k, name in enumerate(names):
        f = np.nonzero(lab == k)[0]
        if not len(f): continue
        c = (f[:, None] * 3 + np.arange(3)).ravel(); W, t = sculpt._compact(V, T[f]); m2 = bpy.data.meshes.new(name); m2.vertices.add(len(W)); m2.vertices.foreach_set('co', W.astype(np.float32).ravel()); m2.loops.add(len(c)); m2.loops.foreach_set('vertex_index', t.astype(np.int32).ravel()); m2.polygons.add(len(f)); m2.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3)
        for m in me.materials: m2.materials.append(m)
        m2.polygons.foreach_set('material_index', mi[f]); m2.update(calc_edges=True); m2.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[c].ravel())
        for a in ('Paint', 'Tint'): m2.color_attributes.new(a, 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col[a].reshape(-1, 4)[c].ravel())
        m2.color_attributes.active_color_index = 0; m2.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); m2.normals_split_custom_set(nl[c].tolist()); o = bpy.data.objects.new(name, m2); obj.users_collection[0].objects.link(o); out.append(o)
    bpy.data.objects.remove(obj); bpy.data.meshes.remove(me); return out


def visible_from_outside(V, T, others=(), rays=40, reach=400.0, seed=1):
    """Faces that can see the open sky or air in at least one direction. The rest is buried and can go."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    sc = EmbreeScene(); TriangleMesh(sc, np.concatenate([V[T]] + [v[t] for v, t in others]).astype(np.float32)); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = unit(np.cross(B - A, C - A)); g = np.random.default_rng(seed); seen = np.zeros(len(T), bool)
    for i in range(rays):
        q = np.nonzero(~seen)[0]
        if not len(q): break
        b = g.dirichlet((1, 1, 1), len(q)); P = A[q] * b[:, :1] + B[q] * b[:, 1:2] + C[q] * b[:, 2:] + N[q] * 0.03; d = g.normal(size=(len(q), 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = unit(d + N[q] * 0.8); d *= np.sign(np.sum(d * N[q], 1))[:, None]; h = sc.run(P.astype(np.float32), d.astype(np.float32), query='DISTANCE'); seen[q[h > reach]] = True
    return seen
