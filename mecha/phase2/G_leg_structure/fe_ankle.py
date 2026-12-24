"""Ankle as solids (10-node tetrahedra, half models): (1) ball, neck, stud and flange in one forging with the 50 mm gauge bore; (2) socket cup with ribs and sole on two opposite rocks.
Run: python fe_ankle.py stud <mesh at the notch mm> | socket <mesh mm>"""
import sys,json,gmsh; from fe import *; from design import *; import loads as lo; from report_fe import dam,spectrum_blocks
D=AN; MM=1e3
def tets(size_expr,mx):
    f=gmsh.model.mesh.field; a=f.add('MathEval'); f.setString(a,'F',size_expr); f.setAsBackgroundMesh(a)
    for k in ('Mesh.MeshSizeExtendFromBoundary','Mesh.MeshSizeFromPoints','Mesh.MeshSizeFromCurvature'): gmsh.option.setNumber(k,0)
    gmsh.option.setNumber('Mesh.MeshSizeMax',mx); gmsh.option.setNumber('Mesh.Algorithm3D',10); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); i,x,_=gmsh.model.mesh.getNodes(); N={int(n):x[3*k:3*k+3] for k,n in enumerate(i)}; ty,_,c=gmsh.model.mesh.getElements(3); E=np.array(c[0],int).reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize(); u=set(E.ravel().tolist()); return {n:q for n,q in N.items() if n in u},E
def solid(name,N,E,rigid,bc,steps):
    """rigid: [(nodes, ref point)]; bc lines; steps [[(ref,'T'|'R',dof,value)]]. returns node ids, coordinates, stress (step,node,6)"""
    o=['*NODE,NSET=NALL']+[f'{n},{q[0]:.6f},{q[1]:.6f},{q[2]:.6f}' for n,q in N.items()]
    for k,(_,x) in enumerate(rigid): o+=[f'{900001+k},{x[0]},{x[1]},{x[2]}',f'{950001+k},{x[0]},{x[1]},{x[2]}']
    o+=['*ELEMENT,TYPE=C3D10,ELSET=A']+[f'{k+1},'+','.join(map(str,e)) for k,e in enumerate(E)]+['*MATERIAL,NAME=S','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=A,MATERIAL=S']
    for k,(ns,_) in enumerate(rigid): o+=[f'*NSET,NSET=RB{k}']+[f'{n},' for n in ns]+[f'*RIGID BODY,NSET=RB{k},REF NODE={900001+k},ROT NODE={950001+k}']
    o+=['*BOUNDARY']+bc
    import fe; step=lambda st:['*STEP','*STATIC','*CLOAD,OP=NEW']+[f'{(900001 if t=="T" else 950001 if t=="R" else 0)+k},{d},{v}' for k,t,d,v in st]+['*NODE FILE','U','*EL FILE','S','*END STEP']
    name=f'{name}_{os.getpid()}'; S=[]
    for g_ in ([steps] if fe.MULTI else [[st] for st in steps]): run(name,o+[l for st in g_ for l in step(st)]); X,_,a_,_=read_frd(name); S.append(a_)
    S=np.concatenate(S); ids=np.array(sorted(Model.idx,key=Model.idx.get)); [q.unlink() for q in SCR.glob(name+'.*') if q.suffix!='.inp']; return ids,X[:,:3],S
def stud(h):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ; R,a,b,r=[MM*q for q in (D['ball']/2,D['neck']/2,D['bore']/2,D['fillet'])]; xc=a+r; zc=math.sqrt((R+r)**2-xc**2); ts=(xc*R/(R+r),zc*R/(R+r)); z1,z2,zf,ft,bl,rs=[MM*D[k] for k in ('z_neck','z_stud','z_flange','flange_t','blend')]+[MM*D['stud']/2]
    p=lambda x,z:o.addPoint(x,0,z); P=[p(0,-R),p(R,0),p(*ts),p(a,zc),p(a,z1),p(rs,z2),p(rs,zf-bl),p(rs+bl,zf),p(150.,zf),p(150.,zf+ft),p(b,zf+ft),p(b,60.),p(0,60.)]; c0,cf,cb=p(0,0),p(xc,zc),p(rs+bl,zf-bl)
    L=[o.addCircleArc(P[0],c0,P[1]),o.addCircleArc(P[1],c0,P[2]),o.addCircleArc(P[2],cf,P[3])]+[o.addLine(P[i],P[i+1]) for i in (3,4,5)]+[o.addCircleArc(P[6],cb,P[7])]+[o.addLine(P[i],P[(i+1)%13]) for i in range(7,13)]
    f=(rs-a)/(z2-z1); th=math.atan(f); rb=MM*D['flare_r']; d=rb*math.tan(th/2); q1,q2,cc=p(a,z1-d),p(a+d*math.sin(th),z1+d*math.cos(th)),p(a+rb,z1-d); o.remove([(1,L[3]),(1,L[4])]); L[3:5]=[o.addLine(P[3],q1),o.addCircleArc(q1,cc,q2),o.addLine(q2,P[5])]
    s=o.addPlaneSurface([o.addCurveLoop(L)]); o.revolve([(2,s)],0,0,0,0,0,1,math.pi); o.synchronize(); N,E=tets(f'{h}+0.25*Fabs(z-{zc})',22)
    rim=[n for n,q in N.items() if q[2]>zf-1e-3 and math.hypot(q[0],q[1])>120]; low=[n for n,q in N.items() if np.linalg.norm(q)<R+.5 and np.linalg.norm(q)>R-.5 and q[2]<-.35*R]; sr=set(rim)|set(low); sym=[n for n,q in N.items() if abs(q[1])<1e-6 and n not in sr]
    ids,X,S=solid(f'stud{h:g}',N,E,[(low,(0,0,0))],[f'{n},1,3' for n in rim]+[f'{n},2,2' for n in sym]+['900001,2,2','950001,1,1','950001,3,3'],[[(0,'T',1,5e4)],[(0,'T',3,5e4)]]); return ids,X,S/1e5,(zc,zc-r,len(N))      # half model: half the force; stress per N
def stud_check(h):
    ids,X,S,(zc,zl,nn)=stud(h); CS=lo.cases(); q=np.radians(D['set_deg']); out=dict(mesh_mm=h,nodes=nn)
    def comp(p):      # load along the stud axis and across it, from the pose
        v=p['v']; F=p['F']; u=v/np.linalg.norm(v,axis=1)[:,None]; c,s=math.cos(q),math.sin(q); ax=np.stack([u[:,0]*c-u[:,2]*s,u[:,1]*0,u[:,2]*c+u[:,0]*s],1); N_=-(F*ax).sum(1); return N_,np.linalg.norm(F+N_[:,None]*ax,axis=1)
    neck=(X[:,2]>zl)&(X[:,2]<MM*D['z_neck']+40); surf=neck&(abs(np.hypot(X[:,0],X[:,1])-MM*D['bore']/2)>2)
    for c in ('W1','W4','W4D'):
        N_,V=comp(CS[c]); k=np.unique([V.argmax(),N_.argmax(),(V*10+N_).argmax()]); pk=0; 
        for j in k: v=vm(S[0]*V[j]+S[1]*N_[j]); i=np.where(neck)[0][v[neck].argmax()]; pk=max(pk,v[i]); pos=X[i]
        a=MM*D['neck']; b=MM*D['bore']; A_n=math.pi/4*(a*a-b*b); W=math.pi/32*(a**4-b**4)/a; j=(V*10+N_).argmax(); z=X[:,2][surf][vm(S[0][surf]).argmax()]; sb=V[j]*z/W; sn=N_[j]/A_n; tau=V[j]/A_n*2*.9; nom=max(sb+sn,math.sqrt(sn**2+3*tau**2))
        out[c]=dict(axial_kN=round(N_.max()/1e3),across_kN=round(V.max()/1e3),nominal=round(float(nom),1),peak=round(float(pk),1),at=[round(float(t),1) for t in pos])
    pr=lambda s:np.abs(np.linalg.eigvalsh(np.stack([np.stack([s[:,0],s[:,3],s[:,5]],1),np.stack([s[:,3],s[:,1],s[:,4]],1),np.stack([s[:,5],s[:,4],s[:,2]],1)],1))).max(1)
    i=np.where(surf)[0][pr(S[0][surf]).argmax()]; out['bending notch factor']=round(float(pr(S[0][[i]])[0]/(X[i,2]/W)),2); out['peak height']=round(float(X[i,2]),1)
    # fatigue at the notch: longitudinal principal stress at eight points round the neck, spectrum of package A, machined surface, smooth-specimen curve with the notch stress already in it
    sb,sn=float(pr(S[0][[i]])[0]),-float(pr(S[1][[i]])[0]); al=np.arange(0,2*np.pi,np.pi/4)
    def fac(p): v=p['v']; F=p['F']; u=v/np.linalg.norm(v,axis=1)[:,None]; c,s=math.cos(q),math.sin(q); ax=np.stack([u[:,0]*c-u[:,2]*s,u[:,1]*0,u[:,2]*c+u[:,0]*s],1); e1=np.stack([-ax[:,2],0*ax[:,0],ax[:,0]],1); N_=-(F*ax).sum(1); Va,Vb=(F*e1).sum(1),F[:,1]; return np.stack([Va*math.cos(t)+Vb*math.sin(t) for t in al]+[N_])
    B,cut,sp=spectrum_blocks(fac); G=np.c_[np.eye(8)*sb,np.full(8,sn)]
    for cat in (125,160):
        Dm={}
        for l,n,a_ in B:
            s=G@a_; rg=np.maximum(s.max(1),0)-np.minimum(s.min(1),0); x=Dm.setdefault(l,np.zeros(8))
            for k,wk in sp.K3: x+=dam(cat,rg*k,n*wk,25.)
        d=max(v.max() for v in Dm.values()); nc=sp.CUT_H*360; b_=[max(abs(G@c).max() for c in q_) for q_ in cut]; d+=float(dam(cat,b_[0],.1*nc,25.)+dam(cat,b_[1],.9*nc,25.)); out[f'fatigue, class {cat} on peak stress']=dict(damage=round(float(d),2),life_h=round(5000/max(d,1e-6)))
    return out
def socket(h):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ; fl,so,ro,rs,zt=[MM*D[k] for k in ('floor','sole')]+[MM*D['cup_od']/2,MM*D['seat'],MM*D['cup_top']]; zb=-fl+so
    cyl=lambda z,H,r:(3,o.addCylinder(0,0,z,0,0,H,r)); cup=o.cut([cyl(zb,zt-zb,ro)],[(3,o.addSphere(0,0,0,rs)),cyl(0,zt+5,rs)])[0]; body=o.fuse(cup,[cyl(-fl,so,MM*D['foot_r'])])[0]
    for k in range(D['nrib']):
        t=MM*D['rib_t']; pts=[(ro-8,zb),(MM*D['rib_r'],zb),(MM*D['rib_r'],zb+MM*D['rib_he']),(ro-8,zb+min(MM*D['rib_h'],zt-zb-6))]; q=[o.addPoint(x,-t/2,z) for x,z in pts]; l=[o.addLine(q[i],q[(i+1)%4]) for i in range(4)]; e=[x for x in o.extrude([(2,o.addPlaneSurface([o.addCurveLoop(l)]))],0,t,0) if x[0]==3]; o.rotate(e,0,0,0,0,0,1,k*2*math.pi/D['nrib']); body=o.fuse(body,e)[0]
    body=o.intersect(body,[(3,o.addBox(-600,0,-300,1200,600,600))])[0]; o.synchronize(); N,E=tets(f'{h}',h); res={}
    for lab,th in (('rocks under two ribs',0.),('rocks between ribs',math.pi/8)):
        pass
    seat=[n for n,q in N.items() if abs(np.linalg.norm(q)-rs)<.5 and q[2]<-.25*rs]; rk=[[n for n,q in N.items() if abs(q[2]+fl)<1e-3 and np.hypot(q[0]-s*300.,q[1])<50.] for s in (1,-1)]; sr=set(seat); sym=[n for n,q in N.items() if abs(q[1])<1e-6 and n not in sr]
    ids,X,S=solid(f'socket{h:g}',N,E,[(seat,(0,0,0))],[f'{n},3,3' for r in rk for n in r]+[f'{rk[0][0]},1,1']+[f'{n},2,2' for n in sym]+['900001,2,2','950001,1,1','950001,3,3'],[[(0,'T',3,-5e4)],[(0,'T',1,5e4)]]); S=S/1e5; out=dict(mesh_mm=h,nodes=len(N))
    r=np.hypot(X[:,0],X[:,1]); far=np.min([np.hypot(X[:,0]-s*300,X[:,1]) for s in (1,-1)],0)>70; zone={'cup':(r<ro+2)&(X[:,2]>zb)&far,'ribs':(r>ro+20)&(X[:,2]>zb+5)&far,'sole':(X[:,2]<=zb)&far}
    for c,Nn,k in (('W1',lo.N1,lo.KH),('W4',lo.N4,lo.T20),('W4D',lo.N4D,lo.T20)):
        v=np.maximum(vm(S[0]*Nn+S[1]*k*Nn),vm(S[0]*Nn-S[1]*k*Nn)); out[c]={z:dict(peak=round(float(v[m].max()),1),p995=round(float(np.percentile(v[m],99.5)),1),at=[round(float(t)) for t in X[m][v[m].argmax()]]) for z,m in zone.items()}
    return out
if __name__=='__main__':
    w,h=sys.argv[1],float(sys.argv[2]); r=(stud_check if w=='stud' else socket)(h); [print(' ',k,v) for k,v in r.items()]
    if 'nosave' not in sys.argv: f=HERE/'results_ankle.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{w}, {h:g} mm']=r; json.dump(J,open(f,'w'),indent=1)
