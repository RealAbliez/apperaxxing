"""Torso as a shell model in CalculiX: M2 stall, the accidental 200 kN tool force, and the cab's over-strength roll-over loads through the catcher (no slew ring). Lead's items 1, 2 and 5.
Run: python calc_torso_fe.py [mesh mm] [solve]. 'solve' runs CalculiX (about 10 min, two threads); without it the stored unit results in the scratch folder are combined (seconds)."""
import sys,time; argv=sys.argv[1:]; sys.argv=sys.argv[:1]; from legforce import *; from design import *; import fe; from fe import vm
SZ=float(argv[0]) if argv and argv[0]!='solve' else 60.; MM=1e3; T=TO; AX=1000.; zb=ZB*MM+T['tb']*500; ZT_=ZB*MM+T['tb']*MM+HM*MM; R={}
AD=json.load(open(H.parent/'C_mining_tool/arm_data.json')); RO=json.load(open(H.parent/'D_cockpit_safety/rops_fe.json'))['base']; FL=RO['hit'][1]; PULL,SHEAR=FL*1.2*1.65/2.4,FL*1.2/4      # package D, mounts: 1.2 over-strength, 1.65 m lever, 1.20 m between corners
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:100s} {v:8.1f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
def plates():
    P=[]; add=lambda n,t,pts,**k: P.append(dict(name=n,t=t*MM,pts=[(1e3*a,1e3*b,1e3*c) for a,b,c in pts],**k)); X=lambda x,y0,y1,z0,z1: [(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; Y=lambda y,x0,x1,z0,z1: [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; Z=lambda z,x0,x1,y0,y1: [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; z0=zb/MM; zt=ZT_/MM-.0125
    c8=[(1+1.30*math.cos(a),1.30*math.sin(a)) for a in np.arange(24)*PI/12]; P.append(dict(name='base plate',t=T['tb']*MM,pts=[(1e3*x,1e3*max(-1.12,min(1.12,y)),zb) for x,y in c8],holes=[(AX,0,zb,1022.5,(0,0,1))])); 
    P.append(dict(name='base plate, ring seat',t=T['ts0']*MM,ring=(AX,0,zb,1022.5,952.5))); P.append(dict(name='base plate, middle',t=T['tb']*MM,ring=(AX,0,zb,952.5,796.))); P.append(dict(name='base plate, hook zone',t=T['td']*MM,ring=(AX,0,zb,796.,250.)))
    rh=(CAT['rb']+CAT['rw'])/2*MM; P.append(dict(name='hook ring',t=(CAT['rw']-CAT['rb'])*MM,cyl=(AX,0,(CAT['zb']+.025)*MM,zb,rh))); P.append(dict(name='hook foot',t=50.,ring=(AX,0,(CAT['zb']+.025)*MM,CAT['rf']*MM,rh))); P.append(dict(name='crank tube',t=20.,cyl=(AX,0,(SCZ-.045)*MM,zb,250.)))
    (b0,b1),(b2,b3)=[(a+CBW_/2,b-CBW_/2) for a,b in T['bx']]; zf_=CBZ-CBT/2; z1_,z2_=CBZ-CBD[0]+CBT/2,CBZ-CBD[1]+CBT/2; yb,ci,co,yi,yo=T['yb'],T['chi'],T['cho'],T['lift'][3],T['lift'][4]; lx,lz,ly=T['lift'][:3]; w0,w1=T['cx'][2],lx+.119; zl=2.54; px,pz=T['pin']; xr=T['rx']; xb,xk,xf=T['cx']
    for s in (1,-1):
        add('main plate',T['tm'],[(T['x0'],s*yb,z0),(b3,s*yb,z0),(b3,s*yb,zf_),(T['mx'],s*yb,zf_),(T['mx'],s*yb,zt),(T['x0'],s*yb,zt)]); add('top cap',T['cap'][1],Z(zt,T['x0'],T['mx'],s*yb-.1,s*yb+.1))
        for yy in (ci,co):
            q=[(px+T['rc']*math.cos(a),pz+T['rc']*math.sin(a)) for a in np.linspace(-.35,PI-.30,13)]; add('shoulder cheek',T['tc'],[(xb,s*yy,z0),(xf,s*yy,z0),(xf,s*yy,zl),(2.155,s*yy,2.585),(2.135,s*yy,2.76)]+[(max(a,xk),s*yy,c) for a,c in q]+([(xk,s*yy,zf_),(xb,s*yy,zf_)] if yy==co else [(xb,s*yy,zt)]),holes=[(1e3*px,s*1e3*yy,1e3*pz,80.,(0,1,0))])
            add('lift lug plate',T['tl'],Y(s*(yi if yy==ci else yo),b3,w1,z0,zl),holes=[(1e3*lx,s*1e3*(yi if yy==ci else yo),1e3*lz,50.,(0,1,0))])
        add('shoulder shelf',T['ts'],Z(T['shelf'],b3,xr,*sorted((s*ci,s*co)))); add('cheek rear rib',T['tr'],X(xb,*sorted((s*ci,s*co)),z0,zf_))
        for x in T['xc']:
            if s>0 and x!=1.0: add('cross plate',T['tx'],[(x,yb,z0),(x,1.08,z0),(x,1.29,z2_-.10),(x,1.29,z2_),(x,.92,z2_),(x,.60,z1_),(x,yb,z1_)])
            else: add('cross plate',T['tx'],[(x,s*yb,z0),(x,s*1.02,z0),(x,s*1.02,z0+.20),(x,s*.60,z0+T['hx']),(x,s*yb,z0+T['hx'])])
    for x,z in ((T['xc'][0],z1_),(b2,z1_)): add('cross plate',T['tx'],X(x,-yb,yb,z0,z))      # none between the main plates at x 1.0: the hose loop comes up there
    add('shoulder rib',T['tr'],[(b3,-yo,z0),(b3,yo,z0),(b3,yo,zl),(b3,yb,zl),(b3,yb,z1_),(b3,-yb,z1_),(b3,-yb,zl),(b3,-yo,zl)] if z1_>zl else [(b3,-yo,z0),(b3,yo,z0),(b3,yo,z1_),(b3,-yo,z1_)])
    add('shoulder rib',T['tr'],[(xr,-yo,z0),(xr,yo,z0),(xr,yo,zl),(xr,co,zl),(xr,co,T['shelf']),(xr,-co,T['shelf']),(xr,-co,zl),(xr,-yo,zl)])
    prof=[(-co,z1_),(.60,z1_),(.92,z2_),(1.85,z2_)]; pd=.14; fy_=[(-co,CBY[0]-pd,CBT),(CBY[0]-pd,CBY[0]+pd,T['pad']),(CBY[0]+pd,CBY[1]-pd,CBT),(CBY[1]-pd,1.85,T['pad'])]
    for x0,x1 in ((b0,b1),(b2,b3)):
        for x in (x0,x1): add('cab beam web',CBW_,[(x,co,z1_)]+[(x,y,z) for y,z in prof[1:]]+[(x,1.85,zf_),(x,co,zf_)]); add('cab beam web, root',T['twc'],X(x,-co,co,z1_,zf_))
        for y0,y1,t in fy_: add('cab beam pad' if t==T['pad'] else 'cab beam flange',t,Z(zf_,x0,x1,y0,y1))
        [add('cab beam flange',CBT,[(x0,a[0],a[1]),(x1,a[0],a[1]),(x1,b[0],b[1]),(x0,b[0],b[1])]) for a,b in zip(prof,prof[1:])]
        for y in CBY: zz=z1_ if y<.6 else z2_; add('cab beam diaphragm',T['td2'],[(x0,y,zz),(x1,y,zz),(x1,y,zf_),(x0,y,zf_)])
    add('cab beam edge',T['te'],Y(1.80,b1,b2,z2_,zf_))
    tw=T['tw']; add('lift base tube',tw,X(w0,-yo,yo,z0,zl)); add('lift base tube',tw,X(w1,-yi,yi,z0,zl)); add('lift base tube',tw,Z(zl,w0,w1,-yi,yi)); v=[(1+1.30*math.cos(a),1.30*math.sin(a)) for a in (0,PI/12,PI/6)]; xe=v[1][0]+(yo-v[1][1])/(v[2][1]-v[1][1])*(v[2][0]-v[1][0]); add('base plate, front',T['tf'],[(xe,yo,z0),(v[1][0],v[1][1],z0),(v[0][0],0,z0),(v[1][0],-v[1][1],z0),(xe,-yo,z0),(w1,-yo,z0),(w1,yo,z0)],cuts=[[(1e3*a,q*1e3*b,1e3*z0) for a,b in ((w0+.004,yi+.012),(w1-.02,yi+.012),(w1-.02,yo-.012),(w0+.004,yo-.012))] for q in (1,-1)])      # pockets for the cylinder eyes
    x0,x1,za,zc,ye=T['rake']; x0,x1=b3,x1-.010; tk=T['trk']; zs=zl
    for x in (x0,x1): add('rake post box',tk,[(x,ye,za),(x,-yo,za),(x,-yo,zs),(x,-co,zs),(x,-co,zc),(x,ye,zc)])
    add('rake post box',tk,Z(za,x0,x1,ye,-ci)); add('rake post box, top',.030,Z(zc,x0,x1,ye,-co)); add('shoulder shelf',T['ts'],Z(2.595,xr,x1,-co,-ci)); add('rake post box',tk,Z(zs,x0,x1,-yo,-co)); add('rake post box',tk,Y(-co,xr,x1,zs,zc)); [add('rake post box',tk,X(0,0,0,0,0) if False else [(x0,y,za),(x1,y,za),(x1,y,zc),(x0,y,zc)]) for y in (ye,-.95)]
    return P
def arches(P,w=90.,h=90.,ph0=None):
    """the 52 M27 studs of the slew ring stand up through the torso base plate on radius 0.9925 m. Where a plate stands over one, an arch 90 x 90 mm is cut at its foot so that the nut can be reached from the side. The ring's hole pattern is turned to the angle that needs the fewest arches. Returns the plates with arches and the count"""
    seg=[]
    for k,p in enumerate(P):
        if 'pts' not in p or p['name'].startswith('base'): continue
        Q=np.array(p['pts'],float)
        if np.ptp(Q[:,2])<1 or Q[:,2].min()>2310: continue
        d=Q[:,:2]-Q[0,:2]; i=np.argmax(np.linalg.norm(d,axis=1)); u=d[i]/np.linalg.norm(d[i]); s_=d@u; seg.append((k,Q[0,:2]+u*s_.min(),u,np.ptp(s_),p['t']/2,Q[:,2].min()))
    best=None
    for ph in np.linspace(0,360/52,40,endpoint=False) if ph0 is None else (ph0,):
        a=np.radians(ph+np.arange(52)*360/52); B=np.c_[AX+992.5*np.cos(a),992.5*np.sin(a)]; bad=[]
        for k,o,u,L,t,z in seg:
            for b in B:
                x=(b-o)@u; q=np.clip(x,0,L)
                if np.linalg.norm(b-o-q*u)-t<28: bad.append((k,o,u,float(q),L,z,tuple(b)))
        n=len({q[-1] for q in bad})
        if best is None or n<best[0]: best=(n,ph,bad)
    O=[dict(p) for p in P]
    for k,o,u,x,L,z,_ in best[2]: a,b=x-w/2,x+w/2; O[k]['cuts']=O[k].get('cuts',[])+[[(*(o+a*u),z-5),(*(o+b*u),z-5),(*(o+b*u),z+h*.6),(*(o+(b-w*.3)*u),z+h),(*(o+(a+w*.3)*u),z+h),(*(o+a*u),z+h*.6)]]
    return O,best[0],best[1]
def arm_state(name,th,F,p):
    """pin forces on the torso, kN: tool force F (on the tool) at p, boom angle th; arm weights from params; lift cylinders along their true line. Returns shoulder (left, right) xz, sideways y, lift each xz"""
    sh=np.array([T['pin'][0],0,T['pin'][1]]); W=[(i['kg']*9.81e-3,np.array(i['pos_mine'],float)) for i in C['masses'] if i['name'].startswith(('cutting tool','tool adapter','stick','boom'))]
    Q=np.array(F,float); Mo=np.cross(np.array(p,float)-sh,Q)
    for w,x in W: g=np.array([0,0,-w]); Q=Q+g; Mo=Mo+np.cross(x-sh,g)
    c,s=math.cos(th),math.sin(th); lug=np.array([T['pin'][0]+2.20*c+.38*s,0,T['pin'][1]+2.20*s-.38*c]); base=np.array([T['lift'][0],0,T['lift'][1]]); e=(lug-base)/np.linalg.norm(lug-base); arm=np.cross(lug-sh,e)[1]; fc=-Mo[1]/arm      # push + on the boom
    Rs=Q+fc*e; sp=.62; dx,dz=Mo[2]/sp,Mo[0]/sp      # yaw and roll couples across the two bosses
    return dict(L=np.array([Rs[0]/2-dx,Rs[2]/2+dz]),R=np.array([Rs[0]/2+dx,Rs[2]/2-dz]),y=Rs[1],lift=-fc*e[[0,2]]/2)
def arm_cases(F0):
    """worst arm loads over package C's cut points (arm in its own plane) and force directions every 45 deg; the ones that are extreme in any pin or lift force"""
    A=[]; 
    for cn,q in AD['cut_points'].items():
        p=np.array([1+q['r'],0,q['z']]); th=math.radians(q['joint_deg'][0])
        for el in range(-90,91,45):
            for az in (range(0,360,45) if abs(el)<90 else (0,)): u=np.array([math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))]); A.append((cn,el,az,arm_state(cn,th,F0*u,p)))
    t2,t8=AD['torso_loads_kN']['M2'],1820.      # package C also covers poses between the cut points: every set is raised so that its largest pin force equals C's (1 481 kN at M2, 1 820 at 180 kN)
    cs=t2['shoulder_pin'][0]+(F0-141.4)/38.6*(t8-t2['shoulder_pin'][0]); k=max(1.,cs/max(max(np.hypot(*a[3]['L']),np.hypot(*a[3]['R'])) for a in A)); print(f'   load sets raised by {k:.3f} to meet package C: {cs:.0f} kN a side')
    for a in A: a[3].update({q:a[3][q]*k for q in ('L','R','y','lift')})
    return A
def solve():
    t0=time.time(); P_,na,ph_=arches(plates()); print(f'slew ring studs under a plate: {na} of 52 at the best hole angle {ph_:.2f} deg; arches 90 x 90 mm cut there'); m=fe.Model(P_,SZ); print(f'{len(m.E)} elements, {len(m.used)} nodes, shell mass {m.mass:.0f} kg',round(time.time()-t0),'s',flush=True); e=np.eye(3)*1e5; own=6800*9.81
    def exact(ns,f,p0,F,M): q=m.X[ns]-np.array(p0,float); dF=np.array(F,float)-f.sum(0); dM=np.array(M,float)-np.cross(q,f).sum(0); return ns,f+m.spread(ns,p0,dF,dM)[1]
    rb=m.on('base plate, ring seat'); ph=np.arctan2(m.X[rb,1],m.X[rb,0]-AX)
    def ring(F,M): w=np.ones(len(rb))/len(rb); f=np.stack([F[0]*w-M[2]*w/990*np.sin(ph),F[1]*w+M[2]*w/990*np.cos(ph),F[2]*w+(M[0]*np.sin(ph)-M[1]*np.cos(ph))*2*w/990],1); return [exact(rb,f,(AX,0,2135.),F,M)]
    for k in range(6): F=[0]*3; M=[0]*3; (F if k<3 else M)[k%3]=1e5 if k<3 else 1e8; m.step(f'ring {k}',ring(F,M))
    px,pz=T['pin'][0]*MM,T['pin'][1]*MM
    for s,n in ((1,'L'),(-1,'R')):
        ns=m.on('shoulder cheek',(0,3000,*sorted((s*100,s*500)),2800,3200),fn=lambda x: abs(np.hypot(x[:,0]-px,x[:,2]-pz)-80)<3); c=(px,s*310.,pz); m.step(f'shoulder {n} x',[m.spread(ns,c,e[0])]); m.step(f'shoulder {n} z',[m.spread(ns,c,e[2])]); m.step(f'shoulder {n} y',[m.spread(ns,c,e[1])])
        lx,lz,ly=T['lift'][:3]; ns=m.on('lift lug plate',(0,3000,*sorted((s*300,s*600)),2000,2600),fn=lambda x: abs(np.hypot(x[:,0]-lx*MM,x[:,2]-lz*MM)-50)<3); c=(lx*MM,s*ly*MM,lz*MM); m.step(f'lift {n} x',[m.spread(ns,c,e[0])]); m.step(f'lift {n} z',[m.spread(ns,c,e[2])])
    rk=m.on('rake post box',(1800,2400,-1360,-950,2300,2900)); [m.step(f'rake M{"xyz"[k]}',[m.spread(rk,(2100,-1150,2600),(0,0,0),e[k]*1e3)]) for k in range(3)]; m.step('rake z',[m.spread(rk,(2100,-1150,2600),e[2])])
    grav=(m.used,(m.nm[m.used]*own/m.mass)[:,None]*np.array([0,0,-1.])); m.step('own weight',[grav]); crk=m.on('crank tube',(0,2000,-300,300,SCZ*MM-50,SCZ*MM+60)); m.step('crank torque',[m.spread(crk,(AX,0,SCZ*MM),(0,0,0),(0,0,1e8))])
    # roll-over: complete balanced load sets, cab corners at package D's over-strength loads, catcher contact solved for the matching force and moment, slew ring absent
    import calc_catcher as cc; cor=lambda x,y: m.on(['cab beam pad'],(x*MM-160,x*MM+160,y*MM-150,y*MM+150,CBZ*MM-40,CBZ*MM+5)); arm=sum(i['kg'] for i in C['masses'] if i.get('slews'))-4757-2400
    foot=m.on('hook foot',fn=lambda x: np.hypot(x[:,0]-AX,x[:,1])>740); flg=m.on(['base plate, hook zone','base plate, middle'],fn=lambda x: abs(np.hypot(x[:,0]-AX,x[:,1])-790)<15); wal=m.on('hook ring',(-1e4,1e4,-1e4,1e4,2150,2270))
    cy=np.mean(CBY); cx=np.mean(CBX)
    for n,d in (('roll-over to +y (left)',(0,1)),('roll-over to -y (right)',(0,-1)),('roll-over to +x',(1,0)),('roll-over to -x',(-1,0)),('vertical 1 500 kN',(0,0))):
        L=[grav]
        for x in CBX:
            for y in CBY:
                f=np.array([*(np.array(d)*SHEAR*1e3),0.]); 
                if d[1]: f[2]=-d[1]*np.sign(y-cy)*PULL*1e3
                elif d[0]: f[2]=-d[0]*np.sign(x-cx)*PULL*1e3*1.2/(CBX[1]-CBX[0])
                else: f[2]=-1500e3/4
                f[2]-=2507*9.81/4; L.append(m.spread(cor(x,y),(x*MM,y*MM,CBZ*MM),f))
        sh=m.on('shoulder cheek',(0,3000,-500,500,2900,3200)); L.append(m.spread(sh,(3500.,0.,4000.),(0,0,-arm*9.81))); V=np.zeros((len(m.X),3)); [np.add.at(V,a,b) for a,b in L]; zc=cc.zc_*MM; F=V.sum(0); M=np.cross(m.X-np.array([AX,0,zc]),V).sum(0); Mh=math.hypot(M[0],M[1]); az=math.atan2(-M[0],M[1]); p,_=cc.contact(F[2],math.hypot(F[0],F[1]),Mh/1e3)
        az_=math.degrees(az); th=np.degrees(cc.TH); nS=cc.NS
        def pat(ns,v,radial): x=m.X[ns]; phi=np.degrees(np.arctan2(x[:,1],x[:,0]-AX)); q=abs((phi-az_+180)%360-180); j=np.minimum((q/(180/nS)).astype(int),nS-1); cnt=np.maximum(np.bincount(j,minlength=nS),1); w=2*v[j]/cnt[j]; return np.stack([-w*np.cos(np.radians(phi)),-w*np.sin(np.radians(phi)),0*w],1) if radial else np.stack([0*w,0*w,w],1)
        up,dn,sd=p[:nS],p[nS:2*nS],p[2*nS:]; L+=[(foot,pat(foot,-up,False)),(flg,pat(flg,dn,False)),(wal,pat(wal,sd,True))]; V=np.zeros((len(m.X),3)); [np.add.at(V,a,b) for a,b in L]; r=np.r_[V.sum(0),np.cross(m.X-np.array([AX,0,zc]),V).sum(0)]; print(n,'cab',np.round(F/1e3),'kN; moment',np.round(M/1e6),'kNm; left over before top-up',np.round(r[:3]/1e3),np.round(r[3:]/1e6),flush=True); hk=m.on('hook ring'); L.append(m.spread(hk,(AX,0,zc),-r[:3],-r[3:])); m.step(n,L)
    m.run(f'torso{SZ:.0f}'); np.savez_compressed(fe.SCR/f'torso{SZ:.0f}.npz',S=m.S,U=m.U,names=m.sname,cen=m.cen,pl=m.pl,A=m.A,pn=np.array(m.names),t=m.t,res=np.array([m.resultant(k,(AX,0,2135.)) for k in range(len(m.steps))]),X=m.X); print('solved',len(m.steps),'steps in',round(time.time()-t0),'s',flush=True)
def report():
    z=np.load(fe.SCR/f'torso{SZ:.0f}.npz'); S=z['S']; nm=[str(q) for q in z['names']]; ix={n:k for k,n in enumerate(nm)}; pn=z['pn'][z['pl']]; res=z['res']; cen=z['cen']; grp=sorted(set(map(str,pn))); fyb=lambda g: 860. if g.startswith('cab beam') else 650.
    def combo(c):      # c: {unit: factor}; the slew ring supplies the exact opposite of the sum
        v=np.zeros(len(nm)); 
        for k,f in c.items(): v[ix[k]]+=f
        r=v@res; 
        for k in range(6): v[ix[f'ring {k}']]-=r[k]/(1e5 if k<3 else 1e8)
        return v,r
    def peaks(v): s=np.tensordot(v,S,1); q=vm(s); mid=q[:,:,1].max(1); face=q[:,:,[0,2]].max((1,2)); return mid,face
    def worst(cs,lab,lim,lf):
        best={g:(0,0,None,None) for g in grp}
        for n,v in cs:
            mid,face=peaks(v)
            for g in grp:
                e=np.nonzero(pn==g)[0]; i=e[np.argmax(face[e])]; m_=mid[e].max(); b=best[g]
                if face[i]>b[1]: best[g]=(max(m_,b[0]),face[i],n,cen[i])
                elif m_>b[0]: best[g]=(m_,*b[1:])
        for g in sorted(grp,key=lambda g:-best[g][1]):
            b=best[g]; say(f'{lab}: {g}, mid-plane',b[0],lim(g)); say(f'{lab}: {g}, plate face, peak',b[1],lf(g)); print(f'      at {np.round(b[3]).astype(int).tolist()} in {b[2]}')
        return best
    w0={'own weight':1.}; cabw=2507*9.81e-3
    def armset(F0):
        A=arm_cases(F0); K_=np.array([[*a[3]['L'],*a[3]['R'],a[3]['y'],*a[3]['lift']] for a in A]); pick=set(); D=np.random.default_rng(0).normal(size=(400,7)); pick|=set((D/abs(K_).max(0)@K_.T).argmax(1).tolist()); pick|=set(abs(K_).argmax(0).tolist()); mag=lambda a: max(np.hypot(*a['L']),np.hypot(*a['R'])); print(f'\n== tool force {F0} kN, {len(A)} pose and direction cases, {len(pick)} extreme ones solved: shoulder pin up to {max(mag(a[3]) for a in A):.0f} kN a side, lift base {max(np.hypot(*a[3]["lift"]) for a in A):.0f} each, sideways {max(abs(a[3]["y"]) for a in A):.0f}')
        o=[]; rr=[]
        for i in sorted(pick):
            cn,el,az,a=A[i]
            for sr in (1,-1):
                c=dict(w0); c.update({'shoulder L x':a['L'][0]/100,'shoulder L z':a['L'][1]/100,'shoulder R x':a['R'][0]/100,'shoulder R z':a['R'][1]/100,'lift L x':a['lift'][0]/100,'lift L z':a['lift'][1]/100,'lift R x':a['lift'][0]/100,'lift R z':a['lift'][1]/100}); c['shoulder L y']=c['shoulder R y']=a['y']/200      # sideways: one cheek of each fork, shimmed to share
                c['rake z']=-2658*9.81e-5; v,r=combo(c); o.append((f'{cn}, elevation {el}, azimuth {az}',v)); rr.append(r)
                if sr==1: break
        rr=np.array(rr); print('   ring sees, per case extremes: axial',np.round([rr[:,2].min()/1e3,rr[:,2].max()/1e3]),'kN, radial',round(np.hypot(rr[:,0],rr[:,1]).max()/1e3),'kN, tilting',round(np.hypot(rr[:,3],rr[:,4]).max()/1e6),'kNm, slewing',round(abs(rr[:,5]).max()/1e6),'kNm'); return o,rr
    o,_=armset(LD['M2_LC2']['tool_force_resultant_incl_1.25']); worst(o,'M2',lambda g:180.,lambda g:180.)
    o,rr=armset(200.); worst(o,'200 kN once',lambda g:fyb(g)/1.21,lambda g:fyb(g)/1.21); R['200 kN ring loads']=[float(np.hypot(rr[:,3],rr[:,4]).max()/1e6),float(np.hypot(rr[:,0],rr[:,1]).max()/1e3),float(abs(rr[:,5]).max()/1e6),float(rr[:,2].min()/1e3),float(rr[:,2].max()/1e3)]
    o=[combo({**w0,f'rake M{q}':3.12*s,'rake z':-2658*9.81e-5})[0] for q in 'xyz' for s in (1,-1)]; worst([(f'rake post 312 kNm {i}',v) for i,v in enumerate(o)],'rake post',lambda g:180.,lambda g:180.)
    for n in [q for q in nm if q.startswith(('roll-over','vertical'))]:      # lengthways the cab frame itself gives way at 809 kN (package D); the unit run is at the sideways figure
        lw=n.endswith('x'); v=np.zeros(len(nm)); v[ix[n]]=809/FL if lw else 1.; worst([(n,v)],n+f', cab at {809 if lw else FL:.0f} kN x 1.2' if n.startswith('roll') else n,lambda g:fyb(g),lambda g:fyb(g))
    pl_=lambda a,b,t: a*b*t*7850; ma={}
    for g in grp: ma[g]=float((z['A'][pn==g]*z['t'][z['pl']][pn==g]).sum()*7.85e-6)      # shell model plates
    ma.update({'cab mount pads, 45 mm':4*pl_(.28,.28,.045),'raised seat for the slew ring, included in the plate':0.,'deck and edge beam beside the cab, z 2.95':2*pl_(1.45,.20,.008)+pl_(1.45,1.35,.005)*.5,'side beam, right':pl_(2.6,.9,.012)*.55*2,'slew crank arms and lugs':2*pl_(1.50,.40,.025)*.70+20,'two slew stop lugs with bushes':2*pl_(.18,.18,.13)+6,'shoulder and lift bushes, lock plates':45.,'decking, brackets, covers':240.,'lifting eyes':60.}); ma={k:v for k,v in ma.items() if v}; ma['weld metal 2 %']=.02*sum(ma.values()); print('\n torso mass, kg:',{k:round(v) for k,v in ma.items()},'total',round(sum(ma.values()))); R['mass']=ma; R['torso frame mass']=(sum(ma.values()),None,'kg','')
    json.dump(R,open(H/'results_torso.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if isinstance(v,tuple) and v[3]=='FAIL'])
if __name__=='__main__':
    if 'solve' in argv: solve()
    report()
