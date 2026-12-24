"""Review D: cutting rate rebuilt from specific energy, power, push and tool path, and how sure it can be. Field rates typed in from phase1/common/cutting_model_check.py (S3, S4, S13)."""
import math,json,numpy as np; from own_arm import H
from math import erf
O={}; a=math.radians(75/2+10); P=150.; RHO=2.5; GEO=math.sin(a)**2/math.cos(a); V=math.pi*.85*65/60
SE=lambda u:4*math.pi*(u/12)*GEO/3/3.6                         # kWh/m3, s/d = 3
base=lambda u,p=P:.5*p/SE(u)                                   # m3/h
def lim(u,L,floor,full=.6): x=(u/L-full)/(1-full); return 0 if x>1 else 1-(1-floor)*max(0,x)
for u in (50,75,100): O[f'{u} MPa']=dict(SE_kWh_m3=round(SE(u),2),model_t_h=round(base(u)*RHO,1),low_t_h=round(base(u)*RHO*.69*lim(u,120,.4),1),high_t_h=round(base(u)*RHO*lim(u,120,.55),1),low_if_80_limit=round(base(u)*RHO*.69*lim(u,80,.4),1)); print(u,O[f'{u} MPa'])
FIELD=[('ER1500X Riyadh',120,70,7,0),('ER1500XL gneiss',120,65,20,0),('ER650 India',80,50,15,0),('ER650 dolomite',80,100,2,0),('ER1200 Qatar',100,100,7,0),('AQ-4 Colorado',120,70,100*.907/RHO,0),('EK140 limestone',140,60,13.5,1),('EK140 sandstone 50',140,50,8.5,1),('EK140 sandstone 40',140,40,17.5,1)]
r=np.array([q/base(u,p) for _,p,u,q,_ in FIELD]); ch=np.array([c for *_,c in FIELD])==1; print('field over model',dict(zip([f[0] for f in FIELD],r.round(2)))); g=lambda x:(float(np.exp(np.log(x).mean())),float(np.log(x).std(ddof=1)))
O['chain cutters']=[round(x,2) for x in g(r[ch])]; O['all nine']=[round(x,2) for x in g(r)]; print('geometric mean, spread (sd of ln): chain cutters',O['chain cutters'],'all',O['all nine'])
phi=lambda z:.5*(1+erf(z/2**.5)); T={50:30,75:20,100:10}
for nm,(m,s),n in (('chain cutters only, n=3',g(r[ch]),3),('all nine tools',g(r),9)):
    sp=s*math.sqrt(1+1/n)
    for lab,LL in (('limit 120 MPa',120),('limit 80 MPa',80)):
        o={}
        for u in T:
            need=T[u]/(base(u)*RHO*max(lim(u,LL,.4),1e-9)); o[u]=round(phi((math.log(m)-math.log(need))/sp),2) if lim(u,LL,.4)>0 else 0.
        O[f'chance of meeting target, {nm}, {lab}']=o; print(nm,lab,'chance of meeting 30/20/10:',o)
# simple pooled check at 100 MPa: tools that really cut 100 MPa rock
r100=[2/80,7/100]; O['rate per kW in 100 MPa rock x 150 kW, t/h']=[round(x*150*RHO,1) for x in r100]; print('two field jobs at 100 MPa scaled by power to 150 kW:',O['rate per kW in 100 MPa rock x 150 kW, t/h'],'t/h against C 10.8')
# chips: feed per turn with the filed pattern
for W in (.30,.40):
    v=32.6/RHO/3600/(.72*W); arc=math.degrees(math.acos(1-W/.425)); O[f'web {W}']=dict(feed_mm_s=round(v*1e3,1),per_turn_mm=round(v/(65/60)*1e3,1),contact_deg=round(arc),mean_chip_mm=round(v/(65/60)*1e3*W/(.425*math.radians(arc)),1)); print('web',W,O[f'web {W}'])
h=O['web 0.4']['mean_chip_mm']/O['web 0.3']['mean_chip_mm']; O['chip ratio']=round(h,2)
for n in (.3,.5): x=[round(O[f'{u} MPa']['low_t_h']*h**n,1) for u in T]; O[f'low rate if specific energy ~ chip depth^-{n}']=x; print(f'mean chip {h:.2f} of the 0.30 m web; if specific energy rises as depth^-{n}: {x} t/h')
# push/chain consistency and power
print('chain force at 150 kW and 65 rpm',round(P/V,1),'kN; oil for 65 rpm from 34 kNm at 380 bar:',round(34000*2*math.pi/38e6*1000*65),'l/min at 100 % efficiency (maker advises 350, page text 290-330)'); q330=330/(34000*2*math.pi/38e6*1000); O['rpm at 330 l/min, no leakage']=round(q330)
for e in (.95,.90): O[f'low rate with {e} motor and gearbox efficiency']=[round(O[f'{u} MPa']['low_t_h']*e,1) for u in T]; print('low rate if 150 kW is drive input and',e,'reaches the picks:',O[f'low rate with {e} motor and gearbox efficiency'])
json.dump(O,open(H/'own_rate.json','w'),indent=1)
