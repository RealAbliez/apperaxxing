"""Foot loads, poses and joint forces for every part. Leg axes r outboard, t along the pins, z up, origin at the hip pin (N, m).
Leg statics (function pose) and the fatigue spectrum come from package A's legforce.py and spectrum.py, read only. The released poses come from package E's gait model through A's poses.py and are cached in poses_released.npz.
Cases: W1 and W4D full grids over reach 1.30-1.87 m, foot height and 24 push directions; W4 package E's released poses, each with its own push direction, under the 280 bar rule; REL released manoeuvres at their own loads (1.3 included), LOST a further leg lost (static)."""
import sys,pathlib,math,numpy as np
sys.dont_write_bytecode=True; HERE=pathlib.Path(__file__).resolve().parent; A_DIR=HERE.parent/'A_legs_structure'
if str(A_DIR) not in sys.path: sys.path.append(str(A_DIR))
from legforce import pose,Hh,A_,B_,CX,BASE_H,HL,KL,XL,SK,NK,OFL,LD,LK,LG,P as PARAMS,KH,T20,N1,N4,N4D,DZ,DZ4,RR,AR,BO,ROD
# closed pin lengths: hip 1.143 (interfaces section 3), knee 1.305 (lead, CR-B17, params P2-0.9)
STROKE={'h':(1.143-.01,1.143+LK['hip']['stroke_m']+.01),'k':(1.305-.01,1.305+LK['knee']['stroke_m']+.01)}
ANG=np.radians(np.arange(0,360,15))
def inside(p): return (p['Lh']>STROKE['h'][0])&(p['Lh']<STROKE['h'][1])&(p['Lk']>STROKE['k'][0])&(p['Lk']<STROKE['k'][1])
def sub(p,m): return {k:v[m] for k,v in p.items()}
def grid(N,k,dz,nr=6,nd=13,r=RR):
    r,d,a=[x.ravel() for x in np.meshgrid(np.linspace(*r,nr),np.linspace(-dz,dz,nd),ANG,indexing='ij')]; ok=np.hypot(r,Hh+d)<A_+B_-.02; r,d,a=r[ok],d[ok],a[ok]; p=pose(r,d,N,k*N*np.cos(a),k*N*np.sin(a)); p.update(reach=r,drop=d,ang=a); return sub(p,inside(p))
BARKN=280/356; PLACE,ROUGH=.05,.15      # package E: safety function SF19 refuses a foothold above 0.787 bar per kN in the hip; placing error and rough ground as in its envelope.py
def envelope(N,k,rough=True):
    """W4 in the released envelope, load, pose and direction together: every pose of E's manoeuvres (gait model rows and the outline poses of pose_envelope_poses.csv, reach to 2.0 m) keeps the direction in which its own foot is pushed;
    the load is raised to N and its horizontal share to k. Placing error and rough ground added at the corners; strokes and the 280 bar rule applied last"""
    Q=np.concatenate(list(released().values())).astype(float); Q=Q[Q[:,2]>20]; h=np.hypot(Q[:,3],Q[:,4]); h[h==0]=1; Q=np.c_[Q[:,:2],k*Q[:,3]/h,k*Q[:,4]/h]; Q=np.unique(Q.round(3),axis=0)
    E=np.array([[float(x) for x in r.split(',')[-5:-2]] for r in open(HERE.parent/'E_controls_sensors'/'pose_envelope_poses.csv').read().splitlines()[1:]]); t=np.clip(E[:,2],-k,k); s=np.sqrt(k*k-t*t); Q=np.concatenate([Q,np.c_[E[:,:2],t,s],np.c_[E[:,:2],t,-s]]); Q=np.concatenate([Q,Q*[1,1,1,-1]]); A1=2*AR(LK['hip']['bore']/1e3); P_=[]      # both signs of the side push: left and right legs are the same parts
    for dr,dz in ([(0,0)]+[(a,b) for a in (-PLACE,PLACE) for b in (-ROUGH,ROUGH)] if rough else [(0,0)]):
        r,z=Q[:,0]+dr,np.clip(Q[:,1]+dz,.77,2.63); ok=np.hypot(r,z)<A_+B_-.02; r,z,c,s=r[ok],z[ok],Q[ok,2],Q[ok,3]; p=pose(r,z-Hh,N,c*N,s*N); p.update(reach=r,drop=z-Hh,ang=np.arctan2(s,c)); P_.append(sub(p,inside(p)&(p['Fh']/A1/1e5<=BARKN*N/1e3)))
    return {q:np.concatenate([x[q] for x in P_]) for q in P_[0]}
def released():
    f=HERE/'poses_released.npz'
    if not f.exists():
        import poses; B=poses.build(); np.savez_compressed(f,**{k:np.unique(np.round(np.c_[v[:,0],v[:,1],v[:,2],v[:,3],v[:,4]],2),axis=0).astype(np.float32) for k,v in B.items()})
    return dict(np.load(f))
def rows_to_pose(Q): p=pose(Q[:,0],Q[:,1]-Hh,Q[:,2]*1e3,Q[:,3]*1e3,Q[:,4]*1e3); p.update(reach=Q[:,0],drop=Q[:,1]-Hh,ang=np.arctan2(Q[:,4],Q[:,3])); return p
def thin(p,n,key):      # keep rows that are extreme in any joint force component; a linear structure peaks at an extreme point of the load set
    return p
def cases():
    B=released(); st=np.concatenate([v for k,v in B.items() if k.endswith('stand')]); lo=np.concatenate([v for k,v in B.items() if k.endswith('lost') and 'recovery' not in k]); m=lambda c:(LD[c]['foot_vertical_max']*1e3,LD[c]['foot_shear_share_max']/LD[c]['foot_vertical_max'])
    na=LD['machine']['weight_kN']*1e3/8; sc=200/LD['M2_LC2']['tool_force_resultant_incl_1.25']; acc=(na+(LD['M2_LC2']['foot_vertical_max']*1e3-na)*sc,); acc=(acc[0],LD['M2_LC2']['foot_shear_share_max']*1e3*sc/acc[0])      # accidental tool force 200 kN, once: foot loads of M2 scaled with the tool force
    return {'W1':grid(N1,KH,DZ),'W4':envelope(N4,T20),'W4D':grid(N4D,T20,DZ4),'M2':grid(*m('M2_LC2'),DZ4,4,7),'ACC':grid(*acc,DZ4,4,7),'REL':rows_to_pose(st),'LOST':rows_to_pose(lo)}
def hull(A,k=1500):
    """drop load rows that are not extreme: keeps every row that is the largest along one of many random directions (stress is linear in the load, von Mises is convex, so the peak sits on the hull)"""
    if A.shape[1]<=k: return np.arange(A.shape[1])
    s=np.linalg.norm(A,axis=1)/math.sqrt(A.shape[1])+1e-9; B=A/s[:,None]; rng=np.random.default_rng(1); D=rng.normal(size=(6000,A.shape[0])); return np.unique(np.concatenate([(D[i:i+200]@B).argmax(1) for i in range(0,6000,200)]))
if __name__=='__main__':
    for k,p in cases().items():
        F=np.linalg.norm(p['F'],axis=1); print(f"{k:5s} {len(F):6d} poses; vertical up to {p['F'][:,2].max()/1e3:.0f} kN; hip cylinder {p['Fh'].min()/2e3:.0f}/{p['Fh'].max()/2e3:.0f}, knee {p['Fk'].min()/1e3:.0f}/{p['Fk'].max()/1e3:.0f}, hip pin {np.linalg.norm(p['hippin'],axis=1).max()/1e3:.0f}, knee pin {np.linalg.norm(p['kneepin'],axis=1).max()/1e3:.0f} kN; femur {np.degrees(p['th'].min()):.0f} to {np.degrees(p['th'].max()):.0f} deg; reach {p['reach'].min():.2f}-{p['reach'].max():.2f}")
