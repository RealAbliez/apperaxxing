"""C1 hexapod, hydraulic: sums the common first-pass tool lacks.
Run:  python extra_calcs.py            (reads concept.yaml beside this file and mecha/00_master/params.yaml through firstpass)
All design values come from concept.yaml (key `design` holds the extras firstpass ignores). kN, m, t, bar, kW unless named."""
import sys, math, copy, json, pathlib, yaml
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'common'))
import numpy as np, firstpass as fp
C = yaml.safe_load(open(HERE/'concept.yaml')); D = C['design']; P = fp.P; G = fp.G
R = fp.run(C); M, CGW = fp.masses(C, 'walk'); W = M*G/1000
LG = C['leg_geometry']; a, b, cx, H, R0 = (LG[k] for k in ('femur_m', 'tibia_m', 'coxa_m', 'femur_joint_height_m', 'nominal_reach_m'))
FEET = {l['id']: np.array(l['foot'], float) for l in C['legs']}
YAW = {k: np.array(v, float) for k, v in D['yaw_axis_xy'].items()}
SUMMARY = {}
MASSP = [(np.array(i.get('pos_walk', i['pos']), float), i['kg']*(1+P['calc']['mass_growth_allowance'])/1000) for i in C['masses']]
def head(t): print('\n'+'='*4, t)

# ---------- leg geometry ----------
def ik(r, z):
    """r, z of foot from femur joint (z negative = below). returns femur angle, tibia angle, knee r, knee z"""
    k = fp.ik(LG, r, z)
    return None if k is None else (math.atan2(k[1], k[0]), math.atan2(z-k[1], r-k[0]), k[0], k[1])
def rot(v, t): return (v[0]*math.cos(t)-v[1]*math.sin(t), v[0]*math.sin(t)+v[1]*math.cos(t))
def cyl(p, q):
    """length and signed moment arm (+ = extending raises the outer link)"""
    dx, dz = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dz); return L, (q[0]*dz-q[1]*dx)/L
hc, kc, yc = D['hip_cyl'], D['knee_cyl'], D['yaw_cyl']
def hip(t1): return cyl(hc['pin_coxa'], rot(hc['pin_femur'], t1))
def knee(t1, t2): return cyl(rot((kc['pin_femur'][0]-a, kc['pin_femur'][1]), t1), rot(kc['pin_tibia'], t2))
def areas(c): A = math.pi/4*c['bore']**2; return A, A-math.pi/4*c['rod']**2
def bar(F, c, n):   # F kN thrust (+ push) shared by n cylinders
    A, Ar = areas(c); return abs(F)/n/(A if F > 0 else Ar)/100
def yaw_arm(psi, r=None):
    """two opposed cylinders on a crank of radius rc; usable arm of each = rc*cos(psi)"""
    return yc['crank']*math.cos(psi)

# ---------- 1 design-load cylinder sizing (same poses and loads as firstpass.joints) ----------
def sizing():
    head('1 LEG CYLINDERS AT THE COMMON-TOOL DESIGN LOAD')
    fv = R['walking']['worst_leg_vertical_kN']; fh = fv*P['calc']['horiz_to_vert_leg_load']; st = C['gait']['stride_m']/2
    half = max(np.linalg.norm(f) for f in FEET.values()); sl = math.tan(math.radians(min(P['site']['slope_walk_deg']['value'], C['body_level_capability_deg'])))
    ph = pk = 0; Lh = []; Lk = []; ah = []; ak = []
    for r0 in (R0, math.hypot(R0, st)):
        for dz in np.linspace(-half*sl, half*sl, 13):
            z = H+dz; t1, t2, kr, kz = ik(r0, -z); l1, m1 = hip(t1); l2, m2 = knee(t1, t2); Lh.append(l1); Lk.append(l2); ah.append(abs(m1)); ak.append(abs(m2))
            for s in (-1, 1):
                ph = max(ph, bar(-(fv*r0+s*fh*z)/m1, hc, 2)); pk = max(pk, bar(-(fv*(r0-kr)+s*fh*(z+kz))/m2, kc, 2))
    j = R['joints']; ay = yaw_arm(math.radians(D['yaw_range_deg']/2)); A, Ar = areas(yc); py = j['hip_yaw_kNm']/(ay*(A+Ar))/100
    print(f"design leg load {fv} kN vertical with {fh:.0f} kN horizontal; torques hip {j['hip_pitch_kNm']}, knee {j['knee_kNm']}, yaw {j['hip_yaw_kNm']} kNm (firstpass)")
    print(f"hip  2 x {hc['bore']*1e3:.0f}/{hc['rod']*1e3:.0f}: arm {min(ah):.2f}-{max(ah):.2f} m, peak {ph:.0f} bar")
    print(f"knee 2 x {kc['bore']*1e3:.0f}/{kc['rod']*1e3:.0f}: arm {min(ak):.2f}-{max(ak):.2f} m, peak {pk:.0f} bar")
    print(f"yaw  2 x {yc['bore']*1e3:.0f}/{yc['rod']*1e3:.0f} opposed: arm {ay:.2f} m at half range, peak {py:.0f} bar")
    # Euler buckling, pinned-pinned, extended length
    for n, c, L, p in (('hip', hc, max(Lh), ph), ('knee', kc, max(Lk), pk)):
        I = math.pi/64*c['rod']**4; F = p*100*areas(c)[0]; print(f"  {n} rod Euler load {math.pi**2*210e6*I/L**2:.0f} kN on full extended length {L:.2f} m vs {F:.0f} kN: factor {math.pi**2*210e6*I/L**2/F:.1f} (conservative, ignores tube stiffness)")
    SUMMARY.update(hip_bar=round(ph), knee_bar=round(pk), yaw_bar=round(py)); return ph, pk, py

# ---------- 2 leg mass build-up ----------
def legmass():
    head('2 LEG MASS BUILD-UP (kg, one leg, before the 15 % growth added by firstpass)')
    rho = 7850; T = R['joints']; s = D['leg_sections']; tot = 0
    def box(h, w, t): return 2*w*t+2*(h-2*t)*t, (w*h**3-(w-2*t)*(h-2*t)**3)/12/(h/2)
    rows = []
    for n, L, M_, k in (('femur', a, T['hip_pitch_kNm'], s['femur_lug_factor']), ('tibia', b-0.35, T['knee_kNm'], s['tibia_lug_factor'])):
        A, Z = box(*s[n]); rows.append((f'{n} box {s[n]} m, bending {M_/Z/1000:.0f} MPa at design torque', A*L*rho*k))
    rows += [('coxa fork, kingpin, 2 bushings, yaw crank (weldment, geometry est.)', s['coxa_kg']), (f'foot dia {math.sqrt(4*C["foot_area_m2"]/math.pi):.2f} m, 35 mm plate, ribs, cleats, ball ankle', math.pi/4*C['foot_area_m2']*4/math.pi*0.035*rho+s['foot_extra_kg']),
             ('pins and bearings', s['pins_kg']), ('holding valves, hoses, sensors, guards', s['services_kg'])]
    for n, c, k in (('hip', hc, 2), ('knee', kc, 2), ('yaw', yc, 2)):
        od = c['bore']*c['tube_od_ratio']; m = rho*(math.pi/4*(od**2-c['bore']**2)*(c['stroke']+0.35)+math.pi/4*c['rod']**2*(c['stroke']+0.30))+c['ends_kg']; c['kg'] = m
        oil = math.pi/4*c['bore']**2*c['stroke']*870*0.8
        rows.append((f"{k} x {n} cylinder {c['bore']*1e3:.0f}/{c['rod']*1e3:.0f}x{c['stroke']*1e3:.0f} at {m:.0f} kg + oil", k*(m+oil)))
    for n, m in rows: tot += m; print(f'  {m:6.0f}  {n}')
    y = [m['kg'] for m in C['masses'] if m['name'].startswith('leg ')]
    print(f'  {tot:6.0f}  TOTAL; concept.yaml carries {y[0]} kg per leg, {len(y)} legs = {sum(y)} kg')
    SUMMARY.update(leg_kg=round(tot)); return tot

# ---------- 3 timed gait simulation: margins, pressures, flow, power ----------
def lean_matrix(az, lean):
    """body tips downhill by `lean` (what the legs cannot level out)"""
    u = np.array([math.cos(az), math.sin(az), 0]); ax = np.array([-u[1], u[0], 0]); K = np.array([[0, 0, ax[1]], [0, 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3)+math.sin(lean)*K+(1-math.cos(lean))*K@K
def trap(y, r=0.3):
    """0..1 position with trapezoidal speed (accelerate over fraction r, peak speed 1/(1-r) x mean)"""
    v = 1/(1-r); return v*y*y/2/r if y < r else (v*(y-r/2) if y < 1-r else 1-v*(1-y)**2/2/r)
def sway_time(d, g):
    """time and ramp fraction for a body sway of d metres, limited by acceleration (0.05 g) and by pump flow (speed cap)"""
    if d < 1e-6: return 0, .5
    acc, vm = g['sway_acc_m_s2'], g['sway_v_m_s']
    if d <= vm*vm/acc: return 2*math.sqrt(d/acc), .5
    td = d/vm+vm/acc; return td, vm/acc/td
def timeline(g):
    seg = []; n = len(g['phases']); sh = g.get('sway') or [[0, 0]]*n
    for k in range(n):
        d = math.dist(sh[k-1], sh[k]); td = sway_time(d, g)[0]
        if td: seg.append((td, [], np.array(sh[k-1], float), np.array(sh[k], float)))
        seg.append((g['swing_s'], g['phases'][k], np.array(sh[k], float), np.array(sh[k], float)))
    return seg
def simulate(name, g, slope_deg, az_list, dt=0.05, lift=None, flows=True):
    lift = lift or g['lift_m']
    seg = timeline(g); T = sum(s[0] for s in seg); v = g['stride_m']/T; th = math.radians(slope_deg); lean = max(0, th-math.radians(C['body_level_capability_deg']))
    t0 = np.cumsum([0]+[s[0] for s in seg]); sw = {i: next((t0[k], t0[k+1]) for k, s in enumerate(seg) if i in s[1]) for i in FEET}
    acc = P['calc']['walk_accel_g']; dyn = P['calc']['leg_dynamic_factor']; ts = np.arange(0, T, dt)
    o = dict(speed=v, cycle=T, mar=9, lost=9, tilt=0, pmax_h=0, pmax_k=0, fmax=0, bad=0, Q=0, Pw=0, rL=9, rU=0, yawmax=0); Pav = []; ylen = {'h': [9, 0], 'k': [9, 0]}
    for az in az_list:
        u = np.array([math.cos(az), math.sin(az)]); ck = math.cos(th); sq = np.eye(2)-(1-ck)*np.outer(u, u); Rb = lean_matrix(az, lean); prev = None
        for t in np.append(ts, ts[:2]+T):
            tm = t % T; k = min(np.searchsorted(t0, tm, 'right')-1, len(seg)-1); d, _, s0, s1 = seg[k]; x = (tm-t0[k])/d; e = trap(x, sway_time(math.dist(s0, s1), g)[1]); sway = s0+(s1-s0)*e
            pos = {}; hgt = {}; stance = []
            for i, L in FEET.items():
                a0, a1 = sw[i]; since = (tm-a1) % T; tst = T-(a1-a0)
                if a0 <= tm < a1:
                    y = (tm-a0)/(a1-a0); s_y = trap(y)
                    f0 = g['stride_m']*tst/T*(-0.5+s_y); h = lift*(trap(2*y) if y < .5 else trap(2-2*y))
                else: f0 = g['stride_m']*tst/T*(0.5-since/tst); h = 0; stance.append(i)
                pos[i] = L+np.array([f0, 0])-sway; hgt[i] = h
            wp = {i: np.array([*(sq@p), -math.tan(th)*float(u@(sq@p))]) for i, p in pos.items()}
            cgw = Rb@np.array([*CGW[:2], CGW[2]]); q = cgw[:2]+0  # body frame origin rides with sway
            S = [wp[i][:2] for i in stance]
            mr = min(fp.margin(S, q+acc*CGW[2]*w_) for w_ in ([1, 0], [-1, 0], [0, 1], [0, -1]) for w_ in [np.array(w_)])
            if mr < o['mar']: o['mar'] = mr
            for x_ in stance:                                             # sudden loss of one stance leg
                o['n'] = o.get('n', 0)+1
                S2 = [i for i in stance if i != x_]; pts = np.array([wp[i][:2] for i in S2]); h2 = fp.hull(pts); m2 = fp.margin(pts, q+acc*CGW[2]*u)
                o['lost'] = min(o['lost'], m2)
                if m2 < 0:
                    qd = q+acc*CGW[2]*u; best = min(((float(np.dot(qd-A, np.array([-(B-A)[1], (B-A)[0]])/np.linalg.norm(B-A))), A, B) for A, B in zip(h2, np.roll(h2, -1, 0))), key=lambda e_: e_[0])
                    A, B = best[1:]; n_ = np.array([-(B-A)[1], (B-A)[0]])/np.linalg.norm(B-A)
                    cand = []
                    for i in FEET:
                        if i in S2 or i == x_: continue
                        dist = -float(np.dot(wp[i][:2]-A, n_))
                        if dist > 0.3: cand.append((math.degrees(math.atan2(hgt[i], dist)), dist, 'foot '+i, [wp[i][:2]]))
                    for c_ in D['skid_corners']:
                        cw = Rb@np.array([*c_, D['skid_clearance_m']]); gz = cw[2]+math.tan(th)*float(u@cw[:2]); dist = -float(np.dot(cw[:2]-A, n_))
                        if dist > 0.2: cand.append((math.degrees(math.atan2(gz, dist)), dist, 'skid', [cw[:2]]))
                    if not cand: o['tilt'] = 90; continue
                    tl, dc, who, cp = min(cand, key=lambda e_: e_[0]); ph = math.radians(tl); e0 = abs(m2)
                    ax = (B-A)/np.linalg.norm(B-A); I = 0                              # inertia of the point masses about the tipping edge
                    for mp, ms in MASSP: v3 = np.array([*(mp[:2]-A), mp[2]]); I += ms*(v3@v3-(v3[:2]@ax)**2)
                    E = W*(e0*math.sin(ph)+CGW[2]*(1-math.cos(ph))); om = math.sqrt(2*E/I); Mo = W*(e0*math.cos(ph)+CGW[2]*math.sin(ph))/dc; Fr = relief_foot_kN(); sr = E/(Fr-Mo) if Fr > Mo*1.02 else 99.; F = {s_: E/s_+W*(e0*math.cos(ph)+CGW[2]*math.sin(ph))/dc for s_ in (.05, .10, .20)}
                    after = fp.margin(np.vstack([pts, cp]), qd-n_*CGW[2]*math.tan(ph)) if who != 'skid' else 0
                    o.setdefault('ev', []).append(dict(lost=x_, t=round(tm, 2), az=round(math.degrees(az)), margin=round(m2, 2), tilt=round(tl, 1), by=who, lever=round(dc, 2), stop=round(sr, 2), total=round(min(90, tl+math.degrees(sr/dc)), 1), E=round(E, 1), v=round(om*dc, 2), F=F, after=round(after, 2)))
                    o['tilt'] = max(o['tilt'], tl)
            fv = fp.loads(S, q, W); lens = {}; pr = {}
            for i in FEET:
                pf = Rb.T@wp[i]+np.array([0, 0, hgt[i]]); d2 = pf[:2]-YAW[i]; dirn = FEET[i]-YAW[i]; r = np.linalg.norm(d2)-cx; z = pf[2]-H
                psi = math.atan2(dirn[0]*d2[1]-dirn[1]*d2[0], dirn@d2); k_ = ik(r, z); o['yawmax'] = max(o['yawmax'], abs(math.degrees(psi))); o['rL'] = min(o['rL'], r); o['rU'] = max(o['rU'], r)
                if k_ is None: o['bad'] += 1; continue
                t1, t2, kr, kz = k_; l1, m1 = hip(t1); l2, m2 = knee(t1, t2); lens[i] = (l1, l2, yaw_cyl_len(psi)); 
                ylen['h'] = [min(ylen['h'][0], l1), max(ylen['h'][1], l1)]; ylen['k'] = [min(ylen['k'][0], l2), max(ylen['k'][1], l2)]
                if i in stance:
                    F = fv[stance.index(i)]*dyn; er = Rb@np.array([*(d2/np.linalg.norm(d2)), 0]); ez = Rb@np.array([0, 0, 1.]); fr, fz = F*er[2], F*ez[2]; o['fmax'] = max(o['fmax'], F)
                    Fh, Fk = -(fz*r-fr*z)/m1, -(fz*(r-kr)-fr*(z-kz))/m2
                    ty = abs(F*(Rb@np.array([-d2[1], d2[0], 0])/np.linalg.norm(d2))[2])*(r+cx)/dyn+D['walk_drag_g']*W/len(stance)*(r+cx); Fy = ty/yaw_arm(psi)
                else: Fh, Fk = D['leg_swing_moment_kNm']/m1, 0.25*D['leg_swing_moment_kNm']/m2; Fy = 0
                pr[i] = (Fh, Fk, Fy); o['ty'] = max(o.get('ty', 0), Fy*yaw_arm(psi)); o['pmax_h'] = max(o['pmax_h'], bar(Fh, hc, 2)); o['pmax_k'] = max(o['pmax_k'], bar(Fk, kc, 2))
            if flows and prev and len(lens) == 6 and len(prev) == 6:
                # two pressure rails: loaded (stance) legs on one pump, swinging legs on the other, chosen by a selector block at each leg
                Qs = {'stance': 0., 'swing': 0.}; ps = {'stance': 40., 'swing': 40.}; swing_n = D['swing_cylinders_driven']
                for i in FEET:
                    rail = 'stance' if i in stance else 'swing'
                    for j, c_ in enumerate((hc, kc, yc)):
                        vel = (lens[i][j]-prev[i][j])/dt; A, Ar = areas(c_); n_ = 2 if rail == 'stance' else swing_n
                        ex = (A-Ar) if rail == 'swing' and D['swing_regeneration'] else A    # differential (regenerative) extension of unloaded swing cylinders
                        if j == 2:                                      # yaw: one of the two cylinders drives while walking, the other is by-passed and held in reserve
                            Qs[rail] += abs(vel)*(ex+Ar)/2*6e4; ps[rail] = max(ps[rail], bar(-pr[i][2], c_, 1) if rail == 'stance' else D['yaw_swing_bar']); continue
                        push = vel*pr[i][j] > 0; Qs[rail] += n_*abs(vel)*(ex if vel > 0 else Ar)*6e4*(1 if push else D['overrun_flow_factor'])
                        if push: ps[rail] = max(ps[rail], bar(pr[i][j], c_, n_)*(A/ex if vel > 0 else 1)/(dyn if rail == 'stance' else 1))
                pw = sum(Qs[k_]*(ps[k_]+D['ls_margin_bar'])/600 for k_ in Qs)/D['pump_efficiency']; Pav.append(pw)
                o['Qtot'] = max(o.get('Qtot', 0), sum(Qs.values()))
                for k_ in Qs: o['Q'+k_] = max(o.get('Q'+k_, 0), Qs[k_])
                o['Q'] = max(o['Q'], max(Qs.values())); o['Pw'] = max(o['Pw'], pw)
            prev = lens
    o['Pavg'] = float(np.mean(Pav)) if Pav else 0; o['len'] = {k: [round(x, 3) for x in v_] for k, v_ in ylen.items()}
    print(f"\n{name}: slope {slope_deg} deg, speed {v:.3f} m/s, cycle {T:.1f} s, infeasible poses {o['bad']}")
    print(f"  support margin {o['mar']:.2f} m; after sudden loss of any stance leg {o['lost']:.2f} m (both with 0.05 g); worst tilt before a lifted foot or the skid lands {o['tilt']:.1f} deg")
    ev = o.get('ev', [])
    if ev:
        for lab, k_ in (('largest tilt', lambda e_: e_['tilt']), ('largest final tilt', lambda e_: e_['total']), ('hardest landing', lambda e_: e_['F'][.10])):
            e_ = max(ev, key=k_); print(f"    {lab}: lose {e_['lost']}, slope heading {e_['az']} deg: margin {e_['margin']} m, tilt {e_['tilt']} deg, caught by {e_['by']} {e_['lever']} m beyond the tipping edge, landing {e_['v']} m/s, {e_['E']} kJ, foot force {e_['F'][.05]:.0f}/{e_['F'][.10]:.0f}/{e_['F'][.20]:.0f} kN for 0.05/0.10/0.20 m stopping travel; with port reliefs at {D['port_relief_bar']} bar the leg gives way at {relief_foot_kN():.0f} kN, {('stops in %s m, final tilt %s deg' % (e_['stop'], e_['total'])) if e_['stop'] < 5 else 'NOT ARRESTED: the machine goes over'}")
        print(f"    margin once caught, worst case: {min(e_['after'] for e_ in ev):.2f} m; share of (instant, heading, leg) cases that tip at all: {len(ev)/o['n']:.0%}; caught by skid in {sum(e_['by']=='skid' for e_ in ev)} of {len(ev)}")
    print(f"  leg load {o['fmax']:.0f} kN (incl. x{dyn}); hip {o['pmax_h']:.0f} bar, knee {o['pmax_k']:.0f} bar; yaw torque {o['ty']:.0f} kNm; reach {o['rL']:.2f}-{o['rU']:.2f} m; yaw +/-{o['yawmax']:.0f} deg; cylinder lengths {o['len']}")
    for k_, c_ in (('h', hc), ('k', kc)): u_ = o['len'][k_][1]-o['len'][k_][0]; print(f"  {'hip' if k_ == 'h' else 'knee'} cylinder travel used {u_:.2f} of {c_['stroke']:.2f} m{'' if u_ < c_['stroke'] else '  EXCEEDS STROKE'}")
    if flows: print(f"  peak flow stance rail {o['Qstance']:.0f}, swing rail {o['Qswing']:.0f}, together {o['Qtot']:.0f} l/min; pump shaft power mean {o['Pavg']:.0f} kW, peak {o['Pw']:.0f} kW (two rails, no energy recovery)")
    return o
def relief_foot_kN():
    """vertical foot force at which the port reliefs open, scaled from the design pose (conservative: that pose also carries 0.47 horizontal)"""
    return R['walking']['worst_leg_vertical_kN']*D['port_relief_bar']/max(SUMMARY['hip_bar'], SUMMARY['knee_bar'])
def yaw_cyl_len(psi): return yc['crank']*math.sin(psi)
# ---------- 4 arm, waist ----------
def arm():
    head('4 CUTTING ARM AND WAIST')
    A = D['arm']; F = C['tool']['max_cutting_force_kN']*P['cutting_model']['tool_dynamic_factor']; sh = np.array(A['shoulder_xz'])
    links = (A['boom_m'], A['stick_m'], A['tool_m']); worst = 0
    for n, p in C['tool']['cut_points'].items():
        fn = (C['tool'].get('face_normal') or {}).get(n, [-1, 0, 0]); c = np.array(p)+np.array(fn)*C['tool']['drum_diameter_m']/2; w = np.array(D['waist_xy'])
        ofs = A['offset_y_m']; rad = math.sqrt(max(0, (c[0]-w[0])**2+(c[1]-w[1])**2-ofs**2)); tgt = np.array([rad-(sh[0]-w[0]), c[2]-sh[1]]); ok = []
        for ph in range(-90, 91, 5):
            wr = tgt-links[2]*np.array([math.cos(math.radians(ph)), math.sin(math.radians(ph))]); d = np.linalg.norm(wr)
            if d < links[0]+links[1]:
                q = (links[0]**2+links[1]**2-d*d)/(2*links[0]*links[1])
                if -1 < q < 1 and 50 <= math.degrees(math.acos(q)) <= 165: ok.append(ph)
        mom = F*math.sqrt(2)*np.linalg.norm(tgt); worst = max(worst, mom); print(f"  {n:16} radius {np.linalg.norm(tgt):.2f} m, tool pitch range that reaches: {min(ok) if ok else None}..{max(ok) if ok else None} deg, stall moment at shoulder {mom:.0f} kNm")
    c = D['boom_cyl']; need = worst+A['weight_moment_kNm']; cap = c['n']*350*100*math.pi/4*c['bore']**2*c['arm_m']; print(f"  boom cylinders {c['n']} x {c['bore']*1e3:.0f}/{c['rod']*1e3:.0f}, arm {c['arm_m']} m: {cap:.0f} kNm push at 350 bar vs worst stall + weight {need:.0f} kNm, all in the worst direction")
    w = D['waist']; rmax = max(math.hypot(p[0]-D['waist_xy'][0], p[1]) for p in C['tool']['cut_points'].values()); i_ = w['ring_pitch_m']/w['pinion_pitch_m']
    full = F*rmax+F*A['offset_y_m']; al = 0
    for n, p in C['tool']['cut_points'].items():
        fn = np.array((C['tool'].get('face_normal') or {}).get(n, [-1, 0, 0]), float)
        for _, f_ in fp.tool_forces(C['tool'], fn, F, 1.0, 'axis_horizontal'): al = max(al, abs((p[0]-D['waist_xy'][0])*f_[1]-(p[1]-D['waist_xy'][1])*f_[0]))
    grav = 1.15*sum(m['kg'] for m in C['masses'] if not m['name'].startswith(('leg ', 'hip frame', 'belly')))*G/1000*math.sin(math.radians(10))*D['waist']['torso_cog_offset_m']
    print(f"  waist: stall, horizontal cutter axis {al:.0f} kNm + 10 deg slope {grav:.0f} kNm = {al+grav:.0f} kNm (fully sideways force, not physical for a chain: {full:.0f}); {w['n']} drives x {w['T2_exc_kNm']} kNm x ratio {i_:.1f} = {w['n']*w['T2_exc_kNm']*i_:.0f} kNm (excavator rating), {w['n']*w['T2_crane_kNm']*i_:.0f} kNm (crane rating)")
    SUMMARY.update(waist_kNm=round(al+grav))
# ---------- 5 hydraulics, engine, cooling, fuel ----------
def powertrain(lv, sl):
    head('5 HYDRAULICS, ENGINE, COOLING'); d = C['drive']; E = D['engine']; p = R['power']; t = C['tool']
    qw = max(lv['Qtot'], sl['Qtot']); n = E['cut_rpm']*D['pumps']['splitter_ratio']; 
    q1 = D['pumps']['cc_each']*n*.95/1000; N = D['pumps']['count']
    print(f"  walking peak flow, both rails together, {qw:.0f} l/min; {N} pumps of {D['pumps']['cc_each']} cc at {n:.0f} rpm x 0.95 = {N*q1:.0f} l/min")
    print(f"  cutting: one of the {N} pumps gives {q1:.0f} l/min vs {t['model'].split(' (')[0]} recommended 290-330 l/min; the other two serve arms, fan and waist")
    wk = max(lv['Pavg'], sl['Pavg'])+d['aux_kW']; pk = max(lv['Pw'], sl['Pw'])+d['aux_kW']
    print(f"  shaft: cutting {p['cutting_kW']/d['engine_to_drive_efficiency']:.0f} kW; level walk mean {(lv['Pavg']+d['aux_kW'])/d['engine_to_drive_efficiency']:.0f}, peak {pk/d['engine_to_drive_efficiency']:.0f} kW; common tool says {p['engine_shaft_kW_needed']} kW")
    imp = W*lv['speed']*P['calc']['specific_resistance']/lv['Pavg']; print(f"  implied actuation efficiency of level walking against the common resistance model: {imp:.2f} (concept.yaml uses {d['actuation_efficiency']})")
    print(f"  engine {E['model']}: {E['kW']} kW at {E['cut_rpm']} rpm; margin over cutting {E['kW']/(p['cutting_kW']/d['engine_to_drive_efficiency'])-1:.0%}, over walking peak {E['kW']/(pk/d['engine_to_drive_efficiency'])-1:.0%}")
    qh_w = lv['Pavg']+5; qh_c = t['power_kW']/d['tool_drive_efficiency']-t['power_kW']+d.get('hold_kW', 0)+t['power_kW']*0.06; dT = 80-P['site']['temp_c']['max']-5
    qe = E['heat_ratio']*p['cutting_kW']/d['engine_to_drive_efficiency']
    print(f"  oil heat: cutting {qh_c:.0f} kW, continuous level walking {qh_w:.0f} kW (nearly all walking power ends as oil heat); design cooler {D['oil_cooler_kW']} kW at 80 deg C oil, 35 deg C air = {D['oil_cooler_kW']/dT:.2f} kW/K; air {D['oil_cooler_kW']/1.10/1.005/25:.1f} m3/s at 25 K rise")
    print(f"  engine coolant + charge air about {qe:.0f} kW; total rejection {qe+max(qh_c, qh_w):.0f} kW; altitude 400 m: air density -4 %, allowed for in cooler margin")
    vol = D['fuel_tank_l']; print(f"  fuel: {p['shift_fuel_L']} L/shift, tank {vol} L = {vol/p['shift_fuel_L']:.2f} shifts"); SUMMARY.update(oil_heat_walk=round(qh_w), oil_heat_cut=round(qh_c), walk_Q=round(qw))
    dl = D['holding_valve']['leak_ml_min']*1e-6*10/(2*areas(hc)[0]); print(f"  locked-leg drift: {D['holding_valve']['leak_ml_min']} ml/min leakage per joint -> {dl*1000:.2f} mm cylinder travel in 10 min, body sinks about {dl*1000*R0/0.35:.1f} mm")
# ---------- 6 sensitivity, alternatives, checks ----------
def key(c):
    r = fp.run(c); w = r['walking']; x = {k: r['mining'][k]['axis_horizontal'] for k in ('LC1_working', 'LC2_stall', 'LC1w_worn_picks')}
    return [w['mass_kg']/1000, w['slope25']['min_margin_m'], w['slip_fos_25deg'], w['worst_leg_vertical_kN'], r['joints']['hip_pitch_kNm']]+[x[k][f] for k in x for f in ('tipping_fos', 'sliding_fos')]
def show(n, k): print(f"  {n:46}"+''.join(f'{x:8.2f}' if x < 100 else f'{x:8.0f}' for x in k))
def sensitivity():
    head('6 SENSITIVITY +/-20 % AND ALTERNATIVES'); print(' '*48+'  mass_t margin25  slip25   leg_kN  hip_kNm LC1tip LC1slide LC2tip LC2slide LC1wtip LC1wslide   (axis_horizontal)'); show('baseline', key(C)); S = fp.S
    for s in (.8, 1.2):
        o = S['mu_walk']['value'], S['mu_mine']['value']; S['mu_walk']['value'] *= s; S['mu_mine']['value'] *= s; show(f'friction x{s}', key(C)); S['mu_walk']['value'], S['mu_mine']['value'] = o
    for s in (.8, .9, 1.2):
        c = copy.deepcopy(C); [m.__setitem__('kg', m['kg']*s) for m in c['masses']]; show(f'machine mass x{s}', key(c))
    for s in (.8, 1.2):
        c = copy.deepcopy(C)
        for m in c['masses']:
            for k in ('pos', 'pos_walk', 'pos_mine'):
                if k in m: m[k] = [m[k][0], m[k][1], m[k][2]*s]
        show(f'CoG height x{s}', key(c))
    c = copy.deepcopy(C); c['stabilisers'] = [D['brace_pad_xy']]; show('brace pad on ground (credited in LC2 only)', key(c))
    t = C['tool']
    for s in (.8, 1.0, 1.2): print(f"  rock strength x{s}: "+', '.join(f"{u*s:.0f} MPa {fp.icr(t['power_kW'], u*s, t['ucs_limit_MPa'])*P['rock']['density_t_m3']['value']:.0f} t/h net" for u in (50, 75, 100)))
    print('  tool alternatives on the same machine (tool mass changed, positions kept):')
    for n, kw in D['tool_alternatives'].items():
        c = copy.deepcopy(C); mt = kw.pop('kg'); c['tool'].update(kw)
        for m in c['masses']:
            if 'EK 160' in m['name']: m['kg'] = mt
        show(n, key(c)); print(f"      net t/h at 50/75/100 MPa: {[v['net_t_h'] for v in fp.production(c).values()]}")
    print('  cutting arm in other poses (worst cut point set unchanged, arm masses moved):')
    for n, dx, dz in (('arm low and forward', .9, -3.0), ('arm slewed to side wall', None, 0)):
        c = copy.deepcopy(C)
        for m in c['masses']:
            if any(k in m['name'] for k in ('cutting boom', 'boom cyl', 'stick', 'EK 160', 'cutter bracket')):
                p = m['pos_mine']; m['pos_mine'] = [p[0]+dx*p[0]/4.2, p[1], max(.6, p[2]+dz*p[0]/4.2)] if dx is not None else [0.6, -(p[0]+.3), p[2]]
        c['tool']['cut_points'] = {k: v for k, v in c['tool']['cut_points'].items() if (k == 'side_wall') == (dx is None)}
        if dx is not None: c['tool']['cut_points'] = {k: v for k, v in c['tool']['cut_points'].items() if v[2] <= 3}
        show(n, key(c))
    c = copy.deepcopy(C); c['tool']['cut_points'] = {'side_wall': [1.5, -4.6, 6.0]}; c['tool']['face_normal'] = {'side_wall': [0, 1, 0]}; show('side wall cut alone, arm masses facing front', key(c))
def rops():
    head('7 CAB, FEET, TRANSPORT'); m = M
    if m <= 59500: F, U, L = 70000*(m/1e4)**1.2, 13000*(m/1e4)**1.25, 56000*(m/1e4)**1.2
    else: F, U, L = 10*m, 2.03*m, 8*m                                       # ISO 3471:2008 Table 1, crawler, > 59 500 kg
    print(f"  ROPS stand-in, crawler row (S1) at {m/1000:.1f} t: lateral {F/1000:.0f} kN, energy {U/1000:.0f} kJ, vertical {19.61*m/1000:.0f} kN, longitudinal {L/1000:.0f} kN" )
    print(f"  foot pressure: standing {R['walking']['static_all_feet_pressure_kPa']:.0f} kPa, worst {R['walking']['worst_foot_pressure_kPa']:.0f} kPa")
    q = D['rake']; print(f"  raking: {q['width_m']} x {q['pile_depth_m']} x {q['stroke_m']} m pile x fill {q['fill']} every {q['cycle_s']} s = {q['width_m']*q['pile_depth_m']*q['stroke_m']*q['fill']*60/q['cycle_s']:.2f} m3/min")
    for n, k in D['modules'].items(): print(f"  module {n:34} {sum(x['kg'] for x in C['masses'] if any(s in x['name'] for s in k['match']) and (x['name'].startswith('leg ') == (n[:4] == 'legs')))*1.15/1000:5.1f} t, width {k['width_m']} m")
def cost():
    head('8 COST TO PROTOTYPE (GBP M; every rate an assumption unless noted)'); cb = P['cost_basis']; K = D['cost']; steel = K['fabricated_steel_kg']
    rows = [('engineering, control software, safety case: %d person-years x %.0fk' % (K['person_years'], cb['loaded_staff_gbp_per_person_year']/1e3), K['person_years']*cb['loaded_staff_gbp_per_person_year']/1e6),
            (f'fabricated steel {steel} kg x {cb["fabricated_structural_steel_gbp_per_kg"]}/kg', steel*cb['fabricated_structural_steel_gbp_per_kg']/1e6)]+[(k, v) for k, v in K['items_gbp_m'].items()]
    s = sum(v for _, v in rows)
    for n, v in rows: print(f'  {v:6.2f}  {n}')
    k = K['contingency']; print(f'  {s:6.2f}  subtotal\n  {s*k:6.2f}  contingency {k:.0%}\n  {s*(1+k):6.2f}  TOTAL (range {s*(1+k)*.8:.0f}-{s*(1+k)*1.3:.0f})'); SUMMARY.update(cost=round(s*(1+k), 1))
def leveltool():
    c = copy.deepcopy(C); g = D['gaits']['level_two_legs_rejected']; c['gait'] = {'stride_m': g['stride_m'], 'phases': g['phases'], 'body_shift_xy_per_phase': g['sway']}; w, fv = fp.walking(c); j = fp.joints(c, fv)
    print(f"  firstpass check of this gait on level ground only: margin {w['level']['min_margin_m']} m, joint torques if used on 25 deg (not permitted): hip {j['hip_pitch_kNm']} kNm")
if __name__ == '__main__':
    print(f"machine {M/1000:.1f} t, weight {W:.0f} kN, walking CoG {np.round(CGW, 2)}")
    sizing(); legmass(); head('3 TIMED GAITS (own simulation; quasi-static, exact leg kinematics)')
    azs = np.radians(np.arange(0, 360, 30)); g = D['gaits']
    lv = simulate('level_wave (one leg swings)', g['level_wave'], 0, azs)
    simulate('level_two_legs_rejected (two legs swing)', g['level_two_legs_rejected'], 0, azs); leveltool()
    sl = simulate('slope_normal (one leg swings)', g['slope_normal'], 25, azs)
    se = simulate('slope_secure (one leg swings, large sway)', g['slope_secure'], 25, azs)
    st = simulate('step_crossing (secure gait, lift 0.65 m, level)', g['slope_secure'], 0, azs, lift=0.65)
    arm(); powertrain(lv, sl); sensitivity(); rops(); cost(); print('\nSUMMARY', json.dumps(SUMMARY))
