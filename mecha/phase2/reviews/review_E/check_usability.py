"""Review E: false stops, landings an hour, seat test, and what an inclinometer reads while the body is pushed. Own model."""
import json,sys,pathlib; from own_dyn import *; sys.argv=['x','none']; from check_sf02b import poses
O={}; rg=np.random.default_rng(7); W=MASS*G/1e3; z=lambda c: np.zeros((c['n'],3))
print('--- share of sudden foot drops (over 0.1 s) that trip SF02b, standing legs healthy, no computer fault')
for nm,kg in (('rock',200),('floor',48),('rubble',19)):
    CS=[c for c in poses('level',kg=kg,imb=rg) if not c['up'].startswith('landed')]
    for d in (.003,.005,.008,.010,.012,.015,.020,.030):
        k=0; n=250; why={}
        for _ in range(n):
            c=dict(CS[rg.integers(len(CS))]); m=c['n']; c['Nex']=c['Nex']-rg.normal(0,.025,m)*c['N0']-rg.normal(0,2,m)     # sensor gain 2.5 % and 2 kN noise, 1 sd
            r=run(c,z(c),'level',T=.6,filt=.015,drop=(rg.integers(m),d,.1,.1)); k+=r[0]>=0; why[int(r[1])]=why.get(int(r[1]),0)+1
        O[f'{nm}, {d*1e3:.0f} mm']=round(k/n,3); print(f'   {nm:7s} {d*1e3:4.0f} mm {k/n:.2f} causes {why}',flush=True)
print('--- landings and stops an hour, level gait'); cyc=1.1/.25+.76; land=8/cyc*3600; O['landings_per_hour']=round(land); print('   feet landed an hour',round(land))
for med,sf in ((.002,2.),(.003,2.),(.005,2.)):
    x=med*np.exp(rg.normal(0,math.log(sf),400000)); p=np.interp(x,[0]+[q*1e-3 for q in (3,5,8,10,12,15,20,30)],[0]+[O[f'rubble, {q} mm'] for q in (3,5,8,10,12,15,20,30)])
    for share in (.01,.05): O[f'stops/h if {share*100:.0f} % of landings later settle suddenly, median {med*1e3:.0f} mm']=v=round(float(p.mean())*share*land,1); print('   ',share,'of landings settle suddenly later, median',med*1e3,'mm, factor',sf,'->',v,'stops an hour')
print('--- seat test. Foot pushed by the hip at 170 l/min; soil: plastic give (random) plus elastic 19 MN/m; oil and steel; fixed times as package E')
for med in (.006,.012,.020,.030):
    n=20000; gv=med*np.exp(rg.normal(0,math.log(2),n)); N=1.1*rg.uniform(85,127,n)*1e3; vf=170/6e4/(2*AbH)*rg.uniform(2.1,3.2,n)      # foot speed for a hip speed of 50 mm/s: lever 2.1-3.2 over the reach used
    t=rg.normal(.07,.01,n)+(gv+N/19e6+N/22e6)/vf+rg.normal(.055,.007,n)+.05+.07; ok=gv<=.05; o=dict(median=round(float(np.median(t[ok])),2),p95=round(float(np.quantile(t[ok],.95)),2),over_053=round(float((t[ok]>.53).mean()),3),refused=round(float((~ok).mean()),4),waits_per_h=round(float((t[ok]>.53).mean())*land),refusals_per_h=round(float((~ok).mean())*land)); O[f'seat test, median give {med*1e3:.0f} mm']=o; print('   median give',med*1e3,'mm',o)
rf=O['seat test, median give 12 mm']['refused']; pp=1-(1-rf)**2; ph=cyc/4
for fix in (5,10,20): v=.25*ph/(ph+pp*fix); O[f'level speed on rubble if each refused foothold costs {fix} s']=round(v,3); print('   speed if each refused foothold costs',fix,'s:',round(v,3),'m/s')
print('--- what a gravity inclinometer shows when the body is accelerated sideways'); 
for a in (.02,.05): O[f'false tilt at {a} g, deg']=round(math.degrees(math.atan(a)),1); O[f'false tilt rate at {a} g and 0.5 Hz, deg/s']=round(math.degrees(math.atan(a))*2*math.pi*.5,1)
print({k:v for k,v in O.items() if 'false' in k}); json.dump(O,open(pathlib.Path(__file__).with_name('usability_own.json'),'w'),indent=1)
