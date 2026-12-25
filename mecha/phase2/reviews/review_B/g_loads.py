"""Review B, recheck 1: own leg statics for the new linkage (knee cylinder base 1.66 m) and own load sets. Axes r, t, z at the hip pin. N, m."""
import numpy as np,json,math,pathlib
H=pathlib.Path(__file__).resolve().parent; ZH=1.70; FEM,TIB=2.0,1.8; LH=(1.133,1.143+.59+.01); LK=(1.295,1.305+.64+.01); AH=2*math.pi/4*.19**2
def leg(r,z,Fr,Ft,Fz):
    """r foot reach from hip pin, z ankle below hip pin (positive)"""
    r,z,Fr,Ft,Fz=[np.asarray(x,float).ravel() for x in np.broadcast_arrays(r,z,Fr,Ft,Fz)]; L=np.hypot(r,z); th=np.arctan2(-z,r)+np.arccos(np.clip((FEM**2+L**2-TIB**2)/(2*FEM*L),-1,1)); u=np.array([np.cos(th),np.sin(th)]); n=np.array([-u[1],u[0]]); k=FEM*u; f=np.array([r,-z]); v=(f-k)/TIB; w=np.array([-v[1],v[0]]); F=np.array([Fr,Fz])
    m=lambda a,b:a[0]*b[1]-a[1]*b[0]; g=math.radians
    b=.60*np.array([[math.cos(g(65))],[math.sin(g(65))]]); lug=1.6*u; e=lug-b; Lh=np.hypot(*e); e=e/Lh; Fh=-m(f,F)/m(lug,e)
    kb=k-1.66*(math.cos(g(12.5))*u+math.sin(g(12.5))*n); kl=k+.52*(math.cos(g(7.5))*v+math.sin(g(7.5))*w); q=kl-kb; Lk=np.hypot(*q); q=q/Lk; Fk=-m(f-k,F)/m(kl-k,q)
    return dict(r=r,z=z,Fr=Fr,Ft=Ft,Fz=Fz,u=u,n=n,v=v,w=w,k=k,f=f,eh=e,Lh=Lh,Fh=Fh,ek=q,Lk=Lk,Fk=Fk,kb=kb,kl=kl)
def pick(p,m): return {k:(v[...,m] if isinstance(v,np.ndarray) else v) for k,v in p.items()}
def stroke(p): return (p['Lh']>LH[0])&(p['Lh']<LH[1])&(p['Lk']>LK[0])&(p['Lk']<LK[1])
def grid(N,k,reach=(1.30,1.87),drop=.93,nr=13,nd=25,na=36):
    r,d,a=[x.ravel() for x in np.meshgrid(np.linspace(*reach,nr),np.linspace(-drop,drop,nd),np.arange(na)*2*np.pi/na,indexing='ij')]; ok=np.hypot(r,ZH+d)<3.78; r,d,a=r[ok],d[ok],a[ok]; p=leg(r,ZH+d,k*N*np.cos(a),k*N*np.sin(a),N); p['a']=a; return pick(p,stroke(p))
def W4(N=373e3,k=.384,rule=True,own_dir=True,outline=True):
    """E's released poses (read as data), with placing error 0.05 m and 0.15 m rough ground at the corners. own_dir: each pose with the push direction of its own row; otherwise any direction. rule: hip pressure at N not above 0.787 bar per kN"""
    Z=np.load(H.parents[1]/'G_leg_structure/poses_released.npz'); Q=np.concatenate([Z[x] for x in Z]).astype(float); Q=Q[Q[:,2]>20]; a=np.arctan2(Q[:,4],Q[:,3]); a[np.hypot(Q[:,3],Q[:,4])<1e-6]=9.; P=[]
    E=np.array([[float(x) for x in l.split(',')[-5:-2]] for l in open(H.parents[1]/'E_controls_sensors/pose_envelope_poses.csv').read().splitlines()[1:]]); ea=np.arccos(np.clip(E[:,2]/k,-1,1)); Q=np.r_[np.c_[Q[:,:2],a],np.c_[E[:,:2],ea]] if outline else np.c_[Q[:,:2],a]; Q=np.unique(np.round(Q,2),axis=0); Q=np.r_[Q,Q[Q[:,2]<8]*[1,1,-1]]      # angle 9 = level ground, load vertical
    if not own_dir: c=np.unique(np.round(Q[:,:2]/.04)*.04,axis=0); A=np.arange(24)*np.pi/12; Q=np.array([(x,y,b) for x,y in c for b in A])
    for dr,dz in [(0,0)]+[(x,y) for x in(-.05,.05) for y in(-.15,.15)]:
        r,z=Q[:,0]+dr,np.clip(Q[:,1]+dz,.77,2.63); m=np.hypot(r,z)<3.78; h=np.where(Q[m,2]>8,0.,k*N); p=leg(r[m],z[m],h*np.cos(Q[m,2]),h*np.sin(Q[m,2]),N); p['a']=Q[m,2]; ok=stroke(p)
        if rule: ok&=p['Fh']/AH/1e5<=280/356*N/1e3
        P.append(pick(p,ok))
    return {q:np.concatenate([p[q] for p in P],-1) for q in P[0]}
if __name__=='__main__':
    Z=np.load(H.parents[1]/'G_leg_structure/poses_released.npz')
    for x in Z: q=Z[x]; i=q[:,2].argmax(); print(x,len(q),'max N',q[i], 'max shear ratio',round(float((np.hypot(q[:,3],q[:,4])/np.maximum(q[:,2],20)).max()),3))
    for n,p in (('W1',grid(263e3,.47)),('W4 own dir',W4()),('W4 any dir',W4(own_dir=False)),('W4 any dir no rule',W4(own_dir=False,rule=False)),('W4D',grid(485e3,.384,drop=.68))): print(n,p['r'].shape,'hip each',round(p['Fh'].max()/2e3),'knee',round(p['Fk'].min()/1e3),round(p['Fk'].max()/1e3),'reach',p['r'].min().round(2),p['r'].max().round(2),'z',p['z'].min().round(2),p['z'].max().round(2))
