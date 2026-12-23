import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    q, b, w = v["vee"], v["base_wall"], v["wide"]; T = b + .5 + q + 1.6; hold = q - .5 - .1; side = (w - .8 - 2 * q) / 2            # mm of V still overlapping on a loose print; plain land each side
    stiff = b * w                                                                                                                       # mm2 of ring section
    return T, hold >= .65 and side >= 1.2 and b >= 1.2 and stiff >= 10.5 and w <= 9.5, dict(hold_mm=hold, land_mm=side, section_mm2=stiff)
search(__file__, "Thickness on the finger, mm (minimise)", "mm", "lower", "Radial stack of ring wall, printed gap, V ridge and band wall, with the overlap of the V worked out for a printer that lands 0.05 mm short on both faces.",
 dict(vee=("Height of the V", "ring.part", .8, 2, .05, "mm"), base_wall=("Ring wall", "ring.part", 1, 2, .05, "mm"), wide=("Width", "ring.part", 6, 11, .5, "mm")), score,
 ["V still overlaps by 0.65 mm on a loose print", "1.2 mm of level land each side of the V", "ring wall at least 1.2 mm, three printed lines", "ring section at least 10.5 mm2 so it doesn't snap", "at most 9.5 mm wide"],
 dict(what="usual 2 mm walls, 1.8 mm V", vee=1.8, base_wall=2, wide=9), "Counts size only. Skin feel, sweat and swelling fingers aren't in it.")
