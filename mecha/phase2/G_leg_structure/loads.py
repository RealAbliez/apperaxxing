"""Foot loads, poses and joint forces for every part. Leg axes r outboard, t along the pins, z up, origin at the hip pin (N, m).
Leg statics (function pose) and the fatigue spectrum come from package A's legforce.py and spectrum.py, read only. The released poses come from package E's gait model through A's poses.py and are cached in poses_released.npz.
Cases: W1, W4, W4D full grids over reach, foot height and 24 push directions; REL released manoeuvres at their own loads (1.3 included), LOST a further leg lost (static)."""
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
    return {'W1':grid(N1,KH,DZ),'W4':grid(N4,T20,DZ4),'W4D':grid(N4D,T20,DZ4),'M2':grid(*m('M2_LC2'),DZ4,4,7),'REL':rows_to_pose(st),'LOST':rows_to_pose(lo)}
def hull(A,k=1500):
    """drop load rows that are not extreme: keeps every row that is the largest along one of many random directions (stress is linear in the load, von Mises is convex, so the peak sits on the hull)"""
    if A.shape[1]<=k: return np.arange(A.shape[1])
    s=np.linalg.norm(A,axis=1)/math.sqrt(A.shape[1])+1e-9; B=A/s[:,None]; rng=np.random.default_rng(1); D=rng.normal(size=(6000,A.shape[0])); return np.unique((D@B).argmax(1))
if __name__=='__main__':
    for k,p in cases().items():
        F=np.linalg.norm(p['F'],axis=1); print(f"{k:5s} {len(F):6d} poses; vertical up to {p['F'][:,2].max()/1e3:.0f} kN; hip cylinder {p['Fh'].min()/2e3:.0f}/{p['Fh'].max()/2e3:.0f}, knee {p['Fk'].min()/1e3:.0f}/{p['Fk'].max()/1e3:.0f}, hip pin {np.linalg.norm(p['hippin'],axis=1).max()/1e3:.0f}, knee pin {np.linalg.norm(p['kneepin'],axis=1).max()/1e3:.0f} kN; femur {np.degrees(p['th'].min()):.0f} to {np.degrees(p['th'].max()):.0f} deg; reach {p['reach'].min():.2f}-{p['reach'].max():.2f}")
