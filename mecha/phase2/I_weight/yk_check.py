"""Third study: strength and life of the swinging yoke. Combines the unit loads of yk_solid.py for M1, M2, 200 kN once, raking (311 kNm, 45 kN, 15 kN sideways), the rake arm's weight and the roll-over; reads stress by rule D-53; counts life with package H's vibration model, force history and rainflow count (dyn.py, solid.py), read only.
D-53: mean of the stress tensors of the two opposite faces, not nearer to an inner corner than the smaller of one thickness and half a thickness plus 12 mm. Surface stress is given beside it. Life: surface stress not nearer than half a thickness to an inner corner, raised by 1.12 up to one thickness (hot spot at 0.5 t); classes 100 as cast and ground, 125 machined bores, partial factor 1.35, from general knowledge, TO VERIFY.
Side force at the tool is NOT capped by the swing relief. Run: python yk_check.py <tag> [static] [life] [variants...]. Writes results_yk.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MKL_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,math,time,numpy as np,numba as nb; from yk_solid import P,SC,H,Q; import design as D,statics as ST,dyn as Y
from scipy.spatial import cKDTree
XP=1.45; D.S=np.array([1.90-XP,3.]); ST.S=D.S; Y.S=D.S; Y.AX=XP; G=9.81e-3; FN=H/'results_yk.json'; JD=json.load(open(FN)) if FN.exists() else {}
RK=dict(kg=2160.,park=np.array([3.01-XP,-1.48,4.42]),M=311.,F=45.,side=15.,reach=6.3,down=2.9)      # rake arm with package C's extra 25-60 kg; centre of mass parked upright, foot 0.5 m higher
LIM=dict(work=180.,once=630/1.21)                                                                       # cast G18NiMoCr3-6 +QT, yield 630 (S-I10, TO VERIFY); 180 as for all plates
LS=(P['yo'][0]+P['yo'][1])/2-(P['yi'][0]+P['yi'][1])/2; IN=((P['yo'][0]+P['yo'][1])/2-284.5)/LS; EI=lambda d:2.1e5*math.pi/64*d**4
class Yoke:
    def __init__(s,tag):
        z=np.load(SC/f'{tag}.npz'); s.names=[str(n) for n in z['names']]; s.ix={n:i for i,n in enumerate(s.names)}; s.S,s.X,s.F,s.N,s.mass,s.res=z['S'],z['X'].astype(float),z['F'],z['N'],float(z['mass']),z['res']; fl=json.loads(str(z['flex'])); s.part='yoke'; s.name=tag; th=lambda n:np.mean([fl[f'M{n} r'],fl[f'M{n} z']])/1e14
        t=lambda L,w,d,f:(L*L/8-w*w/24)/EI(d)/(L/2/EI(d)+f); Lf=(sum(P['yl'][1])-sum(P['yl'][0]))/2; s.fit=dict(tight=dict(S=t(LS,111,160,(th('SLi')+th('SLo'))/2),F=t(Lf,110,2*P['rl'],(th('FLi')+th('FLo'))/2),u=0.),loose=dict(S=(P['yi'][1]-P['yi'][0])/3,F=(P['yl'][0][1]-P['yl'][0][0])/3,u=12.)); s.fit['loose, other way']=dict(s.fit['loose'],u=-12.)      # spherical bearings: play does not load an edge; 12 mm is the friction moment (0.12 x 90 mm x F, rounded up)
        c=(s.X.T@s.S[s.ix['g z']][:,0])*0; r=s.res[s.ix['g z']]; w=r[2]; s.cg=np.array([-r[4]/w,r[3]/w]); r=s.res[s.ix['g r']]; s.cg=np.r_[s.cg,r[4]/r[0]]
    def arm(s,o,share,fit,base=0.):
        """factors from the forces of statics.solve; o in kN"""
        v=np.zeros(len(s.names),complex if any(np.iscomplexobj(np.asarray(x)) for x in (o['lift'],o['S']['R'])) else float); I=s.ix; f=s.fit[fit]; R,dP=o['S']['R'],o['S']['dP']
        for l,g in (('L',1),('R',-1)):
            F=-(R[[0,2]]/2+g*dP)/100
            for q,a in (('i',IN),('o',1-IN)):
                sh=g*(1 if q=='i' else -1)*f['S']/100
                for i,c in enumerate('rz'): v[I[f'S{l}{q} {c}']]+=a*F[i]; v[I[f'MS{l}{q} {c}']]+=a*F[i]*sh
            Fl=-o['lift']/2*o['lift_e']/100
            for q in 'io':
                sh=g*(1 if q=='i' else -1)*f['F']/100
                for i,c in enumerate('rz'): v[I[f'F{l}{q} {c}']]+=Fl[i]/2; v[I[f'MF{l}{q} {c}']]+=Fl[i]/2*sh
        v[I['SLi y' if share>0 else 'SRi y']]+=-R[1]/100; return v
    def rake(s,F,pt,dt=float):
        """force F (kN) at a point of the rake arm (m) onto the two housings; the turning moment about the rake post goes through its swing cylinder"""
        v=np.zeros(len(s.names),np.result_type(np.asarray(F),float)); zb,zu=(z/1e3 for z in P['zk']); x,y=(a/1e3 for a in P['rk']); a=pt-np.array([x,y,zb]); M=np.cross(a,F); return s.rakeM(F,M)
    def rakeM(s,F,M):
        """force at the lower housing and moments about it"""
        v=np.zeros(len(s.names),np.result_type(np.asarray(F),np.asarray(M),float)); L=(P['zk'][1]-P['zk'][0])/1e3; I=s.ix; hx,hy=M[1]/L,-M[0]/L
        for n,x in (('Ku r',hx),('Ku y',hy),('Kb r',F[0]-hx),('Kb y',F[1]-hy),('Kb z',F[2])): v[I[n]]=x/100
        v[I['K mz']]=M[2]/100; return v
    def own(s,f): v=np.zeros(len(s.names),np.result_type(np.asarray(f),float)); w=s.mass*G; [v.__setitem__(s.ix[f'g {c}'],f[i]/w) for i,c in enumerate('ryz')]; return v
    def react(s,v,swing=0.,fit='tight',lock=False):
        """bearing and swing cylinder forces that balance v"""
        r=v@s.res; F,M=r[:3]/1e3,r[3:]/1e6; u=s.fit[fit]['u']; zu,zl=(P['zu']-u)/1e3,(P['zl']+u)/1e3; c=P['ear'][0]/1e3; a=math.radians(swing); T=-M[2]; I=s.ix; b=np.array([-.75-XP,0]); lv=[];e=[]
        for g in (1,-1):
            w=np.array([b[0],g*.6]); w=np.array([w[0]*math.cos(a)+w[1]*math.sin(a),-w[0]*math.sin(a)+w[1]*math.cos(a)]); d=np.array([0,g*c])-w; d/=np.hypot(*d); e.append(d); lv.append(0*d[1]-g*c*d[0])
        s1=-1 if (np.real(T)>0) else 1                                # which cylinder pushes; vibration: equal areas
        A=(1.,1.) if (np.iscomplexobj(v) or lock) else ((90/154,1.) if s1<0 else (1.,90/154)); sg=[np.sign(lv[0]),np.sign(lv[1])]; p=T/(A[0]*abs(lv[0])+A[1]*abs(lv[1])); f=[p*A[k]*sg[k]*e[k] for k in (0,1)]; o=v.copy()
        for l,q in zip('LR',f): o[I[f'C{l} r']]+=q[0]/100; o[I[f'C{l} y']]+=q[1]/100
        Fc=f[0]+f[1]; zc=P['zl']/1e3; F2=F+np.r_[Fc,0]; Mx=M[0]-zc*Fc[1]; My=M[1]+zc*Fc[0]      # moments about the ground origin of the axis
        # U+B+F2=0 (r,y); -zu Uy - zl By + Mx=0; zu Ur + zl Br + My=0
        Ur=(-My+zl*F2[0])/(zu-zl); Br=-F2[0]-Ur; Uy=(Mx+zl*F2[1])/(zu-zl); By=-F2[1]-Uy
        for n,x in (('U r',Ur),('B r',Br),('U y',Uy),('B y',By),('B z',-F[2])): o[I[n]]+=x/100
        for n,x,k in (('MU r',Ur,-u),('MB r',Br,u),('MU y',Uy,-u),('MB y',By,u)): o[I[n]]+=x/100*k/100
        return o
def dead(s,q,g): return ST.solve(q,ST.dead_loads(q,g),g)
def base(s,fit,rk=1.): return s.own(np.array([0,0,-s.mass*G*1.05]))+rk*s.rake(np.array([0,0,-RK['kg']*1.15*G]),RK['park'])
def cases(s,F,cap=None):
    """all poses, 104 directions of the tool force, swing 0 and +/-42, both cheeks for the side force, pins tight and loose"""
    V=[];N=[]; d=ST.dirs(6,12)
    for k,q in D.POSES.items():
        g=D.geo(q)
        for fit in s.fit:
            for sh in (1,-1):
                M=np.stack([s.arm(ST.solve(q,[('tool',g['D'],e)],g),sh,fit) for e in np.eye(3)],1); b=s.arm(dead(s,q,g),sh,fit)+base(s,fit)
                for e in F*d:
                    if cap and abs(e[1])*g['D'][0]>cap: e=e.copy(); e[1]=math.copysign(cap/g['D'][0],e[1])      # the swing relief has opened
                    if e[1]*sh<-1e-9: continue
                    v=M@e+b
                    for sw in ((0,) if abs(e[1])<1 else (0,42,-42)): V.append(s.react(v,sw,fit)); N.append(f'{k}, force {np.round(e).astype(int).tolist()}, swing {sw}, pins {fit}')
    return np.array(V),N
def rakecases(s):
    """raking with the cutting arm raised: 45 kN in the plane of the rake arm with 311 kNm at the foot, 15 kN sideways with its moments"""
    V=[];N=[]; hs=[(k,q) for k,q in D.POSES.items() if k in ('high','r4.4 z6.0','walking')]; zf=(3.2-P['zk'][0]/1e3)
    for k,q in hs:
        g=D.geo(q); 
        for fit in s.fit:
            b=s.arm(dead(s,q,g),1,fit)+s.own(np.array([0,0,-s.mass*G*1.05]))
            for ps in (-25,-10,0,14):
                e=np.array([math.cos(math.radians(ps)),math.sin(math.radians(ps)),0]); n=np.array([-e[1],e[0],0])
                for th in range(0,360,45):
                    for m in (1,-1):
                        for sd in (1,-1):
                            Fv=RK['F']*(math.cos(math.radians(th))*e+math.sin(math.radians(th))*np.array([0,0,1.]))+sd*RK['side']*n; M=m*RK['M']*n-sd*RK['side']*RK['reach']*np.array([0,0,-1.])+sd*RK['side']*RK['down']*e+np.cross([0,0,zf],Fv); W=np.array([0,0,-RK['kg']*1.15*G]); v=b+s.rakeM(Fv+W,M)
                            for sw in (0,42,-42): V.append(s.react(v,sw,fit)); N.append(f'raking, rake swing {ps}, force {th} deg, moment {m}, side {sd}, swing {sw}, pins {fit}')
    return np.array(V),N
def rollcases(s):
    V=[];N=[]; q=D.POSES['walking']; g=D.geo(q); j=json.load(open(Q.HERE/'roll_loads.json')); L=[(np.array(r['F_kN'],float)*[1,k,1],np.array([r['at'][0]-XP,r['at'][2]]),'D roll run') for r in j if r['at'] and r['part']=='boom' for k in (1,-1)]
    f=3200*10/22; u=3400*10/22; pt=np.array([1.2,P['zl']/1e3+1.6]); L+=[(np.array([0,k*f,0]),pt,"arm's share sideways") for k in (1,-1)]+[(np.array([0,0,k*u]),pt,"arm's share up or down") for k in (1,-1)]
    for F,p,n in L:
        for fit in ('tight','loose'): v=s.arm(ST.solve(q,[('boom',p,F)],g),1 if F[1]>=0 else -1,fit); V.append(s.react(v,0,fit,lock=True)); N.append(f'{n} {np.round(F).astype(int).tolist()}, {fit}')
    return np.array(V),N
def pick(V,n=250):
    K=V/np.maximum(np.abs(V).max(0),1e-9); R=np.random.default_rng(1).normal(size=(n,K.shape[1])); return sorted(set((R@K.T).argmax(1).tolist())|set(K.argmax(0).tolist())|set(K.argmin(0).tolist())|set(np.argsort(-np.linalg.norm(K,axis=1))[:20].tolist()))
# ------------------------------------------------------------------ reading places
@nb.njit(cache=True)
def shoot(X,N,A,B,C,tmax):
    """thickness: distance from every surface node along its inward normal to the next surface; triangle hit and its corner weights"""
    n=len(X); t=np.full(n,1e9); j=np.full(n,-1); w=np.zeros((n,2))
    for i in range(n):
        o=X[i]-1.5*N[i]; d=-N[i]
        for k in range(len(A)):
            if abs(A[k,0]-o[0])>tmax+80 or abs(A[k,1]-o[1])>tmax+80 or abs(A[k,2]-o[2])>tmax+80: continue
            e1=B[k]-A[k]; e2=C[k]-A[k]; p=np.cross(d,e2); de=(e1*p).sum()
            if abs(de)<1e-9: continue
            q=o-A[k]; u=(q*p).sum()/de
            if u<-1e-6 or u>1+1e-6: continue
            r=np.cross(q,e1); v=(d*r).sum()/de
            if v<-1e-6 or u+v>1+1e-6: continue
            h=(e2*r).sum()/de
            if h>3. and h<t[i]-1.5 and h<tmax: t[i]=h+1.5; j[i]=k; w[i,0]=u; w[i,1]=v
    return t,j,w
def corners(X,F):
    """points on inner (re-entrant) corners of the surface"""
    T=F[:,:3]; E={}; q=X[T]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]; c=q.mean(1); o=[]
    for k,t in enumerate(T):
        for a,b in ((0,1),(1,2),(2,0)): E.setdefault((min(t[a],t[b]),max(t[a],t[b])),[]).append(k)
    for (a,b),k in E.items():
        if len(k)==2 and n[k[0]]@n[k[1]]<.8 and n[k[0]]@(c[k[1]]-c[k[0]])>1e-3: o+=[X[a]+(X[b]-X[a])*u for u in np.linspace(0,1,5)]
    return np.array(o)
def places(s):
    f=SC/f'places_{s.name}.npz'
    if f.exists() and f.stat().st_mtime>(SC/f'{s.name}.npz').stat().st_mtime: z=np.load(f); s.t,s.d,s.op,s.wt,s.mid=z['t'],z['d'],z['op'],z['wt'],z['mid']
    else:
        T=s.F[:,:3]; s.t,j,w=shoot(s.X,s.N,s.X[T[:,0]],s.X[T[:,1]],s.X[T[:,2]],150.); s.d=cKDTree(corners(s.X,s.F)).query(s.X)[0]; u,v=w[:,0],w[:,1]; l=1-u-v; s.op=np.where(j[:,None]>=0,s.F[j],0); s.wt=np.stack([l*(2*l-1),u*(2*u-1),v*(2*v-1),4*l*u,4*u*v,4*l*v],1)
        q=s.X[T]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]; s.mid=(j>=0)&((n[j]*s.N).sum(1)<-.95)
        # nodes on a sharp edge have an averaged normal: keep only nodes whose own triangles agree with it
        bad=np.zeros(len(s.X),bool)
        for k in range(6): bad[s.F[(n*s.N[s.F[:,k]]).sum(1)<.97,k]]=True
        s.mid&=~bad; np.savez(f,t=s.t,d=s.d,op=s.op,wt=s.wt,mid=s.mid)
    s.midok=s.mid&(s.d>=np.minimum(s.t,s.t/2+12)-.5)
    Sm=(s.S+np.einsum('unkc,nk->unc',s.S[:,s.op],s.wt))/2; s.SM=Sm[:,s.midok].astype(np.float32); s.Xm=s.X[s.midok]; s.tm=s.t[s.midok]
vm=lambda a:np.sqrt(np.maximum(.5*((a[...,0]-a[...,1])**2+(a[...,1]-a[...,2])**2+(a[...,2]-a[...,0])**2)+3*(a[...,3]**2+a[...,4]**2+a[...,5]**2),0))
def env(S,V):
    b=np.zeros(S.shape[1],np.float32); w=np.zeros(S.shape[1],int); Sf=S.reshape(len(S),-1)
    for c in range(0,len(V),25): v=vm((V[c:c+25].astype(np.float32)@Sf).reshape(-1,S.shape[1],6)); k=v.argmax(0); x=v[k,np.arange(len(k))]; m=x>b; b[m]=x[m]; w[m]=c+k[m]
    return b,w
def spots(X,b,w,N,n=6,t=None,sep=150):
    o=[]
    for i in np.argsort(-b):
        if any(np.linalg.norm(X[i]-X[j])<sep for j in o): continue
        o.append(i)
        if len(o)==n: break
    return [dict(MPa=round(float(b[i])),at=X[i].round().astype(int).tolist(),case=N[w[i]],**({'t':round(float(t[i]))} if t is not None else {})) for i in o]
def static(s,O):
    places(s); print('   nodes read mid-plate',s.midok.sum(),'of',len(s.X),'; fits, mm',{k:{a:round(x,1) for a,x in v.items()} for k,v in s.fit.items()})
    ear=lambda X:(np.abs(X[:,1])>330)&(X[:,0]<260)&(X[:,2]<P['zl']+60)&(X[:,2]>P['zl']-60)
    for lab,(V,N),lim in (('M1',cases(s,91.7),180.),('M2',cases(s,141.4),180.),('M2, crank ears, swing relief open at 245 kNm',cases(s,141.4,245.),180.),('200 kN, crank ears, swing relief open',cases(s,200.,245.),LIM['once']),('raking',rakecases(s),180.),('200 kN once',cases(s,200.),LIM['once']),('roll-over',rollcases(s),LIM['once'])):
        i=pick(V); Vi=V[i]; Ni=[N[k] for k in i]; bm,wm=env(s.SM,Vi); bs,ws=env(s.S,Vi); I=s.ix
        if 'ears' in lab: bm=np.where(ear(s.Xm),bm,0); bs=np.where(ear(s.X),bs,0)
        elif lab in ('M1','M2','200 kN once') and True: O[lab+', crank ears with the swing force not capped']=dict(mid=spots(s.Xm,np.where(ear(s.Xm),bm,0),wm,Ni,2,s.tm)); print('    ears uncapped',O[lab+', crank ears with the swing force not capped']); bm=np.where(ear(s.Xm),0,bm); bs=np.where(ear(s.X),0,bs)
        f=lambda n:round(float(max(np.hypot(V[:,I[n+' r']],V[:,I[n+' y']]))*100)); sh=max(float(np.hypot(V[:,I[f'S{l}i r']]+V[:,I[f'S{l}o r']],V[:,I[f'S{l}i z']]+V[:,I[f'S{l}o z']]).max()*100) for l in 'LR'); un=max(abs((Vi@s.res)[:,:3]).max()/1e3,abs((Vi@s.res)[:,3:]).max()/1e6)
        O[lab]=dict(limit=round(lim),mid=spots(s.Xm,bm,wm,Ni,8,s.tm),surface=spots(s.X,bs,ws,Ni,5),kN=dict(upper=f('U'),lower=f('B'),upright=round(float(abs(V[:,I['B z']]).max()*100)),shoulder_side=round(sh),swing_cylinder=max(f('CL'),f('CR')))); print(f"  {lab}: limit {lim:.0f}; {O[lab]['kN']}; unbalanced {un:.2f}"); [print('     mid',x) for x in O[lab]['mid'][:5]]; [print('     surface',x) for x in O[lab]['surface'][:3]]; sys.stdout.flush()
# ------------------------------------------------------------------ vibration model with the yoke and the rake arm on the swing axis, cab and torso on the body
class Dyn2:
    def __init__(s,q,kh,kv,z,**_):
        g=s.g=D.geo(q); s.q=q; I=np.eye(10); C0=Y.C0
        def J(p,l):
            x=np.array([XP+p[0],p[2] if len(p)>2 else 0.,p[1]]); R=np.zeros((3,10))
            for k in range(10):
                d=I[k]; v=d[:3]+np.cross(d[3:6],x-C0)+np.cross([0,0,d[6]],x-[XP,0,0])
                for i,c in ((1,g['S']),(2,g['E']),(3,g['W'])):
                    if l>=i: r=np.asarray(p[:2])-c; v=v+(d[6+i]-(d[5+i] if i>1 else 0))*np.array([-r[1],0,r[0]])
                R[:,k]=v
            return R
        s.pt=Y.points(q,g)+[('yoke',YK.mass*1.05,np.array([YK.cg[0]/1e3,YK.cg[2]/1e3,YK.cg[1]/1e3])),('rake',RK['kg']*1.15,RK['park'][[0,2,1]])]; lv=dict(Y.LV,yoke=0,rake=0); s.J=[J(np.asarray(p),lv[b]) for b,_,p in s.pt]; M=sum(m*j.T@j for (_,m,_),j in zip(s.pt,s.J))+1e-3*np.eye(10)
        for mm,x in Y.UP2+Y.LO: j=np.stack([I[k][:3]+np.cross(I[k][3:6],x-C0) for k in range(10)],1); M=M+mm*j.T@j
        for a in range(3): M[3+a,3+a]+=sum(mm for mm,_ in Y.UP2+Y.LO)*.8
        K=np.zeros((10,10))
        for f in Y.FEET: j=np.stack([I[k][:3]+np.cross(I[k][3:6],np.array([*f,0])-C0) for k in range(10)],1); K+=j.T@np.diag([kh,kh,kv])@j
        K[6,6]+=Y.KSL/.65**2*(P['ear'][0]/1e3)**2*.87/.68; s.G=np.zeros((3,10)); s.kc=np.zeros(3)
        for i,(k,Jn) in enumerate(D.ORDER): a,_e=D.lever(g,k,Jn); s.G[i,7+i]=a; s.G[i,6+i]-=a if i else 0; s.kc[i]=Y.cylk(k,D.length(g,k))
        K+=s.G.T@np.diag(s.kc)@s.G; s.M,s.K=M,K; s.z=z; s.JD=J(g['D'],3); w2,V=Y.eigh(K,M); s.w=np.sqrt(np.maximum(w2,0)); s.V=V
    x=Y.Dyn.x; force=Y.Dyn.force
Y.UP2=[(m,x) for m,x in Y.UP]; ARMFIT='tight'; ARMSW=0.
for i in Y.MC['masses']:
    if i.get('slews') and i['name'].startswith(('brace','torso frame')): Y.UP2=[u for u in Y.UP2 if not np.allclose(u[1],np.array(i.get('pos_mine',i['pos']),float))]
def unitmap2(R,q,d,share):
    s=R; g=d.g; sh=share['S']; c=[]
    for e in np.eye(3): c.append(s.react(s.arm(ST.solve(q,[('tool',g['D'],e)],g),sh,ARMFIT),ARMSW,ARMFIT))
    for b,m,p in d.pt:
        for e in np.eye(3): v=s.own(e) if b=='yoke' else s.rake(e,np.array([p[0],p[2],p[1]])) if b=='rake' else s.arm(ST.solve(q,[(b,p,e)],g),sh,ARMFIT); c.append(s.react(v,ARMSW,ARMFIT))
    return np.stack(c,1)
def classes2(s):
    c=np.full(len(s.X),100.); t=np.where(s.t<150,s.t,80.); c[(s.d<t)]=100/1.12
    for (x,y),r,ax in [((0,0),P['rb'],2),(P['rk'],P['rkb'],2),((0,P['ear'][0]),P['ear'][3],2),((0,-P['ear'][0]),P['ear'][3],2),(P['sh'],P['rs'],1),(P['lf'],P['rl'],1)]:
        k=[0,1] if ax==2 else [0,2]; c[abs(np.hypot(s.X[:,k[0]]-x,s.X[:,k[1]]-y)-r)<1.]=125.
    c[s.d<.5*np.minimum(t,80.)]=1e6; return c
def life(s,O,var,fit,hours=3000.):
    global ARMFIT; ARMFIT=fit; Y.Dyn=Dyn2; Y.unitmap=unitmap2; places(s); cl=classes2(s); Q.classes=lambda R:cl; comp=Q.comps(s.S,s.N)
    o,T,pk,val=Q.life(s,var,comp=comp,hours=hours,verbose=False,full=True,ntop=400)
    # raking: 10 % of the time, one cycle in 25 s; 9 of 10 at 60 % of the force, range 1.15 x (package C). Swing reversals: 20 an hour at the 147 kNm hold (E)
    V,N=rakecases(s); V=V[[i for i,n in enumerate(N) if fit in n.split('pins ')[1:][0]]]; q0=V.mean(0); Vr=V[pick(V,120)]-q0; C=comp[:,pk]; r=np.abs(np.einsum('cu,una->cna',Vr,C)).max((0,2)); tq=np.zeros(len(s.names)); [tq.__setitem__(s.ix[f'S{l}{q} r'],-g*a/(2*.2845)/100) for l,g in (('L',1),('R',-1)) for q,a in (('i',IN),('o',1-IN))]; tq=s.react(tq,0,fit); assert abs(tq@s.res).max()<1e3*abs(tq).max(),abs(tq@s.res).max(); r2=np.abs(np.einsum('u,una->na',tq,C)).max(1)*294
    ny=hours*.1*3600/25; def_=lambda rg,c,n: n*Y.damage(np.array([0.,rg,0.]),c,1.35,False)
    dr=np.array([def_(1.15*x,cl[i],.1*ny)+def_(.6*1.15*x,cl[i],.9*ny) for x,i in zip(r,pk)]); ds=np.array([def_(x,cl[i],20*hours) for x,i in zip(r2,pk)]); D_=T+dr+ds; out=[]; seen=[]
    for i in np.argsort(-D_):
        x=s.X[pk[i]]
        if any(np.linalg.norm(x-y)<100 for y in seen): continue
        seen.append(x); out.append(dict(at=x.round().astype(int).tolist(),life_h=round(hours/max(D_[i],1e-9)),stress_reserve=round(float((1/max(D_[i],1e-9))**.2),2),cls=round(float(cl[pk[i]])),damage_cutting_raking_swinging=[round(float(a[i]),3) for a in (T,dr,ds)],rake_range=round(float(r[i]))))
        if len(out)==8: break
    # raking alone over all nodes, so nothing is missed by the ranking
    O[f'life {var}, pins {fit}']=out; print(f'  life {var}, pins {fit}:'); [print('     ',x) for x in out]; sys.stdout.flush()
PIN=dict(d=180.,lug=100.,B=105.)                                              # swing pins: diameter, half distance of the two lug plates, width of the spherical bearing
def pinunit(loose):
    """bending stress of a swing pin per 100 kN; loose: the lug reaction moves 1/6 of the lug's 65 mm outwards"""
    return 5e4*(PIN['lug']+(65/6 if loose else 0)-PIN['B']/4)/(math.pi/32*PIN['d']**3)
def smallpins(s,loose):
    """shoulder pin 160 mm (one a side, between inner and outer cheek) and lift base pin 120 mm (H's eye has 100: too thin here): MPa per 100 kN. The supports lie nearer to the load than the lug centres by the same shift that loads the lugs (Yoke.fit). Tight: load spread over the eye; loose: load gathered in half the eye width"""
    q=16 if loose else 8; h=s.fit['loose' if loose else 'tight']; f=lambda L,w,d,e:1e5*((L-2*e)/4-w/q)/(math.pi/32*d**3); Lf=(sum(P['yl'][1])-sum(P['yl'][0]))/2; return dict(shoulder=f(LS,111.,2*P['rs'],h['S']),lift=f(Lf,110.,120.,h['F']))
def torsolife(s,O,tag,var='nominal',hours=3000.):
    """life of the torso's lugs, plates, the frame piece and the two swing pins with the same vibration model. Loose pins in the torso: the two lug plates of a pair get 0.55/0.45 of the force instead of half each, taken as 1.10 on all torso stresses"""
    global ARMFIT,ARMSW; Y.Dyn=Dyn2; Y.unitmap=unitmap2; z=np.load(SC.parent/'fe'/f'yk_life_{tag}.npz'); q9,I=z['Q'],s.ix; nt=q9.shape[1]; th=np.arange(8)*np.pi/8
    # candidates: the 40 most stressed points of every plate under M2 at the three swings, weighted with their class
    nm=z['name'].astype(object); W=np.zeros(nt); Vm,_=cases(s,141.4); V9=-100*Vm[:,[I[n] for n in ('U r','U y','B r','B y','B z','CL r','CL y','CR r','CR y')]]; V9=V9[pick(V9,60)]
    for a in np.radians([0.,42.,-42.]):
        R9=np.eye(9); [R9.__setitem__((slice(i,i+2),slice(i,i+2)),np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])) for i in (0,2,5,7)]
        for v in (V9@R9)/100: W=np.maximum(W,abs(np.tensordot(v.astype(np.float32),q9,1)).max(1))
    W=W/z['cl']; ks=np.concatenate([np.nonzero(nm==g)[0][np.argsort(-W[nm==g])[:40]] for g in sorted(set(nm))]); q9=q9[:,ks]; nt=len(ks); cl=np.r_[z['cl'][ks],[160.]*6]; X=np.vstack([z['X'][ks],[[1450,0,P['zu']],[1450,0,P['zl']]],[[1900,g*284,3000] for g in (1,-1)],[[2440,g*440,2410] for g in (1,-1)]]); nm=np.r_[nm[ks],['upper swing pin','lower swing pin','shoulder pin L','shoulder pin R','lift base pin L','lift base pin R']]
    for fit in ('tight','loose'):
        ARMFIT=fit; Ds=[]; sp=smallpins(s,fit=='loose')
        for a in (0.,42.,-42.):
            ARMSW=a; ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a)); C=np.zeros((len(s.names),nt+6,8),np.float32); kf=1.1 if fit=='loose' else 1.
            for n,i,j in (('U',0,1),('B',2,3),('CL',5,6),('CR',7,8)): C[I[n+' r'],:nt]=-kf*(ca*q9[i]+sa*q9[j]); C[I[n+' y'],:nt]=-kf*(-sa*q9[i]+ca*q9[j])
            C[I['B z'],:nt]=-kf*q9[4]; k=pinunit(fit=='loose')
            for p,n in enumerate('UB'): C[I[n+' r'],nt+p]=k*np.cos(th); C[I[n+' y'],nt+p]=k*np.sin(th)
            for p,(a_,k_) in enumerate((('SL',sp['shoulder']),('SR',sp['shoulder']),('FL',sp['lift']),('FR',sp['lift']))):
                for q_ in 'io': C[I[f'{a_}{q_} r'],nt+2+p]=k_*np.cos(th); C[I[f'{a_}{q_} z'],nt+2+p]=k_*np.sin(th)
            Q.classes=lambda R:cl; Xk=s.X; s.X=X; o,T,pk,val=Q.life(s,var,comp=C,hours=hours,verbose=False,full=True,sel=np.arange(nt+6)); s.X=Xk; V,N=rakecases(s); V=V[[i for i,n in enumerate(N) if n.endswith('pins '+fit) and f'swing {int(a)},' in n.split('side')[1]]]; Vr=V-V.mean(0); r=np.abs(np.einsum('cu,una->cna',Vr,C)).max((0,2)); ny=hours*.1*3600/25; one=lambda x,c:Y.damage(np.array([0.,x,0.]),c,1.35,False)
            dr=np.array([.1*ny*one(1.15*x,c)+.9*ny*one(.69*x,c) for x,c in zip(r,cl)]); tq=np.zeros(len(s.names)); [tq.__setitem__(I[f'S{l}{q} r'],-g*w/(2*.2845)/100) for l,g in (('L',1),('R',-1)) for q,w in (('i',IN),('o',1-IN))]; r2=np.abs(np.einsum('u,una->na',s.react(tq,a,fit),C)).max(1)*294; ds=np.array([20*hours*one(x,c) for x,c in zip(r2,cl)]); Ds.append(T+dr+ds)
        Ds=np.array(Ds); m=Ds.mean(0); O[f'torso {tag} life {var}, pins {fit}']=o={}                 # a third of the time at each of 0, +42 and -42 deg; 'one_side_h' if it worked at the worst of them all the time
        for g in dict.fromkeys(nm): k=np.nonzero(nm==g)[0]; i=k[m[k].argmax()]; o[g]=dict(life_h=round(hours/max(m[i],1e-9)),stress_reserve=round(float(max(m[i],1e-9)**-.2),2),one_side_h=round(hours/max(Ds[:,k].max(),1e-9)),at=X[i].round().astype(int).tolist(),cls=round(float(cl[i])))
        print(f'  torso {tag}, {var}, pins {fit}'); [print('    ',g,v) for g,v in sorted(o.items(),key=lambda t:t[1]['life_h']) if v['stress_reserve']<1.4 or 'pin' in g]; sys.stdout.flush()
    ARMSW=0.
def forces(s):
    """from the yoke: columns U(r,y) B(r,y,z) CL(r,y) CR(r,y) as loads on the torso in machine axes, kN"""
    I=s.ix; nm=['U r','U y','B r','B y','B z','CL r','CL y','CR r','CR y']; o=[]
    for lab,(V,N) in (('M1',cases(s,91.7)),('M2',cases(s,141.4)),('M2, swing relief open',cases(s,141.4,245.)),('raking',rakecases(s)),('200 kN once',cases(s,200.)),('roll-over, arm',rollcases(s))):
        A=-100*V[:,[I[n] for n in nm]]; a=np.radians([float(n.split('swing ')[1].split(',')[0]) if 'swing ' in n and 'rake swing' not in n else float(n.split(', swing ')[1].split(',')[0]) if ', swing ' in n else 0. for n in N])
        for i,j in ((0,1),(2,3),(5,6),(7,8)): x,y=A[:,i].copy(),A[:,j].copy(); A[:,i]=x*np.cos(a)-y*np.sin(a); A[:,j]=x*np.sin(a)+y*np.cos(a)
        Kn=A/np.maximum(abs(A).max(0),1e-9); R=np.random.default_rng(1).normal(size=(300,9)); k=sorted(set((R@Kn.T).argmax(1).tolist())|set(Kn.argmax(0).tolist())|set(Kn.argmin(0).tolist())); o.append((lab,A[k],[N[i] for i in k]))
    (H/'yk_forces.json').write_text(json.dumps(dict(P={k:P[k] for k in ('zl','zu','he')},sets=[(l,np.round(a,1).tolist(),n) for l,a,n in o])))
if __name__=='__main__':
    t0=time.time(); tag=sys.argv[1]; YK=Yoke(tag); O=JD.setdefault(tag,{}); O['mass_kg']=round(YK.mass); O['centre_mm']=YK.cg.round().tolist(); print(tag,O['mass_kg'],'kg, centre',O['centre_mm'])
    if 'forces' in sys.argv: forces(YK); raise SystemExit
    if 'torsolife' in sys.argv: torsolife(YK,O,sys.argv[-1])
    if 'static' in sys.argv: static(YK,O)
    if 'life' in sys.argv:
        for v in [a for a in sys.argv[2:] if a in Y.VAR] or ['nominal']:
            for f in ('tight','loose'): life(YK,O,v,f)
    JD=json.load(open(FN)) if FN.exists() else {}; JD.setdefault(tag,{}).update(O); FN.write_text(json.dumps(JD,indent=1,default=float)); print(round(time.time()-t0),'s')
