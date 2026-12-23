"""C2_hexapod_hybrid extra calculations. Run from anywhere: python extra_calcs.py > (stdout)
Uses concept.yaml, 00_master/params.yaml and the shared firstpass module. Every catalogue number carries a source grade."""
import sys, math, copy, pathlib, itertools, yaml, numpy as np
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'common'))
import firstpass as f
c = yaml.safe_load(open(HERE/'concept.yaml')); P = f.P; G = 9.81; H_MINE = 1.5   # m, femur joint height in the mining stance (crouched), decision C2-D1
r0 = f.run(c); M = r0['walking']['mass_kg']; W = M*G/1000; lg = c['leg_geometry']
A_, B_, CX, RE, H = (lg[k] for k in ('femur_m', 'tibia_m', 'coxa_m', 'nominal_reach_m', 'femur_joint_height_m'))
FEET = {l['id']: np.array(l['foot'], float) for l in c['legs']}
HIP = {i: np.array([p[0]-math.copysign(math.sqrt(2.1**2-(abs(p[1])-1.05)**2), p[0]) if i[1] != '2' else p[0], math.copysign(1.05 if i[1] != '2' else 1.0, p[1])]) for i, p in FEET.items()}
from scipy.optimize import nnls
def fload(pts, q, w):
    """equal-stiffness, compression-only foot loads: minimum sum of squares with f>=0. (firstpass falls back to plain nnls, which
    returns any balancing set, often three legs, and overstates the worst leg: change request CR-2)"""
    pts = np.array(pts, float); A = np.vstack([np.ones(len(pts)), pts.T]); K = 1e3
    return nnls(np.vstack([A*K, np.eye(len(pts))]), np.r_[w*np.array([1, q[0], q[1]])*K, np.zeros(len(pts))])[0]
def head(t): print(f'\n=== {t} ===')
u2 = lambda d: np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])

# --- gait: slow continuous body orbit; one leg swings at a time ----------------------------------------------
def orbit(cx, ax, ay, ph0=0):
    def o(t):
        th = math.radians(-45+ph0)-2*math.pi*(t-.5)/6
        return np.array([cx+ax*math.cos(th), ay*math.sin(th)])
    return o
WAVE = [['L3'], ['L2'], ['L1'], ['R1'], ['R2'], ['R3']]; PAIR = [['L3', 'R1'], ['L2', 'R3'], ['L1', 'R2']]
def orbit3(pts):                # one-harmonic closed path through three mid-phase body positions
    p = np.array(pts, float); m = p.mean(0); k = np.arange(3); a = 2/3*(p*np.cos(2*np.pi*k/3)[:, None]).sum(0); b = 2/3*(p*np.sin(2*np.pi*k/3)[:, None]).sum(0)
    return lambda t: m+a*math.cos(2*math.pi*(t-.5)/3)+b*math.sin(2*math.pi*(t-.5)/3)
SLOPE = dict(name='slope/rough 0.10 m/s, 5 feet down', phases=WAVE, orb=orbit(-.1, .5, .5), stride=1.0, clear=.20, v=.10)
LEVEL = dict(name='level 0.25 m/s, 4 feet down', phases=PAIR, orb=orbit3([[-.21, -.03], [-.17, -.18], [-.53, -.45]]), stride=1.2, clear=.15, v=.25)
def cc(g): d = copy.deepcopy(c); d['gait'] = {'stride_m': g['stride'], 'phases': g['phases']}; return d
def cycle_s(g): n = len(g['phases']); return g['stride']*n/(n-1)/g['v']      # stance lasts n-1 phases
def trap(u, r=.20):             # unit move with 20 % ramps: peak speed 1.25 x mean
    vm = 1/(1-r); return vm*u*u/(2*r) if u < r else (1-vm*(1-u)**2/(2*r) if u > 1-r else vm*(u-r/2))
def lift(u): return trap(2*u) if u < .5 else trap(2-2*u)

head('1. Gait timing and body sway')
for g in (SLOPE, LEVEL):
    T = cycle_s(g); n = len(g['phases']); w = np.array([g['orb'](t) for t in np.linspace(0, n, 61)]); amp = np.linalg.norm(w-w[:-1].mean(0), axis=1).max()
    print(f"{g['name']}: stride {g['stride']} m, cycle {T:.1f} s, swing {T/n:.2f} s per leg, sway radius {amp:.2f} m, sway acceleration {amp*(2*math.pi/T)**2/G:.3f} g (calc allowance 0.05 g)")

# --- R08 / R09 -------------------------------------------------------------------------------------------------
def tip(pts, q):
    h = f.hull(pts); best = (9, None, None)
    for a, b in zip(h, np.roll(h, -1, 0)):
        t = (b-a)/np.linalg.norm(b-a); n = np.array([-t[1], t[0]]); m = float(np.dot(q-a, n))
        if m < best[0]: best = (m, a, n)
    return best
def r09(cg, g, lean, ck, frs=np.linspace(0, 1, 9)):
    """every phase, 9 instants, 12 push directions, each stance leg lost in turn (joints locked, leg carries nothing)"""
    d = cc(g); worst = dict(m5=9, ml=9, tilt=0, bad=0, neg=0, n=0, fmax=0)
    for ph in range(len(g['phases'])):
        for fr in frs:
            sh = g['orb'](ph+fr); ft = f.gait_feet(d, ph, fr)
            SW = [FEET[s]+[g['stride']*(trap(fr)-.5), 0] for s in g['phases'][ph]]; hh = g['clear']*lift(fr)
            for az in range(0, 360, 30):
                u = u2(az); S = np.eye(2)-(1-ck)*np.outer(u, u); q = cg[:2]+sh+cg[2]*(math.tan(math.radians(lean))+P['calc']['walk_accel_g'])*u
                worst['m5'] = min(worst['m5'], f.margin([S@v for v in ft.values()], q))
                worst['fmax'] = max(worst['fmax'], fload([S@v for v in ft.values()], q, W).max()*P['calc']['leg_dynamic_factor'])
                for x in ft:
                    worst['n'] += 1; p = [S@ft[i] for i in ft if i != x]; m, a, n = tip(p, q); worst['ml'] = min(worst['ml'], m)
                    if m >= 0: continue
                    worst['neg'] += 1; sw = max(SW, key=lambda v: -float(np.dot(S@v-a, n))); dist = -float(np.dot(S@sw-a, n))
                    if dist < .3: worst['bad'] += 1; continue
                    t = math.atan(hh/dist)                       # tilt until the lifted (locked) foot lands
                    if f.margin(p+[S@sw], q-n*cg[2]*math.tan(t)) < 0: worst['bad'] += 1
                    else: worst['tilt'] = max(worst['tilt'], math.degrees(t))
    return worst
cgw = f.masses(c, 'walk')[1]; lean = 25-c['body_level_capability_deg']
head('2. Support margin through the whole swing; loss of all power (R08); loss of one stance leg (R09)')
for g, l, k in ((SLOPE, lean, math.cos(math.radians(25))), (SLOPE, 0, 1), (LEVEL, 0, 1)):
    w = r09(cgw, g, l, k)
    print(f"{g['name']}, ground {'25 deg' if l else 'level'}: margin with all planned feet down {w['m5']:.2f} m (R08: joints locked, so this is the power-loss margin); after losing a leg {w['ml']:.2f} m; "
          f"{100*w['neg']/w['n']:.1f} % of cases tilt, worst arrest tilt {w['tilt']:.1f} deg on the lifted foot, not arrested {w['bad']} of {w['n']}; worst leg {w['fmax']:.0f} kN incl. 1.3")

# --- 3. joint kinematics -----------------------------------------------------------------------------------------
def pose(leg, foot, sh, dz):
    v = foot-sh-HIP[leg]; r = np.linalg.norm(v)-CX; z = -(H+dz); k = f.ik(lg, r, z)
    if k is None: raise ValueError(f'infeasible {leg} r={r:.2f} z={z:.2f}')
    th = math.atan2(k[1], k[0]); ti = math.atan2(z-k[1], r-k[0]); return math.atan2(v[1], v[0]), th, ti-th, r, z, k
def foot_at(g, ph, fr, i):
    d = cc(g)
    if i in g['phases'][ph]: return FEET[i]+[g['stride']*(trap(fr)-.5), 0], g['clear']*lift(fr)
    return f.gait_feet(d, ph, fr)[i], 0.0
def dzs(x, sh, gr): return float(-(x-sh)@gr)      # foot plane inclined relative to body by the levelled angle
# joint ranges over every gait, instant and level/climb/descend/traverse
rng = [[9, -9], [9, -9]]; reach = [9, -9]; bad = 0
lev = math.tan(math.radians(c['body_level_capability_deg']))
for g, grads in ((SLOPE, [np.zeros(2)]+[lev*u2(a) for a in range(0, 360, 30)]), (LEVEL, [np.zeros(2)])):
    for gr in grads:
        for ph in range(len(g['phases'])):
            for fr in np.linspace(0, 1, 5):
                for i in FEET:
                    ft, up = foot_at(g, ph, fr, i); sh = g['orb'](ph+fr)
                    try: y, th, kn, r, z, k = pose(i, ft, sh, dzs(ft, sh, gr)-up)
                    except ValueError: bad += 1; continue
                    rng[0] = [min(rng[0][0], th), max(rng[0][1], th)]; rng[1] = [min(rng[1][0], kn), max(rng[1][1], kn)]; reach = [min(reach[0], r), max(reach[1], r)]
for up in (0, .65):                                        # 0.5 m step + 0.15 m clearance at nominal reach (R05)
    y, th, kn, *_ = pose('L2', FEET['L2'], np.zeros(2), -up); rng[0] = [min(rng[0][0], th), max(rng[0][1], th)]; rng[1] = [min(rng[1][0], kn), max(rng[1][1], kn)]
deg = np.degrees
head('3. Joint ranges over all gait poses, 25 deg in 12 directions, level, and 0.65 m foot lift')
print(f'femur angle {deg(rng[0][0]):.0f}..{deg(rng[0][1]):.0f} deg, knee {deg(rng[1][0]):.0f}..{deg(rng[1][1]):.0f} deg, reach {reach[0]:.2f}..{reach[1]:.2f} m, infeasible poses {bad}')

# --- 4. leg loads while mining -----------------------------------------------------------------------------------
def mining_leg_loads(lc):
    """locked legs, least-norm non-negative vertical loads; tool force x 1.25 in every direction, 10 deg slope in 24 directions.
    where the pivot is already past balance (FoS<1 without stabilisers) nnls residual is reported"""
    t = c['tool']; D = P['cutting_model']; m, cg = f.masses(c, 'mine'); cg = np.array(cg); w = m*G/1000; th = math.radians(10)
    F0 = (f.working_force_kN(t) if lc == 'LC1' else t['max_cutting_force_kN'])*D['tool_dynamic_factor']; out = (0,)
    pts = np.array([l['foot'] for l in c['legs']], float)
    if lc == 'LC2': pts = np.vstack([pts, c['stabilisers']])
    for cn, p in t['cut_points'].items():
        face = np.array((t.get('face_normal') or {}).get(cn, [-1, 0, 0]), float); e1 = np.cross(face, [0, 0, 1.]); e2 = np.cross(face, e1); p = np.array(p, float)
        for a in range(0, 360, 15):
            F = (math.cos(math.radians(a))*e1+math.sin(math.radians(a))*e2)*F0+face*F0
            for s in range(0, 360, 15):
                g = w*np.array([math.sin(th)*u2(s)[0], math.sin(th)*u2(s)[1], -math.cos(th)]); R = F+g
                Mo = np.cross(cg, g)+np.cross(p, F); N = -R[2]; q = np.array([-Mo[1], Mo[0]])/N*-1    # centre of pressure
                q = np.array([-Mo[1]/R[2], Mo[0]/R[2]]); fz = fload(pts, q, N); i = int(fz.argmax())
                if fz.max() > out[0]: out = (float(fz.max()), i, cn, a, s, float(np.hypot(*R[:2])/N))
    return out
head('4. Leg loads while mining (legs locked)')
ids = [l['id'] for l in c['legs']]+['brace']; MIN = {}
for lc in ('LC1', 'LC2'):
    o = mining_leg_loads(lc); MIN[lc] = o; print(f"{lc}: worst foot {o[0]:.0f} kN at {ids[o[1]]}, tool at '{o[2]}', force dir {o[3]} deg, slope dir {o[4]} deg, horizontal/vertical {o[5]:.2f}, foot pressure {o[0]/c['foot_area_m2']:.0f} kPa")

# --- 5. joint loads, cylinders -----------------------------------------------------------------------------------
KF = P['calc']['horiz_to_vert_leg_load']; LD = P['calc']['leg_dynamic_factor']
fv_all = max(r0['walking']['worst_leg_vertical_kN'], r09(cgw, SLOPE, lean, math.cos(math.radians(25)))['fmax'])
J = f.joints(c, fv_all); Tyaw = J['hip_yaw_kNm']
cases = []                                    # (femur angle, knee angle, hip torque, knee torque, label); torque = load moment, ccw in (r,z)
def add(th, kn, r, z, k, fv, fh, lab):
    for s in (-1, 1): cases.append((th, kn, r*fv-z*s*fh, (r-k[0])*fv-(z-k[1])*s*fh, lab))
for g, grads in ((SLOPE, [lev*u2(a) for a in range(0, 360, 30)]), (LEVEL, [np.zeros(2)])):
    for gr in grads:
        n = np.linalg.norm(gr); lead = u2(math.degrees(math.atan2(-gr[1], -gr[0]))) if n else np.zeros(2)   # downhill
        for ph in range(len(g['phases'])):
            for fr in (0, .5, 1):
                sh = g['orb'](ph+fr); ft = f.gait_feet(cc(g), ph, fr); ii = list(ft)
                push = [cgw[2]*(math.tan(math.radians(lean if n else 0))*lead+.05*u2(a)) for a in range(0, 360, 45)]
                fz = np.max([fload([ft[i] for i in ii], cgw[:2]+sh+q, W) for q in push], 0)*LD
                for i, v in zip(ii, fz):
                    y, th, kn, r, z, k = pose(i, ft[i], sh, dzs(ft[i], sh, gr)); add(th, kn, r, z, k, v, KF*v, g['name'])
for lc in ('LC1', 'LC2'):
    for dz in (H_MINE-H,):       # body stays parallel to the bench (as in firstpass.mining) and is lowered to H_MINE
        y, th, kn, r, z, k = pose('L3', FEET['L3'], np.zeros(2), dz); add(th, kn, r, z, k, MIN[lc][0], MIN[lc][5]*MIN[lc][0], 'mining '+lc)
# uneven-ground bound: same LC2 case but carried by the fewest feet that can balance it
def bound_legs(lc):
    global fload
    keep = fload; fload = f.loads; o = mining_leg_loads(lc); fload = keep; return o
mb = bound_legs('LC2'); mk = 300/350                    # rare stall on uneven ground is allowed 350 bar, so scale to the 300 bar target
y, th, kn, r, z, k = pose('L3', FEET['L3'], np.zeros(2), H_MINE-H)
add(th, kn, r, z, k, mk*mb[0], mk*mb[5]*mb[0], 'LC2 on three feet x 300/350')
C_ = np.array([q[:4] for q in cases]); lab = [q[4] for q in cases]
head('5. Joint torques and cylinders')
print(f"firstpass at worst leg load {fv_all:.0f} kN: hip {J['hip_pitch_kNm']}, knee {J['knee_kNm']}, yaw {J['hip_yaw_kNm']} kNm")
for j, n in ((2, 'hip'), (3, 'knee')):
    print(f"pose-by-pose {n} load moment {C_[:,j].min():.0f}..{C_[:,j].max():.0f} kNm, worst case: {lab[int(np.abs(C_[:,j]).argmax())]}; mining LC1 {np.abs(C_[[l=='mining LC1' for l in lab],j]).max():.0f}, LC2 {np.abs(C_[[l=='mining LC2' for l in lab],j]).max():.0f}")
def cylmass(D, d, st, p=35.0):
    """welded mobile cylinder: barrel at 200 MPa hoop + 15 %, rod, +35 % heads, piston, eyes"""
    t = p*D*1000/2/200/1000*1.15; return 1.35*(math.pi*(D+t)*t*7850*(st+.30)+math.pi/4*d*d*7850*(st+.35))
PLIM = 300                                     # bar, worst static working pressure; relief 350 bar
def design(j, lohi, D, d):
    Ac, Ar = math.pi/4*D*D, math.pi/4*(D*D-d*d); best = None; an = np.linspace(*lohi, 9)
    for sg in (-1, 1):                         # sg=-1: cylinder extension turns the joint clockwise (against a positive load moment)
        for a in np.arange(.4, 1.01, .05):
            for b in np.arange(.6, 1.66, .05):
                for off in np.radians(np.arange(-180, 361, 6)):
                    x = sg*an+off
                    if x.min() < .2 or x.max() > math.pi-.2: continue
                    ln = np.sqrt(a*a+b*b-2*a*b*np.cos(x)); st = ln.max()-ln.min()
                    if ln.min() < st+.50: continue
                    xx = sg*C_[:, 0 if j == 2 else 1]+off; L = np.sqrt(a*a+b*b-2*a*b*np.cos(xx)); arm = a*b*np.sin(xx)/L
                    F = -sg*C_[:, j]/arm; pr = np.where(F > 0, F/Ac, -F/Ar)/100
                    score = (max(pr.max(), PLIM), st)          # smallest stroke (hence least pump flow) that keeps pressure under PLIM
                    if best is None or score < best['score']: best = dict(score=score, p=pr.max(), F=float(F[pr.argmax()]), case=lab[int(pr.argmax())], a=a, b=b, off=off, sg=sg, st=st, L0=ln.min(), Ac=Ac, Ar=Ar, D=D, d=d, armmin=float((a*b*np.sin(x)/ln).min()), pmin=float(pr.min()))
    return best
CY = {}
for n, j, R_, D, d in (('hip', 2, rng[0], .25, .16), ('knee', 3, rng[1], .22, .14)):
    q = design(j, R_, D, d); CY[n] = q; Fe = math.pi**2*206e6*math.pi*d**4/64/(q['L0']+q['st'])**2
    print(f"{n} cylinder {1000*D:.0f}/{1000*d:.0f} x {1000*q['st']:.0f} mm stroke, pins {q['a']:.2f}/{q['b']:.2f} m, minimum arm {q['armmin']:.2f} m: peak {q['F']:.0f} kN ({'push' if q['F']>0 else 'pull'}), {q['p']:.0f} bar ({q['case']}); "
          f"closed length {q['L0']:.2f} m; Euler FoS {Fe/abs(q['F']):.1f}; mass about {cylmass(D,d,q['st']):.0f} kg (yaml {540 if n=='hip' else 460})")
print("mill-type cylinder for comparison, Rexroth CDH1 250/180, 0.9 m stroke: 914 kg at 250 bar nominal (RE 17332 p.82, A): too heavy, so mobile welded cylinders are assumed")
def cylp(n, th, kn, T):
    q = CY[n]; x = q['sg']*(th if n == 'hip' else kn)+q['off']; L = math.sqrt(q['a']**2+q['b']**2-2*q['a']*q['b']*math.cos(x)); arm = q['a']*q['b']*math.sin(x)/L
    F = -q['sg']*T/arm; return (F/q['Ac'] if F > 0 else -F/q['Ar'])/100, F, arm
tb = [(r*mb[0]-z*s*mb[5]*mb[0], (r-k[0])*mb[0]-(z-k[1])*s*mb[5]*mb[0]) for s in (-1, 1)]
print(f"uneven-ground bound for LC2 (three feet carry it): {mb[0]:.0f} kN on one foot = {mb[0]/c['foot_area_m2']:.0f} kPa; hip {max(cylp('hip',th,kn,t[0])[0] for t in tb):.0f} bar, knee {max(cylp('knee',th,kn,t[1])[0] for t in tb):.0f} bar (relief setting 350 bar)")

# --- 6. quasi-static power, flow and regeneration over a gait cycle ------------------------------------------------
KG = 1.15; m_f, m_t, m_ft = KG*(540+540), KG*(460+460*.5), KG*340        # leg masses: femur+hip cyl, tibia+half knee cyl, foot
def cycle(g, grade, updn, N=16):
    """grade deg (signed, + uphill along +X). returns arrays per time step of per-leg joint power, cylinder pressure, flow"""
    d = cc(g); lv = min(abs(grade), c['body_level_capability_deg'])*np.sign(grade); ln = math.radians(grade-lv); gr = np.array([math.tan(math.radians(lv)), 0])
    up = np.array([math.sin(ln), 0, math.cos(ln)]); T = cycle_s(g); K = len(g['phases']); dt = T/K/N; rows = []
    for ph in range(len(g['phases'])):
        for n in range(N):
            fr0, fr1 = n/N, (n+1)/N-1e-9; fm = (fr0+fr1)/2; sh = g['orb'](ph+fm); ft = f.gait_feet(d, ph, fm); ii = list(ft)
            q = cgw[:2]+sh-np.array([cgw[2]*math.tan(ln), 0]); fz = dict(zip(ii, fload([ft[i] for i in ii], q, W)))
            for i in FEET:
                P3 = []
                for fr in (fr0, fr1):
                    ff, lift = foot_at(g, ph, fr, i); s_ = g['orb'](ph+fr); P3.append(pose(i, ff, s_, -float((ff-s_)@gr)-lift))
                (y0, t0, k0, *_), (y1, t1, k1, r, z, k) = P3; w3 = np.array([(y1-y0), (t1-t0), (k1-k0)])/dt
                R = fz.get(i, 0)*up; ey = np.array([math.cos(y1), math.sin(y1)]); Rr = R[:2]@ey; Rt = R[0]*-ey[1]+R[1]*ey[0]; Rz = R[2]
                T3 = np.array([(r+CX)*Rt, r*Rz-z*Rr, (r-k[0])*Rz-(z-k[1])*Rr])
                gx = lambda m, x: -m*G/1000*x
                if i not in fz: T3 = T3+[0, gx(m_f, k[0]/2)+gx(m_t, (k[0]+r)/2)+gx(m_ft, r), gx(m_t, (r-k[0])/2)+gx(m_ft, r-k[0])]
                rec = [i not in fz, *(-T3*w3)]
                for nme, T_, w_, th_, kn_ in (('hip', T3[1], w3[1], t1, k1), ('knee', T3[2], w3[2], t1, k1)):
                    p_, F_, arm = cylp(nme, th_, kn_, T_); q_ = CY[nme]; v = q_['sg']*w_*arm
                    # pump flow: extending = regeneration connection (rod oil joins the cap side) while F/(rod area) < 320 bar; retracting = rod side fed
                    rodA = q_['Ac']-q_['Ar']; A = (rodA if F_/rodA/100 < 320 else q_['Ac']) if v > 0 else q_['Ar']
                    rec += [p_, abs(v)*A*6e4, abs(v)]
                rec += [abs(T3[0]), abs(w3[0])]; rows.append(rec)
    return np.array(rows, float).reshape(K*N, 6, -1), T
eta_act, eta_reg = c['drive']['actuation_efficiency'], .60*.60
head('6. Walking: actuator power, flow, pressure and regeneration (quasi-static, leg inertia and ground losses not included)')
REG = {}
for g, gr_, nm in ((LEVEL, 0, 'level 0.25 m/s'), (SLOPE, 25, 'up 25 deg 0.10 m/s'), (SLOPE, -25, 'down 25 deg 0.10 m/s')):
    X, T = cycle(g, gr_, 0); pj = X[:, :, 1:4]; pos = np.maximum(pj, 0).sum((1, 2)); neg = np.minimum(pj, 0).sum((1, 2)); REG[nm] = (pos.mean(), neg.mean())
    st = X[:, :, 0] == 0; sw = ~st
    print(f"{nm}: joint work out {pos.mean():.0f} kW mean, {pos.max():.0f} peak; braking work {neg.mean():.0f} kW mean; net {pos.mean()+neg.mean():.0f} (W v sin = {W*g['v']*math.sin(math.radians(gr_)):.0f}); firstpass allowance {r0['power']['walk_level_kW' if gr_==0 else 'walk_25deg_kW']} kW electrical")
    for a, n in ((4, 'hip'), (7, 'knee')):
        print(f"   {n}: stance max {X[:,:,a][st].max():.0f} bar, {X[:,:,a+1][st].max():.0f} l/min; swing max {X[:,:,a][sw].max():.0f} bar, {X[:,:,a+1][sw].max():.0f} l/min, {1000*X[:,:,a+2].max():.0f} mm/s; peak joint-side power {np.abs(X[:,:,2 if a==4 else 3]).max():.0f} kW")
    print(f"   yaw: stance torque max {X[:,:,10].max():.0f} kNm (without the 0.47 side-load case), speed max {X[:,:,11].max():.2f} rad/s = {X[:,:,11].max()*9.55:.1f} rpm")
