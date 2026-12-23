import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    m, z = v["m"], int(v["z"]); a = math.radians(25); stroke = 2 * m * z; out = m * z + 1.25 * m + 4.2; under = z >= 2 / math.sin(a) ** 2
    tip = lambda n: math.degrees(math.acos(n * math.cos(a) / (n + 2))); clash = 2 * z - z >= 12; hub = m * z / 2 - 1.25 * m - 4.1; tooth = 1.57 * m - .4
    return stroke, under and clash and 2 * out + 2.8 <= 58 and hub >= 1.6 and tooth >= 1.25, dict(across_mm=2 * out + 2.8, plastic_round_hub_mm=hub, tooth_mm=tooth)
search(__file__, "Straight stroke of the button, mm (maximise)", "mm", "higher", "Stroke is the ring's pitch diameter. Undercut limit 2 / sin^2 of the pressure angle, tip clash limit of 12 teeth between ring and gear, and the wall outside the ring.",
 dict(m=("Tooth module", "body.part", .8, 1.6, .02, "mm"), z=("Teeth on the rolling gear", "body.part", 10, 26, 1, "")), score,
 ["no undercut teeth", "ring and gear differ by at least 12 teeth, so tips don't clash", "at most 58 mm across", "1.6 mm of plastic round the hub", "teeth at least 1.25 mm thick"], dict(what="18 teeth at module 0.9", m=.9, z=18), "Backlash lets the button stray about 0.2 mm from the line, which the slot hides.")
