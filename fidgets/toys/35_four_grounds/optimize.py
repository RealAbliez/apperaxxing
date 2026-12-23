import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    p, h, r = v["ridge"], v["deep"], v["dish_r"]; gap = p * .55; sag = min(h, gap * gap / (8 * .55)); speed = 30; felt = sag * speed / p; land = p * .45; slope = math.degrees(math.atan(math.pi * h / p)); fit = 1 - abs(r - 12) / 30
    return felt * fit, land >= 1.0 and slope <= 45 and h <= .8, dict(sinks_mm=sag, ridges_each_second=speed / p, steepest_side_deg=slope, ridge_width_mm=land)
search(__file__, "Skin movement each second at a 30 mm/s stroke, mm (maximise)", "mm/s", "higher", "Simple model of a fingertip: skin sinks into a gap by gap^2 / (8 x 0.55 mm) until it touches the bottom, then counts how many gaps pass each second. The dish is matched to a thumb about 24 mm across.",
 dict(ridge=("Ridge to ridge", "stone.part", 1.6, 4, .1, "mm"), deep=("Texture height", "stone.part", .3, 1, .05, "mm"), dish_r=("Dish radius", "stone.part", 9, 14, .5, "mm")), score,
 ["ridges at least 1 mm wide, so a 0.4 mm nozzle draws them", "sides at most 45 degrees, so nothing feels sharp", "texture at most 0.8 mm high"], dict(what="fine 1.6 mm ridges", ridge=1.6, deep=.3, dish_r=10), "This is geometry, not a study of touch. Which texture feels best is personal.")
