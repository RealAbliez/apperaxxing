"""Stepper: which slot count, axle spacing and click leaf give the crispest step on a bad print as well as a good one?

The star rests with a locking arc over each of two click pads. As the crank pin carries the star round, the tips of its lobes
push both pads out by pad_depth, slide across, and drop off. The Geneva's own speed ratio passes that force on to the thumb.
Run: python3 optimize.py   (writes optimum.json)"""
import itertools, json, math
from pathlib import Path
import numpy as np
from geneva import PIN_R, SLOT_AIR, TIP, sizes, star_angle, star_outline, radial

E, MU = 2000.0, 0.25                   # PETG: modulus, MPa; friction on itself
LEAF_H, LEAF_AIR, SPAN = 11.0, 0.35, math.radians(78)   # leaf height, its air to the lobes, the arc it runs round the star
END_R = 1.2                            # rounding of the pad's ends
FLARE, RIM, DISH_R = 6.2, 1.6, 7.5     # crank top: how far its thumb side flares past the locking disc (45 deg), the rim round the dish, the dish
BORE_AIR = 0.25                        # star on its post, a side
WALL = 2.8                             # outside wall beside the leaves
PRESS, LAND_R = 2.5, 11.5              # N the thumb rests on the crank with, mm radius of the ring it runs on
PRINTERS = {"loose": -0.05, "usual": 0.05, "tight": 0.10}   # mm each printed surface stands proud of the drawing
HUB = 5.6 + 1.6 + 1.3 + 1.2            # star bore, clip arm, its slit, wall to the slot's end

ALL_PHI = np.radians(np.arange(-40, 40, 0.25)); OUT = np.radians(np.arange(-180, 180, 0.25))


def lifts(tab, n, c, t, depth, half, steps=289):
    """How far both leaf tips are pushed at each star angle psi (0 = station, one pitch = the next). A leaf bends like a tip-loaded
    cantilever, so the pad is drawn a little lower toward its root: any lobe tip anywhere on it then asks for the same bend."""
    b = sizes(n, c)["b"]; pitch = 2 * math.pi / n; PHI = ALL_PHI[np.abs(ALL_PHI) * b < half]; x = np.abs(PHI) * b; psi = np.linspace(0, pitch, steps)
    drop = END_R - np.sqrt(np.maximum(0, END_R ** 2 - np.clip(END_R - (half - x), 0, END_R) ** 2))
    idx = ((np.degrees(PHI[None] - psi[:, None]) + 90) % 360) / 0.25; i = np.floor(idx).astype(int); f = idx - i
    star = tab[i % 1440] * (1 - f) + tab[(i + 1) % 1440] * f
    L = SPAN * (b + LEAF_AIR + t / 2); s0 = L - half; shape = lambda s: s * s * (3 * L - s) / (2 * L ** 3); A = []
    for way in (1, -1):                                                    # the two leaves are mirror images
        w = shape(s0 + way * PHI * b); pad = b - depth * w / shape(s0) + drop
        A.append((np.maximum(0, star - pad[None]) / np.maximum(w, 0.05)).max(1))
    return psi, A, L, s0, float(shape(s0))


def thumb(tab, n, c, t, depth, half, proud=0.0, play=True):
    """Force at the thumb against its travel through one step, N and mm."""
    s = sizes(n, c); lever = s["lock"] + FLARE - RIM - DISH_R
    d = depth + (2 * proud - 0.31 * max(0, BORE_AIR - 2 * proud) if play else 0); tt = t + 2 * proud
    if d <= 0.02: return None
    psi, A, L, s0, w0 = lifts(tab, n, c, tt, d, half); k = 3 * E * (LEAF_H * tt ** 3 / 12) / L ** 3
    U = 0.5 * k * (A[0] ** 2 + A[1] ** 2); torque = np.gradient(U, psi) + MU * k * (A[0] + A[1]) / w0 * s["b"]
    h = math.pi / 2 - math.pi / n; th = np.linspace(-h, h, 721); ps, ratio = star_angle(th, n, c)
    F = np.interp(ps + math.pi / n, psi, torque) * ratio / lever + MU * PRESS * LAND_R / lever
    bend = max(A[0].max(), A[1].max()); return dict(F=F, s=(th + h) * lever, k=k, bend=bend, bend_mid=float(A[0][len(psi) // 2] / bend), strain=3 * tt * bend / (2 * L * L) * 100, L=L, lever=lever, ps=ps + math.pi / n)


def click(r):
    """The most thumb force lost within 1 mm of thumb travel, N."""
    s, F = r["s"], r["F"]; n = max(1, int(round(1.0 / (s[1] - s[0])))); w = np.lib.stride_tricks.sliding_window_view(F, n + 1)
    return float((w[:, 0] - w.min(1)).max())


def peak_accel(n):
    """Star's peak angular acceleration at a steady crank speed w, in w^2."""
    q = np.linspace(-(math.pi / 2 - math.pi / n), math.pi / 2 - math.pi / n, 2001); return float(np.abs(np.gradient(np.gradient(star_angle(q, n, 1.0)[0], q), q))[3:-3].max())


PEAK = {}


def judge(tab, n, c, t, depth, half):
    s = sizes(n, c); gap = 1.62 * (depth + 0.16) + 0.1                     # behind the leaf: its tip moves further than the pad
    side = s["b"] + LEAF_AIR + t + gap + WALL; length = side + c + s["a"] + PIN_R + 0.8 + 0.5 + 2.4; width = 2 * side
    out = dict(length=length, width=width, peak_accel=0.0, ok=False, why="")
    out["peak_accel"] = PEAK.setdefault(n, peak_accel(n))                  # the same for every size, so worked out once
    lever = s["lock"] + FLARE - RIM - DISH_R
    for bad, why in ((length > 82, "longer than 82 mm"), (width > 60, "wider than 60 mm"), (lever < 8.0, "thumb circle under 16 mm"), (s["slot_floor"] < HUB, "no room for a captive hub"),
                     (out["peak_accel"] > 2.5, "jerks: over 2.5 w^2"), (half * 1.0 > s["b"] * math.pi / n - PIN_R - SLOT_AIR - TIP - 0.4, "pad longer than the locking arc"), (half < END_R + 1.5, "pad too short to bridge a slot")):
        if bad: out["why"] = why; return out
    R = {}
    for k in ("tight", "loose", "usual"):                                  # the tight print fails most often, so it goes first
        R[k] = thumb(tab, n, c, t, depth, half, PRINTERS[k])
        if k == "tight" and R[k] is not None and R[k]["F"].max() > 3.0: out["why"] = "over 3 N at the thumb on a tight printer"; return out
    if any(r is None for r in R.values()): out["why"] = "no click on a loose printer"; return out
    out["peak"] = max(float(r["F"].max()) for r in R.values()); out["peak_usual"] = float(R["usual"]["F"].max()); out["strain"] = max(r["strain"] for r in R.values()); out["clicks"] = {k: click(r) for k, r in R.items()}; out["click"] = min(out["clicks"].values())
    u = R["usual"]; out.update(k=u["k"], L=u["L"], lever=lever, dwell=50 + 100 / n)
    mid = u["bend_mid"]
    if out["peak"] > 3.0: out["why"] = "over 3 N at the thumb on a tight printer"
    elif mid < 0.9: out["why"] = "a double click: the pad dips into the slot"
    elif out["strain"] > 2.0: out["why"] = "leaf strain over 2%"
    elif R["tight"]["bend"] > gap - 0.1: out["why"] = "leaf would hit the wall behind it"
    else: out["ok"] = True
    return out


if __name__ == "__main__":
    grid = dict(n=[4, 5, 6, 7, 8], c=[26, 27, 28, 28.5, 29, 29.5, 30, 31, 32], t=[0.8, 0.85, 0.9, 1.2, 1.25, 1.3, 1.6], depth=[round(0.4 + 0.05 * i, 2) for i in range(29)], half=[3, 4, 5, 6, 7, 8, 8.5])
    tabs = {(n, c): radial(star_outline(n, c), OUT) for n in grid["n"] for c in grid["c"]}; best, count, ok, why = None, 0, 0, {}; top = {}
    for x in itertools.product(*grid.values()):
        count += 1; r = judge(tabs[x[:2]], *x)
        if not r["ok"]: w = why.setdefault(x[0], {}); w[r["why"]] = w.get(r["why"], 0) + 1; continue
        ok += 1; top[x] = r["click"]
        if best is None or r["click"] > best[1]["click"] + 1e-9: best = (x, r)
    (n, c, t, depth, half), r = best
    guess = (5, 30, 1.2, 0.5, 4); g = {k: thumb(radial(star_outline(*guess[:2]), OUT), *guess, p) for k, p in PRINTERS.items()}; g_click = {k: click(v) for k, v in g.items()}; g_peak = max(v["F"].max() for v in g.values())
    R = lambda v, d=2: round(float(v), d)
    for k in why: print(k, "slots:", why[k])
    print(count, ok, best); print(sorted(top.items(), key=lambda k: -k[1])[:12]); print("guess", g_click, g_peak)
    json.dump({
        "objective": "Thumb force lost within 1 mm of thumb travel as the star clicks over, on the worst of a loose, usual and tight printer, N (maximise)",
        "model": "Exact Geneva kinematics; the real star outline is slid over the pad and the leaf bends as a tip-loaded cantilever (PETG, E 2.0 GPa, friction 0.25). Leaf force becomes star torque, then thumb force through the Geneva's own speed ratio. Printed faces land 0.05 mm short to 0.10 mm proud.",
        "variables": [
            {"name": "Slots", "param": "base.part:slots", "range": [min(grid["n"]), max(grid["n"])], "chosen": n, "unit": ""},
            {"name": "Axle spacing", "param": "base.part:spacing", "range": [min(grid["c"]), max(grid["c"])], "chosen": c, "unit": "mm"},
            {"name": "Click leaf thickness", "param": "base.part:leaf_t", "range": [min(grid["t"]), max(grid["t"])], "chosen": t, "unit": "mm"},
            {"name": "Click depth", "param": "base.part:pad_depth", "range": [min(grid["depth"]), max(grid["depth"])], "chosen": depth, "unit": "mm"},
            {"name": "Click pad half length", "param": "base.part:pad_half", "range": [min(grid["half"]), max(grid["half"])], "chosen": half, "unit": "mm"}],
        "constraints": ["longest side <= 82 mm, width <= 60 mm", "thumb pad's circle >= 16 mm across", "thumb force <= 3 N even on a tight printer", "star's peak acceleration <= 2.5 w^2 (4 slots: %.1f, 5: %.1f, 6: %.1f)" % tuple(PEAK[k] for k in (4, 5, 6)),
                        "room for a captive hub inside the slots: slot ends >= %.1f mm from the axle" % HUB, "one click a step, not two: the pad may dip at most 10% as it crosses a slot", "leaf strain <= 2.0% PETG", "leaf never reaches the wall behind it", "leaf is 2, 3 or 4 whole 0.40-0.45 mm lines, so it prints solid"],
        "candidates": count, "feasible": ok,
        "best": {"metric": R(r["click"]), "usual_printer_N": R(r["clicks"]["usual"]), "tight_printer_N": R(r["clicks"]["tight"]), "peak_thumb_N_tight": R(r["peak"]), "peak_thumb_N_usual": R(r["peak_usual"]), "dwell_pct_of_turn": R(r["dwell"], 0),
                 "peak_accel_w2": R(r["peak_accel"]), "leaf_strain_pct": R(r["strain"]), "leaf_N_per_mm": R(r["k"], 3), "leaf_length_mm": R(r["L"], 1), "thumb_circle_mm": R(2 * r["lever"], 1), "length_mm": R(r["length"], 1), "width_mm": R(r["width"], 1)},
        "baseline": {"what": "typical proportions, drawn by eye", "metric": R(min(g_click.values())), "usual_printer_N": R(g_click["usual"]), "peak_thumb_N_tight": R(g_peak), "sizes": "5 slots, 30 mm spacing, 1.2 mm leaf, 0.5 mm click, 4 mm half pad"},
        "limits": "Leaves out the tick of the pin crossing its 0.25 mm slot clearance, the star's own inertia (under 0.1 N at the thumb), creep and wear. Friction and stiffness of a real print can differ by a third.",
        "ruled_out": {str(k): v for k, v in why.items()}}, open(Path(__file__).with_name("optimum.json"), "w"), indent=1)
