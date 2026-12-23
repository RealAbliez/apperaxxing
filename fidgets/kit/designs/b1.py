import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 46 ----------------------------------------------- ring of angled scissor links
if 46 in ONLY:
    def radii(V):                                      # start (closed) places of one link's three joints
        n, l = int(V["pairs"]), V["arm"]; f = math.pi / n; ri = 8.7 / (2 * math.sin(f)); rc = ri * math.cos(f) + math.sqrt(l * l - (ri * math.sin(f)) ** 2); return f, rc, 2 * rc * math.cos(f) - ri, ri
    def link(side):
        def code(V):
            f, rc, ro, ri = radii(V); a = (ro * math.cos(f), side * ro * math.sin(f)); b = (ri * math.cos(f), -side * ri * math.sin(f)); P = [a, (rc, 0), b]; w = 8.2; head = '''param pairs: count = 12 in 6..14 "Pairs of links"
param arm: length = 12 in 9..24 "Joint to joint on each link"
''' if side > 0 else 'use base = part("under.part")\n'
            z, h = (0, 3.4) if side > 0 else (3.6, 4.1); t = head + '''sketch plan on xy(%g) { l = slot(from: [%.4f, %.4f], to: [%.4f, %.4f], width: %g) + slot(from: [%.4f, %.4f], to: [%.4f, %.4f], width: %g) }
link = extrude(plan, %g)
soft = chamfer(edges(link.%s, link.sides), 0.4)
''' % (z, *P[0], *P[1], w, *P[1], *P[2], w, h, "start" if side > 0 else "end")
            if side > 0: return t + "".join(post("pin_%d" % k, x, y, "2.4", "5.4", 2.1, lip=.4, slot=.7, deep=2.4) for k, (x, y) in enumerate(P))
            at = "at: [" + ", ".join("[%.4f, %.4f]" % p for p in P) + "]"
            return t + "sketch holes_plan on xy { h = repeat(circle(r: 2.35), %s) }\nholes = cut(holes_plan)\nsketch sinks_plan on xy(7.7) { h = repeat(circle(r: 2.8), %s) }\nsinks = cut(sinks_plan, depth: 2.5)\n" % (at, at)
        return code
    ring = lambda V: [(0, 0, 0, k * 360 / int(V["pairs"])) for k in range(int(V["pairs"]))]
    toy(46, dict(under=dict(color=0, title="Lower link", code=link(1)), over=dict(color=1, bed="top", title="Upper link", code=link(-1))), copies=lambda V: dict(under=ring(V), over=ring(V)),
     motion='''
SECONDS = 5
V = chosen(__file__); N, L = int(V["pairs"]), V["arm"]; F = math.pi / N; RI = 8.7 / (2 * math.sin(F)); RC0 = RI * math.cos(F) + math.sqrt(L * L - (RI * math.sin(F)) ** 2); RC1 = math.sqrt(L * L - 4.35 ** 2) / math.sin(F)
def grow(t): return RC0 + (RC1 - RC0) * keys(t, [(0, 0), (.3, 0), (2.1, 1), (2.6, 1), (4.5, 0), (5, 0)])
def outer(rc): return rc * math.cos(F) + math.sqrt(max(0, L * L - (rc * math.sin(F)) ** 2))
def lean(rc): r = outer(rc); return math.degrees(math.atan2(r * math.sin(F), r * math.cos(F) - rc))
def place(t):                                          # every joint stays on its own spoke, so one number moves the whole ring
    rc = grow(t); q = lean(rc) - lean(RC0); out = {}
    for k in range(N):
        A = rot([0, 0, 1], 360 * k / N); out["under[%d]" % k] = A @ move(rc) @ rot([0, 0, 1], q) @ move(-RC0); out["over[%d]" % k] = A @ move(rc) @ rot([0, 0, 1], -q) @ move(-RC0)
    return out
def fingers(t): r = outer(grow(t)) * math.cos(0) + 4; return [{"name": "right", "tip": [r, 0, 9.5], "dir": [-.3, .1, -1], "r": 7}, {"name": "left", "tip": [-r, 0, 9.5], "dir": [.3, .1, -1], "r": 7}]''',
     label=dict(tagline="Pull it wide, push it closed, and breathe with it", how="Hold two opposite sides. Pull them apart and the whole ring opens evenly. Push them together and it closes like a flower.", feel="Smooth and light, with every link moving at once.", noise="soft", best_for="slow breathing: open as you breathe in",
      why_optimal="The hole in the middle opens {best} times wider with no link touching another; a ring of eight pairs reaches {base} times.", assembly="Lay the lower links in a ring and press the upper links onto their pins, one joint at a time.",
      contacts=[["under","over","pin joints, and the two layers slide on each other"],["under","under","neighbours stop each other when fully open or closed"],["over","over","neighbours stop each other when fully open or closed"]], explode={"over":[0,0,14]}, camera=dict(az=15,el=55,zoom=1,hero=1.3)),
     optimize='''
def score(v):
    n, l = v["pairs"], v["arm"]; f = math.pi / n; ri = 8.7 / (2 * math.sin(f)); q = l * l - (ri * math.sin(f)) ** 2; p = l * l - 4.35 ** 2
    if q <= 0: return 0, False, {}
    rc = ri * math.cos(f) + math.sqrt(q); ro = 2 * rc * math.cos(f) - ri; wide = math.sqrt(p) / math.sin(f); hi = wide * math.cos(f) - 4.35; ho = hi + 8.7; far = 2 * (max(ho, wide) + 4.1)
    return (hi - 4.1) / (ri - 4.1), far <= 104 and rc - ri >= 8.7 * .5 and ro - rc >= 0 and ri >= 9 and n <= 12, dict(closed_across_mm=2 * (max(ro, rc) + 4.1), open_across_mm=far, hole_closed_mm=2 * (ri - 4.1), hole_open_mm=2 * (hi - 4.1))
search(__file__, "How many times wider the hole gets (maximise)", "x", "higher", "Exact geometry of angled scissor links: every joint keeps to its own spoke. The ring is closed when the inner ends meet and open when the two ends on a spoke meet.",
 dict(pairs=("Pairs of links", "under.part", 6, 14, 1, "int"), arm=("Joint to joint", "under.part", 9, 24, .25, "mm")), score,
 ["at most 104 mm across when open", "neighbouring ends never closer than 0.5 mm", "at most 12 pairs to put together", "a hole when closed, so nothing can nip"], dict(what="eight pairs", pairs=8, arm=15), "Loose joints let the ring sag a little out of round.")''')

# 48 ----------------------------------------------- turning tiles
if 48 in ONLY:
    HV = lambda V: (V["tile"] / 2, V["tile"] / 2 - V["ear"] - .25, V["ear"])
    def tile(kind, hinges):
        def code(V):
            h, c, k = HV(V); m = 1 if kind == "a" else -1; H = [(h, -m * c), (m * c, h), (-h, m * c), (-m * c, -h)]; e = .15; u = h - e; q = u - c; H4 = [H[i] for i in hinges]
            head = 'param tile: length = 20 in 16..24 "Tile size"\nparam ear: length = 4 in 3.9..5 "Radius of each hinge ear"\n' if (kind, len(hinges)) == ("a", 4) else 'use base = part("inner_a.part")\n'
            at = lambda P: "at: [" + ", ".join("[%.4f, %.4f]" % p for p in P) + "]"; pts = []
            for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)): p, r = (sx * u, sy * c), (sx * c, sy * u); pts += [r, p] if sx * sy < 0 else [p, r]
            low, up = (0, 3.25), (3.45, 7.6); own, other = (low, up) if kind == "a" else (up, low); box = "polygon([%s])" % ", ".join("[%.4f, %.4f]" % p for p in pts)
            t = head + "sketch plan on xy { square = %s }\nbody = extrude(plan, 7.6)\nsoft = chamfer(edges(body.end, body.sides) + edges(body.start, body.sides), 0.7)\n" % box
            if kind == "a": t += "sketch room_plan on xy(7.7) { r = repeat(circle(r: %g), %s) }\nroom = cut(room_plan, depth: %g)\nsketch ears_plan on xy { r = repeat(circle(r: %g), %s) }\nears = extrude(ears_plan, 3.25)\n" % (k + .3, at(H4), 7.7 - 3.25, k, at(H4)) + "".join(post("pin_%d" % i, x, y, "2.2", "5.1", 2.1, lip=.4, slot=.7, deep=2) for i, (x, y) in enumerate(H4))
            else: t += "sketch room_plan on xy(3.45) { r = repeat(circle(r: %g), %s) }\nroom = cut(room_plan, depth: 3.55)\nsketch ears_plan on xy(3.45) { r = repeat(circle(r: %g), %s) }\nears = extrude(ears_plan, 4.15)\nsketch holes_plan on xy { r = repeat(circle(r: 2.35), %s) }\nholes = cut(holes_plan)\nsketch sinks_plan on xy(7.65) { r = repeat(circle(r: 2.8), %s) }\nsinks = cut(sinks_plan, depth: 2.75)\n" % (k + .3, at(H4), k, at(H4), at(H4), at(H4))
            return t + (dish("bowl", 0, 0, "7.6", 5.5, 1) if kind == "a" else "sketch mark_plan on xy(7.6) { m = circle(r: 4.4) - circle(r: 2.8) }\nmark = cut(mark_plan, depth: 0.8)\n")
        return code
    KIND = {}
    for i in range(4):
        for j in range(4):
            need = {0: i < 3, 1: j < 3, 2: i > 0, 3: j > 0}; have = [k for k in range(4) if need[k]]; n = len(have); first = next(k for k in range(4) if all((k + d) % 4 in have for d in range(n))) if n < 4 else 0
            KIND[(i, j)] = ({2: "corner", 3: "edge", 4: "inner"}[n] + "_" + "ab"[(i + j) % 2], 90 * first)
    order = ["inner_a", "inner_b", "edge_a", "edge_b", "corner_a", "corner_b"]
    toy(48, {n: dict(color=(0 if n[-1] == "a" else 1) if n[0] != "c" else (2 if n[-1] == "a" else 1), bed="bottom" if n[-1] == "a" else "top", title=n[:-2].capitalize() + (" tile with pins" if n[-1] == "a" else " tile with holes"), code=tile(n[-1], range({"c": 2, "e": 3, "i": 4}[n[0]]))) for n in order},
     copies=lambda V: {n: [((i - 1.5) * V["tile"], (j - 1.5) * V["tile"], 0, KIND[(i, j)][1]) for i in range(4) for j in range(4) if KIND[(i, j)][0] == n] for n in order},
     asm_edit=lambda s: s,
     motion='''
SECONDS = 4.5
V = chosen(__file__); H, CC = V["tile"] / 2, V["tile"] / 2 - V["ear"] - .25; MOST = math.atan(CC / H)
KIND = %r
def turn(t): return MOST * keys(t, [(0, 0), (.3, 0), (1.8, 1), (2.3, 1), (4, 0), (4.5, 0)])
def pitch(q): return 2 * (H * math.cos(q) + CC * math.sin(q))
def place(t):                                          # neighbours turn opposite ways, and the hinge between them fixes the spacing
    q = turn(t); p = pitch(q); out = {}; seen = {}
    for i in range(4):
        for j in range(4):
            n, a = KIND[(i, j)]; k = seen.get(n, 0); seen[n] = k + 1; many = sum(1 for x in KIND.values() if x[0] == n) > 1; out[n + ("[%%d]" %% k if many else "")] = move((i - 1.5) * p, (j - 1.5) * p) @ rot([0, 0, 1], math.degrees(q) * (1 if (i + j) %% 2 == 0 else -1)) @ rot([0, 0, 1], a)
    return out
def fingers(t): p = pitch(turn(t)); x = 1.5 * p + H * .4; return [{"name": n, "tip": [s * x, y * p, 7.8], "dir": [-s * .25, .3, -1], "r": 7} for n, s, y in (("right", 1, -.5), ("left", -1, .5))]''' % KIND,
     label=dict(tagline="Pull two sides and it grows both ways", how="Hold two sides and pull. Every tile turns a little, gaps open between them, and the sheet gets wider and taller together. Push and it closes flush.", feel="A springless, even stretch, with a tidy click of tiles closing.", noise="soft", best_for="slow, two-handed stretching",
      why_optimal="It grows {best} percent in area with hinges thick enough to print; tiles of 16 mm would only grow {base} percent.", assembly="Lay the tiles with pins face up, like the dark squares of a board, and press the others down onto them.",
      contacts=[[a,b,"hinge pins, and flush edges when closed"] for a in order for b in order], loop_note="", explode={n:[0,0,14] for n in order if n[-1]=="b"}, camera=dict(az=20,el=58,zoom=1,hero=2)),
     optimize='''
def score(v):
    h, k = v["tile"] / 2, v["ear"]; c = h - k - .25; grow = 1 + (c / h) ** 2; wall = k - 2.8; closed = 8 * h
    return 100 * (grow - 1), wall >= 1.1 and closed <= 84 and closed * math.sqrt(grow) <= 100, dict(closed_mm=closed, open_mm=closed * math.sqrt(grow), turn_deg=math.degrees(math.atan(c / h)), wall_round_pin_mm=wall)
search(__file__, "Growth in area, percent (maximise)", "%", "higher", "Turning squares with hinges set in from the corners: spacing is 2 (h cos q + c sin q), widest when tan q = c / h.",
 dict(tile=("Tile size", "inner_a.part", 16, 24, .5, "mm"), ear=("Hinge ear radius", "inner_a.part", 3.9, 5, .1, "mm")), score,
 ["at least 1.1 mm of plastic round each pin's head", "at most 84 mm closed and 100 mm open"], dict(what="16 mm tiles", tile=16, ear=3.9), "Loose pins add a little sag. The sheet is stiff only when closed.")''')

# 49 ----------------------------------------------- chain of ball joints
if 49 in ONLY:
    N49 = 9
    def bone(kind):
        head = '''param ball: length = 5 in 3.75..6 "Ball radius"
param mouth: length = 4.7 in 3.5..5.8 "Radius of the socket's mouth"
param petal: length = 1.5 in 1.2..2.2 "Thickness of the socket's petals"
param slit: length = 7 in 5..9 "Length of the slits"
let fit = 0.03
let rs = ball - fit
let drop = sqrt(rs * rs - mouth * mouth)
let ro = rs + petal
let pitch = 2 * ball + 3.2
''' if kind == "bone" else '''use base = part("bone.part")
let ball = base.ball
let rs = base.rs
let drop = base.drop
let ro = base.ro
let pitch = base.pitch
let slit = base.slit
'''
        if kind == "tail": body = '''sketch side_plan on xz { half = path([0, 0 - drop], line([ro - 1.6, 0 - drop]), arc([ro + 0.2, 0.8 - drop + 1], radius: 1.8, way: ccw), line([ro + 0.2, 2.6]), line([3.4, 0.4 + ro + 1.4]), line([0, 0.4 + ro + 1.4])) }
body = revolve(side_plan, axis: y)
'''
        else:
            top = "line([3.4, 0.4 + ro + 1.4]), line([0, 0.4 + ro + 1.4])" if kind == "bone" else "arc([0, ro + 2.4], radius: ro + 1.2, way: ccw)"
            body = '''sketch side_plan on xz { half = path([0, 0 - drop], line([ro - 0.6, 0 - drop]), line([ro, 0.6 - drop]), line([ro, 1.4]), line([ro + 0.2, 2.6]), %s) }
body = revolve(side_plan, axis: y)
''' % top
        wings = '''// Swept wings, like a leaf or a backbone.
sketch wing_plan on xz { w = polygon([[0, 1.2 - drop], [ro - 0.8, 1.2 - drop], [ro + 7.6, 10 - drop], [ro + 7.6, 12 - drop], [ro + 5.4, 12.6 - drop], [ro - 2, 8.2 - drop], [0, 8.2 - drop], [2 - ro, 8.2 - drop], [0 - ro - 5.4, 12.6 - drop], [0 - ro - 7.6, 12 - drop], [0 - ro - 7.6, 10 - drop], [0.8 - ro, 1.2 - drop]]) }
wings = extrude(wing_plan, 6.4, both: true)
'''
        sock = '''sketch hollow_plan on xz { half = path([0, 0 - drop - 1], line([base_mouth, 0 - drop - 1]), line([base_mouth, 0 - drop]), arc([0, rs], radius: rs, way: ccw)) }
hollow = cut(hollow_plan, axis: y)
sketch slits_plan on xy(0 - drop - 0.1) { s = rect(1, 40) + rect(40, 1) }
frame up = place(origin: [0, 0, 0 - drop - 0.1], z: [0, 0, 1], x: [cos(45 deg), sin(45 deg), 0])
sketch slits_b_plan on up { s = rect(1, 2 * ro + 1) + rect(2 * ro + 1, 1) }
slits = extrude_cut
'''.replace("base_mouth", "mouth" if kind == "bone" else "base.mouth").replace("sketch slits_plan on xy(0 - drop - 0.1) { s = rect(1, 40) + rect(40, 1) }\n", "").replace("frame up = place(origin: [0, 0, 0 - drop - 0.1], z: [0, 0, 1]", "frame up = place(origin: [0, 0, slit - drop], z: [0, 0, 1]").replace("slits = extrude_cut", "slits = cut(slits_b_plan, depth: slit + 1)")
        ballp = '''sketch neck_plan on xz { half = polygon([[0, rs + 1], [ball * 0.56, rs + 1], [ball * 0.56, pitch - ball * 0.7], [0, pitch - ball * 0.7]]) }
neck = revolve(neck_plan, axis: y)
sketch ball_plan on xz { half = path([0, pitch - ball], arc([0, pitch + ball], radius: ball, way: ccw)) }
ball_end = revolve(ball_plan, axis: y)
'''
        order = body + wings + ("" if kind == "tail" else sock) + ("" if kind == "head" else ballp); return head + order
    place49 = lambda V: 2 * V["ball"] + 3.2
    asm = lambda V: None
    toy(49, dict(bone=dict(color=0, title="Bone", code=bone("bone")), head=dict(color=2, code=bone("head")), tail=dict(color=2, code=bone("tail"))),
     copies=lambda V: dict(bone=[(0, 0, (k + 1) * place49(V), 0) for k in range(N49 - 2)], tail=[(0, 0, 0, 0)], head=[(0, 0, (N49 - 1) * place49(V), 0)]),
     motion='''
SECONDS = 7
V = chosen(__file__); N = 9; P = 2 * V["ball"] + 3.2; MOST = 30
def bends(t):                                          # a travelling wave, then a curl, then flat again
    wave = keys(t, [(0, 0), (.8, 1), (2.6, 1), (3.3, 0), (7, 0)]); curl = keys(t, [(0, 0), (3, 0), (4.6, 1), (5.4, 1), (6.8, 0), (7, 0)]); side = keys(t, [(0, 0), (.6, 0), (1.6, 1), (2.8, -1), (3.6, 0), (7, 0)])
    return [(17 * wave * math.sin(2 * math.pi * (t / 1.5 - k / 8)) + MOST * curl, 7 * side) for k in range(1, N)]
def chain(t):
    M = [np.eye(4)]
    for a, b in bends(t): M.append(M[-1] @ move(0, 0, P) @ rot([1, 0, 0], a) @ rot([0, 1, 0], b))
    c = np.mean([m[:3, 3] for m in M], axis=0); d = M[-1][:3, 3] - M[0][:3, 3]; L = move(0, 0, 14) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); mid = M[N // 2 - 1] @ move(0, 0, P / 2); back = np.linalg.inv(mid)
    A = [L @ back @ m for m in M]; low = min(a[2, 3] for a in A); return [move(0, 0, 8 - low) @ a for a in A]
def place(t): A = chain(t); return {("tail" if k == 0 else "head" if k == N - 1 else "bone[%d]" % (k - 1)): a @ move(0, 0, -k * P) if False else a for k, a in enumerate(A)}
def fingers(t):
    A = chain(t); out = []
    for n, k, s in (("one", 0, -1), ("two", N - 1, 1)): p = A[k][:3, 3]; y = A[k][:3, 1] * (-1 if A[k][2, 1] < 0 else 1); out.append({"name": n, "tip": (p + y * 7.4).tolist(), "dir": (-y).tolist(), "r": 6})
    return out''',
     label=dict(tagline="Bend it into any shape and it stays there", how="Curl it, wave it, or walk it over your knuckles. Every joint turns any way and holds where you leave it.", feel="Smooth, a little stiff, and pleasing to pose.", noise="soft", best_for="keeping both hands busy during a talk",
      why_optimal="Each joint grips with {best} N mm, enough to hold the chain straight out, and still snaps in by hand; a closed socket with short slits would strain past what the plastic takes and grip {base} N mm.", assembly="Press each ball into the next socket until it snaps. Warm the sockets in your hands first.",
      holds={"head":"its socket closes 0.2 mm in round the ball, so it only comes off with the pull that spreads the petals, about 30 N","tail":"its ball is held 0.2 mm past its widest point by the next socket, about 30 N to pull out"}, contacts=[["bone","bone","ball in socket"],["bone","head","ball in socket"],["bone","tail","ball in socket"]], flexures=[dict(part="bone.part",thick_mm=1.5,strain_pct=1.6,limit_pct=2.5,how="socket petal spread by the ball: 3 t d / (2 L^2)")], loop_note="", camera=dict(az=20,el=34,zoom=1,hero=4.9)),
     optimize='''
def score(v):
    b, m, t, s = v["ball"], v["mouth"], v["petal"], v["slit"]; d = b - m
    if d < .1: return 0, False, {}
    strain = 150 * t * d / s ** 2; width = 2 * math.pi * (b + t / 2) / 4 - 1; k = 3 * 2000 * width * t ** 3 / 12 / s ** 3; snap = 4 * k * d * .55; grip = 4 * k * .06 * .3 * b * 1.27; drop = math.sqrt((b - .03) ** 2 - m * m); lean = math.degrees(math.atan2(m, drop)) - math.degrees(math.asin(.56))
    mass = 1.27e-3 * 5.6 * b ** 3; own = mass * 9.8e-3 * 8 * (2 * b + 3.2) * 4
    return grip, strain <= 1.8 and 8 <= snap <= 40 and lean >= 25 and s <= drop + b * .9 and b <= 4.25 and d >= .2, dict(strain_pct=strain, snap_in_n=snap, lean_deg=lean, weight_torque_nmm=own, holds_itself=float(grip >= own))
search(__file__, "Grip of each joint, N mm (maximise)", "N mm", "higher", "Socket petals are short beams (PETG, 2 GPa): strain 3 t d / (2 L^2) as the ball goes in. Grip is petal force from a 0.06 mm squeeze times friction 0.3 on the ball.",
 dict(ball=("Ball radius", "bone.part", 3.75, 4.5, .25, "mm"), mouth=("Mouth radius", "bone.part", 3.5, 4.4, .05, "mm"), petal=("Petal thickness", "bone.part", 1.2, 2.2, .1, "mm"), slit=("Slit length", "bone.part", 5, 9, .5, "mm")), score,
 ["strain at most 1.8 % as it snaps in", "snaps in with 8 to 40 N", "leans at least 25 degrees", "slits end below the top of the ball", "nine links in at most 110 mm"], dict(what="closed socket with short slits", ball=4.25, mouth=3.8, petal=1.2, slit=5.5), "Grip depends strongly on print accuracy: 0.05 mm more or less can double or remove it. Print one pair first.")''')

