"""Exact Geneva geometry shared by optimize.py, motion.py and verify.py. mm, radians. The star turns about [0, 0];
the crank's axis is c away toward -Y. Angles run round the star from the crank's direction."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.affinity import rotate, translate

PIN_R, SLOT_AIR, TIP, TIP_ROUND, LOCK_AIR = 1.8, 0.25, 3.8, 1.8, 0.25      # crank.part, star.part
BITE_AT, BITE_REACH, LOCK_ROUND = 0.56, 4.6, 1.6                          # crank.part: the bite the lobes swing through


def sizes(n, c):
    """Everything that follows from the slot count and the axle spacing."""
    a, b = c * math.sin(math.pi / n), c * math.cos(math.pi / n)            # crank radius, star radius: the pin enters along the slot
    rs = PIN_R + SLOT_AIR; arc = a - rs - TIP                             # locking arc in the star; TIP is what is left of a lobe beside the slot
    return dict(n=n, c=c, a=a, b=b, rs=rs, arc=arc, lock=arc - LOCK_AIR, slot_floor=c - a - rs)


def star_angle(theta, n, c):
    """Star's turn for a crank angle theta (0 when the pin points at the star), and its ratio. Zero ratio outside the step."""
    a = c * math.sin(math.pi / n); half = math.pi / 2 - math.pi / n; t = np.asarray(theta, float); q = np.clip(t, -half, half)
    psi = np.arctan2(a * np.sin(q), c - a * np.cos(q)); d = c * c + a * a - 2 * a * c * np.cos(q)
    ratio = np.where(np.abs(t) < half, a * (c * np.cos(q) - a) / d, 0.0)
    return psi, ratio


def star_outline(n, c, grow=0.0, res=24):
    """The star as cut: disc, minus slots, minus locking arcs, corners rounded. At rest, with an arc facing the crank."""
    s = sizes(n, c); p = Point(0, 0).buffer(s["b"], res * 4)
    for k in range(n):
        ang = -90 + 360 / n * (k + 0.5); u = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        p = p.difference(LineString([u * (c - s["a"]), u * 2 * c]).buffer(s["rs"], res))
        ang = math.radians(-90 + 360 / n * k); p = p.difference(Point(c * math.cos(ang), c * math.sin(ang)).buffer(s["arc"], res * 4))
    p = p.buffer(-TIP_ROUND, res).buffer(TIP_ROUND, res)
    return p.buffer(grow, res) if grow else p


def lock_outline(n, c, grow=0.0, res=48):
    """The crank's locking disc with its bite, about the crank's axis, pin toward +Y."""
    s = sizes(n, c); at = BITE_AT * c; p = Point(0, 0).buffer(s["lock"], res).difference(Point(0, at).buffer(at - BITE_REACH, res * 2))
    return p.buffer(-LOCK_ROUND, res).buffer(LOCK_ROUND + grow, res)


def radial(poly, phi, r0=60.0):
    """Outermost radius of a polygon at each angle phi."""
    xy = np.array(poly.exterior.coords); an = np.arctan2(xy[:, 1], xy[:, 0]); r = np.hypot(*xy.T); out = np.zeros(len(phi))
    a0, a1, ra, rb = an[:-1], an[1:], r[:-1], r[1:]; d = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
    for x0, x1, i in zip(a0, d, range(len(d))):
        u = (phi - x0 + np.pi) % (2 * np.pi) - np.pi
        with np.errstate(divide="ignore", invalid="ignore"): f = u / x1
        m = (f >= -1e-9) & (f <= 1 + 1e-9)
        if m.any(): out[m] = np.maximum(out[m], ra[i] + (rb[i] - ra[i]) * f[m])
    return out
