"""Bracket fungus of the undercity.   /opt/kingdom/venv/bin/python blender/flora/fungus.py      after tools/flora/scatter.py lower
The scatterer decides where it grows (.build/flora/fungus.json: place on the wall, outward direction, width), here it becomes fat, wavy half discs."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'blender', 'lib'))
import numpy as np, kit
kit.reset(); r = kit.rng(5); parts = {}
HUES = dict(violet=np.array([[.50, .42, .62], [.62, .50, .74], [.86, .72, .95]]), cyan=np.array([[.30, .50, .54], [.38, .62, .64], [.66, .90, .86]]))
# profile of one bracket from the wall over the top to the lip and back underneath: distance from the wall, height, place in the colour rings, edge light
RING = [(0, .20, 0, 0), (.30, .205, .15, .1), (.58, .165, .55, .05), (.80, .105, .35, .25), (.95, .03, .85, .8), (1.0, -.045, 1.0, 1), (.93, -.105, .9, .3), (.62, -.125, .25, 0), (.25, -.21, .05, 0), (0, -.30, 0, 0)]
for i, b in enumerate(json.load(open(f'{ROOT}/.build/flora/fungus.json'))):
    P, N, w = np.array(b['at']), np.array(b['n']), b['size']; P = np.array([P[0], -P[2], P[1]]); N = np.array([N[0], -N[2], N[1]]); X = np.cross([0, 0, 1.0], N); X /= np.linalg.norm(X); Y = np.cross([0, 0, 1.0], X) * -1; n = 13; a = np.linspace(-.08, math.pi + .08, n)
    ph = r.uniform(0, 6.28, 3); wave = 1 + .06 * np.sin(a * 3 + ph[0]) + .05 * np.sin(a * 5 + ph[1]); droop = .05 * np.sin(a * 4 + ph[2]); deep = r.uniform(.78, 1.0); skew = r.uniform(-.12, .12); H = HUES[b['hue']] * [.70, .64, .74] * r.uniform(.88, 1.1); V, E, T, UV = [], [], [], []
    for d, h, c, e in RING:
        R = w / 2 * d * (1 + (wave - 1) * d); x = np.cos(a) * R + skew * w * d * .5; y = np.sin(a) * R * deep * 1.25 - .02 * w; z = h * w * (.62 + .38 * np.sin(np.clip(a, 0, math.pi)) ** .5) + droop * w * d
        if d == 0: x = np.cos(a) * w * .10; y = np.full(n, -.03 * w)                         # the root sits in the wall
        V.append(P + X * x[:, None] + Y * y[:, None] * np.sign(Y @ N) + np.array([0, 0, 1.0]) * z[:, None]); E += [e] * n; T.append(np.array([np.interp(c, [0, .5, 1], H[:, k]) for k in range(3)])[None].repeat(n, 0) * (1 if h > -.06 else .62)); UV += [(x_, d * w * .7 + (h < 0) * .4) for x_ in x]
    m = len(RING); F = [(j * n + k, (j + 1) * n + k, (j + 1) * n + k + 1, j * n + k + 1) for j in range(m - 1) for k in range(n - 1)]; V = np.concatenate(V); f0 = F[n * 2]; c = np.cross(V[f0[1]] - V[f0[0]], V[f0[2]] - V[f0[0]])
    if c[2] < 0: F = [f[::-1] for f in F]
    p = parts.setdefault(b['group'] // 6, kit.Part(f'FLO_Fungus_{b["group"] // 6}', seed=b['group'])); UV = np.array(UV); p.mesh(V, F, 'bone_plaster', [UV[q] for f in F for q in f], edge=np.array(E), vtint=np.concatenate(T))
for p in parts.values(): p.build()
kit.finish(ao=True, dist=.5, rays=32, smooth=70, occluders=()); kit.save('blender/flora/fungus.blend'); kit.export('flora/fungus.glb')
