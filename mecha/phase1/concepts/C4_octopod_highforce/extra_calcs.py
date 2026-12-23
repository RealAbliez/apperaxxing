"""C4 octopod: calculations the common tool lacks, on calculator revision P1-0.4. Run: python extra_calcs.py (needs concept.yaml beside it)
Imports the common calculator and changes its inputs in memory only (sensitivities, options). SI, kN, m, kg.
Labels: [S#] = sources/SOURCES.md; [V] = volvopenta.com D13 Stage V page; [R] = Rexroth RE 17332; [CR-B], [CR-C] = reviews B, C; [A] = this file's assumption."""
import sys, math, copy, json, pathlib, time
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'common'))
import numpy as np, yaml, firstpass as f
from scipy.optimize import linprog
G, S, CM, ST = f.G, f.S, f.P['cutting_model'], f.P['structure_common']
KH = f.C['horiz_to_vert_leg_load']
P_DES, P_REL, SIG = ST['cylinder_design_pressure_bar'], ST['cylinder_relief_bar'], ST['weld_design_stress_mpa']*1e6
RHO = 7850
UPL = 1.45         # lugs, bosses, diaphragms, weld on top of plain box [A]
YAW_ARM = 0.32     # m, minimum yaw cylinder arm over +/-35 deg [A]
BORES = {100:70, 110:80, 125:90, 140:100, 160:110, 180:125, 200:140, 220:160, 250:180}   # bore:rod mm, rods as RE 17332
RE17332 = {125:(80,9.2),140:(112,11.9),160:(169,13.9),180:(239,16.8),200:(309,21.5),220:(452,30.9),250:(582,36.9)} # kg at 0 stroke, kg/100 mm [R]

def area(b): return math.pi/4*(b/1000)**2
def ann(b): return area(b)-area(BORES[b])
def cyl_mass(b, stroke):
    """mobile (excavator-type) cylinder: tube wall from hoop stress 200 MPa at 350 bar, rod, plus 45 % for eyes, gland, piston, ports [A]"""
    d = BORES[b]/1000; D = b/1000; t = 35e6*D/2/(200e6-0.6*35e6)
    return 1.45*RHO*math.pi/4*(((D+2*t)**2-D*D)*(stroke+0.12) + d*d*(stroke+0.20))
def mill_mass(b, stroke): z, k = RE17332[b]; return z+k*stroke*10

# ---------------------------------------------------------------- fast stability check (same model as firstpass.mining, axis_horizontal)
def _centres():
    r = np.concatenate([np.arange(0, 8, .4), np.arange(8, 20, 1.5), [25, 35, 60, 200]]); a = np.radians(np.arange(0, 360, 10))
    return np.array([(x*math.cos(b), x*math.sin(b)) for x in r for b in a])
def mining_fast(c, cases=('LC1_working', 'LC2_stall'), side_kN=0.0, stab=True, all_az=True):
    """Slope directions every 10 deg. Sliding is screened with an upper-bound search over rotation centres, then the common tool's LP is run
    on the 25 worst cases, so the result equals firstpass.mining at about 1/15 of the time. side_kN: extra sideways force at the tool (slew push)."""
    M, cg0 = f.masses(c, 'mine'); W = M*G; t = c['tool']; feet = [l['foot'] for l in c['legs']]; sb = (c.get('stabilisers') or []) if stab else []
    th = math.radians(S['slope_mine_deg']['value']); mu = S['mu_mine']['value']; Fw = f.working_force_kN(t); Fs = t['max_cutting_force_kN']
    az = np.radians(np.arange(0, 360, 10)); gv = W*np.stack([math.sin(th)*np.cos(az), math.sin(th)*np.sin(az), -math.cos(th)*np.ones_like(az)], 1); out = {}
    for lc, F0, rn, sup, sp in (('LC1_working', Fw, 1.0, feet, 0), ('LC1w_worn_picks', Fw, 1.5, feet, 0), ('LC2_stall', Fs, 1.0, feet+sb, c.get('spade_shear_kN', 0)*1e3)):
        if lc not in cases: continue
        h = f.hull(sup); pts = np.array(sup, float); Ft = F0*1e3*CM['tool_dynamic_factor']; tip = (99, None); rec = []
        pin = np.linalg.pinv(np.vstack([np.ones(len(pts)), pts.T])); C = np.vstack([_centres(), pts+1e-6]); dist = np.linalg.norm(pts[:, None]-C[None], axis=2)
        e = np.roll(h, -1, 0)-h; e /= np.linalg.norm(e, axis=1)[:, None]; nn = np.stack([-e[:, 1], e[:, 0]], 1)
        for cn, p in t['cut_points'].items():
            p = np.array(p, float); psi = f.heading(c, p); face = -np.array([math.cos(psi), math.sin(psi), 0]); cg = f.cog_slewed(c, psi); e1 = np.cross(face, [0, 0, 1.])
            fr = [((a, j), F+j*side_kN*1e3*e1) for a, F in f.tool_forces(t, face, Ft, rn, 'axis_horizontal') for j in ((0,) if not side_kN else (-1, 1))]
            for a, F in fr:
                for P, E in zip(h, e):
                    A3 = np.array([*P, 0.]); tt = np.array([*E, 0.]); v = np.cross(tt, cg-A3)
                    mg = W*(math.sin(th)*math.hypot(v[0], v[1])-math.cos(th)*v[2]); mf = np.cross(p-A3, F)@tt; fos = 99 if mf <= 0 else -mg/mf
                    if fos < tip[0]: tip = (fos, [cn, a[0]])
            Fa = np.array([F for _, F in fr]); Rr = (gv[None]+Fa[:, None]).reshape(-1, 3); Mo = (np.cross(cg, gv)[None]+np.cross(p, Fa)[:, None]).reshape(-1, 3); N = -Rr[:, 2]
            q = np.stack([Mo[:, 1], -Mo[:, 0]], 1)/N[:, None]; ins = ((q[:, None]-h[None])*nn[None]).sum(2).min(1) > 0
            L = (pin@np.vstack([N, N*q[:, 0], N*q[:, 1]])).T
            for i in np.where(ins & (L < -1e-6*N[:, None]).any(1))[0]: L[i] = f.loads(sup, q[i], N[i])
            cap = mu*np.clip(L, 0, None)+np.r_[np.zeros(len(feet)), np.full(len(sup)-len(feet), sp)]
            lam = ((cap@dist)/np.maximum(abs(Rr[:, :1]*C[:, 1]-Rr[:, 1:2]*C[:, 0]+Mo[:, 2:3]), 1e-6)).min(1); lam[~ins] = 99; lam[N <= 0] = 0
            for i in np.argsort(lam)[:25]: rec.append((lam[i], cn, fr[i//36][0][0], int(i % 36*10), cap[i], Rr[i, :2], Mo[i, 2]))
        rec.sort(key=lambda x: x[0]); best = min(((f.slide_fos(pts, r[4], r[5], r[6]), *r[1:4]) for r in rec[:25]), key=lambda x: x[0])
        out[lc] = {'axis_horizontal': dict(tipping_fos=round(float(tip[0]), 3), tip_case=tip[1], sliding_fos=round(float(best[0]), 3), slide_case=list(best[1:4]))}
    return out

# ---------------------------------------------------------------- leg
def torques(l, r, z, N, h):
    """hip and knee torque for foot at (r, -z) from the hip joint, N up, h outward; also femur angle and knee fold"""
    k = f.ik(l, r, -z)
    if k is None: raise ValueError(f'infeasible pose r={r:.2f} z={z:.2f}')
    th = math.atan2(k[1], k[0]); return th, th-math.atan2(-z-k[1], r-k[0]), N*r+h*z, N*(r-k[0])+h*(z+k[1])
def leg_poses(c, fv, reach):
    """every stance reach of the gait incl. body shift (5 steps) x levelling height (5 steps) x downhill force in, zero, out; plus unloaded swing poses"""
    l = c['leg_geometry']; R, H = l['nominal_reach_m'], l['femur_joint_height_m']
    dz = max(np.linalg.norm(x['foot']) for x in c['legs'])*math.tan(math.radians(c['body_level_capability_deg']))
    out = [torques(l, r, H+d, fv, s*KH*fv) for r in np.r_[np.linspace(*reach, 5), R] for d in np.linspace(-dz, dz, 5) for s in (-1, 0, 1)]
    for r, z in ((R, H-S['step_m']['value']-f.C['step_clearance_m']), (R+0.15, H-0.3), (R-0.25, H-0.3)):
        th, kn, _, _ = torques(l, r, z, 0, 0); out.append((th, kn, 20*r, 15.0))     # swing: leg weight only
    return np.array(out)
def phi_(which, th, kn): return (math.pi/2-th) if which == 'hip' else (math.pi-kn)
def linkage(poses, which, ncyl, a_rng, b_rng, sign):
    """triangle linkage (base radius a, lug radius b, offset g): lightest bore holding every pose at P_DES, with Lmax <= 2 Lmin - 0.45 m"""
    ph0 = phi_(which, poses[:, 0], poses[:, 1]); T = sign*poses[:, 2 if which == 'hip' else 3]; best = None
    for a in a_rng:
        for b in b_rng:
            for g in np.radians(np.arange(-40, 41, 5)):
                ph = ph0+g
                if ph.min() < .15 or ph.max() > 2.9: continue
                Ln = np.sqrt(a*a+b*b-2*a*b*np.cos(ph))
                if Ln.max() > 2*Ln.min()-.45: continue
                F = T*Ln/(a*b*np.sin(ph))/ncyl; push, pull = max(F.max(), 0), max(-F.min(), 0); st = Ln.max()-Ln.min()+.04
                for bo in BORES:
                    p = max(push/area(bo), pull/ann(bo))/100
                    if p <= P_DES:
                        m = ncyl*cyl_mass(bo, st)
                        if best is None or m < best['kg']-1e-9 or (abs(m-best['kg']) < 1e-9 and p < best['bar']):
                            best = dict(which=which, n=ncyl, bore=bo, rod=BORES[bo], stroke=round(float(st), 2), a=float(a), b=float(b), g=float(g), sign=sign, kg=m, bar=float(p),
                                        min_arm=float((a*b*np.sin(ph)/Ln).min()), push=float(push), mill_kg=ncyl*mill_mass(bo, st) if bo in RE17332 else None)
                        break
    return best
def bar_(d, th, kn, T):
    """cylinder pressure (bar) for joint torque T (kNm) at a pose"""
    ph = phi_(d['which'], th, kn)+d['g']; F = d['sign']*T*math.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*math.cos(ph))/(d['a']*d['b']*math.sin(ph))/d['n']
    return F/area(d['bore'])/100 if F > 0 else -F/ann(d['bore'])/100
def yaw_bar(bo, T): return T/YAW_ARM/(area(bo)+ann(bo))/100
def box(cases, hmax, bmax):
    """lightest box (h deep, b wide, t) with My/Wy + Mz/Wz <= weld design stress for every (My, Mz) pair; plate slenderness b/t <= 36"""
    C = np.array(cases)*1e3; best = None
    for h in np.arange(.36, hmax+.001, .02):
        for b in np.arange(.30, bmax+.001, .02):
            for t in np.arange(.008, .046, .001):
                if max(h, b)/t > 36: continue
                Iy = (b*h**3-(b-2*t)*(h-2*t)**3)/12; Iz = (h*b**3-(h-2*t)*(b-2*t)**3)/12; s = C[:, 0]*h/2/Iy+C[:, 1]*b/2/Iz
                if s.max() <= SIG:
                    m = RHO*(b*h-(b-2*t)*(h-2*t)); i = s.argmax()
                    if best is None or m < best[0]: best = (float(m), float(h), float(b), float(t), float(s[i]/1e6), float(C[i, 1]*b/2/Iz/1e6))
                    break
    return best
def leg_moments(c, fv, reach):
    """(vertical-plane, sideways) moment pairs at femur root and knee. The horizontal foot load KH*fv has one direction at a time:
    KH*fv*cos(a) in the leg plane, KH*fv*sin(a) across it, so hip and yaw maxima do not coincide."""
    l = c['leg_geometry']; dz = max(np.linalg.norm(x['foot']) for x in c['legs'])*math.tan(math.radians(c['body_level_capability_deg'])); hip, knee = [], []
    for r in reach:
        for d in (-dz, 0, dz):
            for a in np.radians(np.arange(0, 181, 15)):
                _, _, T1, T2 = torques(l, r, l['femur_joint_height_m']+d, fv, KH*fv*math.cos(a)); k = f.ik(l, r, -l['femur_joint_height_m']-d); s = KH*fv*math.sin(a)
                hip.append((abs(T1), s*r)); knee.append((abs(T2), s*math.hypot(r-k[0], l['femur_joint_height_m']+d+k[1])))
    return hip, knee
def leg_design(c, fv, reach, k_cyl=1.0, fixed=None):
    """one leg. k_cyl > 1 oversizes hip and knee cylinders for the lost-leg case."""
    l = c['leg_geometry']; P = leg_poses(c, fv, reach); Th, Tk = abs(P[:, 2]).max(), abs(P[:, 3]).max(); Ty = KH*fv*(reach[1]+l['coxa_m']); PP = P.copy(); PP[:, 2:] *= k_cyl
    hip = linkage(PP, 'hip', 2, np.arange(.45, 1.16, .05), np.arange(.45, 1.16, .05), 1)
    knee = min([k for k in (linkage(PP, 'knee', 1, np.arange(.45, 1.21, .05), np.arange(.30, .66, .05), s) for s in (-1, 1)) if k], key=lambda k: k['kg'])
    ybo = next(b for b in BORES if yaw_bar(b, Ty) <= P_DES)
    for d in (hip, knee): d['bar'] /= k_cyl
    yaw = dict(n=2, bore=ybo, rod=BORES[ybo], stroke=.42, kg=2*cyl_mass(ybo, .42), bar=yaw_bar(ybo, Ty), min_arm=YAW_ARM)
    mh, mk = leg_moments(c, fv, reach); fem, tib = box(mh, .56, .48), box(mk, .48, .44)
    m = {'femur (S690QL box)': UPL*l['femur_m']*fem[0], 'tibia (tapers to 55 % at ankle)': UPL*.8*l['tibia_m']*tib[0], 'coxa bracket, tower, kingpin': UPL*(l['coxa_m']+.75)*fem[0]+130,
         'hip cylinders': hip['kg'], 'knee cylinder': knee['kg'], 'yaw cylinders': yaw['kg'], 'pins, bushes, seals (6 joints)': .12*Th, 'foot plate, cleats, ankle ball': 380*c['foot_area_m2']+60,
         'valve block, hoses, sensors, guards': 160}
    return dict(Th=Th, Tk=Tk, Ty=Ty, reach=reach, hip=hip, knee=knee, yaw=yaw, fem=fem, tib=tib, mass=m, total=sum(m.values()))

# ---------------------------------------------------------------- gaits and loss of a leg
PAIR = [['L1', 'R4'], ['L2', 'R3'], ['L4', 'R1'], ['L3', 'R2']]
def regait(c, g): d = copy.deepcopy(c); d['gait'].update(phases=g, body_shift_xy_per_phase=[c['gait']['body_shift_xy_per_phase'][0]]*len(g)); return d
def lost_leg(c, L, slope_deg, step=15):
    """after losing any stance leg at any gait instant and slope direction: smallest achievable worst cylinder pressure over the surviving legs.
    Pose by pose: true reach and height of each leg, ground reaction vertical in the world and so inclined in the leaning body. Relief valves let an
    overloaded leg give and pass load on, so a split with every leg below relief is enough for the machine to stand (static, lower-bound argument)."""
    l = c['leg_geometry']; M, cg = f.masses(c, 'walk'); W = M*G/1e3; th = math.radians(slope_deg); lev = math.radians(min(slope_deg, c['body_level_capability_deg'])); lam = th-lev
    sh = np.array(c['gait']['body_shift_xy_per_phase'], float); nom = {x['id']: np.array(x['foot'], float) for x in c['legs']}; worst = (0,); n = bad = 0; over = 0; loadmax = 0; mm = 9; el = 0
    for ph in range(len(c['gait']['phases'])):
        for fr in (0, 1):
            ft = f.gait_feet(c, ph, fr); ids = list(ft)
            for az in range(0, 360, step):
                u = np.array([math.cos(math.radians(az)), math.sin(math.radians(az))]); off = cg[2]*(math.tan(lam)+f.C['walk_accel_g']); sq = np.eye(2)-(1-math.cos(th))*np.outer(u, u)
                q = cg[:2]+sh[ph]+off*u; co = []
                for i in ids:
                    d = ft[i]-nom[i]+np.array([0, math.copysign(l['nominal_reach_m']+l['coxa_m'], nom[i][1])])-sh[ph]; rr = np.linalg.norm(d); e = d/rr; r = rr-l['coxa_m']
                    z = l['femur_joint_height_m']+(ft[i]@u)*math.tan(lev); N, h = math.cos(lam), -math.sin(lam)*(u@e)
                    a, b, T1, T2 = torques(l, r, z, N, h); co.append(max(bar_(L['hip'], a, b, T1), bar_(L['knee'], a, b, T2), yaw_bar(L['yaw']['bore'], abs(math.sin(lam)*(u[0]*e[1]-u[1]*e[0]))*rr)))
                P_ = np.array([sq@ft[i] for i in ids]); co = np.array(co)
                for x in range(len(ids)):
                    k = [j for j in range(len(ids)) if j != x]; pp = P_[k]; n += 1; m = f.margin(pp, q); mm = min(mm, m)
                    if m <= 0: bad += 1; continue
                    ld = f.loads(pp, q, W)
                    el = max(el, float((ld*co[k]).max()))
                    if (ld*co[k]).max() <= .97*max(worst[0], 1): continue
                    A = np.vstack([np.ones(len(k)), pp.T]); nk = len(k)
                    R = linprog(np.r_[np.zeros(nk), 1], A_ub=np.hstack([np.diag(co[k]), -np.ones((nk, 1))]), b_ub=np.zeros(nk), A_eq=np.hstack([A, np.zeros((3, 1))]), b_eq=W*np.array([1, *q]), bounds=[(0, None)]*(nk+1), method='highs')
                    v = R.x[-1]; over += v > P_REL
                    if v > worst[0]: worst = (float(v), ids[x], az, ph, float(R.x[:-1].max()))
    return dict(worst_bar=round(worst[0]), case=worst[1:4], load_kN=round(worst[4]), margin=round(mm, 3), tips=bad, over_relief=int(over), n=n, equal_stiffness_bar=round(el))

def gait_flow(c, L, v, sets, stride, lift=0.25):
    """pump flow while walking, body level; one leg's cylinder rates over a cycle, overlaid for all legs. naive: every cylinder at full area.
    swing circuit: in the air the hip runs on one cylinder (other prefilled from an accumulator), hip and knee extend regeneratively, yaw on one annulus."""
    l = c['leg_geometry']; N = len(sets); cyc = stride*N/(N-1)/v; n = 400; t = np.arange(n)/n; y = l['nominal_reach_m']+l['coxa_m']; q = np.zeros((n, 3)); s = 1/N
    ln = lambda d, ph: math.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*math.cos(ph+d['g']))
    for i, u in enumerate(t):
        if u < s: w = u/s; x = stride*(-.5+w-math.sin(2*math.pi*w)/2/math.pi); zz = lift*math.sin(math.pi*w)**2
        else: x = stride*(.5-(u-s)/(1-s)); zz = 0
        th, kn, _, _ = torques(l, math.hypot(y, x)-l['coxa_m'], l['femur_joint_height_m']-zz, 0, 0); q[i] = ln(L['hip'], math.pi/2-th), ln(L['knee'], math.pi-kn), YAW_ARM*math.atan2(x, y)
    d = (np.roll(q, -1, 0)-np.roll(q, 1, 0))/(2*cyc/n); sw = t < s; Q = np.zeros((3, n))
    for j, k in enumerate(('hip', 'knee', 'yaw')):
        a, an = area(L[k]['bore']), ann(L[k]['bore']); e = abs(d[:, j]); full = e*(a+an) if k == 'yaw' else np.where(d[:, j] > 0, a, an)*e*L[k]['n']
        Q += full, np.where(sw, e*an if k == 'yaw' else np.where(d[:, j] > 0, a-an, an)*e, 0), np.where(sw, 0, full)
    a, b, st = [sum(len(p)*np.roll(x, round(i*n/N)) for i, p in enumerate(sets))*6e4 for x in Q]; kw = st.mean()*250/600+b.mean()*100/600
    return dict(naive_peak=round(a.max()), swing_peak=round(b.max()), stance_peak=round(st.max()), pump_kW=round(kw), engine_kW=round((kw+c['drive']['aux_kW'])/c['drive']['engine_to_drive_efficiency']))
def walk_fast(c):
    """firstpass.walking without its lost-leg load LP (lost_leg() does that pose by pose)"""
    k = f.minmax_load; f.minmax_load = lambda *a: 0.; r = f.walking(c); f.minmax_load = k; return r
def turning(c):
    """R25: smallest 25 deg support margin while turning on the spot, one full stride at the outermost foot"""
    M, cg = f.masses(c, 'walk'); th = math.radians(S['slope_walk_deg']['value']); lam = th-math.radians(c['body_level_capability_deg']); nom = {x['id']: np.array(x['foot'], float) for x in c['legs']}; R = max(map(np.linalg.norm, nom.values())); mm = 9
    sh = np.array(c['gait']['body_shift_xy_per_phase'][0], float)
    for ph in range(len(c['gait']['phases'])):
        for fr in (0, 1):
            ft = f.gait_feet(c, ph, fr); pp = []
            for i, q in ft.items(): a = (q[0]-nom[i][0])/R; pp.append([nom[i][0]*math.cos(a)-nom[i][1]*math.sin(a), nom[i][0]*math.sin(a)+nom[i][1]*math.cos(a)])
            for az in np.radians(range(0, 360, 10)):
                u = np.array([math.cos(az), math.sin(az)]); sq = np.eye(2)-(1-math.cos(th))*np.outer(u, u); mm = min(mm, f.margin(np.array([sq@p for p in pp]), cg[:2]+sh+cg[2]*(math.tan(lam)+f.C['walk_accel_g'])*u))
    return mm
def fos(m, lc): x = m[lc]['axis_horizontal']; return f"{x['tipping_fos']:.2f}/{x['sliding_fos']:.2f}"
def out(t, limit, u=100, low=False):
    """net t/h with the tool's UCS limit replaced; zero above the limit"""
    q = {**t, 'ucs_limit_MPa': limit}; return 0.0 if u > limit else 2.5*(f.low(q, u) if low else f.icr(t['power_kW'], u, limit))
def rng(c, u=100): p = f.production(c)[f'UCS{u}']; return f"{p.get('low_net_t_h', 0):.1f}-{p['net_t_h']:.1f}"
def scaled(c, F):   # same machine with the tangential force set to F (power scaled at constant speed)
    d = copy.deepcopy(c); d['tool']['power_kW'] *= F/f.working_force_kN(c['tool']); return d
def fit160(c):
    d = copy.deepcopy(c); d['tool'].update(model='KEMROC EK 160', power_kW=150, max_cutting_force_kN=80.0, ucs_limit_MPa=120, drum_diameter_m=.85, rpm=65); d['masses'][0]['kg'] = 3650; return d
def brief(c): m = mining_fast(c); return f"LC1 {fos(m,'LC1_working')} | LC2 {fos(m,'LC2_stall')}"
def P_(t): print('\n== '+t)

def main():
    t0 = time.time(); c = yaml.safe_load(open(HERE/'concept.yaml')); w, fv = walk_fast(c); M = w['mass_kg']; W = M*G/1e3; t = c['tool']; Fw = f.working_force_kN(t); Fs = t['max_cutting_force_kN']; J = f.joints(c, fv); reach = J['stance_reach_range_m']
    kg = {m['name']: m['kg'] for m in c['masses']}; li = lambda s: next(v for k, v in kg.items() if s in k)
    P_('1. LEG: loads, linkage, cylinders at every gait pose, sections with sideways bending'); L = leg_design(c, fv, reach); leg = kg['leg L1']
    print(f"  {M/1e3:.1f} t, leg load {fv:.0f} kN; hip {L['Th']:.0f}, knee {L['Tk']:.0f}, yaw {L['Ty']:.0f} kNm (common tool {J['hip_pitch_kNm']}/{J['knee_kNm']}/{J['hip_yaw_kNm']}); stance reach {reach}")
    for k in ('hip', 'knee', 'yaw'):
        d = L[k]; print(f"  {k:5} {d['n']} x {d['bore']}/{d['rod']} stroke {d['stroke']} m, min arm {d['min_arm']:.2f} m, worst {d['bar']:.0f} bar (limit {P_DES}), {d['kg']:.0f} kg" + (f"; RE 17332 mill type {d['mill_kg']:.0f} kg" if d.get('mill_kg') else ''))
    for n, b in (('femur', L['fem']), ('tibia', L['tib'])): print(f"  {n} box {b[1]:.2f} x {b[2]:.2f} m x {b[3]*1e3:.0f} mm, {b[4]:.0f} MPa of which sideways bending {b[5]:.0f} MPa")
    print('  ', {k: round(v) for k, v in L['mass'].items()}); print(f"  leg total {L['total']:.0f} kg; listed {leg} -> {'OK' if leg >= L['total']-15 else 'UNDER-LISTED'}; eight legs {8*leg*1.15/M*100:.0f} % of machine; mill-type cylinders would add {(L['hip']['mill_kg']+L['knee']['mill_kg']-L['hip']['kg']-L['knee']['kg'])*8*1.15/1e3:.1f} t")
    Pcr = math.pi**2*210e6*math.pi*(L['hip']['rod']/1e3)**4/64/(2*L['hip']['stroke']+.5)**2; print(f"  hip rod Euler FoS {Pcr/L['hip']['push']:.1f}")

    P_('2. ARM, SLEW, FRAME'); F2 = 1.25*Fs; wt = li('cutting tool')*1.15*G/1e3; tl, sl, bl = 1.9, 1.7, 2.6
    for n, Mo, arm, nc, h, b, le in (('tilt', F2*tl*1.05, .5, 1, 0, 0, 0), ('stick', F2*(tl+sl+.6)+wt*2.6, .65, 1, .6, .45, sl), ('boom', F2*2**.5*4.3+wt*3.6+2.3*1.15*G*1.5, .75, 2, .8, .55, bl)):
        F = Mo/arm/nc; bo = next(x for x in BORES if area(x)*P_DES*100 >= F); s = f"  {n:6}{Mo:5.0f} kNm at stall, {nc} x bore {bo}, {F/area(bo)/100:.0f} bar, {nc*cyl_mass(bo, 1.0):.0f} kg"
        if le: lat = .1*F2*4.6; q = box([(Mo, lat)], h, b); s += f"; box {q[1]:.2f} x {q[2]:.2f} x {q[3]*1e3:.0f} mm, {q[4]:.0f} MPa, steel {1.6*le*q[0]:.0f} kg"
        print(s)
    for n, x, z, p in (('high', 5.7, 6.0, 0), ('reach', 6.2, 3.0, 0), ('low', 5.4, .5, 45)): q = math.hypot(x-tl*math.cos(math.radians(p))-2.2, z+tl*math.sin(math.radians(p))-3.2); print(f"  R12 {n}: shoulder to wrist {q:.2f} m, arm covers 0.9-4.3 m -> {'OK' if .95 < q < 4.25 else 'FAIL'}")
    Mb = F2*2**.5*4.3+wt*3.6; q = box([(Mb/2, L['Ty']/2)], .70, .44); fr = 2*9.6*q[0]*1.15+4*1.8*RHO*(.70*.50-.668*.468)+900+800+450
    print(f"  hip frame longeron {q[1]:.2f} x {q[2]:.2f} x {q[3]*1e3:.0f} mm: {Mb/2:.0f} kNm vertical with {L['Ty']/2:.0f} kNm sideways from leg yaw, {q[4]:.0f} MPa; frame {fr:.0f} kg, listed {li('hip frame')}")
    ax = np.array(c['slew']['axis']); R6 = t['cut_points']['high'][0]-ax[0]; sm = [m for m in c['masses'] if m.get('slews')]; ms = sum(m['kg'] for m in sm)*1.15; cs = sum(m['kg']*(np.array(m.get('pos_mine', m['pos']))[:2]-ax) for m in sm)*1.15/ms
    Rm = max(math.hypot(p[0]-ax[0], p[1]) for p in t['cut_points'].values()); grav = ms*G/1e3*math.sin(math.radians(10))*np.linalg.norm(cs); side = f.P['cutting_model']['side_force_fraction']*1.25*Fw*Rm
    print(f"  slewing mass {ms/1e3:.1f} t, CoG {np.linalg.norm(cs):.2f} m from axis; holding moment needed: 10 % side force {side:.0f} + 10 deg slope {grav:.0f} = {side+grav:.0f} kNm (stall side force {side*Fs/Fw+grav:.0f})")
    T0 = (area(140)+ann(140))*.70*1e2; Tset = 200.0; Ts = 1.1*Tset; Rh = t['cut_points']['high_side_L'][0]-ax[0]
    lo, hi = 0., 500.
    for _ in range(8):
        x = (lo+hi)/2; d = scaled(c, 1e-3); d['tool']['max_cutting_force_kN'] = 1e-3; lo, hi = (x, hi) if mining_fast(d, ('LC1_working',), x)['LC1_working']['axis_horizontal']['sliding_fos'] >= 1 else (lo, x)
    print(f"  sideways push at the tool that slides the machine, eight feet, no spades, any 10 deg slope: {lo:.0f} kN; at the furthest point ({Rm:.1f} m) {lo*Rm:.0f} kNm. Old cylinders 2 x 200/140 at 350 bar: {(area(200)+ann(200))*.7*350*100:.0f} kNm")
    print(f"  slew cylinders 2 x 140/100, arm 0.70 m, passive port relief set {Tset:.0f} kNm = {Tset/T0:.0f} bar; +10 % tolerance {Ts:.0f} kNm = {Ts/Rh:.0f} kN at the tool; slew-only sliding margin {lo/(Ts/Rm):.1f}; holding margin {Tset*.9/(side+grav):.2f} at -10 %")
    m = mining_fast(c, ('LC1_working', 'LC2_stall'), side_kN=max(Ts/Rh-side/Rm-grav/Rm, 0)); print(f"  LC1 with the slew pushing at relief at the same moment: {fos(m,'LC1_working')}; LC2 {fos(m,'LC2_stall')}")

    P_('3. WALKING FLOW AND POWER'); WV = c['gait']['phases']; pw = {}
    for n, v, g in (('level 0.25 m/s, two-leg gait', .25, PAIR), ('level 0.25 m/s, one-leg gait', .25, WV), ('25 deg 0.10 m/s, one-leg gait', .10, WV)): pw[n[:5]+g[0][0]+str(len(g))] = q = gait_flow(c, L, v, g, c['gait']['stride_m']); print(f'  {n}: {q}')
    lev = pw['levelL14']; print(f"  pumps 3 x A11VLO260 at 2 140 rpm: {3*.260*2140*.95:.0f} l/min")

    P_('4. FORCE CAP: chain torque limited by relief, not only by power'); T73 = 73.0; bar = lambda F: F*t['drum_diameter_m']/2/T73*380
    X = np.log([53, 71, 70.6, 84.2, 94.4, 169.8]); Y = np.log([80, 80, 100, 100, 120, 140]); b_, _ = np.polyfit(X, Y, 1); base = mining_fast(c)
    print(f"  {t['power_kW']} kW at {t['rpm']} rpm: {Fw:.1f} kN = {bar(Fw):.0f} bar (73 kNm at 380 bar). Stability at tangential force F (LC1 rules) and what is left of the 140 MPa rating at relief F:")
    for F in (Fw, Fw*1.05, 105, 124, Fs):
        m = mining_fast(scaled(c, F), ('LC1_working',)); l1, l2 = 140*F/Fs, 140*(F/Fs)**b_; z = lambda u: f"{out(t, l1, u, True):.1f}-{out(t, l2, u):.1f}"
        print(f"   F {F:5.1f} kN, {bar(F):.0f} bar: LC1 {fos(m,'LC1_working')}; rating {l1:.0f} MPa (proportional) to {l2:.0f} MPa (exponent {b_:.2f}, EKT range); net at 50/75/100 MPa {z(50)} / {z(75)} / {z(100)} t/h")
    for r_ in (36, 32): m = mining_fast(scaled(c, Fw*t['rpm']/r_), ('LC1_working',)); print(f"   without the cap, chain slowed to {r_} rpm at full power: {Fw*t['rpm']/r_:.0f} kN, LC1 {fos(m,'LC1_working')}")

    P_('5. TOOL OPTIONS AND FALLBACK'); print(f"  EK 220 as designed: {M/1e3:.1f} t, {brief(c)}, {rng(c,50)} / {rng(c,75)} / {rng(c)} t/h at 50/75/100 MPa")
    d = fit160(c); w1, f1 = walk_fast(d); m1 = mining_fast(d); mu = S['mu_mine']['value']; pr = f.power(d, w1['mass_kg'])
    print(f"  EK 160 fallback: {w1['mass_kg']/1e3:.1f} t, F {f.working_force_kN(d['tool']):.1f} kN, LC1 {fos(m1,'LC1_working')}, LC2 {fos(m1,'LC2_stall')}, 25 deg margin {w1['slope25']['min_margin_m']}, leg lost {w1['slope25']['min_margin_after_losing_a_stance_leg_m']}, leg load {f1:.0f} kN; {rng(d,50)} / {rng(d,75)} / {rng(d)} t/h; engine {pr['engine_shaft_kW_needed']} kW, {pr['shift_fuel_L']} l")
    print(f"   leg lost, worst pressure: {lost_leg(d, L, 25, 45)}")
    x = mining_fast(scaled(d, 80), ('LC1_working',)); print(f"   full 80 kN under LC1 rules (no cap needed, 120 MPa rating kept): {fos(x,'LC1_working')}")
    S['mu_mine']['value'] = mu*.8; a, b, x = mining_fast(c), mining_fast(d), mining_fast(scaled(d, 80), ('LC1_working',)); S['mu_mine']['value'] = mu; print(f"   friction -20 %: EK 160 LC1 {fos(b,'LC1_working')} LC2 {fos(b,'LC2_stall')}, at full 80 kN {fos(x,'LC1_working')}; EK 220 LC1 {fos(a,'LC1_working')} LC2 {fos(a,'LC2_stall')}")
    e = copy.deepcopy(c); e['tool'].update(max_cutting_force_kN=169.8, drum_diameter_m=.86, rpm=40); e['masses'][0]['kg'] = 3550; print('  EKT 220 (older data, 40 rpm):', brief(e))
    d = copy.deepcopy(c); d['spade_shear_kN'] = 0; a = brief(d); d['spade_shear_kN'] = 60; b = brief(d); d.pop('stabilisers'); print(f"  spades: grip 0 {a}; grip 60 kN {b}; none fitted {brief(d)}")
    Kp = math.tan(math.radians(67.5))**2; print(f"  spade grip in loose rubble, 1.2 m wide, 0.6 m deep, phi 45, 20 kN/m3: {Kp*20*.36/2*1.2:.0f} kN, used {c['spade_shear_kN']} kN each; rock slot 0.15 m deep: {c['spade_shear_kN']/1e3/1.2/.15:.2f} MPa")

    P_('6. FRICTION LIMITS (R28)'); lo, hi = .4, mu
    for _ in range(6):
        x = (lo+hi)/2; S['mu_mine']['value'] = x; lo, hi = (lo, x) if mining_fast(c, ('LC1_working',))['LC1_working']['axis_horizontal']['sliding_fos'] >= 1.3 else (x, hi)
    S['mu_mine']['value'] = mu; print(f"  LC1 sliding 1.3 needs bench friction {hi:.2f} (assumed {mu})")
    for x in (.7, .6, .5, .4): z = next(a for a in np.arange(30, 0, -.5) if x*math.cos(math.radians(a))/math.sin(math.radians(a)) >= 1.3); print(f'  walking friction {x}: steepest slope with slip FoS 1.3 is {z:.0f} deg')
    a25 = math.radians(25); print(f"  slip FoS at 25 deg with 0.05 g downhill: {.7*math.cos(a25)/(math.sin(a25)+.05):.2f}")

    P_('7. LOSS OF ONE LEG, LOSS OF POWER')
    print('  25 deg, one-leg gait: ', lost_leg(c, L, 25)); print('  level, two-leg gait:  ', lost_leg(regait(c, PAIR), L, 0, 30)); print('  level, one-leg gait:  ', lost_leg(c, L, 0, 30))
    ws, fs = walk_fast(regait(c, PAIR)); print(f"  two-leg gait on 25 deg would leave {ws['slope25']['min_margin_after_losing_a_stance_leg_m']} m; used on level only")
    o = {}
    for l in ('L1', 'L2', 'L3', 'L4', 'R1', 'R4'): d = copy.deepcopy(c); d['legs'] = [x for x in c['legs'] if x['id'] != l]; o[l] = fos(mining_fast(d, ('LC1_working',)), 'LC1_working')
    print('  LC1 with a leg lost while cutting:', o)
    for lf in (.25, .65): print(f"  if a foot had to catch the machine: {lf} m lift + 0.15 m lower ground on a 6.8 m track = {math.degrees(math.asin((lf+.15)/6.8)):.1f} deg tilt (limit 10)")
    print(f"  turning on the spot on 25 deg (R25): margin {turning(c):.2f} m")

    P_('8. ENGINE AND COOLING'); R = json.loads((HERE/'results.json').read_text()) if (HERE/'results.json').exists() else f.run(c); need = R['power']['engine_shaft_kW_needed']; Pe = 405; tr = f.C['diesel_sfc_kg_kwh']*need*42.7/3.6; hyd = R['power']['cutting_kW']-t['power_kW']; ew = lev['engine_kW']; hw = lev['pump_kW']+c['drive']['aux_kW']-W*.25*f.C['specific_resistance']
    print(f"  cutting {need} kW ({need/Pe*100:.0f} % of 405), level walking {ew} kW ({ew/Pe*100:.0f} %); heat cutting {tr*.33+hyd:.0f} kW, level walking {tr*.33*ew/need+hw:.0f} kW; fuel {R['power']['shift_fuel_L']} l, tank 550 l = {550/R['power']['shift_fuel_L']:.2f} shifts")

    P_('9. SENSITIVITY +/-20 %: 25 deg margin, leg lost | LC1 | LC2'); base_ = lambda d: (lambda s: f"{s['min_margin_m']:.2f}, {s['min_margin_after_losing_a_stance_leg_m']:.2f} | {brief(d)}")(walk_fast(d)[0]['slope25']); print('  base     ', base_(c))
    for k in (.8, 1.2):
        S['mu_mine']['value'] = mu*k; print(f'  mu x{k}   ', brief(c), f"slip {1.501*k:.2f}"); S['mu_mine']['value'] = mu
        d = copy.deepcopy(c); [m.update(kg=m['kg']*k) for m in d['masses']]; print(f'  mass x{k} ', base_(d), f"hip about {L['hip']['bar']*k:.0f} bar")
        d = copy.deepcopy(c); [m.update({q: [m[q][0], m[q][1], m[q][2]*k]}) for m in d['masses'] for q in ('pos', 'pos_walk', 'pos_mine') if q in m]; print(f'  CoG z x{k}', base_(d))
        print(f"  rock x{k} at 100 MPa: {out(t, t['ucs_limit_MPa'], 100*k):.1f} t/h (upper)")

    P_('10. ROPS, MODULES, RAKING'); print(f"  ISO 3471 crawler row [S1]: lateral {10*M/1e3:.0f} kN, {2.03*M/1e3:.0f} kJ, vertical {19.61*M/1e3:.0f} kN, longitudinal {8*M/1e3:.0f} kN"); mt = {k: v*1.15/1e3 for k, v in kg.items()}; g = lambda *k: sum(v for n, v in mt.items() if any(x in n for x in k))
    print(f"  modules: frame + power pack {g('hip frame','engine','cooling','pumps','fuel','oil','central','electrics','access','spades'):.1f} t; torso + cab + ring {g('torso','cab','slew'):.1f} t; arms + tool {g('cutting','adapter','stick','boom','brace'):.1f} t; four legs {4*mt['leg L1']:.1f} t each side")
    print(f"  raking 1.6 x 0.25 x 1.5 m x 0.6 fill per 18 s: {1.6*.25*1.5*.6*60/18:.2f} m3/min")
    P_('11. COST TO PROTOTYPE, GBP M (rates [A]; staff and steel from params.yaml)'); sr, sf = f.P['cost_basis']['loaded_staff_gbp_per_person_year']/1e6, f.P['cost_basis']['fabricated_structural_steel_gbp_per_kg']/1e6
    st = (8*sum(v for k, v in L['mass'].items() if k.startswith(('femur', 'tibia', 'coxa', 'foot')))+li('hip frame')+li('torso')+1400+li('boom')+li('stick')-1700+2000+900)*1.15
    I = {'engineering 130 p-y': 130*sr, 'safety case 14 p-y + fees': 14*sr+.8, 'rigs': 3.2, 'cutting trials, EK 220 and EK 160, hired 70 t excavator': 1.0, f'structure {st/1e3:.0f} t': st*sf, 'cylinders 52 at 12 k': .624, 'leg valves and sensors 24 x 22 k': .528, 'slew relief, chain torque limiter': .05,
         'engine, pumps, cooling, hoses': .75, 'cutter and spares': .45, 'cab, ROPS/FOPS tests, controls hardware': 1.1, 'assembly 18 p-y': 18*sr, 'spares, second leg pair': 1.6, 'quarry trials 20 p-y + 1.6': 20*sr+1.6, 'workshop, transport, insurance': 2.4}
    for k, v in I.items(): print(f'  {k:58}{v:6.2f}')
    s = sum(I.values()); print(f"  subtotal {s:.1f}; +20 % {1.2*s:.1f}; +30 % {1.3*s:.1f} (limit 50.0); 50.0 is reached at +{(50/s-1)*100:.0f} %; [CR-C] mean 46 % growth {1.46*s:.1f}")
    print(f'\nrun time {time.time()-t0:.0f} s')
if __name__ == '__main__': main()
