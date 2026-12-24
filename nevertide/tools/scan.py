#!/usr/bin/env python3
"""Looks for flashes, dips and missing frames.  python3 tools/scan.py FRAMES_DIR   (FRAMES_DIR/s1 .. s5 hold NNNN.png, film frame numbers)
A flash is a frame whose large areas are brighter (or darker) than in BOTH neighbours; steady change and motion do not count."""
import os, sys; from concurrent.futures import ProcessPoolExecutor
import numpy as np; from PIL import Image
R = {1: (0, 143), 2: (144, 287), 3: (288, 407), 4: (408, 551), 5: (552, 719)}; D = sys.argv[1]
def small(p):
    try: return np.asarray(Image.open(p).convert('RGB').resize((80, 34), Image.BOX)).astype(np.float32)
    except Exception as e: return str(e)
if __name__ == '__main__':
    bad = 0
    with ProcessPoolExecutor(2) as ex:
        for s, (a, b) in R.items():
            F = [f for f in range(a, b + 1) if os.path.exists(f'{D}/s{s}/{f:04d}.png')]; B = dict(zip(F, ex.map(small, [f'{D}/s{s}/{f:04d}.png' for f in F]))); worst = (0, 0)
            for f in F:
                if isinstance(B[f], str): print(f'  shot {s} frame {f} cannot be read: {B[f]}'); bad += 1; continue
                n = [B[k] for k in (f - 1, f + 1) if k in B and not isinstance(B[k], str)]
                if len(n) < 2: continue
                up, dn = (B[f] - np.maximum(*n)).max(2), (np.minimum(*n) - B[f]).max(2); v = max(float(np.percentile(up, 85)), float(np.percentile(dn, 85))); worst = max(worst, (v, f))
                if v > 4: print(f'  FLASH shot {s} frame {f}: {v:.1f}'); bad += 1
            print(f'shot {s}: {len(F)} of {b - a + 1} frames, largest one-frame change {worst[0]:.1f} at {worst[1]}')
    sys.exit(bad > 0)
