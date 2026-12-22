"""Environment Agency 1 m LIDAR composite (surface + bare-earth), Open Government Licence v3.
Usage: lidar.py DATA_DIR"""
import sys, os, re, time, numpy as np, tifffile, subprocess
from concurrent.futures import ThreadPoolExecutor
from geom import OX, OY, HX, HY
W = dict(dsm='https://environment.data.gov.uk/spatialdata/lidar-composite-digital-surface-model-last-return-dsm-1m/wcs', dtm='https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs')


def get(a):
    url, f, x0, x1, y0, y1, cid = a
    q = f'{url}?service=WCS&version=2.0.1&request=GetCoverage&CoverageId={cid}&format=image/tiff&subset=E({x0},{x1})&subset=N({y0},{y1})'
    for wait in (4, 30, 60, 90, 120, 180, 0):     # one request at a time; back off when the service says it is busy
        if os.path.exists(f): break
        c = subprocess.run(['curl', '-s', '-g', '-m', '150', '-o', f + '.part', '-w', '%{http_code}', q], capture_output=True, text=True).stdout; print(os.path.basename(f), c, flush=True)
        if c == '200' and open(f + '.part', 'rb').read(2) in (b'II', b'MM'): os.replace(f + '.part', f)
        time.sleep(wait)
    return tifffile.imread(f).astype(np.float32)


def main(d):
    os.makedirs(d + '/lidar', exist_ok=True); P = 50; X0, X1, Y0, Y1 = OX - HX - P, OX + HX + P, OY - HY - P, OY + HY + P
    for k, url in W.items():
        cap = subprocess.run(['curl', '-s', '-m', '60', url + '?service=WCS&version=2.0.1&request=GetCapabilities'], capture_output=True, text=True).stdout; cid = [c for c in re.findall(r'CoverageId>([^<]+)', cap) if 'Elevation' in c][0]; xs = list(range(X0, X1, 1150)); ys = list(range(Y0, Y1, 1050))
        jobs = [(url, f'{d}/lidar/{k}_{x}_{y}.tif', x, min(x + 1150, X1), y, min(y + 1050, Y1), cid) for y in ys for x in xs]
        with ThreadPoolExecutor(1) as ex: T = list(ex.map(get, jobs))
        rows = [np.hstack([t[::-1] for t in T[i * len(xs):(i + 1) * len(xs)]]) for i in range(len(ys))]; Z = np.vstack(rows); Z[(Z < -50) | (Z > 400)] = np.nan
        np.savez_compressed(f'{d}/{k}.npz', x0=X0 - OX, y0=Y0 - OY, d=1., z=Z); print(k, cid, Z.shape, 'nodata %.3f' % np.isnan(Z).mean(), np.nanpercentile(Z, [0, 5, 50, 95, 100]).round(1))


if __name__ == '__main__': main(sys.argv[1])
