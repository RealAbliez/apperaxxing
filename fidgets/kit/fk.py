#!/usr/bin/env python3
import argparse, itertools, shutil
import fcl, trimesh, manifold3d as m3
from fidgetkit import *
import fidgetkit as K

ap = argparse.ArgumentParser(description=K.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("cmd", choices="build check anim shot print all".split()); ap.add_argument("toy"); ap.add_argument("--draft", action="store_true", help="8 frames a second, for iterating")
ap.add_argument("--fps", type=float); ap.add_argument("--views", default="iso,under,front,top"); ap.add_argument("--section"); ap.add_argument("--pose"); ap.add_argument("--at", type=float, help="hero time for shot, in seconds")
ap.add_argument("--skip-captive", action="store_true")
a = ap.parse_args(); toy = Toy(a.toy); R = {}


def build():
    args = ["--picture", toy.out / "look.png", "--view", a.views]
    if a.section: args += ["--section", a.section]
    if a.pose: args += ["--pose", a.pose]
    print(quiet(cad(toy.project, *args))); print("Picture:", toy.out / "look.png")


def man(v, f):
    m = m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
    return m if m.status() == m3.Error.NoError and not m.is_empty() else None


class Shape:
    def __init__(s, v, f): s.v, s.f = v, f; s.b = fcl.BVHModel(); s.b.beginModel(len(f), len(v)); s.b.addSubModel(v, f); s.b.endModel(); s.m = None
    def man(s):
        if s.m is None: s.m = man(s.v, s.f) or False
        return s.m
def obj(s, M): return fcl.CollisionObject(s.b, fcl.Transform(M[:3, :3], M[:3, 3]))
def hit(x, y): return fcl.collide(x, y, fcl.CollisionRequest(), fcl.CollisionResult()) > 0
def shared(sa, Ma, sb, Mb):
    """Volume two bodies share, and its mean thickness in mm."""
    p, q = sa.man(), sb.man()
    if not p or not q: return None
    i = p.transform(Ma[:3]) ^ q.transform(Mb[:3]); v = i.volume()
    return (v, 2 * v / max(i.surface_area(), 1e-9)) if v > 1e-6 else (0.0, 0.0)


def shapes():
    out = {}
    for n, b in toy.bodies().items():
        t = trimesh.Trimesh(b["tris"].reshape(-1, 3), np.arange(3 * b["n"]).reshape(-1, 3), process=False); t.merge_vertices(digits_vertex=4)
        t.update_faces(t.nondegenerate_faces()); out[n] = Shape(np.array(t.vertices, float), np.array(t.faces)); out[n].tight = bool(t.is_watertight)
    return out


def check():
    B = toy.bodies(); names = list(B); files = sorted({b["file"] for b in B.values() if b["file"]}); meta = toy.meta; fails, warns = [], []
    def fail(g, s): fails.append("%s: %s" % (g, s))
    contacts = {frozenset(c[:2]): (c[2] if len(c) > 2 else "") for c in meta.get("contacts", [])}
    strip = lambda n: re.sub(r"\[\d+\]", "", n)
    def allowed(x, y): return frozenset((x, y)) in contacts or frozenset((strip(x), strip(y))) in contacts or (strip(x) == strip(y) and frozenset((strip(x),)) in contacts)
    # 1 build
    jobs = dict(build=lambda: cad(toy.project, "--check", "no_collisions()" if hasattr(toy.motion(), "joints") else "no_collisions(sweep: [])", "--filament", "--minutes", "4"))
    def wall(f): return lambda: cad(toy.project, "--only", f, "--check", "min_wall >= 0.8")
    def over(f): return lambda: cad(toy.project, "--only", f, "--overhangs", "all")
    for f in files: jobs["wall " + f] = wall(f); jobs["over " + f] = over(f)
    with ThreadPoolExecutor(4) as ex: T = dict(zip(jobs, ex.map(lambda j: j(), jobs.values())))
    t = T["build"]; R["notes"] = [l for l in t.splitlines() if re.match(r"NOTE|ERROR|WARNING Some|.*Fault found", l)]
    for l in R["notes"]:
        if l.startswith("ERROR") and "no_collisions" not in l or "Fault found" in l: fail("build", l[:300])
    k = re.search(r"CHECK no_collisions\([^)]*\): (.*)", t); R["kernel_sweep"] = k.group(1)[:400] if k else "no answer"
    g = re.search(r"takes about ([\d.]+) g", t); R["filament_g"] = float(g.group(1)) if g else None
    if R["filament_g"] and R["filament_g"] > 95: fail("mass", "%s g of filament; keep it under 95" % R["filament_g"])
    # 2 walls, overhangs
    R["walls"], R["overhangs"] = {}, {}; bed = meta.get("print_side", {}); thin = {x["part"]: x for x in meta.get("flexures", [])}
    for f in files:
        w = re.search(r"CHECK min_wall[^:]*: (.*)", T["wall " + f]); R["walls"][f] = w.group(1)[:200] if w else "no answer"
        v = re.search(r"([\d.]+) mm", R["walls"][f].split("thinnest")[-1]) if w else None
        if w and "FAILS" in w.group(1) and f in meta.get("walls_ok", {}): warns.append("walls: %s %s Accepted: %s" % (f, w.group(1)[:120], meta["walls_ok"][f]))
        elif w and "FAILS" in w.group(1) and f not in thin: fail("walls", f + ": " + w.group(1)[:200] + " (list it under flexures if it's meant to bend)")
        o = dict(re.findall(r"On its (\w+): (needs no supports|.*?NEEDS SUPPORT)", T["over " + f])); ok = [s for s, x in o.items() if x.startswith("needs no")]; R["overhangs"][f] = dict(clean_sides=ok, others={s: x for s, x in o.items() if s not in ok}, prints_on=bed.get(f))
        if not bed.get(f): fail("print", f + ": give its bed side in toy.json print_side")
        elif bed[f] not in ok and not meta.get("supports_ok", {}).get(f): fail("print", "%s needs supports on its %s: %s. Clean sides: %s" % (f, bed[f], o.get(bed[f]), ok or "none"))
    # 3 size
    S = shapes(); R["watertight"] = {n: S[n].tight for n in names}
    for n in names:
        if not S[n].tight: warns.append("mesh of %s isn't watertight" % n)
    # 4 motion: penetration and gaps along the real path
    fps = min(8, 60 / float(toy.motion().SECONDS)); m, fr = toy.frames(fps); lo, hi = np.full(3, 1e9), np.full(3, -1e9); big = 0; pairs = list(itertools.combinations(names, 2)); gaps, bites, moving = {}, {}, {}
    def at(n, t):
        if hasattr(m, "deform"):
            d = m.deform(n, S[n].v.copy(), float(t))
            if d is not None and np.abs(d - S[n].v).max() > 0.02: return Shape(np.asarray(d, float), S[n].f)
        return S[n]
    boxes = {}
    for i, (t, P) in enumerate(fr):
        now = {n: at(n, t) for n in names}; W = {n: now[n].v @ P[n][:3, :3].T + P[n][:3, 3] for n in names}; O = {n: obj(now[n], P[n]) for n in names}
        l = np.min([w.min(0) for w in W.values()], 0); h = np.max([w.max(0) for w in W.values()], 0); lo, hi = np.minimum(lo, l), np.maximum(hi, h); big = max(big, (h - l).max())
        if i == 0: R["size_mm"] = [round(float(x), 1) for x in h - l]
        for x, y in pairs:
            if (W[x].min(0) > W[y].max(0) + .6).any() or (W[y].min(0) > W[x].max(0) + .6).any(): continue
            rel = np.linalg.inv(P[x]) @ P[y]; moving.setdefault((x, y), []).append(rel)
            if hit(O[x], O[y]):
                s = shared(now[x], P[x], now[y], P[y]); gaps[(x, y)] = 0.0
                if s and s[1] > 0.04 and s[0] > 0.15 and s[1] > bites.get((x, y), (0, 0, 0))[1]: bites[(x, y)] = (round(s[0], 2), round(s[1], 3), round(float(t), 2))
            elif i % 3 == 0:
                d = fcl.distance(O[x], O[y], fcl.DistanceRequest(), fcl.DistanceResult()); gaps[(x, y)] = min(gaps.get((x, y), 9), float(d))
    R["longest_mm"] = round(float(big), 1)
    if big > 110: fail("size", "%.0f mm at its longest; keep it under 110, or 90 for a pocket" % big)
    R["overlaps_in_motion"] = [dict(pair=list(p), mm3=v[0], thick_mm=v[1], at_s=v[2]) for p, v in bites.items()]
    for p, v in bites.items():
        if not (allowed(*p) and v[1] < 0.12): fail("motion", "%s and %s overlap by %.2f mm3, %.2f mm thick, at %.2f s" % (*p, *v))
    R["gaps_mm"] = {}
    for p, d in sorted(gaps.items(), key=lambda x: x[1]):
        rel = moving.get(p, []); moves = len(rel) > 1 and max(np.abs(r - rel[0]).max() for r in rel) > 1e-3
        if moves or meta.get("in_place"): 
            R["gaps_mm"][" / ".join(p)] = round(d, 3); need = 0.28 if meta.get("in_place") else 0.15
            if d < need and not allowed(*p): fail("clearance", "%s and %s come within %.2f mm (need %.2f, or list the pair under contacts with the reason)" % (*p, d, need))
    # 5 retention: can anything fall out?
    if not a.skip_captive:
        dirs = np.array([d for d in itertools.product((-1, 0, 1), repeat=3) if any(d)], float); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True); P = fr[0][1]; R["escapes"] = {}; seen = {}
        now = {n: at(n, 0) for n in names}; O = {n: obj(now[n], P[n]) for n in names}; ext = {n: np.ptp(now[n].v @ P[n][:3, :3].T, axis=0) for n in names}; alls = max(ext[n].max() for n in names)
        if len(names) > 1:
            for n in names:
                key = strip(n)
                if key in seen: continue
                seen[key] = 1; rest = {o: (shared(now[n], P[n], now[o], P[o]) or (0,))[0] if hit(O[n], O[o]) else 0.0 for o in names if o != n}; free = []
                for d in dirs:
                    far = min(ext[n].max() + alls, 130); blocked = False
                    for s in list(np.arange(.5, 10, .5)) + list(np.arange(10, far, 1.6)):
                        M = P[n].copy(); M[:3, 3] += d * s; x = obj(now[n], M)
                        for o in rest:
                            if hit(x, O[o]) and (rest[o] == 0 and not hit(O[n], O[o]) or (shared(now[n], M, now[o], P[o]) or (9,))[0] > rest[o] + 0.4): blocked = True; break
                        if blocked: break
                    if not blocked: free.append("".join(c for c, q in zip(["x", "y", "z"], d) if q for c in [("+" if q > 0 else "-") + c]))
                if free: R["escapes"][key] = free
            for n, free in R["escapes"].items():
                why = meta.get("holds", {}).get(n)
                if not why and len(names) - 1 > 0: fail("retention", "%s can leave toward %s. Capture it by shape, or explain under holds" % (n, ", ".join(free)))
    # 6 animation
    f = toy.out / "anim.json"
    if not f.exists(): fail("animation", "run anim first")
    else:
        an = json.loads(f.read_text()); R["animation"] = {k: v for k, v in an.items() if k != "bodies"}
        if an["source"] != toy.source_hash(): fail("animation", "model.glb was baked from older CAD; run anim again")
        for n, b in an["bodies"].items():
            if (b["loop_gap_mm"] > .3 or b["loop_gap_deg"] > 1.5) and not meta.get("loop_note"): fail("animation", "%s doesn't end where it began (%.2f mm, %.1f deg); close the loop, or give loop_note if symmetry hides it" % (n, b["loop_gap_mm"], b["loop_gap_deg"]))
            if b["max_step_deg"] > 75 and an.get("fps", 24) > 20: fail("animation", "%s turns %.0f deg between frames, which strobes" % (n, b["max_step_deg"]))
        if not any(b["max_step_deg"] > .05 or b["max_step_mm"] > .01 or b.get("morph") for b in an["bodies"].values()): fail("animation", "nothing moves")
    # 7 paperwork
    for k in ("name", "tagline", "mechanism", "gesture", "how", "feel", "noise", "hands", "eyes_free", "best_for", "why_optimal", "assembly", "print_side", "camera"):
        if k not in meta: fail("toy.json", "missing " + k)
    if any(re.search(r"^\s*bought", toy.file_text(x), re.M) for x in files): fail("parts", "nothing bought: it all prints")
    o = toy.dir / "optimum.json"
    if not o.exists() or not (toy.dir / "optimize.py").exists(): fail("optimum", "optimize.py and optimum.json are both needed")
    else:
        q = json.loads(o.read_text()); R["optimum"] = {k: q.get(k) for k in ("objective", "candidates", "feasible", "best", "baseline")}
        if (q.get("candidates") or 0) < 200: fail("optimum", "search at least 200 candidates")
        for w in ("best", "baseline"):
            if not isinstance((q.get(w) or {}).get("metric"), (int, float)): warns.append("optimum.json: %s.metric should be one plain number" % w)
        if not q.get("unit") or q.get("better") not in ("higher", "lower"): warns.append("optimum.json: give unit, and better as higher or lower")
        for v in q.get("variables", []):
            if "param" not in v: fail("optimum", "variable %s names no CAD param" % v.get("name")); continue
            pf, pn = v["param"].split(":"); mm = re.search(r"^\s*(?:param|let)\s+%s\b[^=]*=\s*([-\d.]+)" % re.escape(pn), toy.file_text(pf), re.M)
            if not mm: fail("optimum", v["param"] + " isn't in the CAD")
            elif abs(float(mm.group(1)) - v["chosen"]) > 1e-3 + 1e-3 * abs(v["chosen"]): fail("optimum", "%s is %s in the CAD but %s in optimum.json" % (v["param"], mm.group(1), v["chosen"]))
    R["bodies"] = len(names); R["fails"] = fails; R["warnings"] = warns; R["pass"] = not fails; R["source"] = toy.source_hash()
    (toy.out / "report.json").write_text(json.dumps(R, indent=1, default=str))
    show = {k: v for k, v in R.items() if k not in ("fails", "watertight", "animation", "optimum")}; print(json.dumps(show, indent=1, default=str)); print("\n".join("FAIL " + x for x in fails) or "ALL GATES PASS")


def anim():
    import bake; fps = a.fps or (8 if a.draft else 24); t0 = time.time(); info, _, _ = bake.bake(toy, fps)
    for n, b in info["bodies"].items(): print("%-16s step %5.1f deg %6.2f mm   loop gap %.2f mm %.1f deg   %d tris%s" % (n, b["max_step_deg"], b["max_step_mm"], b["loop_gap_mm"], b["loop_gap_deg"], b["tris"], "   flexes, %d shapes, error %.2f mm" % (b["morph"], b["morph_error_mm"]) if b.get("morph") else ""))
    print("model.glb %d KB, %.1f s loop at %g fps, baked in %.0f s" % (info["glb_kb"], info["seconds"], fps, time.time() - t0))


def shot():
    c = dict(toy.meta.get("camera", {})); 
    if a.at is not None: c["hero"] = a.at
    with Slot(): p = subprocess.run(["node", str(HERE / "shot.cjs"), str(toy.out / "model.glb"), str(toy.out / "sheet.png"), json.dumps(c)], capture_output=True, text=True, timeout=300)
    print((p.stdout + p.stderr).strip() or "Sheet: %s" % (toy.out / "sheet.png"))


def prints():
    d = toy.out / "print"; shutil.rmtree(d, ignore_errors=True); d.mkdir(); count = {}
    for n, b in toy.bodies().items(): count.setdefault(b["file"] or n, []).append(n)
    if toy.meta.get("in_place"): cad(toy.project, "--stl", d / "print_in_place.stl", "--on-bed")
    else:
        for f, ns in count.items(): cad(toy.project, "--stl", d / ("%s_x%d.stl" % (f.split(".")[0], len(ns))), "--on-bed", "--body", ns[0])
    t = cad(toy.project, "--3mf", d / "plate.3mf"); print(quiet(t)); print("\n".join("%s %d KB" % (x.name, x.stat().st_size / 1024) for x in sorted(d.iterdir())))


for c in (["build", "anim", "shot", "print", "check"] if a.cmd == "all" else [a.cmd]): dict(build=build, check=check, anim=anim, shot=shot, print=prints)[c]()
