import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 26 ----------------------------------------------- nut that rides down a twisted column
if 26 in ONLY:
    import solid as so; from shapes import star
    def column(V):                                     # base plate, twisted column and snap post in one
        H = V["tall"]; m = so.twist(so.flat(star(V["core_r"], 1.3, 5)), H + .2, 360 * (H + .2) / V["lead"], 120).translate([0, 0, 4.8])
        m += so.revolve([[0, 0], [22, 0], [24, 2], [24, 3.4], [22.4, 5], [0, 5]]); p = 5 + H; m += so.revolve([[0, p - 3], [4.6, p - 3], [4.6, p + 3.4], [5.35, p + 4.15], [5.35, p + 4.5], [4, p + 5.8], [0, p + 5.8]])
        return so.stl(m - so.Manifold.cube([1.6, 12, 12], True).translate([0, 0, p + 2.6]))
    def nut(V):
        out = so.revolve([[0, 0], [17.6, 0], [20, 2.4], [20, 8.6], [17.6, 11], [0, 11]]); z = so.twist(so.flat(star(V["core_r"], 1.3, 5, .4)), 11.4, 360 * 11.4 / V["lead"], 40).rotate([0, 0, 0]).translate([0, 0, -.2]).rotate([0, 0, 360 * (-.2 + .4) / V["lead"]])
        grips = [so.cyl(3.2, -1, 12).translate([21.9 * C(k * 30), 21.9 * S(k * 30), 0]) for k in range(12)]; out -= z
        for g in grips: out -= g
        return so.stl(out)
    toy(26, dict(
     column=dict(color=1, code='''
param lead: length = 34 in 20..70 "Travel for each whole turn"
param core_r: length = 8 in 6..12 "Column radius"
param tall: length = 46 in 36..56 "Column height"
// Twisted five-lobed column on a wide foot, shaped from those three numbers.
column = import("column.stl")'''),
     nut=dict(color=0, made="walls: 4, infill: 100", code='''
// Heavy ring. Its bore is the column's star with 0.4 mm of air all round.
nut = import("nut.stl")'''),
     cap=dict(color=1, bed="top", code='''
use column = part("column.part")
let z0 = 5 + column.tall
sketch side_plan on xz { half = polygon([[4.85, z0], [22.4, z0], [24, z0 + 1.6], [24, z0 + 4], [22, z0 + 6], [6.2, z0 + 6], [6.2, z0 + 3.2], [4.85, z0 + 3.2]]) }
cap = revolve(side_plan, axis: y)''')),
     files={"column.stl": column, "nut.stl": nut}, copies=lambda V: dict(nut=[(0, 0, 5.2, 0)]),
     motion='''
SECONDS = 5
V = chosen(__file__); H, LEAD = V["tall"], V["lead"]; TOP = H - 11.4; MID = (H + 11) / 2; FALL = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["fall_s"] * 1.8      # shown at a little over half speed, so the spin can be seen
def flip(t): return keys(t, [(0, 0), (.3, 0), (.95, 180), (2.8, 180), (3.45, 360), (5, 360)])
def slide(t):                                          # it lets go once the column is well past level, then speeds up steadily to the end
    a, b = (t - .72) / FALL, (t - 3.22) / FALL; return TOP * (min(1, max(0, a)) ** 2 - min(1, max(0, b)) ** 2)
def root(t): return move(0, 0, 6 * math.sin(math.radians(flip(t))) ** 2) @ rot([1, 0, 0], flip(t), [0, 0, MID])
def place(t): z = slide(t); return {"nut": move(0, 0, 5.2 + z) @ rot([0, 0, 1], 360 * z / LEAD)}
def fingers(t):
    M = root(t); out = []
    for n, z in (("low", 2.6), ("high", H + 8)):
        p = M @ np.array([0, z, 0, 1]); p = M @ np.array([-24.2, 0, z, 1]); d = M[:3, :3] @ np.array([1, 0, 0]); out.append({"name": n, "tip": p[:3].tolist(), "dir": d.tolist(), "r": 7})
    return out''',
     label=dict(tagline="Turn it over and the ring spins itself down", how="Hold the two discs and turn it over. The heavy ring slides down the twisted column, and the twist makes it spin all the way. The animation shows the fall at just over half speed.", feel="A whirr and a soft landing, then you turn it over again.", noise="soft", best_for="watching while you think",
      why_optimal="The ring takes about {best} s to spin down and still won't stick on a rough print; a common steep twist drops it in {base} s.", assembly="Slide the ring over the column, then press the cap on until the post clicks.",
      contacts=[["column","nut","the ring rides on the twist"],["column","cap","the post holds the cap"]], loop_note="", explode={"nut":[0,0,20],"cap":[0,0,40]}, camera=dict(az=20,el=20,zoom=1,hero=.05)),
     optimize='''
def score(v):
    p, r, H = v["lead"], v["core_r"], v["tall"]; lam = math.atan(p / (2 * math.pi * r)); d = H - 11.4; k = 13.6
    def fall(mu):
        q = lam - math.atan(mu)
        if q <= 0: return 99
        return math.sqrt(2 * d / (9810 * (math.tan(q) / math.tan(lam)) / (1 + (2 * math.pi * k / p) ** 2 * math.tan(q) / math.tan(lam))))          # weight less what friction eats, against the ring's mass and spin
    t = fall(.25); margin = math.degrees(lam - math.atan(.35))
    return t, margin >= 9 and H <= 50 and 7 <= r <= 10 and 360 / p * 9.3 * math.pi / 180 <= 1.75, dict(fall_s=t, fall_slippery_s=fall(.15), fall_rough_s=fall(.35), degrees_above_sticking=margin)
search(__file__, "Time to spin down at middling friction, s (maximise)", "s", "higher", "A ring sliding down a steep screw: gravity along the twist, less friction, against the ring's mass and its spin. Friction from 0.15 to 0.35.",
 dict(lead=("Travel for each turn", "column.part", 20, 70, 1, "mm"), core_r=("Column radius", "column.part", 6, 12, .5, "mm"), tall=("Column height", "column.part", 36, 56, 2, "mm")), score,
 ["at least 9 degrees steeper than the angle where a rough print would stick", "column 14 to 20 mm thick, leaving weight in the ring", "at most 50 mm of column", "twist gentle enough to print without supports"], dict(what="steep 60 mm twist", lead=60, core_r=8, tall=46), "The first idea was a two second fall. This physics shows that a free ring can't be that slow without sticking on some prints, so about a quarter of a second is the honest best.")''')

# 27 ----------------------------------------------- nested tapered shells
if 27 in ONLY:
    NSH = 5
    COL = [0, 1, 2, 3, 0, 1]
    def shell(k):
        last = k == NSH; s = '''%s
let a = %s - %d * step
let q = 0.36
// Tapered soft-square shell. Its wide foot can't pass the shell outside it, and a small sloped lip keeps the shell inside from dropping out.
sketch out_plan on xy { o = rect(2 * a, 2 * a, corner: 2 * a * q) }
body = extrude(out_plan, high, draft: taper)
''' % ("""param taper: angle = 3.4 deg in 2..7 "Taper of the shells"
param air: length = 0.5 in 0.35..0.8 "Gap between shells"
param wall: length = 1.6 in 1.2..2.2 "Wall"
param high: length = 12 in 8..16 "Height"
let step = wall + air""" if k == 0 else 'use base = part("shell_0.part")\nlet taper = base.taper\nlet high = base.high\nlet wall = base.wall\nlet step = base.step', "31" , k)
        if k: s += "foot = chamfer(edges(body.start, body.sides), 1.7)\n"
        if last: return s + dish("bowl",0,0,"high",13,1.8)
        return s + '''let w = a - wall
frame up = place(origin: [0, 0, 1.94], z: [0, 0, -1], x: [1, 0, 0])
sketch room_plan on up { r = rect(2 * w, 2 * w, corner: 2 * a * q - wall) }
room = cut(room_plan, depth: high, draft: taper)
sketch lip_plan on xy(1.95) { r = rect(2 * w, 2 * w, corner: 2 * a * q - wall) }
lip = cut(lip_plan, depth: 1.14, draft: 44 deg)
sketch land_plan on xy(0.82) { r = rect(2 * w - 2.2, 2 * w - 2.2, corner: 2 * a * q - wall - 1.1) }
land = cut(land_plan)'''
    toy(27, {"shell_%d" % k: dict(color=COL[k], title="Middle" if k == NSH else "Shell %d" % (k+1), made="walls: 3, infill: 20", code=shell(k)) for k in range(NSH+1)},
     motion='''
SECONDS = 5
V = chosen(__file__); N = 5; T = V["air"] / math.tan(math.radians(V["taper"])) - .12
def push(t): return keys(t, [(0, 0), (.3, 0), (2.1, 1), (2.75, 1), (4.5, 0), (5, 0)]) * N * T
def lift(k, t):                                        # going up the middle leads and each shell catches the next; coming back the middle sinks into its neighbour first
    up = t < 2.4; j = N - k; s = push(t)
    if k == 0: return 0.0
    if up: return max(0.0, s - j * T)
    return min((N - j) * T, s) if True else 0
def place(t): return {"shell_%d" % k: move(0, 0, lift(k, t)) for k in range(1, N + 1)}
def fingers(t):
    z = lift(N, t); under = keys(t, [(0, 1), (2.2, 1), (2.6, 0), (4.6, 0), (4.95, 1), (5, 1)]); H = V["high"]
    return [{"name": "push", "tip": [0, 0, z - .1 - 24 * (1 - under)], "dir": [0, 0, 1], "r": 8}, {"name": "back", "tip": [0, 0, H + z - 1.6 + 26 * keys(t, [(0, 1), (2.2, 1), (2.7, 0), (4.5, 0), (4.95, 1), (5, 1)])], "dir": [.1, .25, -1], "r": 8}]
def root(t): return move(0, 0, 26)''',
     label=dict(tagline="Push through your hand and rings cascade out", how="Hold the outer shell and push the middle through with a finger. The shells climb out one after another into a tower. Push from the other side and they nest again.", feel="A run of soft catches, one for each shell.", noise="soft", best_for="fidgeting under a desk",
      why_optimal="It opens out by {best} mm from a flat {high} mm disc, and no shell can slip past the next; a common 6 degree taper gives {base} mm.".replace("{high}","12"), assembly="Prints assembled. Push the middle gently from below to free the shells, one by one.", in_place=True,
      contacts=[["shell_%d" % k,"shell_%d" % (k+1),"each shell's foot catches in the one outside it, which is the stop you feel"] for k in range(NSH)], explode={}, camera=dict(az=25,el=30,zoom=1,hero=2.2)),
     optimize='''
def score(v):
    t, g, w, h = math.radians(v["taper"]), v["air"], v["wall"], v["high"]; move = g / math.tan(t); a = 31 - 5 * (w + g); catch = h - move - 3.4; loose = (g + .15) / math.tan(t); bite = h * math.tan(t) - g - .15
    return 5 * move, g >= .45 and w >= 1.6 and catch >= 1.2 and bite >= .18 and a >= 19.4 and h <= 12, dict(each_step_mm=move, overlap_left_mm=catch, spare_taper_on_loose_print_mm=bite, middle_half_width_mm=a)
search(__file__, "How far it opens, mm (maximise)", "mm", "higher", "Tapered shells stop when the gap between them is used up: travel is gap over tan(taper). A loose printer adds 0.15 mm to every gap, and the shells must still catch.",
 dict(taper=("Taper", "shell_0.part", 2, 7, .1, "deg"), air=("Gap", "shell_0.part", .35, .8, .05, "mm"), wall=("Wall", "shell_0.part", 1.2, 2.2, .1, "mm"), high=("Height", "shell_0.part", 8, 16, .5, "mm")), score,
 ["gap at least 0.45 mm so the shells print apart", "walls at least 1.6 mm", "shells still overlap when open", "still catches with every gap 0.15 mm looser", "a middle wide enough for a thumb", "at most 12 mm thick when closed"], dict(what="6 degree taper", taper=6, air=.5, wall=1.5, high=12), "The catch is only a taper of a few tenths of a millimetre, so check the first print by pushing hard before you give it to anyone.")''')

# 28 ----------------------------------------------- one-path labyrinth
if 28 in ONLY:
    from shapes import maze
    def pieces(V):
        s, seg, _ = maze(V["pitch"], sweep=(320, -250, 180)); f = lambda p: "[%.4f, %.4f]" % tuple(p); return f(s) + ", " + ", ".join("arc(%s, center: %s, way: %s)" % (f(e), f(c), w) for e, c, w in seg)
    toy(28, dict(
     cup=dict(color=0, code='''
param pitch: length = 8 in 6.5..11 "Groove to groove"
param foot_r: length = 3 in 2.2..4 "Radius of the button's foot"
param neck_r: length = 1.9 in 1.4..2.6 "Radius of its neck"
let out = 3 * pitch + foot_r + 2.6
let top = 7.6
// Shallow cup. Its rim snaps over the maze plate in eight springy pieces.
sketch side_plan on xz { half = polygon([[0, 0], [out + 1.2, 0], [out + 2.2, 1], [out + 2.2, top - 0.6], [out + 1.6, top], [out - 0.1, top], [out - 0.45, top - 0.35], [out + 0.25, top - 1.05], [out + 0.25, 2.4], [0, 2.4]]) }
cup = revolve(side_plan, axis: y)
sketch slits_plan on xy(top) { s = spin(rect(5, 1.4, center: [out + 1, 0]), count: 8) }
slits = cut(slits_plan, depth: top - 2.4)'''),
     plate=dict(color=0, bed="top", title="Maze plate", code=lambda V: ('''
use cup = part("cup.part")
let r = cup.out
let f = cup.foot_r + 0.35
let n = cup.neck_r + 0.35
sketch plan on xy(2.5) { disc = circle(r: r) }
plate = extrude(plan, 4.9)
edge = chamfer(edges(plate.end, plate.sides), 1)
// One groove, no wrong turns: wide below for the foot, sloped in to the neck.
frame under = place(origin: [0, 0, 2.5], z: [0, 0, -1], x: [1, 0, 0])
sketch neck_plan on xy { path_line = stroke(%s, width: 2 * n) + circle(r: n) + circle(r: n, center: START) }
neck = cut(neck_plan)
sketch foot_plan on xy(3.9) { path_line = stroke(%s, width: 2 * f) + circle(r: f) + circle(r: f, center: START) }
foot = cut(foot_plan, depth: 3)
sketch slope_plan on place(origin: [0, 0, 3.89], z: [0, 0, -1], x: [1, 0, 0]) { path_line = stroke(%s, width: 2 * f) + circle(r: f) + circle(r: f, center: FLIP) }
slope = cut(slope_plan, depth: f - n, draft: 45 deg)''' % (pieces(V), pieces(V), re.sub(r"\[([-\d.]+), ([-\d.]+)\]", lambda m: "[%s, %.4f]" % (m[1], -float(m[2])), pieces(V)).replace("ccw","CW").replace("cw","ccw").replace("CW","cw"))).replace("START","[%.4f, %.4f]" % tuple(maze(V["pitch"])[0])).replace("FLIP","[%.4f, %.4f]" % (maze(V["pitch"])[0][0], -maze(V["pitch"])[0][1]))),
     button=dict(color=1, code='''
use cup = part("cup.part")
let f = cup.foot_r
let n = cup.neck_r
sketch side_plan on xz { half = polygon([[0, 2.55], [f - 0.3, 2.55], [f, 2.85], [f, 3.75], [n, 3.75 + f - n], [n, 7.5], [n + 1.5, 9], [n + 1.5, 10.2], [n + 0.7, 11], [0, 11]]) }
button = revolve(side_plan, axis: y)
'''+dish("bowl",0,0,"11",2.6,.6))),
     copies=lambda V: dict(button=[(*maze(V["pitch"], sweep=(320,-250,180))[0], 0, 0)]),
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import maze
SECONDS = 7
V = chosen(__file__); _, _, P = maze(V["pitch"], sweep=(320, -250, 180)); CUM = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
def at(t): s = CUM[-1] * keys(t, [(0, 0), (.2, 0), (3.3, 1), (3.7, 1), (6.8, 0), (7, 0)]); return float(np.interp(s, CUM, P[:, 0])), float(np.interp(s, CUM, P[:, 1]))
def place(t): x, y = at(t); return {"button": move(x, y, 0)}
def fingers(t): x, y = at(t); return [{"name": "finger", "tip": [x, y, 10.6], "dir": [.1, .35, -1], "r": 6.5}]''',
     label=dict(tagline="One long path in, and the same path out", how="Slide the button along the groove with a fingertip. There is only one way to go, winding in to the middle and back out, so you never have to look or decide.", feel="Smooth curves with a turn to look forward to.", noise="silent", best_for="listening, or calming down",
      why_optimal="It fits {best} mm of path into a disc you can hold; tighter 7 mm rings give {base} mm.", assembly="Drop the button into the upturned maze plate, press the cup over the back until its rim clicks, and turn it over.",
      contacts=[["cup","plate","the cup's rim snaps over the plate"],["plate","button","the button's foot slides in the groove"],["cup","button","the foot rides on the cup's floor"]], flexures=[dict(part="cup.part",thick_mm=2,strain_pct=2.3,limit_pct=2.5,how="rim piece bends out 0.4 mm once: about 3 t d / (2 L^2), L 5, eased by its curve")], explode={"plate":[0,0,18],"button":[0,0,8]}, camera=dict(az=15,el=58,zoom=1,hero=1.9)),
     optimize='''
from shapes import maze
import numpy as np
def score(v):
    p, f, n = v["pitch"], v["foot_r"], v["neck_r"]; P = maze(p, sweep=(320, -250, 180))[2]; L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); D = 2 * (3 * p + f + 4.8); wall = p - 2 * f - .7; hold = f - n - .7; tilt = math.degrees(math.atan(.35 / 1.2))
    laps = max(0, int((36 - (f + 4.8)) / p) - 0); return L * (D <= 66), wall >= 1.2 and hold >= .4 and n >= 1.8 and D <= 66, dict(across_mm=D, wall_between_grooves_mm=wall, foot_overlap_mm=hold)
search(__file__, "Length of the path, mm (maximise)", "mm", "higher", "True length of the path. Walls, the foot's grip under the groove's edges and the disc's size come from the same numbers, with 0.35 mm of air all round.",
 dict(pitch=("Groove to groove", "cup.part", 6.5, 11, .1, "mm"), foot_r=("Foot radius", "cup.part", 2.2, 4, .1, "mm"), neck_r=("Neck radius", "cup.part", 1.4, 2.6, .1, "mm")), score,
 ["walls between grooves at least 1.2 mm", "foot still held on a loose print", "neck at least 3.6 mm thick", "at most 66 mm across"], dict(what="small, coarse disc", pitch=7, foot_r=2.6, neck_r=1.8), "It assumes the same three-ring path. Turns have a radius of half the spacing, which a fingertip follows easily.")''')

# 29 ----------------------------------------------- trammel of Archimedes
if 29 in ONLY: toy(29, dict(
 base=dict(color=0, code='''
param reach: length = 14 in 9..20 "Pin to pin on the arm"
param slider_l: length = 15 in 9..20 "Slider length"
param slot_w: length = 6.6 in 5..9 "Width of the slots at the top"
param half: length = 27 in 22..32 "Half the base"
let floor_z = 2.4
let deep = 3.6
let air = 0.3
let w = slot_w / 2 + air
sketch plan on xy { body = rect(2 * half, 2 * half, corner: 0.72 * half) }
base = extrude(plan, floor_z + deep + air + 0.6)
soft = fillet(edges(base.start, base.sides), 1.4)
top_soft = fillet(edges(base.end, base.sides), 1)
// Two crossed slots, wider below, so the sliders can't lift out. The arm keeps them from reaching the open ends.
sketch slot_plan on yz {
  s = polygon([[0 - w - deep * 0.6, floor_z], [w + deep * 0.6, floor_z], [w + deep * 0.6, floor_z + 1.1], [w, floor_z + 1.1 + deep * 0.6], [w, 20], [0 - w, 20], [0 - w, floor_z + 1.1 + deep * 0.6], [0 - w - deep * 0.6, floor_z + 1.1]]) }
slot_x = cut(slot_plan)
slot_y = turn(slot_x, 90 deg, about: z)'''.replace("slot_y = turn(slot_x, 90 deg, about: z)","sketch slot_b_plan on xz {\n  s = polygon([[0 - w - deep * 0.6, floor_z], [w + deep * 0.6, floor_z], [w + deep * 0.6, floor_z + 1.1], [w, floor_z + 1.1 + deep * 0.6], [w, 20], [0 - w, 20], [0 - w, floor_z + 1.1 + deep * 0.6], [0 - w - deep * 0.6, floor_z + 1.1]]) }\nslot_y = cut(slot_b_plan)")),
 slider=dict(color=1, made="walls: 4, infill: 60", code='''
use base = part("base.part")
let z0 = base.floor_z + 0.15
let w = base.slot_w / 2
let d = base.deep * 0.6
let arm_z = base.floor_z + base.deep + base.air + 0.9
sketch end_plan on yz { s = polygon([[0 - w - d, z0], [w + d, z0], [w + d, z0 + 0.9], [w, z0 + 0.9 + d], [w, arm_z - 0.1], [0 - w, arm_z - 0.1], [0 - w, z0 + 0.9 + d], [0 - w - d, z0 + 0.9]]) }
slider = extrude(end_plan, base.slider_l, both: true)
sketch ends_plan on xy { round_off = rect(40, 40) - rect(base.slider_l, 2 * (w + d) + 1, corner: 2.4) }
ends = cut(ends_plan)
'''+post("pin",0,0,"arm_z - 2","arm_z + 2.6",2.3,lip=.45,slot=1.1,deep=5)),
 arm=dict(color=2, code='''
use base = part("base.part")
let z0 = base.floor_z + base.deep + base.air + 0.9
let end = 20
sketch plan on xy(z0) { arm = slot(from: [0 - base.reach, 0], to: [end - 2, 0], width: 11) + circle(r: 9.5, center: [end, 0]) - circle(r: 2.55) - circle(r: 2.55, center: [0 - base.reach, 0]) }
arm = extrude(plan, 4.6)
soft = fillet(edges(near: [end + 9.5, 0, z0 + 4.6]), 1.4)
sketch sinks_plan on xy(z0 + 4.6) { s = circle(r: 3.6) + circle(r: 3.6, center: [0 - base.reach, 0]) }
sinks = cut(sinks_plan, depth: 2.2)
'''+dish("bowl",20,0,"z0 + 4.6",7.6,1.5))),
 copies=lambda V: dict(slider=[(V["reach"],0,0,0),(0,0,0,90)], arm=[(V["reach"],0,0,0)]),
 motion='''
SECONDS = 4
V = chosen(__file__); D = V["reach"]
def turn(t): return 360 * 2 * t / 4
def place(t):                                          # one pin stays on each slot, always D apart, so the arm's end draws an ellipse
    a = math.radians(turn(t)); return {"slider[0]": move(D * math.cos(a)), "slider[1]": move(0, -D * math.sin(a)) @ rot([0, 0, 1], 90), "arm": move(D * math.cos(a)) @ rot([0, 0, 1], turn(t))}
def fingers(t): a = math.radians(turn(t)); return [{"name": "finger", "tip": [(D + 20) * math.cos(a), 20 * math.sin(a), 11.5], "dir": [.1, .35, -1], "r": 7}]''',
 label=dict(tagline="A crank that draws an ellipse in the air", how="Swing the arm with a fingertip in its dish. The two sliders take turns to cross the middle, and your finger travels round a smooth oval.", feel="Long and lazy one way, quick and short the other.", noise="soft", best_for="long calls",
  why_optimal="The sliders stay straight to within {best} degrees even as they cross the open middle; short 10 mm sliders tilt {base} degrees and catch.", assembly="Slide one slider into each slot from its open end, set the arm over both pins and press until they click.",
  contacts=[["base","slider","the sliders run in the slots"],["slider","arm","the arm turns on the pins"]], loop_note="", explode={"slider":[0,0,8],"arm":[0,0,22]}, camera=dict(az=25,el=48,zoom=1,hero=.45)),
 optimize='''
def score(v):
    d, l, w, h = v["reach"], v["slider_l"], v["slot_w"], v["half"]; base_w = w + 2 * 3.6 * .6; gap = base_w + .6; tilt = math.degrees(math.atan(2 * .3 / l)); held = (l - gap) / 2                       # guide left on each side of the crossing
    meet = d - math.hypot(l / 2, base_w / 2) * math.sqrt(2) * .98; cross = min(math.hypot(max(0, d * math.cos(q) - l / 2 - base_w / 2), max(0, d * math.sin(q) - l / 2 - base_w / 2)) for q in (i * math.pi / 40 for i in range(21)))
    apart = min(max(abs(d * math.cos(q)) - l / 2 - base_w / 2, abs(d * math.sin(q)) - l / 2 - base_w / 2) for q in (i * math.pi / 60 for i in range(31)))
    return tilt, held >= 1.4 and apart >= .4 and w >= 5 and h - d >= l / 2 + 1 and h <= 28 and d + 20 + 9.5 <= 52, dict(guide_each_side_of_crossing_mm=held, sliders_nearest_mm=apart, end_margin_mm=h - d - l / 2)
search(__file__, "Tilt of a slider in its slot, degrees (minimise)", "deg", "lower", "Slider length against 0.3 mm of play each side; the room between the two sliders as they pass the middle; and how much slot still guides a slider while it crosses the other one.",
 dict(reach=("Pin to pin", "base.part", 9, 24, .5, "mm"), slider_l=("Slider length", "base.part", 9, 22, .5, "mm"), slot_w=("Slot width", "base.part", 5, 9, .4, "mm"), half=("Half the base", "base.part", 22, 32, 1, "mm")), score,
 ["at least 1.4 mm of slot guides each end while crossing", "sliders never closer than 0.4 mm", "sliders stay inside the base", "base at most 56 mm across", "arm's end stays within 52 mm of the middle"], dict(what="short 10 mm sliders", reach=14, slider_l=10, slot_w=6.6, half=27), "Leaves out dust. A first few turns by hand will smooth the slots.")''')

# 30 ----------------------------------------------- captive tiles
TX = ["dish", "ridges", "dots", "ring", "cross", "waves", "dome", "groove"]
if 30 in ONLY:
    CELLS = [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),(0,2),(1,2)]
    def tex(n):
        top = "top_z"; c = "circle(r: 5.6)"
        return {"dish": dish("mark",0,0,top,5.4,1.2), "ridges": "sketch mark_plan on xy(top_z) { m = repeat(rect(9.6, 1.3), at: [[0, -4.4], [0, -2.2], [0, 0], [0, 2.2], [0, 4.4]]) }\nmark = cut(mark_plan, depth: 0.8)", "dots": "sketch mark_plan on xy(top_z - 0.5) { m = repeat(circle(r: 1.2), at: [[-4, -4], [0, -4], [4, -4], [-4, 0], [0, 0], [4, 0], [-4, 4], [0, 4], [4, 4]]) }\nmark = extrude(mark_plan, 1.3)",
          "ring": "sketch mark_plan on xy(top_z) { m = circle(r: 5) - circle(r: 3) }\nmark = cut(mark_plan, depth: 1)", "cross": "sketch mark_plan on xy(top_z) { m = rect(10, 2.4, corner: 1.1) + rect(2.4, 10, corner: 1.1) }\nmark = cut(mark_plan, depth: 1)", "waves": "sketch mark_plan on xy(top_z) { m = stroke([-4.6, -2.5], spline([[-2.3, -4], [0, -2.5], [2.3, -1], [4.6, -2.5]]), width: 1.6) + stroke([-4.6, 2.5], spline([[-2.3, 1], [0, 2.5], [2.3, 4], [4.6, 2.5]]), width: 1.6) }\nmark = cut(mark_plan, depth: 0.9)",
          "dome": "sketch mark_plan on xz { half = path([0, top_z - 1], line([5.4, top_z - 1]), line([5.4, top_z]), arc([0, top_z + 1.7], through: [2.9, top_z + 1.25])) }\nmark = revolve(mark_plan, axis: y)", "groove": "sketch mark_plan on xy(top_z) { m = turn(slot(from: [-3.6, 0], to: [3.6, 0], width: 4), 45 deg) }\nmark = cut(mark_plan, depth: 1.2)"}[n]
    vee = lambda w, d: "[[-%s, 0], [0, %s], [0, 0 - %s]]" % (d, d, d)
    TILE = '''
use base = part("base.part")
let p = base.pitch
let b = p / 2 - 0.15
let t = base.tongue
let c = t + 0.35
let mid = base.floor_z + 0.3 + 3.6
let top_z = mid + 3.6
sketch plan on xy(mid - 3.6) { tile = rect(2 * b, 2 * b, corner: 2.6) }
tile = extrude(plan, 7.2)
soft = chamfer(edges(tile.end, tile.sides) + edges(tile.start, tile.sides), 0.7)
// Grooves on the left and front sides, tongues on the right and back: every tile locks to its neighbours and to the frame.
sketch groove_x_plan on xz { g = polygon([[0 - b - 0.1, mid - c - 0.1], [0 - b + c, mid], [0 - b - 0.1, mid + c + 0.1]]) }
groove_x = cut(groove_x_plan)
sketch groove_y_plan on yz { g = polygon([[0 - b - 0.1, mid - c - 0.1], [0 - b + c, mid], [0 - b - 0.1, mid + c + 0.1]]) }
groove_y = cut(groove_y_plan)
sketch tongue_x_plan on xz { g = polygon([[b - 0.5, mid - t - 0.5], [b + t, mid], [b - 0.5, mid + t + 0.5]]) }
tongue_x = extrude(tongue_x_plan, 2 * b - 5.4, both: true)
sketch tongue_y_plan on yz { g = polygon([[b - 0.5, mid - t - 0.5], [b + t, mid], [b - 0.5, mid + t + 0.5]]) }
tongue_y = extrude(tongue_y_plan, 2 * b - 5.4, both: true)
'''
    toy(30, dict(
     base=dict(color=0, title="Frame", code=lambda V: '''
param pitch: length = 17 in 14..20 "Tile to tile"
param tongue: length = 1.3 in 0.8..2.2 "How far each tongue reaches in"
let floor_z = 2
let h = 1.5 * pitch
let mid = floor_z + 3.9
let top_z = mid + 3.4
let rim = 6
sketch plan on xy { body = rect(2 * h + 2 * rim, 2 * h + 2 * rim, corner: 4) }
base = extrude(plan, top_z)
soft = fillet(edges(base.end, base.sides) + edges(base.start, base.sides), 1.2)
sketch room_plan on xy(top_z) { room = rect(2 * h, 2 * h, corner: 1) + rect(2 * h + 2 * rim + 2, rim + 1, center: [0, h + rim / 2 + 0.5]) }
room = cut(room_plan, depth: top_z - floor_z)
// Tongues on the left and front walls, a groove in the right wall. The back wall is the gate that goes on last.
sketch left_plan on xz { g = polygon([[0 - h - 0.5, mid - tongue - 0.65], [0 - h + tongue - 0.15, mid], [0 - h - 0.5, mid + tongue + 0.65]]) }
left = extrude(left_plan, 2 * h - 2, both: true)
sketch front_plan on yz { g = polygon([[0 - h - 0.5, mid - tongue - 0.65], [0 - h + tongue - 0.15, mid], [0 - h - 0.5, mid + tongue + 0.65]]) }
front = extrude(front_plan, 2 * h - 2, both: true)
sketch right_plan on xz { g = polygon([[h - 0.1, mid - tongue - 0.45], [h + tongue + 0.35, mid], [h - 0.1, mid + tongue + 0.45]]) }
right = cut(right_plan, both: true, depth: 2 * h)
'''+"".join(post("peg_%d"%k, d*(1.5*V["pitch"]+2.6), 1.5*V["pitch"]+2.6, "1", "mid + 1.4", 1.5, lip=.4, slot=.8, deep=5) for k, d in enumerate((-1, 1)))),
     gate=dict(color=0, code='''
use base = part("base.part")
let h = base.h
let y0 = h + 0.05
let mid = base.mid
sketch plan on xy(base.floor_z + 0.05) { bar = rect(2 * h + 2 * base.rim, base.rim + 14, corner: 4, center: [0, h + base.rim - (base.rim + 14) / 2]) & rect(200, base.rim, center: [0, y0 + base.rim / 2]) }
bar = extrude(plan, base.top_z - base.floor_z - 0.05)
sketch slot_plan on yz { g = polygon([[h - 0.1, mid - base.tongue - 0.45], [h + base.tongue + 0.35, mid], [h - 0.1, mid + base.tongue + 0.45]]) }
groove = cut(slot_plan, both: true, depth: 2 * h - 3)
sketch holes_plan on xy { s = repeat(circle(r: 1.75), at: [[0 - h - 2.6, h + 2.6], [h + 2.6, h + 2.6]]) }
holes = cut(holes_plan)
sketch sinks_plan on xy(base.top_z) { s = repeat(circle(r: 2.05), at: [[0 - h - 2.6, h + 2.6], [h + 2.6, h + 2.6]]) }
sinks = cut(sinks_plan, depth: base.top_z - mid - 1.2)'''),
     **{"tile_%d" % (k+1): dict(color=[1,2,3,2,1,3,3,1][k], title="Tile, %s" % TX[k], code=TILE + tex(TX[k])) for k in range(8)}),
     copies=lambda V: {"tile_%d" % (k+1): [((x-1)*V["pitch"], (y-1)*V["pitch"], 0, 0)] for k, (x, y) in enumerate(CELLS)},
     motion='''
SECONDS = 6
V = chosen(__file__); P = V["pitch"]; START = {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1), 5: (1, 1), 6: (2, 1), 7: (0, 2), 8: (1, 2)}
def _plan():                                           # the empty square walks three times round the back right corner, and every tile is home again
    at = dict(START); gap = (2, 2); out = []
    for d in [(0, -1), (-1, 0), (0, 1), (1, 0)] * 3:
        c = (gap[0] + d[0], gap[1] + d[1]); k = next(i for i, q in at.items() if q == c); out.append((k, c, gap)); at[k] = gap; gap = c
    return out
MOVES = _plan(); STEP = 5.4 / len(MOVES)
def where(k, t):
    p = np.array(START[k], float)
    for i, (j, a, b) in enumerate(MOVES):
        if j == k: u = smooth((t - .3 - i * STEP) / (STEP * .6)); p = np.array(a) * (1 - u) + np.array(b) * u if u > 0 else p
    return p
def place(t): return {"tile_%d" % k: move((where(k, t)[0] - 1) * P, (where(k, t)[1] - 1) * P) for k in range(1, 9)}
def fingers(t):
    i = min(len(MOVES) - 1, max(0, int((t - .3) / STEP))); k = MOVES[i][0]; n = MOVES[(i + 1) % len(MOVES)][0]; u = float(smooth(((t - .3 - i * STEP) / STEP - .62) / .36)) if t > .3 else 0; p = where(k, t) * (1 - u) + where(n, t) * u; first = where(MOVES[0][0], 0)
    return [{"name": "thumb", "tip": [(p[0] - 1) * P, (p[1] - 1) * P, 10.6 + 5 * math.sin(math.pi * u)], "dir": [.1, .4, -1], "r": 6.5}]''',
     label=dict(tagline="Eight tiles to push about, and nothing to solve", how="Push any tile into the empty square. Each tile has its own texture, so there's a new one under your thumb after every move, and they can't fall out.", feel="Smooth slides that end in a soft stop, over eight different textures.", noise="soft", best_for="restless hands during a film",
      why_optimal="Tongues still hold by {best} mm even on a loose print, and the tiles are long enough not to jam; the usual 0.9 mm tongues hold by {base} mm.", assembly="Slide the eight tiles in from the open back, tongues to the right and back, then press the gate down over its two pegs.",
      contacts=[["base","gate","two pegs hold the gate"]]+[["base","tile_%d" % k,"tongue in groove, resting on the floor"] for k in range(1,9)]+[["gate","tile_%d" % k,"tongue in groove"] for k in range(1,9)]+[["tile_%d" % a,"tile_%d" % b,"tongue in groove"] for a in range(1,9) for b in range(a+1,9)], loop_note="", walls_ok={"base.part":"only at the tips of the small pegs","gate.part":"only beside the small pegs"}, explode={"gate":[0,10,14]}, camera=dict(az=15,el=56,zoom=1,hero=.55)),
     optimize='''
def score(v):
    p, t = v["pitch"], v["tongue"]; b = p - .3; loose = t - .3 - .45; mu = .3; jam = b / (2 * mu * (b / 2)) if True else 0; off = b / 2 - 2; width = 3 * p + 12; lean = math.degrees(math.atan(.3 * 2 / b)); wall = b / 2 - t - .35 - 5.6 if p < 16 else 9; web = 3.6 - t - .85
    return loose, b >= 1.6 * mu * 2 * off * 1.0 + 6 and width <= 62 and p >= 15 and web >= .7 and 6 - t - .35 >= 1.2 and 2.3 + .2 - t - .35 >= .6, dict(frame_mm=width, tile_rattle_deg=lean, wall_behind_groove_mm=6 - t - .35)
search(__file__, "Grip left on a loose print, mm (maximise)", "mm", "higher", "Reach of each sloped tongue less the drawn gap and 0.45 mm of print error; jam limit for a tile pushed at its edge with friction 0.3; walls behind each groove.",
 dict(pitch=("Tile to tile", "base.part", 14, 20, .2, "mm"), tongue=("Tongue", "base.part", .8, 2.2, .05, "mm")), score,
 ["tiles don't jam when pushed at one edge", "frame at most 62 mm across", "tiles at least 15 mm, about a thumb tip", "at least 0.7 mm of tile above and below a groove", "1.2 mm of frame behind a groove"], dict(what="0.9 mm tongues", pitch=17, tongue=.9), "Assumes the tiles print flat. A lifted corner would drag.")''')
