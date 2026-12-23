#!/usr/bin/env python3
"""Collects the finished toys into gallery/site/, ready to publish:  python3 kit/gallery.py [TOYS_DIR] [SITE_DIR]"""
import json, shutil, sys, zipfile
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent; TOYS = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "toys"; SITE = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "gallery/site"
# Three grounds a family; each toy gets the one its own colours stand out from most, and never the same twice running.
FIELDS = {"Spin & roll": ["#a7dbd1", "#17544e", "#f3c9ae"], "Click & snap": ["#b4c7ff", "#ffe08a", "#2b3f8f"], "Pulse & mesh": ["#cfe6bd", "#1f5a3d", "#ffd2ad"],
          "Slide & trace": ["#4c3796", "#d9ccfa", "#e4f08c"], "Squeeze & flex": ["#ffd3e4", "#8c2f61", "#ffe6c2"], "Fold & link": ["#c5dbf1", "#23486e", "#fbe3a6"]}
def lab(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = np.cbrt(np.array([[.4122, .5363, .0515], [.2119, .6807, .1074], [.0883, .2817, .6300]]) @ c); return np.array([[.2105, .7936, -.0041], [1.978, -2.4286, .4506], [.0259, .7828, -.8087]]) @ m
def ink(h): return "#ffffff" if lab(h)[0] < .62 else "#1d1729"
def num(v): return next((float(x) for x in ([v.get("metric")] + list(v.values())) if isinstance(x, (int, float)) and not isinstance(x, bool)), None) if isinstance(v, dict) else v if isinstance(v, (int, float)) else None
def main():
    shutil.rmtree(SITE, ignore_errors=True); (SITE / "glb").mkdir(parents=True); (SITE / "poster").mkdir(); rows, last = [], None
    for d in sorted(TOYS.iterdir()):
        need = [d / "toy.json", d / "out/model.glb", d / "out/still.webp", d / "out/report.json", d / "optimum.json"]
        if not all(x.exists() for x in need): print("skipped", d.name, [x.name for x in need if not x.exists()]); continue
        t, _, _, r, o = [json.loads(x.read_text()) if x.suffix == ".json" else None for x in need]; an = r.get("animation", {}); a = json.loads((d / "out/anim.json").read_text()); cols = {b["color"] for b in a["bodies"].values()}
        far = {f: min(np.linalg.norm((lab(f) - lab(c)) * [1, 1.6, 1.6]) for c in cols) for f in FIELDS[t["family"]]}; field = max(far, key=lambda f: far[f] - (.2 if f == last else 0)); last = field
        row = {k: t.get(k) for k in "id slug name family tagline mechanism gesture how feel noise hands eyes_free best_for why_optimal assembly in_place materials xray explode camera".split()}
        row.update(field=field, field_ink=ink(field), size_mm=r.get("size_mm"), filament_g=r.get("filament_g"), bodies=len(a["bodies"]), seconds=a["seconds"])
        b, c = o.get("best"), o.get("baseline"); row["optimum"] = dict(objective=o.get("objective", "").split("(")[0].strip().rstrip("."), unit=o.get("unit"), better=o.get("better"), candidates=o.get("candidates"), feasible=o.get("feasible"), best=num(b), baseline=num(c), baseline_what=(c or {}).get("what") if isinstance(c, dict) else None, limits=o.get("limits"))
        (SITE / "print").mkdir(exist_ok=True); z = SITE / "print" / ("%02d.zip" % t["id"]); made = sorted(p for p in (d / "out/print").iterdir() if p.suffix in (".stl", ".3mf"))
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as f:
            for x in made: f.write(x, "%s/%s" % (t["slug"], x.name))
            f.writestr("%s/README.txt" % t["slug"], "%s\n\n%s\n\nPutting it together\n%s\n\nPlastic: %s\nThe STL files are already the right way up. _x2 in a name means print two.\n\nThis design has not been printed or tested yet. Have someone qualified check it before anyone relies on it, above all for a child. Small parts can choke a child under three.\n" % (t["name"], t["how"], t.get("assembly") or "Nothing to put together.", ", ".join(t["materials"])))
        fs = [dict(label="STL and 3MF files", name="%s.zip" % t["slug"], path="print/%02d.zip" % t["id"], n=len(made))]
        row["files"] = fs; rows.append(row); shutil.copy(d / "out/model.glb", SITE / "glb" / ("%02d.glb" % t["id"])); shutil.copy(d / "out/still.webp", SITE / "poster" / ("%02d.webp" % t["id"]))
    (SITE / "toys.json").write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in rows) + "\n]\n")
    for f in ("index.html", "app.js"): shutil.copy(HERE / "gallery" / f, SITE / f)
    shutil.copy(HERE / "kit/look.js", SITE / "look.js"); print(len(rows), "toys,", round(sum(x.stat().st_size for x in SITE.rglob("*") if x.is_file()) / 1e6, 1), "MB")
if __name__ == "__main__": main()
