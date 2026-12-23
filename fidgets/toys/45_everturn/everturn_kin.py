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


def tetra(i, a, n, h):
    """4x4 of tetrahedron i at turn a, in its own axes: x along hinge i, y along hinge i + 1, z from one to the other.
    The signs are chosen so that at a = 0 every face with an even hinge and +y (or, seen from its other end, +x) looks up."""
    (p, u), (q, _) = hinge(i, a, n, h), hinge((i + 1) % n, a, n, h); z = (q - p) / h; x = -u
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = np.cross(z, x); M[:3, 2] = z; M[:3, 3] = p; return M


def places(a, n, h):
    """Every body at turn a. Frame, filler and pin of one tetrahedron share its axes; the pin lies along its hinge i + 1."""
    pin = np.eye(4); pin[:3, :3] = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]); pin[2, 3] = h; out = {}
    for i in range(n):
        M = tetra(i, a, n, h); k = i // 2; one, other = ("sun", "sea") if i % 2 == 0 else ("sea", "sun")
        out["%s_frame[%d]" % (one, k)] = M; out["%s_filler[%d]" % (other, k)] = M; out["%s_pin[%d]" % (other, k)] = M @ pin
    return out


if __name__ == "__main__":                                       # the resting places that main.asm needs, and a self-test of the loop
    n, h = 6, 31.3
    for i in (0, 1): M = tetra(i, 0, n, h); print("tetra %d" % i, "origin", (M[:3, 3] + 0.0).round(5).tolist(), "z", (M[:3, 2] + 0.0).round(7).tolist(), "x", (M[:3, 0] + 0.0).round(7).tolist())
    worst = 0
    for a in np.arange(0, 360, 1.0):
        for i in range(n):
            A, B = tetra(i, a, n, h), tetra((i + 1) % n, a, n, h)
            worst = max(worst, abs(np.linalg.det(A[:3, :3]) - 1), np.linalg.norm(A[:3, 3] + h * A[:3, 2] - B[:3, 3]), np.linalg.norm(np.cross(A[:3, 1], B[:3, 0])), abs(A[:3, 0] @ A[:3, 2]))
    print("worst hinge mismatch over the full turn: %.1e" % worst)
