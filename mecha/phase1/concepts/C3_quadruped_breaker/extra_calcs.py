"""C3 quadruped breaker: sums the common calculator lacks. Run: python extra_calcs.py  (reads concept.yaml beside it and params.yaml).
Every constant marked A is an assumption; S/B grades refer to sources/SOURCES.md or report.md section 9."""
import sys, math, copy, json, pathlib, itertools
import numpy as np, yaml
sys.dont_write_bytecode=True
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[1]/'common'))
import firstpass as f
from cutting_model_check import P as PRM
c=yaml.safe_load(open(HERE/'concept.yaml')); R=f.run(c); G=9.81
W=R['walking']['weight_kN']; M=R['walking']['mass_kg']; FV=R['walking']['worst_leg_vertical_kN']; h=R['walking']['cog_walk'][2]
L=c['leg_geometry']; FEET={l['id']:np.array(l['foot'],float) for l in c['legs']}; x=c['x_design']
def hd(t): print('\n== '+t+' ==')
r1=lambda v,n=1: round(float(v),n)

# ---------------------------------------------------------------- 1 breaker reaction
def blow():
    hd('1 Breaker steady reaction (momentum balance)')
    P_in=96.; eta=0.65                     # S6 input; A blow efficiency 0.6-0.7
    for name,hz in (('normal stroke 550 bpm',550/60),('long stroke 380 bpm',380/60)):
        E=eta*P_in*1e3/hz; m=230.; e=0.3    # A piston 230 kg (steel 180 mm dia x 1.15 m), A rebound 0.3
        v=math.sqrt(2*E/m); F=m*v*(1+e)*hz/1e3
        print(f'{name}: blow {E/1e3:.1f} kJ, piston {v:.1f} m/s, mean casing recoil {F:.0f} kN')
    print('Tool must also be held on the rock; breaker weight does not help when horizontal. Feed force used:',c['tool']['feed_force_kN'],'kN (about 2x recoil).')
    print('Rule-of-thumb "lift the front of the tracks" on a 50 t excavator at 8 m reach, CoG 2.0 m behind front idler edge: about',r1(50*G*2.0/(8-2)),'kN; trade rule only, for vertical work.')

# ---------------------------------------------------------------- 2 production
def rates():
    hd('2 Net breaking rate, HB 4100 (96 kW = 129 hp), m3/h')
    kW=96.; hp=kW/0.7457; H=x['horizontal_factor']
    bil=lambda u,rqd: 4.24*hp*(u*(rqd/100)**(2/3))**-0.567                 # Bilgin 1996 via excerpts (B); P in hp
    aks=lambda u,gsi: 282.29*kW**0.036*gsi**-0.73*(u/5.1)**-0.17           # Aksoy 2011 slope form (B); BPI=UCS/5.1 (A)
    ene=lambda u: 0.65*kW*3.6/(0.35*u)                                     # A: SE = 0.35 UCS MJ/m3
    tal=[t/8/util for t in (240,300) for util in (0.60,0.75)]              # Tallinn 80-120 MPa, 240-300 t per 8 h, 3.0 t hammer (B)
    n_t=np.mean(tal)/2.5; hp3=81/0.7457; k=n_t/(4.24*hp3*(100*0.5**(2/3))**-0.567)   # A: 3.0 t hammer = 81 kW class, RQD 50
    print(f'Tallinn check: net {min(tal):.0f}-{max(tal):.0f} t/h at 60-75 % utilisation, mean {n_t:.1f} m3/h; Bilgin over-predicts, calibration factor {k:.2f}')
    print(f"{'UCS':>4} | massive: {'Bilgin RQD100':>13} {'x cal':>6} {'Aksoy GSI85':>11} {'energy':>7} -> {'ADOPTED m3/h (t/h)':>18} | jointed: {'Bilgin RQD50 x cal':>18} {'Aksoy GSI45':>11} -> t/h")
    out={}
    for u in (50,75,100):
        a=min(aks(u,85),ene(u))*H; out[u]=round(a,1)
        print(f'{u:4} |          {bil(u,100):13.1f} {bil(u,100)*k:6.1f} {aks(u,85):11.1f} {ene(u):7.1f} -> {a:8.1f} ({a*2.5:.0f}) {"":6}| {bil(u,50)*k*H:18.1f} {aks(u,45)*H:11.1f} -> {aks(u,45)*H*2.5:.0f}-{bil(u,50)*k*H*2.5:.0f}')
    for blk,t in (((.35,.35,.20),20),((.5,.5,.3),25)): print(f'placement check: {blk} m chip per {t} s blow+move = {np.prod(blk)*3600/t:.1f} m3/h')
    assert all(abs(out[u]-c['tool']['breaker_rate_m3_h'][u])<0.06 for u in out),('concept.yaml rates differ',out)
    for s in (0.8,1.2): print(f'rock strength x{s}: 100 MPa case -> {min(aks(100*s,85),ene(100*s))*H*2.5:.1f} t/h')

# ---------------------------------------------------------------- 3 leg workspace, torques, cylinders
HIP={k:np.array(v,float) for k,v in x['hip_yaw_axes'].items()}
def leg_state(foot_rel, dz):
    """foot_rel: foot xy relative to yaw axis in body frame; dz: foot height relative to body-level ground"""
    r=np.linalg.norm(foot_rel)-L['coxa_m']; z=-(L['femur_joint_height_m']-dz); k=f.ik(L,r,z)
    if k is None: return None
    th=math.degrees(math.atan2(k[1],k[0])); ph=math.degrees(math.atan2(z-k[1],r-k[0]))
    return r,z,k,th,180-(th-ph)              # femur angle, included knee angle
def workspace():
    """all foot positions used: (leg, r, z, k, femur angle, knee angle, yaw angle, Fv share)"""
    out=[]
    for mode,lvl,S,sh in (('level',0,x['stride_level_m'],x['body_shift_level']),('slope',c['body_level_capability_deg'],x['stride_slope_m'],x['body_shift_slope'])):
        for ph in range(4):
            cc=copy.deepcopy(c); cc['gait']['stride_m']=S; m,cg=f.masses(c,'walk'); lean=math.radians(max(0,25-lvl)) if lvl else 0
            for fr in (0,1):
                ft=f.gait_feet(cc,ph,fr); ids=list(ft); s=np.array(sh[ph],float)
                for az in range(0,360,15):
                    u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); q=cg[:2]+s+cg[2]*(math.tan(lean)+.05)*u
                    F=f.loads([ft[i] for i in ids],q,W)*1.3
                    for i,Fv in zip(ids,F):
                        rel=ft[i]-s-HIP[i]; dz=-math.tan(math.radians(lvl))*(ft[i]-s)@u
                        out.append((mode,i,rel,dz,Fv))
                    if not lvl: break
    return out
def legs():
    hd('3 Leg joints with real body shift and stride (calculator uses nominal reach only)')
    bad=0; T=dict(hip=[],knee=[],yaw=[]); rr=[]
    for mode,i,rel,dz,Fv in workspace():
        st=leg_state(rel,dz)
        if st is None: bad+=1; continue
        r,z,k,th,kn=st; rr.append((r,-z)); y0=HIP[i]; nom=FEET[i]-HIP[i]
        yaw=math.degrees(math.atan2(rel[1],rel[0])-math.atan2(nom[1],nom[0])); yaw=(yaw+180)%360-180
        for s in (-0.47,-0.1,0,0.1,0.47):
            fh=s*Fv; T['hip'].append((abs(s),Fv*r+fh*-z,th)); T['knee'].append((abs(s),Fv*(r-k[0])+fh*(-z+k[1]),kn))
        for s in (.1,.47): T['yaw'].append((s,s*Fv*(r+L['coxa_m']),yaw))
    rr=np.array(rr); print(f'infeasible poses {bad}; reach {rr[:,0].min():.2f}-{rr[:,0].max():.2f} m, femur-joint height above foot {rr[:,1].min():.2f}-{rr[:,1].max():.2f} m')
    res={}
    for j,v in T.items():
        a=np.array(v); real=a[a[:,0]<=.1001]; res[j]=a
        print(f'{j:5}: angle range {a[:,2].min():.0f} to {a[:,2].max():.0f} deg; torque with 0.47 Fv horizontal {a[:,1].min():.0f} to {a[:,1].max():.0f} kNm; with 0.10 Fv {real[:,1].min():.0f} to {real[:,1].max():.0f} kNm')
    print('common calculator values:',R['joints'])
    return res
def cyl(D,d): return math.pi/4*(D/1e3)**2, math.pi/4*((D/1e3)**2-(d/1e3)**2)
def cylinders(res):
    hd('4 Cylinder sizing at 330 bar working, 350 bar relief (excavator-class custom cylinders)')
    p=33e3                                    # kPa
    for j,s in x['cylinders'].items():
        A1,A3=cyl(s['bore'],s['rod']); n=s['n']; a=res[j]; lo,hi=a[:,2].min(),a[:,2].max(); need=dict(hip=R['joints']['hip_pitch_kNm'],knee=R['joints']['knee_kNm'],yaw=R['joints']['hip_yaw_kNm'])[j]
        if j=='yaw':
            arm=lambda q: s['arm']*np.cos(np.radians(q-(lo+hi)/2)); cap=lambda q:p*(A1+A3)*arm(q)
            u=min((cap(t[2])/max(t[1],1) for t in a)); stroke=2*s['arm']*math.sin(math.radians((hi-lo)/2))
            print(f"yaw : 2 x {s['bore']}/{s['rod']}, stroke {stroke*1e3:.0f} mm, one pushing one pulling, arm {s['arm']} m: capacity {cap((lo+hi)/2):.0f} kNm mid, worst capacity/need over workspace {u:.2f}; calculator torque {need} kNm"); continue
        P_,Q=s['p'],s['q']; off=s['offset']           # triangle: fixed pin p, lug q, angle = joint angle + offset
        def geo(q,P_=P_,Q=Q,off=off,sg=s['sign']):
            t=math.radians(sg*q+off); Lc=math.sqrt(P_*P_+Q*Q-2*P_*Q*math.cos(t)); return Lc,P_*Q*math.sin(t)/Lc
        ang=np.linspace(lo,hi,60); g=np.array([geo(q) for q in ang]); stroke=g[:,0].max()-g[:,0].min(); closed=g[:,0].min()
        ratio=min(((n*p*(A1 if t[1]*s['push_sign']>=0 else A3)*geo(t[2])[1])/abs(t[1]) for t in a if abs(t[1])>1)); capm=n*p*A1*g[:,1].max()
        I=math.pi/64*(s['rod']/1e3)**4; Fe=math.pi**2*206e6*I/(closed+stroke)**2; Fn=p*A1
        print(f"{j:4}: {n} x {s['bore']}/{s['rod']}, stroke {stroke*1e3:.0f} mm, pin-pin closed {closed*1e3:.0f} mm (needs >= {stroke*1e3+x['cyl_dead_length_mm']:.0f}), arm {g[:,1].min():.2f}-{g[:,1].max():.2f} m, best torque {capm:.0f} kNm, worst capacity/need {ratio:.2f}, rod-only Euler factor {Fe/Fn:.1f}")
        # calculator's worst torque at whichever angle: use mid-range arm
        print(f"      capacity at mid angle {n*p*A1*geo((lo+hi)/2)[1]:.0f} kNm against calculator worst {need} kNm; pressure there {need/(n*A1*geo((lo+hi)/2)[1])/100:.0f} bar; no-horizontal-force mean pressure is about half")
        s['_geo']=geo

# ---------------------------------------------------------------- 5 gait timing, flow, pumps
def gait():
    hd('5 Gait timing against pump flow (crawl: two swings with the body still, then one body move, repeated)')
    pu=x['pumps']; q1=pu['cc']*pu['rpm']/1000*.95; fk={}
    for n in (2,pu['n']):
        for mode,acap in (('level',x['accel_4leg_g']),('slope25',.05)):
            best=None
            for Tb in np.arange(1.8,9,.2):
                for ts in np.arange(1.2,5,.2):
                    adv=(x['stride_level_m'] if mode=='level' else x['stride_slope_m'])*4/3
                    if best and adv/(4*ts+2*Tb)<=best[2]['speed']: continue
                    q=hydro(mode if mode=='level' else 'slope',Tb,ts)
                    if q['peak_l_min']<=n*q1*x['accumulator_peak_factor'] and q['mean_l_min']<=n*q1 and q['body_accel_g']<=acap and q['pump_kW_one_circuit']<=x['walk_pump_shaft_kW']: best=(round(float(Tb),1),round(float(ts),1),q)
            print(f"{n} pumps ({n*q1:.0f} l/min, peaks x{x['accumulator_peak_factor']} from accumulators), {mode}: body move {best[0]} s, swing {best[1]} s -> {best[2]}")
            if n==pu['n']: fk[mode]=(best[2]['speed'],best[2]['body_peak_m_s'])
    print(f'breaker 250-320 l/min at 160-180 bar (S6): 320 l/min x 180 bar = {320*180/600:.0f} kW')
    return fk

def trap(t,r=0.3):
    """trapezoidal velocity law, ramps r of the time each side; peak velocity 1/(1-r) x mean"""
    v=1/(1-r); return v*t*t/(2*r) if t<r else (v*(t-r/2) if t<1-r else 1-v*(1-t)**2/(2*r))
def hydro(mode,Tb,ts,lift=None,N=40,half=True):
    """Time simulation of one gait cycle, vertical foot loads, no friction. Each cylinder: extension against load uses bore area,
    unloaded extension is regenerative (rod area). half=True: hip and yaw pairs run on one cylinder while its pressure stays <= 260 bar,
    the other floats on boosted return oil. Retraction against load uses ring area, overrunning strokes need no pump oil.
    Pump pressure per leg = highest load pressure of that leg + 25 bar (min 40 bar); one-circuit = highest of all legs."""
    lift=lift or x['lift_level_m' if mode=='level' else 'lift_slope_m']
    S=x['stride_level_m'] if mode=='level' else x['stride_slope_m']; sh=np.array(x['body_shift_level' if mode=='level' else 'body_shift_slope'],float); adv=S*4/3
    ph=[p[0] for p in c['gait']['phases']]; foot={i:FEET[i]+np.array([S*(.5-((-ph.index(i)-1)%4)/3) if i!=ph[0] else -S/2,0]) for i in FEET}
    body=sh[0].copy(); cyc=[]; nb=0
    for k in range(4):
        i=ph[k]; f0=foot[i].copy(); f1=f0+np.array([adv,0])
        for t in np.linspace(0,1,N): ff=dict(foot); ff[i]=f0+(f1-f0)*trap(t); cyc.append((ts/(N-1),body,ff,i,lift*min(1,3.5*t,3.5*(1-t))))
        foot[i]=f1; b1=np.array([S/3*(k+1),0])+sh[(k+1)%4]; d=np.linalg.norm(b1-body)
        if d>.05:
            for t in np.linspace(0,1,N): cyc.append((Tb/(N-1),body+(b1-body)*trap(t),dict(foot),None,0))
            nb+=1; amax=d/Tb**2/(.3*.7)/G; vmax=d/Tb/.7
        body=b1
    s=x['cylinders']; A={j:cyl(v['bore'],v['rod']) for j,v in s.items()}; last=None; vol=E1=E4=T=0; Q=[]; cg=np.array(R['walking']['cog_walk'][:2])
    for dt,b,ff,sw,z in cyc:
        ids=[i for i in ff if i!=sw]; F=dict(zip(ids,f.loads([ff[i] for i in ids],b+cg,W))); cur={}
        for i in ff:
            rel=ff[i]-b-HIP[i]; r,zz,kk,th,kn=leg_state(rel,z if i==sw else 0); fv=F.get(i,0)
            hipT=fv*r if i in F else -12*r; kneeT=fv*(r-kk[0]) if i in F else -10.       # swing leg weight about 1.2 t, A
            cur[i]=(s['hip']['_geo'](th),s['knee']['_geo'](kn),math.atan2(rel[1],rel[0]),hipT,kneeT)
        if last:
            qq=[];pp=[]
            for i in ff:
                ql=0; pl=40.
                for j,ix,tq in (('hip',0,3),('knee',1,4)):
                    d=cur[i][ix][0]-last[i][ix][0]; A1,A3=A[j]; m=s[j]['n']; load=cur[i][tq]*s[j]['push_sign']; Fc=abs(load)/cur[i][ix][1]/m
                    if half and j=='hip' and Fc*m/(A1 if load>=0 else A3)/100<=260: Fc*=m; m=1      # one of the pair powered, the other floating
                    if abs(d)<1e-7: continue
                    if d>0 and load>=0: ql+=m*d*A1; pl=max(pl,Fc/A1/100+25)
                    elif d<0 and load<0: ql-=m*d*A3; pl=max(pl,Fc/A3/100+25)
                    elif d>0: ql+=m*d*(A1-A3)
                dy=abs((cur[i][2]-last[i][2]+math.pi)%(2*math.pi)-math.pi); ql+=dy*s['yaw']['arm']*sum(A['yaw'])/(2 if half else 1); qq.append(ql); pp.append(pl)
            q=sum(qq); vol+=q*1e3; E4+=sum(a*b for a,b in zip(qq,pp))*100; E1+=q*max(pp)*100; Q.append(q*1e3/dt*60 if dt>0 else 0); T+=dt
        last=cur
    T=4*ts+Tb*nb
    return dict(speed=round(adv/T,3),cycle_s=round(T,1),body_accel_g=round(amax,3),body_peak_m_s=round(vmax,2),litres_per_cycle=round(vol),mean_l_min=round(vol/T*60),peak_l_min=round(float(np.percentile(Q,97))),pump_kW_per_leg_LS=round(E4/T/.88),pump_kW_one_circuit=round(E1/T/.88))

# ---------------------------------------------------------------- 6 engine and cooling
def engine():
    hd('6 Engine, cooling'); p=R['power']; d=c['drive']
    print('calculator:',p); need=p['engine_shaft_kW_needed']; print(f"Volvo Penta TAD883VE 235 kW: margin {235/need:.2f}; mass +20 % -> {235/(need*1.17):.2f}")
    walk=max(p['walk_level_kW'],p['walk_25deg_kW'])-d['aux_kW']; descend=W*.1*math.sin(math.radians(25))
    oilw=walk*(1-d['actuation_efficiency'])+15; oilb=96/d['tool_drive_efficiency']-96+.35*96+10
    print(f'oil heat: walking {oilw:.0f} kW, 25 deg descent {oilw*.4+descend:.0f} kW, breaking {oilb:.0f} kW -> oil cooler {1.15*max(oilw,oilb):.0f} kW at 35 degC air, 75 degC oil (UA {1.15*max(oilw,oilb)/40:.1f} kW/K)')
    print(f'engine coolant + charge air about 0.60 x 235 = {0.6*235:.0f} kW (A, TO VERIFY on engine data sheet); air flow for total at 20 K rise {(0.6*235+1.15*max(oilw,oilb))/(1.005*1.146*20):.1f} m3/s')
    print(f"fuel tank for 1.5 shifts: {p['shift_fuel_L']*1.5:.0f} l")

# ---------------------------------------------------------------- 7 power loss
def power_loss(fk):
    hd('7 R08 power loss: joints lock (pilot-operated load-holding valves on every cylinder)')
    for mode,(v,vp) in fk.items():
        k='level' if mode=='level' else 'slope25'; m=level_margin() if mode=='level' else R['walking'][k]['min_margin_m']
        w=math.sqrt(h/G); m4=four_leg_margin(mode)
        print(f'{mode}: three legs down, body creep <= {x["creep_speed_m_s"]} m/s: capture offset {x["creep_speed_m_s"]*w:.3f} m vs margin {m} m (margin already includes 0.05 g); four legs down at peak {vp:.2f} m/s: capture offset {vp*w:.2f} m vs margin {m4:.2f} m')
def level_margin():
    cc=copy.deepcopy(c); cc['gait']['body_shift_xy_per_phase']=x['body_shift_level']; cc['gait']['stride_m']=x['stride_level_m']; return f.run(cc)['walking']['level']['min_margin_m']
def four_leg_margin(mode):
    lv=c['body_level_capability_deg']; sh=np.array(x['body_shift_level'] if mode=='level' else x['body_shift_slope'],float); S=x['stride_level_m'] if mode=='level' else x['stride_slope_m']
    lean=0 if mode=='level' else math.radians(25-lv); cs=1 if mode=='level' else math.cos(math.radians(25)); cg=np.array(R['walking']['cog_walk']); mm=9
    cc=copy.deepcopy(c); cc['gait']['stride_m']=S
    for ph in range(4):
        a=f.gait_feet(cc,ph,1); sw=c['gait']['phases'][ph][0]; a[sw]=FEET[sw]+np.array([S/2,0])
        for q in (sh[ph],(sh[ph]+sh[(ph+1)%4])/2):
            for az in range(0,360,15):
                u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); sq=np.eye(2)-(1-cs)*np.outer(u,u)
                mm=min(mm,f.margin([sq@t for t in a.values()],cg[:2]+q+cg[2]*math.tan(lean)*u))
    return mm

# ---------------------------------------------------------------- 8 loss of a stance leg
def leg_loss():
    hd('8 R09 loss of one stance leg while another swings (3 -> 2 legs)')
    k=x['skid']; cg=np.array(R['walking']['cog_walk']); lv=c['body_level_capability_deg']; I=M*1.6**2       # A radius of gyration 1.6 m
    for mode,S,sh,az_list in (('level',x['stride_level_m'],x['body_shift_level'],[None]),('slope25',x['stride_slope_m'],x['body_shift_slope'],range(0,360,15))):
        cc=copy.deepcopy(c); cc['gait']['stride_m']=S; worst=dict(tilt=0,m=9,E=0,F=0); n=0; nf=0
        for clr in (k['clearance_m'],k['clearance_max_m']):
          worst=dict(tilt=0,m=9,E=0,pads=None); n=nf=0; where=''
          for ph,fr,az in itertools.product(range(4),(0,1),az_list):
            ft=f.gait_feet(cc,ph,fr); s=np.array(sh[ph],float); u=np.zeros(2) if az is None else np.array([math.cos(math.radians(az)),math.sin(math.radians(az))])
            lean=0 if az is None else math.radians(25-lv); tan_b=0 if az is None else math.tan(math.radians(lv))
            q=cg[:2]+s+cg[2]*math.tan(lean)*u
            # skid pads in the ground plane: hinge at frame side, link length, pad set 'clr' above local ground
            pads=[]
            for sx in (-k['x'],k['x']):
                for sy in (-1,1):
                    y=sy*2.6
                    for _ in range(40):
                        dep=k['hinge_z']+tan_b*(np.array([sx,y])@u)-clr; dep=min(max(dep,0.05),k['link']*.98); y=sy*(k['hinge_y']+math.sqrt(k['link']**2-dep**2))
                    pads.append(np.array([sx,y])+s)
            for lost in ft:
                keep=[ft[i] for i in ft if i!=lost]; a,b=keep; t=(b-a)/np.linalg.norm(b-a); nn=np.array([-t[1],t[0]])
                if (q-a)@nn<0: nn=-nn
                e=(q-a)@nn; ds=sorted([(p-a)@nn for p in pads],reverse=True); dmax=ds[0]
                near=[p for p in pads if (p-a)@nn>0.5]
                n+=1
                if not near: nf+=1; continue
                tilt=math.atan2(clr+k['stroke_m'],dmax); qq=q+nn*cg[2]*math.sin(tilt)
                mg=f.margin(keep+near,qq) if len(near)+2>=3 else -9
                E=W*(e*math.sin(tilt)+cg[2]*(1-math.cos(tilt)))
                if math.degrees(tilt)>worst['tilt']: worst['tilt']=math.degrees(tilt)
                if mg<worst['m']: worst['m']=mg; where=(ph,lost,az)
                if E>worst['E']: worst['E']=E
          print(f"{mode}, skid clearance {clr:.2f} m + {k['stroke_m']:.2f} m absorber: {n} cases, unprotected {nf}; worst added tilt {worst['tilt']:.1f} deg; min support margin after arrest {worst['m']:.2f} m (phase, lost leg, slope dir {where}); max energy {worst['E']:.0f} kJ -> mean absorber force {worst['E']/k['stroke_m']:.0f} kN total")
    belly=L['femur_joint_height_m']-.45
    print(f'without skids: 2 feet remain, always falls. Bare belly at {belly:.2f} m clearance, half-width 1.25 m: tilt {math.degrees(math.atan(belly/2.2)):.0f} deg before contact -> fails 10 deg.')
    print(f'belly at 0.30 m ride height (level only, no 0.5 m step, no slope levelling): about {math.degrees(math.atan(.30/2.2)):.0f} deg -> passes only on prepared floor.')
    # four legs down, body moving, one leg lost while either the front or the rear pad pair is passing over a 0.5 m edge
    for mode in ('level','slope25'):
        S=x['stride_level_m'] if mode=='level' else x['stride_slope_m']; sh=np.array(x['body_shift_level' if mode=='level' else 'body_shift_slope'],float); cc=copy.deepcopy(c); cc['gait']['stride_m']=S
        tl=0; mg=9; out3=n=0
        for ph in (1,3):
            a=f.gait_feet(cc,ph,1); sw=c['gait']['phases'][ph][0]; a[sw]=FEET[sw]+np.array([S/2,0]); d=np.array([S/3,0])
            for t_ in np.linspace(0,1,11):
                s=sh[ph]+(sh[(ph+1)%4]+d-sh[ph])*t_
                for az in ([None] if mode=='level' else range(0,360,15)):
                    u=np.zeros(2) if az is None else np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); q=cg[:2]+s+cg[2]*math.tan(0 if az is None else math.radians(25-lv))*u
                    for lost,pair in itertools.product(a,(-1,1)):
                        keep=[a[i] for i in a if i!=lost]; n+=1
                        if f.margin(keep,q)>=0: continue
                        out3+=1; pads=[np.array([pair*k['x'],sy*2.9])+s for sy in (-1,1)]
                        hh=f.hull(keep); best=None
                        for A,B in zip(hh,np.roll(hh,-1,0)):
                            tt=(B-A)/np.linalg.norm(B-A); nn=np.array([tt[1],-tt[0]])
                            if (q-A)@nn>0: best=(A,B,nn)
                        A,B,nn=best; near=[p for p in pads if (p-A)@nn>.5]
                        if not near: tl=99; continue
                        th=math.atan2(k['clearance_max_m']+k['stroke_m'],max((p-A)@nn for p in near)); tl=max(tl,math.degrees(th)); mg=min(mg,f.margin([A,B]+near,q+nn*cg[2]*math.sin(th)))
        print(f"{mode}, body move with 4 legs down, one pad pair raised over an edge: {n} cases, {out3} need arrest, worst added tilt {tl:.1f} deg, min margin after {mg:.2f} m")
    print('Rule for both: no leg may lift until all four pads read <= clearance_max above local ground (hardware interlock).')
    print(f"ignoring that rule at a 0.5 m edge: pad {0.5+k['clearance_m']:.2f} m high -> {math.degrees(math.atan((0.5+k['clearance_m'])/2.3)):.0f} deg -> would FAIL")

# ---------------------------------------------------------------- 9 arm
def arm():
    hd('9 Main arm: reach, feed force and passive force cap'); a=x['arm']; sh=np.array(a['shoulder_xz']); l1,l2,l3=a['boom_m'],a['stick_m'],a['tool_m']
    mb,ms,mt=[v*1.15*G/1e3 for v in a['masses_kg']]
    rows=[]
    for nme,tip,ang in (('high',(5.5,6.0),0),('low',(5.2,.5),0),('max_fwd',(6.5,3.0),0),('high, tool 30 deg down',(5.3,6.0),-30),('mid',(5.5,3.0),0)):
        d=np.array([math.cos(math.radians(ang)),math.sin(math.radians(ang))]); w=np.array(tip)-l3*d; v=w-sh; D=np.linalg.norm(v)
        if D>.99*(l1+l2) or D<abs(l1-l2)+.05: print(nme,'NOT reachable',r1(D,2)); continue
        al=math.acos((l1*l1+D*D-l2*l2)/(2*l1*D)); th=math.atan2(v[1],v[0])+al; e=sh+l1*np.array([math.cos(th),math.sin(th)])
        t=np.array(tip); hb=mb*(e[0]-sh[0])/2+ms*((e[0]+w[0])/2-sh[0])+mt*((w[0]+t[0])/2-.15-sh[0]); hs=ms*(w[0]-e[0])/2+mt*((w[0]+t[0])/2-.15-e[0])
        F=c['tool']['feed_force_kN']*1.25; mom=lambda o:-( (t-o)[0]*(-F*d[1])-(t-o)[1]*(-F*d[0]) )
        rows.append((nme,t,e,w,hb,hs,mom(sh),mom(e))); print(f'{nme}: shoulder hold {hb:.0f}, feed adds {-mom(sh):+.0f} kNm; elbow hold {hs:.0f}, feed adds {-mom(e):+.0f} kNm')
    Tb,Ts=a['shoulder_cap_kNm'],a['elbow_cap_kNm']; Fm=0; Fmin=1e9
    for nme,t,e,w,hb,hs,_,_ in rows:
        for q in range(0,360,10):
            u=np.array([math.cos(math.radians(q)),math.sin(math.radians(q))]); o1=(t-sh)[0]*u[1]-(t-sh)[1]*u[0]; o2=(t-e)[0]*u[1]-(t-e)[1]*u[0]
            lim=1e9
            for o,hold,cap in ((o1,hb,Tb),(o2,hs,Ts)):          # joint torque = hold + F*o (reaction on tip along u is -u) kept within +/-cap
                if abs(o)>1e-6: lim=min(lim,(cap+hold)/abs(o) if o<0 else (cap-hold)/abs(o)) if True else lim
            if lim<1e8: Fm=max(Fm,lim if lim<400 else 0); Fmin=min(Fmin,lim)
    print(f'with caps {Tb}/{Ts} kNm: tip force {Fmin:.0f} kN (weakest direction) up to {Fm:.0f} kN in kinematically strong directions')
    print(f"the calculator's LC2 uses {c['tool']['max_cutting_force_kN']} kN; an open-ended boom relief alone cannot guarantee it in singular directions, so a load-limiting pin/relief on the breaker cradle is required (see report)")
    print(f"sliding limit on 10 deg floor (level force, mu 0.6): {(R['mining']['mass_t']*G*(.6*math.cos(math.radians(10))-math.sin(math.radians(10)))):.0f} kN: above this the feet slide before the machine tips at z=6 m? tip limit {R['mining']['mass_t']*G*(2.6+R['mining']['cog_mine'][0]-R['mining']['cog_mine'][2]*math.tan(math.radians(10)))/6:.0f} kN")

# ---------------------------------------------------------------- 10 operator, ROPS, flyrock, rake
def operator():
    hd('10 Operator, flyrock, ROPS, raking')
    Lw=124
    for dist in (5.,6.):
        Lp=Lw-20*math.log10(dist)-8+3; print(f'outside cab at {dist} m: {Lp:.0f} dB(A) with +3 dB face reflection; 60 % of 8 h -> daily {Lp+10*math.log10(.6):.0f}; cab must attenuate >= {Lp+10*math.log10(.6)-80:.0f} dB')
    print(f'free-field level at 50 m {Lw-20*math.log10(50)-8+3:.0f}, 100 m {Lw-20*math.log10(100)-8+3:.0f}, 300 m {Lw-20*math.log10(300)-8+3:.0f} dB(A)')
    for v in (10,15,20):
        a=math.radians(40); y0=6; t=(v*math.sin(a)+math.sqrt((v*math.sin(a))**2+2*G*y0))/G; print(f'fragment {v} m/s from 6 m: range {v*math.cos(a)*t:.0f} m')
    m=M; print(f'ROPS ISO 3471 crawler row at {m/1e3:.1f} t: lateral {70000*(m/1e4)**1.2/1e3:.0f} kN, energy {13000*(m/1e4)**1.25/1e3:.0f} kJ, vertical {19.61*m/1e3:.0f} kN, longitudinal {56000*(m/1e4)**1.2/1e3:.0f} kN')
    fexc=(280/60,550/60); fn=1.5; print('cab mount 1.5 Hz: transmissibility at',[r1(q) for q in fexc],'Hz =',[r1(1/((q/fn)**2-1),3) for q in fexc],'(undamped); gait shift about 0.2 Hz passes straight through')
    print(f'rake: 0.35 m3 bucket (A) x 0.7 fill x 60/20 s = {0.35*.7*3:.2f} m3/min')

# ---------------------------------------------------------------- 11 sensitivity
def sens():
    hd('11 Sensitivity +/-20 %'); keys=lambda r:(r['walking']['slope25']['min_margin_m'],r['walking']['slip_fos_25deg'],r['walking']['worst_leg_vertical_kN'],r['mining']['LC1_working']['axis_horizontal']['tipping_fos'],r['mining']['LC1_working']['axis_horizontal']['sliding_fos'],r['mining']['LC2_stall']['axis_horizontal']['tipping_fos'],r['mining']['LC2_stall']['axis_horizontal']['sliding_fos'],r['joints']['hip_pitch_kNm'],r['power']['engine_shaft_kW_needed'])
    print('case: slope margin, slip FoS, leg kN, LC1 tip, LC1 slide, LC2 tip, LC2 slide, hip kNm, engine kW'); print('base',keys(R))
    for s in (.8,1.2):
        for nme in ('mass','cog_height','friction'):
            cc=copy.deepcopy(c); o=(f.S['mu_walk']['value'],f.S['mu_mine']['value'])
            if nme=='friction': f.S['mu_walk']['value'],f.S['mu_mine']['value']=o[0]*s,o[1]*s
            for m in cc['masses']:
                if nme=='mass': m['kg']*=s
                if nme=='cog_height':
                    for k in ('pos','pos_mine','pos_walk'):
                        if k in m: m[k]=[m[k][0],m[k][1],m[k][2]*s]
            print(nme,s,keys(f.run(cc))); f.S['mu_walk']['value'],f.S['mu_mine']['value']=o
    for F in (30,60,80):
        cc=copy.deepcopy(c); cc['tool']['feed_force_kN']=F; r=f.run(cc)['mining']['LC1_working']['axis_horizontal']; print('feed force',F,'kN: LC1',r['tipping_fos'],r['sliding_fos'])
    for F in (75,100,120):
        cc=copy.deepcopy(c); cc['tool']['max_cutting_force_kN']=F; r=f.run(cc)['mining']['LC2_stall']['axis_horizontal']; print('peak force',F,'kN: LC2',r['tipping_fos'],r['sliding_fos'])
    cc=copy.deepcopy(c); cc['stabilisers']=[]; r=f.run(cc)['mining']['LC2_stall']['axis_horizontal']; print('LC2 without skids:',r['tipping_fos'],r['sliding_fos'])
    cc=copy.deepcopy(c); cc['gait']['body_shift_xy_per_phase']=x['body_shift_level']; cc['gait']['stride_m']=x['stride_level_m']; print('level gait with its own smaller shift: margin',f.run(cc)['walking']['level']['min_margin_m'])
    cc['gait'].pop('body_shift_xy_per_phase'); print('no body shift at all: margins',f.run(cc)['walking']['level']['min_margin_m'],f.run(cc)['walking']['slope25']['min_margin_m'])

def cost():
    hd('12 Cost to prototype, GBP M (rates labelled in report)')
    t=0
    for k,v in x['cost_MGBP'].items(): t+=v; print(f'{k:55}{v:6.2f}')
    k=x['contingency']; print(f"{'subtotal':55}{t:6.2f}\n{'contingency '+str(int(k*100))+' %':55}{t*k:6.2f}\n{'TOTAL':55}{t*(1+k):6.2f}")
if __name__=='__main__':
    blow(); rates(); res=legs(); cylinders(res); fk=gait(); engine(); power_loss(fk); leg_loss(); arm(); operator(); sens(); cost()
