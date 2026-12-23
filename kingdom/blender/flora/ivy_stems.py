"""Old wood of the ivy.   /opt/kingdom/venv/bin/python blender/flora/ivy_stems.py      after tools/flora/grow_ivy.py
The grower writes the paths of the thick stems, here they become knotty wood."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'blender', 'lib'))
import numpy as np, kit
kit.reset(); D = np.load(f'{ROOT}/.build/flora/ivy_wood.npz'); at = 0; parts = {}; r = kit.rng(2)
for n in D['n']:
    P, R = D['P'][at:at + n], D['R'][at:at + n]; at += n; P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); k = R > .010; P, R = P[k], R[k]
    if len(P) < 5: continue
    q = np.r_[np.arange(0, len(P) - 1, 2), len(P) - 1]; S = P.copy(); S[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; P, R = S[q], R[q] * r.uniform(.8, 1.3, len(q)); R[-1] *= .4
    key = tuple(np.floor(P[0, :2] / 22).astype(int)); p = parts.setdefault(key, kit.Part(f'FLO_IvyWood_{len(parts)}', seed=len(parts))); p.tube(P, R, 'bark', seg=6 if R[0] > .04 else 5, caps=False, edge=np.tile([.5, .1, .3, .1, .2, .1][:6 if R[0] > .04 else 5], len(P)), tint=(1.12, 1.05, .98))
for p in parts.values(): p.build()
kit.finish(ao=True, dist=.6, rays=24, occluders=()); kit.save('blender/flora/ivy_stems.blend'); kit.export('flora/ivy_stems.glb')
