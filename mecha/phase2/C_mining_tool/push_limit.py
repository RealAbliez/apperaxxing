"""Package C: mean push my control rule allows against the force swing, on the 88.7 t machine with package H's arm and the trips in force (soft pair 89 kN, hard pair 94 kN, both on a 0.1 s mean).
Rule: the controller holds the largest mean push that gives at most one false trip an hour, averaged over the poses. This is a set point rule, not a simulated controller. Model of trip_noise.py unchanged (its own docstring lists the assumptions).
Cases: drum 65 and 57 rpm, arm damping 8 and 5 %, pins exact or reading 7.8 % high, swing split at 1/2/3 x drum speed as assumed, or with a part at 4 x. Run: QCAP=12 python push_limit.py (about 15 min). Writes push_limit_data.json"""
import sys,json; sys.argv=['check_90t.py','none']
import check_90t as K, arm as A, arm_h, numpy as np
c,_,b=K.items(0.); A.M=lambda:c; sys.modules.pop('limiter',None)
import trip_noise as T
SW=(0.,.1,.2,.3,.4,.5); DR=3; O={}; n=100; OUT=A.HERE/'push_limit_data.json'
def limits(H,sw,rpm,mix):
    """largest mean push, kN, for the four trip and pin cases"""
    T.S.MIX=mix; Y=[]
    for h in H:
        for _ in range(DR): p=T.signal(h,1.,sw,rpm); q=np.cumsum(np.r_[0.,p]); Y.append(((q[n:]-q[:-n])/n).astype(np.float32))
    def rate(x):      # x = trip over mean push
        t=0
        for y in Y:
            k=np.flatnonzero((y[1:]>x)&(y[:-1]<=x)); last=-1e9
            for j in k:
                if j-last>1000: t+=1; last=j
        return t/len(Y)/T.HRS
    lo,hi=1.,4.
    for _ in range(12): m=(lo+hi)/2; lo,hi=(lo,m) if rate(m)<=1 else (m,hi)
    return {f'{t} kN, pins {"exact" if g==1 else "high"}':round(t/hi/g,1) for t in (89,94) for g in (1.,1.078)}
M0=((1,.85),(2,.4),(3,.34)); M4=((1,.8),(2,.4),(3,.33),(4,.3))
if __name__=='__main__':
    print(f'{b/1e3:.1f} t, {len(T.II)} poses, {T.HRS*DR*len(T.II):.1f} h simulated for each line')
    for lab,z,rpm,mix in (('65 rpm, 8 %',1.,65,M0),('57 rpm, 8 %',1.,57,M0),('65 rpm, 5 %',.625,65,M0),('57 rpm, 5 %',.625,57,M0),('65 rpm, 5 %, with 0.3 of the swing at 4 x',.625,65,M4)):
        H=[T.tf(i,z) for i in T.II]
        for s in SW: r=limits(H,s,rpm,mix); O.setdefault(lab,{})[s]=r; print(lab,f'swing {s:.0%}',r,flush=True); json.dump(O,open(OUT,'w'),indent=1)
