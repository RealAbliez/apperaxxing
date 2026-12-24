"""Hip linkage scan at the current loads.json: W1 and W4 pressure and fit over the pose envelope."""
import sys,math,json,numpy as np; sys.path.insert(0,'../common'); from machine import M; from legmodel import *
c=M(); l=c['leg_geometry']; o=json.load(open('loads.json')); fv=o['foot']['W1_walking_vertical_incl_1.3']; fl=o['foot']['W4_leg_lost_static_vertical']; le=math.tan(math.radians(o['foot']['W4_W5_lean_deg'])); R=o['foot']['pose_range']['reach_from_hip_m']; H=l['femur_joint_height_m']
def ev(a,b,g,bore=190):
    rr,d,s=[x.ravel() for x in np.meshgrid(np.linspace(*R,7),np.unique(np.r_[np.linspace(-.93,.93,25),-.68,.68]),[-1,0,1],indexing='ij')]; D=dict(which='hip',n=2,bore=bore,rod=BORES[bore],a=a,b=b,g=math.radians(g),sign=1)
    th,kn,T,_=torques(l,rr,H+d,fv,s*KH*fv); m=abs(d)<=.681; _,_,T4,_=torques(l,rr[m],H+d[m],fl,s[m]*le*fl)
    sw=torques(l,np.array([1.5,1.65,1.3]),np.array([1.05]*3),0,0); ph=np.r_[phi('hip',th,kn),phi('hip',*sw[:2])]+D['g']
    if ph.min()<.12 or ph.max()>3.0: return None
    L=np.sqrt(a*a+b*b-2*a*b*np.cos(ph)); return float(bar(D,th,kn,T).max()),float(bar(D,th[m],kn[m],T4).max()),float(L.min()),float(L.max())
print('now',np.round(ev(.55,1.5,-25),3)); r=[]
for a in (.55,.575,.6,.625):
    for b in (1.45,1.5,1.55,1.6):
        for g in (-30,-25,-20):
            e=ev(a,b,g)
            if e and e[1]<=325: st=math.ceil((e[3]-e[2]+.02)*100)/100; r.append((a,b,g,[round(x,3) for x in e],st,'dead',round(e[2]-.01-st,3)))
for x in sorted(r,key=lambda x:-x[-1])[:10]: print(x)
