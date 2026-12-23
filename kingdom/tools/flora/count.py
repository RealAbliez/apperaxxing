"""Triangles and cards of all plants from every review camera, counted like src/modules/flora/index.ts draws them.   python tools/flora/count.py [high|low]"""
import json, math, re, struct, sys
import numpy as np
from cards import LAYOUT, ROOT
Q = dict(high=(1, 1), medium=(.7, .85), low=(.4, .6))[sys.argv[1] if len(sys.argv) > 1 else 'high']; src = open(f'{ROOT}/src/modules/flora/index.ts').read()
tab = lambda name: {k: [float(x) for x in v.split(',')] for k, v in re.findall(r'(\w+): \[?([\d., ]+?)\]?[,\s]*(?=\w+:|\}|$)', re.search(name + r'[^=]*= \{(.*?)\};', src, re.S)[1].replace('\n', ' '))}
LOD, REACH = tab('const LOD'), tab('const REACH'); SWAP = float(re.search(r'SWAP = (\d+)', src)[1]); TRI = dict(quad=2, card=4, leaf=8, fold=4, long=10); G = []
for f in ('trees', 'ivy', 'ground', 'lees'):
    b = open(f'{ROOT}/public/assets/flora/{f}.bin', 'rb').read(8 + (1 << 22)); n = struct.unpack('<I', b[4:8])[0]; G += [(f, g['look'], TRI[g['grid']], c['n'], c['ball'], g.get('zone', 0)) for g in json.loads(b[8:8 + n])['groups'] for c in g['chunks']]
for cam in ('s_hero', 's_bridge', 's_court', 's_down', 's_alley', 's_up'):
    c = LAYOUT['cameras'][cam]; p = np.array(c['pos'], float); z = np.array(c['look'], float) - p; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, z); t = math.tan(math.radians(c['fov'] / 2)); N = [z] + [(z * t * a + s * v) / math.hypot(t * a, 1) for v, a in ((x, 16 / 9), (y, 1)) for s in (1, -1)]; out = {}; calls = 0; cc = {}
    for f, look, tri, n, (X, Y, Z, R), zn in G:
        h_, z_, x_ = p[1] - 300, p[2], p[0]; hid = 0 if h_ < -1 else (1 if h_ < 14 + .18 * (z_ - 66) else 0) if z_ > 70 else 2 if h_ < 11.5 and 12 < z_ < 60 and -36 < x_ < 44 and z_ < 63 - max(0, x_ + 6) * .15 and x_ > -58 + z_ * .45 else 0          # like hiddenZone() in index.ts
        if hid and zn == hid: continue
        d = np.array([X, Y, Z]) - p; D = max(0, np.linalg.norm(d) - R)
        if any(d @ v < -R for v in N) or D > REACH.get(look, [1e9])[0] or (look == 'clump' and D + 2 * R <= SWAP - 8): continue
        a, b, k = LOD[look]; a, b = a * Q[1], b * Q[1]; s = min(1, max(0, (D - a) / (b - a))); q = Q[0]; dens = min(1, .2 + .8 * q) if look in ('mass', 'clump', 'far', 'canopy') else max(.5, q)
        out[f + '/' + look] = out.get(f + '/' + look, 0) + math.ceil(n * min(1, (1 + (k - 1) * s * s * (3 - 2 * s)) * dens)) * tri; calls += 1; cc[f + '/' + look] = cc.get(f + '/' + look, 0) + 1
    print(f'{cam:9s} {sum(out.values()) / 1000:6.0f}k  {calls} calls  ' + '  '.join(f'{k} {v / 1000:.0f}({cc[k]})' for k, v in sorted(out.items(), key=lambda q: -q[1])))
