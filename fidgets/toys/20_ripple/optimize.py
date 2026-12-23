import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    A, n, R = v["lift"], int(v["pins"]), v["ring_r"]; step = 2 * A * math.sin(math.pi / n); tilt = math.degrees(math.atan(A / R)); room = 2 * R * math.sin(math.pi / n) - 7.4; mu = .3; g = 3; e = 3.7 + A
    jam = 1 - 2 * mu * math.tan(math.radians(tilt) + mu) * (3 + e) / g if False else 1 - mu * math.tan(math.radians(tilt) + .29) * (2 * (3.6 + A) / g + 1)
    return step, 2 * A >= 3.6 and room >= .8 and tilt <= 12 and jam >= .3 and R + 7.8 <= 24.4, dict(pin_travel_mm=2 * A, tilt_deg=tilt, between_feet_mm=room, jam_margin=jam)
search(__file__, "Biggest height difference between neighbouring pins, mm (minimise)", "mm", "lower", "Lift of each pin on a tilted plane, the space between their feet, and the usual limit for a guided pin pushed from the side with friction 0.3.",
 dict(lift=("Wave, each way", "rotor.part", 1, 3.5, .1, "mm"), pins=("Pins", "rotor.part", 6, 14, 1, ""), ring_r=("Circle of pins", "rotor.part", 13, 18, .5, "mm")), score,
 ["each pin rises at least 3.6 mm in all", "0.8 mm between feet", "track tilted 12 degrees at most", "pins can't jam in their holes (margin at least 0.3)", "cover at most 49 mm across"], dict(what="six pins", lift=1.8, pins=6, ring_r=16.5), "Pins fall back by their own weight, about a third of a gram, unless a palm presses them; turned upside down it stays quiet.")
