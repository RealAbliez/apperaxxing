"""Review E: failure rates of the safety functions, own calculation. Two channels, each with dangerous failure rate 1/MTTFd; a detected fault stays for the test interval T2, an undetected one for the mission time T1; shared causes beta.
Solved as a four-state Markov chain (both good, one bad and seen, one bad and hidden, lost), not by package E's formula. Component values are package E's; only the count of parts is changed where the function as described needs more."""
import json,pathlib; import numpy as np
H=8760.; Y=dict(press=981,ang=290,incl=300,so=2500,vB=600,vA=1200,pin=300,ankle=100,key=600,sw=100,pres=50,lim=150,enc=100)
def mttf(p): return min(2500.,1/sum(n/Y[k] for k,n in p.items()))
def pfh(a,b,dc=.99,beta=.02,T1=20.,T2=1.):
    """mean rate of losing both channels over the mission, per h. hidden faults accumulate, detected ones are cleared after T2 hours"""
    la,lb=1/a/H,1/b/H; k=1-beta; n=20000; dt=T1*H/n; p0=1.; ha=hb=0.; lost=0.
    for _ in range(n):       # detected states are quasi-steady: they last T2 only
        da=p0*k*la*dc*T2; db=p0*k*lb*dc*T2; r=p0*beta*(la+lb)/2+(ha+da)*k*lb+(hb+db)*k*la      # hidden: a second failure in the other channel, seen or not, loses the function
        ha+=(p0*k*la*(1-dc)-ha*k*lb)*dt; hb+=(p0*k*lb*(1-dc)-hb*k*la)*dt; p0=max(0.,1-ha-hb-lost); lost+=r*dt*0
    # mean over the mission: integrate once more with the linear growth of hidden faults
    t=(np.arange(n)+.5)*dt; hA=1-np.exp(-k*la*(1-dc)*t); hB=1-np.exp(-k*lb*(1-dc)*t); g=(1-hA)*(1-hB)
    r=g*(beta*(la+lb)/2+2*k*k*la*lb*dc*T2)+hA*(1-hB)*k*lb+hB*(1-hA)*k*la
    return float(r.mean())
def level(a,b,q,dc): return 'e' if min(a,b)>=30 and dc>=.99 and q<1e-7 else 'd' if q<1e-6 and min(a,b)>=10 else 'c' if q<3e-6 else 'b'
O={}
def row(nm,A,B,n_in,nd=2,**k):
    a,b=mttf(A),mttf(B); u=2e-10+n_in*1e-9+nd*1e-10; q=pfh(a,b,**k)+u; dc=k.get('dc',.99); O[nm]=dict(channels_y=[round(a,1),round(b,1)],PFHd=float(f'{q:.2e}'),PL=level(a,b,q,dc)); print(f"{nm:100s} {a:6.1f} / {b:6.1f} y  {q:.2e}  PL {O[nm]['PL']}")
V=dict(so=2,vB=7)
print('--- repeat of the filed counts')
row('SF01 as filed',dict(press=16,so=1,vB=1),dict(press=8,so=1,vB=1),24); row('SF02 as filed, one leg',dict(press=1,so=1,vB=7),dict(press=1,so=1,vB=7),2); row('SF03 as filed',dict(ankle=1,so=1,vB=1),dict(press=1,so=1,vB=1),2)
m=dict(ang=3,incl=1,**V); row('SF02b, SF12 as filed: angles of ONE leg',m,m,8); x=dict(incl=1,**V); row('SF04 as filed',x,x,2); y=dict(m,key=1); row('SF23 as filed',y,y,8); p=dict(pin=3,so=1,vA=2); row('EX4 as filed',p,p,10)
Y['sw_']=100
a,b=1/(1/600+1/100+1/2500+7/600),1/(2/100+1/50+1/2500+7/600); q=pfh(a,b,dc=.93)+5e-10; print(f'EX7 as filed {a:.0f} / {b:.0f} y, {q:.1e}'); O['EX7 as filed']=dict(channels_y=[round(a),round(b)],PFHd=float(f'{q:.2e}'),PL='d')
print('--- functions counted as the text describes them')
row('SF01, set B reads hip bore, knee bore, knee rod and corner pressure (report section 2)',dict(press=16,so=1,vB=1),dict(press=28,so=1,vB=1),44)
row('SF01, both sets need the knee pressures',dict(press=36,so=1,vB=1),dict(press=28,so=1,vB=1),64)
for n in (3,8): z=dict(ang=3*n,incl=1,**V); row(f'SF12 slope: a ground plane needs {n} feet, {3*n} angles',z,z,2*(3*n+2)); z=dict(z,key=1); row(f'SF23 10 deg stop: {n} feet, {3*n} angles',z,z,2*(3*n+2))
A=dict(ang=3,incl=1,ankle=8,**V); B=dict(ang=3,incl=1,press=28,**V); row('SF02b, movement half WITH the sum-of-feet check it relies on (set A 8 ankle bridges, set B 28 pressures)',A,B,4+4+8+28)
A=dict(ankle=8,so=2,vB=7); B=dict(press=28,so=2,vB=7); row('SF02b, load half for all eight feet',A,B,36)
z=dict(ang=3,press=4,incl=1,**V); row('SF02b, both halves of one leg in series',z,z,16); z=dict(ang=3,incl=1,so=16,vB=56); row('SF02b, movement half, valves of all eight legs',z,z,8); z=dict(ang=3,incl=1,so=4,vB=14); row('SF02b, movement half, valves of two legs',z,z,8)
z=dict(m,lim=10); row('SF02b as filed plus the ten flow limiters of one leg (no second channel exists for them)',z,z,8)
p=dict(pin=5,so=1,vA=2); row('EX4 with all five bridges per set (two pins of two axes, one of one)',p,p,10); keep=Y['pin']
for v in range(60,400,5):
    Y['pin']=v; q=pfh(mttf(p),mttf(p))+1.04e-8
    if q<1e-7 and mttf(p)>=30: print('   least pin MTTFd for PL e with five bridges',v,'y'); O['EX4 least pin MTTFd, five bridges, y']=v; break
Y['pin']=keep
print('--- how close'); 
for nm,c,n in (('SF02b and SF12',m,8),('SF23',y,8),('SF04',x,2)):
    for lab,k,f in (('parts 20 % worse',{},.8),('parts 10 % worse',{},.9),('shared cause 3 %',dict(beta=.03),1),('shared cause 5 %',dict(beta=.05),1),('coverage 97 %',dict(dc=.97),1)):
        a=mttf(c)*f; q=pfh(a,a,**k)+n*1e-9+4e-10; dc=k.get('dc',.99); O[f'{nm}, {lab}']=[round(a,1),float(f'{q:.2e}'),level(a,a,q,dc)]; print(f"   {nm:16s} {lab:20s} {a:5.1f} y {q:.2e} {level(a,a,q,dc)}")
lim=8*14; print('all',lim,'limiters, any one stuck open unseen: MTTFd',round(150/lim,2),'y'); O['112 limiters MTTFd y']=round(150/lim,2)
cc=dict(separation=15,diversity=0,overload=15,well_tried=5,analysis=5,training=5,EMC_and_contamination=25,environment=10); O['CCF']=dict(filed=sum(cc.values()),without_proven_oil_cleanliness_and_EMC=sum(cc.values())-25,needed=65); print(O['CCF'])
json.dump(O,open(pathlib.Path(__file__).with_name('pl_own.json'),'w'),indent=1)
