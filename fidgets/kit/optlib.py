"""Grid search shared by the toys' optimize.py files. Writes optimum.json and copies the winner into the CAD."""
import itertools, json, re, sys
from pathlib import Path
import numpy as np


def sync(here, out):
    """Copies the chosen numbers into the CAD's param lines."""
    for v in out["variables"]:
        f, p = v["param"].split(":"); f = Path(here) / "project" / (f + ".txt")
        if f.exists(): f.write_text(re.sub(r"^(\s*param\s+%s\b[^=]*=\s*)[-\d.]+" % p, lambda m: m.group(1) + "%g" % v["chosen"], f.read_text(), flags=re.M))


def search(here, objective, unit, better, model, vars, score, constraints, baseline, limits):
    """vars: {param: (label, file.part, low, high, step, unit)}. score(v) -> (metric, feasible, extras).
    baseline: {"what": ..., param: value, ...}."""
    here = Path(here).resolve().parent; names = list(vars); axes = [np.round(np.arange(v[2], v[3] + v[4] / 2, v[4]), 6) for v in vars.values()]; n = ok = 0; best = None; sign = 1 if better == "higher" else -1
    for c in itertools.product(*axes):
        v = dict(zip(names, map(float, c))); m, good, extra = score(v); n += 1
        if good:
            ok += 1
            if best is None or sign * m > sign * best[0]: best = (m, v, extra)
    if best is None: sys.exit("Nothing met every limit")
    b = {k: x for k, x in baseline.items() if k != "what"}; bm, bok, be = score(b); r = lambda x: round(float(x), 3)
    edge = [k for k in names if best[1][k] in (axes[names.index(k)][0], axes[names.index(k)][-1])]
    out = dict(objective=objective, model=model, variables=[dict(name=vars[k][0], param="%s:%s" % (vars[k][1], k), range=[vars[k][2], vars[k][3]], chosen=best[1][k], unit=vars[k][5]) for k in names], constraints=constraints, candidates=n, feasible=ok, unit=unit, better=better,
               best=dict(metric=r(best[0]), **{k: r(x) for k, x in best[2].items()}), baseline=dict(what=baseline["what"], metric=r(bm), met_every_limit=bool(bok), **{k: r(x) for k, x in b.items()}), limits=limits)
    if edge: out["at_range_edge"] = edge
    (here / "optimum.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    sync(here, out)
    print(here.name, "best %.4g %s vs %.4g" % (best[0], unit, bm), best[1], {k: r(x) for k, x in best[2].items()}, "%d of %d feasible" % (ok, n), "EDGE %s" % edge if edge else "")
