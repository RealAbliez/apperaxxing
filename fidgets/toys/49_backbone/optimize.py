import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    b, m, t, s = v["ball"], v["mouth"], v["petal"], v["slit"]; d = b - m
    if d < .1: return 0, False, {}
    strain = 150 * t * d / s ** 2; width = 2 * math.pi * (b + t / 2) / 4 - 1; k = 3 * 2000 * width * t ** 3 / 12 / s ** 3; snap = 4 * k * d * .55; grip = 4 * k * .06 * .3 * b * 1.27; drop = math.sqrt((b - .03) ** 2 - m * m); lean = math.degrees(math.atan2(m, drop)) - math.degrees(math.asin(.56))
    mass = 1.27e-3 * 5.6 * b ** 3; own = mass * 9.8e-3 * 8 * (2 * b + 3.2) * 4
    return grip, strain <= 1.8 and 8 <= snap <= 40 and lean >= 25 and s <= drop + b * .9 and b <= 4.25 and d >= .2, dict(strain_pct=strain, snap_in_n=snap, lean_deg=lean, weight_torque_nmm=own, holds_itself=float(grip >= own))
search(__file__, "Grip of each joint, N mm (maximise)", "N mm", "higher", "Socket petals are short beams (PETG, 2 GPa): strain 3 t d / (2 L^2) as the ball goes in. Grip is petal force from a 0.06 mm squeeze times friction 0.3 on the ball.",
 dict(ball=("Ball radius", "bone.part", 3.75, 4.5, .25, "mm"), mouth=("Mouth radius", "bone.part", 3.5, 4.4, .05, "mm"), petal=("Petal thickness", "bone.part", 1.2, 2.2, .1, "mm"), slit=("Slit length", "bone.part", 5, 9, .5, "mm")), score,
 ["strain at most 1.8 % as it snaps in", "snaps in with 8 to 40 N", "leans at least 25 degrees", "slits end below the top of the ball", "nine links in at most 110 mm"], dict(what="closed socket with short slits", ball=4.25, mouth=3.8, petal=1.2, slit=5.5), "Grip depends strongly on print accuracy: 0.05 mm more or less can double or remove it. Print one pair first.")
