import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    n, l = v["pairs"], v["arm"]; f = math.pi / n; ri = 8.7 / (2 * math.sin(f)); q = l * l - (ri * math.sin(f)) ** 2; p = l * l - 4.35 ** 2
    if q <= 0: return 0, False, {}
    rc = ri * math.cos(f) + math.sqrt(q); ro = 2 * rc * math.cos(f) - ri; wide = math.sqrt(p) / math.sin(f); hi = wide * math.cos(f) - 4.35; ho = hi + 8.7; far = 2 * (max(ho, wide) + 4.1)
    return (hi - 4.1) / (ri - 4.1), far <= 104 and rc - ri >= 8.7 * .5 and ro - rc >= 0 and ri >= 9 and n <= 12, dict(closed_across_mm=2 * (max(ro, rc) + 4.1), open_across_mm=far, hole_closed_mm=2 * (ri - 4.1), hole_open_mm=2 * (hi - 4.1))
search(__file__, "How many times wider the hole gets (maximise)", "x", "higher", "Exact geometry of angled scissor links: every joint keeps to its own spoke. The ring is closed when the inner ends meet and open when the two ends on a spoke meet.",
 dict(pairs=("Pairs of links", "under.part", 6, 14, 1, "int"), arm=("Joint to joint", "under.part", 9, 24, .25, "mm")), score,
 ["at most 104 mm across when open", "neighbouring ends never closer than 0.5 mm", "at most 12 pairs to put together", "a hole when closed, so nothing can nip"], dict(what="eight pairs", pairs=8, arm=15), "Loose joints let the ring sag a little out of round.")
