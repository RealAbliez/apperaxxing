"""Review D: when does the 90 kN trip act by itself? Push at the pins = push at the picks less the cutter's inertia, own 10-freedom model, mean push 52 kN, swing at 1, 2, 3 x drum speed (random phases) plus pick scatter (cov 0.2/sqrt type as own_dyn).
Trip test over 10 h of cutting: highest value in 200 blocks of 185 s; full pin error 7.8 % on the reading."""
import own_dyn as D; from own_dyn import *
O={}; F0=52e3; fm=D.FM
for lab,kh,z in (('legs 5, 8 %',5e6,.08),('legs 1.1, 5 %',1.1e6,.05)):
    pk={}
    for k in GRID[::2]:
        M,K,JD,G,kc,arm,g=model(POS[k],kh,14.8e6); mc=[x for x in arm if x[0]=='cutter'][0]; Hs=frf(M,K,z,FQ); w=2*math.pi*FQ
        for d in (0,-45,-90):
            e=np.array([math.cos(math.radians(d)),0,math.sin(math.radians(d))]); A=Hs@(JD.T@e); a=-w[:,None]**2*(A@mc[3].T); h=1-mc[1]/GROW*(a@e)      # force past the hitch = force on the drum less cutter mass x acceleration
            for sw in (.2,.25,.3,.35,.4,.45,.5):
                for cv in (0.,.2):
                    v=np.max([history(h*F0/fm,sw,cov=cv).max() for _ in range(12)]); pk[sw,cv]=max(pk.get((sw,cv),0),F0+v)
            O[f'{lab} amplification at pins {k} {d}']=[round(float(abs(np.interp(n*65/60,FQ,abs(h)))),2) for n in (1,2,3)]
    r={cv:[(sw,round(pk[sw,cv]/1e3)) for sw in (.2,.25,.3,.35,.4,.45,.5)] for cv in (0.,.2)}; O[lab]=r; print(lab,'peak at pins, kN: no pick scatter',r[0.],'| with scatter',r[.2],'| trip 90, or 83.5 true when pins read 7.8 % high'); q=np.array([v for a,v in O.items() if a.startswith(lab+' amp')]); print('  amplification at pins, largest',q.max(0))
json.dump({str(k):str(v) for k,v in O.items()},open(H/'own_trip.json','w'),indent=1)
# how often: up-crossings per hour of cutting with C's own pick scatter (calc.py line 108: s.d. 20 % of the mean, chip time 10 ms), three signal filters (first order, ms)
def rate(kh,z,sw,filt,trip,cv=.2,ks=GRID[::2]):
    o=[]
    for k in ks:
        M,K,JD,G,kc,arm,g=model(POS[k],kh,14.8e6); mc=[x for x in arm if x[0]=='cutter'][0]; e=np.array([0,0,-1.]); Hs=frf(M,K,z,FQ); w=2*math.pi*FQ; a=-w[:,None]**2*((Hs@(JD.T@e))@mc[3].T); h=(1-mc[1]/GROW*(a@e))/(1+1j*w*filt)
        n_=0
        for _ in range(8): x=F0+history(h*F0/fm,sw,cov=cv); n_+=int(((x[1:]>trip)&(x[:-1]<=trip)).sum())
        o.append(n_/(8*TT)*3600)
    return round(float(np.median(o)),1),round(max(o),1)
print('\ntrips per hour of cutting down, median pose / worst pose, 8 % damping, legs 5 MN/m')
for sw in (0.,.15,.30,.35):
    for f_ in (0.,.010,.020): O[f'trips/h swing {sw} filter {f_*1e3:.0f} ms']=r=(rate(5e6,.08,sw,f_,90e3),rate(5e6,.08,sw,f_,83.5e3)); print(f'  swing {sw:.0%}, filter {f_*1e3:.0f} ms: exact pins {r[0]}, pins 7.8 % high {r[1]}')
O['sd at pins, kN, no filter, no swing']=sd=[round(float(np.std(history((lambda M,K,JD,G,kc,arm,g:(1-[x for x in arm if x[0]=="cutter"][0][1]/GROW*((-(2*math.pi*FQ)[:,None]**2*((frf(M,K,.08,FQ)@(JD.T@np.array([0,0,-1.])))@[x for x in arm if x[0]=="cutter"][0][3].T))@np.array([0,0,-1.]))))(*model(POS[k],5e6,14.8e6))*F0/fm,0.)))/1e3,1) for k in GRID[::4]]; print('s.d. at the pins, kN, scatter alone:',sd)
json.dump({str(k):str(v) for k,v in O.items()},open(H/'own_trip.json','w'),indent=1)
