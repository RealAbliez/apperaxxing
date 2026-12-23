import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    d, t, w = v["drop"], v["arm_t"], v["wrap"]; L = math.hypot(math.radians(w) * 13.4, 5.2) - 1.5; press = d + .45; I = 3 * t ** 3 / 12; F = 3 * 12 * 2000 * I * press / L ** 3; strain = 3 * t * press / L ** 2 * 100
    return d, 4 <= F <= 9 and strain <= 2.0 and w <= 108 and d <= 3.2, dict(press_n=F, strain_pct=strain, arm_length_mm=L)
search(__file__, "Depth the key sits in its pocket, mm (maximise)", "mm", "higher", "Three curved arms held level at both ends: force 12 E I d / L^3 and strain 3 t d / L^2 each, pressed just past the pocket.",
 dict(drop=("Lock depth", "base.part", 1, 3.6, .1, "mm"), arm_t=("Arm thickness", "base.part", .8, 1.6, .1, "mm"), wrap=("Arm wrap", "base.part", 60, 115, 2, "deg")), score,
 ["press of 4 to 9 N", "spring strain at most 2 %", "arms don't touch each other", "at most 21 mm thick, which allows a 3.2 mm lock"], dict(what="shallow lock", drop=1.2, arm_t=.8, wrap=80), "Curved arms also twist, so a real one will be somewhat softer than this.")
