import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    R, D = v["disc_r"], v["spacing"]; lim = math.acos(R / (R + D)) if D > 0 else 0; h = []
    for k in range(40):
        f = lim + (math.pi - lim) * (k + .5) / 40; q = R * math.cos(f) / (R - D * math.cos(f))
        P = (-D / 2 + R * math.cos(f), 0, R * math.sin(f)); Q = (D / 2 + R * q, R * math.sqrt(max(0, 1 - q * q)), 0); T = (-math.sin(f), 0, math.cos(f)); u = [b - a for a, b in zip(P, Q)]
        n = (u[1] * T[2] - u[2] * T[1], u[2] * T[0] - u[0] * T[2], u[0] * T[1] - u[1] * T[0]); h.append(abs(sum(a * b for a, b in zip(n, P))) / math.sqrt(sum(a * a for a in n)))
    long = D + 2 * R + 4
    return max(h) - min(h), 66 <= long <= 74 and 2 * R + 4 >= 42, dict(length_mm=long, across_mm=2 * R + 4, spacing_over_radius=D / R)
search(__file__, "Rise and fall of the centre while it rolls, mm (minimise)", "mm", "lower", "Exact distance from the centre to the plane that touches both discs, for 40 places round the roll. The round rims add the same amount everywhere.",
 dict(disc_r=("Disc radius", "half_a.part", 17, 22, .5, "mm"), spacing=("Centre to centre", "half_a.part", 17, 34, .1, "mm")), score, ["66 to 74 mm long, to fill a palm", "at least 42 mm across"], dict(what="oloid spacing, one radius apart", disc_r=20, spacing=20), "The two halves' pegs and the printed infill shift the real balance point slightly.")
