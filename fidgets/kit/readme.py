#!/usr/bin/env python3
"""Writes fidgets/README.md from the toys' own records:  python3 kit/readme.py GALLERY_URL CAD_URL"""
import json, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent; GAL, CAD = (sys.argv + ["", ""])[1:3]
def n(v): return next((float(x) for x in ([v.get("metric")] + list(v.values())) if isinstance(x, (int, float)) and not isinstance(x, bool)), None) if isinstance(v, dict) else v
T = []
for d in sorted((HERE / "toys").iterdir()): T.append((d, *[json.loads((d / f).read_text()) for f in ("toy.json", "optimum.json", "out/report.json")]))
ok = sum(r["pass"] for *_, r in T); L = ["# Fifty fidget toys", "", "Fifty printable fidget toys, each built on a different mechanism, with CAD, an animated 3D model, a short film and print files for every one."]
if GAL: L += ["", "- [See all fifty moving](%s)" % GAL, "- [Open the CAD collection](%s) (private until its owner shares it)" % CAD]
L += ["", "**Nothing here has been printed or tried by people yet.** All %d toys pass the computer checks below. Those are calculations, so read them as estimates. Have someone qualified check a design before anyone relies on it, above all for a child. Small parts can choke a child under three." % ok, "",
"## What's in each toy's folder", "", "| File | What it is |", "| --- | --- |", "| `project/` | The CAD, in Partdown (plain text). Sizes are named at the top of each part |", "| `out/model.glb` | The 3D model with its animation. Opens in Blender, Windows 3D Viewer and most web viewers |", "| `out/film.mp4` | The same animation as a film |", "| `out/print/` | STL files laid the way up they print, and a 3MF plate with everything arranged on one bed (one plate for each plastic) |", "| `toy.json` | How to use it, how to put it together, materials |", "| `optimize.py`, `optimum.json` | The search that chose its sizes, and what it found |", "| `out/report.json` | Results of every check |", ""]
fam = {}
for x in T: fam.setdefault(x[1]["family"], []).append(x)
f = lambda v: "%.3g" % v if abs(v) < 1000 else "%.0f" % v
L += ["## The toys", "", "“Best” is what the search found for the number that matters most to that toy. “Before” is the same number for ordinary proportions.", ""]
for k, xs in fam.items():
    L += ["### " + k, "", "| | Toy | What it does | What was optimised | Best | Before | Size, mm |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for d, t, o, r in xs:
        b, c = n(o.get("best")), n(o.get("baseline")); u = o.get("unit") or ""
        L.append("| <img src=\"toys/%s/out/still.webp\" width=\"110\" alt=\"\"> | **%d. %s**<br>[film](toys/%s/out/film.mp4) · [files](toys/%s) | %s | %s | %s | %s | %s |" % (d.name, t["id"], t["name"], d.name, d.name, t["tagline"], re.sub(r", [^, ]{1,5}( mm)?$", "", o.get("objective", "").split("(")[0].strip().rstrip(".")), f(b) + " " + u if b is not None else "", f(c) + " " + u if c is not None else "", " × ".join("%.0f" % v for v in r.get("size_mm") or [])))
    L.append("")
L += ["## Printing", "", "- **Printer:** any filament printer with a 0.4 mm nozzle and a bed of about 200 mm. Use 0.2 mm layers unless the toy's notes say otherwise.", "- **Plastic:** PETG for most. It survives clips and springs that PLA would crack. Five toys use soft TPU 95A for some or all of their parts. `toy.json` says which.",
"- **Way up:** leave the STL files as they are. They're already turned to print with little or no support.", "- **Fits:** moving parts have roughly 0.2 to 0.5 mm of air. Print one toy first. If its parts stick, run your slicer's first-layer (elephant's foot) and flow calibration before changing the CAD.", "- **Clips:** press them home once and slowly. They're worked out for a single assembly, not for being taken apart again and again.", "- **Before use:** move every part through its whole range, pull on anything that clips, and bin it if something cracks, pinches or comes loose.", "",
"## How they were checked", "", "Every toy had to pass all of these:", "", "- walls at least 0.8 mm thick, except listed springs and, on toys 2, 13, 19, 24, 30, 31, 36 and 45, thin spots at tooth tips, peg tips and tapering edges. The checker flags those and I accepted them, so look at them first on a test print", "- no two parts passing through each other at any sampled moment of the animation, beyond 0.1 mm or so where they touch", "- no part able to slide out in any of 26 directions, unless a clip holds it", "- bending strain within the plastic's limit (2.5 % for PETG, 25 % for TPU)", "- a way up that prints with little support", "- at most 110 mm long", "- an animation that loops cleanly", "", "Not checked: wear, drops, how a real printer's surface feels, sound, and whether anyone likes them.", "",
"## Do fidget toys help with ADHD?", "", "The evidence is thin, and none of it is about these toys.", "", "- Adults with ADHD fidgeted more on trials they got right, in a [study of 70 people](https://pubmed.ncbi.nlm.nih.gov/39011341/). It had no control group, so it doesn't show that fidgeting was the cause.", "- [Fidget spinners went with poorer attention](https://pubmed.ncbi.nlm.nih.gov/29676193/) in young children with ADHD.", "", "So these are designed to be used by feel, without looking, and to stay quiet. They aren't a treatment.", "",
"## Rebuilding", "", "The scripts in `kit/` made everything here. `kit/designs/` writes each toy's CAD, `kit/try.sh -f 12` rebuilds toy 12 with its film and print files, and `kit/fk.py check` runs the checks. They need the 3D Builds command-line tool as `cad` on your path, plus Python with numpy, trimesh and manifold3d, and Node with Playwright.", ""]
(HERE / "README.md").write_text("\n".join(L)); print(ok, "of", len(T), "pass"); print([(t["id"]) for d, t, o, r in T if not r["pass"]])
