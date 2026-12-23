"""Builds Tallow Row: python blender/undercity/build.py south|mid|arch|shop|north|ground [...]. Each group is one GLB (about 15 m of alley)."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
import houses as H, street, props as pr
import importlib

def put(name, part, m): part.name = 'UND_' + name if not part.name.startswith('UND_') else part.name; part.deform(lambda V: V @ m[:3, :3].T + m[:3, 3]); part.sockets = [(n, M if not hasattr(part, '_x') else M, e) for n, M, e in part.sockets]; return part.build()

def settle(q):
    """Plants need something to grow from: sockets that hang in the air slide to the nearest surface of their own model."""
    import trimesh
    P = [i for i, (n, M, e) in enumerate(q.sockets) if n.startswith('SKT_plant')]
    if not P: return
    V = np.concatenate(q.V); T = np.array([(f[0], f[i], f[i + 1]) for f in q.F for i in range(1, len(f) - 1)]); X = V[T]; c = X.mean(1)
    for i in P:
        n, M, e = q.sockets[i]; at = np.array(M[:3, 3], float); k = np.nonzero(np.linalg.norm(c - at, axis=1) < 2.5)[0]
        if not len(k): continue
        h = trimesh.triangles.closest_point(X[k], np.repeat(at[None], len(k), 0)); d = np.linalg.norm(h - at, axis=1); j = d.argmin()
        if 0.06 < d[j] < min(0.8, abs(at[2]) + 0.05): M = np.array(M, float); M[:3, 3] = h[j]; q.sockets[i] = (n, M, e)

def group(name, items, ground=0.0, dist=5.0, occ=()):
    """items: (part, matrix). Parts are placed, occlusion is traced between all of them, then the file is written."""
    t = time.time(); kit.reset(); pr.N[0] = 0; tris = 0
    for f in items: part, m = f(); q = kit.Part(part.name, 1); q.merge(part, m, vary=False); settle(q); tris += q.tris; q.build(); print(f'   {part.name} {part.tris:,}')
    kit.finish(ground=ground, dist=dist, rays=40); kit.save(f'blender/undercity/alley_{name}.blend'); kit.export(f'undercity/alley_{name}.glb'); print(f'== {name}: {tris:,} tris, {time.time() - t:.0f}s')

def h(name): return lambda: (H.close(getattr(H, name)()), H.at_plot(name))
def g(mod, fn): return lambda: getattr(importlib.import_module(mod), fn)()
GROUPS = dict(stall=[lambda: (importlib.import_module('stall').stall(), H.at_plot('E1'))], life_s=[lambda: (importlib.import_module('life').south(), np.eye(4)), lambda: (importlib.import_module('footbridge').walk(), importlib.import_module('footbridge').at_walk())], life_n=[lambda: (importlib.import_module('life').north(), np.eye(4))], arch=[lambda: (importlib.import_module('arch').arch(), importlib.import_module('arch').at_arch())], shop=[lambda: (importlib.import_module('alchemy').E4(), importlib.import_module('alchemy').at_shop())], face=[lambda: (importlib.import_module('face').W1(), plot(1, 176.4, 4.7, -35))], south=[h('W0'), h('E0'), h('E1')], mid=[h('W2'), h('E2')], upper=[h('W3'), h('E3')], north=[h('W4'), h('W5'), h('W6'), h('E5'), h('E6')], ground=[lambda: (street.ground(), np.eye(4)), lambda: (street.slabs(), np.eye(4)), lambda: (street.puddles(), np.eye(4))])
if __name__ == '__main__':
    for n in sys.argv[1:] or GROUPS: group(n, GROUPS[n], ground=None if n == 'ground' else 0.0)
