import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, h, L, t = int(v["teeth"]), v["tooth_h"], v["pawl_len"], v["pawl_t"]; b = 10.1; F = 3 * 2000 * b * t ** 3 / 12 * h * .6 / L ** 3; strain = 1.5 * t * h / L ** 2 * 100; pitch = 2 * math.pi * 18.4 / n
    a = math.atan(h / pitch); torque = 3 * F * math.tan(a + .25) * 17.6; third = h / 3
    return 3 * n, 8 <= torque <= 22 and strain <= 1.2 and third >= .38 and h / pitch <= .4 and pitch - h * 1.2 >= 1.9 and n % 3 == 0 and L <= 19 and F >= .5, dict(torque_nmm=torque, pawl_force_n=F, strain_pct=strain, smallest_step_mm=third)
search(__file__, "Ticks in one turn (maximise)", "ticks", "higher", "Pawls as cantilevers riding a printed ramp with friction of 0.25; three pawls set a third of a tooth apart so that one drops at every third.",
 dict(teeth=("Teeth", "core.part", 15, 36, 3, ""), tooth_h=("Tooth height", "core.part", .8, 2, .1, "mm"), pawl_len=("Pawl length", "core.part", 10, 19, 1, "mm"), pawl_t=("Pawl thickness", "core.part", .8, 1.6, .1, "mm")), score,
 ["thumb torque 8 to 22 N·mm", "pawl strain at most 1.2 %", "pawls' heights differ by at least 0.38 mm, more than print error", "ramp under 22 degrees", "at least 1.9 mm of flat tooth to catch on", "each pawl pushes at least 0.5 N"], dict(what="one pawl on 24 teeth", teeth=8, tooth_h=1.4, pawl_len=15, pawl_t=1), "The baseline counts one pawl on 24 teeth as 24 ticks. Friction on a new print is higher until the ramps polish.")
