import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

toy(1, dict(
 hub=dict(color=1, code='''
// Printed in place with the rollers and the rim. The barrels' bellies sit in a V in both races, so nothing can slide out.
param roller_r: length = 4.2 in 3.4..5.2 "Roller radius at its belly"
param pitch_r: length = 14.5 in 11..18 "Circle the rollers run on"
param rim_r: length = 29 in 24..31 "Rim radius"
param tall: length = 12 in 9..13 "Height"
let gap = 0.5
let step = 1.8
let mid = tall / 2
let race = pitch_r - roller_r - gap
sketch section on xz { half = polygon([[4.1, 0], [race + step - 0.6, 0], [race + step, 0.6], [race + step, mid - 1 - step], [race, mid - 1], [race, mid + 1], [race + step, mid + 1 + step], [race + step, tall - 0.6], [race + step - 0.6, tall], [4.1, tall], [4.1, tall - 3], [4.8, tall - 3.7], [4.8, 3.7], [4.1, 3]]) }
hub = revolve(section, axis: y)'''),
 rim=dict(color=0, code='''
use hub = part("hub.part")
let race = hub.pitch_r + hub.roller_r + hub.gap
let s = hub.step
let mid = hub.mid
let tall = hub.tall
let r = hub.rim_r
// A plain round rim: it looks the same however fast it turns.
sketch section on xz { half = path([race - s + 0.6, 0], line([r - 4, 0]), arc([r, 4], center: [r - 4, 4], way: ccw), line([r, tall - 4]), arc([r - 4, tall], center: [r - 4, tall - 4], way: ccw), line([race - s + 0.6, tall]), line([race - s, tall - 0.6]), line([race - s, mid + 1 + s]), line([race, mid + 1]), line([race, mid - 1]), line([race - s, mid - 1 - s]), line([race - s, 0.6])) }
rim = revolve(section, axis: y)'''),
 roller=dict(color=2, code='''
use hub = part("hub.part")
let r = hub.roller_r
let n = r - hub.step
let mid = hub.mid
sketch section on xz { half = polygon([[0, 0], [n - 0.4, 0], [n, 0.4], [n, mid - 1 - hub.step], [r, mid - 1], [r, mid + 1], [n, mid + 1 + hub.step], [n, hub.tall - 0.4], [n - 0.4, hub.tall], [0, hub.tall]]) }
roller = revolve(section, axis: y)'''),
 pad=dict(color=1, bed='top', made="walls: 4, infill: 40", code='''
// Finger pad, drawn over the hub's face at z = 0. It prints dish down, and its split stem snaps into the hub's hollow middle.
sketch disc_plan on xy(0.05) { disc = circle(r: 11.6) }
disc = extrude(disc_plan, 3.6)
soft = fillet(edges(disc.end, disc.sides), 1.5)
'''+dish("bowl",0,0,"3.65",8.6,1.3)+'''
sketch stem_plan on xz { half = polygon([[0, 1], [3.8, 1], [3.8, -3.2], [4.4, -3.8], [4.4, -4.2], [3.2, -5.6], [0, -5.6]]) }
stem = revolve(stem_plan, axis: y)
sketch slot_plan on xy(0) { slot = rect(1.6, 12) }
slot = cut(slot_plan, depth: 7)''')),
 copies=lambda V: dict(roller=[(V['pitch_r']*C(36*k),V['pitch_r']*S(36*k),0,36*k) for k in range(10)], pad=[(0,0,V['tall'],0),(0,0,0,0,-1)]),
 motion='''
SECONDS = 6
V = chosen(__file__); R, A = V["pitch_r"], V["roller_r"]
TURN = 2 * 360 * 2 * R / (R + A)                    # the rollers go round exactly twice, so the last frame matches the first
def rim(t):                                         # a flick, then a long glide to rest
    u = min(max((t - .5) / 5.1, 0), 1); return TURN * (1 - (1 - u) ** 2.4)
def place(t):
    q = rim(t); c = q * (R + A) / (2 * R); s = q * (R + A) / (2 * A); P = {"rim": rot([0, 0, 1], q)}      # rolling without slip on both races
    for k in range(10): P["roller[%d]" % k] = rot([0, 0, 1], c) @ move(R * math.cos(math.radians(36 * k)), R * math.sin(math.radians(36 * k))) @ rot([0, 0, 1], s - c + 36 * k)
    return P
def fingers(t):
    a = math.radians(keys(t, [(0, -70), (.42, -70), (.68, -15, "in"), (1.1, 0, "out"), (5.2, -70), (6, -70)])); r = keys(t, [(0, 38), (.42, 30.3), (.68, 30.3), (1, 44), (5.2, 44), (6, 38)])
    return [{"name": "thumb", "tip": [0, 0, 14.4], "dir": [0, .25, -1], "r": 8}, {"name": "flick", "tip": [r * math.cos(a), r * math.sin(a), 6], "dir": [-math.cos(a), -math.sin(a), -.25], "r": 7}]''',
 label=dict(tagline="A spinner that looks still while it spins", how="Pinch the two pads and flick the rim. Ten barrel rollers carry it round, and because the rim is a plain smooth ring there is nothing to flash past your eye.", feel="A light flick, then a long smooth hum in the fingertips.", noise="soft", best_for="thinking away from the desk",
  why_optimal="One flick keeps it turning {best} s in the model, against {base} s for a slimmer rim on common proportions.", assembly="The hub, ten rollers and rim print together, already in place. Free them with a slow twist, then snap a pad into each side of the hub.",
  loop_note="the rim is round and the ten rollers are alike, so the last frame matches the first", in_place=True, contacts=[['hub','pad','each pad snaps into the hub and turns with it; 0.05 mm of air drawn']], flexures=[dict(part="pad.part",thick_mm=3,strain_pct=2.2,limit_pct=2.5,how="split stem closes 0.3 mm a side once: 3 t d / (2 L^2), L 6.5")], explode={"pad[0]":[0,0,16],"pad[1]":[0,0,-16]}, camera=dict(az=30,el=36,zoom=1,hero=1.6)),
 optimize='''
def score(v):
    R, a, o, h = v["pitch_r"], v["roller_r"], v["rim_r"], v["tall"]; i = R + a + .5 - .9            # mean inside radius of the rim, mm
    m = 1.27e-6 * .85 * math.pi * (o * o - i * i) * h; I = .5 * m * (o * o + i * i) * 1e-6           # kg, kg m2 (85 % solid)
    w = min(1.0 / (o * 1e-3), math.sqrt(2 * .02 / I)); drag = .16 * m * 9.81 * R * 1e-3 * .25 + 9e-6 * a / 4      # a fingertip at 1 m/s, or 20 mJ if that comes first; weight slides on the V flanks, plus grease-free rolling
    n = math.floor(math.pi / math.asin(min(1, (a + .25) / R))); t = I * w / drag; grams = m * 1000
    ok = n >= 10 and R - a - .5 >= 9 and o - (R + a + .5) >= 6 and grams <= 32 and a - 1.8 >= 2.2 and h >= 2 * (1 + 1.8) + 4 and o <= 29.5
    return t, ok, dict(rim_g=grams, start_rev_s=w / 6.283, rollers_that_fit=n)
search(__file__, "Glide after one flick, s (maximise)", "s", "higher", "Rim inertia from its section, a flick at 1 m/s or 20 mJ, whichever comes first, and Coulomb drag from the rim's weight sliding on the V flanks (friction 0.16) plus a small rolling loss.",
 dict(roller_r=("Roller radius", "hub.part", 3.6, 5, .2, "mm"), pitch_r=("Roller circle", "hub.part", 12, 17, .5, "mm"), rim_r=("Rim radius", "hub.part", 24, 30, .5, "mm"), tall=("Height", "hub.part", 9.6, 13, .4, "mm")), score,
 ["ten rollers with 0.5 mm between them", "hub wide enough for a snap-in finger pad", "rim at least 6 mm thick", "rim at most 32 g", "roller necks at least 2.2 mm", "under 59 mm across"],
 dict(what="slim rim, usual proportions", roller_r=4.2, pitch_r=16, rim_r=26, tall=10), "Air drag and wobble are left out, and real printed friction varies a lot from printer to printer.")''')

toy(2, dict(
 ring=dict(color=0, code='''
// A herringbone ring gear inside a soft pebble. The V-shaped teeth hold every gear in, so there is no lid.
param m: length = 1.3 in 1..1.6 "Module"
param lash: length = 0.4 in 0.3..0.6 "Backlash"
param lean: angle = 24 in 10..35 "Lean of the teeth"
param tall: length = 14 in 10..16 "Height"
let mid = tall / 2
let shift = mid * tan(lean)
let ring_twist = shift / (18 * m) * 180 deg / pi
let half_tooth = 180 deg / 36
sketch pebble on xy { outline = round(ellipse(62, 55) + rect(40, 50, corner: 20), 8) }
body = extrude(pebble, tall)
soft = fillet(edges(body.top, body.sides) + edges(body.bottom, body.sides), 4)
sketch bore_a on xy(-0.01) { g = turn(gear(36, module: m, inside: true, pressure_angle: 25 deg, backlash: lash), half_tooth) }
sketch bore_b on xy(mid) { g = turn(gear(36, module: m, inside: true, pressure_angle: 25 deg, backlash: lash), half_tooth - ring_twist) }
sketch bore_c on xy(tall + 0.01) { g = turn(gear(36, module: m, inside: true, pressure_angle: 25 deg, backlash: lash), half_tooth) }
low = cut(loft: [bore_a, bore_b])
high = cut(loft: [bore_b, bore_c])'''),
 sun=dict(color=1, code='''
use ring = part("ring.part")
let w = ring.shift / (6 * ring.m) * 180 deg / pi
sketch a on xy { g = gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash) }
sketch b on xy(ring.mid) { g = turn(gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash), w) }
sketch c on xy(ring.tall) { g = gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash) }
low = loft([a, b])
high = loft([b, c])
// The button stands proud, so the thumb never meets the moving teeth.
sketch button_plan on xz { half = polygon([[0, ring.tall - 1], [5.2, ring.tall - 1], [5.2, ring.tall + 0.3], [8, ring.tall + 3.1], [8, ring.tall + 4.6], [0, ring.tall + 4.6]]) }
button = revolve(button_plan, axis: y)
soft = fillet(edges(button.near([0, 0, ring.tall + 4.6]), button.near([8, 0, ring.tall + 4])), 1)
'''+dish("bowl",0,0,"ring.tall + 4.6",6.4,1.2)),
 planet=dict(color=2, code='''
use ring = part("ring.part")
let w = 0 deg - ring.shift / (6 * ring.m) * 180 deg / pi
sketch a on xy { g = gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash) }
sketch b on xy(ring.mid) { g = turn(gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash), w) }
sketch c on xy(ring.tall) { g = gear(12, module: ring.m, pressure_angle: 25 deg, backlash: ring.lash) }
low = loft([a, b])
high = loft([b, c])
eye = hole(high.end, at: [0, 0], d: 4)''')),
 copies=lambda V: dict(planet=[(12*V['m']*C(90*k),12*V['m']*S(90*k),0,165+180*k) for k in range(4)]),
 motion='''
SECONDS = 6
V = chosen(__file__); M = V["m"]; TOTAL = 2 * 360 * 4 / 4        # carrier goes half way round: every planet lands on another's place
def sun(t): return TOTAL * keys(t, [(0, 0), (.4, 0), (5.6, 1), (6, 1)])
def place(t):
    s = sun(t); c = s / 4; p = c * (1 - 3); P = {"sun": rot([0, 0, 1], s)}
    for k in range(4): P["planet[%d]" % k] = rot([0, 0, 1], c) @ move(12 * M * math.cos(math.pi / 2 * k), 12 * M * math.sin(math.pi / 2 * k)) @ rot([0, 0, 1], p - c + 165 + 180 * k)
    return P
def fingers(t):
    a = math.radians(sun(t)); return [{"name": "thumb", "tip": [2 * math.cos(a), 2 * math.sin(a), 17.4], "dir": [.2 * math.cos(a), .2 * math.sin(a), -1], "r": 7}]''',
 label=dict(tagline="Turn the button and four gears roll round it", how="Hold the pebble and turn the raised button with your thumb. Four planet gears roll round it, meshing with the ring hidden in the pebble.", feel="A slow, even purr that passes from tooth to tooth.", noise="soft", best_for="phone calls",
  why_optimal="With {best} teeth in contact on average, against {base} for straight teeth of the same size, the load passes along without a bump.", assembly="Prints assembled. Twist the button gently both ways until the gears break free.", in_place=True,
  contacts=[["sun","planet","gear teeth share load; drawn with 0.4 mm of backlash"],["ring","planet","gear teeth share load; drawn with 0.4 mm of backlash"]], loop_note="the four planets are alike and swap places, so the last frame matches the first", xray=["ring"], walls_ok={k:"only at the tips of the slanted teeth, about 0.5 mm wide as on any small gear" for k in ("ring.part","sun.part","planet.part")}, camera=dict(az=20,el=46,zoom=1.05,hero=1)),
 optimize='''
def score(v):
    m, lash, lean, h = v["m"], v["lash"], v["lean"], v["tall"]; al = math.atan(math.tan(math.radians(25)) / 1); rb = lambda z: z * m / 2 * math.cos(al)
    e = lambda a, b: (math.sqrt((a * m / 2 + m) ** 2 - rb(a) ** 2) + math.sqrt((b * m / 2 + m) ** 2 - rb(b) ** 2) - (a + b) * m / 2 * math.sin(al)) / (math.pi * m * math.cos(al))
    face = h / 2 * math.tan(math.radians(lean)) / (math.pi * m); total = e(12, 12) + face; gap = lash / 2 * math.cos(math.radians(lean)) * math.cos(al) * 2; size = 2 * (18 * m + 1.25 * m + 2.6)
    return total, gap >= .32 and size <= 54 and lean <= 32 and m >= 1.2 and h <= 15 and m * 1.57 - lash >= 1.2 and h / 2 * math.tan(math.radians(lean)) <= 3.3, dict(gap_mm=gap, pebble_mm=size, transverse=e(12, 12), overlap=face)
search(__file__, "Average number of teeth carrying the load (maximise)", "teeth", "higher", "Transverse contact ratio from the involute geometry of the two 12-tooth pair at 25 degrees, plus the overlap that the slanted teeth add.",
 dict(m=("Module", "ring.part", 1, 1.5, .05, "mm"), lash=("Backlash", "ring.part", .3, .6, .05, "mm"), lean=("Lean of the teeth", "ring.part", 0, 34, 1, "deg"), tall=("Height", "ring.part", 10, 15, 1, "mm")), score,
 ["gap across the teeth at least 0.32 mm so they print free", "pebble at most 54 mm across its narrow side", "tooth at least 1.2 mm thick", "overhang on the teeth under 32 degrees", "15 mm tall at most", "the V no deeper than 3.3 mm"],
 dict(what="straight teeth, same size", m=1.3, lash=.4, lean=0, tall=14), "Assumes true tooth shapes. A real print's seams and blobs decide how smooth the first hundred turns are.")''')

def halo_ring(w, wall, pin, sock, edge):
    ax = {"x": ("xy", "x"), "y": ("xy", "y")}
    t = '''
use base = part("ring_a.part")
let tall = base.tall
let gap = base.gap
let bite = base.bite
''' if w < 30 else ''
    t += "sketch plan on xy { outline = rect(%g, %g, corner: %g)%s }\nbody = extrude(plan, tall)\n" % (2*w, 2*w, .72*w, " - rect(%g, %g, corner: %g)" % (2*w-2*wall, 2*w-2*wall, .72*w-wall) if wall else "")
    t += "soft = fillet(edges(body.top, body.sides) + edges(body.bottom, body.sides), 2.2)\n" if wall else "soft = fillet(edges(body.top, body.sides) + edges(body.bottom, body.sides), 3)\n"
    t += edge
    for k, sgn in enumerate((1, -1)):
        if pin:
            P = lambda a, b: "[%s, tall / 2 + %s]" % (a, b)
            i = w - wall; base_ = "place(origin: [0, 0, tall / 2], z: %s, x: %s)" % (("[0, -1, 0]", "[%d, 0, 0]" % sgn) if pin == "x" else ("[1, 0, 0]", "[0, %d, 0]" % sgn))
            t += "sketch pin_%d_plan on %s { half = polygon([[%g, 0], [%g, 0], [%g, bite + gap + 1], [%g - gap - bite, 0.6], [%g - gap - bite, 0]]) }\npin_%d = revolve(pin_%d_plan, axis: x)\n" % (k, base_, i + 1.2, i + 1.2, i + 1.2, i, i, k, k)
            t = t.replace("[[%g, 0], [%g, 0], [%g, bite" % (i+1.2, i+1.2, i+1.2), "[[%g, 0], [%g, bite" % (i + 1.2, i + 1.2)).replace("bite + gap + 1]", "bite + gap + 1.8]")
        if sock:
            base_ = "place(origin: [0, 0, tall / 2], z: %s, x: %s)" % (("[0, -1, 0]", "[%d, 0, 0]" % sgn) if sock == "x" else ("[1, 0, 0]", "[0, %d, 0]" % sgn))
            t += "sketch cup_%d_plan on %s { half = polygon([[%g, 0], [%g, bite + 1 + 1.0], [%g - bite - 0.45, 0.55], [%g - bite - 0.45, 0]]) }\ncup_%d = cut(cup_%d_plan, axis: x)\n" % (k, base_, w + 1, w + 1, w, w, k, k)
    return t
ribs = lambda w, n: "sketch notch_plan on xy { n = mirrored_notches }\n"
W = [30, 25.1, 20.2, 15.3]
toy(3, dict(
 ring_a=dict(color=0, code='''
param tall: length = 10 in 8..13 "Height"
param gap: length = 0.7 in 0.4..1.2 "Air between rings"
param bite: length = 1.5 in 0.8..2.4 "Depth of each pivot in its cup"
'''+halo_ring(30,4.2,"x",None,"")),
 ring_b=dict(color=1, code=halo_ring(25.1,4.2,"y","x","")),
 ring_c=dict(color=2, code=halo_ring(20.2,4.2,"x","y","")),
 core=dict(color=3, code=halo_ring(15.3,0,None,"x",dish("top_bowl",0,0,"tall",9,1.3)))),
 motion='''
SECONDS = 6
X, Y = [1, 0, 0], [0, 1, 0]; H = [0, 0, chosen(__file__)["tall"] / 2]
def place(t):
    a = keys(t, [(0, 0), (.3, 0), (3.3, 360), (6, 360)]); b = keys(t, [(0, 0), (1, 0), (4.4, 360), (6, 360)]); c = keys(t, [(0, 0), (1.6, 0), (5.7, 720), (6, 720)])
    A = rot(X, a, H); B = A @ rot(Y, b, H); return {"ring_b": A, "ring_c": B, "core": B @ rot(X, c, H)}
def fingers(t):
    z = keys(t, [(0, 12), (.3, 10.2), (.75, 1, "in"), (1.1, 12), (5.4, 20), (6, 12)]); y = keys(t, [(0, 23), (.3, 23), (.75, 24), (1.1, 38), (5.4, 34), (6, 23)])
    return [{"name": "finger", "tip": [0, y, z], "dir": [0, -.25, -1], "r": 7}]''',
 label=dict(tagline="Four soft squares tumbling inside each other", how="Hold the outer ring and flick any ring inside it. Each one turns on a pair of small cones set crossways to the next, so the core can tumble any way it likes.", feel="Loose, airy tumbling, with a different part under your thumb each time.", noise="soft", best_for="pacing about",
  why_optimal="The pivots reach {best} mm into their cups with full free turning, against {base} mm for looser, taller rings.", assembly="Prints assembled and flat. Push each ring gently until its pivots snap free.", in_place=True, explode={}, camera=dict(az=28,el=40,zoom=1.02,hero=2.2)),
 optimize='''
def score(v):
    h, g, b = v["tall"], v["gap"], v["bite"]; w = 20.2; corner = math.hypot(w - 2.2, h / 2 - 2.2) + 2.2 - w              # how far a turning ring's rounded edge swings out
    air = g - corner; hold = b - .2 - .05; flex = 3 * 4.2 * (b + g - .7) / (2 * 30 ** 2) * 100                              # slack left on a loose print; strain to pop a ring out
    wall = 4.2 - b - .45
    return hold, air >= .3 and wall >= 1.8 and h >= 2 * (b + g + 1.8) - 1 and h >= 9 and g * .707 >= .3 and flex < 2.5, dict(turning_air_mm=air, wall_behind_cup_mm=wall, pop_out_strain_pct=flex)
search(__file__, "Pivot still held in its cup on a loose print, mm (maximise)", "mm", "higher", "Swing of each ring's rounded edge as it turns, the cone and cup geometry, and the bending strain needed to spring a ring out.",
 dict(tall=("Height", "ring_a.part", 8, 13, .5, "mm"), gap=("Air between rings", "ring_a.part", .4, 1.2, .05, "mm"), bite=("Pivot depth", "ring_a.part", .8, 2.4, .05, "mm")), score,
 ["0.3 mm of air left as a ring turns past its neighbour", "1.8 mm of wall behind each cup", "at least 9 mm tall, to grip", "cone gap prints free", "pop-out strain under 2.5 %"],
 dict(what="taller rings, shallow pivots", tall=12, gap=.8, bite=1), "Treats the rings as stiff except where they spring apart, and leaves out how rough the printed cones are.")''')

toy(4, dict(
 ring=dict(color=0, made="walls: 4, infill: 100", code='''
// Inside is a comfort fit: slightly domed, so it slides over a knuckle. Change finger_d to your own ring size.
param finger_d: length = 19 in 15..23 "Finger"
param vee: length = 1.3 in 0.8..2 "Height of the V that holds the band"
param base_wall: length = 1.3 in 1.2..2 "Ring wall under the V"
param wide: length = 9 in 7..11 "Width"
let gap = 0.5
let a = finger_d / 2
let mid = wide / 2
let rim = a + base_wall
sketch section on xz { half = path([a + 0.4, 0], line([rim - 0.2, 0]), line([rim, 0.2]), line([rim, mid - 0.4 - vee]), line([rim + vee, mid - 0.4]), line([rim + vee, mid + 0.4]), line([rim, mid + 0.4 + vee]), line([rim, wide - 0.2]), line([rim - 0.2, wide]), line([a + 0.4, wide]), arc([a, mid], through: [a + 0.12, wide * 0.78]), arc([a + 0.4, 0], through: [a + 0.12, wide * 0.22])) }
ring = revolve(section, axis: y)'''),
 band=dict(color=1, made="walls: 4, infill: 100", code='''
use ring = part("ring.part")
let i = ring.rim + ring.gap
let o = i + ring.vee + 1.6
let mid = ring.mid
let w = ring.wide
sketch section on xz { half = path([i + 0.4, 0], line([o - 1.6, 0]), arc([o, 1.6], center: [o - 1.6, 1.6], way: ccw), line([o, w - 1.6]), arc([o - 1.6, w], center: [o - 1.6, w - 1.6], way: ccw), line([i + 0.4, w]), line([i, w - 0.4]), line([i, mid + 0.4 + ring.vee]), line([i + ring.vee, mid + 0.4]), line([i + ring.vee, mid - 0.4]), line([i, mid - 0.4 - ring.vee]), line([i, 0.4])) }
band = revolve(section, axis: y)
// Twelve shallow scallops for the thumb to catch, and one longer flat that says where you are.
sketch scallop_plan on xy { s = spin(circle(r: 7, center: [o + 6.55, 0]), count: 12) }
scallops = cut(scallop_plan)''')),
 motion='''
SECONDS = 5
def place(t): return {"band": rot([0, 0, 1], angle(t))}
def angle(t): return keys(t, [(0, 0), (.3, 0), (1.5, 90), (1.9, 90), (3.1, 180), (3.5, 180), (4.7, 270), (5, 270)])
def fingers(t):                                       # the thumb strokes the band on, lifts, and goes back for the next stroke
    a = keys(t, [(0, -60), (.3, -60), (1.5, 30), (1.9, -60), (3.1, 30), (3.5, -60), (4.7, 30), (5, -60)]); q = t % 1.6; lift = keys(t, [(0, 0), (1.5, 0), (1.7, 7), (1.9, 0), (3.1, 0), (3.3, 7), (3.5, 0), (4.7, 0), (4.85, 7), (5, 0)])
    r = 14.1 + lift; a = math.radians(a); return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), 4.5], "dir": [-math.cos(a), -math.sin(a), 0], "r": 7}]''',
 label=dict(tagline="A finger ring whose outer band turns", how="Wear it and push the outer band round with your thumb. A V-shaped ridge under the band holds it on while it turns freely.", feel="Soft scallops rolling under the thumb.", noise="silent", best_for="meetings and queues",
  why_optimal="It is {best} mm thick on the finger and still holds its band on a loose print; common proportions need {base} mm.", assembly="Prints assembled. Twist the band to free it. The finger size is one number, 19 mm as drawn.", in_place=True, loop_note="twelve equal scallops, so three quarters of a turn looks the same as none", walls_ok={"ring.part":"only at the ring's rounded top and bottom edges","band.part":"only at the band's rounded edges"}, camera=dict(az=30,el=36,zoom=1.0,hero=1.2)),
 optimize='''
def score(v):
    q, b, w = v["vee"], v["base_wall"], v["wide"]; T = b + .5 + q + 1.6; hold = q - .5 - .1; side = (w - .8 - 2 * q) / 2            # mm of V still overlapping on a loose print; plain land each side
    stiff = b * w                                                                                                                       # mm2 of ring section
    return T, hold >= .65 and side >= 1.2 and b >= 1.2 and stiff >= 10.5 and w <= 9.5, dict(hold_mm=hold, land_mm=side, section_mm2=stiff)
search(__file__, "Thickness on the finger, mm (minimise)", "mm", "lower", "Radial stack of ring wall, printed gap, V ridge and band wall, with the overlap of the V worked out for a printer that lands 0.05 mm short on both faces.",
 dict(vee=("Height of the V", "ring.part", .8, 2, .05, "mm"), base_wall=("Ring wall", "ring.part", 1, 2, .05, "mm"), wide=("Width", "ring.part", 6, 11, .5, "mm")), score,
 ["V still overlaps by 0.65 mm on a loose print", "1.2 mm of level land each side of the V", "ring wall at least 1.2 mm, three printed lines", "ring section at least 10.5 mm2 so it doesn't snap", "at most 9.5 mm wide"],
 dict(what="usual 2 mm walls, 1.8 mm V", vee=1.8, base_wall=2, wide=9), "Counts size only. Skin feel, sweat and swelling fingers aren't in it.")''')
