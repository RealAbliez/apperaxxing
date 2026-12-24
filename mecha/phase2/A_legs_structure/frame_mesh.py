"""Hip frame as a half shell model (y >= 0), run once symmetric and once antisymmetric, for unit loads. About 20 min on two threads; unit results go to the scratch folder and calc_frame_fe.py combines them.
Run: python frame_mesh.py [mesh mm]. The leg bays (brackets, ribs, gussets, yaw cylinder anchors, web insert) are built from package G's own dimensions, simplified, so that loads enter at the right place; G judges them."""
import sys,time,importlib.util; from legforce import *; from design import *; import fe; from fe import np
MM=1e3; SZ=float(sys.argv[1]) if len(sys.argv)>1 else 80.; ST4=[l['foot'][0] for l in C['legs'][:4]]; ZT,ZB_=FZT*MM-FTD*500,FZB*MM+FTBW*500; YW=(FW-FTW_)/2*MM; AX=C['slew']['axis'][0]*MM; X0,X1=FX[0]*MM,FX[1]*MM; RS=873.
_g=importlib.util.spec_from_file_location('designG',H.parent/'G_leg_structure/design.py'); G_=importlib.util.module_from_spec(_g); sys.path.append(str(H.parent/'G_leg_structure')); _g.loader.exec_module(G_); GB=G_.BY; HZ=Hh*MM; ZU,ZL=[tuple(HZ+q*GB[k]*MM for k in ('zd','zi')) for q in (1,-1)]      # package G's bay; upper and lower bracket plate levels: outer, inner
def plates():
    P=[]; add=lambda n,t,pts,**k: P.append(dict(name=n,t=t*MM,pts=pts,**k)); R=lambda x0,x1,y0,y1,z: [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; V=lambda x0,x1,y,z0,z1: [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]
    SS=GB['strip']*MM; sts=[(max(X0,s*MM-SS),min(X1,s*MM+SS)) for s in ST4]; dk=[(AX-1100,AX+1100)]      # deck 14 mm thick right round the slew ring
    xs=sorted({X0,X1}|{v for a in sts+dk for v in a}); big=[(AX,0.,ZT,980.,(0,0,1))]
    for a,b in zip(xs,xs[1:]):
        th=any(a>=p-1 and b<=q+1 for p,q in sts); rk=any(a>=p-1 and b<=q+1 for p,q in dk); tk=th or rk; near=b>AX-990 and a<AX+990
        add('deck strip' if tk else 'top deck',STR if rk else STT if tk else FTD,R(a,b,0,YW,ZT),holes=big if near else []); add('bottom strip' if th else 'bottom deck',STT if th else FTBW,R(a,b,0,YW,ZB_))
    half=[[(AX-1100,-1100,ZT),(AX+1100,-1100,ZT),(AX+1100,0,ZT),(AX-1100,0,ZT)]]; zp=(CAT['zs']-CAT['ts']/2)*MM; bi=CAT['bi']*MM; hz=lambda z: [[(q[0],q[1],z) for q in half[0]]]
    P.append(dict(name='seat ring',t=50.,ring=(AX,0.,ZT,980.,RS),cuts=half)); P.append(dict(name='catcher ring plate',t=CAT['ts']*MM,ring=(AX,0.,zp,RS,bi),cuts=hz(zp))); P.append(dict(name='deck inside the ring',t=STR*MM,ring=(AX,0.,zp,bi,285.),cuts=hz(zp))); behind=(AX-1000,AX+1000,-1000,0,1000,3000)      # the frame ring forging is one piece: seat at r 0.866-0.98, 45 mm plate for the lip ring one step lower
    P.append(dict(name='seat step',t=100.,cyl=(AX,0.,zp,ZT,RS),boxcuts=[behind]))
    P.append(dict(name='ring drum',t=DRUM[2]*MM,cyl=(AX,0.,DRUM[1]*MM,ZT,DRUM[0]*MM),boxcuts=[behind,(AX-1000,AX,350,800,1800,DWZ*MM)])); rw=(CAT['rl']+CAT['ro'])/2*MM; zl=(CAT['l0']+CAT['l1'])/2*MM
    P.append(dict(name='catcher wall',t=60.,cyl=(AX,0.,zp,zl,rw),boxcuts=[behind])); P.append(dict(name='catcher lip',t=(CAT['l1']-CAT['l0'])*MM,ring=(AX,0.,zl,rw,CAT['ri']*MM),cuts=[[(q[0],q[1],zl) for q in half[0]]]))
    for a,b in zip(xs,xs[1:]):
        st=[v*MM for v in ST4 if a>=v*MM-SS-1 and b<=v*MM+SS+1]; sc,sr=GB['slotc']*MM,GB['slotr']*MM; wn='bay web' if st else 'side web'; near_=[v*MM for v in ST4 if v*MM+sc+sr>a and v*MM-sc-sr<b]; rk=any(a>=p-1 and b<=q+1 for p,q in dk); add(wn,GB['web'] if st else FTWR if rk else FTW_,V(a,b,YW,ZB_,ZT),holes=[(v+q*sc,YW,HZ,sr,(0,1,0)) for v in near_ for q in (1,-1) if v+q*sc+sr<X1],cuts=[V(v+sc-sr,X1-30,YW,HZ-sr,HZ+sr) for v in near_ if v+sc+sr>X1])
    W=lambda x_,y0,y1,z0,z1: [(x_,y0,z0),(x_,y1,z0),(x_,y1,z1),(x_,y0,z1)]
    for x in BHX:
        if any(abs(abs(x-v)-GB['blk2_x'])<.02 and abs(v-1.33)>.1 for v in ST4): continue      # these are package G's outer bulkheads
        x_=x*MM; ring_=abs(x_-AX)<RS; o=BHC if ring_ else BHO; c=[] if x==FX[0] else [W(x_,*[q*MM for q in FEW])] if x==FX[1] else [[(x_,-10,o[1]*MM),(x_,(o[0]-BHF)*MM,o[1]*MM),(x_,o[0]*MM,(o[1]+BHF)*MM),(x_,o[0]*MM,(o[2]-BHF)*MM),(x_,(o[0]-BHF)*MM,o[2]*MM),(x_,-10,o[2]*MM)]]      # corners taken off (70 mm radius in the drawing)
        if ring_: c+=[W(x_,-10,math.sqrt(RS**2-(x_-AX)**2),zp,ZT+10)]
        if x==.15: c+=[W(x_,*[q*MM for q in SCW])]
        add(f'bulkhead {x:.2f}',FBE if x==FX[1] else BHR if ring_ else BHT,W(x_,0,YW,ZB_,ZT),cuts=c)
    for x in GUX: add('ring gusset',GUT,W(x*MM,GUY*MM,YW,ZB_,ZT))
    add('bottom frame',BTF[2],W(BTF[0]*MM,0,YW,ZB_,ZB_+BTF[1]*MM))
    h=STFH*MM
    for y in STFY:
        if y<0: continue
        t=.008/2 if y==0 else .008; yy=y*MM; c=math.sqrt((DRUM[0]*MM)**2-yy**2); g=[(X0,AX-c),(AX+c,X1)]
        for a,b in g: add('stiffener',t,V(a,b,yy,ZT-h,ZT),boxcuts=[(AX-1000,AX+1000,-1,1000,DRUM[1]*MM-1,ZT-h+0.)] )
        add('stiffener',t,V(X0,X1,yy,ZB_,ZB_+h))
    Q=[]      # thick zones and rings first: where two plates share a surface the first one named gives the thickness
    for i,s in enumerate(ST4): bay(i,s*MM,P,Q,W)
    return Q+P
def clip(pts,ax,lim,keep_low):
    """cut a flat polygon at a coordinate plane"""
    o=[]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        ia,ib=[(q[ax]<=lim+1e-6) if keep_low else (q[ax]>=lim-1e-6) for q in (a,b)]
        if ia: o.append(a)
        if ia!=ib: t=(lim-a[ax])/(b[ax]-a[ax]); o.append(tuple(a[k]+t*(b[k]-a[k]) for k in range(3)))
    return [q for k,q in enumerate(o) if max(abs(q[j]-o[k-1][j]) for j in range(3))>1e-6]
def bay(i,s_,P,Q,W):
    """package G's bay at one leg station, taken from its plate list. Different here: my side webs, decks and end plates; the forward web hole of L1 is cut by the end plate; at station 2 the two bulkheads stop under the slew crank and my bulkheads 0.15 and 1.85 replace the outer pair"""
    wr,we,cy=GB['wr']*MM,GB['we']*MM,GB['yaw']*MM; ph=np.linspace(0,PI,9); L2=abs(s_-1330)<100; T=lambda q:(q[0]+s_,q[1],q[2]+HZ); big=[(AX,0.,ZT,980.,(0,0,1))]; cl=lambda q: clip(clip(clip(clip(q,1,YW,True),1,0.,False),0,X1,True),0,X0,False)
    for p in G_.bay_plates('L2' if L2 else 'std'):
        n=p['name']; pts=[T(q) for q in p.get('pts',[])]; zs=[([T(q) for q in z],t) for z,t in p.get('zones',[])]; up='upper' in n
        if n.endswith('deck'):
            for z,t in zs[:0:-1]: z=cl(z); Q.append(dict(name='bay deck zone',t=t,pts=z,holes=big if up and L2 else []))
        elif n=='side web':
            for (x,y,z,*_),rh in p['holes']:
                if s_+x+rh>X1: continue
                Q.append(dict(name='bay web ring',t=p['rings'][0][2],ringy=(s_+x,YW,HZ,p['rings'][0][1],rh)))
            z,t=zs[0]; P.append(dict(name='bay web edge',t=t,pts=clip(clip(cl(z),2,ZB_,False),2,ZT,True),holes=[(s_+q*GB['slotc']*MM,YW,HZ,GB['slotr']*MM,(0,1,0)) for q in (1,-1) if s_+q*GB['slotc']*MM+GB['slotr']*MM<X1],cuts=[[(s_+(GB['slotc']-GB['slotr'])*MM,YW,HZ-GB['slotr']*MM),(X1-30,YW,HZ-GB['slotr']*MM),(X1-30,YW,HZ+GB['slotr']*MM),(s_+(GB['slotc']-GB['slotr'])*MM,YW,HZ+GB['slotr']*MM)] for q in (1,) if s_+GB['slotc']*MM+GB['slotr']*MM>X1]))
        elif n.startswith('bracket') and 'rib' not in n:
            nm='upper' if up else 'lower'; z=pts[0][2]
            for c,ro,t in p['rings']: Q.append(dict(name=f'bracket {nm} {i}',t=t,ring=(s_,cy,z,ro,GB['eye']*MM)))
            P.append(dict(name=f'bracket {nm} {i}',t=p['t'],pts=[(min(q[0] for q in pts[:2]),YW,z),(max(q[0] for q in pts[:2]),YW,z)]+[(s_+we*math.cos(a),cy+we*math.sin(a),z) for a in ph],holes=[(s_,cy,z,GB['eye']*MM,(0,0,1))]))
        elif n.startswith('bracket rib'): P.append(dict(name=f'bracket rib {i}',t=p['t'],pts=pts))
        elif n.startswith('continuation'): P.append(dict(name=f'continuation {i}',t=p['t'],pts=pts))
        elif 'bulkhead' in n:
            x=pts[0][0]; out=n.startswith('outer')
            if out and (L2 or min(abs(x/MM-b) for b in BHX)>.02): continue
            pts=clip(clip(cl(pts),2,ZB_,False),2,ZT,True); cu=[[T(q) for q in c] for c in p['cuts']]; nm=f'bulkhead {x/MM:.2f}' if out else f'bay bulkhead {i}'
            if L2: cu+=[W(x,-10,820.,1780.,2300.),W(x,-10,math.sqrt(905.**2-(x-AX)**2),1950.,2300.)]
            for z,t in zs: Q.append(dict(name=nm+(' rim' if out else ''),t=t,pts=clip(clip(cl(z),2,ZB_,False),2,ZT,True),cuts=cu))
            P.append(dict(name=nm,t=p['t'],pts=pts,cuts=cu))
        elif n.startswith('yaw tray'):
            c2=GB['blk2_x']*MM; e=lambda x: (X1 if s_>4000 else 1850. if L2 else s_+c2) if x>s_+c2-1 else (X0 if s_<-4900 else s_-c2) if x<s_-c2+1 else x; pts=[(e(q[0]),q[1],q[2]) for q in pts]; ho=[(s_+h[0][0],h[0][1],HZ+h[0][2],h[1],(0,0,1)) for h in p['holes']]
            for (x,y,z),ro,t in p['rings']: Q.append(dict(name=f'yaw tray {i}',t=t,ring=(s_+x,y,HZ+z,ro,45.)))
            P.append(dict(name=f'yaw tray {i}',t=p['t'],pts=pts,holes=ho))
def nodes_eq(m):
    """where equipment stands: top edges of web, bulkheads and deck stiffeners; ballast: bottom deck at its bolts"""
    return m.on(['side web','bulkhead.*','stiffener'],(X0,X1,0,YW,ZT-1,ZT+1)),m.on('bottom.*')
def build():
    m=fe.Model(plates(),SZ,refine=[((AX-1050,AX+1050,-10,1100,1850,2300),SZ*.7)]+[((x*MM-5,x*MM+5,(BHC if abs(x*MM-AX)<RS else BHO)[0]*MM-150,(BHC if abs(x*MM-AX)<RS else BHO)[0]*MM+100,1400,2000),SZ*.4) for x in BHX[1:-1]]); eq,bot=nodes_eq(m); KMF=C['max_mass_kg']/sum(i['kg'] for i in C['masses']); items=[]
    POWER=('engine','cooling','pumps','fuel','hydraulic oil','central valves'); pk=7100/sum(i['kg'] for i in C['masses'] if i['name'].startswith(POWER))      # CR-B21: package B's power equipment at its 7 100 kg ceiling (D-30)
    for i in C['masses']:
        n=i['name']
        if i.get('slews') or n.startswith(('leg','hip frame')): continue
        items.append((n,i['kg']*(pk if n.startswith(POWER) else KMF),np.array(i['pos'],float)*MM))
    own=sum(i['kg'] for i in C['masses'] if i['name']=='hip frame')*KMF
    def field(a):
        """nodal forces of the frame and everything on it (half) under the acceleration field a(x) in m/s2"""
        L=[(m.used,(m.nm[m.used]*own/2/m.mass)[:,None]*np.array([a(x) for x in m.X[m.used]]))]
        for n,kg,p in items:
            hw=.45 if not n.startswith('slew') else .9; ns=bot if n.startswith('ballast') else eq; x=m.X[ns]; hw_=1100. if n.startswith('ballast') else hw*MM+100; ns=ns[abs(x[:,0]-p[0])<hw_]; f=kg*a(p); q=p.copy(); L.append(m_side(m,ns,q,f/2))
        return L
    return m,items,own,field
def m_side(m,ns,p,F):
    """half of a load that sits on the centre plane: the half model carries F/2 at the mirrored couple; sideways moments are left to the antisymmetric run"""
    c=m.X[ns].mean(0); q=np.array(p,float); q[1]=c[1]; return m.spread(ns,q,F)
def bracket_nodes(m,i,nm): s_=ST4[i]*MM; return m.on(f'bracket {nm} {i}',fn=lambda x: abs(np.hypot(x[:,0]-s_,x[:,1]-GB['yaw']*MM)-GB['eye']*MM)<4.)
def units(m,field,sym):
    m.steps,m.sname=[],[]; e=np.eye(3)*1e5
    for i in range(4):
        u,l=bracket_nodes(m,i,'upper'),bracket_nodes(m,i,'lower'); cu,cl=(ST4[i]*MM,1450.,(ZU[0]+ZU[1])/2),(ST4[i]*MM,1450.,(ZL[0]+ZL[1])/2)
        for k in range(3): m.step(f'L{i} upper {"xyz"[k]}',[m.spread(u,cu,e[k])])
        for k in range(2): m.step(f'L{i} lower {"xyz"[k]}',[m.spread(l,cl,e[k])])
        an=[m.on(f'yaw tray {i}',fn=lambda x: abs(np.hypot(x[:,0]-ST4[i]*MM-q*GB['anc_x']*MM,x[:,1]-GB['anc_y']*MM)-45)<3) for q in (1,-1)]; Fy=1e8/(2*GB['anc_x']*MM); m.step(f'L{i} Mz',[m.spread(n_,(ST4[i]*MM+q*GB['anc_x']*MM,GB['anc_y']*MM,HZ),(0,q*Fy,0)) for n_,q in zip(an,(1,-1))])      # yaw cylinders push and pull on their anchors
    g=lambda k: (lambda x: np.array([float(j==k) for j in range(3)])*9.81)
    al=lambda k: (lambda x: np.cross(np.eye(3)[k],(np.asarray(x)/MM-[0,0,1.7])))
    rb=m.on('seat ring',fn=lambda x: abs(np.hypot(x[:,0]-AX,x[:,1])-905)<45); ph=np.arctan2(m.X[rb,1],m.X[rb,0]-AX); w=np.where(abs(m.X[rb,1])<1,.5,1.); w/=2*w.sum()      # ring bolt circle; w: share of the whole circle
    def ring(F,M):      # N, N mm about the ring centre at z 2135: vertical 4M/(pi D^2) pattern
        fz=F[2]*w+(M[0]*np.sin(ph)-M[1]*np.cos(ph))*2*w/905.; ft=F[:2]; f=np.stack([ft[0]*w-M[2]*w/905*np.sin(ph),ft[1]*w+M[2]*w/905*np.cos(ph),fz],1); return [exact(rb,f,(AX,0,2135.),np.array(F)/2,np.array(M)/2)]
    def exact(ns,f,p0,F,M):      # node spacing is uneven, so the pattern is topped up to the exact half resultant: only the parts that survive mirroring count
        q=m.X[ns]-np.array(p0,float); dF=np.array(F,float)-f.sum(0); dM=np.array(M,float)-np.cross(q,f).sum(0); kF,kM=(np.array([1,0,1]),np.array([0,1,0])) if sym else (np.array([0,1,0]),np.array([1,0,1])); return ns,f+m.spread(ns,p0,dF*kF,dM*kM)[1]
    lip=m.on('catcher lip'); lr=np.hypot(m.X[lip,0]-AX,m.X[lip,1]); lip=lip[abs(lr-(CAT['ri']+CAT['rf'])/2*MM)<24]; lp=np.degrees(np.arctan2(m.X[lip,1],m.X[lip,0]-AX)); CT=json.load(open(H/'results_catcher.json'))['cases']; k_=next(iter(CT)); D=CT[k_]; n=len(D['theta']); th=np.degrees(D['theta']); up,dn,sd=[np.array(D[q]) for q in ('up','down','side')]
    def pat(az):      # contact forces on the lip per degree for a push toward azimuth az, at azimuth phi
        def f(phi): q=abs((phi-az+180)%360-180); j=np.minimum((q/(180/n)).astype(int),n-1); d=180/n; return np.stack([sd[j]/d*np.cos(np.radians(phi)),sd[j]/d*np.sin(np.radians(phi)),(up[j]-dn[j])/d],1)
        return f
    zlip=m.X[lip,2].mean(); rcc=json.load(open(H/'results_catcher.json'))['rc']*MM; ws=np.where(abs(m.X[lip,1])<1,.5,1.); ws=ws/ws.sum()*180
    def lipload(az,sg): a=pat(az)(lp); b=pat(az)(-lp)*np.array([1,-1,1]); f=ws[:,None]*(a+sg*b)/2; T=np.radians(np.r_[th,-th]); q=np.stack([np.cos(T+np.radians(az)),np.sin(T+np.radians(az)),0*T],1); v=np.stack([np.r_[sd,sd]*q[:,0],np.r_[sd,sd]*q[:,1],np.r_[up-dn,up-dn]],1); return [exact(lip,f,(AX,0,zlip),v.sum(0)/2,np.cross(q*rcc,v).sum(0)/2)]
    if sym:
        m.step('ring Fx',ring((1e5,0,0),(0,0,0))); m.step('ring Fz',ring((0,0,1e5),(0,0,0))); m.step('ring My',ring((0,0,0),(0,1e8,0))); m.step('g x',field(g(0))); m.step('g z',field(g(2))); m.step('alpha y',field(al(1)))
        ey=lambda x: m.on(['side web','bulkhead.*'],(x*MM-160,x*MM+160,900,YW,ZT-300,ZT)); m.step('eye front',[m.spread(ey(3.4),(LFE[0]*MM,LFE[1]*MM,ZT),(0,0,1e5))]); m.step('eye rear',[m.spread(ey(-3.4),(-LFE[0]*MM,LFE[1]*MM,ZT),(0,0,1e5))])
        m.step('catch along x',lipload(0.,1)); m.step('catch along y, even part',lipload(90.,1))
    else:
        m.step('ring Fy',ring((0,1e5,0),(0,0,0))); m.step('ring Mx',ring((0,0,0),(1e8,0,0))); m.step('ring Mz',ring((0,0,0),(0,0,1e8))); m.step('g y',field(g(1))); m.step('alpha x',field(al(0))); m.step('alpha z',field(al(2))); m.step('catch along y, odd part',lipload(90.,-1))
def mounts(m):
    """feet of package D's outer roll frame on the deck edge: each foot is taken by a bracket on 500 x 450 mm of the side web and the bulkhead behind it"""
    e=np.eye(3)*1e5
    for x in RFX:
        ns=m.on(['side web','bay web','bay web edge','bulkhead.*'],(x*MM-250,x*MM+250,YW-250,YW,ZT-450,ZT))
        for k in range(3): m.step(f'foot {x} {"xyz"[k]}',[m.spread(ns,(x*MM,RFY*MM,ZT),e[k])])
def bc(m,sym):
    x=m.X[m.used]; p=m.used[abs(x[:,1])<.5]; X=m.X[p]; dof=(2,4,6) if sym else (1,3,5); B=[(n,d) for n in p for d in dof]; lo=X[:,2]<ZB_+1; a=p[lo][np.argmin(X[lo,0])]; b=p[lo][np.argmax(X[lo,0])]; hi=X[:,2]>ZT-1; c=p[hi][np.argmin(X[hi,0])]
    return B+([(a,1),(a,3),(b,3)] if sym else [(a,2),(b,2),(c,2)])
if __name__=='__main__':
    t0=time.time(); m,items,own,field=build(); print(f'{len(m.E)} elements ({m.ele.mean()*100:.0f} % quads), {len(m.used)} nodes, half shell mass {m.mass:.0f} kg (own weight is scaled to {own/2:.0f}); equipment', [(n[:18],round(k)) for n,k,_ in items],flush=True)
    for sym in (True,False):
        units(m,field,sym); mounts(m); m.run(f'frame{SZ:.0f}{"S" if sym else "A"}',bc(m,sym)); res=np.array([m.resultant(k) for k in range(len(m.steps))]); np.savez_compressed(fe.SCR/f'frame{SZ:.0f}{"S" if sym else "A"}.npz',S=m.S,U=m.U.astype(np.float32),names=m.sname,res=res,cen=m.cen,pl=m.pl,A=m.A,ele=m.ele,X=m.X,E=np.array([np.resize(c,8) for c in m.E]),pn=np.array(m.names),t=m.t,items=np.array([[k,*p] for _,k,p in items]),own=own); print('sym' if sym else 'anti',len(m.steps),'steps',round(time.time()-t0),'s',flush=True)
