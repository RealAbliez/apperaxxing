"""Oil flow, pressure and speed of the two gaits; prefill rail balance; trapped oil in hip rod 2; stance flow. Writes gait_own.json"""
import json; from own_core import *
R = {}; pr = print
PUMP = .260*1700*.95; pr(f"one A11VLO260 at 1 700 rpm, full stroke, 95 % volumetric: {PUMP:.0f} l/min")
W, cg = mass_cg(); W = W*g; pr(f"weight {W/1e3:.1f} kN, centre of mass {cg.round(3)}")
def loss_valve(Q, nsp, nhv, nst, Qline):       # CMA 16 bar at 200 l/min a spool; 4CK300 10 bar at 300 piloted open; 3 bar hose at Qline; bar
    return 16*(Q/200/nsp)**2 + nst*10*(Q/300/nhv)**2 + 3*(Q/Qline)**2
def analyse(s, spools=(2, 4, 1), rail=14.):
    qh, qk, qy = -s.vh*AN['hip']*LPM, -s.vk*AN['knee']*LPM, np.abs(s.vy)*AN['yaw']*LPM; sw = s.sw
    fill = (s.vh*(2*BO['hip']-AN['hip']) + s.vk*BO['knee'])*LPM            # + = drawn from the prefill rail
    # corner accumulator 50 l, precharge 9 bar(g), full at 14
    Vg = 50*((9+1)/(rail+1))**(1/1.3) + np.cumsum(np.where(sw, fill, 0))*s.dt/60; rl = np.minimum(10*(50/Vg)**1.3 - 1, 16)
    pb = rl - .6*np.sign(fill)*(fill/1200)**2 - np.sign(fill)*1.25*(fill/1200)**2   # NG40 valves about 0.6 bar at 430, three DN50 hoses
    ph = (pb*1e5*(2*BO['hip']-AN['hip']) - s.Fh)/AN['hip']/1e5; pk = (pb*1e5*BO['knee'] - s.Fk)/AN['knee']/1e5
    back = 3 + loss_valve(qy, spools[2], 2, 2, 200); py = np.abs(s.Fy)*np.sign(s.Fy*s.vy)/AN['yaw']/1e5 + back
    nh, nk, ny = [np.where(sw & (q > 2), p + loss_valve(np.abs(q), n, h, st, l), 0) for q, p, n, h, st, l in ((qh, ph, spools[0], 1, 1, 250), (qk, pk, spools[1], 2, 2, 640), (qy, py, spools[2], 2, 2, 200))]
    mh, mk = [np.where(sw & (q < -2), p - 3 - loss_valve(np.abs(q), n, h, st, l), 99) for q, p, n, h, st, l in ((qh, ph, spools[0], 1, 1, 250), (qk, pk, spools[1], 2, 2, 640))]
    drive = np.where(sw, np.clip(qh, 0, None) + np.clip(qk, 0, None) + qy, 0); need = np.max([nh, nk, ny], 0) + 5*(drive/800)**2
    i0, i1 = np.argmax(~sw)-1, 0; dV = ((s.Lh[i0]-s.Lh[i1])*(2*BO['hip']-AN['hip']) + (s.Lk[i0]-s.Lk[i1])*BO['knee'])*1e3
    return dict(drive=drive, need=float(np.where(drive > 5, need, 0).max()), spare=float(min(mh.min(), mk.min())), bore_min=float(pb[sw].min()), rail_min=float(rl[sw].min()), fill=np.where(sw, fill, 0), dV=float(dV),
                pk={k: float(np.abs(q[sw]).max()) for k, q in (('hip', qh), ('knee', qk), ('yaw', qy))})
LEGX = {l['id']: l['foot'][0] for l in M['legs']}
def gait(kind, v, sgn=1, **k):
    lev = kind == 'level'; ph = M['gait_level']['pairs'] if lev else M['gait']['phases']; N = len(ph); sh = .32 if 'shift' not in k else k.pop('shift')
    if not lev: sh = sh - sgn*k.pop('ups', M['gait']['uphill_shift_m'])
    k.pop('ups', None)
    A = {}; q = 0; pre = 0
    for j, grp in enumerate(ph):
        for i in grp:
            s = Swing(v, N, shift=sh, tilt=0 if lev else math.radians(5)*sgn, xhip=LEGX[i], slope=0 if lev else math.radians(20)*sgn, **k); a = analyse(s); A[i] = (s, a)
            q = q + np.roll(a['drive'], j*len(s.t)//N)
    dV = sum(a['dV'] for _, a in A.values()); mk = dV/s.Tc*60
    return dict(A=A, q=q, mean=float(q.mean()), peak=float(q.max()), need=max(a['need'] for _, a in A.values()), spare=min(a['spare'] for _, a in A.values()), makeup=mk, dV=dV, Tc=s.Tc, ta=s.ta, dt=s.dt, bore_min=min(a['bore_min'] for _, a in A.values()), pk={k: max(a['pk'][k] for _, a in A.values()) for k in ('hip', 'knee', 'yaw')})
def rail(q, dt, qp, V0=32., p0=145., pmax=215.):
    lo = V0*((p0+1)/(pmax+1))**(1/1.3); V = lo; pm = pmax
    for _ in range(4):
        for x in q[::4]: V = max(V + (x-qp)*dt*4/60, lo); pm = min(pm, (p0+1)*(V0/V)**1.3 - 1)
    return pm
def sweep(**kw):
    for nm, kind, v, sg in (('level 0.250', 'level', .25, 1), ('level 0.2625', 'level', .2625, 1), ('level 0.265', 'level', .265, 1), ('up 0.100', 's', .1, 1), ('up 0.110', 's', .11, 1), ('down 0.100', 's', .1, -1), ('down 0.110', 's', .11, -1)):
        G = gait(kind, v, sg, **kw); mu = G['makeup']; tot = 1.05*G['mean'] + max(mu, 0); lo = rail(G['q'], G['dt'], min(PUMP - max(mu, 0), 1.05*G['mean']))
        pr(f"  {nm}: swing {G['ta']:.3f} s, cycle {G['Tc']:.2f} s | driven rod sides mean {G['mean']:.0f} peak {G['peak']:.0f} l/min | +5 % leakage {1.05*G['mean']:.0f} | net prefill make-up {G['dV']:.1f} l a cycle = {mu:.0f} l/min | P2 total {tot:.0f} of {PUMP:.0f} -> {'OVER' if tot > PUMP else 'ok'} | needs {G['need']:.0f} bar, 32 l rail holds {lo:.0f} | lowering spare {G['spare']:.0f} bar, lowest bore {G['bore_min']:.1f} bar(g) | peaks {({k: round(v) for k, v in G['pk'].items()})}")
        R[nm + ('' if not kw else str(kw))] = {k: v for k, v in G.items() if k not in ('A', 'q')} | dict(P2_total=tot, rail_lo=lo)
    return G
pr('\nPRESENT PARAMS (body 0.20 m uphill on slopes), foot 0.32 m ahead'); sweep(); pr("\nB's RUN, foot 0.55 m ahead"); sweep(shift=.55)
def vlim(kind, sg, mkup, shift=.32):
    b = 0
    for v in np.arange(.2 if kind == 'level' else .08, .3 if kind == 'level' else .14, .0025):
        G = gait(kind, v, sg, shift=shift, n=1600); tot = 1.05*G['mean'] + (max(G['makeup'], 0) if mkup else 0); lo = rail(G['q'], G['dt'], 1.05*G['mean'])
        if tot > PUMP or G['need'] > lo or G['spare'] < 0: break
        b = v
    return b
pr('\nSpeed at which P2 runs out, the rail is too low or a leg cannot be lowered fast enough, m/s:'); R['vlim'] = {}
for sh in (.32, .55):
    for kd, sg, n_ in (('level', 1, 'level'), ('s', 1, 'up'), ('s', -1, 'down')): a, b = vlim(kd, sg, False, sh), vlim(kd, sg, True, sh); R['vlim'][f'{n_} {sh}'] = (a, b); pr(f"  foot {sh} m ahead, {n_}: {a:.4f} without make-up oil, {b:.4f} with it")

pr('\nSTANCE: HIP CYLINDER MOVEMENT AND THE TRAPPED ROD OIL OF HIP CYLINDER 2 (only PF3 is connected to it, shut in stance)')
for nm, kind, v, sg in (('level', 'level', .25, 1), ('up 25 deg', 's', .1, 1), ('down 25 deg', 's', .1, -1)):
    G = gait(kind, v, sg); worst = (0,)
    for i, (s, a) in G['A'].items():
        L = s.Lh[~s.sw]; ext = float(max((L[j:].max() - L[j]) for j in range(0, len(L), 20))); worst = max(worst, (ext, i, float(L[0]-L[-1])))
    col = .3; stiff = 1.2e9/col/1e5/1e3; pr(f"  {nm}: largest lengthening of a hip cylinder during one stance {worst[0]*1e3:.1f} mm (leg {worst[1]}); oil column 0.30 m gives {stiff:.0f} bar per mm (1.2 GPa) -> {worst[0]*1e3*stiff:.0f} bar if the piston moved; 350 bar is reached after {350/stiff:.1f} mm"); R['trap '+nm] = worst[0]*1e3
for pbore in (159, 206, 300, 332): pr(f"  bores pumped to {pbore} bar against the trapped rod side, no foot load: rod side at up to {(2*pbore*BO['hip'])/AN['hip']:.0f} bar if both bores push on it, {pbore*BO['hip']/AN['hip']:.0f} bar from its own bore alone")
pr('\nSTANCE FLOW FROM P1, l/min, one cycle: bores and rod sides that must fill')
for nm, kind, v, sg in (('level', 'level', .25, 1), ('up', 's', .1, 1)):
    G = gait(kind, v, sg); b = r_ = 0
    for j, (i, (s, a)) in enumerate(G['A'].items()):
        st = ~s.sw; k = [i in p for p in (M['gait_level']['pairs'] if kind == 'level' else M['gait']['phases'])].index(True); rl = lambda y: np.roll(np.where(st, y, 0), k*len(st)//s.N)
        b = b + rl(2*np.clip(s.vh, 0, None)*BO['hip'] + np.clip(s.vk, 0, None)*BO['knee'] + np.abs(s.vy)*BO['yaw'])*LPM; r_ = r_ + rl(2*np.clip(-s.vh, 0, None)*AN['hip'] + np.clip(-s.vk, 0, None)*AN['knee'] + np.abs(s.vy)*AN['yaw'])*LPM
    pr(f"  {nm}: bores filling mean {b.mean():.0f}, rod sides filling {r_.mean():.0f}, together {b.mean()+r_.mean():.0f} (peak {(b+r_).max():.0f}) of {PUMP:.0f}"); R['stance '+nm] = [float(b.mean()), float(r_.mean())]
s = Swing(.25, 4); pr(f"\nyaw inertia of a leg {s.I:.0f} kg m2; peak cylinder speeds hip {np.abs(s.vh).max():.2f}, knee {np.abs(s.vk).max():.2f}, yaw {np.abs(s.vy).max():.2f} m/s; travel per step hip {np.abs(np.diff(s.Lh)).sum():.3f}, knee {np.abs(np.diff(s.Lk)).sum():.3f}, yaw {np.abs(np.diff(s.q)).sum()*ARM:.3f} m")
R['travel_km'] = {k: float(v*675) for k, v in (('hip', np.abs(np.diff(s.Lh)).sum()), ('knee', np.abs(np.diff(s.Lk)).sum()), ('yaw', np.abs(np.diff(s.q)).sum()*ARM))}; pr('  km in 0.675 million steps', {k: round(v) for k, v in R['travel_km'].items()})
json.dump(R, open(pathlib.Path(__file__).with_name('gait_own.json'), 'w'), indent=1, default=float)
