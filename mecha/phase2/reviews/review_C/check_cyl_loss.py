"""Own cylinder pressures, buckling, dead length; load kept after a valve fault; sudden loss of a stance leg with the port relief. Writes cyl_loss_own.json"""
import json, itertools; from own_core import *
R = {}; pr = print; LD = json.load(open(ROOT/'phase2/loads/loads.json')); W, cg = mass_cg(); Wk = W*g/1e3
pr('1. PRESSURES OVER THE POSE RANGE (own virtual-work statics), bar')
rr = LD['foot']['pose_range']; hs = rr['height_below_hip_m']
def worst(N, tq, reach, dz):
    o = {'hip': (0,), 'knee': (0,)}
    for r in np.linspace(*reach, 9):
        for d in np.linspace(H0-dz, H0+dz, 17):
            for s in (-1, 0, 1):
                fh, fk = foot_static(r, d, N*1e3, s*tq*N*1e3)
                for k, F in (('hip', fh), ('knee', fk)): o[k] = max(o[k], (bar(F, k), F/1e3, round(r, 2), round(d, 2), s))
    return o
for nm, N, tq, re_, dz in (('W1 now', LD['foot']['W1_walking_vertical_incl_1.3'], .47, rr['reach_from_hip_m'], .93), ('W4 now', LD['foot']['W4_leg_lost_static_vertical'], math.tan(math.radians(21)), rr['reach_from_hip_m'], .68),
                           ("W1 as B ran it", 258.6, .47, [1.38, 1.88], .93), ("W4 as B ran it", 361.1, math.tan(math.radians(21)), [1.38, 1.88], .68)):
    o = worst(N, tq, re_, dz); R[nm] = {k: v[0] for k, v in o.items()}; pr(f"  {nm} ({N} kN): " + ', '.join(f"{k} {v[0]:.0f} bar ({v[1]:.0f} kN at reach {v[2]}, depth {v[3]})" for k, v in o.items()))
yw = .47*LD['foot']['W1_walking_vertical_incl_1.3']*(rr['reach_from_hip_m'][1]+COX)/ARM/(BO['yaw']+AN['yaw'])/100; pr(f"  yaw W1 {yw:.0f} bar with the 0.32 m arm; W4 by the same rule {yw/.47*math.tan(math.radians(21))/LD['foot']['W1_walking_vertical_incl_1.3']*LD['foot']['W4_leg_lost_static_vertical']:.0f} bar (loads.json gives none)"); R['yaw'] = yw
pr('2. BUCKLING, STROKE, DEAD LENGTH')
for k, rng in LD['cylinder_pin_length_range_m'].items():
    D, d, st = LK[k]['bore']/1e3, LK[k]['rod']/1e3, LK[k]['stroke_m']; Lx = rng[1]; pc = math.pi**2*210e9*math.pi/64*d**4/Lx**2/1e3; F = BO[k]*350e2
    e = .1*F*d/2*.4/1; s = F/(math.pi/4*d*d)/1e3
    # shortest practical closed length less stroke, built up from parts: two eyes (outer radius 0.7 x bore), bottom plate, piston 0.45 D, head with guide and seals 0.65 D, rod-eye neck 20 mm, 2 x 5 mm end gaps
    b = .7*D*2 + .2*D + .45*D + .65*D + .03; pr(f"  {k}: Euler rod alone {pc:.0f} kN over {Lx} m = {pc/F:.0f} x the 350 bar push {F:.0f} kN; stroke {st}, used {rng[1]-rng[0]:.3f}; dead length left {rng[0]-(st-(rng[1]-rng[0]))/2-st:.3f} m; my build-up of a short cylinder {b:.2f} m"); R['dead '+k] = [rng[0]-(st-(rng[1]-rng[0]))/2-st, b]
pr('3. LOAD KEPT AFTER A SPOOL STICKS OPEN TO TANK (restrictor 100 l/min per hip pair at 320 bar)')
for N in (197., 124.):
    for k in (14.8e6, 100e6):
        w = []
        for r in (1.4, 1.6, 1.79, 1.86):
            fh, _ = foot_static(r, H0, N*1e3, 0); p = fh/BO['hip']; e = 1e-5; th = lambda dd: float(Lhip(ik(r, H0+dd)[0])); ratio = 2*e/abs(th(e)-th(-e))    # foot sink per cylinder shortening
            Vb = 2*BO['hip']*(float(Lhip(ik(r, H0)[0]))-1.143) + .006
            # ground/leg spring seen from the bores: dN = dp * 2A/ratio ; dz = dN/k ; dV = 2A/ratio*dz
            C = Vb/1.2e9 + (2*BO['hip']/ratio)**2/k; q0 = 100/6e4/math.sqrt(320e5)
            # dp/dt = -q0 sqrt(p)/C  -> sqrt(p) falls linearly
            w.append([max(0, (math.sqrt(p)-q0*t/2/C)/math.sqrt(p))**2*100 for t in (.085, .1, .134, .2)])
        w = np.min(w, 0); pr(f"  {N:.0f} kN, {k/1e6:.1f} MN/m: kept after 85/100/134/200 ms {w.round()} %"); R[f'kept {N:.0f} {k/1e6:.0f}'] = w.tolist()
pr('4. SUDDEN LOSS OF A STANCE LEG')
FEET = {l['id']: np.array(l['foot'], float) for l in M['legs']}; IDS = list(FEET)
mm = np.array([i['kg'] for i in M['masses']], float); xx = np.array([i.get('pos_walk', i['pos']) for i in M['masses']], float); xx = xx-(mm[:, None]*xx).sum(0)/mm.sum(); sc = W/mm.sum()
Ix = sc*(mm*(xx[:, 1]**2+xx[:, 2]**2)).sum() + W*(.6**2)/3; Iy = sc*(mm*(xx[:, 0]**2+xx[:, 2]**2)).sum() + W*(.8**2)/3; pr(f"  roll and pitch inertia from the mass list {Ix/1e3:.0f} and {Iy/1e3:.0f} t m2")
def sim(up, lost, az, k=14.8e6, z=.05, lean=21, bpk=0., p_open=332., p_shut=.95, scale=1., T=2., dt=2e-4, orif=1.5, n_or=2, shift=.32, ups=M['gait']['uphill_shift_m'], pivot=0.):
    """rigid body, heave z, roll, pitch; feet locked, push only; body rocks about the feet. bpk = bar per kN on the worst neighbour's hip."""
    ids = [i for i in IDS if i != up]; u = np.array([math.cos(az), math.sin(az)]); X = np.array([FEET[i] for i in ids]) - cg[:2] + ups*u + np.array([shift, 0])*0; n = len(ids); h = cg[2]
    Wn, Ov = W*g*math.cos(math.radians(lean)), W*g*h*math.sin(math.radians(lean)) + .05*W*g*h
    S = np.c_[np.ones(n), X]; F = np.array([Wn, Ov*u[0], Ov*u[1]]); act = np.ones(n, bool)          # sum N, sum N x, sum N y about the centre of mass
    for _ in range(12):
        K = k*(S*act[:, None]).T@S; q = np.linalg.solve(K, F); N = k*S@q; a2 = N > 0
        if (a2 == act).all(): break
        act = a2
    if (np.maximum(k*S@q, 0)@S - F).any() and not np.allclose(np.maximum(k*S@q, 0)@S, F, rtol=1e-3): return None
    j = ids.index(lost); I = np.array([W, Iy, Ix]); w = np.zeros(3); q0 = q.copy(); sink = np.zeros(n); live = np.ones(n); live[j] = 0; op = np.zeros(n, bool)
    Cd = 2*z*np.sqrt(I*np.diag(k*S.T@S)); pk = pp = V = 0; ton = 0; t = 0
    Ao = math.pi/4*(orif*1e-3)**2*.62
    for i in range(int(T/dt)):
        N = np.maximum(k*(S@q - sink), 0)*live; tilt = q[1:]-q0[1:]; Fp = F + np.array([0, *(W*g*h*math.cos(math.radians(lean))*tilt)])
        a = (Fp - S.T@N - Cd*w)/I; w += a*dt; q += w*dt; m = N.argmax(); pk = max(pk, N[m])
        if bpk:
            p = bpk*N/1e3*scale; pp = max(pp, p[m]); op = (p > p_open) | (op & (p > p_shut*p_open))
            for c in np.where(op)[0]:
                Q = n_or*Ao*math.sqrt(2*max(p[c]-p_shut*p_open, 0)*1e5/870); V += Q*dt; sink[c] += Q*p[c]*1e5/(N[c]*scale)*dt
            ton += dt*op.any()
        if abs(q[1:]).max() > .35: return dict(pk=pk/1e3, end=N.max()/1e3, pp=pp, V=V*1e3, sink=sink.max()*1e3, ton=ton, tilt=20, fell=True)
    return dict(pk=pk/1e3, end=float(N.max())/1e3, pp=pp, V=V*1e3, sink=sink.max()*1e3, ton=ton, tilt=math.degrees(np.hypot(*(q[1:]-q0[1:]))), fell=False)
best = None
for up in IDS:
    for lo in IDS:
        if lo == up: continue
        for az in range(0, 360, 45):
            o = sim(up, lo, math.radians(az), T=.45, dt=1e-3)
            if o and not o['fell'] and (best is None or o['pk'] > best[0]): best = (o['pk'], up, lo, az)
o = sim(*best[1:3], math.radians(best[3]), T=4); pr(f"  worst of all {len(IDS)*7*8} cases at 21 deg lean and 0.05 g: {best[1]} up, {best[2]} lost, {best[3]} deg: peak {o['pk']:.0f}, settled {o['end']:.0f} kN, ratio {o['pk']/o['end']:.2f}; extra tilt {o['tilt']:.2f} deg"); R['loss'] = {k: float(v) for k, v in o.items()}
# pressure per kN: B's worst gait pose and the worst reach of loads.json. The two worst lean directions are run, because the result depends on them
W4b, W4N = LD['joints']['pressure_bar_W4']['hip'], LD['foot']['W4_leg_lost_static_vertical']
for az in (270, 315):
    b_ = sim('R2', 'R1', math.radians(az), T=4); sc_ = 485/b_['pk']; pr(f"  lean direction {az} deg: peak {b_['pk']:.0f}, settled {b_['end']:.0f} kN"); R[f'case {az}'] = [b_['pk'], b_['end']]
    for nm, bk, po, sc in (('485 kN, gait pose as filed 247 bar at 342 kN', 247.2/342, 332, sc_), ('485 kN, gait pose now 232 bar at 321 kN', 232/321, 332, sc_), ('485 kN, worst reach as filed 305 bar at 361 kN', 305/361.1, 332, sc_), (f'485 kN, worst reach now {W4b} bar at {W4N} kN', W4b/W4N, 332, sc_), ('own peak not scaled, worst reach now', W4b/W4N, 332, 1.), ('own peak not scaled, gait pose now', 232/321, 332, 1.)):
        r = sim('R2', 'R1', math.radians(az), bpk=bk, p_open=po, scale=sc, T=8); R[f'{nm}, {az}'] = {k: float(v) for k, v in r.items()}
        pr(f"    {nm}: without relief {b_['pk']*sc*bk:.0f} bar, with it {r['pp']:.0f}; settled {bk*b_['end']*sc:.0f}; open {r['ton']:.2f} s, sinks {r['sink']:.1f} mm, tilt {r['tilt']:.2f} deg -> {'DOES NOT HOLD' if r['fell'] or r['ton'] > 5 else 'holds'}")
json.dump(R, open(pathlib.Path(__file__).with_name('cyl_loss_own.json'), 'w'), indent=1, default=float)
