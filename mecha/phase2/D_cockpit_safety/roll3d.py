"""Roll-over of the whole machine in three dimensions, any direction. Rigid body with crushable contact points on hard flat ground (A), slope by tilting gravity.
Contact: elastic to a crush force, then constant force (plastic, no spring-back of the crushed part); Coulomb friction. Geometry and masses from params.yaml, arm shape from package C arm.py (both read only).
Imported by frame_study.py, which runs the cases. `python roll3d.py` prints the checks against closed formulas and against the plane model in calc.py. About 15 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('NUMBA_CACHE_DIR',os.environ.get('MECHA_SCRATCH','/tmp')+'/numba')
import sys,math,json,io,contextlib,pathlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/'common'),str(H.parent/'C_mining_tool')]
from machine import M,f
with contextlib.redirect_stdout(io.StringIO()): import arm as AR
from numba import njit
G=9.81; C=M(); MT=float(C['max_mass_kg']); AX=np.array(C['slew']['axis'],float); g=C['leg_geometry']; RF=math.sqrt(C['foot_area_m2']/math.pi); SIP=np.array([.80,1.15,3.57]); HIPY=1.90
CAB=dict(x=(0.,1.75),y=(.45,1.85),z=(3.05,4.80))      # cab outline of package D and package A together (A sets it 50 mm back)
# -------------------------------------------------------- masses, centre of mass, inertia
SZ={'leg':(1.2,2.5,1.2),'hip frame':(10.4,2.1,.86),'torso':(2.6,2.2,1.3),'cab':(1.7,1.4,1.8),'cutting':(1.,1.,3.),'stick':(1.6,.6,.8),'boom':(2.6,.9,2.6),'brace':(2.5,.5,1.5),'ballast':(2.8,1.6,.14)}      # box sizes for own inertia (A)
def slewp(p,psi,sl=True):
    p=np.array(p,float); 
    if not sl or not psi: return p
    q=p.copy(); d=p[...,:2]-AX; c,s=math.cos(psi),math.sin(psi); q[...,0]=AX[0]+c*d[...,0]-s*d[...,1]; q[...,1]=AX[1]+s*d[...,0]+c*d[...,1]; return q
def mass(extra=(),ballast=None,total=MT,psi=0.,drop=()):
    """extra: (kg, position, box size). ballast kg replaces the list value. The list is scaled to `total` like the common loader (growth), extras are not scaled"""
    m,p,b=[],[],[]
    for i in C['masses']:
        if any(i['name'].startswith(d) for d in drop): continue
        kg=i['kg'] if not i['name'].startswith('ballast') or ballast is None else ballast; m.append(kg); p.append(slewp(i.get('pos_walk',i['pos']),psi,i.get('slews'))); b.append(next((v for k,v in SZ.items() if i['name'].startswith(k)),(1.,1.,.8)))
    m=np.array(m,float); xk=sum(e[0] for e in extra)
    if total: m*=(total-xk)/m.sum()
    m=np.r_[m,[e[0] for e in extra]]; p=np.array(p+[e[1] for e in extra],float); b=np.array(b+[e[2] for e in extra],float); cg=m@p/m.sum(); d=p-cg; J=np.zeros((3,3))
    for k in range(len(m)): J+=m[k]*((d[k]@d[k])*np.eye(3)-np.outer(d[k],d[k])+np.diag([b[k,1]**2+b[k,2]**2,b[k,0]**2+b[k,2]**2,b[k,0]**2+b[k,1]**2])/12)
    return m.sum(),cg,J
# -------------------------------------------------------- contact points
def legpt(reach=None,zh=None):
    d,z=reach or g['nominal_reach_m'],zh or g['femur_joint_height_m']; L=math.hypot(d,z); a=math.atan2(-z,d)+math.acos((g['femur_m']**2+L*L-g['tibia_m']**2)/(2*g['femur_m']*L)); return HIPY+g['femur_m']*math.cos(a),z+g['femur_m']*math.sin(a),HIPY+d
KY,KZ,FY=legpt()
NAMES=['feet','knees','coxae','hip frame','machinery','torso','cab','arm','rake','roll frame']; ID={n:i for i,n in enumerate(NAMES)}
def points(frame=(),psi=0.,kneecap=5e5,armcap=8e5,fcap=1.2e6,fk=2e7,gone=(),q=None):
    """rows x,y,z, crush force N, stiffness N/m, group, leg index (-1: none). frame: list of (x,y,z[,cap])"""
    P=[]
    def a(n,x,y,z,cap,k=1.5e7,leg=-1): P.append((x,y,z,cap,k,ID[n],leg))
    for i,l in enumerate(C['legs']):
        if l['id'] in gone: continue
        x,y=l['foot']; s=1 if y>0 else -1
        for t in np.arange(8)*math.pi/4: a('feet',x+RF*math.cos(t),y+RF*math.sin(t),0.,2.5e5,7e6,i)
        for dx in (-.2,.2): a('knees',x+dx,s*(KY+.27),KZ,kneecap/2,1.5e7,i); a('knees',x+dx,s*KY,KZ+.27,kneecap/2,1.5e7,i)
    for l in C['legs']:
        x,y=l['foot']; s=1 if y>0 else -1
        for dx in (-.4,.4): a('coxae',x+dx,s*2.25,2.38,6e5); a('coxae',x+dx,s*2.15,1.35,6e5)
    for x in (-5.5,4.85):
        for y in (-1.05,1.05): a('hip frame',x,y,1.27,1.5e6); a('hip frame',x,y,2.13,1.5e6)
    for x,y,z in ((-4.4,1,3.15),(-4.,1,3.15),(-1.8,.65,2.95)):
        for s in (1,-1): a('machinery',x,s*y,z,1.5e5,5e6)
    S=[]
    for x in (-.5,2.1): S+=[('torso',x,-1.1,3.55,1e6),('torso',x,-1.1,2.35,1e6)]
    S+=[('torso',2.1,.3,3.55,1e6)]
    for x in CAB['x']:
        for y in CAB['y']:
            for z in CAB['z']: S.append(('cab',x,y,z,8e5))
    q=AR.ik(3.2,2.8,-90+0.) if q is None else q
    qq=(AR.ik(3.2,2.8) if q is None else q); B=AR.body3(qq,0.)
    for n,(p,hd) in B.items():
        if n=='drum': S+=[('arm',*p[j],armcap/3) for j in range(0,len(p),4)]
        else:
            L=len(p)//3; ax=p[2*L-1]-p[L]; ax/=np.linalg.norm(ax); nn=np.array([-ax[2],0,ax[0]])
            for j in (0,L//2,L-1):
                for r in (0,2):
                    for sg in (1,-1): 
                        v=p[r*L+j]+sg*hd*nn+np.array([0,(-.1 if r==0 else .1),0]); S.append(('arm',*v,armcap/3))
    for x,z in ((1.8,2.95),(3.2,3.25),(4.2,1.1)): S.append(('rake',x,-1.37,z,2e5))
    for n,x,y,z,cap in S: v=slewp([x,y,z],psi); a(n,*v,cap)
    for fr in frame: a('roll frame',fr[0],fr[1],fr[2],fr[3] if len(fr)>3 else fcap,fk)
    Q=np.array(P,float); CD=np.zeros((len(Q),3)); j=len(Q)-len(frame)
    for i,fr in enumerate(frame):
        if len(fr)>4: CD[j+i]=fr[4]
    return (Q,CD) if len(frame) and len(frame[0])>4 else Q
# -------------------------------------------------------- integrator
@njit(cache=True)
def run(P,CD,m,cg,J,sx,sz,dx,dy,th0,w0,T,dt,mu,weak,sip,tau,v0):
    """dx,dy: tipping direction (unit, also downhill); sx,sz: gravity along downhill and down; th0 start tilt; w0 start rate; weak[leg]: tilt (rad) beyond which that leg carries nothing (-1 from the start, 9 never)
    returns histories: group peak force, group work, frame snapshot, max seat acceleration, final state"""
    n=P.shape[0]; ax=np.array([-dy,dx,0.]); K=np.array([[0.,-ax[2],ax[1]],[ax[2],0.,-ax[0]],[-ax[1],ax[0],0.]]); R=np.eye(3)+math.sin(th0)*K+(1-math.cos(th0))*(K@K)
    r=np.empty((n,3)); 
    for i in range(n):
        for a in range(3): r[i,a]=P[i,a]-cg[a]
    zz=np.empty(n)
    for i in range(n): zz[i]=R[2,0]*r[i,0]+R[2,1]*r[i,1]+R[2,2]*r[i,2]
    x=np.array([0.,0.,-zz.min()]); w=ax*w0; ip=np.argmin(zz); pr=R@r[ip]; v=np.array([-(w[1]*pr[2]-w[2]*pr[1]),-(w[2]*pr[0]-w[0]*pr[2]),-(w[0]*pr[1]-w[1]*pr[0])])+np.array([dx*v0,dy*v0,0.])
    Ji=np.linalg.inv(J); ps=np.zeros(n); gf=np.zeros(10); gw=np.zeros(10); wk=np.zeros(n); fpk=np.zeros(n); snap=np.zeros((n,3)); snapu=np.zeros(3); best=0.; al=np.zeros(3); amax=0.; aw=0.; asv=np.zeros(3); fr=np.zeros((n,3)); on=np.zeros(3); ac=np.zeros(3); rs=np.array([sip[0]-cg[0],sip[1]-cg[1],sip[2]-cg[2]]); tcab=-1.; umax=th0; vlat=0.; tr=np.zeros((400,8)); ns=int(T/dt); every=max(1,ns//400); sr=0.; ncon=0; sit=0.; k1=0.
    for s in range(ns):
        F=np.array([m*sx*dx,m*sx*dy,-m*sz]); Tq=np.zeros(3); gt=np.zeros(10); tilt=math.acos(min(1.,max(-1.,R[2,2])))
        for i in range(n):
            lg=int(P[i,6])
            if lg>=0 and tilt>weak[lg]: ps[i]=0.; fr[i]=0.; continue
            a0=R[0,0]*r[i,0]+R[0,1]*r[i,1]+R[0,2]*r[i,2]; a1=R[1,0]*r[i,0]+R[1,1]*r[i,1]+R[1,2]*r[i,2]; a2=R[2,0]*r[i,0]+R[2,1]*r[i,1]+R[2,2]*r[i,2]
            pen=-(x[2]+a2)
            if pen<=ps[i]: fr[i]=0.; continue
            k=P[i,4]; fn=k*(pen-ps[i]); cp=P[i,3]
            if CD[i,0]>0:                                                    # crush force depends on the direction of the ground in body axes
                cp=1/math.sqrt((R[2,0]/CD[i,0])**2+(R[2,1]/CD[i,1])**2+(R[2,2]/CD[i,2])**2)
            vx=v[0]+w[1]*a2-w[2]*a1; vy=v[1]+w[2]*a0-w[0]*a2; vz=v[2]+w[0]*a1-w[1]*a0
            if fn>cp: 
                d=max(0.,pen-cp/k-ps[i]); wk[i]+=cp*d; ps[i]+=d; fn=cp
            vt=math.sqrt(vx*vx+vy*vy); c=mu*fn/max(vt,.03); f0,f1=-c*vx,-c*vy
            fr[i,0]=f0; fr[i,1]=f1; fr[i,2]=fn; F[0]+=f0; F[1]+=f1; F[2]+=fn; Tq[0]+=a1*fn-a2*f1; Tq[1]+=a2*f0-a0*fn; Tq[2]+=a0*f1-a1*f0
            gi=int(P[i,5]); gt[gi]+=fn; fpk[i]=max(fpk[i],fn)
        for q in range(10): gf[q]=max(gf[q],gt[q])
        if gt[6]>0 and tcab<0: tcab=s*dt
        if gt[9]>best:
            best=gt[9]; snapu=R[2].copy()
            for i in range(n):
                for a in range(3): snap[i,a]=R[0,a]*fr[i,0]+R[1,a]*fr[i,1]+R[2,a]*fr[i,2]
        wb=R.T@w; Tb=R.T@Tq; Jw=J@wb; ab=Ji@(Tb-np.array([wb[1]*Jw[2]-wb[2]*Jw[1],wb[2]*Jw[0]-wb[0]*Jw[2],wb[0]*Jw[1]-wb[1]*Jw[0]])); al=R@ab
        for a in range(3): ac[a]=F[a]/m
        ps_=R@rs; c1=np.array([w[1]*ps_[2]-w[2]*ps_[1],w[2]*ps_[0]-w[0]*ps_[2],w[0]*ps_[1]-w[1]*ps_[0]])
        at=np.array([ac[0]-sx*dx+al[1]*ps_[2]-al[2]*ps_[1]+w[1]*c1[2]-w[2]*c1[1],ac[1]-sx*dy+al[2]*ps_[0]-al[0]*ps_[2]+w[2]*c1[0]-w[0]*c1[2],ac[2]+sz+al[0]*ps_[1]-al[1]*ps_[0]+w[0]*c1[1]-w[1]*c1[0]])
        b=R.T@at; q=dt/tau
        for a in range(3): asv[a]+=q*(b[a]-asv[a])
        amag=math.sqrt(asv[0]**2+asv[1]**2+asv[2]**2)
        if amag>amax: amax=amag; on=asv.copy()
        v+=dt*ac; w+=dt*al; x+=dt*v
        W=np.array([[0.,-w[2],w[1]],[w[2],0.,-w[0]],[-w[1],w[0],0.]]); wn=math.sqrt(w[0]**2+w[1]**2+w[2]**2)*dt
        if wn>1e-14: W=W*dt; R=R+(math.sin(wn)/wn)*(W@R)+((1-math.cos(wn))/(wn*wn))*(W@(W@R))
        if s%200==0:
            R[0]/=math.sqrt((R[0]**2).sum()); R[1]-=(R[0]@R[1])*R[0]; R[1]/=math.sqrt((R[1]**2).sum()); R[2]=np.array([R[0,1]*R[1,2]-R[0,2]*R[1,1],R[0,2]*R[1,0]-R[0,0]*R[1,2],R[0,0]*R[1,1]-R[0,1]*R[1,0]])
        umax=max(umax,tilt); sr+=dt*(w[0]*ax[0]+w[1]*ax[1])
        if s%every==0 and s//every<400:
            j=s//every; tr[j,0]=s*dt; tr[j,1]=tilt; tr[j,2]=x[2]; tr[j,3]=gt[9]; tr[j,4]=gt[6]; tr[j,5]=math.sqrt((w*w).sum()); tr[j,6]=gt[1]; tr[j,7]=math.sqrt((v*v).sum())
    for i in range(n): gw[int(P[i,5])]+=wk[i]
    e=.5*m*(v@v)+.5*(w@(R@(J@(R.T@w))))
    return gf,gw,fpk,wk,snap,snapu,amax,on,tcab,umax,sr,e,tr,R,ps
def balance(P,cg,d,al):
    """smallest tilt about the horizontal axis square to d at which the weight passes the lowest point; feet of removed legs are already out of P"""
    for th in np.radians(np.arange(0,120,.05)):
        c,s=math.cos(th),math.sin(th); r=P[:,:3]-cg; rd=r[:,0]*d[0]+r[:,1]*d[1]; z=-rd*s+r[:,2]*c; h=rd*c+r[:,2]*s; lo=z<z.min()+1e-3; px=h[lo].max(); pz=z.min()
        if -pz*math.sin(al)-px*math.cos(al)>0: return th
    return None
def go(PP,mcj,phi,al,w0=.05,T=6.,dt=4e-4,mu=.7,weak=None,th0=None,tau=.01,sip=SIP,v0=0.):
    P,CD=(PP if isinstance(PP,tuple) else (PP,np.zeros((len(PP),3)))); m,cg,J=mcj; d=(math.cos(phi),math.sin(phi)); wk=np.full(8,9.) if weak is None else np.array(weak,float)
    if th0 is None: th0=balance(P,cg,d,al)+1e-3
    o=run(P,CD,m,np.array(cg),J,G*math.sin(al),G*math.cos(al),d[0],d[1],th0,w0,T,dt,mu,wk,np.array(sip,float),tau,v0)
    R=o[13]; return dict(force={n:o[0][i]/1e3 for n,i in ID.items()},work={n:o[1][i]/1e3 for n,i in ID.items()},pk=o[2]/1e3,wk=o[3]/1e3,crush=o[14]*1e3,snap=o[4]/1e3,up=o[5],acc=o[6]/G,accv=o[7]/G,tcab=o[8],tilt=math.degrees(o[9]),turn=math.degrees(o[10]),Ekin=o[11]/1e3,tr=o[12],R=R,th0=math.degrees(th0),P=P)
if __name__=='__main__':
    mcj=mass(); print(f'mass {mcj[0]:.0f} kg, centre {np.round(mcj[1],2)}, inertia roll/pitch/yaw {np.round(np.diag(mcj[2])/1e3)} t m2; knee {KY:.2f}, {KZ:.2f}')
    # check 1: a block that tips about an edge and lands flat: speed from energy, and lost energy, closed form
    P=np.array([(x,y,z,5e7,5e8,0,-1) for x in (-1,1) for y in (-1,1) for z in (0,4.)],float); J=1000/12*np.diag([4+16,4+16,8.]); cg=np.array([0,0,2.])
    o=go(P,(1000.,cg,J),math.pi/2,0.,w0=.05,T=2.5,dt=2e-5); I=J[0,0]+1000*5; E=.5*I*.05**2+1000*G*(math.sqrt(5)-1); i=np.argmax(o['tr'][:,5]); print(f'check 1, tipping block: speed at landing {o["tr"][i,5]:.3f} rad/s, energy formula {math.sqrt(2*E/I):.3f}')
    for dt in (8e-4,4e-4,2e-4,1e-4):
        for w0 in (.05,): o=go(points(),mcj,math.pi/2,math.radians(10),w0=w0,dt=dt,T=5.); print(f'check 2, no roll frame, 10 deg, cab downhill, step {dt*1e3:.1f} ms: cab force {o["force"]["cab"]:.0f} kN, cab work {o["work"]["cab"]:.0f} kJ, knees {o["work"]["knees"]:.0f} kJ, turned {o["turn"]:.0f} deg, energy left {o["Ekin"]:.0f} kJ')
