import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    h, g, b = v["tall"], v["gap"], v["bite"]; w = 20.2; corner = math.hypot(w - 2.2, h / 2 - 2.2) + 2.2 - w              # how far a turning ring's rounded edge swings out
    air = g - corner; hold = b - .2 - .05; flex = 3 * 4.2 * (b + g - .7) / (2 * 30 ** 2) * 100                              # slack left on a loose print; strain to pop a ring out
    wall = 4.2 - b - .45
    return hold, air >= .3 and wall >= 1.8 and h >= 2 * (b + g + 1.8) - 1 and h >= 9 and g * .707 >= .3 and flex < 2.5, dict(turning_air_mm=air, wall_behind_cup_mm=wall, pop_out_strain_pct=flex)
search(__file__, "Pivot still held in its cup on a loose print, mm (maximise)", "mm", "higher", "Swing of each ring's rounded edge as it turns, the cone and cup geometry, and the bending strain needed to spring a ring out.",
 dict(tall=("Height", "ring_a.part", 8, 13, .5, "mm"), gap=("Air between rings", "ring_a.part", .4, 1.2, .05, "mm"), bite=("Pivot depth", "ring_a.part", .8, 2.4, .05, "mm")), score,
 ["0.3 mm of air left as a ring turns past its neighbour", "1.8 mm of wall behind each cup", "at least 9 mm tall, to grip", "cone gap prints free", "pop-out strain under 2.5 %"],
 dict(what="taller rings, shallow pivots", tall=12, gap=.8, bite=1), "Treats the rings as stiff except where they spring apart, and leaves out how rough the printed cones are.")
