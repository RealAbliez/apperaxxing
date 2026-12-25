"""Review B, recheck 1: own shell model code for package G's plates. The plate outlines and thicknesses are read as data (g_plates.json, dumped once from G's design.py); meshing, solving, loads and evaluation are own.
S6 triangles, thickness of each element from its centroid, junction lines from nodes shared by two plates. N, mm, MPa."""
import gmsh,numpy as np,subprocess,os,pathlib,math,json
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,Point
from shapely import contains_xy
H=pathlib.Path(__file__).resolve().parent; SCR=pathlib.Path('/tmp/claude-0/s/358939643665/scratchpad/review_B/fe'); SCR.mkdir(parents=True,exist_ok=True)
def plates(k): return json.load(open(H/'g_plates.json'))[k]
def axes(p):
    P=np.array(p['pts'],float); n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a-P[0],b-P[0])
    n/=np.linalg.norm(n); u=P[1]-P[0]; u/=np.linalg.norm(u); return P[0],u,np.cross(n,u),n
class Sh:
    def __init__(s,PL,size,refine=()):
        s.PL=PL; s.grp=np.array([p.get('g',i) for i,p in enumerate(PL)]); s.ax=[axes(p) for p in PL]; gmsh.initialize(); o=gmsh.option.setNumber; o('General.Terminal',0); o('General.NumThreads',1); g=gmsh.model.occ
        def poly(L): q=[g.addPoint(*map(float,x)) for x in L]; return (2,g.addPlaneSurface([g.addCurveLoop([g.addLine(q[i],q[(i+1)%len(q)]) for i in range(len(q))])]))
        own=[];cutl=[]
        for p,(c0,u,v,n) in zip(PL,s.ax):
            D=lambda c,r:(2,g.addDisk(*map(float,c),r,r,zAxis=list(n),xAxis=list(u))); q=[poly(p['pts'])]
            for c,r in p.get('disks',[]): q=g.fuse(q,[D(c,r)])[0]
            for c,r in p.get('holes',[]): q=g.cut(q,[D(c,r)])[0]
            for L in p.get('cuts',[]): q=g.cut(q,[poly(L)])[0]
            own.append(q); z=[poly(L) for L,_ in p.get('zones',[])]+[D(c,r) for c,r,_ in p.get('rings',[])]
            for t in z: cutl+=g.intersect(q,[t],removeObject=False)[0]
        _,mp=g.fragment([d for q in own for d in q]+cutl,[]); g.synchronize(); face={}; k=0
        for i,q in enumerate(own):
            for _ in q:
                for d in mp[k]: face.setdefault(d[1],i)
                k+=1
        F=gmsh.model.mesh.field; fs=[]
        for c,r,h in refine:
            a=F.add('Ball'); [F.setNumber(a,x,float(y)) for x,y in (('XCenter',c[0]),('YCenter',c[1]),('ZCenter',c[2]),('Radius',r),('Thickness',2*r),('VIn',h),('VOut',size))]; fs.append(a)
        if fs: m=F.add('Min'); F.setNumbers(m,'FieldsList',fs); F.setAsBackgroundMesh(m); o('Mesh.MeshSizeExtendFromBoundary',0); o('Mesh.MeshSizeFromPoints',0)
        o('Mesh.MeshSizeMax',size); o('Mesh.MeshSizeMin',size/30); o('Mesh.Algorithm',6); gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2); ids,x,_=gmsh.model.mesh.getNodes(); x=x.reshape(-1,3); X={int(a):b for a,b in zip(ids,x)}
        C=[];PI=[]
        for st,i in face.items():
            for ty,_,con in zip(*gmsh.model.mesh.getElements(2,st)): assert ty==9; c=np.array(con,int).reshape(-1,6); C.append(c); PI+=[i]*len(c)
        gmsh.finalize(); s.C=np.concatenate(C); s.PI=np.array(PI); u=np.unique(s.C); s.no=np.zeros(u.max()+1,int); s.no[u]=np.arange(len(u)); s.X=np.array([X[i] for i in u]); s.C=s.no[s.C]; s.th=np.zeros(len(s.C)); ce=s.X[s.C[:,:3]].mean(1)
        for i,p in enumerate(PL):
            m=np.where(s.PI==i)[0]; c0,a,b,n=s.ax[i]; q=lambda L:np.stack([(np.atleast_2d(np.array(L,float))-c0)@a,(np.atleast_2d(np.array(L,float))-c0)@b],1); w=q(ce[m]); t=np.full(len(m),float(p['t']))
            for L,tt in p.get('zones',[]): t[contains_xy(Polygon(q(L)).buffer(0),w[:,0],w[:,1])]=tt
            for c,r,tt in p.get('rings',[]): t[np.hypot(*(w-q([c])[0]).T)<r]=tt
            s.th[m]=t
    def ring(s,c,r,names=None,tol=.7):
        m=np.where(abs(np.linalg.norm(s.X-np.array(c,float),axis=1)-r)<tol)[0]
        if names is not None: ok=np.unique(s.C[np.isin(s.PI,[i for i,p in enumerate(s.PL) if p['name'].startswith(names)])]); m=np.intersect1d(m,ok)
        assert len(m)>5,('no ring',c,r); return m
    def run(s,name,rigid,bc,steps,beams=(),nb=()):
        """rigid [(node idx,ref xyz)], bc [(ref,'T'|'R',a,b) or ('N',idx,a,b) or ('B',beam node,a,b)], beams [dict(st=[(xyz,rigid or None)],D,d)], steps [[(id,'T'|'R'|'B',dof,val)]]; beam node id = 100*beam+station"""
        n0=len(s.X); L=['*NODE,NSET=NALL']+[f'{i+1},{a:.6f},{b:.6f},{c:.6f}' for i,(a,b,c) in enumerate(s.X)]; rf=lambda k:2000001+k; ro=lambda k:2100001+k; bn=lambda q:2200001+q
        for k,(_,x) in enumerate(rigid): L+=[f'{z},{x[0]},{x[1]},{x[2]}' for z in (rf(k),ro(k))]
        for t in np.unique(s.th): L.append(f'*ELEMENT,TYPE=S6,ELSET=T{int(round(t*100))}'); L+=[f'{e+1},'+','.join(str(z+1) for z in s.C[e]) for e in np.where(s.th==t)[0]]
        L+=['*MATERIAL,NAME=ST','*ELASTIC','210000.,0.3']
        for t in np.unique(s.th): L+=[f'*SHELL SECTION,ELSET=T{int(round(t*100))},MATERIAL=ST',f'{t}']
        rg=[[list(np.asarray(a)+1),x] for a,x in rigid]; e=len(s.C)
        for q,b in enumerate(beams):
            X=[np.array(x,float) for x,_ in b['st']]; L+=['*NODE,NSET=NALL']+[f'{bn(100*q+j)},{x[0]},{x[1]},{x[2]}' for j,x in enumerate(X)]+[f'{bn(100*q+50+j)},{m[0]},{m[1]},{m[2]}' for j,m in enumerate((a+c)/2 for a,c in zip(X,X[1:]))]+[f'*ELEMENT,TYPE=B32,ELSET=B{q}']
            for j in range(len(X)-1): e+=1; L.append(f'{e},{bn(100*q+j)},{bn(100*q+50+j)},{bn(100*q+j+1)}')
            d=X[-1]-X[0]; up='0.,1.,0.' if abs(d[1])<1 else '1.,0.,0.'; r=((b['D']**4-b['d']**4)**.25)/2; L+=[f'*BEAM SECTION,ELSET=B{q},MATERIAL=ST,SECTION=CIRC',f'{r:.4f}',up]
            for j,(_,k) in enumerate(b['st']):
                if k is not None: rg[k][0].append(bn(100*q+j))
        for k,(ns,_) in enumerate(rg): L+=[f'*NSET,NSET=R{k}']+[f'{z},' for z in ns]+[f'*RIGID BODY,NSET=R{k},REF NODE={rf(k)},ROT NODE={ro(k)}']
        nd=lambda k,t:{'T':rf,'R':ro,'B':bn}[t](k); L.append('*BOUNDARY')
        for b in bc: L+=[f'{z+1},{b[2]},{b[3]}' for z in b[1]] if b[0]=='N' else [f'{nd(b[0],b[1])},{b[2]},{b[3]}']
        for st in steps: L+=['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{nd(k,t)},{d},{v}' for k,t,d,v in st]+['*EL FILE,OUTPUT=3D','S','*END STEP']
        nm=f'{name}_{os.getpid()}'; (SCR/f'{nm}.inp').write_text('\n'.join(L)+'\n'); r=subprocess.run(['nice','ccx','-i',nm],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','CCX_NPROC_EQUATION_SOLVER':'1','CCX_NPROC_STIFFNESS':'1'})
        if 'Job finished' not in r.stdout: print(r.stdout[-1200:]); raise SystemExit('ccx failed')
        s.read(nm); [f.unlink() for f in SCR.glob(nm+'.*')]; return s
    def read(s,nm):
        raw=(SCR/f'{nm}.frd').read_bytes().split(b'\n'); EL={}; S=[]; i=0
        while i<len(raw):
            l=raw[i]
            if l.startswith(b'    3C'):
                i+=1
                while not raw[i].startswith(b' -3'):
                    r=raw[i]
                    if r.startswith(b' -1'): cur=int(r[3:13]); EL[cur]=[]
                    else: EL[cur]+=[int(r[k:k+10]) for k in range(3,len(r.rstrip()),10)]
                    i+=1
            elif l.startswith(b' -4  STRESS'):
                while raw[i].startswith((b' -4',b' -5')): i+=1
                j=i
                while raw[j].startswith(b' -1'): j+=1
                a=np.frombuffer(b''.join(x.ljust(85) for x in raw[i:j]),dtype=np.dtype([('k','S3'),('n','S10'),('v','S12',(6,))])); S.append((a['n'].astype(int),a['v'].astype(np.float32))); i=j; continue
            i+=1
        n=S[0][0]; ix=np.zeros(n.max()+1,int); ix[n]=np.arange(len(n)); S=np.stack([v for _,v in S]); G=[EL[k+1] for k in range(len(s.C))]; G=ix[np.array([[c[0],c[1],c[2],c[6],c[7],c[8],c[3],c[4],c[5],c[12],c[13],c[14]] for c in G])]
        # one point per (plate, thickness, node)
        key=s.PI[:,None]*10**9+np.round(s.th*10).astype(int)[:,None]*10**6+s.C; assert len(s.X)<10**6; uq,inv=np.unique(key,return_inverse=True); inv=inv.reshape(-1); cnt=np.bincount(inv).astype(np.float32); m=len(uq); out=[]
        for a in (G[:,:6],G[:,6:]):
            o=np.zeros((len(S),m,6),np.float32); np.add.at(o,(slice(None),inv),S[:,a.reshape(-1)]); out.append(o/cnt[None,:,None])
        s.bot,s.top=out; s.pp=uq//10**9; s.pt=(uq//10**6%1000)/10.; nd=uq%10**6; s.px=s.X[nd]; s.tri=inv.reshape(-1,6)
        # distance to weld toes: nodes shared with other plates, or thickness steps
        own={}; s.d=np.full(m,1e9); s.dl=np.full(m,1e9); s.near=np.full(m,-1)
        for k in range(m): own.setdefault(nd[k],[]).append(k)
        J={}
        for n_,L in own.items():
            for k in L:
                o=[q for q in L if s.grp[s.pp[q]]!=s.grp[s.pp[k]]]; w=[q for q in L if s.pp[q]==s.pp[k] and s.pt[q]>s.pt[k]]
                if o: t=max(s.pt[q] for q in o); J.setdefault((s.pp[k],t),[]).append((s.px[k],t/2+.5*min(t,s.pt[k]))); 
                elif w: J.setdefault((s.pp[k],-s.pt[k]),[]).append((s.px[k],0.))
        for (p,t),L in J.items():
            P=np.array([a for a,_ in L]); off=max(b for _,b in L); m_=np.where((s.pp==p)&((t>0)|(s.pt==-t)))[0]; d,_=cKDTree(P).query(s.px[m_]); s.d[m_]=np.minimum(s.d[m_],d-off); s.dl[m_]=np.minimum(s.dl[m_],d)
        s.name=np.array([p['name'] for p in s.PL])[s.pp]
    def save(s,n): np.savez(SCR.parent/f'{n}.npz',bot=s.bot,top=s.top,px=s.px,pt=s.pt,name=s.name.astype(str),d=s.d,dl=s.dl)
    def peak(s,A,ok,ch=300):
        """A (step,pose): largest von Mises mid and face per point"""
        ix=np.where(ok)[0]; mid=np.zeros(len(ix)); fc=mid.copy(); ar=np.zeros(len(ix),int); A=A.astype(np.float32)
        for k in range(0,A.shape[1],ch):
            a=A[:,k:k+ch]; B=np.tensordot(a.T,s.bot[:,ix],1); T=np.tensordot(a.T,s.top[:,ix],1); v=vm((B+T)/2); m=v.max(0); ar=np.where(m>mid,k+v.argmax(0),ar); mid=np.maximum(mid,m); fc=np.maximum(fc,np.maximum(vm(B).max(0),vm(T).max(0)))
        return ix,mid,fc,ar
    def mass(s): a=s.X[s.C[:,:3]]; return float((np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2*s.th).sum()*7.85e-6)
    def table(s,A,skip=None,n=6,f=(1.,.5,0.)):
        """top plates for three clearances (in plate thicknesses from the toe)"""
        o={}
        for q in f:
            ok=s.d>=q*s.pt-1e-6
            if skip is not None: ok&=~skip
            ix,mid,fc,ar=s.peak(A,ok); L=[]; nm=s.name[ix]
            for z in np.unique(nm): k=np.where(nm==z)[0]; i=k[mid[k].argmax()]; L.append((round(float(mid[i]),1),round(float(fc[k].max()),1),str(z),[round(float(v)) for v in s.px[ix[i]]],int(ar[i])))
            o[q]=sorted(L,reverse=True)[:n]
        return o
def vm(q): return np.sqrt(.5*((q[...,0]-q[...,1])**2+(q[...,1]-q[...,2])**2+(q[...,2]-q[...,0])**2)+3*(q[...,3]**2+q[...,4]**2+q[...,5]**2))
def prune(A,k=1500,n=8000):
    """load rows that are extreme along random directions"""
    if A.shape[1]<=k: return np.arange(A.shape[1])
    B=A/(np.sqrt((A*A).mean(1))+1e-9)[:,None]; D=np.random.default_rng(7).normal(size=(n,len(A))); return np.unique(np.concatenate([(D[i:i+100]@B).argmax(1) for i in range(0,n,100)]))
