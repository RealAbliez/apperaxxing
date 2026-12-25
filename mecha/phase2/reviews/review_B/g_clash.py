"""Review B, recheck 1: own clash check, true plate thickness, poses chosen by the reviewer (edges of the joint ranges, finer yaw steps). Solids from own triangles; distance by python-fcl. m.
Assumed cylinder sizes as in A and G: barrel radius 0.6 x bore, eye radii and widths of A's design.py. Run: python g_clash.py"""
import fcl,itertools,sys; from g_fe import *; import g_loads as L
G=json.load(open(H/'g_plates.json')); C,B,T=G['CO'],G['BY'],G['TI']
def solids(PL,shift,size=70.):
    """{plate name: (V,F)}: every triangle a prism of true thickness; shift(name,t,centre,normal) moves it along its normal (which face is flush)"""
    m=Sh(PL,size); o={}
    for i in range(len(PL)):
        n=m.ax[i][3]; V,F=o.setdefault(PL[i]['name'],([],[]))
        for e in np.where(m.PI==i)[0]:
            X=m.X[m.C[e]][[0,3,1,4,2,5]]; t=m.th[e]; s=shift(PL[i]['name'],t,X.mean(0),n)*n; a,b=X+s+n*t/2,X+s-n*t/2; k=len(V); V+=[*a,*b]; F+=[(k,k+j,k+j+1) for j in range(1,5)]+[(k+6,k+6+j+1,k+6+j) for j in range(1,5)]+[f for j in range(6) for f in((k+j,k+6+j,k+(j+1)%6),((k+(j+1)%6),k+6+j,k+6+(j+1)%6))]
    return {k:(np.array(V)/1e3,np.array(F)) for k,(V,F) in o.items()}
def cyl(a,b,r,n=36):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); u=np.cross(e,[1,0,0] if abs(e[0])<.9 else [0,1,0]); u/=np.linalg.norm(u); w=np.cross(e,u); q=np.arange(n)*2*np.pi/n; R=r*(np.cos(q)[:,None]*u+np.sin(q)[:,None]*w); return np.r_[a+R,b+R],np.array([(0,j+1,j) for j in range(1,n-1)]+[(n,n+j,n+j+1) for j in range(1,n-1)]+[f for j in range(n) for f in((j,(j+1)%n,n+j),((j+1)%n,n+(j+1)%n,n+j))])
def join(L_): V=[];F=[];k=0; [ (V.append(v),F.append(f+o)) for (v,f),o in zip(L_,np.cumsum([0]+[len(v) for v,_ in L_])) ]; return np.concatenate(V),np.concatenate(F)
def bvh(q): m=fcl.BVHModel(); m.beginModel(len(q[0]),len(q[1])); m.addSubModel(np.ascontiguousarray(q[0],float),np.ascontiguousarray(q[1],np.int32)); m.endModel(); return m
def bodies(bay='bay',flush=True):
    sg=np.sign; f=1. if flush else 0.
    def cs(n,t,x,nr):
        if n.startswith('cheek'): return f*sg(x[1])*sg(nr[1])*(t-27)/2
        if n.startswith('outer web') and t>12: return f*sg(x[1])*sg(nr[1])*(t-11)/2
        if n.startswith('yaw arm') and t>20: return f*sg(x[2])*sg(nr[2])*(t-19)/2
        if n=='top deck' and t>31: return -f*sg(nr[2])*(t-30)/2
        if n=='bottom deck' and t>36: return f*sg(nr[2])*(t-35)/2
        return 0.
    S=solids(G['coxa'],cs); g={}; w=lambda S,*k:join([v for n,v in S.items() if n.startswith(k)]); b=G['BASE']; PN=G['PIN']; y=.2
    g['coxa']={'coxa cheeks':w(S,'cheek'),'coxa webs, flanges':w(S,'outer web','front','side box'),'coxa decks':w(S,'top','bottom','rear flange'),'coxa rear':w(S,'rear plate','closing','rod'),'coxa arms':w(S,'yaw arm'),'hip base pins':join([cyl((b[0],s*.211,b[2]),(b[0],s*.45,b[2]),.055) for s in(1,-1)])}
    F=solids(G['femur'],lambda n,t,x,nr:-f*sg(x[1])*sg(nr[1])*(t-23)/2 if n.startswith('web') else 0.); g['femur']={'femur webs':w(F,'web'),'femur flanges':join([v for n,v in F.items() if 'flange' in n]),'hip hub':cyl((0,-y,0),(0,y,0),.1125),'knee hub':cyl((2,-y,0),(2,y,0),.1075),'hip-lug bosses':join([cyl((1.6,s*.18,0),(1.6,s*.215,0),.125) for s in(1,-1)]),'hip-lug pin':cyl((1.6,-.405,0),(1.6,.405,0),.08)}
    M=solids(G['tibia'],lambda n,t,x,nr:0.); sw=lambda q:(np.stack([q[0][:,0],-q[0][:,2],q[0][:,1]],1),q[1]); g['tibia']={'tibia cheeks':sw(w(M,'cheek')),'tibia box':sw(join([v for n,v in M.items() if not n.startswith('cheek')])),'knee pin':cyl((0,-.29,0),(0,.29,0),.065),'lug pin':cyl((G['XL'],-.275,G['YL']),(G['XL'],.275,G['YL']),.075)}
    e=G['EH']; hs=.108+.017+.09+.11+.59+.06; ks=.14+.017+.11+.13+.64+.02
    g['hip barrel']={'hip barrels':join([cyl((0,s*e,.168),(0,s*e,hs),.114) for s in(1,-1)]+[cyl((0,s*e-.055,0),(0,s*e+.055,0),.108) for s in(1,-1)])}; g['hip rod']={'hip rods':join([cyl((0,s*e,-.6),(0,s*e,0),.065) for s in(1,-1)]+[cyl((0,s*e-.055,0),(0,s*e+.055,0),.125) for s in(1,-1)])}
    g['knee barrel']={'knee barrel':join([cyl((0,0,.16),(0,0,ks),.132),cyl((0,-.075,0),(0,.075,0),.14)])}; g['knee rod']={'knee rod':join([cyl((0,0,-.65),(0,0,0),.08),cyl((0,-.075,0),(0,.075,0),.14)])}
    bi=[p['t'] for p in G[bay] if p['name'].startswith('bracket inner')][0]; N=solids(G[bay],lambda n,t,x,nr:f*sg(x[2])*sg(nr[2])*(t-bi)/2 if n.startswith('bracket inner') and t>bi+1 else 0.); fr=lambda q:(np.stack([q[0][:,1]-1.90,-q[0][:,0],q[0][:,2]],1),q[1]); h=lambda *k:fr(join([v for n,v in N.items() if any(z in n for z in k)]))
    g['frame']={'brackets':h('bracket'),'side web':h('side web'),'yaw tray':h('yaw tray'),'bulkheads':h('bulkhead')}; return g
def rot(e): e=np.array([e[0],0,e[1]]); y=np.array([0,1.,0]); return np.stack([np.cross(y,e),y,e],1)
OK={frozenset(x) for x in[('hip-lug pin','hip rods'),('hip-lug bosses','hip-lug pin'),('hip base pins','hip barrels'),('lug pin','knee rod'),('knee pin','knee hub'),('knee pin','femur webs'),('hip barrels','hip rods'),('knee barrel','knee rod'),('hip hub','x')]}
def run(bay='bay',flush=True,quick=False):
    g=bodies(bay,flush); g={a:{k:bvh(v) for k,v in q.items()} for a,q in g.items()}; req=fcl.DistanceRequest(); W={}
    def test(a,oa,b,ob,st):
        if frozenset((a,b)) in OK: return
        c=fcl.CollisionResult(); d=0. if fcl.collide(oa,ob,fcl.CollisionRequest(),c) else fcl.distance(oa,ob,req,fcl.DistanceResult())
        if d<W.get((a,b),(9,))[0]: W[(a,b)]=(d,st)
    r,z=[x.ravel() for x in np.meshgrid(np.arange(.92,2.07,.115 if not quick else .23),np.arange(.77,2.64,.133 if not quick else .3))]; k=np.hypot(r,z)<3.78; p=L.leg(r[k],z[k],0,0,1.); p=L.pick(p,L.stroke(p)); n=len(p['r']); I=np.eye(3); b=np.array(G['BASE']); grp=[a for a in g if a!='frame']; k0=np.array([-.45,0,0]); near={}
    u,v=p['u'],p['v']
    def place(i):
        U_=np.stack([[u[0,i],0,u[1,i]],[0,1,0],[p['n'][0,i],0,p['n'][1,i]]],1); V_=np.stack([[v[0,i],0,v[1,i]],[0,1,0],[p['w'][0,i],0,p['w'][1,i]]],1); q=lambda x:np.array([x[0,i],0,x[1,i]])
        return {'coxa':(I,0*b),'femur':(U_,0*b),'tibia':(V_,q(p['k'])),'hip barrel':(rot(p['eh'][:,i]),b),'hip rod':(rot(p['eh'][:,i]),1.6*q(u)),'knee barrel':(rot(p['ek'][:,i]),q(p['kb'])),'knee rod':(rot(p['ek'][:,i]),q(p['kl']))}
    fo={k:fcl.CollisionObject(m,fcl.Transform()) for k,m in g['frame'].items()}
    for i in range(n):
        pl=place(i); st=(round(float(p['r'][i]),2),round(float(p['z'][i]),2),0)
        if bay=='bay':
            X={a:{k:fcl.CollisionObject(m,fcl.Transform(*pl[a])) for k,m in g[a].items()} for a in grp}
            for a,c in itertools.combinations(grp,2):
                for x in X[a]:
                    for y in X[c]: test(x,X[a][x],y,X[c][y],st)
        if i%4==0 or i==n-1:
            for psi in np.radians((-35,-24,-12,0,12,24,35)):
                c,s=math.cos(psi),math.sin(psi); R=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
                for a in grp:
                    if a=='coxa' and i: continue
                    A,t=pl[a]; tf=fcl.Transform(R@A,R@(t-k0)+k0)
                    for x,m in g[a].items():
                        o=fcl.CollisionObject(m,tf)
                        for y,q in fo.items(): test(x,o,y,q,(*st[:2],round(math.degrees(psi))))
    for psi in np.radians(np.arange(-35,36,5)):      # yaw cylinders
        for s in(1,-1):
            a=np.array([.35-1.9,s*.295,0]); q=k0+.32*s*np.array([-math.sin(psi),math.cos(psi),0]); e=(q-a)/np.linalg.norm(q-a); Y={f'yaw barrel':cyl(a+.085*e,a+.8*e,.096),'yaw rod':cyl(a+.8*e,q-.072*e,.055)}; c,z=math.cos(psi),math.sin(psi); R=np.array([[c,-z,0],[z,c,0],[0,0,1.]])
            for k,v in Y.items():
                o=fcl.CollisionObject(bvh(v),fcl.Transform())
                for y,f in fo.items(): test(k,o,y,f,(0,0,round(math.degrees(psi))))
                for y,m in g['coxa'].items(): test(k,o,y,fcl.CollisionObject(m,fcl.Transform(R,k0-R@k0)),(0,0,round(math.degrees(psi))))
    return n,sorted((round(1e3*d,1),*k,s) for k,(d,s) in W.items())
if __name__=='__main__':
    import time; O={}
    for bay,fl in((x,'centred' not in sys.argv) for x in (sys.argv[1:2] or ['bay'])):
        t=time.time(); n,W=run(bay,fl,'quick' in sys.argv); print(bay,'flush faces as G' if fl else 'thicker parts centred, as in the shell models',n,'poses',len(W),'pairs',round(time.time()-t),'s'); [print('  ',*w) for w in W[:22]]; J=H/'g_clash.json'; O=json.load(open(J)) if J.exists() else {}; O[bay+('' if fl else ' centred')]=dict(poses=n,closest=W[:40]); json.dump(O,open(J,'w'),indent=1)
