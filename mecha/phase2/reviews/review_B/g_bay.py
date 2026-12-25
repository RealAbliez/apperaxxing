"""Review B, recheck 1: package G's bay for L3/L4, own shell model, 2.7 m of the spine, left half with mirror and anti-mirror runs. X along, Y outboard left, Z up from the hip pin.
Rear end held, front end loaded with own section forces. Run: python g_bay.py size local"""
import sys,time; from g_fe import *; import g_loads as L, g_body as Bd; from g_coxa import yawf; from g_tibia import report
G=json.load(open(H/'g_plates.json')); B=G['BY']; U=1e5; ZK=.36; YA,YW,ZD,ZI=1450.,1e3*B['yw'],1e3*B['zd'],1e3*B['zi']; LL=1350.; AX,AY,TZ=295.,350.,65.
SPOTS=[((s*389,1110,z),90) for s in(1,-1) for z in(-ZD,ZD)]+[((-582,860,z),90) for z in(-ZD,ZD)]+[((-318,1045,z),90) for z in(249,-249)]+[((s*365,420,65),60) for s in(1,-1)]+[((s*100,1045,z),90) for s in(1,-1) for z in(306,-306)]+[((s*462,276,z),45) for s in(1,-1) for z in(100,-100)]+[((s*338,1050,z),45) for s in(1,-1) for z in(306,-306)]
def build(h,loc,far=120.):
    """left half only, solved once mirror-symmetric and once antisymmetric about the middle plane; combined to 24 unit cases: left leg 9, right leg 9, section forces 6"""
    P=[]
    for p in G['bay']: P.append({k:p[k] for k in('name','t','pts','holes','disks','rings','cuts','zones') if k in p})
    m=Sh(P,far,[((0,1000,0),520,h)]+[(c,r,loc) for c,r in SPOTS]); X=m.X; R=[]; ry=1e3*(B['yaw']-math.sqrt(B['eye']**2-B['rib_x']**2))
    for s in(1,-1):
        a=[m.ring((0,YA,s*z),1e3*B['eye']) for z in(ZD,ZI)]; e=np.where((abs(X[:,1]-ry)<.5)&(abs(abs(X[:,0])-1e3*B['rib_x'])<.5)&(s*X[:,2]>ZI-1))[0]; R.append((np.unique(np.r_[a[0],a[1],e]),(0,YA,s*1e3*ZK)))
    for x in(1,-1): R.append((np.r_[m.ring((x*AX,AY,TZ),45.),m.ring((x*AX,AY,-TZ),45.)],(x*AX,AY,0)))
    R.append((np.where(abs(X[:,0]-LL)<.5)[0],(LL,0,0))); rear=np.where(abs(X[:,0]+LL)<.5)[0]; mid=np.where((abs(X[:,1])<.5)&(abs(X[:,0])<LL-1))[0]
    st=[[(0,'T',1,U)],[(0,'T',2,U)],[(1,'T',1,U)],[(1,'T',2,U)],[(0,'T',3,U)],[(2,'T',1,U)],[(2,'T',2,U)],[(3,'T',1,U)],[(3,'T',2,U)]]; o={}
    for w,fix,hold,sec in(('S',(2,4,6),[(4,'T',2,2),(4,'R',1,1),(4,'R',3,3)],[(4,'T',1,U/2),(4,'T',3,U/2),(4,'R',2,500*U)]),('A',(1,3,5),[(4,'T',1,1),(4,'T',3,3),(4,'R',2,2)],[(4,'T',2,U/2),(4,'R',1,500*U),(4,'R',3,500*U)])):
        m.run('gb'+w,R,[('N',rear,1,3)]+[('N',mid,d,d) for d in fix]+hold,st+[[q] for q in sec]); o[w]=(m.bot,m.top); print('solved',w,flush=True)
    f=np.array([1,-1,1,-1,1,1,-1,1,-1],np.float32)[:,None,None]
    for i,n in enumerate(('bot','top')): s_,a_=o['S'][i],o['A'][i]; setattr(m,n,np.concatenate([(s_[:9]+a_[:9])/2,f*(s_[:9]-a_[:9])/2,s_[[9]],a_[[9]],s_[[10]],a_[[10]],s_[[11]],a_[[11]]]))
    return m
def legload(p,psi=0.,side=1):
    """nine load factors on the frame. Leg axes to frame: r=(sin, cos) in (X,Y) for the left leg, t = -X at yaw 0"""
    F1,F2,F3=p['Fr'],p['Ft'],p['Fz']; f1,f2,e1,e2,E,_=yawf(p,psi); Rr=p['r']+.45; a=(-p['z']*F1-Rr*F3)/ZK; b=-p['z']*F2/ZK
    c,s=math.cos(psi),math.sin(psi); fy=lambda r,t:r*c-t*s; fx=lambda r,t:-(r*s+t*c)       # y outboard, x = -t0
    ny=f1*E[0][0]+f2*E[1][0]; nx=-(f1*E[0][1]+f2*E[1][1]); up,lo=((F1+a)/2,(F2+b)/2),((F1-a)/2,(F2-b)/2)
    o=[fx(*up)+nx/2,fy(*up)+ny/2,fx(*lo)+nx/2,fy(*lo)+ny/2,F3,f2*E[1][1],-f2*E[1][0],f1*E[0][1],-f1*E[0][0]]      # arm at +t is at -x: cylinder 1 on anchor -x
    return np.stack([np.broadcast_to(x,F1.shape) for x in o])*np.array([1,side,1,side,1,1,side,1,side])[:,None]/U
def body(case):
    """states of the whole machine for L3 and L4 at an 80 t machine: opposite leg and section forces, only states in which the station's own leg carries more than 0.7 of the largest load. Section moment seen from the station"""
    W=80e3*9.81; tn=math.tan(math.radians(21))+.05 if case!='W1' else .47; o=[]; top=[]
    for st in('L3','L4'):
        for a,b,sd in((st,'R'+st[1],1),('R'+st[1],st,-1)):
            for out in [(i,) for i in Bd.IDS if i!=a] if case=='W1' else [(i,j) for i in Bd.IDS for j in Bd.IDS if i<j and a not in(i,j)]:      # one foot in the air; W4: one more lost
                for off in(-.5,.5):
                    for az in np.arange(0,2*np.pi,np.pi/6):
                        S=Bd.state([i for i in Bd.IDS if i not in out],{i:off for i in Bd.IDS},az,tn,W,-.32,.2,1.3 if case=='W1' else 1.)
                        if S is None: continue
                        F,P,sec=S; xc=Bd.NOM[st][0]+1.35; f,m=sec(xc); f=f*[1,sd,1]; m=m*[sd,1,sd]; opp=np.zeros(9)
                        if b in F:
                            q=F[b]; pl=L.leg(np.clip(abs(P[b][1])-1.90,1.2,2.),1.70,q[1]*(1 if b[0]=='L' else -1),0*q[0]-q[0]*(1 if b[0]=='L' else 1),q[2]); pl['Ft']=np.array([-q[0]]); opp=legload(pl)[:,0]*np.array([1,-1,1,-1,1,1,-1,1,-1])
                        o.append(np.r_[opp,f/U,m/U]); top.append(F.get(a,np.zeros(3))[2])
    o,top=np.array(o).T,np.array(top); k=(top>.65*top.max()) if case=="W1" else (top>260e3)&(top<395e3); return o[:,k],top[k].max()
def combos(p,case,scale=1.,yaw=(-35,0,35)):
    A=np.concatenate([legload(p,math.radians(q)) for q in yaw],1); A=A[:,prune(A,150,500)]; g,_=body(case); g=g[:,prune(g,40,150)]*scale; return np.concatenate([np.r_[A,np.repeat(g[:,[j]],A.shape[1],1)] for j in range(g.shape[1])],1)
def skip(m): x,y,z=m.px.T; n=m.name.astype(str); s=np.char.startswith; return (s(n,'R ')|(y<-1))|(s(n,'bracket')&(np.hypot(x,y-YA)<1e3*B['eyer']))|(abs(x)>600)|(s(n,'yaw tray')&(np.hypot(abs(x)-AX,y-AY)<1e3*B['lugr']))
z0=lambda A:np.r_[A,np.zeros((15,A.shape[1]))]
def cases():
    al=lambda p:np.concatenate([legload(p,math.radians(q)) for q in(-35,0,35)],1); return {'W1 leg only':z0(al(L.grid(263e3,.47))),'W4 leg only':z0(al(L.W4())),'W1':combos(L.grid(263e3,.47),'W1'),'W4':combos(L.W4(),'W4'),'W4D':combos(L.grid(485e3,.384,drop=.68),'W4',1.3)}
if __name__=='__main__':
    for c in('W1','W4'): g,t=body(c); print(c,g.shape[1],'states, top foot load',round(t/1e3),'kN; section My at most',round(abs(g[-2]).max()*U/1e3),'Mz',round(abs(g[-1]).max()*U/1e3),'Mx',round(abs(g[-3]).max()*U/1e3),'kNm, Fz',round(abs(g[-4]).max()*U/1e3))
    if len(sys.argv)<3: raise SystemExit
    h,l=map(float,sys.argv[1:3]); t0=time.time(); m=build(h,l); print(h,l,len(m.X),'nodes',round(m.mass()),'kg',round(time.time()-t0),'s',flush=True); report(m,None,skip,cases(),'bay',f'{h:g}/{l:g}'); print(round(time.time()-t0),'s')
    m.save(f'gb_{h:g}_{l:g}')
