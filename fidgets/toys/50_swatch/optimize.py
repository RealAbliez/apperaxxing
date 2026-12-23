import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    p, b, a = v["pitch"], v["bar"], v["air"]; reach = b / 2 + a + 1.5; up = math.degrees(math.atan(2 * a * .92 / reach)); foot = 1.2 + a + b / 2; floor = math.hypot(p / 2 - 2.9, 0) - math.hypot(b / 2, foot); tall = 2.4 + 4 * a + b + 1.6
    inside = math.degrees(2 * math.atan((p / 2 - 5.3) / foot)); bend = min(up, inside, 30); return bend, a >= .45 and b >= 1.6 and floor >= .4 and p <= 14 and tall <= 9, dict(bend_deg=bend, thick_mm=tall, sheet_mm=6 * p, drape_radius_mm=p / (2 * math.sin(math.radians(bend / 2))))
search(__file__, "How far each seam folds, degrees (maximise)", "deg", "higher", "Where parts first touch when a seam folds smooth side out: the loop's end against the next tile, and the feet of two neighbours against each other.",
 dict(pitch=("Link to link", "link.part", 11, 16, .25, "mm"), bar=("Bar", "link.part", 1.4, 2.4, .1, "mm"), air=("Air", "link.part", .35, .7, .05, "mm")), score,
 ["gaps at least 0.45 mm, so links print apart", "bars at least 1.6 mm (four lines)", "at most 14 mm from link to link", "at most 9 mm thick"], dict(what="2 mm bars with 0.35 mm of air", pitch=13, bar=2, air=.35), "Bridges under the tiles are 3 to 4 mm long. Turn cooling up.")
