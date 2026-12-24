"""Package C: limiter peaks if the tilt pull relief goes from 51 to 75 bar (needed to raise the cutter near the crest, reliefs_check.py) and both fast trips come down 1 kN. Pins 7 kN low, stop in 60 or 72 ms, all voids, 100-300 MPa.
Writes tilt75_data.json. Run: python tilt75.py (about 4 min)"""
import json,limiter as L,arm as A
O={}; A.RELIEF_BAR=(130,58,130,122,99,75)
for lab,v,k in (('soft rock 13 mm/s, 89 kN, pins low',.013,dict(trip=96e3)),('soft rock 13 mm/s, 89 kN, pins low, stop 72 ms',.013,dict(trip=96e3,delay=.072)),('hard rock 10 mm/s, 96 kN, pins low',.010,dict(trip=103e3)),('hard rock 10 mm/s, 96 kN, pins low, stop 72 ms',.010,dict(trip=103e3,delay=.072)),
    ('three jammed, shared cap, force trip only',.0333,dict(trip=96e3)),('three jammed, shared cap, pins low, 72 ms',.0333,dict(trip=103e3,delay=.072)),('three jammed, shared cap, speed trip',.0333,dict(trip=0.,mean=0.,delay=.110)),('three jammed, shared cap, reliefs only',.0333,dict(stop=False))):
    r=L.runs(v,[(g,u,False) for g in (None,0.)+L.GAPS for u in (100.,200.,300.)]+[(0.,300.,True)],fixed=True,**k); O[lab]=[round(float(L.R(r[1]).max())),round(float(L.R(r[2]).max()),1)]; print(f'{lab}: arm {O[lab][0]}, hitch {O[lab][1]} kN',flush=True)
json.dump(O,open(A.HERE/'tilt75_data.json','w'),indent=1)
