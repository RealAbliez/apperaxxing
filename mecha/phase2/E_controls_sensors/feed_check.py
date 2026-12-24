"""Package E: feed-force limiter at the delay this package guarantees. Uses package C's time simulation (C_mining_tool/limiter.py, read only: arm, oil, cutter and body
masses, chain force, hard inclusion and voids of 5-200 mm). Finds the highest feed that keeps the hitch and arm within M2. Writes feed_results.json. About 20 s"""
import sys,json,time,pathlib; sys.dont_write_bytecode=True; t0=time.time(); HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'C_mining_tool'))
import limiter as L
M2=L.M2/1e3; O={'M2_kN':round(M2,1),'trip push kN':75}
def go(n,**k):
    rs=[L.run(**k),*[L.run(gap=h,T_=.35,**k) for h in (.005,.01,.02,.05,.2)]]; h,a=[max(float(L.R(r[i]).max()) for r in rs) for i in (2,1)]; O[n]={'hitch_kN':round(h),'arm_kN':round(a),'within M2':bool(max(h,a)<=M2)}; print(f"{n:60s} hitch {h:4.0f} arm {a:4.0f} kN of {M2:.0f}  {'ok' if max(h,a)<=M2 else 'OVER'}"); return max(h,a)
for v in (.020,.024,.028,.032): go(f'{v*1e3:.0f} mm/s, 100 ms',v=v,delay=.100)
for v in (.020,.024):
    go(f'{v*1e3:.0f} mm/s, 120 ms (delay 20 % longer)',v=v,delay=.120); K0=L.K.copy(); L.K[:]=1.2*K0; go(f'{v*1e3:.0f} mm/s, 100 ms, oil and plates 20 % stiffer',v=v,delay=.100); L.K[:]=K0
go('20 mm/s, 100 ms, far side and inclusion 300 MPa',v=.020,delay=.100,ucs=300.); go('110 mm/s (130 l/min, valve jammed open), 100 ms',v=.110,delay=.100)
json.dump(O,open(HERE/'feed_results.json','w'),indent=1); print('time',round(time.time()-t0,1),'s')
