"""Project source data to local metres, build the terrain field. Usage: prepare.py DATA_DIR"""
import sys, glob, pickle, re, numpy as np, shapely, pyarrow.parquet as pq
from pyproj import Transformer
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
from geom import *
T = Transformer.from_crs(4326, 27700, always_xy=True); Ti = Transformer.from_crs(27700, 4326, always_xy=True)


def load(f):
    t = pq.read_table(f); rows = t.drop(['geometry']).to_pylist(); G = shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))
    def pr(P):
        x, y = T.transform(P[:, 0], P[:, 1]); return np.column_stack([np.asarray(x) - OX, np.asarray(y) - OY])
    G = shapely.make_valid(shapely.transform(G, pr))
    for r, g in zip(rows, G): r['geom'] = g; r['name'] = (r.get('names') or {}).get('primary'); r['tags'] = dict(r.get('source_tags') or {})
    return rows


def terrain(d, xs, ys):
    fs = {tuple(map(int, re.findall(r'(\d+)_(\d+)_(\d+)', f)[0])): f for f in glob.glob(d + '/terrain/*.png')}; z = next(iter(fs))[0]; n = 2 ** z
    X, Y = np.meshgrid(xs, ys); lo, la = Ti.transform(X + OX, Y + OY)
    px = (lo + 180) / 360 * n; py = (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * n
    i0 = min(k[1] for k in fs); j0 = min(k[2] for k in fs); ni = max(k[1] for k in fs) - i0 + 1; nj = max(k[2] for k in fs) - j0 + 1
    M = np.zeros((nj * 256, ni * 256))
    for (_, x, y), f in fs.items():
        a = np.array(Image.open(f).convert('RGB')).astype(float); M[(y - j0) * 256:(y - j0 + 1) * 256, (x - i0) * 256:(x - i0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return map_coordinates(M, [(py - j0) * 256 - .5, (px - i0) * 256 - .5], order=1, mode='nearest')


def main(d):
    D = {k: load(f'{d}/core/{k}.parquet') for k in ['building', 'building_part', 'segment', 'water', 'land_use', 'land', 'infrastructure', 'place']}
    xs = np.arange(-HX - 60, HX + 61, 2.); ys = np.arange(-HY - 60, HY + 61, 2.); raw = terrain(d + '/core', xs, ys)
    X, Y = np.meshgrid(xs, ys)
    W = shapely.union_all([r['geom'] for r in D['water'] if r['name'] in ('Floating Harbour', 'New Cut', 'Bathurst Basin', 'Albion Dockyard', "St Augustine's Reach") and r['geom'].area > 100] + [r['geom'] for r in D['water'] if r['class'] == 'dock'])
    W = shapely.union_all([p for p in polys(W)])
    # the DTM ramps down into the docks: refill the bank strip from solid ground so quays are crisp
    near = shapely.contains_xy(W.buffer(5), X, Y); idx = distance_transform_edt(near, return_distances=False, return_indices=True)
    land = np.where(near, raw[tuple(idx)], raw); sm = gaussian_filter(land, 1.2)
    np.savez_compressed(d + '/terrain.npz', xs=xs, ys=ys, raw=raw, land=sm)
    pickle.dump(dict(D=D, water=W), open(d + '/local.pkl', 'wb'), protocol=4); print('core ready', raw.min(), raw.max())


if __name__ == '__main__': main(sys.argv[1])
