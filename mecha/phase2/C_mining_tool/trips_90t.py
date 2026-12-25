"""Package C: hard-rock and soft-rock trip levels on the 89 t machine (pins 7 kN low, stop 60 and 72 ms, package H's arm), limit 141.4 kN. Needs check_90t.py. Run: QCAP=12 python trips_90t.py (10 min). Writes trips_90t_H_data.json"""
import sys,json; sys.argv=['check_90t.py','none']
import check_90t as K, arm as A, arm_h
_M=A.M; O={}
def go(save):
    c,_,b=K.items(save); A.M=lambda:c; sys.modules.pop('limiter',None); import limiter as L
    C=[(g,u,False) for g in (None,0.)+L.GAPS for u in (100.,200.,300.)]+[(0.,u,True) for u in (100.,200.,300.)]
    for n,v,T in (('hard 96',.010,96),('hard 95',.010,95),('hard 94',.010,94),('soft 89',.013,89),('soft 88',.013,88)):
        r=[]
        for d in (.060,.072): x=L.runs(v,C,fixed=True,lock=380.,trip=(T+7)*1e3,delay=d); h=L.R(x[2]); r.append((round(float(h.max()),1),L.cases[int(h.max(0).argmax())]))
        O[f'{b/1e3:.1f} t, {n} kN']=r; json.dump(O,open(A.HERE/'trips_90t_data.json','w'),indent=1); print(f'{b/1e3:.1f} t, {n} kN, stop 60 / 72 ms:',r,flush=True)
for s in (0.,8000.): go(s)
json.dump(O,open(A.HERE/'trips_90t_data.json','w'),indent=1)
