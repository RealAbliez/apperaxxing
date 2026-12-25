"""Shell models for package A: plates -> gmsh (OCC fragment, quadratic triangles and quads) -> CalculiX S6/S8R -> stress at the integration points, mid-plane and both faces.
Loads are statically equivalent nodal forces (no rigid patches, so nothing is stiffened by the loading). Units N, mm, MPa. Scratch goes to $MECHA_SCRATCH. Two threads at most."""
import os,re,math,subprocess,pathlib,numpy as np
SCR=pathlib.Path(os.environ.get('MECHA_SCRATCH',__import__('tempfile').gettempdir()+'/A_legs_structure'))/'fe'; SCR.mkdir(parents=True,exist_ok=True); NT=int(os.environ.get('FE_THREADS','1'))      # solver threads; two at most on this machine, so 2 only when nothing else of package A runs
class Model:
    """plates: dict(name, t, pts=[polygon] or cyl=(x,y,z0,z1,r) or ring=(x,y,z,ro,ri); cuts=[polygons], holes=[(x,y,z,r,axis)], boxcuts=[(x0,x1,y0,y1,z0,z1)])"""
    def __init__(s,plates,size,refine=(),tol=1e-3):
        import gmsh; gmsh.initialize(); O=gmsh.option.setNumber; O('General.Terminal',0); O('General.NumThreads',NT); occ=gmsh.model.occ; O('Geometry.OCCBooleanPreserveNumbering',0)
        def poly(P): pt=[occ.addPoint(*map(float,q)) for q in P]; return occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(pt[i],pt[(i+1)%len(pt)]) for i in range(len(pt))])])
        own=[]
        for p in plates:
            if 'pts' in p: d=[(2,poly(p['pts']))]
            elif 'cyl' in p: x,y,z0,z1,r=p['cyl']; c=occ.addCircle(x,y,z0,r); d=[q for q in occ.extrude([(1,c)],0,0,z1-z0) if q[0]==2]
            elif 'ringy' in p: x,y,z,ro,ri=p['ringy']; k_=dict(zAxis=(0,1,0),xAxis=(1,0,0)); d=occ.cut([(2,occ.addDisk(x,y,z,ro,ro,**k_))],[(2,occ.addDisk(x,y,z,ri,ri,**k_))])[0]
            else: x,y,z,ro,ri=p['ring']; d=occ.cut([(2,occ.addDisk(x,y,z,ro,ro))],[(2,occ.addDisk(x,y,z,ri,ri))])[0]
            for c in p.get('cuts',[]): d=occ.cut(d,[(2,poly(c))])[0]
            for x0,x1,y0,y1,z0,z1 in p.get('boxcuts',[]): d=occ.cut(d,[(3,occ.addBox(x0,y0,z0,x1-x0,y1-y0,z1-z0))])[0]
            for q,h in p.get('prisms',[]): d=occ.cut(d,[w for w in occ.extrude([(2,poly(q))],0,0,h) if w[0]==3])[0]
            for x,y,z,r,ax in p.get('holes',[]): d=occ.cut(d,[(2,occ.addDisk(x,y,z,r,r,zAxis=ax,xAxis=(ax[1],ax[2],ax[0])))])[0]
            own.append(d)
        allS=[q for d in own for q in d]; _,mp=occ.fragment(allS,[]); occ.synchronize(); tag={}; k=0
        for i,d in enumerate(own):
            for _ in d:
                for q in mp[k]: tag.setdefault(q[1],i)
                k+=1
        F=gmsh.model.mesh.field; f=[]
        for b,h,*th_ in refine:
            a=F.add('Box'); [F.setNumber(a,n,float(v)) for n,v in zip(('XMin','XMax','YMin','YMax','ZMin','ZMax'),b)]; F.setNumber(a,'VIn',h); F.setNumber(a,'VOut',size); F.setNumber(a,'Thickness',th_[0] if th_ else 2*size); f.append(a)
        if f: m=F.add('Min'); F.setNumbers(m,'FieldsList',f); F.setAsBackgroundMesh(m); O('Mesh.MeshSizeExtendFromBoundary',0); O('Mesh.MeshSizeFromPoints',0)
        for n,v in (('Mesh.MeshSizeMax',size),('Mesh.MeshSizeMin',size/12),('Mesh.RecombineAll',1),('Mesh.Algorithm',8),('Mesh.RecombinationAlgorithm',1),('Mesh.SecondOrderIncomplete',1),('Mesh.SecondOrderLinear',1)): O(n,v)
        gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2); ids,xyz,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(ids.max())+1,3)); X[ids.astype(int)]=np.reshape(xyz,(-1,3)); s.E=[]; s.pl=[]
        for st,i in tag.items():
            for ty,con in zip(*gmsh.model.mesh.getElements(2,st)[::2]):
                nn={9:6,16:8}[ty]
                for c in np.array(con,int).reshape(-1,nn): s.E.append(c); s.pl.append(i)
        gmsh.finalize(); E2=[]; p2=[]; Xn=[]; s.split=0
        for c,i in zip(s.E,s.pl):      # a quad with a corner over 165 deg gets a negative Jacobian: split it at that corner into two triangles
            if len(c)==8:
                q=X[c[:4]]; e1,e0=np.roll(q,-1,0)-q,np.roll(q,1,0)-q; n=np.cross(q[2]-q[0],q[3]-q[1]); n/=np.linalg.norm(n); sn=(np.cross(e1,e0)@n)/np.linalg.norm(e1,axis=1)/np.linalg.norm(e0,axis=1); cs=(e1*e0).sum(1)/np.linalg.norm(e1,axis=1)/np.linalg.norm(e0,axis=1); k=int(np.argmin(np.where((sn<.26)&(cs<0),sn-1,9.)))
                if sn[k]<.26 and cs[k]<0: r=[(k+j)%4 for j in range(4)]; m=len(X)+len(Xn); Xn.append((q[r[0]]+q[r[2]])/2); v=c[:4]; w=c[4:]; E2+=[np.array([v[r[0]],v[r[1]],v[r[2]],w[r[0]],w[r[1]],m]),np.array([v[r[0]],v[r[2]],v[r[3]],m,w[r[2]],w[r[3]]])]; p2+=[i,i]; s.split+=1; continue
            E2.append(c); p2.append(i)
        s.E,s.pl=E2,p2; X=np.vstack([X]+[np.array(Xn)]) if Xn else X; s.X=X; s.P=plates; s.pl=np.array(s.pl); s.names=[p['name'] for p in plates]; s.t=np.array([p['t'] for p in plates],float)
        s.used=np.unique(np.concatenate(s.E)); s.cen=np.array([X[c[:len(c)//2]].mean(0) for c in s.E]); s.ele=np.array([len(c)==8 for c in s.E])
        A=[]
        for c in s.E: q=X[c[:len(c)//2]]; A.append(.5*np.linalg.norm(sum(np.cross(q[i]-q[0],q[i+1]-q[0]) for i in range(1,len(q)-1))))
        s.A=np.array(A); s.mass=(s.A*s.t[s.pl]).sum()*7.85e-6; s.nm=np.zeros(len(X)); [np.add.at(s.nm,c[len(c)//2:],a*s.t[i]*7.85e-6/(len(c)//2)) for c,a,i in zip(s.E,s.A,s.pl)]
        s.steps=[]; s.sname=[]
        import scipy.sparse as sp; n=len(X); r=np.concatenate([np.full(len(c)-1,c[0]) for c in s.E]); q=np.concatenate([c[1:] for c in s.E]); lab=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(r)),(r,q)),(n,n)),False)[1]; main=np.bincount(lab[s.used]).argmax(); loose=sorted({s.names[i] for c,i in zip(s.E,s.pl) if lab[c[0]]!=main}); assert not loose,('plates not joined to the rest',loose)
    def on(s,names,box=None,fn=None):
        """nodes of the named plates inside a box (x0,x1,y0,y1,z0,z1)"""
        k=[i for i,n in enumerate(s.names) if any(re.fullmatch(q,n) for q in ([names] if isinstance(names,str) else names))]; ns=np.unique(np.concatenate([s.E[e] for e in np.nonzero(np.isin(s.pl,k))[0]])); x=s.X[ns]
        if box is not None: b=np.array(box,float); m=np.all((x>=b[::2]-1)&(x<=b[1::2]+1),1); ns,x=ns[m],x[m]
        if fn is not None: ns=ns[fn(x)]
        assert len(ns)>2,('no nodes',names,box); return ns
    def spread(s,ns,p,F=(0,0,0),M=(0,0,0),w=None):
        """nodal forces on nodes ns that equal force F at point p and moment M"""
        x=s.X[ns]; w=np.ones(len(ns)) if w is None else w; w=w/w.sum(); c=(w[:,None]*x).sum(0); r=x-c; F=np.array(F,float); M=np.array(M,float)+np.cross(np.array(p,float)-c,F)
        I=(w[:,None,None]*((r**2).sum(1)[:,None,None]*np.eye(3)-r[:,:,None]*r[:,None,:])).sum(0); th=np.linalg.lstsq(I,M,rcond=None)[0]; return ns,w[:,None]*(F+np.cross(th,r))
    def edge_weights(s,ns):
        """shares of an even line load along the free edge that nodes ns form: 1/6, 4/6, 1/6 of each element side. Equal shares per node would pull on the plate in jumps"""
        ix={n:i for i,n in enumerate(ns)}; w=np.zeros(len(ns))
        for e in s.E:
            c=len(e)//2
            for i in range(c):
                q=(e[i],e[c+i],e[(i+1)%c])
                if all(k in ix for k in q): L=np.linalg.norm(s.X[q[0]]-s.X[q[2]]); [w.__setitem__(ix[k],w[ix[k]]+L*f) for k,f in zip(q,(1/6,4/6,1/6))]
        assert (w>0).all(),'hole nodes without a side'; return w
    def step(s,name,loads): s.sname.append(name); V=np.zeros((len(s.X),3)); [np.add.at(V,n,f) for n,f in loads]; s.steps.append(V)
    def resultant(s,k,p=(0,0,0)): V=s.steps[k]; return np.r_[V.sum(0),np.cross(s.X-np.array(p,float),V).sum(0)]
    def supports(s):
        """six fixings at three nodes far apart: they carry nothing when a case balances itself"""
        x=s.X[s.used]; a=s.used[np.argmin(x@[1,1,1])]; b=s.used[np.argmax(np.linalg.norm(x-s.X[a],axis=1))]; d=(s.X[b]-s.X[a])/np.linalg.norm(s.X[b]-s.X[a]); r=np.linalg.norm(np.cross(x-s.X[a],d),axis=1); c=s.used[np.argmax(r)]
        i=int(np.argmax(abs(d))); j,k=[q for q in range(3) if q!=i]; n=np.cross(d,s.X[c]-s.X[a]); m=int(np.argmax(abs(n))); s.sup=[(a,1),(a,2),(a,3),(b,j+1),(b,k+1),(c,m+1)]; return s.sup
    def run(s,name,bc=None):
        used=s.used; o=['*NODE,NSET=NALL']+[f'{i},{x[0]:.4f},{x[1]:.4f},{x[2]:.4f}' for i,x in zip(used,s.X[used])]; order=np.r_[np.nonzero(s.ele)[0],np.nonzero(~s.ele)[0]]; s.eid={}
        for i in range(len(s.names)):
            for q,ty in ((True,'S8R'),(False,'S6')):
                e=np.nonzero((s.pl==i)&(s.ele==q))[0]
                if len(e): o.append(f'*ELEMENT,TYPE={ty},ELSET=P{i}'); o+=[f'{k+1},'+','.join(map(str,s.E[k])) for k in e]
        o+=['*ELSET,ELSET=ALLQ']+[f'{k+1},' for k in np.nonzero(s.ele)[0]]+['*ELSET,ELSET=ALLT']+[f'{k+1},' for k in np.nonzero(~s.ele)[0]]
        o+=['*MATERIAL,NAME=ST','*ELASTIC','210000.,0.3']
        for i in range(len(s.names)):
            if (s.pl==i).any(): o+=[f'*SHELL SECTION,ELSET=P{i},MATERIAL=ST',f'{s.t[i]}']
        o+=['*BOUNDARY']+[f'{n},{d},{d}' for n,d in (bc or s.supports())]
        # one job per load case: from the second step of a job on, CalculiX 2.21 printed wrong displacements at some joints and shifted stresses by about 1 % (found by package H, confirmed here)
        out=open(SCR/f'{name}.dat','w'); env={**os.environ,'OMP_NUM_THREADS':str(NT),'CCX_NPROC_EQUATION_SOLVER':str(NT),'CCX_NPROC_STIFFNESS':str(NT),'CCX_NPROC_RESULTS':str(NT)}; job=f'{name}_step'
        for V in s.steps:
            i,j=np.nonzero(abs(V)>1e-9); q=['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{a},{b+1},{V[a,b]:.6g}' for a,b in zip(i,j)]+['*EL PRINT,ELSET=ALLQ','S']+(['*EL PRINT,ELSET=ALLT','S'] if (~s.ele).any() else [])+['*NODE PRINT,NSET=NALL','U','*END STEP']
            (SCR/f'{job}.inp').write_text('\n'.join(o+q)+'\n'); r=subprocess.run(['ccx','-i',job],cwd=SCR,capture_output=True,text=True,env=env)
            if 'Job finished' not in r.stdout: print(r.stdout[-2500:],r.stderr[-500:]); raise SystemExit('ccx failed')
            out.write((SCR/f'{job}.dat').read_text()); out.flush()
        out.close()
        return s.read(name)
    def read(s,name):
        """S[step, element, in-plane point (4), layer (bottom, mid, top), 6]; triangles repeat their third point. U[step,node,3]"""
        ns=len(s.steps); S=np.zeros((ns,len(s.E),4,3,6),np.float32); U=np.zeros((ns,len(s.X),3),np.float32); k=-1; blk=[]; mode=None; last=None
        def flush():
            nonlocal blk
            if not blk: return
            a=np.array(' '.join(blk).split(),float)
            if mode=='U': a=a.reshape(-1,4); U[k,a[:,0].astype(int)]=a[:,1:]
            else:
                a=a.reshape(-1,8); e=a[:,0].astype(int)-1; n=8 if s.ele[e[0]] else 9; v=a[:,2:].reshape(-1,n,6); e=e[::n]
                if n==8: lo,hi=v[:,:4],v[:,4:]; m=(lo+hi)/2; d=(hi-lo)/2*math.sqrt(3); S[k,e,:,0],S[k,e,:,1],S[k,e,:,2]=m-d,m,m+d
                else: lo,mi,hi=v[:,:3],v[:,3:6],v[:,6:]; m=(5*lo+8*mi+5*hi)/18; d=(hi-lo)/2/math.sqrt(.6); q=[0,1,2,2]; S[k,e,:,0],S[k,e,:,1],S[k,e,:,2]=(m-d)[:,q],m[:,q],(m+d)[:,q]
            blk=[]
        first='ALLQ' if s.ele.any() else 'ALLT'
        with open(SCR/f'{name}.dat') as fh:
            for l in fh:
                if 'E+' in l and l.startswith(' stresses'): flush(); mode='S'; k+=first in l
                elif l.startswith(' displacements'): flush(); mode='U'
                elif len(l)>40 and 'INCREMENT' not in l: blk.append(l[:98])       # element, point, six stresses in the element's own axes (local x is global x laid on the plate)
        flush(); s.S,s.U=S,U; return S,U
def vm(a): a=np.asarray(a,float); return np.sqrt(np.maximum(.5*((a[...,0]-a[...,1])**2+(a[...,1]-a[...,2])**2+(a[...,2]-a[...,0])**2)+3*(a[...,3]**2+a[...,4]**2+a[...,5]**2),0))
