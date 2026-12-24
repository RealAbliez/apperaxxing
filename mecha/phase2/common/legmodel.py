"""Planar leg statics, triangle-linkage cylinder sizing, box sections and leg mass. SI, kN, kNm, m. Angles in rad.
Hip: 2 cylinders; knee: 1; yaw: 2. Cylinder mass rule (common, from review D6): tube outside/bore 1.2, plus end fittings 90 kg x (bore/200)^1.8."""
import math,numpy as np
from machine import f,P,ST
KH=f.C['horiz_to_vert_leg_load']; RHO=7850; P_DES,P_REL,SIG=ST['cylinder_design_pressure_bar'],ST['cylinder_relief_bar'],ST['weld_design_stress_mpa']*1e6; UPL=1.45
BORES={125:90,140:100,160:110,180:125,190:130,200:140,220:160,250:180,280:200}     # bore:rod mm, usual ISO 6020/6022 pairs; supplier TO VERIFY by actuator package
area=lambda b:math.pi/4*(b/1e3)**2; ann=lambda b:area(b)-area(BORES[b])
def cyl_mass(b,st): D,d=b/1e3,BORES[b]/1e3; return RHO*math.pi/4*(((1.2*D)**2-D*D)*(st+.12)+d*d*(st+.20))+90*(b/200)**1.8
def torques(l,r,z,N,h):
    """foot at (r,-z) from hip joint, N up, h outward. arrays ok. returns femur angle, knee fold, hip torque, knee torque; nan if out of reach"""
    r,z,N,h=np.broadcast_arrays(*map(lambda x:np.asarray(x,float),(r,z,N,h))); a,b=l['femur_m'],l['tibia_m']; d=np.hypot(r,z)
    with np.errstate(invalid='ignore'): be=np.arccos((a*a+d*d-b*b)/(2*a*d))
    be=np.where(d>=a+b-.03,np.nan,be); th=np.arctan2(-z,r)+be; kr,kz=a*np.cos(th),a*np.sin(th)
    return th,th-np.arctan2(-z-kz,r-kr),N*r+h*z,N*(r-kr)+h*(z+kz)
def phi(which,th,kn): return math.pi/2-th if which=='hip' else math.pi-kn
def bar(d,th,kn,T):
    ph=phi(d['which'],th,kn)+d['g']; F=d['sign']*T*np.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*np.cos(ph))/(d['a']*d['b']*np.sin(ph))/d['n']; return np.where(F>0,F/area(d['bore']),-F/ann(d['bore']))/100
def linkage(which,n,sets,free,ar,br,signs=(1,)):
    """sets: list of (th,kn,T,limit_bar); free: (th,kn) of unloaded poses that only set the stroke. lightest bore that holds all."""
    th=np.concatenate([s[0] for s in sets]); kn=np.concatenate([s[1] for s in sets]); T=np.concatenate([s[2] for s in sets]); lim=np.concatenate([np.full(len(s[0]),s[3]) for s in sets]); ph0=phi(which,th,kn); pf=phi(which,*free); best=None
    for sg in signs:
      for a in ar:
        for b in br:
          for g in np.radians(np.arange(-45,46,5)):
            ph=ph0+g; pa=np.r_[ph,pf+g]
            if pa.min()<.15 or pa.max()>2.95: continue
            L=np.sqrt(a*a+b*b-2*a*b*np.cos(pa))
            if L.max()>2*L.min()-.45: continue
            F=sg*T*L[:len(ph)]/(a*b*np.sin(ph))/n/lim; need=max(F.max(),0)/100,max((-F).max(),0)/100; st=float(L.max()-L.min()+.04)
            for bo in BORES:
                if need[0]<=area(bo) and need[1]<=ann(bo):
                    m=n*cyl_mass(bo,st)
                    if best is None or m<best['kg']: best=dict(which=which,n=n,bore=bo,rod=BORES[bo],stroke=round(st,3),a=round(float(a),3),b=round(float(b),3),g=float(g),sign=sg,kg=float(m),Lmin=float(L.min()),Lmax=float(L.max()))
                    break
    return best
def yaw_size(T,arm=.32):
    for bo in BORES:
        p=T/arm/(area(bo)+ann(bo))/100
        if p<=P_DES: return dict(n=2,bore=bo,rod=BORES[bo],stroke=.42,arm=arm,bar=p,kg=2*cyl_mass(bo,.42))
def box(cases,hmax,bmax):
    C=np.array(cases)*1e3; best=None
    for h in np.arange(.36,hmax+.001,.02):
        for b in np.arange(.30,bmax+.001,.02):
            for t in np.arange(.010,.046,.001):
                if max(h,b)/t>36: continue
                Iy=(b*h**3-(b-2*t)*(h-2*t)**3)/12; Iz=(h*b**3-(h-2*t)*(b-2*t)**3)/12; s=(C[:,0]*h/2/Iy+C[:,1]*b/2/Iz).max()
                if s<=SIG:
                    m=RHO*(b*h-(b-2*t)*(h-2*t))
                    if best is None or m<best[0]: best=(float(m),round(float(h),2),round(float(b),2),round(float(t),3),float(s/1e6))
                    break
    return best
