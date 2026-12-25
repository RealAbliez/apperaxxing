"""Leg kinematics, inverse dynamics and cylinder flows through a full gait cycle, fixed linkage D-9. Imported by calc.py.
SI inside; flows returned in l/min, pressures in bar. Body moves at constant speed; feet follow straight lines in plan."""
import sys,math,pathlib,numpy as np
HERE=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(HERE.parent/'common'),str(HERE.parent/'loads')]; sys.dont_write_bytecode=True
from machine import f,P,ST,M; from legmodel import torques,area,ann,cyl_mass
c=M(); l=c['leg_geometry']; K=c['leg_linkage']; g=9.81; KH=f.C['horiz_to_vert_leg_load']; H0=l['femur_joint_height_m']-.17; Y0=l['nominal_reach_m']+l['coxa_m']; SHIFT=-c['gait']['body_shift_xy_per_phase'][0][0]; UPS=.30
# H0: ankle ball below the hip pin, 1.53 m: the ball stands 0.17 m above the ground (D-50, INTERFACES P2-3.9). UPS: uphill shift 0.30 m on slopes (D-52, same). params.yaml still has 1.70 at ground level and 0.20
A={k:area(K[k]['bore']) for k in K}; AN={k:A[k]-math.pi/4*(K[k]['rod']/1e3)**2 for k in K}   # m2
GROW=1+f.C['mass_growth_allowance']
# link masses kg before growth: package G results_mass.json, 2 787 kg a leg (femur 666, tibia 465, ankle forging 84, coxa 878, foot 272, pins 388, bearings 34; D-50) plus this package's share, cylinders with bored rods [A-B1: split of pins, cylinders and valves between links]
CK={k:cyl_mass(K[k]['bore'],K[k]['stroke_m'])-dict(hip=33,knee=55,yaw=17)[k] for k in K}
LINK=dict(coxa=(878+194+34+CK['hip']+2*CK['yaw']*.5+80,.20),femur=(666+132+CK['hip']+.8*CK['knee']+45,1.00),tibia=(465+63+.2*CK['knee']+5,.90),foot=(84+272+30,1.80))
def clen(which,ang):   # pin-to-pin length; hip ang = femur angle th, knee ang = fold kn
    k=K[which]; a,b=k['base_arm_m'],k['lug_arm_m']; ph=(math.pi/2-ang if which=='hip' else math.pi-ang)+math.radians(k['offset_deg']); return np.sqrt(a*a+b*b-2*a*b*np.cos(ph))
def darm(which,ang,e=1e-5): return (clen(which,ang+e)-clen(which,ang-e))/2/e        # dL/dangle, m
def trap(u,r=1/3,r2=None):     # 0..1 profile: speeds up over the share r, slows down over r2 (= r if not given); peak speed 1/(1-(r+r2)/2)
    r2=r if r2 is None else r2; u=np.clip(u,0,1); v=1/(1-(r+r2)/2); return np.where(u<r,v*u*u/2/r,np.where(u<1-r2,v*(u-r/2),1-v*(1-u)**2/2/r2))
def leg_cycle(v,npairs,ta,lift,xoff=0.,tilt=0.,stride=None,n=2000,xlag=.03,up=.40,shift=None,rx=1/3,rz=1/3,side=None,rx2=None):
    """one leg over one cycle. contact time = stride/v; Tc = N(ta+tt), contact = Tc-ta. xoff = foot x from machine centre (for tilt), tilt = body pitch to ground.
    foot path: rises for the first `up` of the swing and lowers for the rest; moves forward except for the first and last `xlag`; rx, rz = share of each move spent speeding up and slowing down, rx2 = share spent slowing down if not the same as rx"""
    SH=SHIFT if shift is None else shift; S=stride or c['gait']['stride_m']; tc=S/v; Tc=tc+ta; t=np.arange(n)*Tc/n; sw=t<ta; u=t/ta
    x=np.where(sw,-S/2-v*t+(S+v*ta)*trap((u-xlag)/(1-2*xlag),rx,rx2),S/2-v*(t-ta))+SH
    z=np.where(sw,lift*np.where(u<up,trap(u/up,rz),trap((1-u)/(1-up),rz)),0.)
    if side: Y,x=Y0+side[0]+side[1]*(x-SH),np.full_like(x,SH)      # sidestep: foot moves outward or inward, body held side[0] off centre
    else: Y=Y0
    h=H0-z-(0 if side else 1)*(x-SH+xoff)*math.tan(tilt); r=np.hypot(Y,x)-l['coxa_m']; q=np.arctan2(x,Y); th,kn,_,_=torques(l,r,h,0,0)
    return dict(t=t,sw=sw,Tc=Tc,tt=Tc/npairs-ta,x=x,z=z,h=h,r=r,q=q,th=th,kn=kn,dt=Tc/n)
def ddt(y,dt): return (np.roll(y,-1)-np.roll(y,1))/2/dt
def smooth(y,k): w=np.ones(k)/k; return np.convolve(np.r_[y[-k:],y,y[:k]],w,'same')[k:-k]
def pts(q,th,kn):      # link mass positions, frame: x fore-aft, y outward from yaw axis, z up
    a,b,cx=l['femur_m'],l['tibia_m'],l['coxa_m']; ti=th-kn; o=[]
    for nm,(m,d) in LINK.items():
        if nm=='coxa': rr,zz=np.full_like(th,d),0*th
        elif nm=='femur': rr,zz=cx+d*np.cos(th),d*np.sin(th)
        else: rr,zz=cx+a*np.cos(th)+d*np.cos(ti),a*np.sin(th)+d*np.sin(ti)
        o.append((m*GROW,np.array([rr*np.sin(q),rr*np.cos(q),zz])))
    return o
def swing_torque(C,gvec=(0,0,-g)):
    """joint torques for the leg in the air (hip about +th = femur up, knee about +kn = fold, yaw +q)"""
    q,th,kn=C['q'],C['th'],C['kn']; dt=C['dt']; k=max(3,int(.03/dt)); e=1e-5; T=[0*q,0*q,0*q]; G=np.array(gvec)[:,None]
    P0=pts(q,th,kn)
    for j,(dq,dth,dkn) in enumerate(((e,0,0),(0,e,0),(0,0,e))):
        for (m,p),(_,pp),(_,pm) in zip(P0,pts(q+dq,th+dth,kn+dkn),pts(q-dq,th-dth,kn-dkn)):
            acc=np.array([smooth(ddt(smooth(ddt(y,dt),k),dt),k) for y in p]); T[j]=T[j]+m*((acc-G)*(pp-pm)/2/e).sum(0)
    return T   # yaw, hip, knee
def cyl(C):
    """cylinder speeds (m/s, + = extending) for hip, knee and yaw cylinder 1 (extends with +q; cylinder 2 is its mirror)"""
    dt=C['dt']; k=max(3,int(.02/dt)); return {'hip':smooth(ddt(clen('hip',C['th']),dt),k),'knee':smooth(ddt(clen('knee',C['kn']),dt),k),'yaw':smooth(ddt(C['q'],dt),k)*K['yaw']['arm_m']}
def swing_pressures(C,T,ppre,pret):
    """bores (both hip, knee, both yaw) and hip rod 2 on the prefill rail at ppre; the driven annuli are hip rod 1, knee rod, yaw rods.
    returns driven annulus pressure (bar) and annulus flow (l/min, + = into annulus)"""
    V=cyl(C); a=AN; out={}; pp=ppre*1e5
    Fh=T[1]/darm('hip',C['th']); Fk=T[2]/darm('knee',C['kn'])           # + = push needed from the cylinders
    out['hip']=((pp*(2*A['hip']-a['hip'])-Fh)/a['hip']/1e5,-V['hip']*a['hip']*6e4); out['knee']=((pp*A['knee']-Fk)/a['knee']/1e5,-V['knee']*a['knee']*6e4)
    out['yaw']=(np.abs(T[0])/K['yaw']['arm_m']/a['yaw']/1e5+pret,np.abs(V['yaw'])*a['yaw']*6e4)
    out['prefill']=(V['hip']*(2*A['hip']-a['hip'])+V['knee']*A['knee'])*6e4   # l/min drawn from the prefill rail
    out['bore_hip_each']=V['hip']*A['hip']*6e4; out['bore_knee']=V['knee']*A['knee']*6e4; out['bore_yaw']=V['yaw']*A['yaw']*6e4; return out
def stance_bar(th,kn,N,h,r,z):
    """cylinder pressures (bar) for foot load N (kN up) and h (kN outward), hip and knee; + bore side, - rod side"""
    _,_,Th,Tk=torques(l,r,z,N,h); o={}
    for k,Tq,ang in (('hip',Th,th),('knee',Tk,kn)):
        # foot torque Th raises the femur; cylinder must balance it. sign convention of legmodel.bar
        kk=K[k]; ph=(math.pi/2-ang if k=='hip' else math.pi-ang)+math.radians(kk['offset_deg']); a,b=kk['base_arm_m'],kk['lug_arm_m']
        F=kk['sign']*Tq*np.sqrt(a*a+b*b-2*a*b*np.cos(ph))/(a*b*np.sin(ph))/kk['n']; o[k]=np.where(F>0,F/A[k],F/AN[k])/100
    return o
