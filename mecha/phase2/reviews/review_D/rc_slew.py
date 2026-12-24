"""Review D, recheck 1: slew torque with package C's damper and 5 deg levelling, own model (rc_dyn, all 10 freedoms) on H's arm. Relief shut to 147 kNm. Damper: accumulator as stiff as the oil, orifice tuned at 2.1 Hz (C's description). Run: python rc_slew.py"""
from rc_dyn import *
import itertools
AR0=[k for k in POS if k!='walking']; O={}
G_=9.81
def grav(q,deg):      # torque about the slew axis from everything that turns, bench slope sideways
    g=geo(q); mx=sum(m*(x[0]-AX) for m,x in UP)+sum(m*GROW*x[0] for _,m,x,_ in masses(q,g)); my=sum(m*x[1] for m,x in UP); return math.hypot(mx,my)*G_*math.sin(math.radians(deg))/1e3
T={}
for k in AR0[::4]:
    for kh,z in itertools.product((1.1e6,5e6),(.05,.08)):
        d=Dyn(POS[k],kh=kh,z=z); f=d.JD.T@np.array([0,1.,0]); r=d.g['D'][0]; Cd=d.M@d.V@np.diag(2*z*d.w)@d.V.T@d.M
        for damp in (0,1):
            am=[]
            for n,a in HX.items():
                w=2*math.pi*n*62/60; kd=KSL
                if damp: wc=1j*w/(2*math.pi*2.1)*2**.5*KSL; kd=KSL*(KSL+wc)/(2*KSL+wc)
                K=d.K.astype(complex); K[6,6]+=kd-KSL; x=np.linalg.solve(K-w*w*d.M+1j*w*Cd,f); am.append(a*abs(kd*x[6]))
            F0=51.9*.2
            for deg in (10,5):
                for sw in (.15,.3,.5): v=grav(POS[k],deg)+F0*r+F0*sw*sum(am); T[damp,deg,sw]=max(T.get((damp,deg,sw),0),v)
for (d,g,s),v in sorted(T.items()): O[f'damper {d}, slope {g} deg, swing {s}']=round(v); 
print(O,'gravity at 10 deg',round(max(grav(POS[k],10) for k in AR0))); json.dump(O,open(H/'rc_slew.json','w'),indent=1)
