"""Contact shadows between models of different makers. Owned by the lead, run after models changed.

    /opt/kingdom/venv/bin/python tools/bake_world.py upper            # or lower, or a list of raw files: a.glb b.glb
        [--dist 4] [--rays 48] [--dry]

Every maker bakes occlusion (Paint.R) for their own model only, so walls would meet rock without any shadow. This traces all models of one world
together and darkens vertices that have a neighbour from another file within --dist metres. The maker's raw file in .build/<area>/ stays untouched;
the result goes to .build/joined/<area>/ and is packed into public/assets/<area>/. Running it twice gives the same result."""
import json, os, re, struct, subprocess, sys, time
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# drawn many times or in other places than they were modelled, so the model file does not know its neighbours
LOOSE = ('castles/bridge_stones.glb', 'islands/chain.glb', 'islands/rocks.glb', 'undercity/land_houses.glb')
WORLDS = {'upper': ('castles/corner.ts', 'castles/bridge.ts', 'islands/index.ts'), 'lower': ('undercity/alley.ts', 'undercity/landmarks.ts')}
TYPES = {5121: (np.uint8, 255.0), 5123: (np.uint16, 65535.0), 5125: (np.uint32, 1.0), 5126: (np.float32, 1.0)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
NO_SHADE = ('glow', 'water', 'leaf', 'foam', 'mist')


class Glb:
    def __init__(self, path):
        b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; self.path, self.js = path, json.loads(b[20:20 + n]); m = struct.unpack_from('<I', b, 20 + n)[0]; self.bin = bytearray(b[28 + n:28 + n + m])

    def view(self, i):
        """Writable array on the file's own bytes."""
        a = self.js['accessors'][i]; v = self.js['bufferViews'][a['bufferView']]; t, _ = TYPES[a['componentType']]; w = WIDTH[a['type']]; off = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or t().itemsize * w
        return np.ndarray((a['count'], w), t, self.bin, off, (s, t().itemsize)), TYPES[a['componentType']][1]

    def meshes(self):
        """(node name, world matrix, primitive) for every mesh that is not a collider."""
        N = self.js['nodes']
        def walk(i, M):
            n = N[i]
            if 'matrix' in n: L = np.array(n['matrix'], float).reshape(4, 4).T
            else:
                x, y, z, w = n.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
                L = np.eye(4); L[:3, :3] = R * np.array(n.get('scale', (1, 1, 1))); L[:3, 3] = n.get('translation', (0, 0, 0))
            M = M @ L
            if 'mesh' in n and not n.get('name', '').startswith('COL_'):
                for p in self.js['meshes'][n['mesh']]['primitives']: yield n.get('name', ''), M, p
            for c in n.get('children', ()): yield from walk(c, M)
        for r in self.js['scenes'][self.js.get('scene', 0)]['nodes']: yield from walk(r, np.eye(4))

    def material(self, p): return self.js['materials'][p['material']]['name'] if 'material' in p else ''

    def write(self, path):
        j = json.dumps(self.js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = bytes(self.bin) + b'\0' * (-len(self.bin) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(b), len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)


def scene(tris): s = EmbreeScene(); TriangleMesh(s, np.concatenate(tris).astype(np.float32)); return s

def hemisphere(N, rays, spin):
    k = np.arange(rays) + 0.5; ph, ct, st = k * 2.399963, np.sqrt(1 - k / rays), np.sqrt(k / rays); c, s = np.cos(spin)[:, None], np.sin(spin)[:, None]; dx, dy = st * (np.cos(ph) * c - np.sin(ph) * s), st * (np.cos(ph) * s + np.sin(ph) * c)
    T = np.cross(N, np.where(np.abs(N[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; B = np.cross(N, T); return dx[..., None] * T[:, None] + dy[..., None] * B[:, None] + ct[None, :, None] * N[:, None]

def trace(sc, P, N, rays, spin):
    out = np.empty((len(P), rays), np.float32)
    for a in range(0, len(P), 20000): q = slice(a, a + 20000); d = hemisphere(N[q], rays, spin[q]); o = np.repeat(P[q] + N[q] * 0.025, rays, 0); out[q] = sc.run(o.astype(np.float32), d.reshape(-1, 3).astype(np.float32), query='DISTANCE').reshape(-1, rays)
    return out


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d; dist, rays, t0 = opt('--dist', 4.0), opt('--rays', 48), time.time()
    if a and a[0] in WORLDS:
        names = []
        for f in WORLDS[a[0]]:
            t = open(f'{ROOT}/src/modules/{f}').read(); found = re.findall(r"'([\w-]+/[\w./-]+\.glb)'", t)
            for block, folder, tail in re.findall(r"\[([^\[\]]*)\]\.map\(\(\w+\) => `([\w./-]*)\$\{\w+\}([\w-]*\.glb)`\)", t): found += [folder + n + tail for n in re.findall(r"'([\w-]+)'", block)]
            names += [n for n in dict.fromkeys(found) if n not in names and n not in LOOSE]
        paths = [f'{ROOT}/.build/{n}' for n in names]; missing = [p for p in paths if not os.path.exists(p)]; paths = [p for p in paths if p not in missing]
        if missing: print('[world] no raw file for', ', '.join(os.path.relpath(p, ROOT) for p in missing))
    else: paths = [os.path.abspath(p) for p in a if p.endswith('.glb')]
    files = [Glb(p) for p in paths]; tris = []
    for g in files:
        t = []
        for _, M, p in g.meshes():
            if g.material(p).startswith(NO_SHADE): continue
            V = g.view(p['attributes']['POSITION'])[0].astype(float) @ M[:3, :3].T + M[:3, 3]; t.append(V[g.view(p['indices'])[0].ravel().astype(int)].reshape(-1, 3, 3))
        tris.append(np.concatenate(t) if t else np.zeros((0, 3, 3)))
    whole = scene([t for t in tris if len(t)]); print(f'[world] {len(files)} files, {sum(map(len, tris)):,} triangles, loaded in {time.time() - t0:.1f} s')
    for i, g in enumerate(files):
        t1 = time.time(); others = [t for j, t in enumerate(tris) if j != i and len(t)]
        if not others: continue
        near, changed, total = scene(others), 0, 0
        for _, M, p in g.meshes():
            at = p['attributes']
            if 'COLOR_0' not in at or g.material(p).startswith(NO_SHADE): continue
            V = g.view(at['POSITION'])[0].astype(float) @ M[:3, :3].T + M[:3, 3]; N = g.view(at['NORMAL'])[0].astype(float) @ np.linalg.inv(M[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; key, inv = np.unique(np.round(np.c_[V * 200, N * 8]).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); first = np.zeros(len(key), int); first[inv] = np.arange(len(V)); P, Q = V[first], N[first]; total += len(P)
            spin = np.random.default_rng(1).uniform(0, 6.283, len(P)); cand = np.nonzero((trace(near, P, Q, 14, spin) < dist).any(1))[0]
            if not len(cand): continue
            h = trace(whole, P[cand], Q[cand], rays, spin[cand]); ao = np.ones(len(P)); ao[cand] = np.clip(1 - 1.25 * np.mean(np.clip(1 - h / dist, 0, 1) ** 0.7, 1), 0.06, 1); C, unit = g.view(at['COLOR_0']); old = C[:, 0] / unit; new = np.minimum(old, ao[inv]); changed += int((new < old - 0.02).sum()); C[:, 0] = np.round(new * unit) if unit > 1 else new
        rel = os.path.relpath(g.path, f'{ROOT}/.build'); print(f'[world] {rel}: {changed:,} of {total:,} vertices darkened by neighbours, {time.time() - t1:.1f} s')
        if '--dry' in a: continue
        out = f'{ROOT}/.build/joined/{rel}'; g.write(out); subprocess.run(['node', f'{ROOT}/tools/pack.mjs', out, f'{ROOT}/public/assets/{rel}'], check=True)
    print(f'[world] done in {time.time() - t0:.1f} s')


main()
