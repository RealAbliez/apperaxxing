"""Bakes the leaves of all trees, shrubs and far trees.   /opt/kingdom/venv/bin/python tools/flora/trees.py      then blender/flora/small_trees.py
Writes flora/trees.bin and .build/flora/places.json (where the small trees stand, for the wood)."""
import json, math, time
import numpy as np
from cards import Cards, Group, LAYOUT, write
from canopy import crown
from skeleton import Mass
from world import World, ROOT
import skeleton

HERO = np.array(LAYOUT['anchors']['hero'], float); GREENS = [(1, 1, 1), (1.08, 1.02, .84), (.90, 1.0, 1.04), (1.04, .98, .92)]

def ground(W, x, z, top=90.0):
    t, f = W.cast(np.array([[x, top, z]]), np.array([[0, -1.0, 0]])); return (top - t[0], W.mat[f[0]]) if f[0] >= 0 else (np.nan, '')

def tower_trees(W):
    """Trees on the roof garden and on the broken tower: at the sockets SKT_plant_tree_* (scale = size), or on the tower tops as long as there are none."""
    sk = [(np.asarray(m)[:3, 3].copy(), float(np.linalg.norm(np.asarray(m)[:3, 0])), e) for n, m, e in W.sockets if n.startswith('SKT_plant_tree')]; out = []
    if not sk:
        for t in LAYOUT['heroCastle']['towers']:
            if t.get('top') in ('garden', 'broken'): sk.append((np.array(t['pos'], float) + [0, t['h'] + (.2 if t['top'] == 'garden' else -1.5), 0], 1.0, {}))
        print('[trees] no SKT_plant_tree sockets, using the tower tops')
    for i, (p, s, e) in enumerate(sorted(sk, key=lambda q: (q[0][0], q[0][2]))):
        h = float(e['height']) * 1.28 if 'height' in e else (9.8, 7.6, 10.4, 6.5)[i % 4] * s; out.append((('broad', 'broad', 'broad', 'slim')[i % 4], (14, 31, 23, 12)[i % 4], h, p - [0, .06, 0])); print('[trees] tower tree', p.round(1), round(h, 1))
    return out

if __name__ == '__main__':
    t = time.time(); g = skeleton.gate(); C = crown(g['masses'], g['leaf'], g['density'], seed=4, warm_at=(skeleton.sdy(-5.6, .8, 8.4), 1.7, .5), tints=[(1.05, 1.02, .92), (1.03, 1, .95), (.95, 1.0, 1.02), (1.0, 1.0, .98), (1.04, .98, .92)]); hero = Cards().extend(C, move=LAYOUT['tree']['pos'])
    # old man's beard: thin shoots that hang from the undersides
    r = np.random.default_rng(6); vines = Cards()
    for m in g['masses'][:5]:
        n = int(2.6 * m.r[0]); a = r.uniform(0, 6.28, n); q = np.sqrt(r.uniform(.1, .85, n)); P = m.at + np.stack([np.cos(a) * q * m.r[0], -m.r[1] * .55 * np.sqrt(1 - q * q * .8), np.sin(a) * q * m.r[2]], 1); f = np.stack([np.cos(a), np.zeros(n), np.sin(a)], 1)
        vines.add(P + np.array([0, .3, 0]), np.array([0, -1.0, 0]) + r.normal(0, .05, (n, 3)), f, r.uniform(.8, 2.3, n), list(np.where(r.random(n) < .5, 'strand0', 'strand1')), f + [0, .2, 0], .62, 0, 0, .42, .35, 0, 1, (.72, .80, .74))
    vines = Cards().extend(vines, move=LAYOUT['tree']['pos'])
    near, far, places = Cards(), Cards(), []; W = World(['islands/hero*.glb', 'castles/*.glb'])
    for i, (style, seed, h, x, z, turn, _) in enumerate(skeleton.PLACES):
        y, mat = ground(W, x, z)
        if not np.isfinite(y) or abs(y) > 1.6: print('[trees] no ground for', style, x, z, y, mat); continue
        k = skeleton.tree(seed, h, style); tint = np.array(GREENS[i % 4]); near.extend(crown(k['masses'], k['leaf'], k['density'] * .8, seed=seed, tints=[tint, tint * .97, tint * [1.04, 1, .92]]), move=HERO + [x, y - .05, z]); places.append(dict(style=style, seed=seed, h=h, at=[x, y - .05, z], far=0))
    for i, (style, seed, h, at_) in enumerate(tower_trees(W)):
        k = skeleton.tree(seed, h, style); tint = np.array(GREENS[(i + 1) % 4]) * 1.04; near.extend(crown(k['masses'], k['leaf'] * 1.05, k['density'] * .9, seed=seed, tints=[tint, tint * .96, tint * [1.05, 1, .90]]), move=HERO + at_); places.append(dict(style=style, seed=seed, h=h, at=[float(v) for v in at_], far=0))
    for isl in LAYOUT['islands']:
        n = skeleton.FAR.get(isl['id'], 0)
        if not n: continue
        W = World([f"islands/{isl['id']}.glb"]) if n else None; r = np.random.default_rng(isl['seed'] + 3); R = np.array(isl['radius'], float); at = np.array(isl['pos'], float); got = []; big = isl.get('far', False)
        for style, seed, h, x, z in skeleton.ISLE.get(isl['id'], []):
            y, mat = ground(W, x, z, 200); k = skeleton.tree(seed, h, style); c = np.array(GREENS[1]); got.append((x, z)); near.extend(crown(k['masses'], k['leaf'], .95, seed=seed, tints=[c, c * .95]), move=at + [x, y - .1, z]); places.append(dict(style=style, seed=seed, h=h, at=(at - HERO + [x, y - .1, z]).tolist(), far=0)); n += 1
        for _ in range(200):
            if len(got) >= n * (2 if big else 1): break
            a = r.uniform(0, 6.28); q = r.uniform(.25, .80); x, z = math.cos(a) * R[0] * q, math.sin(a) * R[1] * q
            if isl['id'] == 'halfway' and (z < 1 or abs(x) < 4 or q < .5): continue
            y, mat = ground(W, x, z, 200)
            if mat != 'turf' or any(math.hypot(x - u, z - v) < (5 if not big else 10) for u, v in got): continue
            got.append((x, z)); h = r.uniform(5.5, 10) * (1.7 if big else 1) * (.62 if isl['id'] == 'halfway' else 1); style = 'broad' if r.random() < .6 else 'slim'; seed = int(r.integers(20, 90)); k = skeleton.tree(seed, h, style); c = np.array(GREENS[int(r.integers(0, 4))]); full = isl['id'] == 'halfway'
            (near if full else far).extend(crown(k['masses'], k['leaf'] * (1 if full else 2.5), .9 if full else .62, seed=seed, tints=[c, c * .95], twigs=.05, fill=full), move=at + [x, y - .1, z]); places.append(dict(style=style, seed=seed, h=h, at=(at - HERO + [x, y - .1, z]).tolist(), far=0 if full else 1))
        for _ in range(n * 4):                                                 # bushes around them, so the far lawns are not bare
            a = r.uniform(0, 6.28); q = r.uniform(.3, .92); x, z = math.cos(a) * R[0] * q, math.sin(a) * R[1] * q; y, mat = ground(W, x, z, 200)
            if mat != 'turf' or isl['id'] == 'halfway': continue
            s = r.uniform(.9, 2.2) * (1.6 if big else 1); far.extend(crown([Mass((0, s * .45, 0), (s, s * .75, s), int(r.integers(1, 999)), 4)], s * .85, .55, seed=int(r.integers(1, 999)), tints=[np.array(GREENS[int(r.integers(0, 4))]) * r.uniform(.85, 1.05)], twigs=0, fill=False), move=at + [x, y, z])
    json.dump(places, open(f'{ROOT}/.build/flora/places.json', 'w')); print(f'[trees] gate {hero.n}, near {near.n}, far {far.n} cards, {time.time() - t:.1f}s'); write('flora/trees.bin', [Group('canopy', 'card', hero, 0), Group('hang', 'card', vines, 0), Group('canopy', 'card', near, 70), Group('far', 'quad', far, 250)])
