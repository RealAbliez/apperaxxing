"""Recheck 3 of package B (repair 4): the part-open limiter test, a half-jammed limiter, the knee in the press-down, knee rod oil in the last part of the swing, arm reliefs, feed supply, slew damper. Own model, no project calculation module. Writes repair3_own.json"""
import json, io, contextlib; from own_core import *
from check_repair2 import jac, push, LIM, LEV, case
import check_repair2 as C2
R = {}; pr = print; A2 = 2*BO['hip']
def _bis(f, a, b):
    for _ in range(80):
        m = (a+b)/2; a, b = (m, b) if f(m) > 0 else (a, m)
    return (a+b)/2
pr('1. INFLOW TEST: rail 300 bar, prefill ring 13 bar, spool set so that the right flow Q0 drops D0 bar in it')
X = 287.
def reading(Q0, D0, k=None, fixed=0., opening=1., limit=None):
    """drop over the spool. limit: flow a working limiter allows; k: orifice of a jammed one, l/min per root bar, beside a working one that passes 'fixed'"""
    f = lambda d: (lambda q, rest: (fixed+(k*math.sqrt(max(rest, 0)) if k is not None else 0) if limit is None else limit*min(1, math.sqrt(max(rest, 0)/14)))-q)(opening*Q0*math.sqrt(d/D0), X-d); return _bis(f, 0, X)
for nm, Q0, D0, fx in (('hip pair / knee bore', 38., 80., 0.), ('yaw bore', 26.54, 80., 0.), ('yaw bore, level', 71.18, 90., 26.54)):
    g_, o_ = reading(Q0, D0, limit=Q0), reading(Q0, D0, k=(Q0-fx)/math.sqrt(14), fixed=fx); s_ = reading(Q0, D0, limit=fx) if fx else 0.; lo = [reading(Q0, D0, limit=Q0*t, opening=1/t2) for t, t2 in ((1.05, .95), (.95, 1.05))]; band = [min(reading(Q0, D0, limit=Q0*t, opening=u) for t in (.95, 1.05) for u in (.95, 1.05))-30, max(reading(Q0, D0, limit=Q0*t, opening=u) for t in (.95, 1.05) for u in (.95, 1.05))+30]; wo = reading(Q0, D0, k=(Q0-fx)/math.sqrt(14), fixed=fx, opening=1.05)-30
    pr(f"  {nm}: good {g_:.0f}, stuck wide open {o_:.0f}, stuck shut {s_:.0f} bar; with sensors 2 x 15, spool opening 5 % and limiter setting 5 % all added a good one reads {band[0]:.0f}-{band[1]:.0f}, a wide-open one at least {wo:.0f}"); R['in '+nm] = [g_, o_, s_, band, wo]
for u in (.8, .9, 1.1, 1.2): pr(f"    hip, spool opening off by {100*(u-1):+.0f} %: good {reading(38., 80., limit=38., opening=u):.0f}, stuck open {reading(38., 80., k=38/math.sqrt(14), opening=u):.0f} bar")
pr(f"    a sensor at the cylinder port (after limiter and checks) would read {X:.0f} bar difference whatever the limiter does: the bank's own port sensor is needed")
pr('2. HALF-JAMMED LIMITER, hip pair: largest orifice that still reads 120 bar or less')
hid = {}
for nm, tr in (('sensors exact', 120.), ('sensors 1 %, RSS 8.5 bar low', 128.5), ('sensors 2.5 %, both against us', 150.), ('the same and the spool opening 5 % off (filed error 38)', 158.)):
    q = 38*math.sqrt(tr/80); k = q/math.sqrt(X-tr); hid[nm] = k; pr(f"  {nm}: true drop {tr:.0f} bar, {q:.0f} l/min in the test, orifice {k:.2f} l/min per root bar = {k/(38/math.sqrt(14))*100:.0f} % of a wide-open one; in a fault at 150 / 216 / 330 bar {', '.join(f'{k*math.sqrt(p):.0f}' for p in (150, 216, 330))} l/min against 38-40"); R['hidden '+nm] = [q, k, k*math.sqrt(216), k*math.sqrt(330)]
k = hid['the same and the spool opening 5 % off (filed error 38)']; f_ = k*math.sqrt(216)/38
for nm, t in (('valves shut 0.077 s after the wrong frame (package E now)', .077), ('spool that does not follow, 0.105 s', .105), ('old trip, about 0.16 s', .16)): z = (k*math.sqrt(216)-38)/6e4/A2*LEV*t; pr(f"  {nm}: the jammed leg sinks {z*1e3:.1f} mm more than a sound one, which moves up to {min(z*14.8e6/1e3, 125):.0f} kN from it to its neighbours (14.8 MN/m)"); R['shed '+str(t)] = z*14.8e6/1e3
pr('  a single opening that catches it: second reading at 60 % of the opening'); 
for u in (.6, .5): pr(f"    opening x {u}: good {reading(38., 80., limit=38., opening=u):.0f}, hidden one {reading(38., 80., k=k, opening=u):.0f}, wide open {reading(38., 80., k=38/math.sqrt(14), opening=u):.0f}")
for u in (1.5, 2., 2.5): pr(f"    opening x {u}: good {reading(38., 80., limit=38., opening=u):.0f}, hidden one {reading(38., 80., k=k, opening=u):.0f}, wide open {reading(38., 80., k=38/math.sqrt(14), opening=u):.0f}")
pr('3. OUTFLOW: turn of the joint'); th, kn = ik(1.6, H0-.1); lh, lk = abs(num(Lhip, th)), abs(num(Lknee, kn)); S = LIM['slope']; V = LIM['level']
for nm, q, ar, arm, t, base, bar_ in (('hip pair', 38., A2, lh, .4, 0, 70), ('knee bore', 38., BO['knee'], lk, .4, 0, 135), ('knee rod', 19., AN['knee'], lk, .6, 0, 25), ('yaw bore', S['yaw'], BO['yaw'], ARM, .4, 0, 153), ('knee bore, level', 66., BO['knee'], lk, .25, 38., 135), ('yaw, level', V['yaw'], BO['yaw'], ARM, .25, S['yaw'], 153), ('knee rod, LE on', 49., AN['knee'], lk, .5, 19., 25)):
    d = math.degrees(q/6e4/ar/arm*t); ra = math.sqrt(bar_/14); so = min(base+(q-base)*ra, base*ra+q-base)/q if base else ra; gap = d*(so-1)-.05*d; gs = d*(1-base/q)-.05*d; pr(f"  {nm}: good {d:.2f}, stuck open {d*so:.2f}, shut {d*base/q:.2f} deg; gap to open less 5 % setting {gap:.2f}, to shut {gs:.2f}; error 2 x 0.14 = 0.28 (RSS), 2 x 0.20 = 0.40 (all added) -> {'ok' if min(gap, gs) > .4 else 'ok only with RSS' if min(gap, gs) > .28 else 'NOT CLEAR'}"); R['out '+nm] = [d, d*so, d*base/q, gap]
pr('  WHAT THE OUTFLOW TEST CAN HIDE: a cartridge jammed part open that still turns the joint less than good + 5 % + 0.14 deg, read 0.14 deg low. These are the cartridges that let a leg sink')
for nm, q, ar, arm, t, bar_ in (('hip pair', 38., A2, lh, .4, 70), ('hip pair, 1.0 s', 38., A2, lh, 1., 70), ('knee bore', 38., BO['knee'], lk, .4, 135), ('knee rod', 19., AN['knee'], lk, .6, 25), ('yaw bore', S['yaw'], BO['yaw'], ARM, .4, 153)):
    d = math.degrees(q/6e4/ar/arm*t); q2 = q*(1.05*d+.28)/d; k2 = q2/math.sqrt(bar_); wo = q/math.sqrt(14); pr(f"    {nm}: {q2:.0f} l/min passes the test at {bar_} bar, orifice {k2:.1f} = {k2/wo*100:.0f} % of wide open; in a fault at 216 bar {k2*math.sqrt(216):.0f} l/min (right {q:.0f}, wide open {wo*math.sqrt(216):.0f})"); R['hidden out '+nm] = [q2, k2/wo, k2*math.sqrt(216)]
one = .55+4*.3+2*.3+(.5+.5+.7+2*.5)+(.35+2*.35)+.6+.4+.93+.2; pr(f"  time {one:.2f} s a leg, {8*one+.9:.0f} s in all"); R['time'] = 8*one+.9
pr('4. PRESS-DOWN WITH 49 l/min FROM THE KNEE ROD')
J = jac(np.array([1.6]), np.array([H0])); 
def land(r, d, N, g_, qk=49.):
    J = jac(np.array([r]), np.array([d])); a, b = ik(r, d); lh, lk = num(Lhip, a), num(Lknee, b); dh, dk = -lh*float(J[0][1][0]), -lk*float(J[1][1][0]); z = N*1e3/14.8e6+g_/1e3; F = push(np.array([r]), np.array([d]), N*1e3, 0)[0]
    Vh = (A2*z*dh+(A2*.28+.006)*max(F[0]/A2, 0)/1.2e9)*1e3; Vr = AN['knee']*z*max(dk, 0)*1e3; Vp = (BO['knee']*.32+.003)*max(F[1]/BO['knee'], 0)/1.2e9*1e3; return Vh/161.5*60, Vr/(qk*.95)*60, Vp/36.1*60
for nm, N, ps, un in (('level', 103., [(1.6, H0)], .106), ('slope', 130., [(r, d) for r in (1.3, 1.45, 1.6, 1.75, 1.87) for d in (1.3, 1.7, 2.1)], .19)):
    for g_ in (0, 12, 27):
        w = [land(r, d, N, g_) for r, d in ps]; m = max(map(max, w)); T = .02+m+.055+.05+.07; pr(f"  {nm}, gives {g_} mm: hip {max(x[0] for x in w):.2f}, knee rod {max(x[1] for x in w):.2f}, knee pressure {max(x[2] for x in w):.2f} s; landing {T:.2f} s; next leg ready {T-.07+max(un, .07):.2f} s (unloading {un} s); with 0.05 s for an early contact {T-.02+max(un, .07):.2f}"); R[f'land {nm} {g_}'] = [*[max(x[i] for x in w) for i in range(3)], T, T-.07+max(un, .07)]
pr('5. KNEE ROD OIL IN THE LAST 0.05 s OF THE SWING, wide checks already shut (WE off)')
C2.AX = (.45, .20)
for nm, k_, v, sg in (('level 0.25', 'level', .25, 1), ('level 0.275', 'level', .275, 1), ('up 0.10', 's', .10, 1), ('down 0.10', 's', .10, -1)):
    C2.AX = (.45, .20) if sg > 0 else (.20, .45); lev = k_ == 'level'; Np = 4 if lev else 8; W = []
    for i in C2.IDS:
        s = Swing(v, Np, tt=.53, S=1.1 if lev else 1., up=.42, shift=.32-(0 if lev else sg*C2.UPS), ax=C2.AX, tilt=0 if lev else math.radians(5)*sg, xhip=C2.FEET[i][0], slope=0 if lev else math.radians(20)*sg, n=6000)
        vk = np.gradient(s.Lk, s.dt); q = np.maximum(vk, 0)*AN['knee']*LPM; at = lambda b: float(np.interp(s.ta-b, s.t, q)); lag = []
        for b in (.05, .035, .02): m = (s.t > s.ta-b) & (s.t < s.ta-.002); lag.append(float(np.maximum(q[m]-46.55, 0).sum()*s.dt/LPM/AN['knee']*1e3))
        J = jac(np.array([s.r[int(s.ta/s.dt)-3]]), np.array([H0])); dn = 1/abs(float(num(Lknee, s.kn[int(s.ta/s.dt)-3]))*math.hypot(float(J[1][0][0]), float(J[1][1][0]))); W.append((at(.05), at(.035), at(.02), at(.01), *lag, dn))
    w = max(W, key=lambda x: x[5]); R['swing end '+nm] = w; pr(f"  {nm}: knee rod side gives off {w[0]:.0f} / {w[1]:.0f} / {w[2]:.0f} / {w[3]:.0f} l/min at 50 / 35 / 20 / 10 ms before contact, limiters pass 47. If the wide checks shut at once / after 15 ms / after 30 ms the knee is {w[4]:.1f} / {w[5]:.1f} / {w[6]:.1f} mm short at contact = {w[4]*w[7]:.0f} / {w[5]*w[7]:.0f} / {w[6]*w[7]:.0f} mm at the foot")
json.dump(R, open(pathlib.Path(__file__).with_name('repair3_own.json'), 'w'), indent=1, default=float)
