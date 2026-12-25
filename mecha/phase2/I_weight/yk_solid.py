"""Third study: the common swinging yoke (cast in one piece) as a solid model, with the shoulder of the cutting arm, the lift cylinder lugs, the crank ears of the swing cylinders and the rake bracket. 10-node tetrahedra and PARDISO with package H's element routines (solid.py), read only.
Axes: r forward from the post axis (x 1.45), y left, z up from the ground; mm, N, MPa. Unit loads of 100 kN (moments 10 kNm along a bore) are solved once; yk_check.py combines them.
Run: python yk_solid.py <mesh mm> <tag> ["r,y,z,radius,size;..."]. Set H_SNAP to a copy of package H's folder if H is editing. One thread, about 2-4 min."""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MKL_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,math,time,pathlib,numpy as np,scipy.sparse as sp
H=pathlib.Path(__file__).resolve().parent; HP=pathlib.Path(os.environ.get('H_SNAP',H.parent/'H_arm_structure')); sys.path.insert(0,str(HP)); SC=pathlib.Path(os.environ.get('MECHA_SCRATCH','/tmp/claude-0/s/358939643665/scratchpad/I'))/'yk'; SC.mkdir(parents=True,exist_ok=True)
import solid as Q; Q.SD=SC
P=dict(gap=108.,zu=3050.,zl=2270.,he=130.,Re=240.,ew=425.,eu=650.,rb=130.,                                    # upper and lower eye: level, height, radius, bore (spherical plain bearing 180 x 260 x 105, ISO 12240 series E size, on a 180 mm pin)
 bk=(154.,219.),pad=292.,iw=(150.,222.),ow=(352.,424.),bw=42.,yi=(122.,222.),yo=(352.,430.),z0=2190.,zw=3110.,zt=3115.,sh=(450.,3000.),rs=80.,Rs=205.,Ri=228.,   # back plate; inner and outer cheek |y|; floor; top of the wings; shoulder pin
 fl=34.,ro=1130.,fw=(806.,840.),dk=(2500.,2540.),yl=((303.,380.),(500.,584.)),lf=(990.,2410.),rl=60.,Rl=165.,  # floor, front wall, deck, lift lugs
 ear=(500.,80.,110.,45.),bx=(580.,860.),bz=(2870.,3500.),bt=29.,bc=(44.,700.),pd=(300.,843.,502.,550.,48.),ye=960.,vb=90.,rk=(650.,-1150.),zk=(2960.,3560.),hk=110.,Rk=135.,rkb=60.)  # crank ears: radius, eye radius, thickness, bore radius; rake bracket: r, z, wall; end beam from |y|, thickness; rake post axis, bearing levels, eye height, radius, bore
if (H/'yk_design.json').exists(): P.update({k:(tuple(tuple(x) if isinstance(x,list) else x for x in v) if isinstance(v,list) else v) for k,v in json.load(open(H/'yk_design.json')).items()})
def body(p=P):
    import cadquery as cq
    bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)); cyl=lambda x,y,z0,z1,r: cq.Workplane('XY').circle(r).extrude(z1-z0).translate((x,y,z0))
    xz=lambda pts,y0,y1: cq.Workplane('XZ').polyline(pts).close().extrude(-(y1-y0)).translate((0,y0,0)); xy=lambda pts,z0,z1: cq.Workplane('XY').polyline(pts).close().extrude(z1-z0).translate((0,0,z0)); ycyl=lambda x,z,y0,y1,r: cq.Workplane('XZ').circle(r).extrude(-(y1-y0)).translate((x,y0,z))
    b0,b1=p['bk']; z0=p['z0']; sx,sz=p['sh']; R=p['Rs']; hu=p['he']/2; d1=p['dk'][1]; f0,f1=p['fw']; A=[]
    A+=[bx(b0,b1,-p['yi'][1],p['yi'][1],z0,p['zt']),bx(b0,b1,-p['yo'][1],p['yo'][1],z0,p['zw'])]
    def outline(R): return [(b0,z0),(f1,z0),(f1,d1)]+([(f1-40,d1+32),(f1-105,d1+110)] if R==p['Ri'] else [])+[(sx+R*math.cos(-.75),sz+R*math.sin(-.75))]+[(sx+R*math.cos(a),sz+R*math.sin(a)) for a in np.linspace(-.6,math.pi*.5,9)]
    top=[(b0,p['zt'])]
    for s in (1,-1):
        o=lambda a: (a[0],a[1]) if s>0 else (-a[1],-a[0]); A.append(xz(outline(p['Ri'])+[(sx+p['Ri']*math.cos(a),sz+p['Ri']*math.sin(a)) for a in np.linspace(1.75,math.pi-math.asin((p['zt']-sz)/p['Ri']),5)]+[(b0,p['zt'])],*o(p['iw']))); A.append(xz(outline(R)+[(sx-90,sz+R),(b0,p['zw'])],*o(p['ow']))); A+=[ycyl(sx,sz,*o(p['yi']),150.),ycyl(sx,sz,*o(p['yo']),150.)]
        for l in p['yl']: A+=[xz([(f0-60,z0),(p['ro'],z0),(p['ro'],p['lf'][1]),(p['lf'][0]+p['Rl']*.7071,p['lf'][1]+p['Rl']*.7071),(p['lf'][0],p['lf'][1]+p['Rl']),(f0-60,d1)],*o(l))]
        wl=p['yl'][1]; A.append(xz([(350,z0),(f1,z0),(f1,d1),(350,d1)],*o((wl[1]-p['bw'],wl[1]))))
        c,Re_,t,_=p['ear']; zm=p['zl']; e=xy([(b0,s*p['yo'][0]),(-30,s*(c-Re_*.92)),(-Re_*.8,s*(c+Re_*.6)),(0,s*(c+Re_)),(470,s*wl[1]),(470,s*p['yo'][0])],zm-t/2,zm+t/2); A+=[e,cyl(0,s*c,zm-t/2,zm+t/2,Re_)]
    w=p['yl'][1][1]; A+=[xy([(b0,-p['yo'][1]),(350,-w),(p['ro']-60,-w),(p['ro']-60,w),(350,w),(b0,p['yo'][1])],z0,z0+p['fl']),bx(f0,f1,-w,w,z0,d1),xy([(b1-20,-p['yo'][1]),(350,-w),(f1,-w),(f1,w),(350,w),(b1-20,p['yo'][1])],p['dk'][0],d1)]
    for z,e in ((p['zu'],p['eu']),(p['zl'],f1)): A+=[cyl(0,0,z-hu,z+hu,p['Re']),bx(0,e,-p['iw'][1],p['iw'][1],z-hu,z+hu),xy([(-p['Re']*.35,-p['Re']*.93),(b0,-p['ew']),(b1,-p['ew']),(b1,p['ew']),(b0,p['ew']),(-p['Re']*.35,p['Re']*.93)],z-hu,z+hu)]      # eye drawn out to the back plate
    A+=[bx(b0,p['pad'],-p['iw'][1],p['iw'][1],a,c) for a,c in ((p['zl']+hu-30,p['zl']+hu+165),(p['zu']-hu-165,p['zu']-hu+30))]      # pads behind the recesses for the torso lugs
    # rake bracket: box from the right outer cheek to the end beam with two eyes
    x0,x1=p['bx']; zb0,zb1=p['bz']; yo=p['yo'][1]; q0,q1,qa,qb,qt=p['pd']; ped=[(q0,z0),(q1,z0),(q1,zb1),(x0-60,zb1),(q0,sz+150)]      # pedestal: a second wall outside the right outer cheek, closed front and rear, takes the bracket down to the base box
    A+=[xz([(q0,d1-40),(q1,d1-40),(q1,zb1),(x0-60,zb1),(q0,sz+150)],-p['ow'][1],-p['ow'][0]),xz(ped,-qb,-qa),bx(q1-qt,q1,-qb,-p['ow'][1]+10,z0,zb1),bx(q0,q0+qt,-qb,-p['ow'][1]+10,z0,sz+150),bx(x0-60,q1,-qb,-p['ow'][1]+10,zb1-qt,zb1),xz([(225,sz),(225,3146),(290,3186),(350,3246),(415,3335),(x0-60,zb1),(x0,zb1),(x0,sz)],-qb,-p['ow'][0]),bx(x0,x1,-p['ye']-10,-qb+10,zb0,zb1)]
    ze0,ze1=zb0,p['zk'][1]+p['hk']/2; A.append(bx(x0-10,x1+10,-p['ye']-p['vb'],-p['ye'],ze0,ze1))
    for z in p['zk']: rx,ry=p['rk']; A+=[cyl(rx,ry,z-p['hk']/2,z+p['hk']/2,p['Rk']),xy([(x0-10,-p['ye']-20),(rx-p['Rk']*.95,ry),(rx+p['Rk']*.95,ry),(x1+10,-p['ye']-20)],z-p['hk']/2,z+p['hk']/2)]
    b=A[0]
    for a in A[1:]: b=b.union(a)
    t=p['bt']; tc,yc=p['bc']; b=b.cut(bx(x0+t,x1-t,-p['ye'],-yc,zb0+t,zb1-t)); b=b.cut(bx(x0+tc,x1-tc,-yc-1,-qb,zb0+tc,zb1-tc)); b=b.cut(ycyl(sx,sz,-qb-5,-qa+5,95.))      # hole to draw the right shoulder pin
    b=b.cut(xz([(305,sz-150),(305,3128),(368,3203),(447,3312),(x0-40,zb1-qt),(q1-qt,zb1-qt),(q1-qt,sz-150)],-qa,-p['ow'][1]))      # inside of the pedestal
    # room for the torso lugs, the bores and lightening openings
    lz=[(z0-5,p['zl']-hu),(p['zl']+hu,p['zl']+hu+p['gap']),(p['zu']-hu-p['gap'],p['zu']-hu),(p['zu']+hu,p['zt']+50)]
    for a,c in lz: b=b.cut(cyl(0,0,a,c,p['Re']+8))
    for z in (p['zu'],p['zl']): b=b.cut(cyl(0,0,z-hu-1,z+hu+1,p['rb']))
    for s in (1,-1): b=b.cut(cyl(0,s*p['ear'][0],p['zl']-99,p['zl']+99,p['ear'][3])); b=b.cut(ycyl(sx,sz,*((112,440) if s>0 else (-435,-112)),p['rs'])); b=b.cut(ycyl(*p['lf'],*((300,560) if s>0 else (-560,-300)),p['rl']))
    for z in p['zk']: b=b.cut(cyl(*p['rk'],z-99,z+99,p['rkb']))
    for x_,y_,r_ in p.get('holes',()): b=b.cut(cyl(x_,y_,z0-5,p['zl']-hu if abs(y_)<p['Re'] else d1+5,r_))
    b=b.clean(); assert len(b.solids().vals())==1,('pieces',len(b.solids().vals())); return b
def loads(X,F,T,vol,p=P):
    o={}; e3=np.eye(3); sx,sz=p['sh']; hu=p['he']/2
    def bore(c,r,ax,lo,hi):
        """surface of a bore: nodes weights, normal, coordinate along; ax: axis 1 (y) or 2 (z)"""
        k=[i for i in range(3) if i!=ax]; d=X[:,k]-np.array(c); rr=np.hypot(*d.T); on=(abs(rr-r)<.8)&(X[:,ax]>=lo-1)&(X[:,ax]<=hi+1); fb=F[on[F].all(1)]; assert len(fb)>8,('bore',c,lo); return k,Q.lump(X,fb),d/r
    def pin(n,c,r,ax,lo,hi,axial=None):
        k,w,nr=bore(c,r,ax,lo,hi); s=X[:,ax]; ym=(lo+hi)/2
        for i in (0,1):
            pr=w*nr[:,i]; f=np.zeros((len(X),3)); f[:,k]=pr[:,None]*nr; s0=f[:,k[i]].sum(); yc=(f[:,k[i]]*s).sum()/s0; q=f*(s-yc)[:,None]; m=(q[:,k[i]]*s).sum(); f=f*1e5/s0+q*1e5*(ym-yc)/m; f[:,k[1-i]]-=w*f[:,k[1-i]].sum()/w.sum(); o[f'{n} {"ryz"[k[i]]}']=f
            q=q*1e7/m; q[:,k[1-i]]-=w*q[:,k[1-i]].sum()/w.sum(); o[f'M{n} {"ryz"[k[i]]}']=q                                              # 100 kN x 100 mm: moves the force along the bore
        return w
    for s,l in ((1,'L'),(-1,'R')):
        o_=lambda a:(a if s>0 else (-a[1],-a[0]))
        for y,q in ((p['yi'],'i'),(p['yo'],'o')): a=o_(y); w=pin(f'S{l}{q}',(sx,sz),p['rs'],1,*a); o[f'S{l}{q} y']=w[:,None]/w.sum()*e3[1]*1e5
        for y,q in zip(p['yl'],'io'): pin(f'F{l}{q}',p['lf'],p['rl'],1,*o_(y))
        pin(f'C{l}',(0,s*p['ear'][0]),p['ear'][3],2,p['zl']-p['ear'][2]/2,p['zl']+p['ear'][2]/2)
    for n,z in (('U',p['zu']),('B',p['zl'])): w=pin(n,(0,0),p['rb'],2,z-hu,z+hu); o[n+' z']=w[:,None]/w.sum()*e3[2]*1e5
    for n,z in (('Ku',p['zk'][1]),('Kb',p['zk'][0])): w=pin(n,p['rk'],p['rkb'],2,z-p['hk']/2,z+p['hk']/2); o[n+' z']=w[:,None]/w.sum()*e3[2]*1e5
    w=o['Kb z'][:,2]/1e5; d=X[:,:2]-np.array(p['rk']); f=np.zeros((len(X),3)); f[:,0],f[:,1]=-w*d[:,1],w*d[:,0]; o['K mz']=f*1e8/(w*(d**2).sum(1)).sum()
    m=np.zeros(len(X)); [np.add.at(m,T[:,n],vol*(-.05 if n<4 else .2)*7.85e-6*9.81) for n in range(10)]
    for i,c in enumerate('ryz'): o['g '+c]=m[:,None]*e3[i]
    return o
def solve(h,tag,balls=(),p=P):
    import pypardiso; t0=time.time(); b=body(p); V=b.val().Volume(); X,T,F,inf=Q.mesh(b,h,balls,tag); A,vol=Q.assemble(X,T); L=loads(X,F,T,vol,p); n=len(X); print(tag,len(T),'elements',n,'nodes',inf,'CAD',round(V*7.85e-6),'kg, mesh',round(vol.sum()*7.85e-6),'kg',round(time.time()-t0),'s',flush=True)
    names=list(L); R=np.stack([L[k].ravel() for k in names],1); res=np.array([np.r_[L[k].sum(0),np.cross(X,L[k]).sum(0)] for k in names])
    ext=np.unique(F); a=ext[np.argmin(X[ext]@[1,0,1])]; b_=ext[np.argmax(X[ext,0]-abs(X[ext,1]))]; c=ext[np.argmax(X[ext,1])]; fx=np.r_[a*3,a*3+1,a*3+2,b_*3+1,b_*3+2,c*3+2]; fr=np.setdiff1d(np.arange(3*n),fx)
    Kf=A[fr][:,fr].tocsr(); Kf.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.factorize(Kf); x=np.zeros((3*n,len(names))); x[fr]=ps.solve(Kf,R[fr]); ps.free_memory(everything=True); full=A+sp.triu(A,1).T; er=abs((full@x-R)[fr]).max()
    PX=np.vstack([np.eye(4)]+[[(np.eye(4)[i]+np.eye(4)[j])/2 for i,j in Q.ED]])@np.linalg.inv(Q.GP); idx=np.full(n,-1); idx[ext]=np.arange(len(ext)); te=T[(idx[T]>=0).any(1)]; cnt=np.zeros(n); [np.add.at(cnt,te[:,k],1) for k in range(10)]; S=np.zeros((len(names),len(ext),6),np.float32)
    for s in range(0,len(te),3000):
        t=te[s:s+3000]; d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); u=x[d]; g=np.stack([np.matmul(Q.DM@Q.Bm(X,t,Lg)[0],u) for Lg in Q.GP],0); q=np.einsum('ng,geic->neic',PX,g)
        for k in range(10): i=idx[t[:,k]]; m=i>=0; np.add.at(S.transpose(1,2,0),i[m],q[k][m].astype(np.float32))
    S/=cnt[ext][None,:,None]; Fe=idx[F]; q=X[F[:,:3]]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    cen=X.mean(0); N=np.zeros((len(ext),3)); [np.add.at(N,Fe[:,k],nn) for k in range(6)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    # flex: movement of the bores under their own turning moment, for the tight pin
    flex={k:float((R[:,i]*x[:,i]).sum()) for i,k in enumerate(names)}
    np.savez(SC/f'{tag}.npz',names=names,S=S,X=X[ext],F=Fe,N=N,mass=vol.sum()*7.85e-6,h=h,res=res,flex=json.dumps(flex)); print('   residual',round(float(er),2),'N; surface nodes',len(ext),round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='cad': b=body(); print('solid',round(b.val().Volume()*7.85e-6),'kg',b.val().BoundingBox().zmax); import cadquery as cq; cq.exporters.export(b,str(SC/'yoke.step')); b.val().exportStl(str(SC/'yoke.stl'),1.,.3)
    else: solve(float(sys.argv[1]),sys.argv[2],[tuple(map(float,b.split(','))) for b in (sys.argv[3].split(';') if len(sys.argv)>3 and sys.argv[3] else [])])
