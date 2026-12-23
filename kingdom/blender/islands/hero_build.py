"""Hero island -> public/assets/islands/hero.glb   (needs .build/islands/hero_shelves.npz and hero_under.npz from hero_body.py, and hero_south.glb)"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, math, numpy as np
import grass, kit, mesh, strata, turf
from hero_shape import *
from kit import noise
from mesh import smooth
t0 = time.time(); kit.reset(); ROCK = [np.load(kit.ROOT + f'/.build/islands/hero_{k}.npz') for k in ('shelves', 'under')]; ROCK = [[B['V'], B['T'], B['G']] for B in ROCK]
def outer(k):
    """Drops what nobody can see: the plate under the lawn and everything that is buried in the other mass."""
    V, T, G = ROCK[k]; N = mesh.vertex_normals(V, T)[1]; c = V[T].mean(1); hid = (N[:, 2] > 0.6) & (lawn_coast.inside(c[:, 0], c[:, 1]) < -5) & (c[:, 2] > top_height(c[:, 0], c[:, 1]) - 2.2); T = T[~hid]; seen = mesh.visible_from_outside(V, T, [(ROCK[1 - k][0], ROCK[1 - k][1])], rays=90)
    for _ in range(2): near = np.zeros(len(V), bool); near[T[seen].ravel()] = True; seen = near[T].any(1)   # and their neighbours: a crevice seen by few rays must not become a hole
    used, T2 = np.unique(T[seen], return_inverse=True); print('[outer]', len(ROCK[k][1]), '->', seen.sum()); return V[used], T2.reshape(-1, 3), G[used]
ROCK = [outer(0), outer(1)]

def rock_tint(P, N):
    """Slow changes only: warmer and cooler beds, cooler towards the tips, earth under the lawn. The value plan comes from strata.tones."""
    z = P[:, 2]; d = np.clip(-z / 178, 0, 1)[:, None]; bed = noise(np.c_[P[:, 0] * 0.012, P[:, 1] * 0.012, (z + 0.13 * P[:, 0]) * 0.16], 5)[:, None]; t = 1 - 0.08 * smooth(0, 0.7, bed) * [0.2, 0.7, 1.5] - 0.08 * smooth(0, 0.7, -bed) * [1.2, 0.8, 0.2]
    t = t * (1 - 0.20 * (smooth(-0.35, 0.35, noise(P / 34, 21)) * smooth(-30, -55, z))[:, None] * [1.0, 0.98, 0.85])   # whole slabs lighter and darker, 30 m at a time
    t = t * (1 - d * [0.07, 0.09, 0.05]); soil = smooth(-1.9, -0.9, z)[:, None]; return t * (1 - soil) + soil * np.array([0.60, 0.50, 0.42])
def moss(P, N): z = P[:, 2]; return smooth(0.35, 0.75, N[:, 2]) * smooth(-34, -4, z) * 0.75 * (0.5 + 0.6 * noise(P * 0.11, 9)) + 1.0 * smooth(0.22, 0.50, N[:, 2]) * smooth(-28, -44, z) * smooth(-172, -150, z) * smooth(-0.70, -0.15, noise(P * 0.07, 12)) + 0.30 * smooth(-4.5, -1.5, z) * (N[:, 2] > -0.3) * smooth(0.1, 0.6, noise(P * 0.13, 4))
def grounded(sk):
    """Plants stand on something: the finished south side, the body or the lawn. A socket over the void moves towards the island, or goes."""
    name, M, extra = sk
    if 'plant' not in name: return sk
    M = np.array(M, float); at = M[:3, 3].copy(); inward = np.r_[C0 - at[:2], 0]; inward /= np.linalg.norm(inward)
    for d in np.arange(0, 5.1, 0.5):
        P = at + inward * d; hit = SOLID.run(np.array([P + [0, 0, 2.5]], np.float32), np.array([[0, 0, -1]], np.float32), query='DISTANCE')[0]; z = P[2] + 2.5 - hit
        if P[2] > -3 and lawn_coast.inside(P[:1], P[1:2])[0] < -0.4: z = max(z, float(top_height(P[:1], P[1:2])[0]))
        if abs(z - P[2]) < 1.6: M[:3, 3] = [P[0], P[1], z - 0.03]; return name, M, extra
    print('[socket] no ground, dropped:', name); return None
def solid_ground():
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    import trimesh; sc = EmbreeScene(); parts = [V[T] for V, T, _ in ROCK]; m = trimesh.load(kit.ROOT + '/.build/islands/hero_south.glb')
    for n in m.graph.nodes_geometry: A, k = m.graph[n]; W = m.geometry[k].vertices @ A[:3, :3].T + A[:3, 3]; parts.append(np.c_[W[:, 0], -W[:, 2], W[:, 1]][m.geometry[k].faces])
    TriangleMesh(sc, np.concatenate(parts).astype(np.float32)); return sc
SOLID = solid_ground()
p = kit.Part('ISL_Hero_Rock', seed=2); [mesh.add(p, V, T, 'rock_cliff', G, rock_tint, moss, facet=strata.tones(V, T, seed=7 + k, **(dict(lift=0.05, vary=0.21, contrast=1.5) if k == 0 else dict(contrast=1.0, lift=0.05, vary=0.08, far=True)))) for k, (V, T, G) in enumerate(ROCK)]; p.build()
q = kit.Part('ISL_Hero_Turf', seed=3); w = kit.Part('ISL_Hero_Grass', seed=4)
def tufts(P): x, z = P[:, 0], -P[:, 1]; return np.where((z > 5) & (x < 62), 2.3, np.where(z > -30, 0.8, 0.3))   # per metre: dense where people and cameras come close
turf.lawn(q, lawn_coast, top_height, seed=5, step=lip_step, lip=lip_amount, grass=(w, tufts, dict(near=lambda P: (P[:, 1] < -45) & (P[:, 0] > -60) & (P[:, 0] < 40))))
# walkable top (three rings, flat inside the walls), boxes for the outcrops, places where something should grow
a = np.linspace(0, lawn_coast.n, 72, endpoint=False).astype(int); C = lawn_coast.P[a]; W = np.vstack([C0 + (C - C0) * f for f in (1.0, 0.95, 0.88)] + [C0[None]]); n = 72; F = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(2) for k in range(n)] + [(2 * n + k, 2 * n + (k + 1) % n, 3 * n) for k in range(n)]
q.collider_mesh('Hero_Top', np.c_[W, top_height(W[:, 0], W[:, 1])], F); hz = lambda x, y: float(top_height(np.array([x]), np.array([y]))[0])
for i, (x, z, k) in enumerate(OUTCROPS):
    q.collider(f'Outcrop_{i:02d}', (3.6 * k, 3.2 * k, 2.6 * k), (x, -z, hz(x, -z) - 0.3))
    for j, kind in enumerate(('grass', 'fern', 'flower')): t = i * 1.7 + j * 2.1; X, Y = x + math.cos(t) * 2.3 * k, -z + math.sin(t) * 2.1 * k; q.socket(f'SKT_plant_{kind}_{i * 3 + j + 1:02d}', (X, Y, hz(X, Y)))
for j, (x, z, y) in enumerate(((-23.6, 71.2, -1.5), (-16.4, 71.4, -1.5), (-41.5, 70.5, -5), (12.5, 77.5, -2))): q.socket(f'SKT_ivy_root_{j + 11:02d}', (x, -z, y))
for j, (x, z, y, kind) in enumerate(((17.0, 69.8, -7.6, 'fern'), (28.2, 70.4, -8.1, 'fern'), (19.3, 65.2, -0.2, 'fern'), (25.0, 65.6, -0.2, 'grass'), (-40, 70, -8.5, 'fern'), (-27.5, 71.5, -8, 'grass'))): q.socket(f'SKT_plant_{kind}_{j + 60:02d}', (x, -z, y))
q.sockets = [x for x in (grounded(x) for x in q.sockets) if x is not None]; q.build()
kit.finish(smooth=34, dist=12, strength=1.0); O = bpy.data.objects; grass.build(w)
def sector(c): a = np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])); low = c[:, 2] < -62; return np.where(low, 4 + (c[:, 0] < -22) + 2 * (c[:, 0] > 32), ((a + 135) // 90).astype(int) % 4)
mesh.chunk(O['ISL_Hero_Rock'], sector, [f'ISL_Hero_Rock_{x}' for x in ('South', 'East', 'North', 'West', 'Main', 'TipW', 'TipE')]); [mesh.chunk(O[f'ISL_Hero_{k}'], lambda c: ((np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])) + 135) // 90).astype(int) % 4, [f'ISL_Hero_{k}_{x}' for x in ('South', 'East', 'North', 'West')]) for k in ('Turf', 'Grass')]
kit.save('blender/islands/hero.blend'); kit.export('islands/hero.glb'); print('total', round(time.time() - t0, 1))
