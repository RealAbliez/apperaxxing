"""Own arm kinematics (pins copied by hand from package C arm.py, statics by virtual work): jammed spool speed, line caps, push after a jam, holding and raising against the arm reliefs. Writes arm_own.json"""
import json; from own_core import *
R = {}; pr = print
S = np.array([.90, 3.0]); L1, L2 = 2.65, 1.15; LT = .30+2.15-.425
CY = {'lift': (2, .200, .140), 'stick': (2, .180, .125), 'tilt': (1, .220, .140)}
Ab = {k: n*math.pi/4*b*b for k, (n, b, r) in CY.items()}; Aa = {k: n*math.pi/4*(b*b-r*r) for k, (n, b, r) in CY.items()}
rot = lambda a, p: np.array([p[0]*math.cos(a)-p[1]*math.sin(a), p[0]*math.sin(a)+p[1]*math.cos(a)])
def geom(t1, t2, b):
    E = S+rot(t1, (L1, 0)); Wp = E+rot(t2, (L2, 0)); D = Wp+rot(b, (LT, 0)); return E, Wp, D
def length(t1, t2, b):
    E, Wp, D = geom(t1, t2, b)
    return dict(lift=np.linalg.norm(S+rot(t1, (2.20, -.38))-S-np.array([.54, -.59])), stick=np.linalg.norm(E+rot(t2, (-.85, .38))-S-rot(t1, (-.20, .65))), tilt=np.linalg.norm(Wp+rot(b+math.radians(162), (.80, 0))-E-rot(t2, (-.70, .20))))
def grad(q, f, h=1e-5):
    o = []
    for i in range(3):
        a, b = list(q), list(q); a[i] += h; b[i] -= h; o.append((np.array(f(*a))-np.array(f(*b)))/2/h)
    return np.array(o)
JN = ('lift', 'stick', 'tilt'); AD = json.load(open(ROOT/'phase2/C_mining_tool/arm_data.json')); STK = {j: (AD['cylinders'][j]['pin_min'], AD['cylinders'][j]['pin_min']+AD['cylinders'][j]['stroke']) for j in JN}; mp = AD['mass_kg']['parts']
def poses(rs, zs, bs):
    for r in rs:
        for z in zs:
            for bd in bs:
                b = math.radians(bd); d = np.array([r, z])-rot(b, (LT, 0))-S; D = np.hypot(*d)
                if not abs(L1-L2)*1.02 < D < .985*(L1+L2): continue
                t1 = math.atan2(d[1], d[0])+math.acos((L1*L1+D*D-L2*L2)/2/L1/D); E = S+rot(t1, (L1, 0)); e = S+d-E; t2 = math.atan2(e[1], e[0])
                if not -56 <= math.degrees(b-t2) <= -9: continue
                L = length(t1, t2, b)
                if all(STK[j][0]-.001 <= L[j] <= STK[j][1]+.001 for j in JN): yield r, z, bd, (t1, t2, b)
G = 1.15
def dead(q):          # potential energy, J
    t1, t2, b = q; E, Wp, D = geom(*q); lb, ls = S+np.array([.54, -.59]), S+rot(t1, (2.20, -.38)); sb, sl = S+rot(t1, (-.20, .65)), E+rot(t2, (-.85, .38)); tb = E+rot(t2, (-.70, .20))
    return g*G*(mp['boom']*(S+rot(t1, (.52*L1, 0)))[1]+mp['hoses']*(S+rot(t1, (.6*L1, 0)))[1]+mp['liftcyl']*(lb+ls)[1]/2+mp['stickcyl']*(.6*sb+.4*sl)[1]+(mp['stick']+mp['guards'])*(E+rot(t2, (.42*L2, 0)))[1]+mp['tiltcyl']*(tb+.5*(Wp+rot(b+math.radians(162), (.80, 0))-tb))[1]+mp['hitch']*(Wp+rot(b, (.12, 0)))[1]+mp['cutter']*(Wp+rot(b, (LT-.75, 0)))[1])
PO = list(poses((4.4, 4.6, 4.75, 4.9, 5.05, 5.2, 5.3), np.r_[.425, .6:6.01:.3], np.arange(-85, 12, 5))); pr(f"{len(PO)} poses the strokes allow (clearance to the machine not checked)")
km = np.zeros(3); kr = np.zeros(3); hold = {}; Kd = []
for r, z, bd, q in PO:
    JL = np.array([[grad(q, lambda *a: length(*a)[j])[i] for j in JN] for i in range(3)])      # dL_j / dq_i
    JD = grad(q, lambda *a: geom(*a)[2])                                                        # dD / dq_i
    dq = np.linalg.inv(JL.T)                                                                   # dq / dL : column j
    for j, n in enumerate(JN):
        v = np.hypot(*(JD.T@dq[:, j])); km[j] = max(km[j], v/Ab[n]/6e4*1e3); kr[j] = max(kr[j], v/Aa[n]/6e4*1e3)
    Q = grad(q, lambda *a: dead(a)); F = np.linalg.solve(JL, Q)        # cylinder push that carries the dead weight
    for j, n in enumerate(JN):
        key = n+(' push' if F[j] > 0 else ' pull'); p = abs(F[j])/(Ab[n] if F[j] > 0 else Aa[n])/1e5
        if p > hold.get(key, (0,))[0]: hold[key] = (p, r, z, bd)
    c = [1.35/(CY[n][0]*1.2e9*(Ab[n]/CY[n][0]/max(length(*q)[n]-STK[n][0]+.05, .1)+Aa[n]/CY[n][0]/max(STK[n][1]-length(*q)[n]+.05, .1))) for n in JN]
    C = (JD.T@dq)@np.diag(c)@(JD.T@dq).T; Kd += [1/float(u@C@u) for u in (np.array([math.cos(a), math.sin(a)]) for a in np.radians((0, -30, -60, -90)))]
caps = [[11.3, 17.5, 15.3], [5.7, 9.1, 9.1]]; pr(f"drum mm/s per l/min, worst pose, bore side {km.round(2)}, rod side {kr.round(2)}")
pr(f"a jammed spool at B's caps: bore caps give {np.round(km*caps[0], 1)}, rod caps {np.round(kr*caps[1], 1)} mm/s; with +2 % of size (0.32/0.50/0.32 and 0.20 l/min): {np.round(km*(np.array(caps[0])+[.32, .5, .32]), 1)}, {np.round(kr*(np.array(caps[1])+.2), 1)}"); R['jam'] = [(km*caps[0]).tolist(), (kr*caps[1]).tolist()]
pr(f"stiffness at the drum, arm alone, {min(Kd)/1e6:.0f}-{max(Kd)/1e6:.0f} MN/m, middle {np.median(Kd)/1e6:.0f}")
Kbody = 1/(1/(8*5e6)+(3.5**2)/(8*5e6*2.1**2+14.8e6*2*sum(l['foot'][0]**2 for l in M['legs'])/2)); F0 = 91.7/1.25/math.sqrt(2)*1.0; FT = 79.1
RES = lambda x: math.hypot(x, min(x, FT))
for K in (np.median(Kd), max(Kd)):
    Ks = 1/(1/K+1/Kbody); d46, d100 = Ks*.025*.046/1e3, Ks*.025*.100/1e3; pr(f"  arm {K/1e6:.0f} with the body on its legs {Ks/1e6:.0f} MN/m: static push after 46 ms from {F0:.0f} kN: {F0+d46:.0f} (resultant {RES(F0+d46):.0f}); force trip alone at 75 kN + 100 ms {RES(75+d100):.0f}; at 100 kN (C's limiter.py today) {RES(100+d100):.0f} kN; limit 141"); R[f'jam push K{K/1e6:.0f}'] = [RES(F0+d46), RES(75+d100), RES(100+d100)]
RV = {'lift push': 130, 'stick push': 58, 'tilt push': 130, 'lift pull': 122, 'stick pull': 99, 'tilt pull': 51}
pr('dead load with 15 % growth: holding pressure, worst pose; factor to relief less 5 %; and with back pressure on the other side of the piston')
for k, (p, r, z, b) in sorted(hold.items()):
    n, sd = k.split(); ar = Aa[n]/Ab[n] if sd == 'push' else Ab[n]/Aa[n]; lo = .95*RV[k]; m = (lo-p)/ar; pr(f"  {k}: {p:.0f} bar at r {r}, z {z:.2f}, pitch {b}; relief {lo:.0f}+; factor {lo/p:.2f}; return pressure that stops the move {m:.0f} bar"); R['hold '+k] = [p, lo/p, m]
# return pressure on tilt while raising in 20 s
q0 = [q for r, z, b, q in PO if r == 4.75 and z < .5]; q1 = [q for r, z, b, q in PO if r == 4.75 and z > 5.9]
if q0 and q1: st = max(abs(length(*a)['tilt']-length(*b)['tilt']) for a in q0 for b in q1); fl = st*Ab['tilt']*1e3*3; pr(f"  tilt stroke in a full raise up to {st:.2f} m, so up to {fl:.0f} l/min from its bore in 20 s: CMA spool {16*(fl/200)**2:.0f} + holding valve {10*(fl/300)**2:.0f} + AV2 up to 8 + line and tank 3 = about {16*(fl/200)**2+10*(fl/300)**2+11:.0f} bar"); R['tilt return'] = 16*(fl/200)**2+10*(fl/300)**2+11
json.dump(R, open(pathlib.Path(__file__).with_name('arm_own.json'), 'w'), indent=1, default=float)
