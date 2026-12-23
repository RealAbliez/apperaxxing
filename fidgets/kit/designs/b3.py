import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
def mesh(v, f):
    from manifold3d import Manifold, Mesh
    m = Manifold(Mesh(np.array(v, np.float32), np.array(f, np.uint32)))
    return m if m.volume() > 0 else Manifold(Mesh(np.array(v, np.float32), np.array(f, np.uint32)[:, ::-1]))

# 47 ----------------------------------------------- writhing loop of quarter bends
if 47 in ONLY:
    import solid as so
    def bend(V):
        R, p, lip, slot, deep = 13.0, V["plug_r"], V["lip"], V["slot"], V["deep"]; ns, na = 30, 36; v, f = [], []; e = .15 / R
        for i in range(ns + 1):
            s = i / ns; t = e + s * (math.pi / 2 - 2 * e); r = 6.5 + .8 * math.sin(math.pi * s) + .32 * math.sin(math.pi * s) ** 2 * math.cos(2 * math.pi * 5 * (s - .5)); c = np.array([-R + R * math.sin(t), R - R * math.cos(t), 0]); n = np.array([math.sin(t), -math.cos(t), 0])
            for j in range(na): a = 2 * math.pi * j / na; v.append(c + n * r * math.cos(a) + np.array([0, 0, r * math.sin(a)]))
        for i in range(ns):
            for j in range(na): a, b, c, d = i*na + j, i*na + (j+1) % na, (i+1)*na + (j+1) % na, (i+1)*na + j; f += [(a, b, c), (a, c, d)]
        v += [np.array([-R + R * math.sin(e), R - R * math.cos(e), 0]), np.array([-R + R * math.cos(e), R - R * math.sin(e), 0])]; m0, m1 = len(v) - 2, len(v) - 1
        for j in range(na): f += [(m0, (j+1) % na, j), (m1, ns*na + j, ns*na + (j+1) % na)]
        body = mesh(v, f).trim_by_plane((0, 0, 1), -5.6)
        plug = so.revolve([[0, -3], [p, -3], [p, 2.9], [p + lip, 2.9 + lip], [p + lip, 3.3 + lip], [p - .8, 5.1 + lip], [0, 5.1 + lip]], 48) - so.Manifold.cube([slot, 40, deep + 3], True).translate([0, 0, 2.9 + 3 - (deep + 3) / 2 + lip])
        room = so.revolve([[0, -1], [p + .25, -1], [p + .25, 2.7], [p + lip + .45, 2.9 + .0], [p + lip + .45, 5.6 + lip], [p - .5, 7.4 + lip], [0, 7.4 + lip]], 48)
        out = body - room.rotate([0, 90, 0]).translate([-R, 0, 0]) + plug.rotate([-90, 0, 0]).translate([0, R, 0]); print("bend", out.status(), out.num_tri()); return so.stl(out)
    HEAD = '''param plug_r: length = 2.6 in 2.2..3.2 "Radius of the swivel plug"
param lip: length = 0.45 in 0.25..0.7 "How far its lip sticks out"
param slot: length = 0.8 in 0.6..1.4 "Split in the plug"
param deep: length = 8 in 5..10 "Depth of the split"
// Quarter bend with a socket at one end, a split snap plug at the other, and soft ribs in the middle.
bend = import("bend.stl")'''
    def asm(V):
        from meander import shape; P, D = shape(0.0); A = ['partdown 2', 'assembly "Meander" {', '  use yellow = part("yellow.part", copies: 6)', '  use blue = part("blue.part", copies: 6)']
        for i in range(12): x, y = D[i - 1], D[i]; z = np.cross(x, y); A += ["  frame at_%d = place(origin: [%.5f, %.5f, %.5f], z: [%.7f, %.7f, %.7f], x: [%.7f, %.7f, %.7f])" % (i, *(P[i] * 26), *z, *x), "  joint seat_%d = fixed(at_%d, %s[%d].home, same_way: true)" % (i, i, "yellow" if i % 2 == 0 else "blue", i // 2)]
        return "\n".join(A + ["}", ""])
    toy(47, dict(yellow=dict(color=0, title="Yellow bend", code=HEAD), blue=dict(color=1, title="Blue bend", code=HEAD)), files={"bend.stl": bend}, asm=asm,
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from meander import shape
SECONDS = 8
def way(t): return 2 * keys(t, [(0, 0), (.2, 0), (3.8, 1), (4.2, 1), (7.8, 0), (8, 0)])
def place(t):
    P, D = shape(way(t)); out = {}
    for i in range(12): M = np.eye(4); M[:3, 0] = D[i - 1]; M[:3, 1] = D[i]; M[:3, 2] = np.cross(D[i - 1], D[i]); M[:3, 3] = P[i] * 26 + [0, 0, 24]; out["%s[%d]" % ("yellow" if i % 2 == 0 else "blue", i // 2)] = M
    return out
def fingers(t):
    P, D = shape(way(t)); out = []
    for n, i in (("one", 0), ("two", 6)): p = P[i] * 26; q = p + 13 * .29 * (D[i] - D[i - 1]); r = q / (np.linalg.norm(q) + 1e-9); out.append({"name": n, "tip": (q + r * 7.6 + [0, 0, 24]).tolist(), "dir": (-r).tolist(), "r": 6.5})
    return out''',
     label=dict(tagline="Twist it and the whole loop writhes", how="Turn any bend and the others follow round the loop. It has no start, no end and no wrong way to twist it.", feel="Smooth swivels and soft ribs, always on the move.", noise="silent", best_for="keeping your fingers going while you listen",
      why_optimal="It takes about {best} N to pull a joint apart, well past an accidental tug, and still snaps in by hand; a plug with a small 0.25 mm lip lets go at {base} N.", assembly="Snap the bends end to end, yellow then blue. Bend the chain round and snap the last plug into the first socket.",
      contacts=[["yellow","blue","swivel joints, and end faces that turn on each other"]], flexures=[dict(part="yellow.part",thick_mm=2.2,strain_pct=2,limit_pct=2.5,how="half of the split plug pressed in: 3 t d / (2 L^2)")], supports_ok={"yellow.part":"the plug sticks out 6 mm above the bed. Give it one small support, which snaps off inside the joint","blue.part":"the plug sticks out 6 mm above the bed. Give it one small support, which snaps off inside the joint"}, camera=dict(az=25,el=48,zoom=1,hero=4)),
     optimize='''
def score(v):
    p, l, s, L = v["plug_r"], v["lip"], v["slot"], v["deep"]; t = p - s / 2; d = l - .25 + .02; strain = 150 * t * d / L ** 2; I = .11 * p ** 4 * (t / p) ** 3; k = 3 * 2000 * I / L ** 3; pull = 2 * k * d * (math.tan(math.radians(45)) + .3) / (1 - .3) ; push = 2 * k * d * (math.tan(math.radians(33)) + .3) / (1 - .3 * .65)
    return pull, strain <= 2 and push <= 45 and s / 2 >= l - .02 and 6.5 - p - l - .45 >= 1.6 and L <= 9 and p - .8 - s / 2 >= .8 and d > 0, dict(strain_pct=strain, push_in_n=push, wall_round_joint_mm=6.5 - p - l - .45)
search(__file__, "Pull to take a joint apart, N (maximise)", "N", "higher", "Each half of the split plug is a short beam (PETG, 2 GPa): strain 3 t d / (2 L^2), with friction 0.3 on a 45 degree lip.",
 dict(plug_r=("Plug radius", "yellow.part", 2.2, 3.2, .1, "mm"), lip=("Lip", "yellow.part", .25, .7, .05, "mm"), slot=("Split", "yellow.part", .6, 1.4, .1, "mm"), deep=("Split depth", "yellow.part", 5, 10, .5, "mm")), score,
 ["strain at most 2 % on the way in", "pushes in with at most 45 N", "the split can close as far as the lip needs", "at least 1.6 mm of wall round the joint", "plug tips at least 0.8 mm thick"], dict(what="small 0.25 mm lip", plug_r=2.4, lip=.3, slot=.8, deep=8), "The turning feel depends on print finish. Work each joint round a few times.")''')

# 50 ----------------------------------------------- linked cloth, printed in place
if 50 in ONLY:
    import solid as so
    def link(V):
        p, b, a = V["pitch"], V["bar"], V["air"]; q = p / 2; M = so.Manifold; box = lambda x0, x1, y0, y1, z0, z1: M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0]); s = 1.2; z1 = s + a; z2 = z1 + b; z3 = z2 + a; z4 = z3 + s; dk = z4 + 2 * a; top = dk + 1.6; e = q - .5; half = 3.7; gin = b / 2 + a; w = 1.5
        core = box(-2.9, 2.9, -2.9, 2.9, 0, dk + .1) - box(2.2, 3, -1.6, 1.6, -1, dk) - box(-1.6, 1.6, 2.2, 3, -1, dk)     # hollowed where the next loops swing in
        side = [box(2, q + b / 2, 1.95, half, 0, z2), box(2, q + b / 2, -half, -1.95, 0, z2), box(2, q - b / 2, 1.95, half, 0, dk + .1), box(2, q - b / 2, -half, -1.95, 0, dk + .1), box(q - b / 2, q + b / 2, -half, half, z1, z2)]             # legs to the next tile, with the bar between them
        ring = [box(-q - gin - w, -2, -1.15, 1.15, 0, s), box(-q - gin - w, -2, -1.15, 1.15, z3, z4), box(-q - gin - w, -q - gin, -1.15, 1.15, 0, z4), box(-q + gin, -2, -1.15, 1.15, 0, dk + .1)]                                      # closed loop round the next tile's bar
        m = core
        for t in side + ring: m += t + t.rotate([0, 0, 90])
        for sx in (1, -1):
            for sy in (1, -1):
                foot, head = (3.4, 4.6), (3.4, e - .8)
                if sx > 0 and sy > 0: pass
                m += M.hull_points(np.array([[sx * x, sy * y, 0] for x in foot for y in foot] + [[sx * x, sy * y, dk + .1] for x in head for y in head], np.float32))
        r = 1.6; tile = M.batch_hull([M.cylinder(1.1, r, r, 20).translate([x, y, dk]) + M.cylinder(1.6, r - .5, r - .5, 20).translate([x, y, dk]) for x in (e - r, r - e) for y in (e - r, r - e)])
        m += tile; parts = m.decompose(); print("link", m.status(), m.num_tri(), "bodies", len(parts), "tall %.2f" % top); return so.stl(m)
    toy(50, dict(link=dict(color=0, code='''
param pitch: length = 13 in 11..16 "Link to link"
param bar: length = 1.6 in 1.4..2.4 "Thickness of the bars"
param air: length = 0.45 in 0.35..0.7 "Air round each bar"
// Smooth tile on top. Below it, a bar on two sides and a closed loop on the other two, so every link is caught by its neighbours.
link = import("link.stl")''')), files={"link.stl": link}, copies=lambda V: dict(link=[((i - 2.5) * V["pitch"], (j - 2.5) * V["pitch"], 0, 0) for i in range(6) for j in range(6)]),
     motion='''
SECONDS = 7
V = chosen(__file__); P = V["pitch"]; ZP = 1.2 + V["air"] + V["bar"] / 2; MOST = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["bend_deg"] - 1.5
def folds(t):                                          # how far each of the five seams is bent, along x first and then along y
    a = keys(t, [(0, 0), (.2, 0), (1.3, 1), (2.6, 1), (3.4, 0), (7, 0)]); b = keys(t, [(0, 0), (3.5, 0), (4.6, 1), (5.8, 1), (6.7, 0), (7, 0)]); w = 2 * math.pi * t / 1.75
    return [MOST * a * (.62 + .38 * math.sin(w - k)) for k in range(5)], [MOST * b * (.62 + .38 * math.sin(w - k)) for k in range(5)]
def strip(q):                                          # six tiles hinged at their bars: turns and middles in the bending plane
    a = [0.0]
    for x in q: a.append(a[-1] + x)
    m = (a[0] + a[-1]) / 2; a = [x - m for x in a]; c = [np.zeros(2)]
    for i in range(1, 6): u, v = [np.array([math.cos(math.radians(x)), -math.sin(math.radians(x))]) for x in (a[i - 1], a[i])]; c.append(c[-1] + (u + v) * P / 2)
    c = np.array(c); return a, c - c.mean(0)
def place(t):
    qx, qy = folds(t); out = {}; bx = max(map(abs, qx)) >= max(map(abs, qy)); a, c = strip(qx if bx else qy)
    for i in range(6):
        for j in range(6):
            k = i if bx else j; s = ((j if bx else i) - 2.5) * P; at = [c[k, 0], s, c[k, 1]] if bx else [s, c[k, 0], c[k, 1]]
            out["link[%d]" % (6 * i + j)] = move(at[0], at[1], at[2] + 20) @ (rot([0, 1, 0], a[k]) if bx else rot([1, 0, 0], -a[k])) @ move(0, 0, -ZP)
    return out
def fingers(t): qx, qy = folds(t); bx = max(map(abs, qx)) >= max(map(abs, qy)); a, c = strip(qx if bx else qy); z = 20 + c[:, 1].max() - ZP - .6; return [{"name": "finger", "tip": [0, 0, z], "dir": [.75, 0, .4] if not bx else [0, -.75, .4], "r": 7.5}]''',
     label=dict(tagline="A small cloth that drapes, folds and pours", how="Drape it over your fingers, scrunch it in your fist, or pour it from hand to hand. One side is smooth and the other is full of little loops.", feel="Cool and slinky on top, nubbly underneath.", noise="soft", best_for="something to handle in a pocket",
      why_optimal="Each seam folds {best} degrees and the gaps are still wide enough to print without sticking; thicker 2 mm bars with less air fold only {base} degrees.", assembly="Prints flat, already linked. Flex it gently in both directions to free the links.", in_place=True,
      contacts=[["link","link","every bar runs through its neighbour's loop"]], walls_ok={}, camera=dict(az=35,el=34,zoom=1,hero=2.2)),
     optimize='''
def score(v):
    p, b, a = v["pitch"], v["bar"], v["air"]; reach = b / 2 + a + 1.5; up = math.degrees(math.atan(2 * a * .92 / reach)); foot = 1.2 + a + b / 2; floor = math.hypot(p / 2 - 2.9, 0) - math.hypot(b / 2, foot); tall = 2.4 + 4 * a + b + 1.6
    inside = math.degrees(2 * math.atan((p / 2 - 5.3) / foot)); bend = min(up, inside, 30); return bend, a >= .45 and b >= 1.6 and floor >= .4 and p <= 14 and tall <= 9, dict(bend_deg=bend, thick_mm=tall, sheet_mm=6 * p, drape_radius_mm=p / (2 * math.sin(math.radians(bend / 2))))
search(__file__, "How far each seam folds, degrees (maximise)", "deg", "higher", "Where parts first touch when a seam folds smooth side out: the loop's end against the next tile, and the feet of two neighbours against each other.",
 dict(pitch=("Link to link", "link.part", 11, 16, .25, "mm"), bar=("Bar", "link.part", 1.4, 2.4, .1, "mm"), air=("Air", "link.part", .35, .7, .05, "mm")), score,
 ["gaps at least 0.45 mm, so links print apart", "bars at least 1.6 mm (four lines)", "at most 14 mm from link to link", "at most 9 mm thick"], dict(what="2 mm bars with 0.35 mm of air", pitch=13, bar=2, air=.35), "Bridges under the tiles are 3 to 4 mm long. Turn cooling up.")''')

# 15 ----------------------------------------------- press to lock, press to let go
if 15 in ONLY:
    import solid as so; from latch import sizes, STEP, HALF; from shapes import spiral
    def crown(r0, r1, low, high, a0=0.0, a1=360.0, step=1.5, breaks=()):
        """Part ring between two heights that are functions of the angle; `breaks` are angles where a height may jump."""
        full = a1 - a0 >= 360 - 1e-9; A = set(np.round(np.arange(a0, a1 + 1e-9, step), 5)) | {round(a1, 5)}
        for b in breaks:
            for x in (b - .02, b + .02):
                if a0 < x < a1: A.add(round(x, 5))
            A.discard(round(b, 5))
        A = sorted(A); A = A[:-1] if full else A; v, f = [], []; n = len(A)
        for a in A:
            c, s = C(a), S(a); l, h = low(a), high(a); v += [(r0*c, r0*s, l), (r1*c, r1*s, l), (r1*c, r1*s, h), (r0*c, r0*s, h)]
        for i in range(n if full else n - 1):
            p, q = 4 * i, 4 * ((i + 1) % n)
            for j in range(4): k = (j + 1) % 4; f += [(p + j, q + j, q + k), (p + j, q + k, p + k)]
        if not full: e = 4 * (n - 1); f += [(0, 1, 2), (0, 2, 3), (e, e + 2, e + 1), (e, e + 3, e + 2)]
        return mesh(v, f)
    WF = 9.0; HP = [(23.6, 45 + 90 * k) for k in range(4)]
    saw = lambda a, off=0: (a - off) % STEP
    def shell(V):
        g = sizes(V); k = g["k"]; M = so.Manifold; edge = lambda a: g["z0"] + k * saw(a) + .06; stops = [STEP * i for i in range(17)]
        m = so.cyl(28.5, 2.2, g["high"]) - so.cyl(19.4, 0, g["roof"]) - so.cyl(16.2, 0, 99); m = so.revolve([[19.4, 2.2], [27.3, 2.2], [28.5, 3.4], [28.5, g["high"] - 1], [27.5, g["high"]], [16.2, g["high"]], [16.2, g["roof"]], [19.4, g["roof"]]])
        m += crown(16.3, 19.6, edge, lambda a: g["roof"] + 1, breaks=stops)
        for i in range(8): m -= crown(15, 19.55, lambda a: g["z0"] - 1, lambda a: g["top"] + .3, 45 * i - WF - 1.3, 45 * i + .4)                          # deep slots
        for i in range(4): m -= crown(15, 17.8, lambda a: g["z0"] - 1, lambda a: g["roof"], 90 * i + 11.2, 90 * i + 20.8)                              # grooves for the button's keys
        for r, a in HP: m -= so.cyl(2.35, 0, 9.6).translate([r * C(a), r * S(a), 0]); m -= so.cyl(2.85, 8, g["high"] + 1).translate([r * C(a), r * S(a), 0])
        print("shell", m.status(), m.num_tri(), len(m.decompose())); return so.stl(m)
    def cam(V):
        g = sizes(V); m = so.revolve([[16.3, g["ring_top"] + .05], [18.4, g["ring_top"] + .05], [19, g["ring_top"] + .65], [19, g["cam_top"]], [14.4, g["cam_top"]], [14.4, g["ring_top"] + 1.95], [15.7, g["ring_top"] + 1.2]])
        for i in range(8): m += crown(13.6, 18.9, lambda a: g["ring_top"] + 2.05, lambda a, i=i: g["top"] + g["k"] * (a - 45 * i) - .02, 45 * i - WF, 45 * i)
        print("cam", m.status(), m.num_tri()); return so.stl(m)
    def button(V):
        g = sizes(V); k = g["k"]; edge = lambda a: g["B"] + k * saw(a, HALF) + .04; stops = [HALF + STEP * i for i in range(17)]; m = crown(13, 15.9, edge, lambda a: g["cap"] - 2, breaks=stops)
        for i in range(4): m += crown(15.5, 17.4, edge, lambda a: g["roof"] - .1, 90 * i + 12, 90 * i + 20)
        m += so.revolve([[0, g["cap"] - 3], [11.5, g["cap"] - 3], [13.1, g["cap"] - 4.6], [15.9, g["cap"] - 4.6], [15.9, g["cap"] - 1.4], [14.5, g["cap"]], [11, g["cap"]], [6, g["cap"] - .7], [0, g["cap"] - 1.1]]); print("button", m.status(), m.num_tri(), len(m.decompose())); return so.stl(m)
    toy(15, dict(
     base=dict(color=1, code=lambda V: '''
param slope: angle = 28 deg in 22..36 "Slope of the saw-teeth"
param lift: length = 2.6 in 2..4 "How much higher the button stands when it's out"
param preload: length = 1.6 in 1..3 "How far the spring is always pressed"
param spring_t: length = 1.6 in 1.2..2.4 "Spring thickness"
param arm_w: length = 1.8 in 1.4..2.6 "Spring arm width"
let zp = %.4f
sketch side_plan on xz { half = polygon([[0, 0], [27.7, 0], [28.5, 0.8], [28.5, 2.1], [19.1, 2.1], [0, 2.1]]) }
base = revolve(side_plan, axis: y)
sketch hub_plan on xy(1) { h = circle(r: 3.7) }
hub = extrude(hub_plan, zp - 1)
''' % sizes(V)["post"] + post("stem", 0, 0, "zp - 1", "zp + %g" % (V["spring_t"] + .2), 2.1, lip=.4, slot=.7, deep=5) + "".join(post("peg_%d" % i, r * C(a), r * S(a), "1", "9.8", 2.1, lip=.4, slot=.7, deep=6) for i, (r, a) in enumerate(HP))),
     spring=dict(color=2, code=lambda V: '''
use base = part("base.part")
sketch plan on xy(base.zp + 0.02) { hub = circle(r: 5) - circle(r: 2.35)
  rim = circle(r: 18.6) - circle(r: 15.6)
  legs = %s }
spring = extrude(plan, base.spring_t)''' % " + ".join("polygon([%s])" % ", ".join("[%.3f, %.3f]" % tuple(q) for q in spiral(5, 15.6, 330, V["arm_w"], k, 3)) for k in range(3))),
     cam=dict(color=1, title="Turning ring", code='''
// Ring with eight fins. Their sloped tops ride on the saw-teeth.
cam = import("cam.stl")'''),
     button=dict(color=1, bed="top", code='''
// Button with a saw-tooth skirt, and four keys that keep it from turning or coming out.
button = import("button.stl")'''),
     shell=dict(color=0, bed="top", title="Housing", code='''
// Housing with a saw-tooth edge inside. Every other tooth opens into a deep slot.
shell = import("shell.stl")''')), files={"shell.stl": shell, "cam.stl": cam, "button.stl": button},
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from latch import sizes, state, HALF
from shapes import spiral_place
SECONDS = 5
V = chosen(__file__); G = sizes(V); OUT = G["B"]; IN = G["z0"] + G["k"] * HALF; DOWN = G["z0"] - G["k"] * HALF - .35
def edge(t): return keys(t, [(0, OUT), (.3, OUT), (.95, DOWN), (1.3, DOWN), (1.7, IN), (2.5, IN), (2.95, DOWN), (3.3, DOWN), (3.95, OUT), (5, OUT)])
from scipy.optimize import brentq
FREE = brentq(lambda t: edge(t) - IN - .001, 3.3, 3.95)     # when the rising button lets the ring go
def ring(t):                                           # the ring slips half a step at the bottom of each press, and the other half as the button comes back
    B = edge(t); n = 0; u = 0.0
    for s in (1.0, 1.7, 3.0, FREE):                   # the four slips
        if t >= s + .12: n += 1
        elif t > s: u = float(smooth((t - s) / .12)); break
        else: break
    a, z = state(B, n, G)
    if u > 0: q = HALF * (n + u); c = min(G["z0"] + G["k"] * (q % 22.5), B + G["k"] * ((q - HALF) % 22.5)); a, z = q, (min(z, c) if u < 1 else c)
    return a, z
def place(t): a, z = ring(t); return {"button": move(0, 0, edge(t) - OUT), "cam": move(0, 0, z - G["top"] - .03) @ rot([0, 0, 1], a)}
def deform(body, v, t):
    if body != "spring": return v
    d = ring(t)[1] - G["top"] - V["preload"] - .05; u, g = spiral_place(v, 5, 15.6, 330, 3); w = v.copy(); u = np.minimum(u / .9, 1); w[:, 2] += d * u * u * (3 - 2 * u); return w     # the last tenth of each arm merges into the stiff rim
def fingers(t): return [{"name": "thumb", "tip": [0, 0, G["cap"] - 1.1 + edge(t) - OUT], "dir": [.1, .3, -1], "r": 9}]''',
     label=dict(tagline="Press to lock, press again to let go", how="Press the button all the way and it stays down. Press again and it pops back up. A hidden ring turns one notch with every press.", feel="A firm push, a click at the bottom and a second one on the way back.", noise="click", best_for="a clear start and finish",
      why_optimal="The ring slides on with {best} N to spare even on a rough print; gentler 22 degree teeth would have only {base} N.", assembly="Clip the spring onto the middle post and lay the ring on it. Drop the button into the upturned housing, then press the base in until four pegs click.",
      contacts=[["base","spring","the spring clips onto the post"],["base","shell","four pegs hold the housing"],["spring","cam","the ring turns on the spring's rim"],["cam","button","saw-teeth push the ring round"],["cam","shell","fins run in the slots and on the saw-teeth"],["button","shell","keys slide in their grooves"]], flexures=[dict(part="spring.part",thick_mm=1.6,strain_pct=1.6,limit_pct=2.5,how="spiral arm held level at both ends: 3 t d / L^2")], loop_note="the ring has eight equal fins, so an eighth of a turn looks and works the same", xray=["shell"], refine={"spring":[["x",1.7],["y",1.7]]}, supports_ok={"button.part":"the key ends and saw-teeth are small steps under 2 mm"}, explode={"spring":[0,0,14],"cam":[0,0,30],"button":[0,0,48],"shell":[0,0,72]}, camera=dict(az=25,el=26,zoom=1,hero=.1)),
     optimize='''
from latch import sizes
def score(v):
    g = sizes(v); t, w = v["spring_t"], v["arm_w"]; L = math.radians(330 * .9) * 10.3; d = g["press"] + v["preload"]; strain = 300 * t * d / L ** 2; k = 3 * 12 * 2000 * w * t ** 3 / 12 / L ** 3; full, low = k * d, k * (v["preload"] + g["D"]); s = math.radians(v["slope"]); mu = .25
    turn = low * (math.sin(s) * math.cos(s) - mu * math.cos(s) ** 2) - low * .12 ; push = full * 1.35; pitch = 10.6 / (3 * 330 / 360); gap = pitch * .97 - w
    return turn, strain <= 2 and push <= 9 and gap >= 1.1 and g["cap"] <= 35 and k * v["preload"] >= .5 and g["D"] >= 2.4 and v["slope"] <= 34, dict(push_n=push, strain_pct=strain, stroke_mm=g["press"], tall_mm=g["cap"], stands_out_mm=g["D"], arm_gap_mm=gap)
search(__file__, "Force left over to turn the ring, N (maximise)", "N", "higher", "Spring force on a slope, less friction of 0.25 on the teeth and on the spring's rim. The spring is three beams held level at both ends (PETG, 2 GPa).",
 dict(slope=("Tooth slope", "base.part", 22, 36, 1, "deg"), lift=("Height it pops up", "base.part", 2, 4, .2, "mm"), preload=("Spring preload", "base.part", 1, 3, .2, "mm"), spring_t=("Spring thickness", "base.part", 1.2, 2.4, .1, "mm"), arm_w=("Arm width", "base.part", 1.4, 2.6, .1, "mm")), score,
 ["push of at most 9 N", "spring strain at most 2 %", "at most 35 mm tall", "gaps in the spring at least 1.1 mm", "pops up at least 2.4 mm, so you can feel which way it is"], dict(what="gentle 22 degree teeth", slope=22, lift=2.6, preload=1.6, spring_t=1.6, arm_w=1.8), "Sand or smooth the saw-teeth if a print catches. A drop of silicone oil helps.")''')
