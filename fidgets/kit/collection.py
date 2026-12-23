#!/usr/bin/env python3
"""Merges the toys' CAD into one flat project, laid out in rows by family:  python3 kit/collection.py OUT_DIR [IDS...]"""
import base64, hashlib, json, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
def squeeze(text):
    """ASCII STL to the same triangles as binary in base64: a quarter of the size."""
    t = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", text), np.float32).reshape(-1, 9); n = np.cross(t[:, 3:6] - t[:, :3], t[:, 6:] - t[:, :3]); n = (n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]).astype(np.float32)
    a = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", 9), ("z", "<u2")]); a["n"], a["v"] = n, t; return base64.b64encode(b"\0" * 80 + struct.pack("<I", len(t)) + a.tobytes()).decode()
def anchor(d):
    """The toy's first part and where it rests, so the whole toy can be placed by it."""
    keep = d / "out/anchor.json"; s = (d / "project/main.asm.txt").read_text(); tag = hashlib.sha1(s.encode()).hexdigest()
    if keep.exists() and json.loads(keep.read_text())[0] == tag and len(json.loads(keep.read_text())) == 4: _, n, v, b = json.loads(keep.read_text()); return n, np.array(v), b
    m = re.search(r'use (\w+) = \w+\("[^"]+"(, copies: \d+)?', s); n = m[1] + ("[0]" if m[2] else "")
    text = subprocess.run(["cad", str(d / "project"), "--places"], capture_output=True, text=True).stdout
    g = re.search(r"^main\.asm#%s(?:\.\S+)? \(.*?\): origin \[([^\]]+)\] mm, x \[([^\]]+)\], y \[([^\]]+)\], z \[([^\]]+)\]" % re.escape(n), text, re.M); v = [[float(v) for v in g[i].split(",")] for i in (1, 2, 4)]; stl = d / "out/anchor.stl"; subprocess.run(["cad", str(d / "project"), "--stl", str(stl)], capture_output=True); raw = np.fromfile(stl, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("z", "<u2")], offset=84)["v"].reshape(-1, 3); stl.unlink()
    b = [float(f(raw[:, k])) for k in range(3) for f in (np.min, np.max)]; keep.write_text(json.dumps([tag, n, v, b])); return n, np.array(v), b
def main():
    out = Path(sys.argv[1]); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); ids = set(map(int, sys.argv[2:])); rows = {}; bodies = 0
    for d in sorted((HERE / "toys").iterdir()):
        t = json.loads((d / "toy.json").read_text()); k = "t%02d_" % t["id"]
        if ids and t["id"] not in ids: continue
        for f in (d / "project").glob("*.txt"):
            if not re.search(r"\.(part|asm|stl)\.txt$", f.name): continue
            s = f.read_text()
            if f.name.endswith(".stl.txt"): (out / (k + f.name)).write_text(squeeze(s)); continue
            s = re.sub(r'(part|assembly|import)\("([\w.]+)"', lambda m: '%s("%s%s"' % (m[1], k, m[2]), s)
            if f.name.endswith(".part.txt") and not re.search(r"^\s*frame home\b", s, re.M): i = s.rindex("}"); s = s[:i].rstrip() + "\n  frame home = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n"
            (out / (k + f.name if f.name != "main.asm.txt" else k[:-1] + "_%s.asm.txt" % t["slug"])).write_text(s)
        a = json.loads((d / "out/anim.json").read_text()); r = json.loads((d / "out/report.json").read_text()); bodies += len(a["bodies"]); rows.setdefault(t["family"], []).append((dict(t, dir=d), k[:-1] + "_" + t["slug"], r.get("size_mm") or [80, 80, 30]))
    L = ["partdown 2", '// Fifty fidget toys, one row for each family.', 'assembly "Fidget toy collection" {']; y = 0.0; P = []
    for fam, ts in rows.items():
        L.append("  // " + fam); depth = max(s[1] for _, _, s in ts) + 16; x = 0.0; y -= depth / 2
        for t, name, s in ts:
            x += s[0] / 2; P.append((t, name, x, y)); L.append('  use %s = assembly("%s.asm")' % (name, name)); x += s[0] / 2 + 14
        y -= depth / 2
    with ThreadPoolExecutor(3) as ex: A = list(ex.map(lambda p: anchor(p[0]["dir"]), P))
    for (t, name, x, y), (n, (o, ax, az), _) in zip(P, A): L += ["  frame at_%s = place(origin: [%.4f, %.4f, %.4f], z: [%.7f, %.7f, %.7f], x: [%.7f, %.7f, %.7f])" % (name, x + o[0], y + o[1], o[2], *az, *ax), "  joint seat_%s = fixed(at_%s, %s.%s.home, same_way: true)" % (name, name, name, n)]
    main = "\n".join(L + ["}", ""]); (out / "main.asm.txt").write_text(main)
    box = {p[1]: a[2] for p, a in zip(P, A)}                        # then stand each toy on the floor, centred on its own spot
    for (_, n, x, y), a in zip(P, A): b = box[n]; box[n] = [b[0] + x, b[1] + x, b[2] + y, b[3] + y, b[4], b[5]]
    print(len(box), "measured"); rows2 = {}
    for t, name, x, y in P: rows2.setdefault(t["family"], []).append((t, name, x, y))
    y = 0.0
    for fam, ts in rows2.items():
        depth = max(box[n][3] - box[n][2] for _, n, *_ in ts) + 16; x = 0.0; y -= depth / 2
        for _, n, ox, oy in ts:
            b = box[n]; dx, dy, dz = x - b[0], y - (b[2] + b[3]) / 2, -b[4]; x += b[1] - b[0] + 14
            main = re.sub(r"(frame at_%s = place\(origin: \[)([^\]]+)" % n, lambda q: q[1] + "%.4f, %.4f, %.4f" % tuple(np.array([float(v) for v in q[2].split(",")]) + [dx, dy, dz]), main)
        y -= depth / 2
    (out / "main.asm.txt").write_text(main)
    (out / "design.json").write_text(json.dumps({"v": 1, "createdOnFiles": {"v": 1, "at": "2026-12-23T18:20:00Z"}, "title": "Fidget toy collection", "units": "metric", "couldInjure": True, "suggest": [{"title": "Build it", "about": "Print and assemble one toy"}, {"title": "Stress test", "about": "Do the clips survive being pressed in?"}]}))
    print(len(P), "toys", bodies, "bodies", len(list(out.iterdir())), "files", round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), "MB")
main()
