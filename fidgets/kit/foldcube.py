"""Loop of eight hinged cubes that folds through itself for ever. Lengths are in half cube edges; hinges lie on cube edges."""
import math, numpy as np
C = np.array([(1,1,1),(3,1,1),(3,3,1),(1,3,1),(1,3,3),(3,3,3),(3,1,3),(1,1,3)], float) - 2
H = [((2,1,0),1), ((4,2,1),2), ((2,3,0),1), ((1,4,2),0), ((2,3,4),1), ((4,2,3),2), ((2,1,4),1), ((1,0,2),0)]
H = [(np.array(p, float) - 2, np.eye(3)[d]) for p, d in H]                        # hinge i joins cube i and cube i + 1
STEPS = [[(0, (1, 2)), (4, (5, 6))], [(1, (2, 3, 4, 5))], [(3, (4, 5, 6, 7))], [(2, (3, 4)), (6, (7, 0))], [(3, (4, 5, 6, 7))], [(1, (2, 3, 4, 5))]]
SIGN = [[1, -1], [-1], [-1], [1, -1], [1], [1]]


def turn(axis, a, p):
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; M[:3, 3] = p - M[:3, :3] @ p; return M


def poses(phase, sign=None):
    """4x4 of every cube after `phase` folds (0 to 6, with a fraction)."""
    sign = sign or SIGN; M = [np.eye(4) for _ in range(8)]
    for k, step in enumerate(STEPS):
        u = min(1, max(0, phase - k))
        if u <= 0: break
        new = list(M)
        for (h, arc), s in zip(step, sign[k]):
            A = M[h]; T = turn(A[:3, :3] @ H[h][1], s * u * math.pi, (A @ np.r_[H[h][0], 1])[:3])
            for i in arc: new[i] = T @ M[i]
        M = new
    return M


def frames():
    """For each cube: its kind (+1 or -1) and the turn that carries the drawn part (rod on the upright edge at +y, clip on the top edge at -y) into place."""
    import itertools; out = []
    for i in range(8):
        a, b = H[i - 1][0] - C[i], H[i][0] - C[i]
        for p in itertools.permutations(range(3)):
            for q in itertools.product((1, -1), repeat=3):
                R = np.zeros((3, 3))
                for j in range(3): R[j, p[j]] = q[j]
                if np.linalg.det(R) < 0: continue
                for s in (1, -1):
                    if np.allclose(R @ [s, 1, 0], b) and np.allclose(R @ [0, -1, 1], a): out.append((s, R))
    assert len(out) == 8; return out


def pick_signs():
    import itertools
    g = np.linspace(-.93, .93, 5); P = np.array([p for p in itertools.product(g, g, g) if max(map(abs, p)) > .9 and sorted(map(abs, p))[1] < .8]); good = []
    for k in range(6):
        for s in itertools.product((1, -1), repeat=len(STEPS[k])):
            sg = [list(x) for x in SIGN]
            for j in range(k): sg[j] = good[j]
            sg[k] = list(s); worst = 0
            for u in (.12, .3, .5, .7, .88):
                M = poses(k + u, sg)
                for i in range(8):
                    w = (M[i] @ np.c_[P + C[i], np.ones(len(P))].T)
                    for j in range(8):
                        if j != i: q = (np.linalg.inv(M[j]) @ w)[:3].T - C[j]; worst = max(worst, int((np.abs(q).max(1) < .95).sum()))
            if worst == 0: good.append(list(s)); break
        else: raise SystemExit("fold %d always collides" % k)
    return good
if __name__ == "__main__":
    g = pick_signs(); print(g); M = poses(6, g); print(np.round(M[0], 2)); print([np.allclose(np.linalg.inv(M[0]) @ m, np.eye(4)) for m in M]); print([f[0] for f in frames()])
