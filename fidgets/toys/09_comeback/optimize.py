import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

RHO = 1.27e-6
def body(f_out, f_in, z0, z1, n=60):                    # mass, first and second moments of a body of revolution, about the lowest point
    m = mz = it = 0; dz = (z1 - z0) / n
    for k in range(n):
        z = z0 + (k + .5) * dz; a, b = f_out(z), max(0, f_in(z)); q = RHO * math.pi * (a * a - b * b) * dz; m += q; mz += q * z; it += q * (z * z + (a * a + b * b) / 4)
    return m, mz, it
def score(v):
    B, s, h = v["belly"], v["split"], v["tall"]; r = math.sqrt(B * B - (B - s) ** 2); H = h - s
    outer = lambda z: r * (1 - ((z - s) / H) ** 2.6 * (1 - 10 / r)); inner = lambda z: max(0, min(outer(z) - 2.4, 2 + (h - 4.5 - z) / 1.15)) if z < h - 4.5 else 0
    a = body(lambda z: math.sqrt(max(0, B * B - (B - z) ** 2)) if z < s else r - (z - s), lambda z: 0, 0, s + 4.1); b = body(outer, lambda z: max(inner(z), r - (z - s)) if z < s + 4.1 else inner(z), s, h); m = a[0] + b[0]; zc = (a[1] + b[1]) / m; I = a[2] + b[2]
    k = m * 9.81 * (B - zc); T = 2 * math.pi * math.sqrt(I * 1e-3 / k) if k > 0 else 99
    return k, .55 <= T <= .65 and m * 1e3 <= 62 and h >= 42 and 2 * r <= 56 and r >= 18, dict(period_s=T, mass_g=m * 1e3, balance_height_mm=zc, across_mm=2 * r)
search(__file__, "Righting torque per radian of tilt (maximise)", "N·mm", "higher", "Mass, balance point and swing inertia of the belly and shell by thin slices, then small rocking on a round underside: T = 2 pi sqrt(I / m g (R - h)).",
 dict(belly=("Underside radius", "base.part", 22, 42, .5, "mm"), split=("Belly height", "base.part", 8, 24, .5, "mm"), tall=("Overall height", "base.part", 38, 56, 1, "mm")), score,
 ["swings back in 0.55 to 0.65 s", "at most 62 g", "at least 42 mm tall, to be easy to push", "at most 56 mm across"], dict(what="ball-shaped belly of the same height", belly=23, split=12, tall=46), "Rolling losses are a guess, so how long it sways is only a picture. A belly printed with less than full infill rights itself more weakly.")
