"""Package B, part 4: separate feed valve for cutting with monitored spools (CR-C11), its flow device, the option of six line caps, and the walk-on valve cover (CR-D10). Arm geometry from package C, read only. Writes feed.json. About 25 s."""
import sys,json,math,time,itertools,warnings,numpy as np,pathlib; sys.dont_write_bytecode=True; warnings.simplefilter('ignore')
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as AR
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); JN=('lift','stick','tilt'); G3=(AR.LIFT,AR.STICK,AR.TILT); VMAX=25.   # mm/s, drum speed a jammed spool may reach. The PL e speed trip stays at 24; 24 here would cost 1 % of R11 at 50 MPa
Ab=np.array([g['n']*AR.area(g['bore']) for g in G3]); Ar=Ab-np.array([g['n']*AR.area(g['rod']) for g in G3]); RT=Ar/Ab
AD=json.load(open(HERE.parent/'C_mining_tool/arm_data.json')); ST={j:(AD['cylinders'][j]['pin_min'],AD['cylinders'][j]['pin_min']+AD['cylinders'][j]['stroke']) for j in JN}
def feas(r,z,b):      # pose reachable, inside strokes and tilt range, 0.10 m clear of frame, legs and cab, as package C asks
    q=AR.ik(r,z,b)
    if q is None or not AR.REL[0]<=math.degrees(q[2]-q[1])<=AR.REL[1]: return None
    a=AR.arms(q)
    if a is None or any(not ST[j][0]-.001<=a[j][0]<=ST[j][1]+.001 for j in JN): return None
    c=AR.clearance(q,0.); return q if min(c['frame'],c['legs'],c['cab'])>=.10 and c['ground']>=-1e-6 else None
def mats(q):          # drum velocity = L @ joint rates; cylinder speed = a * joint rate
    p=AR.pts(q); return np.array([[-(p['D']-p[k])[1],(p['D']-p[k])[0]] for k in 'SEW']).T,np.array([AR.arms(q)[j][1] for j in JN])
P_('1. HOW FAST ONE JAMMED SPOOL MOVES THE DRUM'); PO=[(r,z,b,*mats(q)) for r in (4.4,4.6,4.75,4.9,5.05,5.2,5.25,5.3) for z in np.r_[.425,.6:6.01:.15] for b in np.arange(-85,12,3.) if (q:=feas(r,z,b)) is not None]
K1=np.array([[np.hypot(*L[:,j])/abs(a[j])/Ab[j]/60 for j in range(3)] for *_,L,a in PO]); km=K1.max(0)      # mm/s per l/min on the bore side
print(f"  {len(PO)} poses, r 4.4-5.3 m, every pitch the arm can reach. Drum speed per l/min of bore oil, worst pose, lift/stick/tilt: {km.round(2)} mm/s; per l/min of rod oil {(km/RT).round(2)}")
print(f"  package C is right that one common device cannot hold {VMAX:.0f} mm/s: it would have to pass {VMAX/(km/RT).max():.1f} l/min, and cutting needs more"); QC=32.*1.02; O['common_jam_mm_s']=round(QC*(km/RT).max())
P_('2. SIX LINE CAPS: ONE FIXED FLOW CONTROL IN EACH BORE LINE AND EACH ROD LINE, BOTH DIRECTIONS'); TB,TR=np.array([.02*16,.02*25,.02*16]),np.array([.02*10]*3)     # RE 28163: +/-2 % of the largest flow of the size
qb=VMAX/km-TB; qr=VMAX/km*RT-TR; O['caps']=dict(bore=qb.round(1).tolist(),rod=qr.round(1).tolist())
for j,n in enumerate(JN): print(f"  {n}: bore line {qb[j]:.1f} l/min (size {('16Q','25Q','16Q')[j]}, +/-{TB[j]:.2f}), rod line {qr[j]:.1f} (10Q, +/-{TR[j]:.2f}); cylinder at most {VMAX/km[j]/6e4/Ab[j]*1e3:.1f} mm/s; jammed spool moves the drum at most {VMAX:.0f} mm/s, with the caps at nominal {km[j]*qb[j]:.1f}")
print('  both lines are needed: the bore cap alone cannot stop a load that pulls the rod out, the rod cap alone cannot stop oil that escapes over the rod relief')
A2={1:0.,2:0.,3:0.}
for r,z,b,L,a in PO:
    for sg in itertools.product((-1,0,1),repeat=3):
        n=sum(map(abs,sg))
        if n: A2[n]=max(A2[n],np.hypot(*(L@(VMAX/km/6e4/Ab*np.array(sg)/a)))*1e3)
print(f"  valves open at the same time, worst signs: one {A2[1]:.0f} mm/s, two {A2[2]:.0f}, three {A2[3]:.0f}. Two or three need a controller fault, not a jammed spool"); O['jam_mm_s']=[round(A2[i]) for i in (1,2,3)]
P_('3. DOES IT STILL CUT? Fastest way down from crest to toe inside the caps, tool pitch free to follow'); ZG=np.r_[6.0:.42:-.125]; ZG=np.r_[ZG[ZG>.43],.425]; BG=np.arange(-85,12,.5); RS=(4.6,4.9,5.2)
TT={r:[np.array([[np.nan]*3 if (q:=feas(r,z,b)) is None else [AR.arms(q)[j][0] for j in JN] for b in BG]) for z in ZG] for r in RS}
def down(LL,yv,vreq,Q=None):
    t=np.where(np.isnan(LL[0][:,0]),np.inf,0.); H=[]
    for n in range(1,len(ZG)): D=np.nanmax(np.abs(LL[n][:,None,:]-LL[n-1][None,:,:])/yv,2); dl=LL[n][:,None,:]-LL[n-1][None,:,:]; D=D if Q is None else np.where(dl>0,dl*Ab,-dl*Ar).sum(2)*6e4/Q; D=np.where(np.isnan(D),np.inf,np.maximum(D,(ZG[n-1]-ZG[n])/vreq)); X=D+t[None]; i=X.argmin(1); H.append((i,D)); t=X.min(1)
    T=t.min(); k=int(t.argmin()); fl=0.; b1=BG[k]
    for n in range(len(ZG)-1,0,-1): i,D=H[n-1]; j=i[k]; dl=(LL[n][k]-LL[n-1][j])/D[k,j]; fl=max(fl,np.where(dl>0,dl*Ab,-dl*Ar).sum()*6e4); k=j
    return T,fl,(BG[k],b1)
def rate(q,out,Q=None):      # t/h over three strips; out = rate without caps, 39.6 t/h = 20 mm/s
    R=[down(TT[r],q/6e4/Ab,.020*min(out,39.6)/39.6,Q) for r in RS]; H=ZG[0]-ZG[-1]; return 3*H/sum(x[0] for x in R)/.020*39.6,max(x[1] for x in R),R[0][2],R[-1][2]
O['rate']={}; O['rate_common']={}; fm=0; print('  one common device of 32 l/min in the feed supply instead, tool pitch following:')
for u,lo,hi,tg in ((50,33.2,39.6,30),(75,21.3,31.1,20),(100,10.8,17.7,10)): a,b=rate(qb,lo,32*.98),rate(qb,hi,32*.98); O['rate_common'][u]=[round(a[0],1),round(b[0],1)]; print(f"    {u} MPa: {a[0]:.1f}-{b[0]:.1f} t/h (package C with no device {lo}-{hi}), target {tg} -> {'pass' if a[0]>=tg else 'MISSES'}; one jammed spool then moves the drum at most {QC*(km/RT).max():.0f} mm/s")
print('  CHOSEN, six line caps:')
for u,lo,hi,tg in ((50,33.2,39.6,30),(75,21.3,31.1,20),(100,10.8,17.7,10)):
    a,b=rate(qb,lo),rate(qb,hi); fm=max(fm,a[1],b[1]); O['rate'][u]=[round(a[0],1),round(b[0],1)]; print(f"  {u} MPa: {a[0]:.1f}-{b[0]:.1f} t/h while cutting (package C without caps {lo}-{hi}), target {tg} -> {'pass' if a[0]>=tg else 'MISSES by %.0f %% at the low estimate'%((1-a[0]/tg)*100)}")
    if u==50: pt_=a
print(f"  tool pitch along the path {pt_[2][0]:.0f} to {pt_[2][1]:.0f} deg at r 4.6, {pt_[3][0]:.0f} to {pt_[3][1]:.0f} at r 5.2; largest supply flow {fm:.0f} l/min"); O['supply_l_min']=round(fm)
for v in (24.,26.): x=rate(v/km-TB,33.2); print(f"  if the limit were {v:.0f} mm/s: {x[0]:.1f} t/h at 50 MPa, low estimate"); O[f'rate_at_{v:.0f}']=round(x[0],1)
P_('4. A SPOOL JAMS WHILE CUTTING: MONITORED SPOOL AND TWO SHUT-OFFS'); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import limiter as LM,inspect
FAST=dict(mean=0.) if 'mean' in inspect.signature(getattr(LM,'runs',LM.run)).parameters else {}      # D-29 as in params: 87 kN acts at once, no averaging. Package C is still editing its file; its new default is a 100 ms mean
ch_=dict(position_error_seen=10,controller=20,output=1,seat_valve_shut=15); tc=sum(ch_.values()); O['stop_ms']=tc; O['jam']={}; print(f"  chain, ms: {ch_} = {tc} (position error 10 ms [A]; controller and output from package E; seat valve 10-15 ms, RE 22058). Forces: package C's time model, stop {tc} ms after the jam, whatever the force; limit M2 141 kN")
R2=lambda r:float(LM.R(r[2]).max())
for nm,v in (('CHOSEN, six line caps',VMAX/1e3),('one common device, 32 l/min',QC*(km/RT).max()/1e3)):
    x=max(R2(LM.run(v,gap=g_,delay=tc/1e3,trip=0.,fixed=True,ucs=u_,**FAST)) for g_ in (None,.005,.02) for u_ in ((100.,200.) if v<.03 else (200.,))); y=max(R2(LM.run(v,gap=g_,delay=.1,trip=87e3,fixed=True,ucs=u_,**FAST)) for g_ in (None,.005,.02) for u_ in ((100.,200.) if v<.03 else (200.,))); O['jam'][nm]=[round(v*1e3),round(v*tc,1),round(x),round(y)]; print(f"  {nm}: {v*1e3:.0f} mm/s, drum moves at most {v*tc:.1f} mm before the oil is shut off; peak {x:.0f} kN with the spool check, {y:.0f} kN if only the force limiter acts (100 ms)")
print('  a spool that jams while moving cannot be found before the arm moves, only within these milliseconds. A spool stuck from before is found first: with both shut-offs closed, each spool must show centre, then follow a small test stroke')
P_('5. FEED BLOCK: PRESSURE, HEAT, MASS, COST'); pcut=201.7; mx=1.05*130; fq=12.3; print(f"  supply reduced to {pcut:.1f} bar: highest relief opening {mx:.0f} + line cap 14 + two shared caps 14 each + dirty filter 10 + lines 5 = {mx+57:.1f} (calc_arm_level.py); tolerance in calc_weight.py. Heat at {fq:.1f} l/min from 320 bar {fq*320/600:.0f} kW. AV1 and AV2 stay shut while the cutter runs, so the eight big spools are cut off. They are no channel of the feed stop")
PRE=60.; print(f"  TWO CHANNELS (CR-E17): SV1 + SV2 (supply, return) and SV3 + SV4 in series ahead of FV, each pair with its own coil supply, own output and own position switches. Each shuts the feed alone: 10 [A] + 20 + 1 + 15 = {tc} ms calculated, {PRE:.0f} ms guaranteed. The supply valve is the one that matters: with only the return shut RV9 still drains the rod side. Passing the feed oil through two more size 10 seats costs about 1 bar ahead of the reducer [A]")
O['two_ch']={}
AR.RELIEF_BAR=(130,58,130,122,99,75); print("  package C's new settings (its repair 1): push averaged over 0.1 s, tilt pull relief 75 bar; trip 89 kN at 13 mm/s or 96 kN at 10 mm/s. My own runs of its model, fewer gaps and rocks than package C ran:")
for nm,v,tr,lim_ in (('soft rock, 13 mm/s, 89 kN, pins right',.013,89e3,141),('same, pins 7 kN low',.013,96e3,141),('hard rock, 10 mm/s, 96 kN, pins 7 kN low',.010,103e3,141),('one jammed spool, 25 mm/s, 89 kN, force trip only, pins 7 kN low',.025,96e3,200),('three jammed, shared cap, 33 mm/s, 89 kN, force trip only, pins 7 kN low',.0333,96e3,200)):
    x=max(R2(LM.run(v,gap=g_,delay=PRE/1e3,trip=tr,fixed=True,ucs=u_)) for g_ in ((None,.005,.010,.02,.03) if lim_==141 else (None,.01,.03)) for u_ in ((100.,200.,300.) if lim_==141 else (100.,300.))); O['two_ch'][nm]=round(x,1); print(f"    {nm}, stop in {PRE:.0f} ms by either pair: peak {x:.1f} kN of {lim_}{' (accidental)' if lim_==200 else ''}")
def tot(m,c,n): print(f"  {n}:",{k:round(v,1) for k,v in m.items()},f"total {sum(m.values()):.0f} kg; GBP",c,f"total {sum(c.values())}"); return round(sum(m.values()),1),sum(c.values())
blk=lambda L:L*.18*.08*7850*.85
O['feed_block_kg'],O['feed_block_gbp']=tot({'3 valves 4WREEM 6: 2.4 for 4WREE 6 + switch 0.4 [A]':8.4,'6 flow controls 2FRM 6 at 1.3':7.8,'6 rectifier plates Z4S 6 at 0.9':5.4,'4 seat valves size 10 (SV1-SV4) [A]':10.,'reducing valve, cutter interlock valve [A]':3.,'steel block 375 x 180 x 80, 15 % drilled out':blk(.375),'pipes, fittings, two coil plugs [A]':6.5},{'monitored valves':9600,'flow controls':2700,'plates':900,'seat valves':2400,'reducer, interlock':900,'block, assembly, bench setting':6500},'feed block')
P_('6. WALK-ON VALVE COVER, REAR CROSSING (CR-D10)'); Lc,Wc,s=2.10,.60,.35; F=2000.; tp=.005; Mp=F*s/4; W=.25*tp**2/6; ply=2700*tp*1.12+.4
print(f"  {Lc} x {Wc} m, two hinged halves, aluminium 6082-T6: 5 mm tread plate on 60 x 40 x 4 cross beams every {s} m. Load 2 kN on a 125 mm disc and 4.5 kN/m2 [A: ISO 2867 from memory, TO VERIFY]")
I=(40*60**3-32*52**3)/12e12; Wb=I/.03; Mb=F*Wc/4; ab=2*(60+40-8)*4e-6; Mr=max(F*1.05/4,4500*Wc/2*1.05**2/8); print(f"  plate {Mp/W/1e6:.0f} MPa over 0.25 m width (yield 240 [A], factor {240e6/(Mp/W):.1f}); cross beam {Mb/Wb/1e6:.0f} MPa; side rail over 1.05 m {Mr/Wb/1e6:.0f} MPa (welded zone 125 [A])")
mc={'plate':Lc*Wc*ply,'7 cross beams':7*Wc*ab*2700,'2 side rails':2*Lc*ab*2700,'8 feet, hinges, latches, edge lips [A]':9.}; O['cover_kg']=round(sum(mc.values()),1); print('  ',{k:round(v,1) for k,v in mc.items()},f"total {sum(mc.values()):.0f} kg, about {sum(mc.values())/2:.0f} a half; GBP 2 500 [A]")
rr=math.hypot(1.0+.30,.70); print(f"  place: x -1.15 to -0.55 m, |y| up to 1.05 m, top at z 2.40 m, so valves there stay below 0.33 m. Torso rear corners (-0.30, 0.70) turn on a {rr:.2f} m radius and reach x {1-rr:.2f}: {abs((1-rr)+.55):.2f} m clear of the cover"); print('  steps from the ledge at z 2.95: 0.55 m to the cover, so package A\'s step sits at about 2.68; then 0.27 m to the hip frame')
json.dump(O,open(HERE/'feed.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
