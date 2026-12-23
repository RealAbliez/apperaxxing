import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from contact2d import follow
def score(v):
    n, a, p, re = int(v["teeth"]), v["depth"], v["pivot"], v["reach"]; R = 13.4; half = math.radians((n // 4 - .5) * 180 / n)
    if n % 4 or p - 7 - R - a < .8 or p + 38.5 > 62: return 0, False, {}
    w = Polygon([((R + a * math.cos(n * q)) * math.cos(q), (R + a * math.cos(n * q)) * math.sin(q)) for q in (2 * math.pi * i / (12 * n) for i in range(12 * n))]); f = unary_union([Point(s * re * math.sin(half), re * math.cos(half)).buffer(1.6, 8) for s in (1, -1)])
    try: q = follow(w, f, (0, p), [i * 360 / n / 14 for i in range(29)], step=.25, reach=16)[14:]
    except RuntimeError: return 0, False, {}
    hi, lo = max(q), min(q); jump = max(abs(x - y) for x, y in zip(q, q[1:])); return (hi - lo) / 2, abs(hi + lo) <= 1.6 and jump <= (hi - lo) * .45, dict(left_deg=float(hi), right_deg=float(lo), largest_step_deg=float(jump))
search(__file__, "Swing of the tick bar each way, degrees (maximise)", "deg", "higher", "The real contact: the wheel's outline is marched round against the anchor's two noses, and the anchor moves only when a tooth pushes it.",
 dict(teeth=("Teeth", "base.part", 8, 16, 4, ""), depth=("Half tooth height", "base.part", 1, 2.6, .2, "mm"), pivot=("Wheel to anchor", "base.part", 22, 23.5, .5, "mm"), reach=("Wheel centre to nose", "base.part", 14.6, 17.4, .2, "mm")), score,
 ["never jams, at any wheel angle", "tick and tock within 1.6 degrees of each other", "no single push over 45 % of the swing, so it doesn't jar", "0.8 mm between wheel and anchor hub", "at most 62 mm long with the bar"], dict(what="small 1 mm teeth", teeth=12, depth=1, pivot=22.5, reach=15.2), "Friction sets how crisp each tap feels, and that changes as the parts wear in.")
