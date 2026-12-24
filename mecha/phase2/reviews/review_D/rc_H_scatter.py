import sys; sys.path.insert(0,'/home/user/apperaxxing/mecha/phase2/H_arm_structure')
import dyn,combine as C,json
old=dyn.drive; hx0=dyn.HX
def new(rng,hx,sw,cov=.2,tau=.0104): return old(rng,hx,sw,cov*2**.5,tau)
O={}
for n in sys.argv[1:]:
    R=C.Res(n); TS=dyn.toes(R)
    for lab,f in (('as filed',old),('scatter put right',new)):
        dyn.drive=f; o,_=dyn.screened(R,'nominal',TS=TS,verbose=False) if 'verbose' in dyn.screened.__code__.co_varnames else dyn.screened(R,'nominal',TS=TS); O[f'{n} {lab}']=[(r['plate'],r['at'],r['life_h'],r['range_MPa']) for r in o[:3]]; print(n,lab,O[f'{n} {lab}'],flush=True)
        json.dump(O,open(f'/home/user/apperaxxing/mecha/phase2/reviews/review_D/rc_H_scatter_{sys.argv[1]}.json','w'),indent=1)
