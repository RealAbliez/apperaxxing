import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    e, r = v["crank"], v["pin_r"]; N = 4.0; mu = .3; side = lambda a: N / max(.05, math.cos(a) if False else 1)
    peak = max(N * e * abs(math.sin(q)) + mu * N * abs(math.cos(q)) * 0 + mu * N * r + mu * N * e * abs(math.cos(q)) for q in (i * math.pi / 60 for i in range(61)))
    tilt = N * e / 48; stress = 32 * N * 5.2 / (math.pi * (2 * r) ** 3)                                      # bar's cocking load at its guides; bending in the pin
    return 2 * e, peak <= 12 and stress <= .9 and e + r + .25 + 3 <= 8.2 and r >= 2, dict(peak_torque_nmm=peak, guide_load_n=tilt, pin_stress_mpa=stress)
search(__file__, "Travel of the pads, mm (maximise)", "mm", "higher", "Drive torque through a turn against 4 N on a pad, with friction of 0.3 at the pin and in the channel; bending stress across the pin's printed layers.",
 dict(crank=("Crank throw", "base.part", .5, 3, .05, "mm"), pin_r=("Pin radius", "base.part", 1.6, 3.4, .1, "mm")), score,
 ["at most 12 N·mm to turn against a 4 N press", "pin stress under 0.9 MPa, since it's loaded across its layers", "the yoke fits between the walls", "pin at least 4 mm thick"], dict(what="1 mm crank", crank=1, pin_r=2.6), "Assumes the two fingers press lightly. A hard pinch on both pads will stall it, which is harmless.")
