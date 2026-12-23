import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
POLAR = "let polar = formula(q, a, is: [q * cos(a), q * sin(a)])\n"

# 10 ----------------------------------------------- ratchet wheel round a pebble core
if 10 in ONLY: toy(10, dict(
 core=dict(color=0, made="walls: 4, infill: 60", code='''
// The part you pinch. Three flexing pawls grow out of it, each set a third of a tooth on from the last. They stand on the print bed through windows in the floor.
param teeth: count = 24 in 16..36 "Teeth on the wheel"
param tooth_h: length = 1.4 in 0.8..2 "Tooth height"
param pawl_len: length = 15 in 10..22 "Pawl length"
param pawl_t: length = 1 in 0.8..1.6 "Pawl thickness"
let r = 18.4
let floor_z = 2.6
let top_z = floor_z + 7.8
let mid = r - tooth_h - 1.6
let sweep = pawl_len / mid * 180 deg / pi
'''+POLAR+'''let nudge = 120 deg / teeth
sketch flange_plan on xy {
  window = polygon(plot(i, from: 0, to: 23, count: 24, at: polar(11 + (r - 10.4) * floor(i / 12), -4 deg + sweep * min(i, 23 - i) / 11)))
  flange = circle(r: 22) - window - turn(window, 120 deg + nudge) - turn(window, 240 deg + 2 * nudge)
}
flange = extrude(flange_plan, floor_z)
soft = chamfer(edges(near: [-22, 0, 0]), 1)
sketch pawl_plan on xy {
  band = stroke(polar(mid, sweep + 6 deg), arc(polar(mid, 1.5 deg), center: [0, 0], way: cw), width: pawl_t)
  nose = polygon([polar(mid - pawl_t / 2, 0.3 deg), polar(r - 0.15, 0.3 deg), polar(r - 0.5, 2.4 deg), polar(mid, 11 deg), polar(mid - pawl_t / 2, 8 deg)])
  arm = polygon([polar(5, sweep - 24 deg), polar(mid - 1.5, sweep), polar(mid + 0.5, sweep), polar(mid + 0.5, sweep + 13 deg), polar(5, sweep + 40 deg)])
  pawl = band + nose + arm
  three = pawl + turn(pawl, 120 deg + nudge) + turn(pawl, 240 deg + 2 * nudge)
}
pawls = extrude(pawl_plan, top_z - 0.3)
sketch hub_plan on xy { hub = circle(r: 9) }
hub = extrude(hub_plan, top_z)
sketch key_plan on xy(top_z - 0.5) { key = circle(r: 1.5, center: [6.4, 0]) }
key = extrude(key_plan, 1.8)
'''+post("post",0,0,"top_z","top_z + 1.4",3.4,slot=1.4,deep=7)),
 wheel=dict(color=1, code='''
use core = part("core.part")
let n = core.teeth
let r = core.r
let h = core.tooth_h
let z0 = core.floor_z + 0.3
sketch plan on xy(z0) {
  rim = circle(r: 25.6) - polygon(plot(i, from: 0, to: 2 * n - 1, count: 2 * n, at: core.polar(r - h * (i - 2 * floor(i / 2)), 360 deg * (floor((i + 1) / 2) + 0.05 * (i - 2 * floor(i / 2))) / n)))
}
wheel = extrude(plan, 7.2)
soft = fillet(edges(near: [25.6, 0, z0]) + edges(near: [25.6, 0, z0 + 7.2]), 2)
sketch grip_plan on xy { g = spin(circle(r: 4, center: [28.4, 0]), count: 18) }
grips = cut(grip_plan)'''.replace("core.polar(","polar(").replace("sketch plan on",POLAR+"sketch plan on")),
 lid=dict(color=2, bed="top", code='''
use core = part("core.part")
let z0 = core.top_z
let sweep = core.sweep
let r = core.r
'''+POLAR+'''// Three windows show the pawls riding up and dropping.
sketch plan on xy(z0) {
  window = polygon(plot(i, from: 0, to: 23, count: 24, at: polar(12 + (r - 11.6) * floor(i / 12), -3 deg + (sweep - 4 deg) * min(i, 23 - i) / 11)))
  lid = circle(r: 22) - circle(r: 3.65) - circle(r: 1.75, center: [6.4, 0]) - window - turn(window, 120 deg + core.nudge) - turn(window, 240 deg + 2 * core.nudge)
}
lid = extrude(plan, 3.4)
soft = chamfer(edges(near: [-22, 0, z0 + 3.4]), 1)
sketch sink_plan on xz { half = polygon([[0, z0 + 1.2], [5.2, z0 + 1.2], [5.2, z0 + 5], [0, z0 + 5]]) }
sink = cut(sink_plan, axis: y)''')),
 motion='''
SECONDS = 4
V = chosen(__file__); N, H, PL = int(V["teeth"]), V["tooth_h"], V["pawl_len"]; R = 18.4; MID = R - H - 1.6; SWEEP = math.degrees(PL / MID); NUDGE = 120 / N
def turn(t):                                           # four strokes of the thumb, clockwise, two teeth each
    k, u = divmod(t, 1.0); return -360 / N * 2 * (min(k, 4) + (keys(u, [(0, 0), (.1, 0), (.62, 1), (1, 1)]) if k < 4 else 0))
def lift(j, w):                                        # how far the ramp pushes pawl j in: it climbs, then drops off the tooth
    u = (((120 + NUDGE) * j + .35 - w) * N / 360) % 1; return max(0, H * (u / 1.05 if u > .05 else u * 0) - .12)
def place(t): return {"wheel": rot([0, 0, 1], turn(t))}
def deform(body, v, t):
    if body != "core": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
    for j in range(3):
        d = (a - (120 + NUDGE) * j + 180) % 360 - 180; m = (r > MID - V["pawl_t"] / 2 - .3) & (r < R) & (d > -1) & (d < SWEEP - .5) & (np.abs(v[:, 2] - 5.05) > -1)
        s = np.clip((SWEEP - d) / SWEEP, 0, 1); q = lift(j, turn(t)) * s * s * (3 - s) / 2; w[m, :2] *= (1 - q[m] / r[m])[:, None]
    return w
def fingers(t):
    u = t % 1; a = math.radians(keys(u, [(0, -62), (.1, -62), (.62, -92), (1, -62)])); out = keys(u, [(0, 0), (.62, 0), (.8, 6), (1, 0)]); r = 25 + out
    return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), 6.3], "dir": [-math.cos(a), -math.sin(a), -.15], "r": 8}]''',
 label=dict(tagline="A wheel that ticks forward and never back", how="Pinch the middle and push the wheel round with your thumb. Three springy pawls take turns to climb a tooth and drop off, and any one of them stops the wheel from going back.", feel="Fine, quick ticks one way and a solid stop the other.", noise="click", best_for="working through a long page",
  why_optimal="Three staggered pawls give {best} ticks a turn; one pawl on a wheel you can print the same way gives {base}.", assembly="Lower the wheel over the pawls while turning it, then press the lid on until the post clicks.",
  contacts=[["core","wheel","the pawls ride on the teeth, and the wheel rests on the floor"],["core","lid","the post holds the lid"]], loop_note="the wheel moves on by whole teeth, a third of a turn, and its grips are alike", flexures=[dict(part="core.part",thick_mm=1.0,strain_pct=0.9,limit_pct=2.5,how="pawl as a tip-loaded cantilever: 3 t d / (2 L^2)")], explode={"wheel":[0,0,16],"lid":[0,0,32]}, camera=dict(az=15,el=52,zoom=1,hero=.5)),
 optimize='''
def score(v):
    n, h, L, t = int(v["teeth"]), v["tooth_h"], v["pawl_len"], v["pawl_t"]; b = 10.1; F = 3 * 2000 * b * t ** 3 / 12 * h * .6 / L ** 3; strain = 1.5 * t * h / L ** 2 * 100; pitch = 2 * math.pi * 18.4 / n
    a = math.atan(h / pitch); torque = 3 * F * math.tan(a + .25) * 17.6; third = h / 3
    return 3 * n, 8 <= torque <= 22 and strain <= 1.2 and third >= .38 and h / pitch <= .4 and pitch - h * 1.2 >= 1.9 and n % 3 == 0 and L <= 19 and F >= .5, dict(torque_nmm=torque, pawl_force_n=F, strain_pct=strain, smallest_step_mm=third)
search(__file__, "Ticks in one turn (maximise)", "ticks", "higher", "Pawls as cantilevers riding a printed ramp with friction of 0.25; three pawls set a third of a tooth apart so that one drops at every third.",
 dict(teeth=("Teeth", "core.part", 15, 36, 3, ""), tooth_h=("Tooth height", "core.part", .8, 2, .1, "mm"), pawl_len=("Pawl length", "core.part", 10, 19, 1, "mm"), pawl_t=("Pawl thickness", "core.part", .8, 1.6, .1, "mm")), score,
 ["thumb torque 8 to 22 N·mm", "pawl strain at most 1.2 %", "pawls' heights differ by at least 0.38 mm, more than print error", "ramp under 22 degrees", "at least 1.9 mm of flat tooth to catch on", "each pawl pushes at least 0.5 N"], dict(what="one pawl on 24 teeth", teeth=8, tooth_h=1.4, pawl_len=15, pawl_t=1), "The baseline counts one pawl on 24 teeth as 24 ticks. Friction on a new print is higher until the ramps polish.")''')

# 12 ----------------------------------------------- stacked rings with different stops
STOPS = [12, 10, 8, 6]
if 12 in ONLY: toy(12, dict(
 core=dict(color=0, made="walls: 4, infill: 60", code='''
// Four curved springs, one for each ring. They stand full height through windows in the floor, and each has its bump at one ring's level.
param arm_t: length = 0.8 in 0.8..1.4 "Spring thickness"
param arm_len: length = 13 in 8..14 "Spring length"
param notch: length = 0.7 in 0.4..1.2 "Notch depth"
let floor_z = 2.6
let ring_h = 7
let step = ring_h + 0.3
let top_z = floor_z + 4 * step + 0.3
let bore = 11.4
let mid = bore - notch - 0.9 - arm_t / 2
let sweep = arm_len / mid * 180 deg / pi
'''+POLAR+'''sketch flange_plan on xy {
  window = polygon(plot(i, from: 0, to: 23, count: 24, at: polar(6.4 + (bore - 6.4) * floor(i / 12), -9 deg + (sweep + 2 deg) * min(i, 23 - i) / 11)))
  flange = circle(r: 17) - spin(window, count: 4)
}
flange = extrude(flange_plan, floor_z)
soft = chamfer(edges(near: [17 * cos(80 deg), 17 * sin(80 deg), 0]), 1.2)
sketch arm_plan on xy {
  arm = stroke(polar(mid, sweep + 3 deg), arc(polar(mid, -4 deg), center: [0, 0], way: cw), width: arm_t)
  root = polygon([polar(3, sweep - 2 deg), polar(mid + arm_t / 2 - 0.05, sweep), polar(bore - 0.25, sweep + 1 deg), polar(bore - 0.2, sweep + 7 deg), polar(bore - 0.25, sweep + 12 deg), polar(3, sweep + 14 deg)])
  four = spin(arm + root, count: 4) + circle(r: 5.4)
}
arms = extrude(arm_plan, top_z)
'''+"".join('''sketch bump_%d_plan on place(origin: [mid * cos(%d deg), mid * sin(%d deg), floor_z + 0.3 + %g * step + ring_h / 2], z: [cos(%d deg), sin(%d deg), 0], x: [-sin(%d deg), cos(%d deg), 0]) { b = rect(1.6, 4.6) }
bump_%d = extrude(bump_%d_plan, arm_t / 2 + 0.7 + notch)
''' % (k,90*k,90*k,k,90*k,90*k,90*k,90*k,k,k) for k in range(4))+post("post",0,0,"top_z","top_z + 1.4",3.4,slot=1.4,deep=8)),
 cap=dict(color=0, bed="top", code='''
use core = part("core.part")
let z0 = core.top_z
sketch plan on xy(z0) { cap = circle(r: 17) - circle(r: 3.65) }
cap = extrude(plan, 3.6)
soft = chamfer(edges(near: [17, 0, z0 + 3.6]), 1.2)
sketch sink_plan on xz { half = polygon([[0, z0 + 1.2], [5.2, z0 + 1.2], [5.2, z0 + 5], [0, z0 + 5]]) }
sink = cut(sink_plan, axis: y)'''),
 **{"ring_%d" % (k+1): dict(color=[1,2,3,1][k], title="Ring with %d stops" % n, code='''
use core = part("core.part")
let z0 = core.floor_z + 0.3 + %d * core.step
// %d stops inside. Outside, %s, so a thumb can tell which ring it's on.
sketch plan on xy(z0) { ring = circle(r: 17) - circle(r: core.bore) - spin(circle(r: 1.6, center: [core.bore + core.notch - 1.6, 0]), count: %d) }
ring = extrude(plan, core.ring_h)
soft = chamfer(edges(near: [17, 0, z0]) + edges(near: [17, 0, z0 + core.ring_h]), 0.8)
sketch grip_plan on xy { g = spin(%s, count: %d) }
grips = cut(grip_plan)''' % (k, n, ["fine ribs","wide scallops","narrow grooves","broad flats"][k], n, ["turn(rect(1.6, 1.6, center: [17.2, 0]), 0 deg)","circle(r: 5, center: [21, 0])","circle(r: 1.3, center: [17.3, 0])","rect(4, 13, center: [18.4, 0])"][k], [30,10,16,6][k])) for k, n in enumerate(STOPS)}),
 motion='''
SECONDS = 6
V = chosen(__file__); T, L, D = V["arm_t"], V["arm_len"], V["notch"]; BORE = 11.4; MID = BORE - D - .9 - T / 2; SWEEP = math.degrees(L / MID); STOPS = [12, 10, 8, 6]
def turns(k, t):                                       # each ring in turn clicks on by two stops
    u = t - 1.4 * k - .1; p = 360 / STOPS[k]; return p * keys(u, [(0, 0), (.42, .5, "in"), (.5, 1, "out"), (.62, 1), (1.04, 1.5, "in"), (1.12, 2, "out")])
def press(k, t):                                       # the bump rides out of its notch and back in
    p = 360 / STOPS[k]; a = (turns(k, t) + p / 2) % p - p / 2; x = abs(math.radians(a)) * BORE; w = math.sqrt(1.6 ** 2 - (1.6 - D) ** 2); return (D - .17) * float(smooth(x / max(.6, w - .55)))
def place(t): return {"ring_%d" % (k + 1): rot([0, 0, 1], turns(k, t)) for k in range(4)}
def deform(body, v, t):
    if body != "core": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
    for k in range(4):
        d = (a - 90 * k + 180) % 360 - 180; m = (r > MID - T / 2 - .25) & (d > -8) & (d < SWEEP - .5) & (r < BORE + D); s = np.clip((SWEEP - d) / SWEEP, 0, 1.1)
        q = press(k, t) * s * s * (3 - s) / 2; w[m, :2] *= (1 - q[m] / r[m])[:, None]
    return w
def fingers(t):
    k = min(3, max(0, int((t - .1) / 1.4))); u = t - 1.4 * k - .1; a = math.radians(-75 + keys(u, [(-.1, 0), (0, 0), (1.12, 50), (1.2, 50), (1.4, 0)])); lo = [6.4, 13.7, 21, 28.3, 6.4]; z = keys(t, [(0, 6.4)] + [q for i in range(4) for q in ((1.25 + 1.4 * i, lo[i]), (1.48 + 1.4 * i, lo[i + 1]))] + [(6, 6.4)]); r = 17 + keys(u, [(0, 0), (1.12, 0), (1.27, 5), (1.38, 0)])
    return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), z], "dir": [-math.cos(a), -math.sin(a), -.1], "r": 7}]''',
 label=dict(tagline="Four rings, four different counts", how="Hold the ends and turn any ring with your thumb. One stops six times in a turn, the next eight, then ten, then twelve, and each has its own edge to feel for.", feel="Soft clicks, broad on one ring and close together on the next.", noise="soft", best_for="listening while your hands are busy",
  why_optimal="Its springs bend {best} % at each click, against {base} % for springs of the usual 10 mm length, for the same firm feel.", assembly="Slide the rings over the core in any order, then press the cap on until the post clicks.",
  contacts=[["core","ring_%d" % k,"a sprung bump rides in the ring's notches"] for k in (1,2,3,4)]+[["core","cap","the post holds the cap"]], loop_note="each ring moves on by two of its own stops", walls_ok={}, flexures=[dict(part="core.part",thick_mm=0.8,strain_pct=0.5,limit_pct=2.5,how="spring as a tip-loaded cantilever: 3 t d / (2 L^2)")], explode={"ring_1":[0,0,8],"ring_2":[0,0,16],"ring_3":[0,0,24],"ring_4":[0,0,32],"cap":[0,0,44]}, camera=dict(az=20,el=30,zoom=1,hero=3)),
 optimize='''
def score(v):
    t, L, d = v["arm_t"], v["arm_len"], v["notch"]; b = 32; q = d - .17; F = 3 * 2000 * b * t ** 3 / 12 * q / L ** 3; strain = 1.5 * t * q / L ** 2 * 100
    x = math.sqrt(1.6 ** 2 - (1.6 - d) ** 2); a = math.atan2(1.6 - d, x); a = math.pi / 2 - a; torque = F * 11.4 * math.tan(min(1.2, a * .8 + .25)); r = 11.4 - d - .9 - t / 2
    return strain, 14 <= torque <= 32 and d >= .6 and L / r <= 1.32 and t >= .8, dict(torque_nmm=torque, spring_force_n=F, sweep_deg=math.degrees(L / r))
search(__file__, "Strain in a spring at each click (minimise)", "%", "lower", "Each spring as a cantilever the full height of the stack; click torque from the slope of a round notch with friction 0.25.",
 dict(arm_t=("Spring thickness", "core.part", .8, 1.4, .1, "mm"), arm_len=("Spring length", "core.part", 8, 14, .5, "mm"), notch=("Notch depth", "core.part", .4, 1.2, .05, "mm")), score,
 ["click torque 14 to 32 N·mm", "notches at least 0.6 mm deep, to be felt through a print", "each spring fits its quarter of the core"], dict(what="10 mm springs of the same thickness", arm_t=.8, arm_len=10, notch=.65), "A bump near one end of a tall spring twists it a little, so the top and bottom rings will feel slightly softer.")''')

# 13 ----------------------------------------------- seven snap-through domes
GR = [0, 0, 1, 2, 2, 1, 0]                             # thickness steps: centre, then round the ring
def domes(V):
    a, h, t0, p = V["dome_r"], V["dome_h"], V["dome_t"], 2 * V["dome_r"] + 4.6; B = (a*a + h*h) / (2*h); out = ""
    for k in range(7):
        x, y = (0, 0) if k == 0 else (p*C(60*k), p*S(60*k)); t = t0 + .1*GR[k]; e = a + .3; z = lambda r, d: h - B + math.sqrt((B+d)**2 - r*r); u, w = B + t/2, B - t/2
        out += "sketch dome_%d_plan on xz(%.4f) { shell = path([%.4f, %.4f], line([%.4f, %.4f]), arc([%.4f, %.4f], center: [%.4f, %.4f], way: ccw), line([%.4f, %.4f]), arc([%.4f, %.4f], center: [%.4f, %.4f], way: cw)) }\ndome_%d = revolve(dome_%d_plan, axis: y, at: %.4f)\n" % (k, -y, x, z(0,-t/2), x+e, z(e,-t/2), x, z(0,t/2), x, h-B, x, z(0,-t/2), x+e, z(e,-t/2), x, h-B, k, k, x)
    return out
def pad13(V):
    a = V["dome_r"]
    out = domes(V).splitlines(); fix = []
    for l in out:                                      # path: up the axis, out along the top arc, across the rim, back along the inside arc
        if "path(" in l:
            head, n = l.split("path(")[0], [float(q) for q in re.findall(r"-?\d+\.\d+", l.split("path(")[1])]; (x0, zi0, xe, zie, xt, zt0, xc, zc) = n[:8]; ro = zt0 - zc; e = xe - xt; zoe = zc + math.sqrt(ro*ro - e*e)
            l = head + "path([%.4f, %.4f], arc([%.4f, %.4f], center: [%.4f, %.4f], way: ccw), line([%.4f, %.4f]), arc([%.4f, %.4f], center: [%.4f, %.4f], way: cw)) }" % (xe, zoe, xt, zt0, xc, zc, xt, zi0, xe, zie, xc, zc)
        fix.append(l)
    p = 2*a + 4.6; bores = "".join("sketch rim_%d_plan on xz(%.4f) { r = polygon([[%.4f, -1.7], [%.4f, -1.7], [%.4f, 0], [%.4f, 1.7], [%.4f, 1.7]]) }\nrim_%d = cut(rim_%d_plan, axis: y, at: %.4f)\n" % (k, -y, x, x+a+1.7, x+a, x+a+1.7, x, k, k, x) for k, (x, y) in enumerate([(0, 0)] + [(p*C(60*k), p*S(60*k)) for k in range(1, 7)]))
    return '''
// Seven thin domes in a soft pad. It prints standing on its flat edge, so no dome hangs over air. Three thicknesses: soft, middling and firm.
param dome_r: length = 8.5 in 7..11 "Dome radius"
param dome_h: length = 5 in 3..7 "Dome height"
param dome_t: length = 0.8 in 0.8..1.4 "Thinnest dome"
let pitch = 2 * dome_r + 4.6
sketch plan on xy(-1.6) {
  petals = spin(circle(r: dome_r + 4, center: [pitch, 0]), count: 6) + circle(r: pitch)
  pad = round(petals - rect(200, 40, center: [0, -0.866 * pitch - dome_r - 2.6 - 20]), 3)
}
pad = extrude(plan, 3.2)
''' + bores + "\n".join(fix)
if 13 in ONLY: toy(13, dict(pad=dict(mat="TPU", color=0, bed="front", made="walls: 4, infill: 100", code=pad13)),
 motion='''
SECONDS = 8
V = chosen(__file__); A, H, P = V["dome_r"], V["dome_h"], 2 * V["dome_r"] + 4.6; B = (A * A + H * H) / (2 * H); C7 = [(0, 0)] + [(P * math.cos(math.radians(60 * k)), P * math.sin(math.radians(60 * k))) for k in range(1, 7)]
MIRROR = [0, 2, 1, 6, 5, 4, 3]                          # which dome lies where dome k was, once the pad is turned over left to right
ORDER = [5, 4, 3, 0, 6, 1, 2]
def when(half, k): return 4 * half + .15 + .42 * ORDER.index(k if half == 0 else MIRROR[k])
def state(k, t):                                       # 1 up, -1 popped through. In the second half the pad is turned over, so the same thumb pops them back
    a, b = when(0, k), when(1, k); return keys(t, [(0, 1), (a, 1), (a + .16, .55, "in"), (a + .22, -1.06, "out"), (a + .3, -1), (b, -1), (b + .16, -.55, "in"), (b + .22, 1.06, "out"), (b + .3, 1), (8, 1)])
def flip(t): return keys(t, [(0, 0), (3.15, 0), (3.95, 180), (7.15, 180), (7.95, 360), (8, 360)])
def root(t): return move(0, 0, 14 + 14 * math.sin(math.radians(flip(t))) ** 2) @ rot([0, 1, 0], flip(t))
def place(t): return {}
def deform(body, v, t):
    w = v.copy()
    for k, (x, y) in enumerate(C7):
        r = np.hypot(v[:, 0] - x, v[:, 1] - y); m = (r < A + .02) ; mid = H - B + np.sqrt(np.maximum(B * B - r * r, 0)); s = state(k, t); w[m, 2] = mid[m] * s + (v[m, 2] - mid[m])
    return w
def fingers(t):
    half = int(t >= 4); u = t - 4 * half - .15; pts = [C7[k] for k in ORDER]; i = min(6, max(0, int(u / .42))); f = min(1, max(0, (u - .42 * i - .28) / .14)); p = np.array(pts[i]) * (1 - f) + np.array(pts[min(6, i + 1)]) * f; k = ORDER[i] if half == 0 else MIRROR[ORDER[i]]
    if t % 4 > 3.1: g = smooth((t % 4 - 3.1) / .9); p = np.array(pts[6]) * (1 - g) + np.array(pts[0]) * g
    s = state(k, t) * (1 if half == 0 else -1); z = 14 + (H * s if f == 0 else H * (-1 * (1 - f) + f) + 5 * math.sin(math.pi * f)); z += 26 * math.sin(math.pi * min(1, max(0, (t % 4 - 3.05) / .95)))
    return [{"name": "thumb", "tip": [p[0], p[1], z + .3], "dir": [.1, .35, -1], "r": 6.5}]''',
 label=dict(tagline="Pop seven domes, turn it over, pop them back", how="Press each dome with your thumb until it pops through. When all seven are down, turn the pad over and they're ready again.", feel="Soft rubber that gives way all at once. The domes at the back are firmer.", noise="soft", best_for="long journeys",
  why_optimal="Each dome stands {best} times as high as it is thick, against {base} for a usual shallow button; it needs about 5.5 to stay popped.", assembly="Prints in one piece from soft TPU, standing on its flat edge with a brim.",
  supports_ok={"pad.part":"26 mm2 at the undersides of the outer lobes, which curve in gently above the bed"}, loop_note="", flexures=[dict(part="pad.part",thick_mm=0.8,strain_pct=14,limit_pct=25,how="dome turned inside out: about twice t / R of the sphere")], walls_ok={"pad.part":"only where the coned rims meet the domes"}, camera=dict(az=12,el=50,zoom=1,hero=.33)),
 optimize='''
def score(v):
    a, h, t = v["dome_r"], v["dome_h"], v["dome_t"]; R = (a * a + h * h) / (2 * h); lam = 2 * (3 * (1 - .48 ** 2)) ** .25 * math.sqrt(h / t); strain = 2 * t / R * 100
    push = lambda q: 1.9 * 26 * q ** 2.5 * math.sqrt(h) / (R * (1 - .48 ** 2) ** .75)                   # Pogorelov: ridge running to the rim
    wide = 2 * (2 * a + 4.6 + a + 4)
    return h / t, lam >= 5.8 and strain <= 18 and 4 <= push(t) and push(t + .2) <= 16.5 and wide <= 69 and h <= .62 * a, dict(soft_push_n=push(t), firm_push_n=push(t + .2), strain_pct=strain, shell_number=lam, pad_mm=wide)
search(__file__, "Dome height over thickness (maximise)", "x", "higher", "Thin spherical caps held at the rim: the shell number 2 (3(1 - v^2))^0.25 sqrt(h / t) decides whether a dome stays inside out, and Pogorelov's ridge gives the push. TPU 95A at 26 MPa.",
 dict(dome_r=("Dome radius", "pad.part", 7, 11, .25, "mm"), dome_h=("Dome height", "pad.part", 3, 7, .1, "mm"), dome_t=("Thinnest dome", "pad.part", .8, 1.4, .1, "mm")), score,
 ["shell number at least 5.8, so it stays popped", "strain at most 18 %, for 25 % TPU", "pushes between 4 and 16.5 N", "pad at most 69 mm across", "domes no steeper than the print allows"], dict(what="shallow button dome", dome_r=8.5, dome_h=3.2, dome_t=.8), "The force is a thin-shell estimate; a printed dome's seams and true thickness could move it by a third either way.")''')
