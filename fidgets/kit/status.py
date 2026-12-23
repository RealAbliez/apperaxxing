#!/usr/bin/env python3
"""Where each toy stands, from the files alone:  python3 kit/status.py [--todo]   (--wave all|5,11 OUT.js writes the workflow script for those unfinished toys)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; cat = json.loads((HERE / "catalog.json").read_text()); cat = cat if isinstance(cat, list) else cat["toys"]; todo, n = [], {}
for t in cat:
    d = HERE / "toys" / t["dir"]; J = lambda f: json.loads((d / f).read_text()) if (d / f).exists() else {}
    try: r, v = J("out/report.json"), J("review.json")
    except ValueError: r, v = {}, {}
    s = "reviewed" if v.get("verdict") == "ship" and r.get("pass") else "rework" if v else "designed" if r.get("pass") else "started" if d.exists() else "waiting"
    n[s] = n.get(s, 0) + 1
    if s != "reviewed": todo.append(dict({k: t[k] for k in "id dir slug name family mechanism palette hands gesture brief objective".split()}, stage=s))
    if "--wave" not in sys.argv: print("%2d %-16s %-9s %s" % (t["id"], t["name"], s, json.dumps(v.get("scores")) if v else "; ".join(r.get("fails", []))[:110]))
if "--wave" in sys.argv:
    i = sys.argv.index("--wave"); want = sys.argv[i + 1]; todo = [t for t in todo if want == "all" or str(t["id"]) in want.split(",")]; todo.sort(key=lambda t: "designed rework started waiting".split().index(t["stage"]))
    Path(sys.argv[i + 2]).write_text((HERE / "kit/workflow/fidget-toys.js").read_text().replace("[/*TOYS*/]", json.dumps(todo, ensure_ascii=False))); print(len(todo), "toys:", ", ".join("%s (%s)" % (t["name"], t["stage"]) for t in todo))
else: print(n)
