#!/usr/bin/env python3
"""Stillwave: which crossed leaves rock 18 degrees each way at a light touch and tire the slowest?

Both leaves are solved as geometrically exact planar beams (large rotation, bending plus stretch), clamped to a
fixed base and to a rigid pad, with the thumb's force on the pad. Every candidate is solved in one batch.
Plane of the paper: x right, z up, origin where the leaves cross. Positive turn = left side of the pad goes down.
"""
import json, math
from pathlib import Path
import numpy as np

E = 2000.0            # PETG, N/mm2, in the layer plane
STOP = 18.0           # degrees each way at which the pad's legs land
DEPTH = 20.0          # front to back
GAP_Y, RECESS = 1.0, 1.2          # air between the two leaves where they cross; how far the front leaf sits back
B_WAIST = (DEPTH - GAP_Y - RECESS) / 2     # 8.9: width of each leaf where they cross
B_MAX = DEPTH - RECESS - 1.0               # 17.8: width limit at the roots
ROOT = 0.05           # each face swells by this much from the middle to the roots
SEAT = 3.2            # plastic between the leaf roots and the bottom of the thumb dish
RIM = 2.4             # the dish's ends stand this much above its bottom
REACH = 9.5           # how far off centre the thumb's push lands: the dish is 14.5 to each end, and a thumb is wide
RINGS = 3.0 + 0.9 + 2.6 + 0.5      # cradle wall, inner slit, leg, outer slit: all outside the leaves' circle
BLEND = 10.0          # round between the waist and its flares, seen square to the leaf
LEG_AT, LEG_MID = math.radians(48.0), 3.0 + 0.9 + 1.3     # the legs end this far below level; their middle is this far outside the leaves' circle
SLAM = 40.0           # N: a hard, clumsy press on a pad that already rests on its stop
FLOOR = 3.4           # below the legs' circle
WALL = 6.0            # outer arm
PRINT = dict(tight=+0.10, usual=0.0, loose=-0.05)   # how much thicker or thinner a printed leaf comes out


def width(s, L, s0):
    """Leaf width at distance s from the crossing: a waist, rounded into 45 degree flares to the roots."""
    u = np.abs(s) - s0 + BLEND * math.tan(math.pi / 8); bow = BLEND - np.sqrt(np.maximum(BLEND ** 2 - np.clip(u, 0, BLEND * .70711) ** 2, 0))
    return np.minimum(B_WAIST + np.where(u < BLEND * .70711, bow, np.abs(s) - s0), B_MAX)


def thickness(s, L, t): return t + 2 * ROOT * (2 * s / L) ** 2


def leaf(L, t, s0, x0, z0, psi0, q, n=36, trace=False):
    """Integrate a leaf from its clamped root. q = (nx, nz, m0): force at the pad end, moment at the root."""
    h = L / n; x, z, psi = x0.copy(), z0.copy(), psi0.copy(); nx, nz, m0 = q
    peak = np.zeros_like(x); path = [(x, z, psi)]; bend = []
    def rate(x, z, psi, s):
        b, tt = width(s, L, s0), thickness(s, L, t)
        m = m0 - ((x - x0) * nz - (z - z0) * nx); N = nx * np.cos(psi) + nz * np.sin(psi)
        k, e = m / (E * b * tt ** 3 / 12), N / (E * b * tt); return (1 + e) * np.cos(psi), (1 + e) * np.sin(psi), k, np.abs(k) * tt / 2 + np.abs(e), k
    for i in range(n):
        s = -L / 2 + i * h; a = rate(x, z, psi, s); b = rate(x + a[0] * h / 2, z + a[1] * h / 2, psi + a[2] * h / 2, s + h / 2)
        x, z, psi = x + b[0] * h, z + b[1] * h, psi + b[2] * h; peak = np.maximum(peak, np.maximum(a[3], b[3])); bend.append(b[3])
        if trace: path.append((x, z, psi))
    m_tip = m0 - ((x - x0) * nz - (z - z0) * nx)
    return x, z, psi, m_tip, peak, path, bend


def solve(L, t, al, s0, turn, load, P=0.0, a=0.0, h=0.0, steps=6, trace=False):
    """Pad turned by `turn` (rad). load='thumb': one force square to the pad, `a` left of centre and h up, size found.
    load='couple': a steady vertical weight P resting on the pad at height h, plus whatever couple holds the angle.
    load='stop': the pad's leg stands flat on its landing, and a vertical push P comes down on it; the landing's push is found."""
    L, t, al, s0 = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, float)) for v in (L, t, al, s0))); K = len(L)
    h = np.broadcast_to(np.asarray(h, float), (K,)); a = np.broadcast_to(np.asarray(a, float), (K,))
    R = L / 2; ang = [np.pi / 2 - al, np.pi / 2 + al]          # leaf A leans right going up, leaf B leans left
    u = np.zeros((K, 9))                                      # nA(2) mA, nB(2) mB, pad shift x z, load
    k0 = E * B_WAIST * t ** 3 / 12 / L
    for st in range(1, steps + 1):
        th = turn * st / steps; w = P * st / steps; u[:, 2] += k0 * turn / steps; u[:, 5] += k0 * turn / steps
        c, s = math.cos(th), math.sin(th)
        for it in range(14):
            J = np.zeros((K, 9, 9)); r = np.zeros((K, 9))
            for i in (0, 1):
                x0, z0 = -R * np.cos(ang[i]), -R * np.sin(ang[i]); q = u[:, 3 * i:3 * i + 3].T; tipx, tipz = -x0, -z0
                want = np.array([c * tipx - s * tipz + u[:, 6], s * tipx + c * tipz + u[:, 7], ang[i] + th])
                def end(q):
                    X = leaf(L, t, s0, x0, z0, ang[i], q); m = X[3] + (X[0] - u[:, 6]) * q[1] - (X[1] - u[:, 7]) * q[0]; return np.array([X[0], X[1], X[2], m])
                f = end(q); r[:, 3 * i:3 * i + 3] = (f[:3] - want).T; r[:, 6] -= q[0]; r[:, 7] -= q[1]; r[:, 8] -= f[3]
                for j, d in enumerate((1e-4, 1e-4, 1e-3)):
                    q2 = q.copy(); q2[j] = q2[j] + d; g = (end(q2) - f) / d; J[:, 3 * i:3 * i + 3, 3 * i + j] = g[:3].T; J[:, 8, 3 * i + j] -= g[3]
                J[:, 3 * i, 6] = -1; J[:, 3 * i + 1, 7] = -1; J[:, 6, 3 * i] = -1; J[:, 7, 3 * i + 1] = -1
                J[:, 8, 6] += q[1]; J[:, 8, 7] -= q[0]
            F = u[:, 8]
            if load == "thumb":                               # R(th) (0, -F) at R(th) (-a, h)
                r[:, 6] += s * F; r[:, 7] -= c * F; r[:, 8] += a * F; J[:, 6, 8] = s; J[:, 7, 8] = -c; J[:, 8, 8] = a
            elif load == "stop":                              # push (0, -P) at R(th) (-a, h); landing R(th) (0, F) at R(th) (-xc, -d)
                xc = (R + LEG_MID) * math.cos(LEG_AT); r[:, 7] -= w; r[:, 8] += (a * c + h * s) * w
                r[:, 6] -= s * F; r[:, 7] += c * F; r[:, 8] -= xc * F; J[:, 6, 8] = -s; J[:, 7, 8] = c; J[:, 8, 8] = -xc
            else:                                             # weight (0, -P) at R(th) (0, h), plus a couple F
                r[:, 7] -= w; r[:, 8] += F + s * h * w; J[:, 8, 8] = 1
            sc = np.array([1, 1, 1, 1, 1, 1, 1, 1, .1]); d = np.linalg.solve(J, -r[..., None])[..., 0]; u += d
            if np.nanmax(np.abs(r * sc)) < 1e-7: break
    out = dict(load=u[:, 8], shift=u[:, 6:8].copy(), q=u[:, :6].copy(), resid=np.abs(r).max(1)); pk = []
    paths = []
    for i in (0, 1):
        X = leaf(L, t, s0, -R * np.cos(ang[i]), -R * np.sin(ang[i]), ang[i], u[:, 3 * i:3 * i + 3].T, trace=trace); pk.append(X[4]); paths.append(X[5]); out["bend%d" % i] = X[6]
    out["strain"] = np.maximum(*pk); out["paths"] = paths; return out


def size(L, al):
    dish = L / 2 * np.cos(al) + SEAT; leg = L / 2 + RINGS
    return dish, dish + RIM + leg + FLOOR, 2 * (leg + WALL), dish + REACH ** 2 / 90      # bottom of the dish and thumb's landing above the crossing, height, width


def judge(L, t, al, s0):
    """All figures for arrays of candidates."""
    L, t, al, s0 = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, float)) for v in (L, t, al, s0))); h, tall, wide, land = size(L, al)
    th = math.radians(STOP); r = dict(dish=h, tall=tall, wide=wide)
    for k, d in PRINT.items():
        x = solve(L, t + d, al, s0, th, "thumb", a=REACH, h=land); r["push_" + k] = x["load"]; r["strain_" + k] = 100 * x["strain"]; r["rise_" + k] = x["shift"][:, 1]
    small = math.radians(1.0); k0 = solve(L, t - .05, al, s0, small, "couple", P=0.0, h=h, steps=2)["load"] / small
    k3 = solve(L, t - .05, al, s0, small, "couple", P=2.0, h=h, steps=2)["load"] / small
    r["spring"] = solve(L, t, al, s0, small, "couple", P=0.0, h=h, steps=2)["load"] / small
    r["rest"] = 2.0 * k0 / np.maximum(k0 - k3, 1e-9)            # resting weight at which the thin print stops coming home
    x = solve(L, t - .05, al, s0, th, "stop", P=SLAM, a=REACH, h=land, steps=8); r["slam"] = 100 * x["strain"]; r["sink"] = r["rise_loose"] - x["shift"][:, 1]; r["landing"] = x["load"]
    r["pass_by"] = (s0 + GAP_Y) * np.sin(2 * al) - 2 * L * th / 8 - (t + .1)   # flare of one leaf to the waist of the other at full rock
    r["bridge"] = 2 * s0; return r


LIMITS = [("push_tight", "<=", 4.5, "thumb needs at most 4.5 N at full rock, even if the leaves print 0.1 mm thick"),
          ("push_loose", ">=", 1.0, "and at least 1 N if they print 0.05 mm thin, so it never feels floppy"),
          ("strain_tight", "<=", 0.80, "peak strain at most 0.8 % on a thick print: about 16 MPa, a third of PETG's yield, for long life"),
          ("rest", ">=", 4.0, "comes home to level with up to 4 N of resting thumb on it, on a thin print"),
          ("slam", "<=", 1.5, "peak strain at most 1.5 % when 40 N comes down on a pad that rests on its stop, on a thin print"),
          ("sink", "<=", 0.4, "and that push moves it under 0.4 mm, less than the outer slit"),
          ("rise_tight", "<=", 0.45, "turning point drifts under half the 0.9 mm inner slit, so the legs never rub"),
          ("bridge", "<=", 10.0, "the second leaf bridges at most 10 mm over the first when printed"),
          ("pass_by", ">=", 1.0, "leaves pass each other with 1 mm to spare at full rock"),
          ("tall", "<=", 43.0, "at most 43 mm tall"), ("wide", "<=", 57.0, "and 57 mm wide")]


def ok(r): return np.all([(r[k] <= v + 1e-9) if o == "<=" else (r[k] >= v - 1e-9) for k, o, v, _ in LIMITS], axis=0)


def main():
    g = np.array(np.meshgrid(np.arange(22, 32.1, 1), np.arange(.8, 1.21, .05), np.radians(np.arange(30, 60.1, 2.5)), np.arange(3, 8.1, 1), indexing="ij")).reshape(4, -1)
    r = judge(*g); good = ok(r) & np.isfinite(r["strain_usual"]); score = np.where(good, r["strain_usual"], np.inf); i = int(np.argmin(score))
    # refine round the winner in the steps we can draw
    L0, t0, a0, w0 = g[:, i]; f = np.array(np.meshgrid(L0 + np.arange(-1, 1.01, .5), t0 + np.arange(-.05, .051, .05), a0 + np.radians(np.arange(-3, 3.1, 1)), w0 + np.arange(-1, 1.01, .5), indexing="ij")).reshape(4, -1); f = f[:, f[1] > .799]
    q = judge(*f); fine = ok(q); s2 = np.where(fine, q["strain_usual"], np.inf); j = int(np.argmin(s2)); L, t, al, s0 = f[:, j]; b = {k: float(v[j]) for k, v in q.items()}
    base = {k: float(v[0]) for k, v in judge(24, 1.2, math.radians(45), 40).items()}
    print("grid %d, feasible %d; refined %d, feasible %d" % (g.shape[1], good.sum(), f.shape[1], fine.sum()))
    print("best L %.1f  t %.2f  half angle %.1f  waist half %.1f" % (L, t, math.degrees(al), s0)); print({k: round(v, 3) for k, v in b.items()}); print("baseline", {k: round(v, 3) for k, v in base.items()})
    for k, o, v, _ in LIMITS:       # which limits hold it
        rest = np.all([(q[n] <= w + 1e-9) if p == "<=" else (q[n] >= w - 1e-9) for n, p, w, _ in LIMITS if n != k], axis=0); m = np.where(rest, q["strain_usual"], np.inf).min()
        if m < b["strain_usual"] - 1e-4: print("  held by", k, "(without it %.3f)" % m)
    d = {"objective": "Peak strain in the leaves at a full 18 degree rock, % (minimise: less strain, more rocks before the plastic tires)",
         "model": "Both leaves are solved together as large-rotation beams (bending and stretch, width and thickness varying along the leaf) between a fixed base and a rigid pad pushed by the thumb; PETG at 2.0 GPa. The same solver finds the thumb weight that tips it over and the strain of a 40 N push once a leg has landed.",
         "variables": [{"name": "Leaf length", "param": "rocker.part:leaf_len", "range": [22, 32], "chosen": round(L, 2), "unit": "mm"},
                       {"name": "Leaf thickness at the crossing", "param": "rocker.part:leaf_t", "range": [.8, 1.2], "chosen": round(t, 2), "unit": "mm"},
                       {"name": "Lean of each leaf from upright", "param": "rocker.part:lean", "range": [30, 60], "chosen": round(math.degrees(al), 1), "unit": "deg"},
                       {"name": "Half length of the narrow waist", "param": "rocker.part:waist", "range": [3, 8], "chosen": round(s0, 2), "unit": "mm"}],
         "constraints": [x[3] for x in LIMITS], "candidates": int(g.shape[1] + f.shape[1]), "feasible": int(good.sum() + fine.sum()),
         "best": {"metric": round(b["strain_usual"], 3), "thumb_force_at_18_deg_N": round(b["push_usual"], 2), "spring_Nmm_per_deg": round(b["spring"] * math.pi / 180, 2), "resting_thumb_it_still_returns_from_N": round(b["rest"], 1), "strain_at_40_N_on_the_stop_pct": round(b["slam"], 2), "pivot_rise_mm": round(b["rise_usual"], 2)},
         "baseline": {"what": "plain 24 x 1.2 mm strips crossed square", "metric": round(base["strain_usual"], 3), "thumb_force_at_18_deg_N": round(base["push_usual"], 2)},
         "limits": "Leaves out print flaws, creep if it is stored rocked over, the small extra strain at the root fillets, twist from the leaves lying side by side, and any real count of cycles: strain ranks the designs, it does not predict a life."}
    Path(__file__).with_name("optimum.json").write_text(json.dumps(d, indent=1))


if __name__ == "__main__": main()
