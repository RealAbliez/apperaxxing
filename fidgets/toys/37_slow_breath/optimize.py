import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def refill(v, more=0):
    rn = v["plug_r"] + 1.4; a, t, w, d = v["fold"], v["wall"], v["leak_w"] + more, v["leak_d"] + more / 2
    if min(w, d) <= .1: return 99, 0, 0
    area = math.pi * (rn + a / 2) ** 2; k = 26 * 2 * math.pi * (rn + a / 2) * t ** 3 / (a * 1.414) ** 3 / 4; lo, hi = min(w, d), max(w, d); path = 2 * math.pi * v["plug_r"] * .93
    flow = hi * lo ** 3 * (1 - .63 * lo / hi) / (12 * 1.8e-11 * path)                                # mm3/s for each MPa, slow flow in a small groove
    travel = 4 * a * .64; force = k * travel; return 3 * area * area / (k * flow), force, area * travel / 1000
def score(v):
    s = [refill(v, q) for q in (-.08, 0, .08)]; miss = max(abs(x[0] - 5) for x in s); a, t = v["fold"], v["wall"]; strain = 100 * (3 * t * (a * .64) / (2 * a * a) * .5 + .55 * a * .4 / (v["plug_r"] + a))
    return miss, abs(s[1][0] - 5) <= .4 and v["leak_w"] >= .8 and v["leak_d"] >= .5 and 6 <= s[1][1] <= 30 and strain <= 20 and v["plug_r"] + a <= 31 and t >= .8, dict(refill_s=s[1][0], refill_tight_print_s=s[0][0], refill_loose_print_s=s[2][0], push_n=s[1][1], air_ml=s[1][2], strain_pct=strain)
search(__file__, "Worst miss from a 5 s refill, s (minimise)", "s", "lower", "Slow viscous air flow through a long rectangular groove, pulled in by the bellows' own spring, for three prints: as drawn, and with the groove 0.08 mm too small or too big.",
 dict(plug_r=("Plug radius", "base.part", 18, 24, 1, "mm"), leak_w=("Groove height", "base.part", .8, 1.6, .1, "mm"), leak_d=("Groove depth", "base.part", .4, 1.2, .05, "mm"), fold=("Fold", "base.part", 4, 8, .5, "mm"), wall=("Bellows wall", "base.part", .8, 1.4, .1, "mm")), score,
 ["within 0.4 s of 5 s as drawn", "groove at least 0.8 by 0.5 mm, so it prints", "6 to 30 N to press flat", "strain at most 20 % (TPU)", "folds at most 62 mm across"], dict(what="plain 1 mm hole, about like a very short groove", plug_r=22, leak_w=1.6, leak_d=1.2, fold=6, wall=.9), "The real refill also depends on how well the mouth seals. Widen the groove with a knife point to speed it up.")
