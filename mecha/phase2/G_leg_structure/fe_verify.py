"""Model check against hand calculation: closed box cantilever and an open channel with sideways load (warping). Run: python fe_verify.py [mesh mm]"""
import sys,time; from fe import *
sz=float(sys.argv[1]) if len(sys.argv)>1 else 50.; L,h,b,tf,tw=2000.,400.,300.,20.,16.; H,Bm=h-tf,b-tw
P=[dict(name=f'flange {s}',t=tf,pts=[(0,s*H/2,-Bm/2),(L,s*H/2,-Bm/2),(L,s*H/2,Bm/2),(0,s*H/2,Bm/2)]) for s in (1,-1)]+[dict(name=f'web {s}',t=tw,pts=[(0,-H/2,s*Bm/2),(L,-H/2,s*Bm/2),(L,H/2,s*Bm/2),(0,H/2,s*Bm/2)]) for s in (1,-1)]
t0=time.time(); m=Model(P,sz); a=m.where(lambda x:abs(x[0])<.1); e=m.where(lambda x:abs(x[0]-L)<.1)
m.solve('verify',[(a,(0,0,0)),(e,(L,0,0))],[(0,'T',1,3),(0,'R',1,3)],[[(1,'T',2,1e5)],[(1,'R',1,1e8)]])
I=2*(Bm*tf**3/12+Bm*tf*(H/2)**2)+2*tw*H**3/12; x=L/2; s_=1e5*(L-x)*(H/2)/I; tau=1e8/(2*H*Bm*tw)
at=lambda f:np.where(f(m.xyz))[0]; k=at(lambda q:(abs(q[:,0]-x)<sz*.6)&(abs(q[:,1]-H/2)<1)&(abs(q[:,2])<Bm*.2)); sx=m.SM[0,k,0]; w=np.polyfit(m.xyz[k,0],sx,1); fs=np.polyval(w,x); k=at(lambda q:(abs(q[:,0]-x)<sz)&(abs(q[:,2]-Bm/2)<1)&(abs(q[:,1])<H*.3)); ft=abs(m.SM[1,k,3]).mean()
de=1e5*L**3/3/210e3/I+1e5*L/(80769.*2*tw*H); k=at(lambda q:abs(q[:,0]-L)<1); du=m.DU[0,k,1].mean()
print(f'{sz:g} mm, {len(m.N)} nodes, {time.time()-t0:.0f} s: bending stress {fs:.2f} against {s_:.2f} MPa; torsion shear {ft:.2f} against {tau:.2f}; tip deflection {du:.3f} against {de:.3f} mm; hot-spot points {len(m.H["x"])}')
