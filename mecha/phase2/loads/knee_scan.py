"""Knee linkage scan at the current loads: pressure and stroke over the W1 and W4 pose envelopes."""
import sys,math,json,numpy as np; sys.path.insert(0,'../common'); from machine import M; from legmodel import *
c=M(); l=c['leg_geometry']; o=json.load(open('loads.json')); fv=o['foot']['W1_walking_vertical_incl_1.3']; fl=o['foot']['W4_leg_lost_static_vertical']; R=o['foot']['pose_range']['reach_from_hip_m']; H=l['femur_joint_height_m']
def ev(a,b,g,bore):
    rr,d,s=[x.ravel() for x in np.meshgrid(np.linspace(*R,7),np.unique(np.r_[np.linspace(-.93,.93,25),-.68,.68]),[-1,0,1],indexing='ij')]; D=dict(which='knee',n=1,bore=bore,rod=BORES[bore],a=a,b=b,g=math.radians(g),sign=-1)
    th,kn,_,Tk=torques(l,rr,H+d,fv,s*KH*fv); m=abs(d)<=.681; _,_,_,T4=torques(l,rr[m],H+d[m],fl,s[m]*math.tan(math.radians(20))*fl)
    sw=torques(l,np.array([1.5,1.65,1.3]),np.array([1.05,1.05,1.05]),0,0); ph=np.r_[phi('knee',th,kn),phi('knee',*sw[:2])]+D['g']
    if ph.min()<.12 or ph.max()>3.0: return None
    L=np.sqrt(a*a+b*b-2*a*b*np.cos(ph)); return float(bar(D,th,kn,Tk).max()),float(bar(D,th[m],kn[m],T4).max()),float(L.min()),float(L.max())
r=[]
for bore in (220,):
    for a in np.arange(1.3,1.61,.05):
        for b in np.arange(.42,.62,.02):
            for g in range(-25,16,5):
                e=ev(a,b,g,bore)
                if e and e[0]<=305 and e[1]<=335: st=e[3]-e[2]+.02; r.append((round(e[2]-st,3),round(a,2),round(b,2),g,bore,[round(x,3) for x in e],round(st,2)))
r.sort(reverse=True); print('dead length (closed length minus stroke), base, lug, offset, bore, [W1 bar, W4 bar, Lmin, Lmax], stroke'); [print(x) for x in r[:8]]; print('now',ev(1.4,.45,-10,220))
