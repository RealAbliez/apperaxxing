import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    m, z, T = v["m"], v["z"], v["stroke"]; r = m * z / 2; inner = T + 2.2 * m + 2.3; out = 2 * (inner + 2.6) + 2.6 + T + 7; wide = 2 * (r + 1.2 * m + 6.3); stress = 60 / (6.1 * m * .30); room = inner - (r + m + .6)
    return T, out <= 80 and wide <= 38 and stress <= 30 and z % 2 == 0 and room >= 6.4 and r >= 6, dict(longest_mm=out, wide_mm=wide, tooth_stress_60N_mpa=stress, room_for_post_mm=room)
search(__file__, "Travel of each pad, mm (maximise)", "mm", "higher", "Case and bar lengths follow from the travel and the tooth size. Tooth bending by the Lewis formula (form factor 0.30) for a hard 60 N push on one tooth.",
 dict(m=("Tooth module", "base.part", .9, 1.8, .1, "mm"), z=("Teeth", "base.part", 12, 18, 1, "int"), stroke=("Travel", "base.part", 12, 24, .2, "mm")), score,
 ["at most 80 mm long with a pad out", "at most 38 mm wide", "tooth stress at most 30 MPa at 60 N (PETG yields near 45)", "room for a post on each side of the pinion", "pinion at least 12 mm across"], dict(what="coarse 1.8 mm teeth", m=1.8, z=12, stroke=16), "Assumes one tooth takes the whole push, which is the worst case.")
