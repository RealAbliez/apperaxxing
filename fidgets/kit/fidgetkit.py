"""Shared toolkit for the fidget collection.

  python3 fk.py build  TOY   build the CAD, print sizes, notes and overlaps, draw look.png
  python3 fk.py check  TOY   every hard gate, measured; writes out/report.json
  python3 fk.py anim   TOY   bake motion.py into out/model.glb (add --draft while iterating)
  python3 fk.py shot   TOY   contact sheet of the animation as people will see it: out/sheet.png
  python3 fk.py print  TOY   out/print/*.stl and out/print/plate.3mf

Rigid motion is never drawn by hand: each frame asks the CAD kernel to solve the assembly at that
frame's joint values, and the bodies' transforms are fitted from the solved geometry.
"""
import fcntl, json, math, os, re, subprocess, sys, tempfile, time, struct, hashlib, importlib.util
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CAD = os.environ.get("FIDGET_CAD", "")
SLOTS = Path(os.environ.get("FIDGET_SLOTS", tempfile.gettempdir())) / "fidget-slots"
N_SLOTS = int(os.environ.get("FIDGET_JOBS", "5"))


# ---------------------------------------------------------------- helpers for motion.py
def _ease(u, kind):
    u = min(max(u, 0.0), 1.0)
    if kind == "in": return u * u
    if kind == "out": return 1 - (1 - u) ** 2
    if kind == "inout": return u * u * (3 - 2 * u)
    if kind == "snap": return 1 - (1 - min(u * 1.0, 1)) ** 4            # leaves fast, lands soft
    if kind == "over":                                                 # small overshoot, for clicks
        c = 1.70158; v = u - 1; return 1 + (c + 1) * v ** 3 + c * v ** 2
    if kind == "hold": return 0.0 if u < 1 else 1.0
    return u


def keys(t, points):
    """Value at time t of [(time, value[, ease]), ...]. The ease shapes the move INTO that key:
    linear, in, out, inout, snap, over, hold. Values may be numbers or lists."""
    if t <= points[0][0]: v = points[0][1]; return np.array(v, float) if np.ndim(v) else float(v)
    for a, b in zip(points, points[1:]):
        if t <= b[0]:
            u = _ease((t - a[0]) / max(b[0] - a[0], 1e-9), b[2] if len(b) > 2 else "inout")
            v = np.array(a[1], float) + (np.array(b[1], float) - np.array(a[1], float)) * u
            return v if np.ndim(v) else float(v)
    v = points[-1][1]; return np.array(v, float) if np.ndim(v) else float(v)


def smooth(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def rot(axis, deg, at=(0, 0, 0)):
    """4x4 turn of `deg` about `axis` through the point `at`."""
    a = np.array(axis, float); a /= np.linalg.norm(a); r = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(r) * K + (1 - math.cos(r)) * K @ K
    p = np.array(at, float); M[:3, 3] = p - M[:3, :3] @ p
    return M


def chosen(here):
    """The optimiser's chosen numbers, by CAD param name, for the toy that `here` (its __file__) belongs to."""
    o = json.loads((Path(here).resolve().parent / "optimum.json").read_text()); return {v["param"].split(":")[1]: v["chosen"] for v in o["variables"]}


def move(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = [x, y, z]; return M


def cantilever(v, root, along, toward, length, tip):
    """Bend a leaf like a beam loaded at its tip. root: a point on the clamped end, along: unit
    vector down the leaf, toward: unit vector of the deflection, tip: deflection in mm there."""
    root, along, toward = (np.array(k, float) for k in (root, along, toward))
    s = np.clip((v - root) @ along / length, 0, 1)
    return v + np.outer(tip * s * s * (3 - s) / 2, toward)


# ---------------------------------------------------------------- the CAD command
class Slot:
    """At most N_SLOTS heavy processes at once, however many people share this machine."""
    def __enter__(self):
        SLOTS.mkdir(parents=True, exist_ok=True)
        while True:
            for i in range(N_SLOTS):
                f = open(SLOTS / str(i), "w")
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); self.f = f; return self
                except OSError: f.close()
            time.sleep(0.05)
    def __exit__(self, *a): self.f.close()


def cad(project, *args, timeout=600):
    if not CAD: sys.exit("Set FIDGET_CAD to the CAD command.")
    with Slot():
        try:
            p = subprocess.run([CAD, str(project), *map(str, args)], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "ERROR timed out after %d s: %s" % (timeout, " ".join(map(str, args)))
    return p.stdout + p.stderr


NOISE = ("Names and words that come", "The masses above are", "If you have changes", "WARNING The person sees", "WARNING If they just",
         "WARNING couldInjure", "WARNING This wrote", "WARNING Sizes may", "WARNING This exports", "WARNING With any file",
         "The files' check lines", "WARNING Before you", "WARNING Finish", "WARNING Save", "WARNING If a")
def quiet(text): return "\n".join(l for l in text.splitlines() if not l.startswith(NOISE))


def read_stl(path):
    b = Path(path).read_bytes(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
    return a["v"].astype(np.float64)


def refine(tris, cuts):
    """Adds points where the mesh crosses evenly spaced planes: cuts = [["y", 2.5], ...], an axis and the spacing. The mesh stays closed."""
    v, i = np.unique(np.round(np.asarray(tris, float).reshape(-1, 3), 4), axis=0, return_inverse=True); f = i.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    for axis, step in cuts:
        k = "xyz".index(axis); lo, hi = v[:, k].min(), v[:, k].max(); n = max(1, int(round((hi - lo) / step)))
        for h in lo + (hi - lo) * (np.arange(1, n) + .0137) / n:
            side = np.where(np.abs(v[:, k] - h) < 2e-3, 0, np.sign(v[:, k] - h)); s = side[f]; cut = (s.min(1) < 0) & (s.max(1) > 0); new = {}; out = [f[~cut]]
            pts = []
            def mid(p, q):
                e = (min(p, q), max(p, q))
                if e not in new: u = (h - v[e[0], k]) / (v[e[1], k] - v[e[0], k]); new[e] = len(v) + len(pts); pts.append(v[e[0]] + u * (v[e[1]] - v[e[0]]))
                return new[e]
            add = []
            for t in f[cut]:
                r = side[t]
                if 0 in r:
                    while r[0] != 0: t, r = np.roll(t, -1), np.roll(r, -1)
                    m = mid(t[1], t[2]); add += [(t[0], t[1], m), (t[0], m, t[2])]
                else:
                    while not (r[0] != r[1] and r[0] != r[2]): t, r = np.roll(t, -1), np.roll(r, -1)
                    a, b = mid(t[0], t[1]), mid(t[0], t[2]); add += [(t[0], a, b), (a, t[1], t[2]), (a, t[2], b)]
            if add: f = np.vstack([out[0], np.array(add)]); v = np.vstack([v, np.array(pts)])
    return v[f]


def write_stl(path, tris):
    t = np.asarray(tris, np.float32); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
    a = np.zeros(len(t), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])); a["n"] = n; a["v"] = t
    Path(path).write_bytes(b"fidget".ljust(80, b"\0") + struct.pack("<I", len(t)) + a.tobytes())


def fit(p, q):
    """Rigid transform that takes points p to q, and its worst error."""
    a, b = p.mean(0), q.mean(0); U, _, Vt = np.linalg.svd((p - a).T @ (q - b))
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); R = Vt.T @ D @ U.T
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = b - R @ a
    return M, float(np.abs((p @ R.T + M[:3, 3]) - q).max())


# ---------------------------------------------------------------- a toy
class Toy:
    def __init__(self, path):
        self.dir = Path(path).resolve(); self.project = self.dir / "project"; self.out = self.dir / "out"
        self.out.mkdir(exist_ok=True); self.name = self.dir.name
        self.meta = json.loads((self.dir / "toy.json").read_text()) if (self.dir / "toy.json").exists() else {}
        self._bodies = None

    def source_hash(self):
        h = hashlib.sha1()
        for f in sorted(self.project.glob("*.part.txt")) + sorted(self.project.glob("*.asm.txt")) + sorted(self.project.glob("*.stl.txt")): h.update(f.name.encode() + f.read_bytes())
        return h.hexdigest()[:16]

    def file_text(self, name): return (self.project / (name + ".txt")).read_text()

    def body_file(self, body):
        """The .part file behind a body such as `planets[0]` or `cage.pin`."""
        f = "main.asm"
        for step in body.split("."):
            m = re.search(r"^\s*use\s+%s\s*=\s*(?:part|assembly)\(\s*\"([^\"]+)\"" % re.escape(re.sub(r"\[\d+\]", "", step)), self.file_text(f), re.M)
            if not m: return None
            f = m.group(1)
        return f

    def bodies(self):
        """{name: {file, color, tris (own axes), n}} in the export's order."""
        if self._bodies: return self._bodies
        cache = self.out / ".mesh"; cache.mkdir(exist_ok=True); tag = self.source_hash(); mark = cache / "tag"
        if not mark.exists() or mark.read_text() != tag:
            for f in cache.iterdir(): f.unlink()
        text = cad(self.project, "--places")
        names = re.findall(r"^main\.asm#(\S+) \(", text, re.M)
        if not names: sys.exit("The CAD didn't build:\n" + quiet(text))
        first = {}
        for n in names: first.setdefault(re.sub(r"\[\d+\]", "", n), n)          # copies share one mesh
        def one(n):
            f = cache / (re.sub(r"\W", "_", n) + ".stl")
            if not f.exists(): 
                t = cad(self.project, "--stl", f, "--body", n)
                if not f.exists(): sys.exit("No mesh for %s:\n%s" % (n, quiet(t)))
            return read_stl(f)
        with ThreadPoolExecutor(4) as ex: got = dict(zip(first.values(), ex.map(one, first.values()))); meshes = [got[first[re.sub(r"\[\d+\]", "", n)]] for n in names]
        mark.write_text(tag); self._bodies = {}
        fine = self.meta.get("refine", {})                                            # a flexing part needs points all along its flat faces, or it can't bend smoothly
        for n, tr in zip(names, meshes):
            size = fine.get(re.sub(r"\[\d+\]", "", n)); tr = refine(tr, size) if size else tr
            pf = self.body_file(n); src = self.file_text(pf) if pf else ""
            c = re.search(r'^\s*color\s+"(#[0-9a-fA-F]{6})"', src, re.M); m = re.search(r'^\s*material\s+"([^"]+)"', src, re.M)
            self._bodies[n] = dict(file=pf, color=c.group(1) if c else "#b8bcc2", material=m.group(1) if m else "", tris=tr, n=len(tr))
        return self._bodies

    def rest(self):
        """Resting transforms as the kernel lists them, for toys whose whole motion comes from place()."""
        out = {}; V = lambda t: np.array([float(x) for x in t.split(",")])
        for n, o, x, y, z in re.findall(r"^main\.asm#(\S+) \(.*?\): origin \[([^\]]+)\] mm, x \[([^\]]+)\], y \[([^\]]+)\], z \[([^\]]+)\]", cad(self.project, "--places"), re.M):
            M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = V(x), V(y), V(z), V(o); out[n] = M
        if set(out) != set(self.bodies()): raise RuntimeError("resting places missing for %s" % (set(self.bodies()) - set(out)))
        return out

    def solve(self, joints):
        """World transforms of all bodies with the joints at these values, from the kernel's own solution."""
        b = self.bodies(); key = ",".join("%s=%.4f" % (k, v) for k, v in sorted(joints.items()))
        cache = self.out / ".pose"; cache.mkdir(exist_ok=True)
        f = cache / (hashlib.sha1((self.source_hash() + key).encode()).hexdigest()[:20] + ".npy")
        if f.exists(): return dict(zip(b, np.load(f)))
        with tempfile.TemporaryDirectory() as d:
            s = Path(d) / "a.stl"; args = ["--stl", s] + (["--pose", key] if key else [])
            text = cad(self.project, *args)
            if not s.exists(): raise RuntimeError("The kernel couldn't solve %s:\n%s" % (key, quiet(text)))
            if re.search(r"doesn't close|past its limit|no joint|ERROR", text): 
                bad = [l for l in text.splitlines() if re.search(r"doesn't close|past its limit|no joint|ERROR", l)]
                raise RuntimeError("At %s: %s" % (key, "; ".join(bad)))
            tris = read_stl(s)
        if len(tris) != sum(v["n"] for v in b.values()): raise RuntimeError("Export has %d triangles, bodies have %d" % (len(tris), sum(v["n"] for v in b.values())))
        i, out = 0, []
        for n, v in b.items():
            M, err = fit(v["tris"].reshape(-1, 3), tris[i:i + v["n"]].reshape(-1, 3)); i += v["n"]
            if err > 0.02: raise RuntimeError("%s changes shape with the pose (%.3f mm); only rigid bodies can be solved" % (n, err))
            out.append(M)
        np.save(f, np.array(out)); return dict(zip(b, out))

    # ---- fast path: for open chains, find each joint's own screw from a few kernel solutions,
    # compose them, and check the result against the kernel at three poses of the real timeline.
    def chain(self):
        """[(joint, parent body, child body, driver, ratio, slides)] or None if only the kernel can solve it."""
        text = re.sub(r"//.*", "", self.file_text("main.asm")); B = list(self.bodies())
        if re.search(r"^\s*close\b|\bfree:\s*true|=\s*(ball|planar|parallel|cylindrical|pin_slot|rides)\(|use\s+\w+\s*=\s*assembly", text, re.M): return None
        out = []
        for m in re.finditer(r"^\s*joint\s+(\w+)\s*=\s*(\w+)\(\s*(\w+)(\[\d+\])?(?:\.\w+(?:\[\d+\])?)?\s*,\s*(\w+)(\[\d+\])?\.\w+(.*?)\)\s*$", text, re.M | re.S):
            j, kind, pa, pi, ch, ci, rest = m.groups()
            if kind not in ("fixed", "revolute", "prismatic"): return None
            d = re.search(r"follows:\s*(\w+)", rest); r = re.search(r"ratio:\s*([^,)]+)", rest); u = re.search(r"per_turn:", rest)
            kids = [b for b in B if b == ch + (ci or "") or (not ci and re.fullmatch(re.escape(ch) + r"\[\d+\]", b))]; pas = [b for b in B if b == pa + (pi or "") or (not pi and re.fullmatch(re.escape(pa) + r"\[\d+\]", b))]
            if not kids: return None
            for i, k in enumerate(kids): out.append((j, (pas[i] if len(pas) == len(kids) else pas[0]) if pas else None, k, d.group(1) if d else j, kind))
        return out if len({c[2] for c in out}) == len(out) else None

    def solve_all(self, J):
        """Solutions for a list of joint dicts."""
        par = lambda X: list(ThreadPoolExecutor(5).map(self.solve, X)); ch = self.chain() if len(J) > 12 else None
        if not ch: return par(J)
        drivers = sorted({k for j in J for k in j}); mid = J[0]; known = {c[3] for c in ch}
        if not set(drivers) <= known: return par(J)
        step = {}
        for d in drivers:
            v = [j.get(d, 0) for j in J]; lo, hi = min(v), max(v); q = mid.get(d, 0); s = min(20.0, max(hi - lo, 1e-6) / 2)
            step[d] = s if q + s <= hi + 1e-9 else -s
        probes = [mid] + [{**mid, d: mid.get(d, 0) + step[d]} for d in drivers]
        n = len(J); test = [J[n // 5], J[n // 2], J[(4 * n) // 5]]; got = par(probes + test); P0, PD, PT = got[0], got[1:1 + len(drivers)], got[1 + len(drivers):]
        order, left = [], list(ch); placed = {b for b in P0} - {c[2] for c in ch}
        while left:
            go = [c for c in left if c[1] is None or c[1] in placed]
            if not go: return par(J)
            order += go; placed |= {c[2] for c in go}; left = [c for c in left if c not in go]
        inv = np.linalg.inv; screws = {}
        for j, pa, k, d, kind in order:
            r0 = P0[k] if pa is None else inv(P0[pa]) @ P0[k]; screws[k] = (r0, None)
            if kind != "fixed" and d in drivers:
                Q = PD[drivers.index(d)]; r1 = Q[k] if pa is None else inv(Q[pa]) @ Q[k]; D = r1 @ inv(r0); w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / 2; sn = np.linalg.norm(w); an = math.atan2(sn, (np.trace(D[:3, :3]) - 1) / 2)
                if an < 1e-6: screws[k] = (r0, (None, D[:3, 3] / step[d], d))
                else:
                    ax = w / sn; I = np.eye(3) - D[:3, :3]; p = np.linalg.lstsq(np.vstack([I, ax]), np.append(D[:3, 3] - ax * (ax @ D[:3, 3]), 0), rcond=None)[0]; screws[k] = (r0, (ax, p, math.degrees(an) / step[d], (ax @ D[:3, 3]) / step[d], d))
        def fast(q):
            T = {b: P0[b] for b in P0}
            for j, pa, k, d, kind in order:
                r0, s = screws[k]
                if s is None: r = r0
                else:
                    u = q.get(s[-1], 0) - mid.get(s[-1], 0)
                    if s[0] is None: r = r0.copy(); r[:3, 3] += s[1] * u
                    else: M = rot(s[0], s[2] * u, s[1]); M[:3, 3] += s[0] * s[3] * u; r = M @ r0
                T[k] = r if pa is None else T[pa] @ r
            return T
        for q, t in zip(test, PT):
            f = fast(q)
            if any(np.abs((f[b] - t[b])[:3, 3]).max() > .01 or np.abs((f[b] - t[b])[:3, :3]).max() > 4e-4 for b in t): return par(J)
        self.fast = True; return [fast(q) for q in J]

    def motion(self):
        spec = importlib.util.spec_from_file_location("motion_" + re.sub(r"\W", "_", self.name), self.dir / "motion.py")
        m = importlib.util.module_from_spec(spec); sys.path.insert(0, str(HERE)); sys.path.insert(0, str(self.dir)); spec.loader.exec_module(m); return m

    def frames(self, fps):
        """[(t, {body: 4x4}, module)] for the whole loop. Kernel first, then place() and root() overrides."""
        m = self.motion(); T = float(m.SECONDS); n = max(2, int(round(T * fps))); ts = [T * i / n for i in range(n + 1)]
        J = [dict(m.joints(t)) if hasattr(m, "joints") else {} for t in ts]
        P = self.solve_all(J) if hasattr(m, "joints") else [self.rest()] * len(ts)
        out = []
        for t, p in zip(ts, P):
            p = dict(p)
            if hasattr(m, "place"):
                for k, M in (m.place(t) or {}).items():
                    if k not in p: raise RuntimeError("place() names an unknown body: " + k)
                    p[k] = np.array(M, float)
            if hasattr(m, "root"): R = np.array(m.root(t), float); p = {k: R @ M for k, M in p.items()}
            out.append((t, p))
        return m, out
