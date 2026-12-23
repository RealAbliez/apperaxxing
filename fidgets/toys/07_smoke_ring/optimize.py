import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, r, R = int(v["beads"]), v["bead_r"], v["ring_r"]; q = math.tan(math.pi / n); rim = (R - r + 1) * q - .22; gap = 2 * ((R + r - 1) * q - rim); long = 2 * (R - 4.42) * q - .44
    return gap, n % 2 == 0 and 2 * rim >= 3.4 and 2 * (R + r) <= 74 and R - r >= 8 and long >= 7 and r >= 11, dict(rim_mm=2 * rim, across_mm=2 * (R + r), hole_mm=2 * (R - r), bead_length_mm=long)
search(__file__, "Gap between beads round the outside, mm (minimise)", "mm", "lower", "Largest bead of revolution that clears the mid-plane to its neighbour at the inside of the ring, with 0.44 mm of air, worked out exactly.",
 dict(beads=("Beads", "core.part", 10, 20, 1, ""), bead_r=("Bead radius", "core.part", 9, 16, .5, "mm"), ring_r=("Ring radius", "core.part", 20, 28, .5, "mm")), score,
 ["bead rims at least 3.4 mm thick", "at most 74 mm across", "hole at least 16 mm, so no fingertip is nipped", "beads at least 7 mm long on the core so they don't tilt and bind", "beads at least 22 mm across, for a real grip"],
 dict(what="ten fat beads", beads=10, bead_r=13, ring_r=24), "Only geometry: how freely beads turn depends on how clean the printed core is.")
