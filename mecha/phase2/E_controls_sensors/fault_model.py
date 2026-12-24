"""Package E: dynamic model of the standing machine when commands to its legs are wrong. Used by sf02b.py. Replaces the model inside the old sf02b.py (review E, C1).
Rigid body, 6 degrees of freedom, on 6 to 8 legs. Every cylinder group (hip pair, knee, yaw pair) moves on its own, so hip and knee can work against each other. The friction cone stands on the real slope.
Leg stiffness: oil columns of the actual pose (1.2 GPa, package B volumes), steel 60 / 40 / 200 MN/m along the leg / sideways / vertical, ground 200 (rock), 48 (floor), 19 (rubble) MN/m, all three directions coupled. ASSUMED, as are friction 0.7 and damping of about 5 %.
The machine may be moving when the fault comes: legs without a fault go on with the planned motion. Valves shut at once at the end of the reaction time (hard on the machine).
Poses come from gait_check.py: every step, every landing before the new foot is loaded, and eight loaded feet (square, or between steps)."""
import sys,math,pathlib,time; sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gait_check as G; from gait_check import *
AR=lambda b: math.pi/4*(b/1e3)**2; A_H=2*AR(190); AR_H=AR(190)-AR(130); A_K=AR(220); AR_K=AR(220)-AR(160); A_Y=2*AR(160)-AR(110); ARM=.32; OIL=1.2e9; LM=1/6e4
STROKE={'hip':(1.144,.59),'knee':(1.293,.64)}; STEEL=np.array([60e6,40e6,200e6]); GROUND=dict(rock=200e6,floor=48e6,rubble=19e6)
def leg_jac(re,de,d):
    """foot movement in body axes per metre of hip, knee and yaw cylinder travel (extension +); oil stiffness of each group N/m"""
    a,b=l['femur_m'],l['tibia_m']; th,kn,_,_=torques(l,re,de,1.,0.); th,kn=float(th),float(kn); ti=th-kn; rho=math.hypot(*d); e=np.array([d[0]/rho,d[1]/rho,0.]); t=np.array([-e[1],e[0],0.]); z=np.array([0,0,1.]); r_=re; w_=-de
    o=[]; L=[]
    for j,ph in (('hip',math.pi/2-th+CYL['hip']['g']),('knee',math.pi-kn+CYL['knee']['g'])): A,B=CYL[j]['a'],CYL[j]['b']; q=math.sqrt(A*A+B*B-2*A*B*math.cos(ph)); L.append(q); o.append(A*B*math.sin(ph)/q)
    dth=e*(-w_)+z*r_; dkn=-(e*(-b*math.sin(ti))+z*(b*math.cos(ti))); J=np.stack([-dth/o[0],-dkn/o[1],t*rho/ARM],1)
    x=[min(max(L[i]-STROKE[k][0],0),STROKE[k][1])+.03 for i,k in enumerate(('hip','knee'))]; k1=OIL*(A_H**2/(A_H*x[0]+.003)+AR_H**2/(AR_H*(.65-x[0])+.0015)); k2=OIL*(A_K**2/(A_K*x[1]+.0015)+AR_K**2/(AR_K*(.70-x[1])+.0015)); ay=AR(160); ar=ay-AR(110); k3=OIL*(ay**2/(ay*.21+.0012)+ar**2/(ar*.21+.0012))
    return J,np.array([k1,k2,k3]),e,t
def make(r,ids,F,gc,landed,nm,v,mass,kg,imb=None):
    """one instant as arrays. v: planned body velocity and turning rate, body axes (m/s, m/s, rad/s)"""
    n=len(ids); Wk=mass*9.81e-3; R=r['R']; g=r['g']; nn=np.array([-g[0],-g[1],1.]); nn/=np.linalg.norm(nn); b=(F-gc)@R+CG; dd=b[:,:2]-np.c_[FT[ids,0],np.sign(FT[ids,1])*YAWY]; ln=np.hypot(*dd.T); re=ln-l['coxa_m']; de=ZF-b[:,2]
    Nex=np.maximum(f.loads(F[:,:2],gc[:2],Wk),0); N0=Nex.copy(); la=np.zeros(n)
    if landed: kp=[i for i in range(n) if i not in landed]; N0=np.zeros(n); N0[kp]=np.maximum(f.loads(F[kp][:,:2],gc[:2],Wk),0); la[landed]=1; Nex=np.maximum(Nex,N0)
    if imb is not None: kp=np.where(la==0)[0]; A=np.vstack([np.ones(len(kp)),(F[kp,:2]-gc[:2]).T]); q=(np.eye(len(kp))-np.linalg.pinv(A)@A)@imb.normal(0,1,len(kp)); N0[kp]=np.maximum(0,N0[kp]+q*min(1.,30/max(abs(q).max(),1e-6))*30/max(30,abs(q).max()) if abs(q).max()>30 else N0[kp]+q*30/max(abs(q).max(),1e-6))
    J=np.zeros((n,3,3)); K=np.zeros((n,3,3)); Kc=np.zeros((n,3)); T=np.zeros((n,3)); a1=np.cross(nn,[0,1.,0]); a1/=np.linalg.norm(a1); Tn=np.stack([a1,np.cross(nn,a1),nn],1); Cg=Tn@np.diag([1.25,1.25,1.])@Tn.T/GROUND[kg]; Li=np.zeros((n,3))
    for j in range(n):
        j0,kc,e,t=leg_jac(re[j],de[j],dd[j]); J[j]=R@j0; Kc[j]=kc; Q=R@np.stack([e,t,[0,0,1.]],1); T[j]=Q[:,1]; K[j]=np.linalg.inv(J[j]@np.diag(1/kc)@J[j].T+Q@np.diag(1/STEEL)@Q.T+Cg)/1e3
        p=b[j]-CG; vb=np.array([v[0]-v[2]*p[1],v[1]+v[2]*p[0],0.]); Li[j]=np.linalg.solve(j0,-vb)      # planned cylinder speeds: the foot stands still, the body moves
    q0=np.zeros(6); q0[:3]=R@np.array([v[0],v[1],0.]); q0[3:]=R@np.array([0,0,v[2]])
    return dict(nm=nm,t=r['t'],n=n,ids=list(ids),rf=F-gc,F=F,gc=gc,N0=N0,Nex=Nex,J=J,Kc=Kc/1e3,K=K,T=T,U=R[:,2].copy(),nn=nn,TT=np.stack([a1,np.cross(nn,a1)],1),la=la,Li=Li,v0=q0,mass=mass,_R=R,_v=np.array(v,float))
def cases(nm,S,n,fr,v,mass=MASS,kg='rock',imb=None):
    S.rec=[]; S.press=False; S.run(n,fr); o=[]; p=None
    for r in S.rec:
        ids=list(r['ids']); o.append(make(r,ids,r['F'],r['gc'],None,nm,v,mass,kg,imb))
        if p is not None:
            up=[i for i in range(8) if i not in ids]; la=[i for i in range(8) if i not in p['ids']]
            if la and all(i in ids for i in la) and all(i in p['ids'] for i in up): F8=np.vstack([r['F']]+[p['F'][p['ids'].index(i)][None] for i in up]); i8=ids+up; o.append(make(r,i8,F8,r['gc'],[i8.index(i) for i in la],nm+', landing',v,mass,kg,imb)); o.append(make(r,i8,F8,r['gc'],None,nm+', eight feet',v,mass,kg,imb))
        p=r
    return o
VL,VS=.26,.11      # m/s ahead, level and 25 deg
def poses(kind,mass=MASS,kg='rock',imb=None,az=None):
    o=[]; tr=rd(1.0)
    if kind=='level':
        for d_,A in ((0,(0,)),(10,az or range(0,360,45))):
            for a in A:
                T_=lambda: Terr(slope(a,d_)) if d_ else Terr(); q=f'{d_} deg, uphill {a}, '
                o+=cases(q+'ahead',Sim(T_(),walk(G.STRL,4),PAIR),4,(0.,.5),(VL,0,0),mass,kg,imb)+cases(q+'sideways',Sim(T_(),walk(.5,4,rd(90)),PAIR),4,(0.,.5),(0,.06,0),mass,kg,imb)+cases(q+'turning',Sim(T_(),walk(0,4,turn=rd(6)),PAIR),4,(0.,.5),(0,0,rd(.66)),mass,kg,imb)+cases(q+'start and stop',Sim(T_(),walk(G.STRL,4,ramp=4,end=12),PAIR,start=True,end=12),12,(0.,),(VL/2,0,0),mass,kg,imb)
    else:
        lv=G.LEV; G.LEV=rd(25-TRIP)
        for a in (az or range(0,360,45)):
            T_=lambda: Terr(slope(a)); q=f'25 deg, uphill {a}, '
            o+=cases(q+'ahead',Sim(T_(),walk(1.,8),WAVE,sway=.16),8,(0.,.5),(VS,0,0),mass,kg,imb)+cases(q+'sideways',Sim(T_(),walk(.5,8,rd(90)),CRAB_L,sway=.16),8,(0.,.5),(0,.045,0),mass,kg,imb)+cases(q+'turning',Sim(T_(),walk(0,8,turn=rd(6)),TURN_L,sway=.16),8,(0.,.5),(0,0,rd(.55)),mass,kg,imb)+cases(q+'start and stop',Sim(T_(),walk(1.,8,ramp=8,end=24),WAVE,sway=.16,start=True,end=24),24,(0.,),(VS/2,0,0),mass,kg,imb)
        G.LEV=lv
    return o
@njit(cache=False,fastmath=True)
def sim(rf,N0,Nex,K,J,Kc,TY,U,nn,TT,la,Li,v0,mode,X,vx,vr,vl,Y,osc,I,m,mu,dt,T,tshut,lag,trip,chain,seen,rule,stuck,pr,dN,hold):
    """mode (n,3): 0 planned speed, 1 full speed out, -1 full speed in, 2 stopped, 3 planned speed plus X (n,6): cylinder m/s that move the foot sideways (first three) and up or down (last three). Y: second command set from time osc on, unless osc is 0 (osc<0: square wave of -osc Hz).
    vx, vr: full speeds out and in; vl: hip and knee speed out of a leg just landed (knee rod 49 l/min there, package B repair 4). tshut: valves shut then whatever is measured (command seen on the bus), or 1e9. lag: spool opens over this time.
    trip: 0 leg off its command, mm by leg sensors (m); 1 its allowance m/s; 2 load over plan kN; 3 predicted load kN (a leg being pressed down after landing: shut when load plus 74 ms of its present rate would pass the coming share + 10 kN, 4 ms filter, 10 ms slope); 4 lean from the feet, rad; 5 body off its path, m; 6 height off plan, m; 7 sum of feet kN; 8 sum while a reading stands still kN. All 0: off
    seen (n,2): angles, loads alive. rule: (kN dead band of the load rule on the up-down part of X, seconds after which the sideways part has used up its allowance); 0 = no rule. stuck (4): leg, cylinder, sense of a jammed limiter, share of wide open (1 = wide open, where it passes the set flow at 14 bar and more with the root of the pressure; 2 = bypass V3 stuck open). dN: extra load shift. hold: 1 = whole machine locks at t=0
    returns: trip time, cause, peak per foot, settled per foot, height loss and movement of the body, lean, largest foot slip, largest fall of one foot"""
    n=len(N0); q=np.zeros(6); v=v0.copy(); L=np.zeros((n,3)); slip=np.zeros((n,3)); pk=N0.copy(); mean=np.zeros(n); nm_=0; old=np.zeros((n,3)); al=2*.05/45.; tt=-1.; why=0; ts=tshut; ft=N0.copy(); ff=N0.copy(); f1_=N0.copy(); f2_=N0.copy(); lp=N0.copy(); acc=np.zeros((n,4)); xl=np.zeros((n,3)); P0=np.zeros((n,3)); tn=0.; lS=0.; M0=np.zeros(3); S0=np.zeros(3); f=np.zeros(3); ra=0.; d=np.zeros(3); w=np.zeros(3); KT=np.zeros((n,3,2)); Dt=np.zeros((n,3)); off=0.; hloss=0.; leanm=0.; sk=0.; W_=0.; Pn=np.zeros((n,3)); on=np.ones(n); S=np.zeros(3); Mo=np.zeros(3)
    for j in range(n):
        W_+=N0[j]; S0[2]+=N0[j]; M0[0]+=rf[j,1]*N0[j]; M0[1]-=rf[j,0]*N0[j]
        for a in range(3):
            P0[j,a]=-J[j,2,a]*N0[j]
            for b in range(2): KT[j,a,b]=K[j,a,0]*TT[0,b]+K[j,a,1]*TT[1,b]+K[j,a,2]*TT[2,b]
        a11=KT[j,0,0]*TT[0,0]+KT[j,1,0]*TT[1,0]+KT[j,2,0]*TT[2,0]; a12=KT[j,0,1]*TT[0,0]+KT[j,1,1]*TT[1,0]+KT[j,2,1]*TT[2,0]; a22=KT[j,0,1]*TT[0,1]+KT[j,1,1]*TT[1,1]+KT[j,2,1]*TT[2,1]; de=a11*a22-a12*a12; Dt[j,0]=a22/de; Dt[j,1]=-a12/de; Dt[j,2]=a11/de
    it=0; tend=T; 
    while it*dt<tend:
        t=it*dt; S[:]=0.; Mo[:]=0.
        if ts<1e8: tend=min(T,ts+.6)
        last=t>tend-.25
        for j in range(n):
            r0,r1,r2=rf[j,0],rf[j,1],rf[j,2]
            w[0]=q[0]+q[4]*r2-q[5]*r1; w[1]=q[1]+q[5]*r0-q[3]*r2; w[2]=q[2]+q[3]*r1-q[4]*r0
            for a in range(3): w[a]+=J[j,a,0]*L[j,0]+J[j,a,1]*L[j,1]+J[j,a,2]*L[j,2]
            for a in range(3): d[a]=slip[j,a]-w[a]-(al*(w[a]-old[j,a])/dt if it>0 else 0.); old[j,a]=w[a]
            for a in range(3): f[a]=K[j,a,0]*d[0]+K[j,a,1]*d[1]+K[j,a,2]*d[2]
            f[2]+=N0[j]; Fn=f[0]*nn[0]+f[1]*nn[1]+f[2]*nn[2]; f1=f[0]*TT[0,0]+f[1]*TT[1,0]+f[2]*TT[2,0]; f2=f[0]*TT[0,1]+f[1]*TT[1,1]+f[2]*TT[2,1]; h=math.sqrt(f1*f1+f2*f2)
            if h>mu*max(Fn,0.):
                s1=-(Dt[j,0]*f1+Dt[j,1]*f2); s2=-(Dt[j,1]*f1+Dt[j,2]*f2); dn=0.
                for a in range(3): dn+=(KT[j,a,0]*s1+KT[j,a,1]*s2)*nn[a]
                lo=0.; hi=1.
                if Fn+dn<=0.: f[:]=0.
                else:
                    for _ in range(12):
                        x=.5*(lo+hi)
                        if h*(1-x)>mu*(Fn+x*dn): lo=x
                        else: hi=x
                    for a in range(3): f[a]+=(KT[j,a,0]*s1+KT[j,a,1]*s2)*hi
                for a in range(3): slip[j,a]+=(TT[a,0]*s1+TT[a,1]*s2)*hi
            for a in range(3): S[a]+=f[a]
            if f[2]>pk[j]: pk[j]=f[2]
            R0=r0+slip[j,0]-q[0]; R1=r1+slip[j,1]-q[1]; R2=r2+slip[j,2]-q[2]; Mo[0]+=R1*f[2]-R2*f[1]; Mo[1]+=R2*f[0]-R0*f[2]; Mo[2]+=R0*f[1]-R1*f[0]
            for a in range(3): Pn[j,a]=-(J[j,0,a]*f[0]+J[j,1,a]*f[1]+J[j,2,a]*f[2])
            if t<ts and hold==0:
                rmp=1. if lag<=0 else min(1.,t/lag); C=mode; sg=1.
                if osc>0 and t>=osc: C=Y
                if osc<0: sg=1. if (t*-osc)%1.<.5 else -1.
                for a in range(3):
                    c=C[j,a]; base=Li[j,a]
                    if c==0: L[j,a]+=base*dt; continue
                    if c==2: L[j,a]+=base*(1-rmp)*dt; continue
                    if c==3: L[j,a]+=(base+(X[j,a]*(1. if (rule[1]<=0 or t<rule[1]) else 0.)+X[j,3+a]*on[j])*rmp)*dt; continue
                    c*=sg; P=Pn[j,a]*1e3; ar=A_H if a==0 else A_K if a==1 else A_Y
                    if a==2: need=P*c/ar; sp=vx[2]
                    elif c>0: need=P/ar; sp=vl[a] if (a<2 and la[j]>0) else vx[a]
                    else: need=-P/ar-pr*(.27 if a==0 else .47); sp=vr[a]
                    dp=max(0.,(pr-need)/14e5); g_=math.sqrt(min(1.,dp))
                    if stuck[0]==j and stuck[1]==a and stuck[2]*c>0:
                        if a<2 and c<0: dp=max(0.,-need/14e5)      # oil out of the bore runs to tank, not from the rail (corrected after review C)
                        if stuck[3]>1.5: sp=vl[0]; g_=math.sqrt(min(1.,dp))      # bypass V3 stuck open: press-down flow, both ways
                        else: q_=(vx[0] if (a==0 and c>0) else sp)*stuck[3]*math.sqrt(dp); g_=max(g_,q_/sp)
                    L[j,a]+=(base*(1-rmp)+c*sp*g_*rmp)*dt
            sk=max(sk,math.sqrt(slip[j,0]**2+slip[j,1]**2+slip[j,2]**2)); ft[j]+=(f[2]-ft[j])*dt/(.015+dt); ff[j]+=(f[2]-ff[j])*dt/(.004+dt)
            if last: mean[j]+=f[2]
        if last: nm_+=1
        for a in range(3): v[a]+=dt*(S[a]-S0[a])/m; v[3+a]+=dt*(Mo[a]-M0[a])/I[a]
        for a in range(6): v[a]*=1-.5*dt; q[a]+=v[a]*dt
        tm=min(t,ts) if hold==0 else 0.; e0=q[0]-v0[0]*tm; e1=q[1]-v0[1]*tm; e2=q[2]-v0[2]*tm; hl=-(e0*U[0]+e1*U[1]+e2*U[2]); hloss=max(hloss,hl); off=max(off,math.sqrt(e0*e0+e1*e1)); ln_=math.sqrt(q[3]**2+q[4]**2); leanm=max(leanm,ln_)
        if tt<0 and hold==0 and t>=tn and (trip[2]>0 or rule[0]>0):
            tn+=.005; rS=-W_; froz=False
            for j in range(n):
                rS+=ft[j] if seen[j,1]>0 else N0[j]
                if seen[j,1]==0 and t>.03: froz=True
                if rule[0]>0:
                    me=ft[j] if seen[j,1]>0 else N0[j]; up=0.
                    for a in range(3): up-=(J[j,0,a]*U[0]+J[j,1,a]*U[1]+J[j,2,a]*U[2])*X[j,3+a]
                    on[j]=0. if (up>0 and me>Nex[j]+rule[0]) or (up<0 and me<Nex[j]-rule[0]) else 1.
            lS+=(rS-lS)*.5
            if trip[2]>0:
                if trip[7]>0 and (abs(lS)>trip[7] or (froz and abs(lS)>trip[8])): tt=t; why=8
                for j in range(n):
                    if tt>=0: break
                    lp[j]+=(ft[j]-lp[j])*.25
                    if seen[j,0]>0 and trip[0]>0:
                        for a in range(3):
                            u=0.
                            for b in range(3): u+=J[j,a,b]*(L[j,b]-(Pn[j,b]-P0[j,b])/Kc[j,b]-Li[j,b]*t)
                            w[a]=u
                        up=-(w[0]*U[0]+w[1]*U[1]+w[2]*U[2])+(.058e-3*((lp[j] if seen[j,1]>0 else N0[j])-N0[j])); y=w[0]*TY[j,0]+w[1]*TY[j,1]+w[2]*TY[j,2]; z=up
                        for k_,x_ in ((0,z),(1,y)):
                            de=x_-xl[j,k_]; xl[j,k_]=x_; acc[j,2*k_]=max(0.,acc[j,2*k_]+de-trip[1]*.005); acc[j,2*k_+1]=max(0.,acc[j,2*k_+1]-de-trip[1]*.005)
                            if (acc[j,2*k_]>trip[0] and not (la[j]>0 and k_==0)) or acc[j,2*k_+1]>trip[0]: tt=t; why=1
                        if tt>=0: break
                    if la[j]>0: ra=(ff[j]-f2_[j])/.010; f2_[j]=f1_[j]; f1_[j]=ff[j]
                    if seen[j,1]>0 and ((la[j]>0 and ff[j]+chain*ra>Nex[j]+10.) or (la[j]==0 and (ft[j]>Nex[j]+trip[2] or ft[j]+chain*(ft[j]-lp[j])/.015>Nex[j]+trip[3]))): tt=t; why=2; break
                if tt<0 and trip[4]>0 and ln_>trip[4]: tt=t; why=3
                if tt<0 and trip[5]>0 and math.sqrt(e0*e0+e1*e1)>trip[5]: tt=t; why=5
                if tt<0 and trip[6]>0 and abs(hl)>trip[6]: tt=t; why=6
                if tt>=0: ts=min(ts,tt+chain)
        it+=1
    return tt,why,pk,mean/max(nm_,1),hloss,off,leanm,sk,q
HIP=26.      # l/min, hip pair limiter, was 38 (repair 2); level walking uses 19
LAND=170.      # l/min, pressing down a landed leg
RODL=49.      # l/min, knee rod out while a leg lands (package B repair 4; was 19)
def speeds(kind,land=LAND,tol=1.05,hip=None,rod=None):
    """full cylinder speeds from the port limiters (+5 %): out, in, hip out of a leg just landed, m/s"""
    ko,yw=dict(slope=(38,22e-3),level=(66,59e-3))[kind]; vh=(hip or HIP)*LM/A_H; return np.array([vh,min(38*LM/A_K,19*LM/AR_K),yw])*tol,np.array([vh,ko*LM/A_K,yw])*tol,np.array([land*LM/A_H,min(38*LM/A_K,(rod or RODL)*LM/AR_K)])*tol
Z2=np.zeros((0,0))
def run(c,mode,kind,X=None,Y=None,osc=0.,T=1.6,tshut=1e9,lag=0.,trip=None,chain=.074,seen=None,rule=(0.,0.),stuck=(-1,0,0,0),hold=0,land=LAND,hip=None,mu=.7,v0=True,dt=2e-3,sp=None,rod=None):
    vx,vr,vl=sp or speeds(kind,land,hip=hip,rod=rod); n=c['n']; m=c['mass']/1e3; I=np.array([m*(6.8**2+4)/12,m*(9.6**2+4)/12,m*(9.6**2+6.8**2)/12]); md=np.asarray(mode,float)
    return sim(c['rf'],c['N0'],c['Nex'],c['K'],c['J'],c['Kc'],c['T'],c['U'],c['nn'],c['TT'],c['la'],c['Li'] if v0 else c['Li']*0,c['v0'] if v0 else c['v0']*0,md,np.zeros((n,6)) if X is None else X,vx,vr,vl,md if Y is None else np.asarray(Y,float),osc,I,m,mu,dt,T,tshut,lag,np.zeros(9) if trip is None else trip,chain,np.ones((n,2)) if seen is None else seen,np.array(rule,float),np.array(stuck,float),300e5,0.,hold)
def left(c,r):
    q=r[8]; g2=c['gc']+q[:3]; return mrg(c['F'],g2,ACC)-ERR
if __name__=='__main__':
    t=time.time(); L_=poses('level'); S_=poses('slope'); print(len(L_),len(S_),time.time()-t); c=L_[1]; t=time.time(); r=run(c,np.zeros((c['n'],3)),'level'); print('compile',time.time()-t,r[2],c['N0'],r[8]); t=time.time(); [run(c,np.ones((c['n'],3)),'level') for _ in range(200)]; print((time.time()-t)/200)
