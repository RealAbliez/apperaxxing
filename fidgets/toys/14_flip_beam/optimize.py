import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    L, t, h, b = v["span"], v["leaf"], v["rise"], v["deep"]; E = 2000; I = b * t ** 3 / 12; push = 2 * 1480 * E * I * h / L ** 3; back = push / 2; strain = 2 * math.pi ** 2 * t * h / L ** 2 * 100
    return 2 * h, h / t >= 2.6 and 3 <= push <= 7 and back >= 1.5 and strain <= 1.6 and L + 11 <= 86 and b >= 5, dict(push_n=push, return_push_n=back, strain_pct=strain, rise_over_thickness=h / t)
search(__file__, "Jump between the two resting places, mm (maximise)", "mm", "higher", "Thin-beam theory for a leaf made in its first buckled shape and held from twisting (two leaves tied at mid span): peak push 1480 E I h / L^3 per leaf, and half that to go back.",
 dict(span=("Leaf span", "ring.part", 40, 80, 1, "mm"), leaf=("Leaf thickness", "ring.part", .8, 1.2, .1, "mm"), rise=("Leaf rise", "ring.part", 1.4, 4, .1, "mm"), deep=("Leaf width", "ring.part", 4, 9, 1, "mm")), score,
 ["rise at least 2.6 times the thickness (it needs 2.31 to stay put)", "peak push 3 to 7 N", "at least 1.5 N to send it back", "leaf strain at most 1.6 %", "at most 86 mm wide", "leaves at least 5 mm wide"], dict(what="short leaves of the usual 50 mm", span=50, leaf=.8, rise=1.5, deep=5), "Theory for ideal leaves with rigid ends. Printed plastic creeps, so leave it in either resting place, never held halfway.")
