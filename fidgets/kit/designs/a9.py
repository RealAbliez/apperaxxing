import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))
F = lambda pts: "[" + ", ".join("[%.3f, %.3f]" % tuple(p) for p in pts) + "]"

# 36 ----------------------------------------------- gyroid squish ball
if 36 in ONLY:
    def moss(V):
        from skimage import measure; from manifold3d import Manifold, Mesh; import solid as so
        L, t, R = V["cell"], V["wall"], V["ball_r"]; h = 1.0; g = np.arange(-R - 2.5, R + 2.6, h); X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); k = 2 * np.pi / L; f = np.sin(k*X)*np.cos(k*Y) + np.sin(k*Y)*np.cos(k*Z) + np.sin(k*Z)*np.cos(k*X)
        G = k * np.sqrt((np.cos(k*X)*np.cos(k*Y) - np.sin(k*Z)*np.sin(k*X))**2 + (np.cos(k*Y)*np.cos(k*Z) - np.sin(k*X)*np.sin(k*Y))**2 + (np.cos(k*Z)*np.cos(k*X) - np.sin(k*Y)*np.sin(k*Z))**2); r = np.sqrt(X**2 + Y**2 + Z**2)
        wall = t * (1.35 - .35 * np.clip(r / R, 0, 1)); a = np.abs(f) / np.maximum(G, .35 * k) - wall / 2; b = r - R; q = np.clip(1 - np.abs(a - b) / 1.6, 0, 1); d = np.maximum(np.maximum(a, b) + 1.6 * q ** 2 / 4, -(Z + R - 4))
        v, q, _, _ = measure.marching_cubes(d, 0, spacing=(h,)*3); v += g[0]; v[:, 2] += R - 4; m = Manifold(Mesh(v.astype(np.float32), q[:, ::-1].astype(np.uint32)))
        if m.volume() < 0: m = Manifold(Mesh(v.astype(np.float32), q.astype(np.uint32)))
        m = max(m.decompose(), key=lambda a: a.volume()).simplify(.09); m = max(m.decompose(), key=lambda a: a.volume()); print("moss", m.status(), m.num_tri(), round(m.volume())); return so.stl(m)
    toy(36, dict(moss=dict(mat="TPU", color=0, made="walls: 2, infill: 100", code='''
param cell: length = 16 in 12..20 "Size of one lattice cell"
param wall: length = 1.0 in 0.8..1.6 "Wall at the outside; 35 percent thicker in the middle"
param ball_r: length = 26 in 22..28 "Radius of the ball"
// Ball of gyroid lattice, thicker toward the middle, with a flat to stand and print on. Shaped from those three numbers.
moss = import("moss.stl")''')), files={"moss.stl": moss},
     motion='''
SECONDS = 5
V = chosen(__file__); R = V["ball_r"]; SQ = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["squash_percent"] / 100
def squeeze(t): return SQ * keys(t, [(0, 0), (.3, 0), (1.3, 1), (1.8, 1), (4.4, 0, "out"), (5, 0)])
def deform(body, v, t):                                # flat where the fingers press, and hardly any bulge, because the lattice folds into its own holes
    e = squeeze(t); w = v.copy(); x = v[:, 0]; lim = R * (1 - e); a = np.abs(x); g = np.where(a > 0, np.minimum(a * (1 - .55 * e), lim - 1.2 * np.exp(-np.maximum(a - lim * .6, 0) / 9)), 0); w[:, 0] = np.sign(x) * np.where(e > 1e-6, a + (g - a) * min(1, e / .05), a); w[:, 1] *= 1 + .10 * e; w[:, 2] *= 1 + .08 * e; return w
def fingers(t):
    x = R * (1 - squeeze(t)) + .3 - 1.2 * min(1, squeeze(t) / .05) * .2; return [{"name": n, "tip": [s * x, y, z], "dir": [-s, 0, -.12], "r": 9} for n, s, y, z in (("thumb", 1, 0, R - 4), ("finger", -1, 9, R - 2), ("middle", -1, -9, R - 6))]''',
     label=dict(tagline="Squeeze it and it fills your hand again", how="Close your hand on it. The lattice folds in on itself, so it sinks under your fingers instead of bulging, then slowly comes back.", feel="Springy and open, like moss, and firmer toward the middle.", noise="silent", best_for="squeezing through something stressful",
      why_optimal="It should sink about {best} percent under a 40 N squeeze, an easy grip; a common 12 mm lattice sinks only {base} percent.", assembly="One piece in soft TPU, printed on its flat with no supports.", supports_ok={"moss.part":"gyroid walls carry themselves: only small rounded undersides inside the lattice, each bridged by the wall below"}, walls_ok={"moss.part":"only the feather edges where the lattice meets the round outside"}, flexures=[dict(part="moss.part",thick_mm=1,strain_pct=12,limit_pct=25,how="lattice walls fold; estimated from squash and wall over cell size")], camera=dict(az=35,el=28,zoom=1,hero=1.5)),
     optimize='''
def score(v):
    L, t, R = v["cell"], v["wall"], v["ball_r"]; rho = 3.09 * t * 1.13 / L; E = 26 * rho ** 2; d = 2 * (40 / (4 / 3 * E * math.sqrt(R))) ** (2 / 3); q = 100 * d / (2 * R); weight = 1.21e-3 * rho * 4.19 * R ** 3; strain = 100 * 3 * t * (q / 100 * L / 4) / (2 * (L / 4) ** 2) / 2
    return q, 2 * R / L >= 3.2 and L * .5 - t <= 7.4 and t >= 1.1 and q <= 45 and strain <= 25 and R <= 27, dict(squash_percent=q, density_percent=100 * rho, weight_g=weight, wall_strain_pct=strain, holes_mm=L * .5 - t)
search(__file__, "Squash under a 40 N squeeze, percent (maximise)", "%", "higher", "Open-lattice rule: stiffness is about 26 MPa times density squared, for a gyroid of density 3.09 wall / cell. That goes into the contact formula for a ball between two flat hands.",
 dict(cell=("Cell size", "moss.part", 12, 20, .5, "mm"), wall=("Wall", "moss.part", .8, 1.6, .1, "mm"), ball_r=("Ball radius", "moss.part", 22, 28, 1, "mm")), score,
 ["at least 3.2 cells across, so it feels even", "holes under 7.4 mm, too small for a fingertip", "walls at least 1.1 mm, so every edge can be rounded blunt", "wall strain at most 25 % (TPU)", "at most 54 mm across"], dict(what="common 12 mm lattice", cell=12, wall=1.0, ball_r=25), "The density rule can be out by a factor of two for real prints. Print a small cube first and change the wall if it feels wrong.")''')

# 37 ----------------------------------------------- slow bellows
if 37 in ONLY: toy(37, dict(
     base=dict(color=1, code='''
param plug_r: length = 22 in 18..24 "Radius of the plug"
param leak_w: length = 1.0 in 0.8..1.6 "Height of the air groove"
param leak_d: length = 0.7 in 0.4..1.2 "Depth of the air groove"
param fold: length = 6 in 4..8 "How far each fold sticks out"
param wall: length = 0.9 in 0.8..1.4 "Bellows wall"
// Plug for the bellows' mouth. Air can only get back in through one long groove round the plug.
sketch side_plan on xz { half = polygon([[0, 0], [plug_r + 5.5, 0], [plug_r + 6, 0.5], [plug_r + 6, 2], [plug_r + 5.6, 2.4], [plug_r, 2.4], [plug_r, 8.2], [plug_r + 0.7, 8.9], [plug_r + 0.7, 9.4], [plug_r - 0.8, 10.9], [0, 10.9]]) }
base = revolve(side_plan, axis: y)
sketch groove_plan on xy(5 + leak_w / 2) { g = circle(r: plug_r + 0.5) - circle(r: plug_r - leak_d) - polygon([[0, 0], [40, 0], [40, 7]]) }
groove = cut(groove_plan, depth: leak_w)
sketch in_plan on xy(12) { s = turn(rect(6, 1.6, center: [plug_r, 0]), 13 deg) }
way_in = cut(in_plan, depth: 7 + leak_w / 2)
sketch out_plan on xy(5 + leak_w / 2) { s = turn(rect(16, 1.6, center: [plug_r + 7.2, 0]), -3 deg) }
way_out = cut(out_plan, depth: 3.4 + leak_w / 2)
sketch hollow_plan on xy { h = circle(r: plug_r - 4) }
hollow = cut(hollow_plan, depth: 1)'''.replace("sketch hollow_plan on xy { h = circle(r: plug_r - 4) }\nhollow = cut(hollow_plan, depth: 1)", "")),
     bellows=dict(mat="TPU", color=0, bed="top", made="walls: 3, infill: 100", code='''
use base = part("base.part")
let r = base.plug_r + 0.03
let a = base.fold
let w = base.wall
let z0 = 11.6
let rn = r + 1.4
let zt = z0 + 4 * a
// Mouth that stretches over the plug's lip.
sketch mouth_plan on xz { half = polygon([[r, 2.5], [r + 2, 2.5], [r + 2.4, 3], [r + 2.4, z0 - 0.6], [r + 2, z0 + 0.3], [r + 1, z0 + 0.3], [r + 1, 10], [r + 1, 8.85], [r, 7.85]]) }
mouth = revolve(mouth_plan, axis: y)
sketch folds_plan on xz { f = stroke([rn, z0], line([rn + a, z0 + a]), line([rn, z0 + 2 * a]), line([rn + a, z0 + 3 * a]), line([rn, z0 + 4 * a]), width: w) }
folds = revolve(folds_plan, axis: y)
sketch roof_plan on xz { half = polygon([[0, zt - 0.4], [rn - 0.2, zt - 0.4], [rn + 0.7, zt], [rn + 0.7, zt + 1.2], [rn, zt + 1.9], [0, zt + 1.9]]) }
roof = revolve(roof_plan, axis: y)''')),
     motion='''
SECONDS = 6.5
V = chosen(__file__); A = V["fold"]; Z0, ZT = 11.6, 11.6 + 4 * A; RN = V["plug_r"] + 1.43; TAU = 1.667; LOW = .36
def high(t):                                           # pressed flat in half a second; the refill follows the leak's own curve
    if t < .3: return 1.0
    if t < .9: return 1 - (1 - LOW) * float(smooth((t - .3) / .6))
    if t < 1.2: return LOW
    x = math.exp(-(t - 1.2) / TAU); e = math.exp(-5.2 / TAU); return 1 - (1 - LOW) * max(0, (x - e * min(1, (t - 1.2) / 5.2)))
def deform(body, v, t):
    if body != "bellows": return v
    s = high(t); w = v.copy(); z = v[:, 2]; h = np.clip((z - Z0) / A, 0, 4); r = np.hypot(v[:, 0], v[:, 1]); tri = np.abs((h + 1) % 2 - 1); wide = A * math.sqrt(max(0, 2 - s * s)) - A; m = z > Z0; nr = r + np.where(m & (r > 5) & (z <= ZT + .3), (tri - .5) * wide + wide * .5 * np.clip((ZT - z) / A, 0, 1) * np.clip((z - Z0) / A, 0, 1), 0)
    k = np.where(r > 0, nr / np.maximum(r, 1e-6), 1); w[:, 0] *= k; w[:, 1] *= k; w[:, 2] = np.where(z > ZT, z - (ZT - Z0) * (1 - s), np.where(m, Z0 + (z - Z0) * s, z)); return w
def fingers(t):
    z = Z0 + (ZT - Z0) * high(t) + 1.9; off = keys(t, [(0, 0), (1.2, 0), (1.8, 1), (6, 1), (6.5, 0)]); return [{"name": "palm", "tip": [0, 0, z + 22 * off], "dir": [.1, .3, -1], "r": 11}]''',
     label=dict(tagline="Press it flat and breathe in as it rises", how="Press the bellows flat in one go, then let go and breathe in slowly while it fills. Press again as you breathe out.", feel="A soft puff down, then a slow, steady rise under your palm.", noise="soft", best_for="slowing your breathing",
      why_optimal="Its long groove refills it in about 5 s, and stays within {best} s of that if the print is a little off; a plain 1 mm hole misses by {base} s.", assembly="Wet the plug and stretch the bellows' mouth over its lip.",
      contacts=[["base","bellows","the mouth stretches over the plug and seals on it"]], flexures=[dict(part="bellows.part",thick_mm=0.9,strain_pct=9,limit_pct=25,how="fold walls turn flat: 3 t d / L^2 for each wall, plus hoop stretch of the outer folds")], explode={"bellows":[0,0,18]}, refine={"bellows":[["z",2]]}, camera=dict(az=25,el=22,zoom=1,hero=0.2)),
     optimize='''
def refill(v, more=0):
    rn = v["plug_r"] + 1.4; a, t, w, d = v["fold"], v["wall"], v["leak_w"] + more, v["leak_d"] + more / 2
    if min(w, d) <= .1: return 99, 0, 0
    area = math.pi * (rn + a / 2) ** 2; k = 26 * 2 * math.pi * (rn + a / 2) * t ** 3 / (a * 1.414) ** 3 / 4; lo, hi = min(w, d), max(w, d); path = 2 * math.pi * v["plug_r"] * .93
    flow = hi * lo ** 3 * (1 - .63 * lo / hi) / (12 * 1.8e-11 * path)                                # mm3/s for each MPa, slow flow in a small groove
    travel = 4 * a * .64; force = k * travel; return 3 * area * area / (k * flow), force, area * travel / 1000
def score(v):
    s = [refill(v, q) for q in (-.08, 0, .08)]; miss = max(abs(x[0] - 5) for x in s); a, t = v["fold"], v["wall"]; strain = 100 * (3 * t * (a * .64) / (2 * a * a) * .5 + .55 * a * .4 / (v["plug_r"] + a))
    return miss, abs(s[1][0] - 5) <= .4 and v["leak_w"] >= .8 and v["leak_d"] >= .5 and 6 <= s[1][1] <= 30 and strain <= 20 and v["plug_r"] + a <= 31 and t >= .8, dict(refill_s=s[1][0], refill_tight_print_s=s[0][0], refill_loose_print_s=s[2][0], push_n=s[1][1], air_ml=s[1][2], strain_pct=strain)
search(__file__, "Worst miss from a 5 s refill, s (minimise)", "s", "lower", "Slow viscous air flow through a long rectangular groove, pulled in by the bellows' own spring, for three prints: as drawn, and with the groove 0.08 mm too small or too big.",
 dict(plug_r=("Plug radius", "base.part", 18, 24, 1, "mm"), leak_w=("Groove height", "base.part", .8, 1.6, .1, "mm"), leak_d=("Groove depth", "base.part", .4, 1.2, .05, "mm"), fold=("Fold", "base.part", 4, 8, .5, "mm"), wall=("Bellows wall", "base.part", .8, 1.4, .1, "mm")), score,
 ["within 0.4 s of 5 s as drawn", "groove at least 0.8 by 0.5 mm, so it prints", "6 to 30 N to press flat", "strain at most 20 % (TPU)", "folds at most 62 mm across"], dict(what="plain 1 mm hole, about like a very short groove", plug_r=22, leak_w=1.6, leak_d=1.2, fold=6, wall=.9), "The real refill also depends on how well the mouth seals. Widen the groove with a knife point to speed it up.")''')

# 38 ----------------------------------------------- Kresling column
KRES = '''import math, numpy as np
def turn_for(h, h0, q0, R, n):                         # the twist, in radians, at height h that stretches the two kinds of crease least
    b = lambda q, h: math.sqrt(h * h + 2 * R * R * (1 - math.cos(q))); a = 2 * math.pi / n; b0, c0 = b(q0, h0), b(q0 + a, h0); cost = lambda q: (b(q, h) / b0 - 1) ** 2 + (b(q + a, h) / c0 - 1) ** 2
    lo, hi = q0 - .2, math.pi - a; g = .618
    qs = np.linspace(lo, hi, 60); k = int(np.argmin([cost(q) for q in qs])); lo, hi = qs[max(0, k - 1)], qs[min(59, k + 1)]
    for _ in range(40):
        x, y = hi - g * (hi - lo), lo + g * (hi - lo)
        if cost(x) < cost(y): hi = y
        else: lo = x
    q = (lo + hi) / 2; return q, max(abs(b(q, h) / b0 - 1), abs(b(q + a, h) / c0 - 1))
'''
if 38 in ONLY:
    open(__file__.rsplit("/designs", 1)[0] + "/kresling.py", "w").write('"""Kresling column: how its twist follows its height."""\n' + KRES)
    def drum(V):
        from manifold3d import Manifold, Mesh; import solid as so
        n, R, H, q, t = int(V["sides"]), V["drum_r"], V["high"], math.radians(V["twist"]), V["wall"]
        def tube(R, z0, z1, over=0):                   # straight collar, folded panels, straight collar
            Z = [z0 - over, 8, 8 + H, z1 + over]; Q = [0, 0, q, q]; v = [[R * math.cos(2*math.pi*k/n + a), R * math.sin(2*math.pi*k/n + a), z] for z, a in zip(Z, Q) for k in range(n)]; f = []
            for l in range(3):
                for k in range(n): a, b, c, d = l*n + k, l*n + (k+1) % n, (l+1)*n + (k+1) % n, (l+1)*n + k; f += [(a, b, d), (b, c, d)] if l == 1 else [(a, b, c), (a, c, d)]
            f += [(0, k + 1, k) for k in range(1, n - 1)] + [(3*n, 3*n + k, 3*n + k + 1) for k in range(1, n - 1)]; return Manifold(Mesh(np.array(v, np.float32), np.array(f, np.uint32)))
        k = 1 / math.cos(math.pi / n); m = tube(R, 3.05, 12.95 + H) - tube(R - t * k, 3.05, 12.95 + H, 1)
        ring = lambda z, a: (Manifold.cylinder(1.2, R - .3, R - .3, n).rotate([0, 0, math.degrees(a)]) - Manifold.cylinder(1.2, R - (t + .7) * k, R - (t + .7) * k, n).rotate([0, 0, math.degrees(a)])).translate([0, 0, z])
        m = m + ring(5.2, 0) + ring(9.6 + H, q); print("drum", m.status(), m.num_tri()); return so.stl(m)
    PLATE = '''
use base = part("base.part")
let r = base.drum_r - (base.wall + 0.06) / cos(180 deg / base.sides)
let up = %s
'''
    def plate(top):
        z = (lambda a: "%g + base.high" % (16 - a)) if top else (lambda a: "%g" % a); own = "" if top else "base."; txt = '''sketch side_plan on xz { half = polygon([[0, Z0], [R + 1.4, Z0], [R + 2.4, Z1], [R + 2.4, Z2], [R + 1.8, Z3], [0, Z3]]) }
plate = revolve(side_plan, axis: y)
sketch plug_plan on xy(%s) { p = polygon(plot(i, from: 0, to: N - 1, count: N, at: [r * cos(360 deg * i / N + %s), r * sin(360 deg * i / N + %s)])) }
plug = extrude(plug_plan, 5.2)
sketch neck_plan on xy(%s) { p = rect(90, 90) - polygon(plot(i, from: 0, to: N - 1, count: N, at: [(r - 0.85) * cos(360 deg * i / N + %s), (r - 0.85) * sin(360 deg * i / N + %s)])) }
neck = cut(neck_plan, depth: 1.6)''' % (("8.2 + H", "T", "T", "11 + H", "T", "T") if top else ("2.6", "0 deg", "0 deg", "6.6", "0 deg", "0 deg"))
        return txt.replace("Z0", z(0)).replace("Z1", z(1)).replace("Z2", z(2.4)).replace("Z3", z(3))
    names = lambda s, own: s.replace("R +", own + "drum_r +").replace("to: N", "to: " + own + "sides").replace("count: N", "count: " + own + "sides").replace("/ N", "/ " + own + "sides").replace(" + H", " + " + own + "high").replace("+ T)", "+ " + own + "twist)").replace("base.high", own + "high")
    toy(38, dict(
     base=dict(color=0, title="Lower plate", code='''
param sides: count = 6 in 5..8 "Number of sides"
param drum_r: length = 25 in 20..28 "Radius of the drum's corners"
param high: length = 22 in 14..30 "Height of the folded panels"
param twist: angle = 30 deg in 10..60 "Twist when open"
param wall: length = 0.9 in 0.8..1.4 "Panel thickness"
let r = drum_r - (wall + 0.06) / cos(180 deg / sides)
''' + names(plate(False), "")),
     drum=dict(mat="TPU", color=1, made="walls: 2, infill: 100", code='''
// Twisted, folded drum with a straight collar at each end, shaped from the lower plate's numbers.
drum = import("drum.stl")'''),
     cap=dict(color=0, bed="top", title="Upper plate", code='''
use base = part("base.part")
let r = base.drum_r - (base.wall + 0.06) / cos(180 deg / base.sides)
''' + names(plate(True), "base."))), files={"drum.stl": drum},
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from kresling import turn_for
SECONDS = 4
V = chosen(__file__); H, Q0, N, R = V["high"], math.radians(V["twist"]), int(V["sides"]), V["drum_r"]; LOW = .4
def high(t): return H * (1 - (1 - LOW) * keys(t, [(0, 0), (.3, 0), (1.3, 1), (1.9, 1), (3.3, 0), (4, 0)]))
def turn(h): return turn_for(h, H, Q0, R, N)[0]
def place(t): h = high(t); return {"cap": move(0, 0, h - H) @ rot([0, 0, 1], math.degrees(turn(h) - turn(H)))}
def deform(body, v, t):
    if body != "drum": return v
    h = high(t); q = turn(h) - turn(H); u = np.clip((v[:, 2] - 8) / H, 0, 1); w = v.copy(); c, s = math.cos(q), math.sin(q); x, y = v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c      # panels stay flat: every point moves along with its two ends
    w[:, 0] = v[:, 0] * (1 - u) + x * u; w[:, 1] = v[:, 1] * (1 - u) + y * u; w[:, 2] = v[:, 2] - u * (H - h); return w
def fingers(t): h = high(t); return [{"name": "palm", "tip": [0, 0, 15 + h], "dir": [.1, .3, -1], "r": 10}]''',
     label=dict(tagline="Press it and it corkscrews flat", how="Rest your palm on the top plate and press. The folded drum twists as it goes down, turning your hand a little, and unwinds when you let go.", feel="A press that turns into a twist.", noise="silent", best_for="a slow, whole-hand press",
      why_optimal="The top turns {best} degrees on the way down while the panels stretch under 6 percent; a drum with no starting twist turns {base} degrees.", assembly="Push a plate into each end of the drum until the collar's rib drops into the groove.",
      contacts=[["base","drum","the collar grips the plug"],["cap","drum","the collar grips the plug"]], flexures=[dict(part="drum.part",thick_mm=.9,strain_pct=14,limit_pct=25,how="crease bending t / (2 r) over a 3 mm wide fold, plus the panel stretch that the fold can't avoid")], refine={"drum":[["z",3]]}, explode={"cap":[0,0,16],"drum":[0,0,6]}, camera=dict(az=20,el=24,zoom=1,hero=.2)),
     optimize='''
from kresling import turn_for
def score(v):
    n, R, H, q, t = v["sides"], v["drum_r"], v["high"], math.radians(v["twist"]), v["wall"]; low = .4 * H
    if H + 16 > 40 or R > 26: return 0, False, {}
    a, _ = turn_for(low, H, q, R, n); most = max(turn_for(H * f, H, q, R, n)[1] for f in (.4, .55, .7, .85)); lean = math.degrees(math.atan2(2 * R * math.sin(q / 2 + math.pi / n / 1.0), H)); room = R * math.cos((a + 2 * math.pi / n) / 2); mid = R * math.cos(max(q, a) / 2 + math.pi / n)
    return math.degrees(a - q), 100 * most <= 6 and lean <= 58 and mid >= 6 and H >= 16, dict(panel_stretch_pct=100 * most, crease_lean_deg=lean, opening_left_mm=mid, travel_mm=.6 * H, tall_mm=H + 16)
search(__file__, "Twist of the top on the way down, degrees (maximise)", "deg", "higher", "Kresling's folding: two kinds of crease keep their length as well as they can while the drum gets shorter, which fixes how much it must twist. What they can't keep is stretch.",
 dict(sides=("Number of sides", "base.part", 5, 8, 1, "int"), drum_r=("Drum radius", "base.part", 23, 28, 1, "mm"), high=("Panel height", "base.part", 14, 30, 1, "mm"), twist=("Starting twist", "base.part", 10, 60, 2, "deg"), wall=("Panel thickness", "base.part", .8, 1.4, .2, "mm")), score,
 ["creases stretch at most 6 percent", "panels lean at most 58 degrees, and print without supports in TPU", "at most 40 mm tall", "at most 52 mm drum", "the folds don't meet in the middle"], dict(what="almost no starting twist", sides=8, drum_r=24, high=22, twist=10, wall=.9), "Leaves out how stiff the creases are, so the push isn't predicted.")''')

# 39 ----------------------------------------------- spiral push-through
if 39 in ONLY:
    from shapes import spiral
    toy(39, dict(plate=dict(color=0, code=lambda V: '''
param arms: count = 3 in 2..5 "Number of arms"
param arm_w: length = 3 in 1.6..4 "Width of each arm"
param arm_t: length = 2.4 in 1.2..4 "Thickness of each arm"
param wrap: angle = 300 deg in 120..420 "How far each arm winds"
let r0 = 9
let r1 = 27
sketch rim_plan on xy { ring = circle(r: 32) - circle(r: r1) }
rim = extrude(rim_plan, 6)
soft = fillet(edges(rim.end, rim.sides) + edges(rim.start, rim.sides), 1.4)
sketch hub_plan on xy { hub = circle(r: r0) }
hub = extrude(hub_plan, 6)
soft_hub = fillet(edges(hub.end, hub.sides), 1.2)
sketch legs_plan on xy { a = %s }
legs = extrude(legs_plan, arm_t)
''' % " + ".join("polygon(%s)" % F(spiral(9, 27, V["wrap"], V["arm_w"], k, int(V["arms"]))) for k in range(int(V["arms"]))) + dish("bowl", 0, 0, "6", 7, 1.2))),
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import spiral_place
SECONDS = 4
V = chosen(__file__); D = 12
def push(t): return D * keys(t, [(0, 0), (.2, 0), (1, -1), (1.3, -1), (2, 0), (2.2, 0), (3, 1), (3.3, 1), (3.9, 0), (4, 0)])
def deform(body, v, t):
    d = push(t); u, g = spiral_place(v, 9, 27, V["wrap"], int(V["arms"])); L = math.radians(V["wrap"]) * 18; q = 1 - u; w = v.copy(); arm = (u > 0) & (u < 1); lean = np.where(arm, d * 6 * q * (1 - q) / L, 0)
    w[:, 2] += d * q * q * (3 - 2 * q); w[:, :2] += g * (lean * (v[:, 2] - V["arm_t"] / 2) / np.sqrt(1 + lean ** 2))[:, None]; return w
def fingers(t):
    d = push(t); a = keys(t, [(0, 1), (1.9, 1), (2.15, 0), (3.95, 0), (4, 1)]); return [{"name": "thumb", "tip": [0, 0, 5 + d + 30 * (1 - a)], "dir": [.1, .3, -1], "r": 7}, {"name": "finger", "tip": [0, 0, d - .1 - 30 * a], "dir": [.1, .3, 1], "r": 7}]
def root(t): return move(0, 0, 24)''',
     label=dict(tagline="Push the middle right through, from either side", how="Hold the rim and push the middle through with a thumb. It springs back, or a finger can push it through the other way.", feel="Light, long and floaty, with an even pull back.", noise="silent", best_for="something for one thumb to do",
      why_optimal="A 3 to 6 N push moves the middle 12 mm each way with the arms strained only {best} percent; short arms that wind only a third of a turn would reach {base} percent and snap.", assembly="One flat piece, with nothing to put together.", flexures=[dict(part="plate.part",thick_mm=2.4,strain_pct=1.0,limit_pct=2.5,how="spiral arm held level at both ends: 3 t d / L^2")], refine={"plate":[["x",3],["y",3]]}, camera=dict(az=25,el=26,zoom=1,hero=1.1)),
     optimize='''
def score(v):
    n, w, t, W = v["arms"], v["arm_w"], v["arm_t"], math.radians(v["wrap"]); L = W * 18; d = 12; strain = 300 * t * d / L ** 2; f = n * 12 * 2000 * w * t ** 3 / 12 * d / L ** 3; f /= 1 + .6 * (18 / L) * 2; pitch = 18 / (n * W / (2 * math.pi)); gap = min(pitch, 18) * .985 - w
    return strain, 3 <= f <= 6 and gap >= 1.2 and strain <= 1.6 and n >= 3 and w >= t * .8, dict(push_n=f, gap_between_arms_mm=gap, arm_length_mm=L)
search(__file__, "Strain in the arms at 12 mm, percent (minimise)", "%", "lower", "Each arm is a beam held level at both ends: strain 3 t d / L^2 and force 12 E I d / L^3, with a small allowance for twist (PETG, 2 GPa).",
 dict(arms=("Number of arms", "plate.part", 2, 5, 1, "int"), arm_w=("Arm width", "plate.part", 1.6, 4, .2, "mm"), arm_t=("Arm thickness", "plate.part", 1.2, 4, .2, "mm"), wrap=("Arm winding", "plate.part", 120, 420, 15, "deg")), score,
 ["push of 3 to 6 N", "gap between arms at least 1.2 mm", "strain at most 1.6 % (PETG yields near 3)", "at least 3 arms, so the middle stays level"], dict(what="short arms, a third of a turn", arms=3, arm_w=3, arm_t=2, wrap=120), "Twist in the arms makes the real push a little softer than this.")''')

# 40 ----------------------------------------------- squeeze in three steps
if 40 in ONLY: toy(40, dict(loops=dict(color=0, code='''
param t1: length = 1.2 in 0.8..2 "Outer loop thickness"
param t2: length = 1.2 in 0.8..2 "Middle loop thickness"
param t3: length = 1.2 in 0.8..2 "Inner loop thickness"
param gap: length = 3.2 in 2..5 "Gap that closes at each step"
param tall: length = 12 in 8..16 "Height"
let a1 = 31
let b1 = 26
let low = 0 - b1 + 1.2
let b2 = b1 - (gap + t1) / 2 - 0.6
let b3 = b2 - (gap + t2) / 2 - 0.6
let a2 = a1 - gap - t1 - 3.4
let a3 = a2 - gap - t2 - 3.4
let y2 = 0 - (gap + t1) / 2 + 0.6
let y3 = y2 - (gap + t2) / 2 + 0.6
// Three ovals, one inside the next, joined at the bottom. Squeezing closes the first gap, then the second.
sketch plan on xy { one = ellipse(w: 2 * (a1), h: 2 * (b1)) - ellipse(w: 2 * (a1 - t1), h: 2 * (b1 - t1))
  two = ellipse(w: 2 * (a2), h: 2 * (b2), center: [0, y2]) - ellipse(w: 2 * (a2 - t2), h: 2 * (b2 - t2), center: [0, y2])
  three = ellipse(w: 2 * (a3), h: 2 * (b3), center: [0, y3]) - ellipse(w: 2 * (a3 - t3), h: 2 * (b3 - t3), center: [0, y3]) }
loops = extrude(plan, tall)
sketch pads_plan on xy { thumb = rect(17, 3.2, corner: 1.5, center: [0, b1 + 0.4]) + rect(24, 3.4, corner: 1.6, center: [0, 0 - b1 - 0.4]) }
pads = extrude(pads_plan, tall)''')),
     motion='''
SECONDS = 5
V = chosen(__file__); G = V["gap"]; T1, T2, T3 = V["t1"], V["t2"], V["t3"]; B1 = 26.0; B2 = B1 - (G + T1) / 2 - .6; B3 = B2 - (G + T2) / 2 - .6; Y2 = .6 - (G + T1) / 2; Y3 = Y2 - (G + T2) / 2 + .6; A1 = 31; A2 = A1 - G - T1 - 3.4; A3 = A2 - G - T2 - 3.4
G1 = (B1 - T1) - (Y2 + B2); G2 = (Y2 + B2 - T2) - (Y3 + B3); LAST = .55 * G
def squeeze(t):                                        # a short pause as each gap closes, so the three steps can be seen
    return keys(t, [(0, 0), (.3, 0), (1, G1), (1.3, G1), (2, G1 + G2), (2.3, G1 + G2), (2.8, G1 + G2 + LAST), (3.1, G1 + G2 + LAST), (4.6, 0), (5, 0)])
def deform(body, v, t):
    D = squeeze(t); w = v.copy(); x, y = v[:, 0], v[:, 1]; q = lambda a, b, c: np.hypot(x / a, (y - c) / b); e1, e2, e3 = q(A1, B1, 0), q(A2, B2, Y2), q(A3, B3, Y3); pad = np.abs(y) > B1 - 1.3
    ring = np.where((e1 > 1 - T1 / B1 - .012) | pad, 0, np.where((e2 > 1 - T2 / B2 - .012) & (e2 < 1.012), 1, 2)); near = (y < -B1 + T1 + .9) & (np.abs(x) < 6); ring[near & ~pad] = 0
    for k, (a, b, c, d) in enumerate(((A1, B1, 0, D), (A2, B2, Y2, max(0, D - G1)), (A3, B3, Y3, max(0, D - G1 - G2)))):
        m = ring == k; u = np.clip((y[m] - c) / b, -1, 1); s = np.clip(x[m] / a, -1, 1); w[m, 1] -= d * (.5 + .5 * np.sin(np.pi / 2 * u)); w[m, 0] += .42 * d * np.sign(s) * np.sin(np.pi / 2 * np.abs(s)) ** 2 * np.cos(np.pi / 2 * u) ** 2
    return w
def root(t): return move(0, squeeze(t) / 2, 0)
def fingers(t): d = squeeze(t); z = V["tall"] / 2; return [{"name": "thumb", "tip": [0, B1 + 2.1 - d / 2, z], "dir": [0, -1, -.1], "r": 7}, {"name": "first", "tip": [-7, -B1 - 2.2 + d / 2, z], "dir": [.1, 1, -.1], "r": 6.5}, {"name": "second", "tip": [7, -B1 - 2.2 + d / 2, z], "dir": [-.1, 1, -.1], "r": 6.5}]''',
     label=dict(tagline="Squeeze through three steps", how="Squeeze it between your thumb and two fingers. The outer loop gives easily, then meets the second, then the third, and each step is firmer.", feel="Easy, firmer, firm, with a clear edge between each.", noise="silent", best_for="matching a squeeze to how you feel",
      why_optimal="Each step is at least {best} times as firm as the one before, so you can tell them apart without looking; three equal thin loops give {base} times.", assembly="One flat piece, with nothing to put together.", flexures=[dict(part="loops.part",thick_mm=1.4,strain_pct=1.9,limit_pct=2.5,how="ring squeezed across: 1.07 d t / R^2")], refine={"loops":[["x",2],["y",2]]}, camera=dict(az=12,el=62,zoom=1,hero=0.2)),
     optimize='''
def score(v):
    g, b = v["gap"], v["tall"]; t = [v["t1"], v["t2"], v["t3"]]; a1, b1 = 31, 26; b2 = b1 - (g + t[0]) / 2 - .6; b3 = b2 - (g + t[1]) / 2 - .6; a2 = a1 - g - t[0] - 3.4; a3 = a2 - g - t[1] - 3.4; R = [(a1 + b1) / 2, (a2 + b2) / 2, (a3 + b3) / 2]; g1 = g; d = [2 * g + .55 * g, 1.55 * g, .55 * g]
    k = [2000 * b * x ** 3 / 12 / (.149 * r ** 3) for x, r in zip(t, R)]; e = [107 * q * x / r ** 2 for q, x, r in zip(d, t, R)]; step = [k[0], k[0] + k[1], sum(k)]; f = [k[0] * g, k[0] * 2 * g + k[1] * g, k[0] * d[0] + k[1] * d[1] + k[2] * d[2]]
    return min(step[1] / step[0], step[2] / step[1]), max(e) <= 2 and 2 <= f[0] <= 6 and f[2] <= 45 and a3 - t[2] >= 5 and b >= 10, dict(first_step_n=f[0], second_step_n=f[1], full_squeeze_n=f[2], worst_strain_pct=max(e), travel_mm=d[0])
search(__file__, "Smallest jump in firmness from one step to the next, times (maximise)", "x", "higher", "Each loop is treated as a thin ring squeezed across: stiffness E I / (0.149 R^3), strain 1.07 d t / R^2 (PETG, 2 GPa). Loops add up as each gap closes.",
 dict(t1=("Outer loop", "loops.part", .8, 2, .1, "mm"), t2=("Middle loop", "loops.part", .8, 2, .1, "mm"), t3=("Inner loop", "loops.part", .8, 2, .1, "mm"), gap=("Gap", "loops.part", 2, 5, .2, "mm"), tall=("Height", "loops.part", 8, 16, 1, "mm")), score,
 ["strain at most 2 % in every loop (PETG)", "first step 2 to 6 N, easy for anyone", "full squeeze at most 45 N", "room inside the inner loop", "at least 10 mm tall"], dict(what="three equal 1 mm loops", t1=1.2, t2=.8, t3=.8, gap=3, tall=12), "Loops are ovals, not circles, so the real forces can be off by a quarter.")''')

# 41 ----------------------------------------------- field of stalks
MEAD = '''import math, numpy as np
def field(pitch, high):                                # sunflower spiral on an oval pod: place and height of every stalk
    out = []; k = 0
    while True:
        r = .56 * pitch * math.sqrt(k + .5) * 1.0; a = k * 2.39996; k += 1
        if r > 24.5: break
        x, y = r * math.cos(a) * 1.16, r * math.sin(a) * .9; out.append((x, y, high * (1 - .26 * (r / 24.5) ** 2)))
    return out
'''
if 41 in ONLY:
    open(__file__.rsplit("/designs", 1)[0] + "/meadow.py", "w").write('"""Where the stalks stand, and how tall."""\n' + MEAD)
    from meadow import field
    def meadow(V):
        import solid as so; from manifold3d import Manifold
        r = V["thick"] / 2; pod = so.revolve([[0, 0], [23.5, 0], [27, 2.6], [27.6, 5], [26.6, 7], [24, 8], [0, 8]], 96).scale([1.16, .92, 1]); parts = [pod]
        for x, y, h in field(V["pitch"], V["high"]): parts.append(Manifold.revolve(so.flat([[0, 7], [r + .9, 7], [r + .75, 8.1], [r + .2, 8.8], [r, 9.6], [r * .86, 8 + h - r * .8], [r * .6, 8 + h - r * .25], [0, 8 + h]]), 8).translate([x, y, 0]))
        m = Manifold.batch_boolean(parts, __import__("manifold3d").OpType.Add); print("meadow", len(parts) - 1, m.status(), m.num_tri()); return so.stl(m)
    toy(41, dict(meadow=dict(mat="TPU", color=1, made="walls: 3, infill: 100", code='''
param pitch: length = 5 in 3.6..7 "Space from stalk to stalk"
param high: length = 13 in 8..18 "Height of the middle stalks"
param thick: length = 2 in 1.6..3 "Stalk thickness at the root"
// Soft pod with a gentle hill of blunt stalks, set out like a sunflower. Shaped from those three numbers.
meadow = import("meadow.stl")''')), files={"meadow.stl": meadow},
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from meadow import field
SECONDS = 5
V = chosen(__file__); S = np.array(field(V["pitch"], V["high"]))
def thumb(t): a = 2 * math.pi * t / 5; return np.array([21 * math.cos(a), 9 * math.sin(2 * a)]), np.array([-21 * math.sin(a), 18 * math.cos(2 * a)])
_near = {}
def deform(body, v, t):
    if len(v) not in _near: _near[len(v)] = np.argmin(((v[:, None, :2] - S[None, :, :2]) ** 2).sum(2), 1)
    k = _near[len(v)]; p, g = thumb(t); g = g / (np.linalg.norm(g) + 1e-9); q = S[:, :2] - p; d2 = (q ** 2).sum(1); push = .52 * S[:, 2:3] * np.exp(-d2 / 95)[:, None] * (g * .75 + q / 9)       # stalks lean away from the thumb and along its stroke
    h = np.clip(v[:, 2] - 8.3, 0, None); u = h / S[k, 2]; s = u * u * (3 - u) / 2; w = v.copy(); off = push[k]; w[:, :2] += off * s[:, None]; w[:, 2] -= .6 * (off ** 2).sum(1) / S[k, 2] * s; return w
def fingers(t): p, g = thumb(t); return [{"name": "thumb", "tip": [float(p[0]), float(p[1]), 8 + V["high"] * .62], "dir": [.15, .5, -1], "r": 7.5}]''',
     label=dict(tagline="Stroke it and the field ripples", how="Drag your thumb across the stalks in any direction. They bend out of the way in a wave and stand up again behind it.", feel="Soft, tickly and slightly springy.", noise="silent", best_for="quiet stroking under a desk",
      why_optimal="A stroke should take about {best} N, the lightest at which the stalks still stand and print cleanly; thick 3 mm stalks would take {base} N.", assembly="One piece in soft TPU. Print it slowly, with a little cooling, so the stalks stay straight.", flexures=[dict(part="meadow.part",thick_mm=2,strain_pct=14,limit_pct=25,how="stalk held at its root and pushed at its tip: 3 t d / (2 L^2)")], refine={"meadow":[["z",3]]}, morph_tol=.4, camera=dict(az=25,el=34,zoom=1,hero=.6)),
     optimize='''
from meadow import field
def score(v):
    p, h, d = v["pitch"], v["high"], v["thick"]; tip = .55 * h; I = math.pi * d ** 4 / 64; one = 3 * 26 * I * tip / h ** 3; under = math.pi * 7.5 ** 2 / (p * p * .99); strain = 150 * d * tip / h ** 2; gap = .93 * p - d - .4; sag = math.sqrt(26 * I / (1.21e-8 * math.pi * d * d / 4 * h ** 4)); shake = h / d
    return one * under, gap >= 1.2 and shake <= 7 and strain <= 20 and under >= 6 and h >= 10 and d >= 1.6, dict(each_stalk_n=one, stalks_under_thumb=under, strain_pct=strain, gap_mm=gap, slenderness=shake, stalks=len(field(p, h)))
search(__file__, "Force to stroke the field, N (minimise)", "N", "lower", "Every stalk is a round post pushed at its tip: force 3 E I d / L^3, strain 3 t d / (2 L^2) (TPU, 26 MPa), times the number of stalks under a thumb pad.",
 dict(pitch=("Stalk to stalk", "meadow.part", 3.6, 7, .1, "mm"), high=("Middle height", "meadow.part", 8, 18, 1, "mm"), thick=("Stalk thickness", "meadow.part", 1.6, 3, .1, "mm")), score,
 ["height at most 7 times the thickness, so the stalks print upright", "at least 6 stalks under a thumb, so it feels like a field", "gaps at least 1.2 mm", "strain at most 20 % (TPU)", "at least 10 mm tall and 1.6 mm thick"], dict(what="thick 3 mm stalks", pitch=5.2, high=12, thick=3), "Rubbing between stalks is left out, and makes the stroke a little firmer.")''')

# 43 ----------------------------------------------- self-centring thumb pad
if 43 in ONLY:
    from shapes import spiral
    P3 = [(23.6 * C(a), 23.6 * S(a)) for a in (30, 150, 270)]; HOLES = "repeat(circle(r: %s), at: [" + ", ".join("[%.3f, %.3f]" % p for p in P3) + "])"
    toy(43, dict(
     base=dict(color=0, title="Pebble", code='''
sketch side_plan on xz { half = polygon([[0, 0], [23, 0], [27, 4], [28, 8], [28, 9.9], [20.4, 9.9], [20.4, 2.4], [0, 2.4]]) }
base = revolve(side_plan, axis: y)
// Post with a round cup. The stick's tip rocks in it.
sketch post_plan on xz { half = polygon([[0, 1], [6.4, 1], [4.6, 4], [4.6, 8.2], [0, 8.2]]) }
cup_post = revolve(post_plan, axis: y)
sketch cup_plan on xz { half = path([0, 5.75], arc([3.25, 9], radius: 3.25, way: ccw), line([0, 9])) }
cup = cut(cup_plan, axis: y)
''' + "".join(post("peg_%d" % k, x, y, "9", "16.6", 2.1, lip=.4, slot=.7, deep=6) for k, (x, y) in enumerate(P3))),
     spider=dict(color=1, title="Spring", code=lambda V: '''
param arms: count = 3 in 3..5 "Number of arms"
param arm_w: length = 2.4 in 1.6..4 "Width of each arm"
param arm_t: length = 1.2 in 0.8..2 "Thickness of each arm"
param wrap: angle = 200 deg in 90..330 "How far each arm winds"
sketch plan on xy(10) { rim = circle(r: 27.6) - circle(r: 19) - ''' .replace("%", "%%") + HOLES % "2.35" + ''' }
rim = extrude(plan, 1.6)
sketch hub_plan on xy(10) { h = circle(r: 8.6) - circle(r: 3.25) }
hub = extrude(hub_plan, 2.8)
sketch legs_plan on xy(10) { a = %s }
legs = extrude(legs_plan, arm_t)''' % " + ".join("polygon(%s)" % F(spiral(8.6, 19, V["wrap"], V["arm_w"], k, int(V["arms"]))) for k in range(int(V["arms"])))),
     stick=dict(color=2, made="walls: 4, infill: 100", code='''
// Round tip, a small collar under the spring's hub, and a stem for the cap.
sketch side_plan on xz { half = path([0, 6], arc([3, 9], radius: 3, way: ccw), line([4, 9.95]), line([3.05, 9.95]), line([3.05, 22.8]), line([0, 22.8])) }
stick = revolve(side_plan, axis: y)
''' + post("stem", 0, 0, "21.8", "27.8", 2.4, lip=.4, slot=.9, deep=4.5)),
     lid=dict(color=0, bed="top", code='''
sketch side_plan on xz { half = polygon([[20.4, 11.7], [28, 11.7], [28, 18.6], [27.4, 19.2], [8, 19.2], [7.2, 18.4], [7.2, 16.8], [18.6, 16.8], [20.4, 14.6]]) }
lid = revolve(side_plan, axis: y)
sketch holes_plan on xy { h = ''' + HOLES % "2.35" + ''' }
holes = cut(holes_plan)
sketch sinks_plan on xy(19.3) { h = ''' + HOLES % "2.8" + ''' }
sinks = cut(sinks_plan, depth: 2.9)'''),
     cap=dict(color=2, bed="bottom", title="Thumb pad", code='''
sketch side_plan on xz { half = polygon([[2.65, 25], [12.4, 25], [14, 26.6], [14, 29], [12.8, 30.4], [0, 30.4], [0, 27.6], [2.65, 27.6]]) }
cap = revolve(side_plan, axis: y)
sketch bore_plan on xy { b = circle(r: 2.65) }
bore = cut(bore_plan)
sketch sink_plan on xy(30.5) { b = circle(r: 3.2) }
sink = cut(sink_plan, depth: 2.9)
''' + dish("bowl", 0, 0, "30.4", 11, 1.3))),
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import spiral_place
SECONDS = 5
V = chosen(__file__); MID = [0, 0, 9]
def lean(t):                                           # out one way and let go, then once round the rim and home
    return 20 * keys(t, [(0, 0), (.2, 0), (.8, 1), (1, 1), (1.25, -.12, "out"), (1.5, 0), (2.1, 1), (4.2, 1), (4.8, 0), (5, 0)]), (20 if t < 1.6 else 20 + 360 * keys(t, [(1.6, 0), (2, 0), (4.4, 1), (5, 1)]))
def tilt(t): a, q = lean(t); q = math.radians(q); return rot([-math.sin(q), math.cos(q), 0], a, MID)
def place(t): M = tilt(t); return {"stick": M, "cap": M}
def deform(body, v, t):
    if body != "spider": return v
    M = tilt(t); u, _ = spiral_place(v, 8.6, 19, V["wrap"], int(V["arms"])); q = 1 - u; q = (q * q * (3 - 2 * q))[:, None]; return v + q * ((v @ M[:3, :3].T + M[:3, 3]) - v)
def fingers(t): M = tilt(t); p = M @ np.array([0, 0, 29.4, 1]); return [{"name": "thumb", "tip": p[:3].tolist(), "dir": (M[:3, :3] @ np.array([.05, .2, -1])).tolist(), "r": 8}]''',
     label=dict(tagline="Push it anywhere and it comes home", how="Rest your thumb in the pad and lean it any way, or roll it round in a circle. Let go and the spring brings it back to the middle.", feel="Smooth and evenly springy all the way round.", noise="silent", best_for="steering your restlessness",
      why_optimal="A light thumb push leans it 20 degrees with the spring strained only {best} percent; short spring arms reach {base} percent.", assembly="Push the stick up through the spring's hub, lay the spring on its three posts with the tip in the cup, press the lid down until it clicks, then press on the pad.",
      contacts=[["base","spider","the spring's rim sits on the step"],["base","stick","the tip rocks in the cup"],["base","lid","three posts hold the lid"],["spider","stick","the stem fits the spring's hub, and its collar sits below"],["spider","lid","the lid clamps the rim"],["stick","cap","the pad clicks onto the stem"]], flexures=[dict(part="spider.part",thick_mm=1.2,strain_pct=1.4,limit_pct=2.5,how="arm turned and lifted at one end: t / 2 (4 q / L + 6 d / L^2)")], refine={"spider":[["x",2.5],["y",2.5]]}, explode={"spider":[0,0,12],"stick":[0,0,24],"lid":[0,0,40],"cap":[0,0,54]}, xray=["lid"], camera=dict(az=25,el=26,zoom=1,hero=.9)),
     optimize='''
def score(v):
    n, w, t, W = v["arms"], v["arm_w"], v["arm_t"], math.radians(v["wrap"]); L = W * 13.8; q = math.radians(20); d = 8.6 * math.sin(q); strain = 50 * t * (4 * q / L + 6 * d / L ** 2); EI = 2000 * w * t ** 3 / 12; torque = n / 2 * (EI * (4 * q / L + 6 * d / L ** 2) + 8.6 * EI * (6 * q / L ** 2 + 12 * d / L ** 3)); push = torque / 21.4; pitch = 10.4 / (n * W / (2 * math.pi)); gap = min(pitch, 10.4) * .97 - w
    return strain, 1 <= push <= 3 and gap >= 1.2 and w >= 1.6 and t >= 1, dict(push_at_pad_n=push, gap_between_arms_mm=gap, arm_length_mm=L)
search(__file__, "Strain in the spring at 20 degrees of lean, percent (minimise)", "%", "lower", "Each spiral arm is a beam whose inner end is lifted and turned: end moment E I (4 q / L + 6 d / L^2). Three or more arms add up to the same stiffness in every direction (PETG, 2 GPa).",
 dict(arms=("Number of arms", "spider.part", 3, 5, 1, "int"), arm_w=("Arm width", "spider.part", 1.6, 4, .2, "mm"), arm_t=("Arm thickness", "spider.part", .8, 2, .1, "mm"), wrap=("Arm winding", "spider.part", 90, 330, 10, "deg")), score,
 ["1 to 3 N at the pad", "gap between arms at least 1.2 mm", "arms at least 1.6 mm wide and 1 mm thick"], dict(what="short arms, a quarter turn", arms=3, arm_w=3, arm_t=1, wrap=90), "The lid stops the stick near 20 degrees, which protects the spring.")''')
