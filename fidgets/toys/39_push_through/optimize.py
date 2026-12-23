import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, w, t, W = v["arms"], v["arm_w"], v["arm_t"], math.radians(v["wrap"]); L = W * 18; d = 12; strain = 300 * t * d / L ** 2; f = n * 12 * 2000 * w * t ** 3 / 12 * d / L ** 3; f /= 1 + .6 * (18 / L) * 2; pitch = 18 / (n * W / (2 * math.pi)); gap = min(pitch, 18) * .985 - w
    return strain, 3 <= f <= 6 and gap >= 1.2 and strain <= 1.6 and n >= 3 and w >= t * .8, dict(push_n=f, gap_between_arms_mm=gap, arm_length_mm=L)
search(__file__, "Strain in the arms at 12 mm, percent (minimise)", "%", "lower", "Each arm is a beam held level at both ends: strain 3 t d / L^2 and force 12 E I d / L^3, with a small allowance for twist (PETG, 2 GPa).",
 dict(arms=("Number of arms", "plate.part", 2, 5, 1, "int"), arm_w=("Arm width", "plate.part", 1.6, 4, .2, "mm"), arm_t=("Arm thickness", "plate.part", 1.2, 4, .2, "mm"), wrap=("Arm winding", "plate.part", 120, 420, 15, "deg")), score,
 ["push of 3 to 6 N", "gap between arms at least 1.2 mm", "strain at most 1.6 % (PETG yields near 3)", "at least 3 arms, so the middle stays level"], dict(what="short arms, a third of a turn", arms=3, arm_w=3, arm_t=2, wrap=120), "Twist in the arms makes the real push a little softer than this.")
