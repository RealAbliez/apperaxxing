"""Fixed torso, option A: shell models of (1) the fixed torso with its two pairs of lugs for the swing post, welded to the hip frame deck, and (2) the swing post that carries boom and lift cylinders. Package A's shell tool (fe.py) and package H's arm geometry, read only.
Limits unchanged: 180 MPa for M2 (mid-plate and plate face, as package A judges its torso), yield/1.21 = 537 for 200 kN once and for the roll-over. Peaks within one plate thickness of a weld toe or pin edge are not excluded.
The deck is taken as rigid (optimistic), so the deck and the bulkheads under it are NOT proven. Run: python ft_shell.py torso|post [mesh mm]. About 2-5 min each. Writes results_ft_shell.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MECHA_SCRATCH']='/tmp/claude-0/s/358939643665/scratchpad/I'; sys.dont_write_bytecode=True
import json,math,pathlib,time,numpy as np; argv=sys.argv[1:]; sys.argv=sys.argv[:1]; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'A_legs_structure')); import fe; fe.NT=1; from fe import vm
sys.path.insert(0,str(H)); import ft_arm as FA; D=FA.D; XP=1.45; RP=1.90-XP; FA.setx(XP); rad=math.radians; ZL,ZU=2.28,2.98; YS=.2895      # post axis; levels of the lower and upper lug pair; |y| of the shoulder bosses
W=[('boom',2473*.93,'S',(1.297,0)),('stick',1169,'E',(.106,.12)),('hitch',613,'W',(0,.156)),('cut',3650,'W',(1.275,.1)),('cyl',684*.9+592*.9,'S',(.8,.3)),('tilt',281*.9,'E',(.3,.3)),('hose',310,'S',(1.3,.3))]
def cases(F):
    """pin forces on the post, kN, all of package H's poses, tool force F in 12 x 5 directions, up to all of it sideways (the swing relief would cap that at about 57 kN; packages A and H do not count on it, nor do I). r from the post axis"""
    o=[]
    for nm,q in D.POSES.items():
        q=tuple(q); g=D.geo(q); a=dict(S=q[0],E=q[1],W=q[2]); sh=D.S; dr=g['D']; b,l=g['lift']; e=(l-b)/np.hypot(*(l-b)); lev=(l-sh)[0]*e[1]-(l-sh)[1]*e[0]; Wt=[(m*D.G,D.loc(g[j],a[j],p)) for _,m,j,p in W]
        for si in (-1,-.7,0,.7,1):
            Fy=F*si; Fp=math.sqrt(F*F-Fy*Fy)
            for t in np.radians(np.arange(0,360,30)):
                f=Fp*np.array([math.cos(t),math.sin(t)]); d=dr-sh; M=d[0]*f[1]-d[1]*f[0]; Q=f.copy()
                for w,p in Wt: Q[1]-=w; M-=w*(p-sh)[0]
                fc=-M/lev; Rs=Q+fc*e; dx=-Fy*d[0]/(2*YS); dz=-Fy*d[1]/(2*YS)                   # push of the lift cylinders on the boom; couples from the sideways force across the two bosses
                V=Rs[1]-fc*e[1]; My=Rs[1]*sh[0]-Rs[0]*(sh[1]-ZL)-fc*(e[1]*b[0]-e[0]*(b[1]-ZL)); Hu=My/(ZU-ZL); Hx=Rs[0]-fc*e[0]; Yu=Fy*(dr[1]-ZL)/(ZU-ZL)
                o.append(dict(n=f'{nm}, {math.degrees(t):.0f} deg, side {Fy:.0f} kN',L=(Rs[0]/2+dx,Rs[1]/2-dz),R=(Rs[0]/2-dx,Rs[1]/2+dz),y=Fy,lift=(-fc*e[0]/2,-fc*e[1]/2),up=(Hu,Yu),lo=(Hx-Hu if False else Hx+(-Hu),Fy-Yu),V=V,T=Fy*dr[0]))
                k=o[-1]; k['up']=(-Hu,Yu); k['lo']=(Hx+Hu,Fy-Yu)                               # forces the post puts on the torso's lugs: a push up at the tool turns the post top backwards
    return o
MM=1e3
def Pl(P,n,t,pts,**k): P.append(dict(name=n,t=t*MM,pts=[tuple(MM*v for v in p) for p in pts],**k))
X=lambda x,y0,y1,z0,z1:[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; Y=lambda y,x0,x1,z0,z1:[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; Z=lambda z,x0,x1,y0,y1:[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
def torso():
    P=[]; z0,zd,zt=2.13,2.45,3.075; yt=.30; xf=1.22; xr=-.69; c1,c2=-.575,.975; lt=.065; xl=.95; tw=.020; T=dict(tower=.025,front=.030,side=.020,deck=.012,cross=.012,beam=.030,arm=.035,armw=.028,strip=.035)
    for s in (1,-1):
        Pl(P,'tower plate',T['tower'],[(xr,s*yt,z0),(xf,s*yt,z0),(xf,s*yt,zt),(.55,s*yt,zt),(xr,s*yt,zd)]); Pl(P,'side plate',T['side'],Y(s*1.05,xr,xf,z0,zd)); [Pl(P,n,t,Z(zd,a,b,*sorted((s*yt,s*1.05)))) for n,t,a,b in (('torso deck',T['deck'],xr,c1-.10),('cab beam flange',T['strip'],c1-.10,c1+.10),('torso deck',T['deck'],c1+.10,c2-.10),('cab beam flange',T['strip'],c2-.10,c2+.10),('torso deck',T['deck'],c2+.10,xf))]; Pl(P,'mount rib',.025,Y(s*.55,c1-.10,c1+.10,2.41,zd)) if False else None; [Pl(P,'mount rib',.028,Y(s*.72,x-.10,x+.10,z0,zd)) for x in (c1,c2)]; [Pl(P,'lug rib',.055,[(xl,s*.19,za),(xf,s*.19,za),(1.31,s*.19,za),(1.31,s*.19,zb),(xf,s*.19,zb),(xl,s*.19,zb)]) for za,zb in ((z0,ZL+.095),(ZU-.095,ZU+.095))]
        for x in (c1-.10,c1+.10,c2-.10,c2+.10): 
            Pl(P,'cab beam web',T['beam'],X(x,*sorted((s*yt,s*1.05)),z0,zd),cuts=[[(MM*x,s*MM*y,MM*z) for y,z in ((.38,2.20),(.62,2.20),(.62,2.41),(.38,2.41))]])
        Pl(P,'rear plate',.020,X(xr,*sorted((s*yt,s*1.05)),z0,zd),cuts=[[(MM*xr,s*MM*y,MM*z) for y,z in ((.38,2.20),(.62,2.20),(.62,2.41),(.38,2.41))]])
        Pl(P,'front plate',T['front'],X(xf,*sorted((s*yt,s*1.05)),z0,zd),cuts=[[(MM*xf,s*MM*y,MM*z) for y,z in ((.36,2.18),(.66,2.18),(.66,2.41),(.36,2.41))]])
    Pl(P,'front plate',T['front'],X(xf,-yt,yt,z0,zt)); Pl(P,'tower back',.012,[(xr,-yt,zd),(xr,yt,zd),(.55,yt,zt),(.55,-yt,zt)]); Pl(P,'rear plate',.020,X(xr,-yt,yt,z0,zd)); Pl(P,'cross plate',T['cross'],X(.55,-yt,yt,z0,zt))
    ex=[(XP+.19*math.cos(a),.19*math.sin(a)) for a in np.linspace(-1.25,1.25,9)]
    for z in (ZL-.095,ZL+.095,ZU-.095,ZU+.095): Pl(P,'lug tail',.016,Z(z,.55,xl,-yt,yt)); Pl(P,'lug',lt,[(xl,-yt,z),(xf,-yt,z)]+[(x,y,z) for x,y in ex]+[(xf,yt,z),(xl,yt,z)],holes=[(MM*XP,0,MM*z,85.,(0,0,1))])
    Pl(P,'tower top',.012,Z(zt,.55,xf,-yt,yt)) if abs(zt-(ZU+.095))>.02 else None
    for x,yo in ((c1,1.87),(c2,1.65)):                                      # front beam ends at y 1.65: package G's L2 hip cylinder needs the room at 35 deg yaw. Cab outriggers, box beams from the side plate to the outer cab corner, S960
        a=x-.10; b=x+.10
        for xx in (a,b): Pl(P,'cab outrigger',T['armw'],[(xx,1.05,z0),(xx,yo,z0+.10),(xx,yo,zd),(xx,1.05,zd)])
        Pl(P,'cab outrigger',T['arm'],Z(zd,a,b,1.05,yo)); Pl(P,'cab outrigger',T['arm'],[(a,1.05,z0),(b,1.05,z0),(b,yo,z0+.10),(a,yo,z0+.10)]); Pl(P,'cab outrigger',T['armw'],X(a,yo,yo,z0+.1,zd) if False else [(a,yo,z0+.10),(b,yo,z0+.10),(b,yo,zd),(a,yo,zd)])
    return P,z0
def report(m,S,name,sets,O):
    pn=np.array(m.names)[m.pl]; grp=sorted(set(map(str,pn))); own={}      # 'clear': mid-plate, without the row of elements that touches a joint with another plate or a pin hole (about half a thickness plus 12 mm, package H's rule)
    for c,p in zip(m.E,m.pl):
        for q in c: own.setdefault(q,set()).add(p)
    hol=[(np.array(h[:3]),h[3],np.array(h[4],float)) for p in m.P for h in p.get('holes',[])]; at=lambda q:any(abs((m.X[q]-c)@a)<3 and abs(np.linalg.norm(np.cross(m.X[q]-c,a))-r_)<3 for c,r_,a in hol); clr=np.array([not any(len(own[q])>1 or at(q) for q in c) for c in m.E])
    for lab,lim,cs in sets:
        b={g:[0,0,'',None,0.] for g in grp}
        for nm,v in cs:
            s=np.tensordot(v,S,1); q=vm(s); mid=q[:,:,1].max(1); face=q[:,:,[0,2]].max((1,2))
            for g in grp:
                e=np.nonzero(pn==g)[0]; i=e[np.argmax(face[e])]; b[g][0]=max(b[g][0],float(mid[e].max()))
                ec=e[clr[e]]; b[g][4]=max(b[g][4],float(mid[ec].max()) if len(ec) else 0.)
                if face[i]>b[g][1]: b[g][1:4]=[float(face[i]),nm,m.cen[i].round().tolist()]
        O[lab]={g:dict(clear_mid=round(v[4]),mid=round(v[0]),face=round(v[1]),limit=lim(g),case=v[2],at=v[3]) for g,v in b.items()}
        for g,v in sorted(b.items(),key=lambda t:-t[1][1]): print(f"  {lab}: {g:16s} clear of joints {v[4]:4.0f} mid {v[0]:5.0f} face {v[1]:5.0f} limit {lim(g):.0f} {'FAIL' if v[4]>lim(g) else 'ok H, over A' if max(v[0],v[1])>lim(g) else 'ok'}  at {v[3]} {v[2]}")
    kg={g:round(float((m.A*m.t[m.pl])[pn==g].sum()*7.85e-6)) for g in grp}; O['kg']=kg; O['total_kg']=sum(kg.values()); print('  kg',kg,sum(kg.values()),'nodes',len(m.used),flush=True)
def extreme(C,keys):
    K=np.array([sum((list(np.atleast_1d(c[k])) for k in keys),[]) for c in C]); K=K/np.abs(K).max(0); R=np.random.default_rng(1).normal(size=(300,K.shape[1])); return sorted(set((R@K.T).argmax(1).tolist())|set(np.abs(K).argmax(0).tolist()))
if __name__=='__main__':
    what=argv[0]; SZ=float(argv[1]) if len(argv)>1 else 60.; t0=time.time(); fn=H/'results_ft_shell.json'; O={}; e=np.eye(3); yl=lambda g:(860 if g.startswith('cab ') else 650)/1.21
    if what=='torso':
        P,z0=torso(); m=fe.Model(P,SZ); bc=[(n,d) for n in m.used[np.abs(m.X[m.used,2]-MM*z0)<.5] for d in (1,2,3)]; ix={}
        def st(n,ns,p,f): ix[n]=len(m.steps); m.step(n,[m.spread(ns,p,f)])
        for k,z in (('up',ZU),('lo',ZL)):
            ns=m.on('lug',fn=lambda x:(abs(np.hypot(x[:,0]-MM*XP,x[:,1])-85)<3)&(abs(x[:,2]-MM*z)<110)); [st(f'{k}{"xyz"[i]}',ns,(MM*XP,0,MM*z),e[i]*1e5) for i in range(3)]
        cn=[(-.575,.55),(-.575,1.75),(.975,.55),(.975,1.55)]
        for j,(x,y) in enumerate(cn): ns=m.on(['torso deck','cab beam flange','cab outrigger'],(MM*x-110,MM*x+110,MM*y-110,MM*y+110,2449,2451)); [st(f'c{j}{"xyz"[i]}',ns,(MM*x,MM*y,2450.),e[i]*1e5) for i in range(3)]
        S,U=m.run(f'ft_torso{SZ:.0f}',bc); n=len(ix)
        def arm(c,k=1.): v=np.zeros(n); v[ix['upx']],v[ix['upy']]=c['up'][0]/100*k,c['up'][1]/100*k; v[ix['lox']],v[ix['loy']],v[ix['loz']]=c['lo'][0]/100*k,c['lo'][1]/100*k,c['V']/100*k; return v
        cab=np.zeros(n); 
        for j in range(4): cab[ix[f'c{j}z']]=-2.304*9.81/4/100
        sets=[]
        for lab,F,l in (('M2',141.4,lambda g:180.),('200 kN once',200.,yl)): C=cases(F); sets.append((lab,l,[(C[i]['n'],arm(C[i])+cab) for i in extreme(C,('up','lo','V'))])); O[lab+' lug force kN']=[round(max(math.hypot(*c['up']) for c in C)),round(max(math.hypot(*c['lo']) for c in C))]
        r=[]; Ps,Sh=997*1.2,363*1.2                                        # package D: pull and shear at a cab corner, 1.2 for over-strength; lengthways the 1.55 m lever over 1.55 m of corner spacing and 668 kN (10 mm wall)
        for nm,d in (('cab pushed to the left',(0,1)),('cab pushed to the right',(0,-1)),('cab pushed forward',(1,0)),('cab pushed back',(-1,0))):
            v=cab.copy(); q=1. if d[1] else 809/1209
            for j,(x,y) in enumerate(cn): s=(np.sign(y-1.15) if d[1] else np.sign(x-.2)); v[ix[f'c{j}x']]+=d[0]*Sh*q/100; v[ix[f'c{j}y']]+=d[1]*Sh*q/100; v[ix[f'c{j}z']]+=-(d[0]+d[1])*s*Ps*q*(1.2 if d[1] and x>0 else 1.)/100
            r.append((nm,v))
        for nm,d in (('arm thrown to the left',1),('arm thrown to the right',-1)):   # the arm's share, 10 of 22 t, of package D's 3.2 MN at the slew joint, at the arm's own centre 1.2 m ahead of the post and 1.6 m above the lower lug
            f=3200*10/22; hu=f*1.6/(ZU-ZL); v=cab.copy(); v[ix['upy']]+=d*hu/100; v[ix['loy']]+=d*(f-hu)/100; r.append((nm,v))
        v=cab.copy(); f=3400*10/22; hu=f*1.2/(ZU-ZL); v[ix['loz']]+=f/100; v[ix['upx']]-=hu/100; v[ix['lox']]+=hu/100; r.append(('arm thrown up',v)); sets.append(('roll-over',yl,r))
    else:
        P=[]; b=(2.44-XP,2.41); t=dict(ci=.075,co=.050,eye=.120,web=.055,rib=.060,lift=.060,floor=.030,inn=.060); r0=.215; rr_=2.29-XP; r1=b[0]+.12; zb_,zt_=2.19,3.06
        for s in (1,-1):
            for y,tc in ((.185,t['ci']),(.4255,t['co'])):
                arc=[(XP+RP+.215*math.cos(a),3.0+.215*math.sin(a)) for a in np.linspace(-.6,math.pi*.72,10)]; Pl(P,'post cheek',tc,[(XP+r0,s*y,zb_),(XP+rr_,s*y,zb_),(XP+rr_,s*y,2.62)]+[(x,s*y,z) for x,z in arc]+[(XP+r0,s*y,zt_)],holes=[(MM*(XP+RP),s*MM*y,3000.,80.,(0,1,0))])
            for y in (.35,.53): Pl(P,'lift lug',t['lift'],Y(s*y,XP+rr_,XP+r1,2.27,2.56),holes=[(MM*(XP+b[0]),s*MM*y,MM*b[1],55.,(0,1,0))])
            Pl(P,'side web',.030,Y(s*.53,XP+r0,XP+rr_,zb_,2.56)); Pl(P,'post floor',t['floor'],Z(2.56,XP+.50,XP+rr_,*sorted((s*.4255,s*.53))))
        Pl(P,'post rib',t['rib'],X(XP+rr_,-.53,.53,zb_,2.62)); Pl(P,'post web',t['web'],X(XP+r0,-.53,.53,zb_,zt_)) ; Pl(P,'post floor',t['floor'],Z(zb_,XP+r0,XP+rr_,-.53,.53)); Pl(P,'lift tie',.040,X(XP+r1,-.35,.35,2.27,2.50)); Pl(P,'post floor',t['floor'],Z(2.27,XP+rr_,XP+r1,-.35,.35)); Pl(P,'post web',.030,Y(0,XP+r0,XP+rr_,zb_,2.62))
        ex=[(XP-.20*math.cos(a),-.20*math.sin(a)) for a in np.linspace(-1.15,1.15,9)]
        for z in (ZL,ZU): Pl(P,'eye plate',t['eye'],[(x,y,z) for x,y in ex]+[(XP+r0,-.185,z),(XP+r0,.185,z)],holes=[(MM*XP,0,MM*z,85.,(0,0,1))]); Pl(P,'eye plate in the post',t['inn'],Z(z,XP+r0,XP+rr_,-.185,.185)) if z==ZL else Pl(P,'eye plate in the post',t['inn'],[(XP+r0,-.4255,2.76),(XP+.46,-.4255,2.76),(XP+.46,.4255,2.76),(XP+r0,.4255,2.76)])
        for z0_,z1_ in ((ZL,ZL+.10),(ZU-.10,ZU)): [Pl(P,'eye rib',.035,[(XP+r0,s*.13,z0_),(XP+.10 ,s*.13,z0_),(XP+r0,s*.13,z1_)] if z0_==ZL else [(XP+r0,s*.13,z1_),(XP+.10,s*.13,z1_),(XP+r0,s*.13,z0_)]) for s in (1,-1)] if False else None
        m=fe.Model(P,SZ); ix={}
        def st(n,ns,p,f,M=(0,0,0)): ix[n]=len(m.steps); m.step(n,[m.spread(ns,p,f,M)])
        for s,k in ((1,'L'),(-1,'R')):
            ns=m.on('post cheek',fn=lambda x:(abs(np.hypot(x[:,0]-MM*(XP+RP),x[:,2]-3000)-80)<3)&(x[:,1]*s>0)); [st(f's{k}{"xyz"[i]}',ns,(MM*(XP+RP),s*MM*YS,3000.),e[i]*1e5) for i in range(3)]
            ns=m.on('lift lug',fn=lambda x:(abs(np.hypot(x[:,0]-MM*(XP+b[0]),x[:,2]-MM*b[1])-55)<3)&(x[:,1]*s>300)); [st(f'l{k}{"xyz"[i]}',ns,(MM*(XP+b[0]),s*440.,MM*b[1]),e[i]*1e5) for i in (0,2)]
        for k,z in (('up',ZU),('lo',ZL)): ns=m.on('eye plate',fn=lambda x:(abs(np.hypot(x[:,0]-MM*XP,x[:,1])-85)<3)&(abs(x[:,2]-MM*z)<5)); [st(f'{k}{"xyz"[i]}',ns,(MM*XP,0,MM*(ZU if k=='up' else ZL)),e[i]*1e5) for i in range(3)]
        ns=m.on('post cheek',(-1e4,1e4,-1e4,1e4,MM*2.19,MM*2.45)); st('crank',ns,(MM*XP,0,2500.),(0,0,0),(0,0,1e8))
        S,U=m.run(f'ft_post{SZ:.0f}'); n=len(ix); res=np.array([m.resultant(k) for k in range(n)]); worst=0; sets=[]
        for lab,F,l in (('M2',141.4,lambda g:180.),('200 kN once',200.,yl)):
            C=cases(F); q=[]
            kh=dict([('M2',1565),('200 kN once',2119)])[lab]/max(max(math.hypot(*c['L']),math.hypot(*c['R'])) for c in C); O[lab+' raised to package H by']=round(kh,3)
            for i in extreme(C,('L','R','y','lift','up','lo')):
                c={k:(tuple(kh*x for x in w) if isinstance(w,tuple) else kh*w if not isinstance(w,str) else w) for k,w in C[i].items()}; v=np.zeros(n)
                for k in 'LR': v[ix[f's{k}x']],v[ix[f's{k}z']]=c[k][0]/100,c[k][1]/100; v[ix[f's{k}y']]=c['y']/200; v[ix[f'l{k}x']],v[ix[f'l{k}z']]=c['lift'][0]/100,c['lift'][1]/100
                rr=v@res; T_=np.array([[1,0,1,0],[0,1,0,1],[0,-MM*ZU,0,-MM*ZL],[MM*ZU,0,MM*ZL,0]],float); h=np.linalg.solve(T_,-np.array([rr[0],rr[1],rr[3],rr[4]-rr[2]*MM*XP*1.0+0 if False else rr[4]+rr[2]*MM*XP]))
                v[ix['upx']],v[ix['upy']],v[ix['lox']],v[ix['loy']]=h/1e5; v[ix['loz']]=-rr[2]/1e5; v[ix['crank']]=0; rr=v@res; v[ix['crank']]=-rr[5]/1e8; rr=v@res; worst=max(worst,abs(rr[:3]).max()/1e3,abs(rr[3:]).max()/1e6); q.append((c['n'],v))
            sets.append((lab,l,q)); O[lab+' shoulder pin kN a side']=round(max(max(math.hypot(*c['L']),math.hypot(*c['R'])) for c in C)); O[lab+' lift base kN each']=round(max(math.hypot(*c['lift']) for c in C))
        print('  largest unbalance, kN and kNm:',round(worst,2))
    print({k:v for k,v in O.items()}); report(m,S,what,sets,O); J=json.load(open(fn)) if fn.exists() else {}; J[f'{what}, mesh {SZ:.0f}']=O; fn.write_text(json.dumps(J,indent=1,default=float)); print(f'{time.time()-t0:.0f} s')
