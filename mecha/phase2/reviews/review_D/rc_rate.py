"""Review D, recheck 1: why my earlier 'about 6 in 10' and package C's 18/26/32 % differ. Own calculation: same cutting model and field rates as own_rate.py, losses switched on one at a time, 200 000 draws. Push allowed by the trips is typed in from package C's report section 3 after my own check (rc_trip.py)."""
import math,json,numpy as np; from rc_statics import H
a=math.radians(47.5); GEO=math.sin(a)**2/math.cos(a); RHO=2.5; T={50:30.,75:20.,100:10.}; SE=lambda u:4*math.pi*(u/12)*GEO/3/3.6; rng=np.random.default_rng(1); N=200000
pen=lambda u,L,fl:np.where(u/L>1,0,1-(1-fl)*np.maximum(0,(u/L-.6)/.4)); V=lambda q:math.pi*.85*q*.97/(34000*2*math.pi/38e6*1e3)/60
SW=[0,.1,.15,.2,.25,.3,.4,.5]; PS=[54,54,54,53,51,48,44,43]; PH_=[53,53,50,48,46,45,41,38]; SS=[54,51,50,47,47,44,42,38]; SH=[50,48,47,45,43,42,38,36]      # one false trip an hour: hard pair exact, hard pair pins high, soft pair exact, soft pair high (trip_noise_data.json)
fld=.69*np.exp(.34*math.sqrt(4/3)*rng.standard_normal(N)); sw=rng.uniform(.05,.4,N); hi=rng.random(N)<.5; q=rng.uniform(290,350,N); eta=rng.uniform(.9,1,N); ch=.84**rng.uniform(0,.5,N); fl=rng.uniform(.4,.55,N); O={}
ph=np.where(hi,np.interp(sw,SW,PH_),np.interp(sw,SW,PS)); ps=np.where(hi,np.interp(sw,SW,SH),np.interp(sw,SW,SS))
def cap(x,on): return np.where(x>24,np.interp(x,[24,28,32,34.3],[23.7,27.2,30.1,31.2]),x) if on else x      # package C's feed caps for the soft setting, jams_data.json; hard setting stops at 10/13 of 34.3 t/h
def run(speed,push,drive,chip,caps,L=120):
    v=V(q) if speed else math.pi*.85*65/60+0*q; o=[]
    for u in T:
        b=0
        for F,mx in ((ps,34.3),(ph,34.3*10/13)): P=np.minimum(150/v,F)*v if push else 150+0*v; r=.5*P/SE(u)*RHO*fld*pen(u,L,fl)*(eta if drive else 1)*(ch if chip else 1)*((1-.025*sw/.3) if push else 1); b=np.maximum(b,cap(np.minimum(r,mx),True) if caps else r)
        o.append((round(float((b>=T[u]).mean()),2),round(float(np.median(b)),1)))
    return o
for lab,k in (('none (my first figure)',(0,0,0,0,0)),('oil 290-350 l/min alone: power stays 150 kW',(1,0,0,0,0)),('+ push held down so the force trip does not act',(1,1,0,0,0)),('+ feed caps',(1,1,0,0,1)),('+ thin chips',(1,1,0,1,1)),('+ drive efficiency (as package C)',(1,1,1,1,1))): O[lab]=run(*k); print(f'{lab:55s} chance, middle t/h at 50/75/100:',O[lab])
O['80 MPa rating, before drive and chip loss']=run(1,1,0,0,1,80); O['80 MPa rating, all']=run(1,1,1,1,1,80); print('80 MPa:',O['80 MPa rating, before drive and chip loss'],O['80 MPa rating, all'])
fld=.69*np.exp(.34*math.sqrt(4/3)*rng.standard_t(2,N)); O['all but drive and chips, heavy tails (t, 2 degrees of freedom: three results only)']=run(1,1,0,0,1); O['all, heavy tails']=run(1,1,1,1,1); print('t-spread:',O['all but drive and chips, heavy tails (t, 2 degrees of freedom: three results only)'],O['all, heavy tails'])
json.dump(O,open(H/'rc_rate.json','w'),indent=1)
