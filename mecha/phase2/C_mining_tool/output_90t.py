"""Package C: output and rake rate with the 12 l/min cap and the hard-rock trip at 94 instead of 96 kN (needed at 90 t). The push that gives one false trip an hour is taken in proportion to the trip. Cases, field factors and caps of rate_range.py, package H's arm.
Station time: 7.1 min (130 s for the move) and with package E's and B's times in full (2 x 35 s levelling, 67 s limiter test, 2.2 m at 0.042 m/s). Run: QCAP=12 python output_90t.py (1 min). Writes output_90t_H_data.json"""
import json,arm_h,arm as A,rate_range as R
O={}
for t in (96,94):
    k=t/96.
    for s in R.EZ: R.EZ[s]=[*R.EZ[s][:2],*[x*(k if t<96 else 1.) for x in R.EZ[s][2:]]]
    for U in (120,80): O[f'hard trip {t} kN, rating {U}']={n:[round(R.rate(u,U,**c),1) for u in R.TG] for n,c in R.CASES.items()}
    print(t,{a:b for a,b in O.items() if f'trip {t}' in a},flush=True)
W=26.4; m=O['hard trip 94 kN, rating 120']['middle']; O['with raising and moving']={n:[round(W/(W/x+q/60),1) for x in m] for n,q in (('7.1 min a station',7.1),('8.1 min a station',(7.1*60-130+2*35+67+2.2/.042)/60))}; print(O['with raising and moving'])
b=json.load(open(A.HERE/'brace_data.json')); O['rake']={k:v for k,v in b.items() if 'rate' in k or 'm3' in k}; print(O['rake'])
json.dump(O,open(A.HERE/'output_90t_data.json','w'),indent=1)
