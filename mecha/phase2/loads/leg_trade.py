"""Leg proportions trade. Must hold, at 320 bar: levelling (+/-5 deg) + 0.15 m rough ground + half a 0.5 m step (body height centred on the step),
with the 1.3 dynamic factor and 0.47 horizontal load. At 350 bar: lost-leg static load over levelling + rough ground. Also 0.65 m foot lift."""
import sys,pathlib,math,itertools,numpy as np; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'common'))
from legmodel import *; from machine import M
def sized(l,fv,fl,reach,lev=.53,rough=.15,step=.25,ar=np.arange(.40,1.41,.05)):
    H=l['femur_joint_height_m']; R=l['nominal_reach_m']; dz=lev+rough+step
    r,d,s=[x.ravel() for x in np.meshgrid(np.linspace(reach[0],reach[1],5),np.linspace(-dz,dz,13),[-1,0,1],indexing='ij')]
    A=torques(l,r,H+d,fv,s*KH*fv); rl,d2=[x.ravel() for x in np.meshgrid(np.linspace(reach[0],reach[1],5),np.linspace(-lev-rough,lev+rough,9),indexing='ij')]
    hl=np.tan(math.radians(20))*fl; B=[torques(l,rl,H+d2,fl,q*hl) for q in (-1,0,1)]
    fr=torques(l,np.array([R,R+.15,R-.2,1.0]),np.array([H-.65,H-.65,H-.65,.6]),0,0)
    if any(np.isnan(x[0]).any() for x in [A,fr]+B): return None
    B=[np.concatenate(x) for x in zip(*B)]
    hip=linkage('hip',2,[(A[0],A[1],A[2],P_DES),(B[0],B[1],B[2],P_REL)],fr[:2],ar,ar); knee=linkage('knee',1,[(A[0],A[1],A[3],P_DES),(B[0],B[1],B[3],P_REL)],fr[:2],ar,np.arange(.25,.86,.05),(-1,1))
    if not hip or not knee: return None
    Ty=KH*fv*(reach[1]+l['coxa_m']); yaw=yaw_size(Ty); mh,mk=[],[]
    for rr in reach:
        for d in np.linspace(-dz,dz,5):
            for an in np.radians(np.arange(0,181,15)):
                th,_,T1,T2=torques(l,rr,H+d,fv,KH*fv*math.cos(an)); q=KH*fv*math.sin(an); mh.append((abs(float(T1)),q*rr)); mk.append((abs(float(T2)),q*math.hypot(rr-l['femur_m']*math.cos(th),H+d+l['femur_m']*math.sin(th))))
    fe,ti=box(mh,.60,.50),box(mk,.50,.46)
    if not fe or not ti: return None
    m={'femur':UPL*l['femur_m']*fe[0],'tibia':UPL*.8*l['tibia_m']*ti[0],'coxa':UPL*(l['coxa_m']+.75)*fe[0]+130,'hip_cyl':hip['kg'],'knee_cyl':knee['kg'],'yaw_cyl':yaw['kg'],'pins':.12*max(abs(A[2])),'foot':288,'services':160}
    return dict(l=dict(l),hip=hip,knee=knee,yaw=yaw,femur=fe,tibia=ti,mass=m,total=sum(m.values()),T=(float(max(abs(A[2]))),float(max(abs(A[3]))),Ty),dz=dz)
if __name__=='__main__':
    fe=float(sys.argv[1]); out=[]; stride2=.4; fv,fl=252.5,351.
    for ti,R,H in itertools.product((1.7,1.8,1.9,2.0),(1.4,1.5,1.6,1.8),(1.7,)):
        l=dict(coxa_m=.45,femur_m=fe,tibia_m=ti,nominal_reach_m=R,femur_joint_height_m=H); far=math.hypot(R+.45,1.0)-.45     # 0.4 half stride + 0.6 body shift
        s=sized(l,fv,fl,(R,far))
        if s: out.append((s['total'],ti,R,H,far,s))
    out.sort(key=lambda x:x[0])
    for o in out[:4]: s=o[5]; print(f"femur {fe} tibia {o[1]} reach {o[2]} H {o[3]} far {o[4]:.2f}: leg {o[0]:.0f} kg; hip 2x{s['hip']['bore']} st {s['hip']['stroke']} knee {s['knee']['bore']} st {s['knee']['stroke']} yaw 2x{s['yaw']['bore']}; T {s['T'][0]:.0f}/{s['T'][1]:.0f}/{s['T'][2]:.0f}; femur {s['femur'][1:]} tibia {s['tibia'][1:]}")
    if not out: print('femur',fe,'none feasible')
