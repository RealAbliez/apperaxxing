"""Recheck 4, third part: time from touchdown until the next leg may lift on 25 deg at 80 t: press-down at 116 l/min, unloading through the 28 l/min hip limiter. Own model. Writes repair4c_own.json"""
import sys; sys.argv = ['x', 'none']
from check_repair4 import *
R = {}; A2 = 2*BO['hip']; K = 14.8e6; EB = 1.2e9; po = 42.; H0 = 1.53
def hipV(r, d, N, bar_to=None):
    """l moved at the hip bores when the load N goes from full to the level where the bore is at bar_to; oil and leg spring"""
    J = C2.jac(np.array([r]), np.array([d])); a, b = ik(r, d); lh = num(Lhip, a); dh = abs(float(lh*J[0][1][0])); F = C2.push(np.array([r]), np.array([d]), N, 0.)[0]; p = max(F[0]/A2, 1.); z = N/K; V = (A2*z*dh+(A2*.28+.006)*p/EB)*1e3; return V, p/1e5, dh
for nm, sg in (('up', 1), ('down', -1)):
    path(sg); c = C2.case('s', .10, sg, tt=.57, W=W8, n=1600); 
    ph = M['gait']['phases']; n = 1600; w = []
    # foot loads just before lift from an own flat sharing
    X0 = {i: C2.FEET[i] for i in C2.IDS}; sh = .32-sg*.30
    for j, g_ in enumerate(ph):
        i = g_[0]; s = SW(.10, 8, tt=.57, S=1., up=.42, shift=sh, ax=C2.AX, tilt=math.radians(5)*sg, xhip=X0[i][0], slope=math.radians(20)*sg, n=n); xs = {}
        for jj, gg in enumerate(ph): kk = (0-2-(jj*n//8-j*n//8)) % n; xs[gg[0]] = (X0[gg[0]][0]+float(s.x[kk])-sh, X0[gg[0]][1])
        off = np.array([C2.cg[0]-sh-sg*C2.cg[2]*(math.tan(math.radians(20))+.05)+0*sg, C2.cg[1]]); ids = list(xs); Z = np.array([[1, xs[q][0]-off[0], xs[q][1]-off[1]] for q in ids]); act = np.ones(8, bool)
        for _ in range(6): f = Z@np.linalg.solve((Z*act[:, None]).T@Z, np.array([W8, 0, 0]))*act; act &= f > 0
        N = float(f[ids.index(i)]); r, d = float(s.r[-2]), float(s.d[-2]); V, p, dh = hipV(r, d, N); t = V*max(0, 1-po/p)/(28*.95)*60; w.append((t, i, N/1e3, p, V, r, d))
    a = max(w); pr(f"  {nm}: worst leg {a[1]}, {a[2]:.0f} kN before lift, bore {a[3]:.0f} bar, {a[4]:.2f} l for the whole load; down to {po:.0f} bar in {a[0]:.2f} s at 26.6 l/min"); ld = 0
    for r in (1.3, 1.5, 1.7, 1.87):
        for d in (1.13, 1.53, 1.93): V, p, dh = hipV(r, d, 130e3); Vg = V+A2*.012*dh*1e3; ld = max(ld, Vg/110.2*60)
    T = .02+ld+.055+.05+max(.07, a[0]+.04); pr(f"     press-down {ld:.2f} s, landing complete {.02+ld+.055+.05:.2f}, next leg may lift after {T:.2f} s of 0.57"); R[nm] = [a[0], a[2], a[3], ld, T]
json.dump(R, open(HERE/'repair4c_own.json', 'w'), indent=1)
