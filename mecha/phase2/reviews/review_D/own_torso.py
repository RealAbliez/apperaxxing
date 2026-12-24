"""Review D: arm against package A's newer torso shoulder (design.py P2-0.9, line 43-44, changed while this review ran): cheeks 45 mm thick at |y| 0.1945 and 0.4255, radius 0.215 round the pin, down to the shelf at z 2.74; main plates stop under the boss. C's own 30 poses."""
import own_clash as oc; from own_clash import *
oc.h=.02; c=[(S[0]+.215*math.cos(a),S[1]+.215*math.sin(a)) for a in np.linspace(-.05,math.pi+.05,13)]; x0,x1=.73,1.11
cheek=lambda y:Prism([(x0,2.74),(x1,2.74)]+[(min(max(a,x0),x1),b) for a,b in c],sym(y-.0225,y+.0225))
T={'inner cheeks (y 0.172-0.217)':cheek(.1945),'outer cheeks (y 0.403-0.448)':cheek(.4255),'cab side (y 0.45, moved back 50 mm)':Prism([(-1.0,3.05),(.70,3.05),(.70,4.8),(-1.0,4.8)],[(.45,1.85)])}
R=study.__globals__; O={}
for k,q in POS.items():
    P=parts(q)
    for n_ in ('boom box','boom shoulder bosses','stick cylinder lugs on boom','stick cylinders','lift cylinders','lift rods'):
        X=P[n_].pts()
        for t,B in T.items():
            d=float(min(B.sd(X).min(),P[n_].sd(B.pts()).min())); r=O.setdefault(f'{n_} / {t}',[9.,'',0]); r[2]+=d<-.004
            if d<r[0]: r[0]=d; r[1]=k
for k,v in sorted(O.items(),key=lambda t:t[1][0]): v[0]=round(v[0]*1e3); print(f'{k:70s}{v[0]:6d} mm {v[1]} poses {v[2]}/30')
json.dump(O,open(H/'own_torso.json','w'),indent=1)
