"""Architectural parts placed on facades: cornices, hoods, pediments, doorcases, quoins, railings, pipes, piers.
Local axes as in units.py: x along the wall, -y outwards, z up from the bottom centre. Parts marked STONE exist twice:
plain (Bath stone texture) and with a trailing P (painted / coloured by the instance)."""
import numpy as np
from geom import MB
W1 = (1, 1, 1)
STONE = dict(cornice=(1.8, .55), string=(1.8, .24), hood=(1.6, .42), pediment=(1.6, .72), segped=(1.6, .62), keystone=(.26, .42), sillb=(1.4, .24), doorcase=(1.9, 3.35), quoin=(.60, .70), pilaster=(.52, 1.), pilbase=(.52, .55), pilcap=(.52, .60), baluster=(1.8, .85), dentil=(1.8, .30), buttress=(.6, 1.), urn=(.5, 1.0), archring=(1.2, .85))
METAL = dict(steps=(1.7, .36), arearail=(1.5, 1.15), balconette=(1.5, 1.0), downpipe=(.11, 1.), hopper=(.32, .42), pipeclip=(.18, .08), vent=(.23, .23), alarm=(.3, .36), aerial=(1., 1.8), dish=(.65, .65), skylight=(.8, 1.2), roofrail=(1.5, 1.1), projsign=(.7, .8), tieplate=(.42, .42), hoist=(1.4, .9), fin=(.09, 1.), spandrel=(1., 1.), juliet=(1.5, 1.1), canopy=(3., .4), lantern=(.3, .6), stack=(.9, 1.4), hatch=(1.6, 2.2), bracketlamp=(.4, .5))
SIZE = {**STONE, **{k + 'P': v for k, v in STONE.items()}, **METAL}


def bx(m, x0, x1, y0, y1, z0, z1, mat, t=W1): m.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, t, bottom=True)


def run(m, x0, x1, prof, mat, t=W1):
    """moulding: profile [(out, z)...] from the wall, up and back to the wall, swept along x"""
    for (o0, z0), (o1, z1) in zip(prof[:-1], prof[1:]):
        l = float(np.hypot(o1 - o0, z1 - z0)); m.face([(x0, -o0, z0), (x1, -o0, z0), (x1, -o1, z1), (x0, -o1, z1)], mat, t, [(x0, z0), (x1, z0), (x1, z0 + l), (x0, z0 + l)])
    m.face([(x0, -o, z) for o, z in prof][::-1], mat, t); m.face([(x1, -o, z) for o, z in prof], mat, t)


def stone(k, M):
    m = MB(); w, h = STONE[k]; a, b = -w / 2, w / 2
    if k == 'cornice':
        run(m, a, b, [(0, 0), (.05, 0), (.05, .08), (.09, .10), (.11, .17), (.11, .29), (.36, .29), (.36, .37), (.40, .39), (.44, .46), (.46, .50), (.46, .53), (0, .55)], M)
        for i in range(4): x = a + (i + .5) * w / 4; bx(m, x - .07, x + .07, -.32, -.10, .19, .29, M)
    if k == 'string': run(m, a, b, [(0, 0), (.04, 0), (.06, .05), (.06, .13), (.11, .17), (.11, .21), (0, .24)], M)
    if k == 'dentil': run(m, a, b, [(0, .10), (.09, .10), (.09, .16), (.15, .22), (.15, .27), (0, .30)], M); [bx(m, a + (i + .22) * w / 10, a + (i + .78) * w / 10, -.08, 0, 0, .10, M) for i in range(10)]
    if k in ('hood', 'pediment', 'segped'):
        run(m, a, b, [(0, .18), (.05, .18), (.08, .24), (.20, .26), (.20, .31), (.24, .36), (.24, .39), (0, .42)], M)
        for x in (a + .10, b - .10): bx(m, x - .06, x + .06, -.07, 0, -.12, .20, M); bx(m, x - .06, x + .06, -.16, 0, .08, .24, M)
        if k == 'pediment':
            for s in (1, -1):
                q = [(s * b, .40), (0, .72), (0, .62), (s * (b - .20), .40)]; q = q if s < 0 else q[::-1]
                m.face([(x, -.22, z) for x, z in q[::-1]], M); m.face([(s * b, -.24, .40), (0, -.24, .72), (0, 0, .72), (s * b, 0, .40)][::s], M); m.face([(s * (b - .2), -.22, .40), (0, -.22, .62), (0, -.06, .62), (s * (b - .2), -.06, .40)][::-s], M)
            m.face([(a + .2, -.05, .40), (b - .2, -.05, .40), (0, -.05, .62)], M)
        if k == 'segped':
            t = np.linspace(-1, 1, 13); f = lambda x, r: .40 + r * (1 - x * x)
            for x0, x1 in zip(t[:-1], t[1:]):
                X0, X1 = x0 * b, x1 * b; m.face([(X0, -.22, f(x0, .15)), (X1, -.22, f(x1, .15)), (X1, -.22, f(x1, .24)), (X0, -.22, f(x0, .24))], M); m.face([(X0, -.24, f(x0, .24)), (X1, -.24, f(x1, .24)), (X1, 0, f(x1, .24)), (X0, 0, f(x0, .24))], M); m.face([(X0, -.05, .4), (X1, -.05, .4), (X1, -.05, f(x1, .16)), (X0, -.05, f(x0, .16))], M)
    if k == 'keystone': m.face([(-.08, -.11, 0), (.08, -.11, 0), (.13, -.13, h), (-.13, -.13, h)], M); m.face([(-.13, -.13, h), (.13, -.13, h), (.13, 0, h), (-.13, 0, h)], M); m.face([(-.08, 0, 0), (-.08, -.11, 0), (-.13, -.13, h), (-.13, 0, h)], M); m.face([(.08, -.11, 0), (.08, 0, 0), (.13, 0, h), (.13, -.13, h)], M); m.face([(-.08, 0, 0), (.08, 0, 0), (.08, -.11, 0), (-.08, -.11, 0)], M)
    if k == 'sillb': run(m, a, b, [(0, .12), (.14, .12), (.14, .18), (.13, .20), (0, .24)], M); [bx(m, x - .05, x + .05, -.10, 0, 0, .12, M) for x in (a + .12, b - .12)]
    if k == 'doorcase':
        for x in (-.80, .80):
            bx(m, x - .16, x + .16, -.20, 0, 0, .30, M); bx(m, x - .12, x + .12, -.14, 0, .30, 2.62, M); bx(m, x - .15, x + .15, -.18, 0, 2.62, 2.78, M); bx(m, x - .06, x + .06, -.155, 0, .42, 2.5, M)
        bx(m, -.95, .95, -.16, 0, 2.78, 3.0, M); run(m, -1.08, 1.08, [(0, 3.0), (.18, 3.0), (.22, 3.06), (.40, 3.08), (.40, 3.14), (.45, 3.20), (.45, 3.24), (0, 3.28)], M)
        for s in (1, -1):
            m.face([(s * 1.08, -.45, 3.24), (0, -.45, 3.66), (0, 0, 3.66), (s * 1.08, 0, 3.24)][::s], M); m.face([(s * 1.08, -.43, 3.24), (0, -.43, 3.66), (0, -.43, 3.53), (s * .78, -.43, 3.24)][::-s], M)
        m.face([(-.8, -.20, 3.24), (.8, -.20, 3.24), (0, -.20, 3.55)], M)
    if k == 'quoin':     # one long and one short stone, repeated up a corner; x = 0 is the corner
        for z, l in ((.01, .60), (.36, .38)): m.prism([(0, -.035), (l, -.035), (l - .02, 0), (0, 0)], z, z + .325, M, W1, bottom=True)
    if k == 'pilaster': bx(m, a, b, -.13, 0, 0, 1, M); bx(m, a + .09, b - .09, -.155, -.13, 0, 1, M)
    if k == 'pilbase': run(m, a - .10, b + .10, [(0, 0), (.24, 0), (.24, .36), (.22, .40), (.19, .43), (.19, .50), (.14, .55), (0, .55)], M)
    if k == 'pilcap':
        run(m, a - .02, b + .02, [(0, 0), (.17, 0), (.17, .05), (.14, .07), (.14, .40), (.24, .46), (.24, .60), (0, .60)], M)
        for s in (1, -1): m.lathe((0, 0), [(0, 0), (0, 0)], M) if False else [m.tube([(s * (b - .02) + .11 * np.cos(i), -.17, .38 + .11 * np.sin(i)) for i in np.linspace(0, 5.6, 11)], .035, M, W1, 5), bx(m, s * .13 - .07, s * .13 + .07, -.18, -.12, .08, .34, M)]
    if k == 'baluster':
        run(m, a, b, [(0, 0), (.30, 0), (.30, .12), (.26, .14), (0, .14)], M); run(m, a, b, [(0, .70), (.30, .70), (.32, .74), (.32, .82), (0, .85)], M); bx(m, a, a + .26, -.29, -.01, .14, .70, M)
        for i in range(6): m.lathe((a + .42 + i * .245, -.15), [(.075, .14), (.05, .18), (.045, .22), (.085, .32), (.075, .40), (.04, .55), (.045, .60), (.07, .64), (.07, .70)], M, W1, 8, cap=False)
    if k == 'buttress': m.prism([(a, -.65), (b, -.65), (b, 0), (a, 0)], 0, .58, M, W1); m.face([(a, -.65, .58), (b, -.65, .58), (b, -.42, .66), (a, -.42, .66)], M); m.prism([(a + .03, -.42), (b - .03, -.42), (b - .03, 0), (a + .03, 0)], .58, .92, M, W1); m.face([(a + .03, -.42, .92), (b - .03, -.42, .92), (b - .03, 0, 1.), (a + .03, 0, 1.)], M)
    if k == 'urn': m.lathe((0, -.15), [(.17, 0), (.17, .14), (.07, .20), (.07, .28), (.22, .48), (.24, .62), (.15, .72), (.18, .76), (.05, .88), (.06, .94), (0, 1.0)], M, W1, 12)
    if k == 'archring':      # radiating voussoirs over an arched head
        r0, r1 = .60, .86; n = 11
        for i in range(n):
            t0, t1 = np.pi * (i + .04) / n, np.pi * (i + .96) / n; o = .10 if i == n // 2 else .055; e = .08 if i == n // 2 else 0; P = [(r0 * np.cos(t0), r0 * np.sin(t0)), ((r1 + e) * np.cos(t0), (r1 + e) * np.sin(t0)), ((r1 + e) * np.cos(t1), (r1 + e) * np.sin(t1)), (r0 * np.cos(t1), r0 * np.sin(t1))]
            m.face([(x, -o, z) for x, z in P][::-1], M)
            for p, q in zip(P, P[1:] + P[:1]): m.face([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], -o, q[1]), (p[0], -o, p[1])], M)
    return m


def metal(k):
    m = MB(); w, h = METAL[k]; a, b = -w / 2, w / 2; I = 'metal_dark'
    if k == 'steps': [bx(m, a - .1 * (1 - i), b + .1 * (1 - i), -.72 + .34 * i, 0, .18 * i, .18 * (i + 1), 'quay', (1.25, 1.2, 1.15)) for i in range(2)]
    if k == 'arearail':
        for z in (.12, .98): bx(m, a, b, -.02, .02, z, z + .035, I)
        for i in range(12): x = a + (i + .5) * w / 12; m.tube([(x, 0, 0), (x, 0, 1.06)], .010, I, W1, 4); m.lathe((x, 0), [(.006, 1.05), (.022, 1.09), (0, 1.17)], I, W1, 4)
        m.tube([(a, 0, 0), (a, 0, 1.16)], .022, I, W1, 6); m.lathe((a, 0), [(.02, 1.15), (.045, 1.20), (.03, 1.25), (0, 1.30)], I, W1, 8); bx(m, a, b, -.10, .10, -.22, 0, 'quay', (1.2, 1.15, 1.1))
    if k == 'balconette':
        bx(m, a, b, -.45, 0, -.09, 0, 'ashlar'); [bx(m, x - .04, x + .04, -.38, 0, -.30, -.09, 'ashlar') for x in (a + .15, b - .15)]
        for z in (.06, .90): m.tube([(a + .02, 0, z), (a + .02, -.42, z), (b - .02, -.42, z), (b - .02, 0, z)], .014, I, W1, 4)
        for i in range(9):
            x = a + .08 + i * (w - .16) / 8; m.tube([(x, -.42, .06), (x, -.42, .90)], .009, I, W1, 4)
            if i < 8: m.tube([(x + .085 + .06 * np.cos(t), -.42, .72 + .06 * np.sin(t)) for t in np.linspace(0, 6.28, 9)], .007, I, W1, 3); m.tube([(x, -.42, .1), (x + (w - .16) / 8, -.42, .6)], .006, I, W1, 3); m.tube([(x + (w - .16) / 8, -.42, .1), (x, -.42, .6)], .006, I, W1, 3)
    if k == 'downpipe': m.tube([(0, -.09, 0), (0, -.09, 1)], .05, 'upaint', W1, 8, cap=False)
    if k == 'pipeclip': bx(m, -.09, .09, -.15, 0, 0, .06, 'upaint'); m.lathe((0, -.09), [(.066, 0), (.066, .07)], 'upaint', W1, 8)
    if k == 'hopper': m.prism([(-.16, -.24), (.16, -.24), (.16, 0), (-.16, 0)], .20, .42, 'upaint', W1, bottom=True); m.face([(-.16, -.24, .20), (.16, -.24, .20), (.05, -.13, 0), (-.05, -.13, 0)][::-1], 'upaint'); m.face([(-.16, 0, .2), (-.16, -.24, .2), (-.05, -.13, 0), (-.05, -.03, 0)][::-1], 'upaint'); m.face([(.16, -.24, .2), (.16, 0, .2), (.05, -.03, 0), (.05, -.13, 0)][::-1], 'upaint')
    if k == 'vent': bx(m, a, b, -.015, 0, 0, h, 'upaint'); [bx(m, a + .02, b - .02, -.03, 0, z, z + .012, 'metal_dark') for z in np.arange(.03, .2, .035)]
    if k == 'alarm': m.prism([(a, -.07), (b, -.07), (b, 0), (a, 0)], 0, h, 'upaint', W1, bottom=True); bx(m, a + .05, b - .05, -.085, -.07, .05, .14, 'red_glow')
    if k == 'aerial': m.tube([(0, 0, 0), (0, 0, 1.7)], .018, 'metal', W1, 5); m.tube([(-.5, 0, 1.6), (.5, 0, 1.6)], .010, 'metal', W1, 4); [m.tube([(x, -.18 + .04 * abs(i), 1.6), (x, .18 - .04 * abs(i), 1.6)], .005, 'metal', W1, 3) for i, x in enumerate(np.linspace(-.48, .48, 9))]
    if k == 'dish': m.tube([(0, 0, .3), (0, -.22, .3)], .02, 'metal', W1, 5); r = np.linspace(0, .32, 5); T = np.linspace(0, 6.283, 17); f = lambda q, t: (q * np.cos(t), -.22 - .9 * q * q, .34 + q * np.sin(t)); [m.face([f(r[i], T[j + 1]), f(r[i + 1], T[j + 1]), f(r[i + 1], T[j]), f(r[i], T[j])], 'metal', (.75, .76, .78)) for i in range(4) for j in range(16)]; m.tube([(0, -.22, .05), (0, -.52, .30)], .012, 'metal', W1, 4)
    if k == 'skylight': pass
    if k == 'roofrail': [m.tube([(a, 0, z), (b, 0, z)], .022, 'metal', W1, 6) for z in (.55, 1.1)]; m.tube([(a, 0, 0), (a, 0, 1.1)], .022, 'metal', W1, 6); m.tube([(a, 0, .9), (a, .7, 0)], .018, 'metal', W1, 5); bx(m, a - .1, a + .1, .55, .85, 0, .10, 'rubber')
    if k == 'projsign': m.tube([(0, 0, .76), (0, -.80, .76)], .016, I, W1, 6); m.tube([(0, 0, .55), (0, -.45, .76)], .010, I, W1, 4); bx(m, -.025, .025, -.76, -.10, .08, .70, 'upaint'); bx(m, -.03, .03, -.70, -.16, .30, .46, 'white_paint')
    if k == 'tieplate': m.tube([(-.2, -.03, .02), (.2, -.03, .40)], .028, I, W1, 5); m.tube([(.2, -.03, .02), (-.2, -.03, .40)], .028, I, W1, 5); m.lathe((0, -.03), [(.0, .16), (.06, .17), (.06, .25), (0, .26)], I, W1, 8)
    if k == 'hoist': bx(m, -.09, .09, -1.5, 0, .5, .72, I); bx(m, -.6, .6, -.95, 0, .72, .80, 'timber'); m.tube([(0, 0, .0), (0, -1.2, .5)], .04, I, W1, 5); m.lathe((0, -1.3), [(.0, .30), (.10, .32), (.10, .48), (0, .5)], I, W1, 10)
    if k == 'fin': bx(m, a, b, -.24, 0, 0, 1, 'upaint')
    if k == 'spandrel': bx(m, a, b, -.03, 0, 0, 1, 'upaint'); bx(m, a + .02, b - .02, -.045, -.03, .02, .06, 'metal_dark')
    if k == 'juliet':
        for z in (.08, 1.05): bx(m, a, b, -.09, -.05, z, z + .04, 'upaint')
        [bx(m, x - .007, x + .007, -.08, -.06, .1, 1.06, 'upaint') for x in np.linspace(a + .02, b - .02, 14)]
    if k == 'canopy': bx(m, a, b, -1.35, 0, .12, .34, 'upaint'); bx(m, a, b, -1.38, 0, .34, .40, 'metal_dark'); bx(m, a, b, -1.30, -.02, .09, .12, 'white_paint'); [m.lathe((x, -.7), [(.09, .075), (.09, .092)], 'lamp', (1, .92, .8), 10) for x in (-.9, 0, .9)]
    if k in ('lantern', 'bracketlamp'): m.tube([(0, 0, .30), (0, -.22, .42)], .014, I, W1, 5); m.lathe((0, -.24), [(.05, .02), (.09, .05), (.12, .34), (.13, .35)], 'lamp', (1, .85, .6), 6, False); m.lathe((0, -.24), [(.15, .35), (.08, .44), (.02, .47), (.0, .52)], I, W1, 6, False)
    if k == 'stack': bx(m, a, b, -.45, .45, 0, h, 'metal', (.8, .82, .84)); [bx(m, a - .01, b + .01, -.46, -.45, z, z + .02, I) for z in np.arange(.2, h - .1, .12)]; m.lathe((0, 0), [(.30, h), (.30, h + .25), (.26, h + .25)], 'metal', W1, 14)
    if k == 'hatch': bx(m, a, b, -.8, .8, 0, 2.1, 'cladding', (.55, .56, .58)); bx(m, a - .06, b + .06, -.86, .86, 2.1, 2.2, 'metal_dark'); bx(m, -.45, .45, -.82, -.80, .05, 2.0, 'metal', (.45, .46, .48))
    if not m.n: bx(m, a, b, -.6, .6, .0, .14, I); m.face([(a + .06, -.54, .15), (b - .06, -.54, .15), (b - .06, .54, .15), (a + .06, .54, .15)], 'glass')
    return m


def parts(): return {**{k: stone(k, 'ashlar') for k in STONE}, **{k + 'P': stone(k, 'upaint') for k in STONE}, **{k: metal(k) for k in METAL}}
