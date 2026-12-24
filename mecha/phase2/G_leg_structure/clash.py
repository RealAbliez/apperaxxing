"""Clash check of EVERY pair of bodies of one leg and its frame bay, with true plate thickness, over the released poses and the full load grid, and over the yaw range. Exact mesh to mesh distance (python-fcl).
Leg axes r, t, z from the hip pin. Bodies move in groups: coxa, femur, tibia, hip cylinder barrel and rod, knee cylinder barrel and rod, frame. Pairs inside one group are welded or fixed together and are not tested. Joints that are pinned by intent are listed in JOINT with the reason.
Hoses are not in here: no package has drawn their run. Run: python clash.py [quick]"""
import sys,json,itertools,fcl; from fe import *; from design import *; import loads as lo
sys.modules['fe'].NT='1'
R_={'hip':LK['hip']['bore']/1e3*.6,'knee':LK['knee']['bore']/1e3*.6,'yaw':LK['yaw']['bore']/1e3*.6}      # barrel radius 1.2 x bore / 2, as package A
def plates_mesh(P,size,shift=lambda n,t,x:0.):
    """closed prisms of true thickness from a coarse mesh of every plate; returns {plate name: (V,F)} in m"""
    m=Model(P,size); o={}
    for i,t,c in m.E:
        k=len(c); L=[c[0],c[3],c[1],c[4],c[2],c[5]] if k==6 else [c[0],c[4],c[1],c[5],c[2],c[6],c[3],c[7]]; X=np.array([m.N[n] for n in L]); nv=m.fr[i][3]; s=shift(P[i]['name'],t,X.mean(0))*nv; a,b=X+s+nv*t/2,X+s-nv*t/2; q=len(L); V,F=o.setdefault(P[i]['name'],([],[])); n0=len(V)
        V+=[*a,*b]; F+=[(n0,n0+j,n0+j+1) for j in range(1,q-1)]+[(n0+q,n0+q+j+1,n0+q+j) for j in range(1,q-1)]+[f for j in range(q) for f in ((n0+j,n0+(j+1)%q,n0+q+j),(n0+(j+1)%q,n0+q+(j+1)%q,n0+q+j))]
    return {k:(np.array(V)/1e3,np.array(F)) for k,(V,F) in o.items()}
def tube(a,b,r,n=40):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); u=np.cross(e,[1.,0,0] if abs(e[0])<.9 else [0,1.,0]); u/=np.linalg.norm(u); w=np.cross(e,u); an=np.arange(n)*2*np.pi/n; ring=r/np.cos(np.pi/n)*(np.cos(an)[:,None]*u+np.sin(an)[:,None]*w); V=np.r_[a+ring,b+ring]
    return V,np.array([(0,j+1,j) for j in range(1,n-1)]+[(n,n+j,n+j+1) for j in range(1,n-1)]+[f for j in range(n) for f in ((j,(j+1)%n,n+j),((j+1)%n,n+(j+1)%n,n+j))])
def merge(L): V=[];F=[];n=0; [ (V.append(v),F.append(f+k)) for (v,f),k in zip(L,np.cumsum([0]+[len(v) for v,_ in L])[:-1]) ]; return np.concatenate(V),np.concatenate(F)
def obj(vf): m=fcl.BVHModel(); m.beginModel(len(vf[0]),len(vf[1])); m.addSubModel(np.ascontiguousarray(vf[0],float),np.ascontiguousarray(vf[1],np.int32)); m.endModel(); return m
both=lambda x,z,r,t0,t1:merge([tube((x,s*t0,z),(x,s*t1,z),r) for s in (1,-1)])
def bodies(sz=60):
    g={}      # group -> {body: mesh in the group's own axes}
    C=CO; ch=C['cheek_t']; w=C['web_t']; b=BASE_H
    def cs(n,t,x):      # which face stays flush where a plate is thicker: cheeks and outer webs keep their inner face, decks their outer face
        s=np.sign(x[1]); f=np.sign(nr[n]@[0,1,0]) or 1
        if n.startswith('cheek'): return s*f*(t-1e3*C['cheek'])/2
        if n.startswith('outer web') and t>1e3*C['web']+1: return s*f*(t-1e3*C['web'])/2
        if n.startswith('yaw arm') and t>1e3*C['yarm']+1: return np.sign(x[2])*np.sign(nr[n][2])*(t-1e3*C['yarm'])/2
        for d,z,k in (('top deck',1,'deck'),('bottom deck',-1,'bot')):
            if n==d and t>1e3*C[k]+1: return -z*np.sign(nr[n][2])*(t-1e3*C[k])/2
        return 0.
    fs=lambda n,t,x: -np.sign(x[1])*np.sign(nr[n][1])*(t-1e3*FE['web'])/2 if n.startswith('web') else 0.      # femur: outer faces of the webs are flush, so thicker parts grow inward
    bs=lambda n,t,x: np.sign(x[2])*np.sign(nr[n][2])*(t-1e3*BY['bi'])/2 if n.startswith('bracket inner') and t>1e3*BY['bi']+1 else 0.      # bracket housing rings grow away from the coxa
    P=coxa_plates(); nr={p['name']:frame(p['pts'])[3] for p in [*P,*femur_plates(),*bay_plates()]}; M=plates_mesh(P,sz,cs); B=A.PIN['hipbase']; yk=C['yarm_z']
    c={'coxa cheeks':merge([v for k,v in M.items() if k.startswith('cheek')]),'coxa outer webs and flanges':merge([v for k,v in M.items() if k.startswith(('outer web','front','side box'))]),'coxa decks and rear flange':merge([v for k,v in M.items() if k.startswith(('top deck','bottom deck','rear flange'))]),'coxa rear and closing plates':merge([v for k,v in M.items() if k.startswith(('rear plate','closing','rod recess'))]),'coxa yaw arm plates':merge([v for k,v in M.items() if k.startswith('yaw arm')])}
    c['king tube']=tube((C['kr'],0,-.395),(C['kr'],0,.395),C['king_od']/2); c['hip pin']=tube((0,-.285,0),(0,.285,0),A.PIN['hip']['D']/2); c['hip-cylinder base pins']=both(b[0],b[2],B['D']/2,.211,.450)
    for s in (1,-1): c[f'yaw arm pin {s}']=tube((C['kr'],s*LKY,-.10),(C['kr'],s*LKY,.10),A.PIN['yawarm']['D']/2)
    bx=lambda a,b,e:(np.array(list(itertools.product(a,b,e))),np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])); q_=SV['box']; c['limiter block with bracket']=merge([bx(q_[0],tuple(sorted((s*q_[1][0],s*q_[1][1]))),q_[2]) for s in (1,-1)])      # drawn on both sides, fitted on one
    g['coxa']=c; F=plates_mesh(femur_plates(),sz,fs); y=A.FB/2; f={'femur webs with bracket':merge([v for k,v in F.items() if k.startswith('web')]),'femur flanges':merge([v for k,v in F.items() if 'flange' in k])}
    f['femur hip hub']=tube((0,-y,0),(0,y,0),FE['hub'][0]/2); f['femur knee hub']=tube((A_,-y,0),(A_,y,0),FE['knee'][0]/2); f['hip-lug bosses']=both(HL,0,FE['lug'][0]/2,y-.02,A.HBS); f['hip-lug pin']=tube((HL,-.405,0),(HL,.405,0),A.PIN['hiplug']['D']/2); f['knee-cylinder base pin']=tube((SK,-.24,NK),(SK,.24,NK),A.PIN['kneebase']['D']/2+.005); g['femur']=f
    P=tibia_plates(); nr.update({p['name']:frame(p['pts'])[3] for p in P}); T=TI
    def ts(n,t,x):
        if n.startswith('cheek') and math.hypot(x[0],x[1])<1e3*T['eye'][0]: return (1e3*(.212-T['t_in']-T['cheek']/2)+t/2)*np.sign(x[2])*np.sign(nr[n][2])      # knee eye: inner face at |t| 0.212
        return 0.
    M=plates_mesh(P,sz,ts); sw=lambda vf:(np.stack([vf[0][:,0],-vf[0][:,2],vf[0][:,1]],1),vf[1])      # tibia model axes X, Y=w, Z=-t -> x, t, w
    u={'tibia cheeks':sw(merge([v for k,v in M.items() if k.startswith('cheek')])),'tibia box plates':sw(merge([v for k,v in M.items() if not k.startswith('cheek')]))}; u['knee pin']=tube((0,-.29,0),(0,.29,0),A.PIN['knee']['D']/2); u['knee-cylinder lug pin']=tube((XL,-.275,YL),(XL,.275,YL),A.PIN['kneelug']['D']/2)
    q=math.radians(AN['set_deg']); az=lambda z:(B_-z*math.cos(q),0,-z*math.sin(q)); u['ankle stud and ball']=merge([tube(az(-.09),az(.09),.0436),tube(az(.08),az(.115),AN['neck']/2),tube(az(.115),az(.20),AN['stud']/2),tube(az(.20),(1.515,0,-.045),AN['stud']/2)]); g['tibia']=u
    e=A.EH; hw=A.EYE/2; hb,hl=A.EYR['hb'],A.EYR['hl']; g['hip barrel']={'hip barrels':merge([tube((0,s*e,hb+.06),(0,s*e,HB_),R_['hip']) for s in (1,-1)]),'hip base eyes':merge([tube((0,s*e-hw,0),(0,s*e+hw,0),hb) for s in (1,-1)]+[tube((0,s*e,0),(0,s*e,hb+.07),.055) for s in (1,-1)])}
    g['hip rod']={'hip rods':merge([tube((0,s*e,-.60),(0,s*e,0),LK['hip']['rod']/2e3) for s in (1,-1)]),'hip rod eyes':merge([tube((0,s*e-hw,0),(0,s*e+hw,0),hl) for s in (1,-1)])}
    kb,kl=A.EYR['kb'],A.EYR['kl']; hk=A.EYEK/2; g['knee barrel']={'knee barrel':tube((0,0,kb+.02),(0,0,KB_),R_['knee']),'knee base eye':tube((0,-hk,0),(0,hk,0),kb)}; g['knee rod']={'knee rod':tube((0,0,-.65),(0,0,0),LK['knee']['rod']/2e3),'knee rod eye':tube((0,-hk,0),(0,hk,0),kl)}
    N=plates_mesh(bay_plates(BAYK),sz,bs); fr=lambda vf:(np.stack([vf[0][:,1]-A_Y,-vf[0][:,0],vf[0][:,2]],1),vf[1]); g['frame']={'yaw brackets':fr(merge([v for k,v in N.items() if k.startswith('bracket')])),'frame side web':fr(N['side web']),'frame decks':fr(merge([v for k,v in N.items() if 'deck' in k and not k.startswith('bracket')])),'bulkheads and continuation plates':fr(merge([v for k,v in N.items() if 'bulkhead' in k or k.startswith('contin')])),'yaw tray':fr(merge([v for k,v in N.items() if k.startswith('yaw tray')])),
        'kingpins':merge([tube((C['kr'],0,s*.24),(C['kr'],0,s*.45),A.PIN['king']['D']/2) for s in (1,-1)])}
    return g
BAYK=next((k for k in ('L1','L2') if k in sys.argv),'std'); A_Y=1.90; STK={'hip':sum((.108,.017,.090,.110))+LK['hip']['stroke_m']+.06,'knee':sum((.140,.017,.110,.130))+LK['knee']['stroke_m']+.02}; HB_,KB_=STK['hip'],STK['knee']      # pin to outer face of the gland: end-fitting stack assumed by package A (calc_linkage.py)
def rot(e,o):      # frame whose z axis is e and y axis is t
    e=np.array(e,float)/np.linalg.norm(e); y=np.array([0,1.,0]); return np.stack([np.cross(y,e),y,e],1),np.array(o,float)
def place(p,i=0):
    """rotation and origin of every group in coxa axes"""
    u,n,v=p['u'][i],p['n'][i],p['v'][i]; w=np.array([-v[2],0,v[0]]); I=np.eye(3); o={'coxa':(I,np.zeros(3)),'femur':(np.stack([u,[0,1,0],n],1),np.zeros(3)),'tibia':(np.stack([v,[0,1,0],w],1),p['knee'][i])}
    o['hip barrel']=rot(p['eh'][i],BASE_H); o['hip rod']=rot(p['eh'][i],p['lugh'][i]); o['knee barrel']=rot(p['ek'][i],p['basek'][i]); o['knee rod']=rot(p['ek'][i],p['lugk'][i]); return o
JOINT={frozenset(k):r for k,r in [(('hip pin','femur hip hub'),'pin in its bushes'),(('hip pin','femur webs with bracket'),'pin in its bushes'),(('knee pin','femur knee hub'),'pin in its bushes'),(('knee pin','femur webs with bracket'),'pin in its bushes'),(('hip-cylinder base pins','hip base eyes'),'pinned'),(('hip-lug pin','hip rod eyes'),'pinned'),(('knee-cylinder base pin','knee base eye'),'pinned'),(('knee-cylinder lug pin','knee rod eye'),'pinned'),(('hip-lug pin','hip rods'),'pinned'),(('knee-cylinder lug pin','knee rod'),'pinned'),(('hip barrels','hip rods'),'one cylinder'),(('knee barrel','knee rod'),'one cylinder'),(('hip base eyes','hip rods'),'one cylinder'),(('knee base eye','knee rod'),'one cylinder'),(('hip barrels','hip rod eyes'),'one cylinder, stroke end checked by stroke filter'),(('knee barrel','knee rod eye'),'one cylinder, stroke end checked by stroke filter'),(('kingpins','king tube'),'kingpin joint'),(('kingpins','coxa decks and rear flange'),'kingpin joint'),(('king tube','yaw brackets'),'kingpin joint: bush housing over the king tube end')]}
def yaw_cyl(psi):
    """yaw cylinders between the tray and the yaw arm, in frame-fixed axes with the leg turned by psi"""
    k=np.array([CO['kr'],0,0]); o={}
    for s in (1,-1):
        a=np.array([BY['anc_y']-A_Y,s*BY['anc_x'],0]); b=k+np.array([-s*LKY*math.sin(psi),s*LKY*math.cos(psi),0]); e=(b-a)/np.linalg.norm(b-a); o[f'yaw barrel {s}']=tube(a+e*.085,a+e*.80,R_['yaw']); o[f'yaw base eye {s}']=tube(a-[0,0,.05],a+[0,0,.05],.08); o[f'yaw rod {s}']=tube(a+e*.80,b,LK['yaw']['rod']/2e3); o[f'yaw rod eye {s}']=tube(b-[0,0,.05],b+[0,0,.05],.072)
    return o
YJ=lambda a,b: ('yaw base eye' in a and b=='yaw tray') or ('yaw rod' in a and b.startswith('yaw arm pin'))
FAR={}; BX={}      # pairs that never come within 120 mm: lower bound of their distance; corner boxes
def run(quick=False):
    G=bodies(); O={g:{k:obj(v) for k,v in B.items()} for g,B in G.items()}; W={}; FAR.clear(); BX.update({k:np.array(list(itertools.product(*zip(v[0].min(0),v[0].max(0))))) for B in G.values() for k,v in B.items()}); CS=lo.cases(); Q=np.concatenate([np.c_[CS[c]['reach'],CS[c]['drop']] for c in ('W1','REL','LOST')]); step=.06 if quick else .03; u=np.unique(np.round(Q/step),axis=0)*step; an=np.linspace(0,2*np.pi,25); ex=[Q[v.argmax()] for v in (Q@np.stack([np.cos(an),np.sin(an)])).T]; Q=np.unique(np.r_[u,np.round(ex,3)],axis=0); p=lo.pose(Q[:,0],Q[:,1],1.,0.,0.); ok=lo.inside(p); Q=Q[ok]; p=lo.sub(p,ok); print(len(Q),'poses',flush=True)
    req=fcl.DistanceRequest(enable_signed_distance=False)
    def test(a,oa,b,ob,st):
        if frozenset((a,b)) in JOINT or YJ(a,b) or YJ(b,a): return 9.
        lb=W.get((a,b),(9,))[0]; ga,gb=BX[a],BX[b]; wa,wb=[c@np.array(o.getRotation()).T+np.array(o.getTranslation()) for c,o in ((ga,oa),(gb,ob))]; bd=float(np.linalg.norm(np.maximum(0,np.maximum(wa.min(0)-wb.max(0),wb.min(0)-wa.max(0)))))      # distance of the bounding boxes: a safe lower bound
        if bd>=min(lb,.12): FAR[(a,b)]=min(FAR.get((a,b),9.),bd); return bd
        c=fcl.CollisionResult(); hit=fcl.collide(oa,ob,fcl.CollisionRequest(),c)>0; d=0. if hit else fcl.distance(oa,ob,req,fcl.DistanceResult())
        if d<lb: W[(a,b)]=(d,st)
        return d
    grp=[g for g in O if g!='frame']; near={}
    for i in range(len(Q)):
        pl=place(p,i); X={g:{k:fcl.CollisionObject(m,fcl.Transform(*pl[g])) for k,m in O[g].items()} for g in grp}; st=[round(float(Q[i][0]),3),round(float(Q[i][1]),3),0]
        for ga,gb in itertools.combinations(grp,2):
            for a in X[ga]:
                for b in X[gb]:
                    k=(a,b)
                    if near.get(k,0)>.25 and i%5: continue      # far apart pairs: every fifth pose
                    near[k]=test(a,X[ga][a],b,X[gb][b],st)
    # against the frame: the whole leg turns about the yaw axis. L1, L2: python clash.py quick L1 checks the two other bay variants
    k0=np.array([CO['kr'],0,0]); E=np.argsort(p['foot'][:,0]); sel=sorted(set([int(i) for v in (p['th'],-p['th'],p['foot'][:,0],-p['foot'][:,0],p['Lh'],-p['Lh'],p['Lk'],-p['Lk']) for i in (v.argmax(),)]+list(range(0,len(Q),12))))
    FR={k:fcl.CollisionObject(m,fcl.Transform()) for k,m in O['frame'].items()}
    for psi in np.radians((-35,-28,-20,-10,0,10,20,28,35)):
        c,s=math.cos(psi),math.sin(psi); Rz=np.array([[c,-s,0],[s,c,0],[0,0,1.]]); Yv=yaw_cyl(psi); BX.update({k:np.array(list(itertools.product(*zip(v[0].min(0),v[0].max(0))))) for k,v in Yv.items()}); YC={k:fcl.CollisionObject(obj(v),fcl.Transform()) for k,v in Yv.items()}; deg=round(math.degrees(psi))
        for a,oa in YC.items():
            for b,ob in FR.items(): test(a,oa,b,ob,[0,0,deg])
        for a,b in itertools.combinations(YC,2):
            if a[-2:]!=b[-2:] : test(a,YC[a],b,YC[b],[0,0,deg])
        for n,i in enumerate(sel):
            pl=place(p,i)
            for g in grp:
                if g=='coxa' and n: continue
                R0,t0=pl[g]; T=fcl.Transform(Rz@R0,Rz@(t0-k0)+k0)
                for a,m in O[g].items():
                    oa=fcl.CollisionObject(m,T)
                    for D in (FR,YC):
                        for b,ob in D.items(): test(a,oa,b,ob,[round(float(Q[i][0]),3),round(float(Q[i][1]),3),deg])
    return Q,W
if __name__=='__main__':
    import time; t0=time.time(); Q,W=run('quick' in sys.argv); L=sorted((round(d*1e3,1),a,b,st) for (a,b),(d,st) in W.items()); bad=[x for x in L if x[0]<10]; print(f'{len(Q)} poses, {len(L)} pairs within 120 mm, {len(set(FAR)-set(W))} pairs always further apart, {time.time()-t0:.0f} s; {len(bad)} pairs under 10 mm')
    for x in L[:40]: print('  ',*x)
    if BAYK!='std':
        f=HERE/'results_clash_bays.json'; J=json.load(open(f)) if f.exists() else {}; J[BAYK]=dict(poses=len(Q),under_10=[list(x) for x in bad],closest_to_frame=[list(x) for x in L if any(k in x[1]+x[2] for k in ('yaw tray','bulkhead','frame','yaw bracket'))][:15]); json.dump(J,open(f,'w'),indent=1)
    if 'quick' not in sys.argv and BAYK=='std': json.dump(dict(poses=len(Q),yaw_deg=[-35,35],pairs_within_120=len(L),pairs_further=len(set(FAR)-set(W)),need_mm=10,under=[list(x) for x in bad],closest=[list(x) for x in L[:80]],pinned_by_intent={' / '.join(sorted(k)):r for k,r in JOINT.items()}),open(HERE/'results_clash.json','w'),indent=1)
