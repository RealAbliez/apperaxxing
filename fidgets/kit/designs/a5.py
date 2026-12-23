import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 16 ----------------------------------------------- anchor escapement
if 16 in ONLY: toy(16, dict(
 base=dict(color=1, code=lambda V: '''
// Open plate with two snap posts. The tick bar hangs out over the end, under your fingertip.
param teeth: count = 12 in 8..18 "Teeth"
param depth: length = 1.6 in 0.8..2.8 "Half the tooth height"
param pivot: length = 22 in 19..26 "Wheel to anchor"
param reach: length = 15.4 in 14..19 "Wheel centre to each nose"
let floor_z = 3
let mean = 13.4
sketch plan on xy { plate = hull(circle(r: 19.5), circle(r: 10, center: [0, pivot])) }
plate = extrude(plan, floor_z)
soft = fillet(edges(plate.end, plate.sides), 1)
sketch pad_plan on xy { pads = circle(r: 6) + circle(r: 5.4, center: [0, pivot]) }
pads = extrude(pad_plan, floor_z + 0.6)
'''.replace("hull(circle(r: 19.5), circle(r: 10, center: [0, pivot]))", egg(19.5, 10, V["pivot"]))+post("axle",0,0,"0.5","floor_z + 4.6",3.6)+post("staff",0,22,"0.5","floor_z + 4.6",3.2,slot=1.4).replace("on xz(-22)","on xz(0 - pivot)").replace("center: [0, 22]","center: [0, pivot]")),
 wheel=dict(color=0, code='''
use base = part("base.part")
let n = base.teeth
let z0 = base.floor_z + 0.8
let rim = formula(a, is: base.mean + base.depth * cos(n * a))
sketch plan on xy(z0) { wheel = polygon(plot(i, from: 0, to: 12 * n - 1, count: 12 * n, at: [(base.mean + base.depth * cos(30 deg * i)) * cos(30 deg * i / n), (base.mean + base.depth * cos(30 deg * i)) * sin(30 deg * i / n)])) - circle(r: 3.85) }
wheel = extrude(plan, 6)
sketch sink_plan on xz { half = polygon([[0, z0 + 3.6], [4.9, z0 + 3.6], [4.9, z0 + 8], [0, z0 + 8]]) }
// A round knob with a dish, set off centre so one finger can whirl it.
sketch knob_plan on xy(z0 + 5) { knob = circle(r: 4.4, center: [0, -8.6]) }
knob = extrude(knob_plan, 5)
soft = fillet(edges(knob.end, knob.sides), 1)
sink = cut(sink_plan, axis: y)
'''+dish("bowl",0,-8.6,"z0 + 10",3.4,.8)),
 anchor=dict(color=2, code='''
use base = part("base.part")
let z0 = base.floor_z + 0.8
let p = base.pivot
let half = (floor(base.teeth / 4) - 0.5) * 180 deg / base.teeth
let reach = base.reach
let nose = [reach * sin(half), reach * cos(half)]
sketch plan on xy(z0) {
  arms = stroke([0 - nose[0], nose[1]], spline([[0 - nose[0] * 0.92, nose[1] + 4], [0 - 2, p]]), width: 3.2) + stroke([nose[0], nose[1]], spline([[nose[0] * 0.92, nose[1] + 4], [2, p]]), width: 3.2)
  noses = circle(r: 1.6, center: [0 - nose[0], nose[1]]) + circle(r: 1.6, center: nose)
  hub = circle(r: 7, center: [0, p])
  bar = polygon([[-2.6, p], [2.6, p], [9.5, p + 14], [9.5, p + 19], [-9.5, p + 19], [-9.5, p + 14]], corner: [0, 0, 2.4, 2.4, 2.4, 2.4])
  outline = round(arms + noses + hub + bar, 1.2) - circle(r: 3.45, center: [0, p])
}
anchor = extrude(plan, 6)
sketch sink_plan on xz(0 - p) { half = polygon([[0, z0 + 3.6], [4.5, z0 + 3.6], [4.5, z0 + 8], [0, z0 + 8]]) }
sink = cut(sink_plan, axis: y)
top = fillet(edges(near: [0, p + 19, z0 + 6]), 1)
''')),
 motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from contact2d import follow
SECONDS = 4
V = chosen(__file__); N, A, P = int(V["teeth"]), V["depth"], V["pivot"]; HALF = (N // 4 - .5) * 180 / N; RE = V["reach"]
_w = Polygon([((13.4 + A * math.cos(N * a)) * math.cos(a), (13.4 + A * math.cos(N * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24 * N, endpoint=False)])
_a = unary_union([Point(s * RE * math.sin(math.radians(HALF)), RE * math.cos(math.radians(HALF))).buffer(1.6) for s in (1, -1)])
_ang = np.arange(0, 3 * 360 / N + .01, .25); _q = follow(_w, _a, (0, P), _ang); _k = int(round(360 / N / .25)); _tab = _q[_k:2 * _k + 1]       # one settled tooth
def wheel(t): return 360 / N * keys(t, [(0, 0), (4, 6)] if False else [(0, 0), (4, 6, "linear")])
def place(t):
    w = wheel(t); return {"wheel": rot([0, 0, 1], w), "anchor": rot([0, 0, 1], float(np.interp((w % (360 / N)) / .25, range(len(_tab)), _tab)), [0, P, 0])}
def fingers(t):
    a = math.radians(wheel(t) - 90); k = place(t)["anchor"] @ np.array([0, P + 18.6, 7, 1]); return [{"name": "finger", "tip": [8.6 * math.cos(a), 8.6 * math.sin(a), 13.1], "dir": [.15, .25, -1], "r": 6}, {"name": "tap", "tip": [k[0] * .3, P + 19.3, 7], "dir": [0, -1, -.25], "r": 7}]''',
 label=dict(tagline="Whirl the wheel and it goes tick, tock", how="Whirl the wheel by its knob and rest another finger on the end bar. Each tooth pushes one side of the anchor out and the other side in, so the bar taps from side to side.", feel="An even left and right tapping under one fingertip.", noise="soft", best_for="keeping a rhythm while you think",
  why_optimal="The anchor swings {best} degrees each way without ever jamming; a wheel with common 1 mm teeth gives {base}.", assembly="Press the wheel and the anchor onto their posts until each one clicks. Set the anchor's noses between the teeth.",
  contacts=[["wheel","anchor","the teeth push the anchor's two noses"],["base","wheel","turns on its post"],["base","anchor","rocks on its post"]], loop_note="the wheel's teeth are alike; its knob comes round again after two loops", explode={"wheel":[0,0,16],"anchor":[0,0,26]}, camera=dict(az=20,el=50,zoom=1,hero=.7)),
 optimize='''
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from contact2d import follow
def score(v):
    n, a, p, re = int(v["teeth"]), v["depth"], v["pivot"], v["reach"]; R = 13.4; half = math.radians((n // 4 - .5) * 180 / n)
    if n % 4 or p - 7 - R - a < .8 or p + 38.5 > 62: return 0, False, {}
    w = Polygon([((R + a * math.cos(n * q)) * math.cos(q), (R + a * math.cos(n * q)) * math.sin(q)) for q in (2 * math.pi * i / (12 * n) for i in range(12 * n))]); f = unary_union([Point(s * re * math.sin(half), re * math.cos(half)).buffer(1.6, 8) for s in (1, -1)])
    try: q = follow(w, f, (0, p), [i * 360 / n / 14 for i in range(29)], step=.25, reach=16)[14:]
    except RuntimeError: return 0, False, {}
    hi, lo = max(q), min(q); jump = max(abs(x - y) for x, y in zip(q, q[1:])); return (hi - lo) / 2, abs(hi + lo) <= 1.6 and jump <= (hi - lo) * .45, dict(left_deg=float(hi), right_deg=float(lo), largest_step_deg=float(jump))
search(__file__, "Swing of the tick bar each way, degrees (maximise)", "deg", "higher", "The real contact: the wheel's outline is marched round against the anchor's two noses, and the anchor moves only when a tooth pushes it.",
 dict(teeth=("Teeth", "base.part", 8, 16, 4, ""), depth=("Half tooth height", "base.part", 1, 2.6, .2, "mm"), pivot=("Wheel to anchor", "base.part", 22, 23.5, .5, "mm"), reach=("Wheel centre to nose", "base.part", 14.6, 17.4, .2, "mm")), score,
 ["never jams, at any wheel angle", "tick and tock within 1.6 degrees of each other", "no single push over 45 % of the swing, so it doesn't jar", "0.8 mm between wheel and anchor hub", "at most 62 mm long with the bar"], dict(what="small 1 mm teeth", teeth=12, depth=1, pivot=22.5, reach=15.2), "Friction sets how crisp each tap feels, and that changes as the parts wear in.")''')

# 17 ----------------------------------------------- press, twist and lock
if 17 in ONLY: toy(17, dict(
 base=dict(color=0, code='''
param drop: length = 2.4 in 1..4 "How deep the lock sits"
param arm_t: length = 1 in 0.8..1.6 "Spring arm thickness"
param wrap: angle = 100 deg in 60..115 "How far each spring arm wraps"
let press = drop + 0.45
let step_z = 2.6 + press + 0.5
let high = step_z + arm_t + press + 0.4
let pocket = high + 1.2
sketch plan on xy { oblong = rect(50, 38, corner: 17) }
base = extrude(plan, 6.6)
soft = fillet(edges(base.start, base.sides), 1.6)
sketch well_plan on xy(6.6) { well = circle(r: 17.4) }
well = cut(well_plan, depth: 4)
sketch step_plan on xy(2) { step = circle(r: 10) }
step = extrude(step_plan, step_z - 2)
sketch stem_plan on xy(2) { stem = circle(r: 5.8) }
stem = extrude(stem_plan, pocket - 2)
sketch tenon_plan on xy(6) { tenon = rect(8.8, 8.8, corner: 1) }
tenon = extrude(tenon_plan, pocket + 2 - 6)
'''+post("post",0,0,"pocket + 2","pocket + 3.6",2.7,lip=.45,slot=1.2,deep=5)),
 spring=dict(color=2, made="walls: 4, infill: 100", code='''
use base = part("base.part")
let t = base.arm_t
let polar = formula(q, a, is: [q * cos(a), q * sin(a)])
// Three flat arms join the ring that sits on the base to the wall that carries the top. The wall can sink as they bend.
sketch arms_plan on xy(base.step_z + 0.05) {
  arm = stroke(polar(16, 0 deg), spline(plot(i, from: 1, to: 8, count: 8, at: polar(16 - 5.2 * i / 8, base.wrap * i / 8))), width: 3)
  all = spin(arm, count: 3) - circle(r: 9) + (circle(r: 17) - circle(r: 15.2)) + (circle(r: 11.2) - circle(r: 6.2))
}
arms = extrude(arms_plan, t)
sketch wall_plan on xy(base.step_z) { wall = circle(r: 17) - circle(r: 15.2) }
wall = extrude(wall_plan, t + base.press + 0.35)'''),
 top=dict(color=1, code='''
use base = part("base.part")
let z0 = base.high
let shelf = base.pocket + base.drop
sketch plan on xy(z0) { oblong = rect(50, 38, corner: 17) - circle(r: 6.2) }
top = extrude(plan, base.drop + 5.4)
soft = fillet(edges(near: [25, 0, z0 + base.drop + 5.4]), 2)
// Shelf, and a cross of pockets that the key drops into every quarter turn.
sketch shelf_plan on xy(shelf) { room = circle(r: 13.6) }
shelf_cut = cut(shelf_plan, depth: -20)
sketch cross_plan on xy(shelf) { cross = rect(26, 7.8, corner: 1.4) + rect(7.8, 26, corner: 1.4) + circle(r: 8.2) }
cross = cut(cross_plan, depth: base.drop)'''.replace("on xy(shelf) { room","on xy(z0 + base.drop + 5.4) { room").replace("depth: -20","depth: z0 + base.drop + 5.4 - shelf")),
 key=dict(color=2, code='''
use base = part("base.part")
sketch plan on xy(base.pocket + 0.1) { key = rect(25, 7, corner: 3.4) + circle(r: 7.7) - circle(r: 2.95) }
key = extrude(plan, 3.3)
sketch peg_plan on xy(base.pocket + 2.15) { peg = rect(9.2, 9.2, corner: 0.8) }
peg_hole = cut(peg_plan, depth: 2.05)
soft = chamfer(edges(near: [12.5, 0, base.pocket + 3.4]), 0.5)''')),
 motion='''
SECONDS = 5
V = chosen(__file__); DROP, WRAP = V["drop"], V["wrap"]; PRESS = DROP + .45; PRE = .95 - .05 + 0 * DROP
def down(t):                                           # pressed, turned, then the spring lifts it into the next pocket
    return keys(t, [(0, 0), (.3, 0), (.65, PRESS), (1.3, PRESS), (1.42, 0, "out"), (2.5, 0), (2.85, PRESS), (3.5, PRESS), (3.62, 0, "out"), (5, 0)])
def twist(t): return keys(t, [(0, 0), (.7, 0), (1.28, 90), (2.9, 90), (3.48, 0), (5, 0)])
def place(t): return {"top": move(0, 0, -down(t)) @ rot([0, 0, 1], twist(t))}
def deform(body, v, t):
    if body != "spring": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); s = np.clip((r - 11.1) / 4.2, 0, 1); w[:, 2] -= down(t) * s * s * (3 - 2 * s); return w
def fingers(t):
    a = math.radians(twist(t)); z = 2.6 + PRESS + .5 + V["arm_t"] + PRESS + .4 + DROP + 5 - down(t); out = []
    for k, q in enumerate((35, 215)): b = math.radians(q) + a; out.append({"name": "f%d" % k, "tip": [20 * math.cos(b), 15 * math.sin(b) if False else 17 * math.sin(b), z], "dir": [-.25 * math.cos(b), -.25 * math.sin(b), -1], "r": 6.5})
    return out''',
 label=dict(tagline="Press, twist, and feel it drop home", how="Press the top down, twist it a quarter turn and let go. A spring lifts it, and the key drops into the next pocket, so the two halves sit crossed. Do it again to line them up.", feel="A springy press, a free turn, then a firm drop into place.", noise="click", best_for="marking the start and end of a task",
  why_optimal="The key sits {best} mm deep, so a sideways knock can't undo it, for a press of 4 to 9 N. The usual shallow lock is {base} mm.", assembly="Drop the spring over the base's step, wall up. Add the top, push the key over the square peg, and press until the post clicks.",
  contacts=[["base","key","the key sits on the square peg and the post holds it"],["base","spring","the spring stands in its well"],["spring","top","the spring pushes the top up"],["top","key","the key rests in its pocket"]], loop_note="", hands=2, refine={"spring":[["x",3],["y",3]]}, flexures=[dict(part="spring.part",thick_mm=1,strain_pct=1.6,limit_pct=2.5,how="arm held level at both ends: 3 t d / L^2")], explode={"spring":[0,0,14],"top":[0,0,30],"key":[0,0,48]}, camera=dict(az=25,el=36,zoom=1,hero=1.0)),
 optimize='''
def score(v):
    d, t, w = v["drop"], v["arm_t"], v["wrap"]; L = math.hypot(math.radians(w) * 13.4, 5.2) - 1.5; press = d + .45; I = 3 * t ** 3 / 12; F = 3 * 12 * 2000 * I * press / L ** 3; strain = 3 * t * press / L ** 2 * 100
    return d, 4 <= F <= 9 and strain <= 2.0 and w <= 108 and d <= 3.2, dict(press_n=F, strain_pct=strain, arm_length_mm=L)
search(__file__, "Depth the key sits in its pocket, mm (maximise)", "mm", "higher", "Three curved arms held level at both ends: force 12 E I d / L^3 and strain 3 t d / L^2 each, pressed just past the pocket.",
 dict(drop=("Lock depth", "base.part", 1, 3.6, .1, "mm"), arm_t=("Arm thickness", "base.part", .8, 1.6, .1, "mm"), wrap=("Arm wrap", "base.part", 60, 115, 2, "deg")), score,
 ["press of 4 to 9 N", "spring strain at most 2 %", "arms don't touch each other", "at most 21 mm thick, which allows a 3.2 mm lock"], dict(what="shallow lock", drop=1.2, arm_t=.8, wrap=80), "Curved arms also twist, so a real one will be somewhat softer than this.")''')

# 18 ----------------------------------------------- four finger keys, each firmer
XS, YS = [-27.3, -9.1, 9.1, 27.3], [0, 4, 5, 1]
if 18 in ONLY: toy(18, dict(
 base=dict(color=3, code='''
// Palm bar. Each key's root snaps over its own post, and a soft bump under each key stops it quietly.
param grow: ratio = 1.12 in 1..1.3 "Each leaf's thickness over the last"
param leaf_len: length = 24 in 18..30 "Leaf length"
param leaf_t: length = 1 in 0.8..1.5 "Softest leaf"
param travel: length = 3 in 2..4 "Travel"
let floor_z = 3
let under = 3.4 + travel
sketch plan on xy { plate = round(polygon([[-38, -10], [-20, -4], [0, -2], [20, -3], [38, -9], [38, 29], [0, 34], [-38, 28]]), 7) }
plate = extrude(plan, floor_z)
soft = fillet(edges(plate.end, plate.sides) + edges(plate.start, plate.sides), 1)
sketch blocks_plan on xy(floor_z - 0.5) { b = repeat(rect(15, 9, corner: 2), at: [[-27.3, 18], [-9.1, 22], [9.1, 23], [27.3, 19]]) }
blocks = extrude(blocks_plan, under - floor_z + 0.5)
sketch stops_plan on xy(floor_z - 0.5) { s = repeat(circle(r: 2.6), at: [[-27.3, -4], [-9.1, 2.4], [9.1, 3.4], [27.3, -3]]) }
stops = extrude(stops_plan, 0.9)
'''+"".join(post("post_%d"%k,x,18+y,"4","under + 3.2",2.4,lip=.45,slot=1.1,deep=5) for k,(x,y) in enumerate(zip(XS,YS)))),
 **{"key_%d" % (k+1): dict(color=[0,1,1,2][k], bed="right", made="walls: 4, infill: 60", title="Key %d" % (k+1), code='''
use base = part("base.part")
let t = base.leaf_t%s
let z0 = base.under + 0.05
let y0 = %g
let tip = y0 - 4.5 - base.leaf_len
// Printed on its side, so the leaf bends along unbroken lines of plastic.
sketch side_plan on place(origin: [%g, 0, 0], z: [1, 0, 0], x: [0, 1, 0]) {
  root = rect(9, 3, center: [y0, z0 + 1.5], corner: 0.6)
  leaf = rect(base.leaf_len + 2, t, center: [y0 - 4.5 - base.leaf_len / 2, z0 + t / 2])
  cap = path([tip + 1, z0], line([tip - 11, z0]), spline([[tip - 14, z0 + 3], [tip - 11, z0 + 6.5], [tip - 3, z0 + 5], [tip + 3, z0 + 5.6], [tip + 4, z0 + 3], [tip + 1, z0]]))
  side = round(root + leaf + cap, 0.6)
}
key = extrude(side_plan, 16.4)
soft = chamfer(edges(key.start, key.sides) + edges(key.end, key.sides), 0.4)
sketch bore_plan on xy { bore = turn(rect(5.3, 5.3, corner: 0.6, center: [0, 0]), 45 deg) }
bore = cut(sketch: bore_at, depth: 20)
'''.replace("sketch bore_plan on xy { bore = turn(rect(5.3, 5.3, corner: 0.6, center: [0, 0]), 45 deg) }\nbore = cut(sketch: bore_at, depth: 20)\n","sketch bore_plan on xy { bore = polygon([[%g, y0 - 3.7], [%g, y0], [%g, y0 + 3.7], [%g, y0]]) }\nbore = cut(bore_plan)\n" % (x, x+3.7, x, x-3.7)) % (" * base.grow" * k, 18+y, x-8.2)) for k,(x,y) in enumerate(zip(XS,YS))}),
 motion='''
SECONDS = 4
V = chosen(__file__); L, TR, UNDER = V["leaf_len"], V["travel"], 3.4 + V["travel"]; XS, YS = [-27.3, -9.1, 9.1, 27.3], [0, 4, 5, 1]
def press(k, t):                                       # a roll across the hand, little finger first, twice; then a slow squeeze
    f = lambda t0, a, b: keys(t, [(t0, 0), (t0 + a, 1), (t0 + a + b, 1), (t0 + 2 * a + b, 0)]); return min(1, f(.1 + .2 * k, .14, .05) + f(1.3 + .2 * (3 - k), .14, .05) + f(2.6, .35, .3)) * TR
def bend(k, v, d):
    w = v.copy(); y = 18 + YS[k] - 4.5 - v[:, 1]; s = np.clip(y / L, 0, 1); slope = 1.5 * d / L; z = d * s * s * (3 - s) / 2 + slope * np.maximum(y - L, 0); a = d / L * (3 * s - 1.5 * s * s); c = UNDER + .5
    w[:, 2] = c + (v[:, 2] - c) * np.cos(a) - z; w[:, 1] = v[:, 1] - (v[:, 2] - c) * np.sin(a); return w
def place(t): return {}
def deform(body, v, t): return bend(int(body[-1]) - 1, v, press(int(body[-1]) - 1, t)) if body.startswith("key") else v
def fingers(t):
    out = []
    for k in range(4):
        d = press(k, t); p = bend(k, np.array([[XS[k], 18 + YS[k] - 4.5 - L - 5, UNDER + 5.6]]), d)[0]; up = 0 if d > .02 else 1.2; out.append({"name": "f%d" % k, "tip": [p[0], p[1], p[2] + up], "dir": [0, .75, -.8], "r": 6.5})
    return out''',
 label=dict(tagline="Four keys, each firmer than the last", how="Lay four fingers on the keys and drum. Each key bends on its own leaf, a little stiffer than the one before, and lands on a soft bump.", feel="Springy, with a clear climb in effort from finger to finger.", noise="soft", best_for="drumming fingers in a meeting",
  why_optimal="Each key takes {best} times the push of its neighbour. People can usually feel a step of about 1.2; four equal leaves give {base}.", assembly="Press each key's root over its post until it clicks: thinnest leaf on the left, thickest on the right.",
  contacts=[["base","key_%d" % k,"the post holds the key's root, and the bump stops the key"] for k in (1,2,3,4)], flexures=[dict(part="key_%d.part" % k,thick_mm=1,strain_pct=1.2,limit_pct=2.5,how="tip-loaded leaf: 3 t d / (2 L^2)") for k in (1,2,3,4)], explode={"key_%d" % k:[0,0,14] for k in (1,2,3,4)}, refine={"key_%d" % k:[["y",2]] for k in (1,2,3,4)}, camera=dict(az=-150,el=42,zoom=1,hero=.45)),
 optimize='''
def score(v):
    q, L, t, d = v["grow"] ** 3, v["leaf_len"], v["leaf_t"], v["travel"]; T = [t * v["grow"] ** k for k in range(4)]; F = [3 * 2000 * 16.4 * x ** 3 / 12 * d / L ** 3 for x in T]; worst = 1.5 * T[-1] * d / L ** 2 * 100
    return q, F[0] >= 1.2 and F[-1] <= 6 and worst <= 1.1 and L <= 26 and d >= 2.4, dict(softest_n=F[0], firmest_n=F[-1], worst_strain_pct=worst, thickest_mm=T[-1])
search(__file__, "Step in push from one key to the next (maximise)", "x", "higher", "Four tip-loaded leaves whose thickness grows by the cube root of the step, so that every key has the same travel.",
 dict(grow=("Thickness ratio", "base.part", 1, 1.3, .01, "x"), leaf_len=("Leaf length", "base.part", 18, 30, 1, "mm"), leaf_t=("Softest leaf", "base.part", .8, 1.5, .05, "mm"), travel=("Travel", "base.part", 2, 4, .2, "mm")), score,
 ["softest key at least 1.2 N", "firmest key at most 6 N", "strain in the thickest leaf at most 1.1 %", "leaves at most 26 mm, so the keys reach the fingertips", "at least 2.4 mm of travel"], dict(what="four equal leaves", grow=1, leaf_len=24, leaf_t=1, travel=3), "Leaf thickness matters as its cube: a slicer that rounds 1.05 mm to 0.9 mm would shift a whole step. Check the first print.")''')

# 19 ----------------------------------------------- scotch yoke
if 19 in ONLY: toy(19, dict(
 base=dict(color=1, code='''
param crank: length = 1.9 in 1..3 "Crank throw"
param pin_r: length = 2.6 in 1.6..3.4 "Crank pin radius"
let floor_z = 2.6
let bar_z = floor_z + 0.3
let lid_z = bar_z + 5 + 3.6
let half = 24
sketch plan on xy { body = rect(2 * half, 42, corner: 15) }
body = extrude(plan, lid_z - 0.2)
soft = fillet(edges(body.start, body.sides), 2)
// The channel is open at both ends for the bar, and on top until the lid goes on.
sketch room_plan on xy(floor_z) { room = rect(2 * half - 9, 24.6, corner: 8) + rect(2 * half + 10, 12.6) }
room = cut(room_plan, depth: -30)
'''.replace("on xy(floor_z) { room","on xy(lid_z) { room").replace("depth: -30","depth: lid_z - floor_z")+"".join(post("peg_%d"%k,x,y,"lid_z - 5","lid_z + 1.4",1.9,lip=.4,slot=.9,deep=5) for k,(x,y) in enumerate([(-12,15.8),(12,15.8),(-12,-15.8),(12,-15.8)]))),
 bar=dict(color=0, code='''
use base = part("base.part")
let z0 = base.bar_z
let e = base.crank
let r = base.pin_r + 0.25
let far = base.half + e + 0.5
sketch bar_plan on xy(z0) { bar = move(rect(2 * far + 4, 12) + rect(4 * r + 3, 2 * (e + r) + 5, corner: 3) - slot(from: [0, 0 - e - 0.2], to: [0, e + 0.2], width: 2 * r), [e, 0]) }
bar = extrude(bar_plan, 5)
sketch pads_plan on xy(z0) { pad = round(path([far, -14], line([far + 3, -14]), arc([far + 3, 14], through: [far + 6.5, 0]), line([far, 14]), line([far, -14])), 1.2)
  other = turn(pad, 180 deg)
  both = move(pad + other, [e, 0]) }
pads = extrude(pads_plan, 9.6)
soft = fillet(edges(near: [e + far + 6.5, 0, z0 + 9.6]) + edges(near: [e - far - 6.5, 0, z0 + 9.6]), 1.6)'''),
 wheel=dict(color=2, bed="top", code='''
use base = part("base.part")
let z0 = base.bar_z + 5 + 0.3
sketch side_plan on xz { half = polygon([[0, z0], [11.6, z0], [11.6, z0 + 1.2], [10.2, z0 + 2.9], [10.2, z0 + 7.4], [9.2, z0 + 8.4], [0, z0 + 8.4]]) }
wheel = revolve(side_plan, axis: y)
sketch pin_plan on xy(z0 + 0.5) { pin = circle(r: base.pin_r, center: [base.crank, 0]) }
pin = extrude(pin_plan, 5.2, down: true)
'''+dish("bowl",4.6,0,"z0 + 8.4",4.2,1.1)),
 lid=dict(color=1, code='''
use base = part("base.part")
let z0 = base.lid_z
sketch plan on xy(z0) { lid = rect(2 * base.half, 42, corner: 15) - circle(r: 10.55) - repeat(circle(r: 2.15), at: [[-12, 15.8], [12, 15.8], [-12, -15.8], [12, -15.8]]) }
lid = extrude(plan, 3)
soft = fillet(edges(near: [base.half, 0, z0 + 3]), 1)
sketch cone_plan on xz { cone = polygon([[0, z0 - 0.1], [11.95, z0 - 0.1], [11.95, z0], [10.55, z0 + 1.4], [0, z0 + 1.4]]) }
cone = cut(cone_plan, axis: y)
sketch sinks_plan on xy(z0 + 3) { s = repeat(circle(r: 3), at: [[-12, 15.8], [12, 15.8], [-12, -15.8], [12, -15.8]]) }
sinks = cut(sinks_plan, depth: 1.8)''')),
 motion='''
SECONDS = 4
E = chosen(__file__)["crank"]
def spin(t): return 720 * keys(t, [(0, 0), (4, 1, "linear")])
def place(t): a = spin(t); return {"wheel": rot([0, 0, 1], a), "bar": move(E * math.cos(math.radians(a)) - E)}
def fingers(t):
    a = math.radians(spin(t)); x = E * math.cos(a); k = chosen(__file__); far = 24 + E + .5 + 6.1
    return [{"name": "thumb", "tip": [4.6 * math.cos(a), 4.6 * math.sin(a), 15.6], "dir": [.1, .3, -1], "r": 6.5}, {"name": "right", "tip": [far + x + .2, 0, 7.6], "dir": [-1, 0, -.1], "r": 7}, {"name": "left", "tip": [-far + x - .2, 0, 7.6], "dir": [1, 0, -.1], "r": 7}]''',
 label=dict(tagline="Two pads that nudge your fingers in turn", how="Hold the ends between finger and thumb and turn the dished wheel with your other thumb. A pin in a slot slides one bar, so the pads push out left, then right.", feel="A calm beat that moves from one fingertip to the other.", noise="soft", best_for="settling down before a task", hands=2,
  why_optimal="The pads move {best} mm for an easy turn of the wheel; a small 1 mm crank moves them {base} mm.", assembly="Lay the bar in the open base, drop the wheel's pin into its slot, and press the lid down over the four pegs.",
  contacts=[["bar","wheel","the pin slides in the slot"],["base","bar","the bar slides in its channel"],["base","lid","four pegs hold the lid"]], walls_ok={"base.part":"only at the tips of the small snap pegs"}, xray=["lid"], explode={"bar":[0,0,14],"wheel":[0,0,30],"lid":[0,0,42]}, camera=dict(az=25,el=44,zoom=1,hero=.5)),
 optimize='''
def score(v):
    e, r = v["crank"], v["pin_r"]; N = 4.0; mu = .3; side = lambda a: N / max(.05, math.cos(a) if False else 1)
    peak = max(N * e * abs(math.sin(q)) + mu * N * abs(math.cos(q)) * 0 + mu * N * r + mu * N * e * abs(math.cos(q)) for q in (i * math.pi / 60 for i in range(61)))
    tilt = N * e / 48; stress = 32 * N * 5.2 / (math.pi * (2 * r) ** 3)                                      # bar's cocking load at its guides; bending in the pin
    return 2 * e, peak <= 12 and stress <= .9 and e + r + .25 + 3 <= 8.2 and r >= 2, dict(peak_torque_nmm=peak, guide_load_n=tilt, pin_stress_mpa=stress)
search(__file__, "Travel of the pads, mm (maximise)", "mm", "higher", "Drive torque through a turn against 4 N on a pad, with friction of 0.3 at the pin and in the channel; bending stress across the pin's printed layers.",
 dict(crank=("Crank throw", "base.part", .5, 3, .05, "mm"), pin_r=("Pin radius", "base.part", 1.6, 3.4, .1, "mm")), score,
 ["at most 12 N·mm to turn against a 4 N press", "pin stress under 0.9 MPa, since it's loaded across its layers", "the yoke fits between the walls", "pin at least 4 mm thick"], dict(what="1 mm crank", crank=1, pin_r=2.6), "Assumes the two fingers press lightly. A hard pinch on both pads will stall it, which is harmless.")''')

# 20 ----------------------------------------------- swashplate and pins
if 20 in ONLY: toy(20, dict(
 rotor=dict(color=1, code='''
// Bottom wheel with a tilted track. The pins ride on the track.
param lift: length = 2 in 1..3.5 "Rise and fall of the wave, each way"
param pins: count = 10 in 6..14 "Pins"
param ring_r: length = 16.5 in 13..18 "Circle of pins"
let tilt = atan(lift / ring_r)
let mean = 7.6 + lift
sketch grip_plan on xy { rim = round(circle(r: 27) - spin(circle(r: 5, center: [30.4, 0]), count: 14), 1) - circle(r: 3.85) }
grip = extrude(grip_plan, 6)
soft = fillet(edges(grip.start, grip.side(rim_0)), 1.2)
sketch track_plan on xy(5) { track = circle(r: ring_r + 4) - circle(r: ring_r - 4) }
track = extrude(track_plan, 12)
slope = cut(above: place(origin: [0, 0, mean], z: [0 - sin(tilt), 0, cos(tilt)], x: [cos(tilt), 0, sin(tilt)]))
sketch sink_plan on xz { half = polygon([[0, -1], [5, -1], [5, 2.6], [0, 2.6]]) }
sink = cut(sink_plan, axis: y)'''.replace("soft = fillet(edges(grip.start, grip.side(rim_0)), 1.2)\n","")),
 cover=dict(color=0, bed="top", code='''
use rotor = part("rotor.part")
let r = rotor.ring_r
let deck = rotor.mean + rotor.lift + 4.9
// The cover hangs its own snap post down through the wheel.
sketch side_plan on xz { half = polygon([[0, deck], [r + 5.6, deck], [r + 5.6, 6.4], [r + 7.8, 6.4], [r + 7.8, deck + 1.6], [r + 6.4, deck + 3], [0, deck + 3]]) }
cover = revolve(side_plan, axis: y)
sketch holes_plan on xy { h = spin(circle(r: 2.95, center: [r, 0]), count: rotor.pins) }
holes = cut(holes_plan)
sketch hub_plan on xy(6.3) { hub = circle(r: 7) }
hub = extrude(hub_plan, deck - 6)
'''+post("post",0,0,"7","2.4",3.6,up=-1)+dish("bowl",0,0,"deck + 3",9.5,1.4)),
 pin=dict(color=2, bed="bottom", made="walls: 4, infill: 100", code='''
use rotor = part("rotor.part")
// Round foot below the deck, round head above it: too wide to leave either way once the cover is on.
let tall = rotor.lift * 2 + 8.4
sketch side_plan on xz { half = path([0, 0], line([1.4, 0]), arc([3.7, 2.3], center: [1.4, 2.3], way: ccw), line([3.7, 2.9]), line([2.6, 4]), line([2.6, tall - 1.8]), arc([0.8, tall], center: [0.8, tall - 1.8], way: ccw), line([0, tall])) }
pin = revolve(side_plan, axis: y)''')),
 copies=lambda V: dict(pin=[(V["ring_r"]*C(360*k/V["pins"]), V["ring_r"]*S(360*k/V["pins"]), 7.6 + V["lift"] + V["lift"]*C(360*k/V["pins"]) + .45, 0) for k in range(int(V["pins"]))]),
 motion='''
SECONDS = 4
V = chosen(__file__); A, N, R = V["lift"], int(V["pins"]), V["ring_r"]; T = math.atan(A / R); M = 7.6 + A
def spin(t): return 360 * 2 * t / 4
def lift(q):                                           # height of a round-footed pin on the tilted track at angle q from its high side
    c = math.cos(math.radians(q)); e = 1.4 * math.sqrt(1) + 2.3; return M + A * c + (2.3 / math.cos(T) - 2.3) + 1.4 * math.tan(T) + .02
def place(t):
    w = spin(t); out = {"rotor": rot([0, 0, 1], w)}
    for k in range(N): q = 360 * k / N; out["pin[%d]" % k] = move(R * math.cos(math.radians(q)), R * math.sin(math.radians(q)), lift(q - w))
    return out
def fingers(t):
    a = math.radians(spin(t) - 60); b = math.radians(spin(t) % 90 - 100) ; r = 27 + (0 if spin(t) % 90 < 70 else 5 * math.sin(math.pi * (spin(t) % 90 - 70) / 20)); b = math.radians((spin(t) % 90 if spin(t) % 90 < 70 else 70 * (90 - spin(t) % 90) / 20) - 110)
    return [{"name": "finger", "tip": [r * math.cos(b), r * math.sin(b), 3.4], "dir": [-math.cos(b), -math.sin(b), .1], "r": 7}]''',
 label=dict(tagline="A wave that runs round and round your palm", how="Cup the pins in your palm and turn the lower wheel with your fingers. A tilted track lifts each pin in turn, so a wave travels round.", feel="A ripple of small round bumps going round in a circle.", noise="soft", best_for="under the table in long meetings",
  why_optimal="Neighbouring pins never differ by more than {best} mm, so it feels like one wave; with six pins the steps are {base} mm.", assembly="Drop the pins into the upturned cover, feet up, lower the wheel onto its post and press until it clicks.",
  contacts=[["rotor","pin","the pins rest on the track"],["cover","pin","the pins slide in their holes"],["rotor","cover","the wheel turns on the cover's post"]], loop_note="", explode={"cover":[0,0,26],"pin":[0,0,12]}, camera=dict(az=25,el=34,zoom=1,hero=.9)),
 optimize='''
def score(v):
    A, n, R = v["lift"], int(v["pins"]), v["ring_r"]; step = 2 * A * math.sin(math.pi / n); tilt = math.degrees(math.atan(A / R)); room = 2 * R * math.sin(math.pi / n) - 7.4; mu = .3; g = 3; e = 3.7 + A
    jam = 1 - 2 * mu * math.tan(math.radians(tilt) + mu) * (3 + e) / g if False else 1 - mu * math.tan(math.radians(tilt) + .29) * (2 * (3.6 + A) / g + 1)
    return step, 2 * A >= 3.6 and room >= .8 and tilt <= 12 and jam >= .3 and R + 7.8 <= 24.4, dict(pin_travel_mm=2 * A, tilt_deg=tilt, between_feet_mm=room, jam_margin=jam)
search(__file__, "Biggest height difference between neighbouring pins, mm (minimise)", "mm", "lower", "Lift of each pin on a tilted plane, the space between their feet, and the usual limit for a guided pin pushed from the side with friction 0.3.",
 dict(lift=("Wave, each way", "rotor.part", 1, 3.5, .1, "mm"), pins=("Pins", "rotor.part", 6, 14, 1, ""), ring_r=("Circle of pins", "rotor.part", 13, 18, .5, "mm")), score,
 ["each pin rises at least 3.6 mm in all", "0.8 mm between feet", "track tilted 12 degrees at most", "pins can't jam in their holes (margin at least 0.3)", "cover at most 49 mm across"], dict(what="six pins", lift=1.8, pins=6, ring_r=16.5), "Pins fall back by their own weight, about a third of a gram, unless a palm presses them; turned upside down it stays quiet.")''')
