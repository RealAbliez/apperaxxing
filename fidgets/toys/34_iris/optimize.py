import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, s, h = v["leaves"], v["open_r"], v["pin_r"]; q = math.pi / n; wide = 2 * s * math.cos(q); turn = 2 * math.degrees(math.atan(s / 2 / h)); across = 2 * (h + 12); lip = h - 3.6 - s; push = math.degrees(math.atan(s / 2 / h)); land = h * math.tan(q) - 2.5 - 1.7 / math.cos(q); web = 2 * h * math.sin(q) - s - 1.8 - 3.5
    return wide, across <= 66 and lip >= 1.5 and turn <= 40 and land >= 2 and web >= 1.2 and n >= 6, dict(rim_turn_deg=turn, across_mm=across, leaf_beside_peg_mm=land, wall_between_guides_mm=web, ring_covers_mm=lip)
search(__file__, "Width of the opening, mm (maximise)", "mm", "higher", "Exact geometry of wedge leaves that slide along each other's edges: the opening is a regular polygon. The rim's twist follows from a peg in a straight guide and a radial slot.",
 dict(leaves=("Number of leaves", "base.part", 5, 8, 1, "int"), open_r=("Slide of each leaf", "base.part", 8, 18, .25, "mm"), pin_r=("Peg distance", "base.part", 18, 25, .5, "mm")), score,
 ["at most 66 mm across", "rim turns at most 40 degrees", "leaves stay under the rim when open", "at least 2 mm of leaf on each side of its peg", "walls between guides at least 1.2 mm", "at least 6 leaves, so it reads as an eye"], dict(what="eight leaves with a small slide", leaves=8, open_r=9.5, pin_r=21), "The leaves need clean, straight edges. Lift marks on them would drag.")
