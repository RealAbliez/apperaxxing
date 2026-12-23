import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    p, l, s, L = v["plug_r"], v["lip"], v["slot"], v["deep"]; t = p - s / 2; d = l - .25 + .02; strain = 150 * t * d / L ** 2; I = .11 * p ** 4 * (t / p) ** 3; k = 3 * 2000 * I / L ** 3; pull = 2 * k * d * (math.tan(math.radians(45)) + .3) / (1 - .3) ; push = 2 * k * d * (math.tan(math.radians(33)) + .3) / (1 - .3 * .65)
    return pull, strain <= 2 and push <= 45 and s / 2 >= l - .02 and 6.5 - p - l - .45 >= 1.6 and L <= 9 and p - .8 - s / 2 >= .8 and d > 0, dict(strain_pct=strain, push_in_n=push, wall_round_joint_mm=6.5 - p - l - .45)
search(__file__, "Pull to take a joint apart, N (maximise)", "N", "higher", "Each half of the split plug is a short beam (PETG, 2 GPa): strain 3 t d / (2 L^2), with friction 0.3 on a 45 degree lip.",
 dict(plug_r=("Plug radius", "yellow.part", 2.2, 3.2, .1, "mm"), lip=("Lip", "yellow.part", .25, .7, .05, "mm"), slot=("Split", "yellow.part", .6, 1.4, .1, "mm"), deep=("Split depth", "yellow.part", 5, 10, .5, "mm")), score,
 ["strain at most 2 % on the way in", "pushes in with at most 45 N", "the split can close as far as the lip needs", "at least 1.6 mm of wall round the joint", "plug tips at least 0.8 mm thick"], dict(what="small 0.25 mm lip", plug_r=2.4, lip=.3, slot=.8, deep=8), "The turning feel depends on print finish. Work each joint round a few times.")
