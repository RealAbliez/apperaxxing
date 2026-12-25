"""Trial only: distance fields on a 0.10 m grid (arm in its own plane, and everything that stands still), for quick searches. Kept in the scratch folder. Exact figures come from geo.py."""
from geo import *
from scipy.interpolate import RegularGridInterpolator as RGI
F_=SCR/'field.npz'; ax=lambda a,b:np.round(np.arange(a,b+.05,.1),2); GR=(ax(-2.,6.),ax(-5.5,5.5),ax(0.,7.4)); GW=(ax(-3.,8.),ax(-6.,5.),ax(0.,7.4)); GZ=ax(0,7.4)
def build():
    R,Y,Z=np.meshgrid(*GR,indexing='ij'); h=Y>=-.001     # the arm is symmetrical left to right
    a=np.full(R.shape,99.)
    for q in HP.values(): a[h]=np.minimum(a[h],dist(R[h],Y[h],Z[h],q))
    n=len(GR[1]); a=np.minimum(a,a[:,::-1,:]); P=path(); s={}
    b=np.full(R.shape,99.)
    for sw,d in P.items():
        for q in d.values(): b[h]=np.minimum(b[h],dist(R[h],Y[h],Z[h],q))
    b=np.minimum(b,b[:,::-1,:]); X=np.stack(np.meshgrid(*GW,indexing='ij'),-1).reshape(-1,3); f=lambda L:np.min([np.concatenate([A.dseg(x,c[0],c[1])-c[2] for x in np.array_split(X,1)]) for c in L],0) if len(L)<60 else None
    def caps(L):
        d=np.full(len(X),99.)
        for c in L: d=np.minimum(d,A.dseg(X,c[0],c[1])-c[2])
        return d
    leg=caps([c for c in LEG35 if min(c[0][1],c[1][1])<0 or c[0][0]>2]); std=caps(STD); rf=caps(TB['V5']); rf2=caps(TB['D-48']); bx=np.min([B.dbox(X,*v) for k,v in BOX.items()],0); sh=[len(g) for g in GW]
    np.savez(F_,arm=a,strip=b,leg=leg.reshape(sh),std=std.reshape(sh),rf=rf.reshape(sh),rf2=rf2.reshape(sh),bx=bx.reshape(sh))
if not F_.exists() or '--new' in sys.argv: build()
Z_=np.load(F_); I_={k:RGI(GR if k in ('arm','strip') else GW,Z_[k],bounds_error=False,fill_value=9.) for k in Z_.files}
def farm(p,r,psis,k='arm'): return min(float((I_[k](np.stack(turn(p,rd(s)),-1))-r).min()) for s in psis)
def fstill(p,r,k): return float((I_[k](p)-r).min())
if __name__=='__main__': print({k:v.shape for k,v in Z_.items()})
