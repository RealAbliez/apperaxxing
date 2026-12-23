import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    g, b = v["gap"], v["tall"]; t = [v["t1"], v["t2"], v["t3"]]; a1, b1 = 31, 26; b2 = b1 - (g + t[0]) / 2 - .6; b3 = b2 - (g + t[1]) / 2 - .6; a2 = a1 - g - t[0] - 3.4; a3 = a2 - g - t[1] - 3.4; R = [(a1 + b1) / 2, (a2 + b2) / 2, (a3 + b3) / 2]; g1 = g; d = [2 * g + .55 * g, 1.55 * g, .55 * g]
    k = [2000 * b * x ** 3 / 12 / (.149 * r ** 3) for x, r in zip(t, R)]; e = [107 * q * x / r ** 2 for q, x, r in zip(d, t, R)]; step = [k[0], k[0] + k[1], sum(k)]; f = [k[0] * g, k[0] * 2 * g + k[1] * g, k[0] * d[0] + k[1] * d[1] + k[2] * d[2]]
    return min(step[1] / step[0], step[2] / step[1]), max(e) <= 2 and 2 <= f[0] <= 6 and f[2] <= 45 and a3 - t[2] >= 5 and b >= 10, dict(first_step_n=f[0], second_step_n=f[1], full_squeeze_n=f[2], worst_strain_pct=max(e), travel_mm=d[0])
search(__file__, "Smallest jump in firmness from one step to the next, times (maximise)", "x", "higher", "Each loop is treated as a thin ring squeezed across: stiffness E I / (0.149 R^3), strain 1.07 d t / R^2 (PETG, 2 GPa). Loops add up as each gap closes.",
 dict(t1=("Outer loop", "loops.part", .8, 2, .1, "mm"), t2=("Middle loop", "loops.part", .8, 2, .1, "mm"), t3=("Inner loop", "loops.part", .8, 2, .1, "mm"), gap=("Gap", "loops.part", 2, 5, .2, "mm"), tall=("Height", "loops.part", 8, 16, 1, "mm")), score,
 ["strain at most 2 % in every loop (PETG)", "first step 2 to 6 N, easy for anyone", "full squeeze at most 45 N", "room inside the inner loop", "at least 10 mm tall"], dict(what="three equal 1 mm loops", t1=1.2, t2=.8, t3=.8, gap=3, tall=12), "Loops are ovals, not circles, so the real forces can be off by a quarter.")
