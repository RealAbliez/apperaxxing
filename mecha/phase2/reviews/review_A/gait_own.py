"""Review A check 2: support margins of walking manoeuvres, own quasi-static model (plane slopes). World axes: z up along gravity.
Body point O is over the centre of the mid-stance footprint; nominal feet = params feet, moved with the body. Periodic gait: every phase uses the true touchdown history."""
from own_core import *; import json,time
Mw,Gw=mass('walk'); W=Mw*g0/1e3; SH=-M['gait']['body_shift_xy_per_phase'][0][0]; ACC=.05; OX=FEET[:,0].mean()+SH; NOM=FEET+np.array([SH-OX,0]); YAW_Y=1.45
def frame(sl,az,psi):
    """columns: heading direction in the slope plane, left direction in the plane, slope normal. slope sl rises towards world azimuth az"""
    gx,gy=math.tan(sl)*math.cos(az),math.tan(sl)*math.sin(az); h=np.array([math.cos(psi),math.sin(psi),gx*math.cos(psi)+gy*math.sin(psi)]); h/=np.linalg.norm(h); n=np.array([-gx,-gy,1.])/math.sqrt(1+gx*gx+gy*gy); return np.stack([h,np.cross(n,h),n],1)
def rot(ax,t): x,y,z=ax; C=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(t)*C+(1-math.cos(t))*C@C
class Gait:
    def __init__(s,order,path,slope,az,lean,sway,start=False): s.o=[g.split('+') for g in order]; s.N=len(order); s.path=path; s.sl=math.radians(slope); s.az=math.radians(az); s.lean=min(math.radians(lean),s.sl); s.sway=sway; s.start=start
    def ground(s,p): return math.tan(s.sl)*(p[0]*math.cos(s.az)+p[1]*math.sin(s.az))
    def foot(s,i,t):
        """world place of foot i standing at time t (phases)"""
        sw=next(k for k,g in enumerate(s.o) if ID[i] in g); e=1e-9; last=math.floor((t-e-(sw+1))/s.N)*s.N+sw+1; tm=last+(s.N-1)/2
        if s.start and last<=0: tm=0.
        (x,y),psi=s.path(tm); p=np.array([x,y])+(frame(s.sl,s.az,psi)[:2,:2]@NOM[i]); return np.array([*p,s.ground(p)])
    def state(s,k,fr):
        t=k+fr; tq=max(k+1e-6,min(k+1-1e-6,t)); up=s.o[k%s.N]; ids=[i for i in range(8) if ID[i] not in up]; F=np.array([s.foot(i,tq) for i in ids]); (x,y),psi=s.path(t); R0=frame(s.sl,s.az,psi); u=np.array([math.cos(s.az),math.sin(s.az),0]); ax=np.cross(R0[:,2],[0,0,1.]); 
        R=rot(ax/np.linalg.norm(ax),s.sl-s.lean)@R0 if s.sl>1e-9 else R0
        o=np.array([x,y,0.]); h=(F-o)@R[:,2]; O=o+u*s.sway+np.array([0,0,(h.max()+h.min())/2/R[2,2]]); G=O+R@(Gw-np.array([OX,0,0])); return ids,F,G,O,R
def pressures(ids,F,O,R,N):
    """hip knee yaw pressure, each foot reaction along gravity, in the pose"""
    out=[0,0,0]
    for i,f,n in zip(ids,F,N):
        v=(f-O)@R+np.array([OX,0,0]); d=v[:2]-np.array([FEET[i,0],math.copysign(YAW_Y,FEET[i,1])]); rr=math.hypot(*d); e=d/rr; fz=R[2]*n; x=leg(rr-LG['coxa_m'],LG['femur_joint_height_m']-v[2],fz[2],fz[:2]@e)
        if x is None: return [9999]*3
        out=[max(out[0],x['ph']),max(out[1],x['pk']),max(out[2],yaw_bar(abs(e[0]*fz[1]-e[1]*fz[0])*rr))]
    return out
def study(order,path,slope,lean,sway,azs=range(0,360,5),n=None,start=False,frs=(0,.25,.5,.75,1),lostsets='one',err=.05,press=False):
    m=l=(9.,None); w=lw=0; pmax=[0,0,0]; ymx=0
    for az in azs:
        g=Gait(order,path,slope,az,lean,sway,start)
        for k in range(n or g.N):
            for fr in frs:
                ids,F,G,O,R=g.state(k,fr); a=static_margin(F,G,ACC)-err; m=min(m,(a,(az,k,fr,'+'.join(g.o[k%g.N])+' up')),key=lambda x:x[0]); q0=G[:2]+ACC*(G[2]-F[:,2].mean())*np.array([-math.cos(math.radians(az)),-math.sin(math.radians(az))])
                w=max(w,springs(F,q0,W).max()) if press else w
                sets=[(j,) for j in ids] if lostsets=='one' else [tuple(ID.index(x) for x in p) for p in (('L1','R4'),('L4','R1'),('L2','R3'),('L3','R2'))]
                for st in sets:
                    kp=[j for j,i in enumerate(ids) if i not in st]
                    if len(kp)==len(ids): continue
                    b=static_margin(F[kp],G,ACC)-err; l=min(l,(b,(az,k,fr,'+'.join(g.o[k%g.N])+' up, lose '+'+'.join(ID[i] for i in st))),key=lambda x:x[0])
                    if press and b>-err and fr in (0,.5,1):
                        N=springs(F[kp],q0,W); lw=max(lw,N.max()); pp=pressures([ids[j] for j in kp],F[kp],O,R,N); pmax=[max(a_,b_) for a_,b_ in zip(pmax,pp)]
    return dict(standing=round(float(m[0]),3),at=m[1],lost=round(float(l[0]),3),lost_at=l[1],**(dict(static_foot=round(float(w)),foot_after_loss=round(float(lw)),bar_after_loss=[round(float(x)) for x in pmax]) if press else {}))
line=lambda st,N,d=0:(lambda t:((st/(N-1)*t*math.cos(math.radians(d)),st/(N-1)*t*math.sin(math.radians(d))),0.))
def turn(deg,N): return lambda t:((0.,0.),math.radians(deg)*t/N)
def curve(st,deg,N): a=st/(N-1); w=math.radians(deg)/N; return lambda t:((a/w*math.sin(w*t),a/w*(1-math.cos(w*t))),w*t)
def ramp(st,N,R=8): return lambda t:((st/(N-1)*(t/2 if 0<t<=R else (t-R/2 if t>R else 0)),0.),0.)
AH='L4 L3 L2 L1 R4 R3 R2 R1'.split(); AS=AH[::-1]; SW='L1 L2 R3 R4 L4 L3 R2 R1'.split(); TL='L1 L2 L3 L4 R4 R3 R2 R1'.split(); PR=['L1+R4','L4+R1','L2+R3','L3+R2']
if __name__=='__main__':
    t0=time.time(); R={}
    J=[('level pairs, ahead',PR,line(1,4),0,0,0,dict(azs=range(0,360,15)),(2.39,.74)),('level pairs, astern',PR,line(-1,4),0,0,0,dict(azs=range(0,360,15)),(2.39,.74)),
     ('10 deg pairs, ahead',PR,line(1,4),10,5,0,{},(2.14,.57)),('10 deg pairs astern, reversed',PR[::-1],line(-1,4),10,5,0,{},(2.14,.57)),
     ('25 ahead',AH,line(1,8),25,20,.12,{},(1.79,.27)),('25 ahead, trip',AH,line(1,8),25,22,.10,{},(1.71,.18)),('25 astern',AS,line(-1,8),25,20,.12,{},(1.68,.18)),('25 astern, trip',AS,line(-1,8),25,22,.10,{},(1.59,.09)),
     ('25 sideways left',SW,line(.5,8,90),25,20,.15,{},(1.68,.25)),('25 sideways left, trip',SW,line(.5,8,90),25,22,.10,{},(1.56,.13)),('25 turn left 6 deg',TL,turn(6,8),25,20,.12,{},(1.76,.29)),('25 turn left, trip',TL,turn(6,8),25,22,.10,{},(1.68,.20)),
     ('25 curve, trip',AH,curve(.6,-3,8),25,22,.10,{},(1.70,.13)),('25 start from square',AH,ramp(.8,8),25,20,.12,dict(start=True,n=16),(1.72,.18)),('25 start from square, trip',AH,ramp(.8,8),25,22,.10,dict(start=True,n=16),(1.64,.09)),('25 start from square, trip, shift 0.08',AH,ramp(.8,8),25,22,.08,dict(start=True,n=16),None),('25 astern, trip lean, shift 0.08',AS,line(-1,8),25,22,.08,{},None)]
    for nm,o,p,s,le,sw,kw,ref in J: R[nm]=dict(study(o,p,s,le,sw,press=True,**{**dict(azs=range(0,360,15)),**kw}),theirs=ref); print(nm,R[nm],flush=True)
    for nm,o,p,s,le,sw,kw in (('CONTROLLER 10 deg pairs',PR,line(1,4),10,5,0,{}),('CONTROLLER 25 astern trip',AS,line(-1,8),25,22,.10,{}),('CONTROLLER 25 start, trip',AH,ramp(.8,8),25,22,.10,dict(start=True,n=16)),('CONTROLLER 25 ahead',AH,line(1,8),25,20,.12,{})): R[nm]=study(o,p,s,le,sw,lostsets='ctrl',**kw); print(nm,R[nm],flush=True)
    json.dump(R,open(pathlib.Path(__file__).parent/'gait_own.json','w'),indent=1,default=str); print('time',round(time.time()-t0,1))
