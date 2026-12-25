"""Checks of solid.py: 1 a bar by hand; 2 the hitch, same mesh and load in CalculiX; 3 forces and moments of every unit load, and the balance of every pose; 4 plate with a hole against the known factor. Writes check_solid.json"""
import json,subprocess,os,pypardiso,cadquery as cq; from solid import *
O={}
def pin(X,T,F,f,fx):
    A,vol=assemble(X,T); fr=np.setdiff1d(np.arange(3*len(X)),fx); K=A[fr][:,fr].tocsr(); K.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.factorize(K); x=np.zeros(3*len(X)); x[fr]=ps.solve(K,f.ravel()[fr]).ravel(); return x.reshape(-1,3)
def stress(X,T,x):
    d=(T[:,:,None]*3+np.arange(3)).reshape(len(T),30); g=np.stack([np.einsum('eij,ej->ei',DM@Bm(X,T,L)[0],x.ravel()[d]) for L in GP]); P=np.vstack([np.eye(4)]+[[(np.eye(4)[i]+np.eye(4)[j])/2 for i,j in ED]])@np.linalg.inv(GP); q=np.einsum('ng,gei->nei',P,g); S=np.zeros((len(X),6)); c=np.zeros(len(X)); [(np.add.at(S,T[:,k],q[k]),np.add.at(c,T[:,k],1)) for k in range(10)]; return S/c[:,None]
X,T,F,_=mesh(cq.Workplane('XY').box(1000,100,80,centered=(False,True,True)),30); on=abs(X[:,0]-1000)<1e-6; w=lump(X,F[on[F].all(1)]); f=np.zeros((len(X),3)); f[:,2]=w/w.sum()*1e4; r=np.nonzero(X[:,0]<1e-6)[0]; x=pin(X,T,F,f,(r[:,None]*3+np.arange(3)).ravel()); I=100*80**3/12; S=stress(X,T,x); t=(abs(X[:,0]-500)<20)&(X[:,2]>39.9)
O['bar']=dict(tip_mm=round(float(x[on,2].mean()),3),hand_mm=round(1e4*1e9/3/E0/I+1e4*1000/(5/6*8000*E0/2.6),3),stress=round(float(np.mean(S[t,0]*500/(1000-X[t,0]))),1),hand=round(-1e4*500*40/I,1))
X,T,F,_=mesh(cq.Workplane('XZ').rect(400,400).circle(20).extrude(20),20,((0,-10,0,26,4),)); on=abs(X[:,0]-200)<1e-6; w=lump(X,F[on[F].all(1)]); w2=lump(X,F[(abs(X[:,0]+200)<1e-6)[F].all(1)]); f=np.zeros((len(X),3)); f[:,0]=(w-w2)*100; a=np.argmin(np.linalg.norm(X-[-200,0,-200],axis=1)); b=np.argmin(np.linalg.norm(X-[200,0,-200],axis=1)); c=np.argmin(np.linalg.norm(X-[-200,-20,-200],axis=1)); x=pin(X,T,F,f,[a*3,a*3+1,a*3+2,b*3+1,b*3+2,c*3+2]); O['hole, 100 MPa pull']=dict(peak=round(float(stress(X,T,x)[:,0].max())),known='about 300 to 310 (factor 3.0 on the gross stress for a 0.1 wide hole, a little more at mid thickness)')
X,T,F,inf=mesh(body('hitch'),30); A,vol=assemble(X,T); L=loads('hitch',X,F,T,vol); U=X[:,PM]; O['largest error of a unit load, share']={}; O['left over in any pose at M2, kN and kNm']={}
for part in ('boom','stick','hitch'):
    if part!='hitch': X_,T_,F_,_=mesh(body(part),50); L_=loads(part,X_,F_,T_,assemble(X_,T_)[1])
    else: X_,T_,F_,L_=X,T,F,L
    u_=X_[:,PM]; e=0
    for n,f in L_.items():
        kd,k,c=n.split(); f=f[:,PM]
        if k in ('FL','g') or k[0]=='M': continue          # M..: pure moments of the pin fit
        ya=seats(part)[k][3]; p=seats(part)[k][0]; i='xyz'.index(c); s=f.sum(0); e=max(e,abs(s-np.eye(3)[i]*1e5).max()/1e5)
        if c!='z': e=max(e,abs((f[:,i]*u_[:,2]).sum()/1e5-ya)/ya)
    O['largest error of a unit load, share'][part]=round(float(e),5)
    # whole part = left half + its mirror (symmetric steps) or negative mirror (antisymmetric steps); force and moment left over in every pose
    class Q(C.Res): pass
    R=Q(); R.part=part; R.names=list(L_); R.mass=2*assemble(X_,T_)[1].sum()*7.85e-6; W6=[]
    for n in R.names: g=L_[n][:,PM]; s_=np.array([1,1,-1.]) if n.startswith('sym') else np.array([-1,-1,1.]); m_=np.array([1,1,-1.]); t=lambda x,h:np.cross(x,h).sum(0); W6.append(np.r_[(g+g*s_).sum(0)/1e3,(t(u_,g)+t(u_*m_,g*s_))/1e6])
    M=C.Sweep(R).M; O['left over in any pose at M2, kN and kNm'][part]=np.abs(np.einsum('us,cuk,ek->ces',np.array(W6),M,np.array([[141.4,0,0,1],[0,141.4,0,1],[0,0,141.4,1]]))).max((0,1)).round(2).tolist()
f=L['anti W x']+L['anti FL z']*.3; z0=np.nonzero(X[:,1]<1e-3)[0]; ext=np.unique(F); a,b=ext[np.argmin(X[ext,0])],ext[np.argmax(X[ext,0])]; far=ext[np.argmax(U[ext,1]-1e-3*U[ext,2])]; fx=np.r_[z0*3,z0*3+2,a*3+1,b*3+1,far*3+1]; x=pin(X,T,F,f,fx)
o=['*NODE,NSET=N']+[f'{i+1},{p[0]:.7f},{p[1]:.7f},{p[2]:.7f}' for i,p in enumerate(X)]+['*ELEMENT,TYPE=C3D10,ELSET=A']+[f'{i+1},'+','.join(str(n+1) for n in t) for i,t in enumerate(T)]+['*MATERIAL,NAME=S','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=A,MATERIAL=S','*BOUNDARY']+[f'{d//3+1},{d%3+1}' for d in fx]+['*STEP','*STATIC','*CLOAD']+[f'{i+1},{d+1},{f[i,d]:.7e}' for i,d in zip(*np.nonzero(abs(f)>1e-9))]+['*NODE PRINT,NSET=N','U','*END STEP']; (SD/'xc.inp').write_text('\n'.join(o)+'\n'); subprocess.run(['ccx','-i','xc'],cwd=SD,capture_output=True,env={**os.environ,'OMP_NUM_THREADS':'1'}); u=np.array([l.split()[1:] for l in open(SD/'xc.dat') if len(l.split())==4 and l.split()[0].isdigit()],float); O['hitch against CalculiX']=dict(largest_move_mm=round(float(abs(x).max()),4),largest_difference_mm=float(f'{abs(u-x).max():.2g}'))
json.dump(O,open(HERE/'check_solid.json','w'),indent=1); print(json.dumps(O,indent=1))
