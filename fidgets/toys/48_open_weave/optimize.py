import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    h, k = v["tile"] / 2, v["ear"]; c = h - k - .25; grow = 1 + (c / h) ** 2; wall = k - 2.8; closed = 8 * h
    return 100 * (grow - 1), wall >= 1.1 and closed <= 84 and closed * math.sqrt(grow) <= 100, dict(closed_mm=closed, open_mm=closed * math.sqrt(grow), turn_deg=math.degrees(math.atan(c / h)), wall_round_pin_mm=wall)
search(__file__, "Growth in area, percent (maximise)", "%", "higher", "Turning squares with hinges set in from the corners: spacing is 2 (h cos q + c sin q), widest when tan q = c / h.",
 dict(tile=("Tile size", "inner_a.part", 16, 24, .5, "mm"), ear=("Hinge ear radius", "inner_a.part", 3.9, 5, .1, "mm")), score,
 ["at least 1.1 mm of plastic round each pin's head", "at most 84 mm closed and 100 mm open"], dict(what="16 mm tiles", tile=16, ear=3.9), "Loose pins add a little sag. The sheet is stiff only when closed.")
