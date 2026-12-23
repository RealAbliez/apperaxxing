"""Last step of every build: takes out the triangles of Tallow Row that nobody can see, from no place in the lane, on the bridge, the stair, the roofs or in the air.
   /opt/kingdom/venv/bin/python blender/undercity/cull.py [--dry] [groups]      reads and rewrites .build/undercity/alley_*.glb, then packs them
Occlusion and normals are finished before, so nothing changes its look. All groups hide each other: build everything first, cull once."""
import glob, json, os, struct, subprocess, sys, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}

class Glb:
    def __init__(s, path):
        s.path = path; b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); m = struct.unpack('<I', b[20 + n:24 + n])[0]; s.bin = bytearray(b[28 + n:28 + n + m]); s.prims = []
        def walk(i, M):
            d = s.j['nodes'][i]; L = np.eye(4)
            if 'matrix' in d: L = np.array(d['matrix'], float).reshape(4, 4).T
            else:
                x, y, z, w = d.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); L[:3, :3] = R * np.array(d.get('scale', (1, 1, 1))); L[:3, 3] = d.get('translation', (0, 0, 0))
            W = M @ L
            if 'mesh' in d and not d.get('name', '').startswith('COL_') and not s.j['meshes'][d['mesh']].get('name', '').startswith('COL_'):
                for p in s.j['meshes'][d['mesh']]['primitives']: V = s.get(p['attributes']['POSITION']).astype(float); s.prims.append((p['indices'], V @ W[:3, :3].T + W[:3, 3], s.j['materials'][p['material']]['name'].split('.')[0] if 'material' in p else '?'))
            for c in d.get('children', ()): walk(c, W)
        for i in s.j['scenes'][s.j.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    def span(s, a): A = s.j['accessors'][a]; v = s.j['bufferViews'][A['bufferView']]; return A, v.get('byteOffset', 0) + A.get('byteOffset', 0)
    def get(s, a): A, o = s.span(a); k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[A['type']]; return np.frombuffer(s.bin, KIND[A['componentType']], A['count'] * k, o).reshape(-1, k)
    def keep(s, a, T):
        A, o = s.span(a); q = T.ravel().astype(KIND[A['componentType']]).tobytes(); s.bin[o:o + len(q)] = q; A['count'] = T.size; A.pop('min', 0); A.pop('max', 0)
    def write(s): t = json.dumps(s.j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(s.path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(s.bin)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin)

def eyes():
    """Where somebody may look from: the lane and its yards at three heights, the bridges and landings, the roofs, a wide ring and the sky."""
    L = json.load(open(f'{ROOT}/src/world/layout.json')); P = np.array(L['undercity']['alley']['points'], float); s = np.linspace(0, len(P) - 1, 26); c = np.stack([np.interp(s, np.arange(len(P)), P[:, i]) for i in (0, 1)], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); E = []
    for h in (1.7, 0.45, 2.7): E += [(*(c[i] + n[i] * o), h) for i in range(len(c)) for o in ((-1.5, 1.5) if (i + int(h * 2)) % 2 else (0, -0.9, 0.9))]
    E += [(*(c[i] + n[i] * o), h) for i in range(0, len(c), 2) for h, o in ((6.6, 0), (9.0, 1.0), (13.0, -1.0))]
    m = np.array((33.0, 155.0))
    for R, hs in ((24, (1.7, 7)), (45, (1.7, 14)), (80, (40, 80)), (60, (120,))): E += [(*(m + R * np.array((np.cos(a), np.sin(a)))), h) for h in hs for a in np.arange(14) / 14 * 2 * np.pi + h]
    E += [(33, 155, 300), (10, 100, 300), (60, 190, 300)]; E = [(x, h, z) for x, z, h in E]; E += [L['cameras'][k]['pos'] for k in ('s_alley', 's_up', 's_down')]; return np.array(E, float)

def looks():
    """Dense views: every pixel of the review cameras, and a full turn of the head all along the lane. What is hit there stays, however small the gap."""
    C = json.load(open(f'{ROOT}/src/world/layout.json'))['cameras']; r = np.random.default_rng(4)
    for pos, look, fov in [(C[k]['pos'], C[k]['look'], C[k]['fov'] + 4) for k in ('s_alley', 's_up')] * 2 + [((27.4, 1.7, 134), (33, 3.6, 150), 66)]:
        o = np.array(pos, float); f = np.array(look) - o; f /= np.linalg.norm(f); x = np.cross(f, (0, 1, 0)); x /= np.linalg.norm(x); u = np.cross(x, f); k = np.tan(np.radians(fov / 2)); Y, X = np.mgrid[0:1080, 0:1920]; X, Y = (X.ravel() + r.random(X.size) - 960) / 540 * k, (540 - Y.ravel() - r.random(X.size)) / 540 * k; yield o, f + X[:, None] * x + Y[:, None] * u
    for e in eyes()[:130:2]: n = 420000; z = r.uniform(-0.75, 0.97, n); a = r.uniform(0, 2 * np.pi, n); c = np.sqrt(1 - z * z); yield e, np.stack([c * np.cos(a), z, c * np.sin(a)], 1)

def run(groups=None, dry=False):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    t0 = time.time(); G = {os.path.basename(f)[6:-4]: Glb(f) for f in sorted(glob.glob(f'{ROOT}/.build/undercity/alley_*.glb'))}; T, own, both = [], [], []
    for g, q in G.items():
        for i, (a, V, mat) in enumerate(q.prims): X = V[q.get(a).reshape(-1, 3)]; T.append(X); own.append((g, i, len(X))); both.append(np.full(len(X), mat.startswith(('cloth', 'glow', 'puddle'))))
    T = np.concatenate(T); both = np.concatenate(both); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(N, axis=1); N /= ar[:, None] + 1e-15; solid = np.nonzero(~both)[0]; sc = EmbreeScene(); TriangleMesh(sc, T[solid].astype(np.float32)); E = eyes()      # cloth moves and water is clear: neither hides anything
    seen = both | (ar < 1e-9)
    for o, d in looks():
        for a in range(0, len(d), 500000): h = sc.run(np.repeat(o[None], len(d[a:a + 500000]), 0).astype(np.float32), (d[a:a + 500000] / np.linalg.norm(d[a:a + 500000], axis=1)[:, None]).astype(np.float32), query='INTERSECT'); seen[solid[h[h >= 0]]] = True
    B = np.array([(1, 1, 1), (8, 1, 1), (1, 8, 1), (1, 1, 8), (5, 5, 1), (1, 5, 5), (5, 1, 5), *np.random.default_rng(2).random((12, 3))], float); B /= B.sum(1)[:, None]; big = ar > 0.02; S = [np.einsum('k,nkj->nj', b, T) + N * 0.004 for b in B]
    for e in E:
        for k, X in enumerate(S):
            i = np.nonzero(~seen & (big | (k < 4)))[0]; d = e - X[i]; l = np.linalg.norm(d, axis=1); d /= l[:, None]; f = np.einsum('ij,ij->i', d, N[i]) > 0.01; i, d, l = i[f], d[f], l[f]
            if len(i): h = sc.run(X[i].astype(np.float32), d.astype(np.float32), query='DISTANCE'); seen[i[h >= np.minimum(l, 1e6) - 0.01]] = True
    o = 0; left = {}
    for g, i, n in own: s = seen[o:o + n]; o += n; left.setdefault(g, [0, 0]); left[g][0] += n; left[g][1] += int(s.sum()); q = G[g]; q.keep(q.prims[i][0], q.get(q.prims[i][0]).reshape(-1, 3)[s].copy()) if not dry else None
    for g, (a, b) in left.items(): print(f'   {g:8s} {a:7,} -> {b:7,}')
    print(f'== cull: {len(T):,} -> {int(seen.sum()):,} triangles, {len(E)} eyes, {time.time() - t0:.0f}s')
    if not dry:
        for g in groups or G: G[g].write(); subprocess.run(['node', f'{ROOT}/tools/pack.mjs', G[g].path, f'{ROOT}/public/assets/undercity/alley_{g}.glb'], check=True, stdout=subprocess.DEVNULL)
if __name__ == '__main__': a = sys.argv[1:]; run([x for x in a if x != '--dry'] or None, '--dry' in a)
