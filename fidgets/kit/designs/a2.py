import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import sys, re, importlib.util
def wrapped(s):
    """Lay the slats round the drums, where they are at the start of the animation."""
    sys.path.insert(0, str(ROOT / "kit")); m = importlib.util.spec_from_file_location("m06", next((ROOT / "toys").glob("06_*")) / "motion.py"); M = importlib.util.module_from_spec(m); m.loader.exec_module(M); P = M.place(0)
    for n, i in re.findall(r"frame (slat|drum)_at_(\d+)", s): A = P["%s[%s]" % (n, i)]; s = re.sub(r"(frame %s_at_%s = place\().*" % (n, i), lambda q: q[1] + "origin: [%.5f, %.5f, %.5f], z: [%.7f, %.7f, %.7f], x: [%.7f, %.7f, %.7f])" % (*A[:3, 3], *A[:3, 2], *A[:3, 0]), s)
    return s
import math, numpy as np
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 6 ------------------------------------------------ belt of hinged slats
toy(6, dict(
 chassis=dict(color=0, bed='front', code='''
// Side cheek with the spine and two axle posts. The other cheek snaps onto the posts.
param n: count = 16 in 12..22 "Slats"
param pitch: length = 9 in 7..12 "Hinge to hinge"
param drum_r: length = 9 in 6..13 "Drum radius"
let run = drum_r + 2.75
let apart = (n * pitch - 2 * pi * run) / 2 + 0.25
let half = apart / 2
let edge = run + 3
let inner = 7.8
sketch cheek_plan on xz(inner) { outline = slot(from: [-half, 0], to: [half, 0], width: 2 * edge) }
cheek = extrude(cheek_plan, 3.4)
soft = fillet(edges(cheek.end, cheek.sides), 2)
sketch window_plan on xz(inner + 3.4) { w = slot(from: [-half, 0], to: [half, 0], width: 2 * run - 5) - repeat(circle(d: 14), at: [[-half, 0], [half, 0]]) - rect(2 * half, 5) - rect(5, 60) - repeat(rect(4, 60), at: [[-half, 0], [half, 0]]) - repeat(rect(12, 4), at: [[-half - 9, 0], [half + 9, 0]]) }
windows = cut(window_plan, depth: 3.4)
sketch spine_plan on xz(inner + 0.5) { outline = rect(apart - 2 * drum_r - 1.6, 2 * drum_r - 1, corner: 2) }
spine = extrude(spine_plan, 2 * inner + 0.3, down: true)
sketch post_plan on xz(inner + 0.5) { p = repeat(circle(d: 7), at: [[-half, 0], [half, 0]]) }
posts = extrude(post_plan, 2 * inner + 3.05, down: true)
sketch barb_plan on place(origin: [half, 0, 0], z: [0, 0, 1], x: [1, 0, 0]) { half_barb = polygon([[0, inner + 2.45], [3.5, inner + 2.45], [4, inner + 2.95], [4, inner + 3.2], [2.8, inner + 4.4], [0, inner + 4.4]]) }
barb = revolve(barb_plan, axis: y)
barb_b = mirror(barb, across: yz)
sketch slit_plan on xz(-inner - 5) { s = repeat(rect(1.4, 10), at: [[-half, 0], [half, 0]]) }
slits = cut(slit_plan, depth: 12)'''),
 lid=dict(color=0, bed="back", code='''
use f = part("chassis.part")
let half = f.half
sketch cheek_plan on xz(-f.inner - 3.4) { outline = slot(from: [-half, 0], to: [half, 0], width: 2 * f.edge) - repeat(circle(d: 7.5), at: [[-half, 0], [half, 0]]) }
cheek = extrude(cheek_plan, 3.4)
soft = fillet(edges(cheek.back, cheek.side(outline_0)), 2)
sketch window_plan on xz(-f.inner) { w = slot(from: [-half, 0], to: [half, 0], width: 2 * f.run - 5) - repeat(circle(d: 14), at: [[-half, 0], [half, 0]]) - rect(2 * half, 5) - rect(5, 60) - repeat(rect(4, 60), at: [[-half, 0], [half, 0]]) - repeat(rect(12, 4), at: [[-half - 9, 0], [half + 9, 0]]) }
windows = cut(window_plan, depth: 3.4)
sketch sink_plan on place(origin: [half, 0, 0], z: [0, 0, 1], x: [1, 0, 0]) { s = polygon([[0, f.inner + 2.6], [3.75, f.inner + 2.6], [5.2, f.inner + 4.05], [5.2, f.inner + 9], [0, f.inner + 9]]) }
sink = cut(sink_plan, axis: y)
sink_b = mirror(sink, across: yz)'''.replace("edges(cheek.back, cheek.side(outline_0))","edges(near: [0, f.inner + 3.4, f.edge])")),
 drum=dict(color=2, bed="back", code='''
use f = part("chassis.part")
sketch plan on xz(f.inner - 0.4) { outline = circle(r: f.drum_r) - circle(d: 7.5) - spin(circle(d: 2.6, center: [6.6, 0]), count: 6) }
drum = extrude(plan, 2 * f.inner - 0.8, down: true)
'''),
 slat=dict(color=1, bed="front", made="walls: 4, infill: 60", code='''
use f = part("chassis.part")
let p = f.pitch
// Hinge bar on y at [0, 0]; hook round the next slat's bar at [p, 0]. Printed on its side, so every ring is one unbroken loop.
sketch bar_plan on xz(7.4) { bar = circle(d: 2.6) }
bar = extrude(bar_plan, 9, down: true)
sketch ear_plan on xz(0) { ear = circle(r: 2.6) + polygon([[-2.6, 0], [2.6, 0], [3.4, 3.6], [-3.4, 3.6]]) }
ear = extrude(ear_plan, 7.4, down: true)
sketch hook_plan on xz(7.4) { hook = circle(r: 2.6, center: [p, 0]) + polygon([[3.2, 0.2], [p, -2.2], [p, 2.2], [3.4, 3.6], [3.2, 3.6]]) - circle(d: 3.1, center: [p, 0]) - polygon([[p, 0], [p - 2.6, -5], [p + 2.6, -5]]) - polygon([[p - 1.12, 0], [p + 1.12, 0], [p + 1.12, -4], [p - 1.12, -4]]) }
hook = extrude(hook_plan, 7, down: true)
sketch top_plan on xz(7.4) { top = path([-p / 2 + 0.25, 3.1], line([p / 2 - 0.25, 3.1]), line([p / 2 - 0.25, 4.2]), arc([-p / 2 + 0.25, 4.2], through: [0, 5.4])) }
top = extrude(top_plan, 14.8, down: true)''')),
 asm_edit=wrapped, copies=lambda V: dict(drum=[(-((V['n']*V['pitch']-2*math.pi*(V['drum_r']+2.75))/2+.25)/2,0,0,0),(((V['n']*V['pitch']-2*math.pi*(V['drum_r']+2.75))/2+.25)/2,0,0,0)], slat=[(i*V['pitch']-60,0,60,0) for i in range(int(V['n']))]),
 motion='''
SECONDS = 5
V = chosen(__file__); N, P, RD = int(V["n"]), V["pitch"], V["drum_r"]; R = RD + 2.75; L = (N * P - 2 * math.pi * R) / 2 + .25; PER = 2 * L + 2 * math.pi * R
def path(s):                                           # hinge line's loop, clockwise seen from the front: along the top to +x, round, and back below
    s %= PER
    if s < L: return np.array([-L / 2 + s, R])
    s -= L
    if s < math.pi * R: a = math.pi / 2 - s / R; return np.array([L / 2 + R * math.cos(a), R * math.sin(a)])
    s -= math.pi * R
    if s < L: return np.array([L / 2 - s, -R])
    a = -math.pi / 2 - (s - L) / R; return np.array([-L / 2 + R * math.cos(a), R * math.sin(a)])
def hinges(s0):                                        # each slat is rigid: step round by true chords, sharing the belt's slack out evenly
    s = [s0]
    for _ in range(N):
        a = path(s[-1]); lo, hi = P * .9, P * 1.12
        for _ in range(40):
            q = (lo + hi) / 2; lo, hi = (q, hi) if np.linalg.norm(path(s[-1] + q) - a) < P else (lo, q)
        s.append(s[-1] + q)
    e = PER - (s[-1] - s0); return [path(x + e * i / N) for i, x in enumerate(s)]
def drive(t): return P * keys(t, [(0, 0), (.25, 0), (1.35, 3), (1.75, 3), (2.85, 6), (3.25, 6), (4.35, 9), (5, 9)])
def place(t):
    d = drive(t); H = hinges(d); out = {}
    for i in range(N):
        a, b = H[i], H[i + 1]; q = b - a; out["slat[%d]" % i] = move(a[0], 0, a[1]) @ rot([0, 1, 0], -math.degrees(math.atan2(q[1], q[0])))
    for k, x in enumerate((-L / 2, L / 2)): out["drum[%d]" % k] = move(x, 0, 0) @ rot([0, 1, 0], math.degrees(d / RD))
    return out
def fingers(t):
    x = keys(t, [(0, -14), (.25, -14), (1.35, 13), (1.75, -14), (2.85, 13), (3.25, -14), (4.35, 13), (5, -14)]); z = keys(t, [(0, 0), (1.35, 0), (1.55, 8), (1.75, 0), (2.85, 0), (3.05, 8), (3.25, 0), (4.35, 0), (4.68, 8), (5, 0)])
    return [{"name": "thumb", "tip": [x, 0, R + 5.3 + z], "dir": [.35, 0, -1], "r": 8}]''',
 label=dict(tagline="A pocket conveyor your thumb can run for ever", how="Hold the frame and stroke the belt with your thumb. Hinged slats run round two drums, so the belt never comes to an end.", feel="A soft, even patter as each rounded slat passes.", noise="soft", best_for="reading on a screen",
  why_optimal="The belt rises and falls {best} mm as slats go round the drums, against {base} mm for a coarser belt, so it patters without bumping.", assembly="Clip the slats into a chain by pressing each hook over the next bar, wrap it round the drums, clip it shut, slide both drums onto the posts, and snap on the second cheek.",
  loop_note="the slats and drums are alike, and nine pitches along looks the same as none", xray=["lid"], explode={"lid":[0,22,0]}, 
  contacts=[["slat","slat","each hook rides on the next slat's bar"],["slat","drum","the belt rests on the drums"],["lid","chassis","the posts' barbs hold the lid"],["chassis","drum","each drum turns on its post"]],
  flexures=[dict(part="slat.part",thick_mm=1.05,strain_pct=2.1,limit_pct=2.5,how="hook opens 0.18 mm a side once as it clips on: 3 t d / (2 L^2), L 3.7"),dict(part="chassis.part",thick_mm=2.8,strain_pct=1.1,limit_pct=2.5,how="split post closes 0.25 mm a side once, L 12")], camera=dict(az=-28,el=24,zoom=1,hero=.8)),
 optimize='''
def score(v):
    n, p, r = int(v["n"]), v["pitch"], v["drum_r"]; R = r + 2.75; ripple = R * (1 - math.sqrt(max(0, 1 - (p / 2 / R) ** 2))); L = (n * p - 2 * math.pi * R) / 2; long = L + 2 * (R + 5.4); tall = 2 * (R + 5.4)
    return ripple, L >= 2 * r + 6 and long <= 76 and tall <= 36 and p >= 8.6 and ripple >= .3, dict(length_mm=long, height_mm=tall, drum_centres_mm=L)
search(__file__, "Rise and fall felt by the thumb, mm (minimise)", "mm", "lower", "Chordal rise of a rigid slat of the given pitch going round a drum, on a belt whose length must close exactly.",
 dict(n=("Slats", "chassis.part", 12, 22, 1, ""), pitch=("Hinge to hinge", "chassis.part", 7, 12, .25, "mm"), drum_r=("Drum radius", "chassis.part", 6, 13, .25, "mm")), score,
 ["ripple no less than 0.3 mm, so the thumb can still feel each slat", "at most 76 mm long and 36 mm tall", "pitch at least 8.6 mm, so a 2.6 mm hinge bar and its hook fit", "room for a spine between the drums"],
 dict(what="twelve coarse slats", n=12, pitch=12, drum_r=9), "The slats' own rounded tops add a finer patter that isn't counted.")''')

# 7 ------------------------------------------------ everting torus
toy(7, dict(
 core=dict(color=2, made="walls: 4, infill: 60", code='''
// Half of the ring that the beads roll on. Two alike: each has a peg at one end and a socket at the other.
param ring_r: length = 24 in 20..28 "Ring radius"
param beads: count = 16 in 10..20 "Beads"
param bead_r: length = 13 in 9..16 "Bead radius"
let core_r = 4
sketch end_plan on xz { disc = circle(r: core_r, center: [ring_r, 0]) }
bow = revolve(end_plan, axis: y, angle: -180 deg)
flat_foot = cut(below: xy(-2.85))
flat_top = cut(above: xy(2.85))
sketch peg_plan on place(origin: [ring_r, 0, 0], z: [0, 0, 1], x: [1, 0, 0]) { half = polygon([[0, 1], [2, 1], [2, -5], [2.35, -5.4], [2.35, -5.8], [1.4, -7], [0, -7]]) }
peg = revolve(peg_plan, axis: y)
sketch slit_plan on xy { slit = rect(0.9, 7, center: [ring_r, -4.5]) }
slit = cut(slit_plan)
sketch socket_plan on place(origin: [-ring_r, 0, 0], z: [0, 0, 1], x: [1, 0, 0]) { half = polygon([[0, -1], [2.6, -1], [2.2, 0.4], [2.2, 4.8], [2.65, 5.25], [2.65, 6.2], [1.6, 7.6], [0, 7.6]]) }
socket = cut(socket_plan, axis: y)'''),
 bead=dict(color=0, bed="bottom", code='''
use core = part("core.part")
// A disc that thins toward its rim by exactly the wedge that the ring's inside leaves free, so neighbours never touch as they roll.
let tilt = 180 deg / core.beads
let lean = tan(tilt)
let a = 0.22
let bore = 4.42
let half = formula(r, is: (core.ring_r - r) * lean - a)
let mouth = bore + half(bore) * half(bore) / (2 * core.ring_r) + 0.1
sketch section on xy { profile = path([mouth, -half(mouth)], line([core.bead_r - 1, -half(core.bead_r - 1)]), arc([core.bead_r - 1, half(core.bead_r - 1)], through: [core.bead_r, 0]), line([mouth, half(mouth)]), arc([mouth, -half(mouth)], through: [bore, 0])) }
bead = revolve(section, axis: y)
// Seven shallow flutes in the rim, so you can feel and see the roll.
sketch flute_plan on xz(-20) { f = spin(circle(r: 3.2, center: [core.bead_r + 2.1, 0]), count: 7) }
flutes = cut(flute_plan, depth: 40)'''),
 bead_b=dict(color=1, bed="bottom", title="Bead, second colour", code='''
bead = import("bead.part")''')),
 copies=lambda V: dict(bead=[(V['ring_r']*C(a),V['ring_r']*S(a),0,a) for a in [(2*k+.5)*360/V['beads'] for k in range(int(V['beads']/2))]], bead_b=[(V['ring_r']*C(a),V['ring_r']*S(a),0,a) for a in [(2*k+1.5)*360/V['beads'] for k in range(int(V['beads']/2))]]),
 asm_edit=lambda s: s.replace('use core = part("core.part")','use core = part("core.part", copies: 2)').replace("core.home","core[0].home").replace("\n}\n","\n  frame turned = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])\n  joint core_shut = fixed(turned, core[1].home, same_way: true)\n}\n"),
 motion='''
SECONDS = 4
V = chosen(__file__); N, R, RB = int(V["beads"]), V["ring_r"], V["bead_r"]
def roll(t): return 360 / 7 * keys(t, [(0, 0), (.2, 0), (1.5, 3), (2, 3), (3.3, 6), (4, 6)])
def place(t):
    out = {}
    for i in range(N):
        a = (i + .5) * 360 / N; out["bead%s[%d]" % ("_b" if i % 2 else "", i // 2)] = rot([0, 0, 1], a) @ move(R) @ rot([0, 1, 0], roll(t))
    return out
def fingers(t):                                       # two fingers push the outside down; the inside comes up through the hole
    out = []
    a = math.radians(-60); s = keys(t, [(0, 50), (.2, 50), (1.5, -45), (2, 50), (3.3, -45), (4, 50)]); far = keys(t, [(0, 0), (1.5, 0), (1.75, 9), (2, 0), (3.3, 0), (3.65, 9), (4, 0)])
    for q in (-90, 90):
        a = math.radians(q); b = math.radians(s); r = RB - .4 + far; d = R + r * math.cos(b); out.append({"name": "f%d" % q, "tip": [d * math.cos(a), d * math.sin(a), r * math.sin(b)], "dir": [-math.cos(a), -math.sin(a), -.3], "r": 7})
    return out''',
 label=dict(tagline="A ring that rolls through its own hole", how="Hold the ring at both sides and push the outside down. Every bead rolls on the core together, so the outside goes under and comes up through the middle, over and over.", feel="Like rolling a stack of smooth pebbles that never runs out.", noise="soft", best_for="waiting rooms",
  why_optimal="Gaps round the outside are {best} mm, against {base} mm for ten fatter beads, and no bead touches its neighbour.", assembly="Print the beads standing on their rims with a brim. Thread nine beads onto each half of the core, alternating the colours, then press the two halves together until both pegs click.",
  supports_ok={"core.part":"a 14 mm2 strip under the peg, under 1 mm above the bed; any sag there is inside the joint"}, loop_note="the beads' seven flutes are alike", contacts=[["core","core","the two halves meet and lock"]], flexures=[dict(part="core.part",thick_mm=1.55,strain_pct=1.2,limit_pct=2.5,how="split peg closes 0.2 mm a side once: 3 t d / (2 L^2), L 6.2")], xray=["bead[0]","bead_b[0]","bead[7]","bead_b[7]"], camera=dict(az=25,el=48,zoom=1,hero=.8)),
 optimize='''
def score(v):
    n, r, R = int(v["beads"]), v["bead_r"], v["ring_r"]; q = math.tan(math.pi / n); rim = (R - r + 1) * q - .22; gap = 2 * ((R + r - 1) * q - rim); long = 2 * (R - 4.42) * q - .44
    return gap, n % 2 == 0 and 2 * rim >= 3.4 and 2 * (R + r) <= 74 and R - r >= 8 and long >= 7 and r >= 11, dict(rim_mm=2 * rim, across_mm=2 * (R + r), hole_mm=2 * (R - r), bead_length_mm=long)
search(__file__, "Gap between beads round the outside, mm (minimise)", "mm", "lower", "Largest bead of revolution that clears the mid-plane to its neighbour at the inside of the ring, with 0.44 mm of air, worked out exactly.",
 dict(beads=("Beads", "core.part", 10, 20, 1, ""), bead_r=("Bead radius", "core.part", 9, 16, .5, "mm"), ring_r=("Ring radius", "core.part", 20, 28, .5, "mm")), score,
 ["bead rims at least 3.4 mm thick", "at most 74 mm across", "hole at least 16 mm, so no fingertip is nipped", "beads at least 7 mm long on the core so they don't tilt and bind", "beads at least 22 mm across, for a real grip"],
 dict(what="ten fat beads", beads=10, bead_r=13, ring_r=24), "Only geometry: how freely beads turn depends on how clean the printed core is.")''')
