"""Trial only: room for the crew around the cab in its new place (x -0.65 to 1.10, y 0.45 to 1.85, z 2.55 to 4.30) with roll frame V5 (V6 has the same axes) and the legs in every yaw to 35 deg (package C's leg capsules, coarser than package I's 0.16 m to the cab), escape times by the filed step times (../calc.py section 11, all A), and seat vibration by ../vibration.py with the seat moved. Run: python access_trial.py. Writes access_trial.json. 20 s"""
import json,math,io,contextlib,numpy as np
from view_trial import GEO,H
A=GEO.A; box=lambda lo,hi,n=9:np.stack(np.meshgrid(*[np.linspace(a,b,n) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3); RIGHT=[c for c in GEO.LEG35 if max(c[0][1],c[1][1])<0]     # the left side is the mirror image
Z={'cab':((-.65,.45,2.55),(1.10,1.85,4.30)),'rear door: person behind the cab, 0.55 m deep, 1.9 m tall':((-1.20,.60,2.45),(-.65,1.30,4.35)),
 'left side door: person on step and ladder, 0.65 m deep':((-.60,1.87,0.),(.05,2.52,4.35)),'right side door: person crossing the torso tower, z 3.08':((-.60,-.30,3.08),(.00,.43,4.98)),'then on the low box and right walkway':((-.60,-1.72,2.45),(.00,-.32,4.35)),'right ladder, 0.75 m deep':((-.65,-2.47,0.),(.10,-1.72,4.03))}
O={}
for n,(lo,hi) in Z.items():
    p=box(lo,hi); t=min((float((A.dseg(p,a,b)-r/1.2).min()),k) for a,b,r,k in GEO.TB['V5']); q=p*[1,-1,1] if p[:,1].mean()>0 else p; l=min(float((A.dseg(q,c[0],c[1])-c[2]).min()) for c in RIGHT); O[n]=dict(gap_to_roll_frame=round(t[0],2),tube=t[1],gap_to_legs_any_yaw=round(l,2)); print(n,O[n])
for n,v in {'left side door, step, ladder':[2,2,2,4,3,2.4/.35],'right side door, over the torso, right ladder':[2,2,2,6,4+2.0,2.13/.35],'roof hatch and line':[2,2,2,7,4,4.3/.8]}.items(): t=sum(v); O['time, s: '+n]=[round(t*k,1) for k in (1,1.2,1.5)]; print(n,O['time, s: '+n],'base / +20 % / +50 %, limit 30')
import vibration as B; cs=[(k,v,0) for k in (.7e6,1.06e6,1.5e6,2e6,3e6) for v in (5e6,10e6,14.8e6)]+[(k,v,1) for k in (1.5e6,3e6,6e6) for v in (5e6,10e6,14.8e6)]
for nm,sip in (('today',[.80,1.15,3.57]),('trial',[.15,1.15,3.07])):
    B.SIP=np.array(sip); r={}
    for m_,mix in B.MIX.items():
        for sw in (.25,.5): w=max(B.cut(sw,mix,65,*x) for x in cs); r[f'{m_}, {sw}']=[round(w,2),round(B.hours(w),1)]
    O['vibration '+nm+': m/s2 worst, cutting hours allowed']=r; print(nm,r)
json.dump(O,open(H/'access_trial.json','w'),indent=1)
