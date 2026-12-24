"""Package C: can one fixed flow device in the arm supply hold the cutting feed at 20 mm/s (decision D-21)? Oil the arm needs to move the drum straight down at 20 mm/s, over the face, and the
tool speed if one spool jams open and takes all the oil the device passes. Writes feed_flow_data.json. Run: python feed_flow.py (about 10 s)"""
import io,json,math,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import calc as K, production as PR
A=K.A; O={}; Ap={j:(A.area(g['bore'])*g['n'],(A.area(g['bore'])-A.area(g['rod']))*g['n']) for j,g,_ in K.J3}; pp=lambda x:np.array([-x[1],x[0]]); ZS=np.array([6.,5.75,5.5,5,4.5,4,3.5,3,2.5,2,1.5,1.25,1,.8,.6,.425])
def need(q,d,v=.020):
    p=A.pts(q); a=A.arms(q); e=v*np.array([math.cos(math.radians(d)),math.sin(math.radians(d))]); w1,w2=np.linalg.solve(np.column_stack([pp(p['E']-p['S']),pp(p['W']-p['E'])]),e); s=(a['lift'][1]*w1,a['stick'][1]*(w2-w1),-a['tilt'][1]*w2)     # tool pitch held
    return sum(abs(c)*Ap[j][0 if c>0 else 1] for c,j in zip(s,Ap))*6e4
def jam(q):      # drum speed, mm/s, per l/min into one cylinder alone, the others held
    p=A.pts(q); a=A.arms(q); return max(np.hypot(*(p['D']-p[J]))/abs(a[j][1])/min(Ap[j])/6e4*1e3 for j,J in (('lift','S'),('stick','E'),('tilt','W')))
QS={(x,z):A.pose(max(x,4.62) if z>5.5 else x,z)[0] for x in (4.6,4.9,5.2) for z in ZS}; N={k:need(q,-90) for k,q in QS.items()}; J=max(jam(q) for q in QS.values())
print(f"oil for 20 mm/s straight down: {min(N.values()):.0f} to {max(N.values()):.0f} l/min over the face; one spool jammed open moves the drum up to {J:.1f} mm/s per l/min"); O['oil_l_min']=[round(min(N.values())),round(max(N.values()))]; O['jam_mm_s_per_l_min']=round(J,2); O['cases']={}
for Q in (24/J,20.,40.,80.,130.,max(N.values())):
    r={}
    for u in PR.TG:
        r[u]=[]
        for R_ in PR.R[u]:
            v=min(R_,PR.Rc)/PR.Rc*20; t0=t1=0
            for x in (4.6,4.9,5.2):
                n=np.array([N[x,z] for z in ZS]); w=np.minimum(v,20*Q/n); t1+=float(np.sum(-np.diff(ZS)*(1/w[1:]+1/w[:-1])/2)); t0+=(ZS[0]-ZS[-1])/v
            r[u].append(round(min(R_,PR.Rc)*t0/t1,1))
    print(f"  device passing {Q:5.1f} l/min: jammed spool gives up to {J*Q:4.0f} mm/s; net cutting rate "+' | '.join(f"{u} MPa {a}-{b}" for u,(a,b) in r.items())); O['cases'][f'{Q:.0f}']=dict(jam_mm_s=round(J*Q),net_rate=r)
json.dump(O,open(A.HERE/'feed_flow_data.json','w'),indent=1)
