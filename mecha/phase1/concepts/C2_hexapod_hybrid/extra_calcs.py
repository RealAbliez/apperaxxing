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
HY = {'1': 1.2, '2': 1.4, '3': 1.2}            # hip-yaw axis offset from centreline (hull 2.4 m wide at corners, 2.8 m at mid)
HIP = {i: np.array([p[0]-math.copysign(math.sqrt(max(0, 2.1**2-(abs(p[1])-HY[i[1]])**2)), p[0]) if i[1] != '2' else p[0], math.copysign(HY[i[1]], p[1])]) for i, p in FEET.items()}
from scipy.optimize import nnls
fload = f.loads                                  # least-norm, compression-only (P1-0.2)
def fewest(pts, q, w):                           # plain NNLS: a balancing set on the fewest feet (uneven-ground bound)
    pts = np.array(pts, float); return nnls(np.vstack([np.ones(len(pts)), pts.T]), w*np.array([1, q[0], q[1]]))[0]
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
LEVEL = dict(name='level 0.25 m/s, 4 feet down', phases=PAIR, orb=orbit3([[-.08, .03], [-.09, -.20], [-.32, -.24]]), stride=1.2, clear=.15, v=.25)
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
    d = cc(g); worst = dict(m5=9, ml=9, tilt=0, bad=0, neg=0, n=0, fmax=0, ev=[])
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
                    q2 = q-n*cg[2]*math.tan(t)
                    if f.margin(p+[S@sw], q2) < 0: worst['bad'] += 1; continue
                    worst['tilt'] = max(worst['tilt'], math.degrees(t))
                    worst['ev'].append((W*(-m*t+cg[2]*t*t/2), float(fload(p+[S@sw], q2, W)[-1]), t, dist, -m, ph, fr, x, az))   # energy kJ, settled load kN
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
    """locked legs, vertical loads balancing weight + every axis_horizontal tool force (firstpass.tool_forces), slope in 24 directions"""
    t = c['tool']; D = P['cutting_model']; m, cg = f.masses(c, 'mine'); cg = np.array(cg); w = m*G/1000; th = math.radians(10)
    F0 = (f.working_force_kN(t) if lc == 'LC1' else t['max_cutting_force_kN'])*D['tool_dynamic_factor']; out = (0,)
    pts = [l['foot'] for l in c['legs']]+(c['stabilisers'] if lc == 'LC2' else [])
    for cn, p in t['cut_points'].items():
        face = np.array((t.get('face_normal') or {}).get(cn, [-1, 0, 0]), float); p = np.array(p, float)
        for a, F in f.tool_forces(t, face, F0, D['normal_to_cutting_ratio'], 'axis_horizontal'):
            for s in range(0, 360, 15):
                g = w*np.array([math.sin(th)*u2(s)[0], math.sin(th)*u2(s)[1], -math.cos(th)]); R = F+g; N = -R[2]
                Mo = np.cross(cg, g)+np.cross(p, F); q = np.array([Mo[1], -Mo[0]])/N
                if f.margin(pts, q) <= 0: continue
                fz = fload(pts, q, N)[:len(c['legs'])]; i = int(fz.argmax())
                if fz[i] > out[0]: out = (float(fz[i]), i, cn, a, s, float(np.hypot(*R[:2])/N))
    return out
head('4. Leg loads while mining (legs locked)')
ids = [l['id'] for l in c['legs']]; MIN = {}
for lc in ('LC1', 'LC2'):
    o = mining_leg_loads(lc); MIN[lc] = o; print(f"{lc}: worst foot {o[0]:.0f} kN at {ids[o[1]]}, tool at '{o[2]}', force case {o[3]}, slope dir {o[4]} deg, horizontal/vertical {o[5]:.2f}, foot pressure {o[0]/c['foot_area_m2']:.0f} kPa")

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
    keep = fload; fload = fewest; o = mining_leg_loads(lc); fload = keep; return o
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
print(f"uneven-ground bound for LC2 (fewest feet carry it): {mb[0]:.0f} kN on one foot = {mb[0]/c['foot_area_m2']:.0f} kPa; hip {max(cylp('hip',th,kn,t[0])[0] for t in tb):.0f} bar, knee {max(cylp('knee',th,kn,t[1])[0] for t in tb):.0f} bar (relief setting 350 bar)")

# --- 5b. landing load when a stance leg is lost (R09) ---------------------------------------------------------------
y, th, kn, r, z, k = pose('L2', FEET['L2'], np.zeros(2), 0.0); BETA = 1.4e6                  # oil bulk modulus kN/m2 incl. hoses, assumption
comp = 0; RELIEF = 400.0; Fcap = 1e9
for n, lev_ in (('hip', r), ('knee', r-k[0])):
    q = CY[n]; _, _, arm = cylp(n, th, kn, 1.0); kc = BETA*q['Ac']/(q['L0']+q['st']/2-.5); comp += (lev_/arm)**2/kc
    A_loaded = q['Ac'] if -q['sg']*lev_ > 0 else q['Ar']; Fcap = min(Fcap, RELIEF*100*A_loaded*arm/abs(lev_)) if abs(lev_) > .05 else Fcap
KFOOT = 1/(1.5*comp)                                                                          # 50 % extra compliance for structure and ground
head('5b. R09 landing: the lifted, hydraulically locked foot catches the machine')
print(f"foot vertical stiffness about {KFOOT/1000:.1f} MN/m (oil columns + 50 %), foot force at which the {RELIEF:.0f} bar cylinder shock valves open {Fcap:.0f} kN")
for g, l, ck in ((SLOPE, lean, math.cos(math.radians(25))), (SLOPE, 0, 1), (LEVEL, 0, 1)):
    w = r09(cgw, g, l, ck); rows = []
    for E, Fs, t, dist, d, ph, fr, x, az in w['ev']:
        Fp = Fs+math.sqrt(Fs*Fs+2*KFOOT*E); xs = 0.0
        if Fp > Fcap: xs = max(0, (E-(Fcap-Fs)**2/2/KFOOT))/max(1e-6, Fcap-Fs) if Fcap > Fs else 9; Fp = Fcap
        rows.append((math.degrees(t+xs/dist), math.degrees(t), xs, Fp, Fs, E, ph, fr, x, az))
    a = max(rows, key=lambda v: v[0]); b = max(rows, key=lambda v: v[3])
    print(f"{g['name']}, {'25 deg' if l else 'level'}: worst total tilt {a[0]:.1f} deg (free fall {a[1]:.1f} deg + shock-valve yield {1000*a[2]:.0f} mm; energy {a[5]:.0f} kJ, settled load {a[4]:.0f} kN); "
          f"peak landing load {b[3]:.0f} kN = {b[3]/c['foot_area_m2']:.0f} kPa; cases over 10 deg: {sum(v[0]>10 for v in rows)} of {w['n']}")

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

# --- 7. electro-hydrostatic units: demand against what can be bought -----------------------------------------------
head('7. Electro-hydrostatic units (18 off): duty, candidates')
yr = []; yt = 0
for g, grads in ((SLOPE, [np.zeros(2)]+[lev*u2(a) for a in range(0, 360, 30)]), (LEVEL, [np.zeros(2)])):
    for gr in grads:
        for ph in range(len(g['phases'])):
            for fr in np.linspace(0, 1, 5):
                sh = g['orb'](ph+fr)
                for i in FEET:
                    ft, up = foot_at(g, ph, fr, i); y, *_ , = pose(i, ft, sh, dzs(ft, sh, gr)-up); v0 = FEET[i]-HIP[i]; y0 = math.atan2(v0[1], v0[0]); yr.append((y-y0+math.pi)%(2*math.pi)-math.pi)
ym_ = max(map(abs, yr)); AY = math.pi/4*(2*.16**2-.09**2); XA = .40*math.cos(ym_)
yaw_flow = max(cycle(g, s_, 0)[0][:, :, 11].max() for g, s_ in ((LEVEL, 0), (SLOPE, 25), (SLOPE, -25)))*.40*AY*6e4
print(f"yaw: range +/-{math.degrees(ym_):.0f} deg, two push-pull 160/90 cylinders on 0.40 m pins, arm at end of range {XA:.2f} m: {Tyaw} kNm (firstpass, worst load at longest reach) -> {Tyaw/XA/AY/100:.0f} bar; peak flow {yaw_flow:.0f} l/min (equal both ways: ideal for a closed loop)")
PK = {'hip': (125, 2850, 3250), 'knee': (180, 2500, 2900), 'yaw': (125, 2850, 3250)}        # A4VG cc, max speed continuous / limited, RE 92003 excerpt (B)
FL = {}
for n, a in (('hip', 5), ('knee', 8)): FL[n] = max(cycle(g, s_, 0)[0][:, :, a].max() for g, s_ in ((LEVEL, 0), (SLOPE, 25), (SLOPE, -25)))
FL['yaw'] = yaw_flow
stq = {n: max(X_[:, :, a][X_[:, :, 0] == 0].max() for X_ in [cycle(g, s_, 0)[0] for g, s_ in ((LEVEL, 0), (SLOPE, 25), (SLOPE, -25))]) for n, a in (('hip', 5), ('knee', 8))}
for n, (cc_, n1, n2) in PK.items():
    print(f"{n}: peak flow {FL[n]:.0f} l/min against A4VG{cc_} {cc_*n1*.95/1000:.0f} continuous / {cc_*n2*.95/1000:.0f} short-term l/min")
print(f"motor: peak coincident joint power is the 'peak joint-side power' of section 6 (<= 20 kW); worst static pressure x worst stance flow (not coincident) hip {CY['hip']['p']*stq['hip']/600:.0f}, knee {CY['knee']['p']*stq['knee']/600:.0f} kW. Candidate Danfoss EM-PMI240-T180-2200: 44 kW, 192 Nm continuous, 700 Nm peak, 85 kg (B)")
print("Rexroth CytroForce: <=1100-1200 kN, 0.8 m/s, 1.0 m, IP65, industrial (A/B). Hip needs %.0f kN: outside it. CytroMotion: 5-40 C, IP50 (A, RE 62290): fails R16." % abs(CY['hip']['F']))

# --- 8. cutting arm and slew ---------------------------------------------------------------------------------------
head('8. Drum drive, slew hold and boom check')
t = c['tool']; q_ = 380.0; print(f"drum: {t['power_kW']} kW at 380 l/min = {t['power_kW']*600/q_:.0f} bar; pump shaft {t['power_kW']/.90:.0f} kW, {t['power_kW']/.90/2100*9549:.0f} Nm at 2100 rpm; displacement {q_/2100/.95*1000:.0f} cm3 (A11VLO190 class)")
xs_ = -.25; Fw = f.working_force_kN(t)*1.25; Fs_ = t['max_cutting_force_kN']*1.25
for nme, F_ in (('working', Fw), ('stall', Fs_)):
    Ts = F_*(max(p[0] for p in t['cut_points'].values())-xs_); print(f"slew hold, {nme} side feed: {Ts:.0f} kNm on the 1.6 m ring; 4 drives, ratio 8.2, need {Ts/8.2/4:.1f} kNm each (Bonfiglioli 711T class 20 kNm stall, B)")
b_, h_, tt_ = .50, .65, .016; Iz = 2*h_*tt_*((b_-tt_)/2)**2+2*tt_*b_**3/12; Mz = Fs_*4.6; print(f"boom root sideways bending at stall {Mz:.0f} kNm, box 650x500x16: {Mz/(Iz/(b_/2))/1000:.0f} MPa (S690QL, fatigue detail to be checked in Phase 2)")

for n, (x, z) in {'high': (4.1, 6.0), 'low': (4.1, .5), 'reach': (5.0, 3.0), 'side': (4.6, 1.5)}.items():
    dd = math.hypot(x-1.1-.6, z-2.4); print(f"   arm reach {n}: shoulder (0.6, 2.4) crouched to wrist {dd:.2f} m, boom 3.2 + stick 2.4 m: {'ok' if 1.0 < dd < 5.4 else 'OUT OF REACH'}")
# --- 9. engine, hybrid against direct drive ------------------------------------------------------------------------
head('9. Engine, fuel, and what the hybrid is worth')
pw = r0['power']; d_ = c['drive']; ts = P['duty']['time_split']; h8 = 8; sfc, rho = P['calc']['diesel_sfc_kg_kwh'], P['calc']['diesel_density_kg_l']
print(f"engine shaft needed {pw['engine_shaft_kW_needed']} kW at rated cut; Volvo Penta TAD884VE 250 kW at 2200 rpm (A, engine-range PDF); battery covers short peaks; fuel {pw['shift_fuel_L']} L/shift, tank 500 L")
W1 = W; eps = P['calc']['specific_resistance']
def fuel(kind, wt):
    v = d_['speed_level_m_s']
    if kind == 'hybrid': cut, walk, idle, k = t['power_kW']/d_['tool_drive_efficiency']+29, wt*v*eps/.60+25, 25, 1/.90
    else: cut, walk, idle, k = t['power_kW']/.811+20, wt*v*eps/.35+20, 20+6, 1.04             # engine shaft; 4 % sfc penalty off the best point; 6 kW idle friction
    return h8*(ts['cutting']*cut*.75+ts['repositioning_walking']*walk+ts['clearing']*.4*cut+ts['idle_or_service']*idle)*k*sfc/rho
add_kg = {'generator': 395, 'battery': 650, 'DC bus, inverters, cable': 600, 'drum e-motor': 210, '18 electro-hydrostatic units': 2070+2220+1650}
sub_kg = {'2 engine-driven pumps + gearbox': 420, '18 valve sections with lock valves': 810, 'pipework and hoses': 500, 'extra oil and tank': 450}
dm = (sum(add_kg.values())-sum(sub_kg.values()))*1.15
reg = {k: v[1] for k, v in REG.items()}; e_walk = h8*ts['repositioning_walking']*(.7*-reg['level 0.25 m/s']+.15*-reg['up 25 deg 0.10 m/s']+.15*-reg['down 25 deg 0.10 m/s'])
marm = 1.15*(2000+1100+1200+3050); e_arm = marm*G*3.0/3.6e6*40*h8*ts['cutting']                     # 40 lowerings of 3 m per cutting hour, assumption
rec = (e_walk+e_arm)*.6*.6; Lreg = rec/.90*sfc/rho
fh_, fd_ = fuel('hybrid', W), fuel('direct', W-dm*G/1000)
print(f"hybrid parts add {sum(add_kg.values())} kg and remove {sum(sub_kg.values())} kg: net +{dm/1000:.1f} t with growth")
print(f"fuel per shift: hybrid {fh_:.0f} L; direct diesel-hydraulic, {dm/1000:.1f} t lighter, {fd_:.0f} L; hybrid saves {fd_-fh_:.0f} L = {100*(fd_-fh_)/fd_:.0f} % before regeneration")
print(f"regeneration: braking work in walking {e_walk:.0f} kWh + arm lowering {e_arm:.0f} kWh per shift; {rec:.0f} kWh returned at 60 % x 60 % = {Lreg:.1f} L ({100*Lreg/fh_:.1f} %)")
for a_, b2 in ((.60, .35), (.50, .40)):
    fw = lambda e, wt, k: h8*ts['repositioning_walking']*wt*d_['speed_level_m_s']*eps/e*k*sfc/rho; print(f"   walking part only: electro-hydrostatic {a_:.2f} -> {fw(a_, W, 1/.9):.0f} L, valve control {b2:.2f} -> {fw(b2, W-dm*G/1000, 1.04):.0f} L")
fc = lambda: h8*ts['cutting']*.75*sfc/rho
print(f"   cutting part only: hybrid {fc()*(t['power_kW']/.77+29)/.9:.0f} L, direct {fc()*(t['power_kW']/.811+20)*1.04:.0f} L")

# --- 10. cooling ------------------------------------------------------------------------------------------------------
head('10. Cooling at rated cut, 35 deg C')
Pe = pw['engine_shaft_kW_needed']; Qf = Pe*sfc*42.8/3.6; el = Pe*(1-.90)+t['power_kW']/.77*(1-.975*.96); hy = t['power_kW']/.77*.975*.96-t['power_kW']
print(f"fuel heat {Qf:.0f} kW; jacket + charge air about 32 % = {.32*Qf:.0f} kW (assumption); generator, inverters, motors {el:.0f} kW (65 C loop); hydraulic {hy:.0f} kW; total to coolers {.32*Qf+el+hy:.0f} kW")
print(f"air for a 25 K rise {(.32*Qf+el+hy)/1.006/25/1.12:.1f} m3/s at 35 C; reversing fan and wide-fin cores needed in limestone dust")

# --- 11. loss of engine / all power ------------------------------------------------------------------------------------
head('11. Power loss')
use = 70*.6; print(f"battery 2 x 35 kWh in series, about 700 V, usable {use:.0f} kWh (60 %)")
print(f"finish one step at {pw['walk_level_kW']} kW for {cycle_s(LEVEL)/3:.1f} s = {pw['walk_level_kW']*cycle_s(LEVEL)/3/3600:.2f} kWh; lower the body 0.9 m: {W*.9/3600:.2f} kWh is released, about 5 kW x 60 s = 0.08 kWh of control; walk 100 m clear of the face at 0.25 m/s = {pw['walk_level_kW']*400/3600:.0f} kWh")
print(f"battery power for that {pw['walk_level_kW']} kW = {pw['walk_level_kW']/70:.1f} C continuous (pack rating TO VERIFY); battery also lost: pilot-operated lock valves and spring brakes hold every joint; margins as section 2")

# --- 12. sensitivity ------------------------------------------------------------------------------------------------------
head('12. Sensitivity +/-20 %')
MU0 = (f.S['mu_mine']['value'], f.S['mu_walk']['value'])
def sens(k):
    nm, d, fac = k; f.S['mu_mine']['value'], f.S['mu_walk']['value'] = MU0        # workers are reused: always reset
    if nm == 'friction': f.S['mu_mine']['value'] = MU0[0]*fac; f.S['mu_walk']['value'] = MU0[1]*fac
    if nm == 'mass':
        for i in d['masses']: i['kg'] *= fac
    if nm == 'CoG height':
        for i in d['masses']:
            for kk in ('pos', 'pos_walk', 'pos_mine'):
                if kk in i: i[kk] = [i[kk][0], i[kk][1], i[kk][2]*fac]
    w, fv = f.walking(d); m = f.mining(d); return nm, fac, w, m
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs = [('base', copy.deepcopy(c), 1.0)]+[(n, copy.deepcopy(c), x) for n in ('friction', 'mass', 'CoG height') for x in (.8, 1.2)]
    with ProcessPoolExecutor() as ex:
        for nm, fac, w, m in ex.map(sens, jobs):
            A, Bm = m['LC1_working']['axis_horizontal'], m['LC2_stall']['axis_horizontal']
            print(f"{nm} x{fac}: LC1 tip {A['tipping_fos']} slide {A['sliding_fos']}; LC2 tip {Bm['tipping_fos']} slide {Bm['sliding_fos']}; slope margin {w['slope25']['min_margin_m']} m, slip FoS {w['slip_fos_25deg']}; worst leg {w['worst_leg_vertical_kN']} kN")
    for u in (80, 100, 120):
        q2 = f.icr(t['power_kW'], u, t['ucs_limit_MPa'])*P['rock']['density_t_m3']['value']; print(f"rock {u} MPa: {q2:.1f} t/h net" + ('' if u <= t['ucs_limit_MPa'] else '  (above the KR 165 110 MPa rating: no output claimed)'))

    # --- 13. cost ---------------------------------------------------------------------------------------------------------
    head('13. Cost to prototype (GBP M; every rate except staff and steel is a C2 assumption, no quotations)')
    kg = {i['name']: i['kg'] for i in c['masses']}; st = sum(v for n, v in kg.items() if any(s in n for s in ('frame', 'coxa', 'femur', 'tibia', 'foot', 'boom', 'stick', 'spades', 'guards')))+1300
    items = {'staff 185 person-years x 0.12': 185*.12, f'steelwork {st/1000:.1f} t x 20/kg': st*20/1e6, '18 electro-hydrostatic units x 65k': 18*.065, 'their development and qualification': 1.6, '24 leg cylinders x 20k': .48,
             'engine, generator, battery, inverters, HV': .55, 'drum, drum drive, arm hydraulics, slew': .55, 'cab, ROPS/FOPS design tests': .7, 'controls, sensors, safety PLC': 1.0, 'assembly and test 25 000 h x 65': 1.6,
             'single-leg and foot test rigs': 3.0, 'spares and one spare leg': 1.2, 'quarry trials, site, plant hire 9 months': 2.2, 'certification, independent safety review, insurance': 1.6}
    for n, v in items.items(): print(f'   {n}: {v:.2f}')
    s_ = sum(items.values()); print(f"   subtotal {s_:.1f}; contingency 25 % {s_*.25:.1f}; total {s_*1.25:.1f}. Hybrid-specific part (18 units, their development, generator, battery, HV) about {18*.065+1.6+.45:.1f} before contingency, against about 0.6 for engine pumps and valves")
    head('14. Cab ROPS test loads, ISO 3471 crawler row above 59.5 t (S1)')
    print(f"mass {M/1000:.1f} t: lateral {10*M/1000:.0f} kN, lateral energy {2.03*M/1000:.0f} kJ, vertical {19.61*M/1000:.0f} kN, longitudinal {8*M/1000:.0f} kN (standard does not cover legged machines)")

    # --- 15. design variants on the same machine (information, not the submitted concept) ------------------------------------
    head('15. Variants')
    def var(k): return k[0], f.mining(k[1]), f.production(k[1])
    def scale(d, kgout): s = 1-kgout/sum(i['kg'] for i in d['masses']); [i.update(kg=i['kg']*s) for i in d['masses']]
    V = []; d = copy.deepcopy(c); d['stabilisers'] = []; V.append(('drum, no claw or spades', d))
    d = copy.deepcopy(c); d['tool']['power_kW'] = 160; V.append(('drum at rated 160 kW', d))
    d = copy.deepcopy(c); scale(d, sum(add_kg.values())-sum(sub_kg.values())); V.append(('drum, hybrid parts removed', d))
    e = copy.deepcopy(c); e['tool'].update(type='chain', model='KEMROC EK 160', power_kW=150, max_cutting_force_kN=80.0, drum_diameter_m=.85, rpm=60, ucs_limit_MPa=120)     # S2 catalogue
    for i in e['masses']:
        if i['name'].startswith('KR 165'): i['kg'] = 3700+250
    V.append(('EK 160 chain, claw and spades', e)); d = copy.deepcopy(e); d['stabilisers'] = []; d['masses'] = [i for i in d['masses'] if 'rear spades' not in i['name']]; V.append(('EK 160 chain, no claw or spades', d))
    d = copy.deepcopy(d); scale(d, .15*sum(i['kg'] for i in d['masses'])); V.append(('EK 160 chain, no claw or spades, 15 % lighter', d))
    for n, m, p in map(var, V):
            A, Bm = m['LC1_working']['axis_horizontal'], m['LC2_stall']['axis_horizontal']; print(f"{n}: {m['mass_t']} t; LC1 {A['tipping_fos']} / {A['sliding_fos']}; LC2 {Bm['tipping_fos']} / {Bm['sliding_fos']}; {p['UCS100']['net_t_h']} t/h at 100 MPa")
    d = copy.deepcopy(c); d['gait'].pop('body_shift_xy_per_phase'); w, fv = f.walking(d); print(f"no body sway: worst leg {fv:.0f} kN, slope margin {w['slope25']['min_margin_m']} m, after losing a leg {w['slope25']['min_margin_after_losing_a_stance_leg_m']} m")
