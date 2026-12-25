"""Review B, recheck 1: own whole-machine statics: foot loads from equilibrium on equal springs (least norm, no foot pulls), section forces of the spine 1.35 m ahead of a station.
Positions from ground level, X ahead, Y left. Masses read as data from params.yaml."""
import yaml,numpy as np,math,pathlib
H=pathlib.Path(__file__).resolve().parent; M=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml'))['machine']; NOM={q['id']:np.array(q['foot'],float) for q in M['legs']}; IDS=list(NOM)
kg=np.array([q['kg'] for q in M['masses']],float); pos=np.array([q.get('pos_walk',q['pos']) for q in M['masses']],float); CG=(kg[:,None]*pos).sum(0)/kg.sum(); HP=1.70
def share(P,q,W):
    """vertical foot loads for feet P (n,2), resultant through q"""
    on=np.ones(len(P),bool); N=np.zeros(len(P))
    while on.sum()>=3:
        A=np.c_[np.ones(on.sum()),P[on]].T; x=np.linalg.lstsq(A,np.array([W,W*q[0],W*q[1]]),rcond=None)[0]
        if np.linalg.norm(A@x-np.array([W,W*q[0],W*q[1]]))>1e-3*W: return None
        if x.min()>=0: N[:]=0; N[on]=x; return N
        i=np.where(on)[0]; on[i[x<0]]=False
    return None
def state(ids,off,az,tn,W,shift,up,k=1.):
    """ids of standing feet, off: foot offsets along X per id. Returns dict id -> (N, Hx, Hy) on the foot, and function for section forces"""
    u=np.array([math.cos(az),math.sin(az)]); P=np.array([NOM[i]+[off[i],0] for i in ids]); b=np.array([shift,0.])-up*u; q=CG[:2]+b+(CG[2])*tn*u; N=share(P,q,W)
    if N is None: return None
    N=N*k; F=np.c_[-tn*u[0]*N,-tn*u[1]*N,N]; w=kg*W/kg.sum()*k
    def sec(xc):
        f=np.zeros(3); m=np.zeros(3); c=np.array([xc,0,HP])
        for p,wi in zip(pos,w):
            if p[0]>xc: G=wi*np.array([tn*u[0],tn*u[1],-1.]); f+=G; m+=np.cross(p-c,G)
        for i,p,g in zip(ids,P,F):
            if NOM[i][0]>xc: f+=g; m+=np.cross(np.array([p[0]-b[0],p[1]-b[1],0.])-c,g)
        return f,m
    return dict(zip(ids,F)),{i:p-b for i,p in zip(ids,P)},sec
