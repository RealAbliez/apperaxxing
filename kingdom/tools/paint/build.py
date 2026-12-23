"""Paint texture layers.   /opt/kingdom/venv/bin/python tools/paint/build.py [--layers a,b | all] [--jobs 3] [--encode] [--ss 1]

Writes .build/paint/raw/<layer>_a.png and _d.png (row 0 = v 0, ready for the encoder) and .build/paint/preview/<layer>.jpg to look at.
--encode then runs tools/paint/encode.mjs for the same layers. A full rebuild takes about one minute of painting and a few of encoding."""
import argparse, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('NUMBA_NUM_THREADS', '1')
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(ROOT, '.build', 'paint')
UPPER = ['stone_ivory', 'slate_teal', 'paving_ivory', 'stone_trim', 'rock_cliff', 'gold_aged', 'turf', 'bark', 'moss', 'cloth_royal', 'glass_stained', 'door_royal', 'stone_frieze']
LOWER = ['wood_plank', 'metal_rust', 'cobble_wet', 'plaster_grime', 'wood_beam', 'stone_ruin', 'shingle_scrap', 'cloth_patch', 'sign_atlas', 'glass_window', 'copper_green', 'brick_soot', 'bone_plaster', 'metal_dark', 'mud', 'rope']


def one(name):
    import cv2, numpy as np
    t = time.time()
    if name == 'brush':
        from brushmap import brush_map
        b = brush_map(); cv2.imwrite(f'{OUT}/raw/brush.png', b[..., [2, 1, 0, 3]]); cv2.imwrite(f'{OUT}/preview/brush.jpg', np.hstack([np.repeat(b[::-1, :, k:k + 1], 3, 2) for k in range(2)])); return f'brush {time.time() - t:.1f}s'
    import layers_figure, layers_lower, layers_nature, layers_upper
    fn = next(getattr(m, name) for m in (layers_nature, layers_upper, layers_figure, layers_lower) if name in vars(m)); c, o = fn(); a, d = c.result(**o)
    cv2.imwrite(f'{OUT}/raw/{name}_a.png', a[..., [2, 1, 0]]); cv2.imwrite(f'{OUT}/raw/{name}_d.png', d[..., [2, 1, 0, 3]])
    p = a[::-1, :, 2::-1]; t2 = cv2.resize(np.tile(p, (2, 2, 1)), (512, 512), interpolation=cv2.INTER_AREA); t3 = cv2.resize(np.tile(p, (4, 4, 1)), (512, 512), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{OUT}/preview/{name}.jpg', np.hstack([p, np.vstack([t2, t3])]), [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite(f'{OUT}/preview/{name}_d.jpg', np.hstack([np.dstack([d[::-1, :, 3], d[::-1, :, 2], np.full_like(d[..., 0], 128)]), np.repeat(d[::-1, :, 1:2], 3, 2), np.repeat(d[::-1, :, :1], 3, 2)]))
    lum = (a[..., :3].astype(float) @ [.2126, .7152, .0722]) / 255; return f'{name:14s} {time.time() - t:5.1f}s  {c.count:6d} strokes  mean #{"".join(f"{int(v):02x}" for v in a[..., :3].reshape(-1, 3).mean(0))}  luma {np.percentile(lum, 2):.2f}..{np.percentile(lum, 98):.2f}'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--layers', default='all'); ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--encode', action='store_true'); a = ap.parse_args()
    names = ['brush'] + UPPER + LOWER if a.layers == 'all' else UPPER if a.layers == 'upper' else LOWER if a.layers == 'lower' else a.layers.split(','); os.makedirs(f'{OUT}/raw', exist_ok=True); os.makedirs(f'{OUT}/preview', exist_ok=True); t0 = time.time()
    with ProcessPoolExecutor(min(a.jobs, len(names))) as ex:
        for line in ex.map(one, names): print(line, flush=True)
    print(f'painted {len(names)} in {time.time() - t0:.0f}s')
    if a.encode: subprocess.run(['node', os.path.join(HERE, 'encode.mjs'), '--layers', ','.join(names)], check=True)
