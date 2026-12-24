"""Review E, own gait and support geometry. Reads numbers from params.yaml only; no project calculation module is imported.
Frames: world z up. Ground plane tilted `deg`, uphill azimuth `az` seen from the heading. Body frame origin on the ground under the hip frame centre, as in params.
Leg i swings during [k, k+sig] of its phase k; body advance per phase a = stride/(N-sig). sig = 1 repeats package E's convention, sig = swing/(swing+transfer) is the real timing."""
import math,yaml,pathlib; import numpy as np
P=yaml.safe_load(open(pathlib.Path(__file__).resolve().parents[3]/'00_master/params.yaml')); M=P['machine']; G=9.81
IDS=[l['id'] for l in M['legs']]; FT=np.array([l['foot'] for l in M['legs']],float); SIDE=np.sign(FT[:,1]); LG=M['leg_geometry']; COXA,FEM,TIB,ZH=LG['coxa_m'],LG['femur_m'],LG['tibia_m'],LG['femur_joint_height_m']; YAWY=1.45
_m=np.array([x['kg'] for x in M['masses']],float); _p=np.array([x.get('pos_walk',x['pos']) for x in M['masses']],float)
ITEM=_m.sum(); CG=(_m[:,None]*_p).sum(0)/ITEM; MASS=float(M['max_mass_kg'])
_d=_p-CG; INERT=np.array([(_m*(_d[:,1]**2+_d[:,2]**2)).sum(),(_m*(_d[:,0]**2+_d[:,2]**2)).sum(),(_m*(_d[:,0]**2+_d[:,1]**2)).sum()])*MASS/ITEM/1e3    # t m2, point masses
BACK=-M['gait']['body_shift_xy_per_phase'][0][0]; W1=[p for p in M['gait']['phases']]; PAIR=M['gait_level']['pairs']
seq=lambda s:[[x] for x in s.split()]
AFT=W1[::-1]; CRAB=seq('L1 L2 R3 R4 L4 L3 R2 R1'); TURN=seq('L1 L2 L3 L4 R4 R3 R2 R1')
SIGP=M['gait_level']['swing_s']/(M['gait_level']['swing_s']+M['gait_level']['transfer_s']); ERR=.05; ACC=.05
r3=lambda x:round(float(x),3)
def ground(deg,az):
    """ground basis: e1 heading, e2 left, n normal, and u = horizontal uphill unit vector"""
    t=math.tan(math.radians(deg)); a=math.radians(az); g=t*np.array([math.cos(a),math.sin(a)]); n=np.array([-g[0],-g[1],1.]); n/=np.linalg.norm(n)
    e1=np.array([1,0,g[0]]); e1/=np.linalg.norm(e1); return g,np.stack([e1,np.cross(n,e1),n],1)
def bodyrot(deg,az,lev):
    """body tilted by (deg-lev) in the slope direction, heading kept"""
    return ground(max(0.,deg-lev),az)[1]
def margin(F,c,acc=ACC):
    """own support margin: hull by gift of all pairs; distance inside each edge less acc x height above that edge"""
    n=len(F)
    if n<3: return -9.
    best=9e9
    for i in range(n):
        for j in range(n):
            if i==j: continue
            e=F[j,:2]-F[i,:2]; L=math.hypot(*e)
            if L<1e-6: continue
            nrm=np.array([-e[1],e[0]])/L; s=(F[:,:2]-F[i,:2])@nrm
            if s.min()<-1e-6: continue
            t=min(1,max(0,((c[:2]-F[i,:2])@e)/L/L)); z=F[i,2]+t*(F[j,2]-F[i,2]); best=min(best,(c[:2]-F[i,:2])@nrm-acc*(c[2]-z))
    return best
def share(F,c,W):
    """least-norm vertical loads, negative feet removed one by one"""
    on=np.ones(len(F),bool)
    while on.sum()>=3:
        A=np.vstack([np.ones(on.sum()),(F[on,:2]-c[:2]).T]); N=np.linalg.pinv(A)@np.array([W,0,0])
        if N.min()>=-1e-9: out=np.zeros(len(F)); out[on]=N; return out
        k=np.where(on)[0][np.argmin(N)]; on[k]=False
    return None
class Gait:
    def __init__(s,order,stride,dirn=0.,turn=0.,deg=0.,az=0.,sig=1.,shift=0.,lev=5.,start=False,end=None):
        s.o,s.N,s.S,s.dir,s.turn,s.deg,s.az,s.sig,s.sh,s.lev,s.start,s.end=order,len(order),stride,math.radians(dirn),math.radians(turn),deg,az,sig,shift,lev,start,end
        s.g,s.E=ground(deg,az); s.R=bodyrot(deg,az,lev); s.k0=[next(k for k,p in enumerate(order) if i in p) for i in IDS]
        s.nom=FT-FT.mean(0); s.c0=FT.mean(0)+np.array([BACK,0])      # feet about their centre; that centre in body coordinates
    def path(s,t):
        if s.start: t=max(t,0.); t=t-min(t,s.N)/2
        if s.end is not None: T=s.end; t0=t; t=min(t0,T)-max(0.,min(t0,T)-(T-s.N))/2 if not s.start else t
        a=s.S/(s.N-s.sig)*t; return a*np.array([math.cos(s.dir),math.sin(s.dir)]),s.turn/s.N*t
    def foot(s,i,land):
        """ground position of a foot that landed at time `land` (<=0 at a start: the square stance)"""
        if s.start and land<=0: tm=0.
        elif s.end is not None and land+s.N-1>=s.end: tm=s.end
        else: tm=land+(s.N-s.sig)/2
        q,psi=s.path(tm); c,d=math.cos(psi),math.sin(psi); x=s.nom[i]; p=q+np.array([c*x[0]-d*x[1],d*x[0]+c*x[1]]); return s.E[:,0]*p[0]+s.E[:,1]*p[1]
    def pose(s,t,up=()):
        """feet (world), centre of mass, body rotation and leg data at time t. up: legs in the air"""
        ids=[i for i in range(8) if IDS[i] not in up]; F=[]
        for i in ids:
            k=math.floor((t-s.k0[i]-s.sig)/s.N+1e-9)*s.N+s.k0[i]+s.sig; F.append(s.foot(i,k))
        F=np.array(F); q,psi=s.path(t); cz=np.array([[math.cos(psi),-math.sin(psi),0],[math.sin(psi),math.cos(psi),0],[0,0,1]])
        # body rotation: tilt fixed to the slope, heading psi about the body normal
        R=s.R@cz; u=s.g/np.hypot(*s.g) if s.deg>0 else np.zeros(2); b=s.E[:,0]*q[0]+s.E[:,1]*q[1]; b=b+np.array([*(s.sh*u),0.])
        v=(F-b)@R; b=b+np.array([0,0,(v[:,2].max()+v[:,2].min())/2/R[2,2]])
        O=b-R@np.array([*s.c0,0]); c=O+R@CG; B=(F-O)@R; return dict(ids=ids,F=F,c=c,R=R,B=B,n=s.E[:,2],O=O)
    def events(s,n0,n1):
        for k in range(n0,n1):
            up=s.o[k%s.N]
            for x in (0.,s.sig/2,s.sig-1e-6): yield k+x,up,None
            if s.sig<1: yield k+s.sig+1e-6,(),up                       # just landed: eight feet, `up` not yet loaded
            yield k+1-1e-6 if s.sig<1 else k+1-1e-6,(up if s.sig==1 else ()),None
def legpose(B,i):
    """yaw, reach from hip pin, depth below hip pin"""
    v=B[:2]-np.array([FT[i,0],SIDE[i]*YAWY]); rho=math.hypot(*v); return math.degrees(math.atan2(v[0],abs(v[1]))),rho-COXA,ZH-B[2],rho
def sweep(mk,n0,n1,W=MASS*G/1e3):
    """mk: list of gaits. lowest standing margin, lowest after losing one more leg, worst foot loads, leg ranges"""
    o=dict(stand=9.,lost=9.,foot=0.,foot_lost=0.); rg=dict(yaw=[9e9,-9e9],reach=[9e9,-9e9],depth=[9e9,-9e9])
    for g in mk:
        for t,up,_ in g.events(n0,n1):
            p=g.pose(t,up); F,c=p['F'],p['c']; m=margin(F,c)-ERR
            if m<o['stand']: o['stand']=m; o['at']=[g.deg,g.az,round(t,2),'+'.join(up)]
            N=share(F,c,W); o['foot']=max(o['foot'],N.max()*1.3 if N is not None else 9e9)
            for j in range(len(F)):
                K=np.delete(F,j,0); m=margin(K,c)-ERR
                if m<o['lost']: o['lost']=m; o['lost_at']=[g.deg,g.az,round(t,2),'+'.join(up)+' up, lose '+IDS[p['ids'][j]]]
                h=ACC*(c[2]-K[:,2].mean()); u=-g.g/np.hypot(*g.g) if g.deg else np.array([1.,0]); 
                for d in ([u] if g.deg else [np.array(x_,float) for x_ in ((1,0),(-1,0),(0,1),(0,-1))]):
                    N=share(K,np.r_[c[:2]+h*d,c[2]],W); o['foot_lost']=max(o['foot_lost'],N.max() if N is not None else 9e9)
            for j,i in enumerate(p['ids']):
                y,r,d,_r=legpose(p['B'][j],i)
                for k,x in (('yaw',y),('reach',r),('depth',d)): rg[k]=[min(rg[k][0],x),max(rg[k][1],x)]
    o={k:(r3(v) if isinstance(v,float) else v) for k,v in o.items()}; o['range']={k:[r3(x) for x in v] for k,v in rg.items()}; return o
