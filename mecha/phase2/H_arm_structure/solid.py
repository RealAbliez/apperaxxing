"""Solid models of boom, stick and hitch from the CAD bodies of layout.py: 10-node tetrahedra, own assembly, PARDISO, one thread. One half with symmetric and antisymmetric unit loads that carry the same names as in fem.py, so statics, vibration model and rainflow of dyn.py use them directly.
Every surface point is judged, not chosen lines. N, mm, MPa. Axes of the results as in fem.py: along the link, normal, left. Run: python solid.py solve boom 40 tag "x,y,z,radius,size;..." | python solid.py life boom tag [variants] | python solid.py check"""
import os; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('MKL_NUM_THREADS','1')
import sys,json,math,time,numpy as np,scipy.sparse as sp
from design import *; import fe,fem,combine as C
from layout import E_,ST_,LF_,TL_,TB_,W_,TR_
SD=fe.SCR.parent/'solid'; SD.mkdir(exist_ok=True); G9=9.81; PM=[0,2,1]
E0,NU=2.1e5,.3; DM=E0/(1+NU)/(1-2*NU)*np.array([[1-NU,NU,NU,0,0,0],[NU,1-NU,NU,0,0,0],[NU,NU,1-NU,0,0,0],[0,0,0,.5-NU,0,0],[0,0,0,0,.5-NU,0],[0,0,0,0,0,.5-NU]])
ED=((0,1),(1,2),(2,0),(0,3),(1,3),(2,3)); a_,b_=.5854101966,.1381966011; GP=np.full((4,4),b_)+np.eye(4)*(a_-b_)
def dN(L):
    d=np.zeros((10,4)); d[range(4),range(4)]=4*L-1
    for k,(i,j) in enumerate(ED): d[4+k,i]=4*L[j]; d[4+k,j]=4*L[i]
    return d@np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]])
def Bm(X,T,L):
    g=dN(L); J=np.einsum('eni,nj->eij',X[T],g); det=np.linalg.det(J); g=np.einsum('nj,eji->eni',g,np.linalg.inv(J)); B=np.zeros((len(T),6,30)); x,y,z=g[...,0],g[...,1],g[...,2]
    B[:,0,0::3]=x; B[:,1,1::3]=y; B[:,2,2::3]=z; B[:,3,0::3]=y; B[:,3,1::3]=x; B[:,4,1::3]=z; B[:,4,2::3]=y; B[:,5,0::3]=z; B[:,5,2::3]=x; return B,det/6
def body(part):
    import layout as LY,cadquery as cq; return getattr(LY,part)().intersect(cq.Workplane('XY').box(9000,2000,9000,centered=(True,False,True)))
def mesh(w,h,balls=(),name='x'):
    import cadquery as cq,gmsh; f=str(SD/f'{name}.brep'); w.val().exportBrep(f); gmsh.initialize(); O=gmsh.option.setNumber; O('General.Terminal',0); O('General.NumThreads',1); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize(); F=gmsh.model.mesh.field; fl=[]; nv=len(gmsh.model.getEntities(3))
    for x,y,z,r,s in balls: a=F.add('Ball'); [F.setNumber(a,k,float(v)) for k,v in (('XCenter',x),('YCenter',y),('ZCenter',z),('Radius',r),('Thickness',2.2*r),('VIn',s),('VOut',h))]; fl.append(a)
    if fl: a=F.add('Min'); F.setNumbers(a,'FieldsList',fl); F.setAsBackgroundMesh(a)
    for k,v in (('MeshSizeExtendFromBoundary',0),('MeshSizeFromPoints',0),('MeshSizeFromCurvature',0),('MeshSizeMax',h),('MeshSizeMin',2),('Algorithm3D',10)): O('Mesh.'+k,v)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); ids,x,_=gmsh.model.mesh.getNodes(); X=np.reshape(x,(-1,3)); mp=np.full(int(ids.max())+1,-1); mp[ids.astype(int)]=np.arange(len(ids))
    T=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(3)[2]]).reshape(-1,10)][:,[0,1,2,3,4,5,6,7,9,8]]; F_=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(2)[2]]).reshape(-1,6)]; gmsh.finalize(); us,inv=np.unique(T,return_inverse=True); k=np.full(len(X),-1); k[us]=np.arange(len(us)); X=X[us].copy(); T=inv.reshape(T.shape)
    for it in range(20):
        bad=np.unique(np.concatenate([np.nonzero(Bm(X,T,L)[1]<=1e-3)[0] for L in np.vstack([GP,np.eye(4)])]))
        if not len(bad): break
        for n,(i,j) in enumerate(ED): X[T[bad,4+n]]=(X[T[bad,i]]+X[T[bad,j]])/2
    return X,T,k[F_],dict(solids=nv,straightened=it)
def assemble(X,T):
    up=np.triu_indices(30); I=np.empty((len(T),465),np.int32); J=I.copy(); V=np.empty((len(T),465)); vol=np.zeros(len(T))
    for s in range(0,len(T),3000):
        t=T[s:s+3000]; K=0
        for L in GP: B,v=Bm(X,t,L); vol[s:s+3000]+=v/4; K=K+np.matmul(B.transpose(0,2,1)*(v/4)[:,None,None],DM@B)
        d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); i,j=d[:,up[0]],d[:,up[1]]; I[s:s+3000]=np.minimum(i,j); J[s:s+3000]=np.maximum(i,j); V[s:s+3000]=K[:,up[0],up[1]]
    n=3*len(X); A=sp.coo_matrix((V.ravel(),(I.ravel(),J.ravel())),shape=(n,n)).tocsr(); return A,vol
def lump(X,F): a=np.zeros(len(X)); q=X[F[:,:3]]; ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; [np.add.at(a,F[:,n],ar/3) for n in (3,4,5)]; return a
BAND=30.   # half width of the contact band of a crowned seat, mm
def seats(part):
    """bore: centre, radius, |y| range, |y| where the force acts, crowned seat or not"""
    b,k,h=B,K,Hh
    return dict(boom=dict(E=(E_,b['el_hole']/2,b['el_y'],BY,1),S=((0,0),b['sh_hole']/2,b['sh_y'],BY,0),ST=(ST_,b['st_hole']/2,b['st_y'],sum(b['st_y'])/2,0),LF=(LF_,b['tube'][1]/2,(100.,b['tube_y']),440.,0)),
        stick=dict(E=((0,0),k['el_tube'][1]/2,(150.,k['el_y']),(150+k['el_y'])/2,0),W=(W_,k['wr_tube'][1]/2,(120.,k['wr_y']),(120+k['wr_y'])/2,0),TL=(TL_,k['tail_hole']/2,k['tail_y'],sum(k['tail_y'])/2,0),TB=(TB_,k['tb_hole']/2,k['tb_y'],sum(k['tb_y'])/2,0)),
        hitch=dict(W=((0,0),h['wr_hole']/2,h['wr_y'],h['wr_act'],1),TR=(TR_,h['ti_hole']/2,h['ti_y'],h.get('ti_act',sum(h['ti_y'])/2),1)))[part]
def loads(part,X,F,T,vol,shift={}):
    """nodal forces of the unit steps of fem.py on the half, in CAD axes (x, left, normal)"""
    o={}; A=lump(X,F); U=X[:,PM]                       # U: along, normal, left
    def add(n,f): g=np.zeros((len(X),3)); g[:]=f[:,PM]; o[n]=g
    for key,(c,r,(y0,y1),ya,cr) in seats(part).items():
        ya=ya+shift.get(key,0); rr=np.hypot(U[:,0]-c[0],U[:,1]-c[1]); on=(abs(rr-r)<.7)&(U[:,2]>=y0-1)&(U[:,2]<=y1+1); fb=F[on[F].all(1)]; w=lump(X,fb); 
        if cr: w=w*np.clip(1-((U[:,2]-ya)/BAND)**2,0,None)
        n=(U[:,:2]-np.array(c))/r
        for i,ax in enumerate('xy'):
            p=w*n[:,i]; f=np.zeros((len(X),3)); f[:,:2]=p[:,None]*n; s0=f[:,i].sum(); yc=(f[:,i]*U[:,2]).sum()/s0; q=f*(U[:,2]-yc)[:,None]; m=(q[:,i]*U[:,2]).sum(); f=f*1e5/s0+q*1e5*(ya-yc)/m; f[:,1-i]-=w*f[:,1-i].sum()/w.sum()
            for kd in ('sym','anti'): add(f'{kd} {key} {ax}',f)
        if key in ('E','S','W'): f=np.zeros((len(X),3)); f[:,2]=w/w.sum()*1e5; [add(f'{kd} {key} z',f) for kd in ('sym','anti')]
    if part=='hitch':
        on=abs(U[:,0]-U[:,0].max())<.1; fb=F[on[F].all(1)]; cc=U[fb[:,:3]].mean(1); fb=fb[np.hypot(cc[:,1]-EO*1e3,cc[:,2])>250]; w=lump(X,fb); w/=w.sum(); z=U[:,2]; q=U[:,1]-EO*1e3; q=q-(w*q).sum(); e=np.eye(3)
        add('sym FL x',w[:,None]*e[0]*1e5); add('sym FL y',w[:,None]*e[1]*1e5); add('anti FL z',w[:,None]*e[2]*1e5); f=np.zeros((len(X),3)); f[:,0]=-w*q/(w*q*q).sum()*1e8; add('sym FL mz',f)
        f=np.zeros((len(X),3)); f[:,0]=w*z/(w*z*z).sum()*1e8/2; add('anti FL my',f); I=(w*(z*z+q*q)).sum(); f=np.zeros((len(X),3)); f[:,1]=-w*z/I*1e8/2; f[:,2]=w*q/I*1e8/2; add('anti FL mx',f)
    m=np.zeros(len(X)); [np.add.at(m,T[:,n],vol*(-.05 if n<4 else .2)*7.85e-6*G9) for n in range(10)]
    for nm,i in (('sym g x',0),('sym g y',1),('anti g z',2)): f=np.zeros((len(X),3)); f[:,i]=m; add(nm,f)
    return o
def solve(part,h,tag,balls=(),shift={},w=None,keep=True):
    import pypardiso; t0=time.time(); X,T,F,inf=mesh(w if w is not None else body(part),h,balls,f'{part}_{tag}'); A,vol=assemble(X,T); L=loads(part,X,F,T,vol,shift); print(part,tag,len(T),'elements',len(X),'nodes',inf,'half mass',round(vol.sum()*7.85e-6,1),'kg',round(time.time()-t0),'s',flush=True)
    n=len(X); ext=np.unique(F); z0=np.nonzero(X[:,1]<1e-3)[0]; U_=X[:,PM]; a,b=ext[np.argmin(X[ext,0])],ext[np.argmax(X[ext,0])]; far=ext[np.argmax(U_[ext,1]-1e-3*U_[ext,2])]; full=A+sp.triu(A,1).T; NM=[]; SG=[]; mx=0
    P=np.vstack([np.eye(4)]+[[(np.eye(4)[i]+np.eye(4)[j])/2 for i,j in ED]])@np.linalg.inv(GP); cnt=np.zeros(n); [np.add.at(cnt,T[:,k],1) for k in range(10)]; idx=np.full(n,-1); idx[ext]=np.arange(len(ext)); te=T[(idx[T]>=0).any(1)]
    for kd in ('sym','anti'):
        nm=[k for k in L if k.startswith(kd)]; R=np.stack([L[k].ravel() for k in nm],1); fx=np.r_[z0*3+1,a*3,a*3+2,b*3+2] if kd=='sym' else np.r_[z0*3,z0*3+2,a*3+1,b*3+1,far*3+1]; fr=np.setdiff1d(np.arange(3*n),fx); Kf=A[fr][:,fr].tocsr(); Kf.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.factorize(Kf); x=np.zeros((3*n,len(nm))); x[fr]=ps.solve(Kf,R[fr]); ps.free_memory(everything=True); mx=max(mx,abs((full@x-R)[fr]).max()); rc=(full@x-R)
        S=np.zeros((len(nm),len(ext),6),np.float32)
        for s in range(0,len(te),3000):
            t=te[s:s+3000]; d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); u=x[d]; g=np.stack([np.matmul(DM@Bm(X,t,Lg)[0],u) for Lg in GP],0); q=np.einsum('ng,geic->neic',P,g)
            for k in range(10): i=idx[t[:,k]]; m=i>=0; np.add.at(S.transpose(1,2,0),i[m],q[k][m].astype(np.float32))
        S/=cnt[ext][None,:,None]; NM+=nm; SG.append(S); 
    # surface normals, tangent stresses
    Fe=idx[F]; q=X[F[:,:3]]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); N=np.zeros((len(ext),3)); [np.add.at(N,Fe[:,k],nn) for k in range(6)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    np.savez(SD/f'{part}_{tag}.npz',names=NM,S=np.concatenate(SG),X=X[ext],F=Fe,N=N,mass=2*vol.sum()*7.85e-6,h=h); print('   residual',round(float(mx),2),'N of 100 000; surface nodes',len(ext),round(time.time()-t0),'s',flush=True); return X,T,F,x
class Sol(C.Res):
    def __init__(s,part,tag): z=np.load(SD/f'{part}_{tag}.npz'); s.part=part; s.name=f'{part}_{tag}'; s.names=[str(i) for i in z['names']]; s.S,s.X,s.F,s.N,s.mass=z['S'],z['X'],z['F'],z['N'],float(z['mass']); s.t=None
ANG=[(math.cos(a),math.sin(a)) for a in np.arange(8)*math.pi/8]
def tangent(N): t=np.cross(N,np.where(abs(N[:,[1]])>.9,[[1.,0,0]],[[0,1.,0]])); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; return t,np.cross(N,t)
def comps(S,N):
    """normal stress in eight directions of the surface: [units, nodes, 8]"""
    t,q=tangent(N); M=np.stack([np.stack([S[...,0],S[...,3],S[...,5]],-1),np.stack([S[...,3],S[...,1],S[...,4]],-1),np.stack([S[...,5],S[...,4],S[...,2]],-1)],-2); d=np.stack([c*t+s*q for c,s in ANG],1); return np.einsum('nai,unij,naj->una',d,M,d)
def life(R,var='nominal',cat=160.,skip=None,top=12,ntop=400,hours=3000.,gam=1.35,share=None,verbose=True,sel=None,comp=None,sw=.5,hx=None,wsh=1.):
    """rainflow life at the worst surface points. A first pass uses the variance of every point (cheap) to rank them all; then the ntop worst get the full count. share: part of the side force on each side of the elbow (0 both alike)"""
    import dyn as Y; v=Y.VAR[var]; hx=hx or v.get('hx',Y.HX); Q=comps(R.S,R.N) if comp is None else comp; nu,nn,na=Q.shape; Qf=Q.reshape(nu,-1); rng=np.random.default_rng(3); fi=np.nonzero(Y.FQ<Y.FCUT)[0]; HL=[]; rank=np.zeros((8,Qf.shape[1]),np.float32)
    for k in Y.WORK:
        q=POSES[k]; d=Y.Dyn(q,**v); Fi=d.force(Y.FQ[fi]); um={s:Y.unitmap(R,q,d,dict(S=float(s),W=float(s)*wsh,E=(share or 0.)*s)) for s in (1,-1)}
        for j,(e,sh,_) in enumerate(Y.dirset(q[2])):
            U=um[int(sh['S'])]; H=np.zeros((len(Y.FQ),nu),complex); H[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*Y.drive(rng,hx,sw)[fi,None]; Lt=np.fft.irfft(H*Y.NT_/2,Y.NT_,axis=0); HL.append((j,Lt.astype(np.float32),U[:,:3]@e)); Co=np.cov(Lt.T); w,V=np.linalg.eigh(Co); P=(V*np.sqrt(np.maximum(w,0))).T.astype(np.float32); s=np.einsum('ij,ij->j',P@Qf,P@Qf); rank[j]+=s**2.5
    rk=rank.max(0).reshape(nn,na); ang=rk.argmax(1); val=rk.max(1); ok=np.ones(nn,bool) if skip is None else ~skip(R.X); val=np.where(ok,val,0); pick=np.argsort(-val)[:ntop] if sel is None else sel; q=Qf[:,pick*na+ang[pick]]; D=np.zeros((8,len(pick))); rg=np.zeros(len(pick)); reps=hours*3600/Y.TT/len(Y.WORK); ca=np.full(len(pick),float(cat))
    for j,Lt,st in HL:
        H=np.ascontiguousarray((Lt@q).T.astype(float)); D[j]+=reps*Y.many(H,ca,gam,False); rg=np.maximum(rg,np.ptp(H,1)); s0=abs(st@q)
        for F,m in ((2**.5*M1,40*hours),(1.3*M2,5*hours)): D[j]+=m/len(Y.WORK)*Y.many(np.stack([0*s0,F*s0,0*s0],1),ca,gam,False)
    T=D.max(0); o=[]; seen=[]
    for i in np.argsort(-T):
        x=R.X[pick[i]]
        if any(np.linalg.norm(x-y)<60 for y in seen): continue
        seen.append(x); o.append(dict(at=np.round(x).astype(int).tolist(),life_h=round(hours/max(T[i],1e-9)),range_MPa=round(float(rg[i])),reserve=round(float((1/max(T[i],1e-9))**.2),2),direction=int(D[:,i].argmax())))
        if len(o)>=top: break
    if verbose: print(R.name,var,f'class {cat:g}'); [print('   ',r) for r in o]
    return o,T,pick
if __name__=='__main__':
    if sys.argv[1]=='solve': solve(sys.argv[2],float(sys.argv[3]),sys.argv[4],[tuple(map(float,b.split(','))) for b in (sys.argv[5].split(';') if len(sys.argv)>5 and sys.argv[5] else [])])
    elif sys.argv[1]=='life':
        R=Sol(sys.argv[2],sys.argv[3]); Q=comps(R.S,R.N)
        for v in sys.argv[4:] or ['nominal']: life(R,v,comp=Q)
