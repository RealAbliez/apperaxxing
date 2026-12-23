import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    s, r, g, m = v["size"], v["rod"], v["grip"], math.radians(v["mouth"]); hole = r + .2; d = r - hole * math.sin(m); L = (math.pi * .75 - m) * (hole + g / 2); strain = 150 * g * d / L ** 2; k = 3 * 2000 * 7 * g ** 3 / 12 / L ** 3; hold = 2 * k * d * 1.1; rk = r + .2 + g; face = s - 2 * 1.4143 * (rk + .33)
    return hold, strain <= 2 and d >= .06 and 12.2 <= face and s <= 21.5 and 6.2 + (2 * rk + .9) * .7071 <= s / 2 + .15 and r >= 1.4, dict(strain_pct=strain, spread_mm=d, block_mm=2 * s, face_mm=face)
search(__file__, "Pull needed to unclip a hinge, N (maximise)", "N", "higher", "Clip arms are short curved beams (PETG, 2 GPa): strain 3 t d / (2 L^2) while the rod goes in, and the same spring holds it.",
 dict(size=("Cube size", "sun_cube.part", 16, 23, .5, "mm"), rod=("Rod radius", "sun_cube.part", 1.2, 2, .1, "mm"), grip=("Clip thickness", "sun_cube.part", 1, 1.8, .1, "mm"), mouth=("Half mouth angle", "sun_cube.part", 45, 70, 1, "deg")), score,
 ["strain at most 2 % when clipped on", "flat faces at least 12 mm, wide enough for the hinge", "block at most 43 mm", "hinges on neighbouring edges never touch", "rod at least 2.8 mm thick"], dict(what="thin 1 mm clips", size=19.5, rod=1.4, grip=1, mouth=58), "A hinge will unclip if you twist hard across it, and clips back on.")
