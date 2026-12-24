"""Review A check 5: slide force at base mass, reaction time against leg load, landing-test timing, ISO 13849-1 by hand, wind, package E mass roll-up, signal count."""
from own_core import *; import csv,json; from mining_own import slide_min; R={}; say=lambda k,v:(R.__setitem__(k,v),print(k,':',v))
def Fslide(**k):
    a,b=100.,190.
    for _ in range(9):
        c=(a+b)/2; a,b=(c,b) if slide_min(c,pts=('high_reach',),**k)[0]>1 else (a,c)
    return round((a+b)/2,1)
say('force that slides the machine, kN, full growth / base mass',(Fslide(),Fslide(grow=1.)))
gr=[g for g in (1.02,1.03,1.04,1.05) if slide_min(math.sqrt(2)*1.25*80,pts=('high_reach',),grow=g)[0]>=1]; say('least mass that passes LC2 sliding, kg about',round(66528*gr[0]))
for nm,N,r in (('heavy leg 197 kN, reach 1.86',197,1.86),('light leg 124 kN, reach 1.5',124,1.5),('mean leg 94 kN, reach 1.5',93.8,1.5)):
    p=leg(r,1.7,N,0)['ph']; t=10/(.28*p/100); say('reaction, '+nm,dict(hip_bar=round(p),detect_ms=round(t),total_ms=round(t+3+10+1+15+40)))
kc=(1/(3*.315)-.2)/(.8/(3*.275)-.2); sw=(.8/(7*.105)-.2)*kc; say('25 deg stride 1.0: phase, swing, left, speed with 0.44 s test',(round(1/.7,3),round(sw,3),round(1/.7-sw,4),round(1/7/(sw+.44),4)))
sw5=.5/(7*.105)-.2; say('25 deg sideways stride 0.5, same swing rule: speed m/s',round(.5/7/(sw5+.44),3)); say('level stride 1.0',(round(1/.75,3),round(1/.75-.8,3),round(1/3/(1.24),3)))
H=8760.; pf=lambda a,b,dc=.99,be=.02:(1-be)**2/(a*H)/(b*H)*((1-dc)*20*H+dc)+be*(1/a+1/b)/2/H; c=lambda *x:1/sum(n/y for n,y in x)
for nm,a,b,u,th in (('SF01',c((2,100),(1,150)),c((2,981),(1,150)),4e-8,'8.5e-8'),('SF01, all eight feet counted',c((8,100),(1,150)),c((8,981),(1,150)),4e-8,'1.8e-7 in results file, not in report'),('SF01, eight feet, pins 300 y',c((8,300),(1,150)),c((8,981),(1,150)),4e-8,None),('SF01 with an output stage 200 y',c((2,100),(1,150),(1,200)),c((2,981),(1,150),(1,200)),4e-8,'1.0e-7 d in results file, not in report'),('SF02 a leg',c((1,100),(1,200),(7,600)),c((1,981),(1,200),(7,600)),2e-8,'8.1e-8'),('SF02 a leg, 300 y valves',c((1,100),(1,200),(7,300)),c((1,981),(1,200),(7,300)),2e-8,'1.2e-7'),('SF03',c((1,100),(1,150)),c((1,981),(1,150)),4e-8,'7.1e-8'),('EX4',c((2,100),(7,1200)),c((2,100),(3,1200)),2e-8,'8.8e-8'),('EX4 with an output stage 200 y',c((2,100),(7,1200),(1,200)),c((2,100),(3,1200),(1,200)),2e-8,'1.1e-7 d in results file, not in report')): say('ISO '+nm,dict(channels=[round(a,1),round(b,1)],PFHd=f'{pf(a,b)+u:.2e}',common_cause_share=round(.02*(1/a+1/b)/2/H/(pf(a,b)+u),2),theirs=th))
say('SF04 with maker MTTFd 75 y for IMS365R: channels',(round(c((1,75),(1,200),(1,150))),round(c((1,75),(1,100),(1,150)))))
say('valve movements a year, 300 h walking: package E rule 2 a step / package B rule 1.5 a step',(round(300*3600*.25*2),round(300*3600*.25*1.5)))
Wk,_=mass('walk'); fw=.5*1.25*20**2*1.2*10*4/1e3; say('wind 20 m/s on 10 x 4 m side, shape factor 1.2 [assumed]: kN, g, margin lost m',(round(fw,1),round(fw/(Wk*g0/1e3),3),round(fw/(Wk*g0/1e3)*2.17,3)))
b=yaml.safe_load(open(ROOT/'phase2/E_controls_sensors/bom.yaml'))['items']; say('package E mass from bom, kg',round(sum(i['qty']*(i['unit_mass_kg'] or 0) for i in b),1)); s=list(csv.DictReader(open(ROOT/'phase2/E_controls_sensors/signal_list.csv'))); say('signals: rows, in, out',(len(s),sum(x['direction']=='in' for x in s),sum(x['direction']=='out' for x in s),sorted({x['direction'] for x in s})))
json.dump(R,open(pathlib.Path(__file__).parent/'small_checks.json','w'),indent=1,default=str)
