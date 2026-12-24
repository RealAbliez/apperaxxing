"""Review D, recheck 1: own solid finite elements of package H's STEP bodies (10-node tetrahedra, own assembly, MKL Pardiso, one thread). Not shells, not CalculiX. Left half (y>0), symmetric and antisymmetric unit loads.
Link frame x along the link, y left, z normal; N, mm, MPa. Bores loaded by a radial pressure ~ cos(angle) x (a + b y), flange by a linear pressure. Run: python rc_fe.py boom|stick|hitch size [refined size x,y,z,radius ...]"""
import os,sys,glob,math,time,json,pathlib,numpy as np,numba as nb,scipy.sparse as sp
SC='/tmp/claude-0/s/358939643665/scratchpad/review_D'; os.environ.update(MKL_NUM_THREADS='1',MKL_THREADING_LAYER='SEQUENTIAL',PYPARDISO_MKL_RT=glob.glob(SC+'/mkl/*/data/lib/libmkl_rt.so*')[0]); sys.path.insert(0,SC+'/lib')
OUT=pathlib.Path(SC)/'fe'; OUT.mkdir(exist_ok=True)
E_,NU=2.1e5,.3; DM=E_/(1+NU)/(1-2*NU)*np.array([[1-NU,NU,NU,0,0,0],[NU,1-NU,NU,0,0,0],[NU,NU,1-NU,0,0,0],[0,0,0,.5-NU,0,0],[0,0,0,0,.5-NU,0],[0,0,0,0,0,.5-NU]])
vm=lambda s:np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))      # xx yy zz xy yz zx
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
#        name: (x, z, radius, y0, y1) of the loaded bores
BORE=dict(boom=dict(S=(0,0,80,229,350),ST=(260,560,80,245,325),E=(2650,0,75,262,330),LF=(2180,-340,75,100,360)),stick=dict(E=(0,0,87.5,148,248),W=(1150,0,80,125,225),TL=(*pol(900,155),75,165,245),TB=(-300,460,70,165,245)),hitch=dict(W=(0,0,70,238,304),TR=(*pol(580,142),70,208,294)))
def mesh(part,h,balls=(),block=0):
    import cadquery as cq,gmsh; from rc_clash import LOC
    s=LOC[part].fuse(cq.Workplane('XY').box(block,700,700).translate((300+block/2,0,100)).val()) if block else LOC[part]
    s=s.intersect(cq.Workplane('XY').box(9000,2000,9000,centered=(True,False,True)).val()); f=str(OUT/f'{part}.brep'); s.exportBrep(f); gmsh.initialize(); O=gmsh.option.setNumber; O('General.Terminal',0); O('General.NumThreads',1); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize()
    F=gmsh.model.mesh.field; fl=[]
    for c,r,sz in balls:
        a=F.add('Ball'); [F.setNumber(a,k,float(v)) for k,v in (('XCenter',c[0]),('YCenter',c[1]),('ZCenter',c[2]),('Radius',r),('Thickness',2*r),('VIn',sz),('VOut',h))]; fl.append(a)
    if fl: m=F.add('Min'); F.setNumbers(m,'FieldsList',fl); F.setAsBackgroundMesh(m); O('Mesh.MeshSizeFromPoints',0)
    O('Mesh.MeshSizeExtendFromBoundary',0); O('Mesh.MeshSizeMax',h); O('Mesh.MeshSizeFromCurvature',0); O('Mesh.Algorithm3D',10); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); O('Mesh.HighOrderOptimize',0)
    ids,x,_=gmsh.model.mesh.getNodes(); X=np.array(x).reshape(-1,3); mp=np.full(int(ids.max())+1,-1); mp[ids.astype(int)]=np.arange(len(ids)); T=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(3)[2]]).reshape(-1,10)][:,[0,1,2,3,4,5,6,7,9,8]]; B=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(2)[2]]).reshape(-1,6)]; gmsh.finalize()
    u,inv=np.unique(T,return_inverse=True); k=np.full(len(X),-1); k[u]=np.arange(len(u)); X=X[u]; T=inv.reshape(T.shape)
    for _ in range(20):      # straighten the edges of curved elements that turned inside out
        bad=np.unique(np.concatenate([np.nonzero(bmat(X,T,L)[1]<=1e-3)[0] for L in np.vstack([GP,np.eye(4)])]))
        if len(bad)==0: break
        for n,(a,b) in enumerate(PR): X[T[bad,4+n]]=(X[T[bad,a]]+X[T[bad,b]])/2
    print('  curved elements still bad:',len(bad)); return X,T,k[B]
GP=np.array([[.5854102,.1381966,.1381966,.1381966],[.1381966,.5854102,.1381966,.1381966],[.1381966,.1381966,.5854102,.1381966],[.1381966,.1381966,.1381966,.5854102]]); PR=((0,1),(1,2),(2,0),(0,3),(1,3),(2,3))
def dN(L):      # derivatives of the 10 shape functions by the four volume coordinates
    d=np.zeros((10,4)); 
    for i in range(4): d[i,i]=4*L[i]-1
    for k,(a,b) in enumerate(PR): d[4+k,a]=4*L[b]; d[4+k,b]=4*L[a]
    return d
def bmat(X,T,L):
    d=dN(L); C=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]]); g=d@C; J=np.einsum('eni,nj->eij',X[T],g); det=np.linalg.det(J); G=np.einsum('nj,eji->eni',g,np.linalg.inv(J)); B=np.zeros((len(T),6,30)); 
    B[:,0,0::3]=G[:,:,0]; B[:,1,1::3]=G[:,:,1]; B[:,2,2::3]=G[:,:,2]; B[:,3,0::3]=G[:,:,1]; B[:,3,1::3]=G[:,:,0]; B[:,4,1::3]=G[:,:,2]; B[:,4,2::3]=G[:,:,1]; B[:,5,0::3]=G[:,:,2]; B[:,5,2::3]=G[:,:,0]; return B,det/6
def stiff(X,T):
    I=[];J=[];V=[]; vol=np.zeros(len(T)); up=np.triu(np.ones((30,30),bool)); 
    for a in range(0,len(T),4000):
        t=T[a:a+4000]; K=0
        for L in GP: B,v=bmat(X,t,L); vol[a:a+4000]+=v/4; K=K+np.einsum('eki,e,ekj->eij',B,v/4,DM@B,optimize=True)
        d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); i=np.repeat(d,30,1).ravel(); j=np.tile(d,30).ravel(); m=i<=j; I.append(i[m].astype(np.int32)); J.append(j[m].astype(np.int32)); V.append(K.ravel()[m])
    n=3*len(X); return sp.coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(n,n)).tocsr(),vol
Q6=[(.10810302,.44594849,.44594849,.22338159),(.44594849,.10810302,.44594849,.22338159),(.44594849,.44594849,.10810302,.22338159),(.81684757,.09157621,.09157621,.10995174),(.09157621,.81684757,.09157621,.10995174),(.09157621,.09157621,.81684757,.10995174)]
def press(X,F,fn):
    """nodal forces of a traction field fn(points)->(m,3) on the 6-node triangles F"""
    f=np.zeros((len(X),3))
    for a,b,c,w in Q6:
        N=np.array([a*(2*a-1),b*(2*b-1),c*(2*c-1),4*a*b,4*b*c,4*c*a]); da=np.array([4*a-1,0,0,4*b,0,4*c]); db=np.array([0,4*b-1,0,4*a,4*c,0]); dc=np.array([0,0,4*c-1,0,4*b,4*a]); x=X[F]; p=np.einsum('n,eni->ei',N,x); A=np.linalg.norm(np.cross(np.einsum('n,eni->ei',da-dc,x),np.einsum('n,eni->ei',db-dc,x)),axis=1)/2
        t=fn(p)*(w*A)[:,None]; [np.add.at(f,F[:,n],N[n]*t) for n in range(6)]
    return f
def cases(part,X,F,vol,T):
    """unit loads on the half, 100 kN (1e5 N) or 100 kNm (1e8 Nmm)"""
    o={}
    for k,(cx,cz,r,y0,y1) in BORE[part].items():
        d=np.abs(np.hypot(X[:,0]-cx,X[:,2]-cz)-r)<.6; d&=(X[:,1]>=y0-1)&(X[:,1]<=y1+1); f=F[d[F].all(1)]; assert len(f)>8,(part,k,len(f)); yc=(y0+y1)/2; rh=lambda p:np.stack([(p[:,0]-cx)/r,0*p[:,0],(p[:,2]-cz)/r],1)
        for i,c in ((0,'x'),(2,'z')):
            a=press(X,f,lambda p:rh(p)*rh(p)[:,[i]]); o[f'{k} {c}']=a*1e5/a[:,i].sum(); b=press(X,f,lambda p:rh(p)*rh(p)[:,[i]]*(p[:,[1]]-yc)); b-=a*b[:,i].sum()/a[:,i].sum(); o[f'{k} {c}m']=b*1e8/(b[:,i]*X[:,1]).sum()      # force i with lever y: moment 100 kNm
        a=press(X,f,lambda p:np.tile([0,1.,0],(len(p),1))); o[f'{k} y']=a*1e5/a[:,1].sum()
    if part=='hitch':
        d=np.abs(X[:,0]-X[:,0].max())<.1; f=F[d[F].all(1)]; c=X[F[:,:3]].mean(1); f=F[d[F].all(1)&(np.hypot(c[:,1],c[:,2]-100)>250)]      # bolt zone outside a 500 mm circle, bolts not known; tag ending in b: a solid 200 mm block stands for a stiff cutter body
        for i,c in enumerate('xyz'): a=press(X,f,lambda p:np.tile(np.eye(3)[i],(len(p),1))); o[f'FL {c}']=a*1e5/a[:,i].sum()
        e=lambda g:press(X,f,g); z=lambda p:p[:,2]-100; Z0=0*np.zeros(1)
        a=e(lambda p:np.stack([z(p),0*z(p),0*z(p)],1)); a-=o['FL x']/1e5*a[:,0].sum(); o['FL my']=a*1e8/(a[:,0]*(X[:,2]-100)).sum()      # moment about y: z*fx
        a=e(lambda p:np.stack([p[:,1],0*z(p),0*z(p)],1)); o['FL mz']=-a*1e8/(a[:,0]*X[:,1]).sum()                                      # about z: -y*fx (antisymmetric)
        a=e(lambda p:np.stack([0*z(p),-z(p),p[:,1]],1)); o['FL mx']=a*1e8/(a[:,2]*X[:,1]-a[:,1]*(X[:,2]-100)).sum()                       # about x: y*fz-z*fy (antisymmetric)
    m=np.zeros(len(X)); np.add.at(m,T.ravel(),np.repeat(vol/20*-1,10)); m2=np.zeros(len(X)); [np.add.at(m2,T[:,n],vol*(-.05 if n<4 else .2)) for n in range(10)]; W=m2.sum()
    for i,c in enumerate('xyz'): a=np.zeros((len(X),3)); a[:,i]=m2/W*1e5; o[f'g {c}']=a
    return o
def solve(part,h,balls=(),tag=''):
    import pypardiso; t0=time.time(); X,T,F=mesh(part,h,balls,200 if tag.endswith('b') else 0); print(part,h,len(T),'elements',len(X),'nodes',round(time.time()-t0),'s',flush=True); K,vol=stiff(X,T); print('  half mass',round(vol.sum()*7.85e-6,1),'kg; smallest element volume',vol.min().round(2),round(time.time()-t0),'s',flush=True); C=cases(part,X,F,vol,T); nm=list(C); R=np.stack([C[n].ravel() for n in nm],1); U={}
    z0=np.nonzero(X[:,1]<1e-3)[0]; ext=np.unique(F)
    for kind in ('sym','anti'):
        a,b=ext[np.argmin(X[ext,0])],ext[np.argmax(X[ext,0])]; c=ext[np.argmax(X[ext,2]-1e-3*X[ext,1])]
        fx=np.r_[z0*3+1,[a*3,a*3+2,b*3+2]] if kind=='sym' else np.r_[z0*3,z0*3+2,[a*3+1,b*3+1,c*3+1]]; free=np.setdiff1d(np.arange(3*len(X)),fx); A=K[free][:,free].tocsr(); A.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.factorize(A); x=np.zeros((3*len(X),len(nm))); x[free]=ps.solve(A,R[free]); ps.free_memory(everything=True); full=K+sp.triu(K,1).T; U[kind]=x; e=np.abs((full@x-R)[free]).max(); print('  ',kind,'residual',round(float(e),3),'N',round(time.time()-t0),'s',flush=True)
    rs=lambda f:np.array([f[:,0].sum()/1e3,f[:,2].sum()/1e3,(X[:,2]*f[:,0]-X[:,0]*f[:,2]).sum()/1e6,f[:,1].sum()/1e3,(X[:,1]*f[:,2]-X[:,2]*f[:,1]).sum()/1e6,(X[:,0]*f[:,1]-X[:,1]*f[:,0]).sum()/1e6]); r=np.array([rs(C[n]) for n in nm]); r=np.block([[r[:,:3],0*r[:,:3]],[0*r[:,:3],r[:,3:]]])      # resultants that symmetry does not carry
    sl={}      # tilt of every bore along y under each symmetric unit load, mm/mm, in x and z
    for k,(cx,cz,rr,y0,y1) in BORE[part].items():
        i=np.nonzero((np.abs(np.hypot(X[:,0]-cx,X[:,2]-cz)-rr)<.6)&(X[:,1]>=y0-1)&(X[:,1]<=y1+1))[0]; y=X[i,1]-X[i,1].mean(); sl[k]=np.stack([(U['sym'][i*3+c]*y[:,None]).sum(0)/(y@y) for c in (0,2)])
    ex=np.unique(F); Sg={}; cnt=np.zeros(len(X)); [np.add.at(cnt,T[:,n],1) for n in range(10)]; S_={k:np.zeros((len(nm),len(X),6),np.float32) for k in U}
    P=np.array([[.5854102 if i==j else .1381966 for j in range(4)] for i in range(4)]); IP=np.linalg.inv(P); Lc=np.vstack([np.eye(4)]+[[(np.eye(4)[a]+np.eye(4)[b])/2 for a,b in PR]])@IP       # Gauss values to the ten nodes, linear
    for a in range(0,len(T),4000):
        t=T[a:a+4000]; d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); BB=[bmat(X,t,L)[0] for L in GP]
        for k in U: s=np.stack([np.einsum('ij,ejk,ekc->ceji',DM,B,U[k][d],optimize=True) if False else np.einsum('eik,ekc->cei',DM@B,U[k][d],optimize=True) for B in BB],2); q=np.einsum('ng,cegi->ceni',Lc,s); [np.add.at(S_[k],(slice(None),t[:,n]),q[:,:,n].astype(np.float32)) for n in range(10)]
    for k in U: S_[k]/=cnt[None,:,None]
    np.savez(OUT/f'rc_{part}{tag}.npz',names=nm,X=X[ex],F=np.searchsorted(ex,F),sym=S_['sym'][:,ex],anti=S_['anti'][:,ex],res=r,sk=list(sl),sl=np.array(list(sl.values())),h=h,mass=2*vol.sum()*7.85e-6); print('  saved',len(ex),'surface nodes',round(time.time()-t0),'s')
if __name__=='__main__':
    if sys.argv[1]=='test':      # beam 100x50 (half width) x 1000, bending and tension by hand
        import cadquery as cq
        print('no test part')
    b=[(tuple(map(float,a.split(',')[:3])),float(a.split(',')[3]),float(a.split(',')[4])) for a in sys.argv[4:]]; solve(sys.argv[1],float(sys.argv[2]),b,sys.argv[3] if len(sys.argv)>3 else '')
