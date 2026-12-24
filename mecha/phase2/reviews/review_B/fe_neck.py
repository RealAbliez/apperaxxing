"""Review B: ankle ball stud as a solid (10-node tetrahedra, half model): stress concentration where the 95 mm neck meets the 180 mm ball, with the 50 mm gauge bore.
A gives no fillet radius: 5, 9 and 14 mm are tried (between the ball surface at 76 mm and the neck section at 85 to 105 mm there is no room for much more). Load: 1 kN sideways or along, zero moment at the ball centre. Run: python fe_neck.py <fillet mm> <mesh mm>"""
import gmsh,json; from fe_common import *; import own_leg as ol
def model(r,h,name):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ
    R,a,b=90.,47.5,25.; xc=a+r; zc=math.sqrt((R+r)**2-xc**2); ts=(xc*R/(R+r),zc*R/(R+r))        # fillet arc touches the sphere at ts and the neck at (a, zc)
    p=lambda x,z:o.addPoint(x,0,z); P=[p(0,-R),p(*ts),p(a,zc),p(a,105.),p(77.5,190.),p(b,190.),p(b,50.),p(0,50.)]; c0,cf=p(0,0),p(xc,zc)
    pe=p(R,0); L=[o.addCircleArc(P[0],c0,pe),o.addCircleArc(pe,c0,P[1]),o.addCircleArc(P[1],cf,P[2]),o.addLine(P[2],P[3]),o.addLine(P[3],P[4]),o.addLine(P[4],P[5]),o.addLine(P[5],P[6]),o.addLine(P[6],P[7]),o.addLine(P[7],P[0])]
    s=o.addPlaneSurface([o.addCurveLoop(L)]); o.revolve([(2,s)],0,0,0,0,0,1,math.pi); o.synchronize(); f=gmsh.model.mesh.field.add('MathEval'); gmsh.model.mesh.field.setString(f,'F',f'{h}+0.4*Fabs(z-{zc})'); gmsh.model.mesh.field.setAsBackgroundMesh(f)
    for k in ('Mesh.MeshSizeExtendFromBoundary','Mesh.MeshSizeFromPoints','Mesh.MeshSizeFromCurvature'): gmsh.option.setNumber(k,0)
    gmsh.option.setNumber('Mesh.MeshSizeMax',25); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); i,x,_=gmsh.model.mesh.getNodes(); N={int(n):x[3*k:3*k+3] for k,n in enumerate(i)}; ty,_,c=gmsh.model.mesh.getElements(3); E=np.array(c[0],int).reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize()
    top=[n for n,q in N.items() if abs(q[2]-190)<1e-3]; low=[n for n,q in N.items() if q[2]<-30 and abs(np.linalg.norm(q)-R)<.5]; sym=[n for n,q in N.items() if abs(q[1])<1e-6 and n not in set(top)|set(low)]
    d=['*NODE']+[f'{n},{q[0]:.6f},{q[1]:.6f},{q[2]:.6f}' for n,q in N.items()]+['900001,0,0,0','950001,0,0,0','*ELEMENT,TYPE=C3D10,ELSET=A']+[f'{k+1},'+','.join(map(str,e)) for k,e in enumerate(E)]+['*MATERIAL,NAME=S','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=A,MATERIAL=S','*NSET,NSET=TOP']+[f'{n},' for n in top]+['*RIGID BODY,NSET=TOP,REF NODE=900001,ROT NODE=950001','*BOUNDARY','900001,2,2','950001,1,1','950001,3,3']+[f'{n},1,3' for n in low]+[f'{n},2,2' for n in sym]
    for k,f_ in ((1,500.),(3,-500.)): d+=['*STEP','*STATIC','*CLOAD,OP=NEW',f'900001,{k},{f_}','*NODE FILE','U','*EL FILE','S','*END STEP']
    (SCR/f'{name}.inp').write_text('\n'.join(d)+'\n'); q=subprocess.run(['ccx','-i',name],cwd=SCR,capture_output=True,text=True,env={**os.environ,'CCX_NPROC_EQUATION_SOLVER':'1'})
    if 'Job finished' not in q.stdout: raise SystemExit(q.stdout[-800:])
    X,_,S=read(name); ids=sorted(S[0]); xyz=np.array([X[n] for n in ids]); m=(xyz[:,2]>zc-r)&(xyz[:,2]<100)&(np.hypot(xyz[:,0],xyz[:,1])>40)
    A=math.pi/4*(95**2-50**2); W=math.pi/32*(95**4-50**4)/95; out=dict(r=r,h=h,nodes=len(N)); s1=np.array([S[0][n] for n in ids])[m]; s3=np.array([S[1][n] for n in ids])[m]
    pr=lambda s:np.linalg.eigvalsh(np.array([[s[0],s[3],s[5]],[s[3],s[1],s[4]],[s[5],s[4],s[2]]]))
    v=np.array([pr(s) for s in s1]); i=np.abs(v).max(1).argmax(); zz=xyz[m][i][2]; out['bending: peak principal / nominal at the same height']=round(float(np.abs(v).max()/(1000*zz/W)),2); out['bending: peak / A nominal at 85 mm']=round(float(np.abs(v).max()/(1000*85/W)),2); out['height of the peak, mm']=round(float(zz),1); out['axial: peak / nominal']=round(float(max(np.abs(pr(s)).max() for s in s3)/(1000/A)),2); out['_']=[float(np.abs(v).max()),float(max(np.abs(pr(s)).max() for s in s3))]; return out
if __name__=='__main__':
    import sys; r,h=float(sys.argv[1]),float(sys.argv[2]); q=model(r,h,f'neck{r:g}_{h:g}'); print({k:v for k,v in q.items() if k!='_'}); f=ol.H/'fe_neck.json'; J=json.load(open(f)) if f.exists() else {}; J[f'r {r:g} mm, mesh {h:g} mm']=q; json.dump(J,open(f,'w'),indent=1)
