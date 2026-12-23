"""Thumb globe: how big a ball, how high a crown, how many pads and how far apart?

Objective: the clean stroke. That is how many millimetres of ball roll under the thumb in one sweep over the
top, averaged over 24 directions and over three prints: slick, usual and rough (pad friction 0.2, 0.3, 0.4).
A sweep starts where the push first passes inside the pads' footing (any further out and the ball lifts off its
pads and knocks on the crown) and ends where the thumb meets the crown, the ball lifts, or skin would slip.
A big, bare ball wants a low crown, but a low crown lets the ball out. Pads set wide apart hold it steady, but they
wedge it and make it drag, and on a rough print that costs more than it gives. A big ball makes the pod too fat to hold.
"""
import itertools, json, math
from pathlib import Path
import numpy as np

MU_PAD, MU_SKIN = 0.30, 0.60              # PETG on PETG; thumb on textured plastic (both assumed, not measured)
MUS = (0.20, 0.30, 0.40)                  # a slick, a usual and a rough print
THUMB_R, SQUASH, PATCH = 10.0, 1.5, 5.0   # thumb pad: radius, how far it gives, radius of the patch that touches
GAP, ROUND = 0.40, 0.80                   # ball to collar; rounding of the crown's edge (both as in the CAD)
FOOT = 1.0                                # the ball's lowest point above the desk
PAD_R, FLARE, APART = 3.0, 1.3, 4.0       # radius of a pad and of the flare round it; least space between two, so lint can fall out
STACK = 7.6                               # collar, from its lugs' underside to the valleys of the crown
SHORT, PROUD = 0.05, 0.10                 # printed faces land this much inside or outside the drawing
DRAG_MAX, HOLD_MIN, GRIP_MAX, HIGH_MAX = 0.40, 0.80, 25.0, 34.0
DIRS = np.radians(np.arange(0, 360, 15)); PHI = np.radians(np.arange(0, 76, 1.0)); OPP = len(DIRS) // 2


def u(tilt, az):
    return np.stack(np.broadcast_arrays(np.sin(tilt) * np.cos(az), np.sin(tilt) * np.sin(az), np.cos(tilt)), -1)


def statics(n, pad_deg, R, mu=MU_PAD):
    """Slow rolling, no slip under the thumb, unit thumb press. Pads are equal stiff springs, so their forces are
    N_i = max(0, d . p_i) for a small shift d of the ball; friction mu N_i opposes the rubbing at each pad. Unknown: d (3), the
    thumb's sideways pull (2) and twist (1). Six balance equations, pads that would have to pull are dropped and it's solved again.
    Returns, for each tilt and direction and for rolling out from the top and in towards it: seated or not, and the grip needed."""
    p = u(math.pi - math.radians(pad_deg), 2 * math.pi * np.arange(n) / n); ph, az = np.meshgrid(PHI, DIRS, indexing="ij"); c = u(ph, az)
    t = np.stack([np.cos(ph) * np.cos(az), np.cos(ph) * np.sin(az), -np.sin(ph)], -1); s = np.cross(c, t); out = []
    for sign in (1, -1):
        v = np.cross(sign * s[..., None, :], p); v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
        push = np.concatenate([-p - mu * v, np.cross(np.broadcast_to(p, v.shape), -mu * v)], -1)          # force and moment of each pad, per newton
        fixed = np.zeros(ph.shape + (6, 3)); fixed[..., :3, 0] = t; fixed[..., 3:, 0] = np.cross(c, t); fixed[..., :3, 1] = s; fixed[..., 3:, 1] = np.cross(c, s); fixed[..., 3:, 2] = c
        b = np.concatenate([c, 0 * c], -1); on = np.ones(ph.shape + (n,), bool)
        for _ in range(6):
            A = np.concatenate([np.einsum("...ni,nj,...n->...ij", push, p, on.astype(float)), fixed], -1)
            x = np.linalg.solve(A + 1e-9 * np.eye(6), b[..., None])[..., 0]; N = np.where(on, x[..., :3] @ p.T, 0)
            if not (N < -1e-6).any(): break
            on &= N >= -1e-6
        off = np.linalg.norm(np.einsum("...ij,...j->...i", A, x) - b, axis=-1)
        out.append(((off < 1e-3) & (N.min(-1) > -1e-6) & (on.sum(-1) >= 3), np.sqrt(x[..., 3] ** 2 + x[..., 4] ** 2 + (x[..., 5] * R / (2 / 3 * PATCH)) ** 2)))
    return out


def reach(ok):
    """Largest tilt reached with everything fine all the way from the top."""
    bad = ~ok; first = np.where(bad.any(0), bad.argmax(0), len(PHI)); return PHI[np.maximum(first - 1, 0)] * (first > 0)


def seat_reach(n, pad, R, mu=MU_PAD):
    (so, go), (si, gi) = statics(n, pad, R, mu)
    return reach(so & (go <= MU_SKIN)), reach(si & (gi <= MU_SKIN)), float(go[0].mean())


def crown_reach(R, tip, dip):
    """Tilt at which the thumb's pad meets the crown, for each direction: three tips (at 60, 180 and 300 degrees
    from the tail, as in the CAD), three valleys, a cosine between."""
    a = np.radians(np.arange(0, 360, 10)); z = dip + (tip - dip) * (1 - np.cos(3 * a)) / 2; pts = []
    for back in (0, 1.5, 3.0):                                           # the crown's rounded top, inner edge to outer
        rr = np.sqrt((R + GAP + ROUND) ** 2 - (z - ROUND) ** 2) + back; pts.append(np.stack([rr * np.cos(a), rr * np.sin(a), z - 0.15 * back], -1))
    ph, az = np.meshgrid(PHI, DIRS, indexing="ij"); c = (R + THUMB_R) * u(ph, az)
    return reach(np.sqrt(((c[..., None, :] - np.concatenate(pts)) ** 2).sum(-1)).min(-1) >= THUMB_R - SQUASH)


def lip_radius(R, tip):                                                  # narrowest radius between the crown's rounded tips
    return math.sqrt((R + GAP + ROUND) ** 2 - (tip - ROUND) ** 2) - ROUND


def checks(D, tip, dip, pad):
    R = D / 2; th = math.radians(pad); up = 2 * PROUD / math.cos(th)     # a tight print lifts the ball by this
    return dict(hold=R - lip_radius(R, tip), hold_loose=R - lip_radius(R, tip) - 2 * SHORT, free_tight=GAP - 2 * PROUD - up * (tip - ROUND) / (R + GAP + ROUND),
                grip_height=FOOT + R + tip, pad_room=R * math.cos(th + math.asin(PAD_R / R)) - (STACK - dip), height=FOOT + D)


def fine(c): return c["hold_loose"] >= HOLD_MIN - 1e-9 and c["free_tight"] >= 0 and c["grip_height"] <= GRIP_MAX and c["pad_room"] >= 0.3 and c["height"] <= HIGH_MAX


def strokes(seat, cr, R):                                                # one per direction: in from one side, out on the other
    so, si, _ = seat
    return (np.minimum(so, cr) + np.roll(np.minimum(si, cr), OPP)) * R


def score(D, tip, dip, n, pad):
    """Everything about one design, by the same equations as the search."""
    R = D / 2; cr = crown_reach(R, tip, dip); seats = [seat_reach(n, pad, R, mu) for mu in MUS]; ss = [strokes(q, cr, R) for q in seats]
    out = dict(metric=round(float(np.mean(ss)), 1)); d = lambda x: round(float(np.degrees(x)))
    for name, s in zip(("slick", "usual", "rough"), ss): out[f"stroke_{name}_mm"] = round(float(s.mean()), 1)
    out["shortest_usual_mm"] = round(float(ss[1].min()), 1); out["drag_share_of_press"] = round(seats[1][2], 3)
    out["thumb_stops_deg"] = [d(np.minimum(seats[1][0], cr).min()), d(np.minimum(seats[1][0], cr).max())]
    return {**out, "bare_cap_mm": round(R - tip, 2), **{k: round(float(v), 2) for k, v in checks(D, tip, dip, pad).items()}}


def search(Ds, tips, dips, ns, pads):
    seat = {(k, p, mu): seat_reach(k, p, 16.0, mu) for k in ns for p in pads for mu in MUS}      # R only scales the twist of the thumb's patch
    crown = {}; tried = 0; rows = []
    for D, a, b, p in itertools.product(Ds, tips, dips, pads):
        if b > a - 2: continue
        tried += len(ns)
        if not fine(checks(D, a, b, p)): continue
        if (D, a, b) not in crown: crown[D, a, b] = crown_reach(D / 2, a, b)
        for k in ns:
            if D * math.sin(math.radians(p)) * math.sin(math.pi / k) - 2 * (PAD_R + FLARE) < APART: continue
            if seat[k, p, MU_PAD][2] > DRAG_MAX: continue
            rows.append((float(np.mean([strokes(seat[k, p, mu], crown[D, a, b], D / 2).mean() for mu in MUS])), float(D), float(a), float(b), int(k), float(p)))
    return tried, sorted(rows, key=lambda r: -r[0])


def main():
    # Coarse over everything, then fine round the best.
    n1, r1 = search(np.arange(26, 38.1, 1.0), np.arange(4.5, 12.1, 0.5), np.arange(0, 6.1, 0.5), (3, 4, 5, 6, 7, 8), np.arange(30, 71, 2.0))
    _, D, a, b, k, p = r1[0]
    n2, r2 = search(np.arange(D - 1, D + 1.1, 0.5), np.arange(a - 0.5, a + 0.6, 0.25), np.arange(max(b - 0.5, 0), b + 0.6, 0.25), (k - 1, k, k + 1), np.arange(p - 3, p + 3.1, 1.0))
    return n1 + n2, r1, r2


CHOSEN = dict(D=33.0, tip=7.5, dip=1.5, n=6, pad=56.0)                    # what the CAD draws
BASE = dict(D=33.0, tip=7.5, dip=7.5, n=3, pad=45.0)                      # the same ball the way a trackball usually holds it

if __name__ == "__main__":
    n, r1, r2 = main(); best, base = score(**CHOSEN), score(**BASE); per = {k: next((round(r[0], 1) for r in r1 if r[4] == k), None) for k in range(3, 9)}
    print(n, "designs,", len(r1) + len(r2), "pass"); [print([round(x, 2) for x in r]) for r in r1[:4] + r2[:4]]; print("best for each number of pads", per); print(best); print(base)
    var = lambda name, param, lo, hi, val, unit: dict(name=name, param=param, range=[lo, hi], chosen=val, unit=unit)
    json.dump({
        "objective": "Clean stroke: ball rolled in one thumb sweep before it lifts, slips or hits the crown, mm (maximise)",
        "model": "Statics of a ball on equal stiff pads: six balance equations for a slow roll without slip under the thumb, friction at each pad, pads may only push. The sweep "
                 "ends where the ball leaves its pads, skin (friction 0.6) would slip, or a 10 mm thumb pad meets the crown. Mean of 24 directions and of pad friction 0.2, 0.3 and 0.4.",
        "variables": [var("Ball diameter", "dots.part:ball_d", 26, 38, 33, "mm"), var("Crown tips above the middle", "crown.part:tip", 4.5, 12, 7.5, "mm"),
                      var("Crown valleys above the middle", "crown.part:dip", 0, 6, 1.5, "mm"), var("Number of pads", "pod.part:pads", 3, 8, 6, ""), var("Pad angle from the lowest point", "pod.part:pad_angle", 30, 70, 56, "deg")],
        "constraints": ["crown tips overlap the ball by at least 0.8 mm a side on a loose print (0.05 mm short on both parts)", "ball never touches the crown on a tight print (0.1 mm proud on every face)",
                        "usual drag at most 0.40 of the thumb's press", "at most 25 mm thick between the crown's tips and the desk, 34 mm with the ball", "pads stay 0.3 mm below the crown's neck", "at least 4 mm between pads, so lint falls through"],
        "candidates": n, "feasible": len(r1) + len(r2), "unit": "mm", "better": "higher", "best": {**best, "best_for_each_number_of_pads": per},
        "baseline": {"what": "3 pads at 45 deg, plain round collar", **base},
        "limits": "Friction is assumed, not measured, and matters most: 26.5 mm of stroke on a slick print, 20.3 mm on a rough one. A printed ball really rests on three of the six pads at a time and settles "
                  "0.1 mm or so onto the next ones as the push moves round. Texture, layer lines, wear, and how a real thumb flattens are left out."}, open(Path(__file__).with_name("optimum.json"), "w"), indent=1)
