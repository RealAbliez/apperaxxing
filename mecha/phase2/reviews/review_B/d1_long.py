"""Own push curves far past 0.9 m: mean force over each stretch of travel against D's constant pad force (0.8 x mean of the first 0.9 m).
A pad cannot be pushed 2.9 m down in every case before the tube lies on the hip frame; this only shows the trend. Coarser mesh (0.8 m, checked within 5 %)."""
import sys; from d1_roll import *
cap={'mid':(378,909,1584),'rear':(378,447,447),'front':(1168,749,895)}; fr=frame(el=.8,dt=6e-5)
for n,(p,d) in CASES.items():
    k='front' if 'front' in n else 'rear' if 'rear' in n else 'mid'; d=np.array(d); u=np.abs(d)/np.linalg.norm(d); c=(1/np.sqrt(((u/np.array(cap[k]))**2).sum()))*len(p)
    for law in (0,1):
        h=push(fr,p,d,law,D=2.4,dt=6e-5)[0]; e=lambda x:np.interp(x,h[:,1],h[:,3]); print(f"{n:25s} law {law}: mean force kN over 0-0.9 {e(.9)/.9:5.0f}, 0.9-1.5 {(e(1.5)-e(.9))/.6:5.0f}, 1.5-2.4 m {(e(2.38)-e(1.5))/.88:5.0f} | energy at 2.4 m {e(2.38):5.0f} kJ, D's pad about {c*2.38:5.0f}",flush=True)
