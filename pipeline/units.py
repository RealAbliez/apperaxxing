"""Modelled instanced parts. Window units: x = along wall, -y = outwards, origin bottom-centre at glass plane.
Vehicles / boats: forward = +x.  Furniture: +x faces the carriageway."""
import numpy as np
from geom import MB
from buildings import WIN
DK = (.09, .095, .10); W1 = (1, 1, 1)


def bx(m, x0, x1, y0, y1, z0, z1, mat, t=W1):
    m.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, t, bottom=True)


def glass(m, x0, x1, z0, z1, y=.0, mat='glass', wh=None):
    w, h = wh or (1, 1); f = lambda x, z: ((x - x0) / (x1 - x0) if wh is None else x / w + .5, (z - z0) / (z1 - z0) if wh is None else z / h)
    m.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, W1, [f(x0, z0), f(x1, z0), f(x1, z1), f(x0, z1)])


def frame(m, w, h, t=.06, d=.05, mat='frame', z0=0., cx=0., y=0.):
    a, b = cx - w / 2, cx + w / 2
    bx(m, a, a + t, y - d, y, z0, z0 + h, mat); bx(m, b - t, b, y - d, y, z0, z0 + h, mat); bx(m, a + t, b - t, y - d, y, z0, z0 + t, mat); bx(m, a + t, b - t, y - d, y, z0 + h - t, z0 + h, mat)


def windows():
    U = {}
    for k in ('sash66', 'sash22'):
        w, h = WIN[k]; m = MB(); glass(m, -w / 2, w / 2, 0, h); frame(m, w, h, .055, .07); hm = h * .5
        bx(m, -w / 2, w / 2, -.055, 0, hm - .025, hm + .025, 'frame'); bx(m, -w / 2 + .055, w / 2 - .055, -.035, 0, .055, .12, 'frame')
        for z0, z1, y in ((.1, hm, -.025), (hm, h - .05, -.045)):
            for i in ((1, 2) if k == 'sash66' else (1,)): x = -w / 2 + .05 + (w - .1) * i / (3 if k == 'sash66' else 2); bx(m, x - .011, x + .011, y, 0, z0, z1, 'frame')
            if k == 'sash66': z = (z0 + z1) / 2; bx(m, -w / 2 + .05, w / 2 - .05, y, 0, z - .011, z + .011, 'frame')
        U[k] = m
    m = MB(); w, h = WIN['case']; glass(m, -w / 2, w / 2, 0, h); frame(m, w, h, .06, .06); bx(m, -.035, .035, -.06, 0, 0, h, 'frame'); frame(m, w / 2 - .05, h - .1, .04, .075, z0=.05, cx=w / 4); bx(m, -w / 2, 0, -.06, 0, h * .72, h * .72 + .05, 'frame'); U['case'] = m
    m = MB(); w, h = WIN['tall']; glass(m, -w / 2, w / 2, 0, h); frame(m, w, h, .05, .07); bx(m, -.022, .022, -.06, 0, 0, h, 'frame'); bx(m, -w / 2, w / 2, -.06, 0, h * .3, h * .3 + .045, 'frame'); U['tall'] = m
    m = MB(); w, h = WIN['panel']; glass(m, -w / 2, w / 2, 0, h); frame(m, w, h, .03, .10); bx(m, -w / 2, w / 2, -.05, 0, h * .78, h * .78 + .04, 'frame'); U['panel'] = m
    m = MB(); w, h = WIN['ribbon']; glass(m, -w / 2, w / 2, 0, h); frame(m, w, h, .05, .06); [bx(m, x - .025, x + .025, -.06, 0, 0, h, 'frame') for x in (-w / 6, w / 6)]; bx(m, -w / 2, -w / 6, -.055, 0, h * .7, h * .7 + .04, 'frame'); U['ribbon'] = m
    # arched and pointed windows: glass plus stone spandrels filling the square head of the opening
    for k, pointed in (('arch', 0), ('lancet', 1)):
        m = MB(); w, h = WIN[k]; r = w / 2; sp = h - (r if not pointed else w * .87); N = 10; t = np.linspace(0, 1, N + 1)
        if pointed: th = t * np.pi / 3; X = -w / 2 + w - w * np.cos(th) ; X = np.minimum(-w / 2 + w * (1 - np.cos(th)), 0); Z = sp + w * np.sin(th)
        else: th = t * np.pi / 2; X = -r * np.cos(th); Z = sp + r * np.sin(th)
        Lf = list(zip(X, Z)); arc = Lf + [(-x, z) for x, z in Lf[::-1][1:]]
        pts = [(-w / 2, 0), (w / 2, 0)] + arc[::-1]; m.face([(x, 0, z) for x, z in pts], 'glass', W1, [(x / w + .5, z / h) for x, z in pts])
        for (x0, z0), (x1, z1) in zip(arc[:-1], arc[1:]):
            m.face([(x0, -.12, z0), (x1, -.12, z1), (x1, -.12, h), (x0, -.12, h)], 'ashlar', (1.02, 1, .97)); m.face([(x0, 0, z0), (x1, 0, z1), (x1, -.12, z1), (x0, -.12, z0)], 'ashlar', (.9, .9, .9))
        fr = 'frame' if not pointed else 'ashlar'; q = .05 if not pointed else .12
        for x in (-w / 2, w / 2 - q): bx(m, x, x + q, -.07, 0, 0, sp, fr)
        bx(m, -w / 2, w / 2, -.07, 0, 0, q, fr); bx(m, -q / 2, q / 2, -.07, 0, 0, h * .98, fr)
        if pointed:
            a = np.linspace(0, np.pi, 9)
            for c in (-w / 4, w / 4): m.tube([(c + w / 4 * np.cos(i), -.05, sp + w / 4 * np.sin(i) * 1.3) for i in a], .045, 'ashlar')
            m.tube([(.24 * np.cos(i * 1.05), -.05, sp + w * .55 + .24 * np.sin(i * 1.05)) for i in np.linspace(0, 6, 13)], .04, 'ashlar')
            for z in np.arange(.8, sp, .8): bx(m, -w / 2, w / 2, -.02, 0, z, z + .02, 'metal_dark')
        else: [bx(m, -w / 2, w / 2, -.05, 0, z, z + .035, 'frame') for z in (h * .33, sp)]
        U[k] = m
    # shopfront with a real interior behind clear glass
    m = MB(); w, h = WIN['shop']; dw = 1.0; glass(m, -w / 2, w / 2 - dw, .5, h - .55, 0, 'shopglass'); glass(m, w / 2 - dw, w / 2, .06, h - .55, .35, 'shopglass'); glass(m, -w / 2, w / 2, h - .5, h, 0, 'shopglass')
    bx(m, -w / 2, w / 2 - dw, -.07, .35, 0, .5, 'upaint'); [bx(m, x, x + .06, -.05, .03, .5, h, 'upaint') for x in (-w / 2, -w / 2 + (w - dw) / 2, w / 2 - dw - .06)]; bx(m, w / 2 - .06, w / 2, -.05, .4, 0, h, 'upaint'); bx(m, -w / 2, w / 2, -.06, .05, h - .56, h - .49, 'upaint'); frame(m, dw - .08, h - .6, .08, .05, 'upaint', cx=w / 2 - dw / 2, y=.35); bx(m, w / 2 - .3, w / 2 - .27, .25, .29, .9, 1.5, 'metal')
    D = 3.2; a, b = -w / 2, w / 2
    m.face([(a, D, 0), (b, D, 0), (b, D, h), (a, D, h)], 'interior'); m.face([(a, .36, 0), (a, D, 0), (a, D, h), (a, .36, h)], 'interior'); m.face([(b, D, 0), (b, .36, 0), (b, .36, h), (b, D, h)], 'interior'); m.face([(a, .36, .02), (b, .36, .02), (b, D, .02), (a, D, .02)], 'timber'); m.face([(a, D, h), (b, D, h), (b, .0, h), (a, .0, h)], 'lamp', (.5, .47, .42))
    [bx(m, x, x + .5, .5, .9, .5, .5 + z, 'interior') for x, z in ((-1.3, .5), (-.6, .8), (.0, .4))]; U['shop'] = m
    m = MB(); w, h = WIN['door']; bx(m, -w / 2 + .08, w / 2 - .08, -.05, 0, .1, 2.1, 'upaint'); bx(m, -w / 2, w / 2, -.22, 0, 0, .1, 'ashlar'); frame(m, w, h, .08, .09, 'white_paint'); bx(m, -w / 2, w / 2, -.09, 0, 2.1, 2.18, 'white_paint'); glass(m, -w / 2 + .08, w / 2 - .08, 2.18, h - .08, -.02)
    for x0, x1 in ((-.38, -.05), (.05, .38)):
        for z0, z1 in ((.25, .85), (1.0, 1.45), (1.55, 1.98)): bx(m, x0, x1, -.075, -.04, z0, z1, 'upaint')
    m.lathe((.34, -.09), [(.0, 1.05), (.035, 1.06), (.035, 1.1), (0., 1.11)], 'gold', seg=8); bx(m, -.12, .12, -.082, -.05, .92, .97, 'gold'); [m.tube([(0, -.04, 2.18), (np.cos(i) * .42, -.04, 2.18 + np.sin(i) * .4)], .012, 'white_paint', seg=4) for i in np.linspace(.4, 2.74, 5)]; U['door'] = m
    m = MB(); w, h = WIN['gdoor']; glass(m, -w / 2, w / 2, .03, h, 0, 'shopglass'); frame(m, w, h, .06, .08); bx(m, -.04, .04, -.08, 0, 0, 2.15, 'frame'); bx(m, -w / 2, w / 2, -.08, 0, 2.15, 2.22, 'frame'); [m.tube([(x, -.13, .85), (x, -.13, 1.5)], .015, 'metal') for x in (-.1, .1)]; m.face([(-w / 2, 2.5, 0), (w / 2, 2.5, 0), (w / 2, 2.5, h), (-w / 2, 2.5, h)], 'interior'); m.face([(-w / 2, 0, .01), (w / 2, 0, .01), (w / 2, 2.5, .01), (-w / 2, 2.5, .01)], 'paving'); m.face([(-w / 2, 2.5, h), (w / 2, 2.5, h), (w / 2, 0, h), (-w / 2, 0, h)], 'lamp', (.5, .48, .45)); U['gdoor'] = m
    m = MB(); w, h = WIN['roller']; n = 34; [m.face([(-w / 2, -.02 * (i % 2), h * i / n), (w / 2, -.02 * (i % 2), h * i / n), (w / 2, -.02 * ((i + 1) % 2), h * (i + 1) / n), (-w / 2, -.02 * ((i + 1) % 2), h * (i + 1) / n)], 'metal', (.55, .57, .6)) for i in range(n)]; bx(m, -w / 2, w / 2, -.12, 0, h - .3, h, 'metal', (.5, .5, .52)); U['roller'] = m
    m = MB(); w, h = WIN['louvre']; bx(m, -w / 2, w / 2, -.05, .05, 0, h, 'metal_dark', (.3, .3, .3)); [bx(m, -w / 2, w / 2, -.16, -.06, z, z + .05, 'metal', (.8, .82, .84)) for z in np.arange(.05, h, .2)]; U['louvre'] = m
    m = MB(); w, h = WIN['dormer']; glass(m, -.5, .5, .15, 1.3, -.02); frame(m, 1.1, 1.25, .07, .08, 'white_paint', .1); bx(m, -.65, -.55, -.05, 2.4, 0, 1.4, 'seam', (.55, .56, .6)); bx(m, .55, .65, -.05, 2.4, 0, 1.4, 'seam', (.55, .56, .6)); bx(m, -.75, .75, -.2, 2.6, 1.4, 1.52, 'seam', (.5, .5, .55)); U['dormer'] = m
    # canted stone bay
    m = MB(); P = [(-1.15, 0), (-.7, -.75), (.7, -.75), (1.15, 0)]; h = 2.75; m.prism(P, -.5, .75, 'ashlar', (1, .98, .95)); m.prism(P, 2.35, h, 'ashlar', (1, .98, .95), bottom=True); Q = [(-1.3, 0), (-.8, -.9), (.8, -.9), (1.3, 0)]; m.prism(Q, h, h + .1, 'ashlar', bottom=True); m.prism(Q, .7, .78, 'ashlar')
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); d = (b - a) / L; q = np.array((d[1], -d[0])); g0, g1 = a + d * .14 - q * .06, b - d * .14 - q * .06
        m.face([(*g0, .78), (*g1, .78), (*g1, 2.35), (*g0, 2.35)], 'glass', W1, [(0, 0), (1, 0), (1, 1), (0, 1)]); [m.box(p, d, .75, 2.36, .16, .18, 'ashlar') for p in (a + d * .08 - q * .08, b - d * .08 - q * .08)]; c = (g0 + g1) / 2 + q * .03; m.box(c, d, 1.53, 1.59, L - .3, .06, 'white_paint'); m.box(c, d, .78, .86, L - .3, .06, 'white_paint'); m.box(c, d, 2.29, 2.35, L - .3, .06, 'white_paint')
        if L > 1.2: m.box(c, d, .78, 2.35, .07, .07, 'white_paint')
    U['bay'] = m
    m = MB(); w = 3.; bx(m, -w / 2, w / 2, -1.45, 0, -.2, 0, 'concrete', (1.1, 1.1, 1.1)); [m.face([p, q, (q[0], q[1], 1.05), (p[0], p[1], 1.05)], 'roofglass') for p, q in (((-w / 2, -1.42, .05), (w / 2, -1.42, .05)), ((-w / 2, 0, .05), (-w / 2, -1.42, .05)), ((w / 2, -1.42, .05), (w / 2, 0, .05)))]; m.tube([(-w / 2, 0, 1.08), (-w / 2, -1.42, 1.08), (w / 2, -1.42, 1.08), (w / 2, 0, 1.08)], .025, 'metal'); [m.tube([(x, -1.42, 0), (x, -1.42, 1.08)], .02, 'metal', seg=4) for x in (-w / 2, -w / 6, w / 6, w / 2)]; bx(m, .5, .95, -1.0, -.55, 0, .7, 'metal_dark'); U['balcony'] = m
    m = MB(); m.lathe((0, 0), [(.15, 0), (.13, .1), (.105, .5), (.13, .55), (.13, .66), (.1, .68)], 'upaint', seg=10); U['pot'] = m
    m = MB(); w, d, h = 1.6, .9, 1.2; bx(m, -w / 2, w / 2, -d / 2, d / 2, .15, h, 'metal', (.8, .81, .82)); bx(m, -w / 2 - .05, w / 2 + .05, -.3, -.2, 0, .15, 'metal_dark'); bx(m, -w / 2 - .05, w / 2 + .05, .2, .3, 0, .15, 'metal_dark'); [m.lathe((x, 0), [(.33, h), (.33, h + .08), (.28, h + .08), (.27, h + .02)], 'metal_dark', seg=14) for x in (-.4, .4)]; [bx(m, -w / 2 + .08, w / 2 - .08, -d / 2 - .015, -d / 2, z, z + .04, 'metal_dark') for z in np.arange(.25, 1.1, .09)]; U['ac'] = m
    m = MB(); w = 3.; m.face([(-w / 2, -1.25, -.62), (w / 2, -1.25, -.62), (w / 2, 0, 0), (-w / 2, 0, 0)], 'upaint'); m.face([(-w / 2, 0, -.01), (w / 2, 0, -.01), (w / 2, -1.25, -.63), (-w / 2, -1.25, -.63)], 'upaint'); m.face([(-w / 2, -1.25, -.84), (w / 2, -1.25, -.84), (w / 2, -1.25, -.62), (-w / 2, -1.25, -.62)], 'upaint'); U['awning'] = m
    m = MB(); w, d = 1.7, 1.0; m.face([(-w / 2, -d / 2, .08), (w / 2, -d / 2, .08), (w / 2, d / 2, .42), (-w / 2, d / 2, .42)], 'solar', W1, [(0, 0), (1, 0), (1, 1), (0, 1)]); m.face([(-w / 2, d / 2, .4), (w / 2, d / 2, .4), (w / 2, -d / 2, .06), (-w / 2, -d / 2, .06)], 'metal'); [bx(m, x, x + .04, -.45, .45, -.15, .1, 'metal') for x in (-.7, .7)]; U['solar'] = m
    from ornament import parts
    U.update(parts())
    assert set(U) == set(WIN), set(WIN) ^ set(U)
    return {k: U[k].data() for k in WIN}


def wheel(m, x, y, r=.32, w=.22):
    s = np.sign(y); a = np.linspace(0, 2 * np.pi, 21)[:-1]; ring = lambda rr, yy: [(x + rr * np.cos(i), yy, r + rr * np.sin(i)) for i in a]
    pr = [(r * .62, y), (r * .95, y), (r, y - s * .03), (r, y - s * (w - .03)), (r * .9, y - s * w)]
    for (r0, y0), (r1, y1) in zip(pr[:-1], pr[1:]):
        A, B = ring(r0, y0), ring(r1, y1)
        for i in range(20): j = (i + 1) % 20; q = [A[i], A[j], B[j], B[i]]; m.face(q if s > 0 else q[::-1], 'rubber', W1, smooth=True)
    q = ring(r * .62, y - s * .03); m.face(q[::-1] if s > 0 else q, 'metal_dark', (2, 2, 2))
    for k in range(5): t = k * 2 * np.pi / 5; c, n = np.array((np.cos(t), np.sin(t))), np.array((-np.sin(t), np.cos(t))); p = [c * .04 * 0 + n * .035, c * r * .6 + n * .03, c * r * .6 - n * .03, -n * .035]; f = [(x + u[0], y - s * .012, r + u[1]) for u in p]; m.face(f if s < 0 else f[::-1], 'metal', (1.2, 1.2, 1.2)); 


def car(L, W, H, kind='hatch', paint='carpaint'):
    """lofted body: stations along x with belt line, tumblehome cabin, flush glass"""
    m = MB(); h = L / 2; hw = W / 2; belt = .56 * H + .08
    prof = {'hatch': [(-1, .50, .62, 0), (-.985, .30, .74, 0), (-.95, .26, .90, .2), (-.86, .25, 1.30 / 1.45, 1), (-.62, .25, .985, 1), (-.2, .22, 1., 1), (.10, .22, .97, 1), (.44, .24, .66, .1), (.70, .26, .62, 0), (.90, .28, .55, 0), (.985, .32, .46, 0), (1, .42, .44, 0)],
            'suv': [(-1, .55, .66, 0), (-.985, .36, .80, 0), (-.96, .3, .93, .6), (-.88, .3, .97, 1), (-.6, .3, .99, 1), (-.1, .3, 1., 1), (.14, .3, .97, 1), (.42, .3, .68, .1), (.7, .32, .65, 0), (.92, .34, .60, 0), (.99, .38, .5, 0), (1, .5, .48, 0)],
            'saloon': [(-1, .45, .60, 0), (-.985, .3, .68, 0), (-.80, .26, .70, 0), (-.72, .25, .72, .2), (-.42, .24, .96, 1), (-.1, .22, 1., 1), (.12, .22, .97, 1), (.46, .24, .66, .1), (.72, .26, .62, 0), (.92, .28, .54, 0), (.99, .32, .46, 0), (1, .42, .44, 0)],
            'van': [(-1, .4, .97, 1), (-.99, .3, 1., 1), (-.5, .28, 1., 1), (.0, .28, 1., 1), (.30, .28, .99, 1), (.42, .28, .95, 1), (.70, .3, .60, .15), (.9, .3, .54, 0), (.985, .34, .46, 0), (1, .45, .44, 0)]}[kind]
    S = []
    for x, zb, zt, cab in prof:
        zt *= H; e = 1 - .10 * max(0, abs(x) - .8) / .2 - (.06 if abs(x) == 1 else 0); w = hw * e; zl = min(belt, zt - .04); tb = (.80 if kind != 'van' else .92) * cab + .93 * (1 - cab)
        S.append((x * h, [(0, zb), (w * .92, zb), (w * .995, zb + .1), (w, min(.6, zl - .1)), (w * .975, zl), (w * tb, zt - .05), (w * (tb - .1), zt), (0, zt + .015)], cab))
    for a, b in zip(S[:-1], S[1:]):
        for i in range(7):
            for s in (1, -1):
                q = [(a[0], s * a[1][i][0], a[1][i][1]), (b[0], s * b[1][i][0], b[1][i][1]), (b[0], s * b[1][i + 1][0], b[1][i + 1][1]), (a[0], s * a[1][i + 1][0], a[1][i + 1][1])]
                gl = False
                if kind != 'van': gl = (i == 4 and min(a[2], b[2]) >= .95 or i >= 5 and abs(a[1][7][1] - b[1][7][1]) > .13 * H and max(a[2], b[2]) > .5) or (i == 4 and max(a[2], b[2]) >= .95 and min(a[2], b[2]) > .05)
                else: gl = a[0] > .1 * h and (i == 4 and a[2] == 1 and b[2] >= .15 or i >= 5 and abs(a[1][7][1] - b[1][7][1]) > .13 * H)
                m.face(q if s < 0 else q[::-1], 'rubber' if i == 0 else ('glass' if gl else paint), W1, None if not gl else [(0, .1), (.3, .1), (.3, .3), (0, .3)], smooth=not gl and i > 0)
    for e, sg in ((S[0], -1), (S[-1], 1)): p = [(e[0], y, z) for y, z in e[1]] + [(e[0], -y, z) for y, z in e[1][::-1][1:-1]]; m.face(p if sg > 0 else p[::-1], paint)
    wx = h * .62; r = .33 if kind != 'suv' else .37
    for x in (-wx, wx):
        for s in (1, -1):
            wheel(m, x, s * (hw + .005), r); a = np.linspace(0, np.pi, 13); c = [(x + (r + .05) * np.cos(i), s * (hw + .004), r + (r + .05) * np.sin(i)) for i in a]; m.face(c if s < 0 else c[::-1], 'rubber')
    for s in (1, -1):
        bx(m, h * .925, h * .985, s * hw * .80 - .16, s * hw * .80 + .10 if s < 0 else s * hw * .80 + .10, .40 * H + .05, .40 * H + .16, 'mirror'); bx(m, -h * .995, -h * .95, s * hw * .82 - .09, s * hw * .82 + .09, .5 * H, .5 * H + .22, 'red_glow'); bx(m, h * .30, h * .38, s * (hw + .09) - .08, s * (hw + .09) + .08, belt, belt + .14, paint)
    bx(m, h - .02, h + .012, -.26, .26, .42, .53, 'white_paint'); bx(m, -h - .012, -h + .02, -.26, .26, .62, .73, 'yellow_paint'); bx(m, h - .03, h + .006, -.5, .5, .27, .38, 'rubber')
    return m


def bus():
    m = MB(); L, W, H = 10.9, 2.52, 4.3; c = .28
    def ring(z, ins=0.): w, l = W / 2 - ins, L / 2 - ins; a = np.linspace(0, np.pi / 2, 5); P = []; [P.extend([(sx * (l - c) + c * np.cos(i + o), sy * (w - c) + c * np.sin(i + o)) for i in a]) for sx, sy, o in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))]; return P
    bands = [(.3, .32, 'rubber', W1), (.32, 1.05, 'paint', (.32, .05, .30)), (1.05, 2.05, 'glass', W1), (2.05, 2.62, 'paint', (.86, .86, .88)), (2.62, 3.55, 'glass', W1), (3.55, 4.12, 'paint', (.86, .86, .88))]
    for z0, z1, mt, t in bands:
        P = ring(0); n = len(P)
        for i in range(n): a, b = P[i], P[(i + 1) % n]; m.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mt, t, [(.0, .1), (.2, .1), (.2, .3), (.0, .3)] if mt == 'glass' else None, smooth=True)
    A, B = ring(0), ring(.22); n = len(A); [m.face([(*A[i], 4.12), (*A[(i + 1) % n], 4.12), (*B[(i + 1) % n], H), (*B[i], H)], 'paint', (.86, .86, .88), smooth=True) for i in range(n)]; m.face([(*p, H) for p in B], 'paint', (.86, .86, .88)); m.face([(*p, .3) for p in A[::-1]], 'rubber')
    for s in (1, -1):
        for x in np.arange(-L / 2 + 1.2, L / 2 - .6, 1.45): [bx(m, x - .04, x + .04, s * W / 2 - .008, s * W / 2 + .008, z0, z1, 'rubber') for z0, z1 in ((1.05, 2.05), (2.62, 3.55))]
        [wheel(m, x, s * (W / 2 + .004), .48, .3) for x in (-2.9, 2.9)]; bx(m, L / 2 - .05, L / 2 + .01, s * .95 - .16, s * .95 + .16, .65, .85, 'mirror'); bx(m, -L / 2 - .01, -L / 2 + .05, s * 1.0 - .1, s * 1.0 + .1, .8, 1.25, 'red_glow'); m.tube([(L / 2 - .1, s * 1.1, 2.2), (L / 2 + .25, s * 1.38, 2.1)], .02, 'rubber'); bx(m, L / 2 + .2, L / 2 + .27, s * 1.38 - .1, s * 1.38 + .1, 1.7, 2.1, 'rubber')
    bx(m, L / 2 - .02, L / 2 + .012, -.85, .85, 2.16, 2.5, 'rubber'); bx(m, L / 2 + .012, L / 2 + .016, -.7, -.35, 2.22, 2.44, 'lamp', (1., .6, .1)); bx(m, L / 2 + .012, L / 2 + .016, -.2, .7, 2.24, 2.42, 'lamp', (1., .6, .1)); [bx(m, 3.7, 4.85, -W / 2 - .006, -W / 2 + .01, .36, 2.1, 'glass') for _ in (0,)]
    return m


def hull(m, L, W, z0, zd, mat, t, bow=.35, stern=.85, seg=16, tum=.8):
    x = np.linspace(-L / 2, L / 2, seg + 1); f = np.where(x > L / 2 - L * bow, np.sqrt(np.clip(1 - ((x - (L / 2 - L * bow)) / (L * bow)) ** 2, 0, 1)), 1.) * np.where(x < -L / 2 + L * .15, stern + (1 - stern) * (x + L / 2) / (L * .15), 1.); f = np.maximum(f, .02); sh = zd + .25 * np.clip((x - L * .1) / (L * .4), 0, 1) ** 2 * (zd / .8)
    for s in (1, -1):
        for i in range(seg): a, b = i, i + 1; q = [(x[a], s * W / 2 * f[a] * tum, z0), (x[b], s * W / 2 * f[b] * tum, z0), (x[b], s * W / 2 * f[b], sh[b]), (x[a], s * W / 2 * f[a], sh[a])]; m.face(q if s < 0 else q[::-1], mat, t, smooth=True)
        m.tube([(x[i], s * W / 2 * f[i], sh[i]) for i in range(seg + 1)], .035, 'timber', seg=5)
    [m.face([(x[i], -W / 2 * f[i], sh[i] - .06), (x[i + 1], -W / 2 * f[i + 1], sh[i + 1] - .06), (x[i + 1], W / 2 * f[i + 1], sh[i + 1] - .06), (x[i], W / 2 * f[i], sh[i] - .06)], 'timber', (1.2, 1.15, 1.)) for i in range(seg)]
    q = [(x[0], W / 2 * f[0] * tum, z0), (x[0], -W / 2 * f[0] * tum, z0), (x[0], -W / 2 * f[0], sh[0]), (x[0], W / 2 * f[0], sh[0])]; m.face(q, mat, t)


def boats():
    U = {}
    m = MB(); hull(m, 15, 2.1, -.3, .65, 'carpaint', W1, .16, .9, tum=.95); m.prism([(-5.8, -.88), (4.6, -.88), (4.6, .88), (-5.8, .88)], .6, 1.75, 'carpaint', W1, topmat='metal'); [bx(m, x, x + .75, s * .885 - .01, s * .885 + .01, 1.05, 1.5, 'glass') for x in np.arange(-5, 4, 1.5) for s in (1, -1)]; [m.lathe((x, 0), [(.12, 1.75), (.12, 1.95), (.17, 1.96), (0, 2.02)], 'gold', seg=10) for x in (-3, 0, 3)]; m.lathe((-1.5, .5), [(.07, 1.75), (.07, 2.3), (.1, 2.35), (.1, 2.4)], 'metal_dark', seg=8); [bx(m, x, x + .5, -.3, .3, 1.75, 2.05, 'leaf') for x in (-4.6, 1.2)]; U['narrowboat'] = m
    m = MB(); hull(m, 9.2, 2.9, -.25, .95, 'paint', (.93, .94, .95), .5, .75); m.prism([(-1.2, -.85), (2.0, -.55), (2.0, .55), (-1.2, .85)], .9, 1.45, 'paint', (.95, .95, .95)); [bx(m, -.9, 1.5, s * .77 - .03, s * .77 + .03, 1.1, 1.3, 'glass') for s in (1, -1)]; m.tube([(.6, 0, .9), (.6, 0, 12.5)], .07, 'metal'); m.tube([(.6, 0, 2.2), (-3.6, 0, 2.1)], .06, 'metal'); m.tube([(.5, 0, 2.38), (-3.5, 0, 2.28)], .15, 'paint', (.08, .15, .35)); m.tube([(.6, -1.0, 7), (.6, 1.0, 7)], .03, 'metal'); [m.tube([(.6, 0, 12.4), p], .008, 'metal', seg=3) for p in ((4.5, 0, 1.2), (-4.5, 0, 1.0))]; [m.tube([(.6, 0, 12.4), (.6, s, 7), (.6, s * 1.35, 1.0)], .008, 'metal', seg=3) for s in (1, -1)]; [m.tube([(x, s * y, .95), (x, s * y, 1.55)], .012, 'metal', seg=4) for x, y in ((-4, 1.1), (-2, 1.4), (0, 1.42), (2, 1.2), (3.6, .6)) for s in (1, -1)]; U['yacht'] = m
    m = MB(); hull(m, 8.5, 2.9, -.25, 1.0, 'paint', (.94, .94, .93), .45, .9); m.prism([(-2.5, -1.15), (1.6, -1.0), (1.6, 1.0), (-2.5, 1.15)], .95, 1.6, 'paint', (.95, .95, .95)); m.prism([(-2.0, -1.0), (.7, -.9), (.7, .9), (-2.0, 1.0)], 1.6, 2.4, 'glass', topmat='white_paint'); m.tube([(-1.5, 0, 2.4), (-1.5, 0, 3.6)], .02, 'metal'); U['cruiser'] = m
    # yellow-and-blue harbour ferry
    m = MB(); hull(m, 12.5, 3.4, -.3, .75, 'paint', (.85, .62, .03), .28, .9); m.prism([(-4.8, -1.35), (3.2, -1.35), (3.2, 1.35), (-4.8, 1.35)], .7, 1.2, 'paint', (.04, .14, .42)); m.prism([(-4.75, -1.3), (3.15, -1.3), (3.15, 1.3), (-4.75, 1.3)], 1.2, 2.2, 'roofglass', top=False); m.prism([(-5.1, -1.5), (3.6, -1.5), (3.6, 1.5), (-5.1, 1.5)], 2.2, 2.34, 'paint', (.85, .62, .03), bottom=True); [bx(m, x, x + .07, s * 1.31 - .03, s * 1.31 + .03, 1.2, 2.2, 'paint', (.04, .14, .42)) for x in np.arange(-4.75, 3.2, 1.3) for s in (1, -1)]; [bx(m, -4.3, 2.6, s * .9 - .25, s * .9 + .25, .8, 1.15, 'timber') for s in (1, -1)]; [m.lathe((x, s * 1.75), [(.0, .15), (.16, .2), (.16, .7), (0, .75)], 'rubber', seg=8) for x in (-4, -1, 2) for s in (1, -1)]; U['ferry'] = m
    return U


def furniture():
    U = {}
    m = MB(); [bx(m, -.24 + i * .1, -.16 + i * .1, -.9, .9, .43, .47, 'timber') for i in range(5)]; [bx(m, -.31 - i * .02, -.28 - i * .02, -.9, .9, .55 + i * .12, .64 + i * .12, 'timber') for i in range(3)]; [(bx(m, -.26, .26, y - .03, y + .03, .38, .43, 'metal_dark'), bx(m, -.24, -.19, y - .03, y + .03, 0, .4, 'metal_dark'), bx(m, .19, .24, y - .03, y + .03, 0, .4, 'metal_dark'), m.tube([(-.24, y, .4), (-.33, y, .92)], .025, 'metal_dark'), m.tube([(-.27, y, .66), (.22, y, .66), (.22, y, .42)], .02, 'metal_dark')) for y in (-.75, .75)]; U['bench'] = m
    m = MB(); m.lathe((0, 0), [(.27, 0), (.27, .06), (.25, .08), (.25, .85), (.29, .87), (.29, .92), (.27, .95)], 'metal_dark', seg=16, cap=False); m.lathe((0, 0), [(.27, 1.1), (.28, 1.15), (.16, 1.25), (0, 1.27)], 'metal_dark', seg=16); [m.tube([(.25 * np.cos(a), .25 * np.sin(a), .9), (.25 * np.cos(a), .25 * np.sin(a), 1.12)], .015, 'metal_dark', seg=4) for a in (0, 1.57, 3.14, 4.71)]; U['bin'] = m
    m = MB(); m.lathe((0, 0), [(.11, 0), (.11, .1), (.075, .14), (.07, .75), (.09, .78), (.09, .82), (.07, .84), (.085, .92), (.05, 1.0), (0, 1.02)], 'metal_dark', seg=12); U['bollard'] = m
    m = MB(); m.lathe((0, 0), [(.13, 0), (.13, .9), (.085, 1.1), (.06, 7.6)], 'metal_dark', seg=10); m.tube([(0, 0, 7.4), (.12, 0, 7.75), (.5, 0, 7.98), (1.25, 0, 8.05)], .04, 'metal_dark'); bx(m, 1.05, 1.75, -.15, .15, 8.02, 8.12, 'metal_dark'); m.face([(1.1, .12, 8.015), (1.7, .12, 8.015), (1.7, -.12, 8.015), (1.1, -.12, 8.015)], 'lamp', (1, .82, .55)); U['lamp'] = m
    m = MB(); m.lathe((0, 0), [(.057, 0), (.057, 3.9), (0, 3.92)], 'metal_dark', seg=10)
    for s in (1, -1): m.prism([(s * .1, -.22), (s * .1 + .06, -.22), (s * .1 + .06, .22), (s * .1, .22)], 2.35, 3.55, 'rubber', bottom=True); bx(m, min(s * .06, s * .18), max(s * .06, s * .18), -.14, .14, 2.45, 3.45, 'rubber'); [m.lathe((0, 0), [(0, 0), (0, 0)], 'rubber', seg=3) for _ in ()]; [m.face([(s * .20, .1 * np.cos(a) * s, z + .1 * np.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], 'lamp' if i == (0 if s > 0 else 2) else 'rubber', ((.9, .02, .01), (.9, .4, 0), (0, .8, .25))[i]) for i, z in enumerate((3.28, 2.95, 2.62))]
    bx(m, .06, .16, -.07, .07, .95, 1.2, 'yellow_paint'); U['signal'] = m
    m = MB(); [bx(m, x - .03, x + .03, y - .03, y + .03, 0, 2.45, 'metal_dark') for x in (-.75,) for y in (-1.9, -.65, .65, 1.9)]; bx(m, -.85, .65, -2.0, 2.0, 2.45, 2.55, 'metal_dark'); [m.face([(-.75, y + .02, .25), (-.75, y + 1.23, .25), (-.75, y + 1.23, 2.3), (-.75, y + .02, 2.3)], 'roofglass') for y in (-1.9, -.62, .67)]; bx(m, -.6, -.3, -1.5, .6, .48, .53, 'metal'); bx(m, -.75, .3, 1.92, 2.0, .3, 2.3, 'metal_dark'); m.face([(-.68, 2.005, .4), (.24, 2.005, .4), (.24, 2.005, 2.2), (-.68, 2.005, 2.2)][::-1], 'lamp', (.35, .42, .5)); m.tube([(.75, -2.4, 0), (.75, -2.4, 2.9)], .04, 'metal_dark'); bx(m, .73, .77, -2.65, -2.15, 2.4, 2.9, 'red_glow'); bx(m, .0, .5, -.6, .6, 2.2, 2.4, 'rubber'); bx(m, .5, .505, -.5, .5, 2.24, 2.36, 'lamp', (1, .55, .05)); U['shelter'] = m
    m = MB(); a = np.linspace(0, np.pi, 9)
    for k in range(4): y = -1.5 + k; m.tube([(-.38, y, 0)] + [(-.38 * np.cos(i), y, .62 + .18 * np.sin(i)) for i in a] + [(.38, y, 0)], .024, 'metal', seg=6)
    for y, t in ((-1.42, (.5, .05, .05)), (.58, (.05, .2, .4)), (1.42, (.05, .05, .05))):
        c = np.linspace(0, 2 * np.pi, 19); [m.tube([(x + .33 * np.cos(i), y, .34 + .33 * np.sin(i)) for i in c], .018, 'rubber', seg=4, cap=False) for x in (-.52, .52)]; [m.tube(p, .016, 'paint', t, 5) for p in ([(-.52, y, .34), (-.12, y, .32), (.3, y, .85), (-.2, y, .85), (-.52, y, .34)], [(-.12, y, .32), (-.23, y, .98)], [(.52, y, .34), (.3, y, .95)])]; m.tube([(.3, y - .25, 1.0), (.27, y, .97), (.3, y + .25, 1.0)], .013, 'metal_dark', seg=4); bx(m, -.36, -.12, y - .06, y + .06, .97, 1.02, 'rubber')
    U['bikes'] = m
    m = MB(); m.lathe((0, 0), [(.24, 0), (.24, .18), (.215, .2), (.215, 1.3), (.25, 1.32), (.25, 1.4), (.17, 1.5), (0, 1.54)], 'paint', (.55, .01, .015), seg=20); bx(m, .19, .235, -.13, .13, 1.12, 1.17, 'rubber'); bx(m, .2, .222, -.09, .09, .85, 1.05, 'white_paint'); U['postbox'] = m
    m = MB(); bx(m, -.06, .06, -.42, .42, .1, 2.1, 'paint', (.03, .06, .11)); [m.face(q, 'lamp', (.5, .55, .6)) for q in ([(.062, -.36, .6), (.062, .36, .6), (.062, .36, 1.95), (.062, -.36, 1.95)], [(-.062, .36, .6), (-.062, -.36, .6), (-.062, -.36, 1.95), (-.062, .36, 1.95)])]; bx(m, -.1, .1, -.46, .46, 0, .1, 'metal_dark'); U['infoboard'] = m
    return U


def tree(seed, H, spread, kind):
    rng = np.random.default_rng(seed); m = MB(); tips = []
    def grow(p, d, r, L, lev):
        n = 4; pts = [p]; rr = [r]; q = p.copy(); v = d.copy()
        for i in range(n): v = v + rng.normal(0, .10 + .05 * lev, 3) + np.array((0, 0, .05 if lev else 0)); v /= np.linalg.norm(v); q = q + v * L / n; pts.append(q.copy()); rr.append(r * (1 - .42 * (i + 1) / n))
        m.tube(pts, np.array(rr), 'bark', W1, max(4, 9 - lev * 2), cap=False)
        if lev >= 3: tips.extend([(pts[k], v) for k in (2, 3, 4)]); return
        for i in range([5, 4, 4][lev]):
            t = rng.uniform(.45, 1.) if lev else rng.uniform(.6, 1.); a = pts[int(t * n)] if t < 1 else pts[-1]; an = rng.uniform(0, 6.28) + i * 2.4; o = np.array((np.cos(an), np.sin(an), 0)); w = v * (.75 if lev else .55) + o * (spread if lev < 2 else .9) + np.array((0, 0, .15)); grow(a.copy(), w / np.linalg.norm(w), r * .52, L * rng.uniform(.58, .78), lev + 1)
    if kind != 'conifer': grow(np.zeros(3), np.array((0, 0, 1.)), H * .0155, H * .36, 0)
    else:
        m.tube([(0, 0, 0), (0, 0, H * .95)], [H * .02, .03], 'bark')
        for z in np.linspace(H * .1, H * .97, 70): an = rng.uniform(0, 6.28); R = (H - z) * .3 + .1; tips.extend([(np.array((np.cos(an) * R * f, np.sin(an) * R * f, z - f * .3)), np.array((np.cos(an), np.sin(an), 0))) for f in (.35, .7, 1.)])
    T = np.array([t[0] for t in tips]); c = T.mean(0); nl = int({'plane': 34000, 'lime': 27000, 'small': 13000, 'conifer': 14000}[kind]); s0 = {'plane': .135, 'lime': .115, 'small': .085, 'conifer': .10}[kind]; idx = rng.integers(0, len(T), nl); P = T[idx] + rng.normal(0, .30 if kind == 'small' else (.62 if kind != 'conifer' else .3), (nl, 3)) * (1, 1, .85)
    P[:, 2] = np.maximum(P[:, 2], H * .16); D = P - c; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; N = D * .6 + rng.normal(0, .55, (nl, 3)) + (0, 0, .45); N /= np.linalg.norm(N, axis=1)[:, None]; A = np.cross(N, rng.normal(0, 1, (nl, 3))); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(N, A); s = s0 * rng.uniform(.7, 1.35, nl)[:, None]; br = np.clip(.75 + .35 * (D[:, 2] * .5 + .5) + rng.normal(0, .12, nl), .5, 1.4)
    F = [(-1, 0, 0), (-.45, .52, -.10), (.25, .62, -.16), (1.1, 0, .06), (.25, -.62, -.16), (-.45, -.52, -.10)]; V = [P + A * s * u + B * s * v * .8 + N * s * w for u, v, w in F]
    for i in range(nl): b = br[i]; m.face([tuple(v[i]) for v in V], 'leaf', (b * (1 + .12 * (i % 3 == 0)), b, b * .8), [(0, 0)] * 6)
    return m


def props():
    U = {k: v for k, v in furniture().items()}; U.update(boats()); U.update(car0=car(4.05, 1.76, 1.46, 'hatch'), car1=car(4.45, 1.85, 1.66, 'suv'), car2=car(4.7, 1.83, 1.43, 'saloon'), van=car(5.4, 2.0, 2.35, 'van'), taxi=car(4.7, 1.83, 1.45, 'saloon'), bus=bus())
    t = U['taxi']; bx(t, -.35, -.1, -.4, .4, 1.45, 1.62, 'lamp', (.9, .6, .1))
    U.update(tree0=tree(3, 17, .72, 'plane'), tree1=tree(11, 13, .5, 'lime'), tree2=tree(23, 7.5, .65, 'small'), tree3=tree(5, 11, .5, 'conifer'))
    m = MB(); rng = np.random.default_rng(4)
    for i in range(900): a, z = rng.uniform(0, 6.28), rng.uniform(.05, 1.) ; r = .6 * np.sqrt(max(.05, 1 - (z - .35) ** 2 * 1.6)) * rng.uniform(.75, 1.05); p = np.array((r * np.cos(a), r * np.sin(a), z)); n = rng.normal(0, .5, 3) + p * (1, 1, .6); n /= np.linalg.norm(n); q = np.cross(n, rng.normal(0, 1, 3)); q /= np.linalg.norm(q); w = np.cross(n, q); s = rng.uniform(.05, .09); b = rng.uniform(.6, 1.1); m.face([tuple(p - q * s), tuple(p + w * s * .6), tuple(p + q * s), tuple(p - w * s * .6)], 'leaf', (b, b, b * .8))
    U['shrub'] = m
    return {k: v.data() for k, v in U.items()}


if __name__ == '__main__':
    import sys, pickle, time; t = time.time(); r = dict(win=windows(), props=props()); pickle.dump(r, open(sys.argv[1] + '/units.pkl', 'wb'), 4)
    print({k: len(v['sizes']) for g in r.values() for k, v in g.items()}, round(time.time() - t, 1), 's')
