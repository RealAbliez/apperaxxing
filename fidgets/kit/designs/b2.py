import sys; sys.path.insert(0, __file__.rsplit("/designs", 1)[0])
from author import *
import math, numpy as np
ONLY = [int(x) for x in sys.argv[1:]] or range(99)
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))

# 44 ----------------------------------------------- endless folding cube
if 44 in ONLY:
    from foldcube import frames
    def cube(s):
        head = '''param size: length = 21 in 16..23 "Cube size"
param rod: length = 1.5 in 1.2..2 "Hinge rod radius"
param grip: length = 1.2 in 1..1.8 "Clip thickness"
param mouth: angle = 55 deg in 45..70 "Half the clip's open angle"
''' if s > 0 else 'use base = part("sun_cube.part")\nlet size = base.size\nlet rod = base.rod\nlet grip = base.grip\nlet mouth = base.mouth\n'
        return head + '''let e = size / 2
let h = e - 0.15
let rk = rod + 0.2 + grip
let ch = 1.4143 * (rk + 0.33)
let w = 0.7071
sketch plan on xy(0 - h) { b = rect(2 * h, 2 * h) }
cube = extrude(plan, 2 * h)
trim = chamfer(edges(cube.end, cube.sides) + edges(cube.start, cube.sides) + edges(near: [h, h, 0]) + edges(near: [0 - h, h, 0]) + edges(near: [h, 0 - h, 0]) + edges(near: [0 - h, 0 - h, 0]), ch - 0.15)
let d = rk + 0.9
let far = (d + rk) * w
let near = 0.18
// Upright hinge rod between two ears. The lower ear reaches down to the bed.
sketch rod_plan on xy(0 - h) { r = circle(r: rod, center: [%d * e, e]) }
rod_bar = extrude(rod_plan, h + 6.05)
sketch ear_plan on xy(0 - h) { a = circle(r: rk, center: [%d * e, e]) + polygon([[%d * (e - near), e - near], [%d * (e - near), e - 1.4142 * rk - near], [%d * (e - (d - rk) * w - 0.2), e - far], [%d * (e - far), e - far], [%d * (e - far), e - (d - rk) * w - 0.2], [%d * (e - 1.4142 * rk - near), e - near]]) }
lower_ear = extrude(ear_plan, h - 3.85)
upper_ear = move_up
''' .replace("upper_ear = move_up", '''sketch ear_b_plan on xy(3.85) { a = circle(r: rk, center: [%d * e, e]) + polygon([[%d * (e - near), e - near], [%d * (e - near), e - 1.4142 * rk - near], [%d * (e - (d - rk) * w - 0.2), e - far], [%d * (e - far), e - far], [%d * (e - far), e - (d - rk) * w - 0.2], [%d * (e - 1.4142 * rk - near), e - near]]) }
upper_ear = extrude(ear_b_plan, 2.2)''').replace("%d", "%d" % s) + '''// Clip on the top edge. It snaps over the next cube's rod and can't slide off, because the ears are on both sides.
sketch clip_plan on yz { c = circle(r: rk, center: [0 - e, e]) + polygon([[near - e, e - near], [near - e, e - 1.4142 * rk - near], [(d - rk) * w + 0.2 - e, e - far], [far - e, e - far], [far - e, e - (d - rk) * w - 0.2], [1.4142 * rk + near - e, e - near]]) - circle(r: rod + 0.2, center: [0 - e, e]) - polygon([[0 - e, e], [0 - e - 9 * cos(45 deg - mouth), e + 9 * sin(45 deg - mouth)], [0 - e - 9, e + 9], [0 - e - 9 * cos(45 deg + mouth), e + 9 * sin(45 deg + mouth)]]) }
clip = extrude(clip_plan, 7, both: true)
''' + (dish("mark", 0, 0, "h", 4.4, .9) if s > 0 else "sketch mark_plan on xy(h) { m = circle(r: 4.4) - circle(r: 2.6) }\nmark = cut(mark_plan, depth: 0.8)\n")
    def asm(V):
        e = V["size"] / 2; from foldcube import C as Q; A = ['partdown 2', 'assembly "Endless cube" {', '  use sun_cube = part("sun_cube.part", copies: 4)', '  use sea_cube = part("sea_cube.part", copies: 4)']; n = {1: 0, -1: 0}
        for i, (s, R) in enumerate(frames()):
            p = Q[i] * e; A.append("  frame at_%d = place(origin: [%g, %g, %g], z: [%d, %d, %d], x: [%d, %d, %d])" % (i, *p, *R[:, 2], *R[:, 0])); A.append("  joint seat_%d = fixed(at_%d, %s[%d].home, same_way: true)" % (i, i, "sun_cube" if s > 0 else "sea_cube", n[s])); n[s] += 1
        return "\n".join(A + ["}", ""])
    toy(44, dict(sun_cube=dict(color=0, title="Yellow cube", code=cube(1)), sea_cube=dict(color=2, title="Blue cube", code=cube(-1))), asm=asm,
     motion='''
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
import foldcube as K
SECONDS = 9
V = chosen(__file__); E = V["size"] / 2; KINDS = K.frames()
def phase(t): i = min(5, int(t / 1.5)); return i + float(smooth((t - 1.5 * i - .12) / 1.2))
def place(t):
    f = phase(t); Ms = K.poses(f); back = K.turn(np.array([0, 1.0, 0]), -math.pi * f / 6, np.array([0, 0, -2.0])); n = {1: 0, -1: 0}; out = {}; Ms = [back @ m for m in Ms]      # six folds leave the block half turned over, so it's turned back a little at a time
    mid = np.mean([(m @ np.r_[c, 1])[:3] for m, c in zip(Ms, K.C)], axis=0)
    for m, c, (s, R) in zip(Ms, K.C, KINDS):
        A = np.eye(4); A[:3, :3] = m[:3, :3] @ R; A[:3, 3] = ((m @ np.r_[c, 1])[:3] - mid) * E + [0, 0, 2.6 * E]; out["%s_cube[%d]" % ("sun" if s > 0 else "sea", n[s])] = A; n[s] += 1
    return out
def fingers(t):
    P = place(t); q = sorted(P.values(), key=lambda a: a[0, 3]); return [{"name": n, "tip": (a[:3, 3] + np.array([s * E * 1.02, 0, 0])).tolist(), "dir": [-s, .15, .1], "r": 7} for n, a, s in (("left", q[0], -1), ("right", q[-1], 1))]''',
     label=dict(tagline="Fold it open, over and closed, for ever", how="Open the block like a book, fold it the other way, and close it again. Six folds bring you back to the start, and you can keep going the same way without end.", feel="Loose, quick flips with a solid clap at the end of each.", noise="click", best_for="two busy hands", hands=2,
      why_optimal="Its clips hold each hinge with about {best} N, so it won't come apart in use, and the block still fits a palm; thin 1 mm clips hold {base} N.", assembly="Clip each cube's hook over the next cube's rod, yellow to blue, all the way round. The last clip closes the loop.",
      contacts=[["sun_cube","sea_cube","clip on rod, and faces that meet when it's closed"],["sun_cube","sun_cube","faces that meet when it's closed"],["sea_cube","sea_cube","faces that meet when it's closed"]], flexures=[dict(part="sun_cube.part",thick_mm=1.2,strain_pct=1.9,limit_pct=2.5,how="clip arm spread by the rod once: 3 t d / (2 L^2)")], supports_ok={"sun_cube.part":"undersides of the clip and the upper ear: ledges 1 to 3 mm wide, and the ear is carried by the rod","sea_cube.part":"undersides of the clip and the upper ear: ledges 1 to 3 mm wide, and the ear is carried by the rod"}, camera=dict(az=30,el=30,zoom=1,hero=.75)),
     optimize='''
def score(v):
    s, r, g, m = v["size"], v["rod"], v["grip"], math.radians(v["mouth"]); hole = r + .2; d = r - hole * math.sin(m); L = (math.pi * .75 - m) * (hole + g / 2); strain = 150 * g * d / L ** 2; k = 3 * 2000 * 7 * g ** 3 / 12 / L ** 3; hold = 2 * k * d * 1.1; rk = r + .2 + g; face = s - 2 * 1.4143 * (rk + .33)
    return hold, strain <= 2 and d >= .06 and 12.2 <= face and s <= 21.5 and 6.2 + (2 * rk + .9) * .7071 <= s / 2 + .15 and r >= 1.4, dict(strain_pct=strain, spread_mm=d, block_mm=2 * s, face_mm=face)
search(__file__, "Pull needed to unclip a hinge, N (maximise)", "N", "higher", "Clip arms are short curved beams (PETG, 2 GPa): strain 3 t d / (2 L^2) while the rod goes in, and the same spring holds it.",
 dict(size=("Cube size", "sun_cube.part", 16, 23, .5, "mm"), rod=("Rod radius", "sun_cube.part", 1.2, 2, .1, "mm"), grip=("Clip thickness", "sun_cube.part", 1, 1.8, .1, "mm"), mouth=("Half mouth angle", "sun_cube.part", 45, 70, 1, "deg")), score,
 ["strain at most 2 % when clipped on", "flat faces at least 12 mm, wide enough for the hinge", "block at most 43 mm", "hinges on neighbouring edges never touch", "rod at least 2.8 mm thick"], dict(what="thin 1 mm clips", size=19.5, rod=1.4, grip=1, mouth=58), "A hinge will unclip if you twist hard across it, and clips back on.")''')
