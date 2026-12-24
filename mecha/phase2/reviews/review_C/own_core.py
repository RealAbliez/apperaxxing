"""Review C: own leg geometry, swing dynamics and oil flow. Written from the numbers in params.yaml, INTERFACES.md and maker data only.
No project calculation module is imported. SI units inside; pressures in Pa, flows printed in l/min."""
import math, pathlib, yaml, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
P = yaml.safe_load(open(ROOT/'00_master/params.yaml')); M = P['machine']; g = 9.81
LG = M['leg_geometry']; LK = M['leg_linkage']
FEM, TIB, COX, H0 = LG['femur_m'], LG['tibia_m'], LG['coxa_m'], LG['femur_joint_height_m']
YN = LG['nominal_reach_m'] + COX                                   # foot to yaw axis, sideways, 1.95 m
BO = {k: math.pi/4*(LK[k]['bore']/1e3)**2 for k in LK}             # bore area m2
AN = {k: BO[k] - math.pi/4*(LK[k]['rod']/1e3)**2 for k in LK}      # rod-side area m2
ARM = LK['yaw']['arm_m']; LPM = 6e4

def mass_cg(pose='walk'):
    m = np.array([i['kg'] for i in M['masses']], float)
    x = np.array([i.get('pos_'+pose, i['pos']) for i in M['masses']], float)
    return M['max_mass_kg'], (m[:, None]*x).sum(0)/m.sum()

def ik(r, d):
    """foot at r outboard of, and d below, the hip pin. Knee up. Returns femur angle above horizontal and inside knee angle."""
    c2 = r*r + d*d; D = np.sqrt(c2)
    th = np.arctan2(-d, r) + np.arccos((FEM**2 + c2 - TIB**2)/(2*FEM*D))
    knee = np.arccos((FEM**2 + TIB**2 - c2)/(2*FEM*TIB))           # inside angle hip-knee-foot
    return th, knee
def Lhip(th):
    """INTERFACES D-9: base 0.60 m from the pin at 65 deg above outward horizontal, lug on the femur line at 1.60 m"""
    a, b = LK['hip']['base_arm_m'], LK['hip']['lug_arm_m']; e = np.radians(90 + LK['hip']['offset_deg']) - th
    return np.sqrt(a*a + b*b - 2*a*b*np.cos(e))
def Lknee(kn):
    """base 1.60 m from the knee pin toward the hip, lug 0.52 m on the tibia, 5 deg taken off the inside angle"""
    a, b = LK['knee']['base_arm_m'], LK['knee']['lug_arm_m']; e = kn + np.radians(LK['knee']['offset_deg'])
    return np.sqrt(a*a + b*b - 2*a*b*np.cos(e))
def num(f, x, h=1e-6): return (f(x+h) - f(x-h))/2/h

def foot_static(r, d, N, Hout):
    """hip (each of 2) and knee cylinder push, N. Foot force on the leg: N up, Hout outward. Virtual work with the foot Jacobian."""
    th, kn = ik(r, d); e = 1e-6
    J = np.array([[ (ik(r+e, d)[k]-ik(r-e, d)[k])/2/e, -(ik(r, d+e)[k]-ik(r, d-e)[k])/2/e ] for k in (0, 1)])  # d angle / d(r, z up)
    lh, lk = num(Lhip, th), num(Lknee, kn)
    # foot moves by (dr, dz): N dz + H dr + F_h dL_h + F_k dL_k = 0 for every (dr, dz)
    A = np.array([[lh*J[0, 0], lk*J[1, 0]], [lh*J[0, 1], lk*J[1, 1]]]); F = np.linalg.solve(A, -np.array([Hout, N])); return F[0]/2, F[1]
def bar(F, k): return (F/BO[k] if F > 0 else -F/AN[k])/1e5

def smooth_step(u, a):
    """0-1 move with constant acceleration for a share a at each end"""
    u = np.clip(u, 0, 1); v = 1/(1-a)
    return np.where(u < a, v*u*u/2/a, np.where(u < 1-a, v*(u-a/2), 1 - v*(1-u)**2/2/a))

# own split of the leg mass, kg: package A links scaled to 2 242 kg, plus cylinders by B's masses and 15 kg/point sundries
kA = 2242/2113.
LINKS = [('coxa', (461+235+34)*kA + 2*234*.5 + 2*144*.5 + 60, .20), ('femur', (564+160)*kA + 2*234*.5 + 322*.8 + 40, 1.0),
         ('tibia', (357+76)*kA + 322*.2 + 5, .9), ('foot', 226*kA + 30, 1.8)]
def link_pos(q, th, kn):
    ti = th + kn - math.pi                         # tibia direction angle, outward horizontal = 0
    o = []
    for n, m, s in LINKS:
        if n == 'coxa': rr, zz = s + 0*th, 0*th
        elif n == 'femur': rr, zz = COX + s*np.cos(th), s*np.sin(th)
        else: rr, zz = COX + FEM*np.cos(th) + s*np.cos(ti), FEM*np.sin(th) + s*np.sin(ti)
        o.append((m, np.stack([rr*np.sin(q), rr*np.cos(q), zz])))
    return o

class Swing:
    """One leg, one full cycle at body speed v. kind: number of groups N, transfer tt. Foot moves stride S forward relative to the body in time ta."""
    def __init__(s, v, N, tt=.44, S=1.0, lift=.25, shift=.32, tilt=0., xhip=0., up=.46, ax=1/3, az=.15, n=4000, slope=0., growth=1.0):
        s.ta = (S/v - N*tt)/(N-1); s.Tc = N*(s.ta+tt); s.dt = s.Tc/n; t = np.arange(n)*s.dt; s.t = t; s.v = v; s.N = N; s.tt = tt
        sw = t < s.ta; u = t/s.ta; s.sw = sw
        x = np.where(sw, -S/2 + S*smooth_step(u, ax) - 0*t, S/2 - v*(t-s.ta)) + shift
        # in the body frame the foot also leaves and lands with the stance speed -v
        x = np.where(sw, -S/2 - v*t + (S+v*s.ta)*smooth_step(u, ax) + shift, x)
        z = np.where(sw, lift*np.where(u < up, smooth_step(u/up, az), smooth_step((1-u)/(1-up), az)), 0)
        d = H0 - z - (x - shift + xhip)*math.tan(tilt)
        s.x, s.r = x, np.hypot(YN, x) - COX; s.d = d; s.q = np.arctan2(x, YN); s.th, s.kn = ik(s.r, d)
        s.Lh, s.Lk = Lhip(s.th), Lknee(s.kn); D = lambda y: (np.roll(y, -1) - np.roll(y, 1))/2/s.dt
        w = max(3, int(.02/s.dt)); K = np.ones(w)/w; sm = lambda y: np.convolve(np.r_[y[-w:], y, y[:w]], K, 'same')[w:-w]
        s.vh, s.vk, s.vy = sm(D(s.Lh)), sm(D(s.Lk)), sm(D(s.q))*ARM
        # generalised forces needed at the joints: sum m (acc - gravity) . dp/dq
        G = np.array([-g*math.sin(slope), 0, -g*math.cos(slope)])[:, None]; e = 1e-5; T = np.zeros((3, n))
        base = link_pos(s.q, s.th, s.kn)
        for j, dq in enumerate(((e, 0, 0), (0, e, 0), (0, 0, e))):
            hi, lo = link_pos(s.q+dq[0], s.th+dq[1], s.kn+dq[2]), link_pos(s.q-dq[0], s.th-dq[1], s.kn-dq[2])
            for (m, p), (_, a), (_, b) in zip(base, hi, lo):
                acc = np.stack([sm(D(sm(D(c)))) for c in p]); T[j] += growth*m*((acc - G)*(a-b)/2/e).sum(0)
        s.T = T; s.I = max(sum(growth*m*(p[0]**2+p[1]**2) for m, p in base))
        s.Fh = T[1]/num(Lhip, s.th); s.Fk = T[2]/num(Lknee, s.kn); s.Fy = T[0]/ARM      # total push wanted from the hip pair, knee; yaw pair pull
