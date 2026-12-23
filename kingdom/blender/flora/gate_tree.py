"""Trunk, limbs and roots of the great twisted trees.   /opt/kingdom/venv/bin/python blender/flora/gate_tree.py [gate|broad|slim]

Reads the same skeleton as the leaves (tools/flora/skeleton.py). Strands of the trunk wind around a common axis like rope,
each one runs on into a limb above and into a gripping root below. Carved as one distance field, then unwrapped strand by strand,
so the bark always runs along the wood.
"""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'blender', 'lib'), os.path.join(ROOT, 'tools', 'flora')]
import numpy as np
from scipy.spatial import cKDTree
import kit, sculpt, skeleton

def bl(P): P = np.asarray(P, float); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)          # three.js axes to Blender

def frames(P):
    """Direction and one steady side vector along a path."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.zeros_like(P); s = np.cross(T[0], (.3, .8, .52)); s /= np.linalg.norm(s)
    for i in range(len(P)): s = s - T[i] * (s @ T[i]); s /= np.linalg.norm(s); S[i] = s
    return T, S, np.cross(T, S)

class Wood:
    """All curves of a tree: path, radius, how far it squeezes flat, and the length for V."""
    def __init__(self): self.c = []
    def add(self, P, R, k, kind): P = skeleton.smooth(P, 7) if len(P) < 12 else np.asarray(P, float); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); self.c.append((bl(P), R, k, kind)); return self

def build(tree, name, at, voxel, tris, seed=1, hollow=True, fresh=True):
    t0 = time.time(); kit.reset() if fresh else None; W = Wood()
    for P, R, k, kind in tree['wood']: W.add(P, R, k, kind)
    lo = np.min([(c[0] - c[1][:, None]).min(0) for c in W.c], 0) - .5; hi = np.max([(c[0] + c[1][:, None]).max(0) for c in W.c], 0) + .5
    s = sculpt.Sculpt(lo, hi, voxel=voxel); print('[tree] voxels', s.D.shape)
    for P, R, k, kind in W.c: s.tube(P, R, k=k)
    for P, R in tree.get('knots', []): s.ellipsoid(bl(P), (R, R, R * 1.15), k=R * .8)
    if hollow:
        for P, r, rot in tree['hollow']: s.ellipsoid(bl(P), r, r=rot, op='cut', k=.16)
    # which curve does a point belong to: for bark direction and ridges
    Q = np.concatenate([c[0] for c in W.c]); QR = np.concatenate([c[1] for c in W.c]); ci = np.concatenate([np.full(len(c[0]), i) for i, c in enumerate(W.c)]); F = [frames(c[0]) for c in W.c]; T = np.concatenate([f[0] for f in F]); A = np.concatenate([f[1] for f in F]); B = np.concatenate([f[2] for f in F])
    L = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[0], axis=0), axis=1))] for c in W.c]); tree_ = cKDTree(Q)
    def local(P):
        d, j = tree_.query(P, k=6); e = d - QR[j] ; b = np.argmin(e, 1); j = j[np.arange(len(P)), b]; v = P - Q[j]; h = (v * T[j]).sum(1); return j, L[j] + h, np.arctan2((v * B[j]).sum(1), (v * A[j]).sum(1)), QR[j]
    def ridges(P):
        j, v, a, r = local(P); n = np.maximum(3, np.round(r * 9)); w = a * n + 1.5 * np.sin(v * .9 + ci[j]) + v * .35; g = kit.noise(np.c_[v * .8, a * 1.5, ci[j] * 7.0], 3)
        rope = np.abs(np.sin(w * .5)); return np.clip(r * .20, .015, .085) * (rope * 1.5 - .85 + .5 * g)
    s.displace(ridges, .10)
    V0, T0 = s.surface(); foc = lambda P: np.clip(1 - (P[:, 2] - lo[2]) / 9.0, 0, 1) * .6; V, F_ = sculpt.decimate(V0, T0, tris, foc)
    N = np.zeros_like(V); X = V[F_]; fn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); np.add.at(N, F_.ravel(), np.repeat(fn, 3, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    cav = s.cavity(V, .16); wide = s.cavity(V, .5); G = np.clip((-cav - .10) / .30, 0, 1) * .85
    # bark: V along the curve, U around it. Every triangle uses ONE curve, so nothing is smeared where limbs meet
    C = X.mean(1); j, _, _, r = local(C); uv = np.zeros((len(F_), 3, 2)); c = Q[j][:, None]; d = X - c; v = L[j][:, None] + (d * T[j][:, None]).sum(2); x, y = (d * A[j][:, None]).sum(2), (d * B[j][:, None]).sum(2); a = np.arctan2(y, x); a0 = np.arctan2(((C - Q[j]) * B[j]).sum(1), ((C - Q[j]) * A[j]).sum(1))[:, None]; a = a0 + (a - a0 + math.pi) % (2 * math.pi) - math.pi
    RR = np.array([np.clip(np.round(np.median(c[1]) * 2 * math.pi * 2) / 2, .5, 8) / (2 * math.pi) for c in W.c])[ci[j]][:, None]      # one width per curve, a whole number of half metres
    uv[..., 0] = a * RR + ci[j][:, None] * .37; uv[..., 1] = v + ci[j][:, None] * .71
    up = N[:, 2]; north = np.clip(N @ np.array([.45, .75, .5]), 0, 1); low = np.clip(1 - (V[:, 2] - at_ground(tree)) / 3.4, 0, 1)
    wear = np.clip((.75 * low * (.35 + .65 * np.clip(up + .35, 0, 1)) + .55 * np.clip(up - .35, 0, 1) + .45 * north * (kit.noise(V * .55, 5) > -.1)) * (.75 + .5 * np.clip(wide, 0, 1)), 0, .85)
    h = V[:, 2:3] / 14; tint = np.clip(np.array([[1.02, .98, .96]]) * (1 + .10 * kit.noise(V * .8, 8)[:, None]) * (1 - .30 * np.clip(wide, 0, 1)[:, None]), 0, 2); p = kit.Part(name, seed=seed)
    rnd = np.array([kit.rng(i + 5).random() for i in range(len(W.c))])[ci[j]]; p.mesh(V, F_.tolist(), 'bark', uv.reshape(-1, 2), G, (1, 1, 1), rnd, wear, kit.mat4(bl(at)), tint)
    if tree.get('collide'):
        for i, (q, z, r, hh) in enumerate(tree['collide']): p.collider(f'{name}_{i}', (r * 2, r * 2, hh), tuple(bl(np.asarray(at) + q) + [0, 0, z]))
    for k, q in enumerate(tree.get('sockets', [])): p.socket(q[0], bl(np.asarray(at) + q[1]), scale=q[2])
    p.build(); kit.finish(dist=4, smooth=62) if fresh else None; print(f'[tree] {name}: {len(F_):,} tris, {time.time() - t0:.1f}s')

def at_ground(tree): return tree.get('ground', 0.0)

if __name__ == '__main__':
    import json
    which = sys.argv[1] if len(sys.argv) > 1 else 'gate'; lay = json.load(open(f'{ROOT}/src/world/layout.json')); t = getattr(skeleton, which)()
    at = np.array(lay['tree']['pos'], float) - [0, 300, 0] if which == 'gate' else np.zeros(3)
    if which == 'gate':
        H = skeleton.ground_of([f'{ROOT}/.build/islands/{f}.glb' for f in ('hero', 'ledge')], at); t = skeleton.woodwork(t, seed=5, ground=H, spill=(78, 118, 40))
        t.update(voxel=.055, tris=17000, ground=-.3, collide=[((.3, 0, 0), -1, 1.0, 5.0)], hollow=[(t['axis'][16] + skeleton.NEAR * .62 + [0, -.1, 0], (.34, .40, .80), (6, 0, -36))], knots=[(t['axis'][30] - skeleton.RIGHT * .55, .30), (t['axis'][24] + skeleton.RIGHT * .5 + skeleton.NEAR * .3, .26)])
    build(t, f'FLO_Tree_{which.capitalize()}', at, t['voxel'], t['tris'], hollow='hollow' in t); kit.save(f'blender/flora/{which}_tree.blend'); kit.export(f'flora/tree_{which}.glb')
