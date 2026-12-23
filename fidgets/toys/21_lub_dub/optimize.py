import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

from shapes import heart
def score(v):
    A, B, w, r0 = v["strong"], v["weak"], v["wide"], v["start_r"]; h = [heart(q, A, B, w) for q in range(0, 361, 2)]; s = [(b - a) / math.radians(2) for a, b in zip(h, h[1:])]; r = [r0 + x for x in h]
    pa = max(math.degrees(math.atan(abs(d) / q)) for d, q in zip(s, r)); c = 99
    for i in range(1, len(h) - 1):
        d1 = (r[i + 1] - r[i - 1]) / math.radians(4); d2 = (r[i + 1] - 2 * r[i] + r[i - 1]) / math.radians(2) ** 2; k = (r[i] ** 2 + 2 * d1 ** 2 - r[i] * d2) / (r[i] ** 2 + d1 ** 2) ** 1.5; c = min(c, 1 / abs(k) if k else 99)
    rest = 360 - w - .75 * w - 12
    return A, pa <= 30 and c >= 2.9 and r0 + A + 2.22 <= 17.2 and r0 - 2.22 >= 6.6 and .5 <= B / A <= .62 and rest >= 120, dict(pressure_angle_deg=pa, tightest_curve_mm=c, rest_deg=rest)
search(__file__, "Strong beat, mm (maximise)", "mm", "higher", "Lift from smooth 64 u^3 (1 - u)^3 pulses; pressure angle and tightest curve of the groove's centre line, checked every 2 degrees.",
 dict(strong=("Strong beat", "wheel.part", 2, 5, .2, "mm"), weak=("Soft beat", "wheel.part", 1, 3.4, .2, "mm"), wide=("Turn for the strong beat", "wheel.part", 70, 150, 5, "deg"), start_r=("Groove radius at rest", "slider.part", 9, 13, .5, "mm")), score,
 ["pressure angle at most 30 degrees", "groove curves no tighter than 2.9 mm, so a 2 mm pin can follow", "soft beat half to 0.62 of the strong one", "at least a third of a turn of rest", "groove stays inside the wheel"], dict(what="narrow 90 degree beat", strong=2.6, weak=1.4, wide=90, start_r=11), "The beat's speed is set by your thumb. 0.2 mm of play in the groove softens the turn from push to pull.")
