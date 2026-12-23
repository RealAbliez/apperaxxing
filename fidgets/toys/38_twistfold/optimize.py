import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from kresling import turn_for
def score(v):
    n, R, H, q, t = v["sides"], v["drum_r"], v["high"], math.radians(v["twist"]), v["wall"]; low = .4 * H
    if H + 16 > 40 or R > 26: return 0, False, {}
    a, _ = turn_for(low, H, q, R, n); most = max(turn_for(H * f, H, q, R, n)[1] for f in (.4, .55, .7, .85)); lean = math.degrees(math.atan2(2 * R * math.sin(q / 2 + math.pi / n / 1.0), H)); room = R * math.cos((a + 2 * math.pi / n) / 2); mid = R * math.cos(max(q, a) / 2 + math.pi / n)
    return math.degrees(a - q), 100 * most <= 6 and lean <= 58 and mid >= 6 and H >= 16, dict(panel_stretch_pct=100 * most, crease_lean_deg=lean, opening_left_mm=mid, travel_mm=.6 * H, tall_mm=H + 16)
search(__file__, "Twist of the top on the way down, degrees (maximise)", "deg", "higher", "Kresling's folding: two kinds of crease keep their length as well as they can while the drum gets shorter, which fixes how much it must twist. What they can't keep is stretch.",
 dict(sides=("Number of sides", "base.part", 5, 8, 1, "int"), drum_r=("Drum radius", "base.part", 23, 28, 1, "mm"), high=("Panel height", "base.part", 14, 30, 1, "mm"), twist=("Starting twist", "base.part", 10, 60, 2, "deg"), wall=("Panel thickness", "base.part", .8, 1.4, .2, "mm")), score,
 ["creases stretch at most 6 percent", "panels lean at most 58 degrees, and print without supports in TPU", "at most 40 mm tall", "at most 52 mm drum", "the folds don't meet in the middle"], dict(what="almost no starting twist", sides=8, drum_r=24, high=22, twist=10, wall=.9), "Leaves out how stiff the creases are, so the push isn't predicted.")
