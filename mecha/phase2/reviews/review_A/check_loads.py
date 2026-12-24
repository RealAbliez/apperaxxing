"""Review A check 1: mass, margins, W1 W4 W5, torques, cylinders. Own code."""
from own_core import *; import json,time; t0=time.time(); R={}; say=lambda k,v:(R.__setitem__(k,v),print(k,':',v))
Mw,Gw=mass('walk'); Mm,Gm=mass('mine'); W=Mw*g0/1e3; say('mass kg, base, weight',(round(Mw),round(Mw/GROW),round(W,1))); say('com walk / mine',([round(float(x),3) for x in Gw],[round(float(x),3) for x in Gm]))
SH=.55; ACC=.05; WAVE='L4 L3 L2 L1 R4 R3 R2 R1'.split(); th=math.radians(25)
def pose(ph,fr,az,lean,sway,order=WAVE,stride=1.0,n=8,slope=th):
    """feet on a plane slope; in-plane coordinates x (heading), y. az = uphill direction in the plane from heading. returns stance feet and G in gravity axes, ids"""
    u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az)),0.]); nrm=np.array([0,0,1.]); up=nrm*math.cos(slope)+u*math.sin(slope)           # gravity-up seen in slope axes
    e1=u*math.cos(slope)-nrm*math.sin(slope); e2=np.cross(up,e1); T=np.stack([e1,e2,up])          # slope axes -> gravity axes (e1 = horizontal uphill)
    F=[];ids=[]
    for i,l in enumerate(ID):
        k=order.index(l); s=((ph-k-1)%n)+fr
        if k==ph: continue
        F.append([FEET[i,0]+stride*(.5-s/(n-1))+SH,FEET[i,1],0]); ids.append(i)
    ref=np.array([FEET[:,0].mean()+SH,0,0]); g=Gw-ref; lev=slope-lean; ax=np.cross(u,nrm)          # body levelled about its reference point: body up turns from the slope normal toward gravity-up
    c,s=math.cos(lev),math.sin(lev); bz=nrm*c+u*s; bu=u*c-nrm*s; v=np.cross(nrm,u); Gs=ref+bz*g[2]+bu*(g@u)+v*(g@v)+sway*u; return (np.array(F)@T.T),T@Gs,ids
def scan(lean,sway,slope=th,daz=5,loads=True,err=0.,order=WAVE,sgn=1):
    m=l=9.;f1=fl=flb=0;wc=None
    for ph in range(8):
        for fr in (0,.25,.5,.75,1):
            for az in range(0,360,daz):
                F,G,ids=pose(ph,fr,az,lean,sway,order,sgn*1.0,slope=slope); k=static_margin(F,G,ACC)-err; m=min(m,k)
                if loads and fr in (0,.5,1) and az%15==0: f1=max(f1,springs(F,G[:2]-np.array([ACC*(G[2]-F[:,2].mean()),0]),W).max())
                for j in range(len(ids)):
                    f=np.delete(F,j,0); k=static_margin(f,G,ACC)-err
                    if k<l: l=k; wc=(ph,fr,az,ID[ids[j]])
                    if loads and k>0 and fr in (0,1) and az%15==0:
                        q=G[:2]-np.array([ACC*(G[2]-F[:,2].mean()),0]); fl=max(fl,springs(f,q,W).max()); b=best_split(f,q,W); flb=max(flb,b)
    return dict(margin=round(m,3),lost=round(l,3),lost_case=wc,W1=round(1.3*f1,1),leg_lost_equal_springs=round(fl,1),leg_lost_best_split=round(flb,1))
say('level',scan(0,0,slope=0.,daz=15)); say('25 deg slope, 20 deg lean, 0.12 uphill',scan(math.radians(20),.12)); say('25 deg slope, 22 deg lean, 0.12 uphill',scan(math.radians(22),.12)); say('25 deg slope, 22 deg lean, 0.10 uphill, astern',scan(math.radians(22),.10,order=WAVE[::-1],sgn=-1))
# leg envelope: fine grid
def env(rr,zz,N,h,yawload=None):
    o=dict(hip=[0,None],knee=[0,None],Th=0,Tk=0,Fh=[0,0],Fk=[0,0],Lh=[9,0],Lk=[9,0],pin=0,kpin=0,fem=[99,-99],king=0)
    for r in np.linspace(*rr,26):
        for z in np.linspace(*zz,63):
            for s in (-1,0,1):
                x=leg(r,z,N,s*h*N)
                if x is None: o['hip'][1]='out of reach'; continue
                for k,p in (('hip','ph'),('knee','pk')):
                    if x[p]>o[k][0]: o[k]=[x[p],(round(r,2),round(z,2),s)]
                o['Th']=max(o['Th'],abs(x['Th'])); o['Tk']=max(o['Tk'],abs(x['Tk'])); o['king']=max(o['king'],N*(r+LG['coxa_m'])+s*h*N*z)
                for k in ('Fh','Fk'): o[k]=[max(o[k][0],x[k]),min(o[k][1],x[k])]
                for k in ('Lh','Lk'): o[k]=[min(o[k][0],x[k]),max(o[k][1],x[k])]
                o['fem']=[min(o['fem'][0],x['th']),max(o['fem'][1],x['th'])]
    return {k:([round(float(y),3) if not isinstance(y,(tuple,str,type(None))) else y for y in v] if isinstance(v,list) else round(float(v),1)) for k,v in o.items()}
say('W1 258.6 kN, reach 1.38-1.88, depth 0.77-2.63',env((1.38,1.88),(.77,2.63),258.6,.47)); t22=math.tan(math.radians(22))
say('W4 379.6 kN, their depth range +/-0.68',env((1.38,1.88),(1.02,2.38),379.6,t22)); say('W4, the full W1 depth range (step included)',env((1.38,1.88),(.77,2.63),379.6,t22)); say('W4, all released reach 1.07-2.03, their depth',env((1.07,2.03),(1.02,2.38),379.6,t22))
say('W1, released reach 1.07-2.03',env((1.07,2.03),(.77,2.63),258.6,.47))
for nm,N,h,r in (('W1',258.6,.47,1.88),('W4',379.6,t22,1.88),('W4 at nominal reach',379.6,t22,1.5),('W5',362.,t22,1.88)): T=N*h*(r+.45); say('yaw torque kNm and bar, '+nm,(round(T),round(yaw_bar(T)),'with 0.30 m arm at 35 deg yaw',round(yaw_bar(T,.30))))
# W5: one stance foot not bearing while another swings, equal springs, 22 deg lean
json.dump(R,open(pathlib.Path(__file__).parent/'check_loads.json','w'),indent=1,default=str); print('time',round(time.time()-t0,1))
