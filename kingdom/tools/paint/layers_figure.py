"""Layers with a drawn motif: royal banner, stained glass, carved frieze, royal door, picture signs, undercity windows."""
from common import *


def arc(cx, cy, rx, ry, a0, a1, n=40): t = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)
def band(P, w):
    """Outline of a ribbon of width w (number or per point) along a polyline."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1) * (np.broadcast_to(w, (len(P),))[:, None] / 2); return np.vstack([P + N, (P - N)[::-1]])
def curve(pts, n=10, closed=True):
    p = np.asarray(pts, float); m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c_, d = (p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3))
    if not closed: out.append(p[-1])
    return np.array(out)

def emblem(cx, cy, s, sy=1.0):
    """Open crown with three points over a rising sun arc. s = half width; sy squeezes it vertically for stretched UVs. Returns named polygon lists."""
    q = lambda P: np.asarray(P, float) * [s, s * sy] + [cx, cy]
    sun = [q(band(arc(0, -.62, .70, .70, 14, 166), .15))]; rays = [q([(math.cos(a) * .92 - math.sin(a) * .055, -.62 + math.sin(a) * .92 + math.cos(a) * .055), (math.cos(a) * 1.16, -.62 + math.sin(a) * 1.16), (math.cos(a) * .92 + math.sin(a) * .055, -.62 + math.sin(a) * .92 - math.cos(a) * .055)]) for a in np.radians([22, 48, 132, 158])]
    base = q([(-.60, .40), (.60, .40), (.64, .58), (-.64, .58)]); pts = q(curve([(-.66, .62), (-.86, 1.18), (-.40, .92), (0, 1.52), (.40, .92), (.86, 1.18), (.66, .62)], 6, False).tolist() + [(.42, .62), (.36, .80), (0, 1.12), (-.36, .80), (-.42, .62)])
    balls = [q(arc(x, y, .105, .105, 0, 360, 20)) for x, y in ((-.90, 1.28), (0, 1.66), (.90, 1.28))]; core = [q(arc(0, -.62, .40, .40, 0, 180, 30))]
    return dict(sun=sun + core, rays=rays, crown=[pts, base] + balls)

def paint_shape(c, m, D, W, L, ang=0, spread=10, passes=2, op=.95, h=.6, sp=.6, light=None, dark=None, lw=.006, two=.5, wrap=False, laid=.8):
    """Fill one mask with small strokes that stay inside it, then a broken light on its upper left and a dark on its lower right edge."""
    r = c.r; ids = np.where(m, 1, 0); sd = c.use_ids(ids, wrap=wrap); c.under(D if np.ndim(D) == 3 else np.broadcast_to(hexc(D), (c.n, c.n, 3)), laid, m & (c.sd > 1.2))
    for k in range(passes):
        x, y = c.spots(L * sp * (1 + .25 * k), W * sp * (1 + .2 * k)); q = c.at(m, x, y); x, y = x[q], y[q]; n = len(x)
        if n: a = (c.at(ang, x, y) if np.ndim(ang) else ang) + r.normal(0, spread, n); C = c.at(D, x, y) if np.ndim(D) == 3 else np.broadcast_to(hexc(D), (n, 3)); c.paint(x, y, a, L * r.uniform(.6, 1.3, n), W * r.uniform(.6, 1.3, n), jitter(r, C, .02, .004), op=op, dry=r.uniform(.1, .45, n), clip=np.ones(n), h=h, bristles=6, clipsoft=1.2)
    for col, sgn in ((dark, -1), (light, 1)):
        if col is None: continue
        gy, gx = np.gradient(c.blur(m.astype(F), 2.2 / c.ppm)); g = np.hypot(gx, gy) + 1e-6; f = (gx * .45 - gy * .9) / g * sgn     # facing up-left
        x, y = c.spots(lw * 2.2); w = c.at(sd, x, y); q = c.at(m, x, y) & (w < lw * 1.5) & (w > lw * .35) & (c.at(f, x, y) > .35) & (r.random(len(x)) < .55); x, y = x[q], y[q]; n = len(x)
        if n: a = np.degrees(np.arctan2(c.at(gy, x, y), c.at(gx, x, y))) + 90; c.paint(x, y, a, lw * r.uniform(4, 11, n), lw * r.uniform(.8, 1.4, n), jitter(r, np.broadcast_to(hexc(col), (n, 3)), .025), op=r.uniform(.45, .9, n), dry=.4, clip=np.ones(n), h=.8 if sgn > 0 else .2, bristles=3)
    return sd


def cloth_royal(asp=2.4):
    """A banner about 1 wide and `asp` high, squeezed into UV 0..1. V = 0 is the bottom hem."""
    c = Canvas(1.0, seed=61, wrap=False); r = c.r; q = lambda P: np.asarray(P, float) * [1, 1 / asp]                    # design units: width 1, height asp
    D = np.broadcast_to(hexc('#1F5F68'), (c.n, c.n, 3)); fold = np.sin(c.x * 19 + 1.2 * c.noise(.6, 1, 2, .3)) * .5 + .5 * c.noise(.12, 2, 1, .25)
    D = mix(D, '#3F8C90', .55 * sstep(.05, .9, fold)); D = mix(D, '#143C47', .60 * sstep(.05, .9, -fold)); D = mix(D, '#2A5A78', .35 * sstep(.1, .9, c.noise(.5, 3, 2))); D = mix(D, '#143C47', .45 * sstep(.28, .0, c.y)); D = mix(D, '#3F8C90', .22 * sstep(.6, 1., c.y))
    c.fill('#143C47'); wash(c, D, .045, .06, .17, .045, ang=90, spread=5, op=.95, h=.4); form(c, D, .032, .05, .13, .026, ang=90, spread=7, op=.75, inside=0, h=.6, dry=.4)
    gold = mix(mix(np.broadcast_to(hexc('#D9AC52'), D.shape), '#F0CE7C', .6 * sstep(.0, .8, fold)), '#94672F', .6 * sstep(.0, .8, -fold)); iv = mix(np.broadcast_to(hexc('#EFE2C4'), D.shape), '#B9A79C', .55 * sstep(.0, .8, -fold))
    B = lambda a, b: poly(c, q([(a, a), (1 - a, a), (1 - a, asp - a), (a, asp - a)]), holes=[q([(b, b), (1 - b, b), (1 - b, asp - b), (b, asp - b)])])
    paint_shape(c, B(.0, .028), mix(D, '#143C47', .6), .012, .08, ang=np.where((c.x < .03) | (c.x > .97), 90, 0).astype(F)); edge = np.where((c.x < .11) | (c.x > .89), 90, 0).astype(F)
    paint_shape(c, B(.034, .094), gold, .022, .09, ang=edge, light='#F9E2A0', dark='#7A5228', lw=.005); paint_shape(c, B(.112, .122), iv, .009, .08, ang=edge)
    e = emblem(.5, 1.34 / asp, .30, 1 / asp); w1 = (c.noise(.12, 8, 2) * .003)
    shadow = poly(c, *[p + [.006, -.004] for k in e for p in e[k]]); paint_shape(c, shadow, '#113640', .014, .05, ang=60, passes=1, op=.75)
    paint_shape(c, poly(c, *e['sun'], *e['rays']), gold, .016, .05, ang=20, spread=30, light='#FBE6A6', dark='#7F552A', lw=.0045); paint_shape(c, poly(c, *e['crown']), iv, .016, .05, ang=75, spread=25, light='#FFF6DC', dark='#8E7A78', lw=.0045)
    dots = [q(arc(.5 + x, y, .017, .017, 0, 360, 14)) for x in (-.27, -.135, 0, .135, .27) for y in (.34, 2.06)]; paint_shape(c, poly(c, *dots), gold, .01, .02, light='#FBE6A6', lw=.0035)
    c.use(None); wash(c, mix(c.rgb.copy(), '#143C47', .5), .16, .2, .4, .05, ang=90, spread=4, op=.12, soft=6); c.cav = 1 - .35 * sstep(.1, .9, -fold) ; c.M += c.blur(fold.astype(F), .01) * .0022; return c, dict(lo=.12)

def glass_stained(asp=2.6):
    """Tall pointed window: a rising sun low in the light, rays and petals above it, thick leading. UV 0..1."""
    c = Canvas(1.0, seed=71, wrap=False); r = c.r; X, Y = c.x - .5, c.y * asp; cy = .62; ang = np.degrees(np.arctan2(Y - cy, X)); rad = np.hypot(X, Y - cy); wob = c.noise(.18, 1, 2) * .006
    lead = np.full((c.n, c.n), 9., F); ids = np.zeros((c.n, c.n), np.int32); up = Y > cy
    def L(d, w): nonlocal lead; lead = np.minimum(lead, np.abs(d + wob) - w)
    ray = np.floor((ang + 7.5) / 15); half = ((ang + 7.5) % 15 - 7.5); rings = [.17, .30, .52, .86, 1.26, 1.72]
    for i, R in enumerate(rings): ids += (rad > R).astype(int); L(np.where(up | (R < .4), rad - R, 9), .009)
    seg = np.where(ids % 2 == 0, np.floor(ang / 15), ray).astype(int); hs = np.where(ids % 2 == 0, (ang % 15) - 7.5, half); hs2 = np.where(ids % 2 == 0, np.minimum(ang % 15, 15 - ang % 15), 7.5 - np.abs(half))
    L(np.where(up & (rad > rings[1]), np.radians(hs2) * rad, 9), .0075); L(np.where(up, Y - cy, 9), .013); L(np.where(~up, (Y % .155) - .0775, 9), .007); col = np.floor((X + .5 + .1 * (np.floor(Y / .155) % 2)) / .2); L(np.where(~up, ((X + .5 + .1 * (np.floor(Y / .155 + .5) % 2)) % .2) - .1, 9), .007)
    key = (ids * 37 + (seg + 40) * 101 + np.where(up, 0, 5000 + np.floor(Y / .155 + .5) * 17 + np.floor((X + .5 + .1 * (np.floor(Y / .155 + .5) % 2) + .1) / .2) * 7)).astype(int); u, k = np.unique(key, return_inverse=True); k = k.reshape(key.shape); m = len(u)
    pal = {0: (['#FFE9A8', '#FFD977'], [1, 1]), 1: (['#F6C04E', '#F2A63E', '#FBD67A'], [2, 1, 1]), 2: (['#FBE7BE', '#F6D79A', '#EFC98A'], [2, 1, 1]), 3: (['#6FB9AE', '#4E9FA0', '#8CC9B4'], [2, 2, 1]), 4: (['#F1D9A2', '#E8C27A', '#E58A6B'], [3, 2, .5]), 5: (['#4C98A0', '#3F7F92', '#7FBDB2', '#A58BC9'], [3, 2, 2, .7]), 6: (['#3C7E90', '#57A2A4', '#F1D9A2'], [2, 2, 1])}
    first = np.unique(key, return_index=True)[1]; ring = ids.ravel()[first]; low = ~up.ravel()[first]; C = np.stack([pick(r, 1, *pal[int(g)])[0] if not lo else pick(r, 1, ['#D9C27E', '#7FB5A6', '#E9D6A4', '#5E9FA0', '#C98F4F'], [2, 2, 2, 1.5, .8])[0] for g, lo in zip(ring, low)]); D = jitter(r, C, .02, .006)[k]
    D = mix(D, '#FFF4CF', .38 * sstep(.95, .1, rad)); D = mix(D, '#2C5C74', .28 * sstep(.2, .9, c.noise(.3, 5, 2))); D = mix(D, '#FFFBE6', .22 * sstep(.25, .9, c.noise(.22, 6, 2)))
    c.fill('#2a2a33').under(D, .92); c.use_ids(k, wrap=False); form(c, D, .034, .022, .085, .026, ang=ang.astype(F), spread=16, op=.95, inside=1, h=.4); form(c, D, .05, .03, .06, .018, ang=ang.astype(F) + 40, spread=35, op=.5, inside=1, h=.5)
    a = sstep(.0035, -.0015, lead); c.rgb = mix(c.rgb, mix(np.broadcast_to(hexc('#33303a'), D.shape), '#5a5560', .5 * sstep(.0, .9, c.noise(.15, 7, 2))), a); x, y = c.spots(.012); q = (c.at(lead, x, y) < -.003) & (r.random(len(x)) < .5); n = q.sum()
    gy, gx = np.gradient(c.blur(lead, .004)); A = np.degrees(np.arctan2(c.at(gy, x, y), c.at(gx, x, y))) + 90; c.paint(x[q] - .0015, y[q] + .002, A[q], r.uniform(.03, .08, n), r.uniform(.004, .007, n), jitter(r, pick(r, n, ['#77707a', '#8d7f78', '#4d4a58'], [2, 1, 2]), .02), op=r.uniform(.4, .85, n), dry=.4, h=.9, bristles=3)
    c.M += a * .012; c.cav = 1 - .3 * sstep(.02, .0, lead); return c, dict(lo=.06, hi=.95)

def stone_frieze():
    """Carved band: pointed arches on round bosses, a five-leaf palmette in each, a disc between them. U repeats every metre (two arches), V 0..1 across the band."""
    c = Canvas(1.0, seed=82); r = c.r; Y = c.y + c.noise(.3, 1, 2) * .003; x = (c.x + c.noise(.3, 2, 2) * .003) % .5 - .25; H = np.zeros((c.n, c.n), F); A = np.zeros((c.n, c.n), F); parts = []
    dome = lambda d, w: np.sqrt(np.clip(1 - (1 - np.clip(d / w, 0, 1)) ** 2, 0, 1))
    def put(d, w, h, ang, lift=0., groove=None, kind='s'):
        nonlocal H, A; m = d > 0; z = lift + dome(d, w) * h - (0 if groove is None else groove); H = np.where(m, z, H).astype(F); A = np.where(m, ang, A).astype(F); parts.append((m, kind))
    b, R = .437, .687; up = Y > .25; arch = np.where(up, .026 - np.abs(np.hypot(np.abs(x) + b, Y - .25) - R), .026 - np.abs(np.abs(x) - .25)); arch = np.where((Y > .13) & (Y < .84), arch, -1); q = np.degrees(np.arctan2(np.abs(x) + b, -(Y - .25))) * np.sign(-x + 1e-9)
    put(np.where(np.abs(np.hypot(np.abs(np.abs(x) - .25), Y - .665) - .052) < .014, .014 - np.abs(np.hypot(np.abs(x) - .25, Y - .665) - .052), -1), .012, .020, 0); put(.030 - np.hypot(np.abs(x) - .25, Y - .665), .028, .030, 0)
    put(arch, .022, .036, np.where(up, q, 90))
    for th, L, W, lf in ((34, .235, .046, .0), (146, .235, .046, .0), (62, .330, .050, .006), (118, .330, .050, .006), (90, .490, .058, .012)):                             # leaves, outer ones first
        t = np.radians(th); dx, dy = x, Y - .195; u = (dx * math.cos(t) + dy * math.sin(t)) / L; v = -dx * math.sin(t) + dy * math.cos(t); hw = W * np.maximum(np.sin(np.pi * np.clip(u, 0, 1) ** .72), 0) ** .8
        rib = .0085 * sstep(.007, .002, np.abs(v)) * sstep(.0, .15, u) * sstep(1., .75, u); d = np.where((u > 0) & (u < 1), hw - np.abs(v), -1); put(d, W * .8, .026, th, lift=lf + .010 * np.clip(u, 0, 1), groove=rib, kind='l')
    put(1 - np.hypot(x / .085, (Y - .20) / .042), .9, .030, 0, lift=.012); put(.052 - np.hypot(np.abs(x) - .25, Y - .245), .046, .040, 0, lift=.004)
    for y0, y1, h in ((-.004, .118, .050), (.128, .152, .022), (.848, .872, .022), (.884, 1.006, .054)): put(np.minimum(Y - y0, y1 - Y), min((y1 - y0) * .42, .034), h, 0)
    H = c.blur(H, .0022); ids = np.zeros((c.n, c.n), np.int32)
    for i, (m, _) in enumerate(parts, 1): ids[m] = i
    D = np.broadcast_to(hexc('#DCCAA6'), (c.n, c.n, 3)); D = mix(D, '#C4AB8C', .60 * (ids == 0)); D = mix(D, '#C9C3C4', .30 * sstep(.1, .9, c.noise(.45, 3, 2))); D = mix(D, '#EBD6A4', .30 * sstep(.1, .9, c.noise(.4, 4, 2))); D = mix(D, '#DDBFA4', .25 * sstep(.2, .9, c.noise(.5, 6, 2)))
    D, _, ao = relief(c, H, D, '#FBF0D8', '#A38A7E', '#7A6877', .78, .62, .85, ao=.016); D = mix(D, '#7A6877', .55 * sstep(.35, .9, ao) * (ids == 0))
    c.fill('#9d8a82').under(D, .85); sd = c.use_ids(ids); wash(c, D, .034, .018, .11, .026, ang=A, spread=5, op=.95, h=.4, j=(.012, .003), clip='cell'); form(c, D, .020, .0115, .062, .0135, ang=A, spread=6, op=.90, inside=1, h=.6, two=.35, j=(.013, .003))
    f = c.blur(H, .003); gx, gy = np.roll(f, -1, 1) - np.roll(f, 1, 1), np.roll(f, -1, 0) - np.roll(f, 1, 0); g = np.hypot(gx, gy) + 1e-7; face = (gx * .45 - gy * .9) / g; E = (np.degrees(np.arctan2(gy, gx)) + 90).astype(F); x_, y_ = c.spots(.0125); w = c.at(sd, x_, y_); fa = c.at(face, x_, y_); st = c.at(g, x_, y_) * c.ppm / 2
    m = (w > .0025) & (w < .0095) & (fa > .30) & (st > .25) & (r.random(len(x_)) < .50); strokes_(c, x_[m], y_[m], c.at(E, x_, y_)[m], (.030, .085), (.0055, .0105), ['#FFF6E0', '#FBF0D8', '#F6E2BC'], [2, 3, 2], (.5, .92), .9)
    m = (w > .0015) & (w < .0080) & (fa < -.30) & (st > .25) & (r.random(len(x_)) < .42); strokes_(c, x_[m], y_[m], c.at(E, x_, y_)[m], (.030, .080), (.0060, .0115), ['#8E7A80', '#7A6877', '#A08874'], [2, 2, 1.4], (.35, .75), .15)
    m = (c.at(ids, x_, y_) == 0) & (w < .010) & (r.random(len(x_)) < .40); strokes_(c, x_[m], y_[m], c.at(E, x_, y_)[m], (.030, .080), (.0065, .0120), ['#75637a', '#6A5C6E', '#86706f'], [2, 2, 1], (.35, .72), .08)
    c.M += H * .85; c.cav = 1 - .85 * np.clip(ao * 1.1, 0, 1); return c, {}

def strokes_(c, x, y, ang, L, W, cols, weights, op, h):
    """Short, firm accents along an edge."""
    r = c.r; n = len(x)
    if n: c.paint(x, y, ang + r.normal(0, 4, n), r.uniform(*L, n), r.uniform(*W, n), jitter(r, pick(r, n, cols, weights), .012, .003), op=r.uniform(*op, n), dry=r.uniform(.2, .5, n), rag=.6, h=h, bristles=4, clip=c.at(c.ids, x, y))
    return c

def door_royal():
    """Oak planks that once were painted royal teal, worn back to the wood at the edges, with fat gold studs. U along the plank."""
    c = Canvas(size('door_royal'), seed=91); r = c.r; t = c.cells(cells('door_royal'), radius=(.010, .02), wobble=.005, chips=.0); base = jitter(r, pick(r, t.n, ['#2F6467', '#2A5A62', '#3A7072', '#28545C'], [3, 2, 2, 1]), .012); D = base[t.id]
    g = c.noise(.10, 1, 2, 9); D = mix(D, '#4E8E8C', .45 * sstep(.0, .9, g)); D = mix(D, '#1A424C', .55 * sstep(.0, .9, -g)); wear = np.clip(sstep(.045, .012, t.sd) * .75 + sstep(.35, .8, c.noise(.5, 2, 3, 3)) * .9, 0, 1) * sstep(-.25, .35, c.noise(.13, 3, 2, 4)); D = mix(D, '#8A6A4C', wear * .9); D = mix(D, '#A98B6C', wear * sstep(.2, .9, g) * .6)
    c.fill('#2b2a33'); form(c, D, .15, .032, .50, .042, spread=2, op=.95, inside=1, h=.45); form(c, D, .12, .030, .34, .024, spread=3, op=.75, inside=1, h=.6, dry=.45)
    x, y = c.spots(.20, .05); n = len(x); c.paint(x, y, r.normal(0, 1.5, n), r.uniform(.12, .5, n), r.uniform(.006, .012, n), jitter(r, shade(c.at(D, x, y), -.10, 1.1), .02), op=r.uniform(.3, .75, n), dry=.3, rag=.8, h=.05, bristles=3, clip=c.at(t.id, x, y))
    edges(c, t, 'bottom', '#1A3640', W=(.012, .022), inset=.002, op=(.4, .8), count=(2, 4)); joints(c, t, np.stack([hexc('#231f29'), hexc('#2c2630')]), W=(.010, .018), op=(.6, .95), miss=.05); edges(c, t, 'top', '#B79A74', W=(.007, .013), inset=.006, count=(3, 6), cover=(.06, .22), op=(.5, .95))
    H = pillow(t, .03, .014, .3)
    for i, (x, y, w, h) in enumerate(t.C):
        for k in range(4):
            cx, cy = (x + .25 + k * .5) % 2, y + h / 2; a = arc(cx, cy, .036, .036, 0, 360, 24); c.paint(cx + .006, cy - .010, 0, .115, .095, '#1b2f38', op=.65, dry=0, rag=.05, taper=.9, h=.1, soft=5); d = np.hypot((c.x - cx + 1) % 2 - 1, c.y - cy); m = d < .037; H = np.where(m, .014 + np.sqrt(np.clip(1 - (d / .038) ** 2, 0, 1)) * .022, H)
            for (ox, oy, L_, W_, col, op) in ((0, 0, .076, .070, '#B0803A', 1), (0, -.012, .058, .030, '#7E552A', .8), (-.006, .008, .052, .034, '#D9AC52', .9), (-.012, .014, .026, .015, '#FBE3A0', .95)): c.paint(cx + ox, cy + oy, r.normal(0, 14), L_, W_, jitter(r, hexc(col)[None], .015), op=op, dry=.05, rag=.12, taper=.75, h=.8, bristles=5)
    c.M += H; c.cav = np.clip(sstep(-.004, .022, t.sd), .0, 1); return number(c, t), dict(lo=.12)

def glass_window():
    """Small crooked panes in a home-made frame. Bright and neutral: Tint brings the colour of the light."""
    c = Canvas(1.0, seed=101, wrap=False); r = c.r; X = c.x + c.noise(.5, 1, 2) * .014; Y = c.y + c.noise(.5, 2, 2) * .014; xs = [0, .335, .655, 1]; ys = [0, .27, .52, .76, 1]; d = np.full((c.n, c.n), 9., F)
    for i, x in enumerate(xs): d = np.minimum(d, np.abs(X - x - .012 * np.sin(Y * 3 + i)) - (.040 if 0 < i < 3 else .062))
    for i, y in enumerate(ys): d = np.minimum(d, np.abs(Y - y - .014 * np.sin(X * 3 + i * 2)) - (.034 if 0 < i < 4 else .058))
    k = (np.digitize(X, xs[1:3]) + 3 * np.digitize(Y, ys[1:4])).astype(int); lum = r.uniform(-.09, .05, 12); u = (X - np.array(xs)[k % 3]) / .33; v = (Y - np.array(ys)[k // 3]) / .25; D = pick(r, 12, ['#F3E8D0', '#EFE0C0', '#F7EFDC', '#E6DCCB'], [3, 2, 2, 1])[k]; D = np.clip(D + lum[k][..., None], 0, 1).astype(F)
    grime = np.clip(sstep(.075, .0, d) * .75 + sstep(.45, .0, v) * .45 + sstep(.3, .9, c.noise(.3, 5, 2)) * .5, 0, 1); D = mix(D, '#A08C78', grime * .72); D = mix(D, '#6d6266', sstep(.03, .0, d) * .6); D = mix(D, '#FFFDF4', .5 * sstep(.35, .0, np.hypot(X - .5, Y - .55)))
    c.fill('#3A2B2A').under(D, .75, d > .004); c.use_ids(np.where(d > 0, k, 50), wrap=False); form(c, D, .036, .026, .10, .036, ang=65, spread=18, op=.95, inside=1, h=.4); form(c, D, .05, .035, .08, .02, ang=65, spread=30, op=.5, inside=1, h=.5)
    x, y = c.spots(.12, .10); q = (c.at(d, x, y) > .03) & (r.random(len(x)) < .35); n = q.sum(); c.paint(x[q], y[q], 62, r.uniform(.05, .15, n), r.uniform(.008, .02, n), '#FFFFF6', op=r.uniform(.3, .7, n), dry=.4, clip=c.at(c.ids, x, y)[q], bristles=3)
    W = mix(np.broadcast_to(hexc('#4a3730'), D.shape), '#2a2226', .6 * sstep(-.3, .6, c.noise(.12, 7, 2))); horiz = np.minimum.reduce([np.abs(Y - y) for y in ys]) < np.minimum.reduce([np.abs(X - x) for x in xs]) * .9; paint_shape(c, d <= .0, W, .018, .10, ang=np.where(horiz, 0, 90).astype(F), spread=4, light='#7d6350', dark='#1c171c', lw=.006)
    c.M += np.where(d <= 0, .012, 0) + 0; c.M = c.blur(c.M, .004); c.cav = np.where(d > 0, 1, .8).astype(F); return c, dict(lo=.07, hi=.96)


SIGNS = ['fish', 'boot', 'bottle', 'tooth', 'key', 'candle', 'scissors', 'eye', 'bread', 'gear', 'mushroom', 'cup', 'hammer', 'moon', 'snail', 'flame']

def sign_shapes(name):
    """[(colour key, [polygons], [holes])] in a -1..1 square. Fat, simple silhouettes."""
    A = arc; e = lambda x, y, a, b=None, n=28: A(x, y, a, a if b is None else b, 0, 360, n)
    if name == 'fish': return [('m', [curve([(-.62, .02), (-.30, .36), (.18, .34), (.46, .06), (.46, -.06), (.18, -.32), (-.30, -.34)]), curve([(.36, .0), (.82, .40), (.70, .0), (.82, -.40)], 5)], []), ('a', [curve([(-.12, .32), (.12, .60), (.26, .30)], 6), curve([(-.10, -.30), (.05, -.54), (.18, -.30)], 6)], []), ('d', [e(-.40, .09, .075), band([(-.20, .20), (-.12, .0), (-.20, -.20)], .05)], [])]
    if name == 'boot': return [('m', [curve([(-.34, .74), (.22, .74), (.20, .16), (.34, -.08), (.70, -.20), (.74, -.46), (-.34, -.46), (-.40, .1)], 8)], []), ('d', [[(-.38, -.46), (.76, -.46), (.76, -.60), (.02, -.60), (-.02, -.54), (-.08, -.66), (-.38, -.66)]], []), ('a', [[(-.38, .58), (.24, .58), (.24, .78), (-.38, .78)]], [])]
    if name == 'bottle': return [('m', [curve([(-.13, .52), (-.14, .20), (-.40, -.10), (-.40, -.62), (.40, -.62), (.40, -.10), (.14, .20), (.13, .52)], 7)], []), ('a', [curve([(-.36, -.16), (.0, -.10), (.36, -.18), (.36, -.58), (-.36, -.58)], 6)], []), ('d', [[(-.17, .52), (.17, .52), (.15, .76), (-.15, .76)]], []), ('l', [e(-.12, -.30, .07), e(.12, -.42, .05), e(.06, -.20, .04)], [])]
    if name == 'tooth': return [('l', [curve([(-.46, .50), (-.18, .58), (.0, .48), (.18, .58), (.46, .50), (.52, .12), (.36, -.30), (.26, -.68), (.10, -.30), (.0, -.12), (-.10, -.30), (-.26, -.68), (-.36, -.30), (-.52, .12)], 6)], []), ('d', [band(curve([(-.22, .30), (-.02, .20), (.12, .26)], 6, False), .05)], [])]
    if name == 'key': return [('a', [e(-.40, .30, .34), band([(-.18, .10), (.58, -.52)], .15), band([(.36, -.34), (.20, -.54)], .13), band([(.56, -.50), (.40, -.70)], .13)], [e(-.40, .30, .16)])]
    if name == 'candle': return [('l', [[(-.18, -.44), (.18, -.44), (.17, .22), (.06, .27), (-.06, .20), (-.17, .24)]], []), ('m', [curve([(-.50, -.44), (.50, -.44), (.40, -.68), (-.40, -.68)], 4), band(A(.52, -.50, .15, .15, -110, 110, 14), .08)], []), ('a', [curve([(.0, .86), (.14, .52), (.10, .34), (.0, .30), (-.10, .34), (-.15, .50)], 7)], []), ('d', [band([(0, .22), (0, .36)], .045)], [])]
    if name == 'scissors': return [('l', [band(curve([(-.16, -.20), (.10, .20), (.34, .76)], 6, False), [.12] * 6 + [.16] * 4 + [.05, .02, .01][:13 - 10]), band(curve([(.16, -.20), (-.10, .20), (-.34, .76)], 6, False), [.12] * 6 + [.16] * 4 + [.05, .02, .01][:13 - 10])], []), ('a', [e(-.30, -.46, .25, .22), e(.30, -.46, .25, .22)], [e(-.30, -.46, .13, .11), e(.30, -.46, .13, .11)]), ('d', [e(0, .03, .055)], [])]
    if name == 'eye': return [('l', [curve([(-.76, .0), (-.38, .34), (.0, .44), (.38, .34), (.76, .0), (.38, -.32), (.0, -.40), (-.38, -.32)], 7)], []), ('m', [e(0, .02, .31)], []), ('d', [e(0, .02, .15)], []), ('l', [e(-.09, .13, .06)], []), ('a', [band([(-.42, .46), (-.54, .68)], .07), band([(0, .56), (0, .80)], .07), band([(.42, .46), (.54, .68)], .07)], [])]
    if name == 'bread': return [('m', [curve([(-.66, -.18), (-.60, .22), (-.24, .40), (.24, .40), (.60, .22), (.66, -.18), (.52, -.40), (-.52, -.40)], 8)], []), ('l', [band(curve([(-.36 + k * .32, -.06), (-.26 + k * .32, .14), (-.18 + k * .32, .30)], 5, False), .085) for k in range(3)], [])]
    if name == 'gear': return [('m', [e(0, 0, .46)] + [np.array([(-.10, .40), (.10, .40), (.075, .68), (-.075, .68)]) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) for a in np.radians(np.arange(0, 360, 45))], [e(0, 0, .19)])]
    if name == 'mushroom': return [('l', [curve([(-.17, .06), (-.13, -.30), (-.22, -.64), (.22, -.64), (.13, -.30), (.17, .06)], 6)], []), ('m', [curve([(-.68, .0), (-.50, .40), (.0, .64), (.50, .40), (.68, .0), (.30, -.05), (.0, -.02), (-.30, -.05)], 7)], []), ('a', [e(-.28, .26, .10, .085), e(.10, .40, .11, .09), e(.36, .16, .075, .065), e(-.02, .12, .06, .05)], [])]
    if name == 'cup': return [('m', [curve([(-.44, .30), (-.38, -.24), (-.22, -.52), (.16, -.52), (.32, -.24), (.38, .30)], 6), band(A(.40, .02, .24, .22, -100, 100, 18), .10)], []), ('d', [e(-.03, .30, .40, .09)], []), ('l', [band(curve([(-.18, .46), (-.10, .58), (-.20, .70), (-.12, .84)], 6, False), .06), band(curve([(.10, .46), (.18, .58), (.08, .70), (.16, .84)], 6, False), .06)], [])]
    if name == 'hammer': return [('m', [np.array([(-.075, .30), (.075, .30), (.10, -.74), (-.10, -.74)]) @ np.array([[.88, .47], [-.47, .88]]).T], []), ('l', [np.array([(-.46, .24), (.30, .24), (.52, .32), (.52, .50), (.30, .58), (-.46, .58)]) @ np.array([[.88, .47], [-.47, .88]]).T], [])]
    if name == 'moon': return [('a', [curve(np.vstack([A(0, 0, .60, .60, 60, 300, 12), A(.22, 0, .46, .46, 286, 74, 10)]), 4)], []), ('l', [curve([(.42 + .15 * math.cos(q) * (1 if i % 2 == 0 else .42), .16 + .15 * math.sin(q) * (1 if i % 2 == 0 else .42)) for i, q in enumerate(np.radians(np.arange(90, 450, 45)))], 1)], [])]
    if name == 'snail': return [('l', [curve([(-.70, -.50), (.44, -.50), (.60, -.24), (.66, .16), (.50, .26), (.36, .0), (.20, -.24), (-.30, -.30)], 7), band([(.54, .22), (.48, .50)], .055), band([(.62, .20), (.74, .44)], .055), e(.47, .52, .055), e(.75, .47, .055)], []), ('m', [e(-.12, .08, .42)], []), ('d', [band(np.array([(-.12 + (.32 - .27 * t) * math.cos(t * 11), .08 + (.32 - .27 * t) * math.sin(t * 11)) for t in np.linspace(0, 1, 50)]), .055)], [])]
    return [('m', [curve([(.0, .84), (.16, .46), (.44, .10), (.40, -.36), (.0, -.64), (-.40, -.36), (-.44, .06), (-.24, .20), (-.16, .46)], 8)], []), ('a', [curve([(.02, .36), (.22, -.06), (.16, -.40), (.0, -.52), (-.18, -.40), (-.22, -.08), (-.06, .04)], 7)], []), ('l', [curve([(.0, -.06), (.09, -.28), (.0, -.44), (-.09, -.28)], 6)], [])]

def sign_atlas():
    c = Canvas(2.0, seed=111, wrap=False); r = c.r; H = np.zeros((c.n, c.n), F); D = np.zeros((c.n, c.n, 3), F); ids = np.zeros((c.n, c.n), np.int32); wood = ['#6b5040', '#5a4638', '#74583f', '#4f4340']
    schemes = [('#31545a', 'ivory'), ('#7a4238', 'ivory'), ('#b08a4a', 'dark'), ('#3c4a42', 'ivory'), ('#6a3f58', 'ivory'), ('#33485c', 'ivory'), ('#8a5a34', 'ivory'), ('#c0ad84', 'dark')]; order = [0, 6, 4, 3, 2, 5, 1, 7, 6, 7, 3, 0, 4, 5, 2, 1]; cmap = {}
    mains = {'fish': '#7FB0A8', 'boot': '#8f5a36', 'bottle': '#9FD08A', 'tooth': '#EDE2C8', 'key': '#D9AC52', 'candle': '#a8743c', 'scissors': '#c7ccc4', 'eye': '#4E9A9A', 'bread': '#D08F4A', 'gear': '#8a4a2c', 'mushroom': '#b5484b', 'cup': '#C98A5A', 'hammer': '#94694a', 'moon': '#E9C878', 'snail': '#B0657A', 'flame': '#E07A3A'}
    acc = {'fish': '#C98A5A', 'boot': '#D9B27C', 'bottle': '#5FB56A', 'eye': '#D9AC52', 'mushroom': '#EFE2C4', 'flame': '#F6C65A', 'moon': '#E9C878', 'candle': '#F8C860', 'scissors': '#b5583c'}
    lay = []
    for i, nm in enumerate(SIGNS):
        ox, oy = (i % 4) * .5 + .25, (i // 4) * .5 + .25; m = (np.abs(c.x - ox) < .25) & (np.abs(c.y - oy) < .25); bg, ink = schemes[order[i]]; v = r.random() < .5; u = (c.y if not v else c.x) + c.noise(.6, 3) * .004; pl = np.floor(((u - (oy if not v else ox)) + .25) / .167).astype(int); g = c.noise(.03, 4 + i % 3, 2, 8 if not v else .12)
        W = pick(r, 3, wood, [2, 2, 1, 1])[np.clip(pl, 0, 2)]; W = mix(W, '#2e2526', .4 * sstep(.0, .9, g)); P = mix(np.broadcast_to(hexc(bg), W.shape), shade(hexc(bg)[None], .07)[0], .6 * sstep(-.2, .8, c.noise(.2, 9, 2))); f = np.abs((((u - (oy if not v else ox)) + .25) % .167) - .0835); wearv = sstep(.10, .55, c.noise(.13, 12, 3) + .55 * sstep(.225, .25, np.maximum(np.abs(c.x - ox), np.abs(c.y - oy))) + .35 * sstep(.07, .083, f) + .3 * g)
        d = mix(P, W, wearv * .92); d = mix(d, '#211A1F', sstep(.0775, .0815, f)); D[m] = d[m]; ids[m] = (i * 3 + np.clip(pl, 0, 2))[m]; H[m] = (sstep(.0835, .070, f) * .006)[m]; cmap[i] = v; lay.append((nm, ox, oy, ink))
    c.fill('#211A1F'); c.use_ids(ids, wrap=False); vert = np.array([cmap[i] for i in range(16)])[ids // 3]; A = np.where(vert, 90, 0).astype(F); form(c, D, .05, .012, .14, .017, ang=A, spread=3, op=.95, inside=1, h=.4) if False else None
    x, y = c.spots(.020, .020); n = len(x); a = c.at(A, x, y); c.paint(x, y, a + r.normal(0, 3, n), r.uniform(.07, .16, n), r.uniform(.012, .022, n), jitter(r, c.at(D, x, y), .016), op=.92, dry=r.uniform(.1, .5, n), h=.4, bristles=6, clip=c.at(ids, x, y))
    for nm, ox, oy, ink in lay:
        fr = [(ox + a * .205, oy + b * .205) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; line = '#D9C49A' if ink == 'ivory' else '#3a2c2c'
        for k in range(4):
            p, q = np.array(fr[k]), np.array(fr[(k + 1) % 4]); s = r.uniform(.02, .12); 
            for _ in range(2): f0, f1 = sorted(r.uniform(.03, .97, 2)); f1 = max(f1, min(.97, f0 + .4)); c.line([p + (q - p) * f0, p + (q - p) * f1], .009, jitter(r, hexc(line)[None], .03)[0], op=r.uniform(.5, .85), dry=.5, step=.09)
        tone = {'m': hexc(mains[nm]), 'a': hexc(acc.get(nm, '#D9AC52')), 'l': hexc('#EDE0C2'), 'd': hexc('#2b2328')}; S = .185; allp = []; 
        for key, P, Hh in sign_shapes(nm): allp += [np.asarray(p) * S * 1.09 + [ox + .004, oy - .006] for p in P]
        paint_shape(c, poly(c, *allp), '#241c22', .016, .05, ang=70, spread=30, passes=1, op=.85)
        for key, P, Hh in sign_shapes(nm):
            m = poly(c, *[np.asarray(p) * S + [ox, oy] for p in P], holes=[np.asarray(p) * S + [ox, oy] for p in Hh]); base = tone[key]; G = np.broadcast_to(base, (c.n, c.n, 3)); G = mix(G, shade(base[None], .07)[0], .7 * sstep(-.02, .12, c.y - oy)); G = mix(G, shade(base[None], -.10, 1.1)[0], .8 * sstep(.02, -.13, c.y - oy)); paint_shape(c, m, G, .017, .05, ang=60, spread=28, op=.95, light=shade(base[None], .13)[0] if key != 'd' else None, dark=shade(base[None], -.17, 1.1)[0] if key != 'd' else None, lw=.0045); H += c.blur(m.astype(F), .003) * .002
    scr = sstep(.42, .7, c.noise(.07, 30, 3, 1.2)); c.use_ids(ids, wrap=False); dabs(c, '#5a463c', .02, .05, .010, A, 6, op=.8, where=scr, clip='cell', j=(.04, .006), h=.2)
    c.M += H; c.cav = 1 - .8 * sstep(.006, .0, c.sd / c.ppm); return c, dict(lo=.10)
