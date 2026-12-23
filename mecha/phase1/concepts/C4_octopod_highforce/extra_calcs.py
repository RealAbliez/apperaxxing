"""C4 octopod: calculations the common tool lacks. Run: python extra_calcs.py  (needs concept.yaml beside it; about 1 min)
Imports the common calculator and changes its parameters in memory only (sensitivities). SI, kN, m, kg.
Labels: [S#] = sources/SOURCES.md; [V] = volvopenta.com D13 Stage V page; [L] = liebherr.com bearing page; [R] = Rexroth RE 17332;
[A] = this file's assumption."""
import sys, math, copy, json, pathlib, itertools
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'common'))
import numpy as np, yaml, firstpass as f
from scipy.optimize import nnls
G, S, CM = f.G, f.S, f.P['cutting_model']
KH = f.C['horiz_to_vert_leg_load']

# ---------------- design constants of this concept
P_DES = 320e5      # Pa, cylinder pressure allowed at the worst dynamic leg load; port relief 350 bar [A]
P_RET = 300e5      # Pa, on the annulus side [A]
SIG   = 180e6      # Pa, S690QL box, weld class FAT 90, about 2.5e5 worst-load cycles: 90*(2e6/2.5e5)^(1/3) = 180 [A]
RHO   = 7850
FEM_BOX, TIB_BOX = (0.52, 0.38), (0.42, 0.34)   # depth, width (m)
UPL   = 1.45       # lugs, bosses, diaphragms, weld on top of plain box [A]
BORES = {100:70, 110:80, 125:90, 140:100, 160:110, 180:125, 200:140, 220:160, 250:180}   # bore:rod mm, rods as RE 17332
RE17332 = {125:(80,9.2),140:(112,11.9),160:(169,13.9),180:(239,16.8),200:(309,21.5),220:(452,30.9),250:(582,36.9)} # kg at 0 stroke, kg/100 mm [R, A-grade]

def area(b): return math.pi/4*(b/1000)**2
def cyl_mass(b, stroke):
    """mobile (excavator-type) cylinder: tube wall from hoop stress 200 MPa at 350 bar, rod, plus 45 % for eyes, gland, piston, ports [A]"""
    d = BORES[b]/1000; D = b/1000; t = 35e6*D/2/(200e6-0.6*35e6)
    return 1.45*RHO*math.pi/4*(((D+2*t)**2-D*D)*(stroke+0.12) + d*d*(stroke+0.20))
def mill_mass(b, stroke): z, k = RE17332[b]; return z+k*stroke*10

def ik_angles(l, r, z):
    """femur angle above horizontal and interior knee angle, knee-up; joint at origin, foot at (r,-z)"""
    k = f.ik(l, r, -z)
    if k is None: raise ValueError(f'infeasible pose r={r:.2f} z={z:.2f}')
    th = math.atan2(k[1], k[0]); ph = math.atan2(-z-k[1], r-k[0])
    return th, th-ph, k

def leg_poses(c, fv):
    """(femur angle, knee fold, hip torque, knee torque) for stance and unloaded swing poses.
    + hip torque = femur pushed up; + knee torque = tibia pushed up/out about the knee."""
    l = c['leg_geometry']; R, H = l['nominal_reach_m'], l['femur_joint_height_m']
    half = max(np.linalg.norm(x['foot']) for x in c['legs']); sl = math.tan(math.radians(c['body_level_capability_deg']))
    rnear, rext = f.joints(c, fv)['stance_reach_range_m']           # common tool P1-0.2: stance reach incl. body shift (hips opposite the mining feet)
    out = []
    for r in {R, rnear, rext}:
        for dz in (-half*sl, 0, half*sl):
            z = H+dz; th, kn, k = ik_angles(l, r, z)
            for s in (-1, 0, 1):
                h = s*KH*fv
                out.append((th, kn, fv*r+h*z, fv*(r-k[0])+h*(z+k[1])))
    for r, z in ((R, H-S['step_m']['value']-f.C['step_clearance_m']), (R+0.15, H-0.3), (R-0.25, H-0.3)):
        th, kn, k = ik_angles(l, r, z); out.append((th, kn, 40*r*0.5, 15.0))     # swing, leg weight only
    return out, rext

def linkage(poses, idx_ang, idx_T, a_rng, b_rng, sign, ncyl, bmax=250):
    """triangle linkage: base radius a, lug radius b, angle offset g. Finds the lightest catalogue bore that holds every pose
    with Lmax <= 2 Lmin - 0.45 (dead length) and returns bore, stroke, minimum arm, worst pressure."""
    best = None
    for a in a_rng:
        for b in b_rng:
            for g in np.radians(np.arange(-40, 41, 5)):
                Ls, arms, Ts = [], [], []
                for p in poses:
                    phi = (math.pi/2-p[idx_ang] if idx_ang == 0 else math.pi-p[idx_ang]) + g
                    if not 0.15 < phi < 2.9: Ls = None; break
                    L = math.sqrt(a*a+b*b-2*a*b*math.cos(phi)); Ls.append(L); arms.append(a*b*math.sin(phi)/L); Ts.append(sign*p[idx_T])
                if not Ls or max(Ls) > 2*min(Ls)-0.45: continue
                push = max([T/r for T, r in zip(Ts, arms) if T > 0] or [0])/ncyl; pull = max([-T/r for T, r in zip(Ts, arms) if T < 0] or [0])/ncyl
                stroke = max(Ls)-min(Ls)+0.04
                for bo, ro in BORES.items():
                    if bo > bmax: break
                    if area(bo)*P_DES/1e3 >= push and (area(bo)-area(ro))*P_RET/1e3 >= pull:
                        m = ncyl*cyl_mass(bo, stroke)
                        if best is None or m < best['kg']:
                            best = dict(bore=bo, rod=ro, stroke=round(stroke, 2), n=ncyl, kg=m, min_arm=round(min(arms), 3), push_kN=round(push), pull_kN=round(pull),
                                        bar=round(max(push/area(bo), pull/(area(bo)-area(ro)))/100), a=round(float(a), 2), b=round(float(b), 2), g=round(math.degrees(g)),
                                        mill_kg=round(ncyl*mill_mass(bo, stroke)) if bo in RE17332 else None)
                        break
    return best

def box_t(M, h, b, sig=SIG):
    for t in np.arange(0.008, 0.045, 0.001):
        W = (b*h**3-(b-2*t)*(h-2*t)**3)/12/(h/2)
        if M*1e3/W <= sig: return t
    raise ValueError('box too small')
def box_kgm(h, b, t): return RHO*(b*h-(b-2*t)*(h-2*t))

def leg_design(c, fv):
    """sizes one leg; torques are the common tool's P1-0.2 values because the poses use its stance reach"""
    l = c['leg_geometry']; poses, rext = leg_poses(c, fv)
    Th = max(abs(p[2]) for p in poses); Tk = max(abs(p[3]) for p in poses); Ty = KH*fv*(rext+l['coxa_m'])
    hip = linkage(poses, 0, 2, np.arange(.45, 1.16, .05), np.arange(.45, 1.16, .05), +1, 2)
    knee = linkage(poses, 1, 3, np.arange(.45, 1.21, .05), np.arange(.30, .66, .05), -1, 1)
    knee2 = linkage(poses, 1, 3, np.arange(.45, 1.21, .05), np.arange(.30, .66, .05), +1, 1)
    knee = min([k for k in (knee, knee2) if k] or [linkage(poses, 1, 3, np.arange(.45, 1.21, .05), np.arange(.30, .66, .05), -1, 2)], key=lambda k: k['kg'])
    # yaw: two cylinders on opposite sides of the kingpin, one pushes while the other pulls, minimum arm 0.32 m over +/-35 deg [A]
    for bo, ro in BORES.items():
        if (area(bo)*P_DES+(area(bo)-area(ro))*P_RET)/1e3*0.32 >= Ty: break
    yaw = dict(bore=bo, rod=ro, stroke=0.42, n=2, kg=2*cyl_mass(bo, .42), min_arm=.32, bar=round(320*Ty/((area(bo)*P_DES+(area(bo)-area(ro))*P_RET)/1e3*0.32)))
    tf = box_t(Th, *FEM_BOX); tt = box_t(Tk, *TIB_BOX)
    m = {'femur (S690QL box)': UPL*l['femur_m']*box_kgm(*FEM_BOX, tf),
         'tibia (tapers to 55 % at ankle)': UPL*0.8*l['tibia_m']*box_kgm(*TIB_BOX, tt),
         'coxa bracket, tower, kingpin': UPL*(l['coxa_m']+0.75)*box_kgm(*FEM_BOX, tf)+130,
         'hip cylinders': hip['kg'], 'knee cylinder': knee['kg'], 'yaw cylinders': yaw['kg'],
         'pins, bushes, seals (6 joints)': 0.006*Th*20, 'foot plate, cleats, ankle ball': 380*c['foot_area_m2']+60,
         'valve block, hoses, sensors, guards': 160}
    return dict(T_hip=Th, T_knee=Tk, T_yaw=Ty, reach_ext=rext, hip=hip, knee=knee, yaw=yaw, t_femur_mm=tf*1e3, t_tibia_mm=tt*1e3, mass=m, total=sum(m.values()))

def cyl_len(d, phi): return math.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*math.cos(phi))

def gait_flow(c, L, v, swing_sets, stride, lift=0.25):
    """pump flow while walking, body level. Integrates cylinder rates of one leg over a cycle, then overlays all legs.
    naive: every cylinder fed at full area. swing-mode: in the air the hip runs on one cylinder (the other is prefilled from a
    low-pressure accumulator) and both hip and knee extend regeneratively on rod area; yaw on one annulus. Stance always full area."""
    l = c['leg_geometry']; N = len(swing_sets); cyc = stride*N/(N-1)/v; n = 400; t = np.linspace(0, 1, n, endpoint=False)
    y = l['nominal_reach_m']+l['coxa_m']; q = np.zeros((n, 3)); s = 1/N
    for i, u in enumerate(t):
        if u < s: w = u/s; x = stride*(-0.5+w-math.sin(2*math.pi*w)/2/math.pi); zz = lift*math.sin(math.pi*w)**2
        else: x = stride*(0.5-(u-s)/(1-s)); zz = 0
        r = math.hypot(y, x)-l['coxa_m']; th, kn, _ = ik_angles(l, r, l['femur_joint_height_m']-zz)
        q[i] = (cyl_len(L['hip'], math.pi/2-th+math.radians(L['hip']['g'])), cyl_len(L['knee'], math.pi-kn+math.radians(L['knee']['g'])), 0.32*math.atan2(x, y))
    d = (np.roll(q, -1, 0)-np.roll(q, 1, 0))/(2*cyc/n); sw = t < s
    Qn, Qs, Qst = np.zeros(n), np.zeros(n), np.zeros(n)
    for j, k in enumerate(('hip', 'knee', 'yaw')):
        a = area(L[k]['bore']); ro = area(L[k]['rod']); an = a-ro; nc = L[k]['n']; e = abs(d[:, j])
        full = e*(a+an) if k == 'yaw' else np.where(d[:, j] > 0, a, an)*e*nc
        red = e*an if k == 'yaw' else np.where(d[:, j] > 0, ro, an)*e
        Qn += full; Qs += np.where(sw, red, 0); Qst += np.where(sw, 0, full)
    def ov(Q): return sum(len(p)*np.roll(Q, round(i*n/N)) for i, p in enumerate(swing_sets))*6e4
    a, b, st = ov(Qn), ov(Qs), ov(Qst)
    return dict(cycle_s=round(cyc, 2), swing_s=round(cyc/N, 2), naive_peak=round(a.max()), swing_circuit_peak=round(b.max()), swing_circuit_mean=round(b.mean()),
                stance_circuit_peak=round(st.max()), stance_circuit_mean=round(st.mean()))

def mining_feet(c, F0, rn=1.0):
    """worst vertical and horizontal foot load with all 8 feet down, linear-elastic sharing"""
    M, cg = f.masses(c, 'mine'); W = M*G/1e3; pts = np.array([l['foot'] for l in c['legs']]); th = math.radians(S['slope_mine_deg']['value'])
    A = np.vstack([np.ones(8), pts.T]); pin = np.linalg.pinv(A); vm = hm = 0; lo = 9e9; Ft = 1.25*F0
    for cn, p in c['tool']['cut_points'].items():
        face = np.array((c['tool'].get('face_normal') or {}).get(cn, [-1, 0, 0]), float); e1 = np.cross(face, [0, 0, 1.]); e2 = np.cross(face, e1)
        for a in np.radians(range(0, 360, 15)):
            F = (math.cos(a)*e1+math.sin(a)*e2)*Ft+face*Ft*rn
            for az in np.radians(range(0, 360, 45)):
                g = W*np.array([math.sin(th)*math.cos(az), math.sin(th)*math.sin(az), -math.cos(th)])
                R = g+F; Mo = np.cross(np.array(cg), g)+np.cross(np.array(p, float), F)
                v = pin@np.array([-R[2], Mo[1]*1.0, -Mo[0]]); vm = max(vm, v.max()); lo = min(lo, v.min()); hm = max(hm, math.hypot(R[0], R[1])/8)
    return vm, lo, hm

def losing_leg_in_mining(c):
    out = {}
    for l in c['legs']:
        d = copy.deepcopy(c); d['legs'] = [x for x in c['legs'] if x['id'] != l['id']]; r = f.mining(d)['LC1_working']['axis_horizontal']; out[l['id']] = (r['tipping_fos'], r['sliding_fos'])
    return out

def H_(m, lc): x = m[lc]['axis_horizontal']; return f"{x['tipping_fos']}/{x['sliding_fos']}"
def brief(c):
    r = f.run(c); w, m, u = r['walking'], r['mining'], r['production']
    return (f"{w['mass_kg']/1e3:5.1f} t | 25deg margin {w['slope25']['min_margin_m']:.2f}, leg lost {w['slope25']['min_margin_after_losing_a_stance_leg_m']} | LC1 {H_(m,'LC1_working')}"
            f" | LC2 {H_(m,'LC2_stall')} | F {m['working_force_kN']} kN | t/h {u['UCS50']['net_t_h']}/{u['UCS75']['net_t_h']}/{u['UCS100']['net_t_h']} | slip {w['slip_fos_25deg']}")

PAIR = [['L1', 'R4'], ['L2', 'R3'], ['L4', 'R1'], ['L3', 'R2']]      # faster level gait
def regait(c, g): d = copy.deepcopy(c); d['gait'].update(phases=g, body_shift_xy_per_phase=[c['gait']['body_shift_xy_per_phase'][0]]*len(g)); return d


def P_(title): print('\n== '+title)
def main():
    c = yaml.safe_load(open(HERE/'concept.yaml')); R = f.run(c); w, fv = f.walking(c); M = w['mass_kg']; W = M*G/1e3; t = c['tool']; Fw = f.working_force_kN(t)
    P_('1. LEG: loads, linkage, cylinders, sections (worst dynamic leg load incl. 1.3)')
    L = leg_design(c, fv); listed = c['masses'][-1]['kg']
    print(f"leg load {fv:.0f} kN; hip {L['T_hip']:.0f}, knee {L['T_knee']:.0f}, yaw {L['T_yaw']:.0f} kNm at extended reach {L['reach_ext']:.2f} m "
          f"(common tool: {R['joints']['hip_pitch_kNm']}/{R['joints']['knee_kNm']}/{R['joints']['hip_yaw_kNm']})")
    for k in ('hip', 'knee', 'yaw'):
        d = L[k]; print(f"  {k:5} {d['n']} x bore {d['bore']} rod {d['rod']} stroke {d['stroke']} m, min arm {d['min_arm']:.2f} m, {d['bar']} bar worst, {d['kg']:.0f} kg (mobile type)" + (f"; {d['mill_kg']} kg as 250 bar mill type RE 17332" if d.get('mill_kg') else ''))
    print(f"  femur box {FEM_BOX} t {L['t_femur_mm']:.0f} mm; tibia box {TIB_BOX} t {L['t_tibia_mm']:.0f} mm")
    for k, v in L['mass'].items(): print(f'    {k:40}{v:6.0f} kg')
    print(f"  leg total {L['total']:.0f} kg; concept.yaml lists {listed} kg -> {'OK' if listed >= L['total']-15 else 'UNDER-LISTED'}; eight legs {8*listed*1.15/M*100:.0f} % of machine")
    print(f"  if mill-type cylinders were used: +{(L['hip']['mill_kg']+L['knee']['mill_kg']-L['hip']['kg']-L['knee']['kg'])*8*1.15/1e3:.1f} t on the machine")
    cp = regait(c, PAIR); wp, fp = f.walking(cp); Lp = leg_design(cp, fp); g3 = {}
    for k in ('hip', 'knee', 'yaw'): g3[k] = f"{Lp[k]['n']}x{Lp[k]['bore']}/{Lp[k]['rod']} at {Lp[k]['bar']} bar"
    print(f"  check at two-leg-gait torques on 25 deg ({Lp['T_hip']:.0f}/{Lp['T_knee']:.0f}/{Lp['T_yaw']:.0f} kNm): {g3}, leg {Lp['total']:.0f} kg; fixed 160/110 yaw pair would run at {L['yaw']['bar']*Lp['T_yaw']/L['T_yaw']:.0f} bar")
    Pcr = math.pi**2*210e9*math.pi*(L['hip']['rod']/1e3)**4/64/(2*L['hip']['stroke']+0.5)**2/1e3; print(f"  hip rod Euler load {Pcr:.0f} kN, FoS {Pcr/L['hip']['push_kN']:.1f}")

    P_('2. ARM, SLEW, FRAME sizing check (LC2 stall x 1.25)')
    Fs = 1.25*t['max_cutting_force_kN']; tool_l, st_l, bo_l = 1.9, 1.7, 2.6; wt = 5.9*1.15*G
    Mt = Fs*tool_l*1.05; Ms = Fs*(tool_l+st_l)+Fs*0.6+wt*2.6; Mb = Fs*math.sqrt(2)*4.3+wt*3.6+2.1*1.15*G*1.5
    for n, Mo, arm, nc, h, b, le in (('tilt', Mt, .50, 1, .45, .36, 0), ('stick', Ms, .65, 1, .50, .40, st_l), ('boom', Mb, .75, 2, .70, .50, bo_l)):
        F = Mo/arm/nc; bo = next(x for x in BORES if area(x)*P_DES/1e3 >= F); cm = nc*cyl_mass(bo, .9 if nc == 1 else 1.1)
        tt = max(box_t(Mo, h, b, 250e6), .014); print(f"  {n:6} {Mo:5.0f} kNm, {nc} x bore {bo}, cylinders {cm:.0f} kg" + (f", box t {tt*1e3:.0f} mm, steel {1.6*le*box_kgm(h, b, tt):.0f} kg" if le else ''))
    for n, x, z, pit in (('high', 5.7, 6.0, 0), ('reach', 6.2, 3.0, 0), ('low', 5.4, .5, 45)):
        dx, dz = x-1.9*math.cos(math.radians(pit))-2.2, z+1.9*math.sin(math.radians(pit))-3.2; q = math.hypot(dx, dz); print(f"  R12 {n}: shoulder (2.2, 3.2) to wrist {q:.2f} m, boom 2.6 + stick 1.7 reach 0.9-4.3 m -> {'OK' if .95 < q < 4.25 else 'FAIL'}")
    r_sl = max(p[0] for p in t['cut_points'].values())-1.0
    for n, F in (('working', Fw*1.25), ('stall', Fs)): print(f"  slew moment if tangential force were lateral, {n}: {F*r_sl:.0f} kNm")
    print(f"  two slew cylinders bore 200/140 at 0.70 m arm, 320/300 bar: {(area(200)*P_DES+(area(200)-area(140))*P_RET)/1e3*.70:.0f} kNm; a 50 t excavator slew drive gives roughly 150-180 kNm [A], so cylinders and a +/-40 deg limit are needed")
    fr = 2*9.6*box_kgm(.70, .35, .014)*1.15+4*1.8*box_kgm(.70, .50, .016)+900+8*100+450; print(f"  hip frame 9.6 m x 2.3 m: {fr:.0f} kg from sections; listed {[m['kg'] for m in c['masses'] if m['name']=='hip frame'][0]}")
    I = 2*(.35*.7**3-.322*.672**3)/12; print(f"  frame bending from stalled arm {Mb:.0f} kNm -> {Mb*1e3/(I/.35)/1e6:.0f} MPa")

    Pw = {}
    P_('3. WALKING FLOW AND POWER (body level, 0.25 m foot lift)')
    for n, v, g in (('level 0.25 m/s, pair gait', .25, PAIR), ('level 0.25 m/s, wave gait', .251, c['gait']['phases']), ('25 deg 0.10 m/s, wave gait', .10, c['gait']['phases'])):
        q = gait_flow(c, L, v, g, c['gait']['stride_m']); sp, sm, tm = q['swing_circuit_peak'], q['swing_circuit_mean'], q['stance_circuit_mean']
        print(f"  {n}: {q}\n     pump power about {tm*250/600:.0f} (stance, 250 bar) + {sm*100/600:.0f} (swing, 100 bar) = {tm*250/600+sm*100/600:.0f} kW mean; engine {(tm*250/600+sm*100/600+c['drive']['aux_kW'])/c['drive']['engine_to_drive_efficiency']:.0f} kW"); Pw[v] = tm*250/600+sm*100/600
    print(f"  pumps: 3 x A11VLO260 at 2 140 rpm (1.25 step-up from 1 710 rpm): {3*.260*2140*.95:.0f} l/min total; naive full-area circuit cannot make 0.25 m/s")
    print(f"  common tool walk power {R['power']['walk_level_kW']} kW level, {R['power']['walk_25deg_kW']} kW on 25 deg")

    P_('4. TOOL PRESSURE AND UCS')
    disp = 2*math.pi*73000/380e5*1e3/0.95
    print(f"  EK 220 motor displacement from 73 kNm at 380 bar, 95 % mech eff: {disp:.1f} l/rev -> {40*disp/.95:.0f} l/min at 40 rpm (catalogue 420-550)")
    print(f"  working torque at {t['power_kW']} kW, {t['rpm']} rpm: {t['power_kW']*1e3/(t['rpm']*math.pi/30)/1e3:.1f} kNm = {380*t['power_kW']*1e3/(t['rpm']*math.pi/30)/73000:.0f} bar; relief stays at 380 bar so peak pick force and the 140 MPa rating are kept")
    X = np.log([53, 71, 70.6, 84.2, 94.4, 169.8]); Y = np.log([80, 80, 100, 100, 120, 140]); b, a = np.polyfit(X, Y, 1)
    for bar in (380, 320, 280, 250):
        F = t['max_cutting_force_kN']*bar/380; d = copy.deepcopy(c); d['tool']['max_cutting_force_kN'] = F
        lin = 140*bar/380; fit = 140*(bar/380)**b; d['tool']['ucs_limit_MPa'] = lin; r = f.production(d)['UCS100']['net_t_h']; d['tool']['ucs_limit_MPa'] = fit; r2 = f.production(d)['UCS100']['net_t_h']
        print(f"  relief {bar} bar: stall {F:.0f} kN, LC2 tip/slide {H_(f.mining(d),'LC2_stall')}; UCS capability {lin:.0f} MPa (force-proportional) to {fit:.0f} MPa (exponent {b:.2f} fitted to EKT range); net at 100 MPa {r} to {r2} t/h")

    P_('5. TOOL OPTIONS ON THE SAME MACHINE'); print('  as designed          ', brief(c))
    def opt(P, n, D, F, u, dk, model):
        d = copy.deepcopy(c); d['tool'].update(power_kW=P, rpm=n, drum_diameter_m=D, max_cutting_force_kN=F, ucs_limit_MPa=u, model=model); d['masses'][0]['kg'] += dk; return brief(d)
    print('  EK 220, 220 kW 40 rpm', opt(220, 40, .99, 147.5, 140, 0, '')); print('  EK 220, 220 kW 43 rpm', opt(220, 43, .99, 147.5, 140, 0, ''))
    print('  EKT 220, 220 kW 40rpm', opt(220, 40, .86, 169.8, 140, -2350, '')); print('  EKT 220, 180 kW 40rpm', opt(180, 40, .86, 169.8, 140, -2350, '')); print('  KR 165, 160 kW 65 rpm', opt(160, 65, .72, 101.1, 110, -3400, ''))
    print(f"  mass needed for LC1 sliding 1.3 (horizontal forces only) is about {1.25*Fw*2**.5/(S['mu_mine']['value']*math.cos(math.radians(10))/1.3-math.sin(math.radians(10)))/G:.0f} t for {Fw:.0f} kN, i.e. mass scales with force, not leg count")

    d = copy.deepcopy(c); xs = (4.5, -.25, -5.0); d['legs'] = [{'id': f'{q}{i+1}', 'foot': [x, 3.4*sg]} for q, sg in (('L', 1), ('R', -1)) for i, x in enumerate(xs)]
    d['masses'] = [m for m in d['masses'] if not m['name'].startswith('leg ')]+[{'name': 'leg '+x['id'], 'kg': 3000, 'pos': [x['foot'][0], x['foot'][1]*.66, 1.25], 'basis': ''} for x in d['legs']]
    six = [['L3'], ['L2'], ['L1'], ['R3'], ['R2'], ['R1']]; d['gait']['phases'] = six; d['gait']['body_shift_xy_per_phase'] = [[-.6, 0]]*6
    for _ in range(3):
        w6, f6 = f.walking(d); L6 = leg_design(d, f6)
        for m in d['masses']:
            if m['name'].startswith('leg '): m['kg'] = L6['total']
    r6 = f.mining(d); print(f"  SIX legs, same footprint, body, tool, wave gait: {w6['mass_kg']/1e3:.1f} t, leg load {f6:.0f} kN, leg {L6['total']:.0f} kg, 25 deg margin {w6['slope25']['min_margin_m']}, leg lost {w6['slope25']['min_margin_after_losing_a_stance_leg_m']} (level {w6['level']['min_margin_after_losing_a_stance_leg_m']}), LC1 {H_(r6,'LC1_working')}")

    P_('6. FOOT LOADS IN MINING (yaw moment is now in the common tool)')
    for n, F in (('LC1', Fw), ('LC2', t['max_cutting_force_kN'])):
        v, lo, h = mining_feet(c, F); print(f"  {n}: worst foot vertical {v:.0f} kN (walking {fv:.0f}), least {lo:.0f} kN, mean shear per foot {h:.0f} kN")

    P_('7. LOSS OF ONE LEG, LOSS OF POWER')
    orders = {'wave L4 L3 L2 L1 R4 R3 R2 R1 (chosen)': c['gait']['phases'], 'alternating L4 R4 L3 R3 ...': [[a+str(i)] for i in (4, 3, 2, 1) for a in 'LR'],
              'diagonal L4 R2 L3 R1 L2 R4 L1 R3': [[x] for x in 'L4 R2 L3 R1 L2 R4 L1 R3'.split()], 'two at a time (pair)': PAIR}
    for n, g in orders.items():
        x, fx = f.walking(regait(c, g)); q = f.joints(c, fx); print(f"  {n:40} level {list(x['level'].values())}, 25 deg {list(x['slope25'].values())}, leg {fx:.0f} kN, torques {q['hip_pitch_kNm']}/{q['knee_kNm']}/{q['hip_yaw_kNm']}")
    lv = S['slope_walk_deg']['value']; S['slope_walk_deg']['value'] = 0.01; _, fl = f.walking(regait(c, PAIR)); S['slope_walk_deg']['value'] = lv; print(f'  pair gait used on level ground only: leg load {fl:.0f} kN (below the design load)')
    print('  mining LC1 (tip, slide) with each leg lost:', losing_leg_in_mining(c))
    print(f"  arrest: swing foot 0.25 m up on a 6.8 m track touches down after {math.degrees(math.asin(.25/6.8)):.1f} deg tilt; 0.65 m step lift {math.degrees(math.asin(.65/6.8)):.1f} deg (limit 10)")
    print(f"  power loss: holding valves close at the cylinders; support margin is the gait margin above (never below {min(w['level']['min_margin_m'], w['slope25']['min_margin_m'])} m), feet in the air stay up; hip sink at 10 ml/min leak: {10e-6/area(L['hip']['bore'])/2/L['hip']['min_arm']*L['reach_ext']*1e3*60:.0f} mm/h at the foot [A leak]")

    P_('8. ENGINE AND COOLING (35 deg C, 400 m)')
    need = R['power']['engine_shaft_kW_needed']; Pe = 405; tr = f.C['diesel_sfc_kg_kwh']*need*42.7/3.6
    hyd = R['power']['cutting_kW']-t['power_kW']; print(f"  shaft needed {need} kW cutting; Volvo Penta TAD1385VE {Pe} kW at 1 710 rpm [V]: load {need/Pe*100:.0f} %; TAD1384VE 375 kW is the fallback at {need/375*100:.0f} %")
    print(f"  fuel heat {tr:.0f} kW; coolant + charge air at 33 % [A] {tr*.33:.0f} kW; hydraulic and auxiliary heat {hyd:.0f} kW cutting")
    aux, ed = c['drive']['aux_kW'], c['drive']['engine_to_drive_efficiency']; ew = (Pw[.25]+aux)/ed; hw = Pw[.25]+aux-W*.25*f.C['specific_resistance']
    for n, Q in (('cutting', tr*.33+hyd), ('level walking', tr*.33*ew/need+hw)):
        print(f"  total rejection {n}: {Q:.0f} kW; air at 25 K rise {Q/1.006/25:.1f} kg/s = {Q/1.006/25/1.12:.0f} m3/s at 35 deg C; fan power about {Q/1.006/25/1.12*.6/.55:.0f} kW at 600 Pa")
    fuel = R['power']['shift_fuel_L']; print(f"  fuel {fuel} l per shift, tank 550 l: {550/fuel:.2f} shifts; at 0.23 kg/kWh {fuel*.23/.21:.0f} l")

    P_('9. SENSITIVITY +/-20 % (margin 25deg | leg lost | LC1 tip/slide | LC2 | t/h | slip)')
    print('  base       ', brief(c)); s1, s2 = S['mu_walk']['value'], S['mu_mine']['value']
    for k in (.8, 1.2):
        S['mu_walk']['value'], S['mu_mine']['value'] = s1*k, s2*k; print(f'  mu x{k}    ', brief(c)); S['mu_walk']['value'], S['mu_mine']['value'] = s1, s2
        d = copy.deepcopy(c); [m.update(kg=m['kg']*k) for m in d['masses']]; print(f'  mass x{k}  ', brief(d))
        d = copy.deepcopy(c)
        for m in d['masses']:
            for q in ('pos', 'pos_walk', 'pos_mine'):
                if q in m: m[q] = [m[q][0], m[q][1], m[q][2]*k]
        print(f'  CoG z x{k} ', brief(d)); print(f"  UCS x{k}    net t/h at 100 MPa nominal: {f.icr(t['power_kW'], 100*k, t['ucs_limit_MPa'])*2.5:.1f}")

    P_('10. CAB ROPS LOADS, ISO 3471:2008 crawler row above 59.5 t [S1]'); print(f"  lateral {10*M/1e3:.0f} kN, lateral energy {2.03*M/1e3:.0f} kJ, vertical {19.61*M/1e3:.0f} kN, longitudinal {8*M/1e3:.0f} kN")
    P_('11. TRANSPORT MODULES (with 15 % growth)'); mm = {m['name']: m['kg']*1.15/1e3 for m in c['masses']}; g = lambda *k: sum(v for n, v in mm.items() if any(x in n for x in k))
    print(f"  A frame + power pack {g('hip frame','engine','cooling','pumps','fuel','oil','central','electrics','access','spades'):.1f} t (3.0 m wide, 9.6 m long); B torso + cab + ring {g('torso','cab','slew'):.1f} t; C both arms + tool {g('tool','stick','boom','brace'):.1f} t; D, E four legs each {4*mm['leg L1']:.1f} t")
    P_('12. RAKING'); print(f"  blade 1.6 m x 0.25 m face x 1.5 m stroke x 0.6 fill = {1.6*.25*1.5*.6:.2f} m3 per 18 s cycle -> {1.6*.25*1.5*.6*60/18:.2f} m3/min (needs 0.5)")
    P_('13. COST TO PROTOTYPE, GBP M (all rates assumptions; staff and steel rates from params.yaml)')
    sr, fr_ = f.P['cost_basis']['loaded_staff_gbp_per_person_year']/1e6, f.P['cost_basis']['fabricated_structural_steel_gbp_per_kg']/1e6
    steel = (8*(sum(v for k, v in L['mass'].items() if k.startswith(('femur', 'tibia', 'coxa', 'foot'))))+[m['kg'] for m in c['masses'] if m['name'] == 'hip frame'][0]+3900+1400+3500+2000)*1.15
    I = {'engineering 130 person-years': 130*sr, 'safety case, certification, chartered review 14 p-y + fees': 14*sr+.8, 'single-leg rig, foot-soil rig, hydraulic test bench': 3.2, 'cutting trials with EK 220 on hired 70 t excavator': 1.0,
         f'structure {steel/1e3:.0f} t': steel*fr_, 'cylinders: 40 leg (5 per leg) + 12 arm, slew, brace, spade at 12 k': 52*.012, 'leg servo/proportional valves, holding valves, sensors 24 joints at 22 k': 24*.022,
         'engine, pumps, cooling, tanks, hoses': .75, 'EK 220 cutter + spare drum/picks': .45, 'cab, ROPS/FOPS tests, filtration, controls hardware': 1.1, 'assembly and commissioning 18 p-y': 18*sr,
         'spares, second leg pair, tooling': 1.6, 'quarry trials 12 months: site, plant, fuel, crew 20 p-y': 20*sr+1.6, 'workshop, cranes, transport, insurance': 2.4}
    for k, v in I.items(): print(f'  {k:75}{v:6.2f}')
    s = sum(I.values()); print(f"  subtotal {s:.1f}; contingency 30 % {.3*s:.1f}; total {1.3*s:.1f} (limit 50.0)")
if __name__ == '__main__': main()
