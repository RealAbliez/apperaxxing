"""Shell finite elements: planar mid-surface plates -> gmsh -> S8R/S6 elements -> CalculiX -> stresses at both faces and mid-plate, hot-spot stress at every weld toe.
Units N, mm, MPa. Scratch files go to $G_SCRATCH. At most two threads.
A plate is dict(name, t, pts=[3D outline], holes=[(centre, radius)], cuts=[outlines], disks=[(centre, radius)] added, rings=[(centre, radius, t)] thicker discs, zones=[(outline, t)])."""
import gmsh,numpy as np,subprocess,os,pathlib,math
from scipy.spatial import cKDTree
import tempfile; SCR=pathlib.Path(os.environ.get('G_SCRATCH',tempfile.gettempdir()+'/package_G/fe')); SCR.mkdir(parents=True,exist_ok=True); NT=os.environ.get('G_THREADS','2')
MULTI=True      # several load steps in one CalculiX job. fe_steps.py ran every step alone as well: stresses are identical, only some displacements of plate edges differ, and no result here uses displacements of a later step
WLEG=.5          # weld leg on the plate face as a share of the thinner plate (full penetration with reinforcing fillet)
def frame(pts):
    P=np.array(pts,float); a=P[1]-P[0]; a/=np.linalg.norm(a); k=2
    n=sum(np.cross(P[i]-P[0],P[i+1]-P[0]) for i in range(1,len(P)-1)); n/=np.linalg.norm(n); assert abs((P-P[0])@n).max()<.5,('not planar',abs((P-P[0])@n).max()); return P[0],a,np.cross(n,a),n
class Model:
    def __init__(s,plates,size,refine=(),fields=()):
        s.p=plates; s.h=size; s.tubes=[]; s.fr=[frame(p['pts']) for p in plates]
        gmsh.initialize(); opt=gmsh.option.setNumber; opt('General.Terminal',0); opt('General.NumThreads',1); occ=gmsh.model.occ
        def poly(P): q=[occ.addPoint(*map(float,x)) for x in P]; l=[occ.addLine(q[i],q[(i+1)%len(q)]) for i in range(len(q))]; return (2,occ.addPlaneSurface([occ.addCurveLoop(l)]))
        own=[];sub=[]
        for i,p in enumerate(plates):
            o,a,b,n=s.fr[i]; D=lambda c,r:(2,occ.addDisk(*map(float,c),r,r,zAxis=list(n),xAxis=list(a)))
            q=[poly(p['pts'])]
            for c,r in p.get('disks',[]): q=occ.fuse(q,[D(c,r)])[0]
            for c in p.get('adds',[]): q=occ.fuse(q,[poly(c)])[0]
            for c,r in p.get('holes',[]): q=occ.cut(q,[D(c,r)])[0]
            for c in p.get('cuts',[]): q=occ.cut(q,[poly(c)])[0]
            own.append(q)
            for c,t in p.get('zones',[]): sub+=[(i,t,d) for d in occ.intersect(q,[poly(c)],removeObject=False)[0]]
            for c,r,t in p.get('rings',[]): sub+=[(i,t,d) for d in occ.intersect(q,[D(c,r)],removeObject=False)[0]]
        inp=[d for q in own for d in q]+[d for _,_,d in sub]; _,mp=occ.fragment(inp,[]); occ.removeAllDuplicates() if 0 else None; occ.synchronize(); tag={}; k=0
        for i,q in enumerate(own):
            for _ in q:
                for d in mp[k]: tag.setdefault(d[1],(i,plates[i]['t']))
                k+=1
        for i,t,_ in sub:
            for d in mp[k]: tag[d[1]]=(i,t)
            k+=1
        f=[]; F=gmsh.model.mesh.field
        for c,r,h in refine:
            a=F.add('Ball'); [F.setNumber(a,*x) for x in (('Radius',r),('Thickness',1.5*r),('VIn',h),('VOut',size),('XCenter',c[0]),('YCenter',c[1]),('ZCenter',c[2]))]; f.append(a)
        if f: m=F.add('Min'); F.setNumbers(m,'FieldsList',f); F.setAsBackgroundMesh(m); opt('Mesh.MeshSizeExtendFromBoundary',0); opt('Mesh.MeshSizeFromPoints',0)
        opt('Mesh.MeshSizeMax',size); opt('Mesh.MeshSizeMin',size/20); opt('Mesh.RecombineAll',1); opt('Mesh.Algorithm',8); opt('Mesh.RecombinationAlgorithm',1); opt('Mesh.SecondOrderIncomplete',1); gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2)
        ids,xyz,_=gmsh.model.mesh.getNodes(); xyz=xyz.reshape(-1,3); s.N=dict(zip(ids.astype(int),xyz)); s.E=[]      # (plate, thickness, connectivity)
        for st,(i,t) in tag.items():
            for ty,_,con in zip(*gmsh.model.mesh.getElements(2,st)): s.E+=[(i,t,c) for c in np.array(con,int).reshape(-1,{9:6,16:8}[ty]).tolist()]
        # junction curves: (plate side, curve nodes with tangent, other thickness)
        s.J=[]; emb={}      # seams that end inside a plate are edges embedded in its face
        for st in tag:
            for dm,cv in gmsh.model.mesh.getEmbedded(2,st):
                if dm==1: emb.setdefault(abs(cv),[]).append(st)
        for _,cv in gmsh.model.getEntities(1):
            up=list(gmsh.model.getAdjacencies(1,cv)[0])+emb.get(cv,[]); S=[tag[u] for u in up if u in tag]; pl={i for i,_ in S}
            if len(S)<2: continue
            nd,x,_=gmsh.model.mesh.getNodes(1,cv,True); nd,_u=np.unique(nd.astype(int),return_index=True); x=x.reshape(-1,3)[_u]; cut={i:sum(1 for j,_ in S if j==i) for i in pl}
            for u in set(up):
                if u not in tag: continue
                i,t=tag[u]; oth=[tt for v in set(up) if v!=u and v in tag for (j,tt) in [tag[v]] if j!=i]; same=[tag[v][1] for v in set(up) if v!=u and v in tag and tag[v][0]==i]
                if not oth and all(abs(t-q)<1e-6 for q in same): continue
                if not oth and t>min(same): continue        # thickness step: only the thinner side
                s.J.append(dict(plate=i,t=t,oth=max(oth) if oth else 0.,others=sorted({plates[tag[v][0]]['name'] for v in up if v in tag and tag[v][0]!=i}),kind='tee' if oth else 'step',nodes=nd,x=x,surf=u))
        s.stri={}
        gmsh.finalize(); used={n for _,_,c in s.E for n in c}; s.N={n:s.N[n] for n in used}
    def circle(s,c,r,plates=None,tol=.8):
        c=np.array(c,float); ns={n for i,_,e in s.E for n in e if plates is None or s.p[i]['name'] in plates}; return [n for n in ns if abs(np.linalg.norm(s.N[n]-c)-r)<tol]
    def where(s,f): return [n for n,x in s.N.items() if f(x)]
    def solve(s,name,rigid,bc,steps,E=210e3,pins=(),extra=()):
        """rigid: [(nodes, ref xyz)]; bc: [(ref,'T'|'R',d0,d1)] or ('N',nodes,d0,d1); steps: [[(ref or pin node,'T'|'R'|'P',dof,value)]]
        pins: [dict(st=[(xyz, rigid index or None)], od, id)] beam elements through the stations; a station with a rigid index turns and moves with that eye. Station j of pin q is node 700001+100 q+2 j"""
        o=['*NODE,NSET=NALL']+[f'{n},{x[0]:.7g},{x[1]:.7g},{x[2]:.7g}' for n,x in s.N.items()]
        for k,(_,x) in enumerate(rigid): o+=[f'{900001+k},{x[0]},{x[1]},{x[2]}',f'{950001+k},{x[0]},{x[1]},{x[2]}']
        g={}; s.el=[]
        for i,t,c in s.E: s.el.append((i,t,c)); g.setdefault((i,t,len(c)),[]).append((len(s.el),c))
        sets=[]
        for q,((i,t,nn),L) in enumerate(g.items()): o.append(f'*ELEMENT,TYPE={"S6" if nn==6 else "S8R"},ELSET=P{q}'); o+=[f'{e},'+','.join(map(str,c)) for e,c in L]; sets.append((q,t))
        o+=['*MATERIAL,NAME=ST','*ELASTIC',f'{E},0.3','*DENSITY','7.85e-9']
        for q,t in sets: o+=[f'*SHELL SECTION,ELSET=P{q},MATERIAL=ST',f'{t}']
        rigid=[(list(a),b) for a,b in rigid]; eid=len(s.el)
        for q,p in enumerate(pins):
            b0=700001+100*q; X=[np.array(x,float) for x,_ in p['st']]; o+=['*NODE,NSET=NALL']+[f'{b0+2*j},{x[0]:.7g},{x[1]:.7g},{x[2]:.7g}' for j,x in enumerate(X)]+[f'{b0+2*j+1},{x[0]:.7g},{x[1]:.7g},{x[2]:.7g}' for j,x in enumerate((a+b)/2 for a,b in zip(X,X[1:]))]+[f'*ELEMENT,TYPE=B32,ELSET=PIN{q}']
            for j in range(len(X)-1): eid+=1; o.append(f'{eid},{b0+2*j},{b0+2*j+1},{b0+2*j+2}')
            ax=X[-1]-X[0]; o+=[f'*BEAM SECTION,ELSET=PIN{q},MATERIAL=ST,SECTION=CIRC',f"{((p['od']**4-p.get('id',0)**4)**.25)/2:.3f}",'0.,1.,0.' if abs(ax[1])<1 else '1.,0.,0.']
            for j,(_,r) in enumerate(p['st']):
                if r is not None: rigid[r][0].append(b0+2*j)
        for k,(ns,_) in enumerate(rigid): o+=[f'*NSET,NSET=RB{k}']+[f'{n},' for n in ns]+[f'*RIGID BODY,NSET=RB{k},REF NODE={900001+k},ROT NODE={950001+k}']
        o+=['*BOUNDARY']
        for b in bc:
            if b[0]=='N': o+=[f'{n},{b[2]},{b[3]}' for n in b[1]]
            else: o.append(f'{(900001 if b[1]=="T" else 950001)+b[0]},{b[2]},{b[3]}')
        o+=list(extra)
        step=lambda st:['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{ {"T":900001,"R":950001,"P":0}[t]+k},{d},{v}' for k,t,d,v in st]+['*NODE FILE,OUTPUT=3D','U','*EL FILE,OUTPUT=3D','S','*END STEP']
        # one CalculiX job per load step: package H found wrong results from the second step on in jobs with several steps. fe_steps.py compares both ways
        name=f'{name}_{os.getpid()}'; s.name=name; ST=[];U=[]
        for g_ in ([steps] if MULTI else [[st] for st in steps]):
            run(name,o+[l for st in g_ for l in step(st)]); X,EL,a_,u_=read_frd(name); ST.append(a_); U.append(u_); [q.unlink() for q in SCR.glob(name+'.*') if q.suffix!='.inp']
        s.ST,s.U=np.concatenate(ST),np.concatenate(U); s._post(X,EL); return s
    def _post(s,X,EL):
        # bottom, top node of every shell node, per element -> average per (plate,thickness,node)
        key={};B=[];T=[];tri=[]
        for (i,t,c),e in zip(s.el,range(1,len(s.el)+1)):
            q=EL[e]; n=3 if len(c)==6 else 4; pr=[(q[k],q[k+n]) for k in range(n)]+[(q[2*n+k],q[3*n+k]) for k in range(n)] if len(q)==(15 if n==3 else 20) else None; ks=[]
            for (a,b),sn in zip(pr,c):
                kk=(i,t,sn)
                if kk not in key: key[kk]=len(B); B.append([]); T.append([])
                B[key[kk]].append(a); T[key[kk]].append(b); ks.append(key[kk])
            if n==3: a,b,c_,d,e_,f=ks; tr=[(a,d,f),(d,b,e_),(f,e_,c_),(d,e_,f)]
            else: a,b,c_,d,m1,m2,m3,m4=ks; tr=[(a,m1,m4),(m1,b,m2),(m2,c_,m3),(m3,d,m4),(m1,m2,m3),(m1,m3,m4)]
            tri+=[(i,t,*x) for x in tr]
        s.key=list(key); s.pl=np.array([k[0] for k in key]); s.th=np.array([k[1] for k in key]); s.xyz=np.array([s.N[k[2]] for k in key]); s.tri=tri
        av=lambda S,L: np.stack([S[:,[q[min(j,len(q)-1)] for q in L]] for j in range(max(map(len,L)))]).mean(0) if 0 else np.array([S[:,q].mean(1) for q in L]).transpose(1,0,2)
        # S: (step, frd node index, 6)
        ix=s.idx; f=lambda L:[[ix[n] for n in q] for q in L]; Bi,Ti=f(B),f(T); m=max(max(map(len,Bi)),max(map(len,Ti))); pad=lambda L:np.array([(q*m)[:m] if len(q)<m else q for q in L])
        # exact mean by weights
        def mean(L):
            out=np.zeros((s.ST.shape[0],len(L),6),np.float32); P=np.array([q+[q[0]]*(m-len(q)) for q in L]); w=np.array([[1.]*len(q)+[0.]*(m-len(q)) for q in L])
            for j in range(m): out+=s.ST[:,P[:,j]]*w[None,:,j,None].astype(np.float32)
            return out/w.sum(1)[None,:,None]
        s.SB,s.ST2=mean(Bi),mean(Ti); s.SM=(s.SB+s.ST2)/2; s.DU=s.U[:,[q[0] for q in Bi]]; del s.ST
        s.name_of=np.array([p['name'] for p in s.p])[s.pl]
        # distance from every plate point to the nearest junction of its plate, minus half the other plate
        s.dw=np.full(len(s.key),1e9); s.toe=[]
        for J in s.J:
            m_=(s.pl==J['plate']); P=s.xyz[m_]; x=J['x']; d=np.min([np.linalg.norm(P-q,axis=1) for q in x],0)-J['oth']/2-(WLEG*min(J['t'],J['oth']) if J['oth'] else 0); s.dw[m_]=np.minimum(s.dw[m_],d)
        for i,c,r,n in s.tubes: m_=s.pl==i; s.dw[m_]=np.minimum(s.dw[m_],np.linalg.norm(s.xyz[m_]-np.array(c,float),axis=1)-r-WLEG*s.th[m_])
        s._hot()
    def tube_hot(s,A):
        """hot-spot stress where a plate is welded to a stiff tube: largest radial face stress, extrapolated from 0.4 t and 1.0 t in front of the toe; A (step,pose)"""
        out=[]
        for i,c,r,n in s.tubes:
            m_=np.where((s.pl==i))[0]; X=s.xyz[m_]-np.array(c,float); R=np.linalg.norm(X,axis=1); t=np.median(s.th[m_][R<r+15]); k=(R<r+8*t); m_,X,R=m_[k],X[k],R[k]; T=cKDTree(X); an=np.radians(np.arange(0,360,5)); _,a,b,_n=s.fr[i]; best=(0,None); S=np.concatenate([s.SB[:,m_],s.ST2[:,m_]],2).reshape(len(s.SB),len(m_),2,6)
            for q in an:
                d=np.cos(q)*a+np.sin(q)*b; V=voigt(d[None])[0]; e=[]
                if T.query(d*(r+WLEG*t+t))[0]>t*1.6: continue
                for f in (.4,1.):
                    dd,j=T.query(d*(r+WLEG*t+f*t),k=4); w=1/(dd+1e-3)**2; w/=w.sum(); e.append(np.einsum('skfc,k,c->sf',S[:,j],w,V))
                h=np.abs((1.67*e[0]-.67*e[1]).T@A).max()
                if h>best[0]: best=(float(h),[round(float(v)) for v in np.array(c)+d*r])
            out.append((n,round(best[0]),best[1]))
        return out
    def _hot(s):
        """structural hot-spot stress: linear extrapolation of the face stress from 0.4 t and 1.0 t in front of each weld toe (IIW type a). Result: stress across the weld per step, both faces"""
        byp={}
        for r in s.tri: byp.setdefault((r[0],r[1]),[]).append(r[2:])
        F={}
        for k,tr in byp.items():
            o,a,b,n=s.fr[k[0]]; tr=np.array(tr); xy=np.stack([(s.xyz-o)@a,(s.xyz-o)@b],1); p=xy[tr]; M=np.concatenate([p.transpose(0,2,1),np.ones((len(tr),1,3))],1); d=np.linalg.det(M); g=abs(d)>1e-6; F[k]=(cKDTree(p[g].mean(1)),np.linalg.inv(M[g]),tr[g])
        def find(k,pt):
            T,I,tr=F[k]; _,j=T.query(pt,k=min(24,len(tr))); l=np.einsum('njab,nb->nja',I[j],np.c_[pt,np.ones(len(pt))]); q=l.min(2); w=q.argmax(1); r=np.arange(len(pt)); return q[r,w]>-.03,tr[j[r,w]],l[r,w]
        H=dict(x=[],plate=[],t=[],oth=[],dir=[],others=[],kind=[]); I=[];L=[]
        for J in s.J:
            k=(J['plate'],J['t'])
            if k not in F: continue
            o,a,b,n=s.fr[J['plate']]; x=J['x']; q=np.stack([(x-o)@a,(x-o)@b],1); toe=J['oth']/2+(WLEG*min(J['t'],J['oth']) if J['oth'] else 0)
            D=np.linalg.norm(q[:,None]-q[None],axis=2); np.fill_diagonal(D,1e9); e=q[D.argmin(1)]-q; e/=np.linalg.norm(e,axis=1)[:,None]
            for sg in (1,-1):
                m=np.stack([-e[:,1],e[:,0]],1)*sg; h,_,_=find(k,q+m*max(toe*.5,1.)); A=[find(k,q+m*(toe+f*J['t'])) for f in (.4,1.)]; ok=h&A[0][0]&A[1][0]
                for j in np.where(ok)[0]: I.append([A[0][1][j],A[1][1][j]]); L.append([A[0][2][j],A[1][2][j]]); H['x'].append(x[j]); H['plate'].append(J['plate']); H['t'].append(J['t']); H['oth'].append(J['oth']); H['others'].append('+'.join(J['others']) or 'thickness step'); H['dir'].append(m[j,0]*a+m[j,1]*b); H['kind'].append(J['kind'])
        s.H={k:np.array(v) for k,v in H.items()}; s.nrm=np.array([s.fr[i][3] for i in H['plate']])
        if I:
            I=np.array(I); L=np.array(L,np.float32); c=np.array([1.67,-.67],np.float32); g=lambda S:np.einsum('spfkc,pfk,f->spc',S[:,I],L,c,optimize=True); s.HB,s.HT=g(s.SB),g(s.ST2); s.hB,s.hT=[np.einsum('spc,pc->sp',S,voigt(s.H['dir'])) for S in (s.HB,s.HT)]
    def scan(s,A,mask=None,ch=400):
        """A: (steps, poses) load factors. returns per point: largest von Mises at mid-plate and at the faces, and the pose of the mid-plate maximum"""
        ix=np.arange(len(s.key)) if mask is None else np.where(mask)[0]; mid=np.zeros(len(ix)); arg=np.zeros(len(ix),int); face=mid.copy(); A=A.astype(np.float32)
        for k in range(0,A.shape[1],ch):
            a=A[:,k:k+ch]
            for w,S in (('m',s.SM),('b',s.SB),('t',s.ST2)):
                v=vm(np.einsum('spc,sq->qpc',S[:,ix],a,optimize=True)); m=v.max(0)
                if w=='m': j=v.argmax(0); arg=np.where(m>mid,j+k,arg); mid=np.maximum(mid,m)
                face=np.maximum(face,m)
        return ix,mid,face,arg
def run(name,lines):
    (SCR/f'{name}.inp').write_text('\n'.join(lines)+'\n'); r=subprocess.run(['nice','ccx','-i',name],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':NT,'CCX_NPROC_EQUATION_SOLVER':NT,'CCX_NPROC_STIFFNESS':NT})
    if 'Job finished' not in r.stdout or '*ERROR' in r.stdout: raise SystemExit(name+' ccx failed\n'+'\n'.join(l for l in r.stdout.splitlines() if 'ERROR' in l)[:800]+r.stdout[-600:])
def read_frd(name):
    """returns node coordinates (index order), element connectivity, stress (step,node,6), displacement"""
    raw=(SCR/f'{name}.frd').read_bytes().split(b'\n'); i=0; EL={}; ST=[]; U=[]; ids=X=None
    def block(i,nc):
        j=i
        while raw[j].startswith(b' -1'): j+=1
        a=np.frombuffer(b''.join(l.ljust(13+12*nc) for l in raw[i:j]),dtype=np.dtype([('k','S3'),('n','S10'),('v','S12',(nc,))])); return a['n'].astype(int),a['v'].astype(float),j
    while i<len(raw):
        l=raw[i]
        if l.startswith(b'    2C'): ids,X,i=block(i+1,3); continue
        if l.startswith(b'    3C'):
            i+=1
            while not raw[i].startswith(b' -3'):
                if raw[i].startswith(b' -1'): cur=int(raw[i][3:13]); EL[cur]=[]
                else: r=raw[i][3:]; EL[cur]+=[int(r[k:k+10]) for k in range(0,len(r.rstrip()),10)]
                i+=1
        if l.startswith(b' -4  DISP') or l.startswith(b' -4  STRESS'):
            nc=3 if b'DISP' in l else 6; i+=1
            while raw[i].startswith(b' -5'): i+=1
            n,v,i=block(i,nc); (U if nc==3 else ST).append((n,v)); continue
        i+=1
    Model.idx={int(n):k for k,n in enumerate(ids)}; order=lambda L:np.array([v if len(n)==len(ids) else fill(n,v,ids) for n,v in L],np.float32)
    return X,EL,order(ST),order(U)
def fill(n,v,ids): o=np.zeros((len(ids),v.shape[1])); o[np.searchsorted(ids,n)]=v; return o
def voigt(d): return np.stack([d[:,0]**2,d[:,1]**2,d[:,2]**2,2*d[:,0]*d[:,1],2*d[:,1]*d[:,2],2*d[:,0]*d[:,2]],1).astype(np.float32)      # frd order xx yy zz xy yz zx
def vm(s): return np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))
