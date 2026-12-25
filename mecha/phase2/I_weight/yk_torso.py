"""Third study: the fixed torso with its lugs for the swinging yoke AND the piece of the hip frame under it (x -2.25 to 3.40) with package A's real plates (frame_mesh.py, read only): slew ring, drum and deck hole taken out, deck closed, longitudinal and cross webs added under the torso. Shell model with package A's fe.py. The piece is clamped at both cut ends: leg forces and the bending of the whole frame are NOT in it.
Loads: bearing and swing cylinder forces of the yoke for every case of yk_check.py (swing force not capped), turned to 0 and +/-42 deg; cab roll loads as in ft_shell.py. Reading D-53: mid-plate, integration points at least the smaller of one thickness and half a thickness plus 12 mm from the line where plates of another plane or thickness meet; surface stress at the same points and at all points beside it.
Run: python yk_torso.py <mesh mm> <tag> [refined mm]. Writes results_yk_torso.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MECHA_SCRATCH']='/tmp/claude-0/s/358939643665/scratchpad/I'; sys.dont_write_bytecode=True; av=sys.argv[1:]; sys.argv=sys.argv[:1]
import json,math,time,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'A_legs_structure')); import frame_mesh as FM,fe; from fe import vm; fe.NT=1; sys.path.insert(0,str(H)); from scipy.spatial import cKDTree
YF=json.load(open(H/'yk_forces.json')); YP=YF['P']
MM=1e3; XP=1.45; ZL,ZU=YP['zl']/1e3,YP['zu']/1e3; T=dict(lug=.095,rib=.080,tower=.033,towerf=.075,nosef=.060,front=.050,side=.020,deck=.012,cross=.014,beam=.044,arm=.035,armw=.028,strip=.035,top=.012,anchor=.055,fdeck=.020,web=.025,wfl=.025,xweb=.020,deckf=.050,beamr=.065,rear=.030,back=.018,bulk=.036,nose=.035,tail=.030,side_n=.022,xwebr=.028)
if (H/'yk_torso_design.json').exists(): T.update(json.load(open(H/'yk_torso_design.json')))
LG=(YP['he']/2+2.5)/1e3+T['lug']/2; XA,XB=-2250.,3400.; DROP=('bracket','seat','catcher','deck inside','ring drum','ring gusset','bottom frame','continuation','yaw tray','bay web ring')
def pl(P,n,t,pts,**k): P.append(dict(name=n,t=t*MM,pts=[tuple(MM*v for v in p) for p in pts],**k))
X=lambda x,y0,y1,z0,z1:[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; Y=lambda y,x0,x1,z0,z1:[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; Z=lambda z,x0,x1,y0,y1:[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; mm=lambda pts:[tuple(MM*v for v in p) for p in pts]
def frame():
    o=[]
    for p in FM.plates():
        if 'pts' not in p or p['name'].startswith(DROP): continue
        q=FM.clip(FM.clip(list(p['pts']),0,XA,False),0,XB,True)
        if len(q)<3 or np.ptp(np.array(q),0).max()<30 or max(a[0] for a in q)<=XA+1 or min(a[0] for a in q)>=XB+1: continue
        a=np.array(q)
        if sum(np.ptp(a,0)<1)>1: continue
        up=p['name']=='stiffener' and a[:,2].min()>2000
        if up and a[:,0].min()<2600 and 1<abs(a[0,1])<360:
            if a[:,0].min()>0: continue
            r_=FM.clip(q,0,-1367.5,True); q=r_ if len(r_)>2 else q; a=np.array(q)                                     # stiffeners at y 0.35 give way to the new webs under the tower
        cu=[c for c in p.get('cuts',[]) if not (np.array(c)[:,2].min()>1700 and np.array(c)[:,1].min()<0)]      # openings for ring and crank closed
        ho=[h for h in p.get('holes',[]) if h[3]<900 and XA+200<h[0]<XB-200]; r=dict(name='F '+p['name'],t=p['t'],pts=q,cuts=cu,holes=ho)
        if abs(a[:,1]).max()<1: r['t']*=2; o.append(r); continue
        o.append(r); m=lambda c:[(x,-y,z) for x,y,z in c]; o.append(dict(name=r['name'],t=r['t'],pts=m(q),cuts=[m(c) for c in cu],holes=[(x,-y,z,r_,ax) for x,y,z,r_,ax in ho]))
    return o
def new(yt,xf):
    P=[]; zd=FM.ZT/MM; h=.26
    for s in (1,-1):
        pl(P,'N deck nose',T['nose'],Z(zd,.92,1.50,*sorted((0,s*.50)))); pl(P,'N deck insert',T['fdeck'],Z(zd,-1.3675,1.85,*sorted((0,s*1.045)))); pl(P,'N web under tower',T['web'],[(-1.3675,s*yt,zd-.09),(-1.16,s*yt,zd-h),(2.60,s*yt,zd-h),(2.60,s*yt,zd),(-1.3675,s*yt,zd)]); [pl(P,'N web flange',T['wfl'],Z(zd-h,-1.16,2.60,*sorted((s*(yt-.07),s*(yt+.07)))))]
        [pl(P,'N cross web' if x>-.6 else 'N cross web, rear',T['xweb'] if x>-.6 else T['xwebr'],X(x,*sorted((0,s*1.045)),zd-h,zd)) for x in (-.90,-.675,.50,xf)]; [pl(P,'N bulkhead insert',T['bulk'],X(x,*sorted((0,s*.74)),zd-h,zd)) for x in (1.23,1.43)]; pl(P,'N bulkhead insert, rear',.016,X(-1.3675,*sorted((0,s*.60)),zd-h,zd))
    pl(P,'N side doubler, cab side',T['side_n'],Y(1.045,-1.0,-.10,1.70,zd))
    return P
def torso():
    # nose: one casting G18NiMoCr3-6 +QT welded to the plates at x 0.50 and at the deck
    P=[]; z0,zd=FM.ZT/MM,2.45; zt=ZU+LG; yt=.262; xf=1.18; xr=-.675; c1,c2=-.575,.975; xl=.92; yo_=1.045
    for s in (1,-1):
        so=lambda a,b:sorted((s*a,s*b)); cut=lambda x,y0,y1,za,zb:[[(MM*x,s*MM*y,MM*z) for y,z in ((y0,za),(y1,za),(y1,zb),(y0,zb))]]
        pl(P,'nose tower side, ear pocket',T['towerf']-.021,Y(s*yt,1.02,xf,2.19,2.35)); pl(P,'nose tower side',T['towerf'],Y(s*yt,.50,xf,z0,zt)); pl(P,'tower plate',T['tower'],[(xr,s*yt,z0),(.50,s*yt,z0),(.50,s*yt,zt),(xr,s*yt,zd)]); pl(P,'side plate',T['side'],Y(s*yo_,xr,xf,z0,zd))
        for n,t,a,b in (('cab beam flange',T['strip'],xr,c1+.10),('torso deck',T['deck'],c1+.10,c2-.10),('cab beam flange',T['strip'],c2-.10,c2+.10),('nose deck',T['deckf'],c2+.10,xf)): pl(P,n,t,Z(zd,a,b,*so(yt,yo_)))
        [pl(P,'mount rib',.028,Y(s*.72,x-.10,x+.10,z0,zd)) for x in (c1,c2)]; [pl(P,'nose lug rib',T['rib'],[(xl,s*.185,za),(xf,s*.185,za),(1.245,s*.185,za),(1.245,s*.185,zb),(xf,s*.185,zb),(xl,s*.185,zb)]) for za,zb in ((z0,ZL+LG),(ZU-LG,ZU+LG))]
        for x in (c1-.10,c1+.10,c2-.10,c2+.10): pl(P,'cab beam web' if x>-.6 else 'cab beam web, rear',T['beam'] if x>-.6 else T['beamr'],X(x,*so(yt,yo_),z0,zd),cuts=cut(x,.37,.63,2.18,2.36))
        pl(P,'front plate',T['front'],X(xf,*so(yt,yo_),z0,zd),cuts=cut(xf,.275,.66,2.18,2.36))
        for y in (.345,.68): pl(P,'swing anchor',T['anchor'],Y(s*y,-.90,xr,z0,2.36))
        for z in (2.19,2.35): pl(P,'swing anchor',T['anchor'],Z(z,-.90,-.655,*so(.345,.68)),holes=[(-750.,s*600.,MM*z,45.,(0,0,1))])
    pl(P,'nose front',T['nosef'],X(xf,-yt,yt,z0,zt)); pl(P,'tower back',T['back'],[(xr,-yt,zd),(xr,yt,zd),(.50,yt,zt),(.50,-yt,zt)]); pl(P,'rear plate',T['rear'],X(xr,-yt,yt,z0,zd)); pl(P,'cross plate',T['cross'],X(.50,-yt,yt,z0,zt))
    ex=[(XP+.20*math.cos(a),.20*math.sin(a)) for a in np.linspace(-1.2,1.2,11)]
    for z in (ZL-LG,ZL+LG,ZU-LG,ZU+LG): pl(P,'nose lug tail',T['tail'],Z(z,.50,xl,-yt,yt)); pl(P,'nose lug',T['lug'],[(xl,-yt,z),(xf,-yt,z)]+[(x,y,z) for x,y in ex]+[(xf,yt,z),(xl,yt,z)],holes=[(MM*XP,0,MM*z,90.,(0,0,1))])
    for x,yo in ((c1,1.87),(c2,1.65)):
        a=x-.10; b=x+.10
        for xx in (a,b): pl(P,'cab outrigger',T['armw'],[(xx,yo_,z0),(xx,yo,z0+.10),(xx,yo,zd),(xx,yo_,zd)])
        pl(P,'cab outrigger',T['arm'],Z(zd,a,b,yo_,yo)); pl(P,'cab outrigger',T['arm'],[(a,yo_,z0),(b,yo_,z0),(b,yo,z0+.10),(a,yo,z0+.10)]); pl(P,'cab outrigger',T['armw'],[(a,yo,z0+.10),(b,yo,z0+.10),(b,yo,zd),(a,yo,zd)])
    return P,yt,xf
def forces(): return [(l,np.array(a),n) for l,a,n in YF['sets']]      # written by: python yk_check.py <tag> forces
CN=[(-.575,.55),(-.575,1.75),(.975,.55),(.975,1.55)]
def report(m,S,sets,O):
    n_=[]; ax=[]
    for c in m.E: q=m.X[c[:len(c)//2]]; v=np.cross(q[1]-q[0],q[2]-q[0]); v/=np.linalg.norm(v); v*=np.sign(v[np.argmax(abs(v))]); n_.append(v)
    n_=np.array(n_); info={}
    for c,v,p in zip(m.E,n_,m.pl):
        for q in c: info.setdefault(q,{})[p]=v
    key={}; J=set(); Bo=set()
    for c,v,p in zip(m.E,n_,m.pl):
        for q in c:
            if q in key: 
                if abs(key[q][0]@v)<.99 or abs(key[q][1]-m.t[p])>.1: J.add(q)
            else: key[q]=(v,m.t[p])
    for p in m.P:
        for x,y,z,r,a in p.get('holes',[]): d=m.X[m.used]-[x,y,z]; a=np.array(a,float); h=abs(d@a); rr=np.linalg.norm(np.cross(d,a),axis=1); b_=set(m.used[(h<2)&(abs(rr-r)<3)].tolist()); J|=b_; Bo|=b_ if m.names[m.P.index(p)] in ('nose lug','swing anchor') else set()
    jx=m.X[np.array(sorted(J))]; ip=[]                                  # approximate places of the integration points
    g=.57735; w=[np.array([(1-a*g)*(1-b*g),(1+a*g)*(1-b*g),(1+a*g)*(1+b*g),(1-a*g)*(1+b*g)])/4 for b in (-1,1) for a in (-1,1)]
    for c in m.E:
        q=m.X[c[:len(c)//2]]; ip.append(np.array([k@q for k in w]) if len(q)==4 else np.array([(4*q[i]+q[(i+1)%3]+q[(i+2)%3])/6 for i in (0,1,2,2)]))
    ip=np.array(ip); te=m.t[m.pl]; dist=cKDTree(np.vstack([jx]+[ (jx[:0])])).query(ip.reshape(-1,3))[0].reshape(ip.shape[:2]); ok=dist>=np.minimum(te,te/2+12)[:,None]-.5; pn=np.array(m.names)[m.pl]; grp=sorted(set(map(str,pn)))
    # for the life count (yk_check.py <tag> torsolife <this tag>): normal stress in 8 directions of both faces under the 9 unit loads of the yoke
    W_=np.array(sorted(J-Bo)); dw,iw=cKDTree(m.X[W_]).query(ip.reshape(-1,3)); db=cKDTree(m.X[np.array(sorted(Bo))]).query(ip.reshape(-1,3))[0]; t_=np.repeat(te,4); f=np.where(np.repeat([str(x).startswith('nose') for x in pn],4),1.,np.minimum(1,(25/t_)**.2));      # the nose (lugs, ribs, front, tower sides ahead of x 0.50) is one casting: no weld, class as for the yoke
    ne=np.repeat(n_,4,0)
    off=np.array([max([m.t[p]/2 for p,v in info[W_[i]].items() if abs(v@e)<.99] or [0.]) for i,e in zip(iw,ne)])      # the weld toe is half the crossing plate's thickness away from the line where the middle planes cross (weld leg not counted)
    dw=dw-off; cl=np.where(dw<t_,100/1.12*f,125.); cl[dw<.4*t_]=1e6; bo=(db<.6*t_)&(dw>=.4*t_); cl[bo]=np.minimum(cl[bo],125.); th=np.arange(8)*np.pi/8; Cq=np.stack([np.cos(th)**2,np.sin(th)**2,2*np.sin(th)*np.cos(th)]); k=np.nonzero(cl<1e5)[0]
    q9=S[:9][:,:,:,[0,2]][...,[0,1,3]].transpose(0,1,2,3,4); q9=np.einsum('unpfc,ca->unpfa',q9,Cq).reshape(9,-1,2,8)[:,k]; np.savez(fe.SCR/f'yk_life_{TAG}.npz',Q=q9.reshape(9,-1,8).astype(np.float32),cl=np.repeat(cl[k],2),X=np.repeat(ip.reshape(-1,3)[k],2,0),t=np.repeat(t_[k],2),name=np.repeat(np.repeat(pn,4)[k],2).astype(str))
    for lab,lim,V,N in sets:
        bm=np.zeros(ok.shape); wm=np.zeros(ok.shape,int); bs=np.zeros(ok.shape); 
        for i,v in enumerate(V): q=vm(np.tensordot(v,S,1)); x=q[:,:,1]>bm; bm[x]=q[:,:,1][x]; wm[x]=i; bs=np.maximum(bs,q[:,:,[0,2]].max(2))
        O[lab]={}
        for g in grp:
            e=np.nonzero(pn==g)[0]; k=ok[e]; b=np.where(k,bm[e],0); i=np.unravel_index(b.argmax(),b.shape); O[lab][g]=dict(mid=round(float(b.max())),surface_there=round(float(bs[e][i])),surface_any=round(float(bs[e].max())),mid_any=round(float(bm[e].max())),limit=round(lim(g)),at=ip[e[i[0]],i[1]].round().tolist(),case=N[wm[e[i[0]],i[1]]])
        print(f' {lab}'); [print(f"    {g:18s} mid {r['mid']:4d} surface beside {r['surface_there']:4d} peak {r['surface_any']:4d} limit {r['limit']} at {r['at']} {r['case'][:95]}") for g,r in sorted(O[lab].items(),key=lambda t:-t[1]['mid']/t[1]['limit'])[:9]]
if __name__=='__main__':
    t0=time.time(); SZ=float(av[0]); tag=TAG=av[1]; rf=float(av[2]); TP,yt,xf=torso(); N=new(yt,xf); F=frame(); P=N+TP+F
    bx=[(600,1700,-330,330,2100,2350),(600,1700,-330,330,2900,3200),(-920,-630,320,720,2100,2400),(-920,-630,-720,-320,2100,2400),(1030,1215,-720,720,2100,2570)]; m=fe.Model(P,SZ,refine=[(b,rf) for b in bx]); xx=m.X[m.used,0]; bc=[(n,d) for n in m.used[(abs(xx-XA)<.5)|(abs(xx-XB)<.5)] for d in (1,2,3)]; ix={}; e=np.eye(3)
    pn=np.array(m.names)[m.pl]; kg={g:round(float((m.A*m.t[m.pl])[pn==g].sum()*7.85e-6)) for g in sorted(set(map(str,pn)))}; old=sum(p_['t']*0 for p_ in P); print(len(m.E),'elements',len(m.used),'nodes; torso',sum(v for k,v in kg.items() if k[:2] not in ('F ','N ')),'kg, new in frame',sum(v for k,v in kg.items() if k[:2]=='N '),'kg',kg,round(time.time()-t0),'s',flush=True)
    def st(n,ns,p,f): ix[n]=len(m.steps); m.step(n,[m.spread(ns,p,f)])
    for k,z,d in (('U',ZU,'xy'),('B',ZL,'xyz')): ns=m.on('nose lug',fn=lambda x:(abs(np.hypot(x[:,0]-MM*XP,x[:,1])-90)<3)&(abs(x[:,2]-MM*z)<125)); [st(f'{k} {c}',ns,(MM*XP,0,MM*z),e['xyz'.index(c)]*1e5) for c in d]
    for l,s in (('CL',1),('CR',-1)): ns=m.on('swing anchor',fn=lambda x:(abs(np.hypot(x[:,0]+750,x[:,1]-s*600)-45)<3)); [st(f'{l} {c}',ns,(-750.,s*600.,2270.),e['xyz'.index(c)]*1e5) for c in 'xy']
    Ps,Sh=997*1.2,363*1.2; cab_=dict(dead=[],left=[],forward=[])          # package D, as in ft_shell.py: pull and shear at a cab corner x 1.2; a push right or back is the exact opposite of left or forward
    for j,(x,y) in enumerate(CN):
        ns=m.on(['torso deck.*','cab beam flange','cab outrigger'],(MM*x-110,MM*x+110,MM*y-110,MM*y+110,2449,2451)); g=lambda *f:m.spread(ns,(MM*x,MM*y,2450.),np.array(f)*1e3); q=809/1209
        cab_['dead'].append(g(0,0,-2.304*9.81/4)); cab_['left'].append(g(0,Sh,-np.sign(y-1.15)*Ps*(1.2 if x>0 else 1.))); cab_['forward'].append(g(Sh*q,0,-np.sign(x-.2)*Ps*q))
    for n,l in cab_.items(): ix['cab '+n]=len(m.steps); m.step('cab '+n,l)
    S,U=m.read(f'yk_torso_{tag}') if 'read' in av else m.run(f'yk_torso_{tag}',bc); assert list(ix)[:9]==['U x','U y','B x','B y','B z','CL x','CL y','CR x','CR y']; print('solved',round(time.time()-t0),'s',flush=True); n=len(ix); cols=['U x','U y','B x','B y','B z','CL x','CL y','CR x','CR y']; cab=np.zeros(n)
    cab[ix['cab dead']]=1.
    yl=lambda g:(860 if g.startswith('cab ') else 650)/1.21; sets=[]
    for lab,A,Nn in forces(): V=np.tile(cab,(len(A),1)); V[:,[ix[c] for c in cols]]+=A/100; sets.append((lab,(lambda g:180.) if lab[:2] in ('M1','M2','ra') else yl,V,Nn))
    r=[];rn=[]
    for nm,k,v_ in (('cab pushed left','left',1),('cab pushed right','left',-1),('cab pushed forward','forward',1),('cab pushed back','forward',-1)): v=cab.copy(); v[ix['cab '+k]]=v_; r.append(v); rn.append(nm)
    sets.append(('roll-over, cab',yl,np.array(r),rn)); O={'kg':kg,'mesh':[SZ,rf]}; report(m,S,sets,O)
    fn=H/'results_yk_torso.json'; J=json.load(open(fn)) if fn.exists() else {}; J[tag]=O; fn.write_text(json.dumps(J,indent=1,default=float)); print(round(time.time()-t0),'s')
