"""Review D, recheck 1: structural (hot spot) stress on a flat face beside an inside corner, own solid model. Reads the face stress at 0.4 t and 1.0 t from the corner line and runs a straight line to the corner; also the stress profile. Used by rc_life.py. Path = (npz part, corner point, direction on the face, face normal, t)"""
from rc_loads import *
from scipy.interpolate import LinearNDInterpolator
def tensor(s): return np.stack([np.stack([s[...,0],s[...,3],s[...,5]],-1),np.stack([s[...,3],s[...,1],s[...,4]],-1),np.stack([s[...,5],s[...,4],s[...,2]],-1)],-2)
def path(P,p0,d,nf,dist):
    """unit-load stresses (units, points, 6) on the face with normal nf, at distances dist (mm) from p0 along d"""
    p0,d,nf=[np.array(x,float) for x in (p0,d,nf)]; d/=np.linalg.norm(d); t=np.cross(nf,d); tr=P.F[(P.fn@nf>.985)&(abs((P.X[P.F[:,0]]-p0)@nf)<1.5)]; i=np.unique(tr); X=P.X[i]-p0; m=(abs(X@t)<60)&(X@d>-60)&(X@d<max(dist)+60); i=i[m]; X=X[m]; xy=np.c_[X@d,X@t]; f=LinearNDInterpolator(xy,P.S[:,i].transpose(1,0,2)); return f(np.c_[dist,0*np.array(dist)]).transpose(1,0,2),d,t
def hot(P,p0,d,nf,t):
    s,d,tt=path(P,p0,d,nf,[.4*t,1.*t]); h=1.67*s[:,0]-.67*s[:,1]; return h,d,tt      # IIW 0.4 t / 1.0 t
def split(h,d,t): T=tensor(h); return np.stack([np.einsum('i,...ij,j->...',a,T,b) for a,b in ((d,d),(t,t),(d,t))],-1)      # across, along, shear
if __name__=='__main__':
    P=Part('hitch_f'); dirs=sph(13,24); c=np.array([124,238,-150.]); 
    for nm,p0,d,nf,t in (('side plate inner face, off the end of the low ledge',(124,238,-149),(-.88,0,.48),(0,-1,0),46),('same, 20 mm nearer the flange side',(134,238,-131),(-.88,0,.48),(0,-1,0),46),('side plate inner face, above the ledge',(200,238,-157),(-.48,0,-.88),(0,-1,0),46)):
        ds=[2,4,6,9,12,18.4,25,35,46]; s,dd,tt=path(P,p0,d,nf,ds); print(nm)
        for sh in (1,0):
            for k in ('r5.32 z6.0','r4.4 z3.0'):
                B=basis(P.part,POS[k],P.names,sh); V=B[:,:3]@(M2*dirs).T; q=split(np.einsum('cd,cni->dni',V,s),dd,tt); print('  share',sh,k,'largest across by distance',np.nanmax(q[...,0],0).round().tolist(),'along',np.nanmax(q[...,1],0).round().tolist())
