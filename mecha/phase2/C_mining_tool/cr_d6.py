"""Package C, answer to CR-D6: fixed arm reliefs and the 216 kN fault load, drum speed 45-65 rpm, cutting hours capped by vibration, fatigue under a 25-50 % force swing.
Writes cr_d6_data.json. Run: python cr_d6.py relief   then   python cr_d6.py speed   (under 60 s each)"""
import sys,io,json,math,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import calc as K, lugs_welds as W, production as PR
A,B,P=K.A,K.B,K.P; f=A.f; T=A.T; O={}; M1,M2=A.FM['M1'],A.FM['M2']; JN=(('lift',A.LIFT,'S'),('stick',A.STICK,'E'),('tilt',A.TILT,'W')); LIM=216.; SPREAD=1.05; SIDE=66.   # relief opens fully 5 % above setting (A); side force at the slew relief (B)
deg=np.arange(-180,180,3); ix=lambda d:int((d+180)//3); Cu=np.array([A.cap(g,True,1) for _,g,_ in JN]); Cd=np.array([A.cap(g,False,1) for _,g,_ in JN])
def pre(q):
    """cylinder force = c0 + c1 F for a static push F on the rock along each direction; 0 deg = into the face, -90 = down, 180 = back to the machine"""
    pt=A.pts(q); a=A.arms(q); c0=np.zeros(3); c1=np.zeros((len(deg),3))
    for n,(j,g,J) in enumerate(JN):
        lv=pt['D']-pt[J]; ar=a[j][1]; c0[n]=-A.dead(q,J,K.mw)/ar; c1[:,n]=[(lv[0]*math.sin(math.radians(d))-lv[1]*math.cos(math.radians(d)))/ar for d in deg]
    return c0,c1
QW={f'work r{r} z{z}':A.pose(max(r,4.62),z)[0] for r in (4.6,4.8,4.95) for z in (.425,1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5,6.)}; QA={**{k:q for k,(q,_) in K.Q.items()},**QW}; PR_={k:pre(q) for k,q in QA.items()}; nm=list(PR_)
c0=np.array([PR_[k][0] for k in nm]); c1=np.array([PR_[k][1] for k in nm]); wk=np.array([k.startswith('work') for k in nm]); top=np.array([k.startswith('work') and float(k.split('z')[1])>=5.5 for k in nm])
def reach(p,F=None):
    hi,lo=np.array(p[:3])*Cu,-np.array(p[3:])*Cd
    with np.errstate(divide='ignore',invalid='ignore'): return np.where(c1>1e-9,(hi-c0[:,None])/c1,np.where(c1<-1e-9,(lo-c0[:,None])/c1,1e9)).min(2)
rock=(deg>=-135)&(deg<=90)          # rock ahead, above and below the drum; the rest is pulling back towards the machine
def rep(n,p):
    x=reach(np.array(p)*SPREAD); y=reach(p); i=np.unravel_index(np.where(rock,x,0).argmax(),x.shape); b=np.unravel_index(np.where(~rock,x,0).argmax(),x.shape); w=min(y[wk][:,ix(-135)].min(),y[top][:,ix(-45)].min()); w2=min(y[wk][:,ix(-45)].min(),y[top][:,ix(45)].min())
    print(f"  {n}: lift/stick/tilt push {p[0]}/{p[1]}/{p[2]}, pull {p[3]}/{p[4]}/{p[5]} bar\n     largest static push with 5 % spread: into rock {x[i]:.0f} kN ({nm[i[0]]}, {deg[i[1]]} deg), pulling back {x[b]:.0f} ({nm[b[0]]}, {deg[b[1]]} deg); force left for cutting {w:.0f} kN if the drum's underside moves towards the machine, {w2:.0f} if away (needs {M1/1.25:.0f} mean)")
    O[n]=dict(bar=list(p),into_rock_kN=round(float(x[i])),pulling_back_kN=round(float(x[b])),cutting_kN=round(float(w)),cutting_other_rotation_kN=round(float(w2)))
PF=A.RELIEF_BAR; J_=A.HERE/'cr_d6_data.json'; part=(sys.argv+['relief'])[1]; O=json.load(open(J_)) if part=='speed' and J_.exists() else {}
if __name__=='__main__' and part=='relief':
    print('== 1. FIXED ARM RELIEFS. My earlier 216 kN counted only a push at right angles to each joint lever. That was wrong: a push nearly in line with the joints is resisted by no cylinder')
    D=K.fm; pm=[round(1.05*D[j][s]['needed_bar_for_M1']) for s in ('push','pull') for j in ('lift','stick','tilt')]; rep('at the M1 pressures',pm); rep('chosen',PF); rep('capped at 216 in every direction',(113,143,25,56,98,79))
    x=reach(np.array(PF)*SPREAD); h0=np.where(c0>0,c0/Cu,-c0/Cd).max(0); print(f"  pressure that only holds the arm: at most {h0.round()} bar (lift, stick, tilt)")
    print('== 2. FAULT LOAD 216 kN: every pose and direction, force = what the chosen reliefs allow, at most 216 in rock directions, with 66 kN sideways')
    res={c:dict(shoulder=0,elbow=0,wrist=0,lift=0,boom=0,stick=0) for c in ('into rock','pulling back')}
    for i,k in enumerate(nm):
        q=QA[k]; p=A.pts(q); a=A.arms(q); MX={(b,s):B.matrix(q,b,s,K.mw) for b,s in (('boom',0.),('boom',.4),('boom',1.1),('stick',0.),('stick',.35))}
        for d in range(len(deg)):
            if d%5: continue
            F=x[i,d] if not rock[d] else min(x[i,d],LIM); r=res['into rock' if rock[d] else 'pulling back']; e=-F*A.u(math.radians(deg[d]))
            for J,key,jn,sp in (('S','shoulder','lift',.62),('E','elbow','stick',.52),('W','wrist','tilt',.44)):
                y0,y1={'S':A.lift(q[0]),'E':A.stick(q[0],q[1]),'W':A.tilt(q[1],q[2],p['W'])}[J]; u_=(y1-y0)/np.hypot(*(y1-y0)); lv=p['D']-p[J]; fc=-(lv[0]*e[1]-lv[1]*e[0]+A.dead(q,J,K.mw))/a[jn][1]; w=sum(g for n,g,_ in A.weights(q,K.mw) if n in A.DIST[J]); R=np.array([e[0],e[1]-w])+fc*u_
                r[key]=max(r[key],*(float(np.hypot(*(R/2+s*SIDE*lv/sp))) for s in (1,-1)))
                if J=='S': r['lift']=max(r['lift'],abs(fc)/2)
            for (b,s),(Km,dd) in MX.items():
                X=K.BOOM if b=='boom' else K.STK
                for sd in (SIDE,-SIDE):
                    v=Km@np.array([e[0],sd,e[1]])+dd; sg=max(abs(v[0]/X['A']+a1*v[4]/X['Wy']+a2*v[5]/X['Wz']) for a1,a2 in B.SG)/1e3; ta=(abs(v[1])/(2*X['h']*X['tw'])+abs(v[3])/(2*X['Am']*X['tw']))/1e3; r[b]=max(r[b],math.sqrt(sg*sg+3*ta*ta))
    ref=dict(shoulder=W.P_['S']['M2'][0],elbow=W.P_['E']['M2'][0],wrist=W.P_['W']['M2'][0],lift=K.best['M2']['lift_base_each'][0])
    for c,r in res.items(): print(f"  {c}: "+', '.join(f"{k} pin {v:.0f} kN per side (M2 case {ref[k]:.0f})" if k!='lift' else f"lift cylinder {v:.0f} each (M2 {ref[k]:.0f})" for k,v in r.items() if k in ref)+f"; boom {r['boom']:.0f}, stick {r['stick']:.0f} MPa (180)"); O['fault_'+c]={k:round(v) for k,v in r.items()}
    # whole machine
    C=A.M(); C['tool']['cut_points'].update(top_strip=[6.2,.72,6.0],toe_strip=[6.2,.72,.425]); mm=json.load(open(A.HERE/'arm_data.json'))['mass_kg']
    Mt,_=f.masses(C,'mine'); Wt=Mt*9.81; th=math.radians(P['site']['slope_mine_deg']['value']); mu=P['site']['mu_mine']['value']; ft=np.array([l['foot'] for l in C['legs']],float); H=f.hull(ft)
    def body(F,el,cn,p,az,sd=0.):
        psi=f.heading(C,p); cg=f.cog_slewed(C,psi); e=-F*1e3*np.array([math.cos(el)*math.cos(psi),math.cos(el)*math.sin(psi),math.sin(el)])+sd*1e3*np.array([-math.sin(psi),math.cos(psi),0.]); g=Wt*np.array([math.sin(th)*math.cos(az),math.sin(th)*math.sin(az),-math.cos(th)]); p=np.array(p,float); t=99.
        for a,b in zip(H,np.roll(H,-1,0)):
            o=np.array([*a,0.]); u=np.array([*(b-a),0.]); u/=np.linalg.norm(u); mg=np.cross(cg-o,g)@u; mf=np.cross(p-o,e)@u; t=min(t,-mg/mf) if mf>0 else t
        R=g+e; N=-R[2]; Mo=np.cross(cg,g)+np.cross(p,e)
        if N<=0: return t,0.
        q=np.array([Mo[1],-Mo[0]])/N
        return t,(99. if f.margin(ft,q)<=0 else f.slide_fos(ft,mu*f.loads(ft,q,N),R[:2],Mo[2]))
    pull={k:x[nm.index(k)] for k in nm if k in C['tool']['cut_points']}; pull['top_strip']=x[nm.index('high_reach')]; pull['toe_strip']=x[nm.index('r5.32 z0.425')]
    def sweep(Ff,sec,sd): return [(cn,d,az,sg,*body(Ff(cn,d),math.radians(d),cn,p,math.radians(az),sg)) for cn,p in C['tool']['cut_points'].items() for d in range(-180,180,15) if sec(d) for az in range(0,360,45) for sg in ((sd,-sd) if sd else (0.,))]
    R_=lambda d:-135<=d<=90
    for n,Ff,sec,sd in (('M2 141 kN in the arm plane (check)',lambda c_,d:M2,R_,0.),('216 kN into rock, no side force',lambda c_,d:LIM,R_,0.),('216 kN into rock with 66 kN sideways',lambda c_,d:LIM,R_,SIDE),('pulling back, what the chosen reliefs allow, 66 kN sideways',lambda c_,d:float(pull[c_][ix(d)]),lambda d:not R_(d),SIDE)):
        o=sweep(Ff,sec,sd); q=np.array([z[5] for z in o]); t=np.array([z[4] for z in o]); i=int(q.argmin()); print(f"  machine, {n}: tipping {t.min():.2f}, sliding {q.min():.2f} ({o[i][0]}, {o[i][1]} deg); slides in {np.mean(q<1):.0%} of {len(q)} cases, tips in {np.mean(t<1):.0%}"); O['machine '+n]=dict(tipping=round(float(t.min()),2),sliding=round(float(q.min()),2),share_sliding=round(float(np.mean(q<1)),2))
        if n.endswith('66 kN sideways') and '216' in n: wc=sorted(o,key=lambda z:z[5])[:12]
    lo=next((F for F in range(100,217,4) if min(body(F,math.radians(z[1]),z[0],C['tool']['cut_points'][z[0]],math.radians(z[2]),z[3])[1] for z in wc)<1),None); print(f"  with 66 kN sideways, sliding starts at about {lo} kN in the arm plane. The machine then moves no faster than the drum: 20 mm/s, or 110 mm/s if the speed cap has failed too: {110*.085:.0f} mm in 85 ms, {110*1.5:.0f} mm if the operator needs 1.5 s (A)"); O['slide_start_kN']=lo
    json.dump(O,open(J_,'w'),indent=1)
if __name__=='__main__' and part=='speed':
    print('== 3. DRUM SPEED: chain force F = P/(pi D n); pump cut-off allows 70.9 kN (B)'); rho=PR.rho; F0=f.working_force_kN(T); v=lambda n:math.pi*T['drum_diameter_m']*n/60
    c=A.M(); c['tool']['cut_points']={'top_strip':[6.2,.72,6.0]}; sl={}   # the governing point
    for F in (F0,56.,60.,64.,70.9): c['tool']['force_cap_kN']=F; sl[F]=f.mining(c)['LC1_working']['any']['sliding_fos']
    Fm_=float(np.interp(-1.3,[-x for x in sl.values()],list(sl))); print('  R13 sliding factor (1.3 needed) by chain force:',{round(k,1):round(z,2) for k,z in sl.items()},f'-> at most {Fm_:.1f} kN'); O['R13_sliding_by_force']={round(k,1):z for k,z in sl.items()}; O['chain_force_limit_kN']=round(Fm_,1)
    def det(n,s2,cat,rt,j,scale=1.,sw=.1,rpm=65,mix=None):
        kk=s2*rt/M2*scale; out=[]
        for x_,f1 in zip(W.RP[j] if j!='one' else [1.]*len(K.GP),[K.fr[k] for k in K.GP]): out.append(B.damage(cat,[(r*kk*x_,n_) for r,n_ in SP(f1,sw,rpm,mix)]))
        return 3000/max(np.mean(out),1e-9)
    def SP(f1,sw,rpm,mix):
        s=[z for z in K.spectrum(K.f0)]; s.pop(-3); k=np.array(list(mix or {1:1.}),float); q=np.array(list((mix or {1:1.}).values())); r=k*rpm/60/f1; H_=1/np.sqrt((1-r*r)**2+(.16*r)**2); a=q*H_; return s+[(2*sw*K.Fm*math.sqrt((a*a).sum()),rpm*60*3000*float((k*a*a).sum()/(a*a).sum()))]
    DT=[('stick tail weld',O_t:=W.O['tail_0.0']['normal'],92,1,'stick'),('tail lug hole',W.O['stick tail lug, each cylinder, two cheeks']['net']*3,160,1,'stick'),('lift lug hole',W.O['lift lug on boom, each cylinder, two cheeks']['net']*3,160,1,'lift'),('wrist boss hole',W.O['wrist boss, stick']['net']*3,160,W.split('W'),'one'),('elbow boss hole',W.O['elbow boss, stick']['net']*3,160,W.split('E'),'one')]
    def box(scale=1.,sw=.1,rpm=65,mix=None):
        G=K.GRS[K.KAP]; r={}
        for b,cat in (('boom',92),('stick',92)): r[b+' box, treated welds']=min(3000/max(max(np.mean([B.damage(cat,[(z*g[c_]*scale,n_) for z,n_ in SP(K.fr[k],sw,rpm,mix)]) for g,k in zip(G[b2,s],K.GP)]) for c_ in range(4)),1e-9) for b2,s in G if b2==b)
        return r
    def weak(**k): r={**{d[0]:det(*d,**k) for d in DT},**box(**k)}; w=min(r,key=r.get); return w,r[w],r
    O['speed']={}; HC=ts=P['duty']['time_split']['cutting']*8; HW=(P['duty']['time_split']['cutting']+P['duty']['time_split']['repositioning_walking'])*8; LV=3.6; Vh=PR.ov/3600
    for mode,Fx in (('chain force held at 52 kN',F0),(f'chain force up to the R13 limit',min(Fm_,70.9)),('150 kW or pump cut-off, breaks R13',70.9)):
        print(f'  -- {mode}')
        for n in (45,55,65):
            Pw=min(150.,Fx*v(n)); row={}
            for u in PR.TG:
                r=[min(z*Pw/150,PR.Rc) for z in PR.R[u]]; e_=[PR.t/(PR.t/z+Vh) for z in r]; full=[z*HW for z in e_]; cap=[min(LV,HW*e/z)*z for e,z in zip(e_,r)]; row[u]=dict(cutting=[round(z,1) for z in r],with_moving=[round(z,1) for z in e_],t_shift=[round(z) for z in full],t_shift_3_6h=[round(z) for z in cap],rate_3_6h=[round(z/HW,1) for z in cap])
            O['speed'][f'{mode}, {n} rpm']=dict(power_kW=round(Pw),chain_kN=round(Pw/v(n),1),out=row); print(f"  {n} rpm, {Pw:.0f} kW, {Pw/v(n):.0f} kN: "+' | '.join(f"{u}: cutting {r['cutting'][0]}-{r['cutting'][1]}, with moving {r['with_moving'][0]}-{r['with_moving'][1]} t/h; t/shift {r['t_shift'][0]}-{r['t_shift'][1]}, at 3.6 h {r['t_shift_3_6h'][0]}-{r['t_shift_3_6h'][1]} ({r['rate_3_6h'][0]}-{r['rate_3_6h'][1]} t/h)" for u,r in row.items()))
    print(f'  target per shift at {HW:.1f} h of cutting and moving:',{u:round(z*HW) for u,z in PR.TG.items()},'t; at 4.8 h:',{u:round(z*HC) for u,z in PR.TG.items()})
    print('== 4. FATIGUE if the force swings slowly, as package D assumes (my spectrum had +/-10 % at drum speed). Weakest detail, hours'); MIX={'all at drum speed':{1:1.},'half at drum speed, rest at 2 and 3 times':{1:.85,2:.4,3:.34}}; O['swing_life_h']={}
    for n in (65,55,45):
        for m,mx in MIX.items(): r=[weak(sw=z,rpm=n,mix=mx) for z in (.1,.25,.5)]; print(f"  {n} rpm, {m:42}"+'   '.join(f"+/-{z:.0%}: {w[1]:6.0f} ({w[0]})" for z,w in zip((.1,.25,.5),r))); O['swing_life_h'][f'{n} rpm, {m}']={str(z):[w[0],round(w[1])] for z,w in zip((.1,.25,.5),r)}
    w=weak(scale=150/v(55)/F0); print(f"  55 rpm at the full 150 kW (61 kN chain force), +/-10 %: {w[1]:.0f} h ({w[0]})"); O['life_55rpm_150kW']=[w[0],round(w[1])]
    w=weak(scale=min(Fm_,70.9)/F0); print(f"  chain force at the R13 limit, +/-10 %: {w[1]:.0f} h ({w[0]})"); O['life_at_R13_force']=[w[0],round(w[1])]
    r=weak(sw=.5,rpm=65,mix=MIX['half at drum speed, rest at 2 and 3 times'])[2]; print('  all details, 65 rpm, +/-50 %, harmonics:',{k:round(z) for k,z in r.items()})
    json.dump(O,open(A.HERE/'cr_d6_data.json','w'),indent=1)
