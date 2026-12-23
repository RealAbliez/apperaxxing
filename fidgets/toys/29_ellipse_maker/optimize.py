import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    d, l, w, h = v["reach"], v["slider_l"], v["slot_w"], v["half"]; base_w = w + 2 * 3.6 * .6; gap = base_w + .6; tilt = math.degrees(math.atan(2 * .3 / l)); held = (l - gap) / 2                       # guide left on each side of the crossing
    meet = d - math.hypot(l / 2, base_w / 2) * math.sqrt(2) * .98; cross = min(math.hypot(max(0, d * math.cos(q) - l / 2 - base_w / 2), max(0, d * math.sin(q) - l / 2 - base_w / 2)) for q in (i * math.pi / 40 for i in range(21)))
    apart = min(max(abs(d * math.cos(q)) - l / 2 - base_w / 2, abs(d * math.sin(q)) - l / 2 - base_w / 2) for q in (i * math.pi / 60 for i in range(31)))
    return tilt, held >= 1.4 and apart >= .4 and w >= 5 and h - d >= l / 2 + 1 and h <= 28 and d + 20 + 9.5 <= 52, dict(guide_each_side_of_crossing_mm=held, sliders_nearest_mm=apart, end_margin_mm=h - d - l / 2)
search(__file__, "Tilt of a slider in its slot, degrees (minimise)", "deg", "lower", "Slider length against 0.3 mm of play each side; the room between the two sliders as they pass the middle; and how much slot still guides a slider while it crosses the other one.",
 dict(reach=("Pin to pin", "base.part", 9, 24, .5, "mm"), slider_l=("Slider length", "base.part", 9, 22, .5, "mm"), slot_w=("Slot width", "base.part", 5, 9, .4, "mm"), half=("Half the base", "base.part", 22, 32, 1, "mm")), score,
 ["at least 1.4 mm of slot guides each end while crossing", "sliders never closer than 0.4 mm", "sliders stay inside the base", "base at most 56 mm across", "arm's end stays within 52 mm of the middle"], dict(what="short 10 mm sliders", reach=14, slider_l=10, slot_w=6.6, half=27), "Leaves out dust. A first few turns by hand will smooth the slots.")
