"""The raw models as one ray-traceable world, for everything that has to know where walls and ground are.

    w = World(['castles/*.glb', 'islands/hero*.glb'])         # patterns below .build, COL_ meshes and test files are left out
    t, face = w.cast(origins, directions)                      # metres to the first hit (inf = none), triangle number
    P, N, F = w.samples(near=points, radius=2.0, gap=.12)      # even points on all visible surfaces near some places
Space: metres, three.js axes, relative to the anchor the models belong to. w.mat[face] is the material, w.sockets a list of (name, place, extras).
"""
import glob, json, os, struct
import numpy as np
from scipy.spatial import cKDTree
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def read_glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = SIZE[a['type']]; t = np.dtype(TYPES[a['componentType']]); at = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0)
        if st and st != t.itemsize * k: return np.stack([np.frombuffer(B, t, k, at + q * st) for q in range(a['count'])])
        return np.frombuffer(B, t, a['count'] * k, at).reshape(-1, k)
    def local(x):
        if 'matrix' in x: return np.array(x['matrix'], float).reshape(4, 4).T
        m = np.eye(4); q = x.get('rotation', [0, 0, 0, 1]); a, b_, c, d = q; R = np.array([[1 - 2 * (b_ * b_ + c * c), 2 * (a * b_ - c * d), 2 * (a * c + b_ * d)], [2 * (a * b_ + c * d), 1 - 2 * (a * a + c * c), 2 * (b_ * c - a * d)], [2 * (a * c - b_ * d), 2 * (b_ * c + a * d), 1 - 2 * (a * a + b_ * b_)]]); m[:3, :3] = R * np.array(x.get('scale', [1, 1, 1])); m[:3, 3] = x.get('translation', [0, 0, 0]); return m
    out, sk = [], []
    def walk(i, M):
        x = j['nodes'][i]; M = M @ local(x); name = x.get('name', '')
        if name.startswith('SKT_'): sk.append((name, M, x.get('extras') or {}))
        if 'mesh' in x and not name.startswith('COL_'):
            for p in j['meshes'][x['mesh']]['primitives']:
                V = acc(p['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3]; T = acc(p['indices']).reshape(-1, 3).astype(np.int64); out.append((name, j['materials'][p['material']]['name'].split('.')[0] if 'material' in p else '', V, T))
        for c in x.get('children', []): walk(c, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    return out, sk


class World:
    def __init__(self, patterns, skip=('cloth_royal', 'glow', 'rope', 'cloth_patch'), leave=('test', 'dev')):
        V, F, M, O, self.sockets, self.files = [], [], [], [], [], []; n = 0
        for f in sorted({f for p in patterns for f in glob.glob(f'{ROOT}/.build/{p}')}):
            if any(q in os.path.basename(f) for q in leave): continue
            try: parts, sk = read_glb(f)
            except Exception as e: print('[world] cannot read', f, e); continue
            self.files.append(os.path.relpath(f, f'{ROOT}/.build')); self.sockets += sk
            for name, mat, v, t in parts:
                if mat in skip: continue
                V.append(v); F.append(t + n); n += len(v); M += [mat] * len(t); O += [name] * len(t)
        self.V = np.concatenate(V); self.F = np.concatenate(F); self.mat = np.array(M); self.obj = np.array(O); self.X = self.V[self.F]; c = np.cross(self.X[:, 1] - self.X[:, 0], self.X[:, 2] - self.X[:, 0]); self.area = np.linalg.norm(c, axis=1) / 2; self.N = c / (2 * self.area[:, None] + 1e-15); self.C = self.X.mean(1)
        self.size = np.linalg.norm(self.X - self.C[:, None], axis=2).max(1); self.scene = EmbreeScene(); TriangleMesh(self.scene, self.X.astype(np.float32)); print(f'[world] {len(self.F):,} triangles from {", ".join(self.files)}')

    def cast(self, O, D):
        r = self.scene.run(np.asarray(O, np.float32), np.asarray(D, np.float32), output=1); t = r['tfar'].astype(float); i = r['primID'].astype(int); return np.where(i < 0, np.inf, t), i

    def sky(self, P, N, dist=6.0, rays=32, side=.02):
        """Open share of the half space over every point, weighted towards the normal."""
        k = np.arange(rays) + .5; y = 1 - 2 * k / rays; a = k * 2.399963; q = np.sqrt(1 - y * y); D = np.stack([np.cos(a) * q, y, np.sin(a) * q], 1); s = np.zeros(len(P)); w = np.zeros(len(P))
        for d in D: g = np.clip(N @ d + .25, 0, 1.25); t, _ = self.cast(P + N * side, np.broadcast_to(d, P.shape)); s += g * np.clip(t / dist, 0, 1) ** .6; w += g
        return s / w

    def samples(self, near=None, radius=2.0, gap=.12, seed=1, faces=None, clear=.22, limit=3e7):
        """Even points on visible surfaces. radius may differ per place."""
        r = np.random.default_rng(seed); ok = np.ones(len(self.F), bool) if faces is None else faces.copy()
        if near is not None: d, i = cKDTree(near).query(self.C, distance_upper_bound=float(np.max(radius)) + 12); R = np.append(np.broadcast_to(radius, (len(near),)), 0)[i]; ok &= d < R + self.size
        i = np.nonzero(ok)[0]; m = self.area[i] / gap ** 2 * 2.6; n = np.floor(m).astype(int) + (r.random(len(i)) < m % 1)
        assert n.sum() < limit, f'{n.sum():,} samples: take fewer places'
        f = np.repeat(i, n); u, v = r.random(len(f)), r.random(len(f)); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; X = self.X[f]; P = X[:, 0] + (X[:, 1] - X[:, 0]) * u[:, None] + (X[:, 2] - X[:, 0]) * v[:, None]; N = self.N[f]
        if near is not None: d, q = cKDTree(near).query(P, distance_upper_bound=float(np.max(radius))); k = d <= np.append(np.broadcast_to(radius, (len(near),)), 0)[q]; P, N, f = P[k], N[k], f[k]
        t, _ = self.cast(P + N * .012, N); k = t > clear; P, N, f = P[k], N[k], f[k]; k = thin(P, gap, r); return P[k], N[k], f[k]


def thin(P, gap, r):
    """Fast even thinning on a grid of cells: at most one point per cell, then neighbours that are still too close go."""
    if not len(P): return np.zeros(0, int)
    o = r.permutation(len(P)); g = np.broadcast_to(gap, (len(P),)); k = np.floor(P[o] / (g[o][:, None] * .7)).astype(np.int64) if np.ndim(gap) else np.floor(P[o] / (gap * .7)).astype(np.int64); h = (k[:, 0] * 73856093) ^ (k[:, 1] * 19349663) ^ (k[:, 2] * 83492791); _, i = np.unique(h, return_index=True); o = o[np.sort(i)]
    t = cKDTree(P[o]); pr = t.query_pairs(float(np.max(gap)) * .82, output_type='ndarray'); keep = np.ones(len(o), bool)
    if len(pr):
        if np.ndim(gap): d = np.linalg.norm(P[o[pr[:, 0]]] - P[o[pr[:, 1]]], axis=1); pr = pr[d < .41 * (g[o[pr[:, 0]]] + g[o[pr[:, 1]]])]
        for a, b in pr[np.lexsort((pr[:, 1], pr[:, 0]))]:
            if keep[a]: keep[b] = False
    return o[keep]
