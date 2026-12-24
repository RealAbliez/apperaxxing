"""Roll cases with and without the outer roll frame. Pad crush forces come from roll_frame_fe.json (mean force over the first 0.90 m of crush in each direction), the machine from roll3d.py. Writes frame_study.json.
Machine at 80 t, no ballast left. Usage: python frame_study.py [t=2|3|4|5] [only=text in the name of a sens case] [part ...]; parts: need, none, frame, arm, weak, seat, steep, sens, stab. About 60-200 s a part."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,time,pathlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; import roll3d as R, roll_frame_fe as F
rd=math.radians; FEET=np.array([l['foot'] for l in R.C['legs']]); IDS=[l['id'] for l in R.C['legs']]; TOT=80000.; LV=F.CHOSEN
J=json.load(open(H/'roll_frame_fe.json')); 
def setlev(t):
    global LV,mt,cgf,MF; LV=t; mt,cgf,_=F.mass(F.LEV[t],True); MF=mt*F.FIT
setlev(LV)
KM=.8     # finer mesh gives 0.82 to 0.86 of the energy (5 and 8 elements a tube against 3)
def cap(case,d=900.,npad=1):
    c=J.get(f'{case} | dyn 0.5 s | {LV} t') or J[f'{case} | {LV} t']; e=c['curve_mm_kN_kJ_strain'][-1]                # the run with mass and time steps counts where there is one (it gets past the snap). Push that ended early: 0.8 of the mean force up to its end if it got past 0.45 m, else half the peak (A; complete runs give 0.79 to 0.9 and 0.5 to 0.8)
    return KM*(F.at(c,d,2)/d if e[0]>=d-1 else .8*e[2]/e[0] if e[0]>=450 else .5*c['peak_kN']/1e3)/npad*1e6
def caps(k=1.):
    a={'mid':(cap('pitch back, rear pads',npad=2),min(cap('side, mid pad'),cap('side with friction, mid pad')),cap('45 deg down, mid pad')),'rear':(cap('pitch back, rear pads',npad=2),cap('side, rear pad'),cap('45 deg down, rear pad')),'front':(cap('pitch forward, front pad'),cap('side, front pad'),min(cap('on its back, front pads',npad=2),cap('pitch forward, front pad')))}
    return {n:tuple(k*x for x in v) for n,v in a.items()}
def pads(k=1.,y=F.YT,z=F.ZT):
    c=caps(k); fx,fz=F.front(F.LEV[LV]); return [(x,s*y,z if n!='front' else z+fz-F.ZT,c[n][1],c[n]) for s in (1,-1) for n,x in (('rear',F.XR),('mid',F.XM),('front',fx))]
def mcj(frame=True,total=TOT,**k): return R.mass([(MF,cgf,(5.8,8.4,3.5))],ballast=0.,total=total,**k) if frame else R.mass(ballast=0.,total=total,**k)
def slewing(total=TOT):
    """mass and centre of everything that slews (torso, cab, arm, rake), scaled like the machine"""
    a=[(i['kg'],i.get('pos_walk',i['pos'])) for i in R.C['masses'] if i.get('slews')]; rest=sum(i['kg'] for i in R.C['masses'] if not i['name'].startswith('ballast')); w=np.array([x for x,_ in a],float); return (w.sum()*(total-MF)/rest,*(w@np.array([p for _,p in a],float)/w.sum()))
def armkw(v):
    """arm as it really is (package H): 'parked', 'stop' (boom against its upper stop), 'none' (no cutting arm and no rake). The rake gets 45 kN in all, its design force (package C)"""
    if v=='none': return dict(armcap=0,rakecap=0)
    q,A=R.armdata(v); return dict(q=q,arm=A,rakecap=15e3)
def case(fr,m,al,ph,w,md,psi=0.,mu=.7,dt=4e-4,tau=.01,arm=None,joint=None,**k):
    P=R.points(fr,rd(psi),**k); d=np.array([math.cos(rd(ph)),math.sin(rd(ph))]); th=R.balance(P[0] if isinstance(P,tuple) else P,m[1],d,rd(al))
    if th is None: return None
    th+=1e-3; wk=np.full(8,9.)
    if md: wk[(FEET-m[1][:2])@d>0]=th+rd(5)
    o=R.go(P,m,rd(ph),rd(al),w0=w,weak=wk,T=12. if al<=10 else 20.,th0=th,mu=mu,dt=dt,tau=tau,arm=arm,joint=joint); ff=o['P'][:,5]==9
    return dict(slew=o['slew'].tolist(),armpk=o['armpk'].tolist(),jt=o['jointturn'].tolist(),al=al,ph=ph,w=w,md=md,psi=psi,cabF=o['force']['cab'],cabE=o['work']['cab'],frF=o['force']['roll frame'],frE=o['work']['roll frame'],crush=o['crush'][ff].tolist(),rest=math.degrees(math.acos(max(-1,min(1,o['R'][2,2])))),turn=abs(o['turn']),E=o['Ekin'],acc=o['acc'],accv=o['accv'].tolist(),armF=o['force']['arm'],armE=o['work']['arm'],snap=o['snap'][ff].tolist() if ff.any() else [],tcab=o['tcab'])
sid=lambda r:min(abs(r['ph']-90),abs(r['ph']-270))<=30; pit=lambda r:min(abs(r['ph']-180),r['ph'],360-r['ph'])<=15
def show(nm,rs):
    out={}
    for g,fn in (('sideways, within 30 deg',sid),('diagonal',lambda r:not sid(r) and not pit(r)),('over the front or rear',pit)):
        b=[r for r in rs if fn(r)]
        if not b: continue
        st=[r['rest']<=130 and r['turn']<=180 for r in b]; ov=[r['turn']>180 for r in b]; cr=[max(r['crush']) if r['crush'] else 0 for r in b]
        out[g]=dict(runs=len(b),cab_touched=int(sum(r['cabF']>0 for r in b)),cab_over_155_kJ=int(sum(r['cabE']>155 for r in b)),cab_work_max_kJ=round(max(r['cabE'] for r in b)),stopped_on_side=int(sum(st)),past_its_back=int(sum(ov)),still_moving=int(sum(r['E']>50 for r in b)),frame_force_max_kN=round(max(r['frF'] for r in b)),crush_mm_max=round(max(cr)),crush_mm_90pc=round(float(np.percentile(cr,90))),frame_work_max_kJ=round(max(r['frE'] for r in b)),seat_g_median=round(float(np.median([r['acc'] for r in b])),1),seat_g_max=round(max(r['acc'] for r in b),1)); print(f'{nm}; {g}:',out[g],flush=True)
    return out
def grid(fr,m,al,ws,phis=range(0,360,15),**k): return [q for ph in phis for w in ws for md in (0,1) for q in [case(fr,m,al,ph,w,md,**k)] if q]
if __name__=='__main__':
    kw=dict(x.split('=') for x in sys.argv[1:] if '=' in x); setlev(int(kw.get('t',LV))); parts=[x for x in sys.argv[1:] if '=' not in x] or ['need','none','frame','weak','seat','steep','sens','stab']; fn=H/'frame_study.json'; ALL=json.load(open(fn)) if fn.exists() else {}; O=ALL.setdefault(f'{LV} t',{}); t0=time.time()
    print(f'frame: bare tube {mt:.0f} kg, with fittings {MF:.0f} kg, centre {np.round(cgf,2)}; pad crush forces along x, y, z, kN:',{k:[round(x/1e3) for x in v] for k,v in caps().items()}); O['mass']=dict(tube=round(mt),with_fittings=round(MF),centre=np.round(cgf,2).tolist(),caps_kN={k:[round(x/1e3) for x in v] for k,v in caps().items()})
    SL=(.05,.3)
    if 'need' in parts:                                       # what it takes to start a roll
        a={}; m=mcj(); print(f'machine with frame: {m[0]:.0f} kg, centre {np.round(m[1],2)}; walking at 0.25 m/s holds {.5*m[0]*.25**2/1e3:.1f} kJ')
        for al in (0,10,25):
            v=[]
            for ph in range(0,360,15):
                P=R.points(); d=(math.cos(rd(ph)),math.sin(rd(ph))); th=R.balance(P,m[1],d,rd(al)); h=[]
                for t in (0,th):
                    c,s=math.cos(t),math.sin(t); r=P[:,:3]-m[1]; rx=r[:,0]*d[0]+r[:,1]*d[1]; z=-rx*s+r[:,2]*c; i=int(np.argmin(z)) if t else int(np.argmax(rx-1e3*(z>z.min()+1e-6))); h.append(-z[i]*math.cos(rd(al))-(rx[i]*c+r[i,2]*s)*-math.sin(rd(al))*1.)
                v.append((ph,m[0]*9.81*(h[1]-h[0])/1e3,math.degrees(th)))
            a[al]=dict(least_kJ=round(min(x[1] for x in v)),least_at=min(v,key=lambda x:x[1])[0],over_front_kJ=round(v[0][1]),over_rear_kJ=round(v[12][1]),tilt_side=round(v[6][2],1),tilt_front=round(v[0][2],1)); print(f'slope {al}: energy to lift the machine to its balance point, legs standing:',a[al])
        SETS={'all left legs':'L1 L2 L3 L4','all right legs':'R1 R2 R3 R4','front four':'L1 R1 L2 R2','rear four':'L3 R3 L4 R4','front left three':'L1 L2 R1','rear left three':'L3 L4 R4','front right three':'R1 R2 L1','rear right three':'R3 R4 L4','L1 L2':'L1 L2','L3 L4':'L3 L4','R1 R2':'R1 R2','R3 R4':'R3 R4','all eight':' '.join(IDS)}; mx=[]
        for al in (0,10,25):
            for nm,s in SETS.items():
                for ph in range(0,360,45):
                    wk=[-1. if i in s.split() else 9. for i in IDS]; o=R.go(R.points(pads()),m,rd(ph),rd(al),w0=0.,weak=wk,th0=.005,T=4.); mx.append((al,nm,ph,round(o['tilt'],1),round(o['force']['cab']),round(o['acc'],1),round(o['force']['roll frame'])))
        for al in (0,10,25): b=[x for x in mx if x[0]==al]; w=max(b,key=lambda x:x[3]); a[f'legs vanish, slope {al}']=dict(runs=len(b),largest_tilt_deg=w[3],which=w[1],cab_touched=sum(x[4]>0 for x in b),seat_g_max=max(x[5] for x in b)); print(f'slope {al}, sets of legs vanish at once:',a[f'legs vanish, slope {al}'])
        O['need']=a
    if 'none' in parts: O['no frame']={str(al):show(f'no frame, slope {al}',grid((),mcj(False),al,SL)) for al in (0,10)}
    if 'frame' in parts:
        O['frame']={}
        for al in (0,10): g=grid(pads(),mcj(),al,(.05,.15,.3)); O['frame'][str(al)]=show(f'frame, slope {al}, slow start',g); json.dump(g,open(R.os.environ.get('MECHA_SCRATCH','/tmp')+f'/runs_{LV}t_{al}.json','w')); O['frame'][f'{al}, 0.6 rad/s']=show(f'frame, slope {al}, start 0.6 rad/s',grid(pads(),mcj(),al,(.6,)))
    if 'arm' in parts:
        for v in ('parked','stop','none'):
            if kw.get('only','') not in v: continue
            O.setdefault('real arm',{}).setdefault(v,{})
            for al in (0,10): g=grid(pads(),mcj(),al,(.05,.15,.3),**armkw(v)); O['real arm'][v][str(al)]=show(f'arm {v}, slope {al}',g); json.dump(g,open(R.os.environ.get('MECHA_SCRATCH','/tmp')+f'/arm_{LV}t_{v}_{al}.json','w')); print('   largest arm loads: boom kN, outer arm kN, shoulder, elbow, wrist kNm:',np.max([x['armpk'] for x in g],0).round()[:5],'boom turned back',round(max(x['jt'][0] for x in g),1),'deg',flush=True)
    if 'weak' in parts: O['pads 30 % weaker']={str(al):show(f'pads 30 % weaker, slope {al}',grid(pads(.7),mcj(),al,(.05,.15,.3))) for al in (0,10)}      # covers the mesh and bow checks
    if 'seat' in parts:                                       # what the belt must hold: 100 kg person, seat acceleration averaged over 10, 50 and 100 ms
        a={}
        for tau in (.01,.05,.1):
            g=[x for al in (0,10) for x in grid(pads(),mcj(),al,SL,range(0,360,30),tau=tau)]; v=np.array([x['acc'] for x in g]); a[f'{tau*1e3:.0f} ms']=dict(runs=len(v),median_g=round(float(np.median(v)),1),p90_g=round(float(np.percentile(v,90)),1),max_g=round(float(v.max()),1),belt_kN_at_max_100kg=round(float(v.max())*.981,1)); print('seat,',tau,'s:',a[f'{tau*1e3:.0f} ms'],flush=True)
        O['seat']=a
    if 'steep' in parts: O['steep']={str(al):show(f'frame, slope {al}',grid(pads(),mcj(),al,SL,range(0,360,30))) for al in (15,25,35)}
    if 'sens' in parts:
        O.setdefault('sens',{}); S15=range(0,360,30)
        for nm,(kf,km,kk) in {'base':({},{},{}),'friction 0.4':({},{},dict(mu=.4)),'friction 1.0':({},{},dict(mu=1.)),'pad force -20 %':(dict(k=.8),{},{}),'pad force +20 %':(dict(k=1.2),{},{}),'arm at a quarter of its crush force (200 kN a point)':({},{},dict(armcap=2e5)),'boom and rake give way':({},{},dict(armcap=5e4)),'knees at half strength':({},{},dict(kneecap=2.5e5)),'83 t':({},dict(total=83000.),{}),'torso slewed +40':({},dict(psi=rd(40)),dict(psi=40)),'torso slewed -40':({},dict(psi=rd(-40)),dict(psi=-40)),'time step 0.2 ms':({},{},dict(dt=2e-4))}.items():
            if kw.get('only','') not in nm: continue
            O['sens'][nm]=show('10 deg, '+nm,grid(pads(**kf),mcj(**km),10,SL,S15,**kk))
    if 'stab' in parts:                                       # mass, centre of mass, lost-leg margin on 25 deg at the 21 deg trip
        import stability_d as SD; a={}
        for nm,fr in (('without frame',0),('with frame',1)):
            m=R.mass([(MF,cgf,(5.8,8.4,3.5))] if fr else (),ballast=0.,total=TOT if fr else TOT-MF); SD.cg=m[1]; SD.W=m[0]*9.81e-3; o=SD.case(25,21,load=True); fl=SD.case(10,5,load=True); a[nm]=dict(mass_kg=round(m[0]),centre=np.round(m[1],3).tolist(),margin_one_leg_lost_25deg_m=round(o[0],3),worst_leg_kN=round(o[2]),worst_hip_bar=round(SD.PB*o[2]),crewed_10deg_margin_m=round(fl[0],3),crewed_10deg_hip_bar=round(SD.PB*fl[2])); print(nm,a[nm],flush=True)
        # wind area seen from the side and front
        N,M_=F.model(F.LEV[LV]); ar=lambda k:sum(np.linalg.norm(np.delete(np.subtract(N[p],N[q]),k))*F.LEV[LV][g][0]/1e3 for p,q,g in M_); a['tube area, m2: from the side / from the front']=[round(float(ar(1)),1),round(float(ar(0)),1)]; zc=sum(np.linalg.norm(np.delete(np.subtract(N[p],N[q]),1))*F.LEV[LV][g][0]/1e3*(N[p][2]+N[q][2])/2 for p,q,g in M_)/ar(1); q=.613*20**2; Fw=q*2.0*ar(1)*.75; a['wind at 20 m/s on the frame, kN, at height m']=[round(Fw/1e3,1),round(zc,1)]; a['support margin that costs, mm']=round(Fw*zc/(TOT*9.81)*1e3); print({k:v for k,v in a.items() if 'm' in k and not isinstance(v,dict)}); O['stab']=a
    q=json.load(open(fn)) if fn.exists() else {}; q.setdefault(f'{LV} t',{}).update(O); json.dump(q,open(fn,'w'),indent=1); print(f'{time.time()-t0:.0f} s')
