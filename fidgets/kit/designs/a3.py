import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np, subprocess, tempfile, os
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

def hull(V):                                           # convex hull of two crossed discs with round rims, as an ASCII STL
    from scipy.spatial import ConvexHull
    R, c, r = V["disc_r"], V["spacing"] / 2, 2.0; P = []
    for q in np.linspace(0, 2*math.pi, 120, endpoint=False):
        for e in np.linspace(-math.pi/2, math.pi/2, 9):
            d = R + r*math.cos(e); P += [[-c + d*math.cos(q), r*math.sin(e), d*math.sin(q)], [c + d*math.cos(q), d*math.sin(q), r*math.sin(e)]]
    P = np.round(np.array(P), 4); H = ConvexHull(P); out = ["solid hull"]
    for f, e in zip(H.simplices, H.equations):
        a, b, d = P[f]; n = np.cross(b-a, d-a)
        if n @ e[:3] < 0: b, d = d, b
        if np.linalg.norm(n) < 1e-7: continue
        out.append("facet normal %g %g %g\nouter loop\n%s\nendloop\nendfacet" % (*e[:3], "\n".join("vertex %g %g %g" % tuple(p) for p in (a, b, d))))
    return ("\n".join(out + ["endsolid hull"]) + "\n").encode()
def hp(first):
    code = ('param disc_r: length = 20 in 16..23 "Disc radius"\nparam spacing: length = 28.3 in 16..34 "Centre to centre"\n' if first else "") + '// One half of the hull of two crossed discs. It prints flat side down. Two snap pins join the halves.\nhull = import("hull.stl")\ncut_half = cut(%s: xz)\n' % ("above" if first else "below")
    s = 1 if first else -1
    for k, z in enumerate((8, -8)): code += "sketch socket_%d_plan on place(origin: [0, 0, %d], z: [0, 0, 1], x: [1, 0, 0]) { half = polygon([[0, %d], [2.8, %d], [2.8, %g], [3.3, %g], [3.3, %g], [2, %g], [0, %g]]) }\nsocket_%d = cut(socket_%d_plan, axis: y)\n" % (k, z, -s, -s, 4.9*s, 5.4*s, 6.2*s, 7.8*s, 7.8*s, k, k)
    return code
PIN = '''
// A snap pin with a split barb at each end. It prints lying on a flat.
sketch half_plan on xy { half = polygon([[0, -7], [1.8, -7], [3, -5.8], [3, -5.4], [2.6, -5], [2.6, 5], [3, 5.4], [3, 5.8], [1.8, 7], [0, 7]]) }
pin = revolve(half_plan, axis: y)
flat_low = cut(below: xy(-1.7))
flat_high = cut(above: xy(1.7))
sketch slit_plan on xy { slits = repeat(rect(1.2, 10), at: [[0, 6.6], [0, -6.6]]) }
slits = cut(slit_plan)'''
if 8 in ONLY: toy(8, dict(half_a=dict(color=0, bed="front", code=hp(True), made="walls: 3, infill: 15"), half_b=dict(color=1, bed="back", code=hp(False), made="walls: 3, infill: 15"), pin=dict(color=1, code=PIN, made="walls: 4, infill: 100")), copies=dict(pin=[(0,0,8,0),(0,0,-8,0)]), files={"hull.stl": hull},
 motion='''
SECONDS = 6
V = chosen(__file__); R, D, r = V["disc_r"], V["spacing"], 2.0; c = D / 2
def _lines(n=361):                                     # every line the hull can rest on: (point, direction, outward normal)
    lim = math.acos(R / (R + D)); out = []
    for side in (1, -1):
        for k in range(n - 1):
            f = lim + (2 * math.pi - 2 * lim) * (k + .5) / (n - 1); f = f if side > 0 else 2 * math.pi - f; P = np.array([-c + R * math.cos(f), 0, R * math.sin(f)])
            q = math.acos(max(-1, min(1, R * math.cos(f) / (R - D * math.cos(f))))) * side; Q = np.array([c + R * math.cos(q), R * math.sin(q), 0])
            T = np.array([-math.sin(f), 0, math.cos(f)]); N = np.cross(Q - P, T); N /= np.linalg.norm(N); out.append((P, Q, N if N @ P > 0 else -N))
    return out
L = _lines(); W = []; M = np.eye(4)
def _turn(axis, a, p): return rot(axis, math.degrees(a), p)
_P, _Q, _N = L[180]; _u = (_Q - _P) / np.linalg.norm(_Q - _P); B = np.array([_u, np.cross(-_N, _u) * 1.0, -_N]); START = np.eye(4); START[:3, :3] = B
START[:3, 3] = [0, 0, r + _N @ _P]                      # rests on the desk along its first line
def _roll(i0, i1):
    W = {i0: START.copy()}; M = START.copy(); step = 1 if i1 > i0 else -1; m = len(L)
    for i in range(i0, i1, step):                      # turn about each touching line in turn: rolling without slip or twist
        (P, Q, N), (P2, Q2, N2) = L[i % m], L[(i + step) % m]; ax = np.cross(N2, N); s = np.linalg.norm(ax)
        if s > 1e-9: M = M @ _turn(ax / s, math.asin(min(1, s)), (P + Q + P2 + Q2) / 4 + r * (N + N2) / 2)
        W[i + step] = M.copy()
    return W
WAY = {**_roll(180, -190), **_roll(180, 550)}
MID = (WAY[-188][:3, 3] + WAY[548][:3, 3]) / 2
def root(t):
    x = keys(t, [(0, 0), (.3, 0), (1.7, 365, "inout"), (4.3, -365, "inout"), (5.7, 0, "inout"), (6, 0)]) + 180; i = int(math.floor(x)); f = x - i; A, B2 = WAY[i], WAY[i + 1]; K = A * (1 - f) + B2 * f
    U, _, Vt = np.linalg.svd(K[:3, :3]); K = K.copy(); K[:3, :3] = U @ Vt; K[:3, 3] -= [MID[0], MID[1], 0]; return K
def place(t): return {}
def fingers(t):
    p = root(min(t, .3))[:3, 3]; d = keys(t, [(0, 30), (.3, 21), (.62, 21), (1.0, 60), (5, 60), (6, 30)]); q = root(t)[:3, 3]; w = root(.8)[:3, 3] - p; w /= np.linalg.norm(w); k = q if t < .62 else root(.62)[:3, 3]
    return [{"name": "finger", "tip": [k[0] - w[0] * d, k[1] - w[1] * d, 24 + max(0, d - 21) * .5], "dir": [w[0], w[1], -.7], "r": 7}]''',
 label=dict(tagline="A pebble that snakes along and never tips over", how="Roll it in your palm, or give it a nudge on the desk. It sways from side to side, and every part of its surface touches down in turn.", feel="A slow, wandering roll that keeps changing direction under your hand.", noise="soft", best_for="listening in long calls",
  why_optimal="At this spacing its weight rises and falls by {best} mm as it rolls, so it has no favourite resting place. At the oloid's spacing it would be {base} mm.", assembly="Print both halves flat side down and press them together over the two snap pins.", loop_note="", contacts=[["half_a","half_b","the halves meet on their flat faces"],["half_a","pin","snap pins"],["half_b","pin","snap pins"]],
  flexures=[dict(part="pin.part",thick_mm=2,strain_pct=1.5,limit_pct=2.5,how="each prong closes 0.2 mm once: 3 t d / (2 L^2), L 5; its tip is thin where it is tapered")], explode={"half_b":[0,-18,0]}, camera=dict(az=35,el=42,zoom=1.0,hero=1.2)),
 optimize='''
def score(v):
    R, D = v["disc_r"], v["spacing"]; lim = math.acos(R / (R + D)) if D > 0 else 0; h = []
    for k in range(40):
        f = lim + (math.pi - lim) * (k + .5) / 40; q = R * math.cos(f) / (R - D * math.cos(f))
        P = (-D / 2 + R * math.cos(f), 0, R * math.sin(f)); Q = (D / 2 + R * q, R * math.sqrt(max(0, 1 - q * q)), 0); T = (-math.sin(f), 0, math.cos(f)); u = [b - a for a, b in zip(P, Q)]
        n = (u[1] * T[2] - u[2] * T[1], u[2] * T[0] - u[0] * T[2], u[0] * T[1] - u[1] * T[0]); h.append(abs(sum(a * b for a, b in zip(n, P))) / math.sqrt(sum(a * a for a in n)))
    long = D + 2 * R + 4
    return max(h) - min(h), 66 <= long <= 74 and 2 * R + 4 >= 42, dict(length_mm=long, across_mm=2 * R + 4, spacing_over_radius=D / R)
search(__file__, "Rise and fall of the centre while it rolls, mm (minimise)", "mm", "lower", "Exact distance from the centre to the plane that touches both discs, for 40 places round the roll. The round rims add the same amount everywhere.",
 dict(disc_r=("Disc radius", "half_a.part", 17, 22, .5, "mm"), spacing=("Centre to centre", "half_a.part", 17, 34, .1, "mm")), score, ["66 to 74 mm long, to fill a palm", "at least 42 mm across"], dict(what="oloid spacing, one radius apart", disc_r=20, spacing=20), "The two halves' pegs and the printed infill shift the real balance point slightly.")''')

if 9 in ONLY: toy(9, dict(
 base=dict(color=0, bed="top", made="walls: 4, infill: 100", code='''
// Solid, heavy belly with a round underside. It prints upside down on its flat top.
param belly: length = 27 in 22..42 "Radius of the round underside"
param split: length = 12 in 8..24 "Height where the shell starts"
param tall: length = 46 in 38..56 "Overall height"
let rim = sqrt(belly * belly - (belly - split) * (belly - split))
let g = rim - 3.35
let lip = split + 4.1
sketch section on xz { half = path([0, 0], arc([rim, split], center: [0, belly], way: ccw), line([rim - 4.1, lip]), line([g - 1.95, lip]), line([g - 1.95, lip - 1.4]), line([g - 1.55, lip - 1.8]), line([g - 1.55, lip - 2.6]), line([g - 1.95, lip - 3]), line([g - 1.95, split - 0.9]), line([g - 3.8, split - 0.9]), line([g - 3.8, lip]), line([0, lip])) }
base = revolve(section, axis: y)
'''),
 shell=dict(color=1, bed="bottom", made="walls: 3, infill: 0", code='''
use b = part("base.part")
let r = b.rim
let s = b.split
let h = b.tall
// Thin and hollow, so nearly all the weight stays low. The tongue under it snaps into the belly's groove.
let g = b.g
let lip = b.lip
let waist = s + (h - s) * 0.56
sketch section on xz { half = path([r, s + 0.1], arc([10, h], through: [r - 1.5, waist]), line([0, h]), line([0, h - 4.5]), line([2, h - 4.5]), line([r - 4.4, h - 4.5 - 1.15 * (r - 6.4)]), line([g - 3.5, lip + 0.5]), line([g - 3.5, s + 0.1]), line([g - 2.2, s + 0.1]), line([g - 2.2, lip - 3]), line([g - 1.8, lip - 2.6]), line([g - 1.8, lip - 1.9]), line([g - 2.2, lip - 1.5]), line([g - 2.2, lip + 1.95])) }
shell = revolve(section, axis: y)
'''+dish("bowl",0,0,"h",8.6,1.6))),
 motion='''
SECONDS = 6
V = chosen(__file__); R = V["belly"]; PERIOD = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["period_s"]
def lean(t):                                           # tip as a vector, degrees: pushed over, let go, then a slow swinging circle that dies away
    if t < .8: return np.array([keys(t, [(0, 0), (.15, 0), (.8, 42)]), 0.])
    u = t - .8; w = 2 * math.pi / PERIOD; d = math.exp(-u / 1.15) * keys(u, [(0, 1), (3.9, 1), (5.0, 0)]); return 42 * d * np.array([math.cos(w * u), .45 * math.sin(w * u) * min(1, u * 3)])
def root(t):
    a = lean(t); q = np.linalg.norm(a)
    if q < 1e-6: return np.eye(4)
    d = a / q; return move(R * math.radians(a[0]), R * math.radians(a[1])) @ rot([-d[1], d[0], 0], q, [0, 0, R])      # rolls on its round belly without slipping
def place(t): return {}
def fingers(t):
    if t < .8 or t > 5.6: k = root(t if t < 1 else 0); p = k @ np.array([-3, 0, V["tall"] - .9, 1]); return [{"name": "finger", "tip": p[:3].tolist(), "dir": (k[:3, :3] @ np.array([.75, 0, -.65])).tolist(), "r": 7}]
    p = root(.7999) @ np.array([-3, 0, V["tall"] - .9, 1]); u = keys(t, [(.8, 0), (1.3, 1, "out"), (4.6, 1), (5.6, 0)]); b = np.array([-3, 0, V["tall"] - .9]); p = (p[:3] * keys(t, [(.8, 1), (1.3, 1), (4.6, 0)]) + b * keys(t, [(.8, 0), (1.3, 0), (4.6, 1)])) + np.array([-34, 0, 26]) * u
    return [{"name": "finger", "tip": p.tolist(), "dir": [.75, 0, -.65], "r": 7}]''',
 label=dict(tagline="Tip it over and it swings back up", how="Push the top over with one finger and let go. The solid belly pulls the hollow shell back upright, and it circles as it settles.", feel="A soft push back against your finger, then a slow sway to watch.", noise="silent", best_for="a break between tasks",
  why_optimal="It pushes back with {best} N·mm for every radian of tilt, against {base} for a ball of the same height, and swings about every 0.6 s.", assembly="Print the belly solid and the shell hollow. Press the shell down until its tongue snaps into the groove.",
  contacts=[["base","shell","the shell sits on the belly and its tongue snaps in"]], flexures=[dict(part="shell.part",thick_mm=1.5,strain_pct=0.9,limit_pct=2.5,how="tongue squeezes in 0.2 mm all round: 0.2 / 23")], explode={"shell":[0,0,22]}, camera=dict(az=20,el=22,zoom=1,hero=.8)),
 optimize='''
RHO = 1.27e-6
def body(f_out, f_in, z0, z1, n=60):                    # mass, first and second moments of a body of revolution, about the lowest point
    m = mz = it = 0; dz = (z1 - z0) / n
    for k in range(n):
        z = z0 + (k + .5) * dz; a, b = f_out(z), max(0, f_in(z)); q = RHO * math.pi * (a * a - b * b) * dz; m += q; mz += q * z; it += q * (z * z + (a * a + b * b) / 4)
    return m, mz, it
def score(v):
    B, s, h = v["belly"], v["split"], v["tall"]; r = math.sqrt(B * B - (B - s) ** 2); H = h - s
    outer = lambda z: r * (1 - ((z - s) / H) ** 2.6 * (1 - 10 / r)); inner = lambda z: max(0, min(outer(z) - 2.4, 2 + (h - 4.5 - z) / 1.15)) if z < h - 4.5 else 0
    a = body(lambda z: math.sqrt(max(0, B * B - (B - z) ** 2)) if z < s else r - (z - s), lambda z: 0, 0, s + 4.1); b = body(outer, lambda z: max(inner(z), r - (z - s)) if z < s + 4.1 else inner(z), s, h); m = a[0] + b[0]; zc = (a[1] + b[1]) / m; I = a[2] + b[2]
    k = m * 9.81 * (B - zc); T = 2 * math.pi * math.sqrt(I * 1e-3 / k) if k > 0 else 99
    return k, .55 <= T <= .65 and m * 1e3 <= 62 and h >= 42 and 2 * r <= 56 and r >= 18, dict(period_s=T, mass_g=m * 1e3, balance_height_mm=zc, across_mm=2 * r)
search(__file__, "Righting torque per radian of tilt (maximise)", "N·mm", "higher", "Mass, balance point and swing inertia of the belly and shell by thin slices, then small rocking on a round underside: T = 2 pi sqrt(I / m g (R - h)).",
 dict(belly=("Underside radius", "base.part", 22, 42, .5, "mm"), split=("Belly height", "base.part", 8, 24, .5, "mm"), tall=("Overall height", "base.part", 38, 56, 1, "mm")), score,
 ["swings back in 0.55 to 0.65 s", "at most 62 g", "at least 42 mm tall, to be easy to push", "at most 56 mm across"], dict(what="ball-shaped belly of the same height", belly=23, split=12, tall=46), "Rolling losses are a guess, so how long it sways is only a picture. A belly printed with less than full infill rights itself more weakly.")''')

if 14 in ONLY: toy(14, dict(ring=dict(color=0, title="Switch", made="walls: 4, infill: 100", code='''
// One piece. A shuttle hangs on two pairs of curved leaves inside a closed ring, and has two places where it stays.
param span: length = 66 in 40..80 "Leaf span"
param leaf: length = 0.8 in 0.8..1.4 "Leaf thickness"
param rise: length = 2.4 in 1.4..4 "Rise of each leaf"
param deep: length = 6 in 4..10 "Leaf width"
let lead = 6
let half = span / 2
let n = 48
let mid = formula(x, is: rise / 2 * cos(180 deg * x / half) + 0)
let edge = formula(i, is: [-half - 0.5 + (span + 1) * i / n, mid(-half + span * i / n)])
sketch frame_plan on xy {
  ring = rect(span + 11, 44, corner: 20) - rect(span, 33, corner: 14.5)
  up_a = polygon(plot(i, from: 0, to: 2 * n + 1, count: 2 * n + 2, at: [edge(min(i, 2 * n + 1 - i))[0], edge(min(i, 2 * n + 1 - i))[1] + 5 + leaf / 2 * (1 - 2 * floor(i / (n + 1)))]))
  up_b = polygon(plot(i, from: 0, to: 2 * n + 1, count: 2 * n + 2, at: [edge(min(i, 2 * n + 1 - i))[0], edge(min(i, 2 * n + 1 - i))[1] - 5 + leaf / 2 * (1 - 2 * floor(i / (n + 1)))]))
}
body = extrude(frame_plan, deep)
sketch shuttle_plan on xy { shuttle = rect(13, 17, corner: 5, center: [0, rise / 2]) }
shuttle = extrude(shuttle_plan, deep + 5)
soft = fillet(edges(shuttle.end, shuttle.sides), 1.2)
'''.replace("formula(i, is: [","formula(i, is: [")+dish("bowl",0,0,"deep + 5",5.4,1.2).replace("on xz(0)","on xz(0 - rise / 2)").replace("on xz(-0)","on xz(0 - rise / 2)")+'''
sketch rim_plan on xy(deep) { rim = rect(span + 11, 44, corner: 20) - rect(span, 33, corner: 14.5) }
rim = extrude(rim_plan, 2.2)
rim_soft = fillet(edges(rim.end, rim.sides), 1.5)''')),
 motion='''
SECONDS = 4
V = chosen(__file__); HALF, H, DEEP = V["span"] / 2, V["rise"], V["deep"]
def travel(t):                                         # 0 up, 1 down: pushed slowly to the middle, then it jumps ahead of the finger
    return keys(t, [(0, 0), (.35, 0), (1.05, .46, "in"), (1.12, 1.03, "out"), (1.2, 1), (2.3, 1), (3.0, .54, "in"), (3.07, -.03, "out"), (3.15, 0), (4, 0)])
def line(x, q):                                        # leaf height at x: first buckling mode, with the fifth mode keeping its length on the way through
    c = 1 - 2 * q; s = min(1, max(-1, c)); a5 = (s - s * math.sqrt(max(0, 10 - 9 * s * s))) / 10; a1 = c - a5; X = (x + HALF) / (2 * HALF)
    return H / 2 * (a1 * (1 - np.cos(2 * math.pi * X)) + a5 * (1 - np.cos(6 * math.pi * X)) - 1)
def place(t): return {}
def deform(body, v, t):
    w = v.copy(); q = travel(t); x = np.clip(np.abs(v[:, 0]), 6.5, HALF); m = (np.abs(v[:, 0]) < HALF + .01) & (np.abs(v[:, 1]) < 11.5); shape = lambda u: line(np.maximum(u, 0), q) - line(np.maximum(u, 0), 0)
    g = (x - 6.5) / (HALF - 6.5) * HALF; w[m, 1] += shape(g)[m]; return w
def fingers(t):
    q = travel(t); s = keys(t, [(0, 1), (1.2, 1), (1.9, -1), (3.2, -1), (3.9, 1), (4, 1)]); y = H / 2 - 2 * H * q; return [{"name": "thumb", "tip": [0, y + 2.6 * s, DEEP + 4.6], "dir": [.1, -.55 * s, -1], "r": 7}]''',
 label=dict(tagline="Push it halfway and it jumps the rest", how="Push the button with your thumb. The curved leaves resist, then flip over by themselves and hold it on the far side until you push it back.", feel="A build, a crisp jump, then a firm stop.", noise="click", best_for="a quick reset between tasks",
  why_optimal="The button jumps {best} mm between its two resting places for a push of 3 to 7 N; a 50 mm switch only manages {base} mm.", assembly="Prints flat in one piece, with nothing to put together.",
  flexures=[dict(part="ring.part",thick_mm=0.8,strain_pct=1.0,limit_pct=2.5,how="fixed double leaf passing through flat: 2 pi^2 t h / L^2")], camera=dict(az=15,el=48,zoom=1,hero=.9)),
 optimize='''
def score(v):
    L, t, h, b = v["span"], v["leaf"], v["rise"], v["deep"]; E = 2000; I = b * t ** 3 / 12; push = 2 * 1480 * E * I * h / L ** 3; back = push / 2; strain = 2 * math.pi ** 2 * t * h / L ** 2 * 100
    return 2 * h, h / t >= 2.6 and 3 <= push <= 7 and back >= 1.5 and strain <= 1.6 and L + 11 <= 86 and b >= 5, dict(push_n=push, return_push_n=back, strain_pct=strain, rise_over_thickness=h / t)
search(__file__, "Jump between the two resting places, mm (maximise)", "mm", "higher", "Thin-beam theory for a leaf made in its first buckled shape and held from twisting (two leaves tied at mid span): peak push 1480 E I h / L^3 per leaf, and half that to go back.",
 dict(span=("Leaf span", "ring.part", 40, 80, 1, "mm"), leaf=("Leaf thickness", "ring.part", .8, 1.2, .1, "mm"), rise=("Leaf rise", "ring.part", 1.4, 4, .1, "mm"), deep=("Leaf width", "ring.part", 4, 9, 1, "mm")), score,
 ["rise at least 2.6 times the thickness (it needs 2.31 to stay put)", "peak push 3 to 7 N", "at least 1.5 N to send it back", "leaf strain at most 1.6 %", "at most 86 mm wide", "leaves at least 5 mm wide"], dict(what="short leaves of the usual 50 mm", span=50, leaf=.8, rise=1.5, deep=5), "Theory for ideal leaves with rigid ends. Printed plastic creeps, so leave it in either resting place, never held halfway.")''')
