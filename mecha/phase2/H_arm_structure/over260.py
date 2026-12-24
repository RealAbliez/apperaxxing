"""Information case: 260 kN on the tool, any direction, every pose (both safety trips dead, tilt pull relief 75 bar). Plates against yield without a factor, pins and bores against fully plastic values, cylinders. Also the static push the reliefs let through with this linkage. Writes over260.json. Run: python over260.py boom42 stick34 hitch28"""
import sys,json,math,numpy as np; import design as D; from design import *; import statics as ST,combine as C,checks as CK; from statics import solve,dead_loads
O={}; F0=260.
if __name__=='__main__':
    P=CK.lin()
    for t in (51,75): RELIEF['pull']['tilt']=t; r=CK.reliefs(P); O[f'reliefs, tilt pull {t} bar']={k:v for k,v in r.items() if k!='self_hold_bar'}; print(t,O[f'reliefs, tilt pull {t} bar'])
    w={}
    for k,q in POSES.items():
        g=geo(q)
        for e in ST.dirs():
            o=solve(q,[('tool',g['D'],F0*e)]+dead_loads(q,g),g)
            for J in 'WES': w[J]=max(w.get(J,(0,)),(float(o[J+'max']),k))
            for c in ('lift','stick','tilt'): s='push' if o[c]>0 else 'pull'; w[f'{c} {s}']=max(w.get(f'{c} {s}',(0,)),(float(abs(o[c])/CYL[c]['n']),k,round(float(bar(c,o[c])))))
    O['forces']=w; print({k:(round(v[0]),*v[1:]) for k,v in w.items()}); S_={n:max(v[0] for k,v in w.items() if k.split()[0]==n) for n in ('lift','stick','tilt','W','E','S')}; O['pins']=CK.pins(S_); O['bores']=CK.tube_and_bores(S_); [print('  ',a,{k:v for k,v in b.items()}) for a,b in O['pins'].items()]; print('  ',O['bores'])
    d=ST.dirs(6,12)
    for n in sys.argv[1:]:
        R=C.Res(n); sw=C.Sweep(R); T={}
        for l,nm in ((1,'mid'),(2,'face')): b,ww=C.envelope(R,F0,d,sw,l); T[nm]=C.table(R,b,ww,sw,d)
        f={p:C.fy(R.t[R.pl[np.nonzero(R.el==p)[0][0]]]) for p in T['mid']}; q=sorted(((T['mid'][p][0]/f[p],T['face'][p][0]/f[p],p,T['mid'][p][0],T['face'][p][0],f[p],T['mid'][p][1]) for p in f),reverse=True); O[n]=[dict(plate=p,mid_MPa=a,face_MPa=c,yield_MPa=y,pose=z) for _,_,p,a,c,y,z in q]; print(n,[x[2:] for x in q[:3]],'largest face use',max((x[1],x[2],x[4]) for x in q))
    json.dump(O,open(HERE/'over260.json','w'),indent=1)
