import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    q, L, t, d = v["grow"] ** 3, v["leaf_len"], v["leaf_t"], v["travel"]; T = [t * v["grow"] ** k for k in range(4)]; F = [3 * 2000 * 16.4 * x ** 3 / 12 * d / L ** 3 for x in T]; worst = 1.5 * T[-1] * d / L ** 2 * 100
    return q, F[0] >= 1.2 and F[-1] <= 6 and worst <= 1.1 and L <= 26 and d >= 2.4, dict(softest_n=F[0], firmest_n=F[-1], worst_strain_pct=worst, thickest_mm=T[-1])
search(__file__, "Step in push from one key to the next (maximise)", "x", "higher", "Four tip-loaded leaves whose thickness grows by the cube root of the step, so that every key has the same travel.",
 dict(grow=("Thickness ratio", "base.part", 1, 1.3, .01, "x"), leaf_len=("Leaf length", "base.part", 18, 30, 1, "mm"), leaf_t=("Softest leaf", "base.part", .8, 1.5, .05, "mm"), travel=("Travel", "base.part", 2, 4, .2, "mm")), score,
 ["softest key at least 1.2 N", "firmest key at most 6 N", "strain in the thickest leaf at most 1.1 %", "leaves at most 26 mm, so the keys reach the fingertips", "at least 2.4 mm of travel"], dict(what="four equal leaves", grow=1, leaf_len=24, leaf_t=1, travel=3), "Leaf thickness matters as its cube: a slicer that rounds 1.05 mm to 0.9 mm would shift a whole step. Check the first print.")
