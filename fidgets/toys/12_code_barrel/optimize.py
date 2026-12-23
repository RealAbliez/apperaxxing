import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    t, L, d = v["arm_t"], v["arm_len"], v["notch"]; b = 32; q = d - .17; F = 3 * 2000 * b * t ** 3 / 12 * q / L ** 3; strain = 1.5 * t * q / L ** 2 * 100
    x = math.sqrt(1.6 ** 2 - (1.6 - d) ** 2); a = math.atan2(1.6 - d, x); a = math.pi / 2 - a; torque = F * 11.4 * math.tan(min(1.2, a * .8 + .25)); r = 11.4 - d - .9 - t / 2
    return strain, 14 <= torque <= 32 and d >= .6 and L / r <= 1.32 and t >= .8, dict(torque_nmm=torque, spring_force_n=F, sweep_deg=math.degrees(L / r))
search(__file__, "Strain in a spring at each click (minimise)", "%", "lower", "Each spring as a cantilever the full height of the stack; click torque from the slope of a round notch with friction 0.25.",
 dict(arm_t=("Spring thickness", "core.part", .8, 1.4, .1, "mm"), arm_len=("Spring length", "core.part", 8, 14, .5, "mm"), notch=("Notch depth", "core.part", .4, 1.2, .05, "mm")), score,
 ["click torque 14 to 32 N·mm", "notches at least 0.6 mm deep, to be felt through a print", "each spring fits its quarter of the core"], dict(what="10 mm springs of the same thickness", arm_t=.8, arm_len=10, notch=.65), "A bump near one end of a tall spring twists it a little, so the top and bottom rings will feel slightly softer.")
