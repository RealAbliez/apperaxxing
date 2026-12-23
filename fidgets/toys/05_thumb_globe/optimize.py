"""Thumb globe: how big a ball, how high a crown, how many pads and how far apart?

Objective: the clean stroke. That is how many millimetres of ball roll under the thumb in one sweep over the
top, averaged over 24 directions. A sweep starts where the push first passes inside the pads' footing (any
further out and the ball lifts off its pads and knocks on the collar) and ends where the thumb meets the crown
or skin would slip. A big, bare ball wants a low crown, but a low crown lets the ball out. Pads set wide apart
hold it steady, but wedge it and make it drag. And a big ball makes the pod too fat to hold.
"""
import itertools, json, math
from pathlib import Path
import numpy as np

MU_PAD, MU_SKIN = 0.30, 0.60              # PETG on PETG; thumb on textured plastic (both assumed, not measured)
THUMB_R, SQUASH, PATCH = 10.0, 1.5, 5.0   # thumb pad: radius, how far it gives, radius of the patch that touches
GAP, ROUND = 0.40, 0.80                   # ball to collar; rounding of the crown's edge (both as in the CAD)
FOOT = 1.0                                # the ball's lowest point above the desk
PAD_R = 3.0                               # radius of a pad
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
    """Tilt at which the thumb's pad meets the crown, for each direction: three tips, three valleys, a cosine between."""
    a = np.radians(np.arange(0, 360, 10)); z = dip + (tip - dip) * (1 + np.cos(3 * a)) / 2; pts = []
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


def score(D, tip, dip, n, pad, mu=MU_PAD):
    R = D / 2; so, si, drag = seat_reach(n, pad, R, mu); cr = crown_reach(R, tip, dip); end = np.minimum(so, cr); start = np.roll(np.minimum(si, cr), OPP); s = (start + end) * R; d = lambda x: round(float(np.degrees(x)), 0)
    return dict(stroke_mm=round(float(s.mean()), 1), stroke_shortest_mm=round(float(s.min()), 1), stroke_longest_mm=round(float(s.max()), 1), drag_share_of_press=round(drag, 3), starts_deg=[d(start.min()), d(start.max())], ends_deg=[d(end.min()), d(end.max())],
                bare_cap_mm=round(R - tip, 2), **{k: round(float(v), 2) for k, v in checks(D, tip, dip, pad).items()})


def main():
    Ds, tips, dips, ns, pads = np.arange(26, 38.1, 1.0), np.arange(4.5, 12.1, 0.5), np.arange(0, 6.1, 0.5), (3, 4, 5, 6), np.arange(30, 71, 2.0)
    seat = {(k, p): seat_reach(k, p, 16.0) for k in ns for p in pads}; crown = {}; n = 0; rows = []
    for D, a, b, p in itertools.product(Ds, tips, dips, pads):
        if b > a - 2: continue
        n += len(ns)
        if not fine(checks(D, a, b, p)): continue
        if (D, a, b) not in crown: crown[D, a, b] = crown_reach(D / 2, a, b)
        cr = crown[D, a, b]
        for k in ns:
            so, si, drag = seat[k, p]
            if drag > DRAG_MAX: continue
            rows.append((float((np.minimum(so, cr) + np.roll(np.minimum(si, cr), OPP)).mean() * D / 2), float(D), float(a), float(b), k, float(p)))
    rows.sort(key=lambda r: -r[0]); return n, rows


if __name__ == "__main__":
    n, rows = main(); print(n, len(rows)); [print([round(x, 2) for x in r]) for r in rows[:8]]
    for k in (3, 4, 5, 6): r = next(r for r in rows if r[4] == k); print(k, [round(x, 2) for x in r], score(*r[1:]))
    for r in rows[:1]:
        for mu in (.2, .4): print(mu, score(*r[1:], mu=mu))
