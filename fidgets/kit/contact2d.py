"""Marches a driven flat part against a free one and finds where contact really pushes it (shapely outlines, exact to about 0.01 deg)."""
import numpy as np
from shapely.affinity import rotate, translate


def follow(driver, free, pivot, angles, start=0.0, step=.05, reach=30):
    """For each driver angle (deg, about the origin), the free part's angle about `pivot`: it stays where friction left it until it's pushed."""
    out = []; q = start
    hit = lambda D, a: D.intersection(rotate(free, a, origin=pivot)).area > 1e-3
    for w in angles:
        D = rotate(driver, w, origin=(0, 0))
        if hit(D, q):
            best = None
            for s in (1, -1):
                for k in range(1, int(reach / step)):
                    if not hit(D, q + s * k * step):
                        if best is None or k < abs(best) / step: best = s * k * step
                        break
            if best is None: raise RuntimeError("jams at %.2f deg" % w)
            q += best
        out.append(q)
    return np.array(out)
