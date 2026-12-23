import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    m, z, q = v["m"], int(v["z"]), v["slim"]; r = m * z / 2; a = math.radians(25); zv = z / math.cos(math.radians(45)); face = r * (1 - q) * math.sqrt(2); mean = m * (1 + q) / 2; Y = .154 - .912 / zv + .05
    W = 9.0 * math.pi * mean * face * .7 * Y * 1.0; wide = 2 * (r + 9.8); under = zv >= 2 / math.sin(a) ** 2; core = r * q - 1.25 * m * q - 3.35; tooth = (1.57 * m - .6) * q
    return W, under and wide <= 44 and core >= 1.2 and tooth >= .9 and z % 4 == 2, dict(across_mm=wide, plastic_by_axle_mm=core, small_end_tooth_mm=tooth, face_mm=face)
search(__file__, "Load a tooth can carry at the rim, N (maximise)", "N", "higher", "Lewis bending of straight bevel teeth at mid face, using Tredgold's equivalent spur gear, at a cautious 9 MPa for printed PETG.",
 dict(m=("Tooth module", "axle.part", .8, 1.8, .05, "mm"), z=("Teeth", "axle.part", 10, 20, 1, ""), slim=("Small end over big end", "axle.part", .56, .8, .02, "")), score,
 ["no undercut", "at most 44 mm across", "1.2 mm of plastic between the teeth and the axle", "tooth at least 0.9 mm thick at its small end", "a count that puts a tooth opposite a gap at both middle gears"], dict(what="module 1 teeth", m=1, z=16, slim=.64), "Printed bevel teeth touch in patches at first and share the load better once run in.")
