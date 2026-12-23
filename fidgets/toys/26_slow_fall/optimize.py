import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    p, r, H = v["lead"], v["core_r"], v["tall"]; lam = math.atan(p / (2 * math.pi * r)); d = H - 11.4; k = 13.6
    def fall(mu):
        q = lam - math.atan(mu)
        if q <= 0: return 99
        return math.sqrt(2 * d / (9810 * (math.tan(q) / math.tan(lam)) / (1 + (2 * math.pi * k / p) ** 2 * math.tan(q) / math.tan(lam))))          # weight less what friction eats, against the ring's mass and spin
    t = fall(.25); margin = math.degrees(lam - math.atan(.35))
    return t, margin >= 9 and H <= 50 and 7 <= r <= 10 and 360 / p * 9.3 * math.pi / 180 <= 1.75, dict(fall_s=t, fall_slippery_s=fall(.15), fall_rough_s=fall(.35), degrees_above_sticking=margin)
search(__file__, "Time to spin down at middling friction, s (maximise)", "s", "higher", "A ring sliding down a steep screw: gravity along the twist, less friction, against the ring's mass and its spin. Friction from 0.15 to 0.35.",
 dict(lead=("Travel for each turn", "column.part", 20, 70, 1, "mm"), core_r=("Column radius", "column.part", 6, 12, .5, "mm"), tall=("Column height", "column.part", 36, 56, 2, "mm")), score,
 ["at least 9 degrees steeper than the angle where a rough print would stick", "column 14 to 20 mm thick, leaving weight in the ring", "at most 50 mm of column", "twist gentle enough to print without supports"], dict(what="steep 60 mm twist", lead=60, core_r=8, tall=46), "The first idea was a two second fall. This physics shows that a free ring can't be that slow without sticking on some prints, so about a quarter of a second is the honest best.")
