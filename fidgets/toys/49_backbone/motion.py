from fidgetkit import *
SECONDS = 7
V = chosen(__file__); N = 9; P = 2 * V["ball"] + 3.2; MOST = 30
def bends(t):                                          # a travelling wave, then a curl, then flat again
    wave = keys(t, [(0, 0), (.8, 1), (2.6, 1), (3.3, 0), (7, 0)]); curl = keys(t, [(0, 0), (3, 0), (4.6, 1), (5.4, 1), (6.8, 0), (7, 0)]); side = keys(t, [(0, 0), (.6, 0), (1.6, 1), (2.8, -1), (3.6, 0), (7, 0)])
    return [(17 * wave * math.sin(2 * math.pi * (t / 1.5 - k / 8)) + MOST * curl, 7 * side) for k in range(1, N)]
def chain(t):
    M = [np.eye(4)]
    for a, b in bends(t): M.append(M[-1] @ move(0, 0, P) @ rot([1, 0, 0], a) @ rot([0, 1, 0], b))
    c = np.mean([m[:3, 3] for m in M], axis=0); d = M[-1][:3, 3] - M[0][:3, 3]; L = move(0, 0, 14) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); mid = M[N // 2 - 1] @ move(0, 0, P / 2); back = np.linalg.inv(mid)
    A = [L @ back @ m for m in M]; low = min(a[2, 3] for a in A); return [move(0, 0, 8 - low) @ a for a in A]
def place(t): A = chain(t); return {("tail" if k == 0 else "head" if k == N - 1 else "bone[%d]" % (k - 1)): a @ move(0, 0, -k * P) if False else a for k, a in enumerate(A)}
def fingers(t):
    A = chain(t); out = []
    for n, k, s in (("one", 0, -1), ("two", N - 1, 1)): p = A[k][:3, 3]; y = A[k][:3, 1] * (-1 if A[k][2, 1] < 0 else 1); out.append({"name": n, "tip": (p + y * 7.4).tolist(), "dir": (-y).tolist(), "r": 6})
    return out
