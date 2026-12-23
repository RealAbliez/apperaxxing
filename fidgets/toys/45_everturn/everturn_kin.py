"""Exact kinematics of a plane-symmetric kaleidocycle: n tetrahedra (n even), neighbouring hinge lines square to
each other and a distance h apart. Hinge i lies in the upright plane at azimuth i * 360 / n, tilted there by `a`
(even hinges) or `b` (odd ones). Everything follows from one number, the turn `a`:

  square hinges:    cos a cos b cos f + sin a sin b = 0          f = 360 / n
  common normal:    P1 - P0 = h (u0 x u1)

which has the closed solution below, valid all the way round (a = 0..360 deg) with no iteration."""
import math
import numpy as np


def hinges(a, n, h):
    """Turn a in degrees. Returns [(point, direction)] for hinges 0 and 1; the rest are copies about z."""
    f = 2 * math.pi / n; a = math.radians(a); s, c = math.sin(a), math.cos(a); sf, cf = math.sin(f), math.cos(f)
    k = 1 / math.sqrt(s * s + cf * cf * c * c)                       # cos b = k sin a, sin b = -k cos f cos a
    r0 = h * k * (cf * cf + s * s * sf * sf) / sf; r1 = h * k * cf / sf; dz = h * k * s * c * sf
    return (np.array([r0, 0, -dz / 2]), np.array([c, 0, s])), (np.array([r1 * cf, r1 * sf, dz / 2]), np.array([k * s * cf, k * s * sf, -k * cf * c]))


def hinge(i, a, n, h):
    p, u = hinges(a, n, h)[i % 2]; t = 2 * math.pi / n * (i - i % 2); R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    return R @ p, R @ u


def frame(o, z, x):
    M = np.eye(4); M[:3, 2] = z; M[:3, 0] = x; M[:3, 1] = np.cross(z, x); M[:3, 3] = o; return M


def places(a, n, h, name=("sun", "sea", "key", "pin")):
    """World transforms of every body at turn `a`. Halves: origin mid-tetrahedron, z to their own hinge, x along it."""
    H = [hinge(i, a, n, h) for i in range(n)]; out = {}; cnt = {}
    def put(kind, M): k = cnt.get(kind, 0); cnt[kind] = k + 1; out["%s[%d]" % (kind, k)] = M
    for i in range(n):
        e, o = (i, (i + 1) % n) if i % 2 == 0 else ((i + 1) % n, i); w = (H[o][0] - H[e][0]) / h; mid = (H[o][0] + H[e][0]) / 2; s = 1 if i % 2 == 0 else -1; t = "a" if s > 0 else "b"
        put("%s_%s" % (name[0], t), frame(mid, -w, s * H[e][1])); put("%s_%s" % (name[1], t), frame(mid, w, s * H[o][1])); put("%s_%s" % (name[2], t), frame(mid, -w, s * H[e][1]))
        q = e if s > 0 else o                                         # the pin rides with this tetrahedron: even hinges with a, odd with b
        put("%s_%s" % (name[3], t), frame(H[q][0], -w if s > 0 else w, s * H[q][1]))
    return out
