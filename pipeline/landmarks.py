"""Hand-modelled Bristol landmarks, placed on their surveyed footprints. Usage: landmarks.py DATA_DIR"""
import sys, pickle, numpy as np, shapely
from shapely.geometry import Polygon, Point
from geom import *
from buildings import WIN, WT
W1 = (1, 1, 1); LEAD = (.62, .64, .68)


class LM:
    """local frame: x along `ang`, y to its left, z absolute; collects mesh + window units"""
    def __init__(s, name, c, ang, z): a = np.radians(ang); s.name = name; s.c = np.array(c, float); s.ax = np.array((np.cos(a), np.sin(a))); s.ay = np.array((-s.ax[1], s.ax[0])); s.z = z; s.m = MB(); s.W = []
    def p(s, x, y, z=None): q = s.ax * x + s.ay * y; return (q[0], q[1]) if z is None else (q[0], q[1], z)
    def q(s, pts, mat, t=W1, uv=None, smooth=False): s.m.face([s.p(*k) for k in pts], mat, t, uv, smooth)
    def box(s, x0, x1, y0, y1, z0, z1, mat, t=W1, bottom=False): s.m.prism([s.p(x0, y0), s.p(x1, y0), s.p(x1, y1), s.p(x0, y1)], z0, z1, mat, t, bottom)
    def tube(s, pts, r, mat, t=W1, seg=6, cap=True): s.m.tube([s.p(*k) for k in pts], r, mat, t, seg, cap)
    def lathe(s, x, y, prof, mat, t=W1, seg=16, smooth=True, phase=0.): s.m.lathe(s.p(x, y), prof, mat, t, seg, smooth, phase + np.arctan2(s.ax[1], s.ax[0]))
    def pin(s, x, y, z, h, w, mat='ashlar', t=W1):
        """crocketed pinnacle"""
        s.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z, z + h * .42, mat, t); s.box(x - w * .62, x + w * .62, y - w * .62, y + w * .62, z + h * .38, z + h * .44, mat, t, True); s.lathe(x, y, [(w * .68, z + h * .44), (w * .08, z + h * .96), (w * .2, z + h * .965), (0, z + h)], mat, t, 4, False, np.pi / 4)
        for k in (.55, .66, .77): r = w * .68 * (1 - (k - .44) / .52) + .04; [s.box(x + a * r - .06, x + a * r + .06, y + b * r - .06, y + b * r + .06, z + h * k, z + h * k + .16, mat, t) for a, b in ((.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
    def wall(s, a, b, z0, z1, mat='ashlar', t=W1, bay=5., kind='lancet', w=2.4, h=6., sill=2.5, rows=1, rowh=8., but=0., butd=1.2, pinh=0., rd=.35, strings=(), crenel=False, n=None):
        """a->b seen from outside runs left to right"""
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; o = np.array((d[1], -d[0])); f = lambda u, z, e=0.: (*(a + d * u + o * e), z)
        n = n if n is not None else max(0, int(round(L / bay))); bw = L / max(n, 1); ang = np.arctan2(*(s.ax * d[0] + s.ay * d[1])[::-1])
        qd = lambda u0, u1, v0, v1: (u1 - u0 > .01 and v1 - v0 > .01) and s.q([f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)], mat, t, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        zc = z0; rows_ = [(s.z + sill + r * rowh) for r in range(rows)] if n and h else []
        for zb in rows_:
            qd(0, L, zc, zb); u = 0
            for k in range(n):
                c = bw * (k + .5); u0, u1 = c - w / 2, c + w / 2; qd(u, u0, zb, zb + h); u = u1
                for q in ([f(u0, zb), f(u0, zb, -rd), f(u0, zb + h, -rd), f(u0, zb + h)], [f(u1, zb, -rd), f(u1, zb), f(u1, zb + h), f(u1, zb + h, -rd)], [f(u0, zb + h, -rd), f(u1, zb + h, -rd), f(u1, zb + h), f(u0, zb + h)], [f(u0, zb), f(u1, zb), f(u1, zb, -rd), f(u0, zb, -rd)]): s.q(q, mat, t)
                g = s.p(*f(c, zb, -rd)); s.W.append((*g, ang, w / WIN[kind][0], h / WIN[kind][1], WT[kind], *t))
                s.slab(a, d, o, u0 - .12, u1 + .12, zb - .18, zb, .16, mat, t)
            qd(u, L, zb, zb + h); zc = zb + h
        qd(0, L, zc, z1)
        for zs in strings: s.slab(a, d, o, 0, L, zs, zs + .22, .14, mat, t)
        if but:
            for k in range(n + 1):
                u = np.clip(bw * k, but / 2, L - but / 2)
                for z_a, z_b, e in ((z0, z0 + (z1 - z0) * .45, butd), (z0 + (z1 - z0) * .45, z0 + (z1 - z0) * .85, butd * .65)): s.slab(a, d, o, u - but / 2, u + but / 2, z_a, z_b, e, mat, t, .5)
                if pinh: x, y = a + d * u + o * .15; s.pin(x, y, z1 - .6, pinh, but * .8, mat, t)
        if crenel:
            s.slab(a, d, o, 0, L, z1 - .1, z1 + .15, .18, mat, t); m_ = max(1, int(L / 1.5))
            for k in range(m_): u = L * (k + .25) / m_; s.slab(a, d, o, u, u + L / m_ * .5, z1, z1 + .95, 0., mat, t, 0, .3)
    def slab(s, a, d, o, u0, u1, z0, z1, e, mat, t, slope=0., back=0.):
        P = lambda u, k: a + d * u + o * k; q = [P(u0, -back), P(u0, e), P(u1, e), P(u1, -back)]; s.m.prism([s.p(*k) for k in q], z0, z1, mat, t, True, top=not slope)
        if slope: s.q([(*q[1], z1), (*q[2], z1), (*q[3], z1 + slope * e), (*q[0], z1 + slope * e)], mat, t); s.q([(*q[0], z1), (*q[1], z1), (*q[0], z1 + slope * e)], mat, t); s.q([(*q[2], z1), (*q[3], z1), (*q[3], z1 + slope * e)], mat, t)
    def rect(s, x0, x1, y0, y1): return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    def gable(s, x0, x1, y0, y1, z, h, mat='slate', t=W1, along='x', ends=True, wall='ashlar', wt=W1):
        f = (lambda u, v, zz: (u, v, zz)) if along == 'x' else (lambda u, v, zz: (-v, u, zz)); 
        if along != 'x': x0, x1, y0, y1 = y0, y1, -x1, -x0
        m = (y0 + y1) / 2; r = np.hypot((y1 - y0) / 2, h); L = x1 - x0; uv = [(0, 0), (L, 0), (L, r), (0, r)]
        s.q([f(x0, y0, z), f(x1, y0, z), f(x1, m, z + h), f(x0, m, z + h)], mat, t, uv); s.q([f(x1, y1, z), f(x0, y1, z), f(x0, m, z + h), f(x1, m, z + h)], mat, t, uv)
        if ends: s.q([f(x1, y0, z), f(x1, y1, z), f(x1, m, z + h + .4)], wall, wt); s.q([f(x0, y1, z), f(x0, y0, z), f(x0, m, z + h + .4)], wall, wt)
    def flat(s, x0, x1, y0, y1, z, mat='seam', t=LEAD): s.q([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, t)
    def tower(s, x, y, w, z1, belfry=8., stages=3, mat='ashlar', t=W1, pinh=5., but=1.2, kind='lancet', bw=1.8, n=2, mid=0.):
        z0 = s.z - 1; h = w / 2; H = z1 - s.z; st = [s.z + H * k / stages for k in range(1, stages)]
        for a, b in s.rect(x - h, x + h, y - h, y + h):
            s.wall(a, b, z0, z1, mat, t, kind=kind, w=bw, h=belfry, sill=H - belfry - 1.6, n=n, strings=st + [z1 - .9], crenel=True)
        for i in (-1, 1):
            for j in (-1, 1):
                cx, cy = x + i * h, y + j * h
                for za, zb, e in ((z0, s.z + H * .5, but), (s.z + H * .5, s.z + H * .8, but * .7), (s.z + H * .8, z1, but * .45)): s.box(cx - e / 2 - .2 if i < 0 else cx - e * .4, cx + e * .4 if i < 0 else cx + e / 2 + .2, cy - e / 2 - .2 if j < 0 else cy - e * .4, cy + e * .4 if j < 0 else cy + e / 2 + .2, za, zb, mat, t)
                if pinh: s.pin(cx, cy, z1 - .2, pinh, but * .85, mat, t)
        s.flat(x - h, x + h, y - h, y + h, z1 - .3)
    def spire(s, x, y, r, z0, z1, mat='ashlar', t=W1, seg=8):
        ph = np.pi / 8 if seg == 8 else np.pi / 4; s.lathe(x, y, [(r, z0), (r * .5, z0 + (z1 - z0) * .5), (.1, z1 - .6)], mat, t, seg, False, ph)
        for k in range(seg): a = ph + k * 2 * np.pi / seg; s.tube([(x + r * np.cos(a), y + r * np.sin(a), z0), (x + .1 * np.cos(a), y + .1 * np.sin(a), z1 - .6)], .09, mat, t, 5)
        for f in (.12, .42):
            for k in range(0, seg, 2): a = k * 2 * np.pi / seg; rr = r * (1 - f) * .95; s.box(x + rr * np.cos(a) - .35, x + rr * np.cos(a) + .35, y + rr * np.sin(a) - .35, y + rr * np.sin(a) + .35, z0 + (z1 - z0) * f, z0 + (z1 - z0) * f + 1.7, mat, t); s.lathe(x + rr * np.cos(a), y + rr * np.sin(a), [(.5, z0 + (z1 - z0) * f + 1.7), (0, z0 + (z1 - z0) * f + 2.8)], mat, t, 4, False, np.pi / 4)
        s.lathe(x, y, [(0, z1 - .7), (.28, z1 - .4), (0, z1 - .1)], 'gold', seg=8); s.tube([(x, y, z1 - .2), (x, y, z1 + 1.8)], .04, 'gold'); s.box(x - .5, x + .5, y - .03, y + .03, z1 + 1.1, z1 + 1.2, 'gold')
    def figure(s, x, y, z, h, mat='bronze', t=W1, robe=True):
        k = h / 1.8; s.lathe(x, y, [(.30 * k, z), (.27 * k, z + .5 * k), (.20 * k, z + 1.0 * k), (.24 * k, z + 1.3 * k), (.22 * k, z + 1.45 * k), (.07 * k, z + 1.52 * k), (.07 * k, z + 1.56 * k), (.105 * k, z + 1.64 * k), (.10 * k, z + 1.74 * k), (0, z + 1.8 * k)], mat, t, 12)
        s.tube([(x, y + .24 * k, z + 1.4 * k), (x + .1 * k, y + .34 * k, z + 1.1 * k), (x + .3 * k, y + .25 * k, z + 1.0 * k)], .065 * k, mat, t); s.tube([(x, y - .24 * k, z + 1.4 * k), (x + .12 * k, y - .36 * k, z + 1.15 * k), (x + .32 * k, y - .34 * k, z + 1.35 * k)], .065 * k, mat, t)
    def plinth(s, x, y, z, w, l, h, mat='ashlar', t=W1): s.box(x - l * .75, x + l * .75, y - w * .75, y + w * .75, z - .4, z + .25, mat, t); s.box(x - l * .62, x + l * .62, y - w * .62, y + w * .62, z + .25, z + .5, mat, t); s.box(x - l / 2, x + l / 2, y - w / 2, y + w / 2, z + .5, z + h - .2, mat, t); s.box(x - l * .56, x + l * .56, y - w * .56, y + w * .56, z + h - .2, z + h, mat, t, True)
    def column(s, x, y, z0, z1, r, mat='ashlar', t=W1): s.box(x - r * 1.4, x + r * 1.4, y - r * 1.4, y + r * 1.4, z0, z0 + .2, mat, t); s.lathe(x, y, [(r * 1.25, z0 + .2), (r, z0 + .45), (r * 1.02, z0 + (z1 - z0) * .35), (r * .86, z1 - .9), (r * 1.0, z1 - .85), (r * 1.35, z1 - .2)], mat, t, 16); s.box(x - r * 1.45, x + r * 1.45, y - r * 1.45, y + r * 1.45, z1 - .2, z1, mat, t, True)
    def out(s): return dict(name=s.name, mesh=s.m.data(), win=np.asarray(s.W, np.float32).reshape(-1, 10), origin=tuple(s.c), style='landmark', zone='landmark', signs=[])


def wills(zf):
    s = LM('Wills Memorial Tower', (-513.5, 286.5), -18.9, 46.0); z = 46.; t = (1.0, .97, .92); h = 7.6; top = 48.
    for i, (a, b) in enumerate(s.rect(-h, h, -h, h)):
        s.wall(a, b, z - 2, z + top, t=t, n=2, w=2.7, h=15.5, sill=27.5, strings=(z + 9.5, z + 12.5, z + 24.5, z + 45.6), crenel=True)
        a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); o = np.array((d[1], -d[0]))
        for u in (4.9, 7.6, 10.3): s.slab(a, d, o, u - .25, u + .25, z + 13, z + 45, .35, 'ashlar', t)
        for u in np.arange(2.3, 13.5, 1.05): s.slab(a, d, o, u, u + .16, z + 13.2, z + 24.2, .16, 'ashlar', t)       # blind tracery panels
        s.slab(a, d, o, 2.2, 13., z + 18.4, z + 18.8, .2, 'ashlar', t)
        g = s.p(*(a + d * 7.6 + o * .02), z + 14); 
    # great entrance arch facing Queens Road / Park Street
    a, b = np.array((-h, -h)), np.array((h, -h)); th = np.linspace(0, np.pi, 17)
    for k in range(5): r = 2.7 - k * .22; s.tube([(-r, -h - .75 + k * .13, z)] + [(-r * np.cos(i), -h - .75 + k * .13, z + 5 + r * 1.25 * np.sin(i)) for i in th] + [(r, -h - .75 + k * .13, z)], .15, 'ashlar', t)
    s.q([(-1.9, -h - .06, z), (1.9, -h - .06, z)] + [(1.9 * np.cos(i), -h - .06, z + 5 + 2.3 * np.sin(i)) for i in th[::1]], 'timber', (.55, .45, .4)); s.box(-3.6, 3.6, -h - 2.2, -h, z - 1, z + .15, 'ashlar', t); s.box(-4.2, 4.2, -h - 2.9, -h, z - 1, z - .02, 'ashlar', t)
    for i in (-1, 1):
        for j in (-1, 1):   # octagonal corner turrets
            x, y = i * h, j * h; s.lathe(x, y, [(2.05, z - 2), (2.05, z + 12), (1.85, z + 12.4), (1.85, z + 25), (1.65, z + 25.5), (1.65, z + top + 1.5), (1.85, z + top + 1.6), (1.85, z + top + 2.0)], 'ashlar', t, 8, False, np.pi / 8); s.lathe(x, y, [(1.5, z + top + 2.), (1.45, z + top + 5.2), (1.75, z + top + 5.4), (.12, z + top + 9.6), (0, z + top + 10.)], 'ashlar', t, 8, False, np.pi / 8)
            for k in range(8): an = np.pi / 8 + k * np.pi / 4; s.pin(x + 1.7 * np.cos(an), y + 1.7 * np.sin(an), z + top + 1.8, 2.6, .34, t=t)
    s.flat(-h, h, -h, h, z + top - .3); R = 5.5; e = np.pi / 8; P = [(R * np.cos(e + k * np.pi / 4), R * np.sin(e + k * np.pi / 4)) for k in range(8)]   # octagonal lantern
    for k in range(8): s.wall(P[k], P[(k + 1) % 8], z + top - .5, z + top + 11.5, t=t, n=1, w=2.0, h=7.8, sill=top + 1.6, strings=(z + top + 10.3,), crenel=True); s.lathe(*P[k], [(.55, z + top), (.5, z + top + 12)], 'ashlar', t, 8, False); s.pin(*P[k], z + top + 11.6, 6.6, .8, t=t)
    s.m.face([s.p(x, y, z + top + 11.2) for x, y in P], 'seam', LEAD); return s.out()


def cathedral(zf):
    s = LM('Bristol Cathedral', (-245.3, -210.0), 4.1, 16.9); z = 16.9; t = (.93, .88, .80); gw = dict(t=t, but=1.1, butd=1.6)
    s.wall((-43.5, -12), (-5.5, -12), z - 2, z + 16.5, n=6, w=3.3, h=9.5, sill=4.2, pinh=4., crenel=True, strings=(z + 3.6,), **gw); s.wall((-5.5, 12), (-43.5, 12), z - 2, z + 16.5, n=6, w=3.3, h=9.5, sill=4.2, pinh=4., crenel=True, strings=(z + 3.6,), **gw)
    s.wall((5.5, -11.6), (38, -11.6), z - 2, z + 16.5, n=5, w=3.4, h=9.8, sill=4.0, pinh=4., crenel=True, strings=(z + 3.4,), **gw); s.wall((38, 11.6), (5.5, 11.6), z - 2, z + 16.5, n=5, w=3.4, h=9.8, sill=4.0, pinh=4., crenel=True, strings=(z + 3.4,), **gw)
    s.wall((38, -11.6), (38, -5.4), z - 2, z + 16.5, n=1, w=2.8, h=8, sill=4, t=t, crenel=True); s.wall((38, 5.4), (38, 11.6), z - 2, z + 16.5, n=1, w=2.8, h=8, sill=4, t=t, crenel=True)
    s.wall((38, -5.4), (49.5, -5.4), z - 2, z + 16, n=2, w=3.2, h=9, sill=4.2, pinh=4, crenel=True, **gw); s.wall((49.5, 5.4), (38, 5.4), z - 2, z + 16, n=2, w=3.2, h=9, sill=4.2, pinh=4, crenel=True, **gw); s.wall((49.5, -5.4), (49.5, 5.4), z - 2, z + 16, n=1, w=7.2, h=11, sill=3.6, pinh=5, crenel=True, **gw)
    s.gable(-43, -5.5, -11.7, 11.7, z + 16, 4.6, 'seam', LEAD, ends=False); s.gable(5.5, 38, -11.3, 11.3, z + 16, 4.6, 'seam', LEAD, ends=False); s.gable(38, 49.2, -5.2, 5.2, z + 15.6, 3.4, 'seam', LEAD)
    for y0, y1, k in ((5.5, 18.8, 1), (-18.8, -5.5, 0)):    # transepts
        e = y1 if k else y0; s.wall((5.5, y0), (5.5, y1), z - 2, z + 17, n=2, w=2.4, h=8, sill=5.5, crenel=True, t=t); s.wall((-5.5, y1), (-5.5, y0), z - 2, z + 17, n=2, w=2.4, h=8, sill=5.5, crenel=True, t=t)
        s.wall(*(((5.5, e), (-5.5, e)) if k else ((-5.5, e), (5.5, e))), z - 2, z + 17, n=1, w=6.2, h=11, sill=4., but=1.3, butd=1.5, pinh=5.5, t=t); s.gable(-5.4, 5.4, y0, y1, z + 17, 5.2, 'seam', LEAD, along='y', wt=t)
    s.tower(0, 0, 10.9, z + 35, 9.5, 4, t=t, pinh=6.5, but=1.5, bw=1.5, n=4)
    for y in (-8.3, 8.6): s.tower(-39.5, y, 8.0, z + 31.5, 10.5, 4, t=t, pinh=8.5, but=1.7, bw=1.9, n=2); s.lathe(-39.5, y, [(1.8, z + 31.3), (.1, z + 36)], 'ashlar', t, 8, False)
    s.wall((-43.7, 4.6), (-43.7, -4.3), z - 2, z + 18.5, n=1, w=5.6, h=8.0, sill=8.8, t=t, crenel=True)     # west front, rose window and portal
    a = np.linspace(0, 2 * np.pi, 25); [s.tube([(-44.05, r * np.cos(i), z + 14.6 + r * np.sin(i)) for i in a], .16, 'ashlar', t) for r in (3.0, 1.1)]; [s.tube([(-44.05, 1.1 * np.cos(i), z + 14.6 + 1.1 * np.sin(i)), (-44.05, 3 * np.cos(i), z + 14.6 + 3 * np.sin(i))], .1, 'ashlar', t) for i in a[:-1:2]]
    th = np.linspace(0, np.pi, 13); [s.tube([(-44.1 - .16 * k, -(1.6 + k * .3), z)] + [(-44.1 - .16 * k, -(1.6 + k * .3) * np.cos(i), z + 3.4 + (1.6 + k * .3) * 1.35 * np.sin(i)) for i in th] + [(-44.1 - .16 * k, (1.6 + k * .3), z)], .17, 'ashlar', t) for k in range(4)]; s.q([(-43.76, 1.6, z), (-43.76, -1.6, z)] + [(-43.76, -1.6 * np.cos(i), z + 3.4 + 2.1 * np.sin(i)) for i in th], 'timber', (.45, .25, .2))
    s.box(6, 21, 12, 18.5, z - 2, z + 9.5, 'ashlar', t); s.gable(6, 21, 12, 18.5, z + 9.5, 2.5, 'seam', LEAD, wt=t); s.box(24, 34, -20, -12, z - 2, z + 8, 'ashlar', t); s.gable(24, 34, -20, -12, z + 8, 3, 'slate', wt=t); s.box(-34, -5.5, -14.4, -12, z - 2, z + 4, 'ashlar', t); return s.out()


def redcliffe(zf):
    s = LM('St Mary Redcliffe', (528.1, -587.9), -9.2, 14.4); z = 14.4; t = (1.03, 1.0, .93); gw = dict(t=t, but=.95, butd=1.5, crenel=True); q = dict(w=2.7, h=6.2, sill=2.6)
    def body(x0, x1, hw, n, zh, **k): s.wall((x0, -hw), (x1, -hw), z - 2, zh, n=n, **k); s.wall((x1, hw), (x0, hw), z - 2, zh, n=n, **k)
    body(-36, 1, 9.6, 7, z + 10.5, pinh=3.6, **gw, **q); body(12, 27, 9.6, 3, z + 10.5, pinh=3.6, **gw, **q)                         # aisles
    for x0, x1, n in ((-36, 1, 7), (12, 27, 3)):                                                                                         # clerestory with flying buttresses
        for a, b in (((x0, -4.7), (x1, -4.7)), ((x1, 4.7), (x0, 4.7))): s.wall(a, b, z + 9, z + 20.5, n=n, w=3.6, h=6.8, sill=12.1, t=t, crenel=True, but=.6, butd=.5, pinh=3.4)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            for g in (-1, 1): P = [(x, g * (9.4 - 4.5 * u), z + 11.6 + 5.6 * np.sin(u * np.pi / 2)) for u in np.linspace(0, 1, 7)]; s.tube(P, .24, 'ashlar', t, 4)
        s.flat(x0, x1, -9.5, -4.7, z + 10.2); s.flat(x0, x1, 4.7, 9.5, z + 10.2); s.gable(x0, x1, -4.6, 4.6, z + 20, 1.8, 'seam', LEAD)
    for g in (-1, 1):                                                                                                                    # transepts
        a, b = sorted((g * 4.7, g * 20)); s.wall((12, a), (12, b), z - 2, z + 20.5, n=3, w=3., h=7, sill=11, pinh=3.4, **gw); s.wall((1, b), (1, a), z - 2, z + 20.5, n=3, w=3., h=7, sill=11, pinh=3.4, **gw); s.wall(*(((12, 20), (1, 20)) if g > 0 else ((1, -20), (12, -20))), z - 2, z + 20.5, n=1, w=6, h=11.5, sill=6.5, pinh=4.5, **gw); s.gable(1.2, 11.8, a, b, z + 20, 1.8, 'seam', LEAD, along='y')
    s.wall((27, -9.6), (27, -4.7), z - 2, z + 10.5, n=1, t=t, **q); s.wall((27, 4.7), (27, 9.6), z - 2, z + 10.5, n=1, t=t, **q); s.wall((27, -4.7), (27, 4.7), z - 2, z + 20.5, n=1, w=5.8, h=7.5, sill=11.4, t=t, crenel=True, but=.8, pinh=4); s.box(1, 12, -4.7, 4.7, z + 15, z + 20.3, 'seam', LEAD)
    body(27, 38, 4.6, 2, z + 9.5, pinh=3, **gw, w=2.8, h=5.2, sill=2.6); s.wall((38, -4.6), (38, 4.6), z - 2, z + 9.5, n=1, w=5, h=6, sill=2.4, pinh=3, **gw); s.flat(27, 38, -4.6, 4.6, z + 9.2)
    s.wall((-36, 4.7), (-36, -4.7), z - 2, z + 20.5, n=1, w=5.8, h=9.5, sill=8.5, t=t, crenel=True, but=1, pinh=5); s.wall((-36, -4.7), (-36, -9.6), z - 2, z + 10.5, n=1, t=t, **q); s.wall((-36, 9.6), (-36, 4.7), z - 2, z + 10.5, n=1, t=t, **q); s.q([(-36.05, 1.5, z), (-36.05, -1.5, z), (-36.05, -1.5, z + 3.2), (-36.05, 0, z + 5), (-36.05, 1.5, z + 3.2)], 'timber', (.5, .3, .25))
    tx, ty = -29.2, 14.6; s.tower(tx, ty, 10.6, z + 36.5, 13, 4, t=t, pinh=9.5, but=2.0, bw=1.9, n=3); s.spire(tx, ty, 4.7, z + 36.4, z + 83.5, t=t)
    P = [(tx + 9.2 + 4.6 * np.cos(k * np.pi / 3), ty + 4.2 + 4.6 * np.sin(k * np.pi / 3)) for k in range(6)]; [s.wall(P[k], P[(k + 1) % 6], z - 2, z + 9.5, n=1, w=2.2, h=5, sill=3, t=t, but=.7, butd=.9, pinh=3.5, crenel=True) for k in range(6)]; s.m.face([s.p(x, y, z + 9.2) for x, y in P], 'seam', LEAD); return s.out()   # hexagonal north porch


def cabot(zf):
    s = LM('Cabot Tower', (-667.7, 57.9), 37.3, 77.6); z = 77.6; t = (1.25, .82, .68); b = (1, .98, .94); h = 2.55
    s.box(-4.6, 4.6, -4.6, 4.6, z - 2, z + .5, 'ashlar', b); s.box(-4, 4, -4, 4, z + .5, z + 1., 'ashlar', b)
    for a, c in s.rect(-h, h, -h, h): s.wall(a, c, z, z + 22, 'rubble', t, n=1, w=.8, h=2.2, sill=5, rows=3, rowh=5.4, strings=(z + 4, z + 9.4, z + 14.8))
    for i in (-1, 1):
        for j in (-1, 1): x, y = i * h, j * h; s.box(x - .65, x + .65, y - .65, y + .65, z, z + 12, 'rubble', t); s.box(x - .5, x + .5, y - .5, y + .5, z + 12, z + 24, 'ashlar', b); s.pin(x, y, z + 24, 4.2, .85, t=b)
    for zb, w in ((z + 17.6, 3.75), (z + 22, 3.5)):
        s.box(-w, w, -w, w, zb, zb + .35, 'ashlar', b, True); s.box(-w + .35, w - .35, -w + .35, w - .35, zb - .4, zb, 'ashlar', b, True)
        for a, c in s.rect(-w + .12, w - .12, -w + .12, w - .12): a, c = np.array(a), np.array(c); d = (c - a) / np.hypot(*(c - a)); o = np.array((d[1], -d[0])); s.slab(a, d, o, 0, 2 * w - .24, zb + 1.15, zb + 1.32, .12, 'ashlar', b, 0, .12); [s.slab(a, d, o, u, u + .14, zb + .35, zb + 1.15, .06, 'ashlar', b, 0, .06) for u in np.arange(.1, 2 * w - .3, .42)]
    for k in range(8): a, c = np.pi / 8 + k * np.pi / 4, np.pi / 8 + (k + 1) * np.pi / 4; r = 1.95; s.wall((r * np.cos(a), r * np.sin(a)), (r * np.cos(c), r * np.sin(c)), z + 22, z + 27, t=b, n=1, w=.8, h=2.8, sill=23.2); s.pin(r * np.cos(a), r * np.sin(a), z + 26.6, 2.6, .36, t=b)
    s.lathe(0, 0, [(2.15, z + 27), (.12, z + 34.2)], 'ashlar', b, 8, False, np.pi / 8); s.lathe(0, 0, [(0, z + 34), (.42, z + 34.4), (0, z + 34.85)], 'gold', seg=12); s.figure(0, 0, z + 34.8, 1.6, 'gold'); [s.q([(0, 0, z + 35.7), (g * .3, g * 1.2, z + 36.7), (g * .2, g * .9, z + 35.8)], 'gold') for g in (1, -1)]; return s.out()


def ship(name, c, ang, L, B, zw, free, masts, black=True, funnel=False, sprit=8., stripe=True):
    s = LM(name, c, ang, zw); n = 48; x = np.linspace(-L / 2, L / 2, n + 1); u = x / L; f = np.where(u > .05, np.sqrt(np.clip(1 - ((u - .05) / .45) ** 2.2, 0, 1)), 1.) * np.where(u < -.28, 1 - .42 * ((-.28 - u) / .22) ** 2, 1.); sheer = zw + free + free * .28 * np.clip(u * 2, 0, 1) ** 2 + free * .16 * np.clip(-u * 2, 0, 1) ** 2
    lv = [(-.9, .60), (.0, .86), (.35, .96), (.58, 1.), (.76, 1.), (.90, .99), (1., .98)]; hullc = (.035, .035, .04) if black else (.30, .18, .10); P = []
    for a, w in lv: zz = zw + (sheer - zw) * a if a >= 0 else np.full(n + 1, zw + a * 1.5); P.append((zz, B / 2 * np.maximum(f, .015) * (w + (1 - w) * (np.abs(u) < .2) * .3)))
    for k in range(len(lv) - 1):
        for i in range(n):
            col, mt = hullc, 'paint'
            if stripe and lv[k][0] == .58: col = (.88, .87, .82)
            if stripe and lv[k][0] == .58 and i % 3 == 1 and 3 < i < n - 5: col = (.02, .02, .02)
            if stripe and lv[k][0] == -.9: col = (.30, .05, .03)
            for g in (1, -1): q = [(x[i], -g * P[k][1][i] * 1, P[k][0][i]), (x[i + 1], -g * P[k][1][i + 1], P[k][0][i + 1]), (x[i + 1], -g * P[k + 1][1][i + 1], P[k + 1][0][i + 1]), (x[i], -g * P[k + 1][1][i], P[k + 1][0][i])]; s.q(q if g > 0 else q[::-1], mt, col, smooth=True)
    w = P[-1][1]; [s.q([(x[i], -w[i], sheer[i] - 1.), (x[i + 1], -w[i + 1], sheer[i + 1] - 1.), (x[i + 1], w[i + 1], sheer[i + 1] - 1.), (x[i], w[i], sheer[i] - 1.)], 'timber', (1.3, 1.2, 1.05)) for i in range(n)]; [s.tube([(x[i], g * w[i], sheer[i]) for i in range(n + 1)], .11, 'timber', (.7, .5, .35)) for g in (1, -1)]
    st = [(x[0], P[k][1][0] * g, P[k][0][0]) for g, ks in ((-1, range(len(lv))), (1, range(len(lv) - 1, -1, -1))) for k in ks]; s.q(st[::-1], 'paint', hullc)
    if stripe: [s.box(x[0] - .12, x[0] + .05, yy - .5, yy + .5, zw + free * .62, zw + free * .9, 'gold') for yy in (-2.6, -.9, .9, 2.6)]
    dk = lambda xx: float(np.interp(xx, x, sheer)) - 1.; s.tube([(L / 2 - 4, 0, dk(L / 2) + .9), (L / 2 + sprit, 0, dk(L / 2) + .9 + sprit * .3)], [.3, .12], 'timber', (.8, .6, .4), 8); tops = []
    for u_, h, yards in masts:
        xm = u_ * L; z0 = dk(xm); r = h * .011 + .08; s.tube([(xm, 0, z0), (xm - h * .02, 0, z0 + h * .55), (xm - h * .035, 0, z0 + h)], [r, r * .75, r * .3], 'timber', (1.1, .8, .5), 8); s.box(xm - .9, xm + .5, -.9, .9, z0 + h * .5, z0 + h * .5 + .12, 'timber'); tops.append((xm - h * .035, h, z0))
        for k in range(yards): zz = z0 + h * (.45 + .17 * k); yl = B * (.62 - .11 * k) if yards else 0; s.tube([(xm - .3, -yl, zz), (xm - .3, 0, zz + .15), (xm - .3, yl, zz)], [.07, .16, .07], 'timber', (.6, .4, .25)); s.tube([(xm - .3, -yl * .93, zz + .22), (xm - .3, yl * .93, zz + .22)], .2, 'paint', (.8, .76, .66))
        if not yards: s.tube([(xm, 0, z0 + 2.6), (xm - L * .1, 0, z0 + 3.1)], .13, 'timber', (1, .7, .45)); s.tube([(xm - .3, 0, z0 + 2.95), (xm - L * .095, 0, z0 + 3.42)], .24, 'paint', (.8, .76, .66)); s.tube([(xm, 0, z0 + h * .48), (xm - L * .08, 0, z0 + h * .62)], .09, 'timber')
        bw = float(np.interp(xm, x, w))
        for g in (1, -1):
            sh = [(xm - 1.6 + .55 * k, g * bw, z0 + 1.) for k in range(6)]; [s.tube([p, (xm - h * .012, g * .3, z0 + h * .5)], .022, 'rubber', seg=3) for p in sh]
            for k in range(1, 11): v = k / 12; s.tube([tuple(np.array(p) * (1 - v) + np.array((xm - h * .012, g * .3, z0 + h * .5)) * v) for p in (sh[0], sh[-1])], .014, 'rubber', seg=3)
    pts = [(L / 2 + sprit, 0, dk(L / 2) + .9 + sprit * .3)] + [(a, 0, c_ + b * .97) for a, b, c_ in tops[::-1]] + [(-L / 2, 0, dk(-L / 2) + 1)] if masts[0][0] < 0 else [(-L / 2, 0, dk(-L / 2) + 1)]; [s.tube([a, b], .02, 'rubber', seg=3) for a, b in zip(pts[:-1], pts[1:])]
    if funnel: xf = .02 * L; s.lathe(xf, 0, [(1.25, dk(xf)), (1.2, dk(xf) + 9.6), (1.35, dk(xf) + 9.7), (1.35, dk(xf) + 10.1), (1.1, dk(xf) + 10.1)], 'paint', (.03, .03, .03), 20); s.lathe(xf, 0, [(1.23, dk(xf) + 6.6), (1.23, dk(xf) + 8.6)], 'paint', (.85, .84, .8), 20)
    for a, b_, hh in ((-.36, -.24, 1.1), (-.12, -.04, .9), (.10, .20, .9), (.28, .33, .7)) if stripe else ((-.42, -.2, 1.4),): s.box(a * L, b_ * L, -B * .16, B * .16, dk(a * L) - .1, dk(a * L) + hh, 'timber', (1.4, 1.3, 1.2)); s.box(a * L + .3, b_ * L - .3, -B * .12, B * .12, dk(a * L) + hh, dk(a * L) + hh + .3, 'roofglass')
    return s


def ssgb(zf):
    s = ship('SS Great Britain', (-782., -482.), -25.5, 94, 14.6, 7.4, 7.2, [(-.40, 21, 0), (-.27, 24, 0), (-.13, 27, 0), (.10, 33, 3), (.24, 27, 0), (.37, 23, 0)], funnel=True, sprit=10); s.q([(-52, -10, 7.5), (54, -10, 7.5), (54, 10, 7.5), (-52, 10, 7.5)], 'water', (1.1, 1.2, 1.2)); return s.out()


def matthew(zf): s = ship('The Matthew', (-163.5, -659.5), 28.5, 19, 5.6, 6.25, 2.5, [(-.30, 10, 1), (.0, 19, 2), (.30, 12, 1)], black=False, stripe=False, sprit=4.5); s.box(-9.2, -4, -2.1, 2.1, 7.6, 10., 'timber', (.8, .55, .35)); s.box(5.2, 8.2, -1.4, 1.4, 8.2, 9.9, 'timber', (.8, .55, .35)); return s.out()


def crane(i, c, ang, slew, luff, z):
    s = LM(f'M Shed electric crane {i}', c, ang, z); g = (.62, .66, .66); k = (.12, .13, .14)
    for x in (-2.6, 2.6):
        for y in (-3.3, 3.3): s.tube([(x, y, z + .7), (x * .62, y * .62, z + 6.6)], .2, 'paint', g, 6); s.box(x - .7, x + .7, y - .22, y + .22, z + .06, z + .7, 'paint', k)
        for a, b in ((.25, .8), (.8, .25)): s.tube([(x * (1 - .38 * a), -3.3 * (1 - .38 * a), z + .7 + 5.9 * a), (x * (1 - .38 * b), 3.3 * (1 - .38 * b), z + .7 + 5.9 * b)], .07, 'paint', g, 5)
    for y in (-3.3, 3.3): s.tube([(-2.4, y * .92, z + 1.9), (2.4, y * .92, z + 1.9)], .1, 'paint', g, 5); s.tube([(-2.3, y * .9, z + 2), (1.7, y * .66, z + 6.2)], .07, 'paint', g, 5); s.tube([(2.3, y * .9, z + 2), (-1.7, y * .66, z + 6.2)], .07, 'paint', g, 5)
    s.box(-2.3, 2.3, -2.7, 2.7, z + 6.5, z + 6.8, 'paint', k, True); s.lathe(0, 0, [(1.5, z + 6.8), (1.5, z + 7.4)], 'paint', k, 20); a = np.radians(slew); u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); f = lambda p, q, zz: (*(u * p + v * q), zz)
    P = lambda x0, x1, y0, y1, z0, z1, mt, t: s.m.prism([s.p(*(u * p + v * q)) for p, q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], z0, z1, mt, t, True)
    P(-4.2, 1.9, -1.6, 1.6, z + 7.4, z + 10.6, 'paint', g); P(-4.4, 2.1, -1.75, 1.75, z + 10.6, z + 10.75, 'paint', k); P(1.9, 3.0, -.9, .9, z + 8.0, z + 10.2, 'glass', W1); P(-5.2, -4.2, -1.3, 1.3, z + 7.6, z + 9.4, 'paint', k); [P(x, x + .9, sg * 1.61 - .01, sg * 1.61 + .01, z + 8.7, z + 9.9, 'glass', W1) for x in (-3.4, -1.9, -.4) for sg in (1, -1)]
    [s.tube([f(-3.4, q, z + 10.7), f(-1.1, q * .4, z + 16.2), f(1.4, q, z + 10.7)], .13, 'paint', g, 5) for q in (-1.2, 1.2)]; l = np.radians(luff); J = 21.; tip = f(1.6 + J * np.cos(l), 0, z + 9. + J * np.sin(l)); base = [f(1.6, q, z + 9. + w) for q in (-.85, .85) for w in (0, 1.2)]
    mid = lambda b, t_: tuple(np.array(b) * (1 - t_) + np.array(tip) * t_); [s.tube([b, mid(b, .985)], .075, 'paint', g, 5) for b in base]
    for i_ in range(15):
        t0, t1 = i_ / 15.5, (i_ + 1) / 15.5
        for a_, b_ in ((0, 1), (2, 3), (0, 2), (1, 3)): s.tube([mid(base[a_], t0), mid(base[b_], t1)], .032, 'paint', g, 4)
    [s.tube([f(-1.1, q * .4, z + 16.1), mid(base[1], .97)], .025, 'metal_dark', seg=4) for q in (-1, 1)]; s.lathe(*tip[:2], [(.0, tip[2] - .35), (.35, tip[2] - .2), (.35, tip[2] + .2), (0, tip[2] + .35)], 'paint', k, 10); s.tube([tip, (tip[0], tip[1], z + 7.)], .02, 'metal_dark', seg=4); s.lathe(*tip[:2], [(0, z + 5.9), (.26, z + 6.2), (.26, z + 6.8), (0, z + 7.1)], 'yellow_paint', seg=10); return s.out()


def pero(zf, b):
    ax = np.array((-41.6 + 73.0, -388.6 + 374.2)); L0 = np.hypot(*ax); s = LM("Pero's Bridge", (-55.7, -382.1), np.degrees(np.arctan2(ax[1], ax[0])), 0.); L = b['L'] / 2 if b else 28; z0 = (b['z0'] + b['z1']) / 2 + .1 if b else 9.4; cam = 1.5; w = 1.9; f = lambda x: z0 + cam * (1 - (x / L) ** 2); X = np.linspace(-L, L, 41); g = (.66, .69, .72)
    for a, c in zip(X[:-1], X[1:]):
        s.q([(a, -w, f(a)), (c, -w, f(c)), (c, w, f(c)), (a, w, f(a))], 'timber', (.95, .95, .95)); s.q([(a, w, f(a) - .35), (c, w, f(c) - .35), (c, -w, f(c) - .35), (a, -w, f(a) - .35)], 'paint', g)
        for y in (-w, w):
            q = [(a, y, f(a) - .4), (c, y, f(c) - .4), (c, y, f(c) + .02), (a, y, f(a) + .02)]; s.q(q if y < 0 else q[::-1], 'paint', g); s.tube([(a, y, f(a) + 1.15), (c, y, f(c) + 1.15)], .035, 'metal'); s.tube([(a, y, f(a)), (a, y * 1.04, f(a) + 1.15)], .03, 'metal', seg=5); [s.tube([(a, y, f(a) + h), (c, y, f(c) + h)], .009, 'metal', seg=3) for h in (.2, .35, .5, .65, .8, .95)]
    for x in (-7.5, 7.5): s.lathe(x, 0, [(.9, 2.), (.9, 7.4), (1.5, 8.3), (1.5, f(x) - .4)], 'concrete', seg=18)
    for y in (-1, 1):       # the two horn counterweights
        t = np.linspace(0, 1, 15); P = [(-7.2 - 3.2 * k ** 1.6, y * (2.35 + 3.6 * k ** 1.5), f(-7.5) - .6 + 10.5 * k ** .92) for k in t]; s.tube(P, .13 + 1.05 * t ** 1.3, 'metal', (1.05, 1.07, 1.1), 18); s.tube([(P[-1][0] + .001, P[-1][1], P[-1][2]), (P[-1][0] - .05, P[-1][1] + y * .1, P[-1][2] + .06)], [1.1, .95], 'metal_dark', seg=18)
    return s.out()


def planetarium(zf): z = zf.at(-254.6, -385.1); s = LM('We The Curious Planetarium', (-254.6, -385.1), 0, z); r = 7.25; a = np.linspace(-np.pi * .36, np.pi / 2, 21); s.lathe(0, 0, [(max(r * np.cos(i), 0), z + 6.4 + r * np.sin(i)) for i in a], 'mirror', seg=48); s.lathe(0, 0, [(5.2, z - .6), (5.2, z + .5)], 'concrete', seg=32); return s.out()


def stpeter(zf):
    s = LM("St Peter's Church", (525.0, 197.0), 24.8, 19.1); z = 19.1; t = (.92, .88, .82); k = dict(mat='rubble', t=t, bay=5.2, w=2.7, h=4.6, sill=2.4, but=.9, butd=.9)
    def W(a, b, **q):
        kk = {**k, **q}; s.wall(a, b, z - 1.5, z + 8.6, **kk); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); s.wall(tuple(b - np.array((-d[1], d[0])) * -.75), tuple(a - np.array((-d[1], d[0])) * -.75), z - 1.5, z + 8.6, **{**kk, 'but': 0, 'rd': .3}); L = np.hypot(*(b - a)); o = np.array((d[1], -d[0])); s.slab(a, d, o, 0, L, z + 8.55, z + 8.75, .12, 'ashlar', t, 0, .85)
    W((-10.5, -8.6), (16.5, -8.6)); W((16.5, 8.6), (-10.5, 8.6)); W((16.5, -8.6), (16.5, 8.6), n=3); [s.box(x - .4, x + .4, y - .4, y + .4, z - 1, z + 5.6, 'ashlar', t) for x in (-5, 0, 5, 10.5) for y in (-3.3, 3.3)]
    for y in (-3.3, 3.3):
        for x in (-5, 0, 5.4): c = x + 2.5; th = np.linspace(0, np.pi, 11); s.tube([(c - 2.1 * np.cos(i), y, z + 5.4 + 1.9 * np.sin(i)) for i in th], .3, 'ashlar', t, 4)
    s.tower(-13.6, 0., 6.4, z + 22.5, 4.6, 4, 'rubble', t, pinh=3.8, but=1.3, bw=1.1, n=2); s.q([(-9, -8, z + .06), (16, -8, z + .06), (16, 8, z + .06), (-9, 8, z + .06)], 'grass'); return s.out()


def cenotaph(zf):
    z = zf.at(54.8, 157.8); s = LM('The Cenotaph', (54.8, 157.8), 148., z)
    for i, (l, w, h0, h1) in enumerate(((5.2, 3.6, -.3, .2), (4.5, 2.9, .2, .45), (3.6, 2.2, .45, 1.5), (2.9, 1.6, 1.5, 5.6), (3.05, 1.75, 5.6, 5.85), (2.4, 1.2, 5.85, 6.9), (1.7, .8, 6.9, 7.4))): s.box(-l / 2, l / 2, -w / 2, w / 2, z + h0, z + h1, 'ashlar', (1.25, 1.27, 1.3), True)
    [s.lathe(0, y, [(0, z + 4.), (.4, z + 4.), (.4, z + 4.02)], 'red_glow', seg=16) for y in ()]; return s.out()


def statues(zf):
    O = []; z = zf.at(171.8, -339.2); s = LM('King William III statue', (171.8, -339.2), 270, z); s.box(-3.4, 3.4, -2.6, 2.6, z - .3, z + .25, 'ashlar'); s.plinth(0, 0, z + .2, 1.9, 3.4, 3.4); h = z + 3.6    # equestrian group
    s.tube([(-1.25, 0, h + 1.75), (-.7, 0, h + 1.72), (0, 0, h + 1.62), (.75, 0, h + 1.72), (1.15, 0, h + 1.95)], [.36, .47, .44, .46, .3], 'bronze', seg=14); s.tube([(.95, 0, h + 1.8), (1.35, 0, h + 2.4), (1.45, 0, h + 2.85)], [.36, .24, .17], 'bronze', seg=12); s.tube([(1.38, 0, h + 2.88), (1.75, 0, h + 2.62), (2.0, 0, h + 2.35)], [.19, .15, .1], 'bronze', seg=10)
    for x, y, k in ((-1.0, .22, 0), (-1.05, -.22, .25), (.85, .22, 0)): s.tube([(x, y, h + 1.5), (x + .1, y, h + .8), (x - .06 + k, y, h + .4), (x + k, y, h)], [.2, .12, .08, .11], 'bronze', seg=8)
    s.tube([(.9, -.22, h + 1.5), (1.45, -.22, h + 1.3), (1.4, -.22, h + .8)], [.19, .11, .08], 'bronze', seg=8); s.tube([(-1.45, 0, h + 1.9), (-1.8, 0, h + 1.5), (-1.85, 0, h + .7)], [.09, .13, .04], 'bronze', seg=8); s.figure(-.05, 0, h + 1.75, 1.95); [s.tube([(-.05, g * .25, h + 2.05), (.4, g * .52, h + 1.7), (.3, g * .52, h + 1.0)], [.16, .13, .08], 'bronze', seg=8) for g in (1, -1)]; s.tube([(.1, -.3, h + 3.1), (.7, -.35, h + 3.25)], .05, 'bronze'); O.append(s.out())
    for n, c, a, ph, fh, mt in (('Neptune statue', (-16.9, -32.4), 270, 2.0, 2.5, 'bronze'), ('Edmund Burke statue', (-12.2, 13.1), 90, 2.8, 2.6, 'bronze'), ('Queen Victoria statue', (-154.2, -150.9), 200, 3.4, 3.0, 'ashlar'), ('John Cabot statue', (-36, -502), 200, .6, 1.7, 'bronze')):
        z = zf.at(*c); s = LM(n, c, a, z); s.plinth(0, 0, z, 1.35, 1.35, ph); s.figure(0, 0, z + ph, fh, mt)
        if 'Neptune' in n: s.tube([(.5, -.45, z + ph), (.42, -.45, z + ph + 3.3)], .035, mt); [s.tube([(.42, -.45, z + ph + 3.1), (.42, -.45 + k * .2, z + ph + 3.25), (.42, -.45 + k * .2, z + ph + 3.7)], .025, mt) for k in (-1, 0, 1)]
        O.append(s.out())
    return O


def cityhall(zf):
    z = 18.6 + 14.3; s = LM('City Hall unicorns and fleche', (-327., -110.), 0, z); O = np.array((-327., -110.)); g = 'gold'
    for c, a in (((-338.5, -176.0), 20), ((-292.5, -52.5), -50)):
        x, y = np.array(c) - O; r = np.radians(a); u = np.array((np.cos(r), np.sin(r))); f = lambda p, q, h: (*(np.array((x, y)) + u * p + np.array((-u[1], u[0])) * q), z + 6.0 + h); s.box(x - 1.3, x + 1.3, y - 1.3, y + 1.3, z - 3, z + 6., 'ashlar'); s.box(x - 1.55, x + 1.55, y - 1.55, y + 1.55, z + 5.5, z + 5.8, 'ashlar')
        s.tube([f(-.9, 0, 1.6), f(0, 0, 2.1), f(.6, 0, 2.7)], [.42, .4, .4], g, seg=12); s.tube([f(.5, 0, 2.6), f(.9, 0, 3.5), f(1., 0, 3.9)], [.34, .22, .17], g, seg=10); s.tube([f(.95, 0, 3.95), f(1.45, 0, 3.65)], [.19, .1], g, seg=8); s.tube([f(1.15, 0, 4.0), f(1.75, 0, 5.4)], [.07, .01], g, seg=6); [s.tube([f(-.9, q, 1.4), f(-1.1, q, .7), f(-.8, q, 0)], [.2, .1, .09], g, seg=7) for q in (-.22, .22)]; [s.tube([f(.55, q, 2.5), f(1.25, q, 2.6 + k), f(1.3, q, 2.0 + k)], [.16, .09, .07], g, seg=7) for q, k in ((-.2, .15), (.2, -.1))]; s.tube([f(-1.2, 0, 1.8), f(-1.7, 0, 2.2), f(-1.8, 0, 1.2)], [.07, .13, .04], g, seg=7)
    x, y = np.array((-338., -112.)) - O; s.box(x - 1.6, x + 1.6, y - 1.6, y + 1.6, z + 1, z + 8, 'ashlar'); s.lathe(x, y, [(1.3, z + 8), (1.2, z + 11), (1.5, z + 11.1), (.1, z + 19), (0, z + 19.5)], 'seam', (.45, .62, .55), 8, False); return s.out()


def spires(zf):
    """towers and spires of the old city churches"""
    O = []
    def T(name, c, ang, w, h, sp=0, mat='ashlar', t=W1, **k): z = zf.at(*c); s = LM(name, c, ang, z); s.tower(0, 0, w, z + h, mat=mat, t=t, **k); sp and s.spire(0, 0, w * .42, z + h, z + h + sp, t=t); O.append(s.out()); return s
    T('Christ Church tower and spire', (289.5, 167.6), 43.2, 6.2, 27, 21, belfry=4.5, pinh=0, but=.9, kind='arch', bw=1.4, n=1); T('St Nicholas tower and spire', (327.5, 33.3), 25.7, 8.2, 28, 30, belfry=6, pinh=5, but=1.4, t=(1.1, 1.1, 1.08), bw=1.6, n=2)
    T("St Stephen's Church tower", (72.2, 74.8), 5.7, 7.0, 37, 0, belfry=8, pinh=9, but=1.6, t=(.95, .9, .82), bw=1.5, n=2, stages=5); T('St John the Baptist tower and spire', (166.5, 281.5), 51.8, 5.6, 21, 17, belfry=4, pinh=3, but=.8, bw=1.0, n=2); T('St Thomas the Martyr tower', (498.5, -143), 25.1, 7, 24, 0, mat='rubble', belfry=4.5, pinh=0, but=1, bw=1.1, n=2)
    z = zf.at(268.5, 118.5); s = LM('All Saints Church tower and cupola', (268.5, 118.5), 33.5, z); s.tower(0, 0, 5.4, z + 23, belfry=4, pinh=0, but=.6, kind='arch', bw=1.4, n=1); s.lathe(0, 0, [(2.1, z + 23), (2.1, z + 27.4), (2.4, z + 27.6)], 'ashlar', seg=8, smooth=False); s.lathe(0, 0, [(2.2 * np.cos(i), z + 27.7 + 2.6 * np.sin(i)) for i in np.linspace(0, 1.4, 8)] + [(.35, z + 31.4), (0, z + 32.4)], 'seam', (.5, .56, .55), 20); O.append(s.out())
    c = (-5.2, 144.5); z = zf.at(*c); s = LM('St Mary on the Quay portico', c, -29.5, z); [s.box(-9.5 + .35 * k, 9.5 + .35 * (4 - k) - 1.4, -7 + .0 * k, 7, z - 1 + .22 * k, z + .22 * (k + 1), 'ashlar') for k in range(5)]
    [s.column(x, y, z + 1.1, z + 10.4, .55) for x, y in [(7.6, -5.5 + 2.2 * k) for k in range(6)] + [(4.8, -5.5), (4.8, 5.5)]]; s.box(-8.6, 8.6, -6.4, 6.4, z + 10.4, z + 12.2, 'ashlar', W1, True); s.gable(-8.6, 8.9, -6.6, 6.6, z + 12.2, 2.6, 'seam', LEAD); s.wall((3.6, -5.9), (3.6, 5.9), z, z + 10.4, n=3, w=1.5, h=3.4, sill=1.4, kind='gdoor'); s.wall((-8.6, -5.9), (3.6, -5.9), z - 1, z + 10.4, n=0); s.wall((3.6, 5.9), (-8.6, 5.9), z - 1, z + 10.4, n=0); s.box(-8.6, 3.6, -5.8, 5.8, z + 9.9, z + 10.4, 'ashlar'); O.append(s.out()); return O


def tug(zf, name, c, ang, L, B, hullc, fun, z=6.25):
    from units import hull
    s = LM(name, c, ang, z); m = MB(); hull(m, L, B, -.4, 1.5, 'paint', hullc, .32, .82, 22, .86); m.box((-L * .02, 0), (1, 0), 1.35, 2.7, L * .42, B * .5, 'paint', (.42, .24, .12)); m.box((L * .10, 0), (1, 0), 2.7, 4.7, L * .13, B * .46, 'paint', (.62, .40, .20)); m.box((L * .10, 0), (1, 0), 3.5, 4.3, L * .133, B * .465, 'glass'); m.box((L * .10, 0), (1, 0), 4.7, 4.82, L * .16, B * .54, 'paint', (.9, .9, .86))
    m.lathe((-L * .08, 0), [(B * .13, 2.6), (B * .125, 6.0), (B * .14, 6.05), (B * .14, 6.15)], 'paint', fun, 18); m.lathe((-L * .08, 0), [(B * .128, 5.2), (B * .128, 6.0)], 'paint', (.03, .03, .03), 18); m.tube([(L * .2, 0, 1.4), (L * .19, 0, 9.5)], .09, 'timber'); m.tube([(-L * .3, 0, 1.4), (-L * .3, 0, 6)], .07, 'timber')
    for sg in (1, -1): [m.lathe((x * L, sg * B * .51), [(.12, .55), (.34, .6), (.34, 1.15), (.12, 1.2)], 'rubber', seg=10) for x in (-.3, -.15, 0, .15, .28)]
    v = np.array(m.v); s.m = m; s.m.v = [(*(s.ax * p[0] + s.ay * p[1]), p[2] + z) for p in v]; return s.out()


def vessel(name, c, ang, L, B, kind, z=6.25):
    """harbour ships and floating venues built on their surveyed outlines"""
    from units import hull
    s = LM(name, c, ang, z); m = MB(); P = 'paint'; WH = (.88, .88, .85)
    bx = lambda x0, x1, w, z0, z1, col, mat=P: m.box(((x0 + x1) / 2 * L, 0), (1, 0), z0, z1, (x1 - x0) * L, w * B, mat, col)
    def rail(x0, x1, w, z0):
        for sg in (1, -1):
            for h in (.55, 1.05): m.tube([(x0 * L, sg * w * B / 2, z0 + h), (x1 * L, sg * w * B / 2, z0 + h)], .02, P, WH, 4)
            for x in np.arange(x0 * L, x1 * L, 1.6): m.tube([(x, sg * w * B / 2, z0), (x, sg * w * B / 2, z0 + 1.05)], .02, P, WH, 4)
    def ports(x0, x1, w, zc, r=.2, step=1.9):
        for sg in (1, -1):
            for x in np.arange(x0 * L, x1 * L, step): m.box((x, sg * w * B / 2), (1, 0), zc - r, zc + r, r * 2.6, .06, 'glass')
    if kind == 'balmoral':
        hull(m, L, B, -.5, 2.5, P, (.03, .03, .035), .30, .80, 26, .86); bx(-.44, .24, .84, 2.4, 4.7, WH); ports(-.42, .23, .845, 3.7, .38); bx(-.46, .27, .96, 4.7, 4.82, (.55, .42, .28)); rail(-.46, .27, .94, 4.82); bx(-.20, .18, .56, 4.8, 7.0, WH); ports(-.19, .17, .565, 6.05, .38); bx(.08, .165, .62, 7.0, 9.1, (.45, .24, .11)); bx(.083, .168, .625, 7.9, 8.7, WH, 'glass'); bx(.07, .18, .72, 9.1, 9.22, WH)
        m.lathe((-.06 * L, 0), [(1.25, 6.9), (1.2, 11.2), (1.3, 11.25), (1.3, 11.4)], P, (.82, .58, .22), 22); m.lathe((-.06 * L, 0), [(1.23, 10.3), (1.23, 11.2)], P, (.03, .03, .03), 22)
        for x in (.27, -.32): m.tube([(x * L, 0, 2.5), ((x - .01) * L, 0, 17.)], [.17, .07], P, (.80, .62, .32), 8)
        for sg in (1, -1): m.lathe((-.14 * L, sg * .36 * B), [(.1, 5.3), (.75, 5.7), (.8, 6.2), (.1, 6.25)], P, (.9, .45, .08), 10)
    elif kind == 'thekla':
        hull(m, L, B, -.5, 3.1, P, (.05, .055, .065), .24, .82, 26, .90); bx(-.40, .30, .72, 3.0, 4.5, (.10, .11, .12)); bx(-.42, .32, .78, 4.5, 4.62, (.32, .33, .33)); rail(-.42, .32, .76, 4.62); bx(-.44, -.20, .82, 4.5, 7.0, WH); ports(-.43, -.21, .825, 5.9, .35); bx(-.38, -.25, .62, 7.0, 9.2, WH); bx(-.377, -.247, .625, 8.0, 8.8, WH, 'glass'); m.lathe((-.42 * L, 0), [(1., 6.9), (.95, 10.), (1.05, 10.1)], P, (.60, .10, .06), 18)
        for x, h in ((.34, 13.), (.02, 13.5)): m.tube([(x * L, 0, 3.), (x * L, 0, h)], [.17, .09], P, WH, 8)
    elif kind == 'lightship':
        hull(m, L, B, -.4, 2.7, P, (.52, .035, .025), .30, .80, 24, .86); bx(-.36, -.06, .62, 2.6, 4.7, WH); ports(-.35, -.07, .625, 3.7, .3); bx(.16, .27, .5, 2.6, 4.6, WH); rail(-.45, .40, .86, 2.6); m.lathe((.03 * L, 0), [(.95, 2.6), (.75, 9.6), (1.35, 9.7), (1.35, 9.85)], P, (.52, .035, .025), 16); m.lathe((.03 * L, 0), [(.85, 9.85), (.85, 11.7)], 'glass', seg=16); m.lathe((.03 * L, 0), [(1.05, 11.7), (.6, 12.4), (.12, 12.7), (.12, 13.2), (0, 13.3)], P, (.52, .035, .025), 16)
    else:
        col = {'glassboat': (.05, .10, .09), 'barge': (.05, .08, .16), 'redbarge': (.30, .05, .04), 'house': (.07, .16, .12)}[kind]; hull(m, L, B, -.3, 1.05, P, col, .16, .9, 22, .93); x0, x1 = (-.42, .34)
        if kind == 'glassboat': bx(x0, x1, .86, 1., 3.5, (1, 1, 1), 'glass'); [m.box((x, 0), (1, 0), 1., 3.5, .09, B * .87, P, (.14, .15, .15)) for x in np.linspace(x0 * L, x1 * L, 15)]
        else: bx(x0, x1, .80, 1., 3., {'barge': (.80, .78, .70), 'redbarge': (.10, .10, .11), 'house': (.55, .50, .38)}[kind]); ports(x0 + .03, x1 - .02, .805, 2.15, .40, 2.3)
        t_ = 3.5 if kind == 'glassboat' else 3.; bx(x0 - .015, x1 + .015, .92, t_, t_ + .12, (.30, .31, .32)); bx(x1 + .03, x1 + .05, .3, 1., 1.8, (.5, .4, .3))
    v = np.array(m.v); s.m = m; s.m.v = [(*(s.ax * p[0] + s.ay * p[1]), p[2] + z) for p in v]; return s.out()


def afloat(D, W):
    """buildings in the survey that are really boats: mostly over water, long and narrow"""
    r = []
    for b in D['building']:
        g = b['geom']
        if g.geom_type not in ('Polygon', 'MultiPolygon') or b['class'] in ('service', 'toilets', 'roof', 'pier') or b['name'] in ('John King', 'Pyronaut', 'Mayflower', 'Matthew', 'SS Great Britain') or not g.intersects(W) or g.intersection(W).area < .5 * g.area: continue
        q = np.asarray(g.minimum_rotated_rectangle.exterior.coords); a, b_ = q[1] - q[0], q[2] - q[1]; a, b_ = (a, b_) if np.hypot(*a) > np.hypot(*b_) else (b_, a)
        if np.hypot(*a) > 2.6 * np.hypot(*b_) and np.hypot(*b_) > 2: r.append((b, np.asarray(g.centroid.coords[0]), float(np.degrees(np.arctan2(a[1], a[0]))), float(np.hypot(*a)), float(np.hypot(*b_))))
    return r


def main(d):
    t = np.load(d + '/terrain.npz'); zf = Field(t['xs'], t['ys'], t['land'].astype(float)); g = pickle.load(open(d + '/ground.pkl', 'rb')); b = g['pero'][0] if g['pero'] else None
    out = [f(zf) for f in (wills, cathedral, redcliffe, cabot, ssgb, matthew, planetarium, stpeter, cenotaph, cityhall)] + [pero(zf, b)] + statues(zf) + spires(zf); a = np.radians(28.4); u, n = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
    for i, (x, sl, lf) in enumerate(((-46, 70, 52), (-14, 115, 60), (17, 80, 46), (45, 100, 64))): c = np.array((-80.2, -657.6)) + u * x + n * 17.2; out.append(crane(i + 1, c, 28.4, sl, lf, zf.at(*c)))
    B = {r['name']: r['geom'] for r in pickle.load(open(d + '/local.pkl', 'rb'))['D']['building'] if r['name'] in ('John King', 'Pyronaut', 'Mayflower')}   # M Shed working fleet
    for n, hc, fc in (('John King', (.02, .05, .03), (.55, .33, .10)), ('Pyronaut', (.45, .02, .02), (.6, .6, .58)), ('Mayflower', (.03, .03, .035), (.60, .42, .16))):
        r = np.asarray(B[n].minimum_rotated_rectangle.exterior.coords); a, b_ = r[1] - r[0], r[2] - r[1]; a, b_ = (a, b_) if np.hypot(*a) > np.hypot(*b_) else (b_, a); c = np.asarray(B[n].centroid.coords[0]); out.append(tug(zf, 'Museum boat ' + n, c, np.degrees(np.arctan2(a[1], a[0])), np.hypot(*a), np.hypot(*b_), hc, fc))
    P_ = pickle.load(open(d + '/local.pkl', 'rb'))
    for i, (r, c, an, L, W) in enumerate(q for q in afloat(P_['D'], P_['water']) if abs(q[1][0]) < HX and abs(q[1][1]) < HY):
        n = r['name'] or ''; k = {'Balmoral': 'balmoral', 'Thekla': 'thekla', 'John Sebastian Lightship': 'lightship', "6 O'clock Gin at The Glassboat": 'glassboat', 'The Apple': 'barge', 'Under the Stars': 'redbarge', "Three Brothers Burgers": 'redbarge'}.get(n) or ('house', 'barge')[i % 2]; out.append(vessel(n or f'Houseboat {i}', c, an, L, W, k))
    for o in out:       # footings follow the slope of the churchyard
        if o['name'] in ('St Mary Redcliffe', 'St Mary on the Quay portico'): v = o['mesh']['v']; v[v[:, 2] < (14.35 if 'Redcliffe' in o['name'] else v[:, 2].min() + .02), 2] -= 2.8
    pickle.dump(out, open(d + '/landmarks.pkl', 'wb'), 4); print({o['name']: (len(o['mesh']['sizes']), len(o['win'])) for o in out})


if __name__ == '__main__': main(sys.argv[1])
