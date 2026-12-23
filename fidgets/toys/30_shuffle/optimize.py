import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    p, t = v["pitch"], v["tongue"]; b = p - .3; loose = t - .3 - .45; mu = .3; jam = b / (2 * mu * (b / 2)) if True else 0; off = b / 2 - 2; width = 3 * p + 12; lean = math.degrees(math.atan(.3 * 2 / b)); wall = b / 2 - t - .35 - 5.6 if p < 16 else 9; web = 3.6 - t - .85
    return loose, b >= 1.6 * mu * 2 * off * 1.0 + 6 and width <= 62 and p >= 15 and web >= .7 and 6 - t - .35 >= 1.2 and 2.3 + .2 - t - .35 >= .6, dict(frame_mm=width, tile_rattle_deg=lean, wall_behind_groove_mm=6 - t - .35)
search(__file__, "Grip left on a loose print, mm (maximise)", "mm", "higher", "Reach of each sloped tongue less the drawn gap and 0.45 mm of print error; jam limit for a tile pushed at its edge with friction 0.3; walls behind each groove.",
 dict(pitch=("Tile to tile", "base.part", 14, 20, .2, "mm"), tongue=("Tongue", "base.part", .8, 2.2, .05, "mm")), score,
 ["tiles don't jam when pushed at one edge", "frame at most 62 mm across", "tiles at least 15 mm, about a thumb tip", "at least 0.7 mm of tile above and below a groove", "1.2 mm of frame behind a groove"], dict(what="0.9 mm tongues", pitch=17, tongue=.9), "Assumes the tiles print flat. A lifted corner would drag.")
