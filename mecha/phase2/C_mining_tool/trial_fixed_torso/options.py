"""Trial only: the four arrangements compared. Needs geo.py, field.py, opt_a.py. Field values are 0.10 m grid interpolation; the chosen cases are repeated exactly ('exact').
Run: python options.py (about 1 min). Writes options_data.json"""
from opt_a import *
O={}; LIMG=.10; HEAP=1.6                       # loose volume factor (E); repose 35 deg
cab=np.stack(np.meshgrid(np.linspace(-.65,1.10,15),np.linspace(.45,1.85,12),np.linspace(2.55,4.30,15),indexing='ij'),-1).reshape(-1,3)
print('== swing needed for the cut points of params, deg, from the post at x 1.45 (from x 1.00 today)')
for n,(x,y) in dict(side=(5.5,2.8),high_side=(4.67,2.8)).items(): print(f'  {n}: {dg(math.atan2(y,x-XP)):.1f} ({dg(math.atan2(y,x-1.)):.1f} today)')
print('  cutting arm to the moved cab, exact, by left swing:',{s:v[0] for s,v in cutgap(cab,0.,(38,40,41,42)).items()})
v=.72*.40*6*HEAP; hh=lambda A_:math.sqrt(2*A_*math.tan(rd(35))); H1=hh(v/.72); print(f'== broken rock at the toe after one strip and web, not cleared: {v:.1f} m3 loose, heap {H1:.2f} m high at x 5.8, foot at x {5.8-H1/math.tan(rd(35)):.1f}'); O['heap']=H1
def heap(p,r): return float(np.where(p[:,0]>2.,(p[:,2]-r-np.maximum(H1-np.maximum(5.8-p[:,0],0)*math.tan(rd(35)),0))*math.cos(rd(35)),9.).min())
def yoke(p,s): c,q=math.cos(rd(s)),math.sin(rd(s)); u=p[:,:2]-[XP,0]; return np.c_[XP+c*u[:,0]-q*u[:,1],q*u[:,0]+c*u[:,1],p[:,2]]
def exact(p,r,poses,psis,k=slice(None),legs=LEG35,dw=True):
    o=dict(cutting_arm=min(cutgap(p[k],r[k] if np.ndim(r) else r,psis,poses).values())); w=still(p,r,legs); o.update({n:round(x,2) for n,x in w.items()}); o['uncut face x 5.825']=round(5.825-float((p[:,0]+r).max()),2); o['heap']=round(heap(p[:-5],r[:-5]),2); o['top']=round(float((p[:,2]+r).max()),2); o['side y']=round(float((p[:,1]-r).min()),2); return o
def show(n,o): O[n]=o; print('  ',n,{k:v for k,v in o.items() if not isinstance(v,float) or v<1.5 or k in('top','side y')})
PA={s:q for s,q in path().items()}; allp={k:q for d in PA.values() for k,q in d.items()}
# how wide a band of toe and footing one machine place clears: blade centre y at which x 5.6 and x 6.2 are both reached with 0.10 m
def band(pv,zp,l1,l2,sw,raise_sw=(0,40)):
    ok=[]
    for y in np.arange(-3.4,3.41,.2):
        g=[]
        for x in (5.6,6.2):
            q=ik(pv,zp,l1,l2,x,y)
            if q is None or not sw[0]<=q[2]<=sw[1]: g.append(-9); continue
            p,r=rake(*q,0.,pv,zp,l1,l2); w=slice(0,-5); s=min(fstill(p[w],r[w],k) for k in('std','rf','rf2','bx')); 
            if s>=LIMG: s=min(s,max(float((dist(*turn(p[w],rd(a)),qq)-r[w]).min()) for a in raise_sw for z,qq in raised()))
            g.append(s)
        ok.append((round(float(y),1),round(min(g),2)))
    return ok
def bandb(pv,zp,l1,l2,lim=(-25,10)):
    ok=[]
    for y in np.arange(-3.4,3.41,.4):
        g=[]
        for x in (5.6,6.2):
            b=-9.
            for s in range(-40,41,5):
                c,t=math.cos(rd(s)),math.sin(rd(s)); k=ik(pv,zp,l1,l2,XP+c*(x-XP)+t*y,-t*(x-XP)+c*y)
                if k is None or not lim[0]<=k[2]<=lim[1]: continue
                p,r=rake(*k,0.,pv,zp,l1,l2); d=yoke(p,s); m=min(fstill(d,r,k_) for k_ in('std','rf','rf2','bx'))
                if m>max(b,LIMG): b=max(b,min(m,max(float((dist(p[:-5,0]-XP,p[:-5,1],p[:-5,2],qq)-r[:-5]).min()) for z,qq in raised())))
            g.append(b)
        ok.append((round(float(y),1),round(min(g),2)))
    return ok
def rng(b): y=[a for a,g in b if g>=LIMG]; return (min(y),max(y),'no gaps' if len(y)==round((max(y)-min(y))/(b[1][0]-b[0][0]))+1 else 'with gaps') if y else None
print('== (c) rake post where it is (2.10, -1.15), fixed to the torso; rake parked swung out'); PV,Z=(2.10,-1.15),2.70
for l1,l2 in ((3.2,3.0),(3.5,3.0)):
    b=band(PV,Z,l1,l2,(-45,45)); O[f'c band {l1}']=b; print('  arm',l1,l2,'blade centre y reached at x 5.6 and 6.2:',rng(b),b)
    best=[]
    for sw in range(-70,-24,5):
        for q1,q2 in ((70,-60),(65,-60),(70,-55),(70,-65),(60,-65)):
            p,r=rake(q1,q2,sw,0,PV,Z,l1,l2); w=slice(0,-5); g=[farm(p,r,range(-10,41,5)),fstill(p[w],r[w],'leg'),fstill(p,r,'rf'),fstill(p,r,'rf2'),fstill(p[w],r[w],'bx'),heap(p[w],r[w])]; best.append((round(min(g),2),q1,q2,sw,[round(x,2) for x in g]))
    best.sort(reverse=True); print('   parks',best[:3]); t=best[0]; p,r=rake(*t[1:4],0,PV,Z,l1,l2); show(f'(c) park {t[1:4]}, arm {l1}, all poses, swings -10 to 40',exact(p,r,HP,range(-10,41,5))); show(f'(c) same, the three strips',exact(p,r,allp,(-9.5,-8.6,0,8.6,9.5)))
    g=cutgap(p,r,[-x/2 for x in range(16,60)]); O[f'c right limit {l1}']=max((s for s in g if g[s][0]<LIMG),default=None); print('   first right swing under 0.10 m:',O[f'c right limit {l1}'])
    W_=[]
    for q1 in range(30,45,2):
        for q2 in range(-74,-58,2):
            for sw in (0,4,8):
                p,r=rake(q1,q2,sw,0,PV,Z,l1,l2); w=slice(0,-5); g=[float((dist(*turn(p,0.),ALL['walking'])-r).min()),fstill(p[w],r[w],'leg'),fstill(p,r,'rf'),fstill(p,r,'rf2'),fstill(p[w],r[w],'bx')]; W_.append((round(min(g),2),q1,q2,sw,[round(x,2) for x in g],round(float((p[:,2]+r).max()),2),round(float((p[w,2]-r[w]).min()),2)))
    W_=[x for x in W_ if x[5]<=5.6 and x[6]>=1.27]; W_.sort(reverse=True); print('   walking park',W_[:1]); O[f'c walking {l1}']=W_[:1]
print('== (b) both arms on one swinging yoke'); 
for z in (2.7,2.9,3.0,3.1,3.2,3.3):
    p,r=rake(70,-60,-20,0,PV,z); p2=p[-5:]; print(f'  boom foot z {z}: least gap of the post to legs, any pose, yaw to 35 deg, swings to 42:',min((round(capgap(yoke(p2,s),r[-5:],LEG35),2),s) for s in range(-42,43,3)),' to fixed torso:',round(min(float((B.dbox(yoke(p2,s),*BOX['fixed torso, low box'])-r[-5:]).min()) for s in range(-42,43,3)),2))
Z=3.2
for q in ((70,-60,-20),(70,-60,-15)):
    p,r=rake(*q,0,PV,Z); o={}
    for s in range(-42,43,3):
        d=yoke(p,s); w=still(d,r); w['uncut face x 5.825 (swing to 30)']=5.825-float((d[:,0]+r).max()) if abs(s)<=30 else 9; w['heap']=heap(d[:-5],r[:-5])
        for k,x in w.items(): o[k]=min(o.get(k,(9,)),(round(x,2),s))
    o['cutting arm, H poses, turning together']=cutgap(p,r,(0,))[0]; o['top']=round(float((p[:,2]+r).max()),2); show(f'(b) park {q}, foot z {Z}, swings +/-42',o)
b=bandb(PV,Z,3.2,3.0); O['b band']=b; print('  blade centre y reached:',rng(b),b); W_=[]
for q1 in range(16,45,2):
    for q2 in range(-80,-50,2):
        for sw in (-4,0,4,8):
            p,r=rake(q1,q2,sw,0,PV,Z); w=slice(0,-5); t=float((p[:,2]+r).max()); lo=float((p[w,2]-r[w]).min())
            if t>5.6 or lo<1.27: continue
            g=[float((dist(*turn(p,0.),ALL['walking'])-r).min()),fstill(p[w],r[w],'leg'),fstill(p,r,'rf'),fstill(p,r,'rf2'),fstill(p[w],r[w],'bx')]; W_.append((round(min(g),2),q1,q2,sw,[round(x,2) for x in g],round(t,2),round(lo,2)))
W_.sort(reverse=True); print('  walking park',W_[:1]); O['b walking']=W_[:1]
p,r=rake(*W_[0][1:4],0,PV,Z); show('(b) walking park exact',exact(p,r,{'walking':ALL['walking']},(0,)))
# bracket between swing post and rake post
br=np.array([[XP+t*(PV[0]-XP),t*PV[1],z] for t in np.linspace(.2,.85,14) for z in (3.0,3.2,3.4)]); g=min((round(min(float((B.dbox(yoke(br,s),*BOX[k])-.15).min()) for k in('fixed torso, low box','fixed torso, tower','cab, moved')),2),s) for s in range(-42,43,3)); print('  bracket 0.30 m wide, z 2.85 to 3.55, to torso and cab:',g); O['bracket gap']=g
print('== (a) rake post further out, longer arm')
for pv,z,l1,l2,q in (((2.0,-1.7),3.3,4.4,3.4,(20,-97,-60)),((1.7,-1.6),3.3,4.0,2.8,(80,-1,-20)),((1.4,-1.5),3.0,4.4,2.6,(70,1,-20))):
    b=band(pv,z,l1,l2,(-60,60)); print(' ',pv,z,l1,l2,'blade centre y reached:',rng(b)); O[f'a band {pv}']=b; P_=post(pv,z-.25); print('   post alone:',P_)
    pk=[y for y in park(pv,z,l1,l2,q1s=range(0,86,10),phs=range(45,161,12),swr=range(-150,-9,10),tls=(0,),ymin=-7.,low=.6) if y[3]<=7.5 and min(y[2])>=LIMG]; 
    for y in pk: pass
    ph=[]
    for y in pk:
        p,r=rake(*y[1],pv,z,l1,l2); h_=heap(p[:-5],r[:-5])
        if h_>=LIMG: ph.append((y[4],y[0],y[1],round(h_,2),y[3]))
    ph.sort(reverse=True); print('   parks clear of the heap and all swings, narrowest first:',len(ph),ph[:1])
    if ph: p,r=rake(*ph[0][2],pv,z,l1,l2); show(f'(a) {pv} arm {l1}+{l2} park {ph[0][2]}, all poses, swings +/-40',exact(p,r,HP,range(-40,41,5)))
print('== output, t/h over cutting, raising and moving; formula of production.py, 12 l/min cap')
R={50:25.8,75:16.9,100:9.1}; Wt=26.4; ps=(7.1*60-130); mv0=130.; mv1=2*35+67+2.2/.042; mvs=2*35+67+.72/.042; mvo=130-2.2/.042+.72/.042
CY=dict([('today and (b)',(ps+mv0,ps+mv1)),('(c), three clearings, cutting arm swung 20 deg aside and back, 10 s each way (E)',(ps+mv0+60,ps+mv1+60)),('(d), no swing: a side step for each strip',(ps+3*mvo,ps+3*mvs))])
for n,(a,b_) in CY.items():
    v={u:[round(Wt/(Wt/r_+t/3600),1) for t in (a,b_)] for u,r_ in R.items()}; O.setdefault('output',{})[n]=dict(overhead_min=[round(a/60,1),round(b_/60,1)],t_h=v); print('  ',n,'overhead min/station',round(a/60,1),round(b_/60,1),v)
print('== rake swing cylinder for a wider range, 15 kN at 6.10 m on the 0.475 m crank')
for lo,hi in ((-25,10),(-45,42)):
    h=rd((hi-lo)/2+2); F=15*6.10/(.475*math.cos(h)); 
    for bo,ro in ((110,70),(125,80),(140,90)):
        a=math.pi/4*(bo**2-ro**2)*1e-2; st=2*.475*math.sin(h); print(f'  {lo}..{hi}: {F:.0f} kN, {bo}/{ro}: {F/a*100:.0f} bar pulling, stroke {st:.2f} m, {B.A.__name__ and 0 or 0}'); O[f'swing {lo}..{hi} {bo}']=round(F/a*100)
print('== yoke bracket: 303 kNm in any rake plane, box 0.55 x 0.30 m, 12 mm'); hb_,wb,t=.55,.30,.012; Wx=(wb*hb_**3-(wb-2*t)*(hb_-2*t)**3)/12/(hb_/2); A0=(hb_-t)*(wb-t)
wst=0
for sw in range(-25,11,5):
    al=rd(sw)-math.atan2(PV[1],PV[0]-XP); Mb,T=303*abs(math.cos(al)),303*abs(math.sin(al)); s_=Mb/Wx/1e3; ta=T/(2*A0*t)/1e3; wst=max(wst,(math.hypot(s_,1.732*ta),sw)) if wst else (math.hypot(s_,1.732*ta),sw)
m_=2*(hb_+wb)*t*7850*1.0; yaw=max(45*1.32,0)+15*5.0; print(f'  worst {wst[0]:.0f} MPa at rake swing {wst[1]} (limit 180), {m_:.0f} kg bare per metre; yaw moment on the swing cylinders up to {yaw:.0f} kNm; dead load of the rake arm on the swing post {2.097*9.81*1.5:.0f} kNm = {2.097*9.81*1.5/.70:.0f} kN per bearing'); O['bracket']=dict(MPa=round(wst[0]),kg_per_m=round(m_),yaw_kNm=round(yaw))
json.dump(O,open(HERE/'options_data.json','w'),indent=1,default=str)
