"""Package C: cutting output, picks, cutting pattern, time per 100 t, dust water. Uses the common Phase 1 model unchanged. Run: python production.py"""
import json,math
import arm as A
from arm import P,T,f,FM
import cutting_model_check as cm
D=P['cutting_model']; rho=P['rock']['density_t_m3']['value']; ts=P['duty']['time_split']; sh=P['duty']['shift_h']; O={}; TG={50:30,75:20,100:10}
def rate(u): return f.low(T,u)*rho,f.icr(T['power_kW'],u,T['ucs_limit_MPa'])*rho
print('== 1. NET OUTPUT t/h: low (chain field factor 0.69, floor 0.4) - high (common model); target'); R={u:rate(u) for u in TG}
for u in TG: print(f"  {u:3} MPa  {R[u][0]:.1f} - {R[u][1]:.1f}   target {TG[u]}   low margin {R[u][0]/TG[u]-1:+.0%}   shift average {R[u][0]*ts['cutting']:.0f}-{R[u][1]*ts['cutting']:.0f}")
O['net_t_h']={u:[round(x,1) for x in R[u]] for u in R}
T80=dict(T,ucs_limit_MPa=80); O['net_if_limit_80']={u:[round(f.low(T80,u)*rho,1),round(f.icr(150,u,80)*rho,1)] for u in TG}; print('  if the 80 MPa on the maker quarry page is the true limit instead of 120:',O['net_if_limit_80'])
print('== 2. SENSITIVITY, low-high t/h at nominal 50 / 75 / 100 MPa'); base=dict(D)
def show(n,s=1.): v={u:tuple(round(x,1) for x in rate(u*s)) for u in TG}; print(f"  {n:34}",v,'fails:',[u for u in TG if v[u][0]<TG[u]] or 'none'); O.setdefault('sensitivity',{})[n]=v
show('base'); show('UCS +20 %',1.2); show('UCS -20 %',.8)
for k,n in (('pick_tip_angle_deg','pick tip angle'),('k_transfer','transfer ratio'),('spacing_to_depth','spacing to depth')):
    for x in (1.2,.8): D[k]=base[k]*x; show(f"{n} {'+' if x>1 else '-'}20 % ({D[k]:.3g})"); D[k]=base[k]
print('== 3. FIELD CHECK: EK 160 in 50 MPa limestone, Abu Dhabi, maker report'); q=72/1.5; print(f"  72 m3 in 90 min = {q:.0f} m3/h = {q*rho:.0f} t/h, {150/q:.1f} kWh/m3; model {R[50][1]/rho:.1f} m3/h at 50 MPa, so field/model {q*rho/R[50][1]:.1f}. Not used: one sales report whose trench width and depth are swapped in the text")
print('== 4. DEPTH OF CUT PER PICK at rated power (Goktan force, 25 picks engaged)')
a=math.radians(D['pick_tip_angle_deg']/2+D['pick_friction_angle_deg'])
for u in TG: st=u/D['ucs_to_tensile_ratio']*1e6; dd,dm=[math.sqrt(F*1e3/25/(4*math.pi*st*math.sin(a)**2/math.cos(a))) for F in (f.working_force_kN(T),80)]; print(f"  {u} MPa: {dd*1e3:.1f} mm at rated force, {dm*1e3:.1f} mm at 80 kN")
print('== 5. PICKS (107 on the tool at 800 mm width: 44 drum + 63 chain)')
pk={50:(2,3,20),75:(4,4.5,20),100:(5.5,6,100)}   # per 100 m3: maker trend / base / abrasive. Maker limestone data 2 at 30-40 MPa, 3 Riyadh, 4 at 70 MPa; EK 160 abrasive sandstone 20; literature up to 100
for u,(lo,b,hi) in pk.items():
    c=[n/100/rho*p for n,p in((lo,12),(b,20),(hi,30))]; n_=b/100*R[u][1]/rho*sh*ts['cutting']; print(f"  {u} MPa: {b} (range {lo}-{hi}) picks per 100 m3 -> GBP {c[1]:.2f} ({c[0]:.2f}-{c[2]:.2f}) per t at GBP 20 (12-30) per pick; {n_:.1f} picks a shift at the high rate, {n_*3:.0f} min to change; abrasive case {hi/100*R[u][1]/rho*sh*ts['cutting']:.0f} picks"); O.setdefault('picks',{})[u]=dict(per_100m3=[lo,b,hi],gbp_per_t=[round(x,2) for x in c])
print('== 6. PATTERN: 6 m face, stations 2.2 m apart, 0.8 m advance in two 0.4 m webs (drum centre x 5.8, 6.2), three vertical strips at y = 0 and +/-0.72 m, each cut top-down')
SW,HF,ADV,WEB,NS=2.2,6.0,.8,.4,3; V=SW*HF*ADV; t=V*rho; np_=NS*ADV/WEB; PASS=dict(retract=2.,chain_stop_start=2.,raise_with_slew=20.,approach=.25/.020); MOVE=130.; tp=sum(PASS.values()); ov=np_*tp+MOVE
print(f"  per station {V:.1f} m3 = {t:.0f} t, {np_:.0f} passes; per pass {PASS} = {tp:.1f} s; station move {MOVE:.0f} s (2.2 m side walk, level, lock, (A)); overhead {ov/60:.1f} min")
print("  the sump into the face is cutting: its rock is already in the cutting time. The first issue counted it twice (15 s per pass)")
for u in TG:
    o=[(60*100/r,100/t*ov/60,r/rho/(SW/NS*WEB)/3600*1000,r*ts['cutting']*sh/(18*HF*rho)) for r in [min(x,.020*SW/NS*WEB*3600*rho) for x in R[u]]]
    print(f"  {u} MPa: 100 t takes {o[1][0]:.0f}-{o[0][0]:.0f} min cutting + {o[0][1]:.0f} min raising and moving; down-feed {o[0][2]:.0f}-{o[1][2]:.0f} mm/s; an 18 m wide 6 m lift advances {o[0][3]:.2f}-{o[1][3]:.2f} m per shift"); O.setdefault('time_per_100t_min',{})[u]=[round(o[1][0]),round(o[0][0]),round(o[0][1])]
print(f"  raising and moving is {ov/60/(t/min(R[50][1],39.6)*60):.0%} of cutting time at the fastest rate (39.6 t/h, feed cap), {ov/60/(t/R[75][1]*60):.0%} at 75 MPa high; the duty split allows {ts['repositioning_walking']/ts['cutting']:.0%}")
for u in TG: v=R[u][1]/rho/(SW/NS*WEB)/3600; print(f"  {u} MPa: advance per drum turn {v/(T['rpm']/60)*1e3:.1f} mm")
print('== 6b. WITH THE FEED CAP AND THIS CYCLE TIME: t/h over cutting plus raising and moving; shift average with 25 % of the shift for clearing and service'); CAP=.020; Rc=CAP*SW/NS*WEB*3600*rho; av=ts['cutting']+ts['repositioning_walking']; print(f"  feed cap {CAP*1e3:.0f} mm/s = {Rc:.1f} t/h while cutting"); O['cycle']={}
for u in TG:
    r=[min(x,Rc) for x in R[u]]; e_=[t/(t/x+ov/3600) for x in r]; e25=[x/(1+ts['repositioning_walking']/ts['cutting']) for x in r]; mv=[ov/3600/(t/x) for x in r]; O['cycle'][u]=dict(cutting_only=[round(x,1) for x in r],with_moving=[round(x,1) for x in e_],shift_average=[round(x*av,1) for x in e_],moving_over_cutting=[round(x,2) for x in mv])
    print(f"  {u:3} MPa: cutting only {r[0]:.1f}-{r[1]:.1f}; with moving {e_[0]:.1f}-{e_[1]:.1f} (duty split of 25 %: {e25[0]:.1f}-{e25[1]:.1f}); target {TG[u]}: low {'meets' if e_[0]>=TG[u] else 'MISSES'}, high {'meets' if e_[1]>=TG[u] else 'MISSES'}; shift average {e_[0]*av:.1f}-{e_[1]*av:.1f}; moving/cutting {mv[0]:.0%}-{mv[1]:.0%}; share of the working time spent cutting {1/(1+mv[0]):.0%}-{1/(1+mv[1]):.0%}")
C6=json.load(open(A.HERE/'feed_caps_data.json')); S6=json.load(open(A.HERE/'swing_output_data.json')); vc=6/sum(w/x for w,x in zip((1,2)*2,C6['crest_feed_mm_s'])); P6=dict(retract=50/vc,chain_stop_start=2.,raise_with_slew=20.,approach=250/vc); tp6=sum(P6.values()); ov6=np_*tp6+MOVE; O['capped']=dict(pass_s=round(tp6,1),overhead_s=round(ov6))
wm=lambda x:t/(t/x+ov6/3600); LO=lambda k,j:[S6[k]['low'][j][0],S6[k]['low'][j][1]]
print(f"== 6d. WITH PACKAGE B'S SIX FLOW CAPS at {C6['chosen_mm_s']:.0f} mm/s and the capped path (feed_caps.py, swing_output.py): replaces 6b. Crest feed {vc:.0f} mm/s, so a pass takes "+', '.join(f'{k} {v:.0f}' for k,v in P6.items())+f' = {tp6:.0f} s; overhead {ov6/60:.1f} min a station')
for lab,g in (('caps nominal, no swing',lambda j:S6['nominal'][str(list(TG)[j])]),('caps at the low end, no swing',lambda j:LO('swing 0.0, power 1.0',j)),('caps at the low end, swing 30 %',lambda j:LO('swing 0.3, power 1.0',j)),('caps at the low end, swing 50 %',lambda j:LO('swing 0.5, trip 90',j)),('low end, worn picks 1.2, no swing',lambda j:LO('push ratio 1.2, swing 0.0',j)),('low end, worn picks 1.2, swing 30 %',lambda j:LO('push ratio 1.2, swing 0.3',j))):
    for j,u in enumerate(TG): x=g(j); y=[wm(v) for v in x]; O['capped'][f'{u} MPa, {lab}']=dict(cutting=x,with_moving=[round(v,1) for v in y],t_shift=[round(v*av*sh) for v in y]); print(f"  {u:3} MPa, {lab:36} cutting {x[0]:.1f}-{x[1]:.1f} (target {TG[u]} {'met' if x[0]>=TG[u] else 'MISSED'}); with moving {y[0]:.1f}-{y[1]:.1f}; {y[0]*av*sh:.0f}-{y[1]*av*sh:.0f} t in a shift of {sh} h")
print('== 7. DUST WATER'); tcut=sh*ts['cutting']*60*.75
for q in (2.4,3.2,5.,8.,12.): print(f"  {q:4} l/min: {q*tcut:5.0f} l per shift if valved on only under chain load ({tcut:.0f} min), {q*sh*ts['cutting']*60:5.0f} l if on through all cutting time; water by mass of rock {q*60/1e3/R[50][1]*100:.1f} / {q*60/1e3/R[75][1]*100:.1f} / {q*60/1e3/R[100][1]*100:.1f} % at 50/75/100 MPa high rate")
qn=4*.8; print(f"  chosen: 4 full-cone nozzles x 0.8 l/min at 5-6 bar = {qn:.1f} l/min -> {qn*tcut:.0f} l of the 700 l tank; 1 % water needs {.01*R[50][1]*1e3/60:.1f} l/min at 50 MPa, {.01*R[50][1]*1e3/60*tcut:.0f} l per shift"); O['water']=dict(l_min=qn,l_shift=round(qn*tcut),boost_l_min=8,l_shift_at_1_percent=round(.01*R[50][1]*1e3/60*tcut))
print('== 8. HOSES'); Q=350/6e4
for n,d in (('pressure DN38',38.1),('return DN51',50.8)): print(f"  {n}: {Q/(math.pi*d*d/4e6):.1f} m/s at 350 l/min")
print(f"  chain circuit pressure at 150 kW and 350 l/min: {150/Q/100:.0f} bar; at 80 kN 380 bar")
Mp=.6*.012**2/4*690e3; W_=4*Mp*.07/.35; print(f"== 9. FALLING ROCK: 12 mm S690 guard, 0.6 m wide, 0.7 m span, 70 mm dent absorbs {W_:.1f} kJ, a {W_*1e3/9.81/3:.0f} kg block from 3 m")
json.dump(O,open(A.HERE/'production_data.json','w'),indent=1)
