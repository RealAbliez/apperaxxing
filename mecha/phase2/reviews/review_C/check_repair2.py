"""Recheck 2 of package B (params P2-1.0): level stride 1.1 m, transfer 0.53 s, flow limits on the leg ports, rail margin, landing, limiter test, 80 t. Own model, no project calculation module. Writes repair2_own.json"""
import json, io, contextlib, sys; from own_core import *
HERE = pathlib.Path(__file__).parent; keep = {f: (HERE/f).read_text() for f in ('gait_own.json',)}
with contextlib.redirect_stdout(io.StringIO()): import check_gait as G; import check_repair1 as C1
[(HERE/f).write_text(t) for f, t in keep.items()]                         # check_gait rewrites its result when loaded; put the old one back
R = {}; pr = print; PUMP, EF, P3 = C1.PUMP, C1.EF, C1.P3; W0 = G.W; cg = G.cg; FEET, IDS, UPS = C1.FEET, C1.IDS, C1.UPS; AY = BO['yaw']*LPM
LIM = dict(slope=dict(hip=38., kin=38., kout=38., krod=19., yaw=.022*AY), level=dict(hip=38., kin=38., kout=66., krod=19., yaw=.059*AY)); wide = lambda q, Q, dp=14.: dp*(np.abs(q)/(.95*Q))**2
def jac(r, d, e=1e-6): return [[(ik(r+e, d)[m]-ik(r-e, d)[m])/2/e, -(ik(r, d+e)[m]-ik(r, d-e)[m])/2/e] for m in (0, 1)]
def push(r, d, N, H):
    J = jac(r, d); th, kn = ik(r, d); lh, lk = num(Lhip, th), num(Lknee, kn); A = np.array([[lh*J[0][0], lk*J[1][0]], [lh*J[0][1], lk*J[1][1]]]); A = np.moveaxis(np.broadcast_arrays(A, A)[0], -1, 0) if A.ndim == 3 else A[None]
    b = -np.stack(np.broadcast_arrays(np.atleast_1d(H), np.atleast_1d(N)), 1).astype(float)[:, :, None]; return np.linalg.solve(A, b)[:, :, 0]     # total hip pair, knee
AX = None     # (share speeding up, share slowing down) of the forward move; None = equal thirds, my own path
def step2(u, a):
    """0-1 move with different shares for speeding up and slowing down; a number works as before"""
    if not isinstance(a, tuple): return smooth_step(u, a)
    b, c_ = a; u = np.clip(u, 0, 1); v = 1/(1-(b+c_)/2); return np.where(u < b, v*u*u/2/b, np.where(u < 1-c_, v*(u-b/2), 1-v*(1-u)**2/2/c_))
import own_core; own_core.smooth_step = step2
def case(kind, v, sg=1, tt=.53, S=1.1, W=W0, lift=.25, n=1600, sink=.012, dp=14., shed=1.):
    lev = kind == 'level'; S = S if lev else 1.0; ph = M['gait_level']['pairs'] if lev else M['gait']['phases']; Np = len(ph); ta = (S/v-Np*tt)/(Np-1); L_ = LIM['level' if lev else 'slope']
    if ta < .25: return None
    sh = .32-(0 if lev else sg*UPS); D = {}
    for j, grp in enumerate(ph):
        for i in grp: s = Swing(v, Np, tt=tt, S=S, up=.42, shift=sh, lift=lift, ax=AX or 1/3, tilt=0 if lev else math.radians(5)*sg, xhip=FEET[i][0], slope=0 if lev else math.radians(20)*sg, n=n); D[i] = (s, G.analyse(s, rail=13.), j*n//Np)
    s = D['L1'][0]; dt, Tc = s.dt, s.Tc; ro = lambda i, a: np.roll(a, D[i][2]); on = np.array([~ro(i, D[i][0].sw) for i in IDS]); X = np.array([FEET[i][0]+ro(i, D[i][0].x)-sh for i in IDS]); Y = np.array([[FEET[i][1]]*n for i in IDS])
    off = np.array([cg[0]-sh, cg[1]]) + (np.array([-sg*cg[2]*(math.tan(math.radians(20))+.05), 0]) if not lev else np.array([-cg[2]*.05, 0])); Nf = np.zeros((8, n))
    for t in range(0, n, 10):
        a = on[:, t].copy()
        for _ in range(8):
            Z = np.c_[np.ones(8), X[:, t]-off[0], Y[:, t]-off[1]]; f = Z@np.linalg.solve((Z*a[:, None]).T@Z, np.array([W, 0, 0]))*a
            if (f >= 0).all(): break
            a &= f > 0
        Nf[:, t:t+10] = f[:, None]
    H = (.15 if lev else math.sin(math.radians(25))+.05)*Nf*(1 if lev or sg > 0 else -1); Q = np.zeros(n); fill = {}; heat = 0; use = {}; pB = np.zeros(n); pReal = np.zeros(n); nolim = np.zeros(n); sec = {}; parts = dict(swing=0, rod2=0, yaw=0); k5 = int(.05/dt)
    for k, i in enumerate(IDS):
        s, a, m = D[i]; st = ~s.sw; mid = ~(np.convolve(np.r_[s.sw[-k5:], s.sw, s.sw[:k5]], np.ones(2*k5+1), 'same')[k5:-k5] > 0); vh, vk, vy = s.vh, s.vk, s.vy; Nn = np.roll(Nf[k], -m)*shed; Hh = np.roll(H[k], -m)*shed; F = push(s.r, s.d, Nn, Hh*np.sin(s.q)); Ht = Hh*np.cos(s.q)
        qh2, qkb, qkr, qyb, qyr = np.abs(vh)*2*BO['hip']*LPM, np.abs(vk)*BO['knee']*LPM, np.abs(vk)*AN['knee']*LPM, np.abs(vy)*BO['yaw']*LPM, np.abs(vy)*AN['yaw']*LPM
        for nm, x in (('hip', qh2), ('kin', np.where((vk > 0) & (F[:, 1] > 0), qkb, 0)), ('kout', np.where(vk < 0, qkb, 0)), ('krod', np.where(vk > 0, qkr, 0)), ('yaw', qyb)): use[nm] = max(use.get(nm, 0), float(x[mid].max()))
        ls = lambda q: 16*(q/200)**2+3*(q/250)**2+20*(q/300)**2                                     # spool, hose, two checks held open; bar
        ph0 = np.where(F[:, 0] > 0, F[:, 0]/2/BO['hip'], -F[:, 0]/AN['hip'])/1e5; php = F[:, 0]*vh > 0; pk0 = np.where(F[:, 1] > 0, F[:, 1]/BO['knee'], -F[:, 1]/AN['knee'])/1e5; pkp = F[:, 1]*vk > 0
        lh = np.where(F[:, 0] > 0, wide(qh2, L_['hip'], dp), 0); lk = np.where(F[:, 1] > 0, wide(qkb, L_['kin'], dp)+wide(qkr, L_['krod'], dp)*AN['knee']/BO['knee'], wide(qkb, L_['kout'], dp)*BO['knee']/AN['knee'])
        eh = np.where(F[:, 0] > 0, 3.6+ls(qh2)+(5+ls(np.abs(vh)*AN['hip']*LPM))*AN['hip']/2/BO['hip'], ls(np.abs(vh)*AN['hip']*LPM)+(5+ls(qh2))*2*BO['hip']/AN['hip']); ek = np.where(F[:, 1] > 0, ls(qkb)+(5+ls(qkr))*AN['knee']/BO['knee'], ls(qkr)+(5+ls(qkb))*BO['knee']/AN['knee'])
        ay, by = BO['yaw'], AN['yaw']; Fy = np.abs(Ht)*(s.r+COX)/ARM; bf = 2*wide(qyb, L_['yaw'], dp)*ay; pr1 = (Fy/1e5+bf)/(ay-by); reg = pr1 < (280 if lev else 200); py = np.where(reg, pr1, (Fy/1e5+bf)/(ay+by)); py0 = np.where(reg, Fy/1e5/(ay-by), Fy/1e5/(ay+by)); ey = np.where(reg, (2*ls(qyb)*ay+2*ls(qyr)*by)/(ay-by), (2*ls(qyb)*ay+2*ls(qyr)*by+5*(ay+by))/(ay+by)); drv = lev or sg > 0
        qhp = np.where(st & php, np.where(F[:, 0] > 0, qh2, np.abs(vh)*AN['hip']*LPM), 0); qkp = np.where(st & pkp, np.where(F[:, 1] > 0, qkb, qkr), 0); qyp = np.where(st, np.abs(vy)*np.where(reg, ay-by, ay+by)*LPM, 0) if drv else 0*vy; ql = qhp+qkp+qyp; inl = 5*(ql/800)**2+4.4*(ql/720)**2+3
        z = lambda c, x: np.where(mid & c, x, 0); yy = np.full(n, drv)
        for tgt, x in ((pB, np.maximum.reduce([z(php, ph0+lh), z(pkp, pk0+lk), z(yy, py)])), (pReal, np.maximum.reduce([z(php, ph0+lh+eh), z(pkp, pk0+lk+ek), z(yy, py+ey)])+inl*mid), (nolim, np.maximum.reduce([z(php, ph0), z(pkp, pk0), z(yy, py0)]))): np.maximum(tgt, np.roll(x, m), out=tgt)
        heat += float(np.where(mid, (qh2*wide(qh2, L_['hip'], dp)+qkb*wide(qkb, L_['kout' if lev else 'kin'], dp)+np.where(vk > 0, qkr*wide(qkr, L_['krod'], dp), 0)+2*qyb*wide(qyb, L_['yaw'], dp))/600, 0).mean()); Q += np.roll(ql, m)
        yb = np.where(st, qyb, 0) if not drv else 0*vy; r2 = np.where(st, -vh*AN['hip']*LPM, 0); w_ = np.where(s.sw, (vh*(2*BO['hip']-AN['hip'])+vk*BO['knee'])*LPM, 0); fill[i] = np.roll(w_+r2+yb, m); [parts.__setitem__(p, parts[p]+float(x.mean())) for p, x in (('swing', w_), ('rod2', r2), ('yaw', yb))]
        for p in ('hip', 'knee', 'yaw'): sec[p] = max(sec.get(p, 0), a['pk'][p])
    qd = sum(ro(i, a['drive']) for i, (s, a, _) in D.items()); pre = (C1.preload(W/(6 if lev else 7))+sink*2*BO['hip']*1e3/LEV)*8/Tc*60
    return dict(Tc=Tc, ta=ta, dt=dt, fill=fill, parts=parts, qs=float(Q.mean()), Q=Q, pre=pre, qd=qd, need=max(a['need'] for _, a, _ in D.values()), spare=min(a['spare'] for _, a, _ in D.values()), pB=float(pB.max()), pReal=float(pReal.max()), nolim=float(nolim.max()), use=use, L=L_, heat=heat, sec=sec, Nmax=float(Nf.max()/1e3))
e = 1e-5; LEV = 2*e/abs(float(Lhip(ik(1.6, H0+e)[0])-Lhip(ik(1.6, H0-e)[0])))
def engine(c, g_, margin=20., sw=190., psw=182., real=False, p3kw=7.):
    q2 = 1.05*c['qd'].mean()+g_['makeup']; php = max(c['pReal'] if real else c['pB']+margin, 150); return ((1.05*c['qd'].mean()*max(c['need']+20, psw)+g_['makeup']*sw+1.05*(c['qs']+c['pre'])*php+600)/600/EF+p3kw/.97+35, q2, php)
def rail(c, q2, pmax=190., p0=145.): return G.rail(c['qd'], c['dt'], q2, 64., p0, pmax)
def good(k, v, sg, lim=299.25, m=20., sw=190., psw=182., p0=145., p3=P3, p3kw=7., real=False, **kw):
    c = case(k, v, sg, n=1000, **kw)
    if c is None: return False, 'time'
    g_ = C1.ring(c, p3=p3, sub=4, cyc=4); e_, q2, php = engine(c, g_, m, sw, psw, real, p3kw); lv = LIM['level' if k == 'level' else 'slope']; u = max(c['use'][a]/lv[a]/.95 for a in lv)
    for t, b in ((q2 > PUMP, 'P2'), (e_ > lim, 'engine'), (c['need'] > rail(c, q2, sw, p0), 'swing rail'), (c['spare'] < 0, 'lowering'), (g_['lo'] < 9, 'ring'), (u > 1, 'limiters'), (1.05*(c['qs']+c['pre']) > PUMP, 'P1')):
        if t: return False, b
    return True, ''
def vmax(k, sg, **kw):
    a, b = (.20, .30) if k == 'level' else (.09, .13); w = '-'
    while b-a > .0008:
        m = (a+b)/2; o, x = good(k, m, sg, **kw)
        if o: a = m
        else: b, w = m, x
    return a, w
if __name__ == '__main__':
    part = sys.argv[1]
    if part == 'a':
        pr('1. BALANCE AT THE REQUIRED SPEEDS')
        for nm, k, v, sg in (('level', 'level', .25, 1), ('up', 's', .10, 1), ('down', 's', .10, -1)):
            c = case(k, v, sg); g_ = C1.ring(c); e_, q2, php = engine(c, g_); er = engine(c, g_, real=True); e3 = engine(c, g_, 30.); lo = rail(c, q2)
            pr(f"  {nm}: swing {c['ta']:.2f}, cycle {c['Tc']:.2f} s | swing rail mean {c['qd'].mean():.0f} peak {c['qd'].max():.0f}, P2 {q2:.0f} | need {c['need']:.0f} hold {lo:.0f} | lowering spare {c['spare']:.0f} | ring {g_['lo']:.1f}-{g_['hi']:.1f}, mean {g_['mean']:.0f}, make-up {g_['makeup']:.0f} | stance {1.05*(c['qs']+c['pre']):.0f} l/min (preload {1.05*c['pre']:.0f}) at {php:.0f} bar | engine {e_:.0f} kW")
            pr(f"     rail pressure: load alone {c['nolim']:.0f}, with limiters {c['pB']:.0f}, plus every spool, check, hose, return and inlet loss {c['pReal']:.0f}: real margin needed over B's figure {c['pReal']-c['pB']:.0f} bar of 20. Engine at 20 / 30 / real: {e_:.0f} / {e3[0]:.0f} / {er[0]:.0f} kW")
            pr('     limiter use, l/min of limit -5 %:', {a: f"{c['use'][a]:.0f} = {c['use'][a]/.95/c['L'][a]*100:.0f} %" for a in c['use']}, f"heat {c['heat']:.1f} kW; section peaks", {a: round(b) for a, b in c['sec'].items()}); R[nm] = {a: b for a, b in c.items() if a not in ('fill', 'Q', 'qd', 'L')} | dict(engine=e_, eng30=e3[0], engreal=er[0], q2=q2, php=php, lo=g_['lo'], hi=g_['hi'], hold=lo)
    kw = dict(b=[('as filed, margin 20', {}), ('margin 30', dict(m=30.))], c=[('real losses', dict(real=True)), ('stride 1.0', dict(S=1.0)), ('27 mm sink', dict(sink=.027))], d=[('one leg set 20 % overloaded', dict(shed=1.2)), ('limiters 20 bar', dict(dp=20.)), ('margin 40', dict(m=40.))]).get(part)
    if kw:
        for nm, x in kw:
            for a, k, sg in (('level', 'level', 1), ('up', 's', 1), ('down', 's', -1))[:3 if part == 'b' else 1]: v, w = vmax(k, sg, **x); R[f'{nm} {a}'] = [v, w]; pr(f"  {nm}, {a}: {v:.3f} m/s, stopped by {w}")
    if part == 'e':
        W8 = W0*80/76.5; pr('80 t')
        for nm, k, v, sg in (('level', 'level', .25, 1), ('up', 's', .10, 1), ('down', 's', .10, -1)): c = case(k, v, sg, W=W8); g_ = C1.ring(c); e_, q2, php = engine(c, g_); R['80 '+nm] = [e_, q2, php]; pr(f"  {nm}: engine {e_:.0f}, P2 {q2:.0f}, P1 {1.05*(c['qs']+c['pre']):.0f} l/min at {php:.0f} bar")
        for a, k, sg in (('level', 'level', 1), ('up', 's', 1), ('down', 's', -1)): v, w = vmax(k, sg, W=W8); R['80 vmax '+a] = [v, w]; pr(f"  limit {a}: {v:.3f}, {w}")
    if part == 'f':
        W8 = W0*80/76.5; pk = dict(W=W8, lim=383*.95, sw=210., psw=202., p0=160., p3=.97*.97*154*1.7, p3kw=7*154/122); c = case('level', .275, 1, W=W8); g_ = C1.ring(c, p3=pk['p3']); e_, q2, php = engine(c, g_, 20., 210., 202., False, pk['p3kw']); u = max(c['use'][a]/c['L'][a]/.95 for a in c['use']); pr(f"  package at 0.275: engine {e_:.0f} kW = {e_/.95:.0f} rated, torque at 1 700 rpm {e_/.95e-3/178.02:.0f} Nm; P2 {q2:.0f} of {PUMP:.0f}; need {c['need']:.0f}, holds {rail(c, q2, 210., 160.):.0f}; limiters {u*100:.0f} %; oil heat {e_-35:.0f} kW"); R['pack275'] = [e_, q2, c['need'], u]
        for a, k, sg in (('level', 'level', 1), ('up', 's', 1), ('down', 's', -1)): v, w = vmax(k, sg, **pk); R['pack vmax '+a] = [v, w]; pr(f"  package limit {a}: {v:.3f}, {w}")
    if part == 'g':
        W8 = W0*80/76.5; AX = (.45, .20); pr("package B's forward move: speeds up over 45 %, slows down over 20 %"); pk = dict(W=W8, lim=383*.95, sw=210., psw=202., p0=160., p3=.97*.97*154*1.7, p3kw=7*154/122)
        c = case('level', .275, 1, W=W8); g_ = C1.ring(c, p3=pk['p3']); e_, q2, php = engine(c, g_, 20., 210., 202., False, pk['p3kw']); R['pack275 path B'] = [e_, q2, c['need'], rail(c, q2, 210., 160.)]; pr(f"  package at 0.275: engine {e_:.0f} kW = {e_/.95:.0f} rated; P2 {q2:.0f}; need {c['need']:.0f}, holds {rail(c, q2, 210., 160.):.0f}; peak {c['qd'].max():.0f}")
        for nm, x in (('package, 80 t', pk), ('present, 76.5 t', {})): v, w = vmax('level', 1, **x); R[nm+' path B'] = [v, w]; pr(f"  {nm}, level: {v:.3f}, {w}")
        c = case('level', .25, 1); pr(f"  present at 0.25: need {c['need']:.0f}, peak {c['qd'].max():.0f}")
    if part == 'h':
        AX = (.45, .20)
        for nm, k, v, sg, tts in (('level', 'level', .25, 1, (.53, .57, .61)), ('up', 's', .10, 1, (.53, .645)), ('down', 's', .10, -1, (.53, .645))):
            for tt in tts: AX = (.45, .20) if sg > 0 else (.20, .45); o, w = good(k, v, sg, tt=tt); R[f'tt {nm} {tt}'] = [o, w]; pr(f"  {nm} at the required speed, transfer {tt} s: {'ok' if o else 'FAILS on '+w}")
    f = HERE/'repair2_own.json'; o = json.loads(f.read_text()) if f.exists() else {}; o.update(R); f.write_text(json.dumps(o, indent=1, default=float))
