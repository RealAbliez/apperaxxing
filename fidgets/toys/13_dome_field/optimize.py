import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    a, h, t = v["dome_r"], v["dome_h"], v["dome_t"]; R = (a * a + h * h) / (2 * h); lam = 2 * (3 * (1 - .48 ** 2)) ** .25 * math.sqrt(h / t); strain = 2 * t / R * 100
    push = lambda q: 1.9 * 26 * q ** 2.5 * math.sqrt(h) / (R * (1 - .48 ** 2) ** .75)                   # Pogorelov: ridge running to the rim
    wide = 2 * (2 * a + 4.6 + a + 4)
    return h / t, lam >= 5.8 and strain <= 18 and 4 <= push(t) and push(t + .2) <= 16.5 and wide <= 69 and h <= .62 * a, dict(soft_push_n=push(t), firm_push_n=push(t + .2), strain_pct=strain, shell_number=lam, pad_mm=wide)
search(__file__, "Dome height over thickness (maximise)", "x", "higher", "Thin spherical caps held at the rim: the shell number 2 (3(1 - v^2))^0.25 sqrt(h / t) decides whether a dome stays inside out, and Pogorelov's ridge gives the push. TPU 95A at 26 MPa.",
 dict(dome_r=("Dome radius", "pad.part", 7, 11, .25, "mm"), dome_h=("Dome height", "pad.part", 3, 7, .1, "mm"), dome_t=("Thinnest dome", "pad.part", .8, 1.4, .1, "mm")), score,
 ["shell number at least 5.8, so it stays popped", "strain at most 18 %, for 25 % TPU", "pushes between 4 and 16.5 N", "pad at most 69 mm across", "domes no steeper than the print allows"], dict(what="shallow button dome", dome_r=8.5, dome_h=3.2, dome_t=.8), "The force is a thin-shell estimate; a printed dome's seams and true thickness could move it by a third either way.")
