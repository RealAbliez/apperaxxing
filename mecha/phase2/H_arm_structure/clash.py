"""Every pair of parts against each other. 1: gaps from fine surface meshes (python-fcl) in all of package C's poses, in every corner of the joint range and on a grid inside it; hoses rebuilt in every pose. 2: overlap by volume with the solid modeller for every pair whose boxes touch.
3: slewing +/-40 deg against frame and front legs. Writes clash.json. Run: python clash.py"""
import sys,json,math,time,itertools,numpy as np, fcl
from layout import *; import render
NEED=dict(run=10.,hose=25.,cab=100.)
def bvh(v,t): m=fcl.BVHModel(); m.beginModel(len(v),len(t)); m.addSubModel(v,t); m.endModel(); return m
def Tf(org,ang,y=0.,psi=0.):
    c,s=math.cos(ang),math.sin(ang); R=np.array([[c,0,-s],[0,1,0],[s,0,c]]); return R,np.array([org[0]*1e3,y,org[1]*1e3])      # origin on the waist axis
MESH={}
def meshes():
    if not MESH:
        L=local(); [MESH.__setitem__(n,bvh(*render.mesh(L[n].val(),.5,.12))) for n in FRAME]
        for k in ('lift','stick','tilt'):
            for a,w in zip(('b','r'),cylinder(k)): MESH[k,a]=bvh(*render.mesh(w.val(),.5,.12)); MESH[k,a,'m']=bvh(*render.mesh(mir(w).val(),.5,.12))
    return MESH
def capsule(P,r,k=10):
    """closed tube mesh round a polyline"""
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; y=np.array([0,1.,0]); e2=np.cross(d,y); a=np.arange(k)*2*math.pi/k; V_=(P[:,None]+r*(np.cos(a)[None,:,None]*y+np.sin(a)[None,:,None]*e2[:,None])).reshape(-1,3); T=[]
    for i in range(len(P)-1):
        for j in range(k): p,q=i*k+j,i*k+(j+1)%k; T+=[(p,q,p+k),(q,q+k,p+k)]
    V_=np.vstack([V_,P[0],P[-1]]); n=len(V_); T+=[(n-2,(j+1)%k,j) for j in range(k)]+[(n-1,(len(P)-1)*k+j,(len(P)-1)*k+(j+1)%k) for j in range(k)]; return V_,np.array(T)
def objs(q,hose=True):
    M=meshes(); g=geo(q); fr=dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); o={}
    add=lambda n,m,R,t:o.__setitem__(n,(fcl.CollisionObject(m,fcl.Transform(R,t))))
    for n,f in FRAME.items(): add(n,M[n],*Tf(*fr[f]))
    for k in ('lift','stick','tilt'):
        b,a=g[k]; an=math.atan2(*(a-b)[::-1])
        for s,x in (((1,' L'),(-1,' R')) if k=='lift' else ((1,''),)):
            y=s*CYL[k]['y']*1e3; mm_=('m',) if s<0 else (); add(f'{k} cylinder{x}',M[(k,'b')+mm_],*Tf(b,an,y)); add(f'{k} rod{x}',M[(k,'r')+mm_],*Tf(a,an,y))
    if hose:
        for n,(P,r) in hose_lines(q).items(): v,t=capsule(P-np.array([AX*1e3,0,0]),r); add(n,bvh(v,t),np.eye(3),np.zeros(3))
    return o
HOSE=[r[0] for r in H.RUN]; LINK={**FRAME}
MATE=[{'lift cylinder L','lift rod L'},{'lift cylinder R','lift rod R'},{'stick cylinder','stick rod'},{'tilt cylinder','tilt rod'},{'lift pins','lift rod L'},{'lift pins','lift rod R'},{'boom','lift rod L'},{'boom','lift rod R'},{'boom','stick'},{'elbow pin','stick'},{'stick cylinder base pin','stick cylinder'},{'boom','stick cylinder'},{'tail pin','stick rod'},{'stick','stick rod'},{'tilt base pin','tilt cylinder'},{'stick','tilt cylinder'},{'stick','hitch'},{'stick','wrist load pins'},{'tilt load pin','tilt rod'},{'hitch','tilt rod'}]      # share a pin: the side gaps there are set by thrust washers
FIXED=[{'boom','torso shoulder cheeks'},{'boom','torso shoulder pins'},{'lift cylinder L','torso lift base'},{'lift cylinder R','torso lift base'},{'lift cylinder L','lift base pins'},{'lift cylinder R','lift base pins'}]
def gap(a,b):
    if fcl.collide(a,b,fcl.CollisionRequest(),fcl.CollisionResult()): return 0.
    r=fcl.DistanceResult(); return fcl.distance(a,b,fcl.DistanceRequest(),r)
def boxgap(a,b): return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)))
def bb(o): o.computeAABB(); a=o.getAABB() if hasattr(o,'getAABB') else None; return a
def corners(n=(5,5,4)):
    J=LIM['joint_deg']; return {f'range {b:.0f}/{s:.0f}/{t:.0f}':(rad(b),rad(b+s),rad(b+s+t)) for b in np.linspace(*J['boom'],n[0]) for s in np.linspace(*J['stick_to_boom'],n[1]) for t in np.linspace(*J['tool_to_stick'],n[2])}
def sweep(poses,ctx,verbose=True):
    R={}
    C={n:fcl.CollisionObject(bvh(*[(a-np.array([AX*1e3,0,0])) if i==0 else a for i,a in enumerate(render.mesh(s,.5,.12))]),fcl.Transform()) for n,s in ctx.items()}
    for k,q in poses.items():
        o=objs(q); nm=list(o)
        for a,b in itertools.combinations(nm+list(C),2):
            if a in C and b in C: continue
            if LINK.get(a) and LINK.get(a)==LINK.get(b): continue
            if a in HOSE and b in HOSE: continue
            d=gap(o[a],o[b] if b in o else C[b]); r=R.setdefault((a,b),[9e9,'',9e9,''])
            i=2 if k.startswith('range') else 0
            if d<r[i]: r[i],r[i+1]=d,k
    return R
def judge(R):
    rows=[]
    for (a,b),(d1,k1,d2,k2) in R.items():
        s={a,b}; m=s in MATE or s in FIXED; need=NEED['hose'] if s&set(HOSE) else NEED['cab'] if 'cab' in s else NEED['run']; rows.append(dict(pair=f'{a} / {b}',gap_work_mm=round(d1,1),pose=k1,gap_range_mm=round(d2,1),pose_range=k2,need_mm='joint' if m else need,ok=bool((min(d1,d2)>0) if m else min(d1,d2)>=need)))
    return sorted(rows,key=lambda r:min(r['gap_work_mm'],r['gap_range_mm']))
def volumes(q,ctx,skip=0.):
    """overlap volume (mm3) of every pair whose boxes touch, with the solid modeller; the hoses as swept tubes"""
    P=parts(q); n=list(P); A={**P,**ctx}; B={k:(lambda b:(np.array([b.xmin,b.ymin,b.zmin]),np.array([b.xmax,b.ymax,b.zmax])))(v.BoundingBox()) for k,v in A.items()}; o={}; c=0; k_=0
    for a,b in itertools.combinations(A,2):
        if a in ctx and b in ctx or (a in HOSE and b in HOSE): continue
        k_+=1
        if boxgap(B[a],B[b])>0: continue
        c+=1; v=A[a].intersect(A[b]); v=sum(s.Volume() for s in v.Solids()) if v is not None else 0.
        if v>1.: o[f'{a} / {b}']=round(v)
    return k_,c,o
def slewing(poses,F,angles=np.arange(-40,41,5)):
    """arm turned about the waist axis against frame and legs, which stay; gap in mm"""
    C={n:fcl.CollisionObject(bvh(*[(a-np.array([AX*1e3,0,0])) if i==0 else a for i,a in enumerate(render.mesh(s,.5,.12))]),fcl.Transform()) for n,s in F.items()}; o={}
    for k,q in poses.items():
        for n,ob in objs(q).items():
            R0,T0=ob.getRotation(),ob.getTranslation()
            for a in angles:
                c,s=math.cos(rad(a)),math.sin(rad(a)); Rz=np.array([[c,-s,0],[s,c,0],[0,0,1]]); ob.setTransform(fcl.Transform(Rz@R0,Rz@T0)); x=ob
                for f,y in C.items():
                    d=gap(x,y); r=o.setdefault((n,f),[9e9,'',0])
                    if d<r[0]: o[n,f]=[d,k,int(a)]
    return o
if __name__=='__main__':
    t0=time.time(); T,F=context(); mode=sys.argv[1]; J=lambda f:json.load(open(HERE/f)) if (HERE/f).exists() else {}
    if mode=='gaps':
        P=dict(POSES); P.update(corners(tuple(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else (3,4,3))); R=sweep(P,T); rows=judge(R); print(len(P),'poses',len(rows),'pairs, fails:',sum(not r['ok'] for r in rows),round(time.time()-t0),'s')
        for r in rows:
            if not r['ok'] or min(r['gap_work_mm'],r['gap_range_mm'])<10.: print(r)
        json.dump(dict(poses=len(P),pairs=rows),open(HERE/'clash_gaps.json','w'),indent=0)
    elif mode=='volume':
        O={}
        for k,q in {**{x:POSES[x] for x in ('reach','high','walking','r4.4 z1.0','r5.32 z6.0')},**{k:v for k,v in corners((2,2,2)).items()}}.items():
            n,c,o=volumes(q,T); O[k]=dict(pairs=n,boxes_touch=c,overlap_mm3=o); print(k,n,'pairs',c,'intersected, overlaps:',o,round(time.time()-t0),'s',flush=True); json.dump(O,open(HERE/'clash_volume.json','w'),indent=1)
    elif mode=='slew':
        o=slewing(POSES,F,np.arange(-40,41,10)); rows=sorted([dict(pair=f'{a} / {b}',gap_mm=round(d),pose=k,slew=s) for (a,b),(d,k,s) in o.items()],key=lambda r:r['gap_mm']); print(rows[:12],round(time.time()-t0),'s'); json.dump(rows,open(HERE/'clash_slew.json','w'),indent=0)
