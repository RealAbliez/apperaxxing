import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from race import train
def score(v):
    f, R, L = v["foot"], v["turn_r"], v["run"]; P = 2 * L + 2 * math.pi * R; n = int(P / (2 * f + .12)); wide, deep = L + 2 * R + 2 * f + 6.3, 2 * R + 2 * f + 6.3; ok = wide <= 72 and deep <= 46 and R - f >= 5.6 and f >= 4 and P >= 120
    rough = P - n * 2 * f
    if not ok or rough < .1 * n or rough > 3.2: return rough, False, dict(beads=n)
    g = [train(k * P / n / 6, n, R, L)[1] - 2 * f for k in range(6)]; slack = n * min(g)
    return slack, min(g) >= .10, dict(beads=n, slack_least_mm=slack, slack_most_mm=n * max(g), gap_each_mm=min(g), wide_mm=wide, deep_mm=deep)
search(__file__, "Slack in the whole train at its tightest, mm (minimise)", "mm", "lower", "Beads touch in a straight line, not along the curve, so the train is longest on the bends. The true spacing is solved at six places along the track.",
 dict(foot=("Bead foot radius", "base.part", 3.6, 5.4, .1, "mm"), turn_r=("Turn radius", "base.part", 11, 17, .5, "mm"), run=("Straight length", "base.part", 12, 30, 1, "mm")), score,
 ["at least 0.10 mm between beads everywhere", "at most 72 by 46 mm", "island wide enough for its posts", "at least 120 mm of track, a full finger circle", "bead feet at least 8 mm across"], dict(what="beads picked by eye", foot=4.4, turn_r=14, run=22), "A printer that makes beads 0.1 mm too big would use up the slack. If the train is tight, scale the beads to 99 percent.")
