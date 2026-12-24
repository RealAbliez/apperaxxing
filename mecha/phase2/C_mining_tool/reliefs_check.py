"""Package C (review D, minor 5 and 6): what the fixed arm reliefs hold when they open 5 % low. A: push held at the drum in every pose of the cutting path, straight down and up to 60 deg either side, chain force pulling back towards the machine.
B: raising the cutter with return pressure in the lines: relief measured to tank, return pressure on the low side of each cylinder, dead load with 15 % growth and a moving factor; best tool pitch at every point. Writes reliefs_check_data.json. Run: python reliefs_check.py (1 min)"""
import json,math,numpy as np
import arm as A, feed_caps as F
G3=(A.LIFT,A.STICK,A.TILT); JN=('lift','stick','tilt'); PJ=('S','E','W'); RB=np.array(A.RELIEF_BAR,float); CU=np.array([A.cap(g,True,1) for g in G3]); CD=np.array([A.cap(g,False,1) for g in G3]); O={}      # kN per bar, push and pull side
def forces(q,Fd):
    """cylinder forces, kN (+ push) for a force on the drum Fd (kN, r and z) with the dead load"""
    p=A.pts(q); a=A.arms(q); return np.array([-(A.dead(q,J)+(p['D']-p[J])[0]*Fd[1]-(p['D']-p[J])[1]*Fd[0])/a[j][1] for j,J in zip(JN,PJ)])
def held(q,d,share=1.):
    """push N (kN) along d (deg) at which the first relief opens, chain force N x share at right angles, towards the machine"""
    e=np.array([math.cos(math.radians(d)),math.sin(math.radians(d))]); t=np.array([-1.,0.]) if d<-45 else np.array([0.,-1.]); f0=forces(q,np.zeros(2)); f1=forces(q,-(e+share*t))-f0; hi,lo=.95*RB[:3]*CU,-.95*RB[3:]*CD
    with np.errstate(divide='ignore',invalid='ignore'): return float(np.where(f1>1e-9,(hi-f0)/f1,np.where(f1<-1e-9,(lo-f0)/f1,1e9)).min())
if __name__=='__main__':
    km,_=F.kmax(); qb,qr,tr=F.caps(F.VSEL,km); LOW=((qb-F.TB)/6e4/F.Ab,(qr-tr)/6e4/F.Ar); PO=[]
    for (x,y,rr,_),t in zip(F.LINES,F.table()):
        q=F.path(t,*LOW,F.vdown(28.)); i=t[2]-1-q[3]
        for z in (6.,5.25,4.5,3.75,3.,2.25,1.5,1.,.425): PO.append((rr,z,A.ik(rr,z,float(q[1][i+int(np.argmin(abs(F.ZG-z)))]))))
    s2=math.sqrt(2); print('A. resultant held, kN (push and chain force equal), reliefs 5 % low; needed M1 91.7, mean cutting force 73.3; smallest over the cutting path, by push direction (0 = into the face, -90 = down)')
    for d in (0,-30,-45,-60,-75,-90,-105,-120): v=[(held(q,d)*s2,round(r,2),z) for r,z,q in PO if d<0 or z>5.9]; O[f'held at {d} deg']=[round(min(v)[0]),*min(v)[1:]]; print(f'  {d:5} deg: {min(v)[0]:.0f} at r {min(v)[1]}, z {min(v)[2]}'+(' (crest sump only)' if d==0 else ''))
    print('B. raising, cutter stopped: smallest ratio of relief opening (5 % low) to pressure needed, tool pitch free, every 0.25 m from toe to crest')
    for back,tp in ((0.,51),(8.5,51),(15.,51),(8.5,75),(15.,75),(15.,85)):
        RB[5]=tp
        for r in (4.2,4.4,4.62,4.8,5.05,5.32):
            w=(99,)
            for z in np.arange(.5,6.01,.25):
                b=(0,)
                for psi in (0.,):
                    for bt in range(-90,31,5):
                        if F.feas(r,z,bt,psi) is None: continue
                        q=A.ik(r,z,bt); f_=1.12*forces(q,np.zeros(2)); pu,pd=np.maximum(f_,0)/CU+back*CD/CU*(f_>0),np.maximum(-f_,0)/CD+back*CU/CD*(f_<=0); m=float(min((.95*RB[:3]/np.maximum(pu,1e-6)).min(),(.95*RB[3:]/np.maximum(pd,1e-6)).min())); b=max(b,(m,bt,JN[int(np.argmin(np.r_[.95*RB[:3]/np.maximum(pu,1e-6),.95*RB[3:]/np.maximum(pd,1e-6)]))%3]))
                if len(b)>1: w=min(w,(round(b[0],2),float(z),b[1],b[2]))
            O[f'raise, tilt pull relief {tp} bar, return {back} bar, r {r}']=w; print(f'  tilt pull relief {tp} bar, return pressure {back:4} bar, drum at r {r}: worst ratio {w[0]} at z {w[1:]}',flush=True)
    json.dump(O,open(A.HERE/'reliefs_check_data.json','w'),indent=1)
