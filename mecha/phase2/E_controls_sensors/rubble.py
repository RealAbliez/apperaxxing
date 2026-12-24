"""Package E: walking on rubble (R07, review E M5). About 40 s. Writes rubble_results.json. No soil has been measured: every ground figure is ASSUMED.
1 landing time and refused footholds for each press-down flow, foot speeds from the real leg geometry of every landing; 2 mean level speed when a phase ends as soon as both new feet are proved; 3 false stops."""
import json; from fault_model import *
O={}; rg=np.random.default_rng(8)
def pv(n,x): O[n]=x; print(f'{n}: {x}',flush=True)
def lever(kind):
    """foot speed per hip cylinder speed, straight down, of every landing leg"""
    o=[]; ps=poses(kind)
    for c in ps:
        for j in np.where(c['la']>0)[0]: o.append((abs(c['J'][j][:,0]@c['U']),c['Nex'][j]))
    return np.array(o)
LVR={k:lever(k) for k in ('level','slope')}
def land(kind,q,med,n=60000,limit=.05,again=False):
    """s from touchdown until the next leg may lift, soil give median `med` (factor 2 at 1 sd): prefill valve 0.07, press to 1.1 x the coming load through soil give, ground 19 MN/m, steel and oil 22 MN/m, valves shut 0.055, hold 0.05, decision 0.07 (package B: 0.05 + 0.07).
    limit: give above which the foothold is refused. again: a foot that sank more than `limit` is pressed again (0.12 s each) until the last press gives less than 8 mm; soil that gave x gives 0.15 x more, ASSUMED. Refused above 0.10 m, inside the 0.15 m of leg travel kept for rough ground"""
    L=LVR[kind][rg.integers(len(LVR[kind]),size=n)]; v=q*LM/A_H*L[:,0]; N=1.1*L[:,1]*1e3; g=med*np.exp(rg.normal(0,math.log(2),n)); t=rg.normal(.07,.01,n)+(g+N/19e6+N/22e6)/v+rg.normal(.055,.007,n)+.05+.07
    if again:
        ok=g<=.10; x=g.copy(); tot=g.copy()
        for _ in range(3): d=(x>.008)&(g>limit); x=np.where(d,.15*x,x); tot=tot+np.where(d,x,0.); t=t+np.where(d,.12+x/v,0.)
    else: ok=g<=limit
    return t,ok
def speed(t,ok,fix,vmax=.26,n=60000,wait=True,S=G.STRL,sw=.76):
    """level gait, pairs: phase = swing + transfer; transfer lasts until both feet are proved, never shorter than vmax allows; a refused foothold costs `fix` s and another landing"""
    m=len(t); tmin=((S/vmax+sw)/4)-sw; T=np.zeros(n)
    for k in range(2):
        i=rg.integers(m,size=n); x=t[i].copy(); bad=~ok[i]
        while bad.any(): j=rg.integers(m,size=n); x[bad]+=fix+t[j][bad]; bad=bad&~ok[j]
        T=np.maximum(T,x)
    ph=sw+np.maximum(T,tmin); return round(float(S/(4*ph.mean()-sw)),3)
def drops(kind,kg,trip,d,n=400):
    """share of sudden foot drops (d m in 0.1 s) of a sound machine that stop it, by what"""
    CS=DC[kind,kg]; k=np.zeros(9)
    for _ in range(n):
        c=dict(CS[rg.integers(len(CS))]); m=c['n']; c['Nex']=c['Nex']-rg.normal(0,.025,m)*c['N0']-rg.normal(0,2,m); j=int(rg.integers(m)); X=np.zeros((m,6)); X[j,3:]=np.linalg.solve(c['J'][j],[0,0,-d/.1]); X[j,3:]*=-1; X[j,3:]=np.linalg.solve(c['J'][j],[0,0,d/.1])
        md=np.zeros((m,3)); md[j]=3; r=run(c,md,kind,X=X,Y=np.zeros((m,3)),osc=.1,trip=trip,T=.8,seen=np.c_[np.zeros(m),np.ones(m)]); k[int(r[1])]+=1
    return dict(stops=round(1-k[0]/n,3),by={x:int(k[i]) for i,x in enumerate(('','leg','load','lean','','path','height','','sum')) if k[i] and i})
if __name__=='__main__':
    t0=time.time(); cyc=G.STRL/.25+.76; fph=round(8/cyc*3600); pv('feet landed an hour, level',fph)
    pv('foot speed per hip cylinder speed, level: 5 %, median, 95 %',[round(float(x),2) for x in np.quantile(LVR['level'][:,0],(.05,.5,.95))])
    for med in (.006,.012,.020):
        for nm,q,ag in (('as filed, 170 l/min',170,False),('second press, 170 l/min',170,True),('second press, 230 l/min',230,True)):
            t,ok=land('level',q,med,again=ag); r=dict(median_s=round(float(np.median(t[ok])),2),p95_s=round(float(np.quantile(t[ok],.95)),2),within_053=round(float((t[ok]<=.53).mean()),3),refused_per_hour=round(float((~ok).mean())*fph,1),late_per_hour=round(float((t[ok]>.53).mean())*fph),speed_m_s={f'refused foothold costs {f_} s':speed(t,ok,f_) for f_ in (3,10)}); pv(f'level, median give {med*1e3:.0f} mm, {nm}',r)
        for q in (170,110):
            t,ok=land('slope',q,med,again=True); ph=.82+np.where(ok,t,t+6.); pv(f'25 deg, median give {med*1e3:.0f} mm, second press, {q} l/min',dict(median_s=round(float(np.median(t[ok])),2),p95_s=round(float(np.quantile(t[ok],.95)),2),within_053=round(float((t[ok]<=.53).mean()),3),speed_m_s=round(float(1.0/(8*np.maximum(ph,(1.0/.11+.82)/8).mean()-.82)),3)))
    DC={(k,g_):[c for c in poses(k,kg=g_,az=[0,90,180,270]) if not c['la'].any()] for k,g_ in (('level','floor'),('level','rubble'),('slope','rubble'))}
    from sf02b import NEW,WIDE,OLD
    for (k,g_) in DC:
        for nm,tr in (('old',OLD(k)),('narrow',NEW),('wide',WIDE)):
            for d in (.003,.005,.010,.015,.020,.030): pv(f'drop {d*1e3:.0f} mm, {k}, {g_}, {nm} trip',drops(k,g_,tr,d))
    x=[3,5,10,15,20,30]
    for nm in ('old','narrow','wide'):
        s=[O[f'drop {q} mm, level, rubble, {nm} trip']['stops'] for q in x]; o={}
        for sh in (.01,.05): z=3.*np.exp(rg.normal(0,math.log(2),300000)); o[f'{sh*100:.0f} % of landings settle later, median 3 mm']=round(float(np.interp(z,[0]+x,[0]+s).mean()*sh*fph),2)
        pv(f'false stops an hour, level, rubble, {nm} trip',o)
    s=[O[f'drop {q} mm, slope, rubble, narrow trip']['stops'] for q in x]; fs_=round(8*3600/(1/.11+.82)); o={'feet landed an hour':fs_}
    for sh in (.01,.05): z=3.*np.exp(rg.normal(0,math.log(2),300000)); o[f'{sh*100:.0f} % of landings settle later, median 3 mm']=round(float(np.interp(z,[0]+x,[0]+s).mean()*sh*fs_),2)
    pv('false stops an hour, 25 deg, rubble, narrow trip',o)
    json.dump(O,open(HERE/'rubble_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
