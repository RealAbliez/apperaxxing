import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from meadow import field
def score(v):
    p, h, d = v["pitch"], v["high"], v["thick"]; tip = .55 * h; I = math.pi * d ** 4 / 64; one = 3 * 26 * I * tip / h ** 3; under = math.pi * 7.5 ** 2 / (p * p * .99); strain = 150 * d * tip / h ** 2; gap = .93 * p - d - .4; sag = math.sqrt(26 * I / (1.21e-8 * math.pi * d * d / 4 * h ** 4)); shake = h / d
    return one * under, gap >= 1.2 and shake <= 7 and strain <= 20 and under >= 6 and h >= 10 and d >= 1.6, dict(each_stalk_n=one, stalks_under_thumb=under, strain_pct=strain, gap_mm=gap, slenderness=shake, stalks=len(field(p, h)))
search(__file__, "Force to stroke the field, N (minimise)", "N", "lower", "Every stalk is a round post pushed at its tip: force 3 E I d / L^3, strain 3 t d / (2 L^2) (TPU, 26 MPa), times the number of stalks under a thumb pad.",
 dict(pitch=("Stalk to stalk", "meadow.part", 3.6, 7, .1, "mm"), high=("Middle height", "meadow.part", 8, 18, 1, "mm"), thick=("Stalk thickness", "meadow.part", 1.6, 3, .1, "mm")), score,
 ["height at most 7 times the thickness, so the stalks print upright", "at least 6 stalks under a thumb, so it feels like a field", "gaps at least 1.2 mm", "strain at most 20 % (TPU)", "at least 10 mm tall and 1.6 mm thick"], dict(what="thick 3 mm stalks", pitch=5.2, high=12, thick=3), "Rubbing between stalks is left out, and makes the stroke a little firmer.")
