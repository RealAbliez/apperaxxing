"""Wind and standing on seven legs. Writes site_limits.json. About 40 s.
Wind: 40 m2, shape 1.3 (package E, ASSUMED), 1.25 kg/m3.
Seven legs: all remaining feet on the ground, one leg dead, body still, 25 deg slope, 20 deg lean, uphill shift from params; then one more leg lost. Geometry from stability_d.py."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,numpy as np; sys.dont_write_bytecode=True
import stability_d as D; from machine import f,M,P
H=D.H; O={}; q=lambda v,A=40.,C=1.3: .5*1.25*C*A*v*v/1e3
# ---- wind
W=D.W; hc=1.2*D.cg[2]
for v in (12,15,16,19,20,25,30,40): O[f'wind {v}']=[round(q(v),1),round(q(v)*hc/W*1e3)]; print(f'  wind {v} m/s: {q(v):.1f} kN, support margin lost {q(v)*hc/W*1e3:.0f} mm')
g=D.c; A={'hip frame':10.4*.86,'torso':2.6*.9,'cab':1.7*1.75,'engine, cooler, tanks above frame':4.5*1.1,'arm and cutter':2.65*.8+1.15*.74+2.0*.9,'rake arm':3.2*.5+3*.42,'eight legs':8*(2*.45+1.8*.40)}; O['side area m2']=round(sum(A.values()),1); print('  side area by parts, all eight legs counted:',{k:round(v,1) for k,v in A.items()},'total',O['side area m2'],'m2 (40 assumed by package E)')
# ---- seven legs standing
P0=D.F0; PBc=D.PB
def stand(slope,lean,gone,up=D.UP,wind=0.,mv=1.,sh=D.SH):
    mm=9e9; hi=0; a,b=math.radians(slope),math.radians(lean)
    for ast in (False,True):
        for ph in range(8):
            p0=P0.copy(); o=D.ORD[::-1] if ast else D.ORD; d=-1 if ast else 1
            for i,n in enumerate(D.IDS): p0[i,0]+=mv*d*D.S*(.5-(((ph-o.index(n)-1)%8))/7)
            for z in range(0,360,15):
                u=np.array([math.cos(math.radians(z)),math.sin(math.radians(z))]); Ru,Rb=D.rot(u,a),D.rot(u,b); pp=(np.c_[p0,np.zeros(8)]@Ru.T)[:,:2]; qq=(Rb@np.r_[sh+np.array(D.cg[:2]),D.cg[2]])[:2]-(up*math.cos(a))*u+wind*hc/W*u
                for g_ in gone:
                    k=[i for i,n in enumerate(D.IDS) if n not in g_]; t=D.margin(pp[k],qq)-D.ERR; mm=min(mm,t)
                    if t+D.ERR>0: hi=max(hi,D.best_load(pp[k],qq))
    return mm,hi
from itertools import combinations
ONE=[(n,) for n in D.IDS]; NB=D.CORNER+[('L2','L3'),('R2','R3')]; TWO=[t for t in combinations(D.IDS,2) if t not in NB and t[::-1] not in NB]
for nm,args in (('seven legs, still',(ONE,0.)),('seven legs, 20 m/s wind',(ONE,q(20))),('seven legs, 30 m/s wind',(ONE,q(30))),('second leg lost, not a neighbour',(TWO,0.)),('second leg lost, neighbour',(NB,0.))):
    a_,h_=stand(25,20,args[0],wind=args[1]); O[nm]=[round(a_,2),round(h_),round(h_*PBc)]; print(f'  25 deg, {nm}: margin {a_:.2f} m, worst foot {h_:.0f} kN = {h_*PBc:.0f} bar at worst reach',flush=True)
W_=W; mn=O['second leg lost, neighbour'][0]; O['holding rope kN']=round(W_*math.cos(math.radians(25))*max(0,-mn)/2.5); print(f'  uphill rope at 2.5 m height that holds the machine if a neighbour goes too: {O["holding rope kN"]} kN static, along the fall line only')
for mu in (.7,.6,.5,.4): print(f'  friction {mu}: pull to drag the dead machine up 25 deg {W*(math.sin(math.radians(25))+mu*math.cos(math.radians(25))):.0f} kN; to start it down {W*(mu*math.cos(math.radians(25))-math.sin(math.radians(25))):.0f} kN (negative: it must be held back)')
json.dump(O,open(H/'site_limits.json','w'),indent=1)
