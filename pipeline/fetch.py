"""Download source geodata (Overture Maps / OpenStreetMap + AWS open terrain tiles).
Usage: fetch.py DATA_DIR [core|context]"""
import sys, os, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from overturemaps import core
REL = '2026-12-16.0'
AREAS = dict(core=((-2.612, 51.445, -2.580, 51.462), 15, ['building', 'building_part', 'segment', 'water', 'land_use', 'land', 'infrastructure', 'place']),
             context=((-2.650, 51.425, -2.540, 51.482), 13, ['building', 'segment', 'water', 'land_use']))


def tile(a):
    f, z, x, y = a
    if not os.path.exists(f): urllib.request.urlretrieve(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png', f)


def main(d, which):
    bbox, z, types = AREAS[which]; d = f'{d}/{which}'; os.makedirs(d + '/terrain', exist_ok=True)
    pad = 0 if which == 'core' else .06
    n = 2 ** z; X = lambda lo: int((lo + 180) / 360 * n); Y = lambda la: int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n)
    jobs = [(f'{d}/terrain/{z}_{x}_{y}.png', z, x, y) for x in range(X(bbox[0] - pad), X(bbox[2] + pad) + 1) for y in range(Y(bbox[3] + pad), Y(bbox[1] - pad) + 1)]
    with ThreadPoolExecutor(4) as ex: list(ex.map(tile, jobs))
    def one(t):
        tb = core.record_batch_reader(t, bbox, release=REL, stac=False).read_all(); pq.write_table(tb, f'{d}/{t}.parquet'); print(which, t, tb.num_rows, flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, types))


if __name__ == '__main__':
    for w in sys.argv[2:] or list(AREAS): main(sys.argv[1], w)
