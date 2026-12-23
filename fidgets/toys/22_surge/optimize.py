import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    a, e = v["half_long"], v["ecc"]; N = 21; b = a * math.sqrt(1 - e * e); L = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))); m = L / math.pi / N; swing = ((1 + e) / (1 - e)) ** 2
    pa = 25 + math.degrees(math.asin(e)); hub = a * (1 - e) - 1.2 * m - 4.7; long = 2 * a + 2 * (a * (1 + e) + m); root = 1.57 * m - .3
    return swing, pa <= 50 and hub >= 1.3 and long <= 74 and root >= 1.5 and m >= 1.15, dict(module_mm=m, steepest_push_deg=pa, wall_by_hub_mm=hub, longest_reach_mm=long)
search(__file__, "Fastest over slowest speed of the driven gear (maximise)", "x", "higher", "Two equal ovals rolling about their foci: speed ratio (1 + e) / (1 - e) each way. 21 teeth spaced by true arc length; steepest push is the 25 degree tooth plus the outline's own slope.",
 dict(half_long=("Half long axis", "base.part", 12, 17, .25, "mm"), ecc=("Ovalness", "base.part", .1, .6, .01, "")), score,
 ["steepest push at most 50 degrees", "1.3 mm of plastic beside the hub", "at most 74 mm across as the gears swing", "teeth at least 1.5 mm thick"], dict(what="gentle ovals", half_long=14, ecc=.2), "An odd number of teeth lets both gears be the same part. The 50 degree push happens at two points in each turn and needs a light touch.")
