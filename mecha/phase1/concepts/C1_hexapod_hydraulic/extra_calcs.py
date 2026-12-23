"""C1 hexapod, hydraulic: sums the common first-pass tool lacks (calculator P1-0.4).
Run:  python extra_calcs.py            (reads concept.yaml beside this file and mecha/00_master/params.yaml through firstpass)
All design values come from concept.yaml (key `design` holds the extras firstpass ignores). kN, m, t, bar, kW unless named."""
import sys, os, math, copy, json, pathlib, yaml, time
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # one thread per worker process
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'common'))
import numpy as np, firstpass as fp, scipy.sparse as sp
from multiprocessing import Pool
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
C = yaml.safe_load(open(HERE/'concept.yaml')); D = C['design']; P = fp.P; G = fp.G; LIM = P['structure_common']
M, CGW = fp.masses(C, 'walk'); W = M*G/1000; LG = C['leg_geometry']
a, b, cx, H, R0 = (LG[k] for k in ('femur_m', 'tibia_m', 'coxa_m', 'femur_joint_height_m', 'nominal_reach_m'))
IDS = [l['id'] for l in C['legs']]; F0 = np.array([l['foot'] for l in C['legs']], float); YAW = np.array([D['yaw_axis_xy'][i] for i in IDS], float)
LEV = math.radians(C['body_level_capability_deg']); FH = P['calc']['horiz_to_vert_leg_load']; DYN = P['calc']['leg_dynamic_factor']; ACC = P['calc']['walk_accel_g']
hc, kc, yc = D['hip_cyl'], D['knee_cyl'], D['yaw_cyl']; SUMMARY = {}
def head(t): print('\n'+'='*4, t)
def unit(az): return np.array([math.cos(az), math.sin(az)])

# ---------- leg kinematics (vectorised) ----------
def rot(x, y, t): return x*np.cos(t)-y*np.sin(t), x*np.sin(t)+y*np.cos(t)
def leg(r, z):
    """foot r, z from hip joint (z negative = below), knee up. Same solution as firstpass.ik"""
    r, z = np.asarray(r, float), np.asarray(z, float); d = np.hypot(r, z); bad = (d >= .985*(a+b)) | (d <= abs(a-b)*1.02)
    t1 = np.arctan2(z, r)+np.arccos(np.clip((a*a+d*d-b*b)/(2*a*d), -1, 1)); kr, kz = a*np.cos(t1), a*np.sin(t1)
    t2 = np.arctan2(z-kz, r-kr); p1 = hc['pin_coxa']; q1 = rot(*hc['pin_femur'], t1); p2 = rot(kc['pin_femur'][0]-a, kc['pin_femur'][1], t1); q2 = rot(*kc['pin_tibia'], t2)
    def cyl(p, q): dx, dz = q[0]-p[0], q[1]-p[1]; L = np.hypot(dx, dz); return L, (q[0]*dz-q[1]*dx)/L
    (l1, m1), (l2, m2) = cyl(p1, q1), cyl(p2, q2); return dict(bad=bad, t1=t1, t2=t2, kr=kr, kz=kz, l1=l1, m1=m1, l2=l2, m2=m2)
def areas(c): A = math.pi/4*c['bore']**2; return A, A-math.pi/4*c['rod']**2
def bar(F, c, n): A, Ar = areas(c); return np.where(F > 0, F/A, -F/Ar)/n/100    # F kN thrust (+ push) shared by n cylinders
def forces(r, z, fv, fr, L=None):
    """cylinder thrusts (pair) for foot load fv up, fr outward"""
    L = L or leg(r, z); return -(fv*r-fr*z)/L['m1'], -(fv*(r-L['kr'])-fr*(z-L['kz']))/L['m2']
def yaw_arm(psi): return yc['crank']*np.cos(psi)                       # two opposed cylinders on one crank

# ---------- 1 sway path: exact optimum by linear programming ----------
def edges(p): return ConvexHull(p).equations                            # n.x+c <= 0 inside
def foot_x(g, t):
    """fore-aft foot offset (m) and swing fraction (or -1) of every leg at cycle fraction t; swing fills `beta` of each phase"""
    be = g['beta']; N = len(g['phases']); x = np.zeros(6); s = -np.ones(6); st = 1-be/N
    for j, i in enumerate(g['phases']):
        k = IDS.index(i[0]); since = (t-(j+be)/N) % 1
        if since < st: x[k] = g['stride_m']*st*(.5-since/st)
        else: s[k] = (since-st)/(be/N); x[k] = g['stride_m']*st*(trap(s[k])-.5)
    return x, s
def trap(y, r=0.3):
    v = 1/(1-r); return v*y*y/2/r if y < r else (v*(y-r/2) if y < 1-r else 1-v*(1-y)**2/2/r)
def path(g, slope_deg, nt=48, naz=24):
    """body sway path with least peak body speed (pump flow) and least excursion that keeps the CoG >= margin_target inside the feet left after losing ANY stance leg, at every instant and
    slope direction, with 0.05 g; sway acceleration limited. Holds both for the timed foot motion and for firstpass's phase-end feet."""
    T = g['stride_m']/g['speed']; dt = T/nt; th = math.radians(slope_deg); lean = max(0, th-LEV); off = CGW[2]*((math.tan(lean) if slope_deg else 0)+ACC)
    ro, co, va, rh = [], [], [], []; Z = 2*nt
    def add(c, v): ro.extend([len(rh)]*len(c)); co.extend(k for k, _ in c); va.extend(x for _, x in c); rh.append(v)
    AZ = [unit(z) for z in np.arange(naz)*2*math.pi/naz]; SQ = [np.eye(2)-(1-math.cos(th))*np.outer(u, u) for u in AZ]
    def stay(k, feet):
        for x in range(len(feet)):
            p = np.delete(feet, x, 0)
            for u, sq in zip(AZ, SQ):
                for e in edges(p@sq): add([(2*k, e[0]), (2*k+1, e[1])], -e[2]-e[:2]@(off*u+CGW[:2])-g['margin_target_m'])
    for k in range(nt):
        x, s = foot_x(g, (k+.5)/nt); st = s < 0; stay(k, (F0+np.c_[x, 0*x])[st])
        ph = int(k*6/nt)
        if k == int((ph+g['beta']/2)/6*nt):
            for fr in (0, 1):
                f = fp.gait_feet({'gait': g, 'legs': C['legs']}, ph, fr); stay(k, np.array(list(f.values())))
        n, m = (k+1) % nt, (k-1) % nt
        for q in range(12):
            d = unit(q*math.pi/6)
            add([(2*n, d[0]), (2*n+1, d[1]), (2*m, d[0]), (2*m+1, d[1]), (2*k, -2*d[0]), (2*k+1, -2*d[1])], g['sway_acc_m_s2']*dt*dt*.966)
            add([(2*n, d[0]), (2*n+1, d[1]), (2*k, -d[0]), (2*k+1, -d[1]), (Z+1, -dt)], -d[0]*g['speed']*dt)      # Z+1 = peak body speed
            add([(2*k, d[0]), (2*k+1, d[1]), (Z, -1)], 0)
    q = linprog(np.r_[np.zeros(Z), g.get('sway_weight', .3), 1], A_ub=sp.csr_matrix((va, (ro, co)), shape=(len(rh), Z+2)), b_ub=rh, bounds=[(None, None)]*(Z+2), method='highs')
    if not q.success: return None
    p = q.x[:Z].reshape(nt, 2); g['shift'] = [np.round(p[int((k+g['beta']/2)/6*nt)], 3).tolist() for k in range(6)]; return p
def sway_at(p, t):
    n = len(p); y = t*n-.5; k = math.floor(y); f = y-k; q = [p[(k+j) % n] for j in (-1, 0, 1, 2)]     # uniform cubic B-spline: smooth, never outside the LP points
    return ((1-f)**3*q[0]+(3*f**3-6*f*f+4)*q[1]+(-3*f**3+3*f*f+3*f+1)*q[2]+f**3*q[3])/6

# ---------- 2 timed gait: margins, pressures, leg-lost loads, flow, power ----------
def lean_matrix(u, lean):
    ax = np.array([-u[1], u[0], 0]); K = np.array([[0, 0, ax[1]], [0, 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+math.sin(lean)*K+(1-math.cos(lean))*K@K
def state(g, p, t, az, slope, lift):
    th = math.radians(slope); lean = max(0, th-LEV); u = unit(az); sq = np.eye(2)-(1-math.cos(th))*np.outer(u, u); Rb = lean_matrix(u, lean)
    x, s = foot_x(g, t); q = (F0+np.c_[x, 0*x]-sway_at(p, t))@sq; h = np.array([0 if y < 0 else lift*trap(2*y if y < .5 else 2-2*y) for y in s])
    wp = np.c_[q, -math.tan(th)*q@u+h]; bp = wp@Rb                        # body frame: ground plane tilts up to LEV under a level body
    d = bp[:, :2]-YAW; dn = np.linalg.norm(d, axis=1); r = dn-cx; z = bp[:, 2]-H; n0 = F0-YAW; psi = np.arctan2(n0[:, 0]*d[:, 1]-n0[:, 1]*d[:, 0], (n0*d).sum(1))
    up = Rb.T@np.array([0, 0, 1.]); er = d/dn[:, None]; return dict(stance=s < 0, q=q, cg=(Rb@CGW)[:2], r=r, z=z, psi=psi, fz=up[2], fr=er@up[:2], L=leg(r, z), u=u)
def share(pts, q, coef):
    """static equilibrium of W on the surviving feet that minimises the highest cylinder pressure (bar); coef = bar per kN of each leg.
    Reliefs let legs yield, so any safe equilibrium found is a valid lower bound on what the machine can hold."""
    n = len(pts); A = np.vstack([np.ones(n), pts.T]); rhs = W*np.array([1, *q])
    if n == 4:
        f0 = np.linalg.lstsq(A, rhs, rcond=None)[0]; v = np.linalg.svd(A)[2][-1]; s = [0.]
        for i in range(4):
            if abs(v[i]) > 1e-9: s.append(-f0[i]/v[i])
            for j in range(i):
                dn = coef[i]*v[i]-coef[j]*v[j]
                if abs(dn) > 1e-12: s.append((coef[j]*f0[j]-coef[i]*f0[i])/dn)
        f = f0+np.outer(s, v); ok = (f > -1e-6).all(1)
        if not ok.any(): return 999., f0
        m = np.where(ok, (f*coef).max(1), 9e9); k = int(m.argmin()); return m[k], f[k]
    r = linprog(np.r_[np.zeros(n), 1], A_ub=np.hstack([np.diag(coef), -np.ones((n, 1))]), b_ub=np.zeros(n), A_eq=np.hstack([A, np.zeros((3, 1))]), b_eq=rhs, bounds=[(0, None)]*(n+1), method='highs')
    return (r.x[-1], r.x[:-1]) if r.success else (999., np.zeros(n))
def coefs(S):
    a1, a2 = forces(S['r'], S['z'], S['fz'], S['fr'], S['L']); return np.maximum(bar(a1, hc, 2), bar(a2, kc, 2))
def one_az(arg):
    """everything at one slope heading"""
    g, p, slope, az, lift, dt, nt = arg; T = g['stride_m']/g['speed']; o = dict(mar=9, lost=9, plost=(0,), flost=0, pw=0, f=0, bad=0, poses=[], sw=[], Q=[]); u = unit(az); off = ACC*CGW[2]*u
    for k in range(nt):
        S = state(g, p, (k+.5)/nt, az, slope, lift); st = np.where(S['stance'])[0]; q = S['cg']; o['bad'] += int(S['L']['bad'].sum()); c = coefs(S)
        o['mar'] = min(o['mar'], fp.margin(S['q'][st], q+off)); f = fp.loads(S['q'][st], q+off, W)*DYN; o['f'] = max(o['f'], f.max()); o['pw'] = max(o['pw'], (f*c[st]).max())
        o['poses'] += [(S['r'][i], S['z'][i], S['psi'][i]) for i in st]; o['sw'] += [(S['r'][i], S['z'][i], S['psi'][i]) for i in range(6) if i not in st]
        for x in st:
            s2 = [i for i in st if i != x]; m = fp.margin(S['q'][s2], q+off); o['lost'] = min(o['lost'], m)
            if len(s2) == 4 or k % 4 == 0:
                pr, fl = share(S['q'][s2], q+off, c[s2]); o['flost'] = max(o['flost'], float(fl.max()))
                if pr > o['plost'][0]: o['plost'] = (float(pr), IDS[x], round((k+.5)/nt, 2), round(math.degrees(az)), round(float(fl.max())))
    prev = None
    for t in np.arange(0, T+dt/2, dt) if dt else []:                      # flow: two pressure rails, loaded legs on one, swinging legs on the other
        S = state(g, p, (t/T) % 1, az, slope, lift); L = S['L']; st = S['stance']; lens = np.c_[L['l1'], L['l2'], yc['crank']*np.sin(S['psi'])]
        f = np.zeros(6); f[st] = fp.loads(S['q'][st], S['cg'], W); a1, a2 = forces(S['r'], S['z'], f*S['fz'], f*S['fr'], L); sm = D['leg_swing_moment_kNm']
        a1 = np.where(st, a1, sm/L['m1']); a2 = np.where(st, a2, .25*sm/L['m2']); ty = D['walk_drag_g']*W/st.sum()*(S['r']+cx)/yaw_arm(S['psi'])
        if prev is not None:
            Q = {'stance': 0., 'swing': 0.}; pr = {'stance': 40., 'swing': 40.}
            for i in range(6):
                rail = 'stance' if st[i] else 'swing'
                for j, (cy, F) in enumerate(((hc, a1[i]), (kc, a2[i]), (yc, 0))):
                    v = (lens[i, j]-prev[i, j])/dt; A, Ar = areas(cy); n = 2 if st[i] else D['swing_cylinders_driven']; ex = A-Ar if not st[i] and D['swing_regeneration'] else A
                    if j == 2: Q[rail] += abs(v)*(ex+Ar)/2*6e4; pr[rail] = max(pr[rail], ty[i]/((A+Ar)/2)/100 if st[i] else D['yaw_swing_bar']); continue
                    push = v*F > 0; Q[rail] += n*abs(v)*(ex if v > 0 else Ar)*6e4*(1 if push else D['overrun_flow_factor'])
                    if push: pr[rail] = max(pr[rail], float(bar(F, cy, n))*(A/ex if v > 0 else 1))
            o['Q'].append((Q['stance'], Q['swing'], sum(Q[x]*(pr[x]+D['ls_margin_bar'])/600 for x in Q)/D['pump_efficiency']))
        prev = lens
    return o
def simulate(name, g, slope, pool, lift=None, dt=.06, naz=24, nt=48, p=None):
    p = path(g, slope) if p is None else p
    if p is None: print(name, 'NO SWAY PATH meets the margin at this speed'); return None
    lift = lift or g['lift_m']; az = np.arange(naz)*2*math.pi/naz; O = pool.map(one_az, [(g, p, slope, z, lift, dt if i % 3 == 0 else 0, nt) for i, z in enumerate(az)])
    T = g['stride_m']/g['speed']; t = np.linspace(0, 1, 400, endpoint=False); y = np.array([sway_at(p, x) for x in t]); v = np.gradient(y, T/400, axis=0)[2:-2]; ac = np.gradient(v, T/400, axis=0)[2:-2]
    o = dict(speed=g['speed'], path=p, sway=float(np.linalg.norm(y, axis=1).max()), mar=min(x['mar'] for x in O), lost=min(x['lost'] for x in O), plost=max((x['plost'] for x in O), key=lambda x: x[0]), flost=max(x['flost'] for x in O), pw=max(x['pw'] for x in O), f=max(x['f'] for x in O),
             bad=sum(x['bad'] for x in O), poses=np.array(sum((x['poses'] for x in O), [])), sw=np.array(sum((x['sw'] for x in O), [])), Q=np.array(sum((x['Q'] for x in O), [])).reshape(-1, 3))
    print(f"\n{name}: {slope} deg, {g['speed']} m/s, stride {g['stride_m']} m, cycle {T:.1f} s, swing {g['beta']*T/6:.2f} s, lift {lift} m; body sway up to {o['sway']:.2f} m, {np.linalg.norm(ac, axis=1).max():.2f} m/s2, body speed up to {np.linalg.norm(v+[g['speed'], 0], axis=1).max():.2f} m/s; infeasible poses {o['bad']}")
    print(f"  margin {o['mar']:.2f} m; after losing any stance leg {o['lost']:+.3f} m (0.05 g, {naz} slope directions, {nt} instants)")
    print(f"  after the loss: best static split needs {o['plost'][0]:.0f} bar (lose {o['plost'][1]} at {o['plost'][2]} of cycle, slope {o['plost'][3]} deg, {o['plost'][4]} kN on the worst leg); highest leg load in any of these splits {o['flost']:.0f} kN; relief {LIM['cylinder_relief_bar']} bar")
    print(f"  normal walking: leg load {o['f']:.0f} kN incl. x{DYN}, pressure at that actual load {o['pw']:.0f} bar; stance reach {o['poses'][:,0].min():.2f}-{o['poses'][:,0].max():.2f} m, foot {o['poses'][:,1].min():.2f} to {o['poses'][:,1].max():.2f} m from hip joint, yaw +/-{math.degrees(abs(o['poses'][:,2]).max()):.0f} deg")
    if len(o['Q']):
        o['Qtot'] = float((o['Q'][:, 0]+o['Q'][:, 1]).max()); o['Pavg'] = float(o['Q'][:, 2].mean()); o['Pw'] = float(o['Q'][:, 2].max()); o['Q95'] = float(np.percentile(o['Q'][:, 0]+o['Q'][:, 1], 95)); o['Qm'] = float((o['Q'][:, 0]+o['Q'][:, 1]).mean())
        print(f"  flow: stance rail {o['Q'][:,0].max():.0f}, swing rail {o['Q'][:,1].max():.0f}, together peak {o['Qtot']:.0f} (95 % of time below {o['Q95']:.0f}, mean {o['Qm']:.0f}) l/min; pump shaft power mean {o['Pavg']:.0f}, peak {o['Pw']:.0f} kW")
    return o

def lost(arg):
    sl, g, lev, dx, dy = arg; c = copy.deepcopy(C); c['gait'] = g; c['body_level_capability_deg'] = lev or c['body_level_capability_deg']
    for m in c['masses']:
        for k in ('pos', 'pos_walk'):
            if k in m: m[k] = [m[k][0]+dx, m[k][1]+dy, m[k][2]]
    return fp.walking(c)[0]['slope25' if sl else 'level']['min_margin_after_losing_a_stance_leg_m']
def robustness(fv, pmax, pool):
    print('\n  HOW THIN IS THE LEG-LOSS MARGIN (firstpass margin, m)'); lg = D['gaits']['level']; gs = C['gait']; gl = dict(stride_m=lg['stride_m'], phases=lg['phases'], body_shift_xy_per_phase=lg['shift']); z = dict(body_shift_xy_per_phase=[[0, 0]]*6)
    off = ((.05, 0), (-.05, 0), (0, .05), (0, -.05)); r = pool.map(lost, [(1, gs, 0, *o) for o in off]+[(0, gl, 0, *o) for o in off]+[(1, gs, v, 0, 0) for v in (22, 21, 20)]+[(0, {**gl, **z}, 0, 0, 0), (1, {**gs, **z}, 0, 0, 0)], chunksize=1)
    print(f"  CoG 0.05 m off, worst direction: slope {min(r[:4]):+.3f}, level {min(r[4:8]):+.3f}; slope with levelling 22 / 21 / 20 deg: {r[8]:+.3f} / {r[9]:+.3f} / {r[10]:+.3f}")
    for n, sl, g in (('level', 0, lg), ('25 deg', 1, D['gaits']['slope'])):                # hand estimate: sway missing, lifted foot catches the machine on ground 0.15 m low
        e = -r[11+sl]; lv = D['catch_lever_m']; ph = math.atan((g['lift_m']+LIM['leg_lost_ground_drop_m'])/lv); E = W*(e*math.sin(ph)+CGW[2]*(1-math.cos(ph))); Fr = fv*LIM['cylinder_relief_bar']/pmax; Fs = W*(e*math.cos(ph)+CGW[2]*math.sin(ph))/lv; s = E/(Fr-Fs)
        print(f"  NO SWAY, {n}: margin {-e:+.3f} m; lifted foot {lv} m beyond the tipping edge lands at {math.degrees(ph):.1f} deg, {E:.0f} kJ, leg gives {s:.2f} m at relief ({Fr:.0f} kN), final tilt {math.degrees(ph+s/lv):.1f} deg (limit 10)")

# ---------- 3 cylinder sizing at the design leg load, every pose ----------
def sizing(R, sims):
    head(f"3 LEG CYLINDERS AT THE DESIGN LEG LOAD (limit {LIM['cylinder_design_pressure_bar']} bar)")
    fv = R['walking']['worst_leg_vertical_kN']; fh = fv*FH; j = R['joints']; near, far = j['stance_reach_range_m']; hz = j['levelling_foot_height_range_m']/2
    act = np.vstack([s['poses'] for s in sims]); grid = np.array([(r, -(H+dz), 0) for r in (R0, near, far) for dz in np.linspace(-hz, hz, 13)]); res = {}
    allp = np.vstack([act]+[s['sw'] for s in sims]+[grid]); L = leg(allp[:, 0], allp[:, 1]); print(f"load {fv} kN vertical with {fh:.0f} kN horizontal in the worst direction; torques hip {j['hip_pitch_kNm']}, knee {j['knee_kNm']}, yaw {j['hip_yaw_kNm']} kNm (firstpass)")
    for n, X in (('actual gait poses', act), ('firstpass near/nominal/far reach x full height range', grid)):
        Lx = leg(X[:, 0], X[:, 1]); h = k = 0
        for s in (-1, 1): f1, f2 = forces(X[:, 0], X[:, 1], fv, s*fh, Lx); h = max(h, bar(f1, hc, 2).max()); k = max(k, bar(f2, kc, 2).max())
        A, Ar = areas(yc); y = (fh*(X[:, 0]+cx)/yaw_arm(X[:, 2])/(A+Ar)/100).max(); y = max(y, j['hip_yaw_kNm']/yaw_arm(np.abs(act[:, 2]).max())/(A+Ar)/100); res[n] = (h, k, y)
        T1 = max(np.abs(fv*X[:, 0]-s*fh*X[:, 1]).max() for s in (-1, 1)); print(f"  {n}: hip {h:.0f}, knee {k:.0f}, yaw {y:.0f} bar; hip torque up to {T1:.0f} kNm; {int(Lx['bad'].sum())} infeasible")
    for n, c, l, m, p in (('hip', hc, L['l1'], L['m1'], 0), ('knee', kc, L['l2'], L['m2'], 1)):
        pmax = max(v[p] for v in res.values()); I = math.pi/64*c['rod']**4; F = pmax*100*areas(c)[0]
        print(f"  {n} 2 x {c['bore']*1e3:.0f}/{c['rod']*1e3:.0f}: arm {abs(m).min():.2f}-{abs(m).max():.2f} m; length {l.min():.2f}-{l.max():.2f} m, travel {l.max()-l.min():.2f} of {c['stroke']} m, closed length less stroke {l.min()-c['stroke']:.2f} m; rod Euler factor {math.pi**2*210e6*I/l.max()**2/F:.1f} on full length")
    SUMMARY.update(hip_bar=round(float(max(v[0] for v in res.values()))), knee_bar=round(float(max(v[1] for v in res.values()))), yaw_bar=round(float(max(v[2] for v in res.values()))))
    # beam stress along femur and tibia: cylinder pulls included, in-plane bending + axial + side bending + torsion
    head(f"4 LEG STEEL AT THE DESIGN LEG LOAD (limit {LIM['weld_design_stress_mpa']} MPa, 45 deg horizontal load steps)"); s = D['leg_sections']; X = np.unique(np.round(np.vstack([act[:, :2], grid[:, :2]]), 1), axis=0); Lx = leg(X[:, 0], X[:, 1]); X = X[~Lx['bad']]; Lx = leg(X[:, 0], X[:, 1])
    def sec(h, w, t): I = (w*h**3-(w-2*t)*(h-2*t)**3)/12; J = (h*w**3-(h-2*t)*(w-2*t)**3)/12; return 2*w*t+2*(h-2*t)*t, I/(h/2), J/(w/2), 2*(h-t)*(w-t)*t
    worst = {}
    for az in np.arange(0, 360, 45):
        fr, ft = fh*math.cos(math.radians(az)), fh*math.sin(math.radians(az)); F1, F2 = forces(X[:, 0], X[:, 1], fv, fr, Lx)
        for part, ln, th_ in (('femur', a, Lx['t1']), ('tibia', b, Lx['t2'])):
            e = s[part+'_axis_offset']; c_, s_ = np.cos(th_), np.sin(th_)
            for x in np.linspace(.02, ln-(.02 if part == 'femur' else .35), 9):
                # forces on the outboard body, in link axes (along, across) with their points relative to the section centre
                pts = []; o_ = (0, 0) if part == 'femur' else (Lx['kr'], Lx['kz'])
                def loc(px, pz): return (px-o_[0])*c_+(pz-o_[1])*s_-x, -(px-o_[0])*s_+(pz-o_[1])*c_-e
                pts.append((*loc(X[:, 0], X[:, 1]), fr*c_+fv*s_, -fr*s_+fv*c_))
                def cylf(F, p, q): dx, dz = q[0]-p[0], q[1]-p[1]; l = np.hypot(dx, dz); return F*dx/l, F*dz/l
                p1, q1 = hc['pin_coxa'], rot(*hc['pin_femur'], Lx['t1']); kp = rot(kc['pin_femur'][0]-a, kc['pin_femur'][1], Lx['t1']); p2 = (Lx['kr']+kp[0], Lx['kz']+kp[1]); kq = rot(*kc['pin_tibia'], Lx['t2']); q2 = (Lx['kr']+kq[0], Lx['kz']+kq[1])
                if part == 'femur' and x < hc['pin_femur'][0]: fx, fz = cylf(F1, p1, q1); pts.append((*loc(*q1), fx*c_+fz*s_, -fx*s_+fz*c_))
                if part == 'femur' and x > kc['pin_femur'][0]: fx, fz = cylf(F2, p2, q2); pts.append((*loc(*q2), fx*c_+fz*s_, -fx*s_+fz*c_))
                N = sum(q[2] for q in pts); Mv = sum(q[0]*q[3]-q[1]*q[2] for q in pts); la, lc = pts[0][:2]; k_ = 1-(1-s['tibia_taper'])*x/ln if part == 'tibia' else 1
                hh, w, t = s[part]; A, Z1, Z2, Wt = sec(hh*k_, w, t); sg = abs(N)/A+abs(Mv)/Z1+abs(ft*la)/Z2; tau = abs(ft*lc)/Wt; vm = np.sqrt(sg**2+3*tau**2)/1000; i = int(vm.argmax())
                if vm[i] > worst.get(part, (0,))[0]: worst[part] = (float(vm[i]), round(float(x), 2), float(abs(Mv[i])), float(abs(ft*la[i])), float(abs(ft*lc[i])), float(N[i]), X[i].tolist())
    for q, v in worst.items(): print(f"  {q} box {s[q]} m: {v[0]:.0f} MPa at {v[1]} m from its inner joint (bending {v[2]:.0f}, side bending {v[3]:.0f}, twist {v[4]:.0f} kNm, axial {v[5]:.0f} kN; foot at {v[6]})"); SUMMARY[q+'_MPa'] = round(v[0])
    return res
def legmass(fv):
    head('5 LEG MASS BUILD-UP (kg, one leg, before the 15 % growth added by firstpass)'); rho = 7850; s = D['leg_sections']; tot = 0
    def ar(h, w, t): return 2*w*t+2*(h-2*t)*t
    rows = [(f"femur box {s['femur']} m x {a} m, x{s['femur_lug_factor']} for lugs, bosses, diaphragms", ar(*s['femur'])*a*rho*s['femur_lug_factor']),
            (f"tibia box {s['tibia']} m tapering to {s['tibia_taper']} depth, x{s['tibia_lug_factor']}, plus knee crank", (ar(*s['tibia'])+ar(s['tibia'][0]*s['tibia_taper'], *s['tibia'][1:]))/2*(b-.35+.5)*rho*s['tibia_lug_factor']),
            ('coxa fork, kingpin, 2 bushings, yaw crank (weldment, geometry est.)', s['coxa_kg']), (f"foot dia {math.sqrt(4*C['foot_area_m2']/math.pi):.2f} m, 35 mm plate, ribs, cleats, ball ankle", C['foot_area_m2']*0.035*rho+s['foot_extra_kg']),
            ('pins and bearings', s['pins_kg']), ('holding valves, rail selector, hoses, sensors, guards', s['services_kg'])]
    for n, c in (('hip', hc), ('knee', kc), ('yaw', yc)):
        od = c['bore']*c['tube_od_ratio']; m = rho*(math.pi/4*(od**2-c['bore']**2)*(c['stroke']+.35)+math.pi/4*c['rod']**2*(c['stroke']+.30))+c['ends_kg']; oil = math.pi/4*c['bore']**2*c['stroke']*870*.8
        rows.append((f"2 x {n} cylinder {c['bore']*1e3:.0f}/{c['rod']*1e3:.0f}x{c['stroke']*1e3:.0f} at {m:.0f} kg + oil", 2*(m+oil)))
    for n, m in rows: tot += m; print(f'  {m:6.0f}  {n}')
    y = [m['kg'] for m in C['masses'] if m['name'].startswith('leg ')]; print(f'  {tot:6.0f}  TOTAL; concept.yaml carries {y[0]} kg per leg, {len(y)} legs = {sum(y)} kg'); SUMMARY.update(leg_kg=round(tot))

# ---------- 6 arm, waist, slew relief ----------
def arm_waist():
    head('6 CUTTING ARM, WAIST AND PASSIVE SLEW RELIEF'); A = D['arm']; t = C['tool']; Fs = t['max_cutting_force_kN']*P['cutting_model']['tool_dynamic_factor']; Fw = fp.working_force_kN(t)*P['cutting_model']['tool_dynamic_factor']
    sh = np.array(A['shoulder_xz']); ax = np.array(C['slew']['axis'], float); links = (A['boom_m'], A['stick_m'], A['tool_m']); worst = 0; need = {'work': 0, 'stall': 0}; slip = (9e9,); th = math.radians(P['site']['slope_mine_deg']['value']); mu = P['site']['mu_mine']['value']
    feet = np.array([l['foot'] for l in C['legs']], float); mu_s = [m for m in C['masses'] if m.get('slews')]; ms = 1.15*sum(m['kg'] for m in mu_s)/1000
    for n, p in t['cut_points'].items():
        psi = fp.heading(C, p); f = np.array([math.cos(psi), math.sin(psi), 0]); c = np.array(p)-f*t['drum_diameter_m']/2; rad = float((c[:2]-ax)@f[:2]); tgt = np.array([rad-(sh[0]-ax[0]), c[2]-sh[1]]); ok = []
        for ph in range(-90, 91, 5):
            wr = tgt-links[2]*unit(math.radians(ph)); d = np.linalg.norm(wr); q = (links[0]**2+links[1]**2-d*d)/(2*links[0]*links[1])
            if -1 < q < 1 and 50 <= math.degrees(math.acos(q)) <= 165: ok.append(ph)
        mom = Fs*math.sqrt(2)*np.linalg.norm(tgt); worst = max(worst, mom); cg = fp.cog_slewed(C, psi); r = np.array(p[:2])-ax; cgs = 1.15*sum(m['kg']*(np.array(m.get('pos_mine', m['pos']))[:2]-ax) for m in mu_s)/1000/ms
        grav = ms*G*math.sin(th)*np.linalg.norm(cgs)
        for k, F in (('work', Fw), ('stall', Fs)): need[k] = max(need[k], max(abs(r[0]*v[1]-r[1]*v[0]) for _, v in fp.tool_forces(t, -f, F, 1.0, 'axis_horizontal'))+grav)
        side = np.array([-f[1], f[0], 0])                              # sideways push by the slew drive at the tool, slope in every direction: force at which the feet slip
        for az in np.radians(np.arange(0, 360, 30)):
            g = M*G/1000*np.array([math.sin(th)*math.cos(az), math.sin(th)*math.sin(az), -math.cos(th)]); lo, hi = 0., 600.
            for sg in (-1, 1):
                lo, hi = 0., 600.
                for _ in range(9):
                    m = (lo+hi)/2; F = sg*m*side; Rr = g+F; Mo = np.cross(cg, g)+np.cross(p, F); q = np.array([Mo[1], -Mo[0]])/-Rr[2]
                    if fp.margin(feet, q) > 0 and fp.slide_fos(feet, mu*fp.loads(feet, q, -Rr[2]), Rr[:2], Mo[2]) > 1: lo = m
                    else: hi = m
                T_ = lo*float(np.dot(r, f[:2]))
                if T_ < slip[0]: slip = (T_, n, lo)
        print(f"  {n:16} slew {math.degrees(psi):6.1f} deg, arm radius {np.linalg.norm(tgt):.2f} m, tool pitch that reaches {min(ok) if ok else None}..{max(ok) if ok else None} deg")
    c = D['boom_cyl']; n1 = worst+A['weight_moment_kNm']; cap = c['n']*LIM['cylinder_relief_bar']*100*areas(c)[0]*c['arm_m']; print(f"  boom cylinders {c['n']} x {c['bore']*1e3:.0f}/{c['rod']*1e3:.0f}, arm {c['arm_m']} m: {cap:.0f} kNm at {LIM['cylinder_relief_bar']} bar vs worst stall + weight {n1:.0f} kNm")
    w = D['waist']; T = w['n']*w['T2_exc_kNm']*w['ring_pitch_m']/w['pinion_pitch_m']; rl = w['slew_relief_kNm']
    print(f"  slew torque needed: working {need['work']:.0f}, stall {need['stall']:.0f} kNm (10 % side force and 10 deg slope included); {w['n']} drives give {T:.0f} kNm at excavator rating")
    print(f"  slew torque that slides or tips the machine through the tool: {slip[0]:.0f} kNm (at {slip[1]}, {slip[2]:.0f} kN sideways); passive crossover relief set at {rl} kNm: {'ABOVE stall need and BELOW the sliding limit by x%.2f' % (slip[0]/rl) if need['stall'] < rl < slip[0] else 'DOES NOT FIT'}"); SUMMARY.update(slew_need=round(need['stall']), slew_slip=round(slip[0]))

# ---------- 7 hydraulics, engine, cooling, fuel ----------
def powertrain(R, lv, sl):
    head('7 HYDRAULICS, ENGINE, COOLING'); d = C['drive']; E = D['engine']; p = R['power']; t = C['tool']; U = D['pumps']; n = E['cut_rpm']*U['splitter_ratio']; q1 = U['cc_each']*n*.95/1000; qw = max(lv['Qtot'], sl['Qtot']); eta = d['engine_to_drive_efficiency']; acc = D['accumulator_l']
    print(f"  walking peak flow {qw:.0f} l/min (95 % of time below {max(lv['Q95'], sl['Q95']):.0f}); {U['count']} pumps {U['model']} of {U['cc_each']} cc at {n:.0f} rpm x 0.95 = {U['count']*q1:.0f} l/min; cutter takes one pump ({q1:.0f} l/min vs 290-330 recommended)")
    for n_, o in (('level', lv), ('25 deg', sl)):                       # short peaks above pump flow or engine power come from the accumulators
        rq = bq = rp = bp = 0
        for q in o['Q']: rq = max(0, rq+(q[0]+q[1]-U['count']*q1)*.06/60); bq = max(bq, rq); rp = max(0, rp+(q[2]+d['aux_kW']-E['kW']*eta)*.06); bp = max(bp, rp)
        print(f"  {n_}: accumulators must cover {bq:.1f} l above pump flow and {bp:.0f} kJ above engine power in the worst step; fitted {acc} l nominal, about {acc*.3:.0f} l and {acc*.3*20:.0f} kJ usable at 200 bar")
    print(f"  shaft: cutting {p['cutting_kW']/eta:.0f}; level walk mean {(lv['Pavg']+d['aux_kW'])/eta:.0f}, peak {(lv['Pw']+d['aux_kW'])/eta:.0f}; 25 deg mean {(sl['Pavg']+d['aux_kW'])/eta:.0f}, peak {(sl['Pw']+d['aux_kW'])/eta:.0f} kW; common tool {p['engine_shaft_kW_needed']} kW; engine {E['model']} {E['kW']} kW")
    print(f"  implied walking efficiency on the common resistance model: level {W*lv['speed']*P['calc']['specific_resistance']/lv['Pavg']:.2f} (concept.yaml uses {d['actuation_efficiency']})")
    qw_ = lv['Pavg']+5; qc = t['power_kW']/d['tool_drive_efficiency']-t['power_kW']+d['hold_kW']+t['power_kW']*.06; dT = 80-P['site']['temp_c']['max']-5
    f2 = p['shift_fuel_L']+P['duty']['shift_h']*P['duty']['time_split']['repositioning_walking']*max(0, lv['Pavg']+d['aux_kW']-p['walk_level_kW'])/eta*P['calc']['diesel_sfc_kg_kwh']/P['calc']['diesel_density_kg_l']
    print(f"  oil heat: cutting {qc:.0f}, level walking {qw_:.0f} kW; cooler {D['oil_cooler_kW']} kW at 80 deg C oil, 35 deg C air = {D['oil_cooler_kW']/dT:.1f} kW/K\n  fuel {p['shift_fuel_L']} L/shift (firstpass), {f2:.0f} L with my walking power; tank {D['fuel_tank_l']} L = {D['fuel_tank_l']/f2:.2f} shifts"); SUMMARY.update(oil_heat=round(qw_), Q=round(qw), fuel=round(f2))
    g = D['gaits']['level']; ts = g['beta']*g['stride_m']/g['speed']/6; vf = g['stride_m']/ts/.7; I = 1.15*C['masses'][0]['kg']*D['leg_gyration_m']**2/1000; To = I*vf/(.3*ts)/(R0+cx)
    print(f"  level swing: foot peaks at {vf:.1f} m/s; accelerating the leg needs {To:.0f} kNm of yaw torque, one yaw cylinder at {D['yaw_swing_bar']} bar gives {D['yaw_swing_bar']*100*sum(areas(yc))/2*yc['crank']:.0f} kNm mean of push and pull")
    dl = D['holding_valve']['leak_ml_min']*1e-6*10/(2*areas(hc)[0]); print(f"  locked-leg drift at {D['holding_valve']['leak_ml_min']} ml/min per joint: body sinks about {dl*1000*R0/.35:.1f} mm in 10 min")

# ---------- 8 sensitivity ----------
def key(arg):
    n, mod = arg; c = copy.deepcopy(C); S = fp.S; o = S['mu_walk']['value'], S['mu_mine']['value']; orig = fp.tool_forces
    fp.tool_forces = lambda t, f, Ft, rn, mode: orig(t, f, Ft, rn, 'axis_horizontal') if mode != 'any' else orig(t, f, Ft, rn, 'axis_horizontal')[:1]     # skip the information-only mode
    k, v = mod
    if k == 'mu': S['mu_walk']['value'] *= v; S['mu_mine']['value'] *= v
    if k == 'mass': [m.__setitem__('kg', m['kg']*v) for m in c['masses']]
    if k == 'cog':
        for m in c['masses']:
            for q in ('pos', 'pos_walk', 'pos_mine'):
                if q in m: m[q] = [m[q][0], m[q][1], m[q][2]*v]
    if k == 'tool':
        v = dict(v); kg = v.pop('kg'); c['tool'].update(v)
        for m in c['masses']:
            if 'EK 160' in m['name']: m['kg'] = kg
    c['tool']['cut_points'] = {q: v_ for q, v_ in c['tool']['cut_points'].items() if q not in ('low', 'reach')}       # these two never govern (checked with all six points); saves a third of the time
    w, fv = fp.walking(c); j = fp.joints(c, fv); r = fp.mining(c); pr = fp.production(c); x = [r[q]['axis_horizontal'] for q in ('LC1_working', 'LC2_stall', 'LC1w_worn_picks')]
    S['mu_walk']['value'], S['mu_mine']['value'] = o; fp.tool_forces = orig
    return n, [w['mass_kg']/1000, w['slope25']['min_margin_m'], w['slope25']['min_margin_after_losing_a_stance_leg_m'], w['slip_fos_25deg'], fv, w['worst_foot_pressure_kPa'], j['hip_pitch_kNm']]+[q[f] for q in x for f in ('tipping_fos', 'sliding_fos')], [f"{pr[u]['low_net_t_h']}-{pr[u]['net_t_h']}" for u in pr] if k == 'tool' else None
def sensitivity(pool):
    head('8 SENSITIVITY +/-20 % AND TOOL ALTERNATIVES'); print(' '*34+'  mass_t  marg25  lost25  slip25  leg_kN     kPa hip_kNm  LC1tip  LC1sld  LC2tip  LC2sld LC1wtip LC1wsld')
    J = [('baseline', ('', 0)), ('friction x0.8', ('mu', .8)), ('friction x1.2', ('mu', 1.2)), ('mass x0.8', ('mass', .8)), ('mass x0.9', ('mass', .9)), ('mass x1.2', ('mass', 1.2)), ('CoG height x0.8', ('cog', .8)), ('CoG height x1.2', ('cog', 1.2))]+[(n, ('tool', v)) for n, v in D['tool_alternatives'].items()]
    for n, k, pr in pool.imap(key, J): print(f'  {n:32}'+''.join(f'{x:8.2f}' if x < 100 else f'{x:8.0f}' for x in k)+(f'  net t/h at 50/75/100 MPa {pr}' if pr else ''))
    t = C['tool']; [print(f"  rock strength x{s}: "+', '.join(f"{u*s:.0f} MPa {fp.low(t, u*s)*P['rock']['density_t_m3']['value']:.0f}-{fp.icr(t['power_kW'], u*s, t['ucs_limit_MPa'])*P['rock']['density_t_m3']['value']:.0f} t/h net" for u in (50, 75, 100))) for s in (.8, 1.0, 1.2)]
def rops(R):
    head('9 CAB, FEET, TRANSPORT'); [print(f"  ground clearance on 25 deg, body levelled, uphill {n}: {min(q[2]+H-D['low_points_at_H']-math.tan(LEV)*math.hypot(q[0], q[1]) for q in v):.2f} m") for n, v in D['low_points'].items()]; m = M; F, U, L = (70000*(m/1e4)**1.2, 13000*(m/1e4)**1.25, 56000*(m/1e4)**1.2) if m <= 59500 else (10*m, 2.03*m, 8*m)      # ISO 3471:2008 Table 1, crawler
    print(f"  ROPS stand-in, crawler row (S1) at {m/1000:.1f} t: lateral {F/1000:.0f} kN, energy {U/1000:.0f} kJ, vertical {19.61*m/1000:.0f} kN, longitudinal {L/1000:.0f} kN"); q = D['rake']
    print(f"  raking {q['width_m']*q['pile_depth_m']*q['stroke_m']*q['fill']*60/q['cycle_s']:.2f} m3/min ({q['width_m']} x {q['pile_depth_m']} x {q['stroke_m']} m pile, fill {q['fill']}, {q['cycle_s']} s cycle)")
    for n, k in D['modules'].items(): print(f"  module {n:34} {sum(x['kg'] for x in C['masses'] if any(s in x['name'] for s in k['match']) and (x['name'].startswith('leg ') == (n[:4] == 'legs')))*1.15/1000:5.1f} t, width {k['width_m']} m")
def cost():
    head('10 COST TO PROTOTYPE (GBP M; every rate an assumption unless noted)'); cb = P['cost_basis']; K = D['cost']; st = K['fabricated_steel_kg']; py = cb['loaded_staff_gbp_per_person_year']/1e6; k = 1+K['contingency']
    rows = [(f"engineering, control software, safety case: {K['person_years']} person-years x {py*1e3:.0f}k", K['person_years']*py), (f"fabricated steel {st} kg x {cb['fabricated_structural_steel_gbp_per_kg']}/kg", st*cb['fabricated_structural_steel_gbp_per_kg']/1e6)]+[(n, v) for n, v in K['items_gbp_m'].items()]
    for n, v in rows: print(f'  {v:6.2f}  {n}')
    s = sum(v for _, v in rows); print(f"  {s:6.2f}  subtotal; with {K['contingency']:.0%} contingency TOTAL {s*k:.1f}; with 200 / 250 person-years (reviewer C) {(s+(200-K['person_years'])*py)*k:.1f} / {(s+(250-K['person_years'])*py)*k:.1f}"); SUMMARY.update(cost=round(s*k, 1))
if __name__ == '__main__':
    t0 = time.time(); print(f"machine {M/1000:.1f} t, weight {W:.0f} kN, walking CoG {np.round(CGW, 2)}"); g = D['gaits']
    with Pool() as pool:
        rr = pool.apply_async(fp.run, (C,)); sens = None
        head('1-2 SWAY PATHS AND TIMED GAITS (own simulation; quasi-static, exact leg kinematics)')
        sl = simulate('SLOPE GAIT', g['slope'], 25, pool); print('  sway per phase for concept.yaml:', g['slope'].get('shift'), '| filed:', C['gait']['body_shift_xy_per_phase'])
        lv = simulate('LEVEL GAIT', g['level'], 0, pool, naz=12); c = copy.deepcopy(C); c['gait'] = dict(stride_m=g['level']['stride_m'], phases=g['level']['phases'], body_shift_xy_per_phase=g['level'].get('shift') or [[0, 0]]*6); x = fp.walking(c)[0]['level']; print('  firstpass on level with this gait:', x)
        st = simulate('STEP CROSSING, level, slope gait path, 0.65 m lift', g['slope'], 0, pool, lift=.65, dt=0, naz=12, p=sl['path'])
        R = rr.get(); w = R['walking']; print(f"\n  firstpass (governing): slope margin {w['slope25']['min_margin_m']}, after leg loss {w['slope25']['min_margin_after_losing_a_stance_leg_m']} m, {w['slope25']['worst_leg_static_kN_after_loss']} kN; foot {w['worst_foot_pressure_kPa']:.0f} kPa")
        sizing(R, [sl, lv, st]); robustness(w['worst_leg_vertical_kN'], SUMMARY['hip_bar'], pool); legmass(w['worst_leg_vertical_kN']); arm_waist(); powertrain(R, lv, sl); sensitivity(pool); rops(R); cost()
    print('\nSUMMARY', json.dumps(SUMMARY), f'\n{time.time()-t0:.0f} s')
