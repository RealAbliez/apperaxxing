"""Stick, finest mesh: all life cases with the box corners read by the project rule (corner.py), and the box corners of stick and boom at weld class 71. Overwrites the stick b entries of verify.py in fatigue_solid.json. Run after verify.py stick b"""
import json
import solid as S,verify as V,corner as K
R=S.Sol('stick','final_b'); C,band=K.corner(R); Q=S.comps(R.S,R.N); sk=lambda X:band; P='stick b '; out={}
for v in ('nominal','damp5','soft','half','x4'): out[P+v]=S.life(R,v,comp=Q,skip=sk,top=6)[0]
out[P+'elbow side force 60/40']=S.life(R,'nominal',comp=Q,skip=sk,top=4,share=.2)[0]
for n,d in S.pinfit(R).items():
    R2=S.moved(R,d); Q2=S.comps(R2.S,R2.N)
    for v in ('nominal','damp5'): out[P+f'pins {n}'+(' damp5' if v=='damp5' else '')]=S.life(R2,v,comp=Q2,skip=sk,top=6)[0]
    out[P+f'pins {n} shift, mm']={k:round(float(x),1) for k,x in d.items()}
S.WELD=100.; out[P+'damp5 welds 100']=S.life(R,'damp5',comp=Q,skip=sk,top=8)[0]
S.WELD=112.; C2=C
for p,t in (('stick','final_b'),('stick','final_c'),('boom','final_b')):
    q=K.corner(S.Sol(p,t))[0]; out[f'{p} {t[-1]} damp5 box corner at class 71']=S.life(q,'damp5',cat=71.,top=3)[0]
for k,x in out.items(): V.put(k,x)
print('ENDC2')
