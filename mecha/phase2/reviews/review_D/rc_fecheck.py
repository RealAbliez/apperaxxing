import sys; sys.path.insert(0,'/home/user/apperaxxing/mecha/phase2/reviews/review_D')
from rc_fe import *; import rc_fe as R, subprocess, types
# 1 bar by hand: 1000 x 100(half 50) x 80, end load; same assembly, own closed form
import gmsh
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.addBox(0,0,-40,1000,50,80); gmsh.model.occ.synchronize(); gmsh.option.setNumber('Mesh.MeshSizeMax',30); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
ids,x,_=gmsh.model.mesh.getNodes(); X=np.array(x).reshape(-1,3); mp=np.zeros(int(ids.max())+1,int); mp[ids.astype(int)]=np.arange(len(ids)); T=mp[np.array(gmsh.model.mesh.getElements(3)[2][0],int)].reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]; F=mp[np.array(gmsh.model.mesh.getElements(2)[2][0],int)].reshape(-1,6); gmsh.finalize()
K,vol=stiff(X,T); f=F[(abs(X[F][:,:,0]-1000)<1e-6).all(1)]; a=press(X,f,lambda p:np.tile([0,0,1.],(len(p),1))); a*=1e4/a[:,2].sum(); fx=np.r_[(np.nonzero(X[:,0]<1e-6)[0][:,None]*3+np.arange(3)).ravel(),np.nonzero(X[:,1]<1e-6)[0]*3+1]; fr=np.setdiff1d(np.arange(3*len(X)),fx); full=(K+sp.triu(K,1).T).tocsr(); from scipy.sparse.linalg import spsolve
u=np.zeros(3*len(X)); u[fr]=spsolve(full[fr][:,fr].tocsc(),a.ravel()[fr]); w=u.reshape(-1,3)[abs(X[:,0]-1000)<1e-6,2].mean(); I=50*80**3/12; print('bar: end move',round(w,3),'mm, by hand',round(1e4*1e9/3/E_/I+1e4*1000/(5/6*4000*E_/2.6),3))
# 2 hitch, one unit load, same mesh in CalculiX (solid elements, one step)
X,T,F=mesh('hitch',32); K,vol=stiff(X,T); C=cases('hitch',X,F,vol,T); f=C['FL x']; ext=np.unique(F); z0=np.nonzero(X[:,1]<1e-3)[0]; a,b=ext[np.argmin(X[ext,0])],ext[np.argmax(X[ext,0])]
L=['*NODE']+[f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}' for i,p in enumerate(X)]+['*ELEMENT,TYPE=C3D10,ELSET=A']+[f'{i+1},'+','.join(str(n+1) for n in t) for i,t in enumerate(T)]+['*MATERIAL,NAME=S','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=A,MATERIAL=S','*BOUNDARY']+[f'{n+1},2,2' for n in z0]+[f'{a+1},1,1',f'{a+1},3,3',f'{b+1},3,3','*STEP','*STATIC','*CLOAD']+[f'{i+1},{d+1},{f[i,d]:.6e}' for i,d in zip(*np.nonzero(abs(f)>1e-9))]+['*NODE FILE','U','*END STEP']
(OUT/'xchk.inp').write_text('\n'.join(L)+'\n'); r=subprocess.run(['ccx','-i','xchk'],cwd=OUT,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1'}); U=np.zeros((len(X),3)); on=False
for l in open(OUT/'xchk.frd'):
    if l.startswith(' -4  DISP'): on=True
    elif l.startswith(' -3'): on=False
    elif on and l.startswith(' -1'): U[int(l[3:13])-1]=[float(l[13+12*q:25+12*q]) for q in range(3)]
fx=np.r_[z0*3+1,[a*3,a*3+2,b*3+2]]; fr=np.setdiff1d(np.arange(3*len(X)),fx); full=(K+sp.triu(K,1).T).tocsr(); r=(full@U.ravel()-f.ravel())[fr]; print('hitch: force left over when CalculiX displacements are put into my stiffness: largest',abs(r).max().round(1),'N of 100 000; largest move',abs(U).max())
