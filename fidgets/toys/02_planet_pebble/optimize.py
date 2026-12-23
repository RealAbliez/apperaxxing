import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    m, lash, lean, h = v["m"], v["lash"], v["lean"], v["tall"]; al = math.atan(math.tan(math.radians(25)) / 1); rb = lambda z: z * m / 2 * math.cos(al)
    e = lambda a, b: (math.sqrt((a * m / 2 + m) ** 2 - rb(a) ** 2) + math.sqrt((b * m / 2 + m) ** 2 - rb(b) ** 2) - (a + b) * m / 2 * math.sin(al)) / (math.pi * m * math.cos(al))
    face = h / 2 * math.tan(math.radians(lean)) / (math.pi * m); total = e(12, 12) + face; gap = lash / 2 * math.cos(math.radians(lean)) * math.cos(al) * 2; size = 2 * (18 * m + 1.25 * m + 2.6)
    return total, gap >= .32 and size <= 54 and lean <= 32 and m >= 1.2 and h <= 15 and m * 1.57 - lash >= 1.2 and h / 2 * math.tan(math.radians(lean)) <= 3.3, dict(gap_mm=gap, pebble_mm=size, transverse=e(12, 12), overlap=face)
search(__file__, "Average number of teeth carrying the load (maximise)", "teeth", "higher", "Transverse contact ratio from the involute geometry of the two 12-tooth pair at 25 degrees, plus the overlap that the slanted teeth add.",
 dict(m=("Module", "ring.part", 1, 1.5, .05, "mm"), lash=("Backlash", "ring.part", .3, .6, .05, "mm"), lean=("Lean of the teeth", "ring.part", 0, 34, 1, "deg"), tall=("Height", "ring.part", 10, 15, 1, "mm")), score,
 ["gap across the teeth at least 0.32 mm so they print free", "pebble at most 54 mm across its narrow side", "tooth at least 1.2 mm thick", "overhang on the teeth under 32 degrees", "15 mm tall at most", "the V no deeper than 3.3 mm"],
 dict(what="straight teeth, same size", m=1.3, lash=.4, lean=0, tall=14), "Assumes true tooth shapes. A real print's seams and blobs decide how smooth the first hundred turns are.")
