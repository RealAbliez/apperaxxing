import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, p, r = int(v["n"]), v["pitch"], v["drum_r"]; R = r + 2.75; ripple = R * (1 - math.sqrt(max(0, 1 - (p / 2 / R) ** 2))); L = (n * p - 2 * math.pi * R) / 2; long = L + 2 * (R + 5.4); tall = 2 * (R + 5.4)
    return ripple, L >= 2 * r + 6 and long <= 76 and tall <= 36 and p >= 8.6 and ripple >= .3, dict(length_mm=long, height_mm=tall, drum_centres_mm=L)
search(__file__, "Rise and fall felt by the thumb, mm (minimise)", "mm", "lower", "Chordal rise of a rigid slat of the given pitch going round a drum, on a belt whose length must close exactly.",
 dict(n=("Slats", "chassis.part", 12, 22, 1, ""), pitch=("Hinge to hinge", "chassis.part", 7, 12, .25, "mm"), drum_r=("Drum radius", "chassis.part", 6, 13, .25, "mm")), score,
 ["ripple no less than 0.3 mm, so the thumb can still feel each slat", "at most 76 mm long and 36 mm tall", "pitch at least 8.6 mm, so a 2.6 mm hinge bar and its hook fit", "room for a spine between the drums"],
 dict(what="twelve coarse slats", n=12, pitch=12, drum_r=9), "The slats' own rounded tops add a finer patter that isn't counted.")
