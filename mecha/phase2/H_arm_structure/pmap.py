"""Map of the fatigue range over a solid model: the ranking pass of solid.life, scaled to its worst point. 1.0 = 3 000 h. Run: python pmap.py part tag out.png [variant]"""
from solid import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
def scale(R,var='nominal',**k): o,T,pick,rk=life(R,var,verbose=False,full=True,**k); i=np.argmin(abs(np.log(np.maximum(T,1e-12)))); return o,(rk/max(rk[pick[i]],1e-30))**.2*max(T[i],1e-30)**.2     # anchored to the point nearest 3 000 h
def draw(ax,R,rg,v,clim=(.4,1.3),cut=None):
    v=np.array(v,float); v/=np.linalg.norm(v); r=np.cross([0,0,1.],-v); r/=np.linalg.norm(r); up=np.cross(r,-v); P=R.X[R.F[:,:3]]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; c=P.mean(1); N=R.N[R.F[:,3]]; on=np.ones(len(P),bool) if cut is None else cut(c); f=(n@v>0)&on; d=c@v; i=np.nonzero(f)[0]; i=i[np.argsort(d[i])]; val=rg[R.F[i][:,:3]].mean(1); col=plt.cm.turbo(np.clip((val-clim[0])/(clim[1]-clim[0]),0,1)); col[:,:3]*=(.55+.45*abs(n[i]@v))[:,None]; ax.add_collection(PolyCollection(np.stack([P[i]@r,P[i]@up],-1),facecolors=col,edgecolors=col,linewidths=.3)); ax.autoscale(); ax.set_aspect('equal'); ax.axis('off')
    j=np.nonzero(on)[0]; return r,up
def outward(R):      # triangles of the half model point outwards, whatever gmsh gave
    P=R.X[R.F[:,:3]]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); return (n*P.mean(1)).sum()>0
VW=dict(hitch=[(-1,-1.2,.6),(-.8,-1.2,-.8),(-.4,1.5,.4),(1,-1.,.7)],boom=[(-.3,-1.5,.6),(.3,-1.5,-.6),(.2,1.5,.4)],stick=[(-.3,-1.5,.6),(.3,-1.5,-.6),(.2,1.5,.4)])
def pic(R,out,var='nominal',clim=(.4,1.3),views=None):
    if not outward(R): R.F=R.F[:,[0,2,1,5,4,3]]
    o,rg=scale(R,var); vs=views or VW[R.part]; ho=R.part=='hitch'; fig,ax=plt.subplots(*((2,2) if ho else (len(vs),1)),figsize=(15,15 if ho else 6*len(vs))); 
    for a,v in zip(np.ravel(ax),vs):
        r,up=draw(a,R,rg,v,clim)
        for k,q in enumerate(o[:9]): a.text(np.dot(q['at'],r),np.dot(q['at'],up),str(k+1),fontsize=9,color='k',bbox=dict(fc='w',ec='none',pad=.5,alpha=.7))
    fig.tight_layout(); fig.savefig(out,dpi=75); plt.close(fig); return o
if __name__=='__main__':
    R=Sol(sys.argv[1],sys.argv[2]); [print(k+1,r) for k,r in enumerate(pic(R,sys.argv[3],*(sys.argv[4:5])))]
