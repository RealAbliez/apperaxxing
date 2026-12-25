"""Package B, part 8: package C's requests CR-C16 and CR-C17 checked against this circuit. 1 shared 12 l/min cap and 3 micron filter in the arm feed supply; 2 damper on the slew lines; 3 tilt pull relief 51 to 75 bar; 4 oil, time and stroke for levelling the body by up to 5 deg.
Package C's arm.py, slew.py and slide.py are read only. Writes armlevel.json. About 50 s. Run calc_leg.py and calc_feed.py first."""
import json,math,sys,time,itertools,warnings,numpy as np; from legflow import *; warnings.simplefilter('ignore')
sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as AR, slew as SW, feed_caps as FC
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); FD=json.load(open(HERE/'feed.json')); LG=json.load(open(HERE/'leg.json'))
P_('1. SHARED CAP AND FILTER IN THE ARM FEED SUPPLY'); ch=dict(relief=1.05*130,line_cap=14.,shared_cap=14.,second_shared_cap=14.,filter_dirty=10.,lines=5.); need=sum(ch.values()); SUP=201.7; O['feed_supply_bar']=SUP
print(f"  order: pressure reducer, first shared cap (Rexroth 2FRM 6, 12 l/min), filter, pressure sensor, second shared cap (Danfoss 2CFRC60, bench-set to 12.9 l/min and to stay inside 12.5 to 13.4), SV1 + SV3, FV, six line caps. Dirt from the reducer and the first cap stops in the filter, before the second cap. A small seat valve TV with a 1.5 mm orifice can feed past the first cap, for the test only")
print(f"  CONFLICT FOUND with the filed circuit: supply pressure needed {ch} = {need:.0f} bar, the reducer was set to 160, 185, then 194. New setting {SUP:.1f} bar; rectifier plates Z4S 6 allow 210, stance rail 320 when cutting. Cylinder pressures do not change: RV9 still sets them")
qb,qr=np.array(FD['caps']['bore']),np.array(FD['caps']['rod']); tb,tr=np.array([.32,.5,.32]),np.array([.2]*3); O['jam']={}
for nm,q in (('six line caps only',None),('with the shared cap, +5 %',12.6),('with 2FRM 6 as shared cap, +/-0.32 l/min',12.32)): O['jam'][nm]=[round(x) for x in FC.jam(qb+tb,qr+tr,q)]; print(f"  {nm}: one, two, three jammed spools move the drum at most {O['jam'][nm]} mm/s")
print('  these figures are for package C\'s OLD arm. For package H\'s arm the shared cap stays at 12 l/min (D-46); its line caps are in calc_weight.py, part 4'); qtv=lambda d:.62*math.pi/4*(1.5e-3)**2*math.sqrt(2*d*1e5/870)*6e4; O['cap_test']=dict(tv_l_min_at_10=round(qtv(10),1),tv_l_min_at_100=round(qtv(100),1)); mid_=SUP-14; print(f"  TEST BEFORE EACH CUT, two spools opened together in the air (their line caps allow at least 17 l/min). Reading 1, TV shut: the first cap throttles, so the sensor between the caps reads low, about load + 10 bar. High, near {mid_:.0f}: the first cap is stuck open. Reading 2, TV open: up to {qtv(10):.0f} l/min more at 10 bar over TV, so the second cap must throttle and the sensor must jump to near {mid_:.0f}. If it stays low the second cap is stuck open. TV stuck open looks like a stuck first cap; the second cap still holds. The two settings must not overlap: 12.32 at most against 12.5 at least. If they did, reading 1 is high and the cut is blocked: safe")
print('  one cap stuck open: at most 13.4 l/min; jam speeds and forces in calc_weight.py, part 4')
print(f"  filter at 12 l/min: loss small when warm; 10 [A] bar allowed at the clogging switch. If it clogs the feed only slows down. No bypass, element must stand full supply pressure: {SUP*1.04:.0f} bar against 210 bar (type BH4HC). Cold oil: no cutting while the switch is on")
P_('2. DAMPER ON THE SLEW LINES'); a_=math.pi/4*.14**2; b_=a_-math.pi/4*.09**2; r_=.65; D=(a_+b_)*r_; Vo=(a_+b_)*(.87/2+.05)*1.35; Co=Vo/1.2e9; NG=1.3; TB_=1.45      # TB_: kNm per bar of difference, middle of 1.17 to 1.59 over the slew angle
print(f"  each line joins one bore to one rod side: {Vo*1e3:.1f} l of oil, spring {D*D/Co/1e6:.0f} MNm/rad; two lines {2*D*D/Co/1e6:.0f} (package C: {SW.K0/1e6:.0f}). Package C's damper needs a gas spring as stiff as this oil in BOTH lines at every load")
PT=SW.PTS; LEGS=[(kx,ky,z) for kx in (1.1e6,2.5e6,5e6) for ky in (1.5e6,3e6,6e6) for z in (.05,.08)]; CASES=[]
for r,z in PT:
    for kx,ky,ze in LEGS: M_,K_,f_,gr=SW.system(r,z,SW.K0,kx,ky); Li=np.linalg.inv(np.linalg.cholesky(M_)); w2,V=np.linalg.eigh(Li@K_@Li.T); Pm=Li.T@V; CASES.append((r,M_,K_,f_,gr,M_@Pm@np.diag(2*ze*np.sqrt(w2))@Pm.T@M_))
HALF=math.sin(math.radians(5))/math.sin(math.radians(10))
def torque(V0=0.,p0=20.,d=3.,pm=70.,sw=.3,side=.2,bench=HALF,rpm=62.,V_only=None):
    """largest slew torque kNm; damper: gas volume V0 l and precharge p0 bar on each line, orifice d mm (square law, made linear at each amplitude); pm = pressure trapped in both lines at no load; returns torque, orifice flow l/min, heat kW, lowest line pressure"""
    w=(0,0,0,9e9); kq=850/2/(.7*math.pi/4*(d/1e3)**2)**2
    for r,M_,K_,f_,gr,C_ in CASES:
        Tm=side*SW.F0*r/1e3; Ts=gr*bench+Tm; dp=Ts/TB_; pl=[max(pm+dp/2,dp if pm<=5 else 0),max(pm-dp/2,3.)]; dyn=0.; ht=0.; qm=0.; pa=0.
        for k,am in SW.MIX:
            om=2*math.pi*k*rpm/60; Fk=am*sw*side*SW.F0; th=2e-4*Fk/1e4
            for _ in range(12):
                kd=0; qq=[]
                for p in pl:
                    if V0 and p>p0:
                        Ca=V0*1e-3*p0/(NG*p*p)/1e5; Q=max(getattr(torque,'q',1e-5),1e-6); Q=1e-4
                        for _ in range(8): R=8/3/math.pi*kq*Q; Zc=1/(Co+Ca/(1+1j*om*R*Ca)); pd=abs(D*Zc*th); Q=.5*Q+.5*abs(pd*1j*om*Ca/(1+1j*om*R*Ca))+1e-9
                        kd=kd+D*D*Zc; qq.append((Q,R))
                    else: kd=kd+D*D/Co
                A_=K_.astype(complex); A_[3,3]+=kd-SW.K0; x=np.linalg.solve(A_-om*om*M_+1j*om*C_,f_)*Fk; tn=abs(x[3])
                if abs(tn-th)<.02*th: break
                th=.5*(th+tn)
            dyn+=abs(kd*x[3])/1e3; pa+=abs(kd*x[3])/1e3/TB_/2; ht+=sum(.5*R*Q*Q for Q,R in qq)/1e3; qm+=max([Q for Q,_ in qq] or [0])
        if Ts+dyn>w[0]: w=(Ts+dyn,qm*6e4,ht,min(pl)-pa)
    return w
LO_=147.; base=[torque(sw=s)[0] for s in (.15,.3,.5)]; b10=[torque(sw=s,bench=1.)[0] for s in (.15,.3,.5)]; O['slew']={'none, body as the bench':[round(x) for x in b10],'none, body levelled 5 deg':[round(x) for x in base]}
print(f"  slew torque, kNm, at 15 / 30 / 50 % swing, side share 0.2, 62 rpm, relief shut to {LO_:.0f}: no damper {[round(x) for x in b10]} on 10 deg, {[round(x) for x in base]} with the body levelled 5 deg (package C 165/205/259 and 130/171/224)")
best=None
for V0,p0,d in itertools.product((.75,1.4),(20.,30.),(2.5,3.5,5.)):
    t=torque(V0,p0,d)
    if best is None or t[0]<best[0]-.5: best=(t[0],V0,p0,d)
_,V0,p0,d=best; O['damper']=dict(litres=V0,precharge=p0,orifice_mm=d)
for nm,k in ((f'damper {V0} l, {p0:.0f} bar precharge, {d} mm orifice, both lines trapped at 70 bar',{}),('same, body not levelled',dict(bench=1.)),('same, lines NOT preloaded: the unloaded line has no gas spring',dict(pm=0.)),('same, precharge lost in both',dict(V0=0.)),('same, orifice 40 % larger',dict(d=d*1.4)),('same, orifice 30 % smaller',dict(d=d*.7))):
    q=[torque(**{**dict(V0=V0,p0=p0,d=d,sw=s),**k}) for s in (.15,.3,.45,.5)]; O['slew'][nm]=[round(x[0]) for x in q]; print(f"  {nm}: {[round(x[0]) for x in q]} at 15/30/45/50 %; at 30 %: orifice flow {q[1][1]:.0f} l/min, heat {q[1][2]:.2f} kW, lowest line pressure {q[1][3]:.0f} bar -> {'relief shut to 45 %' if q[2][0]<=LO_ else 'relief opens at 45 %' if q[1][0]<=LO_ else 'RELIEF OPENS AT 30 %'}")
O['slew_need']='both lines at 70 bar with the slew spools shut'
P_('3. TILT PULL RELIEF 51 TO 75 BAR'); G3=(AR.LIFT,AR.STICK,AR.TILT); Cu=np.array([AR.cap(x,True,1) for x in G3]); Cd=np.array([AR.cap(x,False,1) for x in G3]); deg=np.arange(-180,180,3); c0=[];c1=[]
for r,z in itertools.product((4.62,4.8,4.95),(.425,1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5,6.)):
    q=AR.pose(r,z)[0]; p=AR.pts(q); a=AR.arms(q); c0.append([-AR.dead(q,J)/a[j][1] for j,J in zip(('lift','stick','tilt'),'SEW')]); c1.append([[((p['D']-p[J])[0]*math.sin(math.radians(x))-(p['D']-p[J])[1]*math.cos(math.radians(x)))/a[j][1] for j,J in zip(('lift','stick','tilt'),'SEW')] for x in deg])
c0,c1=np.array(c0),np.array(c1); rock=(deg>=-135)&(deg<=90); O['relief']={}
for tp in (51.,75.):
    hi,lo=1.05*np.array((130,58,130.))*Cu,-1.05*np.array((122,99,tp))*Cd; x=np.where(c1>1e-9,(hi-c0[:,None])/c1,np.where(c1<-1e-9,(lo-c0[:,None])/c1,1e9)).min(2); O['relief'][f'{tp:.0f}']=[round(float(x[:,rock].max())),round(float(x[:,~rock].max()))]; print(f"  tilt pull {tp:.0f} bar: largest static push the reliefs allow, 5 % high: {x[:,rock].max():.0f} kN into rock, {x[:,~rock].max():.0f} pulling back (working poses)")
print('  same cartridge (DB 20 K2-1X); 75 bar needs the next spring range, setting and seal on the bench: no mass. Feed supply not affected: the lift and tilt push reliefs, 130 bar, still set it. The holding valves are unaffected. Package H must take the higher pull; package C and E lower both fast trips by 1 kN')
P_('4. LEVELLING THE BODY BY UP TO 5 DEG ON EIGHT FEET'); LM={k:v*.95 for k,v in LG['LIM']['slope'].items()}; FT=np.array([x['foot'] for x in c['legs']],float); XC=float(FT[:,0].mean()); PN=dict(hip=(1.143,1.729),knee=tuple(LG['stroke']['knee_pins'])); O['level']={}
def leg_at(al,az,dz=0.,dr=0.,lift=0.):
    """hip, knee and yaw angles of each leg with the body turned al (rad) about the ground point under its middle, uphill direction az; dz rough ground, dr placing error, lift foot raised"""
    u=np.array([math.cos(az),math.sin(az)]); s=(FT[:,:2]-[XC,0])@u; xb=FT[:,:2]+np.outer(s*(math.cos(al)-1),u); zb=-s*math.sin(al)      # foot in body axes; body levelled: uphill feet come closer to the body
    ax_=np.c_[FT[:,0],np.sign(FT[:,1])*(np.abs(FT[:,1])-Y0)]; v=xb-ax_; R=np.hypot(*v.T); h=H0+zb-dz-lift; th,kn,_,_=torques(l,R-l['coxa_m']+dr,h,0,0); return th,kn,np.arctan2(v[:,0],np.abs(v[:,1])),h,R
def leg_at_up(al,az,**k): return leg_at(-al,az,**k)
worst={}
for A5 in (2.,3.,4.,5.):
    w=dict(t=0,q=0,V=0,sp=[9.]*4,spl=[9.]*4,net=0,vz=0)
    for az in np.radians(range(0,360,15)):
        n=41; al=np.radians(np.linspace(0,A5,n)); H_=[];K_=[];Y_=[];Z_=[]
        for a in al: th,kn,ya,h,R=leg_at(a,az); H_.append(clen('hip',th)); K_.append(clen('knee',kn)); Y_.append(ya*K['yaw']['arm_m']); Z_.append(h)
        H_,K_,Y_,Z_=map(np.array,(H_,K_,Y_,Z_)); dH,dK,dY=np.diff(H_,axis=0),np.diff(K_,axis=0),np.diff(Y_,axis=0)
        tm=np.maximum.reduce([np.abs(dH)*2*A['hip']*6e4/LM['hip'],np.maximum(dK,0)*A['knee']*6e4/LM['knee_in'],np.maximum(-dK,0)*A['knee']*6e4/LM['knee_out'],np.maximum(dK,0)*AN['knee']*6e4/LM['knee_rod'],np.abs(dY)*A['yaw']*6e4/LM['yaw']]).max(1)/.8      # 80 % of the lowest limiter, so that every foot keeps its place in one body motion
        tz=np.abs(np.diff(Z_,axis=0)).max(1)/15e-3; tt=np.maximum(tm,tz); T=tt.sum()+1.5
        inn=(np.maximum(dH,0)*(2*A['hip'])+np.maximum(-dH,0)*AN['hip']+np.maximum(dK,0)*A['knee']+np.maximum(-dK,0)*AN['knee']+np.abs(dY)*(A['yaw']+AN['yaw'])).sum(1)*1e3; net=(dH*(2*A['hip']-2*AN['hip'])+dK*(A['knee']-AN['knee'])).sum()*1e3
        w['t']=max(w['t'],T); w['tl']=max(w.get('tl',0),tm.sum()); w['q']=max(w['q'],float((inn/tt).max()*60)); w['V']=max(w['V'],float(inn.sum())); w['net']=max(w['net'],abs(net)); w['dz']=max(w.get('dz',0),float(np.abs(Z_[-1]-Z_[0]).max()))
        for key,ls in (('sp',(0.,)),('spl',(.10,))):
            for dz,dr,li in itertools.product((-.15,.15),(-.05,.05),ls): th,kn,*_=leg_at(al[-1],az,dz=dz,dr=dr,lift=li); h_,k_=clen('hip',th),clen('knee',kn); w[key]=[float(np.nanmin([x,y])) for x,y in zip(w[key],((h_-PN['hip'][0]).min(),(PN['hip'][1]-h_).min(),(k_-PN['knee'][0]).min(),(PN['knee'][1]-k_).min()))]
    O['level'][f'{A5:.0f}']=dict(seconds=round(w['t'],1),flow_l_min=round(w['q']),oil_l=round(w['V'],1),tank_change_l=round(w['net'],1),foot_travel_m=round(w['dz'],2),spare_mm=[round(x*1e3) for x in w['sp']],spare_lifted_mm=[round(x*1e3) for x in w['spl']]); q=O['level'][f'{A5:.0f}']
    print(f"  {A5:.0f} deg, worst of 24 directions: feet up or down by {w['dz']:.2f} m; {w['V']:.1f} l from P1, {w['q']:.0f} l/min at most, tank level changes {w['net']:.1f} l; {w['t']:.0f} s (15 mm/s at the feet, package E; the limiters alone would need {w['tl']:.0f}); stroke left hip in/out, knee in/out {q['spare_mm']} mm with 0.15 m rough ground, {q['spare_lifted_mm']} with that foot also lifted 0.10 m for the limiter test")
q=O['level']['5']; pk=250.; print(f"  P1 can give 466 l/min and 319 l/min uphill: enough. At {pk:.0f} bar {q['flow_l_min']*pk/600/.9:.0f} kW. No new part. Heat {q['oil_l']*pk/1e4:.2f} MJ a move: nothing")
print('  rules for package E: the arm is parked, cutter off; slope limits stay on (LV1, LV2 shut); every leg moves in ONE body motion through the command check; seat test on all eight legs, then lock. Levelling is a movement with both stages open, so the standstill limiter test must come BEFORE the body is levelled back at the end of a station, not only before the first step: same test, no extra time, but it then runs in the levelled pose')
S_=(FT[:,:2]-[XC,0]); O['level_time_station']=round(2*q['seconds']); print(f"  time for package C: level and back {2*q['seconds']:.0f} s, limiter test {LG['test']['all_s']:.0f} s and eight seat tests about 2 s a station; package C has 7.1 minutes for raising and moving, limiter test not named")
P_('5. PARTS AND MASS'); PARTS={'shared cap: Rexroth 2FRM 6 B, 16Q, set 12 l/min, +/-0.32':(1.3,600),'second shared cap: Danfoss 2CFRC60 code 4, 12.9 l/min, steel housing [A mass]':(1.2,250),'test valve TV: Rexroth M-3SEW 6 with 1.5 mm orifice, pressure sensor between the caps [A]':(1.8,650),'filter: HYDAC DF 60, no bypass, 3 micron BH4HC, electric clogging switch [A mass]':(6.,900),'steel and pipes for both [A]':(3.,500),f'2 diaphragm accumulators {V0} l, 210 bar':(2*(2.8 if V0==.75 else 5.4),500),'2 orifice plates with lock, 2 shut-off and bleed blocks, 2 pressure sensors [A]':(8.,1900)}
for k_,v in PARTS.items(): print(f"  {k_}: {v[0]:.1f} kg, GBP {v[1]} [A]")
O['kg']=round(sum(v[0] for v in PARTS.values()),1); O['gbp']=sum(v[1] for v in PARTS.values()); O['feed_kg']=13.3; O['slew_kg']=round(O['kg']-13.3,1); print(f"  total {O['kg']:.1f} kg on the power group; package C's items C-HY-01 to 03 (33 kg) must then be taken out of its list")
json.dump(O,open(HERE/'armlevel.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
