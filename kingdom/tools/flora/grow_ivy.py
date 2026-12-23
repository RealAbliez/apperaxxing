"""Ivy on the real walls.   /opt/kingdom/venv/bin/python tools/flora/grow_ivy.py      (then blender/flora/ivy_stems.py for the wood)

`guides()` is the drawing: tongues of ivy as lines on the walls with a width, each with the reason why it grows there. From a line grow
a main stem and side shoots that creep over the real surface (stones, ledges, over the top of a parapet and down its other side).
Leaves cover the surface around the wood: big and dark near old stems, small and light at the tips, puffed up in cushions,
laid like roof tiles. Where the wall ends below them, strands hang free. Reads .build/castles and .build/islands, writes flora/ivy.bin.
"""
import json, math, sys, time
import numpy as np
from scipy.spatial import cKDTree
from cards import Cards, Group, LAYOUT, unit, write
from skeleton import smooth
from world import World, thin, ROOT

UP = np.array([0, 1.0, 0]); HERO = np.array(LAYOUT['anchors']['hero'], float)
TOWER = next(t for t in LAYOUT['heroCastle']['towers'] if t['id'] == 'ivy'); TC = np.array(TOWER['pos'], float)

class Tongue:
    """pts: places near the surface (hero space), width at every place (m). out = 1: leaves stand away from the wall, for places seen from above. bare = 0 thick carpet .. 1 thin veil. wood = radius of the stem at the foot."""
    def __init__(self, pts, width, bare=.35, wood=.05, tint=(1, 1, 1), snap=2.2, leaf=1.0, out=0.0): self.leaf, self.out = leaf, out; self.P, self.w, self.bare, self.wood, self.tint, self.snap = np.asarray(pts, float), np.asarray(width, float), bare, wood, np.asarray(tint, float), snap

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

def guides():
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
    if 'castles/wall_east.glb' in W_NAMES:
        for x, z, h, w in ((8.6, 66.5, 12.5, 2.9), (19.5, 64.9, 6.5, 2.1), (-1.0, 63.1, 9.0, 2.2), (15.6, 60.6, 11.5, 2.7)): T.append(climb(np.array([x, 0, z]), h, w, np.array([1, 0, -.14]), int(x * 3) % 50))
        T += [Tongue(wall(1, 1, (4.4, 15.4), (4.0, 12.6), (4.6, 9), (4.2, 6)), (2.6, 2.6, 1.6, .4), .3, .035), Tongue(wall(1, 1, (22.5, 15.4), (22.9, 12), (22, 9), (22.6, 6)), (2.2, 2.5, 1.6, .4), .3, .035), Tongue(wall(1, 1, (37, 15.4), (37.4, 12), (36.6, 8), (37, 5)), (2.9, 2.7, 1.8, .5), .3, .035), Tongue(wall(1, -1, (24, 15.4), (24.4, 12), (24, 9)), (2.4, 1.9, .5), .3, .035)]
    if 'castles/wall_west.glb' in W_NAMES:
        for x, z, h, w in ((-39.8, 55.5, 10.5, 3.0), (-50.0, 36.8, 13.5, 3.0), (-40.9, 43.2, 11, 2.7), (-55.6, 16.3, 8, 2.4)): T.append(climb(np.array([x, 0, z]), h, w, np.array([.48, 0, .88]), int(-x * 3) % 50))
        T += [Tongue(wall(3, 1, (9, 15.4), (9.5, 12), (8.8, 8), (9.2, 5)), (2.8, 2.6, 1.6, .4), .3, .035), Tongue(wall(3, 1, (31, 15.4), (31.4, 11.5), (30.6, 8)), (3.0, 2.4, .5), .3, .035)]
    if 'castles/court_terrace.glb' in W_NAMES:                                 # terrace front: roots between the arches, over the balustrade in front of the camera
        for x, h, w in ((-37.9, 6.5, 1.8), (-27.2, 8.6, 2.2), (-6.1, 5.0, 1.4), (12.4, 8.8, 2.3), (33.8, 7, 1.9)): T.append(climb(np.array([x, 0, 30.6]), h, w, np.array([1, 0, 0]), int(abs(x)) % 40))
        T += [Tongue([(-17.0, 0, 30.8), (-17.6, 3.5, 30.6), (-17.0, 6.6, 30.6), (-17.7, 8.4, 30.5), (-17.4, 8.9, 30.0), (-17.9, 8.0, 29.7)], (1.7, 1.8, 1.4, 1.3, 1.1, .4), .28, .05, leaf=.68, out=1), Tongue([(-16.0, 5.6, 30.7), (-16.5, 7.4, 30.5), (-16.1, 8.6, 30.45), (-16.4, 8.95, 30.0), (-16.2, 8.3, 29.7)], (.9, 1.1, .9, .7, .3), .22, .03, leaf=.62, out=1), Tongue([(-9.6, 5.8, 30.7), (-9.9, 7.4, 30.5), (-9.5, 8.7, 30.4), (-9.9, 8.9, 30.0), (-9.8, 8.2, 29.7)], (.8, 1.2, 1.1, .8, .3), .32, .035, leaf=.62, out=1)]
    # bridge: garlands over the parapets, thick where the stone is broken (the gap), a few pale ones near the ends
    for side, runs in ((-1, ((.94, .76, 1.7), (.56, .43, 1.5), (.25, .13, .9))), (1, ((.885, .70, 1.75), (.66, .60, 1.2), (.40, .24, 1.35), (.08, .015, 1.1)))):
        for a, c, w in runs: n = 5; t = np.linspace(a, c, n); T.append(Tongue(bridge(*[(t[i], side * (3.25 + .25 * math.sin(i * 2.4 + a * 9)), .85 + .35 * math.sin(i * 1.7 + c * 11)) for i in range(n)]), w * np.array([.75, 1, .8, .9, .35]), .32, .035, leaf=.74))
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
    SP, SN, SF = SP[ok], SN[ok], SF[ok]; tree = cKDTree(SP); wood, nodes = [], []                                          # nodes: place, reach, age (1 old .. 0 tip), tint, bare
    for gi, (g, t) in enumerate(zip(G, T)):
        d, i = tree.query(g, k=8); hit = d[:, 0] < t.snap
        if hit.sum() < 8: print(f'[ivy] tongue {gi} finds no wall'); continue
        g = g[hit]; i = i[hit]; q = SP[i].mean(1); N = unit(SN[i].mean(1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(int(L[-1] / .16), 6); f = np.linspace(0, 1, m); s = f * L[-1]; q = np.stack([np.interp(s, L, q[:, k]) for k in range(3)], 1); N = unit(np.stack([np.interp(s, L, N[:, k]) for k in range(3)], 1)); w = np.interp(f, np.linspace(0, 1, len(t.w)), t.w)
        X = unit(np.cross(np.gradient(q, axis=0), N)); ph = r.uniform(0, 6.3); n_st = 3 if t.w.max() > 1.5 else 2
        for k in range(n_st):                                                  # several stems side by side, crossing now and then
            o = (np.sin(s * (.55 + .12 * k) + ph + k * 2.4) * .55 + (k - (n_st - 1) / 2) * .5) * w * .42; e = 1 - .22 * k; c = max(int(m * e), 5); p = q[:c] + X[:c] * o[:c, None]; _, j = tree.query(p, k=5); p = SP[j].mean(1); nn = unit(SN[j].mean(1)); a = 1 - f[:c] / f[c - 1]
            wood.append((p + nn * .03, t.wood * (1 - .3 * k) * (.22 + .78 * a ** .8))); nodes.append((p, .28 + .32 * a, .35 + .6 * a, np.full(c, gi)))
            # side shoots fan out, longer in the middle, always a little upwards
            b = np.nonzero(r.random(c) < .21 / (.50 + t.bare))[0]; b = b[b > 1]
            if len(b):
                sd = np.where(r.random(len(b)) < .5, -1, 1); along = unit(np.gradient(q, axis=0))[b]; ang = np.radians(r.uniform(28, 82, len(b))); D = along * np.cos(ang)[:, None] + X[b] * (np.sin(ang) * sd)[:, None]; ln = w[b] * r.uniform(.6, 1.35, len(b)); st = max(int(ln.max() / .16), 3); PP, NN = creep(p[b], D, st, tree, SP, SN, r)
                for z in range(len(b)):
                    c2 = max(int(ln[z] / .16), 2); pp = PP[z, :c2]; a2 = 1 - np.linspace(0, 1, c2); far = np.linalg.norm(pp - pp[0], axis=1) < ln[z] * 1.2 + .3; pp, a2 = pp[far], a2[far]; wood.append((pp + NN[z, :c2][far] * .02, .018 * (.3 + .7 * a2))); nodes.append((pp, (.13 + .40 * a2) * (1.2 - .5 * t.bare), (.10 + .45 * a2) * (.5 + .5 * a[b[z]]), np.full(len(pp), gi)))
    NP, NR, NA, NG = (np.concatenate(x) for x in zip(*nodes)); print(f'[ivy] {len(wood)} stems, {len(NP):,} nodes, {time.time() - t0:.1f}s')

    # --- how thick is the green at every place: strongest node decides, noise frays the rim
    kt = cKDTree(NP); d, i = kt.query(SP, k=8, distance_upper_bound=.9); i_ = np.minimum(i, len(NP) - 1); c = np.where(np.isfinite(d), 1 - d / NR[i_], -1); b = c.argmax(1); row = np.arange(len(SP)); cov = c[row, b]; own = i_[row, b]; age = NA[own]; thick = np.clip((c > 0).sum(1) / 8, 0, 1); keep = cov + r.normal(0, .07, len(SP)) > .06
    P, N, cov, own, age, thick = SP[keep], SN[keep], cov[keep], own[keep], age[keep], thick[keep]; tint = np.stack([t.tint for t in T])[NG[own]]; rootdir = unit(P - NP[own] + r.normal(0, .02, P.shape))
    stand = np.array([t.out for t in T], float)[NG[own]]; leafy = np.array([t.leaf for t in T])[NG[own]]; mids = thin(P, .62, r); ct = cKDTree(P[mids]); dc, ic = ct.query(P); k = min(14, len(P)); Nm = unit(N[cKDTree(P).query(P, k=k)[1]].mean(1) + 1e-3); puff = np.clip(1 - (dc / .46) ** 2, 0, 1); bulge = unit(Nm + (P - P[mids][ic]) * 1.15 + UP * .22)
    C, under, hang = Cards(), Cards(), Cards(); body = .06 + (.05 + .30 * puff) * np.clip(thick * .6 + age * .7, 0, 1); far = W.sky(P + Nm * .25, Nm, 4.0, 24)
    court = (P[:, 2] > 25) & (P[:, 2] < np.interp(P[:, 0], [-60, -36, -28, -6, 47], [8.5, 55.6, 63, 64.6, 57.6])) & (P[:, 1] < 16); tint = tint * np.where(court, 1.34, 1)[:, None]          # the court lies in shade: a lighter green keeps the ivy alive there
    # --- the dark layer right on the wall
    u = thin(P, .30, r); flat = (Nm[u] * N[u]).sum(1) > .90; u = u[flat & (cov[u] > .26) & (thick[u] > .5)]; n = len(u); g = unit(-UP * .8 + rootdir[u] * .5 + r.normal(0, .35, (n, 3))); g = unit(g - Nm[u] * (g * Nm[u]).sum(1)[:, None]); sz = r.uniform(.62, .95, n)
    under.add(P[u] - g * (sz * .46)[:, None] + Nm[u] * (.05 + .3 * body[u])[:, None], g, Nm[u], sz, ['ivy_mass0' if x < .6 else 'ivy_mass1' for x in r.random(n)], bulge[u], 1, -.12, 0, far[u] * .62, 1, 0, 0, tint[u] * np.array([.80, .90, .98]))
    # --- leaves like roof tiles, two loose layers
    for layer, (gap, lift, dark) in enumerate(((.135, .25, .70), (.135, 1.0, 1.0))):
        q = thin(P, np.interp(age, [0, 1], [.85, 1.25]) * gap * leafy ** 1.3, np.random.default_rng(seed + 7 + layer)); q = q[(cov[q] > .02) & (r.random(len(q)) < np.interp(thick[q], [0, .6], [.75, 1]))]; q = q[cKDTree(P[q]).query(P[q], k=5)[0][:, 4] < .34 * leafy[q] + .06]; n = len(q); a = age[q]; young = np.clip(1 - a * 1.2 - cov[q] * .3, 0, 1)
        size = np.interp(a, [0, .3, 1], [.125, .195, .27]) * r.uniform(.74, 1.26, n) * (1.05 if layer else .95) * np.array([t.leaf for t in T])[NG[own[q]]]; g = -UP * .75 + rootdir[q] * np.interp(cov[q], [0, 1], [.95, .2])[:, None] + r.normal(0, .36, (n, 3)); g = unit(g - Nm[q] * (g * Nm[q]).sum(1)[:, None] + 1e-4); tip = unit(g + Nm[q] * (r.uniform(.12, .55, n) + .85 * np.clip(Nm[q, 1], 0, 1) + 1.0 * stand[q])[:, None]); face = unit(Nm[q] * (1 - .4 * stand[q])[:, None] + UP * (.22 + 1.1 * stand[q])[:, None] + r.normal(0, .16, (n, 3)))
        cell = np.where(r.random(n) < young, np.where(r.random(n) < .6, 'ivy3', 'ivy1'), np.where(r.random(n) < .5, 'ivy0', np.where(r.random(n) < .6, 'ivy2', 'ivy1'))); v = (.92 + .42 * puff[q] * np.clip(bulge[q, 1] * 1.2 + .35, 0, 1) + .30 * young + r.normal(0, .06, n)) * (.88 if not layer else 1); tone = tint[q] * v[:, None] * np.stack([1.02 + .14 * young + .10 * puff[q], np.ones(n), 1.02 - .22 * young - .10 * puff[q]], 1)
        C.add(P[q] + Nm[q] * (body[q] * lift + r.uniform(0, .035, n))[:, None] - tip * (size * .22)[:, None], tip, face, size, list(cell), unit(bulge[q] + r.normal(0, .10, (n, 3))), r.uniform(.88, 1.1, n), r.uniform(-.05, .35, n), r.uniform(.15, .5, n), far[q] * dark * (.62 + .38 * puff[q]), 1, 0, 1, np.clip(tone, 0, 2))
    # --- strands where the wall ends below
    q = thin(P, .24, r); q = q[(cov[q] > .15) & (stand[q] < .5)]; O = P[q] + Nm[q] * .20; dn, _ = W.cast(O, np.broadcast_to(-UP, O.shape)); H = unit(Nm[q] * [1, 0, 1] + 1e-4); lack = np.zeros(len(q))
    for y in (.45, .8, 1.2): tt, _ = W.cast(O - UP * y, -H); lack += tt > .75
    free = (dn > .9) & (lack >= 2) & (np.abs(Nm[q, 1]) < .96); full, _ = cKDTree(P).query(P[q] - UP * .55); rim = ~free & (full > .30) & (dn > .8) & (np.abs(Nm[q, 1]) < .5); s = (free & (r.random(len(q)) < .85)) | (rim & (r.random(len(q)) < .75)); q, dn, H, free = q[s], dn[s], H[s], free[s]; n = len(q)
    ln = np.minimum(dn * .85, np.where(free, r.gamma(2.8, .42, n).clip(.5, 2.6), r.uniform(.45, 1.15, n))) * np.interp(age[q], [0, 1], [.7, 1.1]); ang = r.normal(0, 1, n) * np.where(free, .8, .3); X = np.cross(UP, H); fc = H * np.cos(ang)[:, None] + X * np.sin(ang)[:, None]
    hang.add(P[q] + Nm[q] * np.where(free, .12, .14)[:, None] + UP * .12, unit(-UP + H * np.where(free, .10, .03)[:, None] + r.normal(0, .06, (n, 3))), fc, ln, ['strand0' if x < .5 else 'strand1' for x in r.random(n)], unit(H + UP * .15), np.interp(ln, [.4, 2.6], [1.25, .8]), r.uniform(-.12, .12, n), 0, far[q] * .92, 1, 0, np.where(free, 1, .5), tint[q] * r.uniform(.88, 1.12, n)[:, None])
    print(f'[ivy] {C.n:,} leaves, {under.n:,} dark cards, {hang.n} strands, {time.time() - t0:.1f}s'); return C, under, hang, wood

if __name__ == '__main__':
    W = World(['castles/*.glb', 'islands/hero*.glb']); W_NAMES += list(set(W.obj)) + W.files; T = guides(); C, U, H, wood = grow(T, W, 3); at = lambda c: Cards().extend(c, move=HERO)
    write('flora/ivy.bin', [Group('mass', 'quad', at(U), 40), Group('ivy', 'fold', at(C), 26), Group('hang', 'card', at(H), 40)])
    big = [(p, q) for p, q in wood if len(p) > 6 and q[0] > .024]; np.savez(f'{ROOT}/.build/flora/ivy_wood.npz', n=[len(p) for p, _ in big], P=np.concatenate([p for p, _ in big]), R=np.concatenate([q for _, q in big]))
