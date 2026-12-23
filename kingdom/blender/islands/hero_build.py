"""Hero island -> public/assets/islands/hero.glb   (needs .build/islands/hero_body.npz from hero_body.py)"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, math, numpy as np
import kit, mesh, turf
from hero_shape import *
from kit import noise
from mesh import smooth
t0 = time.time(); kit.reset(); B = np.load(kit.ROOT + '/.build/islands/hero_body.npz'); V, T, G = B['V'], B['T'], B['G']

def rock_tint(P, N):
    z = P[:, 2]; d = np.clip(-z / 178, 0, 1)[:, None]; t = np.ones((len(P), 3)); bed = noise(np.c_[P[:, 0] * 0.012, P[:, 1] * 0.012, (z + 0.13 * P[:, 0]) * 0.16], 5)[:, None]
    t *= 1 - 0.09 * smooth(0, 0.7, bed) * [0.2, 0.7, 1.5] - 0.09 * smooth(0, 0.7, -bed) * [1.2, 0.8, 0.2]; t *= 1 - d * [0.20, 0.22, 0.10]; soil = smooth(-3.2, -1.2, z)[:, None]; return t * (1 - soil) + soil * np.array([0.60, 0.50, 0.42])
def moss(P, N): z = P[:, 2]; return smooth(0.45, 0.85, N[:, 2]) * smooth(-60, -8, z) * 0.75 * (0.6 + 0.5 * noise(P * 0.11, 9)) + 0.35 * smooth(-7, -2, z) * (N[:, 2] > -0.3) * smooth(0, 0.6, noise(P * 0.13, 4))
p = kit.Part('ISL_Hero_Rock', seed=2); mesh.add(p, V, T, 'rock_cliff', G, rock_tint, moss); p.build()
q = kit.Part('ISL_Hero_Turf', seed=3); turf.lawn(q, lawn_coast, top_height, seed=5, step=lip_step, lip=lip_amount)
# walkable top (three rings, flat inside the walls), boxes for the outcrops, places where something should grow
a = np.linspace(0, lawn_coast.n, 72, endpoint=False).astype(int); C = lawn_coast.P[a]; W = np.vstack([C0 + (C - C0) * f for f in (1.0, 0.95, 0.88)] + [C0[None]]); n = 72; F = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(2) for k in range(n)] + [(2 * n + k, 2 * n + (k + 1) % n, 3 * n) for k in range(n)]
q.collider_mesh('Hero_Top', np.c_[W, top_height(W[:, 0], W[:, 1])], F); hz = lambda x, y: float(top_height(np.array([x]), np.array([y]))[0])
for i, (x, z, k) in enumerate(OUTCROPS):
    q.collider(f'Outcrop_{i:02d}', (3.6 * k, 3.2 * k, 2.6 * k), (x, -z, hz(x, -z) - 0.3))
    for j, kind in enumerate(('grass', 'fern', 'flower')): t = i * 1.7 + j * 2.1; X, Y = x + math.cos(t) * 2.3 * k, -z + math.sin(t) * 2.1 * k; q.socket(f'SKT_plant_{kind}_{i * 3 + j + 1:02d}', (X, Y, hz(X, Y)))
for j, (x, z, y) in enumerate(((-23.6, 71.2, -1.5), (-16.4, 71.4, -1.5), (-41.5, 70.5, -5), (12.5, 77.5, -2))): q.socket(f'SKT_ivy_root_{j + 11:02d}', (x, -z, y))
for j, (x, z, y, kind) in enumerate(((17.0, 69.8, -7.6, 'fern'), (28.2, 70.4, -8.1, 'fern'), (19.3, 65.2, -0.2, 'fern'), (25.0, 65.6, -0.2, 'grass'), (-40, 70, -8.5, 'fern'), (-27.5, 71.5, -8, 'grass'))): q.socket(f'SKT_plant_{kind}_{j + 60:02d}', (x, -z, y))
q.build()
kit.finish(smooth=34, dist=12, strength=1.0); O = bpy.data.objects
def sector(c): a = np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])); low = c[:, 2] < -62; return np.where(low, 4 + (c[:, 0] < -22) + 2 * (c[:, 0] > 32), ((a + 135) // 90).astype(int) % 4)
mesh.chunk(O['ISL_Hero_Rock'], sector, [f'ISL_Hero_Rock_{x}' for x in ('South', 'East', 'North', 'West', 'Main', 'TipW', 'TipE')]); mesh.chunk(O['ISL_Hero_Turf'], lambda c: ((np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])) + 135) // 90).astype(int) % 4, [f'ISL_Hero_Turf_{x}' for x in ('South', 'East', 'North', 'West')])
kit.save('blender/islands/hero.blend'); kit.export('islands/hero.glb'); print('total', round(time.time() - t0, 1))
