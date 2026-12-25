"""Package B, part 12: study for a 90 t machine (D-66, INTERFACES P2-3.11). What the filed 80 t design carries, and what the smallest set of larger leg cylinders needs. The filed design (params.yaml bores) does not change here: the bores belong to the lead.
Uses the functions of calc_gait.py, calc_slope_land.py, calc_loss.py and calc_weight.py with other bores, limits and loads. Run those first. Writes study90.json. About 40 s."""
import sys,io,json,math,time,contextlib; import calc_gait as G; from calc_gait import *; from legmodel import torques as TQ
t0=time.time(); O={}; sys.argv=['calc_loss.py','90']; B0=json.loads(json.dumps(B)); A0,N0=dict(A),dict(AN); CK0=dict(CK); LO=json.load(open(HERE/'poses_E.json'))['loads']; LJ=json.load(open(HERE.parent/'loads/loads.json')); PJ=LJ['joints']; SY=json.load(open(HERE/'system.json'))
W1,W4,W4D=293.,440.,580.; EY=298/80      # D-66 foot loads at 90 t, kN; package E: highest yaw pressure after a lost leg, bar per t, true directions, present bores (its report, 706 048 cases)
ROD0=dict(hip=(190,130,95,120),knee=(220,160,120,150),yaw=(160,110,75,100)); NEW=dict(hip=(200,140,105,130),knee=(230,175,140,165),yaw=(170,115,85,105))      # bore, rod, bore in the rod, nose thread, mm
LEGG=json.load(open(HERE.parent/'G_leg_structure/results_mass.json'))['leg_total']      # package G's leg today, kg
FAR=97.; CF=60.; HP=31.      # V3 caps per stage and hip pair with the new bores, l/min; FAR1-16 goes to 114, 2CFRC60 to 60
src=lambda n,end: (lambda s:s[:s.index(end)])((HERE/n).read_text())
def cm(D,d,s): return 7850*math.pi/4*(((1.2*D)**2-D*D)*(s+.12)+d*d*(s+.20))+90*(D/.2)**1.8
def use(b,leg=LEGG):
    """switch to bores b: areas, link masses, limiters scaled so that every cylinder keeps its speed limit in mm/s"""
    q=leg/2787
    for k,(D,d,*_) in b.items(): A[k]=math.pi/4*(D/1e3)**2; AN[k]=A[k]-math.pi/4*(d/1e3)**2; CK[k]=cm(D/1e3,d/1e3,K[k]['stroke_m'])-dict(hip=33,knee=55,yaw=17)[k]
    LINK.update(coxa=((878+194+34)*q+CK['hip']+CK['yaw']+80,.20),femur=((666+132)*q+CK['hip']+.8*CK['knee']+45,1.00),tibia=((465+63)*q+.2*CK['knee']+5,.90),foot=((84+272)*q+30,1.80)); B.clear(); B.update(json.loads(json.dumps(B0)))
    for x in B['lim'].values(): x['hip']*=A['hip']/A0['hip']; x['yaw']*=A['yaw']/A0['yaw']; x['knee_rod']*=AN['knee']/N0['knee']; x['knee_in']*=A['knee']/A0['knee']; x['knee_out']*=A['knee']/A0['knee']
SETS=(('present bores',ROD0),('new bores',NEW))
P_('1. PRESSURES, bar (lowest relief opening: hip and knee 332, yaw 304)'); w=lambda v:float(np.nanmax(v))
def press(m):
    bk=13.5*AN['hip']/2/A['hip']; r={k:A0[k]/A[k] for k in A}; ry=(A0['yaw']+N0['yaw'])/(A['yaw']+AN['yaw']); f1=W1*m/90/LJ['foot']['W1_walking_vertical_incl_1.3']; o={'W1, worst reach and height':(PJ['pressure_bar_W1']['hip']*f1*r['hip']+bk,PJ['pressure_bar_W1']['knee']*f1*r['knee'],PJ['yaw_pressure_bar_W1']*f1*ry)}
    for tag,s,kh,nm in (('walk',m/80,KH,'released poses, walking x 1.3'),('lost',m/90*W4/370,.38,'released poses, leg lost, settled')):
        q=np.concatenate([np.array(v) for k,v in LO.items() if k.endswith(tag)]); r_,z,N,H,Y,V=q.T; th,kn=TQ(l,r_,z,0,0)[:2]; x=stance_bar(th,kn,N*s,H*s,r_,z); a=[stance_bar(th,kn,V*s,i*kh*V*s,r_,z) for i in (-1,1)]; yl=K['yaw']['arm_m']*(A['yaw']+AN['yaw'])*100
        o[nm+', true directions']=(w(x['hip'])+bk,w(abs(x['knee'])),EY*m*ry if tag=='lost' else w(Y*s*(r_+l['coxa_m']))/yl); o[nm+', side push any way']=(max(w(i['hip']) for i in a)+bk,max(w(abs(i['knee'])) for i in a),w(kh*V*s*(r_+l['coxa_m']))/yl)
    return o
for nm,b in SETS:
    use(b); print(f"  {nm}: "+', '.join(f'{k} {v[0]}/{v[1]}' for k,v in b.items()))
    for m in (80,86,88,90):
        o=press(m); O[f'bar {nm} {m}']={k:[round(x) for x in v] for k,v in o.items()}; print(f"    {m} t: "+'; '.join(f"{k} {' / '.join(format(x,'.0f') for x in v)}" for k,v in o.items()))
    o=press(90); cap={'hip, settled load, side push any way':90*332/o['released poses, leg lost, settled, side push any way'][0],'knee, W1':90*332/o['W1, worst reach and height'][1],'yaw, leg lost, true directions':90*304/o['released poses, leg lost, settled, true directions'][2]}; O['cap '+nm]={k:round(v,1) for k,v in cap.items()}; M_=304e5*(A['yaw']+AN['yaw'])*K['yaw']['arm_m']/1e3; O['moment '+nm]=round(M_); print(f"    highest mass, t: {O['cap '+nm]}; side moment at 304 bar {M_:.0f} kNm")
P_('2. LOST LEG AT 90 t: 440 kN SETTLED, 580 PEAK, 24 DIRECTIONS, 15 s')
for nm,b in SETS:
    rh,rk=[(ROD0[k][0]/b[k][0])**2 for k in ('hip','knee')]; use(ROD0); s=src('calc_loss.py',"show('hip at the rule, relief").replace('SETL,PEAK,SENS=356.*KF,463.*KF,485.*KF',f'SETL,PEAK,SENS={W4},{W4D},600.').replace('RULE=280/387.',f'RULE={.722*rh}').replace("KW=PB['knee']/N4",f"KW=PB['knee']/N4*{rk}")+"show('hip, steepest foothold of the gait, relief shuts at 88 %',RULE,2,rc=.88); show('knee, any reach, relief shuts at 88 %',KW,1,rc=.88)"
    t_=io.StringIO(); g_={'__name__':'x','__file__':str(HERE/'calc_loss.py')}
    with contextlib.redirect_stdout(t_): exec(s,g_)
    O['loss '+nm]=g_['O']['loss']; print(f"  {nm}:"); [print(x) for x in t_.getvalue().split('\n') if x.startswith('    hip') or x.startswith('    knee')]
P_('3. RODS AT 90 t (calc_weight.py with these sizes, loads x 90/76.5)')
S0=src('calc_weight.py','NC=3000*65*60').replace('FT=80/76.5','FT=90/76.5').replace("(('hip',281),('knee',312),('yaw',291))","[(k,DW[i]) for i,k in enumerate(('hip','knee','yaw'))]").replace('def column(','[CY.__setitem__(k,(CY[k][0],BO[k][0]/1e3,BO[k][1]/1e3,BO[k][2]/1e3)+CY[k][4:7]+(BO[k][3]/1e3,)) for k in BO]\ndef column(',1)
for nm,b in SETS:
    use(b); g_=dict(BO=b,DW=O[f'bar {nm} 90']['W1, worst reach and height'],__name__='x',__file__=str(HERE/'calc_weight.py'))
    with contextlib.redirect_stdout(io.StringIO()): exec(S0,g_)
    kg=0; print(f"  {nm}:")
    for k,n in (('hip',2),('knee',1),('yaw',2)): r=g_['R1'][k]; F_=g_['O']['fatigue'][k]; d_=max(F_[x] for x in ('body','bore_end','nose_thread','eye_thread')); e=r['kg_solid']-r['saves']; kg+=n*e; O[f'rod {nm} {k}']=dict(kg=round(e),stress=r['stress'][1],limit=r['limit'],buckling=r['buckling'][1],nose=r['nose_preloaded'],seat=r['seat_MPa'],damage=round(float(d_),2),ok=bool(r['pass'] and d_<=1)); print(f"    {k} {b[k][0]}/{b[k][1]}, rod bore {b[k][2]}: {e:.0f} kg; {r['stress'][1]} MPa, nose preloaded {r['nose_preloaded']}, plug seat {r['seat_MPa']} of {r['limit']}; buckling {r['buckling'][1]}; fatigue {d_:.2f} -> {'PASS' if O[f'rod {nm} {k}']['ok'] else 'FAILS'}")
    O['cyl '+nm]=kg
use(NEW); oil=8*.62*(2*(A['hip']-A0['hip'])*.59+(A['knee']-A0['knee'])*.64+2*(A['yaw']-A0['yaw'])*.42)*870; O['mass']=dict(leg=round(SY['leg_mass']+O['cyl new bores']-O['cyl present bores']),power=round(SY['power_mass']+oil)); print(f"  leg services {SY['leg_mass']:.0f} -> {O['mass']['leg']} kg (limit 1 250); power {SY['power_mass']:.0f} -> {O['mass']['power']} kg with {oil:.0f} kg more oil in the cylinders (limit 7 100)")
P_('4. SPEED, ENGINE, PUMPS, COOLER')
def power(nm,m,vm=True):
    G.W=m*g; x=[balance('level',.25),balance('slope',.10),balance('slope',.10,sgn=-1)]; h=x[0]['shaft']-c['drive']['aux_kW']; v=vmax('level') if vm else 0; O[f'power {nm} {m}']=dict(kw=[round(i['shaft']) for i in x],p2=round(x[0]['q_p2']),heat=round(h),level=v,spool=round(max(x[0]['sec'][k]/B['nsp'][k] for k in x[0]['sec']))); print(f"  {nm}, {m} t: engine {' / '.join(format(i['shaft'],'.0f') for i in x)} kW of 345; P2 {x[0]['q_p2']:.0f} of 466 l/min; swing rail needs {x[0]['rail_need']:.0f} / {x[1]['rail_need']:.0f} / {x[2]['rail_need']:.0f}, holds {x[0]['rail_lo']:.0f} / {x[1]['rail_lo']:.0f} / {x[2]['rail_lo']:.0f} bar; spool {max(x[0]['sec'][k]/B['nsp'][k] for k in x[0]['sec']):.0f} of 300 l/min; oil heat {h:.0f} kW + 15 % = {1.15*h:.0f} of {SY['cooler']['oil']:.0f}; level limit {v:.3f} m/s",flush=True)
use(ROD0); [power('present bores',m) for m in (86,88,90)]; use(NEW); [power('new bores',m) for m in (86,88,90,110)]; use(NEW,3200.); power('new bores, structure of a leg 3 200 kg',90)
P_('5. PRESS-DOWN ON 25 deg AND SPEED (the slope limit is the landing time)'); LS=src('calc_slope_land.py',"P_('1. PRESS")
def land(nm,b,m,q,give=.012,stride=1.,leg=LEGG):
    use(b,leg); g_={'__name__':'x','__file__':str(HERE/'calc_slope_land.py')}; exec(LS.replace('/49/TW',f"/{49*AN['knee']/N0['knee']}/TW"),g_); g_['case'](f'{nm}, {m} t, {q:.0f} l/min, {give*1e3:.0f} mm, stride {stride} m',float(m),q,1.2,give,stride); O.setdefault('land',{}).update(g_['O']); return g_
q1=FAR+HP; [land('present',ROD0,m,116.) for m in (86,88,90)]; [land('new',NEW,m,q1) for m in (86,88,90,93)]; TW=1-B0['lim_tol']; qlo,qhi=FAR*.9+HP*.95,FAR*1.1+HP*1.05; land('new, caps low',NEW,90,qlo/TW); land('new, caps high',NEW,90,qhi/TW); land('new, structure of a leg 3 200 kg',NEW,90,q1,leg=3200.); land('new',NEW,90,q1,stride=1.1); g_=land('new, soft ground',NEW,90,q1,.027,1.1); land('new, soft ground',NEW,90,q1,.027)
use(NEW); q2=q1+CF; O['press']=dict(slope=[round(qlo),round(q1),round(qhi)],level=[round(qlo+CF*.95),round(q2),round(qhi+CF*1.05)]); print(f"  press-down {O['press']['slope']} on slopes, {O['press']['level']} l/min on the level (low, nominal, high). Same foot speed as before: {116/A0['hip']/1e4:.2f} -> {q1/A['hip']/1e4:.2f} l/min per cm2. Level landing, {103*90/80:.0f} kN: {g_['land'](q2,90*103/130,.012):.2f} s, {.53:.2f} s in the gait")
y9=max(O['power new bores 90']['spool'],0); print(f"  yaw rod relief RV8 is rated 250 l/min; a swinging leg now pushes up to {y9} l/min through it after a power loss ({O['power present bores 90']['spool']} before): its curve must be read"); print('  limiters, l/min: '+', '.join(f"{s} {k} {v:.1f}" for s in ('slope','level') for k,v in B['lim'][s].items()))
O['lim']=B['lim']; json.dump(O,open(HERE/'study90.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s, processor {time.process_time():.0f} s')
