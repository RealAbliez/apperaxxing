"""Writes one toy's folder from a compact description, so that every toy has the same files in the same form."""
import json, math, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; CAT = {t["id"]: t for t in json.loads((ROOT / "catalog.json").read_text())}


def post(name, x, y, z0, z1, r, lip=0.5, slot=1.6, deep=9, up=1):
    """A split snap post: straight to z1, then a coned head `lip` proud. What it holds needs a bore r + 0.25 and a ledge at z1 - 0.2.
    z0 and z1 may be CAD expressions."""
    P = [(0, z0, 0), (r, z0, 0), (r, z1, 0), (r + lip, z1, lip), (r + lip, z1, lip + .5), (r - .9, z1, lip + 1.9), (0, z1, lip + 1.9)]
    if up < 0:                 # the same post hanging down: z1 is then below z0
        cone = ", ".join("[%g, %s - %g]" % (x + a, b, c) for a, b, c in P)
        return "sketch %s_plan on xz(%g) { half = polygon([%s]) }\n%s = revolve(%s_plan, axis: y, at: %g)\nsketch %s_slot_plan on xz { a = rect(%g, %g, center: [%g, %s - %g]) }\n%s_slot = cut(%s_slot_plan, both: true, depth: %g)\n" % (name, -y, cone, name, name, x, name, slot, deep + lip + 2.5, x, z1, (lip + 2.5 - deep) / 2, name, name, 2 * r + 2 * lip + .6)
    return "sketch %s_plan on xz(%g) { half = polygon([%s]) }\n%s = revolve(%s_plan, axis: y, at: %g)\nsketch %s_slot_plan on xy(%s + %g) { a = rect(%g, %g, center: [%g, %g]) }\n%s_slot = cut(%s_slot_plan, depth: %g)\n" % (
        name, -y, ", ".join("[%g, %s + %g]" % (x + a, b, c) for a, b, c in P), name, name, x, name, z1, lip + 2.5, slot, 2 * r + 2 * lip + .6, x, y, name, name, deep + lip + 2.5)


def egg(r0, r1, d):
    """Outline round two circles: r0 at the origin and r1 at [0, d]."""
    q = math.asin((r0 - r1) / d); c, k = math.cos(q), math.sin(q)
    return "path([%.4f, %.4f], line([%.4f, %.4f]), arc([%.4f, %.4f], through: [0, %.4f]), line([%.4f, %.4f]), arc([%.4f, %.4f], through: [0, %.4f]))" % (r0*c, r0*k, r1*c, d + r1*k, -r1*c, d + r1*k, d + r1, -r0*c, r0*k, r0*c, r0*k, -r0)


def poly(pts): return "[" + ", ".join("[%.4g, %.4g]" % tuple(p) for p in pts) + "]"


def finger(name, x, y, z, d, r=7): return '{"name": "%s", "tip": [%s, %s, %s], "dir": %s, "r": %g}' % (name, x, y, z, d, r)


def dish(name, x, y, top, r, deep):
    """A shallow round bowl for a fingertip in a level face at `top` (a number or a CAD expression)."""
    R = (r * r + deep * deep) / (2 * deep); e = r * 1.1; h = R - (R * R - e * e) ** .5
    return "sketch %s_plan on xz(%g) { half = path([%g, %s - %g], arc([%g, %s + %g], radius: %g, way: ccw), line([%g, %s + %g])) }\n%s = cut(%s_plan, axis: y, at: %g)\n" % (name, -y, x, top, deep, x + e, top, h - deep, R, x, top, h - deep, name, name, x)


def toy(id, parts, motion, label, optimize, copies=None, joints=None, asm=None, asm_edit=lambda s: s, files=None):
    """parts: {name: dict(mat, color, code, bed, made)}; the first is the base. Everything is drawn in the toy's own axes unless
    copies = {name: [(x, y, z, turn_deg), ...]} places it. joints: {name: (kind, [x, y, z], [axis])} makes it move in the editor."""
    t = CAT[id]; d = ROOT / "toys" / t["dir"]; P = d / "project"; P.mkdir(parents=True, exist_ok=True); (d / "out").mkdir(exist_ok=True); copies, joints = copies or {}, joints or {}; base = next(iter(parts))
    for f in P.glob("*.txt"): f.unlink()
    (d / "motion.py").write_text("from fidgetkit import *\n" + motion.strip("\n") + "\n"); (d / "optimize.py").write_text('import math, sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))\nfrom optlib import search\n\n' + optimize.strip("\n") + "\n")
    r = subprocess.run([sys.executable, str(d / "optimize.py")], capture_output=True, text=True); print((r.stdout + r.stderr).strip()[-900:])
    if r.returncode: return
    from optlib import sync; opt = json.loads((d / "optimum.json").read_text()); V = {q["param"].split(":")[1]: q["chosen"] for q in opt["variables"]}; copies = copies(V) if callable(copies) else copies
    for n, make in (files or {}).items(): (P / (n + ".txt")).write_bytes(make(V))
    A = ['partdown 2', 'assembly "%s" {' % t["name"]]; J = []; extra = {n: [] for n in parts}; v = lambda q: "[" + ", ".join("%g" % x for x in q) + "]"
    for n in parts:
        c = copies.get(n); A.append('  use %s = part("%s.part"%s)' % (n, n, ", copies: %d" % len(c) if c and len(c) > 1 else ""))
        if n == base and not (c and len(c) > 1): continue
        if c:
            for i, (x, y, z, q, *up) in enumerate(c):
                J.append("  frame %s_at_%d = place(origin: %s, z: [0, 0, %d], x: [cos(%g deg), sin(%g deg), 0])" % (n, i, v((x, y, z)), up[0] if up else 1, q, q)); J.append("  joint %s_%d = fixed(%s_at_%d, %s%s.home, same_way: true)" % (n, i, n, i, n, "[%d]" % i if len(c) > 1 else ""))
        elif n in joints:
            k, p, z = joints[n]; f = "  frame %s_axis = place(origin: %s, z: %s)" % (n, v(p), v(z)); extra[base].append(f); extra[n].append(f); J.append("  joint %s_move = %s(%s.%s_axis, %s.%s_axis, same_way: true)" % (n, k, base, n, n, n))
        else: J.append("  joint %s_seat = fixed(%s.home, %s.home, same_way: true)" % (n, base, n))
    (P / "main.asm.txt").write_text(asm_edit((asm(V) if callable(asm) else asm) or "\n".join(A + J + ["}", ""])))
    for n, p in parts.items():
        m = p.get("mat", "PETG"); mat = 'material "TPU 95A" (density: 1210 kg/m3)' if m == "TPU" else 'material "%s"' % m
        c0 = p["code"](V) if callable(p["code"]) else p["code"]; code = "\n".join("  " + l if l.strip() else "" for l in c0.strip("\n").splitlines())
        (P / (n + ".part.txt")).write_text('partdown 2\npart "%s" {\n  %s\n  color "%s"\n  made by print(%s)\n\n%s\n\n  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n%s}\n' % (p.get("title", n.replace("_", " ").capitalize()), mat, t["palette"][p.get("color", 0)], p.get("made", "walls: 3, infill: 25"), code, "".join(x + "\n" for x in extra[n])))
    (P / "design.json").write_text(json.dumps(dict(v=1, title=t["name"], units="metric", couldInjure=True)) + "\n")
    L = dict(id=id, slug=t["slug"], name=t["name"], family=t["family"], mechanism=t["mechanism"], gesture=t["gesture"], hands=t["hands"], eyes_free=True, in_place=False, print_side={n + ".part": p.get("bed", "bottom") for n, p in parts.items()}, materials=sorted({"TPU 95A" if p.get("mat") == "TPU" else p.get("mat", "PETG") for p in parts.values()}), contacts=[], flexures=[], holds={}, xray=[], explode={}, camera=dict(az=30, el=38, zoom=1.0, hero=1.0)); L.update(label)
    (d / "toy.json").write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    sync(d, opt)
    if True:                   # the label quotes the search's own numbers
        o = json.loads((d / "optimum.json").read_text()); f = lambda x: "%.3g" % x; L["why_optimal"] = L.get("why_optimal", "").replace("{best}", f(o["best"]["metric"])).replace("{base}", f(o["baseline"]["metric"]))
        (d / "toy.json").write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
