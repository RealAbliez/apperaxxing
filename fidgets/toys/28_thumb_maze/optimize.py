import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from shapes import maze
import numpy as np
def score(v):
    p, f, n = v["pitch"], v["foot_r"], v["neck_r"]; P = maze(p, sweep=(320, -250, 180))[2]; L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); D = 2 * (3 * p + f + 4.8); wall = p - 2 * f - .7; hold = f - n - .7; tilt = math.degrees(math.atan(.35 / 1.2))
    laps = max(0, int((36 - (f + 4.8)) / p) - 0); return L * (D <= 66), wall >= 1.2 and hold >= .4 and n >= 1.8 and D <= 66, dict(across_mm=D, wall_between_grooves_mm=wall, foot_overlap_mm=hold)
search(__file__, "Length of the path, mm (maximise)", "mm", "higher", "True length of the path. Walls, the foot's grip under the groove's edges and the disc's size come from the same numbers, with 0.35 mm of air all round.",
 dict(pitch=("Groove to groove", "cup.part", 6.5, 11, .1, "mm"), foot_r=("Foot radius", "cup.part", 2.2, 4, .1, "mm"), neck_r=("Neck radius", "cup.part", 1.4, 2.6, .1, "mm")), score,
 ["walls between grooves at least 1.2 mm", "foot still held on a loose print", "neck at least 3.6 mm thick", "at most 66 mm across"], dict(what="small, coarse disc", pitch=7, foot_r=2.6, neck_r=1.8), "It assumes the same three-ring path. Turns have a radius of half the spacing, which a fingertip follows easily.")
