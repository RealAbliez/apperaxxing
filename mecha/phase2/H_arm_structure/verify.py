"""Final fatigue runs on the solid models: two meshes per part, all damping and leg variants, sharing of the elbow side force, pins without play and worn loose. Writes fatigue_solid.json. Run: python verify.py boom|stick|hitch a|b|w ...  (a = working mesh, b = finest, w = b again with weld class 100)"""
import sys,json,time; from design import *; import solid as S
Z=dict(boom=[(1945,280,-345,120,1.),(2650,285,0,95,1.4),(505,270,380,100,1.),(680,296,360,50,1.),(225,238,-222,80,1.),(302,155,-288,50,1.2),(2090,255,235,70,1.),(1695,255,-330,50,1.1),(1150,255,-330,50,1.1),(1826,255,-345,60,1.),(0,285,0,95,1.4),(2095,259,240,50,1.),(2010,308,-352,60,1.2),(2320,140,-330,45,1.2),(2025,175,-375,55,1.),(2025,215,-375,40,1.)],
 stick=[(-60,205,270,100,1.),(-550,190,65,100,1.),(1045,205,-120,60,1.),(1150,190,0,130,1.3),(-816,205,380,95,1.3),(355,223,-230,60,1.2),(670,175,-215,120,1.1)],
 hitch=[(90,10,-215,70,1.),(245,205,400,70,1.),(262,295,428,50,1.),(-147,285,420,60,1.),(230,258,360,50,1.),(0,275,0,90,1.4),(-457,250,357,90,1.4)])
MS=dict(boom=dict(a=(50,11),b=(38,8)),stick=dict(a=(34,10),b=(26,7)),hitch=dict(a=(28,9),b=(22,6.5)))
def put(k,v): f=HERE/'fatigue_solid.json'; J=json.load(open(f)) if f.exists() else {}; J[k]=v; json.dump(J,open(f,'w'),indent=1)
if __name__=='__main__':
    p=sys.argv[1]
    for m in sys.argv[2:]:
        if m=='w':          # finest mesh, 5 % damping, every weld class 100 at most (INTERFACES P2-3.14)
            S.WELD=100.; R=S.Sol(p,'final_b'); put(f'{p} b damp5 welds 100',S.life(R,'damp5',comp=S.comps(R.S,R.N),top=10)[0]); continue
        h,s=MS[p][m]; t=time.time(); tag='final_'+m; S.solve(p,h,tag,[(*z[:4],s*z[4]) for z in Z[p]]); R=S.Sol(p,tag); Q=S.comps(R.S,R.N); H=S.Hot(R) if p=='boom' else None; QH=S.comps(H.S,H.N) if H else None
        for v in (('nominal','damp5','soft','half','x4') if m=='b' else ('nominal','damp5')): put(f'{p} {m} {v}',S.life(R,v,comp=Q,top=8 if v in ('nominal','damp5') else 4)[0]); H and v in ('nominal','damp5') and put(f'{p} {m} {v} diaphragm toes',S.life(H,v,cat=100.,comp=QH,top=2)[0])
        if p!='hitch' and m=='b': put(f'{p} {m} elbow side force 60/40',S.life(R,'nominal',comp=Q,top=4,share=.2)[0])
        if p=='boom' and m=='b': put(f'{p} {m} elbow side force on one arm',S.life(R,'nominal',comp=Q,top=4,share=1.)[0])
        for n,d in S.pinfit(R).items():          # pins without play and with worn sleeves
            print(n,{k:round(float(v),1) for k,v in d.items()}); R2=S.moved(R,d); put(f'{p} {m} pins {n}',S.life(R2,'nominal',top=6)[0]); m=='b' and put(f'{p} {m} pins {n} damp5',S.life(R2,'damp5',top=4)[0]); put(f'{p} {m} pins {n} shift, mm',{k:round(float(v),1) for k,v in d.items()})
        print(p,m,round(time.time()-t),'s',flush=True)
