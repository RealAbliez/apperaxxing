import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 21 ----------------------------------------------- grooved cam with a double beat
if 21 in ONLY:
    sys.path.insert(0, str(ROOT / "kit")); from shapes import heart, offset_loop
    toy(21, dict(
     base=dict(color=2, code='''
let floor_z = 2.6
sketch plan on xy { plate = %s }
plate = extrude(plan, floor_z)
soft = fillet(edges(plate.start, plate.sides), 1)
// Two rails keep the slider straight. The wheel holds it down.
sketch rails_plan on xy(floor_z - 0.5) { rails = rect(4, 26, corner: 1.4, center: [-9.35, 1]) + rect(4, 26, corner: 1.4, center: [9.35, 1]) }
rails = extrude(rails_plan, 4.3)
''' % egg(21, 15, 7) + post("axle",0,0,"1","10.2",3.6)),
     slider=dict(color=0, code='''
// One wide pad, a flat bar with a slot round the axle, and a pin that follows the groove.
param start_r: length = 11 in 9..13 "Groove radius at rest"
sketch bar_plan on xy(2.9) { bar = rect(14.2, 43, corner: 2, center: [0, 8]) - slot(from: [0, -5], to: [0, 1], width: 7.9) }
bar = extrude(bar_plan, 3.4)
sketch pad_plan on xy(2.9) { pad = round(path([-12, 25.4], line([12, 25.4]), line([12, 28.4]), arc([-12, 28.4], through: [0, 33.4]), line([-12, 25.4])), 1.4) }
pad = extrude(pad_plan, 10.4)
soft = fillet(edges(pad.end, pad.sides), 1.4)
sketch pin_plan on xy(6) { pin = circle(r: 2, center: [0, start_r]) }
pin = extrude(pin_plan, 3.3)'''),
     wheel=dict(color=1, bed="top", code=lambda V: '''
param strong: length = 3.6 in 2..5 "Strong beat"
param weak: length = 2 in 1..3.5 "Soft beat"
param wide: angle = 110 deg in 70..150 "Turn taken by the strong beat"
let z0 = 6.8
sketch plan on xy(z0) { rim = round(circle(r: 19.4) - spin(circle(r: 4.5, center: [22.6, 0]), count: 12), 0.8) - circle(r: 3.85) }
wheel = extrude(plan, 6)
// The groove is the beat itself, drawn from those three numbers: a strong push, a softer one, then a rest.
sketch groove_plan on xy(z0 + 3) { outer = polygon(%s)
  inner = polygon(%s)
  groove = outer - inner }
groove = cut(groove_plan, depth: 4)
sketch sink_plan on xz { half = polygon([[0, z0 + 3.2], [4.9, z0 + 3.2], [4.9, z0 + 8], [0, z0 + 8]]) }
sink = cut(sink_plan, axis: y)
''' % tuple(poly(offset_loop(V["start_r"], V["strong"], V["weak"], V["wide"], s)) for s in (2.22, -2.22)) + dish("bowl",0,-11.4,"z0 + 6",5.6,1.2))),
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import heart
SECONDS = 4
V = chosen(__file__)
def spin(t): return 720 * t / 4
def push(t): return heart((spin(t)) % 360, V["strong"], V["weak"], V["wide"])
def place(t): return {"wheel": rot([0, 0, 1], -spin(t)), "slider": move(0, push(t))}
def fingers(t):
    a = math.radians(-spin(t) - 90); return [{"name": "thumb", "tip": [11.4 * math.cos(a), 11.4 * math.sin(a), 11.9], "dir": [.1, .3, -1], "r": 6.5}, {"name": "feel", "tip": [0, 33.6 + push(t), 8.4], "dir": [0, -1, -.15], "r": 7.5}]''',
     label=dict(tagline="A pad that beats twice, then rests", how="Turn the wheel with your thumb and rest a finger on the pad. A groove under the wheel pushes the pad out hard, then softly, then lets it rest, like a heartbeat.", feel="Strong, soft, rest. Strong, soft, rest.", noise="soft", best_for="slowing down when you're wound up",
      why_optimal="The strong beat lifts your finger {best} mm and never pushes at a steeper angle than 30 degrees; the usual narrow 90 degree beat manages {base} mm.", assembly="Lay the slider between the rails, then press the wheel onto the axle with the slider's pin in its groove.",
      contacts=[["slider","wheel","the pin runs in the groove"],["base","slider","the slider runs between the rails"],["base","wheel","the wheel turns on the axle"]], xray=["wheel"], explode={"slider":[0,0,12],"wheel":[0,0,28]}, camera=dict(az=-160,el=46,zoom=1,hero=.35)),
     optimize='''
from shapes import heart
def score(v):
    A, B, w, r0 = v["strong"], v["weak"], v["wide"], v["start_r"]; h = [heart(q, A, B, w) for q in range(0, 361, 2)]; s = [(b - a) / math.radians(2) for a, b in zip(h, h[1:])]; r = [r0 + x for x in h]
    pa = max(math.degrees(math.atan(abs(d) / q)) for d, q in zip(s, r)); c = 99
    for i in range(1, len(h) - 1):
        d1 = (r[i + 1] - r[i - 1]) / math.radians(4); d2 = (r[i + 1] - 2 * r[i] + r[i - 1]) / math.radians(2) ** 2; k = (r[i] ** 2 + 2 * d1 ** 2 - r[i] * d2) / (r[i] ** 2 + d1 ** 2) ** 1.5; c = min(c, 1 / abs(k) if k else 99)
    rest = 360 - w - .75 * w - 12
    return A, pa <= 30 and c >= 2.9 and r0 + A + 2.22 <= 17.2 and r0 - 2.22 >= 6.6 and .5 <= B / A <= .62 and rest >= 120, dict(pressure_angle_deg=pa, tightest_curve_mm=c, rest_deg=rest)
search(__file__, "Strong beat, mm (maximise)", "mm", "higher", "Lift from smooth 64 u^3 (1 - u)^3 pulses; pressure angle and tightest curve of the groove's centre line, checked every 2 degrees.",
 dict(strong=("Strong beat", "wheel.part", 2, 5, .2, "mm"), weak=("Soft beat", "wheel.part", 1, 3.4, .2, "mm"), wide=("Turn for the strong beat", "wheel.part", 70, 150, 5, "deg"), start_r=("Groove radius at rest", "slider.part", 9, 13, .5, "mm")), score,
 ["pressure angle at most 30 degrees", "groove curves no tighter than 2.9 mm, so a 2 mm pin can follow", "soft beat half to 0.62 of the strong one", "at least a third of a turn of rest", "groove stays inside the wheel"], dict(what="narrow 90 degree beat", strong=2.6, weak=1.4, wide=90, start_r=11), "The beat's speed is set by your thumb. 0.2 mm of play in the groove softens the turn from push to pull.")''')

# 22 ----------------------------------------------- elliptical gears
if 22 in ONLY:
    from shapes import oval_gear
    toy(22, dict(
     base=dict(color=0, code=lambda V: '''
param half_long: length = 14 in 12..16 "Half the long axis of each gear"
param ecc: ratio = 0.4 in 0.1..0.6 "How oval the gears are"
let floor_z = 3
sketch plan on xy { plate = slot(from: [0, 0], to: [2 * half_long, 0], width: 36) }
plate = extrude(plan, floor_z)
soft = fillet(edges(plate.end, plate.sides) + edges(plate.start, plate.sides), 1)
sketch pads_plan on xy { pads = repeat(circle(r: 5.5), at: [[0, 0], [2 * half_long, 0]]) }
pads = extrude(pads_plan, floor_z + 0.6)
'''+post("axle_a",0,0,"1","floor_z + 4.4",3.4)+post("axle_b",2*V["half_long"],0,"1","floor_z + 4.4",3.4)),
     **{n: dict(color=c, title=t, code=lambda V, c=c: '''
// Teeth cut by rolling a straight rack along the oval, so they mesh truly all the way round. The gear turns about one focus.
sketch plan on xy(3.8) { gear = polygon(%s) - circle(r: 3.65) }
gear = extrude(plan, 6)
sketch sink_plan on xz { half = polygon([[0, 7.2], [4.7, 7.2], [4.7, 12], [0, 12]]) }
sketch knob_plan on xy(9.3) { knob = circle(r: %g, center: [%g, 0]) }
knob = extrude(knob_plan, %g)
soft = fillet(edges(knob.end, knob.sides), 1)
sink = cut(sink_plan, axis: y)
''' % (poly(oval_gear(V["half_long"], V["ecc"])), 5, -(V["half_long"]*(1+V["ecc"]) - 7.6), 4.5 if c == 1 else 2.5) + dish("bowl", -(V["half_long"]*(1+V["ecc"]) - 7.6), 0, "13.8" if c == 1 else "11.8", 4, .9)) for n, c, t in (("driver",1,"Driving gear"),("driven",2,"Driven gear"))}),
     copies=lambda V: dict(driven=[(2*V["half_long"],0,0,0)]),
     motion='''
SECONDS = 4
V = chosen(__file__); A, E = V["half_long"], V["ecc"]
_t = np.linspace(0, 2 * math.pi, 3601); _r = A * (1 - E * E) / (1 + E * np.cos(_t)); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_r * np.cos(_t)), np.diff(_r * np.sin(_t))))])
def driven(deg):                                       # equal lengths of outline roll past, so the angle comes from the oval's arc length
    n, q = divmod(deg, 360); s = np.interp(math.radians(q), _t, _s); b = np.interp(_s[-1] / 2 - s if s <= _s[-1] / 2 else 1.5 * _s[-1] - s, _s, _t); return 360 * n + (180 - math.degrees(b) if s <= _s[-1] / 2 else 540 - math.degrees(b))
def place(t): q = 360 * 2 * t / 4; return {"driver": rot([0, 0, 1], q), "driven": move(2 * A) @ rot([0, 0, 1], -driven(q))}
def fingers(t):
    d = A * (1 + E) - 7.6; a = math.radians(720 * t / 4 + 180); b = math.radians(180 - driven(720 * t / 4)); return [{"name": "finger", "tip": [d * math.cos(a), d * math.sin(a), 13.1], "dir": [.1, .3, -1], "r": 6}, {"name": "rest", "tip": [2 * A + d * math.cos(b), d * math.sin(b), 11.1], "dir": [.1, .3, -1], "r": 6}]''',
     label=dict(tagline="Turn one steadily and the other surges", how="Turn one oval gear at an even pace and rest a finger on the other. It races through half of every turn and lingers through the rest.", feel="A swell that builds and fades once every turn.", noise="soft", best_for="listening when you'd rather be moving",
      why_optimal="The second gear runs {best} times faster at its quickest than at its slowest; gentler ovals give {base}.", assembly="Press one gear on, line up the two long ends so they point the same way, and press on the other.",
      contacts=[["driver","driven","meshing teeth"],["base","driver","turns on its axle"],["base","driven","turns on its axle"]], loop_note="", explode={"driver":[0,0,14],"driven":[0,0,14]}, camera=dict(az=20,el=52,zoom=1,hero=.9)),
     optimize='''
def score(v):
    a, e = v["half_long"], v["ecc"]; N = 21; b = a * math.sqrt(1 - e * e); L = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))); m = L / math.pi / N; swing = ((1 + e) / (1 - e)) ** 2
    pa = 25 + math.degrees(math.asin(e)); hub = a * (1 - e) - 1.2 * m - 4.7; long = 2 * a + 2 * (a * (1 + e) + m); root = 1.57 * m - .3
    return swing, pa <= 50 and hub >= 1.3 and long <= 74 and root >= 1.5 and m >= 1.15, dict(module_mm=m, steepest_push_deg=pa, wall_by_hub_mm=hub, longest_reach_mm=long)
search(__file__, "Fastest over slowest speed of the driven gear (maximise)", "x", "higher", "Two equal ovals rolling about their foci: speed ratio (1 + e) / (1 - e) each way. 21 teeth spaced by true arc length; steepest push is the 25 degree tooth plus the outline's own slope.",
 dict(half_long=("Half long axis", "base.part", 12, 17, .25, "mm"), ecc=("Ovalness", "base.part", .1, .6, .01, "")), score,
 ["steepest push at most 50 degrees", "1.3 mm of plastic beside the hub", "at most 74 mm across as the gears swing", "teeth at least 1.5 mm thick"], dict(what="gentle ovals", half_long=14, ecc=.2), "An odd number of teeth lets both gears be the same part. The 50 degree push happens at two points in each turn and needs a light touch.")''')

# 23 ----------------------------------------------- cycloidal reducer
if 23 in ONLY:
    from shapes import cycloid_disc
    toy(23, dict(
     base=dict(color=0, code='''
param pins: count = 10 in 7..14 "Fixed pins"
param wobble: length = 1.2 in 0.6..2 "Wobble of the lobed disc"
param pin_r: length = 2 in 1.5..3 "Pin radius"
let circle_r = 19
let floor_z = 2.6
sketch plan on xy { plate = circle(r: 24) }
plate = extrude(plan, floor_z)
soft = fillet(edges(plate.start, plate.sides), 1)
sketch wall_plan on xy(floor_z - 0.5) { wall = circle(r: 24) - circle(r: 21.6) }
wall = extrude(wall_plan, 6.3)
sketch pins_plan on xy(floor_z - 0.5) { p = spin(circle(r: pin_r, center: [circle_r, 0]), count: pins) }
pins_up = extrude(pins_plan, 6.1)
'''+post("axle",0,0,"1","13",3.4)),
     disc=dict(color=1, title="Lobed disc", code=lambda V: '''
// One lobe fewer than there are pins, so each wobble moves it on by one lobe.
sketch plan on xy(3) { disc = polygon(%s) - circle(r: 6.05) - spin(circle(r: %g, center: [11.2, 0]), count: 6) }
disc = extrude(plan, 5)''' % (poly(cycloid_disc(int(V["pins"]), 19, V["pin_r"] + .2, V["wobble"])), 1.7 + V["wobble"] + .2)),
     cover=dict(color=2, bed="top", code='''
let z0 = 8.8
sketch plan on xy(z0) { cover = round(circle(r: 25.4) - spin(circle(r: 4, center: [28, 0]), count: 16), 0.8) - circle(r: 8.2) - spin(turn(slot(from: [15.4, 0], to: [18.6, 0], width: 6), 30 deg), count: 6) }
cover = extrude(plan, 3)
// Six pegs reach down through the disc's holes and pass on only its slow turn.
sketch pegs_plan on xy(z0 + 0.5) { pegs = spin(circle(r: 1.7, center: [11.2, 0]), count: 6) }
pegs = extrude(pegs_plan, 5.6, down: true)'''),
     hub=dict(color=3, bed="top", code='''
use base = part("base.part")
sketch low_plan on xy(3) { low = circle(r: 5.8, center: [base.wobble, 0]) }
low = extrude(low_plan, 5.4)
sketch side_plan on xz { half = polygon([[0, 8.2], [7.9, 8.2], [7.9, 12], [10, 14.1], [10, 16.2], [9, 17.2], [0, 17.2]]) }
top = revolve(side_plan, axis: y)
sketch bore_plan on xz { half = polygon([[0, 2], [3.65, 2], [3.65, 12.8], [4.7, 12.8], [4.7, 20], [0, 20]]) }
sketch lip_plan on xy(17.2) { lobe = circle(r: 4.6, center: [0 - 11.4, 0]) }
bore = cut(bore_plan, axis: y)
'''.replace("sketch lip_plan on xy(17.2) { lobe = circle(r: 4.6, center: [0 - 11.4, 0]) }\n","sketch arm_plan on xy(14.1) { arm = slot(from: [0, 0], to: [-11.5, 0], width: 10) - circle(r: 5) }\narm = extrude(arm_plan, 3.1)\n")+dish("bowl",-11.5,0,"17.2",4,1))),
     copies=lambda V: dict(disc=[(V["wobble"],0,0,0)]),
     motion='''
SECONDS = 4
V = chosen(__file__); N, E = int(V["pins"]), V["wobble"]
def whirl(t): return 360 * 4 * t / 4
def place(t):                                          # one wobble for each whirl, and one lobe back
    a = whirl(t); c = math.radians(a); s = -a / (N - 1); return {"hub": rot([0, 0, 1], a), "disc": move(E * math.cos(c), E * math.sin(c)) @ rot([0, 0, 1], s), "cover": rot([0, 0, 1], s)}
def fingers(t): a = math.radians(whirl(t) + 180); return [{"name": "finger", "tip": [11.5 * math.cos(a), 11.5 * math.sin(a), 16.4], "dir": [.1, .3, -1], "r": 6}]''',
     label=dict(tagline="Whirl the middle and the lid creeps", how="Whirl the crank with one finger. The lobed disc under the lid wobbles round the fixed pins, and the lid creeps the other way, one lobe for each whirl.", feel="A deep, even wobble under a light crank.", noise="soft", best_for="long, slow calls",
      why_optimal="The disc wobbles {best} mm each way with no sharp points on its lobes; a common shallow lobe gives {base} mm.", assembly="Drop in the lobed disc, lay the lid's pegs through its six holes, and press the crank down over the axle until it clicks.",
      contacts=[["base","disc","the lobes roll round the pins"],["disc","cover","the pegs ride in the disc's holes"],["disc","hub","the disc turns on the hub's off-centre step"],["base","hub","turns on the axle"],["cover","hub","the lid turns round the hub"]], loop_note="after half a turn of the lid, the eight lobes, six pegs and sixteen grips all land on their neighbours", xray=["cover"], explode={"disc":[0,0,12],"cover":[0,0,24],"hub":[0,0,42]}, camera=dict(az=20,el=52,zoom=1,hero=.6)),
     optimize='''
def score(v):
    n, e, r = int(v["pins"]), v["wobble"], v["pin_r"] + .2; R = 19.0; k1 = e * n / R; rho = 99
    if k1 >= .97: return e, False, {}
    for i in range(121):                                # radius of curvature of the epitrochoid, before the pin's radius is taken off
        q = math.pi * i / 120; num = (1 + k1 * k1 - 2 * k1 * math.cos(q)) ** 1.5; den = k1 * (n + 1) * math.cos(q) - (1 + n * k1 * k1); rho = min(rho, abs(R * num / den) if den < 0 else 99) if den else rho
    web = min(11.2 - 1.7 - e - .2 - 6.05, 5.8 - e - 3.65); rim = R - r - e - (11.2 + 1.7 + e + .2); gap = 2 * R * math.sin(math.pi / n) - 2 * v["pin_r"]
    return e, rho >= r + .8 and web >= .85 and rim >= .85 and k1 <= .8 and gap >= 4 and v["pin_r"] >= 1.8 and n >= 9, dict(sharpness_ratio=k1, tightest_lobe_mm=rho - r, thinnest_web_mm=min(web, rim), turns_per_lid_turn=n - 1)
search(__file__, "Wobble of the disc, mm each way (maximise)", "mm", "higher", "Curvature of the epitrochoid behind the lobes, less the pin's radius: no cusp or undercut may form. Webs in the hub and round the six holes come from the same numbers.",
 dict(pins=("Fixed pins", "base.part", 7, 14, 1, ""), wobble=("Wobble", "base.part", .5, 2, .05, "mm"), pin_r=("Pin radius", "base.part", 1.5, 3, .1, "mm")), score,
 ["lobes no sharper than 0.8 mm", "shape ratio at most 0.8, for even contact", "webs at least 0.85 mm", "at least nine pins, for a real slow-down", "pins at least 3.6 mm thick"], dict(what="shallow lobes", pins=11, wobble=.6, pin_r=2), "0.2 mm of clearance all round adds a little rattle that the model leaves out.")''')

# 24 ----------------------------------------------- gear rolling in a ring twice its size
if 24 in ONLY: toy(24, dict(
 body=dict(color=1, bed="top", code=lambda V: '''
param m: length = 1.1 in 0.9..1.4 "Tooth module"
param z: count = 18 in 14..24 "Teeth on the rolling gear"
let r = m * z / 2
let out = m * z + 1.25 * m + 4.2
let deck = 17.2
sketch side_plan on xz { half = polygon([[0, 5.4], [out - 0.8, 5.4], [out, 6.2], [out, deck + 1.6], [out - 1.6, deck + 3.2], [0, deck + 3.2]]) }
body = revolve(side_plan, axis: y)
sketch bore_plan on xz { half = polygon([[0, 5], [out - 2.4, 5], [out - 2.4, 7.6], [out - 1.8, 8.2], [out - 1.8, 9], [out - 2.4, 9.6], [out - 2.4, 11.5], [0, 11.5]]) }
bore = cut(bore_plan, axis: y)
sketch gear_plan on xy(11) { g = turn(gear(2 * z, module: m, inside: true, pressure_angle: 25 deg, backlash: 0.4), %g deg) }
teeth = cut(gear_plan, depth: 11 - deck)
sketch slot_plan on xy { s = slot(from: [-2 * r, 0], to: [2 * r, 0], width: 7.4) }
slot = cut(slot_plan)
sketch rim_plan on xy(deck + 3.2) { groove = slot(from: [-2 * r, 0], to: [2 * r, 0], width: 12) }
groove = cut(groove_plan, depth: 1)
'''.replace("sketch rim_plan","sketch groove_plan").replace("%g deg", "0 deg").replace("sketch gear_plan on xy(11)","sketch gear_plan on xy(deck)").replace("depth: 11 - deck","depth: deck - 11")),
 wheel=dict(color=0, code=lambda V: '''
use body = part("body.part")
let out = body.out
let hold = out - 2.4
sketch rim_plan on xy { rim = round(circle(r: out + 1.4) - spin(circle(r: 4, center: [out + 4.2, 0]), count: 20), 0.8) }
wheel = extrude(rim_plan, 5)
sketch pillar_plan on xy(4) { pillar = circle(r: 5.6, center: [body.r, 0]) }
pillar = extrude(pillar_plan, 7.6)
// Six springy tabs snap into a groove inside the body, so the wheel turns but can't drop out.
sketch tabs_plan on xz { half = polygon([[hold - 1.9, 4.5], [hold - 0.25, 4.5], [hold - 0.25, 7.9], [hold + 0.25, 8.4], [hold + 0.25, 8.8], [hold - 0.6, 9.9], [hold - 1.9, 9.9]]) }
tabs = revolve(tabs_plan, axis: y)
sketch gaps_plan on xy(5) { gaps = spin(rect(4, 9, center: [hold, 0]), count: 6) }
gaps = cut(gaps_plan, depth: -8)
'''.replace("sketch gaps_plan on xy(5)","sketch gaps_plan on xy(11)").replace("depth: -8","depth: 6")+post("staff",V["m"]*V["z"]/2,0,"8","14",3.0,lip=.45,slot=1.2,deep=7)),
 gear=dict(color=2, title="Rolling gear", code='''
use body = part("body.part")
sketch plan on xy(11.8) { g = gear(body.z, module: body.m, pressure_angle: 25 deg, backlash: 0.4) - circle(r: 3.25) }
gear = extrude(plan, 4.8)
sketch sink_plan on xz { half = polygon([[0, 13.8], [4.1, 13.8], [4.1, 20], [0, 20]]) }
sink = cut(sink_plan, axis: y)
// The button stands right over the pitch line. That point of the gear runs dead straight.
sketch button_plan on xz { half = path([0, 15.6], line([1.5, 15.6]), line([3.4, 17.5]), line([3.4, 21.6]), arc([1.6, 23.4], center: [1.6, 21.6], way: ccw), line([0, 23.4])) }
button = revolve(button_plan, axis: y, at: body.r)
'''.replace("sketch button_plan on xz { half = path([0, 15.6], line([1.5, 15.6]), line([3.4, 17.5]), line([3.4, 21.6]), arc([1.6, 23.4], center: [1.6, 21.6], way: ccw), line([0, 23.4])) }","sketch button_plan on xz { half = path([body.r, 15.6], line([body.r + 1.5, 15.6]), line([body.r + 3.4, 17.5]), line([body.r + 3.4, 21.6]), arc([body.r + 1.6, 23.4], center: [body.r + 1.6, 21.6], way: ccw), line([body.r, 23.4])) }"))),
 copies=lambda V: dict(gear=[(V["m"]*V["z"]/2,0,0,0)]),
 motion='''
SECONDS = 4
V = chosen(__file__); R = V["m"] * V["z"] / 2; OUT = 2 * R + 1.25 * V["m"] + 4.2
def turn(t): return 360 * 2 * t / 4
def place(t):
    a = turn(t); c = math.radians(a); return {"wheel": rot([0, 0, 1], a), "gear": move(R * math.cos(c), R * math.sin(c)) @ rot([0, 0, 1], -a)}
def fingers(t):
    a = turn(t); q = a % 60; u = q if q < 46 else 46 * (60 - q) / 14; b = math.radians(-105 + u); f = OUT + 1 + (0 if q < 46 else 5 * math.sin(math.pi * (q - 46) / 14))
    return [{"name": "thumb", "tip": [2 * R * math.cos(math.radians(a)), 0, 23.6], "dir": [0, .3, -1], "r": 6.5}, {"name": "drive", "tip": [f * math.cos(b), f * math.sin(b), 2.6], "dir": [-math.cos(b), -math.sin(b), .1], "r": 7}]''',
 label=dict(tagline="Circle the wheel and the button runs dead straight", how="Turn the lower wheel with your fingers and rest your thumb on the button. A gear rolls inside a ring of twice its size, and one point on it never leaves a straight line.", feel="A long, smooth glide from side to side.", noise="soft", best_for="a slow, steady rhythm while you listen", hands=2,
  why_optimal="The button glides {best} mm from end to end in a body you can still close a hand round; an 18-tooth gear at module 0.9 gives {base} mm.", assembly="Press the gear onto the wheel's post with its button pointing outward along the slot, then snap the body down over the wheel.",
  contacts=[["body","gear","meshing teeth, and the button runs in the slot"],["wheel","gear","the gear turns on its post"],["body","wheel","six tabs hold the wheel in the body"]], xray=["body"], explode={"body":[0,0,26],"gear":[0,0,10]}, camera=dict(az=20,el=46,zoom=1,hero=.4), flexures=[dict(part="wheel.part",thick_mm=1.65,strain_pct=2.0,limit_pct=2.5,how="tab bends in 0.25 mm once: 3 t d / (2 L^2), L 5.4")], walls_ok={"gear.part":"only at the tips of the teeth","body.part":"only at the tips of the teeth"}),
 optimize='''
def score(v):
    m, z = v["m"], int(v["z"]); a = math.radians(25); stroke = 2 * m * z; out = m * z + 1.25 * m + 4.2; under = z >= 2 / math.sin(a) ** 2
    tip = lambda n: math.degrees(math.acos(n * math.cos(a) / (n + 2))); clash = 2 * z - z >= 12; hub = m * z / 2 - 1.25 * m - 4.1; tooth = 1.57 * m - .4
    return stroke, under and clash and 2 * out + 2.8 <= 58 and hub >= 1.6 and tooth >= 1.25, dict(across_mm=2 * out + 2.8, plastic_round_hub_mm=hub, tooth_mm=tooth)
search(__file__, "Straight stroke of the button, mm (maximise)", "mm", "higher", "Stroke is the ring's pitch diameter. Undercut limit 2 / sin^2 of the pressure angle, tip clash limit of 12 teeth between ring and gear, and the wall outside the ring.",
 dict(m=("Tooth module", "body.part", .8, 1.6, .02, "mm"), z=("Teeth on the rolling gear", "body.part", 10, 26, 1, "")), score,
 ["no undercut teeth", "ring and gear differ by at least 12 teeth, so tips don't clash", "at most 58 mm across", "1.6 mm of plastic round the hub", "teeth at least 1.25 mm thick"], dict(what="18 teeth at module 0.9", m=.9, z=18), "Backlash lets the button stray about 0.2 mm from the line, which the slot hides.")''')

# 25 ----------------------------------------------- bevel differential
if 25 in ONLY:
  def bev(name, z1, z2, up):                           # straight mitre teeth, scaled toward the centre and trimmed by the true back cone
    q = "" if z1 == "f" else "0 - "; e = "base.m * base.big / base.face"
    return "sketch %s_a on xy(%sbase.big) { g = turn(gear(base.z, module: %s, pressure_angle: 25 deg, backlash: 0.6), base.phase) & circle(r: (base.r + 0.72 * base.m) * base.big / base.face) }\n" % (name, q, e) + "sketch %s_b on xy(%s) { g = turn(gear(base.z, module: base.m * base.slim, pressure_angle: 25 deg, backlash: 0.6 * base.slim), base.phase) & circle(r: (base.r + 0.72 * base.m) * base.slim) }\n%s = loft([%s_a, %s_b])\n" % (name, z2, name, name, name) + "sketch cone_plan on xz { half = polygon([[2 * base.r - 0.2 - base.big, %sbase.big], [2 * base.r - 3.2, %s3], [3 * base.r, %s3], [3 * base.r, %sbase.big]]) }\ncone = cut(cone_plan, axis: y)\n" % (q, q, q, q)
  toy(25, dict(
   axle=dict(color=3, code='''
param m: length = 1.4 in 1..1.8 "Tooth module at the big end"
param z: count = 16 in 12..20 "Teeth on every gear"
param slim: ratio = 0.64 in 0.55..0.75 "Small end over big end"
let phase = 0 deg
let r = m * z / 2
let face = r - 0.15
let big = r + 1.05
sketch foot_plan on xy(0 - face - 8.2) { foot = circle(r: 7) }
foot = extrude(foot_plan, 2)
'''+post("axle",0,0,"0 - face - 7","face + 4.6",3.1,lip=.5,slot=1.3,deep=9)),
   low=dict(color=0, title="Lower wheel", code='''
use base = part("axle.part")
let f = base.face
'''+bev("teeth","0 - f","0 - f * base.slim",1)+'''
sketch side_plan on xz { half = polygon([[0, 0 - f - 8.4], [base.r + 8.6, 0 - f - 8.4], [base.r + 9.6, 0 - f - 7.4], [base.r + 9.6, 0 - f - 1.4], [base.r + 8.6, 0 - f - 0.4], [base.r + 2.2, 0 - f - 0.4], [base.r + 2.2, 0 - base.big], [0, 0 - base.big]]) }
wheel = revolve(side_plan, axis: y)
sketch grip_plan on xy { g = spin(circle(r: 3.4, center: [base.r + 12, 0]), count: 18) }
grips = cut(grip_plan)
sketch bore_plan on xz { half = polygon([[0, 0 - f - 9], [7.3, 0 - f - 9], [7.3, 0 - f - 6.1], [3.35, 0 - f - 2.1], [3.35, 0], [0, 0]]) }
bore = cut(bore_plan, axis: y)'''),
   high=dict(color=0, bed="top", title="Upper wheel", code='''
use base = part("axle.part")
let f = base.face
'''+bev("teeth","f","f * base.slim",1)+'''
sketch side_plan on xz { half = polygon([[0, f + 8.4], [base.r + 8.6, f + 8.4], [base.r + 9.6, f + 7.4], [base.r + 9.6, f + 1.4], [base.r + 8.6, f + 0.4], [base.r + 2.2, f + 0.4], [base.r + 2.2, base.big], [0, base.big]]) }
wheel = revolve(side_plan, axis: y)
sketch grip_plan on xy { g = spin(circle(r: 3.4, center: [base.r + 12, 0]), count: 18) }
grips = cut(grip_plan)
sketch bore_plan on xz { half = polygon([[0, 0], [3.35, 0], [3.35, f + 4.4], [4.5, f + 4.4], [4.5, f + 9], [0, f + 9]]) }
bore = cut(bore_plan, axis: y)'''),
   cage=dict(color=1, code='''
use base = part("axle.part")
let r = base.r
let tall = 2 * base.face + 0.2
// An open ring between the wheels. It carries the two middle gears on snap pins.
sketch side_plan on xz { half = polygon([[r + 2.6, 0 - tall / 2], [r + 9.2, 0 - tall / 2], [r + 9.8, 0 - tall / 2 + 1], [r + 9.8, tall / 2 - 1], [r + 9.2, tall / 2], [r + 2.6, tall / 2]]) }
cage = revolve(side_plan, axis: y)
sketch window_plan on xz { w = polygon([[-11, 0 - tall / 2 + 3], [11, 0 - tall / 2 + 3], [11, tall / 2 - 12.4], [2, tall / 2 - 3.2], [-2, tall / 2 - 3.2], [-11, tall / 2 - 12.4]], corner: 1.5) }
windows = cut(window_plan)
// Flat-sided room for the two middle gears, open above and below.
sketch room_plan on xy { room = rect(2 * base.face + 3.7, 2 * (r + base.m) + 1) }
room = cut(room_plan)
sketch hole_plan on yz { h = circle(d: 5.3) }
holes = cut(hole_plan)
sketch sink_plan on yz(r + 10) { s = circle(d: 8.2) }
sinks = cut(sink_plan, depth: 2.1)
sink_b = mirror(sinks, across: yz)'''),
   spider=dict(color=2, bed="top", title="Middle gear", code='''
use base = part("axle.part")
let f = base.face
'''+bev("teeth","0 - f","0 - f * base.slim",1)+'''
back_plan_off = 0
sketch back_plan on xy(0 - f - 1.6) { back = circle(r: base.r - 1.4 * base.m) }
back = extrude(back_plan, 1.8)
sketch bore_plan on xy { b = circle(d: 5.3) }
bore = cut(bore_plan)'''.replace("back_plan_off = 0\n","")),
   pin=dict(color=3, title="Snap pin", bed="bottom", code='''
use base = part("axle.part")
let a = base.r + 9.7
sketch head_plan on xy(0 - a) { head = circle(r: 3.9) }
head = extrude(head_plan, 1.6)
'''+post("shank",0,0,"0 - a + 1","0 - base.face * base.slim + 0.2",2.4,lip=.4,slot=1,deep=7))),
   copies=lambda V: dict(),
   asm='''partdown 2
assembly "Sum of two" {
  use axle = part("axle.part")
  use low = part("low.part")
  use high = part("high.part")
  use cage = part("cage.part")
  use spider = part("spider.part", copies: 2)
  use pin = part("pin.part", copies: 2)
  joint low_seat = fixed(axle.home, low.home, same_way: true)
  joint high_seat = fixed(axle.home, high.home, same_way: true)
  joint cage_seat = fixed(axle.home, cage.home, same_way: true)
  // Each middle gear's own z points inward along the cage's x, toward the middle.
  frame right = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  frame left = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  joint spider_0 = fixed(right, spider[0].home, same_way: true)
  joint spider_1 = fixed(left, spider[1].home, same_way: true)
  joint pin_0 = fixed(right, pin[0].home, same_way: true)
  joint pin_1 = fixed(left, pin[1].home, same_way: true)
}
''',
   motion='''
SECONDS = 6
Z = [0, 0, 1]
def wheels(t):                                         # both together, then against each other, then only the lower one
    low = keys(t, [(0, 0), (.2, 0), (1.8, 180), (2.1, 180), (3.7, 360), (4.0, 360), (5.7, 720), (6, 720)]); high = keys(t, [(0, 0), (.2, 0), (1.8, 180), (2.1, 180), (3.7, 0), (6, 0)]); return low, high
def place(t):
    a, b = wheels(t); c = (a + b) / 2; s = a - c; C = rot(Z, c); R = np.eye(4); R[:3, :3] = np.array([[0, 0, -1], [1, 0, 0], [0, -1, 0.]]); L = np.eye(4); L[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.]])
    return {"low": rot(Z, a), "high": rot(Z, b), "cage": C, "spider[0]": C @ R @ rot(Z, SIGN * s), "spider[1]": C @ L @ rot(Z, SIGN * s), "pin[0]": C @ R, "pin[1]": C @ L}
SIGN = -1
V = chosen(__file__); F = V["m"] * V["z"] / 2 - .15; RW = V["m"] * V["z"] / 2 + 9.5
def fingers(t):
    out = []; a, b = wheels(t)
    for n, w, z, q in (("low", a, -F - 4.4, -95), ("high", b, F + 4.4, -55)):
        d = math.radians(q + 24 * math.sin(math.radians(w * 2))); out.append({"name": n, "tip": [(RW + .2) * math.cos(d), (RW + .2) * math.sin(d), z], "dir": [-math.cos(d), -math.sin(d), 0], "r": 6.5})
    return out''',
   label=dict(tagline="Two wheels, and a middle that adds them up", how="Roll the top and bottom wheels with finger and thumb. Turn them together and the middle comes along. Turn them against each other and the middle stands still while its gears spin.", feel="Smooth gears that keep changing who does the work.", noise="soft", best_for="when one motion gets dull", hands=2,
    why_optimal="Each tooth can take {best} N at the rim before it reaches a modest stress; smaller module 1 teeth take {base} N.", assembly="Pin the two middle gears into the ring, hold the ring between the wheels so the teeth meet, push the axle up through everything and press until it clicks.",
    contacts=[["low","spider","meshing teeth"],["high","spider","meshing teeth"],["cage","spider","the gear turns on its pin"],["spider","pin","the pin holds the gear"],["cage","pin","the pin's head sits in the ring"],["axle","low","turns on the axle"],["axle","high","turns on the axle"],["low","cage","the ring turns on the wheel"],["high","cage","the ring turns under the wheel"]], explode={"high":[0,0,30],"low":[0,0,-26],"axle":[0,0,-48],"spider[0]":[0,0,0]}, camera=dict(az=30,el=26,zoom=1,hero=2.9), walls_ok={k+".part":"only at the tips of the small ends of the teeth" for k in ("low","high","spider")}),
   optimize='''
def score(v):
    m, z, q = v["m"], int(v["z"]), v["slim"]; r = m * z / 2; a = math.radians(25); zv = z / math.cos(math.radians(45)); face = r * (1 - q) * math.sqrt(2); mean = m * (1 + q) / 2; Y = .154 - .912 / zv + .05
    W = 9.0 * math.pi * mean * face * .7 * Y * 1.0; wide = 2 * (r + 9.8); under = zv >= 2 / math.sin(a) ** 2; core = r * q - 1.25 * m * q - 3.35; tooth = (1.57 * m - .6) * q
    return W, under and wide <= 44 and core >= 1.2 and tooth >= .9 and z % 4 == 2, dict(across_mm=wide, plastic_by_axle_mm=core, small_end_tooth_mm=tooth, face_mm=face)
search(__file__, "Load a tooth can carry at the rim, N (maximise)", "N", "higher", "Lewis bending of straight bevel teeth at mid face, using Tredgold's equivalent spur gear, at a cautious 9 MPa for printed PETG.",
 dict(m=("Tooth module", "axle.part", .8, 1.8, .05, "mm"), z=("Teeth", "axle.part", 10, 20, 1, ""), slim=("Small end over big end", "axle.part", .56, .8, .02, "")), score,
 ["no undercut", "at most 44 mm across", "1.2 mm of plastic between the teeth and the axle", "tooth at least 0.9 mm thick at its small end", "a count that puts a tooth opposite a gap at both middle gears"], dict(what="module 1 teeth", m=1, z=16, slim=.64), "Printed bevel teeth touch in patches at first and share the load better once run in.")''')
