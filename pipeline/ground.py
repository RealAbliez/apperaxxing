"""Streets, pavements, parks, quays, water, bridges, markings, trees, street furniture, traffic.
Usage: ground.py DATA_DIR  -> DATA_DIR/ground.pkl"""
import sys, pickle, collections, multiprocessing.connection, numpy as np, shapely, shapely.ops
from shapely import STRtree, Point, LineString, Polygon, box
from viaduct import Viaduct
from geom import *
from buildings import zone

WATER_Z = 6.25; CUT_Z = 3.4; KERB = .115; W1 = (1, 1, 1)
WIDTH = dict(trunk=7.4, primary=7.2, secondary=7.2, tertiary=6.8, unclassified=5.8, residential=5.6, living_street=5, service=3.6, unknown=3.6, busway=6.5)
LEVEL = lambda r: max([q['value'] or 0 for q in (r['level_rules'] or [])], default=0)
FLAG = lambda r, f: any(f in (q['values'] or []) for q in (r['road_flags'] or []))


HASH = {}
def far(L, q, r, cell=20.):
    """True when no point already in list L lies within r of q (incremental grid hash)"""
    H, n = HASH.setdefault(id(L), (collections.defaultdict(list), [0]))
    while n[0] < len(L): p = L[n[0]]; H[int(p[0] // cell), int(p[1] // cell)].append(p[:2]); n[0] += 1
    a, b = int(q[0] // cell), int(q[1] // cell)
    return all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > r * r for i in (-1, 0, 1) for j in (-1, 0, 1) for p in H.get((a + i, b + j), ()))


def runs(l, inside=(), outside=(), step=1.5):
    """pieces of a line whose samples lie in every `inside` and no `outside` (prepared) polygon -- fast clipping"""
    c = np.asarray(shapely.segmentize(l, step).coords)[:, :2]; ok = np.ones(len(c), bool)
    for g in inside: ok &= shapely.contains_xy(g, c[:, 0], c[:, 1])
    for g in outside: ok &= ~shapely.contains_xy(g, c[:, 0], c[:, 1])
    e = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(int), [0]]))).reshape(-1, 2)
    return [LineString(c[a:b]) for a, b in e if b - a > 1]


def forkmap(jobs, n):
    """run closures in forked workers, longest first"""
    import multiprocessing as mp, time
    ctx = mp.get_context('fork'); res = {}; todo = list(range(len(jobs))); live = {}
    def run(i, c):
        t = time.time()
        try: r = jobs[i]()
        except Exception: import traceback; r = RuntimeError(traceback.format_exc())
        print(f'  section {i}: {time.time() - t:.0f}s', flush=True); c.send_bytes(pickle.dumps(r, 4))
    while todo or live:
        while todo and len(live) < n: i = todo.pop(0); a, b = ctx.Pipe(False); p = ctx.Process(target=run, args=(i, b)); p.start(); b.close(); live[i] = (p, a)
        for c in mp.connection.wait([a for _, a in live.values()]):
            i = next(k for k, (_, a) in live.items() if a is c); res[i] = pickle.loads(c.recv_bytes()); live.pop(i)[0].join()
            if isinstance(res[i], Exception): [p.terminate() for p, _ in live.values()]; raise res[i]
    return [res[i] for i in range(len(jobs))]


def main(d):
    P = pickle.load(open(d + '/local.pkl', 'rb')); D = P['D']; t = np.load(d + '/terrain.npz'); zf = Field(t['xs'], t['ys'], t['land'].astype(float)); zraw = Field(t['xs'], t['ys'], t['raw'].astype(float))
    AREA = box(-HX, -HY, HX, HY); U = shapely.union_all
    water = P['water'].intersection(AREA); ponds = [(r, r['geom'].intersection(AREA)) for r in D['water'] if polys(r['geom']) and r['geom'].area < 1500 and r['class'] in ('water', 'reflecting_pool', 'pond', 'swimming_pool', 'canal') and r['name'] is None and r['geom'].intersects(AREA)]
    PW = U([g for _, g in ponds]); B = U([r['geom'] for r in D['building'] if polys(r['geom']) and (r.get('level') or 0) >= 0 and r['class'] != 'roof']).intersection(AREA)
    via = Viaduct(D, zf, B); zlow_ = zf; zf = via.field()
    if via.ok:      # the lower street stops at the arch; its passage is part of the viaduct mesh
        D['segment'] = [x for r in D['segment'] for x in ([r] if r['subtype'] != 'road' or r['class'] not in ('residential', 'unclassified', 'service') or r['geom'].intersection(via.V).length < 4 else [dict(r, geom=l) for l in lines(r['geom'].difference(via.V)) if l.length > 2])]
    segs = [r for r in D['segment'] if r['subtype'] == 'road' and r['geom'].intersects(AREA) and not FLAG(r, 'is_tunnel') and not FLAG(r, 'is_indoor') and LEVEL(r) >= 0]
    veh = [r for r in segs if r['class'] in WIDTH]
    def width(r):
        w = [q['value'] for q in (r['width_rules'] or []) if q.get('value')]; return min(w[0], 16) if w else WIDTH[r['class']] * (.72 if r['class'] == 'service' and r.get('subclass') in ('alley', 'driveway') else 1)
    # ---- bridges
    bridges = []
    cand = [(r['name'], r['geom']) for r in D['infrastructure'] if r['subtype'] == 'bridge' and polys(r['geom']) and r['name'] not in ('Planetarium @Bristol',) and r['geom'].area > 60]
    cov = U([g for _, g in cand])
    for r in segs:
        if (FLAG(r, 'is_bridge') or LEVEL(r) == 1) and r['geom'].intersects(water.buffer(2)) and not r['geom'].intersects(cov): cand.append((r['name'], r['geom'].buffer(width(r) / 2 + 1 if r in veh else 1.7, cap_style=2)))
    wet = [k for k, (n, g) in enumerate(cand) if g.intersects(water) and g.area < 900]; done = set(); join = [c_ for k, c_ in enumerate(cand) if k not in wet]
    for k in wet:       # footbridges surveyed as several abutting pieces become one continuous deck
        if k in done: continue
        grp = {k}; done.add(k); grow = True
        while grow:
            new = {j for j in wet if j not in done and any(cand[j][1].distance(cand[i][1]) < 7 for i in grp)}; grp |= new; done |= new; grow = bool(new)
        join.append((next((cand[i][0] for i in sorted(grp) if cand[i][0]), None), cand[k][1] if len(grp) == 1 else U([cand[i][1] for i in grp]).buffer(3.6).buffer(-3.6)))
    cand = join
    for n, g in cand:
        for p in polys(g):
            if not p.intersects(AREA.buffer(-15)): continue
            m = np.asarray(p.minimum_rotated_rectangle.exterior.coords); a, b = m[1] - m[0], m[2] - m[1]; c = np.asarray(p.minimum_rotated_rectangle.centroid.coords[0])
            ls = [r['geom'].intersection(p) for r in segs if r['geom'].intersects(p)]; ls = [q for g_ in ls for q in lines(g_)]
            ax = a / np.hypot(*a) if np.hypot(*a) > np.hypot(*b) else b / np.hypot(*b); L = max(np.hypot(*a), np.hypot(*b))
            if ls:
                q = max(ls, key=lambda q: q.length); v = np.asarray(q.coords)[-1] - np.asarray(q.coords)[0]; v = v / (np.hypot(*v) + 1e-9)
                if abs(v @ ax) < .5: ax = np.array((-ax[1], ax[0])); L = min(np.hypot(*a), np.hypot(*b))
            e0, e1 = c - ax * (L / 2 + 1.5), c + ax * (L / 2 + 1.5); z0, z1 = zf([e0, e1]); over = p.intersection(water).area / p.area
            camber = {'Bristol Bridge': .9, "Pero's Bridge": 1.2}.get(n, .35 if L > 25 else .15)
            bridges.append(dict(name=n, poly=p, c=c, ax=ax, L=L, z0=z0, z1=z1, camber=camber, water=over))
    def deckf(b):
        def f(XY): s_ = np.clip(((np.atleast_2d(XY) - b['c']) @ b['ax']) / b['L'] + .5, 0, 1); return b['z0'] * (1 - s_) + b['z1'] * s_ + b['camber'] * 4 * s_ * (1 - s_)
        return f
    wb = [b for b in bridges if b['water'] > .15]; BP = U([b['poly'] for b in wb])
    # ---- plan-view layers
    big = box(-HX - 5, -HY - 5, HX + 5, HY + 5); dry = AREA.difference(water); Bb = B.buffer(.02)
    road = U([shapely.simplify(r['geom'], .1).buffer(width(r) / 2) for r in veh if r['class'] != 'service' and not (LEVEL(r) > 0 and r['geom'].intersects(water))])
    serv = U([shapely.simplify(r['geom'], .1).buffer(width(r) / 2) for r in veh if r['class'] == 'service'])
    road = road.buffer(3).buffer(-3).difference(B.buffer(1.0)).buffer(-.6).buffer(.6); serv = serv.buffer(1.5).buffer(-1.5).difference(B.buffer(.3)).difference(road)
    if via.ok: road = U([road.difference(via.V), via.line.buffer(4.6).difference(B.buffer(1.)).intersection(via.V)]).buffer(.02).buffer(-.02)
    park = U([r['geom'] for r in D['infrastructure'] if r['class'] in ('parking', 'parking_space') and polys(r['geom'])]).difference(U([B, road]))
    grass = U([r['geom'] for r in D['land_use'] if r['class'] in ('grass', 'garden', 'park', 'flowerbed', 'grave_yard', 'playground', 'meadow', 'allotments', 'pitch') and r['name'] not in ('Queen Square',)] + [r['geom'] for r in D['land'] if r['class'] in ('wood', 'scrub', 'grass', 'forest', 'shrubbery') and polys(r['geom']) and r['geom'].area < 1e5])
    plaza = U([r['geom'] for r in D['land_use'] if r['class'] in ('pedestrian', 'plaza')] + [r['geom'].buffer(2.6) for r in segs if r['class'] == 'pedestrian']); foot = U([r['geom'].buffer(1.15) for r in segs if r['class'] in ('footway', 'path', 'cycleway', 'track')])
    qs = [r['geom'] for r in D['land_use'] if r['name'] == 'Queen Square' and polys(r['geom'])]; qsq = U(qs); qpaths = U([r['geom'].buffer(1.9) for r in segs if r['class'] in ('footway', 'pedestrian', 'path') and r['geom'].intersects(qsq.buffer(-3))])
    road = road.intersection(dry); taken = U([road, B, PW]); serv = serv.intersection(dry).difference(taken); qg = qsq.difference(U([qpaths, taken])); qp = qsq.intersection(qpaths).difference(taken)
    taken = U([taken, serv, qsq]); fgrass = foot.intersection(grass); fp = foot.intersection(dry).difference(taken); plz = plaza.intersection(dry).difference(taken).difference(grass.difference(foot))
    taken2 = U([taken, fp, plz]); gr = U([grass.intersection(dry).difference(taken2), qg]); taken3 = U([taken2, gr]); pk = park.intersection(dry).difference(taken3); taken3 = U([taken3, pk]); rest = dry.difference(taken3)
    pave = rest.intersection(road.buffer(4.2)); rest = rest.difference(pave.buffer(.01))
    resid = U([r['geom'] for r in D['land_use'] if r['class'] == 'residential'] + [box(-1100, -1000, 420, -845)] + [r['geom'].buffer(9) for r in D['building'] if r['class'] in ('house', 'garage', 'terrace')])
    yard = rest.intersection(resid); rest = rest.difference(yard); setts_z = lambda g: g
    alleys = plz.intersection(box(120, 20, 400, 330)); plz = plz.difference(alleys)
    layers = [('Roads', 'asphalt', road, -KERB), ('Service roads', 'asphalt', serv, -.02), ('Car parks', 'asphalt', pk, -.02), ('Pavements', 'paving', U([pave, fp.difference(fgrass)]), 0.), ('Park paths', 'asphalt', fp.intersection(fgrass), 0.), ('Plazas', 'paving', plz, 0.),
              ('Old City lanes', 'setts', alleys, 0.), ('Grass', 'grass', gr, .03), ('Queen Square paths', 'gravel', qp, 0.), ('Back gardens', 'grass', yard, -.01), ('Yards', 'paving', rest, 0.)]
    out = {}
    rd = road.difference(BP); shapely.prepare(rd)
    major = [r for r in veh if r['class'] in ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential')]; oneway = lambda r: any((a.get('when') or {}).get('heading') == 'backward' and a['access_type'] == 'denied' for a in (r['access_restrictions'] or []))
    junc = [Point(p) for p, k in collections.Counter(tuple(np.round(c, 1)) for r in major for c in (r['geom'].coords[0], r['geom'].coords[-1])).items() if k > 2]; J = U([p.buffer(7.5) for p in junc]); xing = [r['geom'] for r in D['infrastructure'] if r['class'] == 'crossing' and r['geom'].geom_type == 'Point']; X = U([p.buffer(5) for p in xing]); JX = U([J, X] + ([via.mask] if via.ok else [])); rdi = rd.buffer(-1); shapely.prepare(rd)
    [shapely.prepare(g) for g in (JX, rdi)]
    cut = U([r['geom'] for r in D['water'] if r['name'] == 'New Cut' and polys(r['geom'])]).intersection(AREA); harb = water.difference(cut.buffer(.5))
    AREA10 = AREA.buffer(-10); AREA2 = AREA.buffer(-2); Bin2 = B.buffer(-.2); [shapely.prepare(g) for g in (AREA10, AREA2, Bin2)]; J_road85 = road.buffer(-.85); B4 = B.buffer(.4); [shapely.prepare(g) for g in (J_road85, B4, road, B, water, AREA)]
    # drape each layer over the terrain on a 10 m clip grid
    def grid(g, size):
        cells = []
        for p in polys(g):
            if p.area > 4000:
                for q in polys(shapely.make_valid(p)):
                    b = q.bounds; mx, my = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; hs = [box(b[0] - 1, b[1] - 1, mx, b[3] + 1), box(mx, b[1] - 1, b[2] + 1, b[3] + 1)] if b[2] - b[0] > b[3] - b[1] else [box(b[0] - 1, b[1] - 1, b[2] + 1, my), box(b[0] - 1, my, b[2] + 1, b[3] + 1)]
                    if max(b[2] - b[0], b[3] - b[1]) > size * 2:
                        for h in hs: cells.extend(grid(q.intersection(h), size))
                    else: cells.append(q)
            else: cells.append(p)
        res = []
        for p in cells:
            b = p.bounds; I = np.arange(np.floor(b[0] / size), np.floor(b[2] / size) + 1); J = np.arange(np.floor(b[1] / size), np.floor(b[3] / size) + 1)
            if len(I) * len(J) == 1: res.append(p); continue
            X, Y = np.meshgrid(I * size, J * size); C = shapely.box(X.ravel(), Y.ravel(), X.ravel() + size, Y.ravel() + size); k = shapely.intersects(p, C); shapely.prepare(p)
            res.extend([q for g_ in shapely.intersection(p, C[k]) for q in polys(g_)])
        return res
    def s_layers(part):
        out = {}
        for name, mat, g, dz in layers[part::2]:
            mb = MB(); g = shapely.set_precision(g.simplify(.04), .002)
            turn = name in ('Pavements', 'Old City lanes'); vt = STRtree([r['geom'] for r in veh])
            for q, zq in [(q, h_) for g_, h_ in via.split(g) for q in grid(g_, 10. if name != 'Roads' else 5.)]:
                a = 0.
                if turn:        # flags and setts are laid along the street they belong to
                    j = vt.query_nearest(q.representative_point(), max_distance=25)
                    if len(j): l = veh[j[0]]['geom']; s_ = l.project(q.representative_point()); u, w = np.asarray(l.interpolate(max(0, s_ - 2)).coords[0]), np.asarray(l.interpolate(min(l.length, s_ + 2)).coords[0]); a = np.radians(np.round(np.degrees(np.arctan2(*(w - u)[::-1])) / 3) * 3)
                mb.poly(q, lambda XY: zq(XY) + dz, mat, uvrot=a)
            out[name] = mb.data(); print(name, int(g.area), len(mb.sizes), flush=True)
        return out
    # ---- kerbs
    def s_kerbs():
        out = {}
        mb = MB(); rk = np.random.default_rng(12)
        for p in polys(road):
            for ring in [p.exterior] + list(p.interiors):
                c = np.asarray(shapely.segmentize(ring.simplify(.05), 1.22).coords); c = c if shapely.is_ccw(ring) == (ring is p.exterior) else c[::-1]; z = zf(c)
                n = np.zeros_like(c); dv = np.diff(c, axis=0); dv /= np.linalg.norm(dv, axis=1)[:, None] + 1e-9; nn = np.column_stack([dv[:, 1], -dv[:, 0]]); n[:-1] += nn; n[1:] += nn; n[0] = n[-1] = nn[0] + nn[-1]; n /= np.maximum(np.linalg.norm(n, axis=1), .7)[:, None]
                edge = shapely.contains_xy(AREA.buffer(-.5), c[:, 0], c[:, 1]) & ~shapely.contains_xy(water.buffer(.6), c[:, 0], c[:, 1]) & ~(shapely.contains_xy(via.mask, c[:, 0], c[:, 1]) if via.ok else False); o_ = c + n * .16
                for i in range(len(c) - 1):
                    if not (edge[i] and edge[i + 1]): continue
                    face = tuple(np.array((.70, .67, .63)) * np.clip(rk.normal(1, .13), .68, 1.35)); a, b = c[i], c[i + 1]; mb.face([(b[0], b[1], z[i + 1] - KERB - .03), (a[0], a[1], z[i] - KERB - .03), (a[0], a[1], z[i] + .012), (b[0], b[1], z[i + 1] + .012)], 'concrete', face)
                    mb.face([(b[0], b[1], z[i + 1] + .012), (a[0], a[1], z[i] + .012), (*o_[i], z[i] + .012), (*o_[i + 1], z[i + 1] + .012)], 'concrete', face)
        out['Kerbs'] = mb.data(); print('kerbs', len(mb.sizes), flush=True)
        return out
    # ---- road markings
    def s_markings():
        out = {}
        mb = MB()
        def strip(ls, w, mat, dz=.020, deck=None, tint=(1, 1, 1)):
            for l in ls:
                c = np.asarray(shapely.segmentize(l, 4.).coords)[:, :2]; dv = np.gradient(c, axis=0); dv /= np.linalg.norm(dv, axis=1)[:, None] + 1e-9; n = np.column_stack([-dv[:, 1], dv[:, 0]]) * w / 2; f = deck or zf; a, b = c + n, c - n; za, zb = f(a) - KERB + dz, f(b) - KERB + dz
                for i in range(len(c) - 1): mb.face([(*b[i], zb[i]), (*b[i + 1], zb[i + 1]), (*a[i + 1], za[i + 1]), (*a[i], za[i])], mat, tint)
        def dash(l, on, off): return [shapely.ops.substring(l, s_, min(s_ + on, l.length)) for s_ in np.arange(off / 2, l.length - on * .6, on + off)]
        for r in major:
            for l in runs(r['geom'], [rdi], [JX]):
                if l.length > 7 and (not oneway(r) or r['class'] in ('trunk', 'primary')): strip(dash(l, 2 if r['class'] in ('residential', 'unclassified') else 4, 4 if r['class'] in ('residential', 'unclassified') else 2), .1, 'white_paint')
        for off in (.28, .50):
            inner = rd.buffer(-off); 
            for p in polys(inner):
                for ring in [p.exterior] + list(p.interiors):
                    for l in runs(ring, [AREA2], [JX]):
                        if l.length > 3: strip([l.simplify(.05)], .075, 'yellow_paint')
        TR = STRtree([r['geom'] for r in major]); nz = 0
        for r in [q for q in D['infrastructure'] if q['class'] == 'crossing' and q['geom'].geom_type == 'Point']:
            j = TR.query_nearest(r['geom'], max_distance=3)
            if not len(j) or not rd.contains(r['geom']): continue
            w = major[j[0]]; l = w['geom']; s_ = l.project(r['geom']); a, b = np.asarray(l.interpolate(max(0, s_ - 1)).coords[0]), np.asarray(l.interpolate(min(l.length, s_ + 1)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array((-u[1], u[0])); c = np.asarray(r['geom'].coords[0]); W_ = width(w); zebra = 'zebra' in str(r['tags']).lower() or 'marked' in str(r['tags']) and 'signal' not in str(r['tags'])
            if zebra:
                for k in np.arange(-W_ / 2 + .5, W_ / 2 - .2, 1.0): strip([q for q in [LineString([c + n * k - u * 1.4, c + n * k + u * 1.4])] if rd.contains(q)], .5, 'white_paint'); nz += 1
            for sg in (-1, 1):
                for k in np.arange(-W_ / 2 + .3, W_ / 2 - .2, .5): strip([q for q in [LineString([c + n * k + u * sg * 1.7 - u * .05, c + n * k + u * sg * 1.7 + u * .05])] if rd.contains(q)], .1, 'white_paint')
                strip([q for q in [LineString([c + n * (-W_ / 2 + .4) + u * sg * 3, c + n * (W_ / 2 - .4) + u * sg * 3])] if rd.contains(q)], .25, 'white_paint')
                # blister paving either side; Belisha beacons and zig-zags at zebras
                q = c + n * sg * (W_ / 2 + .80); bl = Polygon([q + u * a_ * 1.2 + n * b_ * .6 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                if not B4.intersects(bl) and not water.intersects(bl) and not road.contains(bl.centroid): bl = shapely.orient_polygons(bl.difference(road)); mb.poly(bl, lambda XY: zf(XY) + .016, 'tactile', (1, 1, 1) if zebra else (1.05, .52, .42), uvrot=float(np.arctan2(u[1], u[0])))
                if zebra:
                    p_ = c + n * sg * (W_ / 2 + .55) + u * sg * 1.7; z_ = float(zf([p_])[0])
                    if not B4.contains(Point(*p_)):
                        for k in range(7): mb.lathe(p_, [(.045, z_ + k * .35), (.045, z_ + k * .35 + .35)], 'paint', (.92, .92, .90) if k % 2 else (.03, .03, .03), 10, cap=False)
                        mb.lathe(p_, [(.05, z_ + 2.45), (.13, z_ + 2.52), (.16, z_ + 2.62), (.13, z_ + 2.72), (0, z_ + 2.78)], 'lamp', (1., .55, .08), 12)
                    for off in (-W_ / 2 + .5, 0, W_ / 2 - .5):
                        z = [c + n * (off + (.17 if i % 2 else -.17)) + u * sg * (3.4 + 2. * i) for i in range(8)]
                        if all(rd.contains(Point(*p)) for p in z): strip([LineString(z)], .10, 'white_paint')
        # give-way and stop lines where a street meets a more important one
        from matplotlib.textpath import TextPath
        rank = dict(trunk=5, primary=4, secondary=3, tertiary=2, unclassified=1, residential=0); node = collections.defaultdict(list); sigs = [r['geom'] for r in D['infrastructure'] if r['class'] == 'traffic_signals' and r['geom'].geom_type == 'Point']; SG = STRtree(sigs); ng = 0
        def ribbon(p0, p1, w, mat='white_paint'):
            l = LineString([p0, p1]); rd.contains(l) and strip([l], w, mat)
        def words(txt, p, u, h=1.7, mat='white_paint'):     # road lettering, stretched for the driver approaching along u
            t = TextPath((0, 0), txt, size=1.); R = [Polygon(q) for q in t.to_polygons() if len(q) > 3]; g = None
            for q in sorted(R, key=lambda q: -q.area): q = q.buffer(0); g = q if g is None else g.symmetric_difference(q)
            b = g.bounds; k = h / (b[3] - b[1]); wd = min(2.6, (b[2] - b[0]) * k * .42); kx = wd / (b[2] - b[0]); rt = np.array((u[1], -u[0]))
            g = shapely.transform(g, lambda XY: p + (XY[:, :1] - (b[0] + b[2]) / 2) * kx * rt + (XY[:, 1:] - b[1]) * k * u)
            if rd.contains(g): [mb.poly(shapely.orient_polygons(q), lambda XY: zf(XY) - KERB + .020, mat) for q in polys(g)]
        for r in major:
            for e_ in (0, -1): node[tuple(np.round(r['geom'].coords[e_], 1))].append((r, e_))
        rw = np.random.default_rng(8)
        for P_, S_ in node.items():
            for r, e_ in S_:
                oth = [q for q, _ in S_ if rank[q['class']] > rank[r['class']]]
                if len(oth) < 2 or r['geom'].length < 16: continue
                l = r['geom']; d0 = max(width(q) for q in oth) / 2 + .6; at = lambda s_: np.asarray(l.interpolate(s_ if e_ == 0 else l.length - s_).coords[0]); p = at(d0); u = p - at(d0 + 3.); u /= np.hypot(*u) + 1e-9; n = np.array((-u[1], u[0])); hw = width(r) / 2; one = oneway(r)
                sig = len(SG.query(Point(*p).buffer(16), predicate='intersects')) > 0; ng += 1; lo = -hw + .55 if one else .12
                if one and e_ == 0: continue
                if sig: ribbon(p - u * 1.2 + n * lo, p - u * 1.2 + n * (hw - .55), .30)
                else:
                    for row in (0, .42): [ribbon(p - u * row + n * k, p - u * row + n * min(k + .6, hw - .5), .20) for k in np.arange(lo, hw - .7, .9)]
                    m_ = n * ((lo + hw - .5) / 2); T_ = [p - u * 3. + m_ + n * .55, p - u * 3. + m_ - n * .55, p - u * 6.2 + m_]; [ribbon(T_[i], T_[(i + 1) % 3], .13) for i in range(3)]
                if rw.random() < .22: words('KEEP CLEAR' if sig else 'SLOW', p - u * 11.5 + n * (0 if one else hw / 2 - .1), u)
        for r in [q for q in D['infrastructure'] if q['class'] == 'bus_stop' and q['geom'].geom_type == 'Point']:     # bus cages
            j = TR.query_nearest(r['geom'], max_distance=9)
            if not len(j): continue
            w = major[j[0]]; l = w['geom']; s_ = l.project(r['geom']); a, b = np.asarray(l.interpolate(max(0, s_ - 2)).coords[0]), np.asarray(l.interpolate(min(l.length, s_ + 2)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); c = np.asarray(l.interpolate(s_).coords[0]); n = np.array((-u[1], u[0])); side = np.sign((np.asarray(r['geom'].coords[0]) - c) @ n) or 1.; u, n = (u, n) if side > 0 else (-u, -n); hw = width(w) / 2; q = c + n * (hw - 1.65)
            for sd in (-1.25, 1.25): [ribbon(q + n * sd + u * k, q + n * sd + u * (k + 1.), .12, 'yellow_paint') for k in np.arange(-9, 6, 2.)]
            for k in (-9, 6): ribbon(q - n * 1.25 + u * k, q + n * 1.25 + u * k, .12, 'yellow_paint')
            words('BUS STOP', q - u * 5.5, u, 1.6, 'yellow_paint')
        for p in polys(pk.buffer(-.4)):      # parking bays
            if p.area < 160: continue
            m = np.asarray(p.minimum_rotated_rectangle.exterior.coords); a, b = m[1] - m[0], m[2] - m[1]; a, b = (a, b) if np.hypot(*a) > np.hypot(*b) else (b, a); La, Lb = np.hypot(*a), np.hypot(*b); ua, ub = a / La, b / Lb; o_ = np.asarray(p.minimum_rotated_rectangle.centroid.coords[0]) - a / 2 - b / 2; shapely.prepare(p)
            rows_ = [(0., 1)] + [(k, 0) for k in np.arange(15.8, Lb - 4, 15.8)]
            for r0, single in rows_:
                for x in np.arange(.6, La - .5, 2.45):
                    for y0, y1 in (((r0, r0 + 4.8),) if single else ((r0 - 4.8, r0), (r0, r0 + 4.8))):
                        l = LineString([o_ + ua * x + ub * y0, o_ + ua * x + ub * y1])
                        if p.contains(l):
                            c_ = np.asarray(l.coords); n_ = ua * .045; mb.face([(*q, float(zq)) for q, zq in zip((c_[0] - n_, c_[0] + n_, c_[1] + n_, c_[1] - n_), zf(np.array((c_[0] - n_, c_[0] + n_, c_[1] + n_, c_[1] - n_))) + .012)] if ua[0] * ub[1] - ua[1] * ub[0] > 0 else [(*q, float(zq)) for q, zq in zip((c_[0] + n_, c_[0] - n_, c_[1] - n_, c_[1] + n_), zf(np.array((c_[0] + n_, c_[0] - n_, c_[1] - n_, c_[1] + n_))) + .012)], 'white_paint')
        # repairs: trench reinstatements and square patches, slightly darker or lighter than the original surface; grime along the kerb
        for r in veh:
            l = r['geom']; hw = width(r) / 2
            for s_ in np.arange(rw.uniform(2, 14), l.length - 3, rw.uniform(9, 22)):
                a, b = np.asarray(l.interpolate(s_).coords[0]), np.asarray(l.interpolate(min(l.length, s_ + 1.)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array((-u[1], u[0])); k = rw.random(); tn = (float(rw.choice([.55, .66, .75, 1.28, 1.45])),) * 3; o_ = rw.uniform(-hw + .9, max(-hw + 1., hw - .9))
                if k < .45: q = [LineString([a + n * o_, a + n * o_ + u * rw.uniform(3, 14)])]; w_ = rw.uniform(.45, .9)
                elif k < .65: q = [LineString([a - n * (hw - .05), a + n * (hw - .05)])]; w_ = rw.uniform(.45, .8)
                else: q = [LineString([a + n * o_, a + n * o_ + u * rw.uniform(.8, 2.6)])]; w_ = rw.uniform(.8, 1.7)
                q = [x for x in q if rd.contains(x.buffer(w_ / 2, cap_style=2))]
                if q:
                    strip(q, w_, 'asphalt', .012, None, tn); g = q[0].buffer(w_ / 2, cap_style=2).exterior; strip([LineString(e2) for e2 in zip(g.coords[:-1], g.coords[1:])], .035, 'rubber', .014)
        for p in polys(rd.buffer(-.13)):
            for ring in [p.exterior] + list(p.interiors): strip([x.simplify(.05) for x in runs(ring, [AREA2], []) if x.length > 2], .24, 'asphalt', .008, None, (.60, .57, .52))
        out['Road markings'] = mb.data(); print('markings', len(mb.sizes), nz, ng, flush=True)
        # cast-iron covers and gully grates, draped to the surface
        mb = MB(); IR = (2.6, 2.4, 2.2); taken_ = []
        def plate(c, u, w, h, lift, mat='metal_dark', tn=IR):
            n = np.array((-u[1], u[0])); P_ = [c + u * a_ * w / 2 + n * b_ * h / 2 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; z = zf(np.array(P_)) + lift; mb.face([(*p, zz) for p, zz in zip(P_, z)], mat, tn)
        def round_(c, r_, lift, tn, mat='metal_dark', seg=20): P_ = np.array([c + r_ * np.array((np.cos(t), np.sin(t))) for t in np.arange(seg) * 2 * np.pi / seg]); mb.face([(*p, zz) for p, zz in zip(P_, zf(P_) + lift)], mat, tn)
        for p in polys(rd):
            for ring in [p.exterior] + list(p.interiors):
                for s_ in np.arange(rw.uniform(3, 20), ring.length, 21.):
                    a, b = np.asarray(ring.interpolate(s_).coords[0]), np.asarray(ring.interpolate(min(s_ + .4, ring.length)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); c = a + np.array((-u[1], u[0])) * .27
                    if not rd.contains(Point(*c)): c = a - np.array((-u[1], u[0])) * .27
                    if not AREA2.contains(Point(*c)) or not rd.contains(Point(*c)): continue
                    plate(c, u, .50, .46, -KERB + .024, tn=(1.6, 1.5, 1.4)); plate(c, u, .42, .38, -KERB + .027, 'rubber', W1); [plate(c + u * k, u, .028, .38, -KERB + .031, tn=(3.2, 3., 2.8)) for k in np.linspace(-.18, .18, 7)]; plate(c, u, .42, .03, -KERB + .031, tn=(3.2, 3., 2.8))
        for r in veh:
            l = r['geom']; hw = width(r) / 2
            for s_ in np.arange(rw.uniform(4, 25), l.length, 29.):
                a, b = np.asarray(l.interpolate(s_).coords[0]), np.asarray(l.interpolate(min(l.length, s_ + 1.)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array((-u[1], u[0])); c = a + n * rw.uniform(-hw * .55, hw * .55)
                if rd.contains(Point(*c).buffer(.5)):
                    if rw.random() < .6: round_(c, .40, -KERB + .022, (.45, .45, .45), 'asphalt'); round_(c, .345, -KERB + .025, (1.5, 1.4, 1.3)); round_(c, .30, -KERB + .028, IR); [plate(c + u * i * .13 + n * j * .13, u, .07, .07, -KERB + .032, tn=(3.8, 3.5, 3.2)) for i in (-1, 0, 1) for j in (-1, 0, 1)]
                    else: plate(c, u, .82, .66, -KERB + .022, 'asphalt', (.45, .45, .45)); plate(c, u, .70, .54, -KERB + .025, tn=(1.5, 1.4, 1.3)); [plate(c + u * i * .17, u, .30 / 2 + .16, .48, -KERB + .028, tn=IR) for i in (-1, 1)]; [plate(c + u * i * .11 + n * j * .11, u, .05, .05, -KERB + .032, tn=(3.8, 3.5, 3.2)) for i in (-2, -1, 1, 2) for j in (-1, 0, 1)]
                for sg in (-1, 1):
                    c = a + n * sg * (hw + rw.uniform(.6, 1.7)) + u * rw.uniform(0, 9)
                    if AREA2.contains(Point(*c)) and not B4.contains(Point(*c)) and not road.contains(Point(*c)) and not water.contains(Point(*c)): w_ = float(rw.choice([.30, .45, .62])); plate(c, u, w_ + .06, .46, .014, tn=(1.4, 1.3, 1.2)); plate(c, u, w_, .40, .018, *((('metal_dark', IR)) if rw.random() < .6 else ('concrete', (.75, .74, .72))))
        out['Covers and gully grates'] = mb.data(); print('ironwork', len(mb.sizes), flush=True)
        return out
    # ---- water + quay walls
    def s_waterside():
        out = {}
        mb = MB()
        for q in grid(harb, 60.): mb.poly(q, WATER_Z, 'water')
        out['Floating Harbour water'] = mb.data(); mb = MB()
        for q in grid(cut, 60.): mb.poly(q, CUT_Z, 'water', (1.7, 1.25, .8))
        out['New Cut water'] = mb.data(); mb = MB()
        for q in grid(cut.buffer(6).intersection(AREA), 5.): mb.poly(q, lambda XY: np.where(shapely.contains_xy(cut, XY[:, 0], XY[:, 1]), np.minimum(zraw(XY), zf(XY)), zf(XY) - .25), 'mud')
        out['New Cut banks'] = mb.data(); mb = MB()
        for r, g in ponds:
            g = g.difference(BP)
            for p in polys(g):
                c = np.asarray(p.exterior.coords)[:, :2]; zz = float(np.median(zf(c)))
                if r['geom'].bounds[0] > -680 and r['geom'].bounds[2] < -600: 
                    for q in grid(p, 6): mb.poly(q, lambda XY: zf(XY) - .08, 'water')
                else: mb.poly(p, zz - .06, 'water'); mb.poly(p, zz - .5, 'concrete')
                rim = p.exterior.buffer(.45).difference(p); hill_ = r['geom'].bounds[0] > -680 and r['geom'].bounds[2] < -600; [mb.poly(q, lambda XY: zf(XY) + (.03 if hill_ else .1), 'rubble' if hill_ else 'concrete', (.55, .55, .50) if hill_ else (1, 1, 1)) for q in grid(rim, 6)]
        out['Ponds and pools'] = mb.data(); mb = MB(); rails = MB()
        for p in polys(harb):
            for ring in [p.exterior] + list(p.interiors):
                c = np.asarray(shapely.segmentize(ring.simplify(.1), 5.).coords); c = c if shapely.is_ccw(ring) == (ring is p.exterior) else c[::-1]; z = zf(c); dv = np.diff(c, axis=0); L = np.linalg.norm(dv, axis=1); dv /= L[:, None] + 1e-9; nn = np.column_stack([dv[:, 1], -dv[:, 0]]); n = np.zeros_like(c); n[:-1] += nn; n[1:] += nn; n[0] = n[-1] = nn[0] + nn[-1]; n /= np.maximum(np.linalg.norm(n, axis=1), .7)[:, None]
                ok = shapely.contains_xy(AREA.buffer(-1), c[:, 0], c[:, 1]); acc = 0.; Bin = shapely.contains_xy(B, *(c + n * .5).T); br = shapely.contains_xy(BP, c[:, 0], c[:, 1])
                for i in range(len(c) - 1):
                    u0 = acc; acc += L[i]
                    if not (ok[i] and ok[i + 1]) or L[i] < .02: continue
                    a, b, o0, o1 = c[i], c[i + 1], c[i] + n[i] * .55, c[i + 1] + n[i + 1] * .55; za, zb = z[i] + .10, z[i + 1] + .10
                    mb.face([(*b, 4.), (*a, 4.), (*a, za), (*b, zb)], 'quay', (1, 1, 1), [(acc, 4), (u0, 4), (u0, za), (acc, zb)])
                    if Bin[i] or br[i]: continue
                    mb.face([(*b, zb), (*a, za), (*o0, za), (*o1, zb)], 'ashlar', (.72, .72, .72)); mb.face([(*o0, za - .2), (*o1, zb - .2), (*o1, zb), (*o0, za)], 'ashlar', (.72, .72, .72))
                    if int(acc // 24) != int(u0 // 24):  # ladders
                        q = (a + b) / 2 - n[i] * .08
                        for s_ in (-.2, .2): e = q + dv[i] * s_; rails.tube([(*e, 5.8), (*e, za + .02)], .025, 'metal_dark')
                        for h in np.arange(6.1, za, .3): rails.tube([(*(q - dv[i] * .2), h), (*(q + dv[i] * .2), h)], .014, 'metal_dark', seg=4)
        out['Quay walls'] = mb.data()
        # railings along Bordeaux Quay / Narrow Quay style edges: posts + chain-like rails, on edges beside pedestrian plazas
        out['Quay ladders'] = rails.data()
        return out
    # ---- bridges
    def s_bridges_():
        out = {}
        names = []
        for bi, b in enumerate(bridges):
            if b['name'] == "Pero's Bridge": names.append(b); continue
            m = MB(); f = deckf(b); p = shapely.orient_polygons(b['poly'].simplify(.1).intersection(AREA)); p = max(polys(p), key=lambda q: q.area, default=None)
            if p is None: continue
            if b['water'] <= .15 and not any(LEVEL(r) > 0 and r['geom'].intersects(p.buffer(-1)) for r in segs): continue
            vr = U([r['geom'].buffer(width(r) / 2) for r in veh if r['geom'].intersects(p)]).intersection(p.buffer(-.6)); wk = p.difference(vr); foot_ = vr.area < p.area * .25
            for q in grid(vr, 4.): m.poly(q, lambda XY: f(XY) - KERB, 'asphalt')
            for q in grid(wk, 4.): m.poly(q, f, 'timber' if foot_ else 'paving')
            dp = .55 if foot_ else 1.0
            for q in grid(p, 6.): m.poly(q, lambda XY: f(XY) - dp, 'concrete', flip=True)
            for q in polys(vr):
                for k in [q.exterior] + list(q.interiors):
                    c = np.asarray(shapely.segmentize(k, 4).coords)[:, :2]; z = f(c); c, z = (c, z) if shapely.is_ccw(k) == (k is q.exterior) else (c[::-1], z[::-1])
                    for i in range(len(c) - 1): m.face([(*c[i + 1], z[i + 1] - KERB), (*c[i], z[i] - KERB), (*c[i], z[i]), (*c[i + 1], z[i + 1])], 'concrete')
            c = np.asarray(shapely.segmentize(p.exterior, 2.5).coords)[:, :2]; z = f(c); stone = b['name'] in ('Bristol Bridge', "Saint Philip's Bridge")
            for i in range(len(c) - 1):
                a, e = c[i], c[i + 1]; v = e - a; l = np.hypot(*v)
                if l < .05: continue
                v = v / l; side = abs(v @ b['ax']) > .75
                m.face([(*a, z[i] - dp), (*e, z[i + 1] - dp), (*e, z[i + 1] + .1), (*a, z[i] + .1)], 'ashlar' if stone else 'paint', (1, 1, 1) if stone else (.18, .27, .22))
                if side:
                    inn = np.array((-v[1], v[0])) * .12; A_, E_ = a + inn, e + inn
                    if stone or b['name'] == 'Bristol Bridge':
                        m.box((A_ + E_) / 2, v, min(z[i], z[i + 1]), max(z[i], z[i + 1]) + 1.0, l, .3, 'ashlar'); m.box((A_ + E_) / 2, v, max(z[i], z[i + 1]) + 1.0, max(z[i], z[i + 1]) + 1.14, l, .42, 'ashlar')
                    else:
                        for h, r_ in ((1.1, .035), (.15, .02)): m.tube([(*A_, z[i] + h), (*E_, z[i + 1] + h)], r_, 'paint', (.75, .75, .73))
                        m.box(A_, v, z[i], z[i] + 1.12, .06, .06, 'paint', (.75, .75, .73))
                        for s_ in np.arange(.14, l, .14): q = A_ + v * s_; zq = z[i] + (z[i + 1] - z[i]) * s_ / l; m.box(q, v, zq + .15, zq + 1.1, .016, .016, 'paint', (.75, .75, .73))
            if b['water'] > .15 and b['L'] > 28 and not foot_:
                pr = np.array((-b['ax'][1], b['ax'][0])); ww = p.area / b['L']
                for s_ in ((-.18, .18) if b['L'] < 70 else (-.3, -.1, .1, .3)): q = b['c'] + b['ax'] * b['L'] * s_; zz = f(q)[0]; m.box(q, pr, 2., zz - dp + .02, ww * .92, 2.2, 'quay' if stone else 'concrete')
            if b['name'] == 'Gaol Ferry Bridge':
                pr = np.array((-b['ax'][1], b['ax'][0])); hL = b['L'] / 2 - 8
                for sg in (-1, 1):
                    for w in (-1.5, 1.5): q = b['c'] + b['ax'] * hL * sg + pr * w; m.box(q, b['ax'], 6, 17.5, .5, .4, 'paint', (.25, .38, .3))
                    m.box(b['c'] + b['ax'] * hL * sg, pr, 16.4, 16.9, 3.4, .35, 'paint', (.25, .38, .3))
                for w in (-1.5, 1.5):
                    x = np.linspace(-1, 1, 33); pts = [(*(b['c'] + b['ax'] * hL * s_ + pr * w), 17.2 - (1 - s_ * s_) * 5.4) for s_ in x]; m.tube(pts, .05, 'metal_dark')
                    for q in pts[1:-1]: m.tube([q, (q[0], q[1], f([q[:2]])[0] + .1)], .015, 'metal_dark', seg=4)
            out['Bridge: ' + (b['name'] or f'unnamed {bi}')] = m.data()
        if via.ok: out['Bridge: Park Street viaduct'] = via.mesh()
        return out
    # ---- point features
    def s_features():
        out = {}
        inst = collections.defaultdict(list); zof = lambda x, y: float(zf([[x, y]])[0]); rng = np.random.default_rng(7)
        allroads = STRtree([r['geom'] for r in veh])
        def facing(p):  # angle pointing at nearest carriageway
            j = allroads.query_nearest(p, max_distance=40)
            if not len(j): return float(rng.uniform(0, 6.28))
            q = np.asarray(shapely.shortest_line(p, veh[j[0]]['geom']).coords); v = q[1] - q[0]; return float(np.arctan2(v[1], v[0]))
        M = dict(bench='bench', waste_basket='bin', bollard='bollard', street_lamp='lamp', traffic_signals='signal', bus_stop='shelter', bicycle_parking='bikes', post_box='postbox', fire_hydrant=None, information='infoboard', atm=None)
        lamps = []
        for r in D['infrastructure']:
            k = M.get(r['class']); g = r['geom']
            if not k or not AREA.contains(g): continue
            c = g.representative_point(); 
            if k == 'infoboard' and rng.random() < .5: continue
            if water.contains(c) or (k not in ('bikes',) and B.contains(c)): continue
            if road.contains(c) and k not in ('bollard',):
                j = allroads.query_nearest(c)[0]; l = veh[j]['geom']; q = np.asarray(l.interpolate(l.project(c)).coords[0]); v = np.array(c.coords[0]) - q; v = v / np.hypot(*v) if np.hypot(*v) > .3 else (lambda a, b_: np.array((-(b_ - a)[1], (b_ - a)[0])) / (np.hypot(*(b_ - a)) + 1e-9))(q, np.asarray(l.interpolate(l.project(c) + 1.).coords[0]))
                c = Point(*(q + v * (width(veh[j]) / 2 + .6)))
                if B.contains(c): continue
            inst[k].append((c.x, c.y, zof(c.x, c.y), facing(c), 1.));
            if k == 'lamp': lamps.append((c.x, c.y))
        # fill unmapped streets with lamp columns at ~28 m
        for r in major:
            if r['geom'].length < 14: continue
            for i, s_ in enumerate(np.arange(8, r['geom'].length, 28.)):
                a = np.asarray(r['geom'].interpolate(s_).coords[0]); b_ = np.asarray(r['geom'].interpolate(min(s_ + .5, r['geom'].length)).coords[0]) if s_ + .5 < r['geom'].length else a + (a - np.asarray(r['geom'].interpolate(s_ - .5).coords[0])); u = (b_ - a) / (np.hypot(*(b_ - a)) + 1e-9); n = np.array((-u[1], u[0])) * (1 if i % 2 else -1); q = a + n * (width(r) / 2 + .55); pt = Point(*q)
                if AREA.contains(pt) and not road.contains(pt) and not B4.contains(pt) and not water.contains(pt) and far(lamps, q, 17): lamps.append(tuple(q)); inst['lamp'].append((*q, zof(*q), float(np.arctan2(-n[1], -n[0])), 1.))
        # squares, quays and park walks
        for r in D['segment']:
            if r['subtype'] != 'road' or r['class'] not in ('pedestrian', 'footway', 'path', 'cycleway', 'living_street') or LEVEL(r) or r['geom'].length < 12 or not r['geom'].intersects(AREA10): continue
            for s_ in np.arange(6, r['geom'].length - 1, 9.):
                a = np.asarray(r['geom'].interpolate(s_).coords[0]); b_ = np.asarray(r['geom'].interpolate(s_ + .5).coords[0]); u = (b_ - a) / (np.hypot(*(b_ - a)) + 1e-9); n = np.array((-u[1], u[0])); q = a + n * 1.7; pt = Point(*q)
                if AREA10.contains(pt) and far(lamps, q, 25) and not road.contains(pt) and not water.contains(pt) and B.distance(pt) > 1.2: lamps.append(tuple(q)); inst['lamp'].append((*q, zof(*q), float(np.arctan2(-n[1], -n[0])), 1.))
        # trees: surveyed positions, then woodland / garden infill
        tr = []; NO = U([B.buffer(1.0), water, road])
        for r in D['land']:
            if r['class'] == 'tree' and AREA.contains(r['geom']): p = r['geom']; tg = str(r['tags']).lower(); v = 3 if 'needle' in tg or 'evergreen' in tg or 'taxus' in tg else int(rng.integers(0, 3)); tr.append((p.x, p.y, v, rng.uniform(.75, 1.15)))
            elif r['class'] == 'tree_row':
                for l in lines(r['geom']):
                    for s_ in np.arange(0, l.length, 8.): p = l.interpolate(s_); AREA.contains(p) and tr.append((p.x, p.y, int(rng.integers(0, 3)), rng.uniform(.75, 1.05)))
        T0 = list(tr)
        qs = next(r['geom'] for r in D['land_use'] if r['name'] == 'Queen Square' and r['class'] == 'park')   # the square's perimeter avenue of London planes
        near = qs.buffer(30); rq, bq = road.intersection(near).buffer(1.), B.intersection(near).buffer(2.); shapely.prepare(rq); shapely.prepare(bq)
        for inset in (7.5, 16.):
            l = qs.minimum_rotated_rectangle.buffer(-inset, join_style=2).exterior
            for s_ in np.arange(0 if inset < 10 else 5.5, l.length, 11.):
                p = l.interpolate(s_)
                if not rq.contains(p) and not bq.contains(p) and far(tr, (p.x, p.y), 5.): tr.append((p.x + rng.normal(0, .3), p.y + rng.normal(0, .3), int(rng.integers(0, 2)), rng.uniform(.8, 1.05)))
        def scatter(g, sp, lo, hi, prob=1.):
            for p in polys(g):
                b = p.bounds; shapely.prepare(p); nx_, ny = int((b[2] - b[0]) / sp) + 1, int((b[3] - b[1]) / sp) + 1; q = np.stack(np.meshgrid(np.arange(nx_), np.arange(ny)), -1).reshape(-1, 2) * sp + b[:2] + rng.uniform(0, sp * .9, (nx_ * ny, 2)); q = q[shapely.contains_xy(p, q[:, 0], q[:, 1]) & (rng.random(len(q)) < prob)]
                for x, y in q:
                    if far(tr, (x, y), sp * .6): tr.append((x, y, int(rng.integers(0, 3)), rng.uniform(lo, hi)))
        wood = U([r['geom'] for r in D['land'] if r['class'] in ('wood', 'forest') and polys(r['geom']) and r['geom'].area < 1e5]); scatter(wood.difference(NO).intersection(AREA), 6.5, .6, 1.05)
        scatter(yard.difference(NO).buffer(-1.5), 11, .25, .55, .45); hill = U([r['geom'] for r in D['land_use'] if r['name'] and 'Brandon Hill' in r['name']]); scatter(hill.intersection(gr).difference(NO), 15, .55, 1., .45); cpark = U([r['geom'] for r in D['land_use'] if r['name'] == 'Castle Park' and r['class'] == 'park']); scatter(cpark.intersection(gr).difference(NO).buffer(-2.), 17, .6, 1., .32)
        for x, y, v, s_ in tr: inst[f'tree{v}'].append((x, y, zof(x, y) - .05, float(rng.uniform(0, 6.28)), s_))
        scatter_sh = [r['geom'] for r in D['land'] if r['class'] in ('scrub', 'shrubbery') and polys(r['geom']) and r['geom'].area < 1e5] + [r['geom'] for r in D['land_use'] if r['class'] == 'flowerbed']
        for g in scatter_sh:
            for p in polys(g.intersection(AREA).difference(NO)):
                for _ in range(int(min(200, p.area / 1.8))):
                    q = np.array((rng.uniform(p.bounds[0], p.bounds[2]), rng.uniform(p.bounds[1], p.bounds[3])))
                    if p.contains(Point(*q)): inst['shrub'].append((*q, zof(*q), float(rng.uniform(0, 6.28)), rng.uniform(.6, 1.3)))
        # traffic, left-hand side
        kinds = ['car0', 'car1', 'car2', 'car0', 'car1', 'van', 'car2', 'taxi']; placed = [(0., 0.)]
        for r in major:
            l = r['geom']; ow = oneway(r); lane = width(r) / 4 if not ow else 0.
            for sd in ((1,) if ow else (1, -1)):
                for s_ in np.arange(rng.uniform(5, 30), l.length - 4, 26 if r['class'] in ('trunk', 'primary', 'secondary') else 48):
                    if rng.random() < .45: continue
                    a, b_ = np.asarray(l.interpolate(s_).coords[0]), np.asarray(l.interpolate(s_ + 1).coords[0]); u = (b_ - a) * sd; u = u / (np.hypot(*u) + 1e-9); q = a + np.array((-u[1], u[0])) * lane
                    if not J_road85.contains(Point(*q)) or not AREA10.contains(Point(*q)) or not far(placed, q, 13): continue
                    placed.append(tuple(q)); k = 'bus' if r['class'] in ('trunk', 'primary', 'secondary', 'tertiary') and rng.random() < .15 else kinds[int(rng.integers(0, 8))]
                    inst[k].append((*q, zof(*q) - KERB, float(np.arctan2(u[1], u[0])), 1.))
        for p in polys(pk):   # parked cars
            if p.area < 120: continue
            m = np.asarray(p.minimum_rotated_rectangle.exterior.coords); a = m[1] - m[0]; ang = float(np.arctan2(a[1], a[0])); c = np.asarray(p.centroid.coords[0]); u, v = np.array((np.cos(ang), np.sin(ang))), np.array((-np.sin(ang), np.cos(ang)))
            for i in range(-14, 15):
                for j in range(-6, 7):
                    q = c + u * i * 2.6 + v * (j * 5.6)
                    if j % 3 != 0 and rng.random() < .6 and p.buffer(-1.6).contains(Point(*q)): inst[kinds[int(rng.integers(0, 7))]].append((*q, zof(*q) - .02, ang + np.pi / 2 * (1 if rng.random() < .5 else -1), 1.))
        # moored boats along the harbour walls
        hb = harb.difference(BP.buffer(6));
        for p in polys(hb):
            l = p.buffer(-2.6).exterior if p.area > 3000 and polys(p.buffer(-2.6)) and p.buffer(-2.6).geom_type == 'Polygon' else None
            for l in ([l] if l is not None else [q.exterior for q in polys(p.buffer(-2.6)) if q.area > 800]):
                for s_ in np.arange(0, l.length - 12, 15.):
                    a, b_ = np.asarray(l.interpolate(s_).coords[0]), np.asarray(l.interpolate(s_ + 6).coords[0]); 
                    if rng.random() < .52 or not AREA.buffer(-20).contains(Point(*a)): continue
                    k = ['narrowboat', 'yacht', 'cruiser', 'yacht', 'narrowboat'][int(rng.integers(0, 5))]; q = Point(*((a + b_) / 2))
                    if any(q.distance(Point(*c)) < z_ for c, z_ in (((-161, -658), 20), ((-55, -382), 16), ((-781, -482), 60))): continue
                    inst[k].append((q.x, q.y, WATER_Z, float(np.arctan2(*(b_ - a)[::-1])) + (np.pi if rng.random() < .5 else 0), 1.))
        for x, y, a in ((-60, -300, 1.6), (-300, -640, 2.9), (250, -540, 0.1), (372, -200, 1.5)): inst['ferry'].append((x, y, WATER_Z, a, 1.))
        return dict(inst)
    # walls, fences, hedges
    def s_barriers():
        out = {}
        mb = MB(); rails = MB()
        for r in D['infrastructure']:
            if r['subtype'] != 'barrier' or r['class'] not in ('wall', 'retaining_wall', 'fence', 'hedge') or not r['geom'].intersects(AREA): continue
            for l in lines(r['geom'].boundary if polys(r['geom']) else r['geom']):
                for q in runs(l, [AREA], [Bin2]):
                    c = np.asarray(shapely.segmentize(q.simplify(.05), 3.).coords)[:, :2]; z = zf(c)
                    for a, e, za, zb in zip(c[:-1], c[1:], z[:-1], z[1:]):
                        v = e - a; ln = np.hypot(*v)
                        if ln < .05: continue
                        v = v / ln; zz = (za + zb) / 2
                        if r['class'] == 'fence':
                            for h in (.15, 1.1): rails.tube([(*a, za + h), (*e, zb + h)], .02, 'metal_dark', seg=4)
                            for s_ in np.arange(0, ln, .18): p_ = a + v * s_; zz_ = za + (zb - za) * s_ / ln; rails.box(p_, v, zz_, zz_ + 1.25, .018, .018, 'metal_dark')
                        elif r['class'] == 'hedge': mb.box((a + e) / 2, v, zz - .3, zz + 1.3, ln, .8, 'leaf', (.7, .8, .6))
                        else: h = r['height'] or (1.6 if r['class'] == 'wall' else 1.3); mb.box((a + e) / 2, v, min(za, zb) - .4, zz + min(h, 5), ln + .02, .36, 'rubble'); mb.box((a + e) / 2, v, zz + min(h, 5), zz + min(h, 5) + .09, ln + .02, .46, 'ashlar', (.8, .8, .8))
        out['Walls and hedges'] = mb.data(); out['Railings'] = rails.data()
        return out
    # rail lines
    def s_rails_():
        out = {}
        mb = MB()
        for r in D['segment']:
            if r['subtype'] != 'rail' or not r['geom'].intersects(AREA) or 'is_tunnel' in str(r['rail_flags']): continue
            for l in lines(r['geom'].intersection(AREA)):
                for off in (-.72, .72):
                    for q in lines(l.offset_curve(off)): c = np.asarray(shapely.segmentize(q, 5.).coords)[:, :2]; z = zf(c); [mb.box((a + b_) / 2, (b_ - a) / (np.hypot(*(b_ - a)) + 1e-9), (za + zb) / 2 - .02, (za + zb) / 2 + .05, np.hypot(*(b_ - a)), .07, 'metal_dark', (2, 1.6, 1.3)) for a, b_, za, zb in zip(c[:-1], c[1:], z[:-1], z[1:]) if np.hypot(*(b_ - a)) > .05]
        out['Rail tracks'] = mb.data(); mb = MB()
        for q in grid(dry.difference(PW.buffer(.3)).simplify(.3), 20.): mb.poly(q, lambda XY: zlow_(XY) - .32, 'paving', (.45, .45, .45))   # underlay closes hairline gaps
        out['Underlay'] = mb.data()
        return out
    jobs = [s_markings, s_features, s_barriers, s_waterside, s_kerbs, s_bridges_, lambda: s_layers(0), lambda: s_layers(1), s_rails_]
    out = {}; inst = {}
    for i, r in enumerate(forkmap(jobs, 4)):
        if i == 1: inst = r
        else: out.update(r)
    names = [b for b in bridges if b['name'] == "Pero's Bridge"]
    pickle.dump(dict(meshes=out, inst=dict(inst), pero=[{k: v for k, v in b.items() if k != 'poly'} for b in names]), open(d + '/ground.pkl', 'wb'), protocol=4)
    print({k: len(v) for k, v in inst.items()}); print('faces', sum(len(m['sizes']) for m in out.values()), [k for k in out if k.startswith('Bridge')])


if __name__ == '__main__': main(sys.argv[1])
