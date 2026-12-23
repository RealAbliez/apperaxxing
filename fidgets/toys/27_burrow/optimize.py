import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    t, g, w, h = math.radians(v["taper"]), v["air"], v["wall"], v["high"]; move = g / math.tan(t); a = 31 - 5 * (w + g); catch = h - move - 3.4; loose = (g + .15) / math.tan(t); bite = h * math.tan(t) - g - .15
    return 5 * move, g >= .45 and w >= 1.6 and catch >= 1.2 and bite >= .18 and a >= 19.4 and h <= 12, dict(each_step_mm=move, overlap_left_mm=catch, spare_taper_on_loose_print_mm=bite, middle_half_width_mm=a)
search(__file__, "How far it opens, mm (maximise)", "mm", "higher", "Tapered shells stop when the gap between them is used up: travel is gap over tan(taper). A loose printer adds 0.15 mm to every gap, and the shells must still catch.",
 dict(taper=("Taper", "shell_0.part", 2, 7, .1, "deg"), air=("Gap", "shell_0.part", .35, .8, .05, "mm"), wall=("Wall", "shell_0.part", 1.2, 2.2, .1, "mm"), high=("Height", "shell_0.part", 8, 16, .5, "mm")), score,
 ["gap at least 0.45 mm so the shells print apart", "walls at least 1.6 mm", "shells still overlap when open", "still catches with every gap 0.15 mm looser", "a middle wide enough for a thumb", "at most 12 mm thick when closed"], dict(what="6 degree taper", taper=6, air=.5, wall=1.5, high=12), "The catch is only a taper of a few tenths of a millimetre, so check the first print by pushing hard before you give it to anyone.")
