"""Package B, part 1: gait flows, pressures, rails, pump and shaft power, speed limits, valve faults. Run: python calc_gait.py (about 40 s). Writes gait.json for calc_system.py."""
import json,time; from numba import njit; from legflow import *
t0=time.time(); az_given=None; W=f.masses(c,'walk')[0]*g/1e3; CG=f.masses(c,'walk')[1]; FEET={x['id']:np.array(x['foot'],float) for x in c['legs']}; out={}
def P_(s): print('\n== '+s)
# ---------------------------------------------------------------- design settings of this package
GL=c['gait_level']; orp=lambda q,q0:320*(q/q0)**2      # bar to push q l/min through a stance restrictor rated q0 at 320 bar
B=dict(ors=dict(knee_bore=250.,knee_rod=100.,yaw_bore=1e9,yaw_rod=1e9),rail_pre=13.5,pre_V0=50.,pre_p0=9.,rv6=13.5,rv6_ov=1.3,pr1=12.,q_p3=.97*177*1700/1500,kw_p3=7.0,line_D=.076,p2_vg=280.,n_ac2=2,rail_sw=205.,hp_margin=30.,hp_max=300.,dp_sec=16.,q_sec=200.,nsp=dict(hip=2,knee=4,yaw=1),dp_hose=3.,q_line=dict(hip=250.,knee=640.,yaw=200.),dp_hv=10.,q_hv=300.,hv={'hip':(1,),'knee':(3,2),'yaw':(2,2)},p_ret=5.,dp_pre=1.07,dp_phose=.32,K_oil=1.2e9,q_rv=20.,foot_k=14.8e6,eta_pump=.90,eta_gear=.97,f_level=.15,tt_level=.44,tt_slope=.46,lift=GL['lift_m'],Q_or=100.,dp_in=5.,n_in=2,p_sw=196.,reg=dict(level=280.,slope=200.))
# prefill rail: pre_V0 corner accumulator l, pre_p0 its precharge bar gauge; rv6 opening pressure of the relief at each corner and rv6_ov its rise per 300 l/min (Rexroth DB 32 N, RE 25802 page 9: about 1 bar; 1.3 used); pr1 make-up opens below this; q_p3 l/min and kw_p3 shaft power of the prefill pump PVV4-1X/122 at 1 700 rpm (RE 10335: 177 l/min at 1 500, 7 kW read at 15 bar), 3 % off for pressure; line_D ring line bore m; dp_phose: hose share of dp_pre
# p2_vg: P2 = A15VLO280, 280 cm3; n_ac2: 32 l swing accumulators; tt_: transfer time 0.44 s level, 0.46 s on slopes: seat test, load change and pilots, see calc_hold.py section 4; dp_sec at q_sec: CMA200 rating per spool (S-B2), nsp spools in parallel; dp_hose at q_line: hose and fittings, knee rod DN38, others DN25-32 [A-B4]; dp_pre at 1 000 l/min: three DN65 prefill hoses per leg (0.32) and NG40 prefill valves (0.75; 0.3 bar at 300 l/min in the maker's best installation) [A-B4]; dp_hv at q_hv: one Danfoss 4CK300 piloted open, 10 bar at 300 l/min read from its curve (S-B4), hv: valves that carry the swing flow in stage A and stage B of each driven rod line; the orifice valve of stage B, open in stance, is not counted; dp_in: loss of one bank inlet at its 400 l/min rating [A-B10], n_in inlets per bank (fed at both ends); p_ret: 3 bar check RC1 in the return main, which keeps the tank gallery of every bank full, plus 2 bar line; eta_pump: overall [A-B3]; foot_k: leg + ground stiffness N/m, package E; f_level: propulsive force / weight on level rubble incl. 0.05 g [A-B2]; p_sw: mean swing-rail pressure; hp_max: stance rail when walking; reg: yaw runs in half-flow (regenerative) mode below this pressure; Q_or: stance outflow restrictor, l/min per hip pair at 320 bar
SEQ={'level':GL['pairs'],'slope':c['gait']['phases']}; SHF=lambda kind,sgn:SHIFT-(0 if kind=='level' else sgn*UPS)      # foot offset ahead of the leg; the body is held UPS uphill on slopes (D-10)
def dps(Q,k): Q=np.abs(Q); return B['dp_sec']*(Q/B['q_sec']/B['nsp'][k])**2+B['dp_hose']*(Q/B['q_line'][k])**2+sum(B['dp_hv']*(Q/n_/B['q_hv'])**2 for n_ in B['hv'][k])
G4=[g*math.sin(math.radians(20)),0,-g*math.cos(math.radians(20))]
PATH=dict(xlag=0.,up=.46,rx=1/3,rz=.15)      # foot path: rise in the first 46 % of the swing, lower slowly in the other 54 %
def gait(kind,v,ta=None,lift=None,stride=None,n=1600,sgn=1,**path):
    """all legs over a cycle. returns time series on one grid"""
    lift=B['lift'] if lift is None else lift; ph=SEQ[kind]; N=len(ph); S=stride or c['gait']['stride_m']; tt=B['tt_level' if kind=='level' else 'tt_slope']
    ta=(S/v-N*tt)/(N-1) if ta is None else ta
    if ta<.25: return None
    tilt=0. if kind=='level' else math.radians(5)*sgn; sh=SHF(kind,sgn); gv=(0,0,-g) if kind=='level' else (sgn*G4[0]*-1,0,G4[2]); L={}
    for k,legs in enumerate(ph):
        for i in legs:
            C=leg_cycle(v,N,ta,lift,FEET[i][0],tilt,S,n,shift=sh,**{**PATH,**path}); T=swing_torque(C,gv); V=cyl(C); m=k*n//N; C['V']=V; C['T']=T; C['xb']=FEET[i][0]+C['x']-sh; C['id']=i
            L[i]={'C':C,'m':m}
    R=lambda i,a: np.roll(a,L[i]['m']); return dict(kind=kind,v=v,N=N,ta=ta,tt=tt,Tc=C['Tc'],n=n,L=L,R=R,dt=C['Tc']/n,sgn=sgn,S=S,sh=sh)
def foot_loads(Gt,az=None,every=20,lost=None,az_given=False):
    """static vertical loads kN at sampled instants; CoG offset as in Phase 1 walking()"""
    ky=(az,every,lost,az_given); mem=Gt.setdefault('mem',{})
    if ky in mem: return mem[ky]
    lean=0 if Gt['kind']=='level' else math.radians(20); off=CG[2]*(math.tan(lean)+f.C['walk_accel_g'])-(0 if Gt['kind']=='level' or az_given is False else UPS); u=np.array([math.cos(az),math.sin(az)]); q=CG[:2]+np.array([-Gt['sh'],0])+off*u; o={i:np.zeros(Gt['n']//every) for i in FEET}
    for j in range(0,Gt['n'],every):
        ids=[i for i in FEET if not Gt['R'](i,Gt['L'][i]['C']['sw'])[j]]
        if lost: ids=[i for i in ids if i!=lost]
        p=[(Gt['R'](i,Gt['L'][i]['C']['xb'])[j],FEET[i][1]) for i in ids]
        for i,x in zip(ids,f.loads(p,q,W)): o[i][j//every]=x
    mem[ky]=o; return o
def swing_need(Gt,rails=None):
    """time series of driven annulus flow and rail pressure needed, one leg (all legs, max), incl. spool, line and holding-valve losses"""
    res={}
    for i,d in Gt['L'].items():
        C=d['C']; V=C['V']; o={}
        # prefill line loss: bore pressure below the rail when filling, above it when emptying
        qp=V['hip']*(2*A['hip']-AN['hip'])+V['knee']*A['knee']; rail=np.full(len(qp),B['pr1']) if rails is None else np.roll(rails[i],-d['m'])      # corner pressure from prefill_rail(); without it the lowest make-up pressure
        pb=rail-B['dp_pre']*np.sign(qp)*(qp*6e4/1000)**2
        Fh=C['T'][1]/darm('hip',C['th']); Fk=C['T'][2]/darm('knee',C['kn']); a=AN
        ph=(pb*1e5*(2*A['hip']-a['hip'])-Fh)/a['hip']/1e5; pk=(pb*1e5*A['knee']-Fk)/a['knee']/1e5
        qh=-V['hip']*a['hip']*6e4; qk=-V['knee']*a['knee']*6e4; qy=V['yaw']*a['yaw']*6e4; back=B['p_ret']+dps(qy,'yaw'); py=C['T'][0]/K['yaw']['arm_m']/a['yaw']/1e5*np.sign(qy)+back
        s=C['sw']; need=lambda p,q,k:np.where(s&(q>2),p+dps(q,k),0); marg=lambda p,q,k:np.where(s&(q<-2),p-dps(q,k)-B['p_ret'],99)
        o=dict(q=np.where(s,np.clip(qh,0,None)+np.clip(qk,0,None)+np.abs(qy),0),need=np.max([need(ph,qh,'hip'),need(pk,qk,'knee'),np.where(s&(np.abs(qy)>2),py+dps(qy,'yaw'),0)],0),pmin=min(marg(ph,qh,'hip').min(),marg(pk,qk,'knee').min()),pre=np.where(s,qp*6e4,0),railmin=float(rail[s].min()),railmax=float(rail[s].max()),bmin=float(pb[s].min()),pA=float((rail-B['dp_phose']*np.sign(qp)*(qp*6e4/1000)**2)[s].max()),
               pk=dict(hip=float(np.abs(qh[s]).max()),knee=float(np.abs(qk[s]).max()),yaw=float(np.abs(qy[s]).max())),pp=dict(hip=float(ph[s].max()),knee=float(pk[s].max()),yaw=float(py[s].max())),bore=dict(hip=float(np.abs(V['hip'][s]).max()*A['hip']*6e4),knee=float(np.abs(V['knee'][s]).max()*A['knee']*6e4),yaw=float(np.abs(V['yaw'][s]).max()*A['yaw']*6e4)))
        o['qin']=float(o['q'].max()); o['need']=np.where(o['need']>0,o['need']+B['dp_in']*(o['q']/B['n_in']/400)**2,0); res[i]=o
    return res
CORN={'L1':0,'L2':0,'L3':1,'L4':1,'R1':2,'R2':2,'R3':3,'R4':3}      # corner accumulator of each leg; ring line, feed at the two rear corners
def rail_draw(Gt):
    """l/min every leg takes from (+) or gives to (-) the prefill rail at every instant: swing bores less hip rod 2, which always hangs on the rail; in stance hip rod 2, bores that open against their load, and the yaw bore that opens while the leg brakes downhill"""
    N=foot_loads(Gt,math.pi if Gt['sgn']>0 else 0.,20); tot=sum(N.values()); W_h=(B['f_level'] if Gt['kind']=='level' else math.sin(math.radians(25))+f.C['walk_accel_g'])*W; ix=np.arange(Gt['n']); up=lambda a:np.interp(ix,np.arange(0,Gt['n'],20),a,period=Gt['n']); o={}; dt=Gt['dt']/60; tm=dict(swing=0.,rod2=0.,bores=0.,yaw=0.)
    for i,d in Gt['L'].items():
        C=d['C']; R=lambda a:Gt['R'](i,a); st=~R(C['sw']); n_=up(N[i]); H=W_h*n_/up(tot); s=stance_bar(R(C['th']),R(C['kn']),n_,H*np.sin(R(C['q']))*Gt['sgn'],R(C['r']),R(C['h'])); vh,vk,vy=(R(C['V'][k])*6e4 for k in ('hip','knee','yaw'))
        a=np.where(st,0,vh*(2*A['hip']-AN['hip'])+vk*A['knee']); b=np.where(st,-vh*AN['hip'],0); e=np.where(st&(s['knee']<0)&(vk>0),vk*A['knee'],0)+np.where(st&(s['hip']<0)&(vh>0),vh*2*A['hip'],0); y=np.where(st,np.abs(vy)*A['yaw'],0) if Gt['kind']!='level' and Gt['sgn']<0 else 0*a; o[i]=a+b+e+y
        for k,x in (('swing',a),('rod2',b),('bores',e),('yaw',y)): tm[k]+=x.sum()*dt/Gt['Tc']*60
    return o,tm
@njit(cache=False)
def rail_sim(Q,dt,cyc,V0,p0,q3,pset,ov,prset,D,Lf=6.3,Lc=3.,sub=8,K=1.3):
    """pressure at the four corners, bar gauge. Gas law K, pipe inertia and friction in the ring, relief at every corner, constant pump P3, make-up PR1 (opens fully 1 bar under its setting, 250 l/min)"""
    n=Q.shape[0]; E=((0,1,Lf),(2,3,Lf),(0,2,Lc),(1,3,Lc)); Ar=math.pi/4*D*D; q=np.zeros(4); Vg=np.full(4,V0*((p0+1)/(pset+1))**(1/K)); P=np.zeros((n,4)); h=dt/sub; p=np.zeros(4); sp=mk=0.
    for c_ in range(cyc):
        for t in range(n):
            for _ in range(sub):
                for i in range(4): p[i]=(p0+1)*(V0/Vg[i])**K-1 if Vg[i]<V0 else max(0.,p0-(Vg[i]-V0)*2)
                pr=250.*min(1.,max(0.,prset-min(p[1],p[3]))); net=np.zeros(4); net[1]=net[3]=(q3+pr)/2
                for j in range(4):
                    a,b,L=E[j]; v=q[j]/6e4/Ar; q[j]+=h*((p[a]-p[b])*1e5-(.03*L/D+.6)*870*v*abs(v)/2)*Ar/(870*L)*6e4; net[a]-=q[j]; net[b]+=q[j]
                for i in range(4):
                    r=max(0.,(p[i]-pset)/ov*300); Vg[i]=max(Vg[i]-(net[i]-Q[t,i]-r)*h/60,.3)
                    if c_==cyc-1: sp+=r*h
                if c_==cyc-1: mk+=pr*h
            if c_==cyc-1: P[t]=p
    return P,sp/(n*dt),mk/(n*dt)
def prefill_rail(Gt,q3=None,**k):
    x={**B,**k}; o,tm=rail_draw(Gt); Q=np.zeros((Gt['n'],4))
    for i in o: Q[:,CORN[i]]+=o[i]
    P,sp,mk=rail_sim(Q,Gt['dt'],8,x['pre_V0'],x['pre_p0'],x['q_p3'] if q3 is None else q3,x['rv6'],x['rv6_ov'],x['pr1'],x['line_D']); return dict(rails={i:P[:,CORN[i]] for i in o},lo=float(P.min()),hi=float(P.max()),mean=float(Q.sum(1).mean()),peak=float(Q.sum(1).max()),spill=sp,makeup=mk,parts=tm,leg_up=min(float(np.minimum(a,0).sum()*Gt['dt']/60) for a in o.values()),leg_dn=max(float(np.maximum(a,0).sum()*Gt['dt']/60) for a in o.values()))
def leg_dV(N,k=None,r=1.6):
    """oil (l) to take up load N kN on one leg at reach r: compression of the hip bores at their real pressure + leg and ground deflection. returns volume, bore pressure, foot/cylinder speed ratio"""
    th,kn,_,_=torques(l,r,H0,0,0); p=float(stance_bar(th,kn,N,0.,r,H0)['hip']); lev=abs(r/float(darm('hip',th))); Vb=2*A['hip']*.28+.006; return (Vb*p*1e5/B['K_oil']+N*1e3/(k or B['foot_k'])/lev*2*A['hip'])*1e3,p,lev
def stance_hp(Gt,every=20):
    """pump flow at the HP rail for stance legs and the pressure needed (bar), walking up-slope or on the level; only cylinders moving against their load draw pump oil"""
    N=foot_loads(Gt,math.pi if Gt['sgn']>0 else 0.,every); nT=Gt['n']//every; Q=np.zeros(nT); p=np.zeros(nT); lead=np.zeros(nT); W_h=(B['f_level'] if Gt['kind']=='level' else math.sin(math.radians(25))+f.C['walk_accel_g'])*W
    tot=sum(N.values())
    for i,d in Gt['L'].items():
        C=d['C']; pick=lambda a:Gt['R'](i,a)[::every]; n_=N[i]; on=n_>1; H=W_h*n_/tot
        qa=pick(C['q']); Ty=H*np.cos(qa)*(pick(C['r'])+l['coxa_m']); s=stance_bar(pick(C['th']),pick(C['kn']),n_,H*np.sin(qa)*Gt['sgn'],pick(C['r']),pick(C['h']))
        for k,nc in (('hip',2),('knee',1)):
            v_=pick(C['V'][k]); pr=s[k]; pump=on&(pr*v_>0); Ar=np.where(pr>0,A[k],AN[k]); Q+=np.where(pump,np.abs(v_)*Ar*nc*6e4,0); bk=0. if k=='hip' else np.where(pr>0,orp(np.abs(v_)*AN[k]*6e4,B['ors']['knee_rod'])*AN[k]/A[k],orp(np.abs(v_)*A[k]*6e4,B['ors']['knee_bore'])*A[k]/AN[k]); p=np.maximum(p,np.where(pump&(np.abs(v_)>1e-3),np.abs(pr)+bk,0)); lead=np.maximum(lead,np.where(on,np.abs(pr),0))
        vy=np.abs(pick(C['V']['yaw'])); a_,b_=A['yaw'],AN['yaw']; bf=orp(vy*a_*6e4,B['ors']['yaw_bore'])*a_+orp(vy*b_*6e4,B['ors']['yaw_rod'])*b_; preg=Ty/K['yaw']['arm_m']/(A['yaw']-AN['yaw'])/100+bf/(a_-b_); pf=Ty/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100+bf/(a_+b_); reg=preg<B['reg'][Gt['kind']]
        Q+=np.where(on,vy*np.where(reg,A['yaw']-AN['yaw'],A['yaw']+AN['yaw'])*6e4,0); p=np.maximum(p,np.where(on,np.where(reg,preg,pf),0))
    nT_=Gt['N']; Qtr=nT_*sum(leg_dV(W/ (6 if Gt['kind']=='level' else 7))[0] for _ in SEQ[Gt['kind']][0])/Gt['Tc']*60   # preload volume, l/min mean
    return Q,p,lead,Qtr
@njit(cache=False)
def accu(q,dt,qp,V0,p0,pmax,n=1.3):
    """rail with constant pump flow qp (l/min, stops at pmax) and gas volume V0 (l), precharge p0. returns lowest rail pressure, bar"""
    lo=V0*((p0+1)/(pmax+1))**(1/n); Vg=lo; pm=pmax
    for _ in range(3):
        for i in range(len(q)):
            Vg=max(Vg+(q[i]-qp)*dt/60,lo); pm=min(pm,(p0+1)*(V0/min(Vg,V0*.999))**n-1)
    return pm
def balance(kind,v,lift=None,stride=None,sgn=1,n=1600,**path):
    Gt=gait(kind,v,None,lift,stride,n,sgn,**path)
    if Gt is None: return None
    pf=prefill_rail(Gt); sw=swing_need(Gt,pf['rails']); q=sum(Gt['R'](i,o['q']) for i,o in sw.items()); pre=sum(Gt['R'](i,o['pre']) for i,o in sw.items()); need=max(o['need'].max() for o in sw.values()); Q,p,lead,Qtr=stance_hp(Gt)
    php=min(max(p.max()+B['hp_margin'],150),B['hp_max']); qs=q.mean(); psw=max(need+20,B['p_sw']); leak=20.; q2=qs*1.05+pf['makeup']      # l/min leakage and pilot make-up [A]; q2: what P2 must give, with 5 % leakage and prefill make-up
    kw=dict(swing=(qs*1.05*psw+pf['makeup']*B['rail_sw'])/600,stance=1.05*(Q.mean()+Qtr)*php/600,make=leak*30/600); hyd=sum(kw.values()); shaft=hyd/B['eta_pump']/B['eta_gear']+B['kw_p3']/B['eta_gear']+c['drive']['aux_kW']
    r=dict(v=v,ta=Gt['ta'],tt=Gt['tt'],Tc=Gt['Tc'],q_swing_mean=float(qs),q_swing_peak=float(q.max()),rail_need=float(need),pmin=float(min(o['pmin'] for o in sw.values())),rail_pre=(pf['lo'],pf['hi']),pA=max(o['pA'] for o in sw.values()),pf={k:v for k,v in pf.items() if k!='rails'},q_p2=float(q2),ac2=float(q.max()-q2),rail_lo=float(accu(q+pf['makeup'],Gt['dt'],float(q2),32.*B['n_ac2'],140.,B['rail_sw'])),bore_min=min(o['bmin'] for o in sw.values()),need_t=np.max([Gt['R'](i,o['need']) for i,o in sw.items()],0),pre_peak_leg=max(float(np.abs(o['pre']).max()) for o in sw.values()),pre_vol_leg=max(float(np.clip(o['pre'],0,None).sum()*Gt['dt']/60) for o in sw.values()),
      sec=dict((k,max(o['pk'][k] for o in sw.values())) for k in ('hip','knee','yaw')),qin_leg=max(o['qin'] for o in sw.values()),bore=dict((k,max(o['bore'][k] for o in sw.values())) for k in ('hip','knee','yaw')),ann_p=dict((k,max(o['pp'][k] for o in sw.values())) for k in ('hip','knee','yaw')),q_stance_mean=float(Q.mean()),q_stance_peak=float(Q.max()),q_preload=Qtr,p_stance=float(p.max()),hp_rail=php,kw_swing=kw['swing'],kw_stance=kw['stance'],shaft=shaft,Q=q,Gt=Gt,HP=Q+Qtr,HPn=Q)
    return r
def show(n,r): print(f"  {n}: swing {r['ta']:.2f} s, transfer {r['tt']:.2f} s, cycle {r['Tc']:.2f} s | swing rail mean {r['q_swing_mean']:.0f}, peak {r['q_swing_peak']:.0f} l/min, needs {r['rail_need']:.0f} bar | stance {r['q_stance_mean']:.0f} + preload {r['q_preload']:.0f} (peak {r['q_stance_peak']:.0f}) l/min at {r['hp_rail']:.0f} bar | section peaks {', '.join(k+' '+format(x,'.0f') for k,x in r['sec'].items())} | prefill {r['pre_peak_leg']:.0f} l/min per leg, {r['pre_vol_leg']:.1f} l | prefill rail: needs {r['pf']['mean']:.0f} l/min mean (swing {r['pf']['parts']['swing']:.0f}, rod 2 {r['pf']['parts']['rod2']:.0f}, yaw braking {r['pf']['parts']['yaw']:.0f}), {r['pf']['peak']:.0f} peak; P3 gives {B['q_p3']:.0f}, PR1 {r['pf']['makeup']:.0f}, {r['pf']['spill']:.0f} over the reliefs; {r['rail_pre'][0]:.1f}-{r['rail_pre'][1]:.1f} bar at the corners, {r['pA']:.1f} at most at a prefill valve (limit 16) | P2 {r['q_p2']:.0f} of 452 l/min | each AC2 {r['ac2']/B['n_ac2']:.0f} l/min of 908 | hydraulic {r['kw_swing']:.0f}+{r['kw_stance']:.0f} kW, engine {r['shaft']:.0f} kW")
SPOOL_MAX=1.5                    # peak spool flow allowed as a multiple of the 200 l/min rating (pressure drop 36 bar) [A-B5]
def ok(r,eng): return r is not None and r['pmin']>=0 and r['rail_need']<=r['rail_lo'] and r['pf']['lo']>=9. and r['q_p2']<=.95*B['p2_vg']*1.7 and 1.05*(r['q_stance_mean']+r['q_preload'])<=.95*B['p2_vg']*1.7 and r['pA']<=16. and r['ac2']/B['n_ac2']<=.9*908 and max(r['sec'][k_]/B['nsp'][k_] for k_ in r['sec'])<=SPOOL_MAX*B['q_sec'] and r['shaft']<=.95*eng
def vmax(kind,eng=315.,**k):
    lo_,hi_=(.10,.32) if kind=='level' else (.03,.16)      # halving down to 0.001 m/s; every limit gets worse with speed
    while hi_-lo_>.001: m_=(lo_+hi_)/2; lo_,hi_=(m_,hi_) if ok(balance(kind,m_,**k),eng) else (lo_,m_)
    return math.floor(lo_*1000)/1000
def pose_pressures(kind,fac,lost=False,naz=12,every=80):
    """bar at every gait pose, all slope directions, foot shear in any direction. Body tilted 5 deg against the slope, so feet sit at different heights"""
    Gt=gait(kind,.25 if kind=='level' else .10); Gt['sh']=SHIFT if kind!='level' else Gt['sh']; ush=0 if kind=='level' else UPS; best={'hip':0,'knee':0,'yaw':0,'N':0,'over':0,'cases':0,'r':[9,0]}; tl=0 if kind=='level' else math.tan(math.radians(5)); kh=.15 if kind=='level' else (KH if fac>1 else math.tan(math.radians(20)))
    for az in np.arange(naz)*2*math.pi/naz:
        u=(math.cos(az),math.sin(az))
        for x in (list(FEET) if lost else [None]):
            N=foot_loads(Gt,az,every,x,True)
            # discard instants where the lost leg is the one in the air (it carries nothing)
            use=np.ones(Gt['n']//every,bool) if x is None else ~Gt['R'](x,Gt['L'][x]['C']['sw'])[::every]
            for i,d in Gt['L'].items():
                C=d['C']; n_=N[i]*fac*use; xb=Gt['R'](i,C['xb'])[::every]; xf=xb-FEET[i][0]+SHIFT+ush*u[0]; yf=Y0+math.copysign(1,FEET[i][1])*ush*u[1]; r=np.hypot(xf,yf)-l['coxa_m']; best['r']=[min(best['r'][0],float(r.min())),max(best['r'][1],float(r.max()))]; h=H0+(xb*u[0]+FEET[i][1]*u[1])*tl; on=n_>1
                if not on.any(): continue
                for sg in (-1,0,1):
                    th,kn,_,_=torques(l,r[on],h[on],0,0); s=stance_bar(th,kn,n_[on],sg*kh*n_[on],r[on],h[on])
                    for k in ('hip','knee'): m=float(np.abs(s[k]).max()); best[k]=max(best[k],m)
                    best['over']+=int(((np.abs(s['hip'])>332)|(np.abs(s['knee'])>332)).sum()); best['cases']+=int(on.sum())
                best['yaw']=max(best['yaw'],float((kh*n_[on]*(r[on]+l['coxa_m'])).max()/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100)); best['N']=max(best['N'],float(n_.max()))
    return best
def faults():
    """single valve faults on a loaded stance leg: load kept when the holding valves are shut after 85, 100 and 200 ms. Loads 124 kN (mean on six feet) and 197 kN (W1 without its 1.3 factor); reach 1.4-1.86 m, worst value taken"""
    o=[]; TT=(.085,.1,.2)
    for nm,k in (('14.8 MN/m, leg on hard floor (E)',14.8e6),('10 MN/m (old value)',10e6),('100 MN/m, bare rock with no leg flex (D)',100e6)):
        for N in (124.,197.):
            w={}
            for r in (1.4,1.6,1.86):
                dv,p,lev=leg_dV(N,k,r); q=B['Q_or']*math.sqrt(p/320); w.setdefault('spool',[]).append([100*max(0,1-q*t/60/dv) for t in TT]); w.setdefault('mm',[]).append([q*t/6e4/(2*A['hip'])*lev*1e3 for t in TT])
                qr=B['q_rv']*math.sqrt(p/350); w.setdefault('rv',[]).append([dv/qr*60]); dp=B['hp_max']*AN['hip']/(2*A['hip']); v=(2*A['hip']*.28+.006)*dp*1e5/B['K_oil']*1e3; w.setdefault('rod',[]).append([100*(1-v/dv)]); w.setdefault('pb',[]).append([p+dp]); w.setdefault('p',[]).append([p])
            o.append(dict(k=nm,N=N,spool=np.min(w['spool'],0).round(),drop_mm=np.max(w['mm'],0).round(1),relief_s=float(np.min(w['rv'])),rod=float(np.min(w['rod'])),bore_max=float(np.max(w['pb'])),p=float(np.max(w['p']))))
    return o
def unload(Gt):
    """time (s) to let a leg down from its load just before lift to 30 bar through the restrictor, slowest leg"""
    lo=foot_loads(Gt,math.pi if Gt['sgn']>0 else 0.,1); b=(0,)
    for i,d in Gt['L'].items():
        sw=Gt['R'](i,d['C']['sw']); st=[j for j in range(len(sw)) if sw[j] and not sw[j-1]][0]-2; N=lo[i][st]; dv,p,_=leg_dV(N,None,float(Gt['R'](i,d['C']['r'])[st])); t=2*dv/p*(math.sqrt(p)-math.sqrt(min(p,30)))/(B['Q_or']/60/math.sqrt(320)); b=max(b,(t,i,N,p))
    return b
def sidestep(up=UPS+.05,S=.5):
    """25 deg sideways, stride 0.5 m, one leg at a time (package E order): shortest swing time that both rows can do, then speed"""
    for ta in np.arange(.4,2.5,.05):
        good=True
        for s in (-1,1):
            for d in (-1,1):
                C=leg_cycle(S/(7*ta+8*B['tt_slope']),8,ta,B['lift'],0.,math.radians(0),S,1600,shift=SHIFT,side=(s*up,d),**PATH); C['V']=cyl(C); C['T']=swing_torque(C,(0,0,-g)); o=swing_need(dict(L={'x':{'C':C}}))['x']; good&=o['pmin']>=0 and o['need'].max()<=186. and max(o['pk']['hip'],o['pk']['knee']/B['nsp']['knee'],o['pk']['yaw'])<=300
        if good: return ta,S/(7*ta+8*B['tt_slope'])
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
        r=R[nm]=balance(a,**k); show(nm,r); print('     annulus pressures',{q:round(x) for q,x in r['ann_p'].items()},'bar; bore flows (hip each, knee, yaw)',{q:round(x) for q,x in r['bore'].items()},f"l/min; spare on lowering {r['pmin']:.0f} bar, lowest bore pressure {r['bore_min']:.1f} bar")
    P_('3. RAIL ACCUMULATORS')
    for nm in list(R)[:3]:
        r=R[nm]; q=r['q_p2']
        for V0 in (32,64): lo=accu(r['Q']+r['pf']['makeup'],r['Gt']['dt'],q,float(V0),140.,B['rail_sw']); r[f'rail_lo{V0}']=float(lo); print(f"  {nm}: {V0} l at 140 bar precharge, pump {q:.0f} l/min: rail {lo:.0f}-{B['rail_sw']:.0f} bar (needs {r['rail_need']:.0f} at its worst instant)")
    P_('4. SPEED LIMITS (stride 1.0 m, transfer 0.44 s)'); lim={}
    for nm,k,kw in (('level','level',{}),('up','slope',{}),('down','slope',dict(sgn=-1)),('level, 0.65 m lift','level',dict(lift=.65)),('up, 0.65 m lift','slope',dict(lift=.65))): lim[nm]=vmax(k,**kw); print(f"  {nm}: {lim[nm]:.3f} m/s (engine at most 95 % of 315 kW, all leakage and prefill make-up counted)")
    for nm,a in (('level 0.2625 m/s',('level',.2625,1)),('up 0.105 m/s',('slope',.105,1)),('down 0.105 m/s',('slope',.105,-1))): x=balance(a[0],a[1],sgn=a[2]); lo=accu(x['Q']+x['pf']['makeup'],x['Gt']['dt'],x['q_p2'],32.*B['n_ac2'],140.,B['rail_sw']); out[nm]=[float(x['rail_need']),float(lo),float(x['pmin']),float(x['shaft']),x['sec'],float(x['qin_leg'])]; print(f"  5 % faster, {nm}: ok {ok(x,315)}, rail needs {x['rail_need']:.0f}, 2 x 32 l hold {lo:.0f} bar, spare {x['pmin']:.1f} bar, spool peaks {', '.join(k+' '+format(q/B['nsp'][k],'.0f') for k,q in x['sec'].items())} l/min (300 allowed), engine {x['shaft']:.0f} kW, bank inflow {x['qin_leg']:.0f} l/min, P2 {x['q_p2']:.0f} l/min of 452")
    st_=[max(float(np.abs(d['C']['V'][k][~d['C']['sw']]).max())*A[k]*6e4 for x in (balance('level',.2625),balance('slope',.105),balance('slope',.105,sgn=-1)) for d in x['Gt']['L'].values()) for k in ('hip','knee','yaw')]; pl_=leg_dV(W/6)[0]/.1*60/2; out['bore_check_flow']=st_+[pl_]; print(f"  flow through the bore checks in stance, one cylinder, l/min: hip {st_[0]:.0f}, knee {st_[1]:.0f}, yaw {st_[2]:.0f}; hip while preloading in 0.10 s {pl_:.0f} (4CK120 rated 120: used on hip and yaw bores)")
    P_('5. PRESSURE AT EVERY GAIT POSE'); pp={}
    for nm,a in (('level, 1.3 factor',('level',1.3)),('25 deg, 1.3 factor',('slope',1.3)),('25 deg, static',('slope',1.0)),('25 deg, one more leg lost, static',('slope',1.0,True))): b=pp[nm]=pose_pressures(*a); print(f"  {nm}: hip {b['hip']:.0f}, knee {b['knee']:.0f}, yaw {b['yaw']:.0f} bar; leg load {b['N']:.0f} kN; {b['over']} of {b['cases']} above 332 bar (lowest relief opening); reach {b['r'][0]:.2f}-{b['r'][1]:.2f} m")
    P_('6. SINGLE VALVE FAULTS ON A LOADED LEG'); fl=faults()
    for o in fl: print(f"  {o['k']}, {o['N']:.0f} kN, up to {o['p']:.0f} bar: spool stuck open to tank or hose burst, load kept {o['spool'][0]:.0f} / {o['spool'][1]:.0f} / {o['spool'][2]:.0f} % with valves shut after 85 / 100 / 200 ms (drop {o['drop_mm'][0]:.0f} / {o['drop_mm'][1]:.0f} / {o['drop_mm'][2]:.0f} mm); relief stuck open empties the leg in {o['relief_s']:.1f} s without make-up; rod side wrongly at {B['hp_max']:.0f} bar keeps {o['rod']:.0f} %, bore {o['bore_max']:.0f} bar")
    for nm in list(R)[:3]: u=unload(R[nm]['Gt']); out.setdefault('unload',{})[nm]=[float(u[0]),float(u[3])]; print(f"  unloading before lift, {nm}: {u[1]} {u[2]:.0f} kN, {u[3]:.0f} to 30 bar in {u[0]:.2f} s (proof-load phase 0.17 s)")
    tail={}
    for nm,a in (('level',('level',.25,1)),('up',('slope',.10,1)),('down',('slope',.10,-1))):
        o_=B['tt_level'],B['tt_slope']; tt=o_[0]
        while tt<.8:
            B['tt_level']=B['tt_slope']=tt; q_=balance(a[0],a[1],sgn=a[2])
            if not ok(q_,315): break
            tail[nm]=tt; tt+=.02
        B['tt_level'],B['tt_slope']=o_
    print('  longest transfer time that still meets the required speed, s:',{k:round(v,2) for k,v in tail.items()},'(0.44 required)')
    out['tt_max']={k:round(v,2) for k,v in tail.items()}
    P_('7. STIFFNESS, FREQUENCY AND POWER LOSS IN SWING'); C=R['level 0.25 m/s']['Gt']['L']['L1']['C']; I=sum(m*(pp_[0]**2+pp_[1]**2) for m,pp_ in pts(C['q'],C['th'],C['kn'])).max(); ky=B['K_oil']*AN['yaw']**2/(AN['yaw']*.21+.0012)*K['yaw']['arm_m']**2
    wy=math.sqrt(ky/I); om=np.abs(C['V']['yaw']).max()/K['yaw']['arm_m']; ppk=om*math.sqrt(ky*I)/K['yaw']['arm_m']/AN['yaw']/1e5; out['Iy']=float(I); out['kyaw']=float(ky); print(f"  leg yaw inertia {I:.0f} kg m2, oil spring {ky/1e6:.2f} MNm/rad, natural frequency {wy/2/math.pi:.1f} Hz (valve 17.5 Hz)"); print(f"  power lost at peak swing speed: rod oil alone would peak at {ppk:.0f} bar without a relief; see calc_hold.py section 6")
    P_('8. +/-20 %'); base=R['level 0.25 m/s']
    def var(nm,**kw):
        global W; old=dict(B); w0=W
        if 'W' in kw: W=W*kw.pop('W')
        if 'link' in kw: k_=kw.pop('link'); [LINK.__setitem__(a,(m*k_,d)) for a,(m,d) in list(LINK.items())]
        else: k_=1
        B.update(kw); a,b,d=balance('level',.25),balance('slope',.10),balance('slope',.10,sgn=-1); print(f"  {nm}: engine {a['shaft']:.0f} / {b['shaft']:.0f} kW level / up; swing rail needs {max(a['rail_need'],b['rail_need']):.0f} bar; spare on lowering {min(a['pmin'],b['pmin'],d['pmin']):.0f} bar"); W=w0; B.clear(); B.update(old); [LINK.__setitem__(a,(m/k_,d)) for a,(m,d) in list(LINK.items())]
    var('base'); var('mass +20 %',W=1.2,link=1.2); var('mass -20 %',W=.8,link=.8); var('valve and line losses +20 %',dp_sec=19.2,dp_hose=3.6,dp_hv=12.,dp_pre=2.22); var('prefill valves in a poor installation (150 l/min at 0.3 bar)',dp_pre=3.35); var('foot lift +20 %',lift=.30); var('level resistance +20 %',f_level=.18); var('level resistance doubled',f_level=.30); var('transfer time +20 %',tt_level=.528,tt_slope=.528); var('stance rail 60 bar higher (uneven load sharing)',hp_margin=90.); var('pump efficiency 0.85',eta_pump=.85)
    tr={k:float(np.abs(np.diff(clen(k,C['th'] if k=='hip' else C['kn']))).sum()) for k in ('hip','knee')}; tr['yaw']=float(np.abs(np.diff(C['q'])).sum())*K['yaw']['arm_m']; st=5000*P['duty']['time_split']['repositioning_walking']*3600*.25/c['gait']['stride_m']
    P_('9. CYLINDER TRAVEL IN 5 000 h'); print('  ',{k:f"{x:.2f} m per step, {x*st/1e3:.0f} km" for k,x in tr.items()},f"{st/1e6:.2f} million steps")
    P_('10. LEVEL GAIT ORDER, STABILITY WITH TWO LEGS IN THE AIR (0.05 g any direction)'); mm=ml=9; Gt=R['level 0.25 m/s']['Gt']
    for j in range(0,Gt['n'],20):
        ids=[i for i in FEET if not Gt['R'](i,Gt['L'][i]['C']['sw'])[j]]; p_=[(Gt['R'](i,Gt['L'][i]['C']['xb'])[j],FEET[i][1]) for i in ids]
        if len(ids)>6: continue
        for az in np.radians(range(0,360,15)):
            q=CG[:2]+np.array([-Gt['sh'],0])+CG[2]*.05*np.array([math.cos(az),math.sin(az)]); mm=min(mm,f.margin(p_,q)); ml=min(ml,min(f.margin(p_[:k]+p_[k+1:],q) for k in range(6)))
    print('  order','; '.join('+'.join(x) for x in SEQ['level']),f": margin {mm:.2f} m; {ml:.2f} m with a third leg lost")
    P_('11. VARIANTS')
    def lim3(): return [vmax('level'),vmax('slope'),vmax('slope',sgn=-1)]
    def alt(nm,key=None,**kw):
        old={k:(dict(v) if isinstance(v,dict) else v) for k,v in B.items()}; B.update(kw); v=lim3(); y=balance('slope',.10,sgn=-1); x=balance('level',.25); B.clear(); B.update(old); print(f"  {nm}: limits {v[0]} / {v[1]} / {v[2]} m/s level / up / down; at the required speeds engine {x['shaft']:.0f} kW level, spare on lowering {x['pmin']:.0f} level, {y['pmin']:.0f} down"); out.setdefault('alt',{})[key or nm]=v
    alt('CMA200 passes 200 l/min per section and not per spool (hip rod counts 1.5, knee rod 2.5)','cma_section',nsp=dict(hip=1.5,knee=2.5,yaw=1)); alt('spool passes 170 instead of 200 l/min at 16 bar','q170',q_sec=170.)
    alt('no prefill pump, all make-up from P2 through PR1 (P3 failed)','no_p3',q_p3=0.,kw_p3=0.); alt('one of the two swing accumulators lost','one_ac2',n_ac2=1); alt('P2 stays 260 cm3','p2_260',p2_vg=260.); alt('stance restrictors of 150 l/min on the yaw bores and 60 on the yaw rods (yaw bores had 150 before)','yaw_or',ors=dict(knee_bore=250.,knee_rod=100.,yaw_bore=150.,yaw_rod=60.)); alt('yaw rods with one stage B check','yaw3',hv=dict(hip=(1,),knee=(3,2),yaw=(2,1))); alt('knee rod with two checks in stage A','knee2',hv=dict(hip=(1,),knee=(2,2),yaw=(2,2)))
    kb=K['knee']['base_arm_m'],K['knee']['stroke_m']; K['knee']['base_arm_m']=1.66; alt('knee base pin moved to 1.66 m (change asked for)','knee_base'); K['knee']['base_arm_m']=kb[0]
    ta,vs=sidestep(); out['sidestep']=float(vs); print(f"  sidestep on 25 deg, stride 0.5 m, body 0.15 m uphill: swing {ta:.2f} s, {vs:.3f} m/s")
    fast={k:v for k,v in out.items() if '0.' in k}; keep=lambda r:{k:v for k,v in r.items() if isinstance(v,(int,float,dict,tuple)) and k!='Gt'}
    json.dump(dict(Iy=out['Iy'],kyaw=out['kyaw'],fast=fast,tt_max=out['tt_max'],unload=out['unload'],alt=out['alt'],sidestep=out['sidestep'],cases={k:keep(r) for k,r in R.items()},vmax=lim,poses=pp,travel_km={k:x*st/1e3 for k,x in tr.items()},vpk={k:float(np.abs(C['V'][k]).max()) for k in ('hip','knee','yaw')}),open(HERE/'gait.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s'); return R
if __name__=='__main__': main()
