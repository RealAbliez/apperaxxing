#!/usr/bin/env python3
"""Writes the catalogue section of fidgets/README.md, and one contact sheet a family:  python3 kit/catalogue.py [--sheets OUT_DIR]"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent.parent; A, B = "<!-- catalogue starts -->", "<!-- catalogue ends -->"
def toys():
    for d in sorted((HERE / "toys").iterdir()):
        if (d / "toy.json").exists(): yield d, json.loads((d / "toy.json").read_text()), json.loads((d / "out/report.json").read_text()) if (d / "out/report.json").exists() else {}
def readme():
    out, fam = [], None
    for d, t, r in toys():
        if t["family"] != fam: fam = t["family"]; out += ["", "### " + fam, "", "| | Toy | Mechanism | What your hand does | Noise | Hands | Plastic |", "|---|---|---|---|---|---|---|"]
        out.append("| ![%s](toys/%s/out/poster.jpg) | **[%s](toys/%s/)**<br>%s | %s | %s | %s | %s | %s |" % (t["name"], d.name, t["name"], d.name, t["tagline"], t["mechanism"], t["gesture"], t["noise"], t["hands"], "%.0f g" % r["filament_g"] if r.get("filament_g") else ""))
    p = HERE / "README.md"; s = p.read_text(); i, j = s.index(A) + len(A), s.index(B); p.write_text(s[:i] + "\n" + "\n".join(out).strip() + "\n" + s[j:])
def sheets(to):
    Path(to).mkdir(parents=True, exist_ok=True); fams = {}
    for d, t, _ in toys(): fams.setdefault(t["family"], []).append((d, t))
    for f, ts in fams.items():
        n = min(5, len(ts)); S = 380; im = Image.new("RGB", (n * S, -(-len(ts) // n) * (S + 30)), "#efece6"); g = ImageDraw.Draw(im)
        for i, (d, t) in enumerate(ts):
            x, y = i % n * S, i // n * (S + 30)
            if (d / "out/poster.jpg").exists(): im.paste(Image.open(d / "out/poster.jpg").resize((S, S)), (x, y))
            g.text((x + 12, y + S + 4), "%d %s: %s" % (t["id"], t["name"], t["mechanism"][:44]), fill="#333")
        q = Path(to) / (f.split()[0].lower() + ".png"); im.save(q); print(q)
if __name__ == "__main__": sheets(sys.argv[2]) if sys.argv[1:2] == ["--sheets"] else readme()
