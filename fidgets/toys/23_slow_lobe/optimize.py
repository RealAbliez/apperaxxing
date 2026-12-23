import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, e, r = int(v["pins"]), v["wobble"], v["pin_r"] + .2; R = 19.0; k1 = e * n / R; rho = 99
    if k1 >= .97: return e, False, {}
    for i in range(121):                                # radius of curvature of the epitrochoid, before the pin's radius is taken off
        q = math.pi * i / 120; num = (1 + k1 * k1 - 2 * k1 * math.cos(q)) ** 1.5; den = k1 * (n + 1) * math.cos(q) - (1 + n * k1 * k1); rho = min(rho, abs(R * num / den) if den < 0 else 99) if den else rho
    web = min(11.2 - 1.7 - e - .2 - 6.05, 5.8 - e - 3.65); rim = R - r - e - (11.2 + 1.7 + e + .2); gap = 2 * R * math.sin(math.pi / n) - 2 * v["pin_r"]
    return e, rho >= r + .8 and web >= .85 and rim >= .85 and k1 <= .8 and gap >= 4 and v["pin_r"] >= 1.8 and n >= 9, dict(sharpness_ratio=k1, tightest_lobe_mm=rho - r, thinnest_web_mm=min(web, rim), turns_per_lid_turn=n - 1)
search(__file__, "Wobble of the disc, mm each way (maximise)", "mm", "higher", "Curvature of the epitrochoid behind the lobes, less the pin's radius: no cusp or undercut may form. Webs in the hub and round the six holes come from the same numbers.",
 dict(pins=("Fixed pins", "base.part", 7, 14, 1, ""), wobble=("Wobble", "base.part", .5, 2, .05, "mm"), pin_r=("Pin radius", "base.part", 1.5, 3, .1, "mm")), score,
 ["lobes no sharper than 0.8 mm", "shape ratio at most 0.8, for even contact", "webs at least 0.85 mm", "at least nine pins, for a real slow-down", "pins at least 3.6 mm thick"], dict(what="shallow lobes", pins=11, wobble=.6, pin_r=2), "0.2 mm of clearance all round adds a little rattle that the model leaves out.")
