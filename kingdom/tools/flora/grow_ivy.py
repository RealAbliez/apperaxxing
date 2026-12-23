"""Ivy on the real walls.   /opt/kingdom/venv/bin/python tools/flora/grow_ivy.py      (then blender/flora/ivy_stems.py for the wood)

`guides()` is the drawing: tongues of ivy as lines on the walls with a width, each with the reason why it grows there. From a line grow
a main stem and side shoots that creep over the real surface (stones, ledges, over the top of a parapet and down its other side).
Leaves cover the surface around the wood: big and dark near old stems, small and light at the tips, puffed up in cushions,
laid like roof tiles. Where the wall ends below them, strands hang free. Reads .build/castles and .build/islands, writes flora/ivy.bin.
"""
import json, math, sys, time
import numpy as np
from scipy.spatial import cKDTree
from cards import INDEX, SUN, Cards, Group, LAYOUT, by_zone, unit, write
from eye import rays
from skeleton import smooth
from world import World, read_glb, thin, ROOT

UP = np.array([0, 1.0, 0]); HERO = np.array(LAYOUT['anchors']['hero'], float)
TOWER = next(t for t in LAYOUT['heroCastle']['towers'] if t['id'] == 'ivy'); TC = np.array(TOWER['pos'], float)

def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

class Tongue:
    """pts: places near the surface (hero space), width at every place (m). out = 1: leaves stand away from the wall, for places seen from above. bare = 0 thick carpet .. 1 thin veil. leaf = size of the leaves, sun = 0 keeps them in the shade. drop = how far strands may hang below an edge (m). wood = radius of the stem at the foot."""
    def __init__(self, pts, width, bare=.35, wood=.05, tint=(1, 1, 1), snap=2.2, leaf=1.0, out=0.0, sun=1.0, drop=2.6): self.leaf, self.out, self.sun, self.drop = leaf, out, sun, drop; self.P, self.w, self.bare, self.wood, self.tint, self.snap = np.asarray(pts, float), np.asarray(width, float), bare, wood, np.asarray(tint, float), snap; self.stem, self.flush, self.flat = False, None, 0.0

W_NAMES = []

def tower(*q):
    """(degrees around the tower, height): 0 = east, 90 = south, 180 = west. The foot is wider than the shaft."""
    out = []
    for a, y in q: r = np.interp(y, [-14, 0, 7, 14, 40], [9.6, 8.9, 7.5, 6.9, 6.7]); out.append(TC + [math.cos(math.radians(a)) * r, y, math.sin(math.radians(a)) * r])
    return out

def bridge(*q):
    """(share of the length 0 at the gate .. 1, side: -1 west, 1 east in metres from the middle, height above the deck)."""
    b = LAYOUT['bridges'][0]; a, c = np.array(b['from'], float) - HERO, np.array(b['to'], float) - HERO; d = c - a; s = np.array([-d[2], 0, d[0]]); s /= np.linalg.norm(s); s = -s if s[0] < 0 else s
    return [a + d * t + s * o + [0, h + b['arch'] * 4 * t * (1 - t) * .4, 0] for t, o, h in q]

def seen(W, cam, px, far=8.0):
    """Places on the raw models at picture positions of a camera, so a drawing in the picture survives every rebuild."""
    o, d = rays(cam, px); o = o - HERO; t, f = W.cast(np.broadcast_to(o, d.shape), d); k = (f >= 0) & (t < far); return (o + d * t[:, None])[k]

def guides(W):
    T = []
    # ivy tower: two old roots at the south foot, one climbs past the window, one crosses to the balcony, a third lives in the shade of the west side
    T += [Tongue(tower((66, -.2), (63, 4), (58, 9), (56, 14), (60, 19), (67, 23.6)), (2.8, 3.1, 2.5, 1.7, 1.2, .5), .22, .07),
          Tongue(tower((70, -.2), (84, 2.6), (98, 6.2), (105, 10.6), (102, 15.4), (105, 19.4), (111, 22.0)), (2.9, 3.4, 3.0, 2.1, 1.4, 1.2, .9), .22, .065),
          Tongue(tower((120, -1.5), (134, 2), (149, 5), (157, 9), (152, 13), (156, 16)), (2.6, 3.0, 2.6, 1.8, 1.1, .4), .28, .055),
          Tongue(tower((92, -.4), (100, 1.4), (110, 3.6), (120, 6.4), (127, 9.0)), (3.0, 3.0, 2.4, 1.5, .5), .22, .05), Tongue(tower((75, -.4), (74, 3.4), (72, 7.4), (68, 11), (70, 13.6)), (2.6, 2.6, 2.1, 1.3, .4), .25, .05),
          Tongue(tower((56, -.2), (44, 2.4), (33, 5.6), (24, 8.4), (22, 12)), (1.6, 1.7, 1.2, .8, .3), .35, .045),
          Tongue(tower((76, .4), (80, -3), (88, -6.5), (84, -9.5)), (2.4, 2.0, 1.3, .4), .40, .04), Tongue(tower((116, .2), (120, -4), (112, -8)), (2.0, 1.5, .5), .45, .035),
          # inner side, seen from the terrace
          Tongue(tower((-84, -.1), (-90, 3.6), (-98, 7.6), (-93, 11.6), (-88, 15)), (1.9, 2.1, 1.7, 1.1, .4), .30, .05), Tongue(tower((-20, -.1), (-8, 4), (-12, 8), (-2, 12.5), (-8, 17)), (1.7, 1.9, 1.4, .9, .3), .35, .045)]
    # gatehouse: a veil over its left shoulder where the tower keeps it in the shade, one thin arm at the right foot, and the court side
    T += [Tongue([(-26.6, 19.5, 69.6), (-26.9, 16, 70.3), (-26.7, 12, 70.4), (-26.9, 8, 70.6), (-26.4, 5, 70.8)], (1.6, 1.7, 1.3, .9, .3), .35, .04, snap=2.6), Tongue([(-13.0, -.1, 71), (-13.0, 3, 70.6), (-13.4, 6.4, 70.4), (-13.0, 9.5, 70.2)], (1.3, 1.3, .8, .3), .4, .04, snap=2.6),
          Tongue([(-13.2, -.1, 62.0), (-13.0, 4, 62.0), (-13.6, 8, 62.0), (-13.2, 11.4, 62.0), (-14.4, 14, 62.0)], (1.6, 1.7, 1.2, .8, .3), .3, .05, snap=2.6)]
    # curtain walls: old roots behind the tree and in the corners, curtains that pour over the top
    def wall(k, out, *q): w = LAYOUT['heroCastle']['walls'][k]; a, b = np.array([w['from'][0], 0, w['from'][1]], float), np.array([w['to'][0], 0, w['to'][1]], float); d = unit(b - a); n = np.array([-d[2], 0, d[0]]); n = n if n[2] > 0 or (abs(n[2]) < .5 and n[0] < 0) else -n; return [a + d * s + n * out * 1.75 + [0, y, 0] for s, y in q]
    r = np.random.default_rng(8)
    def climb(root, h, w, drift, seed, bare=.28): q = np.random.default_rng(seed); n = 6; y = np.linspace(0, 1, n); return Tongue([root + drift * (.9 * math.sin(k * 1.9 + seed) + q.normal(0, .3)) * (k > 0) + UP * h * k / (n - 1) for k in range(n)], np.interp(y, [0, .25, .6, 1], [w * .9, w, w * .7, w * .18]), bare, .05, snap=2.6)
    def plant(k, s, h, w, fingers, seed, out=1, over=False):
        """One old plant on a curtain wall: a broad skirt round the trunk, from it fingers of different height. over: the main finger pours over the battlements."""
        q = np.random.default_rng(seed); y = np.array([-.3, .10 * h, .30 * h, .55 * h, .80 * h, h]); lay = lambda y: out * (1 + .45 * np.exp(-max(y, 0) / 4)); at = lambda ss, yy: [wall(k, lay(b), (a, b))[0] for a, b in zip(ss, yy)]; sw = lambda n, m: np.cumsum(np.r_[0, q.normal(m, .28, n - 1)])
        T.append(Tongue(at(s + sw(6, q.uniform(-.25, .25)), y), w * np.array([1, 1.08, .86, .60, .42, .34 if over else .14]), .16, .075, snap=2.9))
        if over: T.append(Tongue(at(s + np.array([.2, .5, -.2, .3]), (15.5, 13.2, 10.6, 8.4)), w * np.array([.85, .8, .5, .15]), .2, .035, snap=2.9))
        for side, reach, top in fingers: n = 5; f = np.linspace(0, 1, n); T.append(Tongue(at(s + side * (w * .28 + reach * f ** .8) + q.normal(0, .16, n), -.3 + (top + .3) * f), w * np.array([.72, .76, .52, .32, .10]), .22, .05, snap=2.9))
    def espalier(k, s, h, w, skirt, arms, seed):
        """An old plant that has met the battlements: skirt, one trunk, then arms that run sideways under the cornice and let curtains fall. arms: (side, reach, height at the trunk, height far out, ((share of the reach, length of the curtain), ..))."""
        q = np.random.default_rng(seed); lay = lambda y: 1 + .45 * np.exp(-max(y, 0) / 4); at = lambda ss, yy: [wall(k, lay(b), (a, b))[0] for a, b in zip(np.ravel(ss), np.ravel(yy))]; y = np.array([-.3, .1 * h, .3 * h, .55 * h, .8 * h, h])
        T.append(Tongue(at(s + np.cumsum(np.r_[0, q.normal(0, .26, 5)]), y), np.maximum(w * np.array([1.08, 1.04, .84, .74, .80, .46]), 1.5), .10, .10, snap=2.9))
        for side, reach, top in skirt: f = np.linspace(0, 1, 5); T.append(Tongue(at(s + side * (w * .2 + reach * f ** .85), -.3 + (top + .3) * f ** 1.3), w * np.array([.72, .74, .52, .32, .10]), .2, .05, snap=2.9))
        for side, reach, y0, y1, falls in arms:
            f = np.linspace(0, 1, 8); X = lambda f: s + side * reach * np.asarray(f); Y = lambda f: y0 + (y1 - y0) * np.sin(np.minimum(f, .75) / .75 * math.pi / 2) - 1.5 * np.clip(np.asarray(f) - .7, 0, 1) ** 1.5 * 3 + .22 * np.sin(np.asarray(f) * 9 + seed); T.append(Tongue(at(X(f), Y(f)), np.interp(f, [0, .25, .7, 1], [.62, .72, .52, .10]) * w, .16, .06, snap=2.9))
            for g, d in falls: j = np.linspace(0, 1, 5); T.append(Tongue(at(X(g) + side * .5 * j + .25 * np.sin(j * 5 + g * 20), Y(np.array(g)) - .2 - d * j), w * np.array([.50, .48, .36, .22, .05]), .2, .03, snap=2.9))
    def fan(k, near, side, edge, fingers, seed):
        """A flat fan: two stems of 30 cm from the foot of the wall that fork twice. The green lies along them, dense at the foot, with bare pieces between the clouds. Buttress fronts and the upper third stay bare.
        The bay between two buttresses is measured on the raw wall: near = a place in it (m along the wall), side = 0 its left, 1 its right buttress, edge = where that buttress stood when the fingers were drawn."""
        q = np.random.default_rng(seed); lay = lambda y: 1 + .45 * np.exp(-max(y, 0) / 4); w = LAYOUT['heroCastle']['walls'][k]; o = np.array([w['from'][0], 0, w['from'][1]], float); d = unit(np.array([w['to'][0], 0, w['to'][1]], float) - o); n = np.array([-d[2], 0, d[0]]); n = n if n[2] > 0 else -n
        SS = np.arange(.25, math.hypot(w['to'][0] - w['from'][0], w['to'][1] - w['from'][1]), .25); HH = np.arange(.15, 12, .5); O = (o + d * SS[:, None])[None] + (n * 7 + UP * HH[:, None])[:, None]; t, _ = W.cast(O.reshape(-1, 3), np.broadcast_to(-n, (O.size // 3, 3))); dep = (7 - t).reshape(len(HH), len(SS)); face = np.median(dep, 1)
        post = np.median((dep - face[:, None])[(HH > 5) & (HH < 8)], 0) > .5; a = np.argmin(np.abs(SS - near)); lo = a - np.argmax(post[a::-1]) if post[:a + 1].any() else 0; hi = a + np.argmax(post[a:]) if post[a:].any() else len(SS) - 1; shift = (SS[hi] if side else SS[lo]) - edge; print(f'[ivy] fan in the bay {SS[lo]:.1f} .. {SS[hi]:.1f} m, moved {shift:+.1f} m')
        flush = lambda P: np.abs((P - o) @ n - np.interp(P[:, 1], HH, face)) < .34           # the wall itself, not the buttresses
        for i, f in enumerate(fingers):
            f = np.array(f, float); f[:, 0] += shift; f[1:-1, 0] += q.normal(0, .05, len(f) - 2); P = [wall(k, lay(b), (a, b))[0] for a, b, _ in f]; big = f[0, 1] < 0
            t = Tongue(P, np.full(len(f), .5), 0, .165 if big else .10, snap=2.4); t.stem = True; T.append(t); t = Tongue(P, f[:, 2], .10, .012, snap=2.4, drop=1.0); t.flush = flush; T.append(t)
    if 'castles/wall_east.glb' in W_NAMES:                                     # what s_hero sees: two old plants that meet under the battlements, bare wall below
        # each finger: (s, height, width of the green). Width 0.3 = bare stem with a few leaves
        fan(1, 17.0, 1, 20.5, (((19.6, -.3, 2.7), (19.3, 1.3, 2.7), (18.7, 2.9, 1.7), (18.0, 4.1, .35), (17.4, 5.3, .8), (17.3, 6.7, .9), (17.0, 8.0, 1.9), (16.5, 9.2, 1.3)), ((19.0, 2.2, 1.4), (19.5, 3.6, .9), (19.8, 5.0, 1.2), (19.6, 6.3, .5)), ((17.4, 6.9, .7), (18.3, 8.3, 1.2), (19.5, 9.0, .9)),
                ((16.3, -.3, 1.9), (16.0, 1.2, 1.9), (15.2, 2.5, 1.0), (14.7, 3.7, .8), (14.8, 5.0, 1.5), (14.5, 6.2, .7)), ((14.9, 4.6, .9), (15.9, 5.4, .9))), 3)
        fan(1, 40.0, 0, 34.1, (((36.6, -.3, 4.2), (36.5, .9, 3.9), (36.8, 2.2, 2.7), (37.4, 3.6, 1.7), (37.9, 5.0, 1.1), (38.0, 6.4, 1.5), (37.7, 7.8, 1.3), (37.8, 9.3, .3)), ((36.0, 1.6, 2.0), (35.2, 3.0, 1.5), (34.8, 4.3, .9), (34.9, 5.6, 1.1), (34.6, 6.9, .3)), ((37.9, 6.2, .9), (38.8, 7.3, 1.0), (39.9, 7.9, .3)), ((37.5, 3.6, 1.0), (38.7, 4.5, 1.1), (39.8, 4.8, .3)),
                ((39.4, -.3, 2.6), (39.6, .9, 1.9), (40.4, 2.0, 1.0), (40.9, 3.3, .3))), 5)
        fan(1, 3.0, 1, 4.4, (((3.7, -.3, 2.0), (3.6, 1.3, 1.9), (3.1, 2.7, .9), (2.6, 4.0, 1.2), (2.5, 5.2, .5)), ((3.4, 2.0, .8), (4.0, 3.4, .7), (4.1, 4.4, .4))), 9)
        T += [climb(np.array([-1.0, 0, 63.1]), 9.0, 2.2, np.array([1, 0, -.14]), 47), climb(np.array([15.6, 0, 60.6]), 11.5, 2.7, np.array([1, 0, -.14]), 46), Tongue(wall(1, -1, (24, 15.4), (24.4, 12), (24, 9)), (2.4, 1.9, .5), .3, .035)]
    if 'castles/wall_west.glb' in W_NAMES:                                     # what s_hero sees: three big plants with calm wall between
        plant(3, 5.0, 14.0, 3.8, ((1, 3.4, 8.5), (1, 1.0, 11.5), (-1, 1.2, 10.0)), 11, over=True); plant(3, 27.5, 12.5, 4.2, ((-1, 3.4, 7.0), (1, 2.6, 9.5), (1, 4.6, 4.5), (-1, .8, 10.5)), 12); plant(3, 44.5, 9.5, 3.0, ((-1, 2.4, 5.0), (1, 1.4, 7.0)), 13)
        T += [climb(np.array([-40.9, 0, 43.2]), 11, 2.7, np.array([.48, 0, .88]), 22), Tongue(wall(3, 1.35, (15.2, -.2), (15.6, 3.2), (15.1, 6.4), (16.0, 9.4), (16.4, 12.4), (17.0, 14.4)), (2.0, 1.5, .9, 1.2, 2.6, 2.9), .18, .055, snap=2.9), Tongue(wall(3, 1, (16.8, 15.4), (17.4, 12.8), (16.6, 10.6)), (2.8, 2.2, .4), .2, .035)]
    if 'castles/court_terrace.glb' in W_NAMES:                                 # terrace front: roots between the arches, over the balustrade in front of the camera
        for x, h, w in ((-37.9, 6.5, 1.8), (-27.2, 8.6, 2.2), (-6.1, 5.0, 1.4), (12.4, 8.8, 2.3), (33.8, 7, 1.9)): T.append(climb(np.array([x, 0, 30.6]), h, w, np.array([1, 0, 0]), int(abs(x)) % 40))
        # right beside the terrace camera, where the balustrade is broken: small leaves in shade tones creep over the low stone, a quiet frame
        small = dict(leaf=.42, sun=.25); T += [Tongue([(-18.6, 0, 30.8), (-18.9, 3.0, 30.7), (-18.3, 5.6, 30.7), (-18.0, 7.0, 30.75)], (1.5, 1.6, 1.2, .9), .15, .045, (.70, .80, .90)), Tongue([(-18.6, 7.3, 30.6), (-18.1, 7.5, 30.4), (-17.6, 7.5, 30.42), (-17.1, 7.5, 30.38), (-16.7, 7.5, 30.42), (-16.4, 7.5, 30.45)], (1.0, 1.0, .85, .62, .38, .12), .05, .03, (.60, .72, .82), **small),
              Tongue([(-9.6, 5.8, 30.7), (-9.9, 7.4, 30.5), (-9.5, 8.7, 30.4), (-9.9, 8.9, 30.0), (-9.8, 8.2, 29.7)], (.8, 1.2, 1.1, .8, .3), .15, .03, (.72, .80, .90), leaf=.5, sun=.25)]
    # bridge: garlands over the parapets, thick where the stone is broken (the gap), a few pale ones near the ends
    for side, runs in ((-1, ((.94, .76, 1.7), (.56, .43, 1.5), (.25, .13, .9))), (1, ((.40, .24, 1.35), (.08, .015, 1.1)))):
        for a, c, w in runs: n = 5; t = np.linspace(a, c, n); T.append(Tongue(bridge(*[(t[i], side * (3.25 + .25 * math.sin(i * 2.4 + a * 9)), .85 + .35 * math.sin(i * 1.7 + c * 11)) for i in range(n)]), w * np.array([.75, 1, .8, .9, .35]), .26, .035, (.82, .86, .88), leaf=.70, drop=.85)); T[-1].flat = .5
    # the lower right corner of s_bridge: one compact strand on the inner face, everything else there stays bare stone
    q = seen(W, 's_bridge', [(1930, 1095), (1908, 1066), (1894, 1034), (1884, 1002)], 6.0)
    if len(q) > 2: t = Tongue(q, np.linspace(.34, .14, len(q)), .02, .022, (.47, .50, .54), leaf=.41, drop=.3); t.flat = 1.0; T.append(t)
    else: print('[ivy] s_bridge: no wall in the lower right corner')
    return T


def creep(P, D, steps, tree, SP, SN, r, h=.16, up=.10, wander=.30):
    """Shoots that follow the surface: all at once. Returns paths, normals."""
    n = len(P); path, nor = [], []; bend = r.normal(0, 1, n)
    for s in range(steps):
        d, i = tree.query(P, k=6); i = np.minimum(i, len(SP) - 1); N = unit(SN[i].mean(1) + 1e-4); Q = SP[i].mean(1); path.append(Q + N * .02); nor.append(N); D = D - N * (D * N).sum(1)[:, None]; D = unit(D + 1e-5); U = UP - N * N[:, 1:2]
        bend = bend * .86 + r.normal(0, .5, n); D = unit(D + U * up + np.cross(N, D) * bend[:, None] * wander * .35); P = Q + D * h
    return np.stack(path, 1), np.stack(nor, 1)

def grow(T, W, seed=1):
    r = np.random.default_rng(seed); t0 = time.time(); G = [smooth(t.P, 24) for t in T]; near = np.concatenate(G); rad = np.concatenate([np.interp(np.linspace(0, 1, len(g)), np.linspace(0, 1, len(t.w)), t.w) + 1.6 for g, t in zip(G, T)])
    good = ~np.char.startswith(W.mat.astype(str), 'glass') & ~np.isin(W.mat, ['door_royal', 'slate_teal', 'water', 'gold_aged']); near_ = thin(near, .4, r); SP, SN, SF = W.samples(near[near_], rad[near_], .10, seed, good, clear=.14); print(f'[ivy] {len(SP):,} places on the wall, {time.time() - t0:.1f}s')
    stops = [(np.asarray(m)[:3, 3], float(e.get('radius', 1.5))) for n, m, e in W.sockets if n.startswith('SKT_ivy_stop')]; ok = np.ones(len(SP), bool)
    for c, q in stops: ok &= np.linalg.norm(SP - c, axis=1) > q * .82
    cloth = [v for f in W.files if f.startswith('castles/') for _, m, v, _ in read_glb(f'{ROOT}/.build/{f}')[0] if m == 'cloth_royal']
    if cloth: ok &= cKDTree(np.concatenate(cloth)[::3]).query(SP, distance_upper_bound=.7)[0] > .65                             # banners hang free
    ok &= np.linalg.norm(SP - (np.array(LAYOUT['cameras']['s_bridge']['pos'], float) - HERO), axis=1) > 2.35                    # no giant leaves right in front of the lens
    SP, SN, SF = SP[ok], SN[ok], SF[ok]; tree = cKDTree(SP); wood, nodes = [], []                                          # nodes: place, reach, age (1 old .. 0 tip), tint, bare
    for gi, (g, t) in enumerate(zip(G, T)):
        d, i = tree.query(g, k=8); hit = d[:, 0] < t.snap
        if hit.sum() < 8: print(f'[ivy] tongue {gi} finds no wall'); continue
        g = g[hit]; i = i[hit]; q = SP[i].mean(1); N = unit(SN[i].mean(1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(int(L[-1] / .16), 6); f = np.linspace(0, 1, m); s = f * L[-1]; q = np.stack([np.interp(s, L, q[:, k]) for k in range(3)], 1); N = unit(np.stack([np.interp(s, L, N[:, k]) for k in range(3)], 1)); w = np.interp(f, np.linspace(0, 1, len(t.w)), t.w)
        X = unit(np.cross(np.gradient(q, axis=0), N)); ph = r.uniform(0, 6.3); n_st = 1 if t.stem else 3 if t.w.max() > 1.5 else 2; nodes_ = [] if t.stem else nodes
        for k in range(n_st):                                                  # several stems side by side, crossing now and then
            o = (np.sin(s * (.55 + .12 * k) + ph + k * 2.4) * .55 + (k - (n_st - 1) / 2) * .5) * w * .42; e = 1 - .22 * k; c = max(int(m * e), 5); p = q[:c] + X[:c] * o[:c, None]; _, j = tree.query(p, k=5); p = SP[j].mean(1); nn = unit(SN[j].mean(1)); a = 1 - f[:c] / f[c - 1]
            wood.append((p + nn * .03, t.wood * (1 - .3 * k) * (.22 + .78 * a ** .8))); nodes_.append((p, .28 + .32 * a, .35 + .6 * a, np.full(c, gi)))
            # side shoots fan out, longer in the middle, always a little upwards
            b = np.nonzero(r.random(c) < .21 / (.50 + t.bare))[0]; b = b[b > 1] if not t.stem else b[:0]
            if len(b):
                sd = np.where(r.random(len(b)) < .5, -1, 1); along = unit(np.gradient(q, axis=0))[b]; ang = np.radians(r.uniform(28, 82, len(b))); D = along * np.cos(ang)[:, None] + X[b] * (np.sin(ang) * sd)[:, None]; ln = w[b] * r.uniform(.6, 1.35, len(b)); st = max(int(ln.max() / .16), 3); PP, NN = creep(p[b], D, st, tree, SP, SN, r)
                for z in range(len(b)):
                    c2 = max(int(ln[z] / .16), 2); pp = PP[z, :c2]; a2 = 1 - np.linspace(0, 1, c2); far = np.linalg.norm(pp - pp[0], axis=1) < ln[z] * 1.2 + .3; pp, a2 = pp[far], a2[far]; wood.append((pp + NN[z, :c2][far] * .02, .018 * (.3 + .7 * a2))); nodes.append((pp, (.13 + .40 * a2) * (1.2 - .5 * t.bare), (.10 + .45 * a2) * (.5 + .5 * a[b[z]]), np.full(len(pp), gi)))
    NP, NR, NA, NG = (np.concatenate(x) for x in zip(*nodes)); NR = NR * np.where(np.array([t.flat for t in T])[NG] > .9, .58, 1); print(f'[ivy] {len(wood)} stems, {len(NP):,} nodes, {time.time() - t0:.1f}s')

    # --- how thick is the green at every place: strongest node decides, noise frays the rim
    kt = cKDTree(NP); d, i = kt.query(SP, k=8, distance_upper_bound=.9); i_ = np.minimum(i, len(NP) - 1); c = np.where(np.isfinite(d), 1 - d / NR[i_], -1); b = c.argmax(1); row = np.arange(len(SP)); cov = c[row, b]; own = i_[row, b]; age = NA[own]; thick = np.clip((c > 0).sum(1) / 8, 0, 1); NG_ = NG[own]
    for gi, t in enumerate(T):
        if t.flush: m = NG[own] == gi; cov[m] = np.where(t.flush(SP[m]), cov[m], -1)
    keep = cov + r.normal(0, .07, len(SP)) > .06
    P, N, cov, own, age, thick = SP[keep], SN[keep], cov[keep], own[keep], age[keep], thick[keep]; tint = np.stack([t.tint for t in T])[NG[own]]; rootdir = unit(P - NP[own] + r.normal(0, .02, P.shape))
    flat_t = np.array([t.flat for t in T], float)[NG[own]]; stand = np.array([t.out for t in T], float)[NG[own]]; leafy = np.array([t.leaf for t in T])[NG[own]]; sunny = np.array([t.sun for t in T])[NG[own]]; ab, be = (cKDTree(P).query_ball_point(P + UP * s_, .62, return_length=True) for s_ in (.72, -.72)); high = np.clip(1.5 - 5.0 * ab / (ab + be + 6.), 0, 1); high = np.maximum(high, step(.45, .8, N[:, 1]) * .8); drop = np.array([t.drop for t in T], float)[NG[own]]; mids = thin(P, .62, r); ct = cKDTree(P[mids]); dc, ic = ct.query(P); k = min(14, len(P)); Nm = unit(N[cKDTree(P).query(P, k=k)[1]].mean(1) + 1e-3); puff = np.clip(1 - (dc / .46) ** 2, 0, 1); bulge = unit(Nm + (P - P[mids][ic]) * 1.15 + UP * .22)
    C, under, hang = Cards(), Cards(), Cards(); body = .06 + (.05 + .30 * puff) * np.clip(thick * .6 + age * .7, 0, 1); body = body * (1 - .9 * flat_t); far = W.sky(P + Nm * .25, Nm, 4.0, 24)
    court = (P[:, 2] > 25) & (P[:, 2] < np.interp(P[:, 0], [-60, -36, -28, -6, 47], [8.5, 55.6, 63, 64.6, 57.6])) & (P[:, 1] < 16); tint = tint * np.where(court & (sunny > .9), 1.16, 1)[:, None]          # the court lies in shade: a lighter green keeps the ivy alive there
    # --- the dark layer right on the wall
    u = thin(P, .27, r); flat = (Nm[u] * N[u]).sum(1) > .86; u = u[flat & (flat_t[u] < .9) & (cov[u] > .12) & (thick[u] > .25) & (leafy[u] > .72)]; n = len(u); g = unit(-UP * .8 + rootdir[u] * .5 + r.normal(0, .35, (n, 3))); g = unit(g - Nm[u] * (g * Nm[u]).sum(1)[:, None]); sz = r.uniform(.62, .95, n) * np.interp(cov[u], [.12, .4], [.62, 1.0]) * np.interp(leafy[u], [.4, .75], [.42, 1])
    small_ = np.interp(leafy[u], [.65, .95], [.42, 1]); sz = sz * small_; side_ = np.cross(g, Nm[u]); kp = cKDTree(P); inside = np.ones(n, bool); fit = np.ones(n)
    for q_ in (1.0, .72, .5):                                                   # a dark card lies where its four corners lie on ivy, otherwise it gets smaller or goes
        bad = np.zeros(n, bool)
        for a_, b_ in ((.46, 0), (-.46, 0), (0, .46), (0, -.46), (.34, .34), (.34, -.34), (-.34, .34), (-.34, -.34)): dd, ii = kp.query(P[u] + (g * a_ + side_ * b_) * (sz * q_)[:, None]); bad |= (dd > .13) | (cov[ii] < .10)
        fit = np.where(inside, q_, fit); inside &= bad
    ok = ~inside; u, g, sz, n = u[ok], g[ok], (sz * fit)[ok], int(ok.sum())
    under.add(P[u] - g * (sz * .46)[:, None] + Nm[u] * (.05 + .3 * body[u])[:, None], g, Nm[u], sz, ['ivy_mass0' if x < .6 else 'ivy_mass1' for x in r.random(n)], bulge[u], 1, -.12, 0, far[u] * .72, sunny[u], 0, 0, tint[u] * np.array([.84, .98, 1.0]))
    # --- leaves like roof tiles, two loose layers
    fine = np.nonzero(leafy < .6)[0]; fine = np.repeat(fine, 5); jit = r.normal(0, .055, (len(fine), 3)); jit -= N[fine] * (jit * N[fine]).sum(1)[:, None]     # small leaves need more places than the wall has samples
    if len(fine): P, N, Nm, cov, age, thick, own, tint, rootdir, stand, leafy, sunny, puff, bulge, body, far, high, drop, flat_t = [np.concatenate([a, a[fine] + (jit if k == 0 else 0)]) for k, a in enumerate((P, N, Nm, cov, age, thick, own, tint, rootdir, stand, leafy, sunny, puff, bulge, body, far, high, drop, flat_t))]
    for layer, (gap, lift, dark) in enumerate(((.135, .25, .70), (.135, 1.0, 1.0))):
        q = thin(P, np.interp(age, [0, 1], [.85, 1.25]) * gap * leafy ** 1.3, np.random.default_rng(seed + 7 + layer)); q = q[(cov[q] > .02) & (r.random(len(q)) < np.interp(thick[q], [0, .6], [.75, 1]))]; q = q[cKDTree(P[q]).query(P[q], k=5)[0][:, 4] < np.where((sunny[q] < .9) | (flat_t[q] > .9), .23, .27) * leafy[q] + np.where((sunny[q] < .9) | (flat_t[q] > .9), .035, .06)]; q = q[((sunny[q] > .9) & (flat_t[q] < .9)) | (cov[q] > .16)]; n = len(q); a = age[q]; young = np.clip(1 - a * 1.2 - cov[q] * .3, 0, 1)
        flat_ = np.clip(Nm[q, 1], 0, 1); hi_ = high[q] * (.5 + .5 * puff[q]); size = np.interp(a, [0, .3, 1], [.135, .20, .265]) * r.uniform(.74, 1.26, n) * (1.05 if layer else .95) * np.array([t.leaf for t in T])[NG[own[q]]]; g = -UP * .75 + rootdir[q] * np.interp(cov[q], [0, 1], [.95, .2])[:, None] + r.normal(0, .36, (n, 3)); g = unit(g - Nm[q] * (g * Nm[q]).sum(1)[:, None] + 1e-4); tip = unit(g + Nm[q] * (r.uniform(.12, .50, n) * (1 - .45 * flat_) * (1 - .6 * flat_t[q]) + .10 * flat_ + 1.0 * stand[q])[:, None]); face = unit(Nm[q] * (1 - .4 * stand[q])[:, None] + UP * (.22 + 1.1 * stand[q])[:, None] + r.normal(0, .16, (n, 3)))
        cell = np.where(r.random(n) < .75 * hi_ + .12 * young, np.where(r.random(n) < .5, 'ivy3', 'ivy1'), np.where(r.random(n) < .5, 'ivy0', np.where(r.random(n) < .6, 'ivy2', 'ivy1'))); v = (.72 + .62 * hi_ + .16 * puff[q] * np.clip(bulge[q, 1] * 1.2 + .35, 0, 1) + r.normal(0, .06, n)) * (.84 if not layer else 1); tone = tint[q] * v[:, None] * np.stack([.98 + .16 * hi_, np.ones(n), .98 - .14 * hi_], 1)
        C.add(P[q] + Nm[q] * (body[q] * lift + r.uniform(0, .035, n) * (1 - .5 * flat_t[q]))[:, None] - tip * (size * .22)[:, None], tip, face, size, list(cell), unit(bulge[q] + r.normal(0, .10, (n, 3))), r.uniform(.88, 1.1, n), r.uniform(-.05, .35, n), r.uniform(.15, .5, n), far[q] * dark * (.62 + .38 * puff[q]), sunny[q], 0, 1, np.clip(tone, 0, 2))
    # --- ledges and mouldings: leaves bend over their front edge, so no bare line runs through the ivy
    q = np.nonzero((N[:, 1] > .55) & (leafy > .72) & (cov > .08) & (stand < .5))[0]; wallish = np.nonzero(np.abs(N[:, 1]) < .3)[0]; dw, iw = cKDTree(P[wallish]).query(P[q], k=6); H = unit((N[wallish][iw] * [1, 0, 1]).mean(1) + 1e-5); td, _ = W.cast(P[q] + H * .16 + UP * .10, np.broadcast_to(-UP, H.shape)); k = (td > .35) & (dw[:, 0] < .6); q, H = q[k], H[k]; k = thin(P[q], .085, r); q, H = q[k], H[k]; n = len(q); size = r.uniform(.17, .26, n)
    C.add(P[q] + H * r.uniform(.05, .13, n)[:, None] + UP * r.uniform(.0, .07, n)[:, None], unit(-UP + H * r.uniform(.05, .45, n)[:, None] + r.normal(0, .28, (n, 3))), unit(H + UP * .3 + r.normal(0, .15, (n, 3))), size, list(np.array(['ivy0', 'ivy1', 'ivy2'])[r.integers(0, 3, n)]), unit(H + UP * .4), 1, .15, .3, far[q], sunny[q], 0, 1, tint[q] * r.uniform(.78, 1.0, n)[:, None]); print(f'[ivy] {n} leaves over ledges')
    if len(fine): P, N, Nm, cov, age, thick, own, tint, stand, leafy, sunny, far, high, drop, flat_t = [a[:-len(fine)] for a in (P, N, Nm, cov, age, thick, own, tint, stand, leafy, sunny, far, high, drop, flat_t)]
    # --- from afar: few big clumps in three values. Dark mass over everything, a middle green on the cushions, light only on their tops
    big = Cards(); tree = cKDTree(P); full = tree.query_ball_point(P, .7, return_length=True) / 190.; m2 = thin(P, 2.1, r); d2, i2 = cKDTree(P[m2]).query(P); mid = P[m2][i2]; off = P - mid; up = off[:, 1] / 1.1; NM = unit(Nm + Nm[m2][i2]); bul = unit(NM + off * .55 + UP * .15); pf = np.clip(1 - (d2 / 1.5) ** 2, 0, 1); drift = r.uniform(.9, 1.1, len(m2))[i2]
    bins = np.unique(np.floor(P[:, [0, 2]] / .8).astype(int), axis=0) * .8 + .4; kb = cKDTree(P[:, [0, 2]]); lim = np.array([(lambda y: (np.percentile(y, 98), np.percentile(y, 4)) if len(y) else (0, -9))(P[j, 1]) for j in kb.query_ball_point(bins, 1.15)]); db, jb = cKDTree(bins).query(P[:, [0, 2]], k=3); wb = 1 / (db + .2); wb /= wb.sum(1, keepdims=True); hi_y, lo_y = (lim[jb, 0] * wb).sum(1), (lim[jb, 1] * wb).sum(1)
    part = (hi_y - P[:, 1]) / np.maximum(hi_y - lo_y, 1.5) + .10 * np.sin(P[:, 0] * 2.1 + P[:, 2] * 1.7 + P[:, 1])                    # 0 = top of the plant above this foot of wall, 1 = bottom. Light green only on the top fifth
    glow = np.array([1.24 if t.flush else 1. for t in T])[NG[own]]; shrink = np.array([.68 if t.flush else 1. for t in T])[NG[own]]                 # small brush for the flat fans
    for gap, ok, size, lift, cells, col, occ in ((.50, cov > .08, (.70, 1.55), .10, ('ivy_mass0', 'ivy_mass1'), (1.50, 1.62, 1.36), 1.0), (.70, (full > .30) & (up > -.55), (.62, 1.25), .34, ('ivy_mass1', 'ivy_mass0'), (1.84, 1.80, 1.12), 1.1), (.52, (full > .22) & (part < np.where(glow > 1, .34, .20)), (.75, 1.15), .46, ('ivy_mass1', 'leaf4'), (2.0, 1.86, 1.0), 1.15)):
        q = np.nonzero(ok & (leafy > .6))[0]; q = q[thin(P[q], gap * shrink[q], r)]; n = len(q); sz = np.interp(full[q], [.12, .75], size) * shrink[q] * r.uniform(.85, 1.15, n); g = unit(UP * (1 if lift > .2 else -1) + r.normal(0, .45, (n, 3))); g = unit(g - NM[q] * (g * NM[q]).sum(1)[:, None]); big.add(P[q] - g * (sz * .5)[:, None] + NM[q] * (lift * shrink[q] * (.35 + .65 * pf[q]))[:, None], g, unit(NM[q] + r.normal(0, .12, (n, 3))), sz, 'ivy_mass0', bul[q], 1, -.1, 0, np.minimum(far[q] * occ + .12, 1), sunny[q], 0, 0, np.clip(((np.array(lcell := list(np.array(cells)[r.integers(0, 2, n)]))[:, None]== np.array(['leaf3', 'leaf4'])).any(1)[:, None] * -.42 + 1) * np.interp(part[q], [0, .5, 1], [1.14, 1, .84])[:, None] * np.array(col) * (glow[q] * drift[q])[:, None] * r.uniform(.93, 1.07, n)[:, None], 0, 2)); big.d['cell'][-1] = np.array([INDEX[c] for c in lcell]); dim = np.isfinite(W.cast(P[q] + NM[q] * .6, np.broadcast_to(SUN, (n, 3)))[0]); k_ = (glow[q] > 1) & ((lift > .2) | dim); big.d['cell'][-1][k_] = np.where(r.random(k_.sum()) < .5, INDEX['leaf1'], INDEX['leaf2']); big.d['tint'][-1][k_] = np.array([1.12, 1.16, 1.02] if lift < .4 else [1.42, 1.38, .92]) * np.where(dim[k_], 1.0 if lift < .2 else 1.34, 1)[:, None] * drift[q][k_][:, None] * r.uniform(.92, 1.08, k_.sum())[:, None]          # in the cast shadow of the towers a lighter green keeps the leaves readable
    # --- strands where the wall ends below
    q = thin(P, .24, r); q = q[(cov[q] > .15) & (stand[q] < .5)]; O = P[q] + Nm[q] * .20; dn, _ = W.cast(O, np.broadcast_to(-UP, O.shape)); H = unit(Nm[q] * [1, 0, 1] + 1e-4); lack = np.zeros(len(q))
    for y in (.45, .8, 1.2): tt, _ = W.cast(O - UP * y, -H); lack += tt > .75
    free = (dn > .9) & (lack >= 2) & (np.abs(Nm[q, 1]) < .96); full, _ = cKDTree(P).query(P[q] - UP * .55); rim = ~free & (full > .30) & (dn > .8) & (np.abs(Nm[q, 1]) < .5); s = (free & (r.random(len(q)) < .85)) | (rim & (r.random(len(q)) < .75)); q, dn, H, free = q[s], dn[s], H[s], free[s]; n = len(q)
    ln = np.minimum(dn * .85, np.where(free, np.minimum(r.gamma(2.8, .42, n).clip(.5, 2.6), drop[q] * r.uniform(.6, 1, n)), r.uniform(.45, 1.15, n))) * np.interp(age[q], [0, 1], [.7, 1.1]); ang = r.normal(0, 1, n) * np.where(free, .8, .3); X = np.cross(UP, H); fc = H * np.cos(ang)[:, None] + X * np.sin(ang)[:, None]
    hang.add(P[q] + Nm[q] * np.where(free, .12, .14)[:, None] + UP * .12, unit(-UP + H * np.where(free, .10, .03)[:, None] + r.normal(0, .06, (n, 3))), fc, ln, ['strand0' if x < .5 else 'strand1' for x in r.random(n)], unit(H + UP * .15), np.interp(ln, [.4, 2.6], [1.25, .8]), r.uniform(-.12, .12, n), 0, far[q] * .92, 1, 0, np.where(free, 1, .5), tint[q] * r.uniform(.88, 1.12, n)[:, None])
    print(f'[ivy] {C.n:,} leaves, {under.n:,} dark cards, {hang.n} strands, {big.n} far clumps, {time.time() - t0:.1f}s'); return C, under, hang, big, wood

if __name__ == '__main__':
    W = World(['castles/*.glb', 'islands/hero*.glb']); W_NAMES += list(set(W.obj)) + W.files; T = guides(W); C, U, H, B, wood = grow(T, W, 3); at = lambda c: Cards().extend(c, move=HERO)
    write('flora/ivy.bin', by_zone([Group('mass', 'quad', at(U), 130), Group('ivy', 'fold', at(C), 30), Group('hang', 'card', at(H), 200), Group('clump', 'quad', at(B), 160)]))
    big = [(p, q) for p, q in wood if len(p) > 6 and q[0] > .024]; np.savez(f'{ROOT}/.build/flora/ivy_wood.npz', n=[len(p) for p, _ in big], P=np.concatenate([p for p, _ in big]), R=np.concatenate([q for _, q in big]))
