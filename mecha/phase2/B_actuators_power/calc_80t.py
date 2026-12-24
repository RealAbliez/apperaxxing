"""Package B, part 7: the 80 t machine. calc_gait.py sizes the power group for 80 t; here: the same parts at 76.5 t, the old engine at 80 t, leg pressures and the lost leg scaled to 80 t, drive variants (engine, splitter box, foot path, limits) and their mass. Centre of mass, legs and gait unchanged [A-B13]. Writes mass80.json. About 50 s. Run calc_gait.py, calc_loss.py and calc_system.py first."""
import json,sys,math,subprocess,time; import calc_gait as G; from calc_gait import *
t0=time.time(); KF=MT/76.5; O={}; W0=G.W; BASE=dict(B); PB0=dict(G.PATH); LD=json.load(open(HERE.parent/'loads/loads.json')); SY=json.load(open(HERE/'system.json'))
def lim(eng): return [vmax('level',eng),vmax('slope',eng),vmax('slope',eng,sgn=-1)]
P_('1. SPEED LIMITS, level / up / down, m/s (R07: 0.25 / 0.10 / 0.10)'); O['opt']={}
def case(tag,eng=ENG,m=MT,only=False,path=None,**k):
    B.update(k); G.PATH.update(path or {}); G.W=m*g; a=balance('level',.275); L=[vmax('level',eng)] if only else lim(eng); O['opt'][tag]=dict(vmax=L,kw275=round(a['shaft']),need=round(a['rail_need']),hold=round(a['rail_lo']),p2=round(a['q_p2']),share=round(a['lim_share'],2)); B.clear(); B.update(BASE); G.PATH.clear(); G.PATH.update(PB0); G.W=W0
    print(f"  {tag}: {' / '.join(format(x,'.3f') for x in L)}; at 0.275 level: engine {a['shaft']:.0f} kW of {.95*eng:.0f} (95 %), swing rail needs {a['rail_need']:.0f} and holds {a['rail_lo']:.0f} bar, P2 {a['q_p2']:.0f} l/min, limiters {a['lim_share']*100:.0f} %",flush=True); return a
a=case('DESIGN: X12, tandem pumps, 80 t'); O['a275']={k:round(float(a[k]),1) for k in ('shaft','rail_need','rail_lo','q_p2','lim_share')}
case('the same parts at 76.5 t',m=76.5,only=True); OLD=dict(rail_sw=190.,ac2_p0=145.,p_sw=182.,q_p3=195.,kw_p3=7.,eta_gear=.97,rpm=1.7); case('design of repair 3 (315 kW) at 80 t',315.,only=True,**OLD)
BOX=dict(eta_gear=.97); case('X12 with a splitter box (3 % loss)',only=True,**BOX); case('Volvo TAD1385VE, 405 kW, tandem pumps, 1 710 rpm',405.,only=True,rpm=1.71,q_p3=.97*223*1710/1500)
case('foot path even (rise in half the swing, same speed-up and slow-down)',only=True,path=dict(up=.5,rx=.325,rx2=.325))
LMX={**B['lim'],'level':{**B['lim']['level'],'knee_out':69.,'yaw':62e-3*A['yaw']*6e4}}; case('level limits 5 % wider: knee 69 l/min, yaw 62 mm/s (package E would have to agree)',only=True,lim=LMX)
P_('2. PRESSURES AND FOOT LOADS, SCALED WITH THE WEIGHT'); PB=LD['joints']; bk=13.5*AN['hip']/2/A['hip']; O['bar']={}
for nm,a,b,lm in (('hip W1',PB['pressure_bar_W1']['hip'],bk,332),('knee W1',PB['pressure_bar_W1']['knee'],0,332),('hip W4',PB['pressure_bar_W4']['hip'],bk,332),('knee W4',PB['pressure_bar_W4']['knee'],0,332),('yaw W1',PB['yaw_pressure_bar_W1'],0,304)): x=a*KF+b; O['bar'][nm]=round(x); print(f"  {nm}: {a+b:.0f} -> {x:.0f} bar; lowest relief opening {lm}, {(lm/x-1)*100:.0f} % above")
print(f"  280 bar foothold rule: 387 kN becomes {387*KF:.0f}, so either footholds above {280/387/KF:.3f} bar per kN are refused (the straight gait needs 0.722: FAILS) or the rule moves to {280*KF:.0f} bar"); O['rule']=[round(387*KF),round(280/387/KF,3),round(280*KF)]
for nm,a,lm in (('settled foot load after a lost leg',356,373),('peak',463,463),('foot pressure kPa',LD['foot']['W1_walking_vertical_incl_1.3'],None)):
    if lm: print(f"  {nm}: {a} -> {a*KF:.0f} kN, limit {lm}: {'ok' if a*KF<=lm else 'FAILS'}"); O[nm]=round(a*KF)
P_('3. LOST LEG AT 80 t'); x=subprocess.run([sys.executable,str(HERE/'calc_loss.py'),str(MT)],stdout=subprocess.PIPE,text=True,check=True).stdout; [print(y[2:]) for y in x.split('\n') if y.startswith('    ')]
P_('4. DRIVE OPTIONS, MASS OF THE POWER GROUP (limit 7 100)'); PW=SY['power_mass']; O['pack']={}
box=288-20-10      # Liebherr PVG 450 D for the through drives and part of the bell housing
for nm,d in (('DESIGN: Cummins X12 930 kg dry, tandem pumps',0),('X12 and Liebherr PVG 450 D splitter, 288 kg, four drives, 500 kW',box),('X12 at the maker\'s lower figure, 862 kg',862-930),('Volvo TAD1385VE 1 267 kg wet, aftertreatment scaled to 405 kW [A], tandem pumps',1267-990+180*(405/315-1)+1.7*.65*(405-373)),('Volvo and splitter PVG 450 D',1267-990+180*(405/315-1)+1.7*.65*(405-373)+box)): O['pack'][nm]=round(PW+d); print(f"  {nm}: {PW+d:.0f} kg ({d:+.0f}): {'ok' if PW+d<=7100 else 'FAILS'}")
print(f"  repair 3 (315 kW, 76.5 t): 7 082 kg. Taken out: splitter 160, fuel and tank 88, accumulators 44, pipe fittings 33. Added: engine set -67 (fluids now counted), cooler {SY['cooler']['kg']-1002:+.0f}, P3 +11, through drives and bell housing +27")
P1T=280e-6*350e5/2/math.pi; P3T=154e-6*15e5/2/math.pi; print(f"  tandem: P1 and P2 at 350 bar and full stroke take {P1T:.0f} Nm each, P3 {P3T:.0f}. Through drive of P1 carries {P1T+P3T:.0f} Nm of 1 915 to 2 225 (three figures found), the input shaft {2*P1T+P3T:.0f} of 5 780, P2's through drive {P3T:.0f}. The engine limits both together to {363e3/(1750*math.pi/30):.0f} Nm. Speed 1 750 rpm of 2 150 for the A15VLO280 and 1 800 for P3 (S-B37, S-B24)"); O['tandem']=[round(P1T+P3T),round(2*P1T+P3T)]
print(f"  a PVG 350 B (385 kW at 2 000 rpm = 1 838 Nm) would carry {(O['a275']['shaft']-35)*1e3/(1750*math.pi/30):.0f} Nm at 0.275 m/s but has no drive for P3")
P_('5. MASS THAT COULD STILL COME OUT (kg)')
for x,y in (('X12 at 862 kg',68),('aftertreatment at the 87 kg listed plus 40 for mounts',53),('oil tank 100 l smaller, after an air release test',115),('feed block low-pressure part in aluminium',15)): print(f"  {x}: {y}")
json.dump(O,open(HERE/'mass80.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
