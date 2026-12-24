"""Hoses of the cutting arm. Each run crosses a joint as a free loop between two clamps, in a plane beside the arm (constant y). Its shape in every pose is the least-bending curve of fixed length (elastic rod, weight and pressure ignored), so the smallest bend radius is known.
Run: python hoses.py -> hoses.json: loop length, smallest radius over all poses."""
import math,json,numpy as np
from design import *
# run: name, outside diameter mm, plane y mm, smallest radius asked mm. Outside diameters are typical of the sizes, TO VERIFY with the hose maker
RUN=[('cutter pressure hose DN38',56.,-503.,400.),('cutter return hose DN51',68.,-590.,400.),('small line bundle',60.,-679.,200.)]      # bundle: two DN20 for the tilt cylinder, water DN20, sensor cables
# crossing: (body, (s,n), angle to the link) at each end, m and deg; loop length m
XING={'shoulder':(('torso',(-.684,-.05),-8.),('boom',(1.45,.328),54.6),2.284),'elbow':(('boom',(1.56,.42),35.),('stick',(.44,.15),10.),1.74),'wrist':(('stick',(.52,.18),22.75),('tool',(.19,.01),-11.7),.90)}
N=36
def ends(q,x):
    g=geo(q); f=dict(torso=(g['S'],0.),boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); (a,pa,ta),(b,pb,tb),L=XING[x]; A,B=loc(*f[a],pa),loc(*f[b],pb); return A,B,f[a][1]+rad(ta),f[b][1]+rad(tb),L
def curve(A,B,ta,tb,L,x0=None):
    """angles of N equal pieces, least bending, end points and end directions fixed"""
    h=L/N; tb=ta+((tb-ta+math.pi)%(2*math.pi)-math.pi) if abs(tb-ta)>math.pi else tb; mid=(np.arange(N)+.5)/N
    w=np.r_[1.4,np.ones(N-1),1.4]; D_=np.zeros((N+1,N)); D_[np.arange(N),np.arange(N)]=1; D_[np.arange(1,N+1),np.arange(N)]-=1; D_=D_*w[:,None]; r0=np.zeros(N+1); r0[0]=-ta*w[0]; r0[-1]=tb*w[-1]; H=D_.T@D_
    def solve_(t):      # constrained Newton (Lagrange) with step limit
        lam=np.zeros(2)
        for i in range(120):
            c,s=np.cos(t),np.sin(t); e=np.array([A[0]+h*c.sum()-B[0],A[1]+h*s.sum()-B[1]]); J=np.stack([-h*s,h*c]); g=D_.T@(D_@t+r0); K_=np.block([[H+np.diag(np.maximum(-h*(c*lam[0]+s*lam[1]),0)),J.T],[J,np.zeros((2,2))]]); x=np.linalg.solve(K_,-np.r_[g,e]); d=x[:N]; lam=x[N:]; m=np.abs(d).max(); t=t+d*min(1,.5/max(m,1e-9))
            if m<1e-7: break
        return t,float(((D_@t+r0)**2).sum()),float(np.hypot(*e))
    best=None
    for a in ([x0] if x0 is not None else [])+[ta+(tb-ta)*mid+k*np.sin(2*math.pi*mid)+j*np.sin(math.pi*mid) for k,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(1.5,.5),(-1.5,.5))]:
        s=solve_(a)
        if s[2]<1e-3 and (best is None or s[1]<best[1]*.999): best=s
        if x0 is not None and best is not None: break
    if best is None: return np.full(N,ta),np.vstack([A]*(N+1)),0.,9.
    t=best[0]; P=np.vstack([A,A+h*np.cumsum(np.stack([np.cos(t),np.sin(t)],1),0)]); k=np.abs(np.diff(np.r_[ta,t,tb]))/np.r_[h/2,np.full(N-1,h),h/2]; return t,P,1/max(k[1:-1].max(),1e-6),float(np.hypot(*(P[-1]-B)))
def loops(q,x0={}):
    o={}
    for x in XING: t,P,R,e=curve(*ends(q,x),x0.get(x)); o[x]=(t,P,R,e)
    return o
if __name__=='__main__':
    r={}
    J=LIM['joint_deg']; Q=dict(POSES)
    for i,b in enumerate(np.linspace(*J['boom'],5)):
        for j,s in enumerate(np.linspace(*J['stick_to_boom'],5)):
            for t in np.linspace(*J['tool_to_stick'],4): Q[f'{b:.0f} {s:.0f} {t:.0f}']=(rad(b),rad(b+s),rad(b+s+t))
    for k,q in Q.items():
        for x,(t,P,R,e) in loops(q).items(): r.setdefault(x,[]).append((R,k,e))
    O={x:dict(loop_m=XING[x][2],min_radius_mm=round(min(v)[0]*1e3),pose=min(v)[1],worst_miss_mm=round(max(a[2] for a in v)*1e3,2)) for x,v in r.items()}; print(O); json.dump(O,open(HERE/'hoses.json','w'),indent=1)
