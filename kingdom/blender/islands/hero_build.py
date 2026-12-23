"""Hero island -> public/assets/islands/hero.glb   (needs .build/islands/hero_body.npz from hero_body.py)"""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/islands', '/home/user/apperaxxing/kingdom/blender/lib']
import bpy, numpy as np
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
q = kit.Part('ISL_Hero_Turf', seed=3); turf.lawn(q, lawn_coast, top_height, seed=5, step=lip_step, lip=lip_amount); q.build()
kit.finish(smooth=34, dist=12, strength=1.0); O = bpy.data.objects
def sector(c): a = np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])); low = c[:, 2] < -62; return np.where(low, 4 + (c[:, 0] < -22) + 2 * (c[:, 0] > 32), ((a + 135) // 90).astype(int) % 4)
mesh.chunk(O['ISL_Hero_Rock'], sector, [f'ISL_Hero_Rock_{x}' for x in ('South', 'East', 'North', 'West', 'Main', 'TipW', 'TipE')]); mesh.chunk(O['ISL_Hero_Turf'], lambda c: ((np.degrees(np.arctan2(c[:, 1] - 8, c[:, 0])) + 135) // 90).astype(int) % 4, [f'ISL_Hero_Turf_{x}' for x in ('South', 'East', 'North', 'West')])
kit.save('blender/islands/hero.blend'); kit.export('islands/hero.glb'); print('total', round(time.time() - t0, 1))
