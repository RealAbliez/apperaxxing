"""Package B, part 7: separate check at 80 t instead of 76.5. Centre of mass, legs and gait unchanged [A-B13]. Speeds, engine, pressures, lost leg, cooling, and what gives 10 % speed margin. Writes mass80.json. About 40 s. Run calc_gait.py and calc_loss.py first."""
import json,sys,math,subprocess,time; import calc_gait as G; from calc_gait import *
t0=time.time(); MT=80.; KF=MT/76.5; O={}; W0=G.W; BASE=dict(B); LD=json.load(open(HERE.parent/'loads/loads.json')); AUX=c['drive']['aux_kW']; HO=json.load(open(HERE/'loss.json'))
CS=(('level','level',1,.25),('up','slope',1,.10),('down','slope',-1,.10))
def lim(eng): return [vmax('level',eng),vmax('slope',eng),vmax('slope',eng,sgn=-1)]
P_(f'1. PRESENT DESIGN AT {MT:.0f} t'); G.W=W0*KF; O['now']={}
for nm,k,s,v in CS:
    r=balance(k,v,sgn=s); O['now'][nm]={a:round(float(r[a]),1) for a in ('shaft','rail_need','rail_lo','pmin','q_p2','p_stance','hp_rail','lim_share')}; O['now'][nm]['stance']=round(1.05*(r['q_stance_mean']+r['q_preload'])); print(f"  {nm} {v}: {'ok' if ok(r,315) else 'FAILS'}; engine {r['shaft']:.0f} of 299 kW; swing rail needs {r['rail_need']:.0f}, holds {r['rail_lo']:.0f} bar; P2 {r['q_p2']:.0f} and P1 {1.05*(r['q_stance_mean']+r['q_preload']):.0f} of 452 l/min; stance rail {r['hp_rail']:.0f} bar; limiter use {r['lim_share']*100:.0f} %")
L=O['now']['vmax']=lim(315.); print(f"  speed limits level / up / down: {L[0]} / {L[1]} / {L[2]} m/s, margin {(L[0]/.25-1)*100:.0f} / {(L[1]/.1-1)*100:.0f} / {(L[2]/.1-1)*100:.0f} %")
P_('2. PRESSURES AND FOOT LOADS, SCALED WITH THE WEIGHT'); PB=LD['joints']; bk=13.5*AN['hip']/2/A['hip']; O['bar']={}
for nm,a,b,lm in (('hip W1',PB['pressure_bar_W1']['hip'],bk,332),('knee W1',PB['pressure_bar_W1']['knee'],0,332),('hip W4',PB['pressure_bar_W4']['hip'],bk,332),('knee W4',PB['pressure_bar_W4']['knee'],0,332),('yaw W1',PB['yaw_pressure_bar_W1'],0,304)): x=a*KF+b; O['bar'][nm]=round(x); print(f"  {nm}: {a+b:.0f} -> {x:.0f} bar; lowest relief opening {lm}, {(lm/x-1)*100:.0f} % above")
print(f"  280 bar foothold rule: 387 kN becomes {387*KF:.0f}, so either footholds above {280/387/KF:.3f} bar per kN are refused (the straight gait needs 0.722: FAILS) or the rule moves to {280*KF:.0f} bar"); O['rule']=[round(387*KF),round(280/387/KF,3),round(280*KF)]
for nm,a,lm in (('settled foot load after a lost leg',356,373),('peak',463,463),('foot pressure kPa',LD['foot']['W1_walking_vertical_incl_1.3'],None)):
    if lm: print(f"  {nm}: {a} -> {a*KF:.0f} kN, limit {lm}: {'ok' if a*KF<=lm else 'FAILS'}"); O[nm]=round(a*KF)
P_('3. LOST LEG AT 80 t'); x=subprocess.run([sys.executable,str(HERE/'calc_loss.py'),str(MT)],stdout=subprocess.PIPE,text=True,check=True).stdout; [print(y[2:]) for y in x.split('\n') if y.startswith('    ')]
P_('4. COOLING'); O['cool']={}
def core(oil,eng): od=oil*1.15; return od,1.7*od*40/30+1.7*.65*eng
base=core(251.,315.)[1]
for nm,kw,en in (('present cooler, level 0.25',O['now']['level']['shaft'],315.),):
    q=kw-AUX; print(f"  {nm}: {q:.0f} kW into the oil, cooler {251*1.15:.0f}: spare {(251*1.15/q-1)*100:.0f} %, tank {35+30*q/(251*1.15):.0f} C (limit 65)"); O['cool']['now']=[round(q),round(35+30*q/(251*1.15))]
P_('5. WHAT GIVES 10 % MARGIN AT 80 t: 0.275 LEVEL, 0.110 UP AND DOWN'); O['opt']={}
def show5(tag,eng,**k):
    B.update(BASE); B.update(k); a=balance('level',.275); d=balance('slope',.11,sgn=-1); L=lim(eng); O['opt'][tag]=dict(vmax=L,kw275=round(a['shaft']),need=round(a['rail_need']),hold=round(a['rail_lo']),p2=round(a['q_p2']),share=round(a['lim_share'],2)); print(f"  {tag}: limits {L[0]} / {L[1]} / {L[2]}; at 0.275 the engine gives {a['shaft']:.0f} kW ({a['shaft']/.95:.0f} rated), swing rail needs {a['rail_need']:.0f}, holds {a['rail_lo']:.0f}, P2 {a['q_p2']:.0f} of {.95*B['p2_vg']*1.7:.0f} l/min, limiters {a['lim_share']*100:.0f} %",flush=True); B.clear(); B.update(BASE); return a
NEW=dict(rail_sw=210.,ac2_p0=160.); vp=lambda cc,n=1700:dict(q_p3=.97*.97*cc*n/1e3,kw_p3=7*cc/122*n/1700)
show5('315 kW, swing rail 210 bar',315.,**NEW); show5('383 kW, swing rail 210 bar',383.,**NEW); a=show5('PACKAGE: 383 kW, swing rail 210 bar, P3 154 cm3',383.,**NEW,**vp(154))
print('  the 0.275 is the top of the package at 1 700 rpm: P2 and the yaw limiters are both used up there. 10 % is met with nothing to spare')
G.W=W0; show5('76.5 t with the package, for comparison',383.,**NEW,**vp(154))
q=a['shaft']-AUX; o_,m_=core(q,383.); print(f"  its cooling: {q:.0f} kW into the oil at 0.275; the present cooler would let the tank reach {35+30*q/(251*1.15):.0f} C (above 65, FAILS if held long). Cooler for it {o_:.0f} kW oil and {.65*383:.0f} kW engine: {m_:.0f} kg against {base:.0f}, {m_-base:+.0f} kg; engine part only {1.7*.65*(383-315):+.0f} kg"); O['cool']['opt']=[round(q),round(35+30*q/(251*1.15)),round(m_-base),round(1.7*.65*68)]
P_('6. MASS OF THE PACKAGE (engine and pump masses: S-B24, S-B33, S-B34; the rest estimates)'); NOW=json.load(open(HERE/'system.json'))['power_mass']; co=m_-base; O['pack']={}
for nm,e1,e2 in (('Volvo Penta TAD1385VE, 405 kW, 1 215 kg',1215-1057,1215-1057),('Cummins X12, 383 kW, 862 to 930 kg',862-1057,930-1057)): lo,hi=e1+34-23+co,e2+34-23+co; O['pack'][nm]=[round(lo),round(hi)]; print(f"  {nm}: engine {e1:+.0f} to {e2:+.0f}, P3 +11, cooler {co:+.0f}: {lo:+.0f} to {hi:+.0f} kg, power group {NOW+lo:.0f} to {NOW+hi:.0f} of 7 100: {'ok' if NOW+hi<=7100 else 'FAILS'}")
print(f"  engine torque needed at 1 700 rpm for {a['shaft']/.95:.0f} kW: {a['shaft']/.95e-3/(1700*math.pi/30):.0f} Nm")
P_('7. MASS THAT COULD COME OUT (kg)'); hvo=377*1.2; OUT={'no loss, maker data or drawing work only':{'fuel 550 -> 470 l (1.2 shifts on HVO), smaller tank':80*.84+145*80/550,'Rexroth HAB accumulators for 2 x 32 l and 20 l':2*(102-85)+63-53,'pipe fittings 20 % instead of 30 % of the pipe':.1*330},
 'only if a maker or a test proves it':{'P1 and P2 in tandem, no splitter gearbox':150,'Cummins X12 engine, low figure':1057-930,'oil tank 100 l smaller':100*.87+28,'feed block low-pressure part in aluminium':15},'not advised':{'one swing accumulator (0.236 m/s, fails R07)':102,'yaw flow limiters (computer fault fails)':78,'cooler without its 15 % margin':.15/1.15*493*1.7}}; O['out']={}
for k,v in OUT.items(): O['out'][k]=round(sum(v.values())); print(f"  {k}: {sum(v.values()):.0f}",{x:round(y) for x,y in v.items()})
json.dump(O,open(HERE/'mass80.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
