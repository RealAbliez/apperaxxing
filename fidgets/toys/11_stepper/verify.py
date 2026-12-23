"""Does the drawn Geneva really turn, without jamming on a tight print or slipping on a loose one? Exact outlines at the lock's height.
For each crank angle: every star angle that is free of the lock and the pin. The free band must never close and never open into the next station.
Run: python3 verify.py [slots spacing]"""
import math, sys
import numpy as np
from shapely.geometry import Point
from shapely.affinity import rotate, translate
from shapely.prepared import prep
import geneva
from geneva import PIN_R, sizes, star_angle, star_outline, lock_outline


def band(n, c, proud, step=1.0):
    s = sizes(n, c); star = star_outline(n, c, proud); lock = lock_outline(n, c, proud); pin = Point(0, s["a"]).buffer(PIN_R + proud, 24)
    half = 90 - 180 / n; off = np.arange(-9, 9.01, 0.15); prev = None; out = []
    for th in np.arange(-100, 100.1, step):
        psi = math.degrees(star_angle(math.radians(th), n, c)[0])                     # 0 when the pin points at the star
        crank = prep(translate(rotate(lock.union(pin), th, origin=(0, 0)), 0, -c))
        base = -psi - 180 / n                                                       # star turns the other way; half a pitch puts a slot at the pin
        free = np.array([not crank.intersects(rotate(star, base + o, origin=(0, 0))) for o in off])
        zero = len(off) // 2; i = zero
        if not free[zero]: out.append((th, None, None)); continue
        lo = zero
        while lo > 0 and free[lo - 1]: lo -= 1
        hi = zero
        while hi < len(off) - 1 and free[hi + 1]: hi += 1
        out.append((th, off[lo], off[hi]))
    return out


def clearance(n, c):
    """Least air between the star and the lock, and star and pin, on the exact path as drawn."""
    s = sizes(n, c); star = star_outline(n, c); lock = lock_outline(n, c); pin = Point(0, s["a"]).buffer(PIN_R, 24); a, b = 9, 9
    for th in np.arange(-180, 180, 1.0):
        psi = math.degrees(star_angle(math.radians(th), n, c)[0]); st = rotate(star, -psi - 180 / n, origin=(0, 0)); f = lambda g: translate(rotate(g, th, origin=(0, 0)), 0, -c)
        d1, d2 = st.distance(f(lock)), st.distance(f(pin))
        if d1 < a: a, ta = d1, th
        if d2 < b: b, tb = d2, th
    return a, ta, b, tb


if __name__ == "__main__":
    n, c = (int(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (5, 29.0)
    print("sizes", {k: round(v, 3) for k, v in sizes(n, c).items()}); print("least air, mm: lock %.3f at %d deg, pin %.3f at %d deg" % clearance(n, c))
    for name, p in (("loose", -0.05), ("drawn", 0.0), ("usual", 0.05), ("tight", 0.10)):
        b = band(n, c, p); shut = [t for t, l, h in b if l is None]; ok = [(t, l, h) for t, l, h in b if l is not None]
        w = max(ok, key=lambda x: x[2] - x[1]); print(name, "JAMS at" if shut else "never jams;", shut or "", "widest free play %.2f deg at crank %d; play in dwell %.2f, mid-step %.2f" % (w[2] - w[1], w[0], *[h - l for t, l, h in ok if abs(t - 90) < .5 or abs(t) < .5][::-1][:2]))
        if name == "usual": print("   ", " ".join("%d:%.1f..%.1f" % x for x in ok if x[0] % 4 == 0 and x[0] <= 0))
