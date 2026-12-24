"""Package B, part 1: gait flows, pressures, rails, pump and shaft power, speed limits, valve faults. Run: python calc_gait.py (about 40 s). Writes gait.json for calc_system.py."""
import json,time; from legflow import *
t0=time.time(); W=f.masses(c,'walk')[0]*g/1e3; CG=f.masses(c,'walk')[1]; FEET={x['id']:np.array(x['foot'],float) for x in c['legs']}; out={}
def P_(s): print('\n== '+s)
# ---------------------------------------------------------------- design settings of this package
B=dict(rail_pre=14.,pre_V0=50.,pre_p0=9.,rail_sw=170.,hp_margin=30.,hp_max=320.,dp_sec=16.,q_sec=200.,nsp=dict(hip=1,knee=2,yaw=1),dp_line=6.,q_line=dict(hip=250.,knee=420.,yaw=200.),p_ret=3.,dp_pre=3.,K_oil=1.2e9,foot_k=10e6,eta_pump=.90,eta_gear=.97,f_level=.15,tt_level=.20,tt_slope=.20,lift=.25,Q_or=150.,p_sw=160.,reg=dict(level=280.,slope=200.))
# rail_pre: prefill rail bar gauge at start of swing, pre_V0 corner accumulator l, pre_p0 its precharge bar gauge; dp_sec at q_sec: CMA200 rating per spool (S-B2), nsp spools in parallel; dp_line at q_line: hose, fittings and holding valve [A-B4]; p_ret: tank line; eta_pump: overall [A-B3]; foot_k: foot + ground stiffness N/m [review D]; f_level: propulsive force / weight on level rubble incl. 0.05 g [A-B2]; p_sw: mean swing-rail pressure; reg: yaw runs in half-flow (regenerative) mode below this pressure; Q_or: stance outflow restrictor, l/min per hip pair at 320 bar
SEQ={'level':[['L1','R4'],['L4','R1'],['L2','R3'],['L3','R2']],'slope':c['gait']['phases']}
G4=[g*math.sin(math.radians(20)),0,-g*math.cos(math.radians(20))]
def gait(kind,v,ta=None,lift=None,stride=None,n=1600,sgn=1,xlag=.05,up=.50):
    """all legs over a cycle. returns time series on one grid"""
    lift=B['lift'] if lift is None else lift; ph=SEQ[kind]; N=len(ph); S=stride or c['gait']['stride_m']; tt=B['tt_level' if kind=='level' else 'tt_slope']
    ta=(S/v-N*tt)/(N-1) if ta is None else ta
    if ta<.25: return None
    tilt=0. if kind=='level' else math.radians(5)*sgn; gv=(0,0,-g) if kind=='level' else (sgn*G4[0]*-1,0,G4[2]); L={}
    for k,legs in enumerate(ph):
        for i in legs:
            C=leg_cycle(v,N,ta,lift,FEET[i][0],tilt,S,n,xlag,up); T=swing_torque(C,gv); V=cyl(C); m=k*n//N; C['V']=V; C['T']=T; C['xb']=FEET[i][0]+C['x']-SHIFT; C['id']=i
            L[i]={'C':C,'m':m}
    R=lambda i,a: np.roll(a,L[i]['m']); return dict(kind=kind,v=v,N=N,ta=ta,tt=tt,Tc=C['Tc'],n=n,L=L,R=R,dt=C['Tc']/n,sgn=sgn,S=S)
def foot_loads(Gt,az=None,every=20,lost=None):
    """static vertical loads kN at sampled instants; CoG offset as in Phase 1 walking()"""
    lean=0 if Gt['kind']=='level' else math.radians(20); off=CG[2]*(math.tan(lean)+f.C['walk_accel_g']); u=np.array([math.cos(az),math.sin(az)]); q=CG[:2]+np.array([-SHIFT,0])+off*u; o={i:np.zeros(Gt['n']//every) for i in FEET}
    for j in range(0,Gt['n'],every):
        ids=[i for i in FEET if not Gt['R'](i,Gt['L'][i]['C']['sw'])[j]]
        if lost: ids=[i for i in ids if i!=lost]
        p=[(Gt['R'](i,Gt['L'][i]['C']['xb'])[j],FEET[i][1]) for i in ids]
        for i,x in zip(ids,f.loads(p,q,W)): o[i][j//every]=x
    return o
def swing_need(Gt,rail_out=None):
    """time series of driven annulus flow and rail pressure needed, one leg (all legs, max), incl. spool, line and holding-valve losses"""
    dps=lambda Q,k:B['dp_sec']*(np.abs(Q)/B['q_sec']/B['nsp'][k])**2+B['dp_line']*(np.abs(Q)/B['q_line'][k])**2; res={}
    for i,d in Gt['L'].items():
        C=d['C']; V=C['V']; o={}
        # prefill line loss: bore pressure below the rail when filling, above it when emptying
        qp=V['hip']*(2*A['hip']-AN['hip'])+V['knee']*A['knee']; drawn=np.cumsum(np.where(C['sw'],qp,0))*C['dt']*1e3; Vg=B['pre_V0']*((B['pre_p0']+1)/(B['rail_pre']+1))**(1/1.3)+drawn; rail=np.minimum((B['pre_p0']+1)*(B['pre_V0']/Vg)**1.3-1,16.)
        pb=rail-B['dp_pre']*np.sign(qp)*(qp*6e4/1000)**2
        Fh=C['T'][1]/darm('hip',C['th']); Fk=C['T'][2]/darm('knee',C['kn']); a=AN
        ph=(pb*1e5*(2*A['hip']-a['hip'])-Fh)/a['hip']/1e5; pk=(pb*1e5*A['knee']-Fk)/a['knee']/1e5
        qh=-V['hip']*a['hip']*6e4; qk=-V['knee']*a['knee']*6e4; qy=V['yaw']*a['yaw']*6e4; back=B['p_ret']+dps(qy,'yaw'); py=C['T'][0]/K['yaw']['arm_m']/a['yaw']/1e5*np.sign(qy)+back
        s=C['sw']; need=lambda p,q,k:np.where(s&(q>2),p+dps(q,k),0); marg=lambda p,q,k:np.where(s&(q<-2),p-dps(q,k)-B['p_ret'],99)
        o=dict(q=np.where(s,np.clip(qh,0,None)+np.clip(qk,0,None)+np.abs(qy),0),need=np.max([need(ph,qh,'hip'),need(pk,qk,'knee'),np.where(s&(np.abs(qy)>2),py+dps(qy,'yaw'),0)],0),pmin=min(marg(ph,qh,'hip').min(),marg(pk,qk,'knee').min()),pre=np.where(s,qp*6e4,0),railmin=float(rail[s].min()),railmax=float(rail[s].max()),bmin=float(pb[s].min()),
               pk=dict(hip=float(np.abs(qh[s]).max()),knee=float(np.abs(qk[s]).max()),yaw=float(np.abs(qy[s]).max())),pp=dict(hip=float(ph[s].max()),knee=float(pk[s].max()),yaw=float(py[s].max())),bore=dict(hip=float(np.abs(V['hip'][s]).max()*A['hip']*6e4),knee=float(np.abs(V['knee'][s]).max()*A['knee']*6e4),yaw=float(np.abs(V['yaw'][s]).max()*A['yaw']*6e4)))
        res[i]=o
    return res
def leg_dV(N,which='hip'):   # oil volume (l) to take up load N kN on one leg: compression of loaded bores + foot/ground deflection
    p=N/263*300e5; Vb=2*A['hip']*.30+.006; dv=Vb*p/B['K_oil']; dx=N*1e3/B['foot_k']/2.9; return (dv+dx*2*A['hip'])*1e3
def stance_hp(Gt,every=20):
    """pump flow at the HP rail for stance legs and the pressure needed (bar), walking up-slope or on the level; only cylinders moving against their load draw pump oil"""
    N=foot_loads(Gt,math.pi if Gt['sgn']>0 else 0.,every); nT=Gt['n']//every; Q=np.zeros(nT); p=np.zeros(nT); lead=np.zeros(nT); W_h=(B['f_level'] if Gt['kind']=='level' else math.sin(math.radians(25))+f.C['walk_accel_g'])*W
    tot=sum(N.values())
    for i,d in Gt['L'].items():
        C=d['C']; pick=lambda a:Gt['R'](i,a)[::every]; n_=N[i]; on=n_>1; H=W_h*n_/tot
        qa=pick(C['q']); Ty=H*np.cos(qa)*(pick(C['r'])+l['coxa_m']); s=stance_bar(pick(C['th']),pick(C['kn']),n_,H*np.sin(qa)*Gt['sgn'],pick(C['r']),pick(C['h']))
        for k,nc in (('hip',2),('knee',1)):
            v_=pick(C['V'][k]); pr=s[k]; pump=on&(pr*v_>0); Ar=np.where(pr>0,A[k],AN[k]); Q+=np.where(pump,np.abs(v_)*Ar*nc*6e4,0); p=np.maximum(p,np.where(pump&(np.abs(v_)>1e-3),np.abs(pr),0)); lead=np.maximum(lead,np.where(on,np.abs(pr),0))
        vy=np.abs(pick(C['V']['yaw'])); preg=Ty/K['yaw']['arm_m']/(A['yaw']-AN['yaw'])/100; pf=Ty/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100; reg=preg<B['reg'][Gt['kind']]
        Q+=np.where(on,vy*np.where(reg,A['yaw']-AN['yaw'],A['yaw']+AN['yaw'])*6e4,0); p=np.maximum(p,np.where(on,np.where(reg,preg,pf),0))
    nT_=Gt['N']; Qtr=nT_*sum(leg_dV(W/ (6 if Gt['kind']=='level' else 7)) for _ in SEQ[Gt['kind']][0])/Gt['Tc']*60   # preload volume, l/min mean
    return Q,p,lead,Qtr
def balance(kind,v,lift=None,stride=None,sgn=1,verbose=False,n=1600,xlag=.05,up=.50):
    Gt=gait(kind,v,None,lift,stride,n,sgn,xlag,up)
    if Gt is None: return None
    sw=swing_need(Gt); q=sum(Gt['R'](i,o['q']) for i,o in sw.items()); pre=sum(Gt['R'](i,o['pre']) for i,o in sw.items()); need=max(o['need'].max() for o in sw.values()); Q,p,lead,Qtr=stance_hp(Gt)
    php=min(max(p.max()+B['hp_margin'],150),B['hp_max']); qs=q.mean(); psw=max(need+15,B['p_sw']); leak=20.                                                     # l/min leakage and pilot make-up [A]
    kw=dict(swing=qs*psw/600,stance=(Q.mean()+Qtr)*php/600,make=leak*30/600); hyd=sum(kw.values()); shaft=hyd/B['eta_pump']/B['eta_gear']+c['drive']['aux_kW']
    r=dict(v=v,ta=Gt['ta'],tt=Gt['tt'],Tc=Gt['Tc'],q_swing_mean=float(qs),q_swing_peak=float(q.max()),rail_need=float(need),pmin=float(min(o['pmin'] for o in sw.values())),rail_pre=(min(o['railmin'] for o in sw.values()),max(o['railmax'] for o in sw.values())),bore_min=min(o['bmin'] for o in sw.values()),need_t=np.max([Gt['R'](i,o['need']) for i,o in sw.items()],0),pre_peak_leg=max(float(np.abs(o['pre']).max()) for o in sw.values()),pre_vol_leg=max(float(np.clip(o['pre'],0,None).sum()*Gt['dt']/60) for o in sw.values()),
      sec=dict((k,max(o['pk'][k] for o in sw.values())) for k in ('hip','knee','yaw')),bore=dict((k,max(o['bore'][k] for o in sw.values())) for k in ('hip','knee','yaw')),ann_p=dict((k,max(o['pp'][k] for o in sw.values())) for k in ('hip','knee','yaw')),q_stance_mean=float(Q.mean()),q_stance_peak=float(Q.max()),q_preload=Qtr,p_stance=float(p.max()),hp_rail=php,kw_swing=kw['swing'],kw_stance=kw['stance'],shaft=shaft,Q=q,Gt=Gt,HP=Q+Qtr,HPn=Q)
    return r
def show(n,r): print(f"  {n}: swing {r['ta']:.2f} s, transfer {r['tt']:.2f} s, cycle {r['Tc']:.2f} s | swing rail mean {r['q_swing_mean']:.0f}, peak {r['q_swing_peak']:.0f} l/min, needs {r['rail_need']:.0f} bar | stance {r['q_stance_mean']:.0f} + preload {r['q_preload']:.0f} (peak {r['q_stance_peak']:.0f}) l/min at {r['hp_rail']:.0f} bar | section peaks {', '.join(k+' '+format(x,'.0f') for k,x in r['sec'].items())} | prefill {r['pre_peak_leg']:.0f} l/min per leg, {r['pre_vol_leg']:.1f} l | hydraulic {r['kw_swing']:.0f}+{r['kw_stance']:.0f} kW, engine {r['shaft']:.0f} kW")
def accu(q,dt,qp,V0,p0,pmax,n=1.3):
    """rail with constant pump flow qp (l/min, stops at pmax) and gas volume V0 (l), precharge p0. returns lowest rail pressure, bar"""
    lo=V0*((p0+1)/(pmax+1))**(1/n); Vg=lo; pm=pmax
    for _ in range(3):
        for x in q: Vg=max(Vg+(x-qp)*dt/60,lo); pm=min(pm,(p0+1)*(V0/min(Vg,V0*.999))**n-1)
    return pm
SPOOL_MAX=1.5                    # peak spool flow allowed as a multiple of the 200 l/min rating (pressure drop 36 bar) [A-B5]
def ok(r,eng): return r is not None and r['pmin']>=0 and r['rail_need']<=190 and max(r['q_swing_mean'],r['q_stance_mean']+r['q_preload'])<=.95*260*1.7 and max(r['sec']['hip'],r['sec']['knee']/2,r['sec']['yaw'])<=SPOOL_MAX*200 and r['shaft']<=.95*eng
def vmax(kind,eng=315.,**k):
    b=0
    for v in np.arange(.02,.45,.005):
        if ok(balance(kind,v,**k),eng): b=v
        elif b: break
    return round(float(b),3)
def pose_pressures(kind,fac,lost=False,naz=12,every=80):
    """bar at every gait pose, all slope directions, foot shear in any direction. Body tilted 5 deg against the slope, so feet sit at different heights"""
    Gt=gait(kind,.25 if kind=='level' else .10); best={'hip':0,'knee':0,'yaw':0,'N':0,'over':0,'cases':0}; tl=0 if kind=='level' else math.tan(math.radians(5)); kh=.15 if kind=='level' else (KH if fac>1 else math.tan(math.radians(20)))
    for az in np.arange(naz)*2*math.pi/naz:
        u=(math.cos(az),math.sin(az))
        for x in (list(FEET) if lost else [None]):
            N=foot_loads(Gt,az,every,x)
            # discard instants where the lost leg is the one in the air (it carries nothing)
            use=np.ones(Gt['n']//every,bool) if x is None else ~Gt['R'](x,Gt['L'][x]['C']['sw'])[::every]
            for i,d in Gt['L'].items():
                C=d['C']; n_=N[i]*fac*use; xb=Gt['R'](i,C['xb'])[::every]; r=Gt['R'](i,C['r'])[::every]; h=H0+(xb*u[0]+FEET[i][1]*u[1])*tl; on=n_>1
                if not on.any(): continue
                for sg in (-1,0,1):
                    th,kn,_,_=torques(l,r[on],h[on],0,0); s=stance_bar(th,kn,n_[on],sg*kh*n_[on],r[on],h[on])
                    for k in ('hip','knee'): m=float(np.abs(s[k]).max()); best[k]=max(best[k],m)
                    best['over']+=int(((np.abs(s['hip'])>350)|(np.abs(s['knee'])>350)).sum()); best['cases']+=int(on.sum())
                best['yaw']=max(best['yaw'],float((kh*n_[on]*(r[on]+l['coxa_m'])).max()/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100)); best['N']=max(best['N'],float(n_.max()))
    return best
def faults(N=202.):
    """single valve faults on a loaded stance leg. N static load kN; reaction 0.10 s until the holding valves are shut"""
    th,kn,_,_=torques(l,1.6,H0,0,0); p=230.; dV=leg_dV(N); lev=abs(1/float(darm('hip',th)))*1.6; t=.10; o={}
    shed=lambda q: q*t/60/dV*100; mm=lambda v: v*1e-3/(2*A['hip'])*lev*1e3; q=B['Q_or']*math.sqrt(p/320); o['stance spool stuck open to tank']=(q,shed(q),mm(q*t/60))
    qr=35*math.sqrt(p/350); o['one port relief stuck open (2 mm orifice)']=(qr,shed(qr),mm(qr*t/60)); dp=B['hp_max']*AN['hip']/(2*A['hip']); v=(2*A['hip']*.30+.006)*dp*1e5/B['K_oil']*1e3; o['rod side wrongly at 320 bar']=(v/t*60,v/dV*100,mm(v)); return p,dV,p+dp,o
def main():
    global W
    P_('1. FLOW IF EVERY CYLINDER WERE FED AT FULL AREA (Phase 1 warning)')
    for kind,v in (('level',.25),('slope',.10)):
        Gt=gait(kind,v); tot=0
        for i,d in Gt['L'].items():
            V=d['C']['V']; tot=tot+Gt['R'](i,np.where(V['hip']>0,A['hip'],AN['hip'])*abs(V['hip'])*2*6e4+np.where(V['knee']>0,A['knee'],AN['knee'])*abs(V['knee'])*6e4+(A['yaw']+AN['yaw'])*abs(V['yaw'])*6e4)
        print(f"  {kind}: peak {tot.max():.0f}, mean {tot.mean():.0f} l/min")
    P_('2. BALANCE WITH THE PREFILL-RAIL SWING CIRCUIT'); R={}
    for nm,a,k in (('level 0.25 m/s','level',dict(v=.25)),('25 deg up 0.10 m/s','slope',dict(v=.10)),('25 deg down 0.10 m/s','slope',dict(v=.10,sgn=-1)),('level, 0.65 m lift, 0.15 m/s','level',dict(v=.15,lift=.65)),('25 deg up, 0.65 m lift, 0.05 m/s','slope',dict(v=.05,lift=.65))):
        r=R[nm]=balance(a,**k); show(nm,r); print('     annulus pressures',{q:round(x) for q,x in r['ann_p'].items()},'bar; bore flows (hip each, knee, yaw)',{q:round(x) for q,x in r['bore'].items()},f"l/min; spare on lowering {r['pmin']:.0f} bar; prefill rail {r['rail_pre'][0]:.1f}-{r['rail_pre'][1]:.1f} bar, lowest bore pressure {r['bore_min']:.1f} bar")
    P_('3. RAIL ACCUMULATORS')
    for nm in list(R)[:3]:
        r=R[nm]; q=r['q_swing_mean']*1.05
        for V0 in (20,50): lo=accu(r['Q'],r['Gt']['dt'],q,V0,110,B['rail_sw']); print(f"  {nm}: {V0} l at 110 bar precharge, pump {q:.0f} l/min: rail {lo:.0f}-{B['rail_sw']:.0f} bar (needs {r['rail_need']:.0f} at its worst instant)")
    P_('4. SPEED LIMITS (stride 0.8 m unless stated)'); lim={}
    for nm,k,kw in (('level','level',{}),('up','slope',{}),('down','slope',dict(sgn=-1)),('level, 1.0 m stride','level',dict(stride=1.)),('level, 0.65 m lift','level',dict(lift=.65)),('up, 0.65 m lift','slope',dict(lift=.65))): lim[nm]=vmax(k,**kw); print(f"  {nm}: {lim[nm]:.3f} m/s with a 315 kW engine at 95 % load")
    P_('5. PRESSURE AT EVERY GAIT POSE'); pp={}
    for nm,a in (('level, 1.3 factor',('level',1.3)),('25 deg, 1.3 factor',('slope',1.3)),('25 deg, static',('slope',1.0)),('25 deg, one more leg lost, static',('slope',1.0,True))): b=pp[nm]=pose_pressures(*a); print(f"  {nm}: hip {b['hip']:.0f}, knee {b['knee']:.0f}, yaw {b['yaw']:.0f} bar; leg load {b['N']:.0f} kN; {b['over']} of {b['cases']} above 350 bar")
    P_('6. SINGLE VALVE FAULTS ON A LOADED LEG (202 kN static at the worst pose, 230 bar)'); p,dV,pb,o=faults(); print(f"  hip bores at {p:.0f} bar; taking up the load needs {dV:.2f} l; reaction 0.10 s")
    for k,(q,s,m) in o.items(): print(f"  {k}: {q:.0f} l/min, leg keeps {100-s:.0f} % of its load, body corner drops {m:.1f} mm")
    print(f"  with rod side at 320 bar the bores reach {pb:.0f} bar (relief 350)"); w40=40/p*202; print(f"  prefill valve cannot open above about 40 bar bore pressure (pilot limit), about {w40:.0f}-{40/116*202:.0f} kN foot load depending on pose; two pilot valves in series must also fail")
    t_un=2*leg_dV(W/6)*.001/(B['Q_or']/6e4*math.sqrt(116/202*W/6/320)); print(f"  unloading a mean level leg ({W/6:.0f} kN) through the restrictor takes {t_un:.2f} s, run in parallel with the previous swing")
    P_('7. STIFFNESS, FREQUENCY AND POWER LOSS IN SWING'); C=R['level 0.25 m/s']['Gt']['L']['L1']['C']; I=sum(m*(pp_[0]**2+pp_[1]**2) for m,pp_ in pts(C['q'],C['th'],C['kn'])).max(); ky=B['K_oil']*AN['yaw']**2/(AN['yaw']*.21+.0012)*K['yaw']['arm_m']**2
    wy=math.sqrt(ky/I); om=np.abs(C['V']['yaw']).max()/K['yaw']['arm_m']; ppk=om*math.sqrt(ky*I)/K['yaw']['arm_m']/AN['yaw']/1e5; print(f"  leg yaw inertia {I:.0f} kg m2, oil spring {ky/1e6:.2f} MNm/rad, natural frequency {wy/2/math.pi:.1f} Hz (valve 17.5 Hz)"); print(f"  power lost at peak swing speed: trapped oil peaks at {ppk:.0f} bar and is capped by the 350 bar relief; foot runs on about {om/wy*1.95*1e3*max(1,ppk/350):.0f} mm")
    P_('8. +/-20 %'); base=R['level 0.25 m/s']
    def var(nm,**kw):
        global W; old=dict(B); w0=W
        if 'W' in kw: W=W*kw.pop('W')
        if 'link' in kw: k_=kw.pop('link'); [LINK.__setitem__(a,(m*k_,d)) for a,(m,d) in list(LINK.items())]
        else: k_=1
        B.update(kw); a,b,d=balance('level',.25),balance('slope',.10),balance('slope',.10,sgn=-1); print(f"  {nm}: engine {a['shaft']:.0f} / {b['shaft']:.0f} kW level / up; swing rail needs {max(a['rail_need'],b['rail_need']):.0f} bar; spare on lowering {min(a['pmin'],b['pmin'],d['pmin']):.0f} bar"); W=w0; B.clear(); B.update(old); [LINK.__setitem__(a,(m/k_,d)) for a,(m,d) in list(LINK.items())]
    var('base'); var('mass +20 %',W=1.2,link=1.2); var('mass -20 %',W=.8,link=.8); var('valve and line losses +20 %',dp_sec=19.2,dp_line=7.2,dp_pre=3.6); var('foot lift +20 %',lift=.30); var('level resistance +20 %',f_level=.18); var('level resistance doubled',f_level=.30); var('transfer time +20 %',tt_level=.24,tt_slope=.24); var('stance rail 60 bar higher (uneven load sharing)',hp_margin=90.); var('pump efficiency 0.85',eta_pump=.85)
    tr={k:float(np.abs(np.diff(clen(k,C['th'] if k=='hip' else C['kn']))).sum()) for k in ('hip','knee')}; tr['yaw']=float(np.abs(np.diff(C['q'])).sum())*K['yaw']['arm_m']; st=5000*P['duty']['time_split']['repositioning_walking']*3600*.25/.8
    P_('9. CYLINDER TRAVEL IN 5 000 h'); print('  ',{k:f"{x:.2f} m per step, {x*st/1e3:.0f} km" for k,x in tr.items()},f"{st/1e6:.2f} million steps")
    P_('10. LEVEL GAIT ORDER, STABILITY WITH TWO LEGS IN THE AIR (0.05 g any direction)'); mm=ml=9; Gt=R['level 0.25 m/s']['Gt']
    for j in range(0,Gt['n'],20):
        ids=[i for i in FEET if not Gt['R'](i,Gt['L'][i]['C']['sw'])[j]]; p_=[(Gt['R'](i,Gt['L'][i]['C']['xb'])[j],FEET[i][1]) for i in ids]
        if len(ids)>6: continue
        for az in np.radians(range(0,360,15)):
            q=CG[:2]+np.array([-SHIFT,0])+CG[2]*.05*np.array([math.cos(az),math.sin(az)]); mm=min(mm,f.margin(p_,q)); ml=min(ml,min(f.margin(p_[:k]+p_[k+1:],q) for k in range(6)))
    print('  order','; '.join('+'.join(x) for x in SEQ['level']),f": margin {mm:.2f} m; {ml:.2f} m with a third leg lost")
    P_('11. VARIANTS'); a0=AN['knee']; AN['knee']=A['knee']-math.pi/4*.15**2
    x,y=balance('level',.25),balance('slope',.10,sgn=-1); print(f"  knee rod 150 instead of 160 mm (largest in the Liebherr 380 bar range): spare on lowering {min(x['pmin'],y['pmin']):.0f} bar, so the 160 mm rod stays; knee pull pressure {553e3/AN['knee']/1e5:.0f} bar"); AN['knee']=a0
    tt,ta=B['tt_slope'],.8; ct=7*ta+8*tt; print(f"  sidestepping on 25 deg inside the fixed 1.50-1.74 m reach: 0.24 m stride gives {.24/ct:.3f} m/s; the machine should turn to face or back down the slope")
    keep=lambda r:{k:v for k,v in r.items() if isinstance(v,(int,float,dict,tuple)) and k!='Gt'}
    json.dump(dict(cases={k:keep(r) for k,r in R.items()},vmax=lim,poses=pp,travel_km={k:x*st/1e3 for k,x in tr.items()},vpk={k:float(np.abs(C['V'][k]).max()) for k in ('hip','knee','yaw')}),open(HERE/'gait.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s'); return R
if __name__=='__main__': main()
