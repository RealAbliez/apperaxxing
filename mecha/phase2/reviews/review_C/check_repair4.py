"""Recheck 4 of package B (repair 9): speeds and power at 80 t with 0.57 s slope transfer, the downhill foot path, limiters 28 / 44 / 78, heavier legs, ankle ball 1.53 m below the hip pin, 0.30 m uphill shift. Own model, no project calculation module. Usage: a, b, c, d, e. Writes repair4_own.json"""
import json, io, contextlib, sys; import own_core as OC
OC.H0 = 1.53
OC.LINKS = [('coxa', 878+194+34+201+127+80, .20), ('femur', 666+132+201+.8*284+45, 1.0), ('tibia', 465+63+.2*284+5, .90), ('foot', 84+272+30, 1.80)]     # package G masses, B's bored cylinders, own split of the rest
from own_core import *; import check_repair1 as C1; C1.UPS = .30; import check_repair2 as C2
HERE = pathlib.Path(__file__).parent; R = {}; pr = print; W8 = 80000*g; RPM = 1750.; PUMP = .280*RPM*.95; P3 = .97*223*RPM/1500; KW3 = 9.1; AUX = 35.; EF = .90; LIMK = .95*373*1750/1800
C2.UPS = .30; C2.W0 = W8; C2.LIM = dict(slope=dict(hip=28., kin=44., kout=44., krod=19., yaw=.022*C2.AY), level=dict(hip=28., kin=44., kout=78., krod=19., yaw=.059*C2.AY))
_S = OC.Swing; DOWN = [True]; GR = [1.15]
def SW(*a, **k):
    k['growth'] = GR[0]
    if k.get('slope', 0) < 0 and DOWN[0]: k.update(up=.46, az=.25)
    return _S(*a, **k)
C2.Swing = SW
def engine(c, g_, m=20.): q2 = 1.05*c['qd'].mean()+g_['makeup']; php = max(c['pB']+m, 150); return (1.05*c['qd'].mean()*max(c['need']+20, 200)+g_['makeup']*210+1.05*(c['qs']+c['pre'])*php+600)/600/EF+KW3+AUX, q2, php
def rail(c, q2, n=64.): return C2.G.rail(c['qd'], c['dt'], q2, n, 160., 210.)
def good(k, v, sg, W=W8, why=False, **kw):
    c = C2.case(k, v, sg, W=W, n=1000, **kw)
    if c is None: return False, 'time'
    g_ = C1.ring(c, p3=P3, sub=4, cyc=4); e_, q2, php = engine(c, g_); lv = C2.LIM['level' if k == 'level' else 'slope']; u = max(c['use'][a]/lv[a]/.95 for a in lv)
    for t, b in ((q2 > PUMP, 'P2'), (e_ > LIMK, 'engine'), (c['need'] > rail(c, q2), 'swing rail'), (c['spare'] < 0, 'lowering'), (g_['lo'] < 9, 'ring'), (g_['hi'] > 16, 'ring high'), (u > 1, 'limiters'), (1.05*(c['qs']+c['pre']) > PUMP, 'P1')):
        if t: return False, b
    return True, ''
def vmax(k, sg, **kw):
    a, b = (.21, .30) if k == 'level' else (.085, .13); w = '-'
    while b-a > .0008:
        m = (a+b)/2; o, x = good(k, m, sg, **kw)
        if o: a = m
        else: b, w = m, x
    return a, w
def path(sg, down=True): C2.AX = (.27, .55) if sg < 0 and down else (.45, .20); DOWN[0] = down
if __name__ == '__main__':
    part = sys.argv[1]
    if part == 'a':
        pr(f"BALANCE AT 80 t; engine limit {LIMK:.0f} kW, pumps {PUMP:.0f} l/min")
        for nm, k, v, sg in (('level 0.25', 'level', .25, 1), ('level 0.265', 'level', .265, 1), ('up 0.10', 's', .10, 1), ('down 0.10', 's', .10, -1), ('up 0.106', 's', .106, 1), ('down 0.108', 's', .108, -1)):
            path(sg); c = C2.case(k, v, sg, tt=.53 if k == 'level' else .57, W=W8); g_ = C1.ring(c, p3=P3); e_, q2, php = engine(c, g_); lv = c['L']; u = {a: c['use'][a]/lv[a]/.95 for a in lv}; w = max(u, key=u.get); r = rail(c, q2); R[nm] = [e_, q2, c['need'], r, c['spare'], u[w], g_['lo'], g_['hi'], 1.05*(c['qs']+c['pre']), php]
            pr(f"  {nm}: swing {c['ta']:.2f} s; engine {e_:.0f} kW = {e_*1e3/(RPM*math.pi/30):.0f} Nm; P2 {q2:.0f}; need {c['need']:.0f}, holds {r:.0f}; lowering spare {c['spare']:.0f}; limiter {w} {u[w]*100:.0f} %; ring {g_['lo']:.1f}-{g_['hi']:.1f}; stance {1.05*(c['qs']+c['pre']):.0f} at {php:.0f} bar; largest foot {c['Nmax']:.0f} kN")
    if part in 'bcd':
        for nm, k, sg, dn, tt in {'b': [('level', 'level', 1, True, .53), ('up', 's', 1, True, .57), ('down', 's', -1, True, .57)], 'c': [('down, old path mirrored', 's', -1, False, .57), ('up, 0.60 s', 's', 1, True, .60), ('down, 0.60 s', 's', -1, True, .60), ('level, 0.48 s', 'level', 1, True, .48)], 'd': [('up, 0.65 s', 's', 1, True, .65), ('down, 0.65 s', 's', -1, True, .65), ('up, 0.71 s (27 mm)', 's', 1, True, .71), ('down, 0.71 s (27 mm)', 's', -1, True, .71)]}[part]:
            path(sg, dn); 
            if not dn: C2.AX = (.20, .45)
            v, w = vmax(k, sg, tt=tt); R['vmax '+nm] = [v, w]; pr(f"  {nm}: {v:.3f} m/s, stopped by {w}", flush=True)
    f = HERE/'repair4_own.json'; o = json.loads(f.read_text()) if f.exists() else {}; o.update(R); f.write_text(json.dumps(o, indent=1, default=float))
