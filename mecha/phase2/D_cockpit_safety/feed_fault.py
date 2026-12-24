"""Jammed arm feed spools: push behind the hitch for the line caps of package B (25 mm/s) and those package C asks for (30 mm/s), with the settings of package E (fast level 80 kN, slow level 75 kN on 1 s,
stop 60 ms; spool check 46 ms). Uses package C's time model C_mining_tool/limiter.py, read only. Limit 141 kN (M2). Then the rate of one, two and three jams. Writes feed_fault.json. About 30 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,io,contextlib,pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'C_mining_tool'))
with contextlib.redirect_stdout(io.StringIO()): import limiter as L
def go(n,**k):
    x=max(float(L.R(r[i]).max()) for r in [L.run(T_=.32,**k)]+[L.run(gap=g,T_=.32,**k) for g in (.005,.02,.05)] for i in (1,2)); O[n]=round(x); print(f'  {n}: {x:.0f} kN',flush=True)
O={}; A=dict(delay=.060,trip=80e3,slow=75e3,Tw=1.0)
go('1 jam, 25 mm/s, force limiter only',v=.025,fixed=True,**A)
for v in (25,30): go(f'1 jam, {v} mm/s, force limiter only, 81 ms (second channel on the arm holding valves)',v=v/1e3,fixed=True,**{**A,'delay':.081})
for n,v in ((1,30.),(2,59.),(3,80.)):
    go(f'{n} jammed fully open, caps for 30 mm/s ({v:.0f} mm/s), force limiter only',v=v/1e3,fixed=True,**A); go(f'{n} jammed fully open, caps for 30 mm/s ({v:.0f} mm/s), spool check 46 ms',v=v/1e3,delay=.046,fixed=True,trip=0.)
go('1 jam at 30 mm/s, spool check and force limiter both fail, stop after 1 s',v=.030,delay=1.0,fixed=True,**{k:v for k,v in A.items() if k!='delay'})
lam=1/(150*8760.); hc=3000.; T=1/40.       # one spool jams per hour (150-year valve class, ASSUMED); cutting hours; time between spool checks, 40 passes an hour (package C)
for b in (.02,.10):
    r=dict(one=3*lam,two_independent=3*lam*lam*T,shared=b*lam); O[f'rates, shared cause {b}']=r; print(f'  jams per hour: any one {r["one"]:.1e}; two independent between checks {r["two_independent"]:.1e}; shared cause at {b*100:.0f} % {r["shared"]:.1e}, or {r["shared"]*hc:.1e} in {hc:.0f} h')
O['one jam in cutting life']=3*lam*hc; print(f'  chance of one jam in {hc:.0f} h: {3*lam*hc*100:.1f} %')
json.dump(O,open(H/'feed_fault.json','w'),indent=1)
