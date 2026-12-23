import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
F = lambda pts: "[" + ", ".join("[%.4f, %.4f]" % tuple(p) for p in pts) + "]"

# 31 ----------------------------------------------- two racks on one pinion
if 31 in ONLY:
    def rack(V, sign):
        m, z, T = V["m"], int(V["z"]), V["stroke"]; r = m * z / 2; p = math.pi * m; tan = math.tan(math.radians(20)); a, b = -T / 2 - 2.2 * m, T / 2 + 2.2 * m; h = p / 4 - .12; pts = []; off = 0 if z % 4 == 2 else p / 2
        for k in range(-40, 41):
            c = off + k * p
            if a + p / 2 < c < b - p / 2: pts += [(c - h - 1.2 * m * tan, r + 1.2 * m), (c - h + .95 * m * tan, r - .95 * m), (c + h - .95 * m * tan, r - .95 * m), (c + h + 1.2 * m * tan, r + 1.2 * m)]
        out = r + 1.2 * m + 3.6; full = [(a - 2, r + 1.2 * m)] + pts + [(b, r + 1.2 * m), (b, out), (a - 2, out)]; return F([(x, y * sign) for x, y in full][::sign])
    def bar(sign):
        return lambda V: '''
use base = part("base.part")
let r = base.r
let inner = base.inner
let front = inner + base.wall + 2.6 + base.stroke / 2
let y0 = %s
sketch rack_plan on xy(2.3) { teeth = polygon(%s) }
body = extrude(rack_plan, 6.2)
// Lower neck through the front of the case. The taller body behind it can't follow.
sketch neck_plan on xy(2.3) { neck = rect(front + 2 - (inner - base.stroke / 2 - 6), 3.4, center: [(front + 2 + inner - base.stroke / 2 - 6) / 2, %s * (r + 1.2 * base.m + 1.8)], corner: 0.6) }
neck = extrude(neck_plan, 4)
sketch pad_plan on xy(2.3) { pad = rect(7, base.half_w - 1.4, center: [front + 3.5, %s * (base.half_w / 2 + 0.3)], corner: 3) }
pad = extrude(pad_plan, 9.6)
soft = fillet(edges(pad.end, pad.sides) + edges(pad.start, pad.sides), 1)
''' % ("0", rack(V, sign), "1" if sign > 0 else "-1", "1" if sign > 0 else "-1")
    toy(31, dict(
     base=dict(color=1, code=lambda V: '''
param m: length = 1.2 in 0.9..1.8 "Tooth module"
param z: count = 14 in 12..18 "Teeth on the pinion"
param stroke: length = 18 in 12..24 "Travel of each bar"
let r = m * z / 2
let wall = 2.6
let inner = stroke + 2.2 * m + 2.3
let half_w = r + 1.2 * m + 3.6 + 0.3 + 2.4
let top = 8.8
sketch plan on xy { body = rect(2 * (inner + wall), 2 * half_w, corner: 3.6) }
base = extrude(plan, top)
soft = fillet(edges(base.start, base.sides), 1.4)
sketch room_plan on xy(top) { room = rect(2 * inner, 2 * (half_w - 2.4), corner: 1) }
room = cut(room_plan, depth: top - 2)
sketch doors_plan on xy(top) { d = repeat(rect(wall + 4, 4.2, center: [inner + wall / 2, 0]), at: [[0, r + 1.2 * m + 1.8], [0, 0 - r - 1.2 * m - 1.8]]) }
doors = cut(doors_plan, depth: top - 2)
sketch axle_plan on xy(1.5) { a = circle(r: 2.6) }
axle = extrude(axle_plan, 7)
sketch step_plan on xy(1.5) { s = circle(r: 4.4) }
step = extrude(step_plan, 0.8)
let px = (r + m + 0.6 + inner) / 2
''' + (lambda x: post('peg_a', -x, 0, '1.5', '10.2', 2.2, lip=.45, slot=.9, deep=6.5) + post('peg_b', x, 0, '1.5', '10.2', 2.2, lip=.45, slot=.9, deep=6.5))((V['m']*V['z']/2 + V['m'] + .6 + V['stroke'] + 2.2*V['m'] + 2.3)/2)),
     pinion=dict(color=0, made="walls: 4, infill: 60", code='''
use base = part("base.part")
sketch plan on xy(2.35) { g = gear(base.z, module: base.m, pressure_angle: 20 deg, backlash: 0.3) - circle(r: 2.9) }
pinion = extrude(plan, 6.1)'''),
     left_bar=dict(color=2, code=bar(1)), right_bar=dict(color=0, code=bar(-1)),
     lid=dict(color=1, bed="top", code='''
use base = part("base.part")
let inner = base.inner
let yb = base.r + 1.2 * base.m + 1.8
sketch plan on xy(8.85) { body = rect(2 * (inner + base.wall), 2 * base.half_w, corner: 3.6) }
lid = extrude(plan, 3.8)
soft = fillet(edges(lid.end, lid.sides), 1.4)
// Two blocks close the doors above the bars' necks, so the bars can't be pulled out.
sketch blocks_plan on xy(6.6) { b = repeat(rect(base.wall - 0.6, 3.8, center: [inner + base.wall / 2 - 0.3, 0]), at: [[0, yb], [0, 0 - yb]]) }
blocks = extrude(blocks_plan, 2.4)
sketch holes_plan on xy { h = repeat(circle(r: 2.45), at: [[0 - base.px, 0], [base.px, 0]]) + circle(r: base.r - base.m - 0.6) }
holes = cut(holes_plan)
sketch sinks_plan on xy(12.65) { h = repeat(circle(r: 3), at: [[0 - base.px, 0], [base.px, 0]]) }
sinks = cut(sinks_plan, depth: 2.65)
rim = chamfer(edges(near: [base.r - base.m - 0.6, 0, 12.65]), 1)''')),
     motion='''
SECONDS = 4
V = chosen(__file__); R = V["m"] * V["z"] / 2; T = V["stroke"]
def slide(t): return T / 2 * keys(t, [(0, 0), (.6, 1), (1, 1), (2, -1), (2.4, -1), (3.4, 1), (3.6, 1), (4, 0)])
def place(t): u = slide(t); return {"left_bar": move(-u), "right_bar": move(u), "pinion": rot([0, 0, 1], math.degrees(u / R))}
def fingers(t):
    u = slide(t); x = T + 2.2 * V["m"] + 2.3 + 2.6 + 2.6 + T / 2 + 7; y = R + 1.2 * V["m"] + 3.6 + 2.7; y = y / 2 + .3
    return [{"name": "first", "tip": [x - u, y, 6], "dir": [-1, -.15, -.12], "r": 7}, {"name": "second", "tip": [x + u, -y, 6], "dir": [-1, .15, -.12], "r": 7}]''',
     label=dict(tagline="Push one in and the other comes out to meet you", how="Rest two fingers on the pads. Push one in and the other slides out exactly as far, so every push sets up the next one.", feel="A smooth, geared roll with an even stop at each end.", noise="soft", best_for="listening on calls",
      why_optimal="Each pad travels {best} mm and one tooth should stand a 60 N squeeze; coarse 1.8 mm teeth leave only {base} mm in a case that still fits a palm.", assembly="Drop the pinion on its axle, lay the bars in level with each other, and press the lid on until both posts click.",
      contacts=[["base","pinion","the pinion turns on the axle and rests on the step"],["base","left_bar","the bar slides in the case"],["base","right_bar","the bar slides in the case"],["base","lid","two posts hold the lid"],["pinion","left_bar","gear teeth"],["pinion","right_bar","gear teeth"],["lid","left_bar","the lid keeps the neck low"],["lid","right_bar","the lid keeps the neck low"],["lid","pinion","the lid keeps the pinion down"]], walls_ok={"left_bar.part":"only at the tips of the rack teeth","right_bar.part":"only at the tips of the rack teeth"}, explode={"pinion":[0,0,16],"left_bar":[0,0,8],"right_bar":[0,0,8],"lid":[0,0,32]}, xray=["lid"], camera=dict(az=40,el=42,zoom=1,hero=1)),
     optimize='''
def score(v):
    m, z, T = v["m"], v["z"], v["stroke"]; r = m * z / 2; inner = T + 2.2 * m + 2.3; out = 2 * (inner + 2.6) + 2.6 + T + 7; wide = 2 * (r + 1.2 * m + 6.3); stress = 60 / (6.1 * m * .30); room = inner - (r + m + .6)
    return T, out <= 80 and wide <= 38 and stress <= 30 and z % 2 == 0 and room >= 6.4 and r >= 6, dict(longest_mm=out, wide_mm=wide, tooth_stress_60N_mpa=stress, room_for_post_mm=room)
search(__file__, "Travel of each pad, mm (maximise)", "mm", "higher", "Case and bar lengths follow from the travel and the tooth size. Tooth bending by the Lewis formula (form factor 0.30) for a hard 60 N push on one tooth.",
 dict(m=("Tooth module", "base.part", .9, 1.8, .1, "mm"), z=("Teeth", "base.part", 12, 18, 1, "int"), stroke=("Travel", "base.part", 12, 24, .2, "mm")), score,
 ["at most 80 mm long with a pad out", "at most 38 mm wide", "tooth stress at most 30 MPa at 60 N (PETG yields near 45)", "room for a post on each side of the pinion", "pinion at least 12 mm across"], dict(what="coarse 1.8 mm teeth", m=1.8, z=12, stroke=16), "Assumes one tooth takes the whole push, which is the worst case.")''')

# 32 ----------------------------------------------- bead train on a racetrack
if 32 in ONLY:
    RACE = '''import math, numpy as np
def spot(s, R, L):                                     # point on the racetrack at arc length s, starting at the middle of the top straight, going round to the left
    P = 2 * L + 2 * math.pi * R; s = s % P
    if s < L / 2: return np.array([-s, R])
    s -= L / 2
    if s < math.pi * R: a = math.pi / 2 + s / R; return np.array([-L / 2 + R * math.cos(a), R * math.sin(a)])
    s -= math.pi * R
    if s < L: return np.array([-L / 2 + s, -R])
    s -= L
    if s < math.pi * R: a = -math.pi / 2 + s / R; return np.array([L / 2 + R * math.cos(a), R * math.sin(a)])
    return np.array([L / 2 - (s - math.pi * R), R])
def train(s0, n, R, L):                                # n beads with equal straight-line gaps all round, found by secant steps; returns the arc places and the gap
    P = 2 * L + 2 * math.pi * R; at = lambda s: tuple(map(float, spot(s, R, L)))
    def walk(c):
        s = s0; out = [s]; p = at(s)
        for _ in range(n):
            q = s + c
            for _ in range(7):                         # straight-line distance grows almost one for one with arc length
                b = at(q); e = c - math.hypot(b[0] - p[0], b[1] - p[1]); q += e
                if abs(e) < 1e-7: break
            s = q; p = at(s); out.append(s)
        return out
    a, b = P / n * .97, P / n; fa, fb = walk(a)[-1] - s0 - P, walk(b)[-1] - s0 - P
    for _ in range(12):
        if abs(fb) < 1e-6 or fa == fb: break
        a, b, fa = b, b - fb * (b - a) / (fb - fa), fb; fb = walk(b)[-1] - s0 - P
    return walk(b)[:n], b
'''
    open(__file__.rsplit("/designs", 1)[0] + "/race.py", "w").write('"""A closed racetrack and a train of beads on it, spaced by straight-line gaps as real beads are."""\n' + RACE)
    from race import train, spot
    BEAD = '''
use base = part("base.part")
let f = base.foot
let n = base.neck
sketch side_plan on xz { half = polygon([[0, 2.5], [f - 0.3, 2.5], [f, 2.8], [f, 4.4], [n, 4.4 + f - n], [n, 8.95], [f - 0.5, 10.45 - 0.5], [f - 0.5, %s], [f - 1.6, %s], [0, %s]]) }
bead = revolve(side_plan, axis: y)
'''
    toy(32, dict(
     base=dict(color=2, code=lambda V: '''
param foot: length = 4.4 in 3.6..5.4 "Radius of a bead's foot"
param turn_r: length = 14 in 11..17 "Radius of the turns"
param run: length = 22 in 12..30 "Length of the straights"
let neck = foot - 1.9
let hx = run / 2 + turn_r + foot + 0.35 + 2.8
let hy = turn_r + foot + 0.35 + 2.8
let q = (turn_r + foot + 0.35 + 3.4) * cos(45 deg)
sketch plan on xy { body = rect(2 * hx, 2 * hy, corner: 6) }
base = extrude(plan, 2.4)
soft = chamfer(edges(base.start, base.sides), 0.8)
''' + (lambda x, y: ''.join(post('peg_%d' % k, a, b, '1.5', '6.6', 2.1, lip=.4, slot=.7, deep=4.6) for k, (a, b) in enumerate([(5, 0), (-5, 0), (x, y), (x, -y), (-x, y), (-x, -y)])))(V['run']/2 + (V['turn_r'] + V['foot'] + 3.75)*C(45), (V['turn_r'] + V['foot'] + 3.75)*C(45))),
     frame_ring=dict(color=2, bed="top", title="Outer track", code='''
use base = part("base.part")
let f = base.foot + 0.35
let n = base.neck + 0.35
let e = base.run / 2
let r = base.turn_r
let q = base.q
sketch plan on xy(2.45) { body = rect(2 * base.hx, 2 * base.hy, corner: 6) - slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r + n)) }
ring = extrude(plan, 6.3)
soft = fillet(edges(near: [0, base.hy, 8.75]), 1)
frame under = place(origin: [0, 0, 2.45], z: [0, 0, -1], x: [1, 0, 0])
sketch foot_plan on under { s = slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r + f)) }
foot = cut(foot_plan, depth: 2.3)
frame upper = place(origin: [0, 0, 4.74], z: [0, 0, -1], x: [1, 0, 0])
sketch slope_plan on upper { s = slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r + f)) }
slope = cut(slope_plan, depth: f - n + 0.01, draft: 45 deg)
sketch holes_plan on xy { h = repeat(circle(r: 2.35), at: [[e + q, q], [e + q, 0 - q], [0 - e - q, q], [0 - e - q, 0 - q]]) }
holes = cut(holes_plan)
sketch sinks_plan on xy(8.75) { h = repeat(circle(r: 2.8), at: [[e + q, q], [e + q, 0 - q], [0 - e - q, q], [0 - e - q, 0 - q]]) }
sinks = cut(sinks_plan, depth: 2.35)'''),
     island=dict(color=0, bed="top", code='''
use base = part("base.part")
let f = base.foot + 0.35
let n = base.neck + 0.35
let e = base.run / 2
let r = base.turn_r
sketch foot_plan on xy(2.45) { s = slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r - f)) }
foot = extrude(foot_plan, 2.4)
sketch slope_plan on xy(4.74) { s = slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r - f)) }
slope = extrude(slope_plan, f - n, draft: -45 deg)
sketch top_plan on xy(4.74 + f - n - 0.01) { s = slot(from: [0 - e, 0], to: [e, 0], width: 2 * (r - n)) }
top = extrude(top_plan, 8.75 - 4.73 - f + n)
sketch holes_plan on xy { h = repeat(circle(r: 2.35), at: [[5, 0], [-5, 0]]) }
holes = cut(holes_plan)
sketch sinks_plan on xy(8.75) { h = repeat(circle(r: 2.8), at: [[5, 0], [-5, 0]]) }
sinks = cut(sinks_plan, depth: 2.35)'''),
     bead=dict(color=1, code=BEAD % ("11.4", "12.5", "12.5") + dish("bowl", 0, 0, "12.5", 2, .4)),
     driver=dict(color=0, title="Driver bead", code=BEAD % ("14", "15.1", "15.1") + dish("bowl", 0, 0, "15.1", 2.1, .6))),
     copies=lambda V: (lambda n, R, L: (lambda s: dict(driver=[(*spot(s[0], R, L), 0, 0)], bead=[(*spot(q, R, L), 0, 0) for q in s[1:]]))(train(0, n, R, L)[0]))(int((2*V["run"]+2*math.pi*V["turn_r"])/(2*V["foot"]+.12)), V["turn_r"], V["run"]),
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from race import train, spot
SECONDS = 6
V = chosen(__file__); R, L = V["turn_r"], V["run"]; P = 2 * L + 2 * math.pi * R; N = int(P / (2 * V["foot"] + .12))
def lead(t): return P * keys(t, [(0, 0), (.1, 0), (5.9, 1), (6, 1)])
def place(t): s = train(lead(t), N, R, L)[0]; return {("driver" if k == 0 else "bead[%d]" % (k - 1)): move(*spot(q, R, L), 0) for k, q in enumerate(s)}
def fingers(t): p = spot(lead(t), R, L); return [{"name": "finger", "tip": [float(p[0]), float(p[1]), 14.7], "dir": [.1, .35, -1], "r": 6.5}]''',
     label=dict(tagline="Push one bead and the whole train goes round", how="Put a fingertip on the tall bead and push it round the track. It pushes the bead in front, which pushes the next, all the way round to its own back.", feel="A soft patter as the beads close up on the bends.", noise="soft", best_for="endless circles with one finger",
      why_optimal="The whole train has only {best} mm of slack, just enough never to jam on the bends; beads picked by eye leave {base} mm.", assembly="Press the island on, drop the beads round it, then press the outer track on until its four posts click.",
      contacts=[["base","frame_ring","four posts hold it"],["base","island","two posts hold it"],["base","bead","beads rest on the floor"],["base","driver","rests on the floor"],["bead","bead","beads push each other"],["bead","driver","beads push each other"],["frame_ring","bead","the lip holds the foot"],["frame_ring","driver","the lip holds the foot"],["island","bead","the lip holds the foot"],["island","driver","the lip holds the foot"]], explode={"island":[0,0,10],"frame_ring":[0,0,26],"bead":[0,0,14],"driver":[0,0,14]}, camera=dict(az=20,el=46,zoom=1,hero=.7)),
     optimize='''
from race import train
def score(v):
    f, R, L = v["foot"], v["turn_r"], v["run"]; P = 2 * L + 2 * math.pi * R; n = int(P / (2 * f + .12)); wide, deep = L + 2 * R + 2 * f + 6.3, 2 * R + 2 * f + 6.3; ok = wide <= 72 and deep <= 46 and R - f >= 5.6 and f >= 4 and P >= 120
    rough = P - n * 2 * f
    if not ok or rough < .1 * n or rough > 3.2: return rough, False, dict(beads=n)
    g = [train(k * P / n / 6, n, R, L)[1] - 2 * f for k in range(6)]; slack = n * min(g)
    return slack, min(g) >= .10, dict(beads=n, slack_least_mm=slack, slack_most_mm=n * max(g), gap_each_mm=min(g), wide_mm=wide, deep_mm=deep)
search(__file__, "Slack in the whole train at its tightest, mm (minimise)", "mm", "lower", "Beads touch in a straight line, not along the curve, so the train is longest on the bends. The true spacing is solved at six places along the track.",
 dict(foot=("Bead foot radius", "base.part", 3.6, 5.4, .1, "mm"), turn_r=("Turn radius", "base.part", 11, 17, .5, "mm"), run=("Straight length", "base.part", 12, 30, 1, "mm")), score,
 ["at least 0.10 mm between beads everywhere", "at most 72 by 46 mm", "island wide enough for its posts", "at least 120 mm of track, a full finger circle", "bead feet at least 8 mm across"], dict(what="beads picked by eye", foot=4.4, turn_r=14, run=22), "A printer that makes beads 0.1 mm too big would use up the slack. If the train is tight, scale the beads to 99 percent.")''')

# 33 ----------------------------------------------- detent slider
if 33 in ONLY:
    def key_edge(V, y0):
        p, A, rb = V["pitch"], V["bite"], 1.2; x = np.linspace(-2 * p - 1.4, 2 * p + 1.4, 121); y = A / 2 * (1 - np.cos(2 * np.pi * x / p)); y = np.where(np.abs(x) > 2 * p, 0 * y, y); d = np.where(np.abs(x) > 2 * p, 0, A * np.pi / p * np.sin(2 * np.pi * x / p)); q = np.hypot(1, d)
        return [(a + rb * u / w, y0 + rb + b - rb / w) for a, b, u, w in zip(x, y, d, q)]
    toy(33, dict(
     base=dict(color=0, code='''
param leaf: length = 1 in 0.8..1.6 "Leaf thickness"
param span: length = 40 in 34..46 "Leaf length"
param bite: length = 0.8 in 0.4..1.2 "Depth of each notch"
param pitch: length = 4.2 in 3.5..6 "Stop to stop"
param tall: length = 5 in 3.6..5.4 "Leaf width"
let y0 = 2.8
let yl = y0 + 1.2
let back = yl + leaf + bite + 0.7
let deck = 5.4
let hl = span / 2 + 4
sketch plan on xy { body = rect(2 * hl, 35, corner: 9) - rect(span, 2 * back, corner: 0.8) }
base = extrude(plan, 9.8)
soft = fillet(edges(base.start, base.sides) , 1.2)
// Dovetail track for the slider, open at both ends.
sketch track_plan on yz { s = polygon([[-13.3, deck], [13.3, deck], [13.3, 6.85], [11.2, 8.95], [11.2, 20], [-11.2, 20], [-11.2, 8.95], [-13.3, 6.85]]) }
track = cut(track_plan)
top_soft = chamfer(edges(near: [0, 17.5, 9.8]), 1)
top_soft_b = chamfer(edges(near: [0, -17.5, 9.8]), 1)
// Two leaves held at both ends, each with one round bump at its middle.
sketch leaf_plan on xy { l = repeat(rect(span + 1, leaf), at: [[0, yl + leaf / 2], [0, 0 - yl - leaf / 2]]) + repeat(circle(r: 1.2), at: [[0, y0 + 1.2 + 0.05], [0, 0 - y0 - 1.25]]) }
leaves = extrude(leaf_plan, tall)'''),
     key=dict(color=2, title="Notched key", code=lambda V: '''
use base = part("base.part")
sketch plan on xy(0.6) { k = polygon(%s) }
key = extrude(plan, 5.05)
''' % F(key_edge(V, 2.8)[::-1] + [(x, -y) for x, y in key_edge(V, 2.8)]) + post("pin_a", -V["pitch"]*1.5, 0, "5", "9.4", 2.2, lip=.4, slot=.9, deep=3.5) + post("pin_b", V["pitch"]*1.5, 0, "5", "9.4", 2.2, lip=.4, slot=.9, deep=3.5)),
     slider=dict(color=1, bed="top", code=lambda V: '''
use base = part("base.part")
sketch end_plan on yz { s = polygon([[-12.9, 5.7], [12.9, 5.7], [12.9, 6.7], [10.8, 8.8], [10.8, 11.8], [-10.8, 11.8], [-10.8, 8.8], [-12.9, 6.7]]) }
slider = extrude(end_plan, 28, both: true)
sketch round_plan on xy { r = rect(60, 60) - rect(28, 26, corner: 5) }
rounding = cut(round_plan)
sketch holes_plan on xy { h = repeat(circle(r: 2.45), at: [[%g, 0], [%g, 0]]) }
holes = cut(holes_plan)
sketch sinks_plan on xy(11.8) { h = repeat(circle(r: 3), at: [[%g, 0], [%g, 0]]) }
sinks = cut(sinks_plan, depth: 2.6)
sketch grip_plan on xy(11.8) { g = repeat(rect(1.4, 16, corner: 0.6), at: [[-11, 0], [11, 0]]) }
grip = cut(grip_plan, depth: 0.8)''' % ((-V["pitch"]*1.5, V["pitch"]*1.5)*2))),
     motion='''
SECONDS = 5
V = chosen(__file__); P, A, L = V["pitch"], V["bite"], V["span"]; STOPS = [0, 1, 2, 1, 0, -1, -2, -1, 0]
def slide(t):                                          # the thumb pushes slowly up each notch, and the leaves throw it into the next
    x = 0
    for i, (a, b) in enumerate(zip(STOPS, STOPS[1:])):
        u = min(1, max(0, (t - .15 - i * .6) / .5)); x += (b - a) * (.5 * smooth(u / .7) if u < .7 else .5 + .5 * smooth((u - .7) / .3))
    return P * x
def lift(t): x = slide(t); return A / 2 * (1 - math.cos(2 * math.pi * x / P))
def place(t): m = move(slide(t)); return {"slider": m, "key": m}
def deform(body, v, t):
    if body != "base": return v
    w = v.copy(); y = np.abs(v[:, 1]); m = (np.abs(v[:, 0]) < L / 2) & (y < 4 + V["leaf"] + .05) & (y > 2.7) & (v[:, 2] < V["tall"] + .01); u = np.abs(v[m, 0]) / (L / 2); w[m, 1] += np.sign(v[m, 1]) * lift(t) * (1 - 3 * u ** 2 + 2 * u ** 3); return w
def fingers(t): return [{"name": "thumb", "tip": [slide(t), 0, 11.6], "dir": [.1, .4, -1], "r": 8}]''',
     label=dict(tagline="It glides, then drops into the next stop", how="Hold the frame and push the slider with your thumb. It climbs a little, then two hidden leaves pull it into the next of five stops.", feel="Five soft snaps, like a magnet slider with no magnets.", noise="click", best_for="counting breaths or thoughts",
      why_optimal="It takes a push of 2 to 4 N to leave a stop while the leaves bend only {best} percent; short 36 mm leaves bend {base} percent.", assembly="Slide the slider in from one end, then press the notched key up from below until both pins click. The key stops it from leaving the track.",
      contacts=[["base","slider","the slider runs in the dovetail"],["base","key","the leaves' bumps ride on the notches"],["key","slider","the key is pinned to the slider"]], flexures=[dict(part="base.part",thick_mm=1.4,strain_pct=0.5,limit_pct=2.5,how="leaf held at both ends, pushed at its middle: 12 t d / L^2")], refine={"base":[["x",3]]}, explode={"slider":[0,0,16],"key":[0,0,-14]}, camera=dict(az=25,el=40,zoom=1,hero=.75)),
     optimize='''
def score(v):
    t, L, d, p, b = v["leaf"], v["span"], v["bite"], v["pitch"], v["tall"]; f = 192 * 2000 * b * t ** 3 / 12 * d / L ** 3; strain = 12 * t * d / L ** 2 * 100; peak = max(2 * f * (1 - math.cos(q)) / 2 * (d * math.pi / p * math.sin(q) + .25) / (1 - .25 * d * math.pi / p * math.sin(q)) for q in (k * math.pi / 60 for k in range(61)))
    crest = p * p / (4 * math.pi ** 2 * d / 2); drop = max(2 * f * (1 - math.cos(q)) / 2 * (d * math.pi / p * math.sin(q) - .25) for q in (k * math.pi / 60 for k in range(61)))
    return strain, 2 <= peak <= 4 and drop >= .6 and crest >= 1.5 and L / 2 >= 4 * p + 2.1 and L <= 46 and b <= 5 and d >= .6, dict(push_n=peak, pull_into_stop_n=drop, travel_mm=4 * p, crest_radius_mm=crest)
search(__file__, "Strain in the leaves, percent (minimise)", "%", "lower", "Leaf held at both ends and pushed at its middle: force 192 E I d / L^3, strain 12 t d / L^2 (PETG, 2 GPa). The slope of the notch and friction of 0.25 turn that into the push you feel.",
 dict(leaf=("Leaf thickness", "base.part", .8, 1.6, .1, "mm"), span=("Leaf length", "base.part", 34, 46, 1, "mm"), bite=("Notch depth", "base.part", .4, 1.2, .1, "mm"), pitch=("Stop to stop", "base.part", 3.5, 6, .25, "mm"), tall=("Leaf width", "base.part", 3.6, 5.4, .2, "mm")), score,
 ["push of 2 to 4 N", "pulls into a stop with at least 0.6 N after friction", "notch at least 0.6 mm deep", "crests round enough for the bump", "room for four steps of travel", "leaf at most 46 mm"], dict(what="short 36 mm leaves", leaf=1.2, span=36, bite=.8, pitch=4, tall=5), "Friction of printed plastic varies from about 0.15 to 0.35, so the push can differ by a third.")''')

# 34 ----------------------------------------------- closing iris, all leaves in one plane
if 34 in ONLY:
    def leaf(V):
        n, s, h = int(V["leaves"]), V["open_r"], V["pin_r"]; Rw = h + 6; g = .12; b = 180 / n; e = g / S(b)
        from shapely.geometry import Polygon, Point
        w = Polygon([(0, e), (-60 * S(b), e + 60 * C(b)), (60 * S(b), e + 60 * C(b))]) & Point(0, 0).buffer(Rw - .1, 90) & Point(-s, 0).buffer(Rw - .1, 90); w = w.buffer(-.5).buffer(.5); return list(w.exterior.coords)[:-1]
    toy(34, dict(
     base=dict(color=0, code='''
param leaves: count = 6 in 5..8 "Number of leaves"
param open_r: length = 13 in 8..18 "How far each leaf slides"
param pin_r: length = 22 in 18..25 "Distance of the pegs from the middle"
let rw = pin_r + 6
let deck = 4.2
sketch side_plan on xz { half = polygon([[0, 0], [rw + 4.6, 0], [rw + 5.6, 1], [rw + 5.6, 2.6], [rw + 2, 2.6], [rw + 2, 4], [rw + 2.7, 4.7], [rw + 2.7, 5.1], [rw + 2, 5.8], [rw + 2, 7.4], [rw + 0.3, 7.4], [rw + 0.3, deck], [0, deck]]) }
base = revolve(side_plan, axis: y)
// One straight guide for each leaf's peg.
sketch guide_plan on xy(deck) { g = spin(slot(from: [0 - open_r / 2 - 0.9, pin_r], to: [open_r / 2 + 0.9, pin_r], width: 3.5), count: leaves) }
guides = cut(guide_plan, depth: 2.4)
''' + dish("floor_bowl", 0, 0, "deck", 12, 1.4)),
     leaf=dict(color=1, code=lambda V: '''
use base = part("base.part")
// Wedge with its tip at the middle when shut. Every leaf slides along its neighbour's edge, so all of them share one level.
sketch plan on xy(4.4) { w = polygon(%s) - slot(from: [0 - base.open_r / 2 - 0.9, base.pin_r], to: [0.9 - base.open_r / 2, base.pin_r], width: 3.4) }
leaf = extrude(plan, 3)
soft = chamfer(edges(leaf.end, leaf.sides), 0.4)''' % F(leaf(V))),
     peg=dict(color=3, made="walls: 4, infill: 100", code='''
use base = part("base.part")
let x = 0 - base.open_r / 2
sketch foot_plan on xy(1.95) { s = slot(from: [x - 0.9, base.pin_r], to: [x + 0.9, base.pin_r], width: 3.2) }
foot = extrude(foot_plan, 5.4)
sketch pin_plan on xy(7.2) { c = circle(r: 1.5, center: [x, base.pin_r]) }
pin = extrude(pin_plan, 2.1)'''),
     rim=dict(color=2, bed="top", title="Turning rim", code='''
use base = part("base.part")
let rw = base.rw
sketch side_plan on xz { half = polygon([[base.pin_r - 3.6, 7.7], [rw + 3, 7.7], [rw + 3, 4.7], [rw + 2.25, 3.95], [rw + 2.25, 3.4], [rw + 2.7, 2.95], [rw + 5, 2.95], [rw + 6, 3.9], [rw + 6, 10.4], [rw + 4.8, 11.6], [base.pin_r - 2.4, 11.6], [base.pin_r - 3.6, 10.4]]) }
rim = revolve(side_plan, axis: y)
let r1 = sqrt(base.pin_r * base.pin_r + base.open_r * base.open_r / 4)
frame under = place(origin: [0, 0, 7.7], z: [0, 0, -1], x: [1, 0, 0])
sketch slot_plan on under { s = spin(slot(from: [0, base.pin_r - 0.1], to: [0, r1 + 0.1], width: 3.4), count: base.leaves) }
slots = cut(slot_plan, depth: 2)
sketch grip_plan on xy { g = spin(circle(r: 4, center: [rw + 9, 0]), count: 24) }
grips = cut(grip_plan)
// Slits let the skirt spring over the base's lip.
sketch slit_plan on under { s = spin(rect(8, 1.2, center: [rw + 5, 0]), count: 8) }
frame low = place(origin: [0, 0, 7.6], z: [0, 0, 1], x: [1, 0, 0])
sketch slit_b_plan on low { s = spin(rect(8, 1.2, center: [rw + 5, 0]), count: 8) }
slits = cut(slit_b_plan, depth: 5)'''.replace('''sketch slit_plan on under { s = spin(rect(8, 1.2, center: [rw + 5, 0]), count: 8) }\n''', ''))),
     copies=lambda V: dict(leaf=[(0, 0, 0, k * 360 / int(V["leaves"])) for k in range(int(V["leaves"]))], peg=[(0, 0, 0, k * 360 / int(V["leaves"])) for k in range(int(V["leaves"]))], rim=[(0, 0, 0, math.degrees(math.atan(V["open_r"] / 2 / V["pin_r"])))]),
     motion='''
SECONDS = 4
V = chosen(__file__); N, S, H = int(V["leaves"]), V["open_r"], V["pin_r"]; Q = math.atan(S / 2 / H)
def twist(t): return Q * keys(t, [(0, -1), (.2, -1), (1.7, 1), (2.2, 1), (3.7, -1), (4, -1)])
def place(t):                                          # a peg in a straight guide and a radial slot: it slides H tan(twist)
    s = S / 2 + H * math.tan(twist(t)); out = {"rim": rot([0, 0, 1], -math.degrees(twist(t)))}
    for k in range(N): out["leaf[%d]" % k] = out["peg[%d]" % k] = rot([0, 0, 1], 360 * k / N) @ move(s)
    return out
def fingers(t):
    a = -math.degrees(twist(t)); out = []
    for n, q in (("thumb", -60), ("finger", 120)): d = math.radians(q + a); out.append({"name": n, "tip": [(H + 12) * math.cos(d), (H + 12) * math.sin(d), 7.5], "dir": [-math.cos(d), -math.sin(d), -.3], "r": 7})
    return out''',
     label=dict(tagline="Twist the rim and it opens like an eye", how="Hold the base and twist the rim. All the leaves slide along each other and open onto a small bowl, then close again without a gap.", feel="A smooth twist with everything moving at once.", noise="soft", best_for="opening and closing while you decide",
      why_optimal="It opens {best} mm wide with a short twist and shuts completely, with every leaf in one flat layer; the usual eight small leaves give {base} mm.", assembly="Lay the leaves in a ring on the base, drop a peg through each into its guide, then press the rim down until it clicks all round.", hands=2,
      contacts=[["base","leaf","leaves slide on the deck"],["base","peg","each peg runs in its guide"],["leaf","leaf","each leaf slides along the next"],["leaf","peg","the peg sits in the leaf"],["rim","peg","the peg runs in the rim's slot"],["rim","leaf","the rim keeps the leaves down"],["base","rim","the rim clicks over the base's lip and turns on it"]], flexures=[dict(part="rim.part",thick_mm=2.4,strain_pct=1.6,limit_pct=2.5,how="skirt piece springs out 0.45 mm once, over a slit 5 mm deep and the curve beside it")], explode={"leaf":[0,0,14],"peg":[0,0,26],"rim":[0,0,42]}, camera=dict(az=20,el=58,zoom=1,hero=1.3)),
     optimize='''
def score(v):
    n, s, h = v["leaves"], v["open_r"], v["pin_r"]; q = math.pi / n; wide = 2 * s * math.cos(q); turn = 2 * math.degrees(math.atan(s / 2 / h)); across = 2 * (h + 12); lip = h - 3.6 - s; push = math.degrees(math.atan(s / 2 / h)); land = h * math.tan(q) - 2.5 - 1.7 / math.cos(q); web = 2 * h * math.sin(q) - s - 1.8 - 3.5
    return wide, across <= 66 and lip >= 1.5 and turn <= 40 and land >= 2 and web >= 1.2 and n >= 6, dict(rim_turn_deg=turn, across_mm=across, leaf_beside_peg_mm=land, wall_between_guides_mm=web, ring_covers_mm=lip)
search(__file__, "Width of the opening, mm (maximise)", "mm", "higher", "Exact geometry of wedge leaves that slide along each other's edges: the opening is a regular polygon. The rim's twist follows from a peg in a straight guide and a radial slot.",
 dict(leaves=("Number of leaves", "base.part", 5, 8, 1, "int"), open_r=("Slide of each leaf", "base.part", 8, 18, .25, "mm"), pin_r=("Peg distance", "base.part", 18, 25, .5, "mm")), score,
 ["at most 66 mm across", "rim turns at most 40 degrees", "leaves stay under the rim when open", "at least 2 mm of leaf on each side of its peg", "walls between guides at least 1.2 mm", "at least 6 leaves, so it reads as an eye"], dict(what="eight leaves with a small slide", leaves=8, open_r=9.5, pin_r=21), "The leaves need clean, straight edges. Lift marks on them would drag.")''')

# 35 ----------------------------------------------- texture stone
if 35 in ONLY:
    import trimesh
    def stone(V):
        nu, nv = 420, 96; lam, amp, dr = V["ridge"], V["deep"], V["dish_r"]; a = np.arange(nu) * 2 * np.pi / nu; T = trimesh.Trimesh
        def base(a, v):                                # v runs from the middle of the dish (0) over the crown and down to the edge of the flat (1)
            q = v * (math.pi / 2 + .72); ex = .82; c, s = np.sin(q), np.cos(q); R = 1 + .07 * np.cos(a - .6) + .035 * np.cos(2 * a + 1.1); x = 29 * R * np.sign(c) * np.abs(c) ** ex * np.cos(a); y = 22.5 * R * np.abs(c) ** ex * np.sin(a); z = 9.5 + np.where(s > 0, 10.5, 14.4) * np.sign(s) * np.abs(s) ** (1 / ex); return np.stack([x, y, z], -1)
        A, W = np.meshgrid(a, np.linspace(0, 1, nv + 1)[1:], indexing="ij"); P = base(A, W); P[..., 2] = np.maximum(P[..., 2], 0)
        d = np.hypot(P[..., 0] + 1.5, P[..., 1]); up = W < .62; Rb = (dr ** 2 + 3.2 ** 2) / 6.4; bowl = 20 - 3.2 + Rb - np.sqrt(np.maximum(Rb ** 2 - np.minimum(d, Rb * .999) ** 2, 0)); k = .9; z = P[..., 2]; h = np.clip(.5 + .5 * (bowl - z) / k, 0, 1); P[..., 2] = np.where(up, bowl * (1 - h) + z * h - k * h * (1 - h), z)
        du = np.roll(P, -1, 0) - np.roll(P, 1, 0); dv = np.gradient(P, axis=1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign((N * (P - [0, 0, 8])).sum(-1))[..., None]
        arc = np.cumsum(np.linalg.norm(np.diff(P, axis=1, prepend=P[:, :1]), axis=2), axis=1); ring = 26 * A; deg = np.degrees(A) % 360; step = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); zone = lambda lo, hi: step((deg - lo) / 14) * step((hi - deg) / 14)
        band = step((d - dr - 1) / 3) * step((P[..., 2] - 2.6) / 2.5); per = 2 * math.pi * 26; q = 2 * np.pi * round(per / lam) / per; rows = 2 * np.pi / lam
        ridge = .5 - .5 * np.cos(q * ring); dots = np.clip(np.sin(q * .62 * ring) * np.sin(rows * .62 * arc), 0, 1) ** .8 + np.clip(-np.sin(q * .62 * ring), 0, 1) * np.clip(-np.sin(rows * .62 * arc), 0, 1); waves = .5 - .5 * np.cos(rows * .85 * arc + 1.5 * np.sin(q * .3 * ring))
        P = P + N * (amp * band * (zone(15, 115) * ridge + zone(125, 215) * dots + zone(225, 325) * waves))[..., None]
        top = base(np.zeros(1), np.zeros(1))[0]; top[:] = [0, 0, float(np.mean(P[:, 0, 2]))]; low = np.array([0, 0, 0.0]); P[:, -1, 2] = 0
        idx = lambda i, j: (i % nu) * nv + j; f = []
        for i in range(nu):
            f.append((nu * nv, idx(i, 0), idx(i + 1, 0))); f.append((nu * nv + 1, idx(i + 1, nv - 1), idx(i, nv - 1)))
            for j in range(nv - 1): f += [(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1)), (idx(i, j), idx(i + 1, j + 1), idx(i + 1, j))]
        from manifold3d import Manifold, Mesh; import solid as so
        g = Manifold(Mesh(np.r_[P.reshape(-1, 3), [top], [low]].astype(np.float32), np.array(f, np.uint32)))
        if g.volume() < 0: g = Manifold(Mesh(np.r_[P.reshape(-1, 3), [top], [low]].astype(np.float32), np.array(f, np.uint32)[:, ::-1]))
        g = g.simplify(.035); print("stone", g.status(), g.num_tri(), round(g.volume())); return so.stl(g)
    toy(35, dict(stone=dict(color=0, made="walls: 4, infill: 40", code='''
param ridge: length = 2.6 in 1.6..4 "Ridge to ridge"
param deep: length = 0.7 in 0.3..1 "Height of the texture"
param dish_r: length = 12 in 9..14 "Radius of the thumb dish"
// Lopsided pebble with a thumb dish on top and four grounds round it: ridges, dots, waves and smooth. Shaped from those three numbers.
stone = import("stone.stl")''')), files={"stone.stl": stone},
     motion='''
SECONDS = 9
def root(t): return rot([0, 0, 1], -360 * keys(t, [(0, 0), (6.4, 1), (9, 1)]))
def fingers(t):
    a = math.radians(20 + 360 * keys(t, [(0, 0), (6.4, 1), (9, 1)])); w = keys(t, [(0, 0), (6.4, 0), (7, 1), (8.4, 1), (9, 0)]); s = .5 + .5 * math.sin(2 * math.pi * t * .75); R = 1 + .07 * math.cos(a - .6) + .035 * math.cos(2 * a + 1.1); q = .92 + .42 * s; r = math.sin(q) ** .82
    p = np.array([29 * R * r * math.cos(a), 22.5 * R * r * math.sin(a), 9.5 + 10.5 * max(0, math.cos(q)) ** (1 / .82) + .6]); d = np.array([-.55 * math.cos(a), -.55 * math.sin(a), -1]); u = 2 * math.pi * (t - 6.4) / 1.3; b = np.array([-1.5 + 4 * math.cos(u), 4 * math.sin(u), 17.6]); p = p * (1 - w) + b * w + np.array([0, 0, 5 * math.sin(math.pi * w)]); d = d * (1 - w) + np.array([-.2, .3, -1]) * w
    M = root(t)[:3, :3]; return [{"name": "finger", "tip": (M @ p).tolist(), "dir": (M @ d).tolist(), "r": 7}]''',
     label=dict(tagline="Four textures and a smooth dish in one stone", how="Rest your thumb in the dish, or let a finger wander round the edge. Ridges fade into dots, dots into waves, and waves into smooth ground.", feel="Fine and ticklish in one place, calm and smooth in the next.", noise="silent", best_for="meetings, buses, anywhere quiet",
      why_optimal="At a normal stroke the ridges press a fingertip in and out by {best} mm each second in all; fine 1.6 mm ridges manage {base} mm.", assembly="One piece. Print it on its flat base.", camera=dict(az=35,el=42,zoom=1,hero=1.6)),
     optimize='''
def score(v):
    p, h, r = v["ridge"], v["deep"], v["dish_r"]; gap = p * .55; sag = min(h, gap * gap / (8 * .55)); speed = 30; felt = sag * speed / p; land = p * .45; slope = math.degrees(math.atan(math.pi * h / p)); fit = 1 - abs(r - 12) / 30
    return felt * fit, land >= 1.0 and slope <= 45 and h <= .8, dict(sinks_mm=sag, ridges_each_second=speed / p, steepest_side_deg=slope, ridge_width_mm=land)
search(__file__, "Skin movement each second at a 30 mm/s stroke, mm (maximise)", "mm/s", "higher", "Simple model of a fingertip: skin sinks into a gap by gap^2 / (8 x 0.55 mm) until it touches the bottom, then counts how many gaps pass each second. The dish is matched to a thumb about 24 mm across.",
 dict(ridge=("Ridge to ridge", "stone.part", 1.6, 4, .1, "mm"), deep=("Texture height", "stone.part", .3, 1, .05, "mm"), dish_r=("Dish radius", "stone.part", 9, 14, .5, "mm")), score,
 ["ridges at least 1 mm wide, so a 0.4 mm nozzle draws them", "sides at most 45 degrees, so nothing feels sharp", "texture at most 0.8 mm high"], dict(what="fine 1.6 mm ridges", ridge=1.6, deep=.3, dish_r=10), "This is geometry, not a study of touch. Which texture feels best is personal.")''')
