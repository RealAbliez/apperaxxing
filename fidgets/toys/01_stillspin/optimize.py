import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    R, a, o, h = v["pitch_r"], v["roller_r"], v["rim_r"], v["tall"]; i = R + a + .5 - .9            # mean inside radius of the rim, mm
    m = 1.27e-6 * .85 * math.pi * (o * o - i * i) * h; I = .5 * m * (o * o + i * i) * 1e-6           # kg, kg m2 (85 % solid)
    w = min(1.0 / (o * 1e-3), math.sqrt(2 * .02 / I)); drag = .16 * m * 9.81 * R * 1e-3 * .25 + 9e-6 * a / 4      # a fingertip at 1 m/s, or 20 mJ if that comes first; weight slides on the V flanks, plus grease-free rolling
    n = math.floor(math.pi / math.asin(min(1, (a + .25) / R))); t = I * w / drag; grams = m * 1000
    ok = n >= 10 and R - a - .5 >= 9 and o - (R + a + .5) >= 6 and grams <= 32 and a - 1.8 >= 2.2 and h >= 2 * (1 + 1.8) + 4 and o <= 29.5
    return t, ok, dict(rim_g=grams, start_rev_s=w / 6.283, rollers_that_fit=n)
search(__file__, "Glide after one flick, s (maximise)", "s", "higher", "Rim inertia from its section, a flick at 1 m/s or 20 mJ, whichever comes first, and Coulomb drag from the rim's weight sliding on the V flanks (friction 0.16) plus a small rolling loss.",
 dict(roller_r=("Roller radius", "hub.part", 3.6, 5, .2, "mm"), pitch_r=("Roller circle", "hub.part", 12, 17, .5, "mm"), rim_r=("Rim radius", "hub.part", 24, 30, .5, "mm"), tall=("Height", "hub.part", 9.6, 13, .4, "mm")), score,
 ["ten rollers with 0.5 mm between them", "hub wide enough for a snap-in finger pad", "rim at least 6 mm thick", "rim at most 32 g", "roller necks at least 2.2 mm", "under 59 mm across"],
 dict(what="slim rim, usual proportions", roller_r=4.2, pitch_r=16, rim_r=26, tall=10), "Air drag and wobble are left out, and real printed friction varies a lot from printer to printer.")
