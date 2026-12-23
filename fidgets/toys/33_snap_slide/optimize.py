import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    t, L, d, p, b = v["leaf"], v["span"], v["bite"], v["pitch"], v["tall"]; f = 192 * 2000 * b * t ** 3 / 12 * d / L ** 3; strain = 12 * t * d / L ** 2 * 100; peak = max(2 * f * (1 - math.cos(q)) / 2 * (d * math.pi / p * math.sin(q) + .25) / (1 - .25 * d * math.pi / p * math.sin(q)) for q in (k * math.pi / 60 for k in range(61)))
    crest = p * p / (4 * math.pi ** 2 * d / 2); drop = max(2 * f * (1 - math.cos(q)) / 2 * (d * math.pi / p * math.sin(q) - .25) for q in (k * math.pi / 60 for k in range(61)))
    return strain, 2 <= peak <= 4 and drop >= .6 and crest >= 1.5 and L / 2 >= 4 * p + 2.1 and L <= 46 and b <= 5 and d >= .6, dict(push_n=peak, pull_into_stop_n=drop, travel_mm=4 * p, crest_radius_mm=crest)
search(__file__, "Strain in the leaves, percent (minimise)", "%", "lower", "Leaf held at both ends and pushed at its middle: force 192 E I d / L^3, strain 12 t d / L^2 (PETG, 2 GPa). The slope of the notch and friction of 0.25 turn that into the push you feel.",
 dict(leaf=("Leaf thickness", "base.part", .8, 1.6, .1, "mm"), span=("Leaf length", "base.part", 34, 46, 1, "mm"), bite=("Notch depth", "base.part", .4, 1.2, .1, "mm"), pitch=("Stop to stop", "base.part", 3.5, 6, .25, "mm"), tall=("Leaf width", "base.part", 3.6, 5.4, .2, "mm")), score,
 ["push of 2 to 4 N", "pulls into a stop with at least 0.6 N after friction", "notch at least 0.6 mm deep", "crests round enough for the bump", "room for four steps of travel", "leaf at most 46 mm"], dict(what="short 36 mm leaves", leaf=1.2, span=36, bite=.8, pitch=4, tall=5), "Friction of printed plastic varies from about 0.15 to 0.35, so the push can differ by a third.")
