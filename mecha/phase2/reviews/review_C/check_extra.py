"""Follow-up checks: level gait with no body offset, prefill spill, CMA200 rated per section, accumulator flow, tilt return pressure, E's 25 deg timing. Writes extra_own.json"""
import json; from own_core import *; import check_gait as G; from contextlib import redirect_stdout
R = {}; pr = print
pr('LEVEL GAIT AGAINST FOOT OFFSET (P2 limit %.0f l/min)' % G.PUMP)
for sh in (0., .16, .32, .55):
    x = G.gait('level', .25, shift=sh); L = [(float(max((s.Lh[~s.sw][j:].max()-s.Lh[~s.sw][j]) for j in range(0, (~s.sw).sum(), 20)))) for s, a in x['A'].values()]
    s0 = x['A']['L1'][0]; dst = sum((s.Lh[~s.sw][0]-s.Lh[~s.sw][-1])*AN['hip']*1e3 for s, a in x['A'].values())/x['Tc']*60
    pr(f"  offset {sh}: rod sides mean {x['mean']:.0f} (+5 % {1.05*x['mean']:.0f}), peak {x['peak']:.0f}; net make-up {x['makeup']:.0f} l/min, plus {dst:.0f} if hip rod 2 also refills from the prefill rail in stance; hip lengthens {max(L)*1e3:.1f} mm in stance"); R[f'shift {sh}'] = [x['mean'], x['makeup'], dst, max(L)*1e3]
pr('SWING ACCUMULATOR AC2: peak flow it must give, against 240 US gpm = 908 l/min in the HYDAC catalogue for the 32 l SB330')
for v, sh in ((.25, .32), (.2625, .32), (.265, .32), (.25, .55), (.265, .55)):
    x = G.gait('level', v, shift=sh); pr(f"  {v} m/s, offset {sh}: {x['peak']-min(1.05*x['mean'], G.PUMP):.0f} l/min"); R[f'ac2 {v} {sh}'] = x['peak']-min(1.05*x['mean'], G.PUMP)
pr('PREFILL CORNER ACCUMULATOR AC3, 50 l: largest flow of one leg'); 
for nm, k, v, sg in (('level', 'level', .25, 1), ('down', 's', .1, -1)):
    x = G.gait(k, v, sg); f = max(np.abs(a['fill']).max() for s, a in x['A'].values()); inn = max(float(np.clip(-a['fill'], 0, None).sum()*s.dt/60) for s, a in x['A'].values()); out = max(float(np.clip(a['fill'], 0, None).sum()*s.dt/60) for s, a in x['A'].values()); room = 50*(10/15)**(1/1.3)-50*(10/17)**(1/1.3)
    pr(f"  {nm}: {f:.0f} l/min; leg pushes {inn:.1f} l into the rail while it rises, room between 14 and 16 bar {room:.1f} l -> about {max(0, inn-room):.1f} l goes over RV6 at each step and must be made up too; then it draws {out:.1f} l"); R['ac3 '+nm] = [float(f), inn, out, room]
pr('CMA200 AT 200 l/min PER SECTION: hip rod counts as 1.5 and knee rod as 2.5 spools')
_a = G.analyse; G.analyse = lambda s, **k: _a(s, spools=(1.5, 2.5, 1))
for nm, k, vs, sg in (('level', 'level', (.25, .2525, .265), 1), ('up', 's', (.10, .11), 1), ('down', 's', (.10, .11, .1175), -1)):
    for v in vs: x = G.gait(k, v, sg); pr(f"  {nm} {v}: needs {x['need']:.0f} bar, lowering spare {x['spare']:.1f} bar, yaw spool {x['pk']['yaw']:.0f}, knee per spool {x['pk']['knee']/2.5:.0f}, hip {x['pk']['hip']/1.5:.0f} l/min"); R[f'sec {nm} {v}'] = [x['need'], x['spare']]
G.analyse = _a
for v in (.10, .11): ta = (1/v-8*.44)/7; pr(f"25 deg at {v} m/s: swing time left {ta:.3f} s")
json.dump(R, open(pathlib.Path(__file__).with_name('extra_own.json'), 'w'), indent=1, default=float)
