import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, w, t, W = v["arms"], v["arm_w"], v["arm_t"], math.radians(v["wrap"]); L = W * 13.8; q = math.radians(20); d = 8.6 * math.sin(q); strain = 50 * t * (4 * q / L + 6 * d / L ** 2); EI = 2000 * w * t ** 3 / 12; torque = n / 2 * (EI * (4 * q / L + 6 * d / L ** 2) + 8.6 * EI * (6 * q / L ** 2 + 12 * d / L ** 3)); push = torque / 21.4; pitch = 10.4 / (n * W / (2 * math.pi)); gap = min(pitch, 10.4) * .97 - w
    return strain, 1 <= push <= 3 and gap >= 1.2 and w >= 1.6 and t >= 1, dict(push_at_pad_n=push, gap_between_arms_mm=gap, arm_length_mm=L)
search(__file__, "Strain in the spring at 20 degrees of lean, percent (minimise)", "%", "lower", "Each spiral arm is a beam whose inner end is lifted and turned: end moment E I (4 q / L + 6 d / L^2). Three or more arms add up to the same stiffness in every direction (PETG, 2 GPa).",
 dict(arms=("Number of arms", "spider.part", 3, 5, 1, "int"), arm_w=("Arm width", "spider.part", 1.6, 4, .2, "mm"), arm_t=("Arm thickness", "spider.part", .8, 2, .1, "mm"), wrap=("Arm winding", "spider.part", 90, 330, 10, "deg")), score,
 ["1 to 3 N at the pad", "gap between arms at least 1.2 mm", "arms at least 1.6 mm wide and 1 mm thick"], dict(what="short arms, a quarter turn", arms=3, arm_w=3, arm_t=1, wrap=90), "The lid stops the stick near 20 degrees, which protects the spring.")
