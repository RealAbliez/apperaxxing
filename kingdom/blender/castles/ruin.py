"""The broken east tower: a calm round stump, above it the torn shell of the wall, 1.2 m thick, that climbs in steps to one high tooth. Its inside looks
south-west into the sun: an arched window open to the sky, joist holes, the remnant of a winding stair. Used by skyline.py."""
import math
import numpy as np
import kit, parts as P, towers as T
from parts import TRIM, IVORY, at, mul, pt

COL, COURSE, THICK = 36, 1.5, 1.3                                  # half stones around, height of a course, thickness of the wall
# compass direction from .. to, height of the wall there (0 south, 90 east, 180 north, -90 west)
STEPS = [(-180, -154, 31.4), (-154, -134, 24.6), (-134, -108, 19.6), (-108, -70, 17.0), (-70, -20, 15.2), (-20, 40, 14.4), (40, 66, 17.8), (66, 84, 23.4), (84, 104, 30.6), (104, 118, 37.0), (118, 152, 41.2), (152, 168, 37.4), (164, 180, 32.8)]


def ruin(p, c, D, seed):
    r, h = D['r'], D['h']; t = T.Tower(r, h, seed, 1, foot=-3.5, zc=70.0); q = t.p; z0 = 13.4; t.zt = z0 - .4; g = q.r
    t.window(-24, 7.4, 1.2, 3.6, 'lancet'); t.window(28, 3.2, .75, 2.6, 'slot'); t.shaft(bands=((5.6, 'plain'),)); t.band(z0 - .1, 'plain')
    R = float(t.R(z0 + 4)); top = lambda a: next(H for a0, a1, H in STEPS if a0 <= (a + 180) % 360 - 180 <= a1); da = 360 / COL; pos = lambda a, rr, z: np.array([math.sin(math.radians(a)) * rr, -math.cos(math.radians(a)) * rr, z])
    K = int((44 - z0) / COURSE) + 1; here = np.zeros((K, COL), bool); cells = []                # which half stones stand
    for k in range(K):
        for j in range(k % 2, COL, 2):
            a = -180 + (j + 1) * da
            if z0 + (k + .75) * COURSE + g.uniform(-.1, .1) < top(a): here[k, [j, (j + 1) % COL]] = True; cells.append((k, j, a))
    for j in range(COL):                                            # nothing stands on air
        gap = np.nonzero(~here[:, j])[0]; here[gap[0]:, j] = False
    for _ in range(4):                                              # only whole stones that rest on something count
        cells = [(k, j, a) for k, j, a in cells if here[k, j] and here[k, (j + 1) % COL] and (k == 0 or here[k - 1, j] or here[k - 1, (j + 1) % COL])]; here[:] = False
        for k, j, a in cells: here[k, [j, (j + 1) % COL]] = True
    for j in range(COL): gap = np.nonzero(~here[:, j])[0]; full = gap[0]; H_ = here[:, j].copy(); H_[full:] = False; here[:, j] |= H_
    H = np.array([np.nonzero(~here[:, j])[0][0] for j in range(COL)]) * COURSE + z0
    # torn edge: whole stones through the full thickness of the wall
    for k, j, a in cells:
        up = here[k + 1, [j, (j + 1) % COL]].all() if k + 1 < K else False; side = here[k, (j - 1) % COL] and here[k, (j + 2) % COL]
        if up and side: continue
        e = 0 if up else 1; w = da * (1 - .012); a0, a1 = a - w, a + w; ro, ri = R + .06 + g.uniform(0, .05), R - THICK - .06 - g.uniform(0, .05); zb = z0 + k * COURSE + .012; zt = zb + COURSE - .024; d = g.uniform(-.42, .12, 4) * e; n = g.uniform(-2.4, 2.4, 2) * (not side)
        C = [pos(a0 + n[0], ro, zb), pos(a1 + n[1], ro, zb), pos(a1 + n[1], ri, zb), pos(a0 + n[0], ri, zb), pos(a0 + n[0], ro, zt + d[0]), pos(a1 + n[1], ro, zt + d[1]), pos(a1 + n[1], ri, zt + d[2]), pos(a0 + n[0], ri, zt + d[3])]; q.hexa(np.array(C), IVORY, bevel=.13, seg=1)
    # the wall between, outside and inside, with the open window and the joist holes
    N = 32.0; U = lambda a: ((a + 180) % 360) / 360 * N; edge = []
    for j in range(COL): edge += [(j * N / COL, H[j] - .5), ((j + 1) * N / COL, H[j] - .5)]
    edge[0] = (0.0, edge[0][1]); edge[-1] = (N, edge[0][1]); cut = np.array(edge + [(N, 46.0), (0.0, 46.0)]); keep = [0] + [i for i in range(1, len(cut)) if np.linalg.norm(cut[i] - cut[i - 1]) > 1e-6]; cut = cut[keep]
    W, WH, WA, WZ = 2.9, 8.0, 172.0, 20.2; O = P.arch(W, WH, 2.6, 5); arc = N / (2 * math.pi * R)
    joists = [(a, z) for z, A in ((18.4, (96, 110, 124, 138, 204)), (30.4, (112, 126, 140))) for a in A]
    outer = lambda u, v, d: np.stack([np.sin(np.asarray(u) / N * 2 * np.pi - np.pi) * (R + d), -np.cos(np.asarray(u) / N * 2 * np.pi - np.pi) * (R + d), np.asarray(v, float)], -1)
    inner = lambda u, v, d: outer(N - np.asarray(u), v, -THICK - np.asarray(d))
    tn = P.wash(outer, 5); P.skin(q, outer, (0, N), (z0 - .3, 46.0), [cut, P.shift(O * [arc, 1], (U(WA), WZ))], step=(2, 2), closed=True, tint=tn, hide=.3)
    ho = [P.rect(.62 * arc * 1.2, .66, N - U(a), z) for a, z in joists]; P.skin(q, inner, (0, N), (z0 - .3, 46.0), [np.c_[N - cut[:, 0], cut[:, 1]], P.shift(O * [arc * 1.2, 1], (N - U(WA), WZ))] + ho, step=(1.8, 1.8), closed=True, hide=.25)
    for a, z in joists:
        m = at(pos(a, R - THICK, z), a + 180); b = P.rect(.62, .66); P.reveal(q, b, -.02, .55, m, tint=(.6, .56, .68)); q.mesh(np.c_[b[:, 0], np.full(4, .5), b[:, 1]], [(0, 1, 2, 3)], TRIM, b, tint=P.DARK, m=m)
    mo, mi = at(pos(WA, R, WZ), WA), at(pos(WA, R - THICK, WZ), WA + 180); C = P.arch_curve(W, WH, 2.6, 5)
    P.wedges(q, C, .5, -.16, .5, mo, size=1.0, key=1.3, keyout=.08, bevel=.06); P.wedges(q, C, .5, -.16, .5, mi, size=1.0, key=1.3, keyout=.08, bevel=.06); P.reveal(q, P.offset(O, .03), .2, THICK - .15, mo); q.block((W + 1.5, THICK + .5, .34), at=(0, THICK / 2, -.32), m=mo, mat=TRIM, bevel=.07)
    q.block((.24, .30, 2.1), at=(.05, .55, 0), m=mo, mat=TRIM, bevel=.05); q.hexa([(-.12, .42, 2.05), (.2, .42, 2.05), (.2, .68, 2.05), (-.12, .68, 2.05), (-.5, .42, 2.9), (-.3, .42, 3.0), (-.3, .68, 3.0), (-.5, .68, 2.9)], TRIM, bevel=.03, m=mo)     # what is left of the tracery
    n = 11                                                            # the winding stair: steps that stick out of the wall, the lowest and the highest broken
    for i in range(n): a = 218 - 8.6 * i; z = 14.9 + .44 * i; l = 1.55 * (.55 if i in (0, n - 1) else 1) * g.uniform(.92, 1.05); q.block((.96, l, .40), at=(0, .35 - l / 2, 0), r=(0, g.uniform(-2, 2), 0), m=at(pos(a, R - THICK, z), a + 180), mat=TRIM, bevel=.06)
    q.lathe([(R - .6, z0 - .1), (R * .5, z0 + .5), (0, z0 + .7)], mat='turf', seg=16, bevel=0); q.socket('SKT_plant_tree_01', (-2.7, 1.0, z0 + .4), scale=.9, height=6.0)
    # fallen stones at the foot, on the side that looks at the visitor
    for (x, y, z), s, ro in (((7.2, -8.0, -.6), (3.3, 2.4, 2.4), (8, 14, 24)), ((11.0, -6.6, -.45), (2.2, 1.9, 1.7), (-10, 6, 64)), ((3.2, -10.2, -.5), (1.5, 1.9, 1.2), (4, -12, -18))): q.block(s, at=(x, y, z), r=ro, mat=IVORY, bevel=.13, single=True, jitter=.10)
    t.collider('east'); x, y, z = D['pos']; b = sum(len(f) - 2 for f in q.F); t.place(p, c, (x, -z, y), D['lean'], wobble=.05); print('  east (ruin)', b); return t
