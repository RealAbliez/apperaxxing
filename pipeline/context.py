"""Low-detail surroundings (about 7 x 6 km of real buildings plus 18 km of terrain) so horizons are correct.
Usage: context.py DATA_DIR"""
import sys, pickle, zlib, numpy as np, shapely
from shapely import box
from geom import *
from prepare import load, terrain


def main(d):
    c = d + '/context'; xs = np.arange(-9000, 9001, 60.); ys = np.arange(-9000, 9001, 60.); zf = Field(xs, ys, terrain(c, xs, ys)); core = box(-HX, -HY, HX, HY); D = {k: load(f'{c}/{k}.parquet') for k in ('building', 'segment', 'water', 'land_use')}
    t = np.load(d + '/terrain.npz'); zc = Field(t['xs'], t['ys'], t['land'].astype(float)); out = {}
    def zg(XY): XY = np.atleast_2d(XY); a = zf(XY); e = np.maximum(np.abs(XY[:, 0]) - HX, np.abs(XY[:, 1]) - HY); w = np.clip(e / 200, 0, 1); return a * w + zc(np.column_stack([np.clip(XY[:, 0], -HX, HX), np.clip(XY[:, 1], -HY, HY)])) * (1 - w)
    # terrain, coloured by land use
    gx, gy = np.meshgrid(np.unique(np.concatenate([np.arange(-9000, -HX, 60.), np.linspace(-HX, HX, 60), np.arange(HX, 9001, 60.)])), np.unique(np.concatenate([np.arange(-9000, -HY, 60.), np.linspace(-HY, HY, 50), np.arange(HY, 9001, 60.)]))); V = np.column_stack([gx.ravel(), gy.ravel()]); Z = zg(V) - .4; n, m = gx.shape
    cx, cy = (gx[:-1, :-1] + gx[1:, 1:]) / 2, (gy[:-1, :-1] + gy[1:, 1:]) / 2; out_ = (np.abs(cx) > HX) | (np.abs(cy) > HY); I = np.arange(n * m).reshape(n, m); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1)[out_]
    urb = np.hypot(cx, cy)[out_] < 5200; k = len(F); mt = np.full(k, MI['farland']); tn = np.where(urb[:, None], (1., 0., 0.), (0., 0., 0.)); out['Context terrain'] = dict(v=np.column_stack([V, Z]).astype(np.float32), loops=F.ravel().astype(np.int32), sizes=np.full(k, 4, np.int32), mat=mt.astype(np.int16), uv=V[F.ravel()].astype(np.float32), tint=tn.astype(np.float32), smooth=np.ones(k, bool))
    mb = MB(); a = np.linspace(0, 2 * np.pi, 73); R = [8800, 13000, 22000, 38000, 62000]     # land beyond the terrain tiles, so high cameras still see a horizon
    for i in range(4):
        for j in range(72): mb.face([(R[i + p] * np.cos(a[j + q]), R[i + p] * np.sin(a[j + q]), 0. if i + p == 0 else 25.) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], 'farland', (0, 0, 0))
    out['Horizon land'] = mb.data(); mb = MB(); W = dict(motorway=16, trunk=11, primary=10, secondary=9, tertiary=8, residential=7, unclassified=7)
    ls = [r for r in D['segment'] if r['class'] in W and not r['geom'].within(core) and 'is_tunnel' not in str(r['road_flags'])]; P = shapely.union_all([shapely.simplify(r['geom'], 1.).buffer(W[r['class']] / 2, quad_segs=1, cap_style=2) for r in ls]).difference(core)
    def grid(g, size):
        r = []
        for x in np.arange(-4500, 4500, 750.):
            for y in np.arange(-4500, 4500, 750.):
                q = shapely.clip_by_rect(g, x, y, x + 750, y + 750)
                r += [shapely.segmentize(p, size) for p in polys(q)]
        return r
    for p in grid(P, 40.): mb.poly(p, lambda XY: zg(XY) + .25, 'asphalt')
    wt = shapely.union_all([r['geom'] for r in D['water'] if polys(r['geom']) and r['geom'].area < 5e6 and r['subtype'] not in ('ocean', 'physical')]).difference(core)
    for p in grid(wt, 60.): z = float(np.percentile(zg(np.asarray(p.exterior.coords)[:, :2]), 10)); mb.poly(p, max(z, 3.) + .6, 'water')
    out['Context roads and water'] = mb.data(); mb = MB(); nb = 0; zn = lambda i: np.random.default_rng(i)
    PAL = [('farwall', c_) for c_ in ((.72, .70, .64), (.62, .55, .44), (.38, .34, .29), (.33, .15, .10), (.55, .47, .36), (.27, .13, .09))]
    for i, r in enumerate(D['building']):
        g = r['geom']
        if g.area < 28 or g.intersects(core): continue
        cen = np.asarray(g.centroid.coords[0]); dist = np.hypot(*cen)
        if dist > 3300: continue
        q = polys(g)
        if not q: continue
        g = max(q, key=lambda p: p.area).simplify(.5); A = g.area; rr = zn(zlib.crc32(r['id'].encode())); h = r['height'] or (r['num_floors'] or 0) * 3.1 or (5.6 if A < 160 else 7.5 if A < 700 else 9.); z = float(zg([cen])[0]); mat, tn = PAL[int(rr.integers(0, 6))]
        mr = np.asarray(g.minimum_rotated_rectangle.exterior.coords); a, b = mr[1] - mr[0], mr[2] - mr[1]; la, lb = np.hypot(*a), np.hypot(*b); nb += 1; f0 = len(mb.sizes); u0 = len(mb.uv)
        if A < 260 and A / (la * lb + 1e-6) > .7:
            if la < lb: mr = np.roll(mr[:-1], -1, 0); a, b, la, lb = b, a, lb, la
            p = mr[:4]; ar = np.cross(np.append(a, 0), np.append(b, 0))[2]; p = p if ar > 0 else p[[1, 0, 3, 2]]; e = z + h - 1.2 if r['height'] else z + h; rt = e + lb * .34; m0, m1 = (p[0] + p[3]) / 2, (p[1] + p[2]) / 2; s_ = np.hypot(lb / 2, rt - e); rm = 'pantile' if rr.random() < .6 else 'slate'
            mb.face([(*p[0], z - 2), (*p[1], z - 2), (*p[1], e), (*p[0], e)], mat, tn); mb.face([(*p[2], z - 2), (*p[3], z - 2), (*p[3], e), (*p[2], e)], mat, tn); mb.face([(*p[1], z - 2), (*p[2], z - 2), (*p[2], e), (*m1, rt), (*p[1], e)], mat, tn); mb.face([(*p[3], z - 2), (*p[0], z - 2), (*p[0], e), (*m0, rt), (*p[3], e)], mat, tn)
            uv = [(0, 0), (la, 0), (la, s_), (0, s_)]; mb.face([(*p[0], e), (*p[1], e), (*m1, rt), (*m0, rt)], rm, W1, uv); mb.face([(*p[2], e), (*p[3], e), (*m0, rt), (*m1, rt)], rm, W1, uv)
        else: g = shapely.orient_polygons(g); mb.prism(list(np.asarray(g.exterior.coords)[:-1, :2]), z - 2, z + h, mat, tn, top=False); mb.poly(Polygon(g.exterior), z + h, 'membrane')
        k = u0      # facade UVs measured from the building's own ground level, so windows line up by storey
        for f in range(f0, len(mb.sizes)):
            if mb.mat[f] == MI['farwall']: mb.uv[k:k + mb.sizes[f]] = [(u, v - z) for u, v in mb.uv[k:k + mb.sizes[f]]]
            k += mb.sizes[f]
    out['Context buildings'] = mb.data()
    rr = np.random.default_rng(3); T = []; grn = shapely.union_all([r['geom'] for r in D['land_use'] if r['class'] in ('park', 'nature_reserve', 'cemetery', 'garden', 'wood') and polys(r['geom']) and r['geom'].area < 3e6]).difference(core); shapely.prepare(grn); q = rr.uniform(-3000, 3000, (30000, 2)); q = q[shapely.contains_xy(grn, q[:, 0], q[:, 1])][:3500]
    street = rr.uniform(-2600, 2600, (9000, 2)); street = street[(np.abs(street[:, 0]) > HX + 5) | (np.abs(street[:, 1]) > HY + 5)][:3500]; q = np.concatenate([q, street]); z = zg(q); T = [(x, y, zz - .2, float(rr.uniform(0, 6.28)), float(rr.uniform(.6, 1.1))) for (x, y), zz in zip(q, z)]
    pickle.dump(dict(meshes=out, trees=T), open(d + '/context.pkl', 'wb'), 4); print(nb, 'context buildings', {k: len(v['sizes']) for k, v in out.items()}, len(T), 'trees')


from shapely.geometry import Polygon
W1 = (1, 1, 1)
if __name__ == '__main__': main(sys.argv[1])
