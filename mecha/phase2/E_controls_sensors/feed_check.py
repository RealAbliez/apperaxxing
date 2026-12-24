"""Package E: feed-force limiter, two-level trip and jammed feed spools at the delays this package guarantees. Uses package C's time simulation (C_mining_tool/limiter.py, read only) and
package B's jam speeds (feed.json). Limit: M2 behind the hitch and in the arm. Writes feed_results.json. About 50 s"""
import sys,json,time,pathlib,io,contextlib; import numpy as np; sys.dont_write_bytecode=True; t0=time.time(); HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'C_mining_tool'))
with contextlib.redirect_stdout(io.StringIO()): import limiter as L
C=json.load(open(HERE/'calc_results.json'))['feed_delay_ms']; FB=json.load(open(HERE.parent/'B_actuators_power/feed.json')); JAM=[v/1e3 for v in FB['jam_mm_s']]; BIG=FB['jam']['no small feed valve: big spool on 130 l/min (package C)'][0]/1e3
M2=L.M2/1e3; O={'package C defaults are not used':'trip, slow level and delay are set here','M2_kN':round(M2,1),'jam speeds, one two three spools, mm/s':FB['jam_mm_s'],'delays_ms':C}; 
def go(n,gaps=(.005,.02,.05),T_=.32,**k):
    rs=[L.run(T_=T_,**k),*[L.run(gap=h,T_=T_,**k) for h in gaps]]; h,a=[max(float(L.R(r[i]).max()) for r in rs) for i in (2,1)]; O[n]={'hitch_kN':round(h),'arm_kN':round(a),'within M2':bool(max(h,a)<=M2)}; print(f"{n:92s} hitch {h:4.0f} arm {a:4.0f} kN of {M2:.0f}  {'ok' if max(h,a)<=M2 else 'OVER'}",flush=True); return max(h,a)
G=.060; U=.050; SLOW=dict(slow=75e3,Tw=1.0)      # s: guaranteed stop of either channel alone (41 ms calculated); usual stop when both work. Slow level: mean push over 1 s (package C)
print('-- highest fast level, slow level 75 kN on a 1 s mean, feed 20 mm/s'); lv={}
for d_ in (G,.100):
    for t_ in (80,87,90,100): lv[d_,t_]=go(f'20 mm/s, fast level {t_} kN, stop {d_*1e3:.0f} ms',v=.020,delay=d_,trip=t_*1e3,**SLOW)
O['highest fast level within M2, kN']={f'{d_*1e3:.0f} ms':max([t_ for (e_,t_),x in lv.items() if e_==d_ and x<=M2],default=None) for d_ in (G,.100)}
F=87.; print(f'-- chosen: fast level {F:.0f} kN, stop {G*1e3:.0f} ms'); A=dict(trip=F*1e3,**SLOW)
go('chosen, pins 7 kN low and 72 ms',v=.020,delay=.072,trip=(F+7)*1e3,**SLOW); go('chosen, pins 7 kN low and 24 mm/s',v=.024,delay=G,trip=(F+7)*1e3,**SLOW); go('chosen, pins 3 kN low (checked before each cut) and 72 ms',v=.020,delay=.072,trip=(F+3)*1e3,**SLOW); go('chosen, pins read 7 kN low',v=.020,delay=G,trip=(F+7)*1e3,**SLOW); go('chosen, stop 20 % slower (72 ms)',v=.020,delay=.072,**A); go('chosen, feed 24 mm/s',v=.024,delay=G,**A); K0=L.K.copy(); L.K[:]=1.2*K0; go('chosen, oil and plates 20 % stiffer',v=.020,delay=G,**A); L.K[:]=K0; go('chosen, rock 300 MPa',v=.020,delay=G,ucs=300.,**A)
go('chosen, push already 70 kN when it happens',v=.020,delay=G,F0=70e3,**A)
print('-- jammed feed spools behind the six line caps, 200 MPa inclusion or void, arm reliefs act')
for i,v in enumerate(JAM):
    n=f'{i+1} spool{"s" if i else ""} jammed, {v*1e3:.0f} mm/s, '; go(n+'force limiter only, 60 ms',v=v,delay=G,fixed=True,**A); go(n+'spool check, stopped 46 ms after the jam',v=v,delay=.046,fixed=True,trip=0.)
# spools opened by a controller fault: they follow their command, so a position error never shows. The supervisor works out the drum speed from the three spool positions and trips at 24 mm/s.
# Spool full stroke 24 ms (ASSUMED, as the CMA valve). Full-speed time that gives the same drum travel: ramp to the trip, then 41 ms chain with the ramp still finishing
for i,v in enumerate(JAM[1:]):
    tt=24*.024/(v*1e3); T=tt+.041; x=v*(T-.012); de=x/v; go(f'{i+2} spools opened by a controller fault, {v*1e3:.0f} mm/s, speed from spool positions, {T*1e3:.0f} ms',v=v,delay=de,fixed=True,trip=0.)
go(f'big arm spool open, {BIG*1e3:.0f} mm/s (only if AV1 and AV2 stand open), force limiter 60 ms',v=BIG,delay=G,fixed=True,**A)
pk=json.load(open(HERE.parent/'C_mining_tool/swing_output_data.json'))['push_kN']; sw=(.15,.3,.4,.5); O['swing']={f'largest swing without a trip at {F:.0f} kN, pins {e_}':round(min(float(np.interp(F/x_,[pk[f'{r_} rpm, {q}'][0] for q in sw],sw)) for r_ in (65,55,45)),2) for e_,x_ in (('exact',1.),('7.8 % high',1.078))}; O['swing']['peak push at 30 % swing, kN, exact / 7.8 % high']=[pk['65 rpm, 0.3'][0],round(pk['65 rpm, 0.3'][0]*1.078,1)]; print(O['swing']); O['over_M2']=[k for k,v in O.items() if isinstance(v,dict) and v.get('within M2') is False]; json.dump(O,open(HERE/'feed_results.json','w'),indent=1); print('over M2:',O['over_M2']); print('time',round(time.time()-t0,1),'s')
