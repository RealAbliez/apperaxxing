import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from latch import sizes
def score(v):
    g = sizes(v); t, w = v["spring_t"], v["arm_w"]; L = math.radians(330 * .9) * 10.3; d = g["press"] + v["preload"]; strain = 300 * t * d / L ** 2; k = 3 * 12 * 2000 * w * t ** 3 / 12 / L ** 3; full, low = k * d, k * (v["preload"] + g["D"]); s = math.radians(v["slope"]); mu = .25
    turn = low * (math.sin(s) * math.cos(s) - mu * math.cos(s) ** 2) - low * .12 ; push = full * 1.35; pitch = 10.6 / (3 * 330 / 360); gap = pitch * .97 - w
    return turn, strain <= 2 and push <= 9 and gap >= 1.1 and g["cap"] <= 35 and k * v["preload"] >= .5 and g["D"] >= 2.4 and v["slope"] <= 34, dict(push_n=push, strain_pct=strain, stroke_mm=g["press"], tall_mm=g["cap"], stands_out_mm=g["D"], arm_gap_mm=gap)
search(__file__, "Force left over to turn the ring, N (maximise)", "N", "higher", "Spring force on a slope, less friction of 0.25 on the teeth and on the spring's rim. The spring is three beams held level at both ends (PETG, 2 GPa).",
 dict(slope=("Tooth slope", "base.part", 22, 36, 1, "deg"), lift=("Height it pops up", "base.part", 2, 4, .2, "mm"), preload=("Spring preload", "base.part", 1, 3, .2, "mm"), spring_t=("Spring thickness", "base.part", 1.2, 2.4, .1, "mm"), arm_w=("Arm width", "base.part", 1.4, 2.6, .1, "mm")), score,
 ["push of at most 9 N", "spring strain at most 2 %", "at most 35 mm tall", "gaps in the spring at least 1.1 mm", "pops up at least 2.4 mm, so you can feel which way it is"], dict(what="gentle 22 degree teeth", slope=22, lift=2.6, preload=1.6, spring_t=1.6, arm_w=1.8), "Sand or smooth the saw-teeth if a print catches. A drop of silicone oil helps.")
