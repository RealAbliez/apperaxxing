"""Review B: shell models for CalculiX. Mid-surface plates (planar polygons with optional round hole) -> gmsh OCC fragment -> 6-node triangles (S6) or 8-node quads (S8R) -> ccx -> stresses at both plate faces.
Units N, mm, MPa. Scratch files go to $MECHA_SCRATCH."""
import gmsh,numpy as np,subprocess,os,re,pathlib,math
SCR=pathlib.Path(os.environ.get('MECHA_SCRATCH','/tmp/claude-0/s/358939643665/scratchpad/review_B/fe')); SCR.mkdir(parents=True,exist_ok=True)
def mesh(plates,size,refine=(),quad=False):
    """plates: list of dict(name, pts [3D polygon], t, holes [(centre, normal, radius)]). refine: [(point, radius, size)].
    returns nodes {id: xyz}, elements {plate index: [connectivity]}, and a function for nodes on a circle"""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); occ=gmsh.model.occ; S=[]
    def poly(P):
        pt=[occ.addPoint(*map(float,q)) for q in P]; ln=[occ.addLine(pt[i],pt[(i+1)%len(pt)]) for i in range(len(pt))]; return occ.addPlaneSurface([occ.addCurveLoop(ln)])
    own=[]
    for i,p in enumerate(plates):
        s=[(2,poly(p['pts']))] if 'pts' in p else [(2,occ.addDisk(*map(float,p['disk'][0]),p['disk'][2],p['disk'][2],zAxis=p['disk'][1],xAxis=p['disk'][3]))]
        for q in p.get('add',[]): s=occ.fuse(s,[(2,poly(q))])[0]
        for c,nrm,r,xa in p.get('disks',[]): s=occ.fuse(s,[(2,occ.addDisk(*map(float,c),r,r,zAxis=nrm,xAxis=xa))])[0]
        for c,nrm,r,xa in p.get('holes',[]): s=occ.cut(s,[(2,occ.addDisk(*map(float,c),r,r,zAxis=nrm,xAxis=xa))])[0]
        for q in p.get('cuts',[]): s=occ.cut(s,[(2,poly(q))])[0]
        # imprint circles for a thicker boss
        own.append(s)
    allS=[d for s in own for d in s]; discs=[]
    for i,p in enumerate(plates):
        for c,nrm,r,xa in p.get('boss',[]): d=(2,occ.addDisk(*map(float,c),r,r,zAxis=nrm,xAxis=xa)); d=occ.intersect([d],own[i],removeTool=False)[0]; discs+= [(i,q) for q in d]
    inp=allS+[d for _,d in discs]; out,mp=occ.fragment(inp,[]); occ.synchronize(); tag={}
    k=0
    for i,s in enumerate(own):
        for _ in s:
            for d in mp[k]: tag.setdefault(d[1],(i,False))
            k+=1
    for i,d in discs:
        for q in mp[k]: tag[q[1]]=(i,True)
        k+=1
    f=[]
    for c,r,h in refine:
        a=gmsh.model.mesh.field.add('Ball'); gmsh.model.mesh.field.setNumber(a,'Radius',r); gmsh.model.mesh.field.setNumber(a,'Thickness',r); gmsh.model.mesh.field.setNumber(a,'VIn',h); gmsh.model.mesh.field.setNumber(a,'VOut',size)
        for n_,v in zip(('XCenter','YCenter','ZCenter'),c): gmsh.model.mesh.field.setNumber(a,n_,float(v))
        f.append(a)
    if f: m=gmsh.model.mesh.field.add('Min'); gmsh.model.mesh.field.setNumbers(m,'FieldsList',f); gmsh.model.mesh.field.setAsBackgroundMesh(m); gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0); gmsh.option.setNumber('Mesh.MeshSizeFromPoints',0)
    gmsh.option.setNumber('Mesh.MeshSizeMax',size); gmsh.option.setNumber('Mesh.MeshSizeMin',size/20)
    if quad: gmsh.option.setNumber('Mesh.RecombineAll',1); gmsh.option.setNumber('Mesh.Algorithm',8); gmsh.option.setNumber('Mesh.RecombinationAlgorithm',1)
    gmsh.option.setNumber('Mesh.SecondOrderIncomplete',1); gmsh.option.setNumber('Mesh.SecondOrderLinear',0); gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2)
    ids,xyz,_=gmsh.model.mesh.getNodes(); N={int(i):np.array(xyz[3*k:3*k+3]) for k,i in enumerate(ids)}; E={}
    for st,(i,b) in tag.items():
        ty,_,con=gmsh.model.mesh.getElements(2,st)
        for t_,c in zip(ty,con):
            nn={9:6,16:8}[t_]; E.setdefault((i,b),[]).extend(np.array(c,int).reshape(-1,nn).tolist())
    gmsh.finalize(); used={n for v in E.values() for e in v for n in e}; return {n:N[n] for n in used},E
def on_circle(N,c,r,tol=.6,axis=None):
    c=np.array(c,float); o=[]
    for i,x in N.items():
        d=x-c
        if axis is not None and abs(d@np.array(axis))>1: continue
        if abs(np.linalg.norm(d)-r)<tol: o.append(i)
    return o
def solve(name,N,E,thick,rigid,steps,bc,E_=210e3):
    """thick(plate,boss)->mm. rigid: [(nodes, xyz of reference)] -> reference nodes 900001.. (translation) and 950001.. (rotation).
    bc: list of (ref index, 'T' or 'R', first dof, last dof). steps: list of lists of (ref index,'T'/'R',dof,value)"""
    o=['*NODE,NSET=NALL']+[f'{i},{x[0]:.6f},{x[1]:.6f},{x[2]:.6f}' for i,x in N.items()]; ref={}
    for k,(ns,x) in enumerate(rigid): o+= [f'{900001+k},{x[0]:.6f},{x[1]:.6f},{x[2]:.6f}',f'{950001+k},{x[0]:.6f},{x[1]:.6f},{x[2]:.6f}']
    e=0; el={}
    for (i,b),L in E.items():
        for nn,ty in ((6,'S6'),(8,'S8R')):
            q=[c for c in L if len(c)==nn]
            if q: 
                o.append(f'*ELEMENT,TYPE={ty},ELSET=P{i}{"B" if b else "A"}')
                for c in q: e+=1; el[e]=(i,b,c); o.append(f'{e},'+','.join(map(str,c)))
    o+=['*MATERIAL,NAME=ST','*ELASTIC',f'{E_},0.3']
    for (i,b) in E: o+=[f'*SHELL SECTION,ELSET=P{i}{"B" if b else "A"},MATERIAL=ST',f'{thick(i,b)}']
    for k,(ns,x) in enumerate(rigid): o+=[f'*NSET,NSET=RB{k}']+[f'{n},' for n in ns]+[f'*RIGID BODY,NSET=RB{k},REF NODE={900001+k},ROT NODE={950001+k}']
    o+=['*BOUNDARY']+[f'{(900001 if t=="T" else 950001)+k},{a},{b}' for k,t,a,b in bc]
    for s in steps:
        o+=['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{(900001 if t=="T" else 950001)+k},{d},{v}' for k,t,d,v in s]+['*EL FILE,OUTPUT=3D','S','*END STEP']
    (SCR/f'{name}.inp').write_text('\n'.join(o)+'\n')
    r=subprocess.run(['ccx','-i',name],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','CCX_NPROC_EQUATION_SOLVER':'1'})
    if 'Job finished' not in r.stdout: print(r.stdout[-1500:]); raise SystemExit('ccx failed')
    return read(name),el
def read(name):
    """frd: 3D node coordinates, element->nodes, list of stress arrays"""
    X={};EL={};ST=[];m=None
    for l in open(SCR/f'{name}.frd'):
        if l.startswith('    2C'): m='N'; continue
        if l.startswith('    3C'): m='E'; continue
        if l.startswith(' -4  STRESS'): m='S'; ST.append({}); continue
        if l.startswith(' -4'): m=None; continue
        if l.startswith(' -3'): m=None; continue
        if m=='N' and l.startswith(' -1'): X[int(l[3:13])]=[float(l[13+12*k:25+12*k]) for k in range(3)]
        elif m=='E' and l.startswith(' -1'): cur=int(l[3:13]); EL[cur]=[]
        elif m=='E' and l.startswith(' -2'): EL[cur]+=[int(l[3+10*k:13+10*k]) for k in range((len(l.rstrip())-3)//10)]
        elif m=='S' and l.startswith(' -1'): ST[-1][int(l[3:13])]=[float(l[13+12*k:25+12*k]) for k in range(6)]
    return X,EL,ST
def vm(s): s=np.asarray(s); return np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))

def points(X,EL,el):
    """through-thickness pairs: for every corner and midside node of every shell element, the two face nodes and the plate it belongs to"""
    B=[];T=[];W=[]
    for e,c in EL.items():
        n=3 if len(c)==15 else 4; pr=[(c[k],c[k+n]) for k in range(n)]+[(c[2*n+k],c[3*n+k]) for k in range(n)]
        for a,b in pr: B.append(a);T.append(b);W.append(el[e][:2])
    return np.array(B),np.array(T),W
