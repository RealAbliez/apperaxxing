"""Review D: plate models. Mid-surface plates -> gmsh -> 6-node shells -> CalculiX -> stresses on both faces of every plate. N, mm, MPa. Also solid models (10-node tetrahedra)."""
import gmsh,numpy as np,subprocess,os,pathlib,math
SCR=pathlib.Path(os.environ.get('MECHA_SCRATCH','/tmp/claude-0/s/358939643665/scratchpad/review_D/fe')); SCR.mkdir(parents=True,exist_ok=True)
vm=lambda s:np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))
def shell_mesh(plates,h,balls=()):
    """plates: dict(name,t,poly=[xyz..] , holes=[(c,normal,r)], add=[(c,normal,r)] discs joined to the plate, thick=[(c,normal,r,t)] zones of other thickness). Returns nodes, list of (plate, t, connectivity)"""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ; own=[]; zone=[]
    def face(P): p=[o.addPoint(*map(float,q)) for q in P]; return (2,o.addPlaneSurface([o.addCurveLoop([o.addLine(p[i],p[(i+1)%len(p)]) for i in range(len(p))])]))
    disc=lambda c,nn,r:(2,o.addDisk(*map(float,c),r,r,zAxis=nn,xAxis=(1,0,0)))
    for i,p in enumerate(plates):
        s=[face(p['poly'])]
        for d in p.get('add',[]): s=o.fuse(s,[disc(*d)])[0]
        for d in p.get('cut',[]): s=o.cut(s,[face(d)])[0]
        for d in p.get('holes',[]): s=o.cut(s,[disc(*d)])[0]
        own.append(s)
        for *d,t in p.get('thick',[]): zone+=[(i,t,q) for q in o.intersect([disc(*d)],s,removeTool=False)[0]]
    inp=[d for s in own for d in s]+[q for *_,q in zone]; _,mp=o.fragment(inp,[]); o.synchronize(); tag={}; k=0
    for i,s in enumerate(own):
        for _ in s:
            for d in mp[k]: tag.setdefault(d[1],(i,plates[i]['t']))
            k+=1
    for i,t,_ in zone:
        for d in mp[k]: tag[d[1]]=(i,t)
        k+=1
    _size(h,balls); gmsh.option.setNumber('Mesh.SecondOrderLinear',0); gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2); ids,x,_=gmsh.model.mesh.getNodes(); N=dict(zip(map(int,ids),np.array(x).reshape(-1,3))); E=[]
    for st,(i,t) in tag.items():
        ty,_,con=gmsh.model.mesh.getElements(2,st)
        for c in con: E+=[(i,t,e) for e in np.array(c,int).reshape(-1,6).tolist()]
    gmsh.finalize(); used={n for *_,e in E for n in e}; return {n:N[n] for n in used},E
def _size(h,balls):
    F=gmsh.model.mesh.field; f=[]
    for c,r,s in balls:
        a=F.add('Ball'); [F.setNumber(a,k,float(v)) for k,v in (('XCenter',c[0]),('YCenter',c[1]),('ZCenter',c[2]),('Radius',r),('Thickness',r),('VIn',s),('VOut',h))]; f.append(a)
    if f: m=F.add('Min'); F.setNumbers(m,'FieldsList',f); F.setAsBackgroundMesh(m); gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0); gmsh.option.setNumber('Mesh.MeshSizeFromPoints',0)
    gmsh.option.setNumber('Mesh.MeshSizeMax',h)
def ring(N,c,nn,r,tol=.8): 
    nn=np.array(nn,float); return [i for i,x in N.items() if abs((x-c)@nn)<1 and abs(np.linalg.norm(x-c-((x-c)@nn)*nn)-r)<tol]
def run_shell(name,N,E,rig,fix,steps):
    """rig: [(node list, reference point)]; fix: [(rig, 'T'|'R', dof..)]; steps: list of [(rig,'T'|'R',dof,value)]. Returns stress array (steps, elements, 6 points, 2 faces, 6) and points"""
    L=['*NODE,NSET=NALL']+[f'{i},{x[0]:.5f},{x[1]:.5f},{x[2]:.5f}' for i,x in N.items()]; T,R=8000001,8500001
    for k,(_,x) in enumerate(rig): L+=[f'{b+k},{x[0]:.5f},{x[1]:.5f},{x[2]:.5f}' for b in (T,R)]
    G={}
    for j,(i,t,e) in enumerate(E): G.setdefault((i,t),[]).append((j+1,e))
    L+=['*MATERIAL,NAME=S','*ELASTIC','210000,0.3']
    for g,((i,t),v) in enumerate(G.items()): L+=[f'*ELEMENT,TYPE=S6,ELSET=G{g}']+[f'{j},'+','.join(map(str,e)) for j,e in v]+[f'*SHELL SECTION,ELSET=G{g},MATERIAL=S',str(t)]
    for k,(ns,_) in enumerate(rig): assert len(ns)>5,(name,k,len(ns)); L+=[f'*NSET,NSET=R{k}']+[f'{n},' for n in ns]+[f'*RIGID BODY,NSET=R{k},REF NODE={T+k},ROT NODE={R+k}']
    b=dict(T=T,R=R); L+=['*BOUNDARY']+[f'{b[t]+k},{d},{d}' for k,t,*ds in fix for d in ds]
    for s in steps: L+=['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{b[t]+k},{d},{v}' for k,t,d,v in s]+['*EL FILE,OUTPUT=3D','S','*END STEP']
    X,EL,ST=_ccx(name,L); el=sorted(EL); A=np.array([[(EL[e][a],EL[e][b]) for a,b in ((0,3),(1,4),(2,5),(6,9),(7,10),(8,11))] for e in el])   # C3D15: corner pairs then midside pairs
    SS=np.stack([np.stack([np.array([s[n] for n in A[...,f].ravel()]).reshape(len(el),6,6) for f in (0,1)],2) for s in ST]); P=np.stack([np.array([X[n] for n in A[...,f].ravel()]).reshape(len(el),6,3) for f in (0,1)]).mean(0)
    return SS,P,np.array([E[e-1][0] for e in el])
def _ccx(name,L):
    (SCR/f'{name}.inp').write_text('\n'.join(L)+'\n'); r=subprocess.run(['ccx','-i',name],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','CCX_NPROC_EQUATION_SOLVER':'1'})
    if 'Job finished' not in r.stdout: raise SystemExit(name+' ccx failed '+r.stdout[-1500:])
    X={};EL={};ST=[];m=None
    for l in open(SCR/f'{name}.frd'):
        k=l[:5]
        if k=='    2': m='N'
        elif k=='    3': m='E'
        elif l.startswith(' -4'): m='S' if 'STRESS' in l else None; ST+= [{}] if m else []
        elif l.startswith(' -3'): m=None
        elif m=='N' and l.startswith(' -1'): X[int(l[3:13])]=[float(l[13+12*q:25+12*q]) for q in range(3)]
        elif m=='E' and l.startswith(' -1'): c=int(l[3:13]); EL[c]=[]
        elif m=='E' and l.startswith(' -2'): s=l.rstrip('\n')[3:]; EL[c]+=[int(s[q:q+10]) for q in range(0,len(s.rstrip()),10)]
        elif m=='S' and l.startswith(' -1'): ST[-1][int(l[3:13])]=[float(l[13+12*q:25+12*q]) for q in range(6)]
    (SCR/f'{name}.frd').unlink(); return X,EL,ST
def solid(name,build,h,balls,rigfun,fix,steps,surf=None):
    """build(occ)-> list of volumes; 10-node tetrahedra; rigid sets by function of node coordinates"""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ; build(o); o.synchronize(); _size(h,balls); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',0); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    ids,x,_=gmsh.model.mesh.getNodes(); N=dict(zip(map(int,ids),np.array(x).reshape(-1,3))); ty,_,con=gmsh.model.mesh.getElements(3); C=np.vstack([np.array(c,int).reshape(-1,10) for c in con])[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize(); N={n:N[n] for n in np.unique(C)}
    rig=rigfun(N); L=['*NODE,NSET=NALL']+[f'{i},{x[0]:.5f},{x[1]:.5f},{x[2]:.5f}' for i,x in N.items()]; T,R=8000001,8500001
    for k,(_,x) in enumerate(rig): L+=[f'{b+k},{x[0]:.5f},{x[1]:.5f},{x[2]:.5f}' for b in (T,R)]
    L+=['*ELEMENT,TYPE=C3D10,ELSET=G']+[f'{j+1},'+','.join(map(str,e)) for j,e in enumerate(C.tolist())]+['*MATERIAL,NAME=S','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=G,MATERIAL=S']
    for k,(ns,_) in enumerate(rig): assert len(ns)>5,(name,k,len(ns)); L+=[f'*NSET,NSET=R{k}']+[f'{n},' for n in ns]+[f'*RIGID BODY,NSET=R{k},REF NODE={T+k},ROT NODE={R+k}']
    b=dict(T=T,R=R); L+=['*BOUNDARY']+[f'{b[t]+k},{d},{d}' for k,t,*ds in fix for d in ds]
    for s in steps: L+=['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{b[t]+k},{d},{v}' for k,t,d,v in s]+['*EL FILE','S','*END STEP']
    X,EL,ST=_ccx(name,L); ns=sorted(ST[0]); return np.array([X[n] for n in ns]),np.array([[s[n] for n in ns] for s in ST]),len(N),len(C)
