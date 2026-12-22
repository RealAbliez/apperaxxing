"""Export the generated city as compact streamed tiles for the browser preview.
Usage: web_export.py DATA_DIR TEXTURE_DIR OUT_DIR      (run after the other generators; needs their .pkl files)

Every .bin is: uint32 header length, JSON header, raw-deflated sections. Record arrays are stored byte plane by byte plane (compresses better).
Vertex record, 12 bytes: x y z uint16 (tile relative), material uint8, tint 3 x uint8 (sqrt coded, 4 = full scale), normal 2 x int8 (octahedral)."""
import sys, os, json, pickle, zlib, collections, numpy as np, shapely, mapbox_earcut
from PIL import Image
from geom import MATS, MI, Field, polys, HX, HY
from textures import SIZE
T, X0, Y0, NX, NY = 200., -1200., -1100., 12, 11
WINDOWS = ('sash66', 'sash22', 'case', 'tall', 'panel', 'arch', 'lancet', 'shop', 'door', 'gdoor', 'dormer', 'bay', 'roller', 'ribbon', 'louvre')
SKIP = ('car0', 'car1', 'car2', 'van', 'bus', 'taxi')     # the streets stay clear of vehicles
VT = np.dtype([('p', '<u2', 3), ('m', 'u1'), ('t', 'u1', 3), ('n', 'i1', 2)]); UT = np.dtype([('p', '<u2', 3), ('r', '<u2'), ('s', '<u2', 2), ('k', 'u1'), ('t', 'u1', 3)])


def write(path, meta, secs):
    H = dict(meta); H['s'] = {}; blob = b''
    for k, a in secs.items():
        a = np.ascontiguousarray(a); st = a.dtype.itemsize * int(np.prod(a.shape[1:], dtype=int)); raw = np.frombuffer(a.tobytes(), np.uint8).reshape(-1, st).T.tobytes() if len(a) else b''
        c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush(); H['s'][k] = [len(blob), len(z), len(a), st]; blob += z
    h = json.dumps(H, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(path, 'wb').write(np.uint32(len(h)).tobytes() + h + blob); return 4 + len(h) + len(blob)


def tint8(t): return np.round(np.sqrt(np.clip(t, 0, 4) / 4) * 255).astype(np.uint8)


def oct8(n):
    n = n / (np.abs(n).sum(1)[:, None] + 1e-12); o = n[:, :2].copy(); k = n[:, 2] < 0; sg = np.where(o >= 0, 1., -1.); o[k] = ((1 - np.abs(o[:, ::-1])) * sg)[k]; return np.round(o * 127).astype(np.int8)


def pack(out, groups, name):
    """join small files so the browser makes few requests; returns {file: [pack, offset, length]}"""
    at = {}
    for n, files in enumerate(groups):
        o = 0
        with open(f'{out}/{name}{n}.bin', 'wb') as w:
            for f in files:
                b = open(f'{out}/{f}', 'rb').read(); b += b'\0' * (-len(b) % 4); w.write(b); at[f] = [f'{name}{n}.bin', o, len(b)]; o += len(b); os.remove(f'{out}/{f}')
    return at


class Faces:
    """polygon soup in world space, with area and normal per face"""
    def __init__(s, m, origin=(0, 0)):
        s.v = m['v'].astype(np.float64) + np.array([origin[0], origin[1], 0.]); s.lo, s.sz, s.mat, s.tint = m['loops'].astype(np.int64), m['sizes'].astype(np.int64), m['mat'].astype(np.int64), m['tint']; s.st = np.r_[0, np.cumsum(s.sz)[:-1]].astype(np.int64)
        if len(s.sz):
            nx = np.arange(len(s.lo)) + 1; nx[s.st + s.sz - 1] = s.st; o = np.repeat(s.v[s.lo[s.st]], s.sz, 0); a, b = s.v[s.lo] - o, s.v[s.lo[nx]] - o; n = np.add.reduceat(np.cross(a, b), s.st, axis=0); l = np.linalg.norm(n, axis=1); s.area = l / 2; s.n = n / (l[:, None] + 1e-12); s.c = np.add.reduceat(s.v[s.lo], s.st, axis=0) / s.sz[:, None]
        else: s.area = np.zeros(0); s.n = s.c = np.zeros((0, 3))

    def take(s, k):
        """corner arrays and triangle indices for the faces in k"""
        k = np.asarray(k); P, F, I, base = [], [], [], 0
        for n in np.unique(s.sz[k]):
            q = k[s.sz[k] == n]; L = s.lo[s.st[q][:, None] + np.arange(n)]; P.append(s.v[L].reshape(-1, 3)); F.append(np.repeat(q, n)); b = base + np.arange(len(q))[:, None] * n
            if n < 5: tri = np.array([[0, 1, 2]] if n == 3 else [[0, 1, 2], [0, 2, 3]]); I.append((b[:, :, None] + tri[None]).reshape(-1, 3))
            else:
                for j, f in enumerate(q):
                    ax = np.argmax(np.abs(s.n[f])); keep = [a for a in range(3) if a != ax]; t = mapbox_earcut.triangulate_float64(s.v[L[j]][:, keep], np.array([n], np.uint32)).reshape(-1, 3).astype(np.int64); I.append(t + b[j])
            base += len(q) * n
        z = np.zeros((0, 3)); return (np.concatenate(P), np.concatenate(F), np.concatenate(I)) if P else (z, np.zeros(0, int), z.astype(int))


class Batch:
    def __init__(s): s.P, s.R, s.I, s.n = [], [], [], 0
    def add(s, f, k):
        if not len(k): return
        p, F, i = f.take(k); s.P.append(p); s.R.append((f.mat[F].astype(np.uint8), tint8(f.tint[F]), oct8(f.n[F]))); s.I.append(i + s.n); s.n += len(p)
    def pack(s, o, sx, sz, z0):
        """weld identical corners; returns vertex records and uint32 indices"""
        if not s.n: return np.zeros(0, VT), np.zeros(0, '<u4')
        r = np.zeros(s.n, VT); p = np.concatenate(s.P); r['p'][:, :2] = np.clip(np.round((p[:, :2] - o) / sx), 0, 65535); r['p'][:, 2] = np.clip(np.round((p[:, 2] - z0) / sz), 0, 65535); r['m'] = np.concatenate([q[0] for q in s.R]); r['t'] = np.concatenate([q[1] for q in s.R]); r['n'] = np.concatenate([q[2] for q in s.R])
        w = r.view('<u4').reshape(-1, 3); od = np.lexsort((w[:, 1], w[:, 2], w[:, 0])); q = w[od]; new = np.r_[True, np.any(q[1:] != q[:-1], 1)]; g = np.cumsum(new) - 1; inv = np.empty(len(r), np.int64); inv[od] = g; first = np.full(g[-1] + 1, len(r)); np.minimum.at(first, inv, np.arange(len(r))); rk = np.empty(len(first), np.int64); o2 = np.argsort(first); rk[o2] = np.arange(len(first))   # keep the original order: neighbours compress well
        I = rk[inv[np.concatenate(s.I)]]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])].ravel(); return r[first[o2]], np.diff(I, prepend=0).astype('<i4').view('<u4')


def small_tree(m, leaves, grow, seed):
    """thin a leaf-by-leaf tree: fewer, larger leaves and the main limbs only"""
    f = Faces(m); rng = np.random.default_rng(seed); lf = np.flatnonzero(f.mat == MI['leaf']); bk = np.flatnonzero(f.mat == MI['bark']); bk = bk[np.argsort(-f.area[bk])][:520]; q = rng.choice(lf, min(leaves, len(lf)), replace=False); p, F, i = f.take(np.sort(q)); p = f.c[F] + (p - f.c[F]) * grow; c = f.c[lf].mean(0); n = p - c; n /= np.linalg.norm(n, axis=1)[:, None]
    a = (p, F, i, n); p2, F2, i2 = f.take(bk); return dict(p=np.r_[p, p2], n=np.r_[n, f.n[F2]], m=np.r_[f.mat[F], f.mat[F2]], t=np.r_[f.tint[F], f.tint[F2]], i=np.r_[i, i2 + len(p)])


def main(d, tex, out):
    os.makedirs(out, exist_ok=True); L = lambda f: pickle.load(open(f'{d}/{f}.pkl', 'rb')); B = L('buildings'); LM = L('landmarks'); G = L('ground'); U = L('units'); C = L('context'); D = L('local')['D']; names = list(U['win']); tot = collections.Counter()
    ti = lambda c: np.clip(((c[:, 0] - X0) // T).astype(int), 0, NX - 1) * NY + np.clip(((c[:, 1] - Y0) // T).astype(int), 0, NY - 1)
    base = [Batch() for _ in range(NX * NY)]; det = [Batch() for _ in range(NX * NY)]; wins = [[] for _ in base]; orn = [[] for _ in base]; signs = []; iswin = np.array([k in WINDOWS for k in names])
    for b in B + LM:
        o = np.array([b['origin'][:2]], float); k = int(ti(o)[0]); f = Faces(b['mesh'], b['origin']); big = f.area > (.4 if b['zone'] != 'landmark' else .03); base[k].add(f, np.flatnonzero(big)); det[k].add(f, np.flatnonzero(~big & (f.area > .012)))
        w = np.asarray(b['win'], np.float64)
        if len(w): w = w.copy(); w[:, :2] += o[0]; q = iswin[w[:, 6].astype(int)]; wins[k].append(w[q]); orn[k].append(w[~q])
        signs += [[round(float(x), 2) for x in s[0]] + [round(float(s[1]), 3), round(float(s[2]), 2), round(float(s[3]), 2), s[4], int(bool(s[5]))] for s in b['signs']]
    for name, m in G['meshes'].items():
        f = Faces(m); k = ti(f.c); paint = np.isin(f.mat, [MI['white_paint'], MI['yellow_paint']]); fine = name in ('Kerbs', 'Covers and gully grates', 'Railings', 'Quay ladders', 'Rail tracks')
        hi = ~paint if name == 'Road markings' else (np.ones(len(k), bool) if fine else (f.area < .05 if name.startswith('Bridge') else np.zeros(len(k), bool)))
        for t in np.unique(k): e = k == t; base[t].add(f, np.flatnonzero(e & ~hi)); det[t].add(f, np.flatnonzero(e & hi))
    sx, sz, z0 = 600 / 65535, 200 / 65535, -10.; index = []
    def urec(W, o):
        W = np.concatenate(W) if W else np.zeros((0, 10)); r = np.zeros(len(W), UT)
        if len(W): r['p'][:, :2] = np.clip(np.round((W[:, :2] - o) / sx), 0, 65535); r['p'][:, 2] = np.clip(np.round((W[:, 2] - z0) / sz), 0, 65535); r['r'] = np.round((W[:, 3] % (2 * np.pi)) / (2 * np.pi) * 65535).astype(int) % 65536; r['s'] = np.clip(np.round(W[:, 4:6] * 1024), 0, 65535); r['k'] = W[:, 6]; r['t'] = tint8(W[:, 7:10])
        return r
    for i in range(NX):
        for j in range(NY):
            k = i * NY + j; o = np.array([X0 + i * T - 200, Y0 + j * T - 200])
            if not base[k].n: continue
            v, I = base[k].pack(o, sx, sz, z0); w = urec(wins[k], o); q = v['p'].astype(float) * (sx, sx, sz) + (*o, z0); a = write(f'{out}/t{k}.bin', dict(o=[*o, z0], q=[sx, sx, sz]), dict(v=v, i=I, w=w)); v2, I2 = det[k].pack(o, sx, sz, z0); u = urec(orn[k], o); b_ = write(f'{out}/d{k}.bin', dict(o=[*o, z0], q=[sx, sx, sz]), dict(v=v2, i=I2, w=u))
            index.append(dict(k=k, c=[round(float(x), 1) for x in np.r_[q.min(0), q.max(0)]], t=a, d=b_)); tot['base MB'] += a / 1e6; tot['detail MB'] += b_ / 1e6; tot['base tris'] += len(I) // 3; tot['detail tris'] += len(I2) // 3; tot['base verts'] += len(v); tot['windows'] += len(w); tot['ornaments'] += len(u)
    # ---- surrounding city, 2 km tiles inside 5 km
    ctx = []; cb = collections.defaultdict(Batch); CT = 2000.
    for name, m in C['meshes'].items():
        f = Faces(m); near = np.hypot(f.c[:, 0], f.c[:, 1]) < (4200 if name == 'Context buildings' else 9e4); g = np.floor(f.c[:, :2] / CT).astype(int) if name != 'Horizon land' else np.zeros((len(f.c), 2), int) + 99
        for t in np.unique(g[near], axis=0): cb[tuple(t)].add(f, np.flatnonzero(near & (g == t).all(1)))
    for (i, j), b in cb.items():
        far = i == 99; o = np.array([-65000., -65000.]) if far else np.array([i * CT - 500, j * CT - 500]); s_ = 130000 / 65535 if far else 3000 / 65535; zz = -50.; v, I = b.pack(o, s_, 700 / 65535, zz); n = f'c{len(ctx)}'; a = write(f'{out}/{n}.bin', dict(o=[*o, zz], q=[s_, s_, 700 / 65535]), dict(v=v, i=I)); q = v['p'].astype(float) * (s_, s_, 700 / 65535) + (*o, zz); ctx.append(dict(f=n, c=[round(float(x), 1) for x in np.r_[q.min(0), q.max(0)]], t=a)); tot['context MB'] += a / 1e6; tot['context tris'] += len(I) // 3
    # ---- library of repeated parts
    lib = {}; V, N, M_, TT, I_ = [], [], [], [], []; nv = ni = 0
    def put(name, p, n, m, t, i, **k):
        nonlocal nv, ni
        lib[name] = dict(i0=ni, n=int(i.size), lo=[round(float(x), 3) for x in p.min(0)], hi=[round(float(x), 3) for x in p.max(0)], **k); V.append(p); N.append(n); M_.append(m); TT.append(t); I_.append(i.ravel() + nv); nv += len(p); ni += i.size
    for k, m in list(U['win'].items()) + [(k, m) for k, m in U['props'].items() if k not in SKIP and k[:4] != 'tree']:
        f = Faces(m); p, F, i = f.take(np.flatnonzero(f.area > 1e-6)); gl = f.mat[F][i[:, 0]] == MI['shopglass']; i = np.r_[i[~gl], i[gl]]; put(k if k in U['win'] else 'prop:' + k, p, f.n[F], f.mat[F], f.tint[F], i, **(dict(glass=1) if gl.any() else {}))   # glass last, so it blends over the interior
    for j, k in enumerate(('tree0', 'tree1', 'tree2', 'tree3')): q = small_tree(U['props'][k], 2600, 2.9, j); put('prop:' + k, q['p'], q['n'], q['m'], q['t'], q['i'])
    inst = {k: [[round(float(x), 3) for x in r] for r in v] for k, v in G['inst'].items() if k not in SKIP and len(v)}; ctree = np.array(C['trees'], np.float32)[:, :5]
    tot['library MB'] = write(f'{out}/lib.bin', dict(units=names, parts=lib), dict(p=np.concatenate(V).astype('<f4'), n=np.concatenate(N).astype('<f4'), m=np.concatenate(M_).astype(np.uint8), t=tint8(np.concatenate(TT)), i=np.concatenate(I_).astype('<u4'))) / 1e6
    # ---- 2 m rasters: ground height, building mask, blurred roof height (for sky occlusion)
    t = np.load(d + '/terrain.npz'); xs, ys = t['xs'], t['ys']; land = t['land'].astype(np.float32); from viaduct import Viaduct
    fp = [r['geom'] for r in D['building'] if polys(r['geom']) and (r.get('level') or 0) >= 0 and r['class'] != 'roof']; zf = Viaduct(D, Field(xs, ys, land.astype(float)), shapely.union_all([g for g in fp if g.distance(shapely.Point(-285, -20)) < 60])).field(); X, Y = np.meshgrid(xs, ys); land = zf(np.column_stack([X.ravel(), Y.ravel()])).reshape(X.shape).astype(np.float32); roof = land.copy(); mask = np.zeros(land.shape, np.uint8); pts = shapely.points(X.ravel(), Y.ravel()); tree = shapely.STRtree(pts); top = {}
    for b in B + LM:
        v = b['mesh']['v']; top[b['name'], round(float(b['origin'][0])), round(float(b['origin'][1]))] = float(b.get('top') or v[:, 2].max())
    P_ = np.array([[k[1], k[2]] for k in top]); H_ = np.array(list(top.values())); from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; near_ = cKDTree(P_)
    for g in fp:
        q = tree.query(g, predicate='contains')
        if len(q): c = g.centroid; roof.ravel()[q] = np.maximum(land.ravel()[q], min(H_[near_.query([c.x, c.y])[1]], land.ravel()[q].min() + 60)); mask.ravel()[q] = 1
    blur = gaussian_filter(roof, 4.); q16 = lambda a: np.clip(np.round((a + 10) / 200 * 65535), 0, 65535).astype('<u2'); dl = lambda a: np.diff(q16(a).astype(int), axis=1, prepend=0).astype('<i2').view('<u2').reshape(-1, 1)
    water = shapely.contains_xy(shapely.simplify(L('local')['water'], .5), X.ravel(), Y.ravel()).reshape(X.shape); mask[water & (mask == 0)] = 2
    tot['raster MB'] = write(f'{out}/ground.bin', dict(w=len(xs), h=len(ys), x0=float(xs[0]), y0=float(ys[0]), d=float(xs[1] - xs[0])), dict(land=dl(land), blur=dl(blur), mask=mask.reshape(-1, 1), ctree=ctree.astype('<f4'))) / 1e6
    # ---- textures and scene index
    os.makedirs(out + '/tex', exist_ok=True); lay = list(SIZE)
    for k in lay: Image.open(f'{tex}/{k}_albedo.jpg').convert('RGB').resize((512, 512), Image.LANCZOS).save(f'{out}/tex/{k}.jpg', quality=84)
    from presets import CAMS, FLY
    near = sorted(index, key=lambda t: abs(t['c'][0] + t['c'][3]) + abs(t['c'][1] + t['c'][4])); two = collections.defaultdict(list); [two[t['k'] // NY // 2, t['k'] % NY // 2].append(f"d{t['k']}.bin") for t in index]; ctx.sort(key=lambda t: abs(t['c'][0] + t['c'][3]) + abs(t['c'][1] + t['c'][4]))
    packs = {**pack(out, [[f"t{t['k']}.bin" for t in near[i::8]] for i in range(8)], 'base'), **pack(out, two.values(), 'detail'), **pack(out, [[c['f'] + '.bin' for c in ctx[i::3]] for i in range(3)], 'around')}
    json.dump(dict(packs=packs, mats=MATS, tex=[[k, *SIZE[k]] for k in lay], tiles=index, ctx=ctx, signs=signs, inst=inst, cams=[[k[7:], *map(list, v[:2]), v[2]] for k, v in CAMS.items()], fly=[[k[7:], v['lens'], [[f, list(p), list(q)] for f, p, q in v['keys']]] for k, v in FLY.items()], windows=WINDOWS), open(out + '/city.json', 'w'), separators=(',', ':'), ensure_ascii=False)
    tot['json MB'] = os.path.getsize(out + '/city.json') / 1e6; print({k: round(v, 2) for k, v in tot.items()}, len(index), 'tiles', len(ctx), 'context', 'files', sum(len(f) for _, _, f in os.walk(out)))


if __name__ == '__main__': main(*sys.argv[1:4])
